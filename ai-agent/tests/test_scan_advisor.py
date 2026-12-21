"""Trusted-network discovery scan, device roles, hunt advisor after Log Analysis, stale-server detection."""
import json
import socket
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import agent  # noqa: E402
import hunt  # noqa: E402
import hunt_advisor  # noqa: E402
import monitor  # noqa: E402
import netscan  # noqa: E402
import trust  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import Isolated, analyse_samples  # noqa: E402


class AdvisorTests(Isolated):
    def test_samples_need_an_urgent_hunt(self):
        a = hunt_advisor.advise(analyse_samples())
        self.assertEqual(a["priority"], "Urgent")
        self.assertTrue(a["needed"])
        kinds = [s["kind"] for s in a["steps"]]
        self.assertEqual(kinds[0], "scope", "scope the attacker first")
        self.assertIn("confirm", kinds)
        self.assertIn("next", kinds)
        ids = {p["id"] for p in hunt.PACKS}
        for s in a["steps"]:
            if s["query"]:
                hunt.compile_query(s["query"])          # every suggested query runs
            elif s["pack"] != "@retro":
                self.assertIn(s["pack"], ids)

    def test_quiet_logs_need_no_hunt(self):
        a = hunt_advisor.advise({"findings": [], "iocs": {}})
        self.assertEqual(a["priority"], "Not needed")
        self.assertEqual(a["steps"], [])

    def test_private_addresses_are_not_scoped_as_attackers(self):
        f = {"severity": "high", "confidence": 80, "mitre_list": ["T1110.001"], "ips": ["10.1.1.5", "198.51.100.7"],
             "users": [], "hosts": [], "title": "Brute force"}
        a = hunt_advisor.advise({"findings": [f], "iocs": {}})
        scoped = [s["query"] for s in a["steps"] if s["kind"] == "scope"]
        self.assertTrue(any("198.51.100.7" in q for q in scoped))
        self.assertFalse(any("10.1.1.5" in q for q in scoped))
        self.assertTrue(any(s["technique"].startswith("T1078") for s in a["steps"] if s["kind"] == "next"))


class ScanTests(Isolated):
    def test_plan_only_inside_trusted_networks(self):
        with self.assertRaisesRegex(ValueError, "No Trusted Networks"):
            netscan.plan([], trust.Inventory({}))
        inv = trust.Inventory({"trusted_networks": [{"cidr": "10.20.0.0/16", "name": "HQ", "enabled": True}]})
        nets, hosts = netscan.plan(["10.20.5.0/24"], inv)
        self.assertEqual(len(hosts), 254)
        with self.assertRaisesRegex(ValueError, "not inside your Trusted Networks"):
            netscan.plan(["8.8.8.0/24"], inv)
        with self.assertRaisesRegex(ValueError, "limit"):
            netscan.plan(["10.20.0.0/16"], inv)

    def test_roles(self):
        self.assertEqual(netscan.guess_role([88, 389, 445]), "Domain controller")
        self.assertEqual(netscan.guess_role([3306, 22]), "DB server")
        self.assertEqual(netscan.guess_role([80, 443]), "Web server")
        self.assertEqual(netscan.guess_role([8080]), "App server")
        self.assertEqual(netscan.guess_role([22], "core-fw-01"), "Firewall")
        self.assertEqual(netscan.category_for("Web server"), "Server")
        self.assertEqual(netscan.category_for("Switch"), "Switch")

    def test_scan_and_add_to_monitor(self):
        trust.Inventory({"trusted_networks": [{"cidr": "127.0.0.0/30", "name": "lab", "enabled": True}]}).save("t", "test")
        srv = socket.socket()
        srv.bind(("127.0.0.1", 0))
        srv.listen()
        port = srv.getsockname()[1]
        saved = dict(netscan.PORTS)
        netscan.PORTS.clear()
        netscan.PORTS.update({port: "test-web", 9: "discard"})
        try:
            netscan.start(["127.0.0.1/32"], "analyst", {"netscan_workers": 4})
            for _ in range(100):
                st = netscan.status()
                if st["status"] != "running":
                    break
                time.sleep(0.1)
        finally:
            netscan.PORTS.clear()
            netscan.PORTS.update(saved)
            srv.close()
        self.assertEqual(st["status"], "done")
        self.assertEqual(len(st["found"]), 1)
        self.assertIn(port, st["found"][0]["ports"])
        r = netscan.add_found([{"ip": "127.0.0.1", "name": "WEB-SRV-01", "role": "Web server", "ports": [port],
                                "critical": True}], "analyst")
        self.assertEqual(r["added"], 1)
        d = monitor.devices()[0]
        self.assertEqual((d["name"], d["role"], d["category"], d["critical"]), ("WEB-SRV-01", "Web server", "Server", True))
        self.assertTrue(netscan.status()["found"][0]["in_monitor"])
        self.assertEqual(netscan.add_found([{"ip": "127.0.0.1", "name": "x", "role": "Other"}], "a")["added"], 0)


class HttpTests(ServerCase):
    CFG = {"host": "0.0.0.0", "access_token": "tok-scan-123456", "monitor_enabled": False}
    AUTH = {"X-Agent-Token": "tok-scan-123456"}

    def test_routes_and_build_marker(self):
        post = lambda p, b: self.raw("POST", p, json.dumps(b).encode(), dict(self.AUTH, **{"Content-Type": "application/json"}))
        self.assertEqual(self.raw("GET", "/api/monitor/scan")[0], 401)
        code, data, _ = self.raw("GET", "/api/monitor/scan", headers=self.AUTH)
        self.assertEqual(code, 200)
        self.assertIn("Web server", json.loads(data)["roles"])
        code, data, _ = post("/api/monitor/scan", {"networks": ["8.8.8.0/24"]})
        self.assertEqual(code, 400)
        code, data, _ = self.raw("GET", "/api/status", headers=self.AUTH)
        self.assertEqual(json.loads(data)["ui_build"], agent.UI_BUILD)
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn(f'const UI_BUILD = "{agent.UI_BUILD}"', page, "page and server builds must match")


class FinishTests(Isolated):
    def test_analysis_gets_hunt_advice_and_feeds_the_hunt_store(self):
        cfg = dict(agent.DEFAULTS, history_enabled=True, store_logs=True)
        res = analyse_samples()
        import tempfile
        d = Path(tempfile.mkdtemp())
        p = d / "auth.log"
        p.write_text("2026-01-12T10:00:00Z host sshd[1]: Failed password for root from 203.0.113.9 port 22\n" * 30)
        out = agent.finish(cfg, res, "upload", "test upload", [(p, p.name)], actor="t")
        adv = out["hunt_advice"]
        self.assertEqual(adv["priority"], "Urgent")
        self.assertIn("import", adv)
        for _ in range(200):
            j = hunt.job(adv["import"]["job"])
            if j and j["status"] != "running":
                break
            time.sleep(0.1)
        self.assertEqual(j["status"], "done", j)


if __name__ == "__main__":
    unittest.main()
