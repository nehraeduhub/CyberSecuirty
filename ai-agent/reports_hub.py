"""Reports hub: every report the portal holds in one list, the inventory of compromised systems built from them, and
one-click answers to the standard questions of a compromise case (from the report's own facts, else extracted from
the report text; the AI can then answer in full from the same material)."""
import json
import re

STANDARD_QUESTIONS = [
    "Was the system a domain member during the attack?",
    "Which user account was involved?",
    "When did the malicious activity start and when was it last seen?",
    "How did the attacker get in and run code?",
    "How did the attacker stay on the system (persistence)?",
    "Was command-and-control (C2) communication seen, and to which hosts?",
    "Were credentials or browser sessions stolen?",
    "Did the attacker move to other systems?",
    "Did any data leave the network?",
    "Do the logs cover the attack dates?",
    "Which indicators must be blocked and hunted?",
    "What must be fixed so it does not happen again?",
]
SEV_RANK = {"critical": 5, "high": 4, "medium": 3, "low": 2, "info": 1, "clean": 0, "": 0}
KEY_RX = re.compile(r"(build|case|digest|analysis|collection|evtx):[A-Za-z0-9_-]{1,64}")


def _facts(bid):
    import case_builder
    p = case_builder.output(int(bid), "facts", "json")
    if not p:
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def reports():
    """Every report, newest first: {key, kind, id, title, system, type, severity, verdict, first, last, when, status, docs}."""
    out = []
    try:
        import case_builder
        for b in case_builder.list_builds():
            if b.get("status") != "done":
                continue
            v = b.get("verdict") or {}
            f = _facts(b["id"]) or {}
            per = f.get("period") or {}
            docs = [d for d in (("email_report",) if b.get("kind") == "email" else ("case_study", "forensic_report"))
                    if case_builder.output(b["id"], d, "md")]
            out.append({"key": f"build:{b['id']}", "kind": "build", "id": str(b["id"]), "title": b.get("title") or f"Build #{b['id']}",
                        "ref": b.get("ref") or "", "system": b.get("system") or (f.get("meta") or {}).get("system") or "",
                        "type": "E-mail incident" if b.get("kind") == "email" else (v.get("crime_type") or "Compromised system"),
                        "severity": v.get("severity") or f.get("severity") or "", "verdict": f.get("verdict") or "",
                        "first": per.get("first") or "", "last": per.get("last") or "", "when": b.get("finished") or b.get("created") or "",
                        "status": "Case study built", "docs": docs, "case_id": b.get("case_id"), "questions": bool(f.get("questions")),
                        "techniques": len(f.get("techniques") or []), "indicators": v.get("indicators") or 0})
    except Exception:  # noqa: BLE001 - the hub still lists the rest
        pass
    try:
        import case_intel
        for c in case_intel.list_cases():
            out.append({"key": f"case:{c['id']}", "kind": "case", "id": str(c["id"]), "title": c.get("title") or f"Case #{c['id']}",
                        "ref": c.get("ref") or "", "system": _case_system(c["id"]), "type": c.get("crime_type") or "",
                        "severity": c.get("severity") or "", "verdict": (c.get("summary") or "")[:220],
                        "first": c.get("first_date") or "", "last": c.get("last_date") or "",
                        "when": c.get("report_date") or c.get("imported") or "", "status": "In Case Library", "docs": ["report"],
                        "techniques": c.get("techniques") or 0, "indicators": c.get("indicators") or 0})
    except Exception:  # noqa: BLE001
        pass
    try:
        import report_digest
        for d in report_digest.list_all():
            if d.get("status") not in ("done", "final", "ready") and not d.get("final"):
                continue
            out.append({"key": f"digest:{d['id']}", "kind": "digest", "id": str(d["id"]), "title": d.get("title") or d.get("name"),
                        "ref": "", "system": "", "type": d.get("doc_type") or "Report digest", "severity": d.get("severity") or "",
                        "verdict": "", "first": "", "last": "", "when": d.get("created") or "",
                        "status": "Final" if d.get("final") else "Draft", "docs": ["digest"]})
    except Exception:  # noqa: BLE001
        pass
    try:
        import hunt_api
        for c in hunt_api.list_cases()["cases"]:
            out.append({"key": f"evtx:{c['id']}", "kind": "evtx", "id": c["id"], "title": c.get("name") or "EVTX forensic case",
                        "ref": "", "system": ", ".join((c.get("computers") or [])[:3]), "type": "EVTX forensic case",
                        "severity": c.get("verdict") or "", "verdict": f"{c.get('findings', 0)} finding(s)",
                        "first": "", "last": "", "when": c.get("created") or "", "status": "Analysed", "docs": ["evtx"]})
    except Exception:  # noqa: BLE001
        pass
    try:
        import activity
        for c in activity.list_collections():
            if c.get("status") != "done":
                continue
            out.append({"key": f"collection:{c['id']}", "kind": "collection", "id": c["id"],
                        "title": f"Endpoint collection {c.get('host') or c['id']}", "ref": c.get("case_ref") or "",
                        "system": c.get("host") or "", "type": "Forensic collection", "severity": c.get("severity") or "",
                        "verdict": f"{c.get('flags', 0)} flag(s)" if isinstance(c.get("flags"), int) else "",
                        "first": "", "last": "", "when": c.get("collected") or c.get("uploaded") or "", "status": "Imported",
                        "docs": ["collection"]})
    except Exception:  # noqa: BLE001
        pass
    try:
        import history
        for m in history.list_all()[:300]:
            if m.get("kind") == "host":
                continue
            out.append({"key": f"analysis:{m['id']}", "kind": "analysis", "id": m["id"], "title": m.get("name") or "Log analysis",
                        "ref": "", "system": "", "type": "Log analysis", "severity": m.get("risk_level") or "",
                        "verdict": f"{m.get('findings', 0)} finding(s), risk {m.get('risk_score', 0)}", "first": "", "last": "",
                        "when": m.get("time") or "", "status": "Analysed", "docs": ["analysis"]})
    except Exception:  # noqa: BLE001
        pass
    out.sort(key=lambda r: str(r["when"] or ""), reverse=True)
    return out


