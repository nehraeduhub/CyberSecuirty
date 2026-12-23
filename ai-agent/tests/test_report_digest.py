"""Report Digest: any report -> conclusion, short report and handy report as a branded .docx."""
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import agent  # noqa: E402
import case_intel  # noqa: E402
import docx_writer  # noqa: E402
import report_digest as rd  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import Isolated  # noqa: E402

VAPT = """Vulnerability Assessment and Penetration Testing Report
Prepared for Example Corp Web Portal
1. Executive Summary
A vulnerability assessment of the Example Corp web portal was carried out between 2 March 2026 and 9 March 2026.
The assessment identified 14 vulnerabilities in total: 2 critical, 4 high, 5 medium and 3 low.
The most serious issue is an SQL injection in the login page that allows an attacker to read the user database.
2. Scope and Methodology
Testing followed the OWASP Testing Guide and covered the public web application only.
3. Detailed Findings
3.1 SQL Injection (Critical)
The username parameter of the login form was found to be vulnerable to blind SQL injection.
3.2 Default administrator password (High)
The admin console was accessible with default credentials.
3.3 Missing security headers (Medium)
Content-Security-Policy and Strict-Transport-Security headers are missing on all pages.
4. Recommendations
Use parameterised queries for every database call and validate all user input on the server.
Change all default passwords and restrict the admin console to the internal network.
5. Conclusion
The web portal is not ready for production. The two critical vulnerabilities must be fixed within 7 days.
"""


def xlsx(rows, sheet="Findings"):
    """A minimal .xlsx with inline strings (what Excel and LibreOffice also read)."""
    def col(i):
        s = ""
        i += 1
        while i:
            i, r = divmod(i - 1, 26)
            s = chr(65 + r) + s
        return s
    data = "".join(f'<row r="{ri + 1}">' + "".join(
        f'<c r="{col(ci)}{ri + 1}" t="inlineStr"><is><t>{v}</t></is></c>' if not isinstance(v, (int, float)) else
        f'<c r="{col(ci)}{ri + 1}"><v>{v}</v></c>' for ci, v in enumerate(r)) + "</row>" for ri, r in enumerate(rows))
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    rns = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook {ns} {rns}><sheets><sheet name="{sheet}" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="x" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>{data}</sheetData></worksheet>")
    return buf.getvalue()


TRACKER = [["ID", "Finding", "Severity", "Status", "Owner", "CVSS"],
           ["F-01", "SQL injection in login", "Critical", "Open", "AppDev", 9.8],
           ["F-02", "Outdated web framework", "Critical", "Closed", "Infra", 9.8],
           ["F-03", "No account lockout", "High", "Open", "AppDev", 7.5],
           ["F-04", "Weak TLS ciphers", "Medium", "Open", "Infra", 5.3],
           ["F-05", "Verbose errors", "Low", "Closed", "AppDev", 3.1]]


class AnalyseTests(unittest.TestCase):
    def test_vapt_report(self):
        d = rd.analyse(VAPT, "vapt.txt")
        self.assertTrue(d["doc_type"].startswith("VAPT"))
        self.assertEqual(d["severity"], "critical")
        self.assertEqual(d["severity_counts"], {"critical": 2, "high": 4, "medium": 5, "low": 3})
        self.assertIn("not ready for production", d["conclusion"], "the author's own conclusion is used")
        self.assertTrue(d["findings"][0].startswith("**SQL Injection** (Critical)"))
        self.assertFalse(any("carried out" in f for f in d["findings"]), "scope sentences are not findings")
        self.assertIn("parameterised queries", d["actions"][0])
        self.assertIn("2 critical", d["one_liner"])
        self.assertTrue(all("**" not in k or k.startswith("**") for k in d["key_points"]))

    def test_tracker_spreadsheet(self):
        sheets = rd.xlsx_rows(xlsx(TRACKER))
        self.assertEqual(sheets[0][0], "Findings")
        self.assertEqual(sheets[0][1][1][5], "9.8")
        d = rd.analyse(rd.sheet_text(sheets), "tracker.xlsx", "spreadsheet", sheets)
        self.assertEqual(d["doc_type"], "Spreadsheet / tracker")
        self.assertEqual(d["severity_counts"], {"critical": 2, "high": 1, "medium": 1, "low": 1})
        self.assertTrue(d["findings"][0].startswith("F-01 — **SQL injection in login** (Critical, Open)"))
        self.assertIn("3 of 5 items in 'Findings' are still open, including 2 critical / high", d["conclusion"])
        self.assertIn("F-01", d["actions"][0])
        self.assertNotIn("F-02", d["actions"][0], "closed items are not urgent")

    def test_handwritten_note_actions(self):
        text = "Site visit note\nFound the backup server switched off since Monday.\nAction: change the firewall password today.\n"
        d = rd.analyse(text, "note.png", "image", None, True)
        self.assertEqual(d["actions"][0], "Change the firewall password today.")
        self.assertIsNotNone(d["ocr_quality"])
        self.assertLess(rd.ocr_quality("~~ ?? ;; lI1| ,.' ^^ %%"), 0.5)
        self.assertGreater(rd.ocr_quality(text), 0.9)


