"""SOC alert queue / cases / auto-hunt on import, systems monitor and browser SSH (WebSocket) routes."""
import base64
import json
import os
import socket
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import config_store  # noqa: E402
import hunt  # noqa: E402
import monitor  # noqa: E402
import soc  # noqa: E402
import webssh  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import Isolated  # noqa: E402

SAMPLES = ROOT / "samples"


class AlertQueueTests(Isolated):
    def test_dedupe_triage_and_kpis(self):
        a1, new1 = soc.raise_alert("sigma", "r1", "Brute force", "high", "T1110", "", {"ips": ["203.0.113.7"]}, ["e1"])
        a2, new2 = soc.raise_alert("sigma", "r1", "Brute force", "medium", "T1110", "", {"ips": ["203.0.113.7"]}, ["e2"])
        self.assertTrue(new1)
        self.assertFalse(new2, "same open alert is updated, not duplicated")
        self.assertEqual(a1, a2)
        a = soc.get_alert(a1)
        self.assertEqual((a["count"], a["severity"]), (2, "high"), "count grows, severity never goes down")
        self.assertEqual(a["evidence"], ["e1", "e2"])
        self.assertNotIn("dedupe_key", a)
        self.assertEqual(soc.update_alerts([a1], "analyst", status="false_positive", note="scanner"), 1)
        a = soc.get_alert(a1)
        self.assertTrue(a["acked"] and a["closed"])
        self.assertIn("note", [x["kind"] for x in a["activity"]])
        a3, new3 = soc.raise_alert("sigma", "r1", "Brute force", "high", "", "", {"ips": ["203.0.113.7"]})
        self.assertTrue(new3, "a closed alert is never reopened silently: a new one is raised")
        st = soc.stats()
        self.assertIn(a3, [x["id"] for x in soc.list_alerts(status="open")["alerts"]])
        self.assertNotIn(a1, [x["id"] for x in soc.list_alerts(status="open")["alerts"]])
        self.assertIsNotNone(st["mtta_min"])
        self.assertGreater(st["false_positive_rate"], 0)
        with self.assertRaises(ValueError):
            soc.update_alerts([a3], "x", status="pwned")

    def test_cases_need_a_closure_note(self):
        a, _ = soc.raise_alert("ioc", "ip:198.51.100.9", "Known-bad IP", "high", entities={"ips": ["198.51.100.9"]})
        cid = soc.create_case("C2 traffic", "analyst", "high", "ravi", alert_ids=[a])
        c = soc.get_case(cid)
        self.assertEqual([x["id"] for x in c["alerts"]], [a])
        self.assertEqual(soc.get_alert(a)["status"], "in_progress")
        self.assertTrue(len(c["checklist"]) >= 5)
        with self.assertRaises(ValueError):
            soc.update_case(cid, "analyst", status="closed")
        self.assertTrue(soc.update_case(cid, "analyst", status="closed", closure="blocked at firewall",
                                        close_alerts="true_positive"))
        self.assertEqual(soc.get_case(cid)["status"], "closed")
        self.assertEqual(soc.get_alert(a)["status"], "true_positive")
        self.assertTrue(oct(os.stat(soc.db_path()).st_mode).endswith("600"))


class AutoHuntOnImportTests(Isolated):
    def test_import_raises_alerts_once(self):
        files = sorted(p for p in SAMPLES.glob("*.log"))
        s = hunt.import_files(files, "samples", "tester", cfg={})
        self.assertGreater(s["events"], 100)
        ah = s["auto_hunt"]
        self.assertGreater(ah["new"], 0, s)
        self.assertEqual(ah["errors"], [])
        open_before = soc.stats()["open"]
        self.assertEqual(open_before, ah["new"])
        srcs = {a["source"] for a in soc.list_alerts(status="open", limit=1000)["alerts"]}
        self.assertIn("hunt_pack", srcs)
        # id_range limits a hunt to one import
        rng = (s["first_id"], s["first_id"])
        self.assertLessEqual(hunt.query("*", id_range=rng)["total"], 1)
        # the same events imported under another name: nothing new
        again = hunt.import_files([Path(f) for f in files], "again", "tester", cfg={})
        self.assertEqual(again["events"], 0)
        self.assertEqual(soc.stats()["open"], open_before)
        self.assertTrue(soc.stats()["imports"])

    def test_auto_hunt_can_be_turned_off(self):
        d = self.tmp / "one"
        d.mkdir()
        (d / "x.log").write_text("Oct 11 02:00:00 web sshd[1]: Failed password for root from 203.0.113.9 port 22\n")
        s = hunt.import_files([d], "off", "tester", cfg={"auto_hunt_on_import": False})
        self.assertNotIn("auto_hunt", s)


