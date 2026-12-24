"""Case Library: case reports (PDF / HTML / text) -> crime type, actors, ATT&CK, patterns, indicators, hunting."""
import csv
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import case_intel  # noqa: E402
import hunt  # noqa: E402
import soc  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import Isolated  # noqa: E402

APT_HTML = """<!doctype html><html><head><title>Workstation compromise case study</title></head><body>
<nav><a href="#a">1 Overview</a><a href="#b">2 Indicators</a></nav>
<h1>Workstation compromise case study</h1>
<p>CERT-In ref. CERTIn-12345678. An APT36 (Transparent Tribe) phishing lure ran on domain workstation WKS-FIN-0042 on
<span>15 Jan 2026</span><b>and</b> stayed undetected until CERT-In reported it on 19 May 2026.</p>
<h2>Attack flow</h2>
<table><tr><th>Tactic</th><th>Technique</th></tr>
<tr><td>Initial access</td><td>T1566 Phishing</td></tr>
<tr><td>Persistence</td><td>T1053.005 Scheduled task</td></tr>
<tr><td>Credential access</td><td>T1555.003 Browser credentials</td></tr></table>
<p>The malware created scheduled task "UpdaterTaskMachineCore" and ChromeKatz stole browser cookies.
The executable disguised as an archive (invoice.pdf.exe) was opened by user CORP\\u12345.</p>
<p>The PC KMR-PC-0042 was a member of CORP.EXAMPLE.IN and used DNS server 10.20.0.5.</p>
<h2>Security findings</h2><p>Windows Firewall disabled. No account lockout. Office 2013 is out-of-support.</p>
<h2>Indicators of compromise</h2>
<table><tr><th>Type</th><th>Indicator</th></tr>
<tr><td>Domain</td><td>evil-c2[.]example-bad.net</td></tr>
<tr><td>IP</td><td>203.0.113.66</td></tr>
<tr><td>IP</td><td>10.20.0.9</td></tr>
<tr><td>URL</td><td>hxxp://198.51.100.23/payload.zip</td></tr>
<tr><td>SHA256</td><td>9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08</td></tr></table>
<h2>Lessons and open actions</h2>
<ul><li>Forward domain controller logs to the SIEM with 180 days retention.</li>
<li>Enable the host firewall and restrict RDP to admin hosts.</li></ul>
</body></html>"""

FRAUD_TXT = """Complaint No: NCRP-31052600123
Victim received a phone call from a person who posed as bank customer care and asked for the OTP to complete KYC.
After the victim shared the OTP, Rs 2,40,000 was debited from the bank account through UPI to mule account
fraudster@upi. The fraudster also asked the victim to install AnyDesk (screen-sharing app).
Cases are registered under section 66D of IT Act and Section 318 of BNS.
Recommendation: Never share OTP; report to 1930 immediately.
"""


def _pdf(text):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle("Ransomware incident report")
    y = 800
    for ln in text.split("\n"):
        c.drawString(40, y, ln)
        y -= 16
    c.save()
    return buf.getvalue()


RANSOM_TXT = """Ransomware incident report
On 3 Mar 2026 LockBit ransomware encrypted the file servers of the hospital. The ransom note
README_FOR_DECRYPT.txt was dropped on every share. Shadow copies were deleted with vssadmin.
The attackers used RDP from 45.141.84.12 and exfiltrated data with rclone to mega.nz before encryption.
Technique T1486 Data Encrypted for Impact and T1490 Inhibit System Recovery were observed.
"""