class ReaderTests(unittest.TestCase):
    def test_formats(self):
        r = rd.read("ID;Finding;Severity\n1;Open SMB share;High\n2;Old TLS;Medium\n".encode(), "list.csv")
        self.assertEqual(r["kind"], "spreadsheet")
        self.assertEqual(r["sheets"][0][1][1], ["1", "Open SMB share", "High"])
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            a = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
            z.writestr("ppt/slides/slide2.xml", f"<sld {a}><a:p><a:r><a:t>Second slide says the backups failed twice.</a:t></a:r></a:p></sld>")
            z.writestr("ppt/slides/slide1.xml", f"<sld {a}><a:p><a:r><a:t>First slide: incident overview for the board.</a:t></a:r></a:p></sld>")
            z.writestr("ppt/slides/slide10.xml", f"<sld {a}><a:p><a:r><a:t>Tenth slide closes the meeting.</a:t></a:r></a:p></sld>")
        r = rd.read(buf.getvalue(), "deck.pptx")
        self.assertEqual(r["kind"], "slides")
        t = r["text"]
        self.assertLess(t.index("First slide"), t.index("Second slide"))
        self.assertLess(t.index("Second slide"), t.index("Tenth slide"), "slides are in natural order")
        r = rd.read(rb"{\rtf1\ansi The server was {\b compromised} on Monday.\par Reset all passwords.\par}", "memo.rtf")
        self.assertIn("compromised on Monday", r["text"])
        doc = docx_writer.build([("p", "Paragraph one of the Word report about a phishing incident.")])
        self.assertIn("phishing incident", rd.read(doc, "w.docx")["text"])
        with self.assertRaises(rd.DigestError):
            rd.read(b"", "empty.txt")

    def test_pdf_line_wraps_are_joined(self):
        wrapped = ("Security Review Report\nPrepared for Example Corp\n1. Summary\n"
                   "The review found that the backup server had been switched off for nine days and that the\n"
                   "firewall administrator password was shared by e-mail with an outside vendor during the\n"
                   "migration.\n3.1 Shared password (High)\n")
        t = rd.unwrap(wrapped)
        self.assertIn("switched off for nine days and that the firewall administrator password", t)
        self.assertIn("\nPrepared for Example Corp\n", t, "short title lines stay apart")
        self.assertIn("\n3.1 Shared password (High)", t, "numbered headings stay apart")

    def test_legacy_office_without_converter_explains(self):
        with mock.patch("report_digest.shutil.which", return_value=None):
            with self.assertRaises(rd.DigestError) as e:
                rd.read(b"\xd0\xcf\x11\xe0" + b"\0" * 600, "old.doc")
        self.assertIn("install-tools.sh --office", str(e.exception))


class DocxTests(Isolated):
    def test_every_part_is_valid_word(self):
        d = rd.analyse(VAPT, "vapt.txt")
        rec = {"id": 1, "name": "vapt.pdf", "actor": "a", "result": d, "final": True, "finalised_by": "lead",
               "edits": {"conclusion": "Edited conclusion by the analyst & team <ok>.", "key_points": ["Point A", "Point B"]}}
        for part in rd.PARTS:
            data = rd.docx(rec, part)
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                names = z.namelist()
                for n in names:
                    if n.endswith((".xml", ".rels")):
                        ET.fromstring(z.read(n))            # well-formed
                body = z.read("word/document.xml").decode()
                self.assertIn("word/media/logo.png", names, "the built-in shield is embedded")
                self.assertIn("CONFIDENTIAL", z.read("word/header1.xml").decode())
            if part in ("brief", "conclusion", "short"):
                self.assertIn("Edited conclusion by the analyst &amp; team &lt;ok&gt;.", body)
            if part in ("brief", "handy"):
                self.assertIn("Point B", body)
                self.assertIn("Do this now", body)
            if part == "short":
                self.assertIn("Key findings", body)
                self.assertIn("reviewed and finalised by the analyst", body)
        self.assertEqual(docx_writer.image_size((ROOT / "static" / "brand-shield.png").read_bytes())[0] > 0, True)


