"""E-mail forensics (.eml / .msg / mbox / pasted headers, NIC mail), e-mail case builds, case register, offline mode."""
import base64
import hashlib
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import agent  # noqa: E402
import case_builder  # noqa: E402
import case_docs  # noqa: E402
import compromise_guide  # noqa: E402
import email_forensics as ef  # noqa: E402
import hunt_report  # noqa: E402
import reputation  # noqa: E402
from msg_writer import msg_bytes  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import Isolated  # noqa: E402


def _docm():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("word/document.xml", "<w:document/>")
        z.writestr("word/vbaProject.bin", b"\xd0\xcf\x11\xe0VBA AutoOpen Shell")
    return b.getvalue()


def _mime(headers, parts):
    """Small multipart builder: parts = [(content-type, extra headers, body bytes)]."""
    bnd = "==b0und4ry=="
    out = headers.strip("\n") + f'\nMIME-Version: 1.0\nContent-Type: multipart/mixed; boundary="{bnd}"\n\n'
    for ctype, extra, body in parts:
        out += f"--{bnd}\nContent-Type: {ctype}\n{extra}\n" + body + "\n"
    return (out + f"--{bnd}--\n").encode()


SPOOF = _mime("""Received: from mx.mail.gov.in (mx.mail.gov.in [164.100.14.5]) by
 mbox.mail.gov.in with ESMTPS id x; Mon, 12 Jan 2026 10:05:00 +0530
Received: from smtp.bad-relay.xyz (unknown [203.0.113.77]) by mx.mail.gov.in
 with ESMTP id y; Mon, 12 Jan 2026 10:04:10 +0530
Authentication-Results: mx.mail.gov.in; spf=fail smtp.mailfrom=bad-relay.xyz;
 dkim=none; dmarc=fail (p=reject) header.from=ministry.gov.in
From: "Joint Secretary" <js.office@ministry.gov.in>
Reply-To: js.ministry.office@gmail.com
To: officer@dept.gov.in
Subject: Urgent: revised security advisory - see attached
Date: Mon, 12 Jan 2026 10:03:55 +0530
Message-ID: <abc123@bad-relay.xyz>
X-Mailer: PHPMailer 6.5""", [
    ("text/html; charset=utf-8", "", '<p>Please see attached. Enable content. <a href="http://email.gov.in.verify-portal.xyz/login">'
                                    'https://email.gov.in</a></p>'),
    ("application/octet-stream", 'Content-Disposition: attachment; filename="Advisory_2026.pdf.docm"\nContent-Transfer-Encoding: base64',
     base64.encodebytes(_docm()).decode()),
])

NIC_COMP = b"""Received: from mbox2.mail.gov.in (mbox2.mail.gov.in [164.100.14.20]) by
 mx2.dept.gov.in with ESMTPS; Tue, 13 Jan 2026 11:00:05 +0530
Received: from webmail.mail.gov.in (webmail [10.1.1.4]) by mbox2.mail.gov.in
 with ESMTPA; Tue, 13 Jan 2026 11:00:00 +0530
Authentication-Results: mx2.dept.gov.in; spf=pass smtp.mailfrom=nic.in;
 dkim=pass header.d=nic.in; dmarc=pass header.from=nic.in
From: Sender <sender.k@nic.in>
To: a@dept.gov.in, b@dept.gov.in
Subject: Meeting notes
Date: Tue, 13 Jan 2026 11:00:00 +0530
Message-ID: <z1@nic.in>
X-Mailer: Zimbra 8.8.15_GA_4508 (ZimbraWebClient - GC120 (Win)/8.8.15_GA_4508)
X-Originating-IP: [45.137.21.9]
Content-Type: text/plain; charset="utf-8"
MIME-Version: 1.0

Notes at https://drive-notes.web.app/notes.html please review
"""