class MonitorTests(Isolated):
    def test_validation_blocks_option_injection(self):
        for bad in ("-oProxyCommand=sh", "a b", "x;id", "", "$(id)", "host/../x"):
            with self.assertRaises(ValueError, msg=bad):
                monitor.add({"ip": bad}, "t")
        with self.assertRaises(ValueError):
            monitor.add({"ip": "10.0.0.1", "ssh_user": "-oProxyCommand=x"}, "t")
        d = monitor.add({"ip": "10.0.0.1", "name": "fw", "category": "firewall", "ssh_port": "99999",
                         "check_ports": "443, 8443 abc"}, "t")
        self.assertEqual((d["category"], d["ssh_port"], d["check_ports"]), ("Firewall", 22, [443, 8443]))
        with self.assertRaises(ValueError):
            monitor.add({"ip": "10.0.0.1"}, "t")

    def test_import_csv_dckit_and_export(self):
        r = monitor.import_text("ip,name,category,location\n10.1.0.1,sw1,Switch,DC1\nbad ip,x,,\n10.1.0.2,srv,Server,DC1\n", "t")
        self.assertEqual((r["added"], len(r["errors"])), (2, 1))
        dckit = {"devices": [{"id": 7, "ip": "10.1.0.2", "name": "srv-renamed", "category": "Server", "locked": True},
                             {"id": 8, "ip": "10.1.0.3", "name": "ups", "category": "Power"}], "next_id": 9}
        r = monitor.import_text(json.dumps(dckit), "t")
        self.assertEqual((r["added"], r["updated"]), (1, 1))
        names = {d["ip"]: d["name"] for d in monitor.devices()}
        self.assertEqual(names["10.1.0.2"], "srv-renamed")
        self.assertIn("10.1.0.3,ups", monitor.export_csv().replace('"', ""))
        r = monitor.import_text("10.2.0.1, plain\n10.2.0.2\n", "t")
        self.assertEqual(r["added"], 2)

    def test_up_down_states(self):
        dev = monitor.add({"ip": "192.0.2.1"}, "t")
        state = lambda: next(d for d in monitor.status()["devices"] if d["id"] == dev["id"])["status"]  # noqa: E731
        monitor._apply(dev, False, None, "no answer")
        self.assertEqual(state(), "unknown", "one miss is not 'down'")
        monitor._apply(dev, False, None, "no answer")
        self.assertEqual(state(), "down")
        monitor._apply(dev, True, 1.2, "icmp")
        self.assertEqual(state(), "up")
        self.assertEqual([e["status"] for e in monitor.events() if e["id"] == dev["id"]], ["up", "down"])
        # a live TCP listener counts as up even without ping
        srv = socket.socket()
        srv.bind(("127.0.0.1", 0))
        srv.listen(1)
        try:
            up, _, method = monitor.check({"ip": "127.0.0.1", "check_ports": [srv.getsockname()[1]], "ssh_port": 22})
            self.assertTrue(up)
        finally:
            srv.close()


class WebSocketFrameTests(unittest.TestCase):
    def test_rfc6455(self):
        self.assertEqual(webssh.accept_key("dGhlIHNhbXBsZSBub25jZQ=="), "s3pPLMBiTxaQ9kYGzzhZRbK+xOo=")
        mask = b"\x37\xfa\x21\x3d"
        frame = bytes([0x81, 0x85]) + mask + bytes(c ^ mask[i % 4] for i, c in enumerate(b"Hello"))
        r = webssh.FrameReader()
        self.assertEqual(r.feed(frame[:4]), [])
        self.assertEqual(r.feed(frame[4:]), [(1, b"Hello")])
        with self.assertRaises(ValueError):
            webssh.FrameReader().feed(bytes([0x81, 0x05]) + b"Hello")     # unmasked client frame
        big = bytes([0x82, 0xFF]) + struct.pack("!Q", webssh.MAX_FRAME + 1) + mask
        with self.assertRaises(ValueError):
            webssh.FrameReader().feed(big)

    def test_ssh_command_is_locked_down(self):
        args = webssh.ssh_args("admin", "10.0.0.1", 2222)
        joined = " ".join(args)
        for opt in ("-F /dev/null", "ProxyCommand=none", "ForwardAgent=no", "ClearAllForwardings=yes",
                    "PermitLocalCommand=no", "StrictHostKeyChecking=ask"):
            self.assertIn(opt, joined)
        self.assertEqual(args[-2:], ["--", "admin@10.0.0.1"], "user@host after -- : never parsed as an option")


