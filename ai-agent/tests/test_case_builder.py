"""Case Builder: evidence -> background build -> case study + forensic report (+ OCR, compromise guide)."""
import io
import json
import shutil
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import case_builder  # noqa: E402
import case_intel  # noqa: E402
import compromise_guide  # noqa: E402
import ocr  # noqa: E402
import domain_fixtures  # noqa: E402
from test_case_intel import APT_HTML  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import Isolated, SIEM  # noqa: E402

AUDIT = """WinAudit report
Computer Name: FIN-PC07
Domain: CORP.EXAMPLE.IN
Operating System: Microsoft Windows 10 Pro
Version: 10.0.19045
Manufacturer: Example Corp
Windows Firewall: Disabled
Account lockout threshold: Never
Guest account: Active
Installed: Microsoft Office 2013
TCP 0.0.0.0:3389 LISTENING
TCP 0.0.0.0:445 LISTENING
"""

EML = b"""From: "HR" <hr@evil-c2.example-bad.net>
To: user@corp.example.in
Subject: Salary revision
Date: Mon, 12 Jan 2026 09:15:00 +0530
Message-ID: <x1@evil-c2.example-bad.net>
Content-Type: text/plain

Open the attached invoice.pdf.exe from hxxp://198.51.100.23/payload.zip
"""

LLM_TEXT = ("The evidence shows a phishing lure followed by credential theft on the affected workstation. "
            "The attacker also used 8.8.4.4 as a hidden relay. "
            "Event logs confirm repeated failed logons before a successful logon on the affected system.")


