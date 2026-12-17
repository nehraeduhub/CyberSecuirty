"""Threat-hunting store, query language, retro-hunt, Sigma, AI hunt agent, EVTX reader and domain forensics."""
import json
import os
import random
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import config_store  # noqa: E402
import domain_forensics  # noqa: E402
import evtx  # noqa: E402
import evtx_writer as w  # noqa: E402
import hunt  # noqa: E402
import hunt_agent  # noqa: E402
import hunt_api  # noqa: E402
import sigma  # noqa: E402
import trust  # noqa: E402
from domain_fixtures import write_all  # noqa: E402
from test_security import ServerCase  # noqa: E402
from test_siem_platform import DEMO_TRUST, Isolated  # noqa: E402

CSV = """timestamp,host,src_ip,dst_ip,user,event_id,process,command,message
2026-10-01T10:00:00Z,WEB01,203.0.113.7,192.0.2.10,admin,4625,,,failed logon
2026-10-01T10:00:05Z,WEB01,203.0.113.7,192.0.2.10,root,4625,,,failed logon
2026-10-01T10:00:09Z,WEB01,203.0.113.7,192.0.2.10,guest,4625,,,failed logon
2026-10-01T10:01:00Z,WEB01,203.0.113.7,192.0.2.10,admin,4624,,,successful logon
2026-10-01T11:00:00Z,WS01,192.0.2.20,198.51.100.9,alice,4688,powershell.exe,powershell -enc SQBFAFgA,process created
2026-10-01T11:05:00Z,WS01,192.0.2.20,,alice,4688,cmd.exe,=cmd|' /C calc'!A0,formula in command
2026-10-02T09:00:00Z,WS02,10.0.0.5,,bob,4688,net.exe,net group "domain admins" /domain,mimikatz seen
"""


class StoreBase(Isolated):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        (config_store.CONFIG_DIR / "trusted_assets.json").write_text(json.dumps(DEMO_TRUST))
        hunt._inv["inv"] = None
        src = cls.tmp / "siem"
        src.mkdir()
        (src / "export.csv").write_text(CSV)
        cls.src = src
        cls.imp = hunt.import_files([src], "siem-history", "tester")

    @classmethod
    def tearDownClass(cls):
        hunt._inv["inv"] = None
        super().tearDownClass()

    def q(self, text, **kw):
        return hunt.query(text, **kw)


