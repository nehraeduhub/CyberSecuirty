"""HTTP routes for the Vulnerability Assessment tab (the Tech Guardians VAPT scanner inside AI Guardians SOC).

  GET  /api/vapt/meta              detected tools, kit readiness, sectors, device types, offline policy
  GET  /api/vapt/jobs              every assessment (newest first), without findings
  GET  /api/vapt/job?id=           one assessment with its live progress log and, when finished, the result
  GET  /api/vapt/report?id=&format=pdf|json[&inline=1]   the branded PDF report or the raw JSON (report download policy)
  POST /api/vapt/scan              start a web / network assessment (VA, or VAPT with the PT scope confirmation)
  POST /api/vapt/config-audit      audit a router / switch / firewall configuration (fully offline)
  POST /api/vapt/delete            remove an assessment (administrators)

Scans run in the background; results are kept in data/vapt/<id>.json. Every start, view, download and delete is
written to the audit log.
"""
import ipaddress
import json
import re
import socket
import threading
import uuid
from datetime import datetime
from urllib.parse import parse_qs, urlparse

import config_store

MAX_CONFIG = 2_000_000          # bytes of configuration text
MAX_PARALLEL = 2                 # assessments running at the same time
ID_RX = re.compile(r"^[a-f0-9]{12}$")
_lock = threading.RLock()
_live = {}                       # id -> ScanResult while the scan runs (progress log)
_sem = threading.BoundedSemaphore(MAX_PARALLEL)
_pdf_lock = threading.Lock()   # the report module keeps its colours in module globals


def _dir():
    d = config_store.DATA_DIR / "vapt"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _path(jid, ext="json"):
    if not ID_RX.match(jid or ""):
        raise ValueError("invalid assessment id")
    return _dir() / f"{jid}.{ext}"


def _load(jid):
    p = _path(jid)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _save(job):
    p = _path(job["id"])
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
    tmp.replace(p)


def _q(h):
    return {k: v[0] for k, v in parse_qs(urlparse(h.path).query).items()}


def _summary(job):
    r = job.get("result") or {}
    return {k: job.get(k) for k in ("id", "kind", "mode", "target", "status", "created", "finished", "actor",
                                    "client", "assessor", "ref", "sector", "device_type", "error")} | {
        "risk_rating": r.get("risk_rating"), "risk_score": r.get("risk_score"),
        "security_grade": r.get("security_grade"), "severity_counts": r.get("severity_counts"),
        "url": r.get("normalized_url")}


def list_jobs():
    out = []
    for p in _dir().glob("*.json"):
        try:
            out.append(_summary(json.loads(p.read_text(encoding="utf-8"))))
        except (OSError, ValueError):
            continue
    return sorted(out, key=lambda j: j.get("created") or "", reverse=True)


# ------------------------------------------------------------------ policy
def _public_allowed(cfg):
    return not cfg.get("offline_mode", True) or bool(cfg.get("vapt_public_targets", True))


def _private_host(host):
    try:
        addrs = [ipaddress.ip_address(host.strip("[]"))]
    except ValueError:
        try:
            addrs = [ipaddress.ip_address(i[4][0].split("%")[0]) for i in socket.getaddrinfo(host, None)]
        except (OSError, ValueError):
            return None                 # does not resolve
    return all(a.is_private or a.is_loopback for a in addrs)


def policy(cfg):
    if not cfg.get("offline_mode", True):
        return {"public_targets": True, "note": "Offline mode is off: any target you are authorised to test can be scanned."}
    if cfg.get("vapt_public_targets", True):
        return {"public_targets": True,
                "note": "Offline mode is on. Exception: the Vulnerability Assessment scanner connects to the target you "
                        "enter (and nothing else). LAN targets never leave your network; public targets need outbound access."}
    return {"public_targets": False,
            "note": "Offline mode is on and public targets are disabled (Settings): only machines on this computer or "
                    "your local network can be scanned. Configuration audits always work offline."}


def meta(cfg):
    from vapt.scanner.checks.external_tools import available_tools
    from vapt.scanner.config_audit import DEVICE_TYPES
    from vapt.scanner.kit import check_kit
    from vapt.scanner.pt_recommendations import SECTORS
    try:
        import reportlab  # noqa: F401
        pdf = True
    except ImportError:
        pdf = False
    try:
        import dns.resolver  # noqa: F401
        dns_lib = "dnspython"
    except ImportError:
        dns_lib = "built-in"
    from vapt.tools import registry as tool_registry
    rows = tool_registry.readiness()
    toolkit = {"tools": rows,
               "installed": sum(1 for r in rows if r["installed"]),
               "total": len(rows),
               "missing_runnable": tool_registry.missing(active_only=True)}
    return {"tools": available_tools(), "kit": check_kit(), "sectors": SECTORS, "device_types": DEVICE_TYPES,
            "pdf": pdf, "dns": dns_lib, "policy": policy(cfg), "max_parallel": MAX_PARALLEL,
            "running": len(_live), "toolkit": toolkit}


