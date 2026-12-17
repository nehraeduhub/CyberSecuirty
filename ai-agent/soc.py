"""SOC alert queue and case management (offline, works on imported logs only).

Every source of detections feeds one queue:
  * log analyses (Log Analysis page)            source = "analysis"
  * EVTX domain-compromise cases (Forensics)     source = "evtx_case"
  * auto-hunt after every hunting-store import   source = "hunt_pack" / "sigma" / "saved_hunt" / "ioc"

An alert that is still open (new / in progress) and has the same dedupe key is updated instead of duplicated,
so re-importing the same logs never floods the queue. Alerts can be grouped into cases with an owner,
checklist, notes and a closure note. MTTA (created -> first triage) and MTTR (created -> closed) are measured.
"""
import hashlib
import json
import os
import sqlite3
import threading
from collections import Counter
from datetime import datetime, timedelta, timezone

import config_store

STATUSES = ("new", "in_progress", "true_positive", "false_positive", "closed")
OPEN = ("new", "in_progress")
CASE_STATUSES = ("open", "in_progress", "closed")
SEVERITIES = ("critical", "high", "medium", "low", "info")
SEV_RANK = {s: i for i, s in enumerate(SEVERITIES)}
MAX_EVIDENCE = 25
MAX_ALERTS_PER_RULE = 25          # per import / analysis, the rest are counted on the last alert
DEFAULT_CHECKLIST = [
    "Scope: list affected users, hosts and IPs",
    "Contain: isolate hosts / disable accounts / block IPs",
    "Collect evidence (logs, EVTX, memory) and preserve hashes",
    "Eradicate: remove persistence, reset credentials",
    "Recover and monitor",
    "Lessons learned / report (CERT-In within 6 h if reportable)",
]
HIGH_TECH = ("T1003", "T1558", "T1484", "T1207", "T1098", "T1136", "T1543", "T1053", "T1021", "T1486", "T1490",
             "T1070", "T1550", "T1068", "T1047", "T1489", "T1555", "T1566", "T1567", "T1611", "T1505", "T1547.006")

_lock = threading.Lock()


def db_path():
    return config_store.DATA_DIR / "soc" / "soc.db"


