"""Case Builder: turn the evidence collected from a compromised system into a case study and a forensic report.

Upload the collected logs (.evtx, syslog, firewall / proxy / DNS / VPN exports, .zip of a triage collection),
images (screenshots and photographed documents are OCR'd; memory and disk images are hashed and searched for the
case indicators) and reports (WinAudit / system audit, CERT-In notice, earlier reports: PDF, HTML, DOCX, TXT, scanned
PDF). The build runs in the background, one at a time, and every step is written to a progress log with the
elapsed time and an estimate of the time left:

  intake     hash every file (SHA-256), expand .zip files safely, classify each file
  documents  read reports and images (OCR for scanned pages and screenshots), parse system audit reports
  logs       full Log Analysis of the log files (stored in History, findings go to the Alert Queue)
  evtx       domain-compromise forensics on .evtx files
  hunt       index the events for Threat Hunting (duplicates skipped), auto-hunt, IoC retro-hunt
  intel      type of crime, actor, malware, ATT&CK, patterns, weaknesses, indicators (Case Library extractor)
  images     search memory / disk images for the case indicators (ASCII and UTF-16)
  correlate  one timeline, ATT&CK flow, proof table, log coverage, evidence gaps, conclusions, actions
  ai         the local AI (Ollama / LM Studio) writes the narrative from these facts; every sentence it writes is
             checked, and a sentence naming an IP, domain, hash, host or year that is not in the facts is dropped.
             Without the AI the narrative is written from rules.
  reports    case study (same chapters as the Case Library case studies) and forensic report: HTML, Markdown, PDF
  library    the case study is added to the Case Library and hunted against the imported logs

Everything stays on this machine. The uploaded files are only read: they are hashed again at the end and the
evidence register records whether each hash is unchanged.
"""
import email
import email.policy
import hashlib
import os
import io as io_mod
import json
import queue
import re
import shutil
import sqlite3
import threading
import time
import traceback
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import case_intel
import compromise_guide
import config_store
import email_forensics
import ocr

STAGES = [("intake", "Intake & hashing"), ("documents", "Reports, images & OCR"), ("email", "E-mail forensics"),
          ("logs", "Log analysis"),
          ("evtx", "EVTX forensics"), ("hunt", "Threat hunting"), ("intel", "Intelligence extraction"),
          ("images", "Memory / disk image search"), ("correlate", "Correlation"), ("ai", "Local AI narrative"),
          ("reports", "Case study & reports"), ("library", "Case Library")]
KINDS = {"system": "Compromised system", "email": "E-mail incident (phishing / spoofing / BEC)"}
EMAIL_EXT = (".eml", ".msg", ".mbox", ".emlx")
STAGE_NAMES = dict(STAGES)

LOG_EXT = (".evtx", ".log", ".jsonl", ".json", ".xml", ".cef", ".leef", ".syslog", ".tsv")
DOC_EXT = (".pdf", ".html", ".htm", ".xhtml", ".docx", ".md", ".eml")
AMBIG_EXT = (".txt", ".csv", ".out", "")
RISKY_ATTACH = (".exe", ".scr", ".js", ".jse", ".vbs", ".vbe", ".hta", ".lnk", ".iso", ".img", ".vhd", ".zip", ".rar",
                ".7z", ".docm", ".xlsm", ".pptm", ".bat", ".cmd", ".ps1", ".msi", ".dll", ".jar", ".one", ".chm")
TS_LINE = re.compile(r"^\s*(?:<\d{1,3}>|\{|\[?\d{4}-\d\d-\d\d[T ]\d\d:|[A-Z][a-z]{2}\s+\d{1,2}\s+\d\d:\d\d|"
                     r"\d{1,2}/\d{1,2}/\d{2,4}[ ,]+\d{1,2}:\d\d|CEF:|LEEF:|\d{10}(?:\.\d+)?\s)")
KV_LINE = re.compile(r"(?:\b[\w.-]+=[^\s=]+.*){3,}")

_lock = threading.RLock()
_q = queue.Queue()
_worker = None
_cancel = set()
_initialised = False


class Cancelled(Exception):
    pass


# ====================================================================== storage

def _root():
    d = case_intel._dir() / "builds"
    d.mkdir(exist_ok=True)
    try:
        d.chmod(0o700)
    except OSError:
        pass
    return d


def build_dir(bid):
    return _root() / str(int(bid))


