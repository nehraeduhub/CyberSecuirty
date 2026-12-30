"""Web API for the Threat Hunting page (/#hunt in the main window) and the offline EVTX forensics cases.

Kept out of agent.py so the existing analysis routes stay untouched; agent.py only forwards
/api/hunt/* and /api/forensics/* here (after its own host check, CSRF check and login).
"""
import csv
import io
import json
import os
import re
import secrets
import shutil
import threading
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import config_store
import domain_forensics
import evtx
import history
import hunt
import hunt_agent
import sigma
import trust

CASE_RE = re.compile(r"[a-f0-9]{16}")
BATCH_RE = re.compile(r"[a-f0-9]{16}")
_scheduler = {}
_cases_jobs = {}
_cases_lock = threading.Lock()


def _q(handler):
    return {k: v[0] for k, v in parse_qs(urlparse(handler.path).query).items()}


def _err(handler, e, code=400):
    return handler._send(code, {"error": str(e)})


def start_scheduler(cfg_getter):
    if "s" not in _scheduler:
        _scheduler["s"] = hunt.Scheduler(cfg_getter)
        _scheduler["s"].start()


# ------------------------------------------------------------------ forensic cases (EVTX)

def cases_dir():
    return config_store.DATA_DIR / "evtx_cases"


def _case_dir(cid):
    if not CASE_RE.fullmatch(str(cid or "")):
        raise ValueError("bad case id")
    return cases_dir() / cid


def list_cases():
    out = []
    d = cases_dir()
    for p in sorted(d.glob("*/meta.json"), reverse=True) if d.exists() else []:
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    out.sort(key=lambda m: m.get("created", ""), reverse=True)
    with _cases_lock:
        running = [dict(j) for j in _cases_jobs.values() if j["status"] == "running"]
    return {"cases": out, "running": running}


def load_case(cid):
    p = _case_dir(cid) / "case.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def run_case(files, name, actor, cfg, index=True, move=True):
    """Analyse .evtx files as a forensic case. files: [(path, display)]. Evidence is moved (or copied) into the
    case folder and made read-only before it is read. Returns the case meta."""
    cid = secrets.token_hex(8)
    d = _case_dir(cid)
    (d / "evidence").mkdir(parents=True, mode=0o700)
    os.chmod(cases_dir(), 0o700)
    stored = []
    for src, display in files:
        dest = d / "evidence" / Path(display).name
        n = 1
        while dest.exists():
            dest = d / "evidence" / f"{Path(display).stem}-{n}{Path(display).suffix}"
            n += 1
        if move:
            shutil.move(str(src), dest)
        else:
            shutil.copyfile(src, dest)
        os.chmod(dest, 0o400)                       # evidence is read-only from here on
        stored.append((dest, dest.name))
    ds_name = f"EVTX case: {name}"[:160]
    try:
        inv = trust.Inventory.load()
    except Exception:  # noqa: BLE001
        inv = None
    res = domain_forensics.analyse_files(stored, trust=inv)
    res["case"] = {"id": cid, "name": name, "created": config_store.now_iso(), "actor": actor}
    if index and stored:
        try:
            summary = hunt.import_files([p for p, _ in stored], ds_name, actor, cfg=cfg, kind="evtx_case")
            res["case"]["hunt_dataset"] = summary.get("dataset")
            res["case"]["hunt_events"] = summary.get("events")
        except Exception as e:  # noqa: BLE001 - indexing is optional
            res["case"]["hunt_error"] = str(e)[:200]
    if cfg.get("alert_queue_enabled", True):
        try:
            import soc
            res["case"]["alerts"] = soc.from_evtx(res, ds_name)
        except Exception as e:  # noqa: BLE001 - the queue never breaks a case
            res["case"]["alerts_error"] = str(e)[:200]
    config_store.save_json(d / "case.json", res)
    (d / "report.md").write_text(domain_forensics.markdown(res, name), encoding="utf-8")
    os.chmod(d / "report.md", 0o600)
    meta = {"id": cid, "name": name, "created": res["case"]["created"], "actor": actor,
            "verdict": res["verdict"]["level"], "findings": len(res["findings"]), "events": res["stats"]["events"],
            "first": res["stats"]["first"], "last": res["stats"]["last"],
            "files": [{"name": f["name"], "bytes": f["bytes"], "sha256": f["sha256_before"]} for f in res["files"]],
            "computers": list(res["stats"]["computers"])[:10]}
    config_store.save_json(d / "meta.json", meta)
    config_store.audit(actor, "forensics", "evtx_case", name, detail=f"{len(stored)} files, verdict {meta['verdict']}")
    return meta


