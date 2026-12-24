"""HTTP routes of the Case Library (imported case reports -> crime type, attack patterns, indicators)."""
import json
import re
from datetime import datetime
from urllib.parse import parse_qs, quote, urlparse

import case_intel
import config_store
from pathlib import Path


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


# ====================================================================== Case Builder (evidence -> case study + forensic report)

def builder_upload(h):
    """POST /api/upload/builder?id=&name=  (application/octet-stream) -> one evidence file, streamed to disk."""
    import agent
    import case_builder
    q = _q(h)
    name = agent.safe_filename(h.headers.get("X-Filename") or q.get("name") or "evidence.bin")
    limit = int(h.cfg.get("builder_max_upload_mb", 8192)) * 1024 * 1024
    try:
        n = h._length(limit)
    except ValueError as e:
        return h._send(413 if "too large" in str(e) else 400, {"error": str(e)})
    if n <= 0:
        return h._send(400, {"error": "empty upload"})
    try:
        return h._send(200, case_builder.add_evidence(_int(q.get("id")), name, h.rfile, n, limit))
    except LookupError as e:
        return h._send(404, {"error": str(e)})
    except ValueError as e:
        return h._send(400, {"error": f"{name}: {e}"})


def builder_get(h, path):
    import case_builder
    import compromise_guide
    import ocr
    q = _q(h)
    if path == "/api/builder/list":
        return h._send(200, {"builds": case_builder.list_builds(), "ocr": ocr.status(h.cfg),
                             "stages": [{"key": k, "name": v} for k, v in case_builder.STAGES]})
    if path == "/api/builder/get":
        b = case_builder.get(_int(q.get("id")), _int(q.get("since")))
        if b and not h.can("evidence"):          # uploaded evidence: administrators only
            b["evidence_count"] = len(b.get("evidence") or [])
            b["evidence"] = []
        return h._send(200, b) if b else h._send(404, {"error": "no such build"})
    kind = "email" if q.get("kind") == "email" else "system"
    if path == "/api/builder/guide":
        return h._send(200, compromise_guide.guide(kind))
    if path == "/api/builder/guide.md":
        return h._send(200, compromise_guide.markdown(kind).encode(), "text/markdown; charset=utf-8",
                       {"Content-Disposition": f"attachment; filename={kind}-collection-guide.md"})
    if path == "/api/builder/register":
        reg = case_builder.register(q.get("q") or "", q.get("kind") or "", q.get("status") or "", q.get("year") or "")
        fmt = q.get("format") or "json"
        day = datetime.now().strftime("%Y%m%d")
        if fmt == "csv":
            return h._send(200, case_builder.register_csv(reg).encode("utf-8-sig"), "text/csv; charset=utf-8",
                           {"Content-Disposition": f"attachment; filename=case-register-{day}.csv"})
        if fmt in ("html", "pdf"):
            import case_docs
            doc = case_docs.register_doc(reg)
            if fmt == "pdf":
                try:
                    body = case_docs.to_pdf(doc)
                except RuntimeError as e:
                    return h._send(400, {"error": str(e)})
                return h._send(200, body, "application/pdf",
                               {"Content-Disposition": f"{'inline' if q.get('inline') == '1' else 'attachment'}; filename=case-register-{day}.pdf"})
            return h._send(200, case_docs.to_html(doc).encode(), "application/octet-stream",
                           {"Content-Disposition": f"attachment; filename=case-register-{day}.html"})
        return h._send(200, reg)
    if path == "/api/builder/evidence":            # administrators only (privilege "evidence")
        bid = _int(q.get("id"))
        if not case_builder.get(bid):
            return h._send(404, {"error": "no such build"})
        files = []
        for p in case_builder.evidence_files(bid):
            files.append({"name": p.name, "bytes": p.stat().st_size, "sha256": case_builder._sha256(p),
                          "view": _evidence_kind(p.name)})
        config_store.audit(h._actor(), "builder", "evidence_list", f"build {bid}", None, None)
        return h._send(200, {"id": bid, "files": files})
    if path == "/api/builder/evidence/view":
        bid, name = _int(q.get("id")), Path(q.get("name") or "").name
        fp = next((p for p in case_builder.evidence_files(bid) if p.name == name), None)
        if not fp:
            return h._send(404, {"error": "no such file"})
        kind = _evidence_kind(name)
        config_store.audit(h._actor(), "builder", "evidence_view", f"build {bid}: {name}", None, None)
        if kind in ("pdf", "image") and fp.stat().st_size <= 64 * 1024 * 1024:
            ctype = "application/pdf" if kind == "pdf" else {".png": "image/png", ".gif": "image/gif", ".webp": "image/webp",
                                                              ".bmp": "image/bmp"}.get(fp.suffix.lower(), "image/jpeg")
            return h._send(200, fp.read_bytes(), ctype, {"Content-Disposition": f"inline; filename*=UTF-8''{quote(name)}"})
        with open(fp, "rb") as fh:
            head = fh.read(400_000)
        if kind == "text" or b"\x00" not in head[:4000]:
            text = head.decode("utf-8", errors="replace")
        else:
            try:
                import report_digest
                text = report_digest.read(fp.read_bytes() if fp.stat().st_size < 50 * 1024 * 1024 else head, name, h.cfg)["text"][:400_000]
            except Exception:  # noqa: BLE001 - binary evidence (EVTX, images of disks, archives): metadata only
                text = ""
        return h._send(200, {"name": name, "bytes": fp.stat().st_size, "text": text,
                             "note": "" if text else "Binary evidence (for example EVTX, an archive or a disk image): "
                                                     "it is kept on the server and was analysed by the build; there is no text preview."})
    if path == "/api/builder/file":
        bid, doc, fmt = _int(q.get("id")), q.get("doc") or "", q.get("format") or "html"
        p = case_builder.output(bid, doc, fmt)
        if not p:
            return h._send(404, {"error": "not available"})
        b = case_builder.get(bid) or {}
        stem = re.sub(r"[^\w.-]+", "_", (b.get("title") or f"build-{bid}"))[:80]
        ctype = {"pdf": "application/pdf", "md": "text/markdown; charset=utf-8", "json": "application/json",
                 "html": "application/octet-stream"}[fmt]
        disp = "inline" if fmt in ("pdf", "md", "json") and q.get("inline") == "1" else "attachment"
        if disp == "inline" and fmt == "md":     # read in the browser as plain text (never rendered as HTML)
            ctype = "text/plain; charset=utf-8"
        # generated HTML is downloaded, never rendered inside the portal's origin
        return h._send(200, p.read_bytes(), ctype, {"Content-Disposition": f"{disp}; filename*=UTF-8''{quote(f'{stem}_{doc}.{fmt}')}"})
    return h._send(404, {"error": "not found"})