class ImportAndQueryTests(StoreBase):
    def test_import_and_dedupe(self):
        self.assertEqual(hunt.stats()["events"], 7)
        again = hunt.import_files([self.src], "siem-history", "tester")
        self.assertEqual(hunt.stats()["events"], 7, "the same file (SHA-256) is never imported twice")
        self.assertTrue(again.get("skipped"))
        self.assertEqual(os.stat(hunt.db_path()).st_mode & 0o777, 0o600)

    def test_basic_queries(self):
        self.assertEqual(self.q("event_id=4625")["total"], 3)
        self.assertEqual(self.q("event_id in (4624, 4625)")["total"], 4)
        self.assertEqual(self.q("user=adm*")["total"], 2)
        self.assertEqual(self.q("src_ip=203.0.113.0/24 AND NOT event_id=4625")["total"], 1)
        self.assertEqual(self.q('command~"-enc\\s"')["total"], 1)
        self.assertEqual(self.q("mimikatz")["total"], 1)
        self.assertEqual(self.q('"domain admins"')["total"], 1)
        self.assertEqual(self.q("after=2026-10-02")["total"], 1)

    def test_backslashes_in_quoted_values(self):
        for q in ('process="C:\\Windows\\x.exe"', 'process="C:\\\\Windows\\\\x.exe"'):
            self.assertEqual(hunt.tokenize(q)[2], ("str", "C:\\Windows\\x.exe"), q)
        self.assertEqual(hunt.tokenize('m="a\\"b"')[2], ("str", 'a"b'))

    def test_not_keeps_rows_with_empty_fields(self):
        # SQL NOT NULL semantics must not silently drop rows where the field is empty
        total = self.q("*")["total"] if self.q("*").get("total") else 7
        with_proc = self.q("process=powershell.exe")["total"]
        self.assertEqual(self.q("NOT process=powershell.exe")["total"] + with_proc, total)

    def test_trust_classes(self):
        ext = {r["src_ip"] for r in self.q("src_ip=@external")["rows"]}
        self.assertEqual(ext, {"203.0.113.7"})
        self.assertNotIn("192.0.2.20", ext, "trusted LAN never shows as external")
        self.assertIn("192.0.2.20", {r["src_ip"] for r in self.q("src_ip=@trusted")["rows"]})

    def test_pipes(self):
        r = self.q("event_id=4625 | dcount user by src_ip | where dcount >= 3")
        self.assertEqual(r["rows"][0]["src_ip"], "203.0.113.7")
        self.assertEqual(list(r["rows"][0].values())[-1], 3, r["rows"])
        r = self.q("* | count by host | sort -count | head 1")
        self.assertEqual(r["rows"][0]["host"], "WEB01")
        self.assertTrue(self.q("* | timechart span=1h count")["rows"])

    def test_injection_is_rejected_or_parameterised(self):
        for bad in ("user='x' OR 1=1 --", "event_id=1; DROP TABLE events", "user=\"a\") OR (1=1",
                    "badfield=1", "* | sort id; DELETE FROM events", "src_ip~\"(a+)+$\""):
            try:
                r = self.q(bad)
                self.assertLessEqual(r["total"], 7)
            except hunt.HuntError:
                pass
        self.assertEqual(hunt.stats()["events"], 7, "store unchanged")

    def test_timeline_and_event(self):
        tl = hunt.timeline("ip", "203.0.113.7")
        self.assertEqual(tl["total"], 4)
        self.assertEqual(tl["trust"]["category"], "public_unknown")
        ev = hunt.event(tl["events"][0]["id"])
        self.assertEqual(ev["src_ip"], "203.0.113.7")

    def test_packs_and_saved_hunts(self):
        for p in hunt.PACKS:
            hunt.run_pack(p["id"])        # every pack compiles and runs
        hid = hunt.save_hunt({"name": "spray", "query": "event_id=4625"}, "tester")
        first = hunt.run_hunt(hid)
        second = hunt.run_hunt(hid)
        self.assertEqual(first["total"], 3)
        self.assertEqual(second["new"], 0, "rerun reports only rows not seen before")
        hunt.delete_hunt(hid, "tester")

    def test_csv_export_guard(self):
        self.assertEqual(hunt_api._csv_safe("=cmd|' /C calc'!A0"), "'=cmd|' /C calc'!A0")
        self.assertEqual(hunt_api._csv_safe("+1"), "'+1")
        self.assertEqual(hunt_api._csv_safe("normal"), "normal")


class RetroHuntTests(StoreBase):
    def test_trusted_and_private_indicators_are_skipped(self):
        iocs = {"ip": {"203.0.113.7": {"value": "203.0.113.7", "source": "feed"},
                       "192.0.2.20": {"value": "192.0.2.20", "source": "feed"},       # trusted LAN
                       "10.0.0.5": {"value": "10.0.0.5", "source": "feed"}},          # private, from a feed
                "domain": {}, "url": {}, "hash": {}}
        res = hunt.retro_hunt(iocs=iocs)
        self.assertEqual(res["by_type"].get("ip"), 4)
        self.assertEqual(res["trusted_skipped"], 2)
        vals = {h["ioc_value"] for h in hunt.ioc_hits()["hits"]}
        self.assertEqual(vals, {"203.0.113.7"})
        self.assertEqual(hunt.retro_hunt(iocs=iocs)["new"], 0, "hits are recorded once")
        own = {"ip": {"10.0.0.5": {"value": "10.0.0.5", "source": "LOCAL-verdicts"}}, "domain": {}, "url": {}, "hash": {}}
        self.assertEqual(hunt.retro_hunt(iocs=own)["new"], 1, "your own verdicts may flag private hosts")


