"""Systems Monitor remote access: RDP for Windows devices (a .rdp file), SSH only where it applies."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import monitor  # noqa: E402
import netscan  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import Isolated  # noqa: E402


class AccessTests(Isolated):
    def test_auto_access(self):
        a = monitor.access_of
        self.assertEqual(a({"role": "Domain controller"}), "rdp", "Windows roles skip SSH")
        self.assertEqual(a({"category": "Workstation"}), "rdp")
        self.assertEqual(a({"name": "HR-PC07"}), "rdp")
        self.assertEqual(a({"role": "Web server", "check_ports": [443]}), "ssh")
        self.assertEqual(a({"category": "Firewall"}), "ssh")
        self.assertEqual(a({"role": "App server", "check_ports": [3389]}), "rdp")
        self.assertEqual(a({"role": "App server", "check_ports": [3389, 22]}), "both")
        self.assertEqual(a({"role": "Domain controller", "access": "none"}), "none", "an explicit choice wins")
        self.assertEqual(netscan._access_from_ports([3389, 445]), "rdp")
        self.assertEqual(netscan._access_from_ports([22, 3389]), "both")
        self.assertEqual(netscan._access_from_ports([443]), "auto")

    def test_clean_and_import_keep_choice(self):
        d = monitor.add({"ip": "10.9.0.5", "name": "DC-01", "role": "Domain controller", "access": "RDP",
                         "rdp_user": "CORP\\admin", "rdp_port": "3390"}, "t")
        self.assertEqual((d["access"], d["rdp_user"], d["rdp_port"]), ("rdp", "CORP\\admin", 3390))
        with self.assertRaises(ValueError):
            monitor.add({"ip": "10.9.0.6", "rdp_user": "bad;user"}, "t")
        monitor.import_text("ip,name,location\n10.9.0.5,DC-01,Rack A\n", "t")
        d = monitor.get_device(d["id"])
        self.assertEqual((d["access"], d["rdp_port"], d["location"]), ("rdp", 3390, "Rack A"),
                         "a CSV without the column keeps the access choice")
        monitor.delete([d["id"]], "t")

    def test_rdp_file(self):
        body = monitor.rdp_file({"ip": "10.9.0.5", "name": "DC-01", "rdp_user": "CORP\\admin", "rdp_port": 3390},
                                {"rdp_clipboard": False})
        self.assertTrue(body.startswith(b"\xff\xfe"))
        t = body[2:].decode("utf-16-le")
        self.assertIn("full address:s:10.9.0.5:3390\r\n", t)
        self.assertIn("username:s:CORP\\admin", t)
        self.assertIn("prompt for credentials:i:1", t)
        self.assertIn("drivestoredirect:s:\r\n", t, "no drives are shared with the remote host")
        self.assertIn("redirectclipboard:i:0", t)
        self.assertNotIn("password", t.lower())


class HttpTests(ServerCase):
    CFG = {"downloads": "on", "host": "0.0.0.0", "access_token": "tok-rdp-1234567", "monitor_enabled": False}
    AUTH = {"X-Agent-Token": "tok-rdp-1234567"}

    def test_routes(self):
        import socket
        sk = socket.socket()
        sk.bind(("127.0.0.1", 0))
        closed = sk.getsockname()[1]
        sk.close()
        win = monitor.add({"ip": "127.0.0.1", "name": "WIN-SRV", "role": "Domain controller", "rdp_port": str(closed)}, "t")
        lin = monitor.add({"ip": "127.0.0.2", "name": "web-01", "role": "Web server"}, "t")
        self.assertEqual(self.raw("GET", f"/api/monitor/rdp?id={win['id']}")[0], 401)
        code, body, resp = self.raw("GET", f"/api/monitor/rdp?id={win['id']}", headers=self.AUTH)
        self.assertEqual(code, 200)
        self.assertEqual(resp.getheader("Content-Type"), "application/x-rdp")
        self.assertIn('filename="WIN-SRV.rdp"', resp.getheader("Content-Disposition"))
        self.assertIn(f"full address:s:127.0.0.1:{closed}", body[2:].decode("utf-16-le"))
        code, data, _ = self.raw("GET", f"/api/monitor/rdp/check?id={win['id']}", headers=self.AUTH)
        self.assertEqual((code, json.loads(data)["open"]), (200, False))
        self.assertEqual(self.raw("GET", f"/api/monitor/rdp?id={lin['id']}", headers=self.AUTH)[0], 403,
                         "no RDP for a Linux web server")
        self.assertEqual(self.raw("GET", "/api/monitor/rdp?id=999", headers=self.AUTH)[0], 404)
        st = json.loads(self.raw("GET", "/api/monitor/status", headers=self.AUTH)[1])
        remote = {d["name"]: d["remote"] for d in st["devices"]}
        self.assertEqual(remote, {"WIN-SRV": "rdp", "web-01": "ssh"})
        self.assertTrue(st["rdp"]["enabled"])
        hdr = dict(self.AUTH, Upgrade="websocket", Connection="Upgrade", **{"Sec-WebSocket-Key": "dGhlIHNhbXBsZSBub25jZQ==",
                                                                           "Sec-WebSocket-Version": "13",
                                                                           "Origin": f"http://127.0.0.1:{self.port}"})
        code, data, _ = self.raw("GET", f"/api/ssh/ws?device={win['id']}&user=admin", headers=hdr)
        if code != 503:                              # 503 = no ssh client on this machine
            self.assertEqual(code, 403)
            self.assertIn("SSH is not enabled", json.loads(data)["error"])
        monitor.delete([win["id"], lin["id"]], "t")


if __name__ == "__main__":
    unittest.main()