def _evidence_kind(name):
    low = name.lower()
    if low.endswith(".pdf"):
        return "pdf"
    if low.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp")):
        return "image"
    if low.endswith((".txt", ".log", ".csv", ".json", ".xml", ".md", ".eml", ".ini", ".cfg", ".conf", ".tsv", ".html", ".htm")):
        return "text"
    return "other"


def builder_post(h, path, body):
    import case_builder
    actor = h._actor()
    bid = _int(body.get("id"))
    try:
        if path == "/api/builder/create":
            return h._send(200, case_builder.create(body.get("title"), body.get("ref"), body.get("system"), body.get("notes"),
                                                    body.get("use_ai", True) is not False, actor,
                                                    "email" if body.get("kind") == "email" else "system"))
        if path == "/api/builder/start":
            return h._send(200, case_builder.start(bid, h.cfg, actor))
        if path == "/api/builder/cancel":
            return h._send(200, {"ok": case_builder.cancel(bid, actor)})
        if path == "/api/builder/delete":
            return h._send(200, {"ok": True}) if case_builder.delete(bid, actor) else h._send(404, {"error": "no such build"})
        if path == "/api/builder/remove_file":
            return h._send(200, {"ok": case_builder.remove_evidence(bid, str(body.get("name") or ""))})
    except LookupError as e:
        return h._send(404, {"error": str(e)})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})