def connect():
    p = db_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(p.parent, 0o700)
    except OSError:
        pass
    new = not p.exists()
    conn = sqlite3.connect(str(p), timeout=30)
    conn.row_factory = sqlite3.Row
    if new:
        try:
            os.chmod(p, 0o600)
        except OSError:
            pass
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY, created TEXT, updated TEXT, source TEXT,
            source_ref TEXT, rule TEXT, title TEXT, severity TEXT, technique TEXT, tactic TEXT, entities TEXT,
            evidence TEXT, count INTEGER DEFAULT 1, first_seen TEXT, last_seen TEXT, status TEXT DEFAULT 'new',
            owner TEXT DEFAULT '', case_id INTEGER, dedupe_key TEXT, acked TEXT, closed TEXT, dataset TEXT);
        CREATE INDEX IF NOT EXISTS ix_alerts_status ON alerts(status, severity);
        CREATE INDEX IF NOT EXISTS ix_alerts_key ON alerts(dedupe_key, status);
        CREATE INDEX IF NOT EXISTS ix_alerts_created ON alerts(created);
        CREATE TABLE IF NOT EXISTS cases(id INTEGER PRIMARY KEY, created TEXT, updated TEXT, title TEXT,
            severity TEXT, status TEXT DEFAULT 'open', owner TEXT DEFAULT '', description TEXT,
            checklist TEXT, closure TEXT, closed TEXT, acked TEXT);
        CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY, obj TEXT, obj_id INTEGER, ts TEXT,
            actor TEXT, kind TEXT, text TEXT);
        CREATE INDEX IF NOT EXISTS ix_activity ON activity(obj, obj_id);
        CREATE TABLE IF NOT EXISTS imports(id INTEGER PRIMARY KEY, ts TEXT, dataset TEXT, events INTEGER,
            first_id INTEGER, last_id INTEGER, alerts_new INTEGER, alerts_updated INTEGER, detail TEXT);
    """)
    return conn


def _now():
    return config_store.now_iso()


def _sev(s):
    s = str(s or "").lower()
    return s if s in SEV_RANK else {"crit": "critical", "warning": "medium", "informational": "info"}.get(s, "medium")


def _parse(ts):
    try:
        return datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def _log(conn, obj, oid, actor, kind, text):
    conn.execute("INSERT INTO activity(obj, obj_id, ts, actor, kind, text) VALUES (?,?,?,?,?,?)",
                 (obj, int(oid), _now(), str(actor or "system")[:80], kind, str(text or "")[:4000]))


def _clean_entities(ent):
    out = {}
    for k in ("users", "hosts", "ips", "domains", "processes"):
        vals = []
        for v in (ent or {}).get(k) or []:
            v = str(v).strip()
            if v and v not in vals and v not in ("-", "None"):
                vals.append(v[:200])
        if vals:
            out[k] = vals[:30]
    return out


# ------------------------------------------------------------------ alerts

def raise_alert(source, rule, title, severity="medium", technique="", tactic="", entities=None, evidence=None,
                count=1, source_ref="", first_seen=None, last_seen=None, dataset="", key_extra="", conn=None):
    """Create an alert, or update the open alert with the same dedupe key. Returns (id, created_bool)."""
    ent = _clean_entities(entities)
    key_src = "|".join([source, str(rule), key_extra or json.dumps(ent, sort_keys=True)])
    key = hashlib.sha1(key_src.encode("utf-8", "replace")).hexdigest()
    evidence = [e for e in (evidence or []) if e][:MAX_EVIDENCE]
    own = conn is None
    if own:
        conn = connect()
    try:
        with _lock:
            row = conn.execute("SELECT * FROM alerts WHERE dedupe_key=? AND status IN ('new','in_progress') "
                               "ORDER BY id DESC LIMIT 1", (key,)).fetchone()
            now = _now()
            if row:
                ev = json.loads(row["evidence"] or "[]")
                for e in evidence:
                    if e not in ev:
                        ev.append(e)
                sev = severity if SEV_RANK.get(_sev(severity), 9) < SEV_RANK.get(row["severity"], 9) else row["severity"]
                fs = min([x for x in (row["first_seen"], first_seen) if x] or [None])
                ls = max([x for x in (row["last_seen"], last_seen) if x] or [None])
                conn.execute("UPDATE alerts SET updated=?, count=count+?, evidence=?, severity=?, first_seen=?, "
                             "last_seen=? WHERE id=?",
                             (now, int(count or 1), json.dumps(ev[-MAX_EVIDENCE:], default=str), _sev(sev), fs, ls,
                              row["id"]))
                _log(conn, "alert", row["id"], "system", "seen_again", f"seen again ({source_ref or dataset or source})")
                aid, created = row["id"], False
            else:
                cur = conn.execute(
                    "INSERT INTO alerts(created, updated, source, source_ref, rule, title, severity, technique, tactic, "
                    "entities, evidence, count, first_seen, last_seen, status, dedupe_key, dataset) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,'new',?,?)",
                    (now, now, source, str(source_ref)[:200], str(rule)[:200], str(title)[:300], _sev(severity),
                     str(technique or "")[:60], str(tactic or "")[:80], json.dumps(ent),
                     json.dumps(evidence, default=str), int(count or 1), first_seen, last_seen, key,
                     str(dataset or "")[:200]))
                aid, created = cur.lastrowid, True
                _log(conn, "alert", aid, "system", "created", f"raised by {source}: {rule}")
            conn.commit()
        return aid, created
    finally:
        if own:
            conn.close()


def _row(r):
    d = dict(r)
    for k in ("entities", "evidence", "checklist"):
        if k in d:
            try:
                d[k] = json.loads(d[k] or ("{}" if k == "entities" else "[]"))
            except ValueError:
                d[k] = {} if k == "entities" else []
    return d


def list_alerts(status=None, severity=None, source=None, q=None, owner=None, case_id=None, limit=200, offset=0):
    conn = connect()
    try:
        conds, params = [], []
        if status == "open":
            conds.append("status IN ('new','in_progress')")
        elif status in STATUSES:
            conds.append("status=?")
            params.append(status)
        if severity in SEV_RANK:
            conds.append("severity=?")
            params.append(severity)
        if source:
            conds.append("source=?")
            params.append(str(source))
        if owner:
            conds.append("owner=?")
            params.append(str(owner))
        if case_id:
            conds.append("case_id=?")
            params.append(int(case_id))
        if q:
            conds.append("(title LIKE ? OR rule LIKE ? OR entities LIKE ? OR technique LIKE ? OR dataset LIKE ?)")
            params += [f"%{str(q)[:100]}%"] * 5
        where = (" WHERE " + " AND ".join(conds)) if conds else ""
        total = conn.execute(f"SELECT COUNT(*) FROM alerts{where}", params).fetchone()[0]
        rows = conn.execute(
            f"SELECT id, created, updated, source, source_ref, rule, title, severity, technique, tactic, entities, "
            f"count, first_seen, last_seen, status, owner, case_id, dataset FROM alerts{where} "
            f"ORDER BY CASE status WHEN 'new' THEN 0 WHEN 'in_progress' THEN 1 ELSE 2 END, "
            f"CASE severity WHEN 'critical' THEN 0 WHEN 'high' THEN 1 WHEN 'medium' THEN 2 WHEN 'low' THEN 3 ELSE 4 END,"
            f" id DESC LIMIT ? OFFSET ?", params + [max(1, min(int(limit), 1000)), max(0, int(offset))]).fetchall()
        return {"alerts": [_row(r) for r in rows], "total": total}
    finally:
        conn.close()


def get_alert(aid):
    conn = connect()
    try:
        r = conn.execute("SELECT * FROM alerts WHERE id=?", (int(aid),)).fetchone()
        if not r:
            return None
        d = _row(r)
        d.pop("dedupe_key", None)
        d["activity"] = [dict(x) for x in conn.execute(
            "SELECT ts, actor, kind, text FROM activity WHERE obj='alert' AND obj_id=? ORDER BY id DESC LIMIT 200",
            (int(aid),))]
        return d
    finally:
        conn.close()


def update_alerts(ids, actor, status=None, owner=None, case_id=None, note=None):
    """Bulk triage. Returns the number of alerts changed."""
    ids = [int(i) for i in ids or []][:1000]
    if status is not None and status not in STATUSES:
        raise ValueError("unknown status")
    if not ids:
        return 0
    conn = connect()
    n = 0
    try:
        with _lock:
            now = _now()
            for aid in ids:
                r = conn.execute("SELECT status, owner, case_id, acked FROM alerts WHERE id=?", (aid,)).fetchone()
                if not r:
                    continue
                sets, params = ["updated=?"], [now]
                if status and status != r["status"]:
                    sets.append("status=?")
                    params.append(status)
                    _log(conn, "alert", aid, actor, "status", f"{r['status']} -> {status}")
                    if status not in OPEN:
                        sets.append("closed=?")
                        params.append(now)
                    else:
                        sets.append("closed=NULL")
                if owner is not None and owner != r["owner"]:
                    sets.append("owner=?")
                    params.append(str(owner)[:80])
                    _log(conn, "alert", aid, actor, "owner", f"assigned to {owner or '(nobody)'}")
                if case_id is not None and (case_id or None) != r["case_id"]:
                    sets.append("case_id=?")
                    params.append(int(case_id) if case_id else None)
                    _log(conn, "alert", aid, actor, "case", f"linked to case #{case_id}" if case_id else "unlinked")
                if note:
                    _log(conn, "alert", aid, actor, "note", note)
                if not r["acked"] and (status or owner or note):
                    sets.append("acked=?")
                    params.append(now)
                conn.execute(f"UPDATE alerts SET {', '.join(sets)} WHERE id=?", params + [aid])
                n += 1
            conn.commit()
    finally:
        conn.close()
    config_store.audit(actor, "soc", "alerts_update", f"{n} alerts",
                       detail=json.dumps({"status": status, "owner": owner, "case": case_id})[:300])
    return n


# ------------------------------------------------------------------ cases

def create_case(title, actor, severity="medium", owner="", description="", alert_ids=()):
    conn = connect()
    try:
        with _lock:
            now = _now()
            cl = [{"text": t, "done": False} for t in DEFAULT_CHECKLIST]
            cur = conn.execute("INSERT INTO cases(created, updated, title, severity, status, owner, description, "
                               "checklist) VALUES (?,?,?,?, 'open', ?,?,?)",
                               (now, now, str(title or "Untitled case")[:200], _sev(severity), str(owner or "")[:80],
                                str(description or "")[:4000], json.dumps(cl)))
            cid = cur.lastrowid
            _log(conn, "case", cid, actor, "created", f"case opened by {actor}")
            conn.commit()
    finally:
        conn.close()
    if alert_ids:
        update_alerts(alert_ids, actor, status="in_progress", case_id=cid)
    config_store.audit(actor, "soc", "case_create", f"#{cid}", detail=str(title)[:200])
    return cid


def list_cases(status=None):
    conn = connect()
    try:
        cond, params = "", []
        if status == "open":
            cond = " WHERE status != 'closed'"
        elif status in CASE_STATUSES:
            cond, params = " WHERE status=?", [status]
        rows = conn.execute(
            f"SELECT c.*, (SELECT COUNT(*) FROM alerts a WHERE a.case_id=c.id) AS alerts FROM cases c{cond} "
            f"ORDER BY CASE status WHEN 'closed' THEN 1 ELSE 0 END, id DESC LIMIT 500", params).fetchall()
        return [_row(r) for r in rows]
    finally:
        conn.close()


def get_case(cid):
    conn = connect()
    try:
        r = conn.execute("SELECT * FROM cases WHERE id=?", (int(cid),)).fetchone()
        if not r:
            return None
        d = _row(r)
        d["alerts"] = [_row(x) for x in conn.execute(
            "SELECT id, title, severity, status, rule, source, technique, entities, count, created FROM alerts "
            "WHERE case_id=? ORDER BY id DESC LIMIT 500", (int(cid),))]
        d["activity"] = [dict(x) for x in conn.execute(
            "SELECT ts, actor, kind, text FROM activity WHERE obj='case' AND obj_id=? ORDER BY id DESC LIMIT 300",
            (int(cid),))]
        return d
    finally:
        conn.close()


def update_case(cid, actor, status=None, owner=None, severity=None, title=None, note=None, checklist=None,
                closure=None, close_alerts=None):
    if status is not None and status not in CASE_STATUSES:
        raise ValueError("unknown case status")
    conn = connect()
    try:
        with _lock:
            r = conn.execute("SELECT * FROM cases WHERE id=?", (int(cid),)).fetchone()
            if not r:
                return False
            now = _now()
            sets, params = ["updated=?"], [now]
            if status and status != r["status"]:
                if status == "closed" and not (closure or r["closure"]):
                    raise ValueError("write a closure note before closing the case")
                sets.append("status=?")
                params.append(status)
                sets.append("closed=?")
                params.append(now if status == "closed" else None)
                _log(conn, "case", cid, actor, "status", f"{r['status']} -> {status}")
            if owner is not None and owner != r["owner"]:
                sets.append("owner=?")
                params.append(str(owner)[:80])
                _log(conn, "case", cid, actor, "owner", f"assigned to {owner or '(nobody)'}")
            if severity is not None:
                sets.append("severity=?")
                params.append(_sev(severity))
            if title:
                sets.append("title=?")
                params.append(str(title)[:200])
            if checklist is not None:
                cl = [{"text": str(i.get("text", ""))[:300], "done": bool(i.get("done"))}
                      for i in checklist if isinstance(i, dict) and i.get("text")][:50]
                sets.append("checklist=?")
                params.append(json.dumps(cl))
                _log(conn, "case", cid, actor, "checklist",
                     f"{sum(1 for i in cl if i['done'])}/{len(cl)} steps done")
            if closure:
                sets.append("closure=?")
                params.append(str(closure)[:4000])
                _log(conn, "case", cid, actor, "closure", closure)
            if note:
                _log(conn, "case", cid, actor, "note", note)
            if not r["acked"] and (status or owner or note or checklist is not None):
                sets.append("acked=?")
                params.append(now)
            conn.execute(f"UPDATE cases SET {', '.join(sets)} WHERE id=?", params + [int(cid)])
            conn.commit()
            ids = [x[0] for x in conn.execute("SELECT id FROM alerts WHERE case_id=? AND status IN ('new','in_progress')",
                                              (int(cid),))] if status == "closed" and close_alerts else []
    finally:
        conn.close()
    if ids:
        update_alerts(ids, actor, status=close_alerts if close_alerts in STATUSES else "closed",
                      note=f"closed with case #{cid}")
    config_store.audit(actor, "soc", "case_update", f"#{cid}", detail=json.dumps({"status": status, "owner": owner}))
    return True


# ------------------------------------------------------------------ KPIs for the dashboard

def _avg_minutes(pairs):
    vals = []
    for a, b in pairs:
        ta, tb = _parse(a), _parse(b)
        if ta and tb and tb >= ta:
            vals.append((tb - ta).total_seconds() / 60)
    return round(sum(vals) / len(vals), 1) if vals else None


def stats(days=14):
    conn = connect()
    try:
        by_status = dict(conn.execute("SELECT status, COUNT(*) FROM alerts GROUP BY status").fetchall())
        open_sev = dict(conn.execute("SELECT severity, COUNT(*) FROM alerts WHERE status IN ('new','in_progress') "
                                     "GROUP BY severity").fetchall())
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        new_today = conn.execute("SELECT COUNT(*) FROM alerts WHERE substr(created,1,10)=?", (today,)).fetchone()[0]
        start = (datetime.now(timezone.utc) - timedelta(days=days - 1)).strftime("%Y-%m-%d")
        per_day = {}
        for d, sev, c in conn.execute("SELECT substr(created,1,10) d, severity, COUNT(*) FROM alerts WHERE "
                                      "substr(created,1,10) >= ? GROUP BY d, severity", (start,)):
            per_day.setdefault(d, {})[sev] = c
        series = []
        for i in range(days):
            d = (datetime.now(timezone.utc) - timedelta(days=days - 1 - i)).strftime("%Y-%m-%d")
            series.append({"day": d, **{s: per_day.get(d, {}).get(s, 0) for s in SEVERITIES}})
        techs = conn.execute("SELECT technique, COUNT(*) c FROM alerts WHERE technique != '' AND technique IS NOT NULL "
                             "GROUP BY technique ORDER BY c DESC LIMIT 10").fetchall()
        sources = dict(conn.execute("SELECT source, COUNT(*) FROM alerts WHERE status IN ('new','in_progress') "
                                    "GROUP BY source").fetchall())
        ent = Counter()
        for (e,) in conn.execute("SELECT entities FROM alerts WHERE status IN ('new','in_progress') ORDER BY id DESC "
                                 "LIMIT 2000"):
            try:
                e = json.loads(e or "{}")
            except ValueError:
                continue
            for k, label in (("users", "user"), ("hosts", "host"), ("ips", "ip")):
                for v in e.get(k, [])[:5]:
                    ent[(label, v)] += 1
        mtta = _avg_minutes(conn.execute("SELECT created, acked FROM alerts WHERE acked IS NOT NULL "
                                         "ORDER BY id DESC LIMIT 2000").fetchall())
        mttr = _avg_minutes(conn.execute("SELECT created, closed FROM alerts WHERE closed IS NOT NULL "
                                         "ORDER BY id DESC LIMIT 2000").fetchall())
        cases_open = conn.execute("SELECT COUNT(*) FROM cases WHERE status != 'closed'").fetchone()[0]
        cases_total = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
        recent = [_row(r) for r in conn.execute(
            "SELECT id, created, title, severity, status, source, technique, owner FROM alerts "
            "WHERE status IN ('new','in_progress') ORDER BY CASE severity WHEN 'critical' THEN 0 WHEN 'high' THEN 1 "
            "WHEN 'medium' THEN 2 ELSE 3 END, id DESC LIMIT 8")]
        imports = [dict(r) for r in conn.execute("SELECT * FROM imports ORDER BY id DESC LIMIT 8")]
        fp = by_status.get("false_positive", 0)
        tp = by_status.get("true_positive", 0)
        return {"by_status": by_status, "open": sum(by_status.get(s, 0) for s in OPEN),
                "open_by_severity": {s: open_sev.get(s, 0) for s in SEVERITIES}, "new_today": new_today,
                "series": series, "top_techniques": [{"technique": t, "count": c} for t, c in techs],
                "open_by_source": sources,
                "top_entities": [{"type": k[0], "value": k[1], "alerts": c} for k, c in ent.most_common(10)],
                "mtta_min": mtta, "mttr_min": mttr, "cases_open": cases_open, "cases_total": cases_total,
                "false_positive_rate": round(fp * 100 / (fp + tp), 1) if fp + tp else None,
                "recent": recent, "imports": imports}
    finally:
        conn.close()


# ------------------------------------------------------------------ ingestion

def _ingest_items(items, source, source_ref, dataset, ts=None):
    new = upd = 0
    conn = connect()
    try:
        for it in items:
            if _sev(it.get("severity")) == "info":
                continue
            tech = (it.get("techniques") or [""])[0] or ""
            tactic = ", ".join(sorted(t for t in it.get("tactics") or [] if t))
            ent = {"users": it.get("users"), "hosts": it.get("hosts"), "ips": it.get("ips")}
            _, created = raise_alert(source, it.get("title") or it.get("ref") or "finding", it.get("title") or "Finding",
                                     it.get("severity"), tech, tactic, ent,
                                     evidence=[f"{source_ref}: {it.get('title')}"], source_ref=source_ref,
                                     dataset=dataset, first_seen=ts, last_seen=ts, conn=conn)
            new += created
            upd += not created
    finally:
        conn.close()
    return {"new": new, "updated": upd}


def from_analysis(result, name=""):
    """Alerts from a finished log analysis."""
    import soc_tools
    ref = f"analysis {result.get('analysis_id') or ''}".strip()
    return _ingest_items(soc_tools.items_from_analysis(result), "analysis", ref, name or ref)


def from_evtx(res, name=""):
    import soc_tools
    ref = f"EVTX case {res.get('case_id') or name}"
    return _ingest_items(soc_tools.items_from_evtx(res), "evtx_case", ref, name)


ENTITY_COLS = (("users", ("user", "any_user", "target_user", "subject_user")),
               ("hosts", ("host", "src_host", "computer")),
               ("ips", ("src_ip", "dst_ip", "ip")), ("domains", ("domain",)), ("processes", ("process",)))


def _entities(rows):
    ent = {}
    for r in rows:
        for k, cols in ENTITY_COLS:
            for c in cols:
                v = r.get(c)
                if v not in (None, "", "-"):
                    ent.setdefault(k, [])
                    if str(v) not in ent[k]:
                        ent[k].append(str(v))
    return ent


def _primary(r):
    for c in ("src_ip", "user", "host", "domain", "dst_ip", "process"):
        if r.get(c) not in (None, "", "-"):
            return f"{c}={r[c]}"
    return ""


def _evidence(r):
    keep = {k: v for k, v in r.items() if v not in (None, "") and k not in ("raw", "_new")}
    s = ", ".join(f"{k}={str(v)[:120]}" for k, v in list(keep.items())[:10])
    return s[:600]


def _raise_from_rows(source, rule, title, severity, technique, rows, total, dataset, conn):
    """One alert per primary entity (src_ip / user / host) so analysts can triage them separately."""
    groups = {}
    for r in rows:
        groups.setdefault(_primary(r), []).append(r)
    new = upd = 0
    keys = list(groups)[:MAX_ALERTS_PER_RULE]
    for i, k in enumerate(keys):
        rs = groups[k]
        extra = sum(len(groups[x]) for x in list(groups)[MAX_ALERTS_PER_RULE:]) if i == len(keys) - 1 else 0
        ts = sorted(str(x.get("ts") or x.get("success_ts") or x.get("first") or "") for x in rs)
        ts = [t for t in ts if t]
        _, created = raise_alert(source, rule, title + (f" - {k}" if k else ""), severity, technique, "",
                                 _entities(rs), evidence=[_evidence(x) for x in rs[:10]],
                                 count=max(1, len(rs) + extra), source_ref=dataset, dataset=dataset,
                                 first_seen=ts[0] if ts else None, last_seen=ts[-1] if ts else None,
                                 key_extra=k or "all", conn=conn)
        new += created
        upd += not created
    if not rows and total:
        _, created = raise_alert(source, rule, title, severity, technique, "", {}, [f"{total} matching events"],
                                 count=total, source_ref=dataset, dataset=dataset, key_extra="all", conn=conn)
        new += created
        upd += not created
    return new, upd


def auto_hunt(first_id, last_id, cfg=None, dataset="", actor="system"):
    """Hunt only the events of one import (ids first_id..last_id): ATT&CK hunt packs, Sigma rules,
    enabled saved hunts and indicator hits. Every hit goes to the alert queue."""
    import hunt
    cfg = cfg or {}
    if not first_id or not last_id or last_id < first_id:
        return {"new": 0, "updated": 0, "rules_hit": 0}
    rng = (int(first_id), int(last_id))
    new = upd = hit = 0
    errors = []
    conn = connect()
    try:
        for p in hunt.PACKS:
            try:
                res = hunt.run_pack(p["id"], id_range=rng)
            except Exception as e:  # noqa: BLE001
                errors.append(f"{p['id']}: {str(e)[:80]}")
                continue
            if not res.get("rows"):
                continue
            hit += 1
            sev = "high" if str(p.get("technique", "")).startswith(HIGH_TECH) else "medium"
            n, u = _raise_from_rows("hunt_pack", p["id"], p["name"], sev, p.get("technique", ""), res["rows"][:500],
                                    res.get("total") or 0, dataset, conn)
            new, upd = new + n, upd + u
        if cfg.get("auto_hunt_sigma", True):
            try:
                import sigma
                rules = sigma.load_rules()
            except Exception as e:  # noqa: BLE001
                rules, _ = [], errors.append(f"sigma: {str(e)[:80]}")
            for r in rules:
                if not r.get("ok"):
                    continue
                try:
                    res = sigma.run_rule(r, limit=200, id_range=rng)
                except Exception as e:  # noqa: BLE001
                    errors.append(f"sigma {r.get('title', '')[:40]}: {str(e)[:80]}")
                    continue
                if not res.get("total"):
                    continue
                hit += 1
                meta = sigma.public(r)
                tech = (meta.get("techniques") or [""])[0]
                n, u = _raise_from_rows("sigma", meta.get("id") or meta.get("title"), meta.get("title", "Sigma rule"),
                                        _sev(meta.get("level")), tech.upper() if tech else "", res["rows"],
                                        res["total"], dataset, conn)
                new, upd = new + n, upd + u
        for h in hunt.list_hunts():
            if not h.get("enabled", 1):
                continue
            try:
                res = hunt.query(h["query"], id_range=rng, limit=200, count_total=False)
            except Exception as e:  # noqa: BLE001
                errors.append(f"hunt {h.get('name', '')[:40]}: {str(e)[:80]}")
                continue
            if not res.get("rows"):
                continue
            hit += 1
            n, u = _raise_from_rows("saved_hunt", h["id"], h.get("name") or "Saved hunt", "medium",
                                    h.get("technique") or "", res["rows"], res.get("total") or 0, dataset, conn)
            new, upd = new + n, upd + u
        # indicator (IoC) matches inside this import
        hconn = hunt.connect()
        try:
            hits = [dict(r) for r in hconn.execute(
                "SELECT h.ioc_type, h.ioc_value, h.source, h.description, COUNT(*) AS n, MIN(h.ts) AS first, "
                "MAX(h.ts) AS last, MAX(e.host) AS host, MAX(e.user) AS user, MAX(e.src_ip) AS src_ip "
                "FROM ioc_hits h LEFT JOIN events e ON e.id=h.event WHERE h.event BETWEEN ? AND ? "
                "GROUP BY h.ioc_type, h.ioc_value LIMIT 500", rng)]
        finally:
            hconn.close()
        for x in hits:
            hit += 1
            ent = {"users": [x["user"]], "hosts": [x["host"]],
                   "ips": [x["ioc_value"]] if x["ioc_type"] == "ip" else [x["src_ip"]],
                   "domains": [x["ioc_value"]] if x["ioc_type"] in ("domain", "url") else []}
            _, created = raise_alert("ioc", f"{x['ioc_type']}:{x['ioc_value']}",
                                     f"Known-bad {x['ioc_type']} {x['ioc_value']} ({x['source'] or 'feed'})", "high",
                                     "", "", ent, [f"{x['n']} events, {x['first']} .. {x['last']}: "
                                                   f"{x['description'] or ''}"[:300]],
                                     count=x["n"], source_ref=dataset, dataset=dataset, first_seen=x["first"],
                                     last_seen=x["last"], key_extra=x["ioc_value"], conn=conn)
            new += created
            upd += not created
        with _lock:
            conn.execute("INSERT INTO imports(ts, dataset, events, first_id, last_id, alerts_new, alerts_updated, "
                         "detail) VALUES (?,?,?,?,?,?,?,?)",
                         (_now(), str(dataset)[:200], rng[1] - rng[0] + 1, rng[0], rng[1], new, upd,
                          json.dumps({"rules_hit": hit, "errors": errors[:10]})))
            conn.execute("DELETE FROM imports WHERE id NOT IN (SELECT id FROM imports ORDER BY id DESC LIMIT 500)")
            conn.commit()
    finally:
        conn.close()
    config_store.audit(actor, "soc", "auto_hunt", str(dataset)[:120],
                       detail=f"{new} new alerts, {upd} updated, {hit} rules hit")
    return {"new": new, "updated": upd, "rules_hit": hit, "errors": errors[:10]}
