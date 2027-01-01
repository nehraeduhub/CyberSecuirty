"""Vulnerability Assessment tab: the stdlib HTTP client, scans of a local target, config audit, reports and access."""
import json
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import users  # noqa: E402
from test_security import ServerCase  # noqa: E402
from vapt import http as vhttp  # noqa: E402

PAGE = (b'<html><head><script src="/js/jquery-1.8.3.min.js"></script></head><body>'
        b'<form method="post"><input name="user"><input name="pass" type="password"></form>'
        b'<form action="/search"><input name="q"></form><a href="/?page=1">next</a></body></html>')
CISCO = """hostname EDGE-RTR
enable password 7 0822455D0A16
service password-encryption
username admin password 0 Cisco123
snmp-server community public RO
ip http server
line vty 0 4
 transport input telnet
 password cisco
!
"""


class Target(BaseHTTPRequestHandler):
    """A deliberately weak little web site: no security headers, an old jQuery, a cookie without flags."""

    def log_message(self, *a):
        pass

    def _page(self, body=PAGE, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Server", "Apache/2.2.15 (CentOS)")
        self.send_header("X-Powered-By", "PHP/5.4.16")
        self.send_header("Set-Cookie", "PHPSESSID=abc123; path=/")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/old"):
            self.send_response(301)
            self.send_header("Location", "/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path.startswith("/js/") or self.path in ("/", "/search") or self.path.startswith("/?") or self.path.startswith("/search?"):
            return self._page()
        self._page(b"not found", 404)

    do_HEAD = do_GET

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self._page()

    def do_OPTIONS(self):
        self._page(b"")


def target_server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Target)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class HttpShimTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = target_server()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_response_like_requests(self):
        r = vhttp.get(self.base + "/", timeout=5)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers.get("server"), "Apache/2.2.15 (CentOS)")      # case-insensitive
        self.assertIn("X-Powered-By", r.headers)
        self.assertIn("jquery-1.8.3", r.text)
        self.assertEqual(r.cookies.keys(), ["PHPSESSID"])
        c = r.cookies[0]
        self.assertFalse(c.secure)
        self.assertNotIn("HttpOnly", c._rest)
        self.assertGreaterEqual(r.elapsed.total_seconds(), 0)

    def test_redirects_and_errors(self):
        r = vhttp.get(self.base + "/old", timeout=5, allow_redirects=False)
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r.headers.get("location"), "/")
        r = vhttp.get(self.base + "/old", timeout=5)
        self.assertEqual((r.status_code, r.url), (200, self.base + "/"))
        self.assertEqual(len(r.history), 1)
        self.assertEqual(vhttp.get(self.base + "/missing", timeout=5).status_code, 404)    # not an exception
        s = vhttp.Session()
        s.headers.update({"User-Agent": "test"})
        self.assertEqual(s.post(self.base + "/", data={"a": "1"}, timeout=5).status_code, 200)
        with self.assertRaises(vhttp.exceptions.ConnectionError):
            vhttp.get("http://127.0.0.1:9/", timeout=3)


