"""Threat hunting store: every imported event in one local SQLite database, searchable across all time.

  * bulk import of SIEM exports (CSV / JSON / JSONL / syslog / text, .gz) and Windows .evtx, de-duplicated by
    file SHA-256, as background jobs with progress; optional watch folders (config only) for daily exports
  * a small hunt query language compiled to parameterised SQL over a fixed field whitelist (no SQL injection)
  * entity timelines (IP / user / host), ATT&CK hunt packs, saved hunts that run on a schedule
  * retro-hunting: indicators (offline feeds + learned verdicts) matched against the whole history; addresses in
    the trusted inventory are never reported as indicator hits

Query language (see QUERY_HELP):
    event_id=4625 src_ip=@external | dcount user by src_ip | where dcount >= 10 | sort -dcount
"""
import hashlib
import ipaddress
import json
import math
import os
import re
import sqlite3
import statistics
import threading
import time
import uuid
from collections import Counter, OrderedDict, defaultdict
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import config_store
import engine
import evtx
import memory
import parsers
import trust

DB_NAME = "events.db"
COLS = ["ts", "src_ip", "dst_ip", "src_port", "dst_port", "protocol", "user", "target_user", "subject_user", "host",
        "src_host", "event_id", "logon_type", "auth", "action", "outcome", "process", "parent_process", "command",
        "url", "domain", "method", "status", "user_agent", "bytes_in", "bytes_out", "hash", "file_path", "service",
        "group_name", "signature", "severity", "vendor", "source_type", "device", "query_type", "rcode", "session_id",
        "assigned_ip", "message", "file", "line", "ref", "raw"]
INT_COLS = {"src_port", "dst_port", "logon_type", "status", "bytes_in", "bytes_out", "line"}
IP_COLS = {"src_ip", "dst_ip", "assigned_ip"}
INDEXED = ["ts", "src_ip", "dst_ip", "user", "host", "event_id", "process", "domain", "hash", "dataset", "auth"]
PSEUDO = {"ip": ["src_ip", "dst_ip", "assigned_ip"], "any_user": ["user", "target_user", "subject_user"],
          "any_host": ["host", "src_host"]}
ALIASES = {"eid": "event_id", "eventid": "event_id", "cmd": "command", "commandline": "command", "proc": "process",
           "image": "process", "src": "src_ip", "dst": "dst_ip", "computer": "host", "hostname": "host",
           "username": "user", "time": "ts", "sport": "src_port", "dport": "dst_port", "port": "dst_port",
           "query": "domain", "sha256": "hash", "group": "group_name", "workstation": "src_host", "logontype": "logon_type",
           "sourcetype": "source_type", "result": "auth", "users": "any_user", "hosts": "any_host"}
MAX_ROWS = 10000
DEFAULT_ROWS = 200
MAX_GROUPS = 5000
MAX_QUERY = 4000
QUERY_SECONDS = 30
BATCH = 5000
RAW_KEEP = 2000
EXTS = {".csv", ".tsv", ".json", ".jsonl", ".ndjson", ".log", ".txt", ".gz", ".evtx", ".xml", ".syslog", ".zip",
        ".cef", ".leef", ".out", ""}

_write_lock = threading.Lock()
_jobs = {}
_jobs_lock = threading.Lock()


class HuntError(ValueError):
    pass


# ------------------------------------------------------------------ database

def db_path():
    return config_store.DATA_DIR / "hunt" / DB_NAME


def _private(p, mode=0o600):
    try:
        os.chmod(p, mode)
    except OSError:
        pass


def fts_available():
    try:
        c = sqlite3.connect(":memory:")
        c.execute("CREATE VIRTUAL TABLE t USING fts5(x)")
        c.close()
        return True
    except sqlite3.Error:
        return False


def _init(conn, fulltext):
    cols = ", ".join(f"{c} {'INTEGER' if c in INT_COLS else 'TEXT COLLATE NOCASE'}" for c in COLS)
    conn.executescript(f"""
        CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE IF NOT EXISTS datasets(id INTEGER PRIMARY KEY, name TEXT, kind TEXT, created TEXT, actor TEXT,
            files INTEGER DEFAULT 0, events INTEGER DEFAULT 0, first TEXT, last TEXT, note TEXT);
        CREATE TABLE IF NOT EXISTS files(id INTEGER PRIMARY KEY, dataset INTEGER, name TEXT, sha256 TEXT UNIQUE,
            bytes INTEGER, events INTEGER, failures INTEGER, format TEXT, imported TEXT, first TEXT, last TEXT);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, dataset INTEGER, {cols});
        CREATE TABLE IF NOT EXISTS ioc_hits(id INTEGER PRIMARY KEY, ioc_type TEXT, ioc_value TEXT COLLATE NOCASE,
            source TEXT, description TEXT, event INTEGER, field TEXT, ts TEXT, found TEXT,
            UNIQUE(ioc_type, ioc_value, event));
        CREATE TABLE IF NOT EXISTS hunts(id TEXT PRIMARY KEY, name TEXT, query TEXT, technique TEXT, description TEXT,
            schedule_minutes INTEGER DEFAULT 0, enabled INTEGER DEFAULT 1, created TEXT, actor TEXT,
            last_run TEXT, last_count INTEGER, last_new INTEGER, seen TEXT);
        CREATE TABLE IF NOT EXISTS hunt_runs(id INTEGER PRIMARY KEY, hunt TEXT, ts TEXT, count INTEGER, new INTEGER,
            ms INTEGER, error TEXT, sample TEXT);
        CREATE INDEX IF NOT EXISTS ix_hits_event ON ioc_hits(event);
        CREATE INDEX IF NOT EXISTS ix_runs_hunt ON hunt_runs(hunt, id);
    """)
    for c in INDEXED:
        conn.execute(f"CREATE INDEX IF NOT EXISTS ix_ev_{c} ON events({c})")
    if "ekey" not in {r[1] for r in conn.execute("PRAGMA table_info(events)")}:
        conn.execute("ALTER TABLE events ADD COLUMN ekey TEXT")      # event fingerprint: duplicates are skipped
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS ix_ev_ekey ON events(ekey)")
    has_fts = conn.execute("SELECT 1 FROM sqlite_master WHERE name='events_fts'").fetchone()
    if fulltext and not has_fts and fts_available():
        conn.executescript("""
            CREATE VIRTUAL TABLE events_fts USING fts5(raw, content='events', content_rowid='id',
                                                        tokenize='unicode61 remove_diacritics 0');
            CREATE TRIGGER IF NOT EXISTS ev_ai AFTER INSERT ON events BEGIN
                INSERT INTO events_fts(rowid, raw) VALUES (new.id, new.raw); END;
            CREATE TRIGGER IF NOT EXISTS ev_ad AFTER DELETE ON events BEGIN
                INSERT INTO events_fts(events_fts, rowid, raw) VALUES ('delete', old.id, old.raw); END;
        """)
        if conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]:
            conn.execute("INSERT INTO events_fts(events_fts) VALUES ('rebuild')")
    conn.commit()


