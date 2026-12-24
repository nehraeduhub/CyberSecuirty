"""HTTP routes for the Knowledge Library and for asking questions about one case."""
from urllib.parse import parse_qs, urlparse

import library

ADMIN_SOURCES = ("build",)      # Case Builder evidence text: shown to administrators only


def _q(h):
    return {k: v[0] for k, v in parse_qs(urlparse(h.path).query).items()}


def get(h, path):
    q = _q(h)
    if path == "/api/library/stats":
        return h._send(200, dict(library.stats(), pack_jobs=library.pack_status(), pack_hosts=library.PACK_HOSTS))
    if path == "/api/library/list":
        docs = library.list_docs(q.get("source") or None, q.get("q") or None)
        if not h.can("evidence"):
            docs = [d for d in docs if d["source"] not in ADMIN_SOURCES]
        return h._send(200, {"docs": docs, "categories": library.CATEGORIES})
    if path == "/api/library/doc":
        key = q.get("key") or ""
        if key.split(":", 1)[0] in ADMIN_SOURCES and not h.can("evidence"):
            return h._send(403, {"error": "Uploaded case evidence is visible to administrators only."})
        d = library.doc_text(key)
        return h._send(200, d) if d else h._send(404, {"error": "no such document"})
    if path == "/api/library/search":
        hits = library.search(q.get("q") or "", 15)
        if not h.can("evidence"):
            hits = [x for x in hits if x["source"] not in ADMIN_SOURCES]
        return h._send(200, {"hits": hits})
    return h._send(404, {"error": "not found"})


def upload(h):
    """POST /api/upload/library?category=&title=  (application/octet-stream, X-Filename header)."""
    import agent
    q = _q(h)
    name = agent.safe_filename(h.headers.get("X-Filename") or q.get("name") or "document.pdf")
    try:
        n = h._length(library.MAX_BYTES)
    except ValueError as e:
        return h._send(413 if "too large" in str(e) else 400, {"error": str(e)})
    if n <= 0:
        return h._send(400, {"error": "empty upload"})
    data = h.rfile.read(n)
    try:
        res = library.add_document(data, name, q.get("category") or "other", q.get("title") or "", h._actor(), h.cfg,
                                   q.get("note") or "")
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(200, res)


def post(h, path, body):
    actor = h._actor()
    try:
        if path == "/api/library/update":
            library.update_document(str(body.get("key") or ""), actor, body.get("title"), body.get("category"), body.get("note"))
            return h._send(200, {"ok": True})
        if path == "/api/library/delete":
            library.delete_document(str(body.get("key") or ""), actor)
            return h._send(200, {"ok": True})
        if path == "/api/library/packs/download":          # administrators only (users.RULES)
            return h._send(200, library.download_pack(str(body.get("id") or ""), actor, h.cfg))
        if path == "/api/library/reindex":
            return h._send(200, {"changed": library.sync(force=True)})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})


def ask_report(h, body):
    """POST /api/reports/ask {key, question | all:true} - streamed answer about one report from the Reports hub."""
    import agent
    import config_store
    import reports_hub
    try:
        key = reports_hub.check_key(body.get("key"))
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    question = reports_hub.all_questions_prompt() if body.get("all") else str(body.get("question") or "").strip()[:2000]
    if not question:
        return h._send(400, {"error": "type a question"})
    library.sync(force=True)
    keys = reports_hub.library_keys(key)
    budget = max(3000, int(h.cfg.get("num_ctx", 4096)) * 2 - 4000)
    q_search = " ".join(reports_hub.STANDARD_QUESTIONS) if body.get("all") else question
    ctx, sources = library.context(q_search, k=12, budget=budget, keys=keys)
    if not ctx:
        hits = library.search("compromise attack evidence", 6, keys=keys) or []
        ctx = "\n\n".join(f"[{i}] {x['title']}:\n{x['text']}" for i, x in enumerate(hits, 1))
        sources = [{"n": i, "title": x["title"], "category": x["category"], "source": x["source"], "key": x["key"]}
                   for i, x in enumerate(hits, 1)]
    if not ctx:
        return h._send(404, {"error": "this report is not in the Knowledge Library yet; open Knowledge Library and press Re-index"})
    facts = ""
    try:
        kq = reports_hub.key_questions(key)
        if kq["method"] == "facts":
            facts = "ANSWERS ALREADY ESTABLISHED FROM THE EVIDENCE:\n" + "\n".join(f"Q: {q} A: {a} [{s}]" for q, a, s in kq["questions"])
    except Exception:  # noqa: BLE001
        pass
    messages = [{"role": "system", "content": agent.SYSTEM_PROMPT},
                {"role": "system", "content": reports_hub.REPORT_RULES + "\n\n" + facts + "\n\nEXCERPTS:\n" + ctx},
                {"role": "user", "content": question}]
    config_store.audit(h._actor(), "reports", "ask", key, None, {"question": ("[key questions]" if body.get("all") else question)[:200]})
    return h._stream_answer(messages, sources, question=q_search if body.get("all") else question, keys=keys)


CASE_RULES = """You answer questions about ONE case for a SOC / incident response team. The excerpts below come from \
that case's report, its Case Builder reports and uploaded evidence, and the department policy / CERT-In guidance.
- Answer only from the case excerpts for facts about the case, and cite them like [3]. If the answer is not in \
them, say "not in the case material" and suggest what evidence would answer it.
- Where policy or CERT-In guidance applies, add a short 'Policy / CERT-In' note with the recommendation and its source.
- Be precise with names, IPs, hashes, dates and times; never invent them."""


def ask_case(h, body):
    """POST /api/cases/ask {id, question} - streamed answer about one case, from its report and uploaded data."""
    import agent
    import case_intel
    cid = int(body.get("id") or 0)
    question = str(body.get("question") or "").strip()[:2000]
    c = case_intel.get(cid) if cid else None
    if not c:
        return h._send(404, {"error": "no such case"})
    if not question:
        return h._send(400, {"error": "type a question"})
    library.sync(force=True)
    keys = [f"case:{cid}"] + ([f"build:{c['origin']['build']}"] if (c.get("origin") or {}).get("build") else [])
    budget = max(3000, int(h.cfg.get("num_ctx", 4096)) * 2 - 4000)
    ctx, sources = library.context(question, k=10, budget=budget, keys=keys)
    if not ctx:     # no word matched: give the start of the report so the AI still has the case
        ctx_hits = library.search(c.get("title") or "case", 4, keys=keys) or []
        ctx = "\n\n".join(f"[{i}] {x['title']}:\n{x['text']}" for i, x in enumerate(ctx_hits, 1))
        sources = [{"n": i, "title": x["title"], "category": x["category"], "source": x["source"], "key": x["key"]}
                   for i, x in enumerate(ctx_hits, 1)]
    facts = (f"CASE #{cid}: {c.get('title')}\nType of crime: {c.get('crime_type')}  Severity: {c.get('severity')}\n"
             f"Summary: {c.get('summary') or ''}\nIndicators: " +
             ", ".join(f"{e['type']}={e['value']}" for e in (c.get("entities") or [])[:60]))
    messages = [{"role": "system", "content": agent.SYSTEM_PROMPT},
                {"role": "system", "content": CASE_RULES + "\n\n" + facts + "\n\nEXCERPTS:\n" + ctx},
                {"role": "user", "content": question}]
    import config_store
    config_store.audit(h._actor(), "cases", "ask", f"case {cid}", None, {"question": question[:200]})
    return h._stream_answer(messages, sources, question=question, keys=keys)
