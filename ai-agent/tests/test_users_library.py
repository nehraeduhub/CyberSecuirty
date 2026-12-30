"""Users, roles, privileges, the download block, the Knowledge Library and per-case questions."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import agent  # noqa: E402
import library  # noqa: E402
import users  # noqa: E402
from test_security import ServerCase  # noqa: E402

HJ = {"Content-Type": "application/json"}
POLICY = b"""Department Information Security Policy
Section 4.2 Remote access: RDP must never be exposed to the internet; remote access only through the VPN with MFA.
Section 7.1 Incident reporting: every security incident is reported to the CISO within 2 hours and to CERT-In within 6 hours.
"""


def js(o):
    return json.dumps(o).encode()


class UsersAndAccess(ServerCase):
    CFG = {"session_secret": "s" * 64}

    def post(self, path, body, cookie=None):
        h = dict(HJ)
        if cookie:
            h["Cookie"] = cookie
        code, data, r = self.raw("POST", path, js(body), h)
        return code, json.loads(data or b"{}") if data[:1] in (b"{", b"[") else data, r

    def get(self, path, cookie=None):
        code, data, r = self.raw("GET", path, b"", {"Cookie": cookie} if cookie else {})
        return code, data, r

    def login(self, name, pw):
        code, _, r = self.post("/api/login", {"username": name, "password": pw})
        self.assertEqual(code, 200)
        return r.getheader("Set-Cookie").split(";")[0]

    def test_roles_privileges_and_downloads(self):
        # 1. local owner creates the first account; it must be an administrator
        code, d, _ = self.post("/api/users/save", {"username": "analyst1", "role": "analyst", "password": "analyst-pass-123"})
        self.assertEqual(code, 400)
        code, d, _ = self.post("/api/users/save", {"username": "chief", "name": "SOC Chief", "role": "admin", "password": "chief-pass-12345"})
        self.assertEqual(code, 200, d)
        self.assertTrue(users.enabled())
        self.assertEqual(self.get("/api/status")[0], 401)           # local access ends: sign in now
        admin = self.login("chief", "chief-pass-12345")
        # 2. admin creates an analyst and a viewer
        for u in ({"username": "analyst1", "role": "analyst", "password": "analyst-pass-123"},
                  {"username": "view1", "role": "viewer", "password": "viewer-pass-123", "extra": ["evidence", "library"]}):
            self.assertEqual(self.post("/api/users/save", u, admin)[0], 200)
        self.assertEqual(self.post("/api/users/save", {"username": "x", "role": "analyst", "password": "short"}, admin)[0], 400)
        an, vw = self.login("analyst1", "analyst-pass-123"), self.login("view1", "viewer-pass-123")
        # admin-only and evidence privileges cannot be granted to non-admins
        self.assertEqual(users.privileges("view1"), {"view", "library"})
        # 3. privilege checks
        self.assertEqual(self.post("/api/branding", {"branding": {"application_name": "X"}}, an)[0], 403)
        self.assertEqual(self.post("/api/users/save", {"username": "evil", "role": "admin", "password": "evil-pass-12345"}, an)[0], 403)
        self.assertEqual(self.get("/api/users", an)[0], 403)
        self.assertEqual(self.get("/api/builder/evidence?id=1", an)[0], 403)
        self.assertEqual(self.post("/api/analyze", {"text": "x"}, vw)[0], 403)      # viewer: read only
        self.assertEqual(self.get("/api/status", vw)[0], 200)
        me = json.loads(self.get("/api/status", an)[1])["me"]
        self.assertEqual((me["role"], me["can_download"]), ("analyst", False))
        # 4. downloads are blocked by default (CSV exports excepted for administrators)
        self.assertEqual(self.get("/api/trust/export?format=csv", admin)[0], 200)
        self.assertEqual(self.get("/api/trust/export?format=csv", an)[0], 403)
        code, body, _ = self.get("/api/trust/export?format=json", admin)
        self.assertEqual(code, 403)
        self.assertIn(b"download", body.lower())
        # generated reports are the exception: administrators may download them, analysts may not
        self.assertTrue(json.loads(self.get("/api/status", admin)[1])["me"]["can_download_reports"])
        self.assertFalse(me["can_download_reports"])
        code, body, _ = self.post("/api/report/pdf", {"analysis": {"findings": []}}, an)
        self.assertEqual(code, 403)
        code, body, _ = self.post("/api/report/pdf", {"analysis": {"findings": []}}, admin)
        self.assertNotEqual(code, 403, body)
        self.assertEqual(self.post("/api/admin/settings", {"downloads": "admin"}, admin)[0], 200)
        self.assertEqual(self.get("/api/trust/export?format=csv", admin)[0], 200)
        self.assertEqual(self.get("/api/trust/export?format=csv", an)[0], 403)
        self.assertEqual(self.post("/api/admin/settings", {"downloads": "off"}, admin)[0], 200)
        # 5. disabling a user ends their session; the last admin cannot be removed
        self.assertEqual(self.post("/api/users/save", {"username": "analyst1", "role": "analyst", "disabled": True}, admin)[0], 200)
        self.assertEqual(self.get("/api/status", an)[0], 401)
        self.assertEqual(self.post("/api/users/delete", {"username": "chief"}, admin)[0], 400)
        # 6. own password change
        self.assertEqual(self.post("/api/account/password", {"old": "viewer-pass-123", "new": "viewer-pass-456"}, vw)[0], 200)
        self.assertEqual(self.get("/api/status", vw)[0], 401)
        self.login("view1", "viewer-pass-456")

    def test_single_login_owner_is_admin(self):
        self.assertEqual(users.privileges("anyone") >= {"admin", "evidence"}, not users.enabled())
        self.assertEqual(users.privileges(None), set())


class LibraryTests(ServerCase):
    CFG = {"monitor_enabled": False}

    def test_upload_search_and_policy_first(self):
        code, data, _ = self.raw("POST", "/api/upload/library?name=policy.txt&category=policy&title=Department%20policy", POLICY,
                                 {"Content-Type": "application/octet-stream"})
        self.assertEqual(code, 200, data)
        code, data, _ = self.raw("GET", "/api/library/search?q=RDP%20internet")
        hits = json.loads(data)["hits"]
        self.assertEqual(hits[0]["category"], "policy")
        stats = json.loads(self.raw("GET", "/api/library/stats")[1])
        self.assertGreaterEqual(stats["by_source"]["builtin"]["docs"], 5)      # expert playbooks ship with the portal
        # context for the AI always carries the policy, with numbered sources
        ctx, src = library.context("our server had remote desktop brute forced, what now?")
        self.assertIn("Department policy", [s["title"] for s in src])
        self.assertRegex(ctx, r"\[\d+\] Department policy")
        # chat falls back to an extractive answer from the library when no AI engine runs
        code, body, _ = self.raw("POST", "/api/chat", js({"messages": [{"role": "user", "content": "When must an incident be reported to CERT-In?"}],
                                                           "use_context": False, "mode": "ir"}), HJ)
        self.assertEqual(code, 200)
        self.assertIn(b"6 hours", body)
        self.assertIn(b"Sources from your library", body)
        # delete
        key = [d for d in json.loads(self.raw("GET", "/api/library/list?source=upload")[1])["docs"]][0]["key"]
        self.assertEqual(self.raw("POST", "/api/library/delete", js({"key": key}), HJ)[0], 200)
        self.assertEqual(json.loads(self.raw("GET", "/api/library/list?source=upload")[1])["docs"], [])

    def test_chunks_carry_headings(self):
        parts = library.chunks_of("# Title\n\n## T1 Thing\n\n" + ("word " * 400) + "\n\n## T2 Other\n\nshort text")
        self.assertTrue(all(p.startswith("## ") or p.startswith("# ") for p in parts))
        self.assertTrue(any(p.startswith("## T2 Other") for p in parts))

    def test_pack_json_recognised(self):
        kev = json.dumps({"catalogVersion": "2026.12.01", "count": 1, "vulnerabilities": [
            {"cveID": "CVE-2026-0001", "vendorProject": "Acme", "product": "Gateway", "vulnerabilityName": "Auth bypass",
             "dateAdded": "2026-11-01", "dueDate": "2026-11-21", "knownRansomwareCampaignUse": "Known",
             "shortDescription": "Bypass of login.", "requiredAction": "Apply the vendor patch."}]}).encode()
        code, data, _ = self.raw("POST", "/api/upload/library?name=known_exploited_vulnerabilities.json", kev,
                                 {"Content-Type": "application/octet-stream"})
        self.assertEqual(code, 200, data)
        hits = library.search("CVE-2026-0001 gateway", 3)
        self.assertEqual(hits[0]["source"], "pack")

    def test_case_ask_answers_from_the_case(self):
        import case_intel
        report = ("Incident report. On 3 March 2026 the attacker logged in over RDP from 203.0.113.77 with the account "
                  "svc_backup and installed AnyDesk. Data was copied to mega.nz. Recommendation: reset passwords.").encode() * 3
        res = case_intel.import_report(report, "incident.txt", "tester", self.cfg)
        cid = res["id"] if "id" in res else res["case"]["id"]
        code, body, _ = self.raw("POST", "/api/cases/ask", js({"id": cid, "question": "Which account did the attacker use for RDP?"}), HJ)
        self.assertEqual(code, 200)
        self.assertIn(b"svc_backup", body)
        self.assertEqual(self.raw("POST", "/api/cases/ask", js({"id": 99999, "question": "x"}), HJ)[0], 404)


if __name__ == "__main__":
    unittest.main()


class AdminCsvDownloads(UsersAndAccess):
    """CSV exports: administrators may always download them; others follow the download setting."""
    CFG = {"session_secret": "s" * 64, "downloads": "off", "report_download": "policy"}

    def test_roles_privileges_and_downloads(self):      # the inherited scenario is covered by UsersAndAccess
        pass

    def test_admin_csv_with_downloads_off(self):
        self.assertEqual(self.post("/api/users/save", {"username": "boss", "role": "admin", "password": "boss-pass-12345"})[0], 200)
        admin = self.login("boss", "boss-pass-12345")
        self.assertEqual(self.post("/api/users/save", {"username": "an2", "role": "analyst", "password": "an2-pass-12345"}, admin)[0], 200)
        an = self.login("an2", "an2-pass-12345")
        me = json.loads(self.get("/api/status", admin)[1])["me"]
        self.assertTrue(me["can_download_csv"])
        self.assertFalse(me["can_download"])
        for path in ("/api/hunt/export?q=", "/api/trust/export?format=csv", "/api/monitor/export"):
            code, body, r = self.get(path, admin)
            self.assertEqual(code, 200, (path, body[:120]))
            self.assertIn(".csv", r.getheader("Content-Disposition") or "")
            self.assertEqual(self.get(path, an)[0], 403, path)
        self.assertFalse(json.loads(self.get("/api/status", an)[1])["me"]["can_download_csv"])
        # JSON exports still follow the download setting, also for administrators
        self.assertEqual(self.get("/api/trust/export?format=json", admin)[0], 403)
        # the administrator can allow CSV exports for other users; analysts cannot change it
        self.assertEqual(self.post("/api/admin/settings", {"csv_download": "all"}, an)[0], 403)
        self.assertEqual(self.post("/api/admin/settings", {"csv_download": "bogus"}, admin)[0], 400)
        code, d, _ = self.post("/api/admin/settings", {"csv_download": "all"}, admin)
        self.assertEqual((code, d), (200, {"csv_download": "all"}))
        self.assertEqual(json.loads(self.get("/api/users", admin)[1])["csv_download"], "all")
        self.assertTrue(json.loads(self.get("/api/status", an)[1])["me"]["can_download_csv"])
        self.assertEqual(self.get("/api/hunt/export?q=", an)[0], 200)
        self.assertEqual(self.get("/api/trust/export?format=json", an)[0], 403)    # only CSV is opened
        self.assertEqual(self.cfg.get("downloads"), "off")                         # the file-download setting is untouched
        self.post("/api/admin/settings", {"csv_download": "admin"}, admin)
        self.assertEqual(self.get("/api/hunt/export?q=", an)[0], 403)