def _case_system(cid):
    try:
        import case_intel
        c = case_intel.get(cid) or {}
        hosts = [e["value"] for e in c.get("entities") or [] if e.get("type") in ("host", "hostname", "computer")]
        return hosts[0] if hosts else ""
    except Exception:  # noqa: BLE001
        return ""


def inventory(rows=None):
    """Compromised systems: one row per system named in a case report, build, EVTX case or collection."""
    rows = reports() if rows is None else rows
    inv = {}
    for r in rows:
        if r["kind"] in ("digest", "analysis"):
            continue
        for sysname in [s.strip() for s in str(r.get("system") or "").split(",") if s.strip()]:
            k = sysname.lower()
            e = inv.setdefault(k, {"system": sysname, "severity": "", "verdict": "", "type": "", "first": "", "last": "",
                                   "reports": [], "cases": 0, "builds": 0, "collections": 0, "status": ""})
            e["reports"].append({"key": r["key"], "kind": r["kind"], "title": r["title"]})
            e["cases"] += r["kind"] == "case"
            e["builds"] += r["kind"] == "build"
            e["collections"] += r["kind"] == "collection"
            if SEV_RANK.get(str(r.get("severity")).lower(), 0) > SEV_RANK.get(str(e["severity"]).lower(), 0):
                e["severity"] = r["severity"]
            if r.get("verdict") and (r["kind"] == "build" or not e["verdict"]):
                e["verdict"] = r["verdict"]
            if r.get("type") and not e["type"]:
                e["type"] = r["type"]
            if r.get("first") and (not e["first"] or r["first"] < e["first"]):
                e["first"] = r["first"]
            if r.get("last") and r["last"] > e["last"]:
                e["last"] = r["last"]
    for e in inv.values():
        e["status"] = ("Case study built" if e["builds"] else "Report in library" if e["cases"] else "Evidence collected")
        e["next"] = ("" if e["builds"] else "Build the case study (Case Builder)" if e["cases"] or e["collections"]
                     else "Collect evidence (TG-Collect)")
    return sorted(inv.values(), key=lambda e: (-SEV_RANK.get(str(e["severity"]).lower(), 0), e["system"].lower()))


