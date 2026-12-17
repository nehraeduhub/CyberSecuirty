"""HTTP routes of the Case Library (imported case reports -> crime type, attack patterns, indicators)."""
import json
from urllib.parse import parse_qs, quote, urlparse

import case_intel


def _q(h):
    return {k: v[0] for k, v in parse_qs(urlparse(h.path).query).items()}


def _int(v, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def upload(h):
    """POST /api/upload/case  (application/octet-stream, X-Filename header) -> imports one report."""
    import agent
    name = agent.safe_filename(h.headers.get("X-Filename") or _q(h).get("name") or "report.pdf")
    try:
        n = h._length(case_intel.MAX_BYTES)
    except ValueError as e:
        return h._send(413 if "too large" in str(e) else 400, {"error": str(e)})
    if n <= 0:
        return h._send(400, {"error": "empty upload"})
    data = h.rfile.read(n)
    try:
        res = case_intel.import_report(data, name, h._actor(), h.cfg)
    except ValueError as e:
        return h._send(400, {"error": f"{name}: {e}"})
    return h._send(200, res)


def get(h, path):
    q = _q(h)
    try:
        if path == "/api/cases/list":
            return h._send(200, {"cases": case_intel.list_cases(q.get("q") or None, q.get("crime") or None),
                                 "crime_types": list(case_intel.CRIME)})
        if path == "/api/cases/stats":
            return h._send(200, case_intel.stats())
        if path == "/api/cases/get":
            c = case_intel.get(_int(q.get("id")))
            return h._send(200, c) if c else h._send(404, {"error": "no such case"})
        if path == "/api/cases/export":
            c = case_intel.get(_int(q.get("id")))
            if not c:
                return h._send(404, {"error": "no such case"})
            if q.get("format") == "json":
                return h._send(200, json.dumps(c, indent=2, default=str), "application/json",
                               {"Content-Disposition": f'attachment; filename="case-{c["id"]}.json"'})
            return h._send(200, case_intel.markdown(c), "text/markdown; charset=utf-8",
                           {"Content-Disposition": f'attachment; filename="case-{c["id"]}.md"'})
        if path == "/api/cases/file":
            r = case_intel.original(_int(q.get("id")))
            if not r:
                return h._send(404, {"error": "no such file"})
            data, kind, name = r
            ctype = {"pdf": "application/pdf", "html": "application/octet-stream"}.get(kind, "text/plain; charset=utf-8")
            # HTML reports are always downloaded, never rendered inside the portal's origin
            return h._send(200, data, ctype, {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})


def post(h, path, body):
    actor = h._actor()
    cid = _int(body.get("id"))
    try:
        if path == "/api/cases/update":
            ok = case_intel.update(cid, actor, body.get("crime_type"), body.get("severity"), body.get("notes"),
                                   body.get("title"), body.get("hunt_enabled"), body.get("entity_hunt"), h.cfg)
            return h._send(200, {"ok": True}) if ok else h._send(404, {"error": "no such case"})
        if path == "/api/cases/delete":
            return h._send(200, {"ok": True}) if case_intel.delete(cid, actor, h.cfg) else \
                h._send(404, {"error": "no such case"})
        if path == "/api/cases/reanalyse":
            c = case_intel.reanalyse(cid, actor, h.cfg)
            return h._send(200, c) if c else h._send(404, {"error": "no such case"})
        if path == "/api/cases/hunt":
            r = case_intel.hunt_case(cid, h.cfg, actor)
            return h._send(200, r) if r else h._send(404, {"error": "no such case"})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})