def connect(write=False, cfg=None):
    p = db_path()
    if write or not p.exists():
        config_store.ensure_dirs()
        p.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        _private(p.parent, 0o700)
        conn = sqlite3.connect(p, timeout=60, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL")
        if not conn.execute("PRAGMA auto_vacuum").fetchone()[0] and not conn.execute(
                "SELECT COUNT(*) FROM sqlite_master").fetchone()[0]:
            conn.execute("PRAGMA auto_vacuum=INCREMENTAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.execute("PRAGMA cache_size=-65536")
        _init(conn, (cfg or {}).get("hunt_fulltext", True))
        for f in (p, Path(str(p) + "-wal"), Path(str(p) + "-shm")):
            if f.exists():
                _private(f)
        if not write:
            conn.close()
    if not write:
        conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    _functions(conn)
    return conn


def has_fts(conn):
    return bool(conn.execute("SELECT 1 FROM sqlite_master WHERE name='events_fts'").fetchone())


# ------------------------------------------------------------------ SQL functions (IP class, CIDR, regex)

_TRUSTED = {"configured_internal", "approved_asset", "configured_isp", "known_external_service"}
_INTERNAL = {"configured_internal", "approved_asset", "other_private", "loopback_linklocal"}
_inv = {"inv": None, "t": 0}


def _inventory():
    if _inv["inv"] is None or time.time() - _inv["t"] > 60:
        try:
            _inv["inv"] = trust.Inventory.load()
        except Exception:  # noqa: BLE001 - a broken inventory must not break searching
            _inv["inv"] = trust.Inventory({})
        _inv["t"] = time.time()
        _ip_class.cache_clear()
    return _inv["inv"]


@lru_cache(maxsize=65536)
def _ip_class(ip):
    if not ip:
        return ""
    try:
        return _inventory().classify(ip)["category"]
    except Exception:  # noqa: BLE001
        return "invalid"


@lru_cache(maxsize=1024)
def _net(cidr):
    return ipaddress.ip_network(cidr, strict=False)


def _ip_in(ip, cidr):
    if not ip:
        return 0
    try:
        return int(ipaddress.ip_address(ip.split("%")[0]) in _net(cidr))
    except ValueError:
        return 0


_NESTED_Q = re.compile(r"\([^)]*[+*}][^)]*\)\s*[+*{]")


@lru_cache(maxsize=256)
def _rx(pattern):
    if len(pattern) > 300 or _NESTED_Q.search(pattern):
        raise HuntError("regular expression too complex (nested repetition is not allowed)")
    return re.compile(pattern, re.I)


def _regexp(pattern, value):
    if value is None:
        return 0
    return int(bool(_rx(pattern).search(str(value)[:8192])))


def _functions(conn):
    conn.create_function("ip_class", 1, lambda ip: _ip_class(ip) if ip else "", deterministic=True)
    conn.create_function("ip_in", 2, _ip_in, deterministic=True)
    conn.create_function("regexp", 2, _regexp, deterministic=True)


# ------------------------------------------------------------------ normalisation for the store

def _auth(ev):
    eid = str(ev.get("event_id") or "")
    if eid in ("4624", "4648"):
        return "success"
    if eid in ("4625",):
        return "failure"
    if eid in ("4771", "4776"):
        st = str(ev.get("outcome") or ev.get("_status") or "").lower()
        return "" if st in ("0x0", "0") else "failure"
    t = f"{ev.get('outcome', '')} {ev.get('action', '')}".lower()
    raw = str(ev.get("raw") or ev.get("text") or "")[:400].lower()
    if not (ev.get("user") or ev.get("src_ip")):
        return ""
    if re.search(r"\b(failure|failed|fail|denied|rejected|invalid)\b", t) or "authentication failure" in raw \
            or "failed password" in raw or "login failed" in raw:
        return "failure" if (ev.get("user") or "logon" in t or "auth" in raw or "login" in raw) else ""
    if re.search(r"\b(success|succeeded|accepted)\b", t) or "accepted password" in raw or "accepted publickey" in raw:
        return "success" if ("logon" in t or "auth" in raw or "login" in raw or "accepted" in raw) else ""
    return ""


def _ts(v):
    if isinstance(v, datetime):
        if v.tzinfo:
            v = v.astimezone(timezone.utc).replace(tzinfo=None)
        return v.strftime("%Y-%m-%d %H:%M:%S")
    return None


def row_from_event(ev):
    """parsers.iter_events() event -> store row (dict of COLS)."""
    out = {}
    for c in COLS:
        v = ev.get("group" if c == "group_name" else c)
        if v in (None, ""):
            continue
        if c == "ts":
            v = _ts(v)
        elif c in INT_COLS:
            try:
                v = int(v)
            except (TypeError, ValueError):
                continue
        else:
            v = str(v)[:RAW_KEEP if c in ("raw", "command", "message") else 1000]
        out[c] = v
    out.setdefault("raw", str(ev.get("text") or "")[:RAW_KEEP])
    a = _auth(ev)
    if a:
        out["auth"] = a
    return out


def _d(d, *keys):
    for k in keys:
        v = d.get(k)
        if v not in (None, "", "-"):
            return str(v)
    return ""


def row_from_evtx(rec, file_name):
    """evtx.Reader record -> store row."""
    import domain_forensics
    d = rec.get("Data") or {}
    eid = rec.get("EventID") or ""
    out = {"ts": _ts(evtx.parse_time(rec.get("TimeCreated"))), "event_id": eid, "host": rec.get("Computer") or "",
           "vendor": rec.get("Provider") or "", "source_type": "windows", "file": file_name,
           "line": rec.get("EventRecordID"), "ref": f"{file_name}#{rec.get('EventRecordID')}",
           "signature": f"{rec.get('Channel') or ''} {eid}".strip()}
    user = _d(d, "TargetUserName", "User", "AccountName", "SourceUser", "SubjectUserName")
    if eid in ("4728", "4732", "4756", "4729", "4733", "4757"):
        out["group_name"] = _d(d, "TargetUserName")
        m = re.match(r"CN=([^,]+)", _d(d, "MemberName"))
        user = m.group(1) if m else _d(d, "MemberName", "MemberSid")
    out["user"] = user.split("@")[0]
    sub = _d(d, "SubjectUserName")
    if sub:
        out["subject_user"] = sub
    out["target_user"] = _d(d, "TargetUserName") if sub else ""
    for col, keys in (("src_ip", ("IpAddress", "SourceIp", "SourceAddress", "ClientAddress")),
                      ("dst_ip", ("DestinationIp", "DestAddress")),
                      ("src_port", ("IpPort", "SourcePort")), ("dst_port", ("DestinationPort", "DestPort")),
                      ("src_host", ("WorkstationName", "Workstation", "SourceHostname")),
                      ("logon_type", ("LogonType",)),
                      ("process", ("NewProcessName", "Image", "ProcessName", "SourceImage", "Application")),
                      ("parent_process", ("ParentProcessName", "ParentImage")),
                      ("command", ("CommandLine", "ScriptBlockText", "ImagePath", "ServiceFileName", "Payload")),
                      ("service", ("ServiceName", "TaskName")), ("domain", ("QueryName", "DestinationHostname")),
                      ("hash", ("Hashes", "Hash")), ("file_path", ("TargetFilename", "ObjectName", "TargetImage")),
                      ("protocol", ("Protocol",)), ("session_id", ("TargetLogonId", "LogonId")),
                      ("outcome", ("Status", "FailureReason", "Result"))):
        v = _d(d, *keys)
        if v:
            out[col] = v
    for c in ("src_ip", "dst_ip"):
        if c in out:
            out[c] = out[c].removeprefix("::ffff:")
            if out[c] in ("::1", "127.0.0.1"):
                out.pop(c)
    for c in ("src_port", "dst_port", "logon_type"):
        if c in out:
            try:
                out[c] = int(out[c])
            except ValueError:
                out.pop(c)
    level = rec.get("Level") or ""
    out["severity"] = {"1": "critical", "2": "error", "3": "warning", "4": "information"}.get(level, level)
    out["message"] = domain_forensics.summary(domain_forensics.fevent(rec, file_name))
    sysf = f"EventID={eid} Channel={rec.get('Channel')} Provider={rec.get('Provider')} Computer={rec.get('Computer')}"
    out["raw"] = (sysf + " " + " ".join(f"{k}={v}" for k, v in d.items() if v not in ("", "-")))[:RAW_KEEP]
    ev = dict(out, _status=out.get("outcome"))
    a = _auth(ev)
    if a:
        out["auth"] = a
    return {k: v for k, v in out.items() if v not in (None, "")}


def _enrich(row, norm):
    """SIEM exports often keep the real event in a message / _raw column: pull missing fields out of it.
    Only for the hunt store - the normal analysis is unchanged."""
    if row.get("src_ip") and row.get("user") and row.get("event_id"):
        return row
    msg = row.get("message") or ""
    if not msg or len(msg) < 12:
        return row
    try:
        ev = parsers.parse_text_line(msg[:parsers.MAX_LINE], norm)
    except Exception:  # noqa: BLE001 - enrichment is best effort
        return row
    for k, v in ev.items():
        c = "group_name" if k == "group" else k
        if c in COLS and c not in row and v not in (None, "") and c not in ("ts", "raw", "file", "line", "ref"):
            if c in INT_COLS:
                try:
                    v = int(v)
                except (TypeError, ValueError):
                    continue
            row[c] = str(v)[:1000] if c not in INT_COLS else v
    if "auth" not in row:
        a = _auth(dict(row))
        if a:
            row["auth"] = a
    return row


# ------------------------------------------------------------------ import

def _sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def expand(paths):
    """Files to import from files / folders (folders: recursive, supported extensions only)."""
    out = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            out += sorted(f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in EXTS
                          and not any(part.startswith(".") for part in f.relative_to(p).parts))
        elif p.is_file():
            out.append(p)
    return out


KEY_SKIP = {"file", "line", "ref"}


class Deduper:
    """Event fingerprints. The same log line imported again (another export, an overlapping time window, the
    same events in a different file) gets the same key and is skipped by the unique index. Identical lines
    that really occur several times in one import are kept: the n-th repeat gets its own key, so re-importing
    them still adds nothing, while a later export with one more repeat adds exactly that one."""

    def __init__(self, window=300000):
        self.seen = OrderedDict()
        self.window = window

    def key(self, row):
        base = row.get("raw") or json.dumps([row.get(c) for c in COLS if c not in KEY_SKIP], default=str)
        h = hashlib.blake2b(str(base).strip().encode("utf-8", "replace"), digest_size=12).digest()
        n = self.seen.pop(h, -1) + 1
        self.seen[h] = n
        if len(self.seen) > self.window:
            self.seen.popitem(last=False)
        return h.hex() if not n else hashlib.blake2b(h + n.to_bytes(4, "big"), digest_size=12).hexdigest()


def _insert(conn, dataset, rows, dedupe=None):
    """Insert rows; returns how many were new (duplicates of stored events are skipped)."""
    if not rows:
        return 0
    dedupe = dedupe or Deduper()
    cols = ["dataset"] + COLS + ["ekey"]
    sql = f"INSERT OR IGNORE INTO events({','.join(cols)}) VALUES ({','.join('?' * len(cols))})"
    before = conn.execute("SELECT COALESCE(MAX(id), 0) FROM events").fetchone()[0]
    conn.executemany(sql, [[dataset] + [r.get(c) for c in COLS] + [dedupe.key(r)] for r in rows])
    return conn.execute("SELECT COUNT(*) FROM events WHERE id > ?", (before,)).fetchone()[0]


def backfill_keys(conn, progress=None):
    """Give events stored by older versions their fingerprint (once), so they count as duplicates too."""
    row = conn.execute("SELECT v FROM meta WHERE k='ekey_backfill'").fetchone()
    if row and row[0] == "done":
        return 0
    dd, n, last = Deduper(), 0, 0
    while True:
        rows = conn.execute(f"SELECT id, {', '.join(COLS)} FROM events WHERE id > ? AND ekey IS NULL ORDER BY id "
                            f"LIMIT 20000", (last,)).fetchall()
        if not rows:
            break
        with _write_lock:
            conn.executemany("UPDATE OR IGNORE events SET ekey=? WHERE id=?",
                             [(dd.key(dict(zip(COLS, tuple(r)[1:]))), r[0]) for r in rows])
            conn.commit()
        last, n = rows[-1][0], n + len(rows)
        if progress:
            progress({"file": "preparing duplicate check of stored events", "events": n})
    with _write_lock:
        conn.execute("INSERT OR REPLACE INTO meta(k, v) VALUES ('ekey_backfill', 'done')")
        conn.commit()
    return n


def create_dataset(name, kind, actor, note=""):
    with _write_lock:
        conn = connect(write=True)
        try:
            cur = conn.execute("INSERT INTO datasets(name, kind, created, actor, note) VALUES (?,?,?,?,?)",
                               (str(name)[:160], kind, config_store.now_iso(), actor, str(note)[:500]))
            conn.commit()
            return cur.lastrowid
        finally:
            conn.close()


def import_files(paths, dataset_name="import", actor="system", tz_hours=0, cfg=None, progress=None, kind="import",
                 display_names=None, cancel=None):
    """Import files into the store. Already-imported files (same SHA-256) are skipped; .zip archives are
    expanded (safely) and each member is imported. Returns a summary; progress(dict) is called while importing."""
    import archives
    names = dict(display_names or {})
    listed = [(f, names.get(str(f)) or f.name) for f in expand(paths)]
    if not any(archives.is_zip(f) for f, _ in listed):
        return _import_files(paths, dataset_name, actor, tz_hours, cfg, progress, kind, display_names, cancel)
    work = db_path().parent / f"unzip-{uuid.uuid4().hex[:12]}"
    try:
        members, errors, _ = archives.expand_all(listed, work)
        names.update({str(f): n for f, n in members})
        summary = _import_files([f for f, _ in members], dataset_name, actor, tz_hours, cfg, progress, kind, names,
                                cancel)
    finally:
        archives.cleanup(work)
    for name, errs in errors.items():
        summary["files"].append({"name": name, "bytes": 0, "events": 0, "failures": len(errs), "status": "error",
                                 "error": "; ".join(errs)[:300]})
        summary["failed"] += 1
    return summary


def _import_files(paths, dataset_name="import", actor="system", tz_hours=0, cfg=None, progress=None, kind="import",
                  display_names=None, cancel=None):
    cfg = cfg or {}
    files = expand(paths)
    names = display_names or {}
    summary = {"dataset": None, "files": [], "events": 0, "skipped": 0, "failed": 0, "first": None, "last": None,
               "first_id": None, "last_id": None, "duplicates": 0}
    if not files:
        return summary
    ds = create_dataset(dataset_name, kind, actor)
    summary["dataset"] = ds
    aliases = parsers.load_aliases()
    norm = parsers.Normaliser(aliases, parsers.TimeParser(tz_hours))
    conn = connect(write=True, cfg=cfg)
    dedupe = Deduper()
    try:
        backfill_keys(conn, progress)
        start_id = conn.execute("SELECT COALESCE(MAX(id), 0) FROM events").fetchone()[0]
        for i, f in enumerate(files):
            if cancel and cancel():
                break
            display = names.get(str(f)) or f.name
            info = {"name": display, "bytes": f.stat().st_size, "events": 0, "failures": 0, "status": "imported",
                    "duplicates": 0}
            try:
                digest = _sha256(f)
            except OSError as e:
                info.update(status="error", error=str(e)[:200])
                summary["files"].append(info)
                summary["failed"] += 1
                continue
            info["sha256"] = digest
            if conn.execute("SELECT 1 FROM files WHERE sha256=?", (digest,)).fetchone():
                info["status"] = "already imported"
                summary["skipped"] += 1
                summary["files"].append(info)
                continue
            first = last = None
            rows = []
            stats = {}
            try:
                if evtx.is_evtx(f):
                    reader = evtx.Reader(f)
                    fmt = "evtx"
                    source = (row_from_evtx(rec, display) for rec in reader)
                else:
                    reader = None
                    source = (_enrich(row_from_event(ev), norm)
                              for ev in parsers.iter_events(f, display, tz_hours, aliases, stats))
                    fmt = None
                for row in source:
                    rows.append(row)
                    t = row.get("ts")
                    if t:
                        first = min(first or t, t)
                        last = max(last or t, t)
                    if len(rows) >= BATCH:
                        with _write_lock:
                            added = _insert(conn, ds, rows, dedupe)
                            conn.commit()
                        info["events"] += added
                        info["duplicates"] += len(rows) - added
                        rows = []
                        if progress:
                            progress({"file": display, "file_index": i + 1, "files": len(files),
                                      "events": summary["events"] + info["events"]})
                        if cancel and cancel():
                            break
                with _write_lock:
                    added = _insert(conn, ds, rows, dedupe)
                    info["events"] += added
                    info["duplicates"] += len(rows) - added
                    if info["events"] == 0 and info["duplicates"]:
                        info["status"] = "only duplicates"
                    if reader is not None:
                        info["failures"] = reader.stats["record_errors"]
                        info["format"] = fmt
                    else:
                        info["failures"] = len(stats.get("failures") or [])
                        info["format"] = stats.get("format", "")
                    conn.execute("INSERT INTO files(dataset, name, sha256, bytes, events, failures, format, imported, "
                                 "first, last) VALUES (?,?,?,?,?,?,?,?,?,?)",
                                 (ds, display, digest, info["bytes"], info["events"], info["failures"], info["format"],
                                  config_store.now_iso(), first, last))
                    conn.commit()
            except (OSError, evtx.EvtxError, ValueError) as e:
                info.update(status="error", error=str(e)[:200])
                summary["failed"] += 1
                conn.commit()
            info["first"], info["last"] = first, last
            summary["events"] += info["events"]
            summary["duplicates"] += info["duplicates"]
            if first:
                summary["first"] = min(summary["first"] or first, first)
                summary["last"] = max(summary["last"] or last, last)
            summary["files"].append(info)
            if progress:
                progress({"file": display, "file_index": i + 1, "files": len(files), "events": summary["events"]})
        with _write_lock:
            conn.execute("UPDATE datasets SET files=?, events=?, first=?, last=? WHERE id=?",
                         (sum(1 for x in summary["files"] if x["status"] == "imported"), summary["events"],
                          summary["first"], summary["last"], ds))
            if not summary["events"] and not any(x["status"] == "imported" for x in summary["files"]):
                conn.execute("DELETE FROM datasets WHERE id=?", (ds,))
                summary["dataset"] = None
            conn.commit()
        end_id = conn.execute("SELECT COALESCE(MAX(id), 0) FROM events").fetchone()[0]
        summary["first_id"], summary["last_id"] = start_id + 1, end_id
    finally:
        conn.close()
    config_store.audit(actor, "hunt", "import", dataset_name,
                       detail=f"{len(summary['files'])} files, {summary['events']} new events, "
                              f"{summary['duplicates']} duplicate events skipped, {summary['skipped']} files skipped")
    if summary["events"] and cfg.get("hunt_retro_on_import", True):
        try:
            summary["retro_hits"] = retro_hunt(since_id=summary["first_id"] - 1, cfg=cfg)["new"]
        except Exception as e:  # noqa: BLE001 - retro-hunt problems never fail an import
            summary["retro_error"] = str(e)[:200]
    if summary["events"] and cfg.get("auto_hunt_on_import", True):
        try:                             # every import is hunted at once: packs, Sigma, saved hunts, IoC hits
            import soc
            summary["auto_hunt"] = soc.auto_hunt(summary["first_id"], summary["last_id"], cfg=cfg,
                                                 dataset=dataset_name, actor=actor)
        except Exception as e:  # noqa: BLE001 - auto-hunt problems never fail an import
            summary["auto_hunt_error"] = str(e)[:200]
    return summary


def index_events(events, dataset_name, kind, actor="system", cfg=None):
    """Index already-normalised events (e.g. from live analysis). Returns the number stored."""
    rows = [row_from_event(ev) for ev in events]
    if not rows:
        return 0
    ds = create_dataset(dataset_name, kind, actor)
    with _write_lock:
        conn = connect(write=True, cfg=cfg)
        try:
            added = _insert(conn, ds, rows)
            ts = [r["ts"] for r in rows if r.get("ts")]
            conn.execute("UPDATE datasets SET files=0, events=?, first=?, last=? WHERE id=?",
                         (added, min(ts) if ts else None, max(ts) if ts else None, ds))
            conn.commit()
        finally:
            conn.close()
    return added


# background jobs ----------------------------------------------------------------------------------

def start_job(paths, dataset_name, actor, cfg=None, tz_hours=0, cleanup=None, display_names=None, kind="import"):
    jid = uuid.uuid4().hex[:16]
    job = {"id": jid, "status": "running", "dataset_name": dataset_name, "started": config_store.now_iso(),
           "progress": {}, "result": None, "error": None, "actor": actor, "cancel": False}
    with _jobs_lock:
        for k in [k for k, j in _jobs.items() if j["status"] != "running"][:-20]:
            _jobs.pop(k, None)
        _jobs[jid] = job

    def run():
        try:
            job["result"] = import_files(paths, dataset_name, actor, tz_hours, cfg,
                                         progress=lambda p: job.__setitem__("progress", p), kind=kind,
                                         display_names=display_names, cancel=lambda: job["cancel"])
            job["status"] = "cancelled" if job["cancel"] else "done"
        except Exception as e:  # noqa: BLE001 - report, never kill the server
            job["status"], job["error"] = "error", str(e)[:300]
        finally:
            job["finished"] = config_store.now_iso()
            if cleanup:
                try:
                    cleanup()
                except OSError:
                    pass

    threading.Thread(target=run, daemon=True, name=f"hunt-import-{jid}").start()
    return public_job(job)


def public_job(job):
    return {k: v for k, v in job.items() if k != "cancel"}


def jobs():
    with _jobs_lock:
        return [public_job(j) for j in sorted(_jobs.values(), key=lambda j: j["started"], reverse=True)]


def job(jid):
    j = _jobs.get(jid)
    return public_job(j) if j else None


def cancel_job(jid):
    j = _jobs.get(jid)
    if j and j["status"] == "running":
        j["cancel"] = True
        return True
    return False


# ------------------------------------------------------------------ query language

QUERY_HELP = """field=value  field!=value  field>N  field>=N  field<N  field<=N  field~"regex"
  wildcards: user=adm*  process=*\\powershell.exe   any value: field=*   empty: field!=*
  IP fields (src_ip dst_ip assigned_ip ip): src_ip=10.0.0.0/8  src_ip=@external @internal @trusted @suspicious
  lists: event_id in (4624, 4625)   words anywhere in the record: mimikatz  "net group"  185.220.101.4
  (whole words / phrases; for part of a word use a field wildcard: command=*mimi*)   combine: AND OR NOT ( )
  time: last=24h  last=30d  after=2026-10-01  before="2026-10-02 12:00"
  pseudo fields: ip (any IP field)  any_user (user/target_user/subject_user)  any_host (host/src_host)  dataset=name
pipes:
  | count [by f1,f2]     | dcount f by g     | sum f by g   | stats count, dcount user, max ts by src_ip
  | where count>=10      | sort -count       | head 50      | table ts,user,src_ip
  | top f   | rare f    | distinct f   | timechart span=1h [by f]"""

TOKEN_RE = re.compile(r'\s*(?:(?P<str>"(?:[^"\\]|\\.)*")|(?P<op>>=|<=|!=|=|>|<|~)|(?P<lp>\()|(?P<rp>\))|'
                      r'(?P<pipe>\|)|(?P<comma>,)|(?P<word>(?:[^\s"()|,=<>!~]|!(?!=))+))')
REL_RE = re.compile(r"^-?(\d+)\s*([smhdw])$", re.I)


def tokenize(q):
    if len(q) > MAX_QUERY:
        raise HuntError(f"query is too long (max {MAX_QUERY} characters)")
    toks, pos = [], 0
    q = q.rstrip()
    while pos < len(q):
        m = TOKEN_RE.match(q, pos)
        if not m or m.end() == pos:
            raise HuntError(f"cannot read the query near: {q[pos:pos + 20]!r}")
        pos = m.end()
        kind = m.lastgroup
        val = m.group(kind)
        if kind == "str":
            # \" and \\ are escapes; any other backslash is kept, so "-enc\s" and C:\Windows work as typed
            val = re.sub(r'\\(["\\])', r"\1", val[1:-1])
        toks.append((kind, val))
        if len(toks) > 600:
            raise HuntError("query has too many parts")
    return toks


def _field(name):
    n = name.lower()
    n = ALIASES.get(n, n)
    if n in PSEUDO or n in COLS or n in ("dataset", "id"):
        return n
    raise HuntError(f"unknown field '{name}'. Fields: {', '.join(c for c in COLS if c != 'raw')}, ip, any_user, any_host")


TIME_FORMATS = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d",
                "%d-%m-%Y %H:%M:%S", "%d-%m-%Y %H:%M", "%d-%m-%Y", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y",
                "%Y/%m/%d %H:%M:%S", "%Y/%m/%d %H:%M", "%Y/%m/%d")


def parse_time(v, now=None, end=False):
    """'24h', '7d', '2026-10-18', '2026-10-18 13:05', '18-10-2026 13:05:09', '18/10/2026' -> 'YYYY-MM-DD HH:MM:SS' (UTC).
    With end=True a date alone means the end of that day and a minute means its last second, so 'to' includes it."""
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    v = str(v).strip()
    m = REL_RE.match(v)
    if m:
        n, u = int(m.group(1)), m.group(2).lower()
        return (now - timedelta(seconds=n * {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}[u])).strftime(
            "%Y-%m-%d %H:%M:%S")
    v = v.rstrip("Z").replace("T", " ") if re.match(r"^\d{4}-\d\d-\d\dT", v) else v.rstrip("Z")
    v = re.sub(r"\.\d+$", "", v)
    for fmt in TIME_FORMATS:
        try:
            t = datetime.strptime(v, fmt)
        except ValueError:
            continue
        if end and "%H" not in fmt:
            t = t.replace(hour=23, minute=59, second=59)
        elif end and "%S" not in fmt:
            t = t.replace(second=59)
        return t.strftime("%Y-%m-%d %H:%M:%S")
    raise HuntError(f"cannot read the time '{v}' (use 2026-10-18, '2026-10-18 13:00:05', 18-10-2026 13:00 or 24h / 7d)")


def _like(v):
    return v.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_").replace("*", "%").replace("?", "_")


IP_CLASSES = {"external": ("public_unknown", "suspicious_indicator"),
              "public": ("public_unknown", "suspicious_indicator", "configured_isp", "known_external_service"),
              "internal": tuple(_INTERNAL), "trusted": tuple(_TRUSTED), "suspicious": ("suspicious_indicator",),
              "private": ("other_private", "configured_internal", "approved_asset", "loopback_linklocal")}


class _Parser:
    def __init__(self, toks, fts):
        self.t, self.i, self.fts = toks, 0, fts
        self.params, self.depth, self.time = [], 0, {}

    def peek(self, k=0):
        return self.t[self.i + k] if self.i + k < len(self.t) else (None, None)

    def take(self):
        tok = self.peek()
        self.i += 1
        return tok

    def _kw(self, tok, word):
        return tok[0] == "word" and tok[1].lower() == word

    def expr(self):
        self.depth += 1
        if self.depth > 40:
            raise HuntError("too many nested parentheses")
        parts = [self.and_expr()]
        while self._kw(self.peek(), "or"):
            self.take()
            parts.append(self.and_expr())
        self.depth -= 1
        parts = [p for p in parts if p]
        return "(" + " OR ".join(parts) + ")" if len(parts) > 1 else (parts[0] if parts else "")

    def and_expr(self):
        parts = []
        while True:
            tok = self.peek()
            if tok[0] in (None, "pipe", "rp") or self._kw(tok, "or"):
                break
            if self._kw(tok, "and"):
                self.take()
                continue
            p = self.not_expr()
            if p:
                parts.append(p)
        return " AND ".join(parts) if len(parts) > 1 else (parts[0] if parts else "")

    def not_expr(self):
        tok = self.peek()
        if self._kw(tok, "not"):
            self.take()
            inner = self.not_expr()
            return f"NOT IFNULL(({inner}), 0)" if inner else ""   # NULL (missing field) counts as no match
        if tok[0] == "lp":
            self.take()
            inner = self.expr()
            if self.take()[0] != "rp":
                raise HuntError("missing )")
            return f"({inner})" if inner else ""
        return self.term()

    def term(self):
        kind, val = self.take()
        nxt = self.peek()
        if kind == "word" and nxt[0] == "op":
            op = self.take()[1]
            vk, value = self.take()
            if vk not in ("word", "str"):
                raise HuntError(f"missing value after {val}{op}")
            return self.compare(val, op, value)
        if kind == "word" and self._kw(nxt, "in") and self.peek(1)[0] == "lp":
            self.take()
            self.take()
            values = []
            while True:
                k, v = self.take()
                if k == "rp":
                    break
                if k in ("word", "str"):
                    values.append(v)
                elif k != "comma":
                    raise HuntError("bad list: use field in (a, b, c)")
                if len(values) > 500:
                    raise HuntError("list too long (max 500)")
            if not values:
                raise HuntError("empty list")
            return "(" + " OR ".join(self.compare(val, "=", v) for v in values) + ")"
        if kind in ("word", "str"):
            return self.text(val)
        raise HuntError(f"unexpected '{val}'")

    def text(self, val):
        if not val:
            return ""
        if val == "*":
            return "1=1"            # a lone * means every event
        if self.fts and re.search(r"\w", val):
            # word / phrase search: "185.220.101.4" and "net group" match whole words in that order
            self.params.append('"' + val.replace('"', '""') + '"')
            return "id IN (SELECT rowid FROM events_fts WHERE events_fts MATCH ?)"
        self.params.append("%" + val.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%")
        return "raw LIKE ? ESCAPE '\\'"

    def compare(self, name, op, value):
        lname = name.lower()
        if lname in ("last", "after", "before", "earliest", "latest") and op == "=":
            key = "from" if lname in ("last", "after", "earliest") else "to"
            self.time[key] = parse_time(value, end=key == "to")
            return ""
        f = _field(name)
        if f == "dataset":
            self.params.append(_like(value))
            sub = "dataset IN (SELECT id FROM datasets WHERE name LIKE ? ESCAPE '\\' OR CAST(id AS TEXT) = ?)"
            self.params.append(value)
            return sub if op == "=" else f"NOT ({sub})" if op == "!=" else self._bad(op, f)
        cols = PSEUDO.get(f, [f])
        parts = [self._one(c, op, value) for c in cols]
        joiner = " AND " if op == "!=" else " OR "
        return parts[0] if len(parts) == 1 else "(" + joiner.join(parts) + ")"

    def _bad(self, op, f):
        raise HuntError(f"operator {op} is not supported for {f}")

    def _one(self, c, op, value):
        if value == "*" and op in ("=", "!="):
            return f"({c} IS NOT NULL AND {c} != '')" if op == "=" else f"({c} IS NULL OR {c} = '')"
        if op == "~":
            _rx(value)
            self.params.append(value)
            return f"regexp(?, {c})"
        if c in IP_COLS and value.startswith("@"):
            cls = IP_CLASSES.get(value[1:].lower())
            if not cls:
                raise HuntError(f"unknown address class {value}: use {', '.join('@' + k for k in IP_CLASSES)}")
            self.params.extend(cls)
            cond = f"({c} IS NOT NULL AND ip_class({c}) IN ({','.join('?' * len(cls))}))"
            return cond if op == "=" else f"NOT {cond}" if op == "!=" else self._bad(op, c)
        if c in IP_COLS and "/" in value and op in ("=", "!="):
            try:
                _net(value)
            except ValueError:
                raise HuntError(f"bad network {value}") from None
            self.params.append(value)
            return f"ip_in({c}, ?) = {1 if op == '=' else 0}"
        if c == "ts":
            self.params.append(parse_time(value))
            return f"ts {op if op != '=' else '>='} ?" if op != "!=" else self._bad(op, c)
        if ("*" in value or "?" in value) and op in ("=", "!="):
            self.params.append(_like(value))
            cond = f"{c} LIKE ? ESCAPE '\\'"
            return cond if op == "=" else f"({c} IS NULL OR NOT {cond})"
        if c in INT_COLS or c == "id":
            try:
                num = int(float(value))
            except ValueError:
                raise HuntError(f"{c} needs a number, got {value!r}") from None
            self.params.append(num)
            return f"{c} {'=' if op == '=' else op} ?" if op != "!=" else f"({c} IS NULL OR {c} != ?)"
        self.params.append(value)
        if op == "=":
            return f"{c} = ?"
        if op == "!=":
            return f"({c} IS NULL OR {c} != ?)"
        return f"{c} {op} ?"


AGG_FUNCS = {"count", "dcount", "sum", "min", "max", "avg", "values"}


def _cols_list(toks):
    out = []
    for k, v in toks:
        if k == "comma":
            continue
        if k != "word":
            raise HuntError(f"expected a field name, got {v!r}")
        for part in v.split(","):
            if part:
                out.append(_field(part))
    return out


def compile_query(q, time_from=None, time_to=None, limit=None, fts=True, id_range=None):
    """Hunt query -> (sql, params, meta). meta: mode ('events' | 'aggregate'), columns."""
    toks = tokenize(q or "")
    pipes, cur = [[]], None
    for tok in toks:
        if tok[0] == "pipe":
            pipes.append([])
        else:
            pipes[-1].append(tok)
    p = _Parser(pipes[0], fts)
    where = p.expr()
    if p.i < len(pipes[0]):
        raise HuntError(f"unexpected '{pipes[0][p.i][1]}'")
    conds = [where] if where else []
    params = list(p.params)
    tf = p.time.get("from") or (parse_time(time_from) if time_from else None)
    tt = p.time.get("to") or (parse_time(time_to, end=True) if time_to else None)
    if tf:
        conds.append("ts >= ?")
        params.append(tf)
    if tt:
        conds.append("ts <= ?")
        params.append(tt)
    if id_range:                         # auto-hunt: only the events of one import
        conds.append("id BETWEEN ? AND ?")
        params.extend([int(id_range[0]), int(id_range[1])])
    aggs, group, having, having_params, order, head, table, mode, bucket = [], [], [], [], None, None, None, "events", None
    for stage in pipes[1:]:
        if not stage:
            raise HuntError("empty pipe stage")
        cmd = stage[0][1].lower() if stage[0][0] == "word" else ""
        rest = stage[1:]
        words = [v.lower() if k == "word" else v for k, v in rest]
        if cmd in ("count", "stats", "dcount", "sum", "min", "max", "avg", "values"):
            if mode == "aggregate":
                raise HuntError("only one aggregation stage is supported")
            mode = "aggregate"
            body = rest if cmd == "stats" else stage
            if "by" in [v.lower() for k, v in body if k == "word"]:
                bi = [i for i, (k, v) in enumerate(body) if k == "word" and v.lower() == "by"][0]
                group = _cols_list(body[bi + 1:])
                body = body[:bi]
            # aggregations: "count", "dcount user", "dcount(user)", separated by commas
            spec, items = [], []
            for k, v in body:
                if k == "comma":
                    if spec:
                        items.append(spec)
                    spec = []
                elif k in ("lp", "rp"):
                    continue
                else:
                    spec.append(v)
            if spec:
                items.append(spec)
            for it in items:
                fn = it[0].lower()
                m = re.fullmatch(r"(\w+)\((\w+)\)", fn)
                if m:
                    fn, it = m.group(1), [m.group(1), m.group(2)]
                if fn not in AGG_FUNCS:
                    raise HuntError(f"unknown aggregation '{fn}'")
                if fn == "count":
                    aggs.append(("COUNT(*)", "count"))
                else:
                    if len(it) < 2:
                        raise HuntError(f"{fn} needs a field, e.g. {fn} user")
                    f = _field(it[1])
                    if f in PSEUDO:
                        raise HuntError(f"{fn} needs a real field, not {f}")
                    sqlf = {"dcount": f"COUNT(DISTINCT {f})", "sum": f"SUM({f})", "min": f"MIN({f})",
                            "max": f"MAX({f})", "avg": f"ROUND(AVG({f}), 2)",
                            "values": f"SUBSTR(GROUP_CONCAT(DISTINCT {f}), 1, 500)"}[fn]
                    aggs.append((sqlf, f"{fn}_{f}"))
            if not aggs:
                aggs.append(("COUNT(*)", "count"))
        elif cmd in ("top", "rare", "distinct"):
            if mode == "aggregate":
                raise HuntError("only one aggregation stage is supported")
            mode = "aggregate"
            cols = [w for w in rest if w[0] == "word" and not w[1].isdigit()]
            group = _cols_list(cols)
            aggs = [("COUNT(*)", "count")]
            order = [("count", cmd != "rare")]
            nums = [int(v) for k, v in rest if k == "word" and v.isdigit()]
            head = nums[0] if nums else (10 if cmd == "top" else None)
        elif cmd == "timechart":
            mode = "aggregate"
            span = "1h"
            by = []
            for i, (k, v) in enumerate(rest):
                if k == "word" and v.lower() == "span" and i + 2 < len(rest) and rest[i + 1][1] == "=":
                    span = rest[i + 2][1]
                if k == "word" and v.lower() == "by":
                    by = _cols_list(rest[i + 1:])
            n = {"1m": 16, "1h": 13, "1d": 10, "1mon": 7, "10m": 15}.get(span.lower())
            if not n:
                raise HuntError("timechart span must be 1m, 10m, 1h, 1d or 1mon")
            bucket = f"SUBSTR(ts, 1, {n})"
            group = ["__bucket"] + by
            aggs = [("COUNT(*)", "count")]
            order = [("__bucket", False)]
            conds.append("ts IS NOT NULL")
        elif cmd == "where":
            if mode != "aggregate":
                p2 = _Parser(rest, fts)
                w = p2.expr()
                if w:
                    conds.append(w)
                    params.extend(p2.params)
                continue
            names = {a for _, a in aggs}
            i = 0
            while i < len(rest):
                k, v = rest[i]
                if k == "word" and v.lower() in ("and",):
                    i += 1
                    continue
                if i + 2 >= len(rest):
                    raise HuntError("where after an aggregation: where count >= 10")
                name, op, val = v.lower(), rest[i + 1][1], rest[i + 2][1]
                if name not in names:
                    pref = [a for a in names if a.startswith(name + "_")]
                    if len(pref) == 1:
                        name = pref[0]
                    else:
                        raise HuntError(f"'{name}' is not a result column ({', '.join(sorted(names))})")
                if op not in ("=", "!=", ">", ">=", "<", "<="):
                    raise HuntError(f"bad operator {op}")
                try:
                    num = float(val)
                except ValueError:
                    raise HuntError(f"where {name} needs a number") from None
                having.append(f'"{name}" {op} ?')
                having_params.append(num)
                i += 3
        elif cmd == "sort":
            order = []
            for k, v in rest:
                if k == "comma":
                    continue
                desc = v.startswith("-")
                name = v.lstrip("+-").lower()
                order.append((name, desc))
        elif cmd in ("head", "limit"):
            try:
                head = int(words[0])
            except (IndexError, ValueError):
                raise HuntError("head needs a number") from None
        elif cmd in ("table", "fields"):
            table = _cols_list(rest)
        else:
            raise HuntError(f"unknown command '{cmd}'. Pipes: count, stats, dcount, sum, top, rare, distinct, "
                            f"timechart, where, sort, head, table")
    where_sql = (" WHERE " + " AND ".join(f"({c})" for c in conds)) if conds else ""
    if mode == "aggregate":
        for g in group:
            if g in PSEUDO:
                raise HuntError(f"cannot group by {g}; use one field, e.g. src_ip")
        gsql = [bucket if g == "__bucket" else g for g in group]
        sel = [f"{s} AS \"{'time' if g == '__bucket' else g}\"" for s, g in zip(gsql, group)] + \
              [f"{s} AS \"{a}\"" for s, a in aggs]
        cols = ["time" if g == "__bucket" else g for g in group] + [a for _, a in aggs]
        sql = f"SELECT {', '.join(sel)} FROM events{where_sql}"
        if gsql:
            sql += " GROUP BY " + ", ".join(gsql)
        if having:
            sql += " HAVING " + " AND ".join(having)
        valid = set(cols) | {"__bucket"}
        ob = []
        for name, desc in (order or [(aggs[0][1], True)]):
            name = "time" if name == "__bucket" else name
            if name not in valid:
                pref = [c for c in cols if c.startswith(name + "_")]
                if len(pref) != 1:
                    raise HuntError(f"cannot sort by '{name}' ({', '.join(cols)})")
                name = pref[0]
            ob.append(f'"{name}" {"DESC" if desc else "ASC"}')
        sql += " ORDER BY " + ", ".join(ob)
        n = min(int(head or limit or MAX_GROUPS), MAX_GROUPS)
        sql += f" LIMIT {max(n, 1)}"
        return sql, params + having_params, {"mode": "aggregate", "columns": cols}
    cols = table or ["ts", "event_id", "host", "user", "src_ip", "dst_ip", "dst_port", "process", "command", "domain",
                     "url", "auth", "action", "source_type", "message"]
    cols = [c for c in cols if c not in PSEUDO]
    sel = ["id", "dataset", "file", "line", "ref"] + [c for c in cols if c not in ("id", "dataset", "file", "line", "ref")]
    sql = f"SELECT {', '.join(sel)} FROM events{where_sql}"
    ob = []
    for name, desc in (order or [("ts", True), ("id", True)]):
        name = _field(name) if name not in ("id",) else name
        if name in PSEUDO:
            raise HuntError(f"cannot sort by {name}")
        ob.append(f"{name} {'DESC' if desc else 'ASC'}")
    sql += " ORDER BY " + ", ".join(ob)
    n = min(int(head or limit or DEFAULT_ROWS), MAX_ROWS)
    sql += f" LIMIT {max(n, 1)}"
    return sql, params, {"mode": "events", "columns": sel, "where": where_sql, "where_params": params}


def _deadline(conn, seconds):
    end = time.monotonic() + seconds
    conn.set_progress_handler(lambda: 1 if time.monotonic() > end else 0, 20000)


def query(q, time_from=None, time_to=None, limit=None, seconds=QUERY_SECONDS, count_total=True, id_range=None):
    """Run a hunt query. Returns {mode, columns, rows, total, ms, truncated}."""
    if not db_path().exists():
        return {"mode": "events", "columns": [], "rows": [], "total": 0, "ms": 0, "empty_store": True}
    conn = connect()
    try:
        sql, params, meta = compile_query(q, time_from, time_to, limit, fts=has_fts(conn), id_range=id_range)
        _deadline(conn, seconds)
        t0 = time.monotonic()
        try:
            rows = [dict(r) for r in conn.execute(sql, params)]
            total = None
            if meta["mode"] == "events" and count_total:
                total = conn.execute(f"SELECT COUNT(*) FROM (SELECT 1 FROM events{meta['where']} LIMIT 1000001)",
                                     meta["where_params"]).fetchone()[0]
        except sqlite3.OperationalError as e:
            if "interrupted" in str(e):
                raise HuntError(f"the query took longer than {seconds} s - add a time range (last=7d) or a more "
                                f"specific field filter") from None
            raise HuntError(f"query failed: {e}") from None
        ms = int((time.monotonic() - t0) * 1000)
    finally:
        conn.close()
    for r in rows:
        for k in ("message", "command", "url"):
            if isinstance(r.get(k), str) and len(r[k]) > 600:
                r[k] = r[k][:600] + "..."
    return {"mode": meta["mode"], "columns": [c for c in meta["columns"]], "rows": rows,
            "total": total if total is not None else len(rows), "ms": ms,
            "truncated": total is not None and total > len(rows)}


def event(eid):
    conn = connect()
    try:
        r = conn.execute("SELECT e.*, d.name AS dataset_name FROM events e LEFT JOIN datasets d ON d.id=e.dataset "
                         "WHERE e.id=?", (int(eid),)).fetchone()
        if not r:
            return None
        out = {k: r[k] for k in r.keys() if r[k] not in (None, "") and k != "ekey"}
        out["ioc_hits"] = [dict(h) for h in conn.execute(
            "SELECT ioc_type, ioc_value, source, description, field FROM ioc_hits WHERE event=?", (int(eid),))]
        return out
    finally:
        conn.close()


def _entity_cond(kind, value):
    cols = {"ip": ["src_ip", "dst_ip", "assigned_ip"], "user": ["user", "target_user", "subject_user"],
            "host": ["host", "src_host"], "domain": ["domain"], "hash": ["hash"], "process": ["process"]}.get(kind)
    if not cols:
        raise HuntError("entity type must be ip, user, host, domain, hash or process")
    if kind == "hash":
        return "instr(lower(hash), lower(?)) > 0", [value]
    return "(" + " OR ".join(f"{c} = ?" for c in cols) + ")", [value] * len(cols)


def timeline(kind, value, time_from=None, time_to=None, limit=2000):
    """Everything known about one entity, oldest first, with a summary of peers and activity."""
    value = str(value or "").strip()[:300]
    if not value:
        raise HuntError("missing value")
    cond, params = _entity_cond(kind, value)
    if time_from:
        cond += " AND ts >= ?"
        params.append(parse_time(time_from))
    if time_to:
        cond += " AND ts <= ?"
        params.append(parse_time(time_to, end=True))
    conn = connect()
    try:
        _deadline(conn, QUERY_SECONDS)
        try:
            rows = [dict(r) for r in conn.execute(
                f"SELECT id, ts, event_id, host, user, src_ip, dst_ip, dst_port, process, command, domain, url, auth, "
                f"action, source_type, message, file, line FROM events WHERE {cond} ORDER BY ts ASC, id ASC LIMIT ?",
                params + [min(int(limit), MAX_ROWS)])]
            agg = conn.execute(f"SELECT COUNT(*), MIN(ts), MAX(ts) FROM events WHERE {cond}", params).fetchone()
            peers = {}
            for col in ("src_ip", "dst_ip", "user", "host", "process", "domain", "event_id", "source_type"):
                peers[col] = [{"value": r[0], "count": r[1]} for r in conn.execute(
                    f"SELECT {col}, COUNT(*) c FROM events WHERE {cond} AND {col} IS NOT NULL AND {col} != '' "
                    f"GROUP BY {col} ORDER BY c DESC LIMIT 15", params)]
            auth = dict(conn.execute(f"SELECT auth, COUNT(*) FROM events WHERE {cond} AND auth IS NOT NULL "
                                     f"GROUP BY auth", params).fetchall())
            hits = [dict(r) for r in conn.execute(
                "SELECT DISTINCT ioc_type, ioc_value, source, description FROM ioc_hits WHERE ioc_value = ? LIMIT 20",
                (value,))]
        except sqlite3.OperationalError as e:
            raise HuntError("timeline query took too long - narrow the time range" if "interrupted" in str(e)
                            else f"query failed: {e}") from None
    finally:
        conn.close()
    out = {"kind": kind, "value": value, "events": rows, "total": agg[0], "first": agg[1], "last": agg[2],
           "peers": peers, "auth": auth, "ioc_hits": hits}
    if kind == "ip":
        out["trust"] = _inventory().classify(value)
    return out


# ------------------------------------------------------------------ store overview & maintenance

def stats():
    p = db_path()
    if not p.exists():
        return {"events": 0, "datasets": [], "files": 0, "bytes": 0, "fulltext": False, "fts_supported": fts_available()}
    conn = connect()
    try:
        ev = conn.execute("SELECT COUNT(*), MIN(ts), MAX(ts) FROM events").fetchone()
        ds = [dict(r) for r in conn.execute("SELECT * FROM datasets ORDER BY id DESC LIMIT 500")]
        nfiles = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
        src = dict(conn.execute("SELECT source_type, COUNT(*) FROM events GROUP BY source_type").fetchall())
        hits = conn.execute("SELECT COUNT(*), COUNT(DISTINCT ioc_value) FROM ioc_hits").fetchone()
        size = sum(f.stat().st_size for f in p.parent.glob(DB_NAME + "*") if f.is_file())
        return {"events": ev[0], "first": ev[1], "last": ev[2], "datasets": ds, "files": nfiles, "bytes": size,
                "sources": {k or "unknown": v for k, v in src.items()}, "ioc_hits": hits[0], "ioc_values": hits[1],
                "fulltext": has_fts(conn), "fts_supported": fts_available()}
    finally:
        conn.close()


def files(dataset=None):
    conn = connect()
    try:
        if dataset:
            return [dict(r) for r in conn.execute("SELECT * FROM files WHERE dataset=? ORDER BY id", (int(dataset),))]
        return [dict(r) for r in conn.execute("SELECT * FROM files ORDER BY id DESC LIMIT 2000")]
    finally:
        conn.close()


def delete_dataset(ds, actor):
    with _write_lock:
        conn = connect(write=True)
        try:
            row = conn.execute("SELECT name FROM datasets WHERE id=?", (int(ds),)).fetchone()
            if not row:
                return False
            conn.execute("DELETE FROM ioc_hits WHERE event IN (SELECT id FROM events WHERE dataset=?)", (int(ds),))
            conn.execute("DELETE FROM events WHERE dataset=?", (int(ds),))
            conn.execute("DELETE FROM files WHERE dataset=?", (int(ds),))
            conn.execute("DELETE FROM datasets WHERE id=?", (int(ds),))
            conn.commit()
            conn.execute("PRAGMA incremental_vacuum")
        finally:
            conn.close()
    config_store.audit(actor, "hunt", "delete_dataset", row[0])
    return True


def apply_retention(cfg, actor="system"):
    """Delete events older than hunt_retention_days (0 = keep forever) and, if hunt_max_gb is set, the oldest
    events until the store fits. Returns the number of events removed."""
    days = float(cfg.get("hunt_retention_days") or 0)
    max_gb = float(cfg.get("hunt_max_gb") or 0)
    if not db_path().exists() or (days <= 0 and max_gb <= 0):
        return 0
    removed = 0
    with _write_lock:
        conn = connect(write=True)
        try:
            if days > 0:
                cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
                conn.execute("DELETE FROM ioc_hits WHERE event IN (SELECT id FROM events WHERE ts < ?)", (cutoff,))
                removed += conn.execute("DELETE FROM events WHERE ts < ?", (cutoff,)).rowcount
                conn.commit()
            if max_gb > 0:
                for _ in range(50):
                    pages = conn.execute("PRAGMA page_count").fetchone()[0] - conn.execute("PRAGMA freelist_count").fetchone()[0]
                    if pages * conn.execute("PRAGMA page_size").fetchone()[0] <= max_gb * 1024 ** 3:
                        break
                    ids = conn.execute("SELECT id FROM events ORDER BY ts ASC, id ASC LIMIT 50000").fetchall()
                    if not ids:
                        break
                    last = ids[-1][0]
                    conn.execute("DELETE FROM ioc_hits WHERE event IN (SELECT id FROM events ORDER BY ts, id LIMIT 50000)")
                    removed += conn.execute("DELETE FROM events WHERE id IN (SELECT id FROM events ORDER BY ts, id "
                                            "LIMIT 50000)").rowcount
                    conn.commit()
                    del last
            conn.execute("PRAGMA incremental_vacuum")
            conn.commit()
        finally:
            conn.close()
    if removed:
        config_store.audit(actor, "hunt", "retention", "", detail=f"{removed} events removed")
    return removed


# ------------------------------------------------------------------ retro-hunting

def load_indicators(cfg=None):
    paths = sorted((config_store.CONFIG_DIR / "ioc").glob("*"))
    if (cfg or {}).get("learn_from_data", True):
        paths += memory.learned_feed_paths()
    iocs, errors = engine.load_iocs(paths)
    return iocs, errors


def _ioc_signature(iocs):
    h = hashlib.sha256()
    for t in sorted(iocs):
        for v in sorted(iocs[t]):
            h.update(f"{t}:{v}\n".encode())
    return h.hexdigest()


def retro_hunt(since_id=0, cfg=None, iocs=None):
    """Match indicators against stored events with id > since_id (0 = the whole history).
    Distinct values are read once and matched in memory, so thousands of indicators cost one pass per field.
    Trusted / internal addresses are never reported. Returns {new, by_type, indicators, trusted_skipped}."""
    if not db_path().exists():
        return {"new": 0, "by_type": {}, "indicators": 0, "trusted_skipped": 0}
    if iocs is None:
        iocs, _ = load_indicators(cfg)
    found = config_store.now_iso()
    new, by_type, skipped = 0, Counter(), 0
    ip_iocs = {}
    for v, m in iocs.get("ip", {}).items():
        cat = _ip_class(v)
        # trusted inventory never shows as an indicator hit; private addresses only from your own verdicts
        if cat in _TRUSTED or cat in ("loopback_linklocal", "invalid") or \
                (cat == "other_private" and not str(m.get("source", "")).startswith("LOCAL-")):
            skipped += 1
        else:
            ip_iocs[v] = m
    doms, urls, hashes = iocs.get("domain", {}), iocs.get("url", {}), iocs.get("hash", {})

    def dom_match(value):
        d = value.lower().rstrip(".")
        labels = d.split(".")
        for i in range(len(labels) - 1):
            m = doms.get(".".join(labels[i:]))
            if m:
                return m
        return None

    def url_match(value):
        u = value.lower()
        for cand in (u, u.split("?")[0], u.split("#")[0]):
            if cand in urls:
                return urls[cand]
        bare = re.sub(r"^[a-z]+://", "", u)
        for k in (bare, bare.split("?")[0]):
            for pref in ("http://", "https://", ""):
                if pref + k in urls:
                    return urls[pref + k]
        return None

    def hash_match(value):
        for h in re.findall(r"[a-f0-9]{32,64}", value.lower()):
            if h in hashes:
                return hashes[h]
        return None

    plan = [("ip", c, (lambda v: ip_iocs.get(v.lower())) if ip_iocs else None) for c in ("src_ip", "dst_ip", "assigned_ip")]
    plan += [("domain", "domain", dom_match if doms else None), ("url", "url", url_match if urls else None),
             ("hash", "hash", hash_match if hashes else None)]
    with _write_lock:
        conn = connect(write=True, cfg=cfg)
        try:
            for typ, col, matcher in plan:
                if matcher is None:
                    continue
                matched = {}
                for (val,) in conn.execute(f"SELECT DISTINCT {col} FROM events WHERE id > ? AND {col} IS NOT NULL "
                                           f"AND {col} != ''", (since_id,)):
                    m = matcher(str(val))
                    if m:
                        matched[val] = m
                vals = list(matched)
                for i in range(0, len(vals), 400):
                    chunk = vals[i:i + 400]
                    rows = conn.execute(f"SELECT id, ts, {col} FROM events WHERE {col} IN ({','.join('?' * len(chunk))}) "
                                        f"AND id > ?", chunk + [since_id]).fetchall()
                    for ev_id, ts, val in rows:
                        m = matched.get(val) or matcher(str(val))
                        if not m:
                            continue
                        cur = conn.execute("INSERT OR IGNORE INTO ioc_hits(ioc_type, ioc_value, source, description, "
                                           "event, field, ts, found) VALUES (?,?,?,?,?,?,?,?)",
                                           (typ, m["value"], m["source"], (m.get("description") or "")[:300], ev_id,
                                            col, ts, found))
                        if cur.rowcount:
                            new += 1
                            by_type[typ] += 1
            conn.execute("INSERT OR REPLACE INTO meta(k, v) VALUES ('ioc_signature', ?)", (_ioc_signature(iocs),))
            conn.execute("INSERT OR REPLACE INTO meta(k, v) VALUES ('retro_last', ?)", (found,))
            conn.commit()
        finally:
            conn.close()
    return {"new": new, "by_type": dict(by_type), "indicators": sum(len(v) for v in iocs.values()),
            "trusted_skipped": skipped}


def retro_if_feeds_changed(cfg):
    """Full retro-hunt when the indicator feeds changed since the last run."""
    if not db_path().exists():
        return None
    iocs, _ = load_indicators(cfg)
    sig = _ioc_signature(iocs)
    conn = connect()
    try:
        row = conn.execute("SELECT v FROM meta WHERE k='ioc_signature'").fetchone()
    finally:
        conn.close()
    if row and row[0] == sig:
        return None
    return retro_hunt(0, cfg, iocs)


def ioc_hits(limit=500, ioc_type=None):
    if not db_path().exists():
        return {"hits": [], "summary": []}
    conn = connect()
    try:
        cond, params = ("WHERE h.ioc_type = ?", [ioc_type]) if ioc_type else ("", [])
        summary = [dict(r) for r in conn.execute(
            f"SELECT h.ioc_type, h.ioc_value, h.source, h.description, COUNT(*) AS events, MIN(h.ts) AS first, "
            f"MAX(h.ts) AS last, MAX(h.found) AS found FROM ioc_hits h {cond} GROUP BY h.ioc_type, h.ioc_value "
            f"ORDER BY last DESC LIMIT 500", params)]
        hits = [dict(r) for r in conn.execute(
            f"SELECT h.*, e.host, e.user, e.src_ip, e.dst_ip, e.message, e.source_type FROM ioc_hits h "
            f"LEFT JOIN events e ON e.id = h.event {cond} ORDER BY h.ts DESC LIMIT ?", params + [min(int(limit), 5000)])]
        return {"hits": hits, "summary": summary}
    finally:
        conn.close()


# ------------------------------------------------------------------ hunt packs (ATT&CK)

PACKS = [
    {"id": "HP-T1110-003", "name": "Password spraying: one source, many accounts", "technique": "T1110.003",
     "query": "auth=failure | dcount user by src_ip | where dcount >= 10 | sort -dcount_user",
     "description": "Sources that failed to log on as many different accounts."},
    {"id": "HP-T1110-001", "name": "Brute force: many failures for one account", "technique": "T1110.001",
     "query": "auth=failure | stats count, dcount src_ip by user | where count >= 20 | sort -count"},
    {"id": "HP-T1078", "name": "Successful logon after repeated failures", "technique": "T1078", "custom": "bruteforce_success",
     "description": "Accounts that logged on successfully from a source that had just failed many times."},
    {"id": "HP-T1558-003", "name": "Kerberoasting (RC4 service tickets)", "technique": "T1558.003",
     "query": "event_id=4769 \"0x17\" service!=*$ | dcount service by user | where dcount >= 3 | sort -dcount_service"},
    {"id": "HP-T1558-004", "name": "AS-REP roasting (pre-auth not required)", "technique": "T1558.004",
     "query": "event_id=4768 \"PreAuthType=0\" | count by user, src_ip"},
    {"id": "HP-T1003-006", "name": "DCSync replication by a user account", "technique": "T1003.006",
     "query": "event_id=4662 (\"1131f6aa-9c07-11d1-f79f-00c04fc2dcd2\" OR \"1131f6ad-9c07-11d1-f79f-00c04fc2dcd2\") "
              "subject_user!=*$ | count by subject_user, host"},
    {"id": "HP-T1003-001", "name": "LSASS access / credential dumping", "technique": "T1003.001",
     "query": "(event_id=10 file_path=*lsass.exe) OR sekurlsa OR \"lsadump::\" OR mimikatz OR \"comsvcs.dll\" "
              "OR \"procdump\" | count by host, process, user"},
    {"id": "HP-T1003-003", "name": "NTDS.dit extraction", "technique": "T1003.003",
     "query": "ntdsutil OR \"ntds.dit\" OR (vssadmin \"create shadow\") OR diskshadow OR secretsdump | count by host, user, command"},
    {"id": "HP-T1059-001", "name": "Encoded / download-and-execute PowerShell", "technique": "T1059.001",
     "query": "(process=*powershell* OR process=*pwsh*) (command=*-enc* OR command=*frombase64string* OR "
              "command=*downloadstring* OR command=*iex* OR command=*-w*hidden*) | count by host, user, command"},
    {"id": "HP-T1218", "name": "LOLBin download / proxy execution", "technique": "T1218",
     "query": "command=*certutil*urlcache* OR command=*bitsadmin*transfer* OR command=*mshta*http* OR "
              "command=*regsvr32*/i:http* OR command=*rundll32*javascript* | count by host, user, command"},
    {"id": "HP-T1021-002", "name": "Lateral movement: account on many hosts (network logons)", "technique": "T1021.002",
     "query": "event_id=4624 logon_type=3 user!=*$ user!=\"ANONYMOUS LOGON\" | dcount host by user | where dcount >= 5 "
              "| sort -dcount_host"},
    {"id": "HP-T1550-002", "name": "Pass-the-hash pattern (logon type 9 / seclogo)", "technique": "T1550.002",
     "query": "event_id=4624 logon_type=9 seclogo | count by user, host"},
    {"id": "HP-T1021-001", "name": "RDP from outside the trusted networks", "technique": "T1021.001",
     "query": "event_id=4624 logon_type=10 src_ip=@external | count by user, src_ip, host"},
    {"id": "HP-T1048", "name": "Large outbound transfers to external addresses", "technique": "T1048",
     "query": "bytes_out>=100000000 dst_ip=@external | sum bytes_out by src_ip, dst_ip | sort -sum_bytes_out"},
    {"id": "HP-T1136", "name": "Accounts created", "technique": "T1136.002",
     "query": "event_id=4720 OR useradd OR \"new user\" | table ts, host, user, subject_user, message"},
    {"id": "HP-T1098", "name": "Members added to privileged groups", "technique": "T1098",
     "query": "event_id in (4728, 4732, 4756) group_name in (\"Domain Admins\", \"Enterprise Admins\", Administrators, "
              "\"Schema Admins\", \"Account Operators\", \"Backup Operators\", DnsAdmins) | table ts, host, group_name, user, subject_user"},
    {"id": "HP-T1070-001", "name": "Event logs cleared", "technique": "T1070.001",
     "query": "event_id in (1102, 104) | table ts, host, user, message"},
    {"id": "HP-T1053-005", "name": "Scheduled tasks created", "technique": "T1053.005",
     "query": "event_id in (4698, 4702) OR command=*schtasks*/create* | table ts, host, user, service, command"},
    {"id": "HP-T1543-003", "name": "New services (PsExec-style and others)", "technique": "T1543.003",
     "query": "event_id in (7045, 4697) | count by host, service, command | sort count"},
    {"id": "HP-T1505-003", "name": "Web shell requests", "technique": "T1505.003",
     "query": "url in (\"*cmd=*\", \"*c99*\", \"*r57*\", \"*shell.php*\", \"*wso.php*\", \"*.aspx*cmd*\", \"*.jsp*cmd*\", "
              "\"*eval(*\") | count by src_ip, host, url"},
    {"id": "HP-T1190", "name": "Exploit attempts in URLs", "technique": "T1190",
     "query": "url in (\"*../..*\", \"*%2e%2e%2f*\", \"*${jndi:*\", \"*union*select*\", \"*/etc/passwd*\", \"*<script*\", "
              "\"*cmd.exe*\") | count by src_ip, url | sort -count"},
    {"id": "HP-T1046", "name": "Port scanning: one source, many ports", "technique": "T1046",
     "query": "dst_port>0 | dcount dst_port by src_ip | where dcount >= 50 | sort -dcount_dst_port"},
    {"id": "HP-T1071-004", "name": "DNS tunnelling / DGA-looking domains", "technique": "T1071.004", "custom": "dns_anomalies"},
    {"id": "HP-T1071", "name": "Beaconing: regular connections to one destination", "technique": "T1071", "custom": "beaconing"},
    {"id": "HP-T1036", "name": "Rare processes (seen on few hosts)", "technique": "T1036",
     "query": "process=* | stats count, dcount host by process | where dcount <= 1 | sort count | head 100"},
    {"id": "HP-T1562-001", "name": "Security tools disabled", "technique": "T1562.001",
     "query": "event_id in (5001, 5010, 5012) OR \"Set-MpPreference\" OR \"DisableRealtimeMonitoring\" OR "
              "command=*sc*stop*windefend* | table ts, host, user, command, message"},
    {"id": "HP-T1490", "name": "Shadow copies / backups deleted", "technique": "T1490",
     "query": "\"delete shadows\" OR \"shadowcopy delete\" OR \"delete catalog\" OR \"recoveryenabled no\" | table ts, host, user, command"},
    # ---- added: discovery, lateral movement, persistence, impact, cloud/identity, Linux, network, web
    {"id": "HP-T1087-002", "name": "Active Directory reconnaissance (net group / nltest / AdFind / BloodHound)",
     "technique": "T1087.002",
     "query": "command in (\"*net*group*/domain*\", \"*net*user*/domain*\", \"*nltest*dclist*\", \"*nltest*domain_trusts*\", "
              "\"*adfind*\", \"*sharphound*\", \"*bloodhound*\", \"*dsquery*\", \"*get-domainuser*\", \"*get-netuser*\") "
              "| count by host, user, command"},
    {"id": "HP-T1082", "name": "Host discovery burst (many recon commands by one user)", "technique": "T1082",
     "query": "command in (\"*whoami*\", \"*systeminfo*\", \"*ipconfig*/all*\", \"*net view*\", \"*netstat*-ano*\", "
              "\"*arp -a*\", \"*quser*\", \"*net localgroup*\", \"*tasklist*\", \"*uname -a*\", \"*cat /etc/passwd*\") "
              "| dcount command by user, host | where dcount >= 4 | sort -dcount_command"},
    {"id": "HP-T1047", "name": "Remote execution: PsExec / WMI / WinRM / Impacket", "technique": "T1047",
     "query": "command in (\"*psexec*\", \"*paexec*\", \"*wmic*/node:*\", \"*win32_process*create*\", \"*invoke-command*-computername*\", "
              "\"*winrs*-r:*\", \"*wmiexec*\", \"*smbexec*\", \"*atexec*\") OR service in (PSEXESVC, \"*remcom*\") "
              "OR (event_id=5145 \"ADMIN$\") | count by host, user, command, service"},
    {"id": "HP-T1219", "name": "Remote-access tools (AnyDesk, TeamViewer, ngrok, ScreenConnect…)", "technique": "T1219",
     "query": "process in (\"*anydesk*\", \"*teamviewer*\", \"*screenconnect*\", \"*rustdesk*\", \"*ngrok*\", \"*splashtop*\", "
              "\"*meshagent*\", \"*atera*\", \"*chisel*\", \"*cloudflared*\") OR domain in (\"*anydesk.com\", \"*teamviewer.com\", "
              "\"*ngrok.io\", \"*ngrok-free.app\", \"*screenconnect.com\", \"*trycloudflare.com\") | count by host, user, process, domain"},
    {"id": "HP-T1105", "name": "Tool download with certutil / bitsadmin / curl / wget", "technique": "T1105",
     "query": "command in (\"*certutil*-urlcache*\", \"*bitsadmin*/transfer*\", \"*curl*http*-o*\", \"*wget*http*\", "
              "\"*invoke-webrequest*-outfile*\", \"*start-bitstransfer*\") | count by host, user, command"},
    {"id": "HP-T1547-001", "name": "Registry Run keys / Startup folder persistence", "technique": "T1547.001",
     "query": "command in (\"*reg*add*currentversion*run*\", \"*new-itemproperty*currentversion*run*\", "
              "\"*start menu*programs*startup*\") OR (event_id=13 \"CurrentVersion\" Run) | count by host, user, command"},
    {"id": "HP-T1566-001", "name": "Office application spawned a shell (macro / phishing)", "technique": "T1566.001",
     "query": "parent_process in (\"*winword*\", \"*excel*\", \"*powerpnt*\", \"*outlook*\", \"*onenote*\") "
              "process in (\"*cmd.exe\", \"*powershell.exe\", \"*pwsh.exe\", \"*wscript.exe\", \"*cscript.exe\", \"*mshta.exe\", "
              "\"*rundll32.exe\", \"*regsvr32.exe\") | table ts, host, user, parent_process, process, command"},
    {"id": "HP-T1486", "name": "Ransomware notes / encrypted-file extensions", "technique": "T1486",
     "query": "file_path in (\"*how_to_decrypt*\", \"*readme_for_decrypt*\", \"*restore_files*\", \"*decrypt_instructions*\", "
              "\"*.lockbit\", \"*.akira\", \"*.royal\", \"*.phobos\", \"*.ryuk\") OR \"your files have been encrypted\" "
              "| count by host, user, file_path"},
    {"id": "HP-T1489", "name": "Backup / database / security services stopped", "technique": "T1489",
     "query": "command in (\"*net*stop*vss*\", \"*net*stop*sql*\", \"*net*stop*veeam*\", \"*net*stop*backup*\", "
              "\"*sc*config*start=*disabled*\", \"*taskkill*/im*sql*\") OR (event_id=7036 \"entered the stopped state\" "
              "service in (\"*backup*\", \"*veeam*\", \"*sql*\", \"*vss*\")) | count by host, user, command, service"},
    {"id": "HP-T1555-003", "name": "Browser password / cookie theft", "technique": "T1555.003",
     "query": "file_path in (\"*user data*login data*\", \"*user data*cookies*\", \"*logins.json\", \"*key4.db\") "
              "OR command in (\"*lazagne*\", \"*sharpchrome*\", \"*hackbrowserdata*\", \"*user data*login data*\") "
              "| count by host, user, process, file_path"},
    {"id": "HP-T1110-LOCK", "name": "Account lockout storm (4740)", "technique": "T1110",
     "query": "event_id=4740 | stats count, dcount user by host | where dcount >= 3 | sort -count"},
    {"id": "HP-T1110-KRB", "name": "Kerberos pre-auth failures - spraying via Kerberos (4771)", "technique": "T1110.003",
     "query": "event_id=4771 | dcount user by src_ip | where dcount >= 10 | sort -dcount_user"},
    {"id": "HP-T1078-4648", "name": "Explicit credentials used towards many targets (4648)", "technique": "T1078",
     "query": "event_id=4648 subject_user!=*$ | dcount target_user by subject_user, host | where dcount >= 3 "
              "| sort -dcount_target_user"},
    {"id": "HP-T1484-001", "name": "Group Policy objects modified (5136 / 5137)", "technique": "T1484.001",
     "query": "event_id in (5136, 5137, 5141) (groupPolicyContainer OR gPCFileSysPath OR \"CN=Policies\") "
              "| table ts, host, subject_user, message"},
    {"id": "HP-T1621", "name": "MFA fatigue: many denied / unanswered MFA prompts", "technique": "T1621",
     "query": "\"mfa denied\" OR \"MFA request denied\" OR \"did not respond to mfa\" OR \"fraud reported\" OR 500121 "
              "| stats count by user | where count >= 3 | sort -count"},
    {"id": "HP-T1564-008", "name": "Mailbox inbox / forwarding rules created", "technique": "T1564.008",
     "query": "New-InboxRule OR Set-InboxRule OR UpdateInboxRules OR ForwardingSmtpAddress OR \"Set-Mailbox\" "
              "| table ts, user, src_ip, message"},
    {"id": "HP-T1567-002", "name": "Uploads to cloud storage / file-sharing sites", "technique": "T1567.002",
     "query": "domain in (\"*mega.nz\", \"*mega.io\", \"*transfer.sh\", \"*gofile.io\", \"*anonfiles.com\", \"*catbox.moe\", "
              "\"*temp.sh\", \"*pastebin.com\", \"*file.io\", \"*dropboxapi.com\", \"*wetransfer.com\") OR command in "
              "(\"*rclone*copy*\", \"*rclone*sync*\", \"*megacmd*\") | stats count, sum bytes_out by src_ip, user, domain | sort -sum_bytes_out"},
    {"id": "HP-T1098-004", "name": "SSH authorized_keys modified", "technique": "T1098.004",
     "query": "authorized_keys (command=* OR file_path=* OR message=*) | table ts, host, user, command, file_path"},
    {"id": "HP-T1548-003", "name": "sudoers / privileged config edited", "technique": "T1548.003",
     "query": "command in (\"*/etc/sudoers*\", \"*visudo*\", \"*usermod*-aG*sudo*\", \"*usermod*-aG*wheel*\", "
              "\"*chmod*u+s*\", \"*chmod*4755*\") | table ts, host, user, command"},
    {"id": "HP-T1070-003", "name": "Shell history cleared / logging disabled (Linux)", "technique": "T1070.003",
     "query": "command in (\"*history -c*\", \"*unset HISTFILE*\", \"*HISTSIZE=0*\", \"*rm*.bash_history*\", "
              "\"*ln -sf /dev/null*history*\", \"*shred*/var/log*\", \"*truncate*/var/log*\") | table ts, host, user, command"},
    {"id": "HP-T1059-004", "name": "Execution from /tmp, /dev/shm (chmod +x and run)", "technique": "T1059.004",
     "query": "command in (\"*chmod*+x*/tmp/*\", \"*chmod*+x*/dev/shm/*\", \"*chmod*777*/tmp/*\") OR process in "
              "(\"/tmp/*\", \"/dev/shm/*\", \"/var/tmp/*\") | count by host, user, process, command"},
    {"id": "HP-T1611", "name": "Container escape / privileged containers", "technique": "T1611",
     "query": "command in (\"*docker*run*--privileged*\", \"*docker*-v*/:/*\", \"*docker.sock*\", \"*nsenter*-t*1*\", "
              "\"*kubectl*exec*\") | table ts, host, user, command"},
    {"id": "HP-T1496", "name": "Crypto-mining (pools, stratum, miners)", "technique": "T1496",
     "query": "\"stratum+tcp\" OR xmrig OR minerd OR cryptonight OR domain in (\"*nanopool.org\", \"*minexmr.com\", "
              "\"*supportxmr.com\", \"*2miners.com\", \"*f2pool.com\", \"*moneroocean.stream\", \"*hashvault.pro\") "
              "OR dst_port in (3333, 4444, 5555, 7777, 14444) dst_ip=@external | count by src_ip, host, domain, dst_port"},
    {"id": "HP-T1090-003", "name": "Tor / anonymiser traffic", "technique": "T1090.003",
     "query": "domain=*.onion OR \"tor.exe\" OR torbrowser OR (dst_port in (9001, 9030, 9050, 9150) dst_ip=@external) "
              "| count by src_ip, host, dst_ip, dst_port"},
    {"id": "HP-T1021-SMB-OUT", "name": "SMB / RDP / WinRM allowed to the internet", "technique": "T1021",
     "query": "dst_port in (445, 139, 3389, 5985, 5986) dst_ip=@external action!=deny action!=drop action!=block "
              "| count by src_ip, dst_ip, dst_port | sort -count"},
    {"id": "HP-T1571", "name": "Outbound to unusual ports (non-standard port C2)", "technique": "T1571",
     "query": "dst_ip=@external dst_port>0 NOT dst_port in (20, 21, 22, 25, 53, 80, 110, 123, 143, 443, 465, 587, 993, 995, "
              "8080, 8443) action!=deny action!=drop action!=block | dcount dst_ip by src_ip, dst_port | sort -dcount_dst_ip | head 100"},
    {"id": "HP-T1190-SSRF", "name": "SSRF to cloud metadata (169.254.169.254)", "technique": "T1190",
     "query": "url in (\"*169.254.169.254*\", \"*metadata.google.internal*\", \"*/latest/meta-data*\", \"*100.100.100.200*\") "
              "| count by src_ip, host, url"},
    {"id": "HP-T1190-XXE", "name": "XXE / template injection / deserialisation payloads", "technique": "T1190",
     "query": "url in (\"*<!entity*\", \"*%3c!entity*\", \"*{{7*7}}*\", \"*${7*7}*\", \"*__class__*\", \"*class.module.classloader*\", "
              "\"*ysoserial*\", \"*rO0AB*\") OR \"<!ENTITY\" | count by src_ip, url"},
    {"id": "HP-T1190-CVE", "name": "Known exploit paths (VPN/firewall/app CVE probes)", "technique": "T1190",
     "query": "url in (\"*/vendor/phpunit/*eval-stdin.php*\", \"*/actuator/env*\", \"*/actuator/heapdump*\", \"*/remote/fgt_lang*\", "
              "\"*/dana-na/*\", \"*/+CSCOE+/*\", \"*/mgmt/tm/util/bash*\", \"*/wls-wsat/*\", \"*/invoker/JMXInvokerServlet*\", "
              "\"*/autodiscover/autodiscover.json*powershell*\", \"*/cgi-bin/*%2e%2e*\", \"*invokefunction*call_user_func*\", "
              "\"*/boaform/*\", \"*/HNAP1*\") | count by src_ip, url | sort -count"},
    {"id": "HP-T1505-UPL", "name": "Script files uploaded to the web server", "technique": "T1505.003",
     "query": "method in (POST, PUT) url in (\"*/upload*.php*\", \"*/uploads/*.php*\", \"*/uploads/*.jsp*\", \"*/uploads/*.aspx*\", "
              "\"*/files/*.php*\", \"*/images/*.php*\", \"*.phtml*\") status<400 | count by src_ip, host, url"},
    {"id": "HP-T1110-WP", "name": "WordPress / XML-RPC login brute force", "technique": "T1110.001",
     "query": "method=POST url in (\"*/wp-login.php*\", \"*/xmlrpc.php*\") | count by src_ip, host | where count >= 20 | sort -count"},
    # ---- C2 over legitimate web services and APT-style workstation compromise (lessons from C2 cases)
    {"id": "HP-T1102-FB", "name": "C2 over cloud databases / web services (Firebase, Pastebin, Telegram, Discord, GitHub raw)",
     "technique": "T1102",
     "query": "domain in (\"*firebaseio.com\", \"*.firebaseapp.com\", \"*.web.app\", \"*pastebin.com\", \"*paste.ee\", "
              "\"*api.telegram.org\", \"*discord.com\", \"*discordapp.com\", \"*raw.githubusercontent.com\", "
              "\"*gist.githubusercontent.com\", \"*.ngrok*\", \"*trycloudflare.com\", \"*.workers.dev\", \"*.glitch.me\", "
              "\"*.000webhostapp.com\", \"*.duckdns.org\", \"*.ddns.net\") OR url in (\"*firebaseio.com*\", \"*api.telegram.org/bot*\", "
              "\"*discord.com/api/webhooks*\", \"*raw.githubusercontent.com*\") | count by host, src_ip, domain, process | sort -count"},
    {"id": "HP-T1036-ONEDRIVE", "name": "Fake OneDrive / Microsoft updater outside its real folder", "technique": "T1036.005",
     "query": "(process in (\"*OneDriveStandaloneUpdater.exe\", \"*OneDrive.exe\", \"*MicrosoftEdgeUpdate.exe\", \"*GoogleUpdate.exe\") "
              "process!=\"*\\\\Microsoft\\\\OneDrive\\\\*\" process!=\"*\\\\Program Files*\" process!=\"*\\\\EdgeUpdate\\\\*\" "
              "process!=\"*\\\\Google\\\\Update\\\\*\") OR file_path in (\"*\\\\OneDrivePerUser\\\\*\", "
              "\"*\\\\AppData\\\\Roaming\\\\Microsoft\\\\*.exe\") | count by host, user, process, file_path"},
    {"id": "HP-T1053-MASQ", "name": "Scheduled tasks posing as OneDrive / Microsoft / Google updates", "technique": "T1053.005",
     "query": "event_id in (4698, 4702, 106, 140) service in (\"*OneDrive*\", \"*Updater*\", \"*Update*Task*\", \"*GoogleUpdate*\", "
              "\"*MicrosoftEdge*\") | table ts, host, user, service, command"},
    {"id": "HP-T1204-LURE", "name": "Lure opened from Downloads: executable or script launched from Downloads / archive temp",
     "technique": "T1204.002",
     "query": "(event_id in (4688, 1) process in (\"*\\\\Downloads\\\\*\", \"*\\\\Temp\\\\Rar$*\", \"*\\\\Temp\\\\7z*\", "
              "\"*\\\\Temp\\\\*.zip\\\\*\")) OR process in (\"*.pdf.exe\", \"*.doc.exe\", \"*.docx.exe\", \"*.jpg.exe\", \"*.scr\") "
              "| count by host, user, process, parent_process"},
    {"id": "HP-T1539", "name": "Browser cookie / credential theft (ChromeKatz, stealers, Login Data access)", "technique": "T1539",
     "query": "chromekatz OR cookiekatz OR \"Login Data\" OR \"Local State\" OR \"Network\\\\Cookies\" OR lazagne OR "
              "\"--remote-debugging-port\" OR command=*--headless*--remote-debugging* | count by host, user, process, command"},
    {"id": "HP-T1105-STAGE", "name": "Tools staged as archives in user folders (aa.zip-style, PowerShell / curl downloads)",
     "technique": "T1105",
     "query": "(event_id=11 file_path in (\"*\\\\Documents\\\\*.zip\", \"*\\\\Public\\\\*.zip\", \"*\\\\AppData\\\\*.zip\", "
              "\"*\\\\ProgramData\\\\*.zip\")) OR command in (\"*curl*-o*\", \"*invoke-webrequest*-outfile*\", \"*wget*http*\", "
              "\"*start-bitstransfer*\") | count by host, user, file_path, command"},
    {"id": "HP-NETLOGON-5719", "name": "Domain controller unreachable at boot (NETLOGON 5719): off-network sessions",
     "technique": "T1078.002",
     "query": "event_id=5719 | timechart span=1d count by host"},
    {"id": "HP-T1071-RARE", "name": "Rare external destinations contacted by one host only", "technique": "T1071.001",
     "query": "dst_ip=@external dst_port in (443, 80, 8080, 8443) | stats count, dcount src_ip by dst_ip | where dcount <= 1 "
              "| sort count | head 100"},
]


def _custom(conn, name, tf=None, tt=None, limit=200, id_range=None):
    cond, params = "", []
    if id_range:
        cond += " AND id BETWEEN ? AND ?"
        params.extend([int(id_range[0]), int(id_range[1])])
    if tf:
        cond += " AND ts >= ?"
        params.append(tf)
    if tt:
        cond += " AND ts <= ?"
        params.append(tt)
    if name == "bruteforce_success":
        rows = conn.execute(f"""
            SELECT s.user AS user, s.src_ip AS src_ip, s.ts AS success_ts, s.host AS host,
                   (SELECT COUNT(*) FROM events f WHERE f.auth='failure' AND f.user=s.user AND f.src_ip=s.src_ip
                      AND f.ts <= s.ts AND f.ts >= datetime(s.ts, '-1 hour')) AS failures
            FROM events s WHERE s.auth='success' AND s.src_ip IS NOT NULL AND s.user IS NOT NULL {cond.replace('ts', 's.ts')}
              AND EXISTS (SELECT 1 FROM events f WHERE f.auth='failure' AND f.user=s.user AND f.src_ip=s.src_ip
                      AND f.ts <= s.ts AND f.ts >= datetime(s.ts, '-1 hour'))
            ORDER BY s.ts DESC LIMIT 2000""", params).fetchall()
        out = [dict(r) for r in rows if r["failures"] >= 5]
        return {"columns": ["success_ts", "user", "src_ip", "host", "failures"], "rows": out[:limit]}
    if name == "dns_anomalies":
        per_parent = defaultdict(set)
        long_names = []
        for (dom, src) in conn.execute(f"SELECT domain, src_ip FROM events WHERE domain IS NOT NULL AND domain != '' "
                                       f"{cond} LIMIT 500000", params):
            d = dom.lower().rstrip(".")
            labels = d.split(".")
            parent = ".".join(labels[-2:]) if len(labels) >= 2 else d
            per_parent[parent].add(d)
            first = labels[0] if labels else ""
            if len(first) >= 25 and _entropy(first) >= 3.5:
                long_names.append({"domain": d, "src_ip": src, "reason": f"long random label ({len(first)} chars, "
                                                                         f"entropy {_entropy(first):.1f})"})
        rows = [{"domain": p, "src_ip": "", "reason": f"{len(s)} unique sub-domains (possible tunnelling)"}
                for p, s in per_parent.items() if len(s) >= 200]
        seen = set()
        for r in long_names:
            if r["domain"] not in seen:
                seen.add(r["domain"])
                rows.append(r)
        return {"columns": ["domain", "src_ip", "reason"], "rows": rows[:limit]}
    if name == "beaconing":
        series = defaultdict(list)
        for src, dst, ts in conn.execute(
                f"SELECT src_ip, COALESCE(NULLIF(domain, ''), dst_ip), ts FROM events WHERE src_ip IS NOT NULL AND "
                f"(dst_ip IS NOT NULL OR domain IS NOT NULL) AND ts IS NOT NULL {cond} ORDER BY ts LIMIT 1000000", params):
            if len(series) < 200000 or (src, dst) in series:
                series[(src, dst)].append(ts)
        rows = []
        for (src, dst), tss in series.items():
            if len(tss) < 12 or _ip_class(dst) in _TRUSTED:
                continue
            t = [datetime.strptime(x[:19], "%Y-%m-%d %H:%M:%S") for x in tss]
            gaps = [(b - a).total_seconds() for a, b in zip(t, t[1:]) if (b - a).total_seconds() > 0]
            if len(gaps) < 10:
                continue
            mean = statistics.mean(gaps)
            if mean < 10:
                continue
            cv = statistics.pstdev(gaps) / mean
            if cv <= 0.25:
                rows.append({"src_ip": src, "destination": dst, "connections": len(tss),
                             "interval_s": round(mean, 1), "jitter": round(cv, 3), "first": tss[0], "last": tss[-1]})
        rows.sort(key=lambda r: (r["jitter"], -r["connections"]))
        return {"columns": ["src_ip", "destination", "connections", "interval_s", "jitter", "first", "last"],
                "rows": rows[:limit]}
    raise HuntError("unknown custom hunt")


def _entropy(s):
    c = Counter(s)
    n = len(s)
    return -sum(v / n * math.log2(v / n) for v in c.values()) if n else 0.0


def run_pack(pack_id, time_from=None, time_to=None, id_range=None):
    pack = next((p for p in PACKS if p["id"] == pack_id), None)
    if not pack:
        raise HuntError("unknown hunt pack")
    if pack.get("custom"):
        if not db_path().exists():
            return {"mode": "aggregate", "columns": [], "rows": [], "total": 0, "ms": 0}
        conn = connect()
        try:
            _deadline(conn, QUERY_SECONDS * 2)
            t0 = time.monotonic()
            try:
                res = _custom(conn, pack["custom"], parse_time(time_from) if time_from else None,
                              parse_time(time_to, end=True) if time_to else None, id_range=id_range)
            except sqlite3.OperationalError as e:
                raise HuntError("hunt took too long - add a time range" if "interrupted" in str(e) else str(e)) from None
            res.update(mode="aggregate", total=len(res["rows"]), ms=int((time.monotonic() - t0) * 1000))
        finally:
            conn.close()
    else:
        res = query(pack["query"], time_from, time_to, id_range=id_range)
    res["pack"] = pack
    return res


# ------------------------------------------------------------------ saved hunts & scheduler

def _row_key(r):
    return hashlib.sha1(json.dumps({k: v for k, v in r.items() if k not in ("count", "id", "dcount", "sum")},
                                   sort_keys=True, default=str).encode()).hexdigest()[:16]


def list_hunts():
    if not db_path().exists():
        return []
    conn = connect()
    try:
        out = []
        for r in conn.execute("SELECT * FROM hunts ORDER BY name"):
            d = dict(r)
            d.pop("seen", None)
            d["runs"] = [dict(x) for x in conn.execute(
                "SELECT ts, count, new, ms, error FROM hunt_runs WHERE hunt=? ORDER BY id DESC LIMIT 10", (r["id"],))]
            out.append(d)
        return out
    finally:
        conn.close()


def save_hunt(data, actor):
    name = str(data.get("name") or "").strip()[:120]
    q = str(data.get("query") or "").strip()
    if not name or not q:
        raise HuntError("a saved hunt needs a name and a query")
    compile_query(q)                         # validate now, not at 3 am
    sched = int(data.get("schedule_minutes") or 0)
    if sched and sched < 5:
        raise HuntError("schedule must be at least every 5 minutes (or 0 = manual)")
    hid = str(data.get("id") or "") or uuid.uuid4().hex[:12]
    if not re.fullmatch(r"[a-f0-9]{12}", hid):
        raise HuntError("bad hunt id")
    with _write_lock:
        conn = connect(write=True)
        try:
            exists = conn.execute("SELECT 1 FROM hunts WHERE id=?", (hid,)).fetchone()
            if exists:
                conn.execute("UPDATE hunts SET name=?, query=?, technique=?, description=?, schedule_minutes=?, "
                             "enabled=? WHERE id=?", (name, q, str(data.get("technique") or "")[:20],
                                                      str(data.get("description") or "")[:500], min(sched, 10080),
                                                      int(bool(data.get("enabled", True))), hid))
            else:
                conn.execute("INSERT INTO hunts(id, name, query, technique, description, schedule_minutes, enabled, "
                             "created, actor) VALUES (?,?,?,?,?,?,?,?,?)",
                             (hid, name, q, str(data.get("technique") or "")[:20], str(data.get("description") or "")[:500],
                              min(sched, 10080), int(bool(data.get("enabled", True))), config_store.now_iso(), actor))
            conn.commit()
        finally:
            conn.close()
    config_store.audit(actor, "hunt", "save_hunt", name, after={"query": q, "schedule_minutes": sched})
    return hid


def delete_hunt(hid, actor):
    with _write_lock:
        conn = connect(write=True)
        try:
            n = conn.execute("DELETE FROM hunts WHERE id=?", (str(hid),)).rowcount
            conn.execute("DELETE FROM hunt_runs WHERE hunt=?", (str(hid),))
            conn.commit()
        finally:
            conn.close()
    if n:
        config_store.audit(actor, "hunt", "delete_hunt", str(hid))
    return bool(n)


def run_hunt(hid):
    conn = connect()
    try:
        h = conn.execute("SELECT * FROM hunts WHERE id=?", (str(hid),)).fetchone()
    finally:
        conn.close()
    if not h:
        raise HuntError("unknown hunt")
    t0 = time.monotonic()
    err, res = None, None
    try:
        res = query(h["query"], count_total=False, limit=MAX_ROWS)
    except HuntError as e:
        err = str(e)
    seen = set(json.loads(h["seen"] or "[]"))
    keys = [_row_key(r) for r in (res["rows"] if res else [])]
    new = [k for k in keys if k not in seen]
    with _write_lock:
        wc = connect(write=True)
        try:
            wc.execute("UPDATE hunts SET last_run=?, last_count=?, last_new=?, seen=? WHERE id=?",
                       (config_store.now_iso(), len(keys), len(new), json.dumps(sorted(seen | set(keys))[-20000:]), h["id"]))
            wc.execute("INSERT INTO hunt_runs(hunt, ts, count, new, ms, error, sample) VALUES (?,?,?,?,?,?,?)",
                       (h["id"], config_store.now_iso(), len(keys), len(new), int((time.monotonic() - t0) * 1000), err,
                        json.dumps((res or {}).get("rows", [])[:20], default=str)))
            wc.execute("DELETE FROM hunt_runs WHERE hunt=? AND id NOT IN (SELECT id FROM hunt_runs WHERE hunt=? "
                       "ORDER BY id DESC LIMIT 50)", (h["id"], h["id"]))
            wc.commit()
        finally:
            wc.close()
    if res is not None:
        newset = set(new)
        for r, k in zip(res["rows"], keys):
            r["_new"] = k in newset
        res["new"] = len(new)
    return res if res is not None else {"error": err}


class Scheduler:
    """Background thread: scheduled hunts, watch-folder imports, retro-hunt on feed change, retention."""

    def __init__(self, cfg_getter):
        self.cfg_getter = cfg_getter
        self.stop = threading.Event()
        self.last_watch = 0
        self.last_maint = 0
        self.thread = None

    def start(self):
        if self.thread is None:
            self.thread = threading.Thread(target=self._loop, daemon=True, name="hunt-scheduler")
            self.thread.start()

    def _loop(self):
        while not self.stop.wait(60):
            try:
                self.tick()
            except Exception:  # noqa: BLE001 - the scheduler must never die
                pass

    def tick(self, now=None):
        cfg = self.cfg_getter()
        now = now or time.time()
        ran = []
        if db_path().exists():
            for h in list_hunts():
                if not h["enabled"] or not h["schedule_minutes"]:
                    continue
                last = h.get("last_run")
                due = True
                if last:
                    lt = datetime.strptime(last, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
                    due = now - lt >= h["schedule_minutes"] * 60
                if due:
                    run_hunt(h["id"])
                    ran.append(h["id"])
        dirs = [d for d in (cfg.get("hunt_import_dirs") or []) if isinstance(d, str) and d]
        every = max(int(cfg.get("hunt_watch_minutes") or 15), 1) * 60
        if dirs and now - self.last_watch >= every and not any(j["status"] == "running" for j in jobs()):
            self.last_watch = now
            paths = [p for p in dirs if Path(p).is_dir()]
            if paths:
                start_job(paths, "watch folder " + datetime.now().strftime("%Y-%m-%d %H:%M"), "scheduler", cfg,
                          tz_hours=float(cfg.get("tz_hours") or 0), kind="watch")
        if now - self.last_maint >= 3600:
            self.last_maint = now
            retro_if_feeds_changed(cfg)
            apply_retention(cfg)
        return ran