ZIMBRA_LOG = b"""2026-01-13 10:57:59,001 INFO [qtp] [oip=45.137.21.9;ua=Mozilla;] account - cmd=Auth; account=sender.k@nic.in; protocol=soap;
2026-01-13 11:00:06 postfix/smtp[1]: 9A1: to=<a@dept.gov.in>, relay=mx2, status=sent (250 2.0.0 Ok) from=<sender.k@nic.in>
2026-01-13 11:00:06 postfix/smtp[1]: 9A2: to=<b@dept.gov.in>, status=sent from=<sender.k@nic.in>
2026-01-13 11:20:00 proxy 10.5.5.23 GET https://drive-notes.web.app/notes.html 200
"""

CLEAN_NIC = b"""Received: from mbox.mail.gov.in (mbox.mail.gov.in [164.100.14.21]) by
 mx.dept.gov.in with ESMTPS; Wed, 14 Jan 2026 09:00:05 +0530
Authentication-Results: mx.dept.gov.in; spf=pass smtp.mailfrom=dept.gov.in;
 dkim=pass header.d=dept.gov.in; dmarc=pass header.from=dept.gov.in
From: Section Officer <so@dept.gov.in>
To: staff@dept.gov.in
Subject: Office closed on Friday
Date: Wed, 14 Jan 2026 09:00:00 +0530
Message-ID: <c1@dept.gov.in>
Content-Type: text/plain

The office will remain closed on Friday.
"""


def _one(data, name="m.eml", protected=()):
    return ef.analyse(ef.load(data, name)[0], None, protected)