def connect():
    global _initialised
    conn = sqlite3.connect(str(case_intel._dir() / "builds.db"), timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS builds(id INTEGER PRIMARY KEY, title TEXT, ref TEXT, system TEXT, notes TEXT,
            use_ai INTEGER DEFAULT 1, status TEXT, created TEXT, started TEXT, finished TEXT, actor TEXT, stage TEXT,
            pct REAL DEFAULT 0, eta INTEGER, elapsed REAL, case_id INTEGER, summary TEXT, error TEXT, plan TEXT);
        CREATE TABLE IF NOT EXISTS build_log(id INTEGER PRIMARY KEY, build INTEGER, ts TEXT, t REAL, level TEXT,
            stage TEXT, msg TEXT);
        CREATE INDEX IF NOT EXISTS ix_blog ON build_log(build, id);
    """)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(builds)")}
    for col, typ in (("kind", "TEXT DEFAULT 'system'"), ("reg_no", "TEXT"), ("deleted", "TEXT"), ("deleted_by", "TEXT")):
        if col not in cols:
            conn.execute(f"ALTER TABLE builds ADD COLUMN {col} {typ}")
    if not _initialised:
        _initialised = True
        conn.execute("UPDATE builds SET status='interrupted', error='the server stopped while this build was running "
                     "or queued: run it again' WHERE status IN ('running', 'queued')")
        conn.commit()
    try:
        (case_intel._dir() / "builds.db").chmod(0o600)
    except OSError:
        pass
    return conn


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _reg_prefix():
    try:
        import branding
        org = branding.load().get("organisation_name") or ""
    except Exception:  # noqa: BLE001
        org = ""
    letters = "".join(w[0] for w in re.findall(r"[A-Za-z]+", org)[:4]).upper()
    return letters or "CB"


def create(title, ref="", system="", notes="", use_ai=True, actor="", kind="system"):
    title = re.sub(r"\s+", " ", str(title or "")).strip()[:160]
    if not title:
        raise ValueError("give the case a title")
    kind = kind if kind in KINDS else "system"
    with _lock:
        conn = connect()
        try:
            year = datetime.now().strftime("%Y")
            tag = "EM" if kind == "email" else "CB"
            n = conn.execute("SELECT COUNT(*) FROM builds WHERE reg_no LIKE ?", (f"%-{tag}-{year}-%",)).fetchone()[0] + 1
            reg = f"{_reg_prefix()}-{tag}-{year}-{n:04d}"
            cur = conn.execute("INSERT INTO builds(title, ref, system, notes, use_ai, status, created, actor, pct, kind, reg_no) "
                               "VALUES (?,?,?,?,?,?,?,?,0,?,?)",
                               (title, str(ref or "")[:120], str(system or "")[:120], str(notes or "")[:4000],
                                int(bool(use_ai)), "draft", _now(), actor, kind, reg))
            conn.commit()
            bid = cur.lastrowid
        finally:
            conn.close()
    (build_dir(bid) / "evidence").mkdir(parents=True, exist_ok=True)
    config_store.audit(actor, "case_builder", "create", title, detail=f"build {bid}")
    return get(bid)


def _row(bid, with_deleted=False):
    conn = connect()
    try:
        r = conn.execute("SELECT * FROM builds WHERE id=?" + ("" if with_deleted else " AND deleted IS NULL"),
                         (int(bid),)).fetchone()
        return dict(r) if r else None
    finally:
        conn.close()


def evidence_files(bid):
    d = build_dir(bid) / "evidence"
    return sorted((p for p in d.iterdir() if p.is_file()), key=lambda p: p.name.lower()) if d.exists() else []


def add_evidence(bid, name, stream, length, max_bytes):
    """Stream one uploaded file into the build's evidence folder (only while the build is a draft)."""
    b = _row(bid)
    if not b:
        raise LookupError("no such build")
    if b["status"] != "draft":
        raise ValueError("evidence can only be added before the build is started")
    if length > max_bytes:
        raise ValueError(f"file is larger than {max_bytes // 1048576} MB")
    d = build_dir(bid) / "evidence"
    d.mkdir(parents=True, exist_ok=True)
    dest = d / Path(name).name
    part = d / f".{dest.name}.{os.getpid()}-{threading.get_ident()}.part"   # hidden while it is being written
    h = hashlib.sha256()
    left = length
    try:
        with open(part, "wb") as fh:
            while left > 0:
                chunk = stream.read(min(1 << 20, left))
                if not chunk:
                    break
                fh.write(chunk)
                h.update(chunk)
                left -= len(chunk)
        if left:
            raise ValueError("the upload was interrupted")
        try:
            part.chmod(0o600)
        except OSError:
            pass
        replaced = dest.exists()
        os.replace(part, dest)          # a file with the same name is overwritten
    finally:
        part.unlink(missing_ok=True)
    return {"file": dest.name, "bytes": length, "sha256": h.hexdigest(), "replaced": replaced}


def remove_evidence(bid, name):
    b = _row(bid)
    if not b or b["status"] != "draft":
        raise ValueError("evidence can only be removed before the build is started")
    p = build_dir(bid) / "evidence" / Path(name).name
    if p.exists():
        p.unlink()
        return True
    return False


def get(bid, since=0):
    b = _row(bid)
    if not b:
        return None
    conn = connect()
    try:
        logs = [dict(r) for r in conn.execute("SELECT id, ts, t, level, stage, msg FROM build_log WHERE build=? AND id>? "
                                               "ORDER BY id LIMIT 2000", (int(bid), int(since or 0)))]
    finally:
        conn.close()
    b["summary"] = json.loads(b["summary"]) if b.get("summary") else None
    b["plan"] = json.loads(b["plan"]) if b.get("plan") else None
    b["log"] = logs
    b["evidence"] = [{"name": p.name, "bytes": p.stat().st_size} for p in evidence_files(bid)]
    out = build_dir(bid) / "out"
    b["outputs"] = sorted(p.name for p in out.iterdir() if p.is_file()) if out.exists() else []
    if b["status"] == "running" and b.get("started"):
        b["elapsed"] = (datetime.now() - datetime.strptime(b["started"], "%Y-%m-%d %H:%M:%S")).total_seconds()
    b["queue_position"] = _queue_position(bid) if b["status"] == "queued" else None
    return b


def _queue_position(bid):
    with _q.mutex:
        items = list(_q.queue)
    ids = [x[0] for x in items]
    return ids.index(int(bid)) + 1 if int(bid) in ids else None


def list_builds():
    conn = connect()
    try:
        rows = [dict(r) for r in conn.execute("SELECT id, title, ref, system, status, created, started, finished, actor, "
                                               "stage, pct, eta, elapsed, case_id, error, summary, kind, reg_no FROM builds "
                                               "WHERE deleted IS NULL ORDER BY id DESC LIMIT 200")]
    finally:
        conn.close()
    for r in rows:
        s = json.loads(r.pop("summary") or "null") or {}
        r["verdict"] = {k: s.get(k) for k in ("crime_type", "severity", "findings", "indicators", "techniques",
                                              "email_verdict", "emails")} if s else None
        r["files"] = len(evidence_files(r["id"])) if r["status"] == "draft" else s.get("evidence_count")
    return rows


REGISTER_COLS = [("reg_no", "Register No."), ("kind", "Case type"), ("title", "Case"), ("ref", "Reference"),
                 ("system", "System / mailbox"), ("created", "Opened"), ("finished", "Completed"), ("duration", "Build time"),
                 ("actor", "Analyst"), ("status", "Status"), ("crime_type", "Type of crime"), ("severity", "Severity"),
                 ("email_verdict", "E-mail verdict"), ("findings", "Findings"), ("indicators", "IoCs"),
                 ("evidence", "Evidence items"), ("case_id", "Case Library #"), ("reports", "Reports")]


def register(q="", kind="", status="", year=""):
    """The case register: every build ever opened in the portal, including deleted ones (marked)."""
    conn = connect()
    try:
        rows = [dict(r) for r in conn.execute("SELECT * FROM builds ORDER BY id DESC")]
    finally:
        conn.close()
    out = []
    for r in rows:
        s = json.loads(r.get("summary") or "null") or {}
        st = "deleted" if r.get("deleted") else r["status"]
        reports = []
        od = build_dir(r["id"]) / "out"
        if od.exists():
            for d, label in (("case_study", "Case study"), ("forensic_report", "Forensic report"), ("email_report", "E-mail report")):
                if (od / f"{d}.html").exists():
                    reports.append(label)
        row = {"id": r["id"], "reg_no": r.get("reg_no") or f"CB-{r['id']:04d}", "kind": KINDS.get(r.get("kind") or "system", "Compromised system"),
               "kind_key": r.get("kind") or "system", "title": r["title"], "ref": r["ref"] or "", "system": r["system"] or s.get("system") or "",
               "created": r["created"] or "", "finished": r["finished"] or "", "duration": _dur(r["elapsed"]) if r.get("elapsed") else "",
               "actor": r["actor"] or "", "status": st, "crime_type": s.get("crime_type") or "", "severity": s.get("severity") or "",
               "email_verdict": s.get("email_verdict") or "", "findings": s.get("findings") if s else "",
               "indicators": s.get("indicators") if s else "", "evidence": s.get("evidence_count") if s else len(evidence_files(r["id"])),
               "case_id": r.get("case_id") or "", "reports": ", ".join(reports), "deleted": r.get("deleted") or "",
               "deleted_by": r.get("deleted_by") or "", "verdict": s.get("verdict") or ""}
        hay = " ".join(str(v) for v in row.values()).lower()
        if q and q.lower() not in hay:
            continue
        if kind and row["kind_key"] != kind:
            continue
        if status and row["status"] != status:
            continue
        if year and not row["created"].startswith(str(year)):
            continue
        out.append(row)
    stats = {"total": len(out), "done": sum(1 for x in out if x["status"] == "done"),
             "email": sum(1 for x in out if x["kind_key"] == "email"), "system": sum(1 for x in out if x["kind_key"] == "system"),
             "critical_high": sum(1 for x in out if x["severity"] in ("critical", "high")),
             "malicious_email": sum(1 for x in out if x["email_verdict"] == "Malicious")}
    return {"rows": out, "stats": stats, "columns": REGISTER_COLS}


def register_csv(reg):
    import csv
    buf = io_mod.StringIO()
    w = csv.writer(buf)
    w.writerow([h for _, h in REGISTER_COLS] + ["Verdict", "Deleted"])
    for r in reg["rows"]:
        w.writerow([_csv_safe(r[k]) for k, _ in REGISTER_COLS] + [_csv_safe(r["verdict"]), _csv_safe(r["deleted"])])
    return buf.getvalue()


def _csv_safe(v):
    v = "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def output(bid, doc, fmt):
    if doc not in ("case_study", "forensic_report", "email_report", "facts") or fmt not in ("html", "md", "pdf", "json"):
        return None
    p = build_dir(bid) / "out" / f"{doc}.{fmt}"
    return p if p.exists() else None


def delete(bid, actor=""):
    b = _row(bid)
    if not b:
        return False
    if b["status"] in ("running", "queued"):
        raise ValueError("cancel the build before deleting it")
    # the files go; the register keeps the record (who deleted it and when)
    shutil.rmtree(build_dir(bid), ignore_errors=True)
    conn = connect()
    try:
        conn.execute("DELETE FROM build_log WHERE build=?", (int(bid),))
        conn.execute("UPDATE builds SET deleted=?, deleted_by=? WHERE id=?", (_now(), actor or "", int(bid)))
        conn.commit()
    finally:
        conn.close()
    config_store.audit(actor, "case_builder", "delete", b["title"], detail=f"build {bid}")
    return True


def cancel(bid, actor=""):
    b = _row(bid)
    if not b or b["status"] not in ("running", "queued"):
        return False
    _cancel.add(int(bid))
    if b["status"] == "queued":
        _set(bid, status="cancelled", finished=_now())
    config_store.audit(actor, "case_builder", "cancel", b["title"], detail=f"build {bid}")
    return True


def _set(bid, **kw):
    if not kw:
        return
    conn = connect()
    try:
        conn.execute("UPDATE builds SET " + ", ".join(f"{k}=?" for k in kw) + " WHERE id=?", (*kw.values(), int(bid)))
        conn.commit()
    finally:
        conn.close()


def start(bid, cfg, actor=""):
    b = _row(bid)
    if not b:
        raise LookupError("no such build")
    if b["status"] in ("running", "queued"):
        raise ValueError("this build is already running")
    if not evidence_files(bid):
        raise ValueError("upload the evidence first")
    conn = connect()
    try:
        conn.execute("DELETE FROM build_log WHERE build=?", (int(bid),))
        conn.execute("UPDATE builds SET status='queued', pct=0, eta=NULL, stage=NULL, error=NULL, started=NULL, "
                      "finished=NULL WHERE id=?", (int(bid),))
        conn.commit()
    finally:
        conn.close()
    _cancel.discard(int(bid))
    _q.put((int(bid), dict(cfg or {}), actor or b["actor"]))
    _ensure_worker()
    config_store.audit(actor, "case_builder", "start", b["title"], detail=f"build {bid}")
    return get(bid)


def _ensure_worker():
    global _worker
    with _lock:
        if _worker is None or not _worker.is_alive():
            _worker = threading.Thread(target=_work, daemon=True, name="case-builder")
            _worker.start()


def _work():
    while True:
        bid, cfg, actor = _q.get()
        try:
            if int(bid) in _cancel:
                _cancel.discard(int(bid))
                continue
            Run(bid, cfg, actor).run()
        except Exception:  # noqa: BLE001 - the worker never dies
            traceback.print_exc()
        finally:
            _q.task_done()


def wait_idle(timeout=600):
    """Tests: wait until the queue is empty."""
    end = time.time() + timeout
    while time.time() < end:
        if _q.unfinished_tasks == 0:
            return True
        time.sleep(0.05)
    return False


# ====================================================================== the run

# rough throughput used for the first time estimate; the estimate then follows the measured speed
SPEED = {"hash": 180e6, "log": 4e6, "evtx": 9e6, "index": 6e6, "image": 160e6}


class Run:
    def __init__(self, bid, cfg, actor):
        self.bid, self.cfg, self.actor = int(bid), cfg, actor
        self.b = _row(bid)
        self.kind = self.b.get("kind") or "system"
        self.t0 = time.time()
        self.stage_key, self.stage_t0, self.frac = None, self.t0, 0.0
        self.plan = {k: 1.0 for k, _ in STAGES}
        self.done_est, self.done_real = 0.0, 0.0
        self.last_push = 0.0
        self.facts = {}
        self.dir = build_dir(bid)
        self.work = self.dir / "work"
        self.out = self.dir / "out"

    # --------------------------------------------------------------- progress
    def log(self, msg, level="info"):
        conn = connect()
        try:
            conn.execute("INSERT INTO build_log(build, ts, t, level, stage, msg) VALUES (?,?,?,?,?,?)",
                         (self.bid, _now(), round(time.time() - self.t0, 1), level, self.stage_key or "", str(msg)[:600]))
            conn.commit()
        finally:
            conn.close()

    def check(self):
        if self.bid in _cancel:
            raise Cancelled()

    def stage(self, key):
        self.check()
        if self.stage_key:
            self.done_est += self.plan.get(self.stage_key, 1)
            self.done_real += time.time() - self.stage_t0
        self.stage_key, self.stage_t0, self.frac = key, time.time(), 0.0
        self.log(f"▶ {STAGE_NAMES[key]}", "stage")
        self.push(force=True)

    def progress(self, frac, msg=None, every=0.0):
        self.frac = max(self.frac, min(0.99, float(frac)))
        if msg:
            self.log(msg)
        self.push(force=bool(msg))
        self.check()

    def estimate(self):
        total = sum(self.plan.values()) or 1
        cur = self.plan.get(self.stage_key, 0) * self.frac
        done = self.done_est + cur
        pct = max(0.0, min(99.0, 100.0 * done / total))
        elapsed = time.time() - self.t0
        speed = (self.done_real / self.done_est) if self.done_est > 3 else 1.0
        speed = min(5.0, max(0.25, speed))
        remaining = (total - done) * speed
        if pct > 5:
            remaining = 0.5 * remaining + 0.5 * elapsed * (100 - pct) / pct
        return pct, int(max(0, remaining)), elapsed

    def push(self, force=False):
        if not force and time.time() - self.last_push < 0.7:
            return
        self.last_push = time.time()
        pct, eta, elapsed = self.estimate()
        _set(self.bid, stage=self.stage_key, pct=round(pct, 1), eta=eta, elapsed=round(elapsed, 1))

    @contextmanager
    def heartbeat(self, label, expect_s):
        """For long single calls: log 'still ...' every 15 s and move the bar towards 95 % of the stage."""
        stop = threading.Event()
        t_start = time.time()

        def beat():
            n = 0
            while not stop.wait(1.0):
                n += 1
                spent = time.time() - t_start
                self.frac = max(self.frac, min(0.95, spent / max(1.0, expect_s) * 0.95))
                self.push()
                if n % 15 == 0:
                    self.log(f"… still {label} ({_dur(spent)} so far)")
        th = threading.Thread(target=beat, daemon=True)
        th.start()
        try:
            yield
        finally:
            stop.set()
            th.join(timeout=2)

    # --------------------------------------------------------------- main
    def run(self):
        _set(self.bid, status="running", started=_now(), pct=0, eta=None, error=None)
        self.log(f"Build #{self.bid} started for '{self.b['title']}'" + (f" ({self.b['ref']})" if self.b["ref"] else ""))
        try:
            shutil.rmtree(self.work, ignore_errors=True)
            shutil.rmtree(self.out, ignore_errors=True)
            self.work.mkdir(parents=True)
            self.out.mkdir(parents=True)
            self.s_intake()
            self.s_documents()
            self.s_email()
            self.s_logs()
            self.s_evtx()
            self.s_hunt()
            self.s_intel()
            self.s_images()
            self.s_correlate()
            self.s_ai()
            self.s_reports()
            self.s_library()
            self.stage_key = None
            elapsed = time.time() - self.t0
            summary = self.summary()
            _set(self.bid, status="done", finished=_now(), pct=100, eta=0, elapsed=round(elapsed, 1), stage=None,
                 summary=json.dumps(summary), case_id=self.facts.get("case_id"))
            made = "case study and e-mail forensic report" if self.kind == "email" else (
                "case study, forensic report and e-mail forensic report" if self.facts.get("email", {}).get("messages")
                else "case study and forensic report")
            self.log(f"✔ Completed in {_dur(elapsed)}: {made} {'are' if True else 'is'} ready", "done")
            config_store.audit(self.actor, "case_builder", "done", self.b["title"],
                               detail=f"build {self.bid}: {summary.get('crime_type')}, {summary.get('findings')} findings")
        except Cancelled:
            self.log("■ Cancelled by the user", "error")
            _set(self.bid, status="cancelled", finished=_now(), elapsed=round(time.time() - self.t0, 1))
        except Exception as e:  # noqa: BLE001 - recorded on the build, never kills the worker
            self.log(f"✖ Failed during {STAGE_NAMES.get(self.stage_key, self.stage_key)}: {e}", "error")
            self.log(traceback.format_exc()[-1500:], "debug")
            _set(self.bid, status="error", finished=_now(), error=str(e)[:500], elapsed=round(time.time() - self.t0, 1))
        finally:
            _cancel.discard(self.bid)
            shutil.rmtree(self.work, ignore_errors=True)

    def summary(self):
        f = self.facts
        return {"crime_type": f["crime_type"], "severity": f["severity"], "findings": len(f["findings"]),
                "indicators": len([i for i in f["indicators"] if i["hunt"]]), "techniques": len(f["techniques"]),
                "evidence_count": len(f["evidence"]), "events": f["logs"].get("events", 0) + f["evtx"].get("events", 0),
                "narrative_by": f["narrative"]["by"], "case_id": f.get("case_id"), "verdict": f["verdict"],
                "gaps_p1": sum(1 for p in f["gaps"] for i in p["items"] if not i["provided"] and i["priority"] == "P1"),
                "kind": self.kind, "system": f.get("system"), "emails": len((f.get("email") or {}).get("messages") or []),
                "email_verdict": ((f.get("email") or {}).get("overall") or {}).get("verdict") if (f.get("email") or {}).get("messages") else ""}

    # --------------------------------------------------------------- stage: intake
    def s_intake(self):
        import archives
        self.stage("intake")
        files = evidence_files(self.bid)
        total = sum(p.stat().st_size for p in files) or 1
        self.log(f"{len(files)} files uploaded, {_size(total)} in total")
        done, ev = 0, []
        for i, p in enumerate(files):
            sha = _sha256(p, lambda n: self.progress((done + n) / total * 0.8))
            done += p.stat().st_size
            ev.append({"path": p, "name": p.name, "bytes": p.stat().st_size, "sha256": sha, "parent": None})
            self.log(f"Hashed {p.name} ({_size(p.stat().st_size)}) SHA-256 {sha[:16]}…")
        items = []
        for e in ev:
            if archives.is_zip(e["path"]):
                dest = self.work / f"zip-{len(items)}"
                members, errors, _ = archives.expand_all([(e["path"], e["name"])], dest)
                self.log(f"Expanded {e['name']}: {len(members)} files" + (f", {sum(len(x) for x in errors.values())} "
                                                                          f"skipped" if errors else ""))
                e["kind"] = "archive"
                items.append(e)
                for mp, mn in members:
                    mp = Path(mp)
                    items.append({"path": mp, "name": mn, "bytes": mp.stat().st_size, "sha256": _sha256(mp),
                                  "parent": e["name"]})
            else:
                items.append(e)
        for n, e in enumerate(items, 1):
            e["id"] = f"EV-{n:02d}"
            if e.get("kind") != "archive":
                e["kind"] = classify(e["path"], e["name"])
        kinds = Counter(e["kind"] for e in items)
        self.log("Classified: " + ", ".join(f"{v} {k}" for k, v in kinds.most_common()))
        self.items = items
        # the plan: estimated seconds per stage
        by = defaultdict(int)
        for e in items:
            by[e["kind"]] += e["bytes"]
        n_docs = sum(1 for e in items if e["kind"] in ("document", "image"))
        n_mail = sum(1 for e in items if e["kind"] == "email")
        self.plan = {"intake": total / SPEED["hash"] + 1, "documents": 2 + 4 * n_docs, "email": 1 + 2 * n_mail + by["log"] / 40e6,
                     "logs": 2 + (by["log"] + by["evtx"]) / SPEED["log"], "evtx": 1 + by["evtx"] / SPEED["evtx"],
                     "hunt": 2 + (by["log"] + by["evtx"]) / SPEED["index"], "intel": 3,
                     "images": 1 + (by["memory"] + by["disk"]) / SPEED["image"], "correlate": 3,
                     "ai": 200 if self.b["use_ai"] else 1, "reports": 6, "library": 3}
        _set(self.bid, plan=json.dumps({k: round(v, 1) for k, v in self.plan.items()}))
        self.facts["evidence"] = [{k: v for k, v in e.items() if k != "path"} for e in items]
        self.progress(1.0)

    # --------------------------------------------------------------- stage: documents
    def s_documents(self):
        self.stage("documents")
        docs = [e for e in self.items if e["kind"] in ("document", "image")]
        st = ocr.status(self.cfg)
        self.log(f"{len(docs)} reports / images to read. OCR: " +
                 (f"Tesseract ({st['using']})" if st["available"] else "not installed (scanned pages cannot be read)"))
        self.docs, self.audits = [], []
        for i, e in enumerate(docs):
            self.check()
            data = e["path"].read_bytes()
            try:
                def ocr_prog(a, b, e=e, i=i):
                    self.progress((i + a / max(1, b)) / max(1, len(docs)))
                    if a == 1 or a == b or a % 5 == 0:
                        self.log(f"OCR {e['name']}: page {a}/{b}")
                text, title, _, method = case_intel.to_text(data, e["name"], self.cfg, ocr_prog)
            except ValueError as ex:
                e["error"] = str(ex)
                self.log(f"⚠ {e['name']}: {ex}", "warn")
                continue
            e["method"], e["chars"] = method, len(text)
            e["tags"] = sorted(compromise_guide.tags_for(e["name"], e["kind"], text))
            self.docs.append({"ev": e["id"], "name": e["name"], "title": title, "text": text, "method": method})
            (self.work / f"{e['id']}.txt").write_text(text, encoding="utf-8")
            self.log(f"Read {e['name']} ({method}, {len(text):,} characters)")
            if "audit_report" in e["tags"]:
                a = parse_audit(text)
                # a real audit export has a system profile; a report that only mentions an audit is not one
                if len(a["profile"]) >= 3 or re.search(r"winaudit|audit|systeminfo", e["name"], re.I) and a["profile"]:
                    a["ev"], a["name"] = e["id"], e["name"]
                    self.audits.append(a)
                    self.log(f"System audit report recognised in {e['name']}: {len(a['profile'])} profile fields, "
                             f"{len(a['findings'])} security findings")
            self.progress((i + 1) / max(1, len(docs)))

    # --------------------------------------------------------------- stage: email
    def s_email(self):
        self.stage("email")
        mails = [e for e in self.items if e["kind"] == "email"]
        self.facts["email"] = {"messages": [], "overall": email_forensics.overall([]), "hits": {}, "scope": []}
        if not mails:
            self.log("No e-mail messages in the evidence" + (": upload the .eml / .msg files with full headers"
                                                             if self.kind == "email" else ""), "warn" if self.kind == "email" else "info")
            return
        inv = case_intel._inventory()
        protected = [x for x in re.split(r"[\s,;]+", str(self.cfg.get("email_protected_domains") or "")) if x]
        if self.b.get("system") and "@" in self.b["system"]:
            protected.append(email_forensics.dom_of(self.b["system"].lower()))
        results = []
        for i, e in enumerate(mails):
            self.check()
            try:
                msgs = email_forensics.load(e["path"].read_bytes(), e["name"])
            except (ValueError, email_forensics.CFBError) as ex:
                e["error"] = str(ex)
                self.log(f"⚠ {e['name']}: {ex}", "warn")
                continue
            for m in msgs:
                r = email_forensics.analyse(m, inv, protected)
                r["ev"] = e["id"]
                results.append(r)
                n = r["nic"]
                extra = []
                if n["claims_gov"]:
                    extra.append("NIC sender, spoofed" if n["spoofed"] else ("NIC sender, account probably compromised"
                                                                            if n["account_compromise_suspected"] else "genuine NIC route"))
                if n["imitation"]:
                    extra.append("imitates gov.in / nic.in")
                self.log(f"{m.get('label') or e['name']} ({m['format']}): '{r['subject'][:70]}' from {r['from'] or '?'} -> "
                         f"{r['verdict'].upper()} (score {r['score']}); {len(r['path']['hops'])} hops, {len(r['links'])} links, "
                         f"{len(r['attachments'])} attachments" + (f"; {', '.join(extra)}" if extra else ""))
                a = r["auth"]
                self.log(f"   authentication: SPF {a['spf'] or 'none'}, DKIM {a['dkim'] or ('signed' if r['dkim'] else 'none')}, "
                         f"DMARC {a['dmarc'] or 'none'}" + "".join(f"; DKIM body hash {d['domain']}: "
                                                                   f"{'intact' if d['body_hash_ok'] else 'ALTERED'}"
                                                                   for d in r["dkim"] if d["body_hash_ok"] is not None))
            # the text for the intelligence extractor and the case-library search
            e["email"] = {"subject": results[-1]["subject"] if results else "", "date": results[-1]["date"] if results else "",
                          "from": results[-1]["from"] if results else "", "attachments": []}
            e["tags"] = sorted(compromise_guide.tags_for(e["name"], "email", "Received: from") |
                               ({"sample"} if any(r["attachments"] for r in results if r.get("ev") == e["id"]) else set()))
            summary = "\n".join(f"E-mail {r['label']}\nFrom: {r['from']}\nSubject: {r['subject']}\nVerdict: {r['verdict']} "
                                f"({r['kind']})\n" + "\n".join(x["text"] for x in r["reasons"][:20]) + "\n" + r["body_preview"]
                                for r in results if r.get("ev") == e["id"])
            self.docs.append({"ev": e["id"], "name": e["name"], "title": results[-1]["subject"] if results else e["name"],
                              "text": summary, "method": "e-mail forensics"})
            self.progress((i + 1) / len(mails) * 0.7)
        logs = [(e["path"], e["name"]) for e in self.items if e["kind"] in ("log",)]
        hits, scope = ({}, [{} for _ in results])
        if results and logs:
            self.log(f"Searching {len(logs)} log files for the Message-IDs, senders, link domains, origin IPs and "
                     f"attachment hashes (message trace / gateway / proxy / DNS / NIC audit logs)")
            with self.heartbeat("correlating e-mail with the logs", sum(e["bytes"] for e in self.items if e["kind"] == "log") / 40e6 + 1):
                hits, scope = email_forensics.correlate_logs(results, logs, check=self.check)
            for r, sc in zip(results, scope):
                r["scope"] = sc
                if sc.get("recipients") or sc.get("link_clients") or sc.get("sender_logins"):
                    self.log(f"   '{r['subject'][:50]}': {len(sc['recipients'])} recipients in the logs, "
                             f"{len(sc['link_clients'])} clients reached the link domains, "
                             f"{len(sc['sender_logins'])} sender login IPs")
        for r in results:
            r.setdefault("scope", {})
        ov = email_forensics.overall(results)
        self.facts["email"] = {"messages": results, "overall": ov,
                               "hits": {k: {kk: (sorted(vv) if isinstance(vv, set) else vv) for kk, vv in v.items()}
                                        for k, v in hits.items()}}
        self.log(f"E-mail forensics: {len(results)} messages: {ov['counts'].get('Malicious', 0)} malicious, "
                 f"{ov['counts'].get('Suspicious', 0)} suspicious; overall {ov['verdict']} ({ov['kind']})")
        self.progress(1.0)

    # --------------------------------------------------------------- stage: logs
    def s_logs(self):
        self.stage("logs")
        logs = [e for e in self.items if e["kind"] in ("log", "evtx")]
        self.facts["logs"] = {"files": 0, "events": 0}
        self.log_result = None
        if not logs:
            self.log("No log files in the evidence: log analysis skipped")
            return
        import pipeline
        size = sum(e["bytes"] for e in logs)
        self.log(f"Analysing {len(logs)} log files ({_size(size)}) with the Log Analysis rules, UEBA and correlation")
        try:
            import agent
            extra = agent.learned_feeds(self.cfg)
        except Exception:  # noqa: BLE001
            extra = None
        with self.heartbeat("analysing logs", size / SPEED["log"] + 2):
            res = pipeline.to_json(pipeline.analyze_files([(e["path"], e["name"]) for e in logs],
                                                          tz_hours=float(self.cfg.get("tz_hours") or 0),
                                                          learn_baseline=False, extra_ioc_paths=extra))
        self.log_result = res
        for e in logs:
            ing = next((x for x in res.get("ingestion", []) if x.get("file") == e["name"]), {})
            e["log_types"] = ing.get("probable_source") or []
            e["events"] = ing.get("events")
            e["tags"] = sorted(compromise_guide.tags_for(e["name"], e["kind"], "", e["log_types"]))
        try:
            import agent
            stored = agent.finish(self.cfg, res, "upload", f"Case build #{self.bid}: {self.b['title']}"[:160], (),
                                  actor=self.actor)
            self.facts["logs"]["analysis_id"] = stored.get("analysis_id")
            self.log(f"Stored in History as analysis {stored.get('analysis_id')}; "
                     f"{len(stored.get('alerts') or [])} alerts raised in the Alert Queue")
        except Exception as ex:  # noqa: BLE001
            self.log(f"⚠ Not stored in History: {ex}", "warn")
        f = res.get("findings") or []
        self.facts["logs"].update({"files": len(logs), "events": sum(int(x.get("events") or 0) for x in res.get("ingestion", [])),
                                   "lines": res.get("lines"), "log_types": res.get("log_types"),
                                   "time_range": res.get("time_range"), "grade": res.get("grade")})
        sev = Counter(x.get("severity") for x in f)
        self.log(f"Log analysis: {self.facts['logs']['events']:,} events, {len(f)} findings "
                 f"({sev.get('critical', 0)} critical, {sev.get('high', 0)} high), {len(res.get('incidents') or [])} incidents")

    # --------------------------------------------------------------- stage: evtx
    def s_evtx(self):
        self.stage("evtx")
        ev = [e for e in self.items if e["kind"] == "evtx"]
        self.evtx_result = None
        self.facts["evtx"] = {"files": 0, "events": 0}
        if not ev:
            self.log("No .evtx files: domain-compromise forensics skipped")
            return
        import domain_forensics
        import trust
        try:
            inv = trust.Inventory.load()
        except Exception:  # noqa: BLE001
            inv = None

        def prog(done, total, records):
            self.progress(done / max(1, total), f"EVTX {done}/{total} files read, {records:,} records")
        res = domain_forensics.analyse_files([(e["path"], e["name"]) for e in ev], trust=inv, progress=prog)
        self.evtx_result = res
        for e in ev:
            fi = next((x for x in res.get("files", []) if x["name"] == e["name"]), {})
            ch = _evtx_channel(e["path"])
            e["channel"] = ch
            e["tags"] = sorted(set(e.get("tags") or ()) | compromise_guide.tags_for(e["name"], "evtx", "", (), [ch] if ch else ()))
            if fi.get("error"):
                self.log(f"⚠ {e['name']}: {fi['error']}", "warn")
        st = res.get("stats") or {}
        self.facts["evtx"] = {"files": len(ev), "events": st.get("events", 0)}
        self.log(f"EVTX forensics: {st.get('events', 0):,} records, {len(res.get('findings') or [])} detections; "
                 f"verdict {res['verdict']['level'].upper()}: {res['verdict']['text']}")

    # --------------------------------------------------------------- stage: hunt
    def s_hunt(self):
        self.stage("hunt")
        logs = [e for e in self.items if e["kind"] in ("log", "evtx")]
        self.facts["hunt"] = {}
        if not logs:
            self.log("No logs to index for hunting")
            return
        import hunt
        self.log(f"Indexing {len(logs)} files into the Threat Hunting store (duplicate events are skipped)")
        last = [0.0]

        def prog(p):
            if time.time() - last[0] > 5:
                last[0] = time.time()
                done = p.get("file_index") or 0
                tot = p.get("files") or len(logs)
                self.progress(min(0.95, done / max(1, tot)), f"Indexed {p.get('events', 0):,} events "
                                                              f"({done}/{tot} files)")
        with self.heartbeat("indexing events and hunting", sum(e["bytes"] for e in logs) / SPEED["index"] + 2):
            s = hunt.import_files([e["path"] for e in logs], f"case-build-{self.bid}", self.actor, cfg=self.cfg,
                                  progress=prog, kind="case_build",
                                  display_names={str(e["path"]): e["name"] for e in logs}, cancel=lambda: self.bid in _cancel)
        ah = s.get("auto_hunt") or {}
        self.facts["hunt"] = {"events": s.get("events"), "duplicates": s.get("duplicates"), "skipped": s.get("skipped"),
                              "retro_hits": s.get("retro_hits"), "auto_hunt": ah, "dataset": s.get("dataset")}
        self.log(f"Hunting store: {s.get('events', 0):,} new events, {s.get('duplicates', 0):,} duplicates skipped, "
                 f"{s.get('skipped', 0)} files already imported. Auto-hunt: "
                 + (", ".join(f"{k} {v}" for k, v in ah.items() if isinstance(v, (int, float)) and v) or "nothing new"))

    # --------------------------------------------------------------- stage: intel
    def s_intel(self):
        self.stage("intel")
        parts = []
        for d in self.docs:
            parts.append(f"{d['name']}\n{d['text']}")
        res = self.log_result or {}
        if self.b.get("notes"):
            parts.append("Analyst notes\n" + self.b["notes"])
        text = "\n\n".join(parts)
        title_hint = self.b["title"]
        info = case_intel.extract(text, title_hint, title_hint) if text.strip() else case_intel.extract(
            f"{title_hint}\n" + "\n".join(x.get("title", "") for x in res.get("findings") or []), title_hint, title_hint)
        self.intel = info
        self.log(f"From the reports: {info['crime_type']} ({info['severity']}), "
                 f"{len(info['actors'])} actors, {len(info['malware'])} malware/tools, {len(info['techniques'])} techniques, "
                 f"{sum(1 for e in info['entities'] if e['hunt'])} indicators")
        self.progress(1.0)

    # --------------------------------------------------------------- stage: images
    def s_images(self):
        self.stage("images")
        imgs = [e for e in self.items if e["kind"] in ("memory", "disk")]
        self.image_hits = {}
        if not imgs:
            self.log("No memory or disk images in the evidence")
            return
        needles = self._needles()
        if not needles:
            self.log("No indicators to search for in the images; they are registered with their hashes only")
            return
        limit = int(float(self.cfg.get("builder_image_scan_gb") or 64) * 1024 ** 3)
        total = sum(min(e["bytes"], limit) for e in imgs) or 1
        done = 0
        self.log(f"Searching {len(imgs)} images ({_size(total)}) for {len(needles)} indicators (ASCII and UTF-16)")
        for e in imgs:
            def prog(n, e=e):
                self.progress((done + n) / total)
            hits, scanned = scan_image(e["path"], needles, limit, prog, self.check)
            done += scanned
            e["scanned"], e["scan_complete"] = scanned, scanned >= e["bytes"]
            self.image_hits[e["id"]] = hits
            self.log(f"{e['name']}: {len(hits)} indicators found in {_size(scanned)} searched" +
                     ("" if e["scan_complete"] else f" (first {_size(scanned)} only; raise builder_image_scan_gb)"))

    def _needles(self):
        vals = {e["value"] for e in self.intel["entities"] if e["role"] == "indicator" and e["type"] in
                ("ip", "domain", "url", "hash", "file", "scheduled_task", "email")}
        for v in self._log_iocs():
            vals.add(v["value"])
        return sorted(v for v in vals if 6 <= len(v) <= 200)[:400]

    def _log_iocs(self):
        out = []
        res = self.log_result or {}
        iocs = res.get("iocs") or {}
        inv = case_intel._inventory()
        trusted = set(iocs.get("trusted") or [])
        for ip in iocs.get("ips") or []:
            kind, _ = case_intel._ip_info(ip, inv)
            if kind == "public" and ip not in trusted:
                out.append({"type": "ip", "value": ip})
        for k, t in (("domains", "domain"), ("urls", "url"), ("hashes", "hash")):
            for v in iocs.get(k) or []:
                if t == "domain" and v.lower() in case_intel.COMMON_DOMAINS:
                    continue
                out.append({"type": t, "value": v})
        for f in (self.evtx_result or {}).get("findings") or []:
            for x in f.get("ips") or []:
                if case_intel._ip_info(x["ip"], inv)[0] == "public":
                    out.append({"type": "ip", "value": x["ip"]})
        seen, uniq = set(), []
        for x in out:
            if x["value"] not in seen:
                seen.add(x["value"])
                uniq.append(x)
        return uniq

    # --------------------------------------------------------------- stage: correlate
    def s_correlate(self):
        self.stage("correlate")
        self.facts.update(correlate(self))
        f = self.facts
        self.reputation()
        self.log(f"Timeline {len(f['timeline'])} entries, {len(f['techniques'])} ATT&CK techniques across "
                 f"{len(f['tactics'])} tactics, {sum(1 for i in f['indicators'] if i['hunt'])} indicators "
                 f"({sum(1 for i in f['indicators'] if i['seen_in_evidence'])} seen in the evidence)")
        miss = [i for p in f["gaps"] for i in p["items"] if not i["provided"] and i["priority"] == "P1"]
        self.log(f"Evidence completeness: {sum(p['provided'] for p in f['gaps'])}/{sum(p['total'] for p in f['gaps'])} "
                 f"checklist items provided" + (f"; missing P1: {', '.join(i['what'] for i in miss[:6])}" if miss else ""))
        self.progress(1.0)

    def reputation(self):
        """Look up the case's public hunt indicators with the configured threat-intel sources (cached, throttled)."""
        import reputation
        import trust
        f = self.facts
        f["reputation"] = {"checked": 0, "malicious": 0, "suspicious": 0, "providers": [], "note": ""}
        if not self.cfg.get("builder_reputation", True):
            f["reputation"]["note"] = "switched off (builder_reputation)"
            return
        have = reputation.providers(self.cfg)
        if not have:
            f["reputation"]["note"] = ("switched off (offline mode)" if not reputation.allowed(self.cfg)
                                       else "no threat-intel API key configured")
            self.log(f"Reputation look-ups skipped: {f['reputation']['note']}")
            return
        cands = [i for i in f["indicators"] if i["hunt"] and i["type"] in ("ip", "domain", "url", "hash", "sha256", "md5", "sha1")]
        cands = cands[:max(0, int(self.cfg.get("builder_reputation_max", 25) or 0))]
        if not cands:
            return
        inv = trust.Inventory.load()
        self.log(f"Reputation look-ups for {len(cands)} indicators ({', '.join(reputation.SOURCES[p][0] for p in have)}); "
                 "only public indicators are sent")
        rep = f["reputation"]
        rep["providers"] = [reputation.SOURCES[p][0] for p in have]
        for n, i in enumerate(cands):
            self.check()
            try:
                res = reputation.lookup(self.cfg, i["value"], inv)
            except reputation.RefusedError:
                continue
            except ValueError as e:
                self.log(f"  {i['value']}: {e}", "warn")
                continue
            i["reputation"] = {"verdict": res["verdict"], "summary": (res.get("summary") or "")[:300],
                               "checked": res.get("checked", ""), "cached": bool(res.get("cached"))}
            rep["checked"] += 1
            if res["verdict"] in ("malicious", "suspicious"):
                rep[res["verdict"]] += 1
                self.log(f"  {i['value']}: {res['verdict'].upper()} - {res.get('summary', '')[:160]}", "warn")
            else:
                self.log(f"  {i['value']}: {res['verdict']}" + (" (cached)" if res.get("cached") else ""), "debug")
            if self.cfg.get("learn_from_data", True):
                try:
                    import memory
                    memory.learn_reputation(res, self.actor)
                except Exception:  # noqa: BLE001
                    pass
            self.progress((n + 1) / len(cands))
        self.log(f"Reputation: {rep['checked']} checked, {rep['malicious']} malicious, {rep['suspicious']} suspicious"
                 + ("; malicious ones joined the local IoC feed (matched in every import and retro-hunt)" if rep["malicious"] else ""))

    # --------------------------------------------------------------- stage: ai
    def s_ai(self):
        self.stage("ai")
        self.facts["narrative"] = narrative(self)
        self.progress(1.0)

    # --------------------------------------------------------------- stage: reports
    def s_reports(self):
        import case_docs
        self.stage("reports")
        brand = _brand()
        made = []
        docs = [("case_study", case_docs.case_study)]
        if self.kind != "email":
            docs.append(("forensic_report", case_docs.forensic_report))
        if self.facts.get("email", {}).get("messages"):
            docs.append(("email_report", case_docs.email_report))
        for n_doc, (key, builder) in enumerate(docs):
            doc = builder(self.facts, brand)
            (self.out / f"{key}.html").write_text(case_docs.to_html(doc, brand), encoding="utf-8")
            (self.out / f"{key}.md").write_text(case_docs.to_markdown(doc), encoding="utf-8")
            try:
                (self.out / f"{key}.pdf").write_bytes(case_docs.to_pdf(doc, brand))
                made.append(f"{key} (HTML, Markdown, PDF)")
            except Exception as ex:  # noqa: BLE001 - PDF is optional (reportlab)
                made.append(f"{key} (HTML, Markdown)")
                self.log(f"⚠ PDF not made: {str(ex)[:200]}", "warn")
            self.progress((n_doc + 1) / len(docs) * 0.9)
        (self.out / "facts.json").write_text(json.dumps(_jsonable(self.facts), indent=1, default=str), encoding="utf-8")
        for p in self.out.iterdir():
            try:
                p.chmod(0o600)
            except OSError:
                pass
        self.log("Written: " + "; ".join(made))
        # the evidence is only read: prove it
        changed = []
        for e in self.facts["evidence"]:
            p = self.dir / "evidence" / e["name"] if not e.get("parent") else None
            if p is not None and p.exists():
                e["sha256_after"] = _sha256(p)
                e["unchanged"] = e["sha256_after"] == e["sha256"]
                if not e["unchanged"]:
                    changed.append(e["name"])
        self.log("Evidence hashes verified: unchanged" if not changed else f"⚠ hash changed: {', '.join(changed)}",
                 "info" if not changed else "warn")
        self.progress(1.0)

    # --------------------------------------------------------------- stage: library
    def s_library(self):
        self.stage("library")
        old = self.b.get("case_id")
        if old:
            try:
                case_intel.delete(old, self.actor, self.cfg)
            except Exception:  # noqa: BLE001
                pass
        html = (self.out / "case_study.html").read_bytes()
        name = re.sub(r"[^\w.-]+", "_", self.b["title"])[:80] + "_case_study.html"
        r = case_intel.import_report(html, name, self.actor, self.cfg, origin={"build": self.bid})
        cid = r["id"]
        upd = {"crime_type": self.facts["crime_type"], "severity": self.facts["severity"]}
        try:
            case_intel.update(cid, actor=self.actor, cfg=self.cfg, **upd)
        except ValueError as ex:
            self.log(f"⚠ Case classification not updated: {ex}", "warn")
        self.facts["case_id"] = cid
        _set(self.bid, case_id=cid)
        self.log(f"Added to the Case Library as case #{cid}")
        try:
            h = case_intel.hunt_case(cid, self.cfg, self.actor)
            self.log(f"Case hunted against the imported logs: {h.get('alerts_new', 0)} new alerts, "
                     f"{len(h.get('indicators') or [])} indicator hits, {len(h.get('packs') or [])} hunt packs with hits")
        except Exception as ex:  # noqa: BLE001
            self.log(f"⚠ Case hunt skipped: {ex}", "warn")
        self.progress(1.0)


# ====================================================================== helpers

def _evtx_channel(path):
    """Channel of the first readable record (Security, System, Microsoft-Windows-Sysmon/Operational, ...)."""
    try:
        import evtx
        for i, rec in enumerate(evtx.Reader(path)):
            ch = rec.get("Channel")
            if ch or i > 20:
                return ch or ""
    except Exception:  # noqa: BLE001
        return ""
    return ""


def _dur(s):
    s = int(s)
    return f"{s // 3600}h {s % 3600 // 60:02d}m" if s >= 3600 else (f"{s // 60}m {s % 60:02d}s" if s >= 60 else f"{s}s")


def _size(n):
    n = float(n)
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024


def _sha256(p, progress=None):
    h = hashlib.sha256()
    n, last = 0, 0.0
    with open(p, "rb") as fh:
        while True:
            b = fh.read(1 << 22)
            if not b:
                break
            h.update(b)
            n += len(b)
            if progress and time.time() - last > 0.5:
                last = time.time()
                progress(n)
    return h.hexdigest()


def _jsonable(o):
    if isinstance(o, dict):
        return {k: _jsonable(v) for k, v in o.items() if k != "path"}
    if isinstance(o, (list, tuple, set)):
        return [_jsonable(v) for v in o]
    if isinstance(o, Path):
        return o.name
    return o


def _brand():
    try:
        import branding
        b = branding.load()
        return b
    except Exception:  # noqa: BLE001
        return {"organisation_name": "Tech Guardians", "analyst_name": "", "classification": "CONFIDENTIAL",
                "footer_text": "", "report_subtitle": "Security Operations & Incident Response"}


def classify(path, name):
    low = name.lower()
    ext = Path(low).suffix
    if ext == ".evtx":
        return "evtx"
    if low.endswith(compromise_guide.MEM_EXT) and not low.endswith(".raw") or re.search(r"mem|ram", low) and ext in (".raw", ".bin", ".dmp"):
        return "memory"
    if low.endswith(compromise_guide.DISK_EXT) or ext == ".raw":
        return "disk"
    if ext in ocr.IMAGE_EXT:
        return "image"
    if ext in EMAIL_EXT:
        return "email"
    if ext in DOC_EXT:
        return "document"
    if ext in LOG_EXT:
        return "log"
    try:
        with open(path, "rb") as fh:
            head = fh.read(65536)
    except OSError:
        return "other"
    if head[:5] == b"%PDF-":
        return "document"
    if b"\x00" in head[:4096] and not head[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return "other"
    text = head.decode("utf-8", "replace") if head[:2] not in (b"\xff\xfe", b"\xfe\xff") else head.decode("utf-16", "replace")
    if email_forensics.looks_like_headers(text):
        return "email"
    if re.search(r"WinAudit|^Host Name:\s+\S", text[:4000], re.M) or text.lstrip().lower().startswith(("<!doctype", "<html")):
        return "document"
    lines = [ln for ln in text.splitlines()[:200] if ln.strip()]
    if not lines:
        return "other"
    if ext == ".csv" or ext == ".tsv":
        hdr = lines[0].lower()
        if re.search(r"time|date|timestamp", hdr) and re.search(r"ip|user|event|action|src|dst|host|computer|message", hdr):
            return "log"
    logish = sum(1 for ln in lines if TS_LINE.search(ln) or KV_LINE.search(ln))
    return "log" if logish >= 0.5 * len(lines) else "document"


def parse_email(data):
    msg = email.message_from_bytes(data, policy=email.policy.default)
    meta = {k: str(msg.get(k, ""))[:300] for k in ("from", "to", "subject", "date", "return-path", "message-id",
                                                    "reply-to", "x-originating-ip")}
    meta["received"] = [str(x)[:300] for x in msg.get_all("received", [])][:15]
    body, atts = [], []
    for part in msg.walk():
        if part.is_multipart():
            continue
        fn = part.get_filename()
        if fn:
            payload = part.get_payload(decode=True) or b""
            atts.append({"name": fn[:200], "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
        elif part.get_content_type() in ("text/plain", "text/html"):
            try:
                t = part.get_content()
            except Exception:  # noqa: BLE001
                t = (part.get_payload(decode=True) or b"").decode("utf-8", "replace")
            if part.get_content_type() == "text/html":
                t = case_intel.html_to_text(t)[0]
            body.append(t)
    meta["attachments"] = atts
    lines = [f"{k.title()}: {v}" for k, v in meta.items() if isinstance(v, str) and v]
    lines += [f"Received: {r}" for r in meta["received"]]
    for a in atts:
        risky = a["name"].lower().endswith(RISKY_ATTACH)
        lines.append(f"Attachment{' (malicious lure)' if risky else ''}: {a['name']} sha256 {a['sha256']}")
    return "Email message\n" + "\n".join(lines) + "\n\n" + "\n".join(body), meta


# ---------------------------------------------------------------- system audit reports (WinAudit and similar)

PROFILE_KEYS = [
    ("Computer name", r"computer name|host ?name|device name|machine name|system name"),
    ("Domain / workgroup", r"^domain( name)?$|^workgroup$|domain ?/ ?workgroup|^member of domain$|^domain role$"),
    ("Operating system", r"^operating system$|^os name$|^os$|^product name$|^operating system name$"),
    ("OS version / build", r"^os version$|build number|^os build$|^current build$|^version number$"),
    ("Installed", r"install(ed|ation)? date|original install"),
    ("Manufacturer / model", r"^(system )?manufacturer$|^system model$|^model$"),
    ("Serial number", r"serial number"),
    ("Processor", r"^processor|^cpu"),
    ("Memory", r"total physical memory|installed (physical )?memory|^memory$|^ram$"),
    ("IP address", r"^ip ?address(es)?$|^ipv4 address$"),
    ("Default gateway", r"default gateway"),
    ("DNS servers", r"dns servers?"),
    ("DHCP", r"dhcp enabled"),
    ("MAC address", r"mac address|physical address"),
    ("Network adapter", r"^(network )?adapter( name)?$|^description$"),
    ("Time zone", r"time ?zone"),
    ("Last boot / uptime", r"last boot|system boot time|^boot time$|^up ?time$"),
    ("Logged-on user", r"logged[- ]on user|current user|^user name$"),
    ("Security agent", r"anti-?virus|security center|endpoint protection|anti-?malware"),
    ("Firewall", r"^firewall( enabled| state| status)?$|^windows firewall$"),
]

AUDIT_RULES = [
    ("audit_fw", "Host firewall disabled", "High",
     r"firewall\W{0,3}(?:enabled|state|status)?\s*[|:=]\s*(?:no|off|disabled|false)\b|firewall (?:is |was )?(?:disabled|off)\b",
     "Keep the host firewall on for every profile through Group Policy; allow only required ports."),
    ("audit_rdp", "Remote Desktop enabled / listening", "High",
     r"remote desktop\W{0,3}(?:enabled)?\s*[|:=]\s*(?:yes|enabled|true)|fDenyTSConnections\s*[|:=]\s*0|"
     r"(?:tcp|listening)[^\n]{0,40}\b3389\b|\b3389\b[^\n]{0,40}listen",
     "Disable RDP where not needed; otherwise require NLA, MFA and allow it only from admin jump hosts."),
    ("audit_lockout", "No account lockout", "Medium", r"lockout threshold\s*[|:=]?\s*(?:0\b|never|none)",
     "Set an account lockout threshold (e.g. 5-10 attempts) for local and domain accounts."),
    ("audit_pwage", "Passwords never expire / no maximum age", "Medium",
     r"maximum password age\s*[|:=]?\s*(?:unlimited|never|0\b)|password never expires\s*[|:=]?\s*(?:yes|true)",
     "Apply a password policy; use LAPS for local administrator passwords."),
    ("audit_guest", "Guest account enabled", "Medium", r"guest[^\n]{0,40}(?:account active|enabled)\s*[|:=]?\s*(?:yes|true)",
     "Disable the Guest account."),
    ("audit_smb1", "SMBv1 enabled", "High", r"smb ?v?1[^\n]{0,30}(?:enabled|installed|yes|true)",
     "Remove SMBv1 (Disable-WindowsOptionalFeature SMB1Protocol)."),
    ("audit_uac", "User Account Control disabled", "Medium", r"enablelua\s*[|:=]\s*0|uac[^\n]{0,20}(?:disabled|off)",
     "Enable UAC (EnableLUA = 1)."),
    ("audit_av", "No working antivirus / EDR", "High",
     r"anti-?virus[^\n]{0,40}(?:not found|none|not installed|disabled|out of date|outdated)",
     "Install and keep an EDR / antivirus agent current, with tamper protection."),
    ("audit_updates", "Automatic updates disabled", "Medium", r"automatic updates?[^\n]{0,20}(?:disabled|off|never|not configured)",
     "Enable updates through WSUS / Intune and track patch compliance."),
    ("audit_screen", "Screen lock not enforced", "Low",
     r"screen ?saver (?:timeout|secure|is secure)\s*[|:=]?\s*(?:0\b|no|false)|screen ?saver[^\n]{0,20}(?:none|not set)",
     "Enforce a screen lock after 10-15 minutes through Group Policy."),
    ("audit_autorun", "AutoRun / AutoPlay enabled", "Low", r"auto ?(?:run|play)[^\n]{0,20}(?:enabled|on)\b",
     "Disable AutoRun for all drives."),
    ("audit_ie", "Permissive browser security zone", "Medium",
     r"internet (?:explorer )?zone[^\n]{0,80}(?:allow|enable)[^\n]{0,40}(?:script|activex|java|download)",
     "Remove Internet Explorer; harden zones and use a supported browser."),
    ("audit_share", "Share open to Everyone", "Medium", r"everyone[^\n]{0,40}full control|share[^\n]{0,60}everyone",
     "Remove Everyone / Full Control from shares; grant named groups only."),
]
EOL_SOFTWARE = [
    (r"microsoft office (?:professional |standard |home and business )?(?:plus )?(2007|2010|2013|2016)\b", "Microsoft Office {0}"),
    (r"windows (xp|vista|7|8\.1|8)\b(?! ?\d)", "Windows {0}"),
    (r"windows server (2003|2008|2008 r2|2012|2012 r2)\b", "Windows Server {0}"),
    (r"windows 10\b", "Windows 10 (support ended 14 Oct 2025; ESU only)"),
    (r"java(?:\(tm\))? (?:se )?(?:runtime environment )?(6|7)\b", "Java {0}"),
    (r"java[^\n]{0,30}\b8 update (\d{1,3})\b", "Java 8 Update {0}"),
    (r"adobe flash", "Adobe Flash Player"), (r"internet explorer 1?[0-9]\b", "Internet Explorer"),
    (r"winrar[^\n]{0,20}\b([1-5]\.\d+|6\.(?:[01]\d|2[0-2]))\b", "WinRAR {0} (CVE-2023-38831)"),
]
RISKY_PORTS = {21: "FTP", 23: "Telnet", 135: "RPC", 139: "NetBIOS", 445: "SMB", 623: "IPMI / Intel AMT", 1433: "MSSQL",
               3306: "MySQL", 3389: "RDP", 5900: "VNC", 5985: "WinRM", 5986: "WinRM", 16992: "Intel AMT", 16993: "Intel AMT"}


def _cells(line):
    if " | " in line:
        c = [x.strip() for x in line.split(" | ")]
        return [x for x in c if x != ""]
    m = re.match(r"^\s*([A-Za-z][\w /().-]{1,40}?)\s*(?::|\.{2,}|\s{2,}|\t)\s*(\S.*)$", line)
    return [m.group(1).strip(), m.group(2).strip()] if m else [line.strip()]


def parse_audit(text):
    profile, seen = [], set()
    lines = [ln for ln in text.splitlines() if ln.strip()]
    for ln in lines[:20000]:
        c = _cells(ln)
        if len(c) < 2:
            continue
        k, v = c[0].strip(" :"), " ".join(c[1:3]).strip()
        if not v or len(v) > 200 or len(k) > 45:
            continue
        for label, rx in PROFILE_KEYS:
            if label not in seen and re.search(rx, k, re.I):
                seen.add(label)
                profile.append([label, v])
                break
    findings = []
    for rid, title, risk, rx, fix in AUDIT_RULES:
        r = re.compile(rx, re.I)
        hit = next((ln.strip() for ln in lines if r.search(ln)), None)
        if hit:
            findings.append({"id": rid, "finding": title, "detail": hit[:220], "risk": risk, "fix": fix, "source": "audit"})
    eol = []
    low = text.lower()
    for rx, fmt in EOL_SOFTWARE:
        m = re.search(rx, low)
        if m:
            g = m.group(1) if m.groups() else ""
            if fmt.startswith("Java 8") and g.isdigit() and int(g) >= 431:
                continue
            eol.append(fmt.format(g.upper() if g and g.startswith("r") else g))
    if eol:
        findings.append({"id": "audit_eol", "finding": "Out-of-support software", "detail": "; ".join(dict.fromkeys(eol)),
                         "risk": "Medium", "fix": "Upgrade or remove software that no longer receives security updates.",
                         "source": "audit"})
    ports = set()
    for ln in lines:
        if re.search(r"listen", ln, re.I):
            for p in re.findall(r"(?<![\d.])(\d{2,5})(?![\d.])", ln):
                if int(p) in RISKY_PORTS:
                    ports.add(int(p))
    open_risky = sorted(ports)
    if open_risky:
        findings.append({"id": "audit_ports", "finding": "Risky services listening",
                         "detail": ", ".join(f"{p} ({RISKY_PORTS[p]})" for p in open_risky), "risk": "Medium",
                         "fix": "Close or firewall management and file-sharing ports; allow them only from admin networks.",
                         "source": "audit"})
    order = {"High": 0, "Medium": 1, "Low": 2}
    findings.sort(key=lambda f: order.get(f["risk"], 3))
    domain = next((v for k, v in profile if k == "Domain / workgroup"), "")
    name = next((v for k, v in profile if k == "Computer name"), "")
    return {"profile": profile, "findings": findings, "ports": open_risky, "system": name, "domain": domain}


# ---------------------------------------------------------------- memory / disk image search

def scan_image(path, needles, limit, progress=None, check=None):
    """Search a raw / E01 / memory image for indicator strings, in ASCII and UTF-16LE, case-insensitively.
    Returns ({value: {"count", "offsets", "encodings"}}, bytes_scanned). E01 / compressed images are searched as stored
    (strings in compressed chunks are not found; export a raw image for a complete search)."""
    pats = []
    for v in needles:
        b = v.encode("utf-8", "ignore")
        pats.append((v, re.compile(re.escape(b), re.I), "ascii"))
        pats.append((v, re.compile(re.escape(v.encode("utf-16-le")), re.I), "utf-16"))
    big = re.compile(b"|".join(p.pattern for _, p, _ in pats), re.I)
    hits = {}
    chunk, overlap = 32 << 20, 1024
    pos, tail = 0, b""
    with open(path, "rb") as fh:
        while pos < limit:
            data = fh.read(min(chunk, limit - pos))
            if not data:
                break
            buf = tail + data
            base = pos - len(tail)
            for m in big.finditer(buf):
                if m.end() <= len(tail):
                    continue
                s = m.group(0)
                for v, p, enc in pats:
                    if p.fullmatch(s):
                        h = hits.setdefault(v, {"count": 0, "offsets": [], "encodings": set()})
                        h["count"] += 1
                        h["encodings"].add(enc)
                        if len(h["offsets"]) < 5:
                            h["offsets"].append(base + m.start())
                        break
            tail = buf[-overlap:]
            pos += len(data)
            if progress:
                progress(pos)
            if check:
                check()
    for h in hits.values():
        h["encodings"] = sorted(h["encodings"])
    return hits, pos


# ====================================================================== correlation

TACTIC_ORDER = ["Reconnaissance", "Resource Development", "Initial Access", "Execution", "Persistence",
                "Privilege Escalation", "Defense Evasion", "Credential Access", "Discovery", "Lateral Movement",
                "Collection", "Command and Control", "Exfiltration", "Impact"]
SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def _tname(tid):
    try:
        import knowledge
        n = knowledge.MITRE_NAMES.get(tid) or knowledge.MITRE_NAMES.get(tid.split(".")[0])
        if n:
            return n
    except Exception:  # noqa: BLE001
        pass
    return case_intel.TECH_NAMES.get(tid, ("", ""))[0] if isinstance(case_intel.TECH_NAMES.get(tid), tuple) else \
        (case_intel.TECH_NAMES.get(tid) or "")


def _tactic(tid):
    t = case_intel.TECH_NAMES.get(tid) or case_intel.TECH_NAMES.get(tid.split(".")[0])
    if isinstance(t, tuple) and t[1]:
        return t[1]
    try:
        import domain_forensics
        return domain_forensics.technique(tid).get("tactic") or ""
    except Exception:  # noqa: BLE001
        return ""


def correlate(run):
    b, intel, res, ev_res = run.b, run.intel, run.log_result or {}, run.evtx_result or {}
    audits = run.audits
    out = {}
    # ---- findings (logs + evtx + audit)
    findings = []
    for f in res.get("findings") or []:
        findings.append({"source": "logs", "title": f.get("title"), "severity": f.get("severity") or "info",
                         "technique": f.get("mitre") or "", "first": f.get("first_seen") or "", "last": f.get("last_seen") or "",
                         "count": f.get("count") or 0, "ips": f.get("ips") or [], "users": f.get("users") or [],
                         "hosts": f.get("hosts") or [], "description": f.get("description") or "",
                         "recommendation": f.get("recommendation") or "", "rule": f.get("rule_id") or f.get("id"),
                         "evidence": [s.get("ref") + ": " + (s.get("text") or "")[:220] for s in (f.get("samples") or [])[:3]
                                      if s.get("ref")]})
    for f in ev_res.get("findings") or []:
        findings.append({"source": "evtx", "title": f["title"], "severity": f["severity"],
                         "technique": (f.get("technique") or {}).get("id", ""), "first": (f.get("first") or "").replace("T", " ")[:19],
                         "last": (f.get("last") or "").replace("T", " ")[:19], "count": f.get("count") or 0,
                         "ips": [x["ip"] for x in f.get("ips") or []], "users": f.get("users") or [],
                         "hosts": f.get("hosts") or [], "description": f.get("description") or "", "recommendation": "",
                         "rule": f["id"], "evidence": [str(x)[:220] for x in (f.get("evidence") or [])[:3]]})
    mails = (run.facts.get("email") or {}).get("messages") or []
    for r in mails:
        for x in r["reasons"]:
            if x["severity"] in ("critical", "high", "medium") or r["verdict"] != "No malicious indicator found" and x["severity"] == "low":
                findings.append({"source": "email", "title": f"E-mail: {x['text'][:200]}", "severity": x["severity"],
                                 "technique": x["technique"], "first": r["date"][:16], "last": r["date"][:16], "count": 1,
                                 "ips": [r["path"]["origin"]["ip"]] if r["path"]["origin"] else [], "users": [r["from"]] if r["from"] else [],
                                 "hosts": [], "description": f"Message '{r['subject'][:120]}' from {r['from']} ({r['label']})",
                                 "recommendation": "", "rule": x["area"], "evidence": [r["label"]]})
    findings.sort(key=lambda f: (SEV_ORDER.get(f["severity"], 5), f["first"] or "9"))
    out["findings"] = findings
    audit_findings = [x for a in audits for x in a["findings"]]
    out["audit"] = {"profile": audits[0]["profile"] if audits else [], "findings": audit_findings,
                    "sources": [a["name"] for a in audits], "system": audits[0]["system"] if audits else "",
                    "domain": audits[0]["domain"] if audits else ""}
    # ---- system name
    sysname = b.get("system") or out["audit"]["system"]
    if not sysname and mails and run.kind == "email":
        prim = mails[(run.facts["email"]["overall"] or {}).get("primary") or 0]
        sysname = ", ".join(prim["to"][:3]) or "the recipients' mailboxes"
    if not sysname:
        hosts = Counter(h for f in findings for h in f["hosts"])
        ents = [e["value"] for e in intel["entities"] if e["type"] == "host"]
        sysname = (ents[0] if ents else (hosts.most_common(1)[0][0] if hosts else ""))
    out["system"] = sysname
    # ---- crime type / severity / actors
    sev_rank = ["info", "low", "medium", "high", "critical"]
    worst = max([sev_rank.index(f["severity"]) for f in findings if f["severity"] in sev_rank] or [0])
    sev = intel["severity"] if sev_rank.index(intel["severity"]) >= worst else sev_rank[worst]
    crime = intel["crime_type"]
    ecrime = email_forensics.crime_type(mails) if mails else ""
    if ecrime and (run.kind == "email" or crime not in case_intel.CRIME):
        crime = ecrime
    if crime not in case_intel.CRIME and findings:
        crime = _crime_from_findings(findings)
    out["crime_type"], out["severity"] = crime, sev
    out["actors"] = [a["name"] for a in intel["actors"]]
    out["malware"] = [m["name"] for m in intel["malware"]]
    out["refs"] = intel["refs"]
    out["cves"] = intel["cves"]
    out["legal"] = {"quoted": intel["legal_quoted"], "suggested": intel["legal_suggested"]}
    # ---- techniques
    techs = {}
    for t in intel["techniques"]:
        techs[t["id"]] = {"id": t["id"], "name": t["name"], "tactic": t["tactic"], "sources": [t.get("source") or "report"]}
    for f in findings:
        tid = f["technique"]
        if not tid:
            continue
        t = techs.setdefault(tid, {"id": tid, "name": _tname(tid), "tactic": _tactic(tid), "sources": []})
        if f["source"] not in t["sources"]:
            t["sources"].append(f["source"])
    for m in res.get("attack_mapping") or []:
        t = techs.setdefault(m["technique"], {"id": m["technique"], "name": m.get("name") or "", "tactic": m.get("tactic") or "",
                                              "sources": []})
        if "logs" not in t["sources"]:
            t["sources"].append("logs")
    order = {t: i for i, t in enumerate(TACTIC_ORDER)}
    out["techniques"] = sorted(techs.values(), key=lambda t: (order.get(t["tactic"], 99), t["id"]))
    tactics = []
    for t in out["techniques"]:
        if t["tactic"] and t["tactic"] not in tactics:
            tactics.append(t["tactic"])
    out["tactics"] = [{"tactic": tc, "techniques": [t["id"] for t in out["techniques"] if t["tactic"] == tc]} for tc in tactics]
    out["patterns"] = intel["patterns"]
    out["weaknesses"] = intel["weaknesses"]
    # ---- indicators (never trusted / private)
    inds = {}
    for e in intel["entities"]:
        if e["role"] == "indicator":
            inds[e["value"].lower()] = {"type": e["type"], "value": e["value"], "context": e["context"][:200],
                                        "hunt": e["hunt"], "sources": ["report"]}
    for x in run._log_iocs():
        i = inds.setdefault(x["value"].lower(), {"type": x["type"], "value": x["value"], "context": "seen in the logs",
                                                 "hunt": int(x["type"] in ("ip", "domain", "url", "hash")), "sources": []})
        if "logs" not in i["sources"]:
            i["sources"].append("logs")
    inv = case_intel._inventory()
    for r in mails:
        for x in email_forensics.indicators(r, inv):
            i = inds.setdefault(x["value"].lower(), {"type": x["type"], "value": x["value"], "context": x["context"][:200],
                                                     "hunt": x["hunt"], "sources": []})
            i["hunt"] = max(i["hunt"], x["hunt"])
            if "email" not in i["sources"]:
                i["sources"].append("email")
    # seen in evidence: logs (event store, this build's files) and images
    names = [e["name"] for e in run.items if e["kind"] in ("log", "evtx")]
    seen_logs = _seen_in_logs([i["value"] for i in inds.values()], names)
    for i in inds.values():
        i["seen_in"] = []
        if i["value"] in seen_logs:
            i["seen_in"].append(f"logs ({seen_logs[i['value']]} events)")
        for evid, hits in run.image_hits.items():
            if i["value"] in hits:
                nm = next(e["name"] for e in run.items if e["id"] == evid)
                i["seen_in"].append(f"{nm} ({hits[i['value']]['count']}×, offset {hits[i['value']]['offsets'][0]:,})")
        eh = ((run.facts.get("email") or {}).get("hits") or {}).get(i["value"].lower())
        if eh and not any(s.startswith("logs (") for s in i["seen_in"]):
            i["seen_in"].append(f"logs ({eh['count']} lines in {', '.join(eh['files'][:3])})")
        if "email" in i["sources"] and not i["seen_in"]:
            i["seen_in"].append("e-mail evidence")
        if "logs" in i["sources"] and not i["seen_in"]:
            i["seen_in"].append("logs")
        i["seen_in_evidence"] = bool(i["seen_in"])
    out["indicators"] = sorted(inds.values(), key=lambda i: (not i["hunt"], i["type"], i["value"].lower()))
    out["image_hits"] = {k: {v: {**h, "encodings": list(h["encodings"])} for v, h in hits.items()}
                         for k, hits in run.image_hits.items()}
    out["assets"] = [e for e in intel["entities"] if e["role"] == "asset"][:80]
    # ---- timeline
    tl = []
    for t in intel["timeline"]:
        tl.append({"date": t.get("date", ""), "event": t.get("event") or t.get("text", ""), "source": "report",
                   "severity": ""})
    for f in findings:
        if f["first"] and f["severity"] in ("critical", "high", "medium"):
            tl.append({"date": f["first"][:16], "event": f["title"] + (f" ({f['count']} events)" if f["count"] else ""),
                       "source": "logs" if f["source"] == "logs" else "event logs", "severity": f["severity"]})
    for x in (ev_res.get("timeline") or [])[:400]:
        if x.get("severity") in ("critical", "high"):
            tl.append({"date": str(x.get("ts", ""))[:16], "event": f"{x.get('eid')} {x.get('summary', '')}"[:200],
                       "source": f"event log {x.get('computer', '')}".strip(), "severity": x.get("severity")})
    for a in audits:
        for k, v in a["profile"]:
            if k in ("Installed", "Last boot / uptime") and re.search(r"\d{4}", v):
                tl.append({"date": _norm_date(v), "event": f"{k}: {v}", "source": a["name"], "severity": ""})
    hits = (run.facts.get("email") or {}).get("hits") or {}
    for r in mails:
        sev = {"Malicious": "high", "Suspicious": "medium"}.get(r["verdict"], "")
        hops = [h for h in r["path"]["hops"] if h.get("date")]
        o = r["path"]["origin"]
        if r["date"]:
            tl.append({"date": _norm_date(r["date"]), "event": f"E-mail '{r['subject'][:90]}' written by {r['from']}"
                       + (f" (client IP {r['x_originating_ip']})" if r["x_originating_ip"] else ""), "source": r["label"], "severity": sev})
        if hops:
            tl.append({"date": _norm_date(hops[0]["date"]), "event": f"First mail server {hops[0]['by'] or '?'} received it"
                       + (f" from {o['ip']}" if o else ""), "source": f"{r['label']} (Received)", "severity": ""})
            tl.append({"date": _norm_date(hops[-1]["date"]), "event": f"Delivered by {hops[-1]['by'] or '?'} to "
                       + (", ".join(r["to"][:3]) or "the recipient"), "source": f"{r['label']} (Received)", "severity": sev})
        sc = r.get("scope") or {}
        for lg in sc.get("sender_logins", [])[:5]:
            if lg.get("first"):
                tl.append({"date": _norm_date(lg["first"]), "event": f"Mailbox {r['from']} logged in from {lg['ip']}"
                           + (f" ({lg['ua'][:40]})" if lg.get("ua") else ""), "source": "mail audit log", "severity": "high"})
        for x in r["links"]:
            hh = hits.get((x["host"] or "").lower())
            if hh and hh.get("first"):
                tl.append({"date": _norm_date(hh["first"]), "event": f"Link domain {x['host']} contacted in the logs "
                           f"({hh['count']} lines; clients {', '.join([ip for ip in hh['ips'] if ip != x['host']][:4]) or '?'})",
                           "source": ", ".join(hh["files"][:2]), "severity": "high"})
    seen, tl2 = set(), []
    for t in sorted(tl, key=lambda x: _sort_date(x["date"])):
        k = (t["date"][:10], t["event"][:80])
        if k not in seen and t["date"]:
            seen.add(k)
            tl2.append(t)
    out["timeline"] = tl2[:120]
    dates = [t["date"] for t in tl2 if re.match(r"\d{4}-\d\d-\d\d", t["date"])]
    out["period"] = {"first": dates[0][:10] if dates else intel["first_date"], "last": dates[-1][:10] if dates else intel["last_date"]}
    # ---- coverage
    out["coverage"], out["monthly"] = _coverage(run, names)
    # ---- proof
    out["proof"], out["domain_case"] = _proof(run, out)
    for r in mails:
        a = r["auth"]
        if a["spf"] or a["dkim"] or a["dmarc"]:
            out["proof"].append({"evidence": f"'{r['subject'][:60]}': SPF {a['spf'] or 'none'}, DKIM {a['dkim'] or 'none'}, "
                                             f"DMARC {a['dmarc'] or 'none'} recorded by {a['server'] or 'the receiving server'}",
                                 "source": f"{r['label']} (Authentication-Results)", "strength": "Direct"})
        if r["path"]["origin"]:
            o = r["path"]["origin"]
            out["proof"].append({"evidence": f"Sent from {o['ip']} ({o.get('rdns') or o.get('from') or 'no name'}) to {o['by']}",
                                 "source": f"{r['label']} (Received hop {o['n']})", "strength": "Direct"})
        for d in r["dkim"]:
            if d["body_hash_ok"] is not None:
                out["proof"].append({"evidence": f"DKIM body hash of {d['domain']} {'matches: body unaltered since signing' if d['body_hash_ok'] else 'does NOT match: body altered'}",
                                     "source": f"{r['label']} (DKIM-Signature)", "strength": "Direct"})
        for at in r["attachments"]:
            if at["risk"] in ("critical", "high"):
                out["proof"].append({"evidence": f"Attachment {at['name']} is {at['real_type']}: {at['findings'][0]['text']} "
                                                 f"(SHA-256 {at['sha256'][:16]}…)", "source": r["label"], "strength": "Direct"})
        if r["nic"]["claims_gov"]:
            out["proof"].append({"evidence": ("NIC sender spoofed: the message did not originate from NIC mail servers"
                                              if r["nic"]["spoofed"] else "Sent from NIC mail servers: " + "; ".join(r["nic"]["nic_hops"][:3])),
                                 "source": f"{r['label']} (Received)", "strength": "Direct"})
    # ---- not seen
    not_seen = []
    for i in out["indicators"]:
        if "report" in i["sources"] and i["hunt"] and not i["seen_in_evidence"] and names:
            not_seen.append(f"{i['type']} {i['value']} (named in the reports) was not found in the uploaded logs or images.")
    for e in intel["entities"]:
        if e["type"] == "scheduled_task" and e["role"] == "indicator" and audits and \
                not any(e["value"].lower() in d["text"].lower() for d in run.docs if d["ev"] in [a["ev"] for a in audits]):
            not_seen.append(f"The scheduled task '{e['value']}' is not in the system audit's task list.")
    out["not_seen"] = not_seen[:30]
    # ---- gaps
    evid = [{"name": e["name"], "tags": e.get("tags") or sorted(compromise_guide.tags_for(e["name"], e["kind"])),
             "hint": " ".join(d["text"][:3000] for d in run.docs if d["ev"] == e["id"])} for e in run.items]
    for x, e in zip(evid, run.items):
        e["tags"] = x["tags"]
    out["gaps"] = compromise_guide.gap_analysis(evid, run.kind)
    out["evidence"] = [{k: v for k, v in e.items() if k not in ("path",)} for e in run.items]
    out["documents"] = [{"ev": d["ev"], "name": d["name"], "method": d["method"], "chars": len(d["text"])} for d in run.docs]
    out["evtx_summary"] = {"verdict": ev_res.get("verdict"), "stats": {k: v for k, v in (ev_res.get("stats") or {}).items()
                                                                       if k in ("events", "first", "last", "channels", "computers")},
                           "coverage_gaps": ev_res.get("coverage_gaps") or [], "accounts": (ev_res.get("accounts") or [])[:25]}
    out["log_summary"] = {k: res.get(k) for k in ("grade", "lines", "log_types", "time_range")}
    out["incidents"] = [{"id": i.get("id"), "title": i.get("title"), "severity": i.get("severity"),
                         "tactics": i.get("tactics"), "first": i.get("first_seen"), "last": i.get("last_seen"),
                         "risk": (i.get("risk") or {}).get("score")} for i in (res.get("incidents") or [])[:15]]
    out["soc"] = (res.get("soc") or {}).get("summary") if isinstance(res.get("soc"), dict) else None
    # ---- conclusions / lessons / actions
    out["conclusions"] = _conclusions(run, out)
    for r in mails:
        c = out["conclusions"]
        if r["verdict"] != "No malicious indicator found":
            c["proven"].insert(0, f"The e-mail '{r['subject'][:80]}' from {r['from']} is {r['verdict'].lower()} "
                                  f"({r['kind'].lower()}): " + "; ".join(x["text"] for x in r["reasons"][:3]) + ".")
        else:
            c["supported"].append(f"The e-mail '{r['subject'][:80]}' shows no malicious indicator in its headers, links or attachments.")
        if r["nic"]["account_compromise_suspected"]:
            c["supported"].append(f"The NIC mailbox {r['from']} was probably compromised: the malicious message left NIC servers "
                                  f"from the genuine account" + (f", written from client IP {r['x_originating_ip']}" if r["x_originating_ip"] else "") + ".")
        sc = r.get("scope") or {}
        if not sc.get("recipients") and not sc.get("link_clients"):
            c["not_determined"].append(f"Who else received '{r['subject'][:60]}' and who opened its links: provide the message "
                                       f"trace and proxy / DNS logs.")
    out["lessons"], out["actions"] = _lessons_actions(run, out)
    if mails:
        el, ea = _email_actions(run, mails)
        out["lessons"] = list(dict.fromkeys(el + out["lessons"]))[:15]
        seen = {a["action"][:70].lower() for a in ea}
        out["actions"] = (ea + [a for a in out["actions"] if a["action"][:70].lower() not in seen])[:30]
        out["actions"].sort(key=lambda a: {"P1": 0, "P2": 1, "P3": 2}.get(a["priority"], 3))
    if run.kind == "email" and mails:
        ov = run.facts["email"]["overall"]
        out["_email_only"] = {"Malicious": f"Malicious e-mail confirmed: {ov['kind'].lower()}",
                              "Suspicious": f"Suspicious e-mail: {ov['kind'].lower()}; not confirmed malicious"}.get(
            ov["verdict"], "No malicious indicator found in the e-mail evidence")
    out["verdict"] = _verdict(out)
    out.pop("_email_only", None)
    out["questions"] = key_questions(out)
    out["kind"] = run.kind
    out["email"] = run.facts.get("email") or {"messages": []}
    out["meta"] = {"build": run.bid, "title": b["title"], "ref": b["ref"] or (intel["refs"][0] if intel["refs"] else ""),
                   "system": sysname, "notes": b.get("notes") or "", "actor": run.actor, "created": b["created"],
                   "started": datetime.fromtimestamp(run.t0).strftime("%Y-%m-%d %H:%M:%S"), "generated": _now(),
                   "intel_summary": intel["summary"], "reg_no": b.get("reg_no") or "", "kind": run.kind}
    out["logs"] = run.facts.get("logs", {})
    out["evtx"] = run.facts.get("evtx", {})
    out["hunt"] = run.facts.get("hunt", {})
    return out


def _crime_from_findings(findings):
    text = " ".join((f["title"] or "") + " " + (f["technique"] or "") for f in findings).lower()
    for rx, c in ((r"ransom|t1486|encrypt", "Ransomware"),
                  (r"dcsync|kerberoast|golden ticket|domain admin|t1003|credential|logon succeeded|brute|spray|t1110",
                   "Credential theft / account takeover"),
                  (r"phish|t1566", "Phishing / spear-phishing"),
                  (r"web ?shell|sql|injection|t1190|deface", "Website defacement / web attack"),
                  (r"exfil|t1041|t1048|t1567", "Data breach / data leak"), (r"ddos|flood", "DDoS / service disruption"),
                  (r"miner|cryptojack", "Cryptojacking"), (r"malware|rat\b|beacon|c2|t1071", "Malware infection / RAT")):
        if re.search(rx, text):
            return c
    return "Insider threat / unauthorised access"


def _norm_date(v):
    v = str(v)
    m = re.search(r"(\d{4})-(\d\d)-(\d\d)(?:[T ](\d\d:\d\d))?", v)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" + (f" {m.group(4)}" if m.group(4) else "")
    for fmt in ("%a, %d %b %Y %H:%M:%S %z", "%d %b %Y %H:%M", "%d %B %Y", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y", "%m/%d/%Y %I:%M:%S %p",
                "%d-%m-%Y %H:%M", "%d-%m-%Y"):
        try:
            d = datetime.strptime(v.strip()[:len(datetime.now().strftime(fmt)) + 6].strip(), fmt)
            return d.strftime("%Y-%m-%d %H:%M") if "%H" in fmt else d.strftime("%Y-%m-%d")
        except ValueError:
            continue
    m = re.search(r"(\d{1,2})\s+([A-Za-z]{3})[a-z]*\s+(\d{4})", v)
    if m:
        try:
            return datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%d %b %Y").strftime("%Y-%m-%d")
        except ValueError:
            pass
    return v[:16]


def _sort_date(d):
    return d if re.match(r"\d{4}-\d\d-\d\d", d or "") else "9999" + (d or "")


def _seen_in_logs(values, names):
    if not values or not names:
        return {}
    try:
        import hunt
        conn = hunt.connect()
    except Exception:  # noqa: BLE001
        return {}
    out = {}
    try:
        ph = ",".join("?" * len(names))
        for v in values[:300]:
            try:
                n = conn.execute(f"SELECT COUNT(*) FROM events WHERE file IN ({ph}) AND (src_ip=? OR dst_ip=? OR "
                                 f"domain=? OR hash=? OR raw LIKE ?)", (*names, v, v, v, v, f"%{v}%")).fetchone()[0]
            except sqlite3.Error:
                continue
            if n:
                out[v] = n
    finally:
        conn.close()
    return out


def _coverage(run, names):
    cov = []
    res = run.log_result or {}
    for x in res.get("ingestion") or []:
        tr = x.get("time_range") or {}
        cov.append({"source": ", ".join(x.get("probable_source") or []) or x.get("format", ""), "file": x.get("file"),
                    "events": x.get("events") or 0, "first": (tr.get("start") or "")[:16], "last": (tr.get("end") or "")[:16]})
    for fi in (run.evtx_result or {}).get("files") or []:
        st = fi.get("stats") or {}
        hdr = fi.get("header") if isinstance(fi.get("header"), dict) else {}
        row = next((c for c in cov if c["file"] == fi["name"]), None)
        if row is not None and not row["source"]:
            row["source"] = hdr.get("channel") or "evtx"
    monthly = defaultdict(Counter)
    if names:
        try:
            import hunt
            conn = hunt.connect()
            try:
                ph = ",".join("?" * len(names))
                for r in conn.execute(f"SELECT substr(ts,1,7) m, COALESCE(NULLIF(source_type,''), 'other') s, COUNT(*) n "
                                      f"FROM events WHERE file IN ({ph}) AND ts IS NOT NULL GROUP BY m, s", names):
                    if r[0]:
                        monthly[r[0]][r[1]] += r[2]
            finally:
                conn.close()
        except Exception:  # noqa: BLE001
            pass
    return cov, {m: dict(c) for m, c in sorted(monthly.items())}


def _proof(run, out):
    proof = []
    a = out["audit"]
    domain = a.get("domain") or ""
    dom_ents = [e["value"] for e in run.intel["entities"] if e["type"] == "internal_domain"]
    domain = domain if domain and not re.fullmatch(r"workgroup", domain, re.I) else (dom_ents[0] if dom_ents else "")
    ev = run.evtx_result or {}
    st = ev.get("stats") or {}
    sysname = out["system"]
    if domain:
        if a.get("domain"):
            proof.append({"evidence": f"Domain / workgroup '{a['domain']}' in the system profile", "source": ", ".join(a["sources"]),
                          "strength": "Direct"})
        fq = [c for c in (st.get("computers") or {}) if "." in c and (not sysname or c.lower().startswith(sysname.lower()))]
        if fq:
            proof.append({"evidence": f"Event records name the computer {fq[0]}", "source": "event logs", "strength": "Direct"})
        n5719 = sum(x["count"] for x in _eids(ev, (5719,)))
        if n5719:
            proof.append({"evidence": f"{n5719} NETLOGON 5719 errors: the computer tried to open its domain secure channel",
                          "source": "System event log", "strength": "Direct"})
        nk = sum(x["count"] for x in _eids(ev, (4768, 4769, 4770)))
        if nk:
            proof.append({"evidence": f"{nk} Kerberos ticket events (4768/4769/4770)", "source": "Security event log (DC)",
                          "strength": "Direct"})
        for acc in (ev.get("accounts") or [])[:3]:
            if "\\" in acc["account"] or "@" in acc["account"]:
                proof.append({"evidence": f"Domain account {acc['account']} logged on ({acc['success']} successful logons)",
                              "source": "Security event log", "strength": "Supporting"})
        for d in run.docs:
            for ln in d["text"].splitlines():
                if re.search(r"nltest|member of (the )?domain|joined (to )?(the )?domain|sc_verify|NERR_Success", ln, re.I):
                    proof.append({"evidence": ln.strip()[:200], "source": d["name"], "strength": "Supporting (stated)"})
                    break
    else:
        for f in out["findings"][:8]:
            if f["severity"] in ("critical", "high"):
                proof.append({"evidence": f"{f['title']}" + (f" — {f['evidence'][0]}" if f["evidence"] else ""),
                              "source": "logs" if f["source"] == "logs" else "event logs", "strength": "Direct"})
        for i in out["indicators"]:
            if i["seen_in_evidence"] and "report" in i["sources"]:
                proof.append({"evidence": f"Reported indicator {i['value']} found in the evidence", "source": "; ".join(i["seen_in"]),
                              "strength": "Direct"})
        for x in a.get("findings", [])[:4]:
            proof.append({"evidence": f"{x['finding']}: {x['detail']}", "source": ", ".join(a["sources"]), "strength": "Direct"})
    return proof[:20], bool(domain)


def _eids(ev, ids):
    return [x for x in ((ev.get("stats") or {}).get("event_ids") or []) if x.get("eid") in ids]


def _conclusions(run, out):
    proven, supported, nd = [], [], []
    for f in out["findings"]:
        if f["severity"] in ("critical", "high") and len(proven) < 8:
            when = f" ({f['first'][:16]} to {f['last'][:16]})" if f["first"] else ""
            proven.append(f"{f['title']}{when}: shown by {f['count'] or 'the'} event{'s' if f['count'] != 1 else ''} in the "
                          f"{'uploaded logs' if f['source'] == 'logs' else 'event logs'}.")
    for i in out["indicators"]:
        if i["seen_in_evidence"] and len(proven) < 14 and "report" in i["sources"]:
            proven.append(f"Indicator {i['value']} named in the reports is present in the evidence ({'; '.join(i['seen_in'])}).")
    for x in out["audit"]["findings"]:
        if x["risk"] == "High":
            proven.append(f"{x['finding']} at the time of the audit ({x['detail'][:120]}).")
    if out["actors"]:
        supported.append(f"The reports attribute the activity to {', '.join(out['actors'])}; the uploaded evidence "
                         + ("contains indicators that the reports list." if any(i["seen_in_evidence"] and "report" in i["sources"]
                                                                                 for i in out["indicators"]) else
                            "does not by itself prove the attribution."))
    rep_only = [t["id"] for t in out["techniques"] if t["sources"] == ["report"]]
    if rep_only:
        supported.append(f"Techniques {', '.join(rep_only[:10])} are described in the reports but not seen in the uploaded logs.")
    for w in out["weaknesses"][:5]:
        supported.append(f"Weakness noted in the reports: {w['name']}.")
    for p in out["gaps"]:
        for i in p["items"]:
            if not i["provided"] and i["priority"] == "P1":
                nd.append(f"{i['what']} ({p['name']}) was not provided: {i['why']}")
    for g in out["evtx_summary"]["coverage_gaps"][:5]:
        nd.append(g)
    nd += out["not_seen"][:8]
    if not out["findings"] and not any(i["seen_in_evidence"] for i in out["indicators"]):
        nd.insert(0, "No malicious activity was found in the uploaded evidence itself; the case rests on the reports.")
    return {"proven": proven, "supported": supported, "not_determined": nd[:25]}


LESSON_FOR_WEAKNESS = {
    "Delayed detection (external notification)": "Detection depended on an outside notification: monitor endpoints and "
                                                 "the perimeter centrally (EDR, SIEM) so compromise is found in hours, not months.",
    "Short log retention / missing logs": "Logs had rolled over: keep security logs for at least 180 days (CERT-In) on a central collector.",
}


def _lessons_actions(run, out):
    lessons, actions = [], []
    for w in out["weaknesses"]:
        lessons.append(LESSON_FOR_WEAKNESS.get(w["name"], f"{w['name']}: {w.get('evidence', '')[:160]}".rstrip(": ")))
    for x in out["audit"]["findings"]:
        lessons.append(f"{x['finding']}: {x['fix']}")
        actions.append({"action": x["fix"], "priority": "P1" if x["risk"] == "High" else "P2", "why": x["finding"]})
    if any(i["hunt"] for i in out["indicators"]):
        actions.insert(0, {"action": "Block the case indicators at the firewall, proxy and DNS, and hunt for them across the "
                                     "estate (they are in the IoC feed already)", "priority": "P1", "why": "indicators of compromise"})
    if any(re.search(r"credential|password|kerberos|dcsync|lsass|logon succeeded|brute|spray", f["title"] or "", re.I)
           for f in out["findings"]) or any(re.search(r"credential|cookie|stealer", p["name"], re.I) for p in out["patterns"]):
        actions.insert(0, {"action": "Reset the passwords and revoke sessions / tokens of the affected accounts; check "
                                     "privileged groups", "priority": "P1", "why": "credential exposure"})
    for r in run.intel["recommendations"][:10]:
        actions.append({"action": r, "priority": "P2", "why": "report recommendation"})
    for f in out["findings"][:12]:
        if f["recommendation"] and f["severity"] in ("critical", "high"):
            actions.append({"action": f["recommendation"][:240], "priority": "P1" if f["severity"] == "critical" else "P2",
                            "why": f["title"]})
    for p in out["gaps"]:
        for i in p["items"]:
            if not i["provided"] and i["priority"] in ("P1", "P2"):
                actions.append({"action": f"Collect: {i['what']} ({p['name']}) — {i['how'][0]}", "priority": i["priority"],
                                "why": "evidence gap"})
    seen, acts = set(), []
    for a in actions:
        k = a["action"][:70].lower()
        if k not in seen:
            seen.add(k)
            acts.append(a)
    prio = {"P1": 0, "P2": 1, "P3": 2}
    acts.sort(key=lambda a: prio.get(a["priority"], 3))
    return list(dict.fromkeys(lessons))[:15], acts[:30]


def _email_actions(run, mails):
    lessons, acts = [], []
    bad = [r for r in mails if r["verdict"] != "No malicious indicator found"]
    if not bad:
        return lessons, acts
    subj = "; ".join(f"'{r['subject'][:50]}'" for r in bad[:3])
    acts.append({"priority": "P1", "why": "stop further clicks", "action": f"Search and purge {subj} from every mailbox "
                 "(by Message-ID, sender and subject); keep one copy as evidence."})
    acts.append({"priority": "P1", "why": "malicious infrastructure", "action": "Block the sender addresses, origin IPs, link "
                 "domains / URLs and attachment hashes at the mail gateway, proxy, DNS and EDR (they are in the IoC feed)."})
    acts.append({"priority": "P1", "why": "users who interacted", "action": "Identify recipients who opened links or attachments "
                 "(proxy / DNS / EDR logs); reset their passwords, revoke sessions and triage their endpoints."})
    acts.append({"priority": "P2", "why": "mailbox takeover persistence", "action": "Check the recipients' and sender's mailboxes "
                 "for new inbox rules, auto-forwarding, delegates and OAuth app consents."})
    if any(r["nic"]["claims_gov"] or r["nic"]["imitation"] or any(t.endswith("gov.in") or t.endswith("nic.in") for t in r["to"]) for r in bad):
        acts.append({"priority": "P1", "why": "Government (NIC) mail", "action": "Report to NIC (incident@nic-cert.nic.in / the NIC "
                     "nodal officer) and CERT-In (incident@cert-in.org.in) within 6 hours with the .eml files and this report."})
    for r in bad:
        if r["nic"]["account_compromise_suspected"]:
            acts.insert(0, {"priority": "P1", "why": f"compromised NIC mailbox {r['from']}", "action": f"Have NIC reset {r['from']}, "
                            "end all its sessions, enforce Kavach two-factor sign-in and provide its login history (client IPs, "
                            "user agents) for the incident window."})
            lessons.append("A genuine Government mailbox sent the lure: two-factor sign-in (Kavach) and alerts on log-ins "
                           "from unusual locations would have stopped or exposed the account takeover.")
        if r["nic"]["spoofed"] or r["nic"]["imitation"]:
            lessons.append("Government identities were imitated: users must check the real sender address, and mail from "
                           "outside NIC claiming gov.in / nic.in must be rejected (SPF / DMARC enforcement).")
    if any(a["risk"] in ("critical", "high") for r in bad for a in r["attachments"]):
        lessons.append("A weaponised attachment reached the inbox: block macros from the internet, executable and disk-image "
                       "attachments, and detonate attachments in a sandbox at the gateway.")
    if any(x["risk"] in ("critical", "high") for r in bad for x in r["links"]):
        lessons.append("A deceptive link reached users: rewrite and check URLs at click time and train users to hover before clicking.")
    if any(r["auth"]["dmarc"] == "fail" or r["auth"]["spf"] == "fail" for r in bad):
        lessons.append("Authentication failures were delivered: enforce DMARC (p=reject) for your domains and quarantine mail "
                       "failing SPF / DMARC from domains that publish a policy.")
    return lessons, acts


def _verdict(out):
    sev = out["severity"]
    proven = bool(out["conclusions"]["proven"])
    if out.get("_email_only"):
        return out["_email_only"]
    if proven and sev in ("critical", "high"):
        return "Compromise confirmed by the evidence"
    if proven:
        return "Malicious activity found in the evidence"
    if out["findings"]:
        return "Suspicious activity; compromise not confirmed"
    return "Compromise reported; not confirmed by the uploaded evidence"


def _tech_answer(out, tactics):
    ts = [t for t in out["techniques"] if t["tactic"] in tactics]
    if not ts:
        return None, None
    in_logs = [t for t in ts if any(s != "report" for s in t["sources"])]
    names = "; ".join(f"{t['id']} {t['name']}".strip() for t in ts[:4])
    return names, ("Direct" if in_logs else "Supporting")


def key_questions(out):
    """The questions every compromise case must answer, answered only from the evidence, each with its strength:
    Direct (the record proves it), Supporting (consistent, needs corroboration), Inference, Not established."""
    q = []
    sysn = out.get("system") or "the system"
    first, last = (out.get("period") or {}).get("first"), (out.get("period") or {}).get("last")
    a = out.get("audit") or {}
    dom = a.get("domain") or next((x["value"] for x in out.get("assets", []) if x["type"] == "internal_domain"), "")
    direct_dom = [p for p in out.get("proof", []) if p["strength"] == "Direct"]
    if out.get("kind") == "email":
        ov = (out.get("email") or {}).get("overall") or {}
        q.append(["Is the e-mail genuine, spoofed or from a compromised account?", ov.get("kind") or out["verdict"],
                  "Direct" if ov.get("verdict") in ("Malicious", "Suspicious") else "Supporting"])
    if out.get("domain_case") and dom:
        q.append([f"Was {sysn} a domain member during the attack?", f"Yes. Member of {dom}"
                  + (f" ({len(direct_dom)} direct proof items, chapter 6)." if direct_dom else "."),
                  "Direct" if direct_dom else "Supporting"])
    elif out.get("kind") != "email":
        q.append([f"Was {sysn} a domain member during the attack?",
                  "Not shown: no domain name, NETLOGON or Kerberos record in the evidence (could be a workgroup PC).", "Not established"])
    accs = [x["value"] for x in out.get("assets", []) if x["type"] == "account"]
    q.append(["Which user account was involved?", ", ".join(accs[:3]) + "." if accs else "No account is named in the evidence.",
              "Supporting" if accs else "Not established"])
    if first:
        src = next((t["source"] for t in out.get("timeline", []) if t["date"][:10] == first), "")
        q.append(["When did the malicious activity start?", f"{first} (first dated event, source: {src or 'evidence'})"
                  + (f"; last activity {last}." if last and last != first else "."), "Supporting" if src == "report" else "Direct"])
    else:
        q.append(["When did the malicious activity start?", "No dated event in the evidence.", "Not established"])
    for label, tac, none in (("Was command-and-control (C2) communication seen?", ("Command and Control",),
                              "No C2 record in the evidence; check proxy, DNS and firewall logs for the indicators."),
                             ("How did the attacker get in and run code?", ("Initial Access", "Execution"), "Not shown by the evidence."),
                             ("How did the attacker stay on the system (persistence)?", ("Persistence",), "No persistence record found."),
                             ("Were credentials or sessions stolen?", ("Credential Access",), "No credential-theft record found."),
                             ("Did the attacker move to other systems?", ("Lateral Movement",), "No lateral-movement record found."),
                             ("Did data leave the network (exfiltration)?", ("Exfiltration",), "No record yet shows data leaving.")):
        names, st = _tech_answer(out, tac)
        q.append([label, ("Yes: " + names + ".") if names else none, st or "Not established"])
    cov = [c for c in out.get("coverage", []) if c.get("first")]
    if cov and first:
        earliest = min(c["first"] for c in cov)[:10]
        q.append(["Do the logs cover the attack dates?", f"Yes. Logs start {earliest}, before the first activity ({first})."
                  if earliest <= first else f"No. The earliest log starts {earliest}, after the first activity ({first}): "
                  "absence of events is not proof that nothing happened.", "Direct"])
    else:
        q.append(["Do the logs cover the attack dates?", "No logs with dates were provided.", "Not established"])
    hunt_n = sum(1 for i in out.get("indicators", []) if i.get("hunt"))
    seen = sum(1 for i in out.get("indicators", []) if i.get("seen_in_evidence"))
    q.append(["Which indicators should be blocked and hunted?", f"{hunt_n} indicators (chapter 8) are in the IoC feed; "
              f"{seen} were found in the evidence itself." if hunt_n else "No external indicator was found.",
              "Direct" if seen else ("Supporting" if hunt_n else "Not established")])
    if out.get("actors"):
        q.append(["Who is behind it?", "The reports attribute it to " + ", ".join(out["actors"][:3]) + ".", "Supporting"])
    q.append(["Is the compromise confirmed?", out["verdict"] + ".",
              "Direct" if out["conclusions"]["proven"] else ("Inference" if out.get("findings") else "Not established")])
    return q


# ====================================================================== narrative (local AI, checked)

SECTIONS = [
    ("cover", "One or two sentences for the cover of the case study: what happened to which system and what the "
              "study explains.", 60),
    ("glance", "A short paragraph (at most 110 words) summarising the case: how the attack started, what the attacker "
               "did, how it was found, and the current state.", 140),
    ("timeline", "One or two sentences introducing the attack timeline.", 60),
    ("flow", "Two sentences describing the attack flow across the ATT&CK tactics, in order.", 80),
    ("system", "One or two sentences describing the affected system from its profile.", 60),
    ("findings", "One or two sentences on the security weaknesses found on the endpoint and why they mattered.", 70),
    ("lessons", "Two or three sentences on the main lessons for the organisation.", 90),
    ("conclusion", "A short paragraph (at most 100 words) for the forensic report conclusion: what the evidence proves, "
                   "what it supports, and what could not be determined.", 130),
]


EMAIL_SECTION = ("email", "A short paragraph (at most 110 words) for the e-mail forensic report: whether the message is genuine, "
                          "spoofed or from a compromised account, where it came from, what its links and attachments do, and "
                          "the verdict.", 140)


def facts_text(f):
    L = [f"Case: {f['meta']['title']}", f"Reference: {f['meta']['ref'] or 'none'}", f"System: {f['system'] or 'unknown'}",
         f"Type of crime: {f['crime_type']}", f"Severity: {f['severity']}", f"Verdict: {f['verdict']}",
         f"Period: {f['period']['first'] or '?'} to {f['period']['last'] or '?'}"]
    if f["actors"]:
        L.append("Threat actor (from reports): " + ", ".join(f["actors"]))
    if f["malware"]:
        L.append("Malware / tools: " + ", ".join(f["malware"]))
    if f["audit"]["profile"]:
        L.append("System profile: " + "; ".join(f"{k}: {v}" for k, v in f["audit"]["profile"][:14]))
    if f["audit"]["findings"]:
        L.append("Audit findings: " + "; ".join(f"{x['finding']} ({x['risk']})" for x in f["audit"]["findings"][:10]))
    L.append("Evidence: " + ", ".join(f"{e['name']} ({e['kind']})" for e in f["evidence"][:25]))
    for t in f["timeline"][:25]:
        L.append(f"Timeline {t['date']}: {t['event']} [{t['source']}]")
    if f["tactics"]:
        L.append("ATT&CK flow: " + " -> ".join(f"{t['tactic']} ({', '.join(t['techniques'][:4])})" for t in f["tactics"]))
    for x in f["findings"][:12]:
        L.append(f"Finding ({x['severity']}, {x['source']}): {x['title']}")
    inds = [i for i in f["indicators"] if i["hunt"]][:15]
    if inds:
        L.append("Indicators: " + ", ".join(f"{i['value']}{' (seen in evidence)' if i['seen_in_evidence'] else ''}" for i in inds))
    for w in f["weaknesses"][:6]:
        L.append(f"Weakness: {w['name']}")
    for qq in f.get("questions") or []:
        L.append(f"Q: {qq[0]} A: {qq[1]} [{qq[2]}]")
    for k, v in f["conclusions"].items():
        for s in v[:6]:
            L.append(f"{k.replace('_', ' ').title()}: {s}")
    for r in (f.get("email") or {}).get("messages", [])[:8]:
        a = r["auth"]
        o = r["path"]["origin"]
        L.append(f"E-mail '{r['subject'][:100]}' from {r['from']} to {', '.join(r['to'][:4])} on {r['date']}: verdict "
                 f"{r['verdict']} ({r['kind']}), score {r['score']}; SPF {a['spf'] or 'none'}, DKIM {a['dkim'] or 'none'}, "
                 f"DMARC {a['dmarc'] or 'none'}" + (f"; origin IP {o['ip']}" if o else "") +
                 (f"; client IP {r['x_originating_ip']}" if r["x_originating_ip"] else ""))
        for x in r["reasons"][:8]:
            L.append(f"E-mail observation ({x['severity']}): {x['text']}")
        n = r["nic"]
        if n["claims_gov"] or n["imitation"]:
            L.append("NIC: " + ("spoofed Government sender" if n["spoofed"] else "imitation of a Government domain" if n["imitation"]
                                else "genuine NIC mailbox, probably compromised" if n["account_compromise_suspected"] else "genuine NIC route"))
        sc = r.get("scope") or {}
        if sc.get("recipients"):
            L.append(f"Recipients found in the logs: {len(sc['recipients'])}")
        if sc.get("link_clients"):
            L.append(f"Clients that reached the link domains: {', '.join(sc['link_clients'][:6])}")
    if f["meta"]["notes"]:
        L.append("Analyst notes: " + f["meta"]["notes"][:800])
    if f["meta"].get("intel_summary"):
        L.append("Report summary: " + f["meta"]["intel_summary"][:900])
    return "\n".join(L)


SYSTEM_PROMPT = ("You are a senior digital forensics and incident response analyst writing part of a formal case study. "
                 "Use ONLY the facts given. Never invent names, IP addresses, domains, dates, numbers or events. If a fact "
                 "is not given, do not mention it. Write plain prose in English: no markdown, no headings, no lists, no "
                 "preamble. Be precise and neutral; say 'the reports state' for facts that come only from reports.")

TOKEN_RX = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b|\b[a-f0-9]{32,64}\b|\bT\d{4}(?:\.\d{3})?\b|\bCVE-\d{4}-\d+\b|"
                      r"\b(?:[a-z0-9-]+\.)+(?:com|net|org|in|info|io|ru|cn|xyz|top|biz|gov|co|me|app)\b|\b(?:19|20)\d{2}\b|"
                      r"\b[A-Z][A-Z0-9]{1,}(?:-[A-Z0-9]+){1,}\b", re.I)


def check_text(text, facts_blob):
    """Drop every sentence that names an IP, domain, hash, technique, CVE, year or host that is not in the facts."""
    text = re.sub(r"[*#`_]{1,3}", "", text or "").strip()
    text = re.sub(r"^(?:here is|sure|certainly)[^:\n]*:\s*", "", text, flags=re.I)
    blob = facts_blob.lower()
    kept, dropped = [], 0
    for s in re.split(r"(?<=[.!?])\s+", text):
        bad = [t for t in TOKEN_RX.findall(s) if t.lower() not in blob]
        if bad:
            dropped += 1
            continue
        if s.strip():
            kept.append(s.strip())
    return " ".join(kept), dropped


def rules_text(f):
    """The narrative without AI: written from the facts."""
    sysn = f["system"] or "the affected system"
    actor = f" attributed by the reports to {', '.join(f['actors'])}" if f["actors"] else ""
    first, last = f["period"]["first"], f["period"]["last"]
    period = f" between {first} and {last}" if first and last and first != last else (f" on {first}" if first else "")
    tl = " -> ".join(t["tactic"] for t in f["tactics"]) or "no ATT&CK tactic could be mapped"
    n_crit = sum(1 for x in f["findings"] if x["severity"] in ("critical", "high"))
    seen = [i["value"] for i in f["indicators"] if i["seen_in_evidence"]][:3]
    weak = [x["finding"].lower() for x in f["audit"]["findings"][:3]] or [w["name"].lower() for w in f["weaknesses"][:3]]
    prof = dict(f["audit"]["profile"])
    em = (f.get("email") or {}).get("messages") or []
    ov = (f.get("email") or {}).get("overall") or {}
    email_txt = ""
    if em:
        prim = em[ov.get("primary") or 0]
        a = prim["auth"]
        o = prim["path"]["origin"]
        bits = [f"{len(em)} e-mail message{'s were' if len(em) != 1 else ' was'} examined offline; the overall verdict is "
                f"{ov['verdict'].lower()} ({ov['kind'].lower()})."]
        bits.append(f"The key message, '{prim['subject'][:80]}', came from {prim['from'] or 'an unknown sender'}"
                    + (f" through {o['ip']}" if o else "") + f"; SPF {a['spf'] or 'none'}, DKIM {a['dkim'] or 'none'} and "
                    f"DMARC {a['dmarc'] or 'none'}.")
        if prim["reasons"]:
            bits.append("Main observations: " + "; ".join(x["text"] for x in prim["reasons"][:3]) + ".")
        n = prim["nic"]
        if n["spoofed"]:
            bits.append("It claims a Government (NIC) sender but did not come from NIC mail servers: it is spoofed.")
        elif n["account_compromise_suspected"]:
            bits.append("It left NIC servers from the genuine mailbox, so that account is probably compromised.")
        elif n["imitation"]:
            bits.append("The sender domain imitates a Government of India mail domain.")
        email_txt = " ".join(bits)
    if f.get("kind") == "email":
        return {
            "cover": f"{f['crime_type']} targeting {sysn}: what the message is, where it really came from and what to do next.",
            "glance": email_txt + f" {len([i for i in f['indicators'] if i['hunt']])} indicators were extracted for blocking and hunting.",
            "timeline": "The timeline uses the message dates, the Received hops and the matching log lines; times are in UTC where the "
                        "headers give a time zone.",
            "flow": f"The activity maps to {len(f['techniques'])} ATT&CK techniques across these tactics: {tl}.",
            "system": f"The message{'s were' if len(em) != 1 else ' was'} addressed to {sysn}.",
            "findings": f"The examination recorded {n_crit} critical or high observations in the headers, links and attachments.",
            "lessons": "The lessons and actions below follow from how the message passed the defences and what the evidence could not show.",
            "conclusion": (f"The evidence {'proves' if f['conclusions']['proven'] else 'does not prove'} that the e-mail is malicious. "
                           f"{len(f['conclusions']['proven'])} statements are proven, {len(f['conclusions']['supported'])} are supported "
                           f"and {len(f['conclusions']['not_determined'])} questions remain open."),
            "email": email_txt,
        }
    return {
        "email": email_txt,
        "cover": f"{f['crime_type']} affecting {sysn}{actor}: how it happened, what the evidence shows and what to do next.",
        "glance": (f"This case concerns {f['crime_type']} affecting {sysn}{actor}{period}. "
                   f"The uploaded evidence ({len(f['evidence'])} items) was analysed: {len(f['findings'])} findings, "
                   f"{n_crit} of them critical or high, and {len([i for i in f['indicators'] if i['hunt']])} indicators of "
                   f"compromise" + (f", of which {', '.join(seen)} {'was' if len(seen) == 1 else 'were'} found in the "
                                    f"evidence" if seen else "") + f". Verdict: {f['verdict'].lower()}."),
        "timeline": f"The timeline merges dates from the reports, the log findings and the event logs"
                    f"{period}; times are as recorded in each source.",
        "flow": f"The activity maps to {len(f['techniques'])} ATT&CK techniques across these tactics: {tl}.",
        "system": (f"{sysn} runs {prof.get('Operating system', 'an operating system not recorded in the evidence')}"
                   + (f" and is a member of {prof['Domain / workgroup']}" if prof.get("Domain / workgroup") else "") + "."
                   if prof else "No system audit report was provided, so the profile below comes from the logs and reports."),
        "findings": (f"The audit shows {', '.join(weak)}. None of these alone explains the compromise, but each made "
                     f"the foothold easier to gain, keep or widen." if weak else
                     "No configuration weaknesses could be assessed: provide a system audit report."),
        "lessons": "The lessons below come from the weaknesses found and the evidence that was missing; the open "
                   "actions are ordered by priority.",
        "conclusion": (f"The evidence {'proves' if f['conclusions']['proven'] else 'does not prove'} malicious activity on "
                       f"{sysn}. {len(f['conclusions']['proven'])} statements are proven by the evidence, "
                       f"{len(f['conclusions']['supported'])} are supported by the reports, and "
                       f"{len(f['conclusions']['not_determined'])} questions could not be answered from what was provided."),
    }


def narrative(run):
    f = run.facts
    base = rules_text(f)
    out = {"by": "rules", "model": None, "sections": dict(base), "dropped": 0}
    if not run.b["use_ai"] or not run.cfg.get("case_builder_ai", True):
        run.log("Local AI is off for this build: narrative written from rules")
        return out
    try:
        import agent
        cfg = {**agent.DEFAULTS, **run.cfg}
        models = agent.list_models(cfg)
        if not models:
            raise agent.LLMError("the AI server has no models")
        model = agent.resolve_model(cfg)
    except Exception as e:  # noqa: BLE001
        run.log(f"Local AI not reachable ({str(e)[:160]}): narrative written from rules", "warn")
        return out
    blob = facts_text(f)
    allowed = blob + " " + json.dumps(_jsonable({k: f[k] for k in ("indicators", "timeline", "techniques", "assets",
                                                                     "evidence", "audit")}), default=str)
    run.log(f"Local AI: {model} writes {len(SECTIONS) + (1 if (f.get('email') or {}).get('messages') else 0)} sections from {len(blob):,} characters of facts; every "
            f"sentence is checked against the facts")
    out.update({"by": "ai", "model": model})
    t_tok, t_time = 0, 0.0
    sections = SECTIONS + ([EMAIL_SECTION] if (f.get("email") or {}).get("messages") else [])
    if f.get("kind") == "email":
        sections = [x for x in sections if x[0] not in ("system", "findings")]
    for i, (key, ask, words) in enumerate(sections):
        run.check()
        msgs = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"FACTS\n{blob}\n\nTASK\n{ask} Maximum {words} words."}]
        t1, n, parts, last = time.time(), 0, [], time.time()
        try:
            for chunk in agent.stream_chat(cfg, msgs, use_cache=False):
                parts.append(chunk)
                n += 1
                if time.time() - last > 4:
                    last = time.time()
                    rate = n / max(0.1, time.time() - t1)
                    run.log(f"AI writing '{key}': {n} tokens ({rate:.1f} tokens/s)")
                    run.progress((i + min(0.95, n / max(1, words * 1.6))) / len(sections))
                if n > words * 4:
                    break
        except Exception as e:  # noqa: BLE001
            if isinstance(e, Cancelled):
                raise
            run.log(f"⚠ AI failed on '{key}' ({str(e)[:120]}): rules text used for the rest", "warn")
            out["by"] = "ai+rules"
            break
        text, dropped = check_text("".join(parts), allowed)
        dt = time.time() - t1
        t_tok += n
        t_time += dt
        out["dropped"] += dropped
        if len(text.split()) >= 8:
            out["sections"][key] = " ".join(text.split()[: int(words * 1.25)])
        else:
            out["by"] = "ai+rules"
        run.log(f"AI wrote '{key}' in {_dur(dt)} ({n} tokens)" + (f"; {dropped} unsupported sentence(s) removed" if dropped else ""))
        if i == 0 and t_time > 0:
            per = t_time
            run.plan["ai"] = per * len(sections)
        run.progress((i + 1) / len(sections))
    if t_time:
        run.log(f"Local AI finished: {t_tok} tokens in {_dur(t_time)} ({t_tok / t_time:.1f} tokens/s)")
    return out