class ExtractTests(unittest.TestCase):
    def test_apt_html(self):
        text, title = case_intel.html_to_text(APT_HTML)
        self.assertIn("15 Jan 2026 and", text, "inline tags keep word boundaries")
        self.assertNotIn("1 Overview", text, "navigation is skipped")
        x = case_intel.extract(text, title)
        self.assertEqual(x["crime_type"], "APT / cyber espionage")
        self.assertEqual(x["severity"], "critical")
        self.assertEqual(x["refs"], ["CERTIn-12345678"])
        self.assertIn("APT36 (Transparent Tribe)", [a["name"] for a in x["actors"]])
        self.assertIn("ChromeKatz", [m["name"] for m in x["malware"]])
        ids = {t["id"]: t for t in x["techniques"]}
        for t in ("T1566", "T1053.005", "T1555.003"):
            self.assertEqual(ids[t]["source"], "report")
        self.assertIn("T1036.008", ids, "executable disguised as archive -> inferred technique")
        pats = [p["name"] for p in x["patterns"]]
        self.assertIn("Scheduled task persistence", pats)
        weak = [w["name"] for w in x["weaknesses"]]
        for w in ("Host firewall disabled", "No account lockout", "Out-of-support software"):
            self.assertIn(w, weak)
        ents = {(e["type"], e["value"]): e for e in x["entities"]}
        hunt_vals = {e["value"] for e in x["entities"] if e["hunt"]}
        self.assertEqual(hunt_vals, {"evil-c2.example-bad.net", "203.0.113.66", "http://198.51.100.23/payload.zip", "198.51.100.23",
                                     "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"})
        self.assertEqual(ents[("internal_ip", "10.20.0.9")]["role"], "asset", "private IP is never an indicator")
        self.assertEqual(ents[("scheduled_task", "UpdaterTaskMachineCore")]["role"], "indicator")
        self.assertIn(("host", "KMR-PC-0042"), ents)
        self.assertIn(("account", "CORP\\u12345"), ents)
        self.assertIn(("internal_domain", "corp.example.in"), ents)
        self.assertNotIn(("domain", "corp.example.in"), ents)
        self.assertNotIn(("file", "invoice.pdf"), ents)
        self.assertTrue(any("180 days" in r for r in x["recommendations"]))
        self.assertEqual(x["timeline"][0]["date"], "2026-01-15")

    def test_fraud_text(self):
        x = case_intel.extract(FRAUD_TXT)
        self.assertEqual(x["crime_type"], "Financial fraud (UPI / banking / card)")
        self.assertIn("NCRP-31052600123", " ".join(x["refs"]))
        self.assertIn("IT Act s.66D", x["legal_quoted"])
        self.assertIn("BNS s.318", x["legal_quoted"])
        pats = [p["name"] for p in x["patterns"]]
        self.assertIn("Social engineering by phone / chat", pats)
        self.assertIn("Remote-access software", pats)

    def test_pdf_ransomware(self):
        data = _pdf(RANSOM_TXT)
        text, title, kind, method = case_intel.to_text(data, "r.pdf")
        self.assertEqual(kind, "pdf")
        x = case_intel.extract(text, title)
        self.assertEqual(x["crime_type"], "Ransomware")
        self.assertEqual(x["severity"], "critical")
        self.assertIn("LockBit", [a["name"] for a in x["actors"]])
        self.assertIn("T1486", {t["id"] for t in x["techniques"]})
        self.assertIn("45.141.84.12", {e["value"] for e in x["entities"] if e["type"] == "ip"})
        self.assertIn("README_FOR_DECRYPT.txt".lower(), " ".join(e["value"].lower() for e in x["entities"]) + " readme_for_decrypt.txt")
        # the pure-Python fallback reads simple PDFs too
        self.assertIn("LockBit", case_intel._pdf_fallback(data))

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            case_intel.to_text(b"%PDF-1.4\n%%EOF", "x.pdf")
        with self.assertRaises(ValueError):
            case_intel.to_text(b"\x00\x01\x02" * 100, "x.bin")