def check_key(key):
    key = str(key or "")
    if not KEY_RX.fullmatch(key):
        raise ValueError("unknown report")
    return key


def library_keys(key):
    """The Knowledge Library documents that hold this report (a Case Library case also brings its Case Builder build)."""
    keys = [key]
    kind, _, sid = key.partition(":")
    if kind == "case":
        try:
            import case_intel
            b = ((case_intel.get(int(sid)) or {}).get("origin") or {}).get("build")
            if b:
                keys.append(f"build:{b}")
        except Exception:  # noqa: BLE001
            pass
    if kind == "build":
        try:
            import case_builder
            cid = next((b.get("case_id") for b in case_builder.list_builds() if str(b["id"]) == sid), None)
            if cid:
                keys.append(f"case:{cid}")
        except Exception:  # noqa: BLE001
            pass
    return keys


STOP = set("the a an and or of to in on at by for was were is are did does do which what when how any from this that system "
           "attacker seen be it its so not".split())


def _best_sentences(question, texts, n=2, limit=420):
    """The sentences of the hits that share the most words with the question (a plain extractive answer)."""
    words = {w for w in re.findall(r"[a-z0-9]{3,}", question.lower()) if w not in STOP}
    cand = []
    for i, t in enumerate(texts):
        for s in re.split(r"(?<=[.!?])\s+|\n+", t or ""):
            s = re.sub(r"\s+", " ", s).strip(" -*#|")
            if 25 <= len(s) <= 600 and not s.endswith("?"):
                ws = set(re.findall(r"[a-z0-9]{3,}", s.lower()))
                score = len(words & ws) + sum(0.5 for w in words for x in ws if len(w) > 4 and x.startswith(w[:5]) and x != w)
                cand.append((score - i * 0.3, s))
    cand.sort(key=lambda x: -x[0])
    best = [s for sc, s in cand[:n] if sc > 0.9]
    out = " … ".join(best)
    return out[:limit] + ("…" if len(out) > limit else "")


def key_questions(key):
    """One-click answers. Case Builder cases answer from their evidence facts (with evidence strength); other reports
    answer by extracting the best passage of the report itself for each standard question."""
    key = check_key(key)
    kind, _, sid = key.partition(":")
    if kind == "build":
        f = _facts(sid)
        if f and not f.get("questions"):
            try:   # built before the key questions existed: answer them now from the stored facts
                import case_builder
                f["questions"] = case_builder.key_questions(f)
            except Exception:  # noqa: BLE001
                pass
        if f and f.get("questions"):
            return {"key": key, "method": "facts", "questions": f["questions"]}
    if kind == "evtx":
        return {"key": key, "method": "facts", "questions": _evtx_questions(sid)}
    import library
    library.sync()
    keys = library_keys(key)
    qs = []
    for q in STANDARD_QUESTIONS:
        hits = library.search(q, 4, keys=keys) or []
        ans = _best_sentences(q, [h.get("text") or "" for h in hits])
        if ans:
            qs.append([q, ans, "Extract"])
        else:
            qs.append([q, "Not in this report.", "Not established"])
    return {"key": key, "method": "extract", "questions": qs}


