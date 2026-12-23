"""Event-level duplicate skip on import, the hunting report (JSON / Markdown / HTML / PDF) and recommendations API."""
import json
import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import hunt  # noqa: E402
import hunt_report  # noqa: E402
import report_pdf  # noqa: E402
import soc  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import Isolated  # noqa: E402

SAMPLES = ROOT / "samples"
LINES = [f"Oct 11 02:00:{i:02d} web sshd[1{i}]: Failed password for root from 203.0.113.{i} port 22 ssh2"
         for i in range(20)]


class DedupeTests(Isolated):
    def _imp(self, name, text):
        d = self.tmp / name
        d.mkdir()
        (d / f"{name}.log").write_text(text)
        return hunt.import_files([d], name, "t", cfg={"auto_hunt_on_import": False})

    def test_overlapping_files_only_add_new_events(self):
        self.before = hunt.stats()["events"]
        a = self._imp("a", "\n".join(LINES[:12]) + "\n")
        self.assertEqual((a["events"], a["duplicates"]), (12, 0))
        b = self._imp("b", "\n".join(LINES[6:20]) + "\n")      # 6 old + 8 new
        self.assertEqual((b["events"], b["duplicates"]), (8, 6))
        c = self._imp("c", "\n".join(LINES[:20]) + "\n")       # everything seen already
        self.assertEqual(c["events"], 0)
        self.assertEqual(c["duplicates"], 20)
        self.assertEqual(hunt.stats()["events"] - self.before, 20)
        # identical lines inside one log are real repeats: the n-th copy is only new once
        r = self._imp("r", (LINES[0] + "\n") * 3)
        self.assertEqual((r["events"], r["duplicates"]), (2, 1))
        r2 = self._imp("r2", (LINES[0] + "\n") * 4)
        self.assertEqual((r2["events"], r2["duplicates"]), (1, 3))

    def test_backfill_fingerprints_old_events(self):
        x = self._imp("old", "Oct 12 03:00:00 db sshd[9]: Accepted password for ops from 10.1.1.1 port 22\n")
        self.assertEqual(x["events"], 1)
        conn = sqlite3.connect(hunt.db_path())
        conn.execute("UPDATE events SET ekey=NULL")                  # as if imported by an older version
        conn.execute("DELETE FROM meta WHERE k='ekey_backfill'")
        conn.commit()
        conn.close()
        y = self._imp("new", "Oct 12 03:00:00 db sshd[9]: Accepted password for ops from 10.1.1.1 port 22\n"
                             "Oct 12 03:00:05 db sshd[9]: Accepted password for dev from 10.1.1.2 port 22\n")
        self.assertEqual((y["events"], y["duplicates"]), (1, 1))


class HuntReportTests(Isolated):
    def test_empty_store(self):
        rep = hunt_report.build()
        self.assertEqual(rep["summary"]["verdict"], "no data")
        self.assertIn("import logs", hunt_report.markdown(rep).lower())

    def test_report_all_formats(self):
        hunt.import_files(sorted(SAMPLES.glob("*.log")), "samples", "t", cfg={})
        rep = hunt_report.build(days=3650)
        self.assertGreater(rep["events"], 100)
        self.assertEqual(len(rep["packs"]), len(hunt.PACKS) - len(rep["skipped"]))
        self.assertTrue(any(p["hits"] for p in rep["packs"]))
        self.assertIn(rep["summary"]["verdict"], ("critical", "high", "medium", "low"))
        self.assertTrue(rep["coverage"]["rows"])
        self.assertIn("tools", rep["recommendations"])
        json.dumps(rep, default=str)
        md = hunt_report.markdown(rep)
        for h in ("Executive summary", "ATT&CK hunt packs", "Log coverage", "Recommendations"):
            self.assertIn(h, md)
        page = hunt_report.to_html(rep)
        self.assertIn("<h1>Threat Hunting Report</h1>", page)
        self.assertNotIn("<script", page)
        import branding
        th = branding.html_theme()
        self.assertIn(th["org"], page, "portal branding on the hunt report")
        self.assertIn(f"--navy:{th['primary']}", page)
        self.assertNotRegex(page, r'(src|href)="https?://', "nothing is loaded from the internet")
        if report_pdf.AVAILABLE:
            body, ctype, name = hunt_report.render(rep, "pdf")
            self.assertTrue(body.startswith(b"%PDF"))
            self.assertTrue(name.endswith(".pdf"))


class HuntReportHttpTests(ServerCase):
    CFG = {"downloads": "on", "host": "0.0.0.0", "access_token": "tok-rep-123456"}
    AUTH = {"X-Agent-Token": "tok-rep-123456"}

    def test_report_and_recommend_routes(self):
        self.assertEqual(self.raw("GET", "/api/soc/hunt-report")[0], 401)
        soc.raise_alert("ioc", "ioc:ip", "Known-bad IP 203.0.113.7", "high", entities={"ips": ["203.0.113.7"]})
        code, data, _ = self.raw("GET", "/api/soc/recommend", headers=self.AUTH)
        self.assertEqual(code, 200, data)
        rec = json.loads(data)
        self.assertIn("203.0.113.7", rec["artefacts"]["blocklist"]["ips"])
        self.assertIn("markdown", rec)
        code, data, _ = self.raw("GET", "/api/soc/hunt-report?format=json", headers=self.AUTH)
        self.assertEqual(code, 200, data)
        self.assertIn("summary", json.loads(data))
        code, data, hdr = self.raw("GET", "/api/soc/hunt-report?format=md", headers=self.AUTH)
        self.assertEqual(code, 200)
        self.assertIn("attachment", hdr.getheader("Content-Disposition") or "")
        self.assertEqual(self.raw("GET", "/api/soc/hunt-report?format=exe", headers=self.AUTH)[0], 400)


if __name__ == "__main__":
    unittest.main()