# ====================================================================== Report Digest (any report -> conclusion, short, handy .docx)

def digest_upload(h):
    """POST /api/upload/digest?name=&ai=1  (application/octet-stream) -> starts a digest in the background."""
    import agent
    import config_store
    import report_digest
    q = _q(h)
    name = agent.safe_filename(h.headers.get("X-Filename") or q.get("name") or "report.pdf")
    limit = min(report_digest.MAX_BYTES, int(h.cfg.get("digest_max_upload_mb", 150)) * 1024 * 1024)
    try:
        n = h._length(limit)
    except ValueError as e:
        return h._send(413 if "too large" in str(e) else 400, {"error": str(e)})
    if n <= 0:
        return h._send(400, {"error": "empty upload"})
    data = h.rfile.read(n)
    rec = report_digest.create(data, name, h._actor(), q.get("ai", "1") != "0")
    config_store.audit(h._actor(), "report_digest", "upload", name, detail=f"digest {rec['id']}")
    report_digest.start(rec["id"], h.cfg)
    return h._send(200, report_digest.get(rec["id"]))


def digest_get(h, path):
    import report_digest
    q = _q(h)
    did = _int(q.get("id"))
    if path == "/api/digest/list":
        import ocr
        return h._send(200, {"digests": report_digest.list_all(), "ocr": ocr.status(h.cfg),
                             "formats": list(report_digest.DOC_EXT)})
    rec = report_digest.get(did) if did else None
    if not rec:
        return h._send(404, {"error": "no such digest"})
    if path == "/api/digest/get":
        rec = dict(rec, view=report_digest.view(rec) if rec.get("result") else None)
        return h._send(200, rec)
    if path == "/api/digest/text":
        return h._send(200, {"text": report_digest.text(did)})
    if path == "/api/digest/file":
        part = q.get("part") or "brief"
        if rec.get("status") != "done":
            return h._send(409, {"error": "the digest is not finished yet"})
        try:
            body = report_digest.docx(rec, part)
        except ValueError as e:
            return h._send(400, {"error": str(e)})
        return h._send(200, body, "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                       {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(report_digest.filename(rec, part))}"})
    return h._send(404, {"error": "not found"})


def digest_post(h, path, body):
    import config_store
    import report_digest
    did = _int(body.get("id"))
    actor = h._actor()
    try:
        if path == "/api/digest/update":
            rec = report_digest.update(did, body.get("edits") or {}, actor, body.get("final"))
            if body.get("final") is not None:
                config_store.audit(actor, "report_digest", "finalise" if body.get("final") else "reopen", rec["name"],
                                   detail=f"digest {did}")
            return h._send(200, dict(rec, view=report_digest.view(rec)))
        if path == "/api/digest/rerun":
            rec = report_digest.get(did)
            if not rec:
                return h._send(404, {"error": "no such digest"})
            if "use_ai" in body:
                rec["use_ai"] = bool(body["use_ai"])
                report_digest._save(did, rec)
            text = body.get("text")
            if text is not None and len(str(text).strip()) < 20:
                return h._send(400, {"error": "the corrected text is too short"})
            report_digest.start(did, h.cfg, str(text) if text is not None else None)
            return h._send(200, report_digest.get(did))
        if path == "/api/digest/cancel":
            report_digest.cancel(did)
            return h._send(200, {"ok": True})
        if path == "/api/digest/delete":
            rec = report_digest.get(did)
            if not rec or not report_digest.delete(did):
                return h._send(404, {"error": "no such digest"})
            config_store.audit(actor, "report_digest", "delete", rec["name"], detail=f"digest {did}")
            return h._send(200, {"ok": True})
    except LookupError as e:
        return h._send(404, {"error": str(e)})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})
