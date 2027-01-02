"""VAPT toolkit: catalog, registry, authorization gate, runner and OWASP/CIS reports."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vapt.tools import authorization as authz  # noqa: E402
from vapt.tools import parsers, registry, runner  # noqa: E402


class CatalogAndRegistry(unittest.TestCase):
    def test_catalog_loads_and_validates(self):
        tools = registry.all_tools()
        self.assertGreater(len(tools), 15)
        for t in tools:
            self.assertIn(t["mode"], registry.MODES)
            self.assertTrue(t["binaries"])
            if t["mode"] in registry.RUNNABLE_MODES:
                self.assertTrue(t["run"], f"{t['key']} runnable but has no run template")
                self.assertIn(t["parser"], parsers.PARSERS, t["key"])

    def test_unique_keys_and_categories(self):
        keys = [t["key"] for t in registry.all_tools()]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertIn("nmap", keys)
        self.assertIn("nuclei", keys)
        # aggressive tools exist but are advisory only (this build: VA/web + net active)
        for k in ("metasploit", "hydra", "netexec", "aircrack"):
            self.assertEqual(registry.by_key(k)["mode"], "advisory", k)

    def test_readiness_and_missing(self):
        rows = registry.readiness()
        self.assertEqual(len(rows), len(registry.all_tools()))
        self.assertTrue(all(set(r) >= {"key", "installed", "mode", "owasp"} for r in rows))
        # nothing advisory is runnable
        self.assertFalse(any(r["runnable"] and r["mode"] == "advisory" for r in rows))

    def test_yaml_parser_inline_list(self):
        items = registry.parse_yaml("- key: x\n  binaries: [a, b, c]\n  name: X\n")
        self.assertEqual(items[0]["binaries"], ["a", "b", "c"])


class AuthorizationGate(unittest.TestCase):
    def test_requires_confirmation_and_scope(self):
        with self.assertRaises(authz.AuthorizationError):
            authz.build({"authorised": False})
        with self.assertRaises(authz.AuthorizationError):
            authz.build({"authorised": True, "assessor": "A", "client": "C", "ref": "R"})  # no scope
        with self.assertRaises(authz.AuthorizationError):
            authz.build({"authorised": True, "assessor": "A", "client": "C", "scope": "x.com"})  # no ref

    def test_scope_and_in_scope_check(self):
        auth = authz.build({"authorised": True, "assessor": "A", "client": "C", "ref": "ENG-1",
                            "scope": "example.com, 10.0.0.5, https://app.example.com/login"})
        self.assertEqual(set(auth["hosts"]), {"example.com", "10.0.0.5", "app.example.com"})
        authz.check(auth, "example.com")                       # in scope: ok
        with self.assertRaises(authz.AuthorizationError):
            authz.check(auth, "not-in-scope.com")              # blocked
        self.assertTrue(authz.is_private("10.0.0.5"))
        self.assertFalse(authz.is_private("example.com"))


class RunnerGating(unittest.TestCase):
    def setUp(self):
        self.auth = authz.build({"authorised": True, "assessor": "RJ", "client": "Acme", "ref": "ENG-2",
                                "scope": "example.com"})

    def test_missing_tools_are_skipped_not_run(self):
        res = runner.run_toolscan({"id": "unit0001aaaa"}, self.auth, {"categories": ["net", "web", "vuln"]},
                                  is_installed={})                # nothing installed
        self.assertEqual(res["ran"], [])
        self.assertTrue(res["skipped"])
        self.assertTrue(all("not installed" in s["reason"] for s in res["skipped"]))
        self.assertTrue(any(a["key"] == "metasploit" for a in res["advisory"]))

    def test_runs_installed_tool_and_normalizes(self):
        t = registry.by_key("whatweb")
        saved = t["run"]
        t["run"] = "printf %s Server:nginx"                      # harmless stand-in
        try:
            res = runner.run_toolscan({"id": "unit0002bbbb"}, self.auth, {"keys": ["whatweb"]},
                                      is_installed={"whatweb": True})
        finally:
            t["run"] = saved
        self.assertEqual(len(res["ran"]), 1)
        self.assertEqual(res["ran"][0]["target"], "example.com")
        self.assertTrue(res["findings"])
        import config_store
        self.assertTrue((config_store.DATA_DIR / "vapt" / "logs" / "unit0002bbbb").exists())

    def test_out_of_scope_target_never_runs(self):
        # a scope host the auth does not cover is refused inside the runner gate
        t = registry.by_key("whatweb")
        self.auth["hosts"] = []                                  # force every target out of scope
        res = runner.run_toolscan({"id": "unit0003cccc"}, self.auth, {"keys": ["whatweb"]},
                                  is_installed={"whatweb": True})
        self.assertEqual(res["ran"], [])
        self.assertTrue(any("outside the authorised scope" in s["reason"] for s in res["skipped"]))

    def tearDown(self):
        import shutil
        import config_store
        for jid in ("unit0001aaaa", "unit0002bbbb", "unit0003cccc"):
            shutil.rmtree(config_store.DATA_DIR / "vapt" / "logs" / jid, ignore_errors=True)


class Parsers(unittest.TestCase):
    def test_nmap_nuclei_sslscan_normalize(self):
        tgt = {"host": "1.2.3.4", "raw": "1.2.3.4", "url": ""}
        nmap = registry.by_key("nmap")
        xml = ('<nmaprun><host><address addr="1.2.3.4"/><ports><port portid="443" protocol="tcp">'
               '<state state="open"/><service name="https"/></port></ports></host></nmaprun>')
        f = parsers.parse(nmap, "", xml, tgt)
        self.assertTrue(any("open port" in x.title for x in f))

        nuclei = registry.by_key("nuclei")
        jl = '{"info":{"name":"CVE-2021-1","severity":"high"},"host":"1.2.3.4","matched-at":"x"}'
        f = parsers.parse(nuclei, "", jl, tgt)
        self.assertEqual(f[0].severity, "high")

        ssl = registry.by_key("sslscan")
        f = parsers.parse(ssl, "TLSv1.0   enabled\nAccepted  TLSv1.0  112 bits  3DES-CBC", "", tgt)
        self.assertTrue(any("Weak" in x.title for x in f))

    def test_parser_never_crashes(self):
        f = parsers.parse(registry.by_key("nikto"), "garbage-not-json", "still-not-json", {"host": "h", "raw": "h"})
        self.assertIsInstance(f, list)


class Reports(unittest.TestCase):
    def _job(self):
        from vapt.scanner.models import Finding, ScanResult
        live = ScanResult(target="example.com", normalized_url="example.com")
        live.add(Finding(title="Exposed .git", severity="medium", category="External tool: Nuclei",
                         description="git exposed", evidence="http://example.com/.git/", affected="example.com",
                         references=["WSTG-CONF-05", "CIS: web server hardening"], check="tool:nuclei"))
        live.meta["toolkit"] = {"authorization": {"assessor": "RJ", "client": "Acme", "reference": "ENG-3",
                                                   "hosts": ["example.com"], "confirmed": True, "created": "2027-01-02T00:00:00+00:00"},
                                "ran": [{"name": "Nuclei", "category": "vuln", "target": "example.com", "findings": 1}],
                                "skipped": [{"name": "Nmap", "reason": "not installed", "install": "apt install nmap"}],
                                "advisory": [{"name": "Metasploit Framework", "category": "exploit", "note": "manual"}]}
        return {"id": "rep0001dddd", "kind": "toolscan", "mode": "vapt", "target": "example.com",
                "actor": "t", "client": "Acme", "assessor": "RJ", "ref": "ENG-3", "result": live.to_dict()}

    def test_html_report_groups_owasp_and_lists_coverage(self):
        from vapt.report.html_generator import build_html
        html = build_html(self._job())
        self.assertIn("Findings by OWASP", html)
        self.assertIn("WSTG-CONF-05", html)
        self.assertIn("ENG-3", html)
        self.assertIn("Metasploit", html)           # advisory listed
        self.assertIn("Nmap", html)                 # skipped listed

    def test_pdf_report_has_toolkit_section(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("reportlab not installed")
        import os
        import tempfile
        from vapt.report.pdf_generator import build_report
        out = os.path.join(tempfile.mkdtemp(), "r.pdf")
        build_report(self._job()["result"], out, client_name="Acme", assessor="RJ", engagement_ref="ENG-3")
        self.assertGreater(os.path.getsize(out), 5000)


if __name__ == "__main__":
    unittest.main()
