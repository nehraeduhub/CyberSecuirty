"""Reports hub, attack map, direct RDP launch, the new hunt packs and the C2 playbook."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import attack_map  # noqa: E402
import hunt  # noqa: E402
import monitor  # noqa: E402
import reports_hub  # noqa: E402
from test_security import ServerCase  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


class UnitTests(unittest.TestCase):
    def test_attack_map_order_and_gaps(self):
        m = attack_map.build([{"id": "T1071.001", "name": "Web Protocols", "tactic": "Command and Control"},
                              {"id": "T1566", "name": "Phishing", "tactic": "Initial Access", "count": 2},
                              {"id": "T1566", "name": "Phishing", "tactic": "Initial Access"}])
        self.assertEqual(m["path"], ["Initial Access", "Command and Control"])
        self.assertIn("Exfiltration", m["not_established"])
        self.assertNotIn("Initial Access", m["not_established"])
        ia = next(t for t in m["tactics"] if t["tactic"] == "Initial Access")
        self.assertEqual((ia["step"], ia["techniques"][0]["count"]), (1, 3))
        self.assertFalse(next(t for t in m["tactics"] if t["tactic"] == "Execution")["seen"])
        with self.assertRaises(ValueError):
            attack_map.load("nope", "1")
        with self.assertRaises(ValueError):
            attack_map.load("build", "../1")

    def test_report_keys(self):
        self.assertEqual(reports_hub.check_key("build:12"), "build:12")
        for bad in ("build:../x", "x:1", "case:", "case:1;drop", ""):
            with self.assertRaises(ValueError):
                reports_hub.check_key(bad)

    def test_extractive_answer_picks_relevant_sentence(self):
        text = ("The office moved in 2019. The workstation was a member of the CORP domain throughout the attack. "
                "Lunch is served at noon.")
        a = reports_hub._best_sentences("Was the system a domain member during the attack?", [text])
        self.assertIn("member of the CORP domain", a)
        self.assertNotIn("Lunch", a)
        self.assertEqual(reports_hub._best_sentences("Did data leave?", ["Nothing relevant here at all."]), "")

    def test_new_hunt_packs_compile(self):
        ids = {p["id"] for p in hunt.PACKS}
        for pid in ("HP-T1102-FB", "HP-T1036-ONEDRIVE", "HP-T1053-MASQ", "HP-T1204-LURE", "HP-T1539",
                    "HP-T1105-STAGE", "HP-NETLOGON-5719", "HP-T1071-RARE"):
            self.assertIn(pid, ids)
            hunt.compile_query([p for p in hunt.PACKS if p["id"] == pid][0]["query"])

    def test_c2_playbook_is_generic(self):
        t = (ROOT / "knowledge" / "c2-compromise-playbook.md").read_text(encoding="utf-8")
        self.assertIn("NETLOGON 5719", t)
        self.assertIn("HP-T1102-FB", t)
        import re
        # generic only: no real IP addresses (documentation ranges are allowed) and no case reference numbers
        for ip in re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", t):
            self.assertTrue(ip.startswith(("192.0.2.", "198.51.100.", "203.0.113.", "10.", "127.")), ip)
        self.assertIsNone(re.search(r"CERT-?In-?\d{5,}", t))

    def test_mstsc_launch_rules(self):
        dev = {"ip": "10.0.0.5", "rdp_port": 3389}
        with mock.patch("os.name", "posix"):
            self.assertEqual(monitor.launch_mstsc(dev, "127.0.0.1", {})[0], False)
        with mock.patch("os.name", "nt"):
            ok, why = monitor.launch_mstsc(dev, "192.168.1.20", {})
            self.assertFalse(ok)
            self.assertIn("another computer", why)
            self.assertFalse(monitor.launch_mstsc(dev, "127.0.0.1", {"rdp_direct_launch": False})[0])
            self.assertFalse(monitor.launch_mstsc({"ip": "10.0.0.5 & calc"}, "127.0.0.1", {})[0])
            with mock.patch("os.path.exists", return_value=True), mock.patch("subprocess.Popen") as po:
                ok, why = monitor.launch_mstsc({"ip": "10.0.0.5", "rdp_port": 3390}, "127.0.0.1", {})
                self.assertTrue(ok)
                args = po.call_args[0][0]
                self.assertTrue(args[0].lower().endswith("mstsc.exe"))
                self.assertEqual(args[1], "/v:10.0.0.5:3390")
                self.assertNotIn("shell", po.call_args[1])


class ApiTests(ServerCase):
    CFG = {"monitor_enabled": False, "auto_hunt_on_import": False}

    def test_hub_and_attackmap_api(self):
        code, data, _ = self.raw("GET", "/api/reports/hub")
        self.assertEqual(code, 200, data)
        d = json.loads(data)
        self.assertEqual(len(d["questions"]), len(reports_hub.STANDARD_QUESTIONS))
        self.assertIsInstance(d["inventory"], list)
        self.assertEqual(self.raw("GET", "/api/attackmap?kind=bad&id=1")[0], 400)
        self.assertEqual(self.raw("GET", "/api/attackmap?kind=build&id=99999")[0], 404)
        self.assertEqual(self.raw("GET", "/api/attackmap/sources")[0], 200)
        body = json.dumps({"key": "nope:1"}).encode()
        self.assertEqual(self.raw("POST", "/api/reports/questions", body, {"Content-Type": "application/json"})[0], 400)
        self.assertEqual(self.raw("POST", "/api/reports/ask", body, {"Content-Type": "application/json"})[0], 400)

    def test_rdp_open_needs_a_monitored_device(self):
        body = json.dumps({"id": 987654}).encode()
        code, data, _ = self.raw("POST", "/api/monitor/rdp/open", body, {"Content-Type": "application/json"})
        self.assertEqual(code, 404, data)


if __name__ == "__main__":
    unittest.main()