class EngineTests(unittest.TestCase):
    def test_spoofed_government_sender(self):
        r = _one(SPOOF)
        self.assertEqual(r["verdict"], "Malicious")
        self.assertTrue(r["nic"]["claims_gov"])
        self.assertTrue(r["nic"]["spoofed"], "first hop is not a NIC server")
        self.assertTrue(any("203.0.113.77" in n for n in r["nic"]["notes"]))
        link = r["links"][0]
        self.assertEqual(link["host"], "email.gov.in.verify-portal.xyz")
        self.assertEqual(len(r["links"]), 1, "the shown text of a link is not reported as a second link")
        att = r["attachments"][0]
        texts = " ".join(f["text"] for f in att["findings"])
        self.assertIn("double extension", texts)
        self.assertIn("macro", texts)
        ind = {(i["type"], i["value"]): i for i in ef.indicators(r)}
        self.assertEqual(ind[("email", "js.office@ministry.gov.in")]["hunt"], 0, "real gov address: hunt, never block")
        self.assertEqual(ind[("ip", "203.0.113.77")]["hunt"], 1)
        self.assertNotIn(("domain", "ministry.gov.in"), ind, "government domains are never indicators")
        self.assertTrue(any(c["where"] == "subject" for c in r["content"]["cues"]), r["content"])

    def test_compromised_nic_account_and_log_correlation(self):
        r = _one(NIC_COMP)
        self.assertFalse(r["nic"]["spoofed"])
        self.assertTrue(r["nic"]["webmail"])
        self.assertEqual(r["nic"]["client_ip"], "45.137.21.9")
        self.assertTrue(r["nic"]["account_compromise_suspected"])
        self.assertNotEqual(r["verdict"], "No malicious indicator found")
        hits, scope = ef.correlate_logs([r], [(_tmpfile(ZIMBRA_LOG), "mail.log")])
        self.assertTrue(hits)
        flat = json.dumps(scope)
        self.assertIn("45.137.21.9", flat, "sender log-in from the webmail client IP")
        self.assertIn("10.5.5.23", flat, "user who opened the link")
        self.assertIn("b@dept.gov.in", flat)

    def test_clean_nic_mail_and_gov_lookalikes(self):
        r = _one(CLEAN_NIC)
        self.assertEqual(r["verdict"], "No malicious indicator found", r["reasons"])
        self.assertFalse(r["nic"]["spoofed"])
        self.assertEqual(ef.lookalike("email.gov.in", ["gmail.com"]), "", "real gov domains are never look-alikes")
        self.assertTrue(ef.lookalike("mail-gov-in.com", []))
        self.assertTrue(ef.lookalike("dept.gov.in.secure-login.xyz", []))
        self.assertTrue(ef.lookalike("examp1e.com", ["example.com"]))

    def test_dkim_body_hash(self):
        body = b"Hello  team \r\nPlease review.\r\n\r\n"
        bh = base64.b64encode(hashlib.sha256(ef._canon_body(body, "relaxed")).digest()).decode()
        head = (f"DKIM-Signature: v=1; a=rsa-sha256; c=relaxed/relaxed; d=dept.gov.in; s=s1; h=from:to:subject; "
                f"bh={bh}; b=AAAA\r\nFrom: a@dept.gov.in\r\nTo: b@dept.gov.in\r\nSubject: x\r\n\r\n").encode()
        r = _one(head + body)
        self.assertIs(r["dkim"][0]["body_hash_ok"], True)
        r = _one(head + body.replace(b"review", b"pay now"))
        self.assertIs(r["dkim"][0]["body_hash_ok"], False, "body changed after signing")

    def test_attachments(self):
        def find(name, data):
            return " ".join(f["text"] for f in ef.examine_attachment({"name": name, "data": data})["findings"])
        smuggle = b"<html><script>var b=new Blob([atob('TVqQ')]);var a=document.createElement('a');" \
                  b"a.href=URL.createObjectURL(b);a.download='x.exe';a.click()</script></html>"
        self.assertIn("HTML smuggling", find("view.html", smuggle))
        z = io.BytesIO()
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("a.txt", "x")
        enc = bytearray(z.getvalue())
        for i in range(len(enc) - 4):           # set the "encrypted" flag on the local and central headers
            if enc[i:i + 4] in (b"PK\x03\x04",):
                enc[i + 6] |= 1
            if enc[i:i + 4] == b"PK\x01\x02":
                enc[i + 8] |= 1
        self.assertIn("password-protected", find("docs.zip", bytes(enc)))
        self.assertIn("double extension", find("photo.jpg.exe", b"MZ" + b"\0" * 64))

    def test_msg_mbox_and_pasted_headers(self):
        m = msg_bytes("Invoice due", "From: \"Billing\" <billing@pay-example.xyz>\r\nTo: user@dept.gov.in\r\n"
                      "Subject: Invoice due\r\nMessage-ID: <m1@pay-example.xyz>\r\n", "Pay at http://pay-example.xyz/login",
                      [("invoice.pdf.exe", b"MZ" + b"\0" * 200)])
        mail = ef.load(m, "invoice.msg")[0]
        self.assertEqual(mail["format"], "Outlook .msg")
        r = ef.analyse(mail)
        self.assertEqual(r["subject"], "Invoice due")
        self.assertEqual(r["attachments"][0]["name"], "invoice.pdf.exe")
        self.assertEqual(r["verdict"], "Malicious")
        mbox = b"From x@y Mon Jan 12 10:00:00 2026\n" + CLEAN_NIC + b"\nFrom x@y Mon Jan 12 11:00:00 2026\n" + NIC_COMP
        self.assertEqual(len(ef.load(mbox, "export.mbox")), 2)
        pasted = SPOOF.split(b"\nMIME-Version")[0]
        self.assertTrue(ef.looks_like_headers(pasted.decode()))
        self.assertTrue(_one(pasted, "headers.txt")["nic"]["spoofed"])
        with self.assertRaises(Exception):
            ef.cfb_streams(b"not a compound file" * 40)


_TMP = []


def _tmpfile(data):
    import tempfile
    d = Path(tempfile.mkdtemp())
    _TMP.append(d)
    p = d / "mail.log"
    p.write_bytes(data)
    return p


def _add(bid, name, data):
    case_builder.add_evidence(bid, name, io.BytesIO(data), len(data), 1 << 30)