class StoreTests(Isolated):
    def test_import_dedupe_feed_and_hunt(self):
        r = case_intel.import_report(APT_HTML.encode(), "apt.html", "t")
        self.assertFalse(r["duplicate"])
        cid = r["id"]
        case_intel.update(cid, "t", notes="analyst note")
        again = case_intel.import_report(APT_HTML.encode(), "copy.html", "t")
        self.assertEqual((again["duplicate"], again["replaced"], again["id"]), (True, True, cid))   # overwritten in place
        self.assertEqual((case_intel.get(cid)["file_name"], case_intel.get(cid)["notes"]), ("copy.html", "analyst note"))
        self.assertEqual(len(case_intel.list_cases()), 1)
        r2 = case_intel.import_report(FRAUD_TXT.encode(), "fraud.txt", "t")
        self.assertEqual(len(case_intel.list_cases()), 2)
        self.assertEqual(len(case_intel.list_cases(q="203.0.113.66")), 1)
        self.assertEqual(len(case_intel.list_cases(crime="Financial fraud (UPI / banking / card)")), 1)
        st = case_intel.stats()
        self.assertEqual(st["cases"], 2)
        self.assertTrue(st["techniques"])
        self.assertEqual(st["technique_count"], len(st["techniques"]))  # < 12, so the top list is complete
        # IoC feed: indicators only, no private address
        rows = list(csv.DictReader(case_intel.feed_path().open()))
        vals = {x["value"] for x in rows}
        self.assertIn("203.0.113.66", vals)
        self.assertNotIn("10.20.0.9", vals)
        self.assertTrue(all(x["source"] == f"CASE-{cid}" for x in rows if x["value"] == "203.0.113.66"))
        # untick one indicator -> it leaves the feed
        c = case_intel.get(cid)
        eid = next(e["id"] for e in c["entities"] if e["value"] == "203.0.113.66")
        case_intel.update(cid, "t", entity_hunt={str(eid): False})
        self.assertNotIn("203.0.113.66", {x["value"] for x in csv.DictReader(case_intel.feed_path().open())})
        case_intel.update(cid, "t", entity_hunt={str(eid): True}, crime_type="Malware infection / RAT", notes="n1")
        c = case_intel.get(cid)
        self.assertEqual((c["crime_type"], c["notes"]), ("Malware infection / RAT", "n1"))
        with self.assertRaises(ValueError):
            case_intel.update(cid, "t", crime_type="nonsense")
        # logs containing the case's indicator -> hunting raises an alert
        d = self.tmp / "logs"
        d.mkdir()
        (d / "fw.log").write_text("2026-03-01T10:00:00Z fw01 allow src=10.20.0.9 dst=203.0.113.66 dport=443\n"
                                  "2026-03-01T10:01:00Z KMR-PC-0042 sshd[1]: Accepted password for u12345 from 10.20.0.9\n")
        hunt.import_files([d], "fw", "t", cfg={"auto_hunt_on_import": False})
        res = case_intel.hunt_case(cid, {}, "t")
        self.assertEqual([x["ioc_value"] for x in res["indicators"]], ["203.0.113.66"])
        self.assertEqual(res["alerts_new"], 1)
        self.assertTrue(any(a["value"] == "KMR-PC-0042" for a in res["assets"]), res)
        self.assertTrue(res["packs"])
        alerts = soc.list_alerts(status="open")["alerts"]
        self.assertTrue(any("case #" in a["title"] for a in alerts))
        self.assertEqual(case_intel.hunt_case(cid, {}, "t")["alerts_new"], 0, "same hit is not raised twice")
        # correlation: a second report naming the same IP is related
        r3 = case_intel.import_report(b"Indicators of compromise\nIP 203.0.113.66 used for C2 in a phishing attack.",
                                      "other.txt", "t")
        self.assertIn(cid, [x["id"] for x in case_intel.get(r3["id"])["related"]])
        self.assertTrue(any(x["value"] == "203.0.113.66" for x in case_intel.stats()["recurring"]))
        md = case_intel.markdown(case_intel.get(cid))
        self.assertIn("## Indicators of compromise", md)
        self.assertIsNotNone(case_intel.reanalyse(cid, "t"))
        self.assertTrue(case_intel.delete(r2["id"], "t"))
        self.assertIsNone(case_intel.get(r2["id"]))
        self.assertIsNone(case_intel.original(r2["id"]))


class CaseHttpTests(ServerCase):
    CFG = {"downloads": "on", "host": "0.0.0.0", "access_token": "tok-case-123456"}
    AUTH = {"X-Agent-Token": "tok-case-123456"}

    def test_routes(self):
        for p in ("/api/cases/list", "/api/cases/stats", "/api/cases/get?id=1"):
            self.assertEqual(self.raw("GET", p)[0], 401, p)
        body = _pdf(RANSOM_TXT)
        code, _, _ = self.raw("POST", "/api/upload/case?name=r.pdf", body, {"Content-Type": "application/octet-stream"})
        self.assertEqual(code, 401)
        code, data, _ = self.raw("POST", "/api/upload/case?name=r.pdf", body,
                                 dict(self.AUTH, **{"Content-Type": "text/plain"}))
        self.assertEqual(code, 403, "non-JSON / non-octet-stream POSTs are refused (CSRF)")
        code, data, _ = self.raw("POST", "/api/upload/case?name=r%20report.pdf", body,
                                 dict(self.AUTH, **{"Content-Type": "application/octet-stream"}))
        self.assertEqual(code, 200, data)
        cid = json.loads(data)["id"]
        code, data, _ = self.raw("GET", "/api/cases/list", headers=self.AUTH)
        self.assertEqual(json.loads(data)["cases"][0]["crime_type"], "Ransomware")
        code, data, hdr = self.raw("GET", f"/api/cases/file?id={cid}", headers=self.AUTH)
        self.assertEqual((code, data[:5]), (200, b"%PDF-"))
        self.assertIn("attachment", hdr.getheader("Content-Disposition"))
        code, data, hdr = self.raw("GET", f"/api/cases/export?id={cid}&format=md", headers=self.AUTH)
        self.assertIn(b"Ransomware", data)
        post = lambda p, b: self.raw("POST", p, json.dumps(b).encode(), dict(self.AUTH, **{"Content-Type": "application/json"}))
        self.assertEqual(post("/api/cases/update", {"id": cid, "severity": "high"})[0], 200)
        self.assertEqual(post("/api/cases/update", {"id": cid, "severity": "x"})[0], 400)
        self.assertEqual(post("/api/cases/hunt", {"id": cid})[0], 200)
        self.assertEqual(post("/api/cases/delete", {"id": cid})[0], 200)
        self.assertEqual(self.raw("GET", f"/api/cases/get?id={cid}", headers=self.AUTH)[0], 404)
        code, page, _ = self.raw("GET", "/", headers=self.AUTH)
        self.assertIn(b'id="page-caselib"', page)


if __name__ == "__main__":
    unittest.main()