# ------------------------------------------------------------------ jobs
def _txt(body, key, n=120):
    v = body.get(key)
    return re.sub(r"[\x00-\x1f]", " ", v).strip()[:n] if isinstance(v, str) else ""


def start_scan(h, body):
    from vapt.scanner.engine import normalize_target
    from vapt.scanner.pt_recommendations import SECTORS
    if body.get("authorised") is not True:
        raise ValueError("Confirm that you have written authorisation to assess this target.")
    raw = _txt(body, "target", 300)
    if not raw:
        raise ValueError("Enter a website or host to assess.")
    url = normalize_target(raw)
    host = urlparse(url).hostname or ""
    mode = "vapt" if body.get("mode") == "vapt" else "va"
    if mode == "vapt" and body.get("pt_scope") is not True:
        raise ValueError("VAPT mode needs the penetration-test scope confirmation (written permission for active testing).")
    private = _private_host(host)
    if private is None:
        raise ValueError(f"{host} does not resolve from this machine.")
    if not private and not _public_allowed(h.cfg):
        raise ValueError(f"{host} is on the internet. Offline mode allows only machines on this computer or your local "
                         "network; an administrator can allow public targets in Settings.")
    sector = body.get("sector") if body.get("sector") in SECTORS else "generic"
    job = {"id": uuid.uuid4().hex[:12], "kind": "scan", "mode": mode, "target": raw, "url": url, "status": "queued",
           "created": datetime.now().isoformat(timespec="seconds"), "actor": h._actor(), "sector": sector,
           "client": _txt(body, "client"), "assessor": _txt(body, "assessor"), "ref": _txt(body, "ref", 60),
           "lan": bool(private),
           "options": {"use_external": body.get("use_external", True) is not False,
                       "active_tools": body.get("active_tools", True) is not False,
                       "port_scan": body.get("port_scan", True) is not False,
                       "deep_dns": body.get("deep_dns", True) is not False},
           "log": []}
    _save(job)
    config_store.audit(h._actor(), "vapt", "scan_start", job["id"], None,
                       {"target": raw, "mode": mode, "sector": sector, "lan": bool(private), **job["options"]})
    threading.Thread(target=_run, args=(job, bool(h.cfg.get("offline_mode", True))), daemon=True,
                     name=f"vapt-{job['id']}").start()
    return job


def start_config(h, body):
    from vapt.scanner.config_audit import DEVICE_TYPES, clean_params
    if body.get("authorised") is not True:
        raise ValueError("Confirm that this is a configuration you are authorised to review.")
    text = body.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Choose a configuration file (or paste the configuration).")
    if len(text.encode("utf-8", "replace")) > MAX_CONFIG:
        raise ValueError("The configuration is larger than 2 MB.")
    import agent
    name = agent.safe_filename(_txt(body, "filename", 80) or "config.txt")[:60]
    dtype = body.get("device_type") if body.get("device_type") in DEVICE_TYPES else "auto"
    fix = {k: _txt(body, k, 120) for k in ("mgmt_net", "syslog", "ntp") if _txt(body, k, 120)}
    clean_params(fix)                                    # raises ValueError with a readable message
    job = {"id": uuid.uuid4().hex[:12], "kind": "config", "mode": "config", "target": name, "status": "queued",
           "created": datetime.now().isoformat(timespec="seconds"), "actor": h._actor(), "device_type": dtype, "fix_params": fix,
           "client": _txt(body, "client"), "assessor": _txt(body, "assessor"), "ref": _txt(body, "ref", 60),
           "lan": True, "log": []}
    _save(job)
    config_store.audit(h._actor(), "vapt", "config_audit", job["id"], None, {"file": name, "device_type": dtype})
    threading.Thread(target=_run, args=(job, True, text), daemon=True, name=f"vapt-{job['id']}").start()
    return job