class EmailBuildTests(Isolated):
    CFG = {"ocr_enabled": False, "auto_hunt_on_import": False}

    def test_email_build_register_and_soft_delete(self):
        b = case_builder.create("NIC phishing wave", "CERT-In test", "officer@dept.gov.in", "", False, "analyst", kind="email")
        self.assertRegex(b["reg_no"], r"^[A-Z]{1,6}-EM-\d{4}-\d{4}$")
        for n, d in (("spoof.eml", SPOOF), ("nic.eml", NIC_COMP), ("zimbra_audit.log", ZIMBRA_LOG)):
            _add(b["id"], n, d)
        sysb = case_builder.create("PC build", "", "PC-1", "", False, "analyst")
        self.assertIn("-CB-", sysb["reg_no"])
        case_builder.start(b["id"], self.CFG, "analyst")
        self.assertTrue(case_builder.wait_idle(240))
        g = case_builder.get(b["id"])
        self.assertEqual(g["status"], "done", g.get("error"))
        self.assertIn("email_report.pdf", g["outputs"])
        self.assertIn("email_report.html", g["outputs"])
        self.assertIn("case_study.html", g["outputs"])
        self.assertNotIn("forensic_report.html", g["outputs"], "an e-mail case has the e-mail report instead")
        self.assertEqual(g["summary"]["email_verdict"], "Malicious")
        self.assertEqual(g["summary"]["emails"], 2)
        html = (case_builder.build_dir(b["id"]) / "out" / "email_report.html").read_text(encoding="utf-8")
        self.assertIn(b["reg_no"], html)
        self.assertIn("hxxp", html, "links are defanged")
        self.assertNotIn('href="http://email.gov.in', html, "no live phishing links in the report")
        self.assertNotIn("https://drive-notes", html, "URLs in the message preview are defanged")
        self.assertNotRegex(html, r'(src|href)="https?://', "the report loads nothing from the internet")
        reg = case_builder.register(q="NIC phishing wave")
        self.assertEqual(reg["stats"]["email"], 1)
        self.assertEqual(reg["stats"]["malicious_email"], 1)
        case_builder.delete(b["id"], "analyst")
        self.assertIsNone(case_builder.get(b["id"]))
        rows = {r["reg_no"]: r for r in case_builder.register()["rows"]}
        self.assertEqual(rows[b["reg_no"]]["status"], "deleted", "the register keeps deleted cases")
        self.assertEqual(rows[b["reg_no"]]["deleted_by"], "analyst")
        self.assertNotIn(b["id"], [x["id"] for x in case_builder.list_builds()])
        self.assertEqual(case_builder.register(q="PC build", kind="system")["stats"]["total"], 1)
        self.assertEqual(case_builder.register(q="PC build", kind="email")["stats"]["total"], 0)
        csv = case_builder.register_csv(case_builder.register())
        self.assertIn("Register No.", csv.splitlines()[0])
        doc = case_docs.register_doc(case_builder.register())
        self.assertTrue(doc)

    def test_build_reputation_enrichment(self):
        calls = []

        def fake(cfg, value, inv=None, force=False):
            calls.append(value)
            if value.startswith("10."):
                raise reputation.RefusedError("private")
            bad = "203.0.113.77" in value
            return {"value": value, "type": "ip", "verdict": "malicious" if bad else "no known abuse",
                    "summary": "OTX: 3 pulses" if bad else "", "cached": False, "checked": "now"}
        saved = reputation.lookup
        reputation.lookup = fake
        try:
            b = case_builder.create("Rep build", "", "", "", False, "analyst", kind="email")
            _add(b["id"], "spoof.eml", SPOOF)
            case_builder.start(b["id"], dict(self.CFG, otx_key="O" * 64, builder_reputation_max=5), "analyst")
            self.assertTrue(case_builder.wait_idle(240))
        finally:
            reputation.lookup = saved
        g = case_builder.get(b["id"])
        self.assertEqual(g["status"], "done", g.get("error"))
        self.assertIn("203.0.113.77", calls)
        self.assertLessEqual(len(calls), 5)
        facts = json.loads((case_builder.build_dir(b["id"]) / "out" / "facts.json").read_text(encoding="utf-8"))
        self.assertEqual(facts["reputation"]["malicious"], 1)
        ind = next(i for i in facts["indicators"] if i["value"] == "203.0.113.77")
        self.assertEqual(ind["reputation"]["verdict"], "malicious")
        html = (case_builder.build_dir(b["id"]) / "out" / "email_report.html").read_text(encoding="utf-8")
        self.assertIn("Reputation", html)
        self.assertIn("1 malicious", html)

    def test_guide_for_email(self):
        g = compromise_guide.guide("email")
        self.assertEqual([p["id"] for p in g["platforms"]], ["email"])
        self.assertIn("NIC", compromise_guide.markdown("email"))
        gaps = compromise_guide.gap_analysis([{"name": "a.eml", "tags": ["email"]}], "email")
        self.assertEqual(gaps[0]["items"][0]["provided"], True)