class SigmaTests(StoreBase):
    RULE = """
title: Encoded PowerShell
id: 11111111-2222-3333-4444-555555555555
logsource: {product: windows, category: process_creation}
tags: [attack.execution, attack.t1059.001]
level: high
detection:
  sel:
    Image|endswith: '\\\\powershell.exe'
    CommandLine|contains: ' -enc '
  sel2:
    process: powershell.exe
    command|contains: '-enc'
  filter:
    User: 'svc_backup'
  condition: (sel or sel2) and not filter
"""

    def test_builtin_yaml_and_run(self):
        rule = sigma.yaml_load(self.RULE)
        self.assertEqual(rule["detection"]["condition"], "(sel or sel2) and not filter")
        res = sigma.run_rule(self.RULE)
        self.assertEqual(res["total"], 1, res.get("sql_where"))

    def test_save_coverage_and_bad_rule(self):
        sigma.save_rule(self.RULE, "tester")
        self.assertTrue(any(r["title"] == "Encoded PowerShell" for r in sigma.load_rules()))
        cov = sigma.coverage()
        self.assertTrue(cov)
        with self.assertRaises(sigma.SigmaError):
            sigma.run_rule("title: x\ndetection:\n  sel: {a: 1}\n  condition: nope\n")


class HuntAgentTests(StoreBase):
    def test_tool_loop_and_citation_check(self):
        replies = iter(['{"tool": "search", "query": "event_id=4624"}',
                        '{"answer": "Spray then success [EV-4] and also [EV-999999]"}'])
        seen = []
        res = hunt_agent.run("Did the spray succeed?", lambda msgs: next(replies), emit=seen.append)
        self.assertIn("EV-4", res["answer"])
        self.assertEqual(res["validation"]["unknown"], [999999], "invented evidence ids are flagged")
        self.assertTrue(any(e.get("type") == "answer" for e in seen))


class EvtxReaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.paths = write_all(cls.tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_parse_fields(self):
        recs = list(evtx.Reader(self.tmp / "Security.evtx"))
        self.assertTrue(evtx.is_evtx(self.tmp / "Security.evtx"))
        first = recs[0]
        self.assertEqual(str(first["EventID"]), "4625")
        self.assertEqual(first["Channel"], "Security")
        self.assertEqual(first["Data"]["IpAddress"], "203.0.113.50")
        self.assertEqual([r["EventRecordID"] for r in recs], list(range(1, len(recs) + 1)))

    def test_recovers_chunks_beyond_header_count(self):
        p = self.tmp / "short.evtx"
        evs = [w.ev(4624, "Security", "DC", "2026-10-01T00:00:%02d" % (i % 60), TargetUserName=f"u{i}") for i in range(90)]
        w.write(p, evs, per_chunk=45, declared_chunks=1, dirty=True)
        r = evtx.Reader(p)
        self.assertEqual(len(list(r)), 90)
        self.assertGreaterEqual(r.stats["chunks_recovered"], 1)

    def test_fuzzed_files_never_crash(self):
        data = (self.tmp / "System.evtx").read_bytes()
        rnd = random.Random(7)
        p = self.tmp / "fuzz.evtx"
        for _ in range(150):
            b = bytearray(data)
            for _ in range(rnd.randint(1, 40)):
                b[rnd.randrange(len(b))] = rnd.randrange(256)
            p.write_bytes(bytes(b))
            try:
                list(evtx.Reader(p))
            except evtx.EvtxError:
                pass


class DomainForensicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        write_all(cls.tmp)
        paths = [(cls.tmp / n, n) for n in ("Security.evtx", "System.evtx", "Sysmon.evtx")]
        cls.res = domain_forensics.analyse_files(paths, trust=trust.Inventory(json.loads(json.dumps(DEMO_TRUST))))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_verdict_and_detections(self):
        r = self.res
        self.assertEqual(r["verdict"]["level"], "critical")
        ids = {f["id"] for f in r["findings"]}
        for want in ("dcsync", "kerberoasting", "asreproast", "password_spray", "spray_success", "priv_group_add",
                     "log_cleared", "adminsdholder", "ntds_dump", "lateral_fanout", "pass_the_hash"):
            self.assertIn(want, ids)
        dcsync = next(f for f in r["findings"] if f["id"] == "dcsync")
        self.assertNotIn("DC02$", json.dumps(dcsync), "replication by a domain controller is not DCSync")
        for f in r["findings"]:
            self.assertTrue(f["evidence"], f["id"])

    def test_evidence_untouched_and_report(self):
        for f in self.res["files"]:
            self.assertEqual(f["sha256_before"], f["sha256_after"])
        md = domain_forensics.markdown(self.res, "case")
        self.assertIn("DCSync", md)
        self.assertTrue(domain_forensics.load_playbook()["phases"])


class HuntHttpTests(ServerCase):
    CFG = {"host": "0.0.0.0", "access_token": "tok-hunt-123456"}

    def test_auth_required_and_csrf(self):
        for path in ("/api/hunt/stats", "/api/forensics/cases", "/api/hunt/export?q=*"):
            self.assertEqual(self.raw("GET", path)[0], 401, path)
        code, page, _ = self.raw("GET", "/hunt")
        self.assertNotIn(b"/api/hunt/", page, "signed-out visitors get the login page, not the hunt window")
        auth = {"X-Agent-Token": "tok-hunt-123456"}
        code, _, r = self.raw("GET", "/hunt", headers=auth)
        self.assertEqual((code, r.getheader("Location")), (302, "/#hunt"), "hunting is a page of the main window")
        code, page, _ = self.raw("GET", "/", headers=auth)
        self.assertIn(b'id="page-hunt"', page)
        self.assertIn(b'data-page="hunt"', page)
        self.assertNotIn(b'window.open("/hunt"', page, "no pop-up window any more")
        self.assertEqual(self.raw("GET", "/api/hunt/stats", headers=auth)[0], 200)
        body = json.dumps({"q": "*"}).encode()
        self.assertEqual(self.raw("POST", "/api/hunt/query", body, {"Content-Type": "application/json"})[0], 401)
        code, _, _ = self.raw("POST", "/api/hunt/query", body, dict(auth, **{"Content-Type": "text/plain"}))
        self.assertIn(code, (400, 403, 415))
        code, data, _ = self.raw("POST", "/api/hunt/query", body, dict(auth, **{"Content-Type": "application/json"}))
        self.assertEqual(code, 200, data)

    def test_case_ids_cannot_escape(self):
        auth = {"X-Agent-Token": "tok-hunt-123456"}
        for cid in ("../../config", "..%2f..%2fconfig", "x" * 16):
            code, _, _ = self.raw("GET", f"/api/forensics/report?id={cid}", headers=auth)
            self.assertIn(code, (400, 404), cid)



class AllLogTypesTests(Isolated):
    """.evtx and .zip in the normal log analysis, new log-source classes, SOC tool recommendations."""

    def test_evtx_and_zip_in_log_analysis(self):
        import io
        import zipfile
        import pipeline
        ev = self.tmp / "ev"
        ev.mkdir()
        write_all(ev)
        inner = io.BytesIO()
        with zipfile.ZipFile(inner, "w") as z:
            z.write(ROOT / "samples" / "auth.log", "nested/auth.log")
        bundle = self.tmp / "bundle.zip"
        with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(ev / "Security.evtx", "dc01/Security.evtx")
            z.writestr("../../escape.csv", "a,b,c\n1,2,3\n")
            z.writestr("inner.zip", inner.getvalue())
        res = pipeline.to_json(pipeline.analyze_files([(bundle, "bundle.zip")], learn_baseline=False,
                                                      inventory=trust.Inventory(json.loads(json.dumps(DEMO_TRUST)))))
        files = {i["file"]: i for i in res["ingestion"]}
        self.assertEqual(files["bundle.zip/dc01/Security.evtx"]["format"], "evtx")
        self.assertEqual(files["bundle.zip/dc01/Security.evtx"]["probable_source"][0], "windows")
        self.assertIn("bundle.zip/inner.zip/nested/auth.log", files)
        self.assertFalse(any("escape" in f for f in files), "path-traversal member skipped")
        self.assertFalse((self.tmp / "escape.csv").exists())
        titles = " ".join(f["title"] for f in res["findings"])
        self.assertIn("Security log cleared", titles)
        self.assertIn("SSH brute-force", titles)
        self.assertFalse(list(config_store.UPLOAD_DIR.glob("unzip-*")), "temporary extraction removed")
        # hunting import of the same archive
        imp = hunt.import_files([bundle], "zip", "tester")
        self.assertGreater(imp["events"], 90)
        self.assertFalse(list(hunt.db_path().parent.glob("unzip-*")))

    def test_zip_bomb_and_encrypted_members_refused(self):
        import zipfile
        import archives
        bomb = self.tmp / "bomb.zip"
        with zipfile.ZipFile(bomb, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("big.log", b"A" * (60 * 1024 * 1024))
        members, errors = archives.expand(bomb, self.tmp / "out", "bomb.zip")
        self.assertEqual(members, [])
        self.assertIn("compression ratio", errors[0])
        saved = archives.MAX_TOTAL
        archives.MAX_TOTAL = 1000
        try:
            with zipfile.ZipFile(self.tmp / "big.zip", "w") as z:
                z.writestr("a.log", "x" * 5000)
            members, errors = archives.expand(self.tmp / "big.zip", self.tmp / "out2", "big.zip")
            self.assertEqual(members, [])
            self.assertTrue(errors)
        finally:
            archives.MAX_TOTAL = saved

    def test_more_log_sources_are_recognised(self):
        import parsers
        cases = {
            '{"eventSource":"iam.amazonaws.com","eventName":"CreateUser","sourceIPAddress":"203.0.113.9","awsRegion":"us-east-1"}': "cloud",
            '{"kind":"Event","apiVersion":"audit.k8s.io/v1","verb":"create","objectRef":{"resource":"pods"}}': "k8s",
            "Oct 18 01:00:00 mx1 postfix/smtpd[123]: connect from unknown[203.0.113.5]": "email",
            '{"ts":1,"uid":"CHhAvVGS1DHFjwGM9","id.orig_h":"10.0.0.5","id.resp_h":"203.0.113.9","conn_state":"SF"}': "ndr",
            "ModSecurity: Access denied with code 403 (phase 2). [id \"942100\"] [msg \"SQL Injection\"]": "waf",
            "Oct 18 01:00:00 dhcp1 dhcpd[77]: DHCPACK on 10.0.0.50 to aa:bb:cc:dd:ee:ff via eth0": "dhcp",
        }
        for line, want in cases.items():
            ev = list(parsers.iter_text(line))
            self.assertEqual(ev[0]["source_type"], want, line)

    def test_soc_recommendations(self):
        import soc_tools
        import pipeline
        res = pipeline.to_json(pipeline.analyze_files([(p, p.name) for p in sorted((ROOT / "samples" / "siem").glob("*"))
                                                       if p.suffix in (".csv", ".jsonl", ".json", ".cef", ".log", ".xml")],
                                                      learn_baseline=False,
                                                      inventory=trust.Inventory(json.loads(json.dumps(DEMO_TRUST)))))
        soc = res["soc"]
        names = [t["name"] for t in soc["tools"]]
        for want in ("SOAR", "NDR", "EDR / XDR", "SIEM", "Firewall / WAF / proxy / DNS", "Identity (IAM / PAM)"):
            self.assertIn(want, names)
        block = soc["artefacts"]["blocklist"]["ips"]
        self.assertTrue(block)
        trusted = set(res["iocs"]["trusted"]) | {"192.0.2.22", "192.0.2.10"}
        self.assertFalse(trusted & set(block), "trusted networks are never in a block list")
        self.assertTrue(all(f"[{ip}]" in soc["artefacts"]["suricata"] for ip in block))
        self.assertIn("index=*", soc["artefacts"]["queries"]["splunk"])
        hunt.compile_query(soc["artefacts"]["queries"]["hunt"])          # the generated hunt query is valid
        json.loads(soc["artefacts"]["soar_playbook"])
        self.assertIn("## SOC tool recommendations", soc_tools.markdown(soc))
        # nothing to recommend for a clean log
        clean = soc_tools.recommend([], [])
        self.assertEqual(clean["tools"], [])


if __name__ == "__main__":
    unittest.main()