def delete_case(cid, actor):
    d = _case_dir(cid)
    if not d.exists():
        return False
    for p in d.rglob("*"):
        try:
            os.chmod(p, 0o700 if p.is_dir() else 0o600)
        except OSError:
            pass
    shutil.rmtree(d, ignore_errors=True)
    config_store.audit(actor, "forensics", "delete_case", cid)
    return True


def _start_case_job(files, name, actor, cfg, index, cleanup_dir=None):
    jid = secrets.token_hex(8)
    job = {"id": jid, "status": "running", "name": name, "started": config_store.now_iso(), "case": None, "error": None}
    with _cases_lock:
        _cases_jobs[jid] = job

    def run():
        try:
            job["case"] = run_case(files, name, actor, cfg, index=index)
            job["status"] = "done"
        except Exception as e:  # noqa: BLE001
            job["status"], job["error"] = "error", str(e)[:300]
        finally:
            if cleanup_dir:
                shutil.rmtree(cleanup_dir, ignore_errors=True)

    threading.Thread(target=run, daemon=True, name=f"evtx-case-{jid}").start()
    return job


# ------------------------------------------------------------------ helpers

def _batch_files(batch):
    if not BATCH_RE.fullmatch(str(batch or "")):
        raise ValueError("bad batch id")
    d = config_store.UPLOAD_DIR / batch
    files = sorted(p for p in d.glob("*") if p.is_file()) if d.exists() else []
    if not files:
        raise ValueError("no uploaded files in this batch")
    return d, files


def _csv_safe(v):
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s


def _csv(rows, cols):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(cols)
    for r in rows:
        w.writerow([_csv_safe(r.get(c)) for c in cols])
    return buf.getvalue()


def _settings(cfg):
    return {"retention_days": cfg.get("hunt_retention_days", 0), "max_gb": cfg.get("hunt_max_gb", 0),
            "import_dirs": cfg.get("hunt_import_dirs") or [], "watch_minutes": cfg.get("hunt_watch_minutes", 15),
            "fulltext": cfg.get("hunt_fulltext", True), "retro_on_import": cfg.get("hunt_retro_on_import", True),
            "agent_steps": cfg.get("hunt_agent_steps", hunt_agent.MAX_STEPS)}


# ------------------------------------------------------------------ GET

