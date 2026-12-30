"""Portal memory: the AI can search and cite every portal record (SOC cases, alerts, assessments, trust, guide)."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import library  # noqa: E402
import portal_memory  # noqa: E402
import soc  # noqa: E402
import trust  # noqa: E402
import vapt_api  # noqa: E402
from test_security import ServerCase  # noqa: E402

HJ = {"Content-Type": "application/json"}


class PortalMemoryTests(ServerCase):
    CFG = {"monitor_enabled": False}

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        aid, _ = soc.raise_alert("analysis", "R-BRUTE", "Brute force then success on jumphost-07", "high", technique="T1110",
                                 tactic="Credential Access", entities={"users": ["svc_backup"], "ips": ["203.0.113.55"],
                                                                     "hosts": ["jumphost-07"]})
        cls.cid = soc.create_case("RDP compromise of jumphost-07", "tester", "critical", "alice",
                                   "Attacker logged in as svc_backup after a password spray.", [aid])
        job = {"id": "abcdef123456", "kind": "scan", "mode": "va", "target": "http://intranet-portal.local/", "status": "done",
               "created": "2026-12-20 10:00:00", "finished": "2026-12-20 10:05:00", "actor": "tester",
               "result": {"risk_rating": "High", "risk_score": 71, "security_grade": "D", "severity_counts": {"high": 1},
                          "findings": [{"title": "Outdated Apache Struts with RCE", "severity": "high", "category": "Components",
                                        "cwe": "CWE-1104", "cvss_score": 9.8, "description": "Struts 2.3 detected.",
                                        "recommendation": "Upgrade Struts to a supported release.", "evidence": "Server: Struts"}]}}
        (vapt_api._dir() / "abcdef123456.json").write_text(json.dumps(job), encoding="utf-8")
        inv = trust.Inventory.load()
        trust.upsert(inv, "trusted_networks", {"id": "lan-hq", "name": "HQ LAN", "cidr": "10.40.0.0/16", "enabled": True}, "tester")
        library.sync(force=True)

    def test_portal_records_are_searchable(self):
        srcs = {d["key"]: d for d in library.list_docs()}
        self.assertIn(f"soc:case:{self.cid}", srcs)
        self.assertIn("soc:alerts", srcs)
        self.assertIn("vapt:abcdef123456", srcs)
        self.assertIn("portal:trust", srcs)
        self.assertIn("builtin:portal-guide", srcs)
        self.assertEqual(srcs["builtin:portal-guide"]["category"], "portal")
        hit = library.search("jumphost-07 svc_backup", 5)
        self.assertTrue(any(h["key"].startswith("soc:") for h in hit))
        hit = library.search("Struts upgrade", 3)
        self.assertEqual(hit[0]["key"], "vapt:abcdef123456")
        hit = library.search("10.40.0.0/16 trusted", 3)
        self.assertTrue(any(h["key"] == "portal:trust" for h in hit))
        self.assertIn("never", portal_memory.trust_text().lower())
        hit = library.search("which portal tab shows the compromised systems inventory", 3)
        self.assertIn("builtin:portal-guide", [h["key"] for h in hit])

    def test_changes_are_reindexed(self):
        soc.update_case(self.cid, "tester", note="Firewall rule removed; svc_backup password reset.")
        library.sync(force=True)
        hit = library.search("svc_backup password reset firewall", 3)
        self.assertTrue(any(h["key"] == f"soc:case:{self.cid}" for h in hit))

    def test_snapshot_and_chat(self):
        snap = portal_memory.snapshot()
        self.assertIn("Alert Queue", snap)
        self.assertIn("RDP compromise of jumphost-07", snap)
        self.assertIn("intranet-portal.local", snap)
        # without an AI engine the chat still answers from portal memory, with sources
        body = json.dumps({"messages": [{"role": "user", "content": "Which account was used on jumphost-07?"}],
                           "use_context": False}).encode()
        code, out, _ = self.raw("POST", "/api/chat", body, HJ)
        self.assertEqual(code, 200)
        self.assertIn(b"svc_backup", out)
        self.assertIn(b"SOC case", out)


if __name__ == "__main__":
    unittest.main()