class AiTests(Isolated):
    def test_ai_wording_is_fact_checked(self):
        replies = {
            "CONCLUSION": "The portal is not ready for production because of 2 critical flaws. It also lost 99 servers. "
                          "Fix the SQL injection first.",
            "SHORT SUMMARY": "The assessment found 14 vulnerabilities, led by SQL injection in the login page. "
                             "Default passwords also exposed the admin console to anyone on the network.",
            "MOST IMPORTANT": "- SQL injection in the login page exposes the user database\n- 14 vulnerabilities found\n"
                              "- Default admin password in use\n- 500 users were already affected\n- Security headers are missing",
            "ACTIONS": "- Use parameterised queries\n- Change all default passwords\n- Add security headers",
        }

        def fake(cfg, msgs, use_cache=True):
            task = msgs[-1]["content"].split("TASK\n", 1)[1]
            yield next(v for k, v in replies.items() if k in task)
        d = rd.analyse(VAPT, "vapt.txt")
        with mock.patch.object(agent, "list_models", return_value=["m"]), \
                mock.patch.object(agent, "resolve_model", return_value="m"), \
                mock.patch.object(agent, "stream_chat", side_effect=fake):
            out = rd.ai_write(d, VAPT, {})
        self.assertEqual(out["by"], "ai")
        self.assertNotIn("99 servers", out["conclusion"], "invented numbers are removed")
        self.assertIn("not ready for production", out["conclusion"])
        self.assertIn("led by SQL injection", out["overview_ai"])
        self.assertFalse(any("500" in k for k in out["key_points"]))
        self.assertEqual(len(out["key_points"]), 4)
        self.assertEqual(out["actions"][0], "Use parameterised queries")
        self.assertGreaterEqual(out["dropped"], 2)

    def test_no_ai_server_keeps_rules(self):
        d = rd.analyse(VAPT, "vapt.txt")
        out = rd.ai_write(dict(d), VAPT, {"base_url": "http://127.0.0.1:9"})
        self.assertEqual(out["by"], "rules")


class HttpTests(ServerCase):
    CFG = {"downloads": "on", "host": "0.0.0.0", "access_token": "tok-digest-123456", "monitor_enabled": False, "digest_ai": False}
    AUTH = {"X-Agent-Token": "tok-digest-123456"}

    def post(self, path, body):
        code, data, _ = self.raw("POST", path, json.dumps(body).encode(), dict(self.AUTH, **{"Content-Type": "application/json"}))
        return code, json.loads(data or b"{}")

    def test_upload_edit_finalise_download(self):
        self.assertEqual(self.raw("GET", "/api/digest/list")[0], 401)
        self.assertIn(self.raw("POST", "/api/upload/digest?name=t.txt", b"x")[0], (401, 403))
        code, data, _ = self.raw("POST", "/api/upload/digest?name=tracker.xlsx&ai=0", xlsx(TRACKER),
                                 dict(self.AUTH, **{"Content-Type": "application/octet-stream"}))
        self.assertEqual(code, 200, data)
        did = json.loads(data)["id"]
        self.assertTrue(rd.wait_idle(60))
        code, data, _ = self.raw("GET", f"/api/digest/get?id={did}", headers=self.AUTH)
        rec = json.loads(data)
        self.assertEqual(rec["status"], "done", rec.get("error"))
        self.assertEqual(rec["view"]["severity"], "critical")
        self.assertEqual(self.post("/api/digest/update", {"id": did, "edits": {"conclusion": "Fix F-01 this week."}, "final": True})[0], 200)
        code, body, hdr = self.raw("GET", f"/api/digest/file?id={did}&part=handy", headers=self.AUTH)
        self.assertEqual(code, 200)
        self.assertIn("wordprocessingml", hdr.getheader("Content-Type"))
        self.assertIn("tracker_handy", hdr.getheader("Content-Disposition"))
        code, body, _ = self.raw("GET", f"/api/digest/file?id={did}&part=conclusion", headers=self.AUTH)
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            self.assertIn("Fix F-01 this week.", z.read("word/document.xml").decode())
        self.assertEqual(self.raw("GET", f"/api/digest/file?id={did}&part=nope", headers=self.AUTH)[0], 400)
        # corrected text -> new draft
        self.assertEqual(self.post("/api/digest/rerun", {"id": did, "text": "short"})[0], 400)
        code, _ = self.post("/api/digest/rerun", {"id": did, "text": VAPT})
        self.assertEqual(code, 200)
        self.assertTrue(rd.wait_idle(60))
        rec = json.loads(self.raw("GET", f"/api/digest/get?id={did}", headers=self.AUTH)[1])
        self.assertFalse(rec["final"])
        self.assertTrue(rec["view"]["doc_type"].startswith("VAPT"))
        code, data, _ = self.raw("GET", "/api/digest/list", headers=self.AUTH)
        self.assertEqual(json.loads(data)["digests"][0]["id"], did)
        self.assertEqual(self.post("/api/digest/delete", {"id": did})[0], 200)
        self.assertEqual(self.raw("GET", f"/api/digest/get?id={did}", headers=self.AUTH)[0], 404)

    def test_unreadable_file_is_reported(self):
        code, data, _ = self.raw("POST", "/api/upload/digest?name=blank.txt&ai=0", b"   \n  ",
                                 dict(self.AUTH, **{"Content-Type": "application/octet-stream"}))
        did = json.loads(data)["id"]
        self.assertTrue(rd.wait_idle(30))
        rec = json.loads(self.raw("GET", f"/api/digest/get?id={did}", headers=self.AUTH)[1])
        self.assertEqual(rec["status"], "error")
        self.assertIn("no readable text", rec["error"])


if __name__ == "__main__":
    unittest.main()