class SocHttpTests(ServerCase):
    CFG = {"host": "0.0.0.0", "access_token": "tok-soc-123456"}
    AUTH = {"X-Agent-Token": "tok-soc-123456"}

    def post(self, path, body):
        return self.raw("POST", path, json.dumps(body).encode(), dict(self.AUTH, **{"Content-Type": "application/json"}))

    def test_routes_need_login(self):
        for path in ("/api/soc/dashboard", "/api/soc/alerts", "/api/monitor/status", "/api/ssh/ws?device=1",
                     "/vendor/xterm.js"):
            self.assertEqual(self.raw("GET", path)[0], 401, path)
        code, page, _ = self.raw("GET", "/ssh")
        self.assertNotIn(b"xterm", page, "signed-out visitors get the login page")
        code, data, _ = self.raw("GET", "/api/soc/dashboard", headers=self.AUTH)
        self.assertEqual(code, 200, data)
        d = json.loads(data)
        self.assertIn("open_by_severity", d["soc"])
        code, page, _ = self.raw("GET", "/", headers=self.AUTH)
        for marker in (b'id="page-dashboard"', b'id="page-alerts"', b'id="page-systems"', b'data-page="systems"'):
            self.assertIn(marker, page)

    def test_alert_and_device_api(self):
        a, _ = soc.raise_alert("analysis", "x", "Test alert", "critical", entities={"users": ["bob"]})
        code, data, _ = self.raw("GET", "/api/soc/alerts?status=open", headers=self.AUTH)
        self.assertEqual(json.loads(data)["total"], 1)
        code, data, _ = self.post("/api/soc/alerts/update", {"ids": [a], "status": "in_progress", "owner": "ravi"})
        self.assertEqual((code, json.loads(data)["updated"]), (200, 1))
        code, data, _ = self.post("/api/soc/cases/create", {"title": "Case", "alert_ids": [a]})
        self.assertEqual(code, 200)
        code, data, _ = self.post("/api/soc/cases/update", {"id": json.loads(data)["id"], "status": "closed"})
        self.assertEqual(code, 400, "closing needs a closure note")
        code, data, _ = self.post("/api/monitor/device", {"ip": "-oProxyCommand=id"})
        self.assertEqual(code, 400)
        code, data, _ = self.post("/api/monitor/device", {"ip": "127.0.0.1", "name": "lab"})
        self.assertEqual(code, 200, data)
        code, data, _ = self.raw("GET", "/api/monitor/status", headers=self.AUTH)
        self.assertEqual(json.loads(data)["summary"]["total"], 1)
        code, data, r = self.raw("GET", "/vendor/xterm.js", headers=self.AUTH)
        self.assertEqual((code, r.getheader("Content-Type").split(";")[0]), (200, "application/javascript"))
        self.assertEqual(self.raw("GET", "/vendor/../agent.py", headers=self.AUTH)[0], 404)
        code, page, r = self.raw("GET", "/ssh?device=1", headers=self.AUTH)
        self.assertEqual(code, 200)
        self.assertIn("connect-src 'self' ws://", r.getheader("Content-Security-Policy"))
        self.assertNotIn(b"<script>", page, "every script carries the nonce")

    def test_websocket_guards(self):
        dev = monitor.add({"ip": "127.0.0.1", "name": "lab2"}, "t") if not monitor.get_device(1) else monitor.get_device(1)
        ws = {"Upgrade": "websocket", "Connection": "Upgrade", "Sec-WebSocket-Version": "13",
              "Sec-WebSocket-Key": base64.b64encode(os.urandom(16)).decode()}
        host = f"127.0.0.1:{self.port}"
        code, _, _ = self.raw("GET", f"/api/ssh/ws?device={dev['id']}&user=admin",
                              headers=dict(self.AUTH, Origin="http://evil.example", **ws))
        self.assertIn(code, (403, 503), "cross-site WebSocket hijacking is refused")
        code, _, _ = self.raw("GET", "/api/ssh/ws?device=999&user=admin",
                              headers=dict(self.AUTH, Origin=f"http://{host}", **ws))
        self.assertIn(code, (404, 503), "only devices in the list")
        code, _, _ = self.raw("GET", f"/api/ssh/ws?device={dev['id']}&user=-oProxyCommand%3Did",
                              headers=dict(self.AUTH, Origin=f"http://{host}", **ws))
        self.assertIn(code, (400, 503))
        audit = (config_store.DATA_DIR / "audit.log").read_text()
        if webssh.available()[0]:
            self.assertIn('"rejected"', audit)


if __name__ == "__main__":
    unittest.main()