def get(h, path):
    q = _q(h)
    try:
        if path == "/api/hunt/stats":
            st = hunt.stats()
            st.update(jobs=hunt.jobs(), settings=_settings(h.cfg), help=hunt.QUERY_HELP,
                      fields=[c for c in hunt.COLS if c != "raw"] + list(hunt.PSEUDO))
            return h._send(200, st)
        if path == "/api/hunt/job":
            j = hunt.job(q.get("id", ""))
            return h._send(200, j) if j else h._send(404, {"error": "no such job"})
        if path == "/api/hunt/packs":
            return h._send(200, {"packs": hunt.PACKS})
        if path == "/api/hunt/hunts":
            return h._send(200, {"hunts": hunt.list_hunts()})
        if path == "/api/hunt/event":
            ev = hunt.event(int(q.get("id", "0")))
            return h._send(200, ev) if ev else h._send(404, {"error": "no such event"})
        if path == "/api/hunt/files":
            return h._send(200, {"files": hunt.files(q.get("dataset"))})
        if path == "/api/hunt/ioc-hits":
            return h._send(200, hunt.ioc_hits(int(q.get("limit", "500")), q.get("type") or None))
        if path == "/api/hunt/sigma":
            return h._send(200, {"rules": [sigma.public(r) for r in sigma.load_rules()],
                                 "folder": str(sigma.sigma_dir())})
        if path == "/api/hunt/coverage":
            return h._send(200, sigma.coverage())
        if path == "/api/hunt/export":
            try:
                limit = max(1, min(int(q.get("limit") or hunt.MAX_ROWS), hunt.MAX_ROWS))
            except ValueError:
                limit = hunt.MAX_ROWS
            res = hunt.query(q.get("q", ""), q.get("from") or None, q.get("to") or None, limit=limit, count_total=False)
            cols = [c for c in res["columns"]]
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            config_store.audit(h._actor(), "hunt", "export_csv", q.get("q", "")[:200],
                               detail=f"{len(res['rows'])} rows")
            return h._send(200, "\ufeff" + _csv(res["rows"], cols), "text/csv; charset=utf-8",
                           {"Content-Disposition": f'attachment; filename="hunt-results-{stamp}.csv"',
                            "X-Rows": str(len(res["rows"]))})
        if path == "/api/forensics/cases":
            return h._send(200, list_cases())
        if path == "/api/forensics/case":
            c = load_case(q.get("id", ""))
            return h._send(200, c) if c else h._send(404, {"error": "no such case"})
        if path == "/api/forensics/report":
            cid = q.get("id", "")
            p = _case_dir(cid) / "report.md"
            if not p.exists():
                return h._send(404, {"error": "no such case"})
            return h._send(200, p.read_bytes(), "text/markdown; charset=utf-8",
                           {"Content-Disposition": f'attachment; filename="evtx-case-{cid}.md"'})
        if path == "/api/forensics/job":
            j = _cases_jobs.get(q.get("id", ""))
            return h._send(200, j) if j else h._send(404, {"error": "no such job"})
        if path == "/api/forensics/playbook":
            return h._send(200, domain_forensics.load_playbook())
    except (hunt.HuntError, sigma.SigmaError, ValueError) as e:
        return _err(h, e)
    return h._send(404, {"error": "not found"})


# ------------------------------------------------------------------ POST