class VaptApiTests(ServerCase):
    CFG = {"monitor_enabled": False, "auto_hunt_on_import": False, "offline_mode": True, "vapt_public_targets": False,
           "downloads": "on"}

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.srv = target_server()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        super().tearDownClass()

    def post(self, path, body):
        code, data, _ = self.raw("POST", path, json.dumps(body).encode(), {"Content-Type": "application/json"})
        return code, json.loads(data)

    def get(self, path):
        code, data, r = self.raw("GET", path)
        return code, data, r

    def wait(self, jid):
        for _ in range(600):
            code, data, _ = self.get(f"/api/vapt/job?id={jid}&seen=1")
            job = json.loads(data)
            if job["status"] in ("done", "error"):
                return job
            time.sleep(0.2)
        self.fail("assessment did not finish")

    def test_meta(self):
        code, data, _ = self.get("/api/vapt/meta")
        m = json.loads(data)
        self.assertEqual(code, 200)
        self.assertIn("banking", m["sectors"])
        self.assertIn("cisco_ios", m["device_types"])
        self.assertGreater(m["kit"]["total"], 20)
        self.assertFalse(m["policy"]["public_targets"])
        self.assertIn("nmap", m["tools"])

    def test_authorisation_required(self):
        code, d = self.post("/api/vapt/scan", {"target": self.base})
        self.assertEqual(code, 400)
        self.assertIn("authorisation", d["error"])
        code, d = self.post("/api/vapt/scan", {"target": self.base, "authorised": True, "mode": "vapt"})
        self.assertEqual(code, 400)
        self.assertIn("scope", d["error"])
        code, d = self.post("/api/vapt/scan", {"target": "bad target!", "authorised": True})
        self.assertEqual(code, 400)

    def test_public_target_blocked_offline(self):
        code, d = self.post("/api/vapt/scan", {"target": "https://1.1.1.1/", "authorised": True})
        self.assertEqual(code, 400)
        self.assertIn("Offline mode", d["error"])

    def test_scan_local_target_vapt(self):
        code, d = self.post("/api/vapt/scan", {"target": self.base + "/", "authorised": True, "mode": "vapt",
                                               "pt_scope": True, "use_external": False, "port_scan": False,
                                               "deep_dns": False, "sector": "banking", "client": "Test Client"})
        self.assertEqual(code, 200, d)
        job = self.wait(d["id"])
        self.assertEqual(job["status"], "done", job.get("error"))
        r = job["result"]
        titles = " | ".join(f["title"] for f in r["findings"])
        self.assertIn("Content-Security-Policy", titles)
        self.assertIn("jquery", titles.lower())
        self.assertIn(r["risk_rating"], ("Critical", "High", "Medium", "Low", "Informational"))
        self.assertTrue(any("Crawl complete" in x for x in job["log"]), job["log"][-5:])
        self.assertEqual(r["errors"], [])
        # history, JSON and PDF report
        jobs = json.loads(self.get("/api/vapt/jobs")[1])["jobs"]
        self.assertIn(d["id"], [j["id"] for j in jobs])
        code, data, resp = self.get(f"/api/vapt/report?id={d['id']}&format=json")
        self.assertEqual(code, 200)
        self.assertIn("attachment", resp.getheader("Content-Disposition"))
        self.assertEqual(json.loads(data)["client"], "Test Client")
        try:
            import reportlab  # noqa: F401
        except ImportError:
            return
        code, data, resp = self.get(f"/api/vapt/report?id={d['id']}&format=pdf&inline=1")
        self.assertEqual(code, 200)
        self.assertTrue(data.startswith(b"%PDF"))
        log = json.loads(self.get("/api/audit-log")[1])
        actions = {e.get("action") for e in (log.get("entries") or log.get("log") or [])}
        self.assertIn("scan_start", actions)

    def test_config_audit(self):
        code, d = self.post("/api/vapt/config-audit", {"text": CISCO, "filename": "edge.cfg", "authorised": True})
        self.assertEqual(code, 200, d)
        job = self.wait(d["id"])
        self.assertEqual(job["status"], "done", job.get("error"))
        titles = " | ".join(f["title"] for f in job["result"]["findings"]).lower()
        self.assertIn("telnet", titles)
        self.assertIn("snmp", titles)
        code, d = self.post("/api/vapt/config-audit", {"text": CISCO, "filename": "edge.cfg"})
        self.assertEqual(code, 400)
        # fix commands: values from the form are used, bad values are refused before anything runs
        code, d = self.post("/api/vapt/config-audit", {"text": WEAK_SWITCH, "filename": "sw1.cfg", "authorised": True,
                                                       "mgmt_net": "10.99.0.0/24", "syslog": "10.99.0.10", "ntp": "10.99.0.1"})
        self.assertEqual(code, 200, d)
        script = self.wait(d["id"])["result"]["meta"]["fix_script"]
        for line in ("permit 10.99.0.0 0.0.0.255", "logging host 10.99.0.10", "ntp server 10.99.0.1"):
            self.assertIn(line, script)
        code, d = self.post("/api/vapt/config-audit", {"text": WEAK_SWITCH, "authorised": True, "syslog": "1.2.3.4 ; reload"})
        self.assertEqual(code, 400)
        code, d = self.post("/api/vapt/config-audit", {"text": WEAK_SWITCH, "authorised": True, "mgmt_net": "10.99.0.0/33"})
        self.assertEqual(code, 400)

    def test_bad_ids(self):
        self.assertEqual(self.get("/api/vapt/job?id=../../etc")[0], 400)
        self.assertEqual(self.get("/api/vapt/report?id=aaaaaaaaaaaa")[0], 404)