def start_toolscan(h, body):
    """Run selected toolkit tools against an authorised scope (requirement #1-5)."""
    from vapt.tools import authorization as authz
    from vapt.tools import registry as tool_registry
    try:
        auth = authz.build(body)                       # raises until scope + written-auth present
    except authz.AuthorizationError as e:
        raise ValueError(str(e)) from e
    # honour the same public-target policy as a normal scan, per host
    if not _public_allowed(h.cfg):
        for t in auth["scope"]:
            if not authz.is_private(t["host"]):
                priv = _private_host(t["host"])
                if not priv:
                    raise ValueError(f"{t['host']} is a public target. Offline mode allows only LAN/local targets; "
                                     "an administrator can allow public targets in Settings.")
    keys = [k for k in (body.get("keys") or []) if tool_registry.by_key(k)]
    cats = [c for c in (body.get("categories") or []) if isinstance(c, str)]
    selection = {"keys": keys} if keys else {"categories": cats}
    job = {"id": uuid.uuid4().hex[:12], "kind": "toolscan", "mode": "vapt",
           "target": ", ".join(auth["hosts"])[:120], "status": "queued",
           "created": datetime.now().isoformat(timespec="seconds"), "actor": h._actor(),
           "client": auth["client"], "assessor": auth["assessor"], "ref": auth["reference"],
           "authorization": authz.audit_record(auth), "selection": selection,
           "scope": [t["raw"] for t in auth["scope"]], "lan": all(authz.is_private(t["host"]) for t in auth["scope"]),
           "log": []}
    _save(job)
    config_store.audit(h._actor(), "vapt", "toolscan_start", job["id"], None,
                       {"authorization": authz.audit_record(auth), "selection": selection})
    threading.Thread(target=_run, args=(job, bool(job["lan"])), kwargs={"auth": auth},
                     daemon=True, name=f"vapt-{job['id']}").start()
    return job


def _run(job, offline, config_text=None, auth=None):
    from vapt.scanner.models import ScanResult
    live = ScanResult(target=job["target"], normalized_url=job.get("url") or job["target"])
    with _lock:
        _live[job["id"]] = live
    with _sem:
        try:
            job["status"] = "running"
            job["started"] = datetime.now().isoformat(timespec="seconds")
            _save(job)
            if job["kind"] == "toolscan":
                from vapt.tools import runner
                live.meta["mode"] = "Toolkit assessment"
                live.mark_check("Authorised toolkit scan")
                live.log(f"Toolkit scan of {job['target']} (authorised by {job.get('assessor')}, ref {job.get('ref')})")
                res = runner.run_toolscan(job, auth, job.get("selection", {}), log=live.log)
                for f in res["findings"]:
                    live.add(f)
                live.meta["toolkit"] = {"ran": res["ran"], "skipped": res["skipped"],
                                        "advisory": res["advisory"], "authorization": job.get("authorization")}
                for note in res["skipped"]:
                    live.log(f"Skipped {note.get('name', note.get('key'))}: {note.get('reason')}")
                live.errors.extend(res["errors"])
                result = live
                result.finished_at = datetime.now().isoformat()
            elif job["kind"] == "config":
                from vapt.scanner.config_audit import audit_config
                live.log(f"Auditing configuration {job['target']}")
                result = audit_config(config_text, job["target"], job.get("device_type", "auto"), job.get("fix_params"))
                result.tool_log = live.tool_log + result.tool_log
            else:
                from vapt.scanner.engine import run_scan
                o = job["options"]
                result = run_scan(job["target"], use_external_tools=o["use_external"],
                                  enable_active_tools=o["active_tools"], port_scan=o["port_scan"],
                                  deep_dns=o["deep_dns"], pt_enabled=job["mode"] == "vapt",
                                  pt_scope_authorized=job["mode"] == "vapt", sector=job.get("sector", "generic"),
                                  result=live, offline=offline or bool(job.get("lan")))
            job["result"] = result.to_dict()
            job["log"] = result.tool_log
            job["status"] = "done"
        except Exception as e:  # noqa: BLE001 - shown to the analyst, the portal keeps running
            job["status"] = "error"
            job["error"] = f"{e.__class__.__name__}: {e}"[:500]
            job["log"] = live.tool_log
        finally:
            job["finished"] = datetime.now().isoformat(timespec="seconds")
            _save(job)
            with _lock:
                _live.pop(job["id"], None)


def get_job(jid):
    job = _load(jid)
    if not job:
        return None
    live = _live.get(jid)
    if live is not None and job.get("status") in ("queued", "running"):
        job["log"] = list(live.tool_log)
        job["findings_so_far"] = len(live.findings)
        job["checks_run"] = list(live.checks_run)
    return job