def post(h, path, body, chat=None):
    actor = h._actor()
    cfg = h.cfg
    try:
        if path == "/api/hunt/query":
            return h._send(200, hunt.query(str(body.get("q") or ""), body.get("from") or None, body.get("to") or None,
                                           body.get("limit")))
        if path == "/api/hunt/timeline":
            return h._send(200, hunt.timeline(str(body.get("type") or "ip"), str(body.get("value") or ""),
                                              body.get("from") or None, body.get("to") or None))
        if path == "/api/hunt/pack":
            return h._send(200, hunt.run_pack(str(body.get("id") or ""), body.get("from") or None, body.get("to") or None))
        if path == "/api/hunt/import":
            d, files = _batch_files(body.get("batch"))
            name = str(body.get("name") or "") or (files[0].name if len(files) == 1 else f"{len(files)} files")
            job = hunt.start_job([str(p) for p in files], name[:160], actor, cfg,
                                 tz_hours=float(body.get("tz_hours", cfg.get("tz_hours") or 0)),
                                 cleanup=lambda: shutil.rmtree(d, ignore_errors=True))
            return h._send(200, job)
        if path == "/api/hunt/import-history":
            aid = str(body.get("id") or "")
            if not history.valid_id(aid):
                raise ValueError("bad analysis id")
            files = history.log_files(aid)
            if not files:
                raise ValueError("this analysis has no stored log files")
            m = history.meta(aid) or {}
            job = hunt.start_job([str(p) for p, _ in files], f"History: {m.get('name', aid)}"[:160], actor, cfg,
                                 tz_hours=float(cfg.get("tz_hours") or 0), kind="history")
            return h._send(200, job)
        if path == "/api/hunt/job/cancel":
            return h._send(200, {"ok": hunt.cancel_job(str(body.get("id") or ""))})
        if path == "/api/hunt/dataset/delete":
            return h._send(200, {"ok": hunt.delete_dataset(int(body.get("id") or 0), actor)})
        if path == "/api/hunt/retro":
            res = hunt.retro_hunt(0, cfg)
            config_store.audit(actor, "hunt", "retro_hunt", "", detail=f"{res['new']} new hits")
            return h._send(200, res)
        if path == "/api/hunt/hunts/save":
            return h._send(200, {"id": hunt.save_hunt(body, actor)})
        if path == "/api/hunt/hunts/delete":
            return h._send(200, {"ok": hunt.delete_hunt(str(body.get("id") or ""), actor)})
        if path == "/api/hunt/hunts/run":
            return h._send(200, hunt.run_hunt(str(body.get("id") or "")))
        if path == "/api/hunt/sigma/save":
            return h._send(200, sigma.save_rule(str(body.get("text") or ""), actor))
        if path == "/api/hunt/sigma/delete":
            return h._send(200, {"ok": sigma.delete_rule(str(body.get("file") or ""), actor)})
        if path == "/api/hunt/sigma/run":
            if body.get("text"):
                return h._send(200, sigma.run_rule(str(body["text"]), body.get("from"), body.get("to")))
            rule = next((r for r in sigma.load_rules() if r.get("file") == body.get("file")), None)
            if not rule:
                raise ValueError("no such rule")
            return h._send(200, sigma.run_rule(rule, body.get("from"), body.get("to")))
        if path == "/api/hunt/sigma/run-all":
            return h._send(200, {"results": sigma.run_all(body.get("from"), body.get("to"))})
        if path == "/api/hunt/agent":
            return _agent(h, body, chat)
        if path == "/api/forensics/evtx":
            d, files = _batch_files(body.get("batch"))
            bad = [p.name for p in files if not evtx.is_evtx(p)]
            if bad:
                shutil.rmtree(d, ignore_errors=True)
                raise ValueError("not EVTX files: " + ", ".join(bad[:5]) + " (use Import for CSV / text logs)")
            name = str(body.get("name") or "") or ", ".join(p.name for p in files[:3])
            job = _start_case_job([(p, p.name) for p in files], name[:160], actor, cfg,
                                  index=bool(body.get("index", True)), cleanup_dir=d)
            return h._send(200, job)
        if path == "/api/forensics/delete":
            return h._send(200, {"ok": delete_case(str(body.get("id") or ""), actor)})
    except (hunt.HuntError, sigma.SigmaError, ValueError, TypeError) as e:
        return _err(h, e)
    except OSError as e:
        return _err(h, f"file error: {e}", 500)
    return h._send(404, {"error": "not found"})


def _agent(h, body, chat):
    question = str(body.get("question") or "").strip()[:2000]
    if not question:
        return h._send(400, {"error": "ask a hunting question"})
    if chat is None:
        return h._send(503, {"error": "AI model not available"})
    h.send_response(200)
    h.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
    h.send_header("X-Accel-Buffering", "no")
    h._security_headers("application/x-ndjson")
    h.end_headers()

    def emit(e):
        h.wfile.write((json.dumps(e, default=str) + "\n").encode())
        h.wfile.flush()

    try:
        steps = int(h.cfg.get("hunt_agent_steps") or hunt_agent.MAX_STEPS)
        hunt_agent.run(question, chat, emit, max_steps=max(1, min(steps, 15)))
        config_store.audit(h._actor(), "hunt", "ai_hunt", question[:120])
    except (BrokenPipeError, ConnectionResetError):
        pass
    except Exception as e:  # noqa: BLE001 - LLMError and friends: report in the stream
        try:
            emit({"type": "error", "text": str(e)[:300]})
        except OSError:
            pass
    return None