class OfflineTests(unittest.TestCase):
    def test_local_hosts(self):
        for h in ("127.0.0.1", "localhost", "10.0.0.5", "192.168.1.20", "::1"):
            self.assertTrue(agent.is_local_host(h), h)
        for h in ("8.8.8.8", "api.openai.com.invalid", ""):
            self.assertFalse(agent.is_local_host(h), h)

    def test_internet_calls_blocked(self):
        cfg = dict(agent.DEFAULTS)
        self.assertTrue(cfg["offline_mode"])
        with self.assertRaises(agent.LLMError):
            agent._request("http://8.8.8.8/api/tags", dict(cfg, base_url="http://8.8.8.8"))
        cfg.update(virustotal_key="V" * 64, otx_key="O" * 64)
        self.assertTrue(cfg["reputation_online"], "threat-intel look-ups are the allowed exception by default")
        self.assertEqual(reputation.providers(cfg), ["otx", "virustotal"])
        cfg["reputation_online"] = False
        self.assertEqual(reputation.providers(cfg), [])
        with self.assertRaisesRegex(ValueError, "switched off"):
            reputation.lookup(cfg, "203.0.113.9")
        self.assertIn("offline", reputation.otx(cfg, "ip", "203.0.113.9")["error"])
        self.assertTrue(reputation.allowed(dict(cfg, offline_mode=False)))

    def test_ui_and_reports_load_nothing_from_the_internet(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("attack.mitre.org", page)
        self.assertNotRegex(page, r'(src|href)="https?://(?!127\.0\.0\.1|localhost)')
        src = (ROOT / "hunt_report.py").read_text(encoding="utf-8")
        self.assertIn("branding.html_theme()", src, "hunt report carries the portal branding")


class EmailHttpTests(ServerCase):
    CFG = {"downloads": "on", "host": "0.0.0.0", "access_token": "tok-email-123456", "ocr_enabled": False, "case_builder_ai": False,
           "auto_hunt_on_import": False}
    AUTH = {"X-Agent-Token": "tok-email-123456"}

    def test_register_guide_and_offline_routes(self):
        post = lambda p, b: self.raw("POST", p, json.dumps(b).encode(), dict(self.AUTH, **{"Content-Type": "application/json"}))
        self.assertEqual(self.raw("GET", "/api/builder/register")[0], 401)
        code, data, _ = post("/api/builder/create", {"title": "Mail case", "kind": "email", "use_ai": False})
        self.assertEqual(code, 200, data)
        self.assertEqual(json.loads(data)["kind"], "email")
        code, data, _ = self.raw("GET", "/api/builder/register", headers=self.AUTH)
        self.assertEqual(json.loads(data)["stats"]["email"], 1)
        code, data, hdr = self.raw("GET", "/api/builder/register?format=csv&kind=email", headers=self.AUTH)
        self.assertEqual(code, 200)
        self.assertIn("Mail case", data.decode("utf-8-sig"))
        code, data, _ = self.raw("GET", "/api/builder/register?format=pdf", headers=self.AUTH)
        self.assertEqual((code, data[:5]), (200, b"%PDF-"))
        code, data, hdr = self.raw("GET", "/api/builder/register?format=html", headers=self.AUTH)
        self.assertEqual(code, 200)
        self.assertIn("attachment", hdr.getheader("Content-Disposition"))
        code, data, _ = self.raw("GET", "/api/builder/guide?kind=email", headers=self.AUTH)
        self.assertEqual(json.loads(data)["platforms"][0]["id"], "email")
        code, data, _ = self.raw("GET", "/api/status", headers=self.AUTH)
        self.assertTrue(json.loads(data)["offline_mode"])
        self.assertTrue(json.loads(data)["reputation_online"])
        code, data, _ = post("/api/config", {"base_url": "http://8.8.8.8:11434"})
        self.assertEqual(code, 400, data)
        self.assertIn(b"Offline mode", data)


def tearDownModule():
    import shutil
    for d in _TMP:
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
