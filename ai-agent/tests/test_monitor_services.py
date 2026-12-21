"""Systems Monitor: open services per machine, custom names and the Windows RDP launcher (tgrdp://)."""
import json
import socket
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import monitor  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import Isolated  # noqa: E402


def listener():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(8)
    return s, s.getsockname()[1]


class ServiceTests(Isolated):
    def setUp(self):
        super().setUp()
        monitor._svc.clear()
        monitor._svc_loaded["v"] = False

    def test_label_field(self):
        d = monitor.add({"ip": "10.9.1.5", "name": "web01", "label": "  Main Web Server  ", "role": "Web server"}, "t")
        self.assertEqual(d["label"], "Main Web Server")
        self.assertEqual(monitor.add({"ip": "10.9.1.6", "label": "x" * 300}, "t")["label"], "x" * 120)
        monitor.import_text("ip,name,label\n10.9.1.7,app01,Payroll App\n", "t")
        self.assertIn("Payroll App", [x["label"] for x in monitor.devices()])
        self.assertIn("label", monitor.export_csv().splitlines()[0].split(","))

    def test_record_new_and_gone(self):
        r = monitor.record_services(9001, [445, 3389])
        self.assertEqual((r["open"], r["new"], r["gone"]), ([445, 3389], [], []), "the first scan is a baseline")
        r = monitor.record_services(9001, [3389, 5985])
        self.assertEqual((r["new"], r["gone"]), ([5985], [445]))
        monitor._svc.clear()
        monitor._svc_loaded["v"] = False
        self.assertEqual(monitor._svc_load() or monitor._svc[9001]["open"], [3389, 5985], "saved to disk")
        self.assertEqual(monitor.service_name(3389), "RDP")
        self.assertTrue(monitor.service_name(65000))

    def test_scan_detects_open_and_closed(self):
        s, port = listener()
        dev = monitor.add({"ip": "127.0.0.1", "name": "local", "label": "Local box", "check_ports": str(port)}, "t")
        try:
            rec = monitor.scan_services(dev, timeout=0.5)
            self.assertIn(port, rec["open"])
        finally:
            s.close()
        rec = monitor.scan_services(dev, timeout=0.5)
        self.assertNotIn(port, rec["open"])
        self.assertIn(port, rec["gone"])
        ev = [e for e in monitor.events() if e["status"] == "services"]
        self.assertTrue(ev)
        self.assertEqual(ev[0]["name"], "Local box", "events show the custom name")
        self.assertIn(port, [p["port"] for p in ev[0]["detail"]["closed"]])
        row = [x for x in monitor.status()["devices"] if x["id"] == dev["id"]][0]
        self.assertNotIn(port, [p["port"] for p in row["services"]])
        self.assertTrue(row["services_ts"])

    def test_nothing_answered_keeps_list(self):
        monitor.record_services(9002, [22])
        dev = {"id": 9002, "ip": "192.0.2.1", "check_ports": []}
        import netscan
        old = netscan._port
        netscan._port = lambda h, p, t: None
        try:
            self.assertIsNone(monitor.scan_services(dev, timeout=0.1))
        finally:
            netscan._port = old
        self.assertEqual(monitor._svc[9002]["open"], [22], "a down host does not wipe the last known services")


class LauncherTests(unittest.TestCase):
    def test_uri(self):
        self.assertEqual(monitor.rdp_uri({"ip": "10.1.2.3"}), "tgrdp://10.1.2.3/")
        self.assertEqual(monitor.rdp_uri({"ip": "10.1.2.3", "rdp_port": 3390, "rdp_user": "CORP\\admin"}),
                         "tgrdp://10.1.2.3:3390/?user=CORP%5Cadmin")
        self.assertEqual(monitor.rdp_uri({"ip": "fe80::1"}), "tgrdp://[fe80::1]/")

    def test_installer(self):
        body = monitor.rdp_launcher_cmd("Acme <SOC>").decode("utf-8")
        self.assertTrue(body.startswith("@echo off\r\n"))
        self.assertIn("HKCU:\\Software\\Classes\\tgrdp", body, "per-user install, no admin")
        self.assertNotIn("HKLM", body)
        self.assertIn("mstsc.exe", body)
        self.assertIn("prompt for credentials:i:1", body)
        self.assertIn("drivestoredirect:s:", body)
        self.assertIn("/uninstall", body)
        self.assertIn("URL:Acme SOC RDP launcher", body, "organisation name is sanitised")
        self.assertNotIn("password 51:b:", body.lower(), "no saved password in the .rdp it writes")
        self.assertEqual(body.count("#PS-START"), 1, "the marker appears once so the PowerShell part is found")
        self.assertNotIn("Invoke-Expression $Uri", body, "the URL is never run as code")


class HttpTests(ServerCase):
    CFG = {"host": "0.0.0.0", "access_token": "tok-svc-1234567", "monitor_enabled": False}
    AUTH = {"X-Agent-Token": "tok-svc-1234567"}
    HJ = dict(AUTH, **{"Content-Type": "application/json"})

    @staticmethod
    def js(o):
        return json.dumps(o).encode()

    def test_routes(self):
        s, port = listener()
        try:
            dev = monitor.add({"ip": "127.0.0.1", "name": "WIN-SRV", "label": "Domain Controller 1",
                               "role": "Domain controller", "check_ports": str(port)}, "t")
            self.assertIn(self.raw("POST", "/api/monitor/services", self.js({"id": dev["id"]}), {"Content-Type": "application/json"})[0], (401, 403))
            code, data, _ = self.raw("POST", "/api/monitor/services", self.js({"id": dev["id"]}), self.HJ)
            self.assertEqual(code, 200)
            j = json.loads(data)
            self.assertTrue(j["answered"])
            self.assertIn(port, [p["port"] for p in j["open"]])
            self.assertEqual(self.raw("POST", "/api/monitor/services", self.js({"id": "nope"}), self.HJ)[0], 404)
            st = json.loads(self.raw("GET", "/api/monitor/status", headers=self.AUTH)[1])
            row = [x for x in st["devices"] if x["id"] == dev["id"]][0]
            self.assertEqual(row["label"], "Domain Controller 1")
            self.assertIn(port, [p["port"] for p in row["services"]])
            self.assertIn("services_busy", st)
        finally:
            s.close()
        code, data, _ = self.raw("GET", f"/api/monitor/rdp/check?id={dev['id']}", headers=self.AUTH)
        self.assertEqual(json.loads(data)["uri"], "tgrdp://127.0.0.1/")
        self.assertEqual(self.raw("GET", "/api/monitor/rdp/launcher")[0], 401)
        code, body, resp = self.raw("GET", "/api/monitor/rdp/launcher", headers=self.AUTH)
        self.assertEqual(code, 200)
        self.assertIn("RDP-Launcher-Install.cmd", resp.getheader("Content-Disposition"))
        self.assertTrue(body.startswith(b"@echo off"))
        monitor.delete([dev["id"]], "t")


if __name__ == "__main__":
    unittest.main()
