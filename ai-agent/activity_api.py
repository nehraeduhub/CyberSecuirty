"""HTTP routes for Endpoint Activity (collector imports and the simplified view of imported logs)."""
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import activity

COLLECTOR = Path(__file__).resolve().parent / "collector"
DIST = {"exe": ("dist/TG-Collect.exe", "application/octet-stream"), "msi": ("dist/TG-Collect.msi", "application/x-msi"),
        "ps1": ("TG-Collect.ps1", "text/plain; charset=utf-8"), "readme": ("dist/README.txt", "text/plain; charset=utf-8")}


def _q(h):
    return {k: v[0] for k, v in parse_qs(urlparse(h.path).query).items()}


def get(h, path):
    q = _q(h)
    try:
        if path == "/api/activity/collections":
            return h._send(200, {"collections": activity.list_collections(), "collector": collector_info()})
        if path == "/api/activity/collection":
            c = activity.get(q.get("id") or "")
            return h._send(200, c) if c else h._send(404, {"error": "no such collection"})
        if path == "/api/activity/report":    # Collected Evidence Report, findings in priority order
            import collection_report
            if q.get("format") == "view":     # structured, for reading inside the portal
                doc = collection_report.build(q.get("id") or "")
                if not doc:
                    return h._send(404, {"error": "no finished collection with this id"})
                return h._send(200, {k: v for k, v in doc.items() if k != "theme"})
            fmt = q.get("format") if q.get("format") in ("html", "md", "pdf") else "html"
            try:
                r = collection_report.render(q.get("id") or "", fmt)
            except RuntimeError as e:          # PDF without reportlab
                return h._send(400, {"error": str(e)})
            if not r:
                return h._send(404, {"error": "no finished collection with this id"})
            body, ctype, fname = r
            inline = q.get("inline") == "1" and fmt in ("md", "pdf")
            if inline and fmt == "md":         # read inside the portal as plain text, never rendered as HTML
                ctype = "text/plain; charset=utf-8"
            import config_store
            config_store.audit(h._actor(), "activity", "report_view" if inline else "report_download", q.get("id") or "", None, {"format": fmt})
            return h._send(200, body, ctype, {"Content-Disposition": f'{"inline" if inline else "attachment"}; filename="{fname}"'})
        if path == "/api/activity/logs":
            days = int(q.get("days") or 0) if str(q.get("days") or "0").isdigit() else 0
            return h._send(200, activity.from_store(q.get("host") or "", days))
        if path == "/api/activity/collector":          # admins only (download exemption in agent._download_ok)
            kind = q.get("file") or "exe"
            if kind not in DIST:
                return h._send(404, {"error": "unknown file"})
            p = COLLECTOR / DIST[kind][0]
            if not p.exists():
                return h._send(404, {"error": "not built yet: run collector/build.sh (Linux) or collector/build.ps1 (Windows)"})
            import config_store
            config_store.audit(h._actor(), "activity", "collector_download", p.name, None, None)
            if kind == "readme":
                return h._send(200, p.read_bytes(), DIST[kind][1])
            return h._send(200, p.read_bytes(), DIST[kind][1], {"Content-Disposition": f'attachment; filename="{p.name}"'})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})


def collector_info():
    out = {}
    for k, (rel, _) in DIST.items():
        p = COLLECTOR / rel
        out[k] = {"name": p.name, "bytes": p.stat().st_size} if p.exists() else None
    sums = COLLECTOR / "dist" / "SHA256SUMS.txt"
    if sums.exists():
        out["sha256"] = {ln.split()[1]: ln.split()[0] for ln in sums.read_text().splitlines() if len(ln.split()) == 2}
    return out


def upload(h):
    """POST /api/upload/collection?name=  (application/octet-stream) -> streamed to disk, imported in the background."""
    import agent
    name = agent.safe_filename(h.headers.get("X-Filename") or _q(h).get("name") or "collection.zip")
    try:
        n = h._length(activity.MAX_UPLOAD)
    except ValueError as e:
        return h._send(413 if "too large" in str(e) else 400, {"error": str(e)})
    if n <= 0:
        return h._send(400, {"error": "empty upload"})
    try:
        return h._send(200, activity.receive(h.rfile, n, name, h._actor(), h.cfg))
    except ValueError as e:
        return h._send(400, {"error": str(e)})


def post(h, path, body):
    try:
        if path == "/api/activity/delete":
            activity.delete(str(body.get("id") or ""), h._actor())
            return h._send(200, {"ok": True})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})