class VaptPrivilegeTests(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(users.required("POST", "/api/vapt/scan"), "vapt")
        self.assertEqual(users.required("POST", "/api/vapt/config-audit"), "vapt")
        self.assertEqual(users.required("POST", "/api/vapt/delete"), "admin")
        self.assertEqual(users.required("GET", "/api/vapt/jobs"), "view")
        self.assertIn("vapt", users.ROLES["analyst"])
        self.assertNotIn("vapt", users.ROLES["viewer"])


NAMED = ["No Console Connection Timeout", "STP Was Disabled", "TFTP Service Was Enabled",
         "No Administrative Service Network Access Restrictions", "Syslog Logging Not Enabled",
         "No Time Synchronization Configured", "No Pre-Logon Banner Message",
         "ICMP Unreachable Messages Were Enabled", "STP BPDU Guard Was Not Enabled"]
WEAK_SWITCH = """version 15.2
hostname ACCESS-SW1
no spanning-tree vlan 20
tftp-server flash:image.bin
snmp-server community s3cret RO
ip http server
logging buffered 4096
interface Vlan10
 ip address 10.10.10.2 255.255.255.0
interface GigabitEthernet0/1
 switchport mode access
 spanning-tree portfast
line con 0
 exec-timeout 0 0
line vty 0 4
 transport input ssh
banner exec ^C Welcome ^C
end
"""
HARD_SWITCH = """version 15.2
hostname ACCESS-SW2
service password-encryption
aaa new-model
spanning-tree mode rapid-pvst
spanning-tree portfast bpduguard default
ip access-list standard MGMT
 permit 10.99.0.0 0.0.0.255
no ip http server
logging host 10.99.0.10
ntp server 10.99.0.1 key 1
ntp authenticate
ip ssh version 2
interface Vlan10
 ip address 10.10.10.2 255.255.255.0
 no ip unreachables
interface GigabitEthernet0/1
 switchport mode access
 spanning-tree portfast
line con 0
 exec-timeout 5 0
line vty 0 4
 access-class MGMT in
 exec-timeout 5 0
 transport input ssh
banner login ^C Authorised access only ^C
end
"""


class ConfigReviewObservations(unittest.TestCase):
    def test_named_observations(self):
        from vapt.scanner.config_audit import audit_config
        weak = {f.title: f for f in audit_config(WEAK_SWITCH, "sw1.cfg").findings}
        for t in NAMED:
            self.assertIn(t, weak)
        self.assertIn("exec-timeout 0 0", weak["No Console Connection Timeout"].evidence)
        self.assertIn("interface Vlan10", weak["ICMP Unreachable Messages Were Enabled"].evidence)
        self.assertNotIn("s3cret", weak["No Administrative Service Network Access Restrictions"].evidence)
        self.assertEqual([f.title for f in audit_config(HARD_SWITCH, "sw2.cfg").findings], [])

    def test_fix_commands_for_this_device(self):
        from vapt.scanner.config_audit import audit_config
        r = audit_config(WEAK_SWITCH, "sw1.cfg")
        weak = {f.title: f for f in r.findings}
        for t in NAMED:
            self.assertTrue(weak[t].fix_commands, t)
        self.assertIn("line con 0\n exec-timeout 5 0", weak["No Console Connection Timeout"].fix_commands)
        self.assertIn("spanning-tree vlan 20", weak["STP Was Disabled"].fix_commands)
        self.assertIn("no tftp-server flash:image.bin", weak["TFTP Service Was Enabled"].fix_commands)
        self.assertIn("interface Vlan10\n no ip unreachables", weak["ICMP Unreachable Messages Were Enabled"].fix_commands)
        self.assertIn("spanning-tree portfast bpduguard default", weak["STP BPDU Guard Was Not Enabled"].fix_commands)
        adm = weak["No Administrative Service Network Access Restrictions"].fix_commands
        self.assertIn("line vty 0 4\n access-class MGMT-ACCESS in", adm)
        self.assertNotIn("s3cret", adm)                                     # the community string is never repeated
        script = r.meta["fix_script"]
        self.assertTrue(script.splitlines()[0].startswith("! Fix commands for ACCESS-SW1"))
        self.assertIn("configure terminal", script)
        self.assertTrue(script.rstrip().endswith("end\nwrite memory"))
        self.assertLess(script.index("ip access-list standard MGMT-ACCESS"), script.index("line vty 0 4"))   # ACL before use
        self.assertIn("<NTP-SERVER-IP>", script)                           # placeholder when no value was given
        self.assertNotIn("s3cret", script)
        self.assertNotIn("fix_script", audit_config(HARD_SWITCH, "sw2.cfg").meta)

    def test_fix_commands_in_pdf(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("reportlab not installed")
        import tempfile, os
        from vapt.scanner.config_audit import audit_config
        from vapt.report.pdf_generator import build_report
        out = os.path.join(tempfile.mkdtemp(), "r.pdf")
        build_report(audit_config(WEAK_SWITCH, "sw1.cfg").to_dict(), out)
        self.assertGreater(os.path.getsize(out), 5000)

    def test_asa_management_from_anywhere(self):
        from vapt.scanner.config_audit import audit_config
        r = audit_config("ASA Version 9.12(4)\nhostname FW1\nssh 0.0.0.0 0.0.0.0 outside\nconsole timeout 0\n", "fw.cfg")
        titles = {f.title for f in r.findings}
        self.assertIn("No Administrative Service Network Access Restrictions", titles)
        self.assertIn("No Console Connection Timeout", titles)
        self.assertNotIn("STP BPDU Guard Was Not Enabled", titles)          # switch-only checks stay off on a firewall
        script = r.meta["fix_script"]
        self.assertLess(script.index("ssh <MGMT-SUBNET> <NETMASK> inside"), script.index("no ssh 0.0.0.0 0.0.0.0 outside"))
        self.assertIn("console timeout 5", script)


if __name__ == "__main__":
    unittest.main()