def _evtx_questions(cid):
    import hunt_api
    c = hunt_api.load_case(cid) or {}
    res = c.get("result") if isinstance(c.get("result"), dict) else c
    fs = res.get("findings") or []
    st = res.get("stats") or {}
    tac = {f.get("tactic") for f in fs}

    def by(t):
        x = [f for f in fs if f.get("tactic") in t]
        return ("; ".join(f["title"] for f in x[:3]), "Direct") if x else ("No record in these event logs.", "Not established")
    users = sorted({u for f in fs for u in f.get("users") or []})[:6]
    ips = sorted({i["ip"] for f in fs for i in f.get("ips") or [] if i.get("class") not in ("private", "loopback")})[:8]
    return [["When did the malicious activity start and when was it last seen?",
             (f"{min(f['first'] for f in fs if f.get('first'))[:16]} to {max(f['last'] for f in fs if f.get('last'))[:16]}"
              if any(f.get("first") for f in fs) else "No dated finding."), "Direct" if fs else "Not established"],
            ["Which user accounts were involved?", ", ".join(users) or "None named in the findings.", "Direct" if users else "Not established"],
            ["How did the attacker get in and run code?", *by({"Initial Access", "Execution"})],
            ["How did the attacker stay (persistence)?", *by({"Persistence"})],
            ["Were credentials stolen?", *by({"Credential Access"})],
            ["Did the attacker move to other systems?", *by({"Lateral Movement"})],
            ["Which external addresses appear?", ", ".join(ips) or "None.", "Direct" if ips else "Not established"],
            ["Do the logs cover the attack dates?", f"Events from {st.get('first', '')[:16]} to {st.get('last', '')[:16]}"
             + (f"; gaps: {len(res.get('coverage_gaps') or [])}" if res.get("coverage_gaps") else ""), "Direct" if st.get("first") else "Not established"],
            ["Is domain dominance indicated?", "Yes: " + ", ".join((res.get("verdict") or {}).get("dominance") or [])
             if (res.get("verdict") or {}).get("dominance") else "No domain-dominance technique found.", "Direct"],
            ["Overall verdict", (res.get("verdict") or {}).get("text") or "", "Inference" if not tac else "Direct"]]


def evtx_text(cid):
    """Plain text of an EVTX case for the Knowledge Library and the AI."""
    import hunt_api
    c = hunt_api.load_case(cid) or {}
    res = c.get("result") if isinstance(c.get("result"), dict) else c
    v = res.get("verdict") or {}
    st = res.get("stats") or {}
    lines = [f"EVTX forensic case {c.get('name') or (c.get('meta') or {}).get('name') or cid}",
             f"Verdict: {v.get('level', '')} - {v.get('text', '')}", f"Tactics: {', '.join(v.get('tactics') or [])}",
             f"Events: {st.get('events', 0)} from {st.get('first', '')} to {st.get('last', '')}",
             f"Computers: {', '.join((st.get('computers') or {}).keys())}", ""]
    for f in res.get("findings") or []:
        t = f.get("technique") or {}
        lines.append(f"- [{f.get('severity')}] {f.get('title')} ({t.get('id', '')} {t.get('name', '')}, {f.get('tactic', '')}) "
                     f"{f.get('count', 0)} event(s) {f.get('first', '')} to {f.get('last', '')}; users {', '.join(f.get('users') or [])}; "
                     f"hosts {', '.join(f.get('hosts') or [])}; ips {', '.join(i['ip'] for i in f.get('ips') or [])}. {f.get('description', '')}")
        for d in (f.get("details") or [])[:5]:
            lines.append(f"    {d}")
    for g in res.get("coverage_gaps") or []:
        lines.append(f"Coverage gap: {g}")
    return "\n".join(lines)


REPORT_RULES = """You answer questions about ONE report for a SOC / incident response team (a compromised-system case \
study, forensic report, Case Library report, EVTX case, endpoint collection or log analysis). The excerpts below come \
from that report and its evidence, plus department policy / CERT-In guidance.
- Answer only from the report excerpts for facts, and cite them like [3]. If the answer is not there, say "not in \
the report" and name the evidence that would answer it.
- Tag every answer with its evidence strength: Direct (the record proves it), Supporting (consistent, needs \
corroboration), Inference, or Not established.
- Keep domain membership separate from domain contact on a date; state log coverage before concluding something did not happen.
- Where policy or CERT-In guidance applies, add a short 'Policy / CERT-In' note with its source.
- Be precise with names, IPs, hashes, dates and times; never invent them."""


def all_questions_prompt():
    return ("Answer each of these standard questions about this report, as a Markdown table with the columns "
            "Question | Answer | Evidence (Direct / Supporting / Inference / Not established):\n" +
            "\n".join(f"{i}. {q}" for i, q in enumerate(STANDARD_QUESTIONS, 1)) +
            "\nThen list the three most important open actions.")
