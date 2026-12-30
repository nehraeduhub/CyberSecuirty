"""Threat Hunting: 10,000-row results and date-and-time search to the second."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import hunt  # noqa: E402
from test_security import Isolated, ServerCase  # noqa: E402


class TimeParsing(unittest.TestCase):
    def test_formats_and_end_of_range(self):
        self.assertEqual(hunt.parse_time("2026-10-18 13:05:09"), "2026-10-18 13:05:09")
        self.assertEqual(hunt.parse_time("2026-10-18T13:05:09.250Z"), "2026-10-18 13:05:09")
        self.assertEqual(hunt.parse_time("18-10-2026 13:05"), "2026-10-18 13:05:00")
        self.assertEqual(hunt.parse_time("18/10/2026"), "2026-10-18 00:00:00")
        self.assertEqual(hunt.parse_time("2026-10-18", end=True), "2026-10-18 23:59:59")
        self.assertEqual(hunt.parse_time("18-10-2026 13:05", end=True), "2026-10-18 13:05:59")
        with self.assertRaises(hunt.HuntError):
            hunt.parse_time("yesterday-ish")


class TimeWindowSearch(Isolated):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        lines = []
        for i in range(12000):                      # one event per second from 10:00:00
            h, m, s = 10 + i // 3600, (i // 60) % 60, i % 60
            lines.append(f"2026-10-18T{h:02d}:{m:02d}:{s:02d}Z host=web01 user=u{i % 7} src_ip=10.0.0.{i % 200 + 1} "
                         f"action=allowed message=request number {i}")
        src = Path(tempfile.mkdtemp()) / "web.log"
        src.write_text("\n".join(lines) + "\n", encoding="utf-8")
        hunt.import_files([src], "time-window", "tester")

    def test_ten_thousand_rows(self):
        self.assertEqual(hunt.MAX_ROWS, 10000)
        res = hunt.query("", limit=10000)
        self.assertEqual(len(res["rows"]), 10000)
        self.assertTrue(res["truncated"])

    def test_window_to_the_second(self):
        res = hunt.query("| sort ts", "2026-10-18 10:00:05", "2026-10-18 10:00:09", limit=100)
        self.assertEqual([r["ts"][:19].replace("T", " ") for r in res["rows"]],
                         [f"2026-10-18 10:00:0{i}" for i in range(5, 10)])
        # a 'to' minute includes its whole minute
        res = hunt.query("", "2026-10-18 10:01", "2026-10-18 10:01", limit=1000)
        self.assertEqual(res["total"], 60)
        # a whole day, and a query combined with the window
        self.assertEqual(hunt.query("", "18-10-2026", "18-10-2026", limit=10, count_total=True)["total"], 12000)
        res = hunt.query("user=u3", "2026-10-18 10:00:00", "2026-10-18 10:00:59", limit=100)
        self.assertTrue(res["rows"] and all(r["user"] == "u3" for r in res["rows"]))


class CsvExport(ServerCase):
    CFG = {"monitor_enabled": False, "downloads": "off"}

    def test_admin_gets_csv_with_downloads_off(self):
        src = Path(tempfile.mkdtemp()) / "x.log"
        src.write_text("".join(f"2026-10-18T10:00:{i:02d}Z host=web02 user=bob action=allowed message=n{i}\n" for i in range(30)))
        hunt.import_files([src], "csv-test", "tester")
        code, body, hdr = self.raw("GET", "/api/hunt/export?q=host%3Dweb02&from=2026-10-18%2010:00:05&to=2026-10-18%2010:00:09")
        self.assertEqual(code, 200, body[:200])
        text = body.decode("utf-8-sig")
        self.assertEqual(len(text.strip().splitlines()), 6)            # header + 5 events
        self.assertIn("hunt-results-", hdr.getheader("Content-Disposition") or "")


if __name__ == "__main__":
    unittest.main()