class _LLM(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        b = json.dumps({"data": [{"id": "fake-analyst"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for w in LLM_TEXT.split(" "):
            self.wfile.write(b"data: " + json.dumps({"choices": [{"delta": {"content": w + " "}}]}).encode() + b"\n\n")
        self.wfile.write(b"data: [DONE]\n\n")


def _add(bid, path, name=None):
    data = Path(path).read_bytes()
    return case_builder.add_evidence(bid, name or Path(path).name, io.BytesIO(data), len(data), 1 << 30)


class UnitTests(unittest.TestCase):
    def setUp(self):
        self.d = Path(__file__).resolve().parent / f"_cb_{id(self)}"
        self.d.mkdir()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_classify(self):
        def f(name, data):
            p = self.d / name
            p.write_bytes(data)
            return case_builder.classify(p, name)
        self.assertEqual(f("Security.evtx", b"ElfFile\x00"), "evtx")
        self.assertEqual(f("pc-mem.raw", b"\x00" * 64), "memory")
        self.assertEqual(f("disk.E01", b"EVF\x09"), "disk")
        self.assertEqual(f("shot.png", b"\x89PNG"), "image")
        self.assertEqual(f("mail.eml", EML), "email")
        self.assertEqual(f("r.pdf", b"%PDF-1.4"), "document")
        self.assertEqual(f("audit.txt", AUDIT.encode()), "document")
        self.assertEqual(f("fw.txt", b"2026-01-12T10:00:00Z fw allow src=1.2.3.4 dst=5.6.7.8 dport=443\n" * 5), "log")

    def test_parse_audit(self):
        a = case_builder.parse_audit(AUDIT)
        self.assertEqual(a["system"], "FIN-PC07")
        self.assertIn("CORP.EXAMPLE.IN", a["domain"])
        ids = {x["id"] for x in a["findings"]}
        self.assertIn("audit_eol", ids)
        self.assertIn("audit_ports", ids)
        self.assertTrue(any("firewall" in x["finding"].lower() for x in a["findings"]), a["findings"])
        self.assertEqual(a["ports"], [445, 3389])

    def test_parse_email(self):
        e = case_builder.parse_email(EML)
        self.assertIn("Salary", json.dumps(e, default=str))

    def test_scan_image(self):
        p = self.d / "m.raw"
        p.write_bytes(b"\x00" * 5000 + b"Evil-C2.example-bad.net" + b"\x00" * 100 + "203.0.113.66".encode("utf-16-le") + b"\x00" * 10)
        hits, n = case_builder.scan_image(p, ["evil-c2.example-bad.net", "203.0.113.66", "absent.example"], 1 << 30)
        self.assertEqual(n, p.stat().st_size)
        self.assertEqual(hits["evil-c2.example-bad.net"]["offsets"], [5000])
        self.assertEqual(hits["203.0.113.66"]["encodings"], ["utf-16"])
        self.assertNotIn("absent.example", hits)

    def test_check_text(self):
        facts = "host FIN-PC07 contacted 203.0.113.66 (T1566) in 2026"
        text, dropped = case_builder.check_text(
            "Sure: FIN-PC07 contacted 203.0.113.66 in 2026. It also used 8.8.4.4. T1059 was used. Plain sentence.", facts)
        self.assertEqual(dropped, 2)
        self.assertIn("203.0.113.66", text)
        self.assertNotIn("8.8.4.4", text)
        self.assertNotIn("T1059", text)

    def test_guide_and_gaps(self):
        g = compromise_guide.guide()
        self.assertTrue(g["golden_rules"] and g["platforms"] and g["analysis"])
        for plat in g["platforms"]:
            for it in plat["items"]:
                self.assertIn(it["priority"], ("P1", "P2", "P3"))
        tags = compromise_guide.tags_for("FIN-PC07-mem.raw", "memory")
        self.assertIn("mem_image", tags)
        gaps = compromise_guide.gap_analysis([{"name": "FIN-PC07-mem.raw", "tags": tags}])
        win = next(p for p in gaps if p["platform"] == "windows")
        self.assertTrue(any(i["provided"] for i in win["items"]))
        self.assertTrue(any(not i["provided"] and i["how"] for i in win["items"]))
        self.assertIn("# ", compromise_guide.markdown())


@unittest.skipUnless(ocr.tesseract_path(), "tesseract is not installed")
class OcrTests(unittest.TestCase):
    def _png(self, text):
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGB", (1400, 220), "white")
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", 44)
        except OSError:
            font = ImageFont.load_default()
        ImageDraw.Draw(img).text((30, 70), text, fill="black", font=font)
        buf = io.BytesIO()
        img.save(buf, "PNG")
        return buf.getvalue(), img

    def test_image_and_scanned_pdf(self):
        line = "LockBit ransomware encrypted the server"
        png, img = self._png(line)
        text, _, kind, method = case_intel.to_text(png, "shot.png", {"ocr_enabled": True})
        self.assertIn("lockbit", text.lower())
        self.assertIn("ocr", method.lower())
        buf = io.BytesIO()
        img.save(buf, "PDF")
        text, _, kind, method = case_intel.to_text(buf.getvalue(), "scan.pdf", {"ocr_enabled": True})
        self.assertEqual(kind, "pdf")
        self.assertIn("ransomware", text.lower())
        with self.assertRaises(ValueError):
            case_intel.to_text(buf.getvalue(), "scan.pdf", {"ocr_enabled": False})


class BuildTests(Isolated):
    def _evidence(self, bid):
        ev = self.tmp / f"ev{bid}"
        ev.mkdir()
        for p in domain_fixtures.write_all(ev):
            _add(bid, p)
        for p in sorted(SIEM.glob("*"))[:3]:
            _add(bid, p)
        for name, data in (("winaudit.txt", AUDIT.encode()), ("lure.eml", EML), ("cert-report.html", APT_HTML.encode()),
                           ("FIN-PC07-mem.raw", b"\x00" * 4096 + b"evil-c2.example-bad.net" + b"\x00" * 4096)):
            (ev / name).write_bytes(data)
            _add(bid, ev / name)

    def test_same_name_overwrites_and_failed_upload_keeps_old(self):
        bid = case_builder.create("dup test")["id"]
        r1 = case_builder.add_evidence(bid, "a.log", io.BytesIO(b"first"), 5, 1 << 20)
        r2 = case_builder.add_evidence(bid, "a.log", io.BytesIO(b"second!"), 7, 1 << 20)
        self.assertEqual((r1["replaced"], r2["replaced"], r2["file"]), (False, True, "a.log"))
        ev = case_builder.build_dir(bid) / "evidence"
        self.assertEqual([p.name for p in ev.iterdir()], ["a.log"])
        self.assertEqual((ev / "a.log").read_bytes(), b"second!")
        with self.assertRaises(ValueError):    # cut off: the earlier copy stays, no partial file is left
            case_builder.add_evidence(bid, "a.log", io.BytesIO(b"xx"), 10, 1 << 20)
        self.assertEqual((ev / "a.log").read_bytes(), b"second!")
        self.assertEqual([p.name for p in ev.iterdir()], ["a.log"])

    def _build(self, use_ai, cfg):
        b = case_builder.create("FIN-PC07 compromise", "REF-1", "FIN-PC07", "test", use_ai, "t")
        bid = b["id"]
        self._evidence(bid)
        with self.assertRaises(ValueError):
            case_builder.create("   ")
        case_builder.start(bid, cfg, "t")
        with self.assertRaises(ValueError):
            _add(bid, self.tmp / f"ev{bid}" / "lure.eml", "late.eml")
        self.assertTrue(case_builder.wait_idle(300))
        return case_builder.get(bid)

    def test_build_without_ai(self):
        b = self._build(False, {"ocr_enabled": False, "auto_hunt_on_import": False})
        self.assertEqual(b["status"], "done", b.get("error"))
        self.assertEqual(b["pct"], 100)
        msgs = " ".join(x["msg"] for x in b["log"])
        self.assertIn("narrative written from rules", msgs)
        for doc in ("case_study", "forensic_report"):
            for fmt in ("html", "md", "pdf"):
                p = case_builder.output(b["id"], doc, fmt)
                self.assertTrue(p and p.stat().st_size > 500, (doc, fmt))
        self.assertEqual(case_builder.output(b["id"], "case_study", "pdf").read_bytes()[:5], b"%PDF-")
        facts = json.loads(case_builder.output(b["id"], "facts", "json").read_text())
        self.assertEqual(facts["system"], "FIN-PC07")
        vals = {i["value"] for i in facts["indicators"]}
        self.assertIn("evil-c2.example-bad.net", vals)
        self.assertFalse(any(v.startswith(("10.", "192.168.")) for v in vals), "private addresses are never indicators")
        html = case_builder.output(b["id"], "case_study", "html").read_text()
        self.assertIn("Indicators of compromise", html)
        md = case_builder.output(b["id"], "forensic_report", "md").read_text()
        self.assertIn("SHA-256", md)
        # the case is in the Case Library and remembers its build
        c = case_intel.get(b["case_id"])
        self.assertEqual(c["origin"]["build"], b["id"])
        self.assertEqual(case_builder.list_builds()[0]["status"], "done")
        # incremental log fetch
        last = b["log"][-1]["id"]
        self.assertEqual(case_builder.get(b["id"], since=last)["log"], [])
        # key questions, answered from the evidence with a strength tag, are in the facts and in the case study
        qs = {q[0]: (q[1], q[2]) for q in facts["questions"]}
        self.assertIn("Was FIN-PC07 a domain member during the attack?", qs)
        self.assertTrue(all(st in ("Direct", "Supporting", "Inference", "Not established") for _, st in qs.values()))
        for part in ("Case study completed by", "<th>Question</th>", "class=\"tl\"", "class=\"page back\"", "class=\"cls\""):
            self.assertIn(part, html, part)
        import attack_map
        import reports_hub
        m = attack_map.load("build", str(b["id"]))
        self.assertTrue(m["techniques"] > 0 and m["path"])
        self.assertEqual([t["tactic"] for t in m["tactics"]][:2], ["Reconnaissance", "Resource Development"])
        kq = reports_hub.key_questions(f"build:{b['id']}")
        self.assertEqual(kq["method"], "facts")
        inv = reports_hub.inventory()
        self.assertIn("FIN-PC07", [e["system"] for e in inv])
        self.assertTrue(case_builder.delete(b["id"], "t"))
        self.assertIsNone(case_builder.get(b["id"]))

    def test_build_with_local_ai(self):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), _LLM)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            cfg = {"provider": "openai", "base_url": f"http://127.0.0.1:{srv.server_address[1]}/v1",
                   "model": "fake-analyst", "ocr_enabled": False, "auto_hunt_on_import": False, "llm_timeout": 30}
            b = self._build(True, cfg)
        finally:
            srv.shutdown()
        self.assertEqual(b["status"], "done", b.get("error"))
        msgs = " ".join(x["msg"] for x in b["log"])
        self.assertIn("unsupported sentence", msgs)
        md = case_builder.output(b["id"], "case_study", "md").read_text()
        self.assertIn("phishing lure", md)
        self.assertNotIn("8.8.4.4", md, "facts the evidence does not hold are removed")

    def test_cancel_and_queue(self):
        b = case_builder.create("cancel me", use_ai=False)
        with self.assertRaises(ValueError):
            case_builder.start(b["id"], {})
        (self.tmp / "x.log").write_text("2026-01-12T10:00:00Z host sshd[1]: Failed password for root from 203.0.113.9\n")
        _add(b["id"], self.tmp / "x.log")
        self.assertTrue(case_builder.remove_evidence(b["id"], "x.log"))
        _add(b["id"], self.tmp / "x.log")
        case_builder._cancel.add(b["id"])  # cancelled before the worker picks it up
        case_builder.start(b["id"], {}, "t")
        case_builder.cancel(b["id"], "t")
        self.assertTrue(case_builder.wait_idle(60))
        self.assertIn(case_builder.get(b["id"])["status"], ("cancelled", "done"))


class BuilderHttpTests(ServerCase):
    CFG = {"downloads": "on", "host": "0.0.0.0", "access_token": "tok-build-123456", "ocr_enabled": False, "case_builder_ai": False,
           "auto_hunt_on_import": False}
    AUTH = {"X-Agent-Token": "tok-build-123456"}

    def test_routes(self):
        for p in ("/api/builder/list", "/api/builder/get?id=1", "/api/builder/guide"):
            self.assertEqual(self.raw("GET", p)[0], 401, p)
        post = lambda p, b: self.raw("POST", p, json.dumps(b).encode(), dict(self.AUTH, **{"Content-Type": "application/json"}))
        code, data, _ = post("/api/builder/create", {"title": "HTTP build", "use_ai": False})
        self.assertEqual(code, 200, data)
        bid = json.loads(data)["id"]
        self.assertEqual(post("/api/builder/create", {"title": ""})[0], 400)
        self.assertEqual(post("/api/builder/start", {"id": bid})[0], 400, "no evidence yet")
        body = b"2026-01-12T10:00:00Z host sshd[1]: Failed password for root from 203.0.113.9 port 22\n" * 20
        self.assertEqual(self.raw("POST", f"/api/upload/builder?id={bid}&name=auth.log", body,
                                  {"Content-Type": "application/octet-stream"})[0], 401)
        self.assertEqual(self.raw("POST", f"/api/upload/builder?id={bid}&name=auth.log", body,
                                  dict(self.AUTH, **{"Content-Type": "text/plain"}))[0], 403)
        code, data, _ = self.raw("POST", f"/api/upload/builder?id={bid}&name=..%2Fauth.log", body,
                                 dict(self.AUTH, **{"Content-Type": "application/octet-stream"}))
        self.assertEqual(code, 200, data)
        self.assertFalse((case_builder.build_dir(bid) / "auth.log").exists(), "no path traversal")
        self.assertEqual(post("/api/builder/start", {"id": bid})[0], 200)
        self.assertTrue(case_builder.wait_idle(120))
        code, data, _ = self.raw("GET", f"/api/builder/get?id={bid}", headers=self.AUTH)
        b = json.loads(data)
        self.assertEqual(b["status"], "done", b.get("error"))
        code, data, hdr = self.raw("GET", f"/api/builder/file?id={bid}&doc=forensic_report&format=pdf", headers=self.AUTH)
        self.assertEqual((code, data[:5]), (200, b"%PDF-"))
        code, data, hdr = self.raw("GET", f"/api/builder/file?id={bid}&doc=case_study&format=html", headers=self.AUTH)
        self.assertEqual(code, 200)
        self.assertIn("attachment", hdr.getheader("Content-Disposition"))
        self.assertEqual(hdr.getheader("Content-Type"), "application/octet-stream", "generated HTML is never rendered")
        self.assertEqual(self.raw("GET", f"/api/builder/file?id={bid}&doc=../x&format=html", headers=self.AUTH)[0], 404)
        code, data, _ = self.raw("GET", "/api/builder/list", headers=self.AUTH)
        d = json.loads(data)
        self.assertIn("ocr", d)
        self.assertTrue(d["stages"])
        self.assertEqual(self.raw("GET", "/api/builder/guide.md", headers=self.AUTH)[0], 200)
        self.assertEqual(post("/api/builder/delete", {"id": bid})[0], 200)
        self.assertEqual(self.raw("GET", f"/api/builder/get?id={bid}", headers=self.AUTH)[0], 404)
        code, page, _ = self.raw("GET", "/", headers=self.AUTH)
        self.assertIn(b'id="page-builder"', page)


if __name__ == "__main__":
    unittest.main()