def build_pdf(job):
    p = _path(job["id"], "pdf")
    if p.exists() and p.stat().st_mtime >= _path(job["id"]).stat().st_mtime:
        return p.read_bytes()
    try:
        from vapt.report.pdf_generator import build_report
    except ImportError as e:
        raise RuntimeError("PDF reports need reportlab: pip install reportlab") from e
    with _pdf_lock:
        build_report(job["result"], str(p), client_name=job.get("client", ""), assessor=job.get("assessor", ""),
                     engagement_ref=job.get("ref", ""))
    return p.read_bytes()


def _fname(job, ext):
    safe = re.sub(r"[^A-Za-z0-9]+", "_", (job.get("result") or {}).get("normalized_url") or job["target"])[:40].strip("_")
    label = "CONFIG" if job["kind"] == "config" else job["mode"].upper()
    stamp = (job.get("finished") or job["created"]).replace(":", "").replace("-", "").replace("T", "-")[:13]
    return f"VA_{label}_{safe}_{stamp}.{ext}"


# ------------------------------------------------------------------ routes
def get(h, path):
    q = _q(h)
    try:
        if path == "/api/vapt/meta":
            return h._send(200, meta(h.cfg))
        if path == "/api/vapt/tools":
            from vapt.tools import registry as tool_registry
            rows = tool_registry.readiness()
            return h._send(200, {"tools": rows, "installed": sum(1 for r in rows if r["installed"]),
                                 "total": len(rows), "modes": list(tool_registry.MODES),
                                 "runnable_modes": list(tool_registry.RUNNABLE_MODES)})
        if path == "/api/vapt/jobs":
            return h._send(200, {"jobs": list_jobs(), "running": len(_live)})
        if path == "/api/vapt/job":
            job = get_job(q.get("id") or "")
            if not job:
                return h._send(404, {"error": "no such assessment"})
            if job.get("status") == "done" and q.get("seen") != "1":
                config_store.audit(h._actor(), "vapt", "report_view", job["id"], None, {"target": job["target"]})
            return h._send(200, job)
        if path == "/api/vapt/report":
            job = _load(q.get("id") or "")
            if not job or job.get("status") != "done":
                return h._send(404, {"error": "no finished assessment with this id"})
            fmt = q.get("format") if q.get("format") in ("json", "html", "pdf") else "pdf"
            inline = q.get("inline") == "1"
            if fmt == "json":
                body = json.dumps({k: job.get(k) for k in ("id", "kind", "mode", "target", "client", "assessor", "ref",
                                                           "sector", "created", "finished", "authorization", "scope", "result")},
                                  indent=2, ensure_ascii=False).encode()
                ctype = "application/json; charset=utf-8"
            elif fmt == "html":
                from vapt.report.html_generator import build_html
                body = build_html(job).encode("utf-8")
                ctype = "text/html; charset=utf-8"
            else:
                try:
                    body = build_pdf(job)
                except RuntimeError as e:
                    return h._send(400, {"error": str(e)})
                ctype = "application/pdf"
            config_store.audit(h._actor(), "vapt", "report_view" if inline else "report_download", job["id"], None,
                               {"format": fmt})
            return h._send(200, body, ctype,
                           {"Content-Disposition": f'{"inline" if inline else "attachment"}; filename="{_fname(job, fmt)}"'})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})


def post(h, path, body):
    try:
        if path == "/api/vapt/scan":
            return h._send(200, _summary(start_scan(h, body)))
        if path == "/api/vapt/toolscan":
            return h._send(200, _summary(start_toolscan(h, body)))
        if path == "/api/vapt/config-audit":
            return h._send(200, _summary(start_config(h, body)))
        if path == "/api/vapt/delete":
            jid = body.get("id") or ""
            job = _load(jid)
            if not job:
                return h._send(404, {"error": "no such assessment"})
            if job.get("status") in ("queued", "running"):
                return h._send(409, {"error": "this assessment is still running"})
            for ext in ("json", "pdf"):
                p = _path(jid, ext)
                if p.exists():
                    p.unlink()
            config_store.audit(h._actor(), "vapt", "delete", jid, None, {"target": job.get("target")})
            return h._send(200, {"ok": True})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})


def recover():
    """At start-up, mark assessments that were running when the portal stopped."""
    for p in _dir().glob("*.json"):
        try:
            job = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if job.get("status") in ("queued", "running"):
            job.update(status="error", error="The portal stopped while this assessment was running; start it again.",
                       finished=datetime.now().isoformat(timespec="seconds"))
            _save(job)

