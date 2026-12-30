"""Portal memory: everything the portal holds, as text the AI can search and cite.

The Knowledge Library already indexes log analyses, Case Library reports, Case Builder cases, EVTX cases,
endpoint collections and digests. This module adds the rest of the portal so the AI can answer follow-up
forensic questions about anything in it:

  * SOC cases (with their alerts, checklist and activity) and the Alert Queue
  * Vulnerability assessments and device config audits (findings, risk, remediation)
  * the compromised-systems inventory from the Reports hub
  * Trusted Networks (as context: trusted is never malicious), monitored systems, saved hunts
  * a short live snapshot of the whole portal, given to the AI with every question

Each source is (key, source, ref, title, category, sig, loader), the same shape library._sources() uses;
sig changes only when the data changes, so re-indexing is cheap. Nothing leaves the server.
"""
import json

SNAPSHOT_RULES = """PORTAL: you are the analyst AI of the AI Guardians SOC portal. The snapshot below is the live \
state of this portal (counts and the most recent items). Library excerpts named "SOC case", "Alert Queue", \
"Vulnerability assessment", "Compromised systems", "Trusted Networks", "Monitored systems" and "Saved hunts" \
are records from this portal. Use them to answer follow-up forensic questions, say which record you used, and \
suggest the next step inside the portal (which tab, which hunt, which report). Addresses and assets in Trusted \
Networks are the organisation's own: never call them malicious or suggest blocking them."""


def _j(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, default=str)


def _ents(e):
    if not isinstance(e, dict):
        return ""
    names = {"users": "accounts", "hosts": "hosts", "ips": "IP addresses", "domains": "domains", "processes": "processes"}
    return "; ".join(f"{names.get(k, k)} {', '.join(map(str, v)) if isinstance(v, list) else v}" for k, v in e.items() if v)[:400]


# ------------------------------------------------------------------ SOC
def soc_case_text(cid):
    import soc
    c = soc.get_case(cid)
    if not c:
        return ""
    lines = [f"# SOC case #{c['id']}: {c.get('title')}",
             f"Severity {c.get('severity')}, status {c.get('status')}, owner {c.get('owner') or '-'}, "
             f"opened {c.get('created')}, updated {c.get('updated')}" + (f", closed {c['closed']}" if c.get("closed") else ""),
             "", "## Description", str(c.get("description") or "-")]
    if c.get("closure"):
        lines += ["", "## Closure", str(c["closure"])]
    lines += ["", "## Checklist"] + [f"- [{'x' if i.get('done') else ' '}] {i.get('text')}" for i in c.get("checklist") or []]
    lines += ["", f"## Alerts in this case ({len(c.get('alerts') or [])})"]
    for a in c.get("alerts") or []:
        lines.append(f"- Alert #{a['id']} [{a.get('severity')}] {a.get('title')} (rule {a.get('rule')}, {a.get('source')}, "
                     f"ATT&CK {a.get('technique') or '-'}, status {a.get('status')}, seen {a.get('count')}x); {_ents(a.get('entities'))}")
    lines += ["", "## Activity"] + [f"- {x['ts']} {x['actor']} {x['kind']}: {x['text']}" for x in c.get("activity") or []]
    return "\n".join(str(x) for x in lines)


def alerts_text(limit=3000):
    import soc
    conn = soc.connect()
    try:
        rows = conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    finally:
        conn.close()
    lines = ["# Alert Queue (newest first)", "Every alert the portal raised from imported logs, hunts, Sigma, IoC matches and EVTX cases."]
    for r in rows:
        a = soc._row(r)
        lines.append(f"- Alert #{a['id']} [{a.get('severity')}] {a.get('title')}; status {a.get('status')}"
                     f"{'; case #' + str(a['case_id']) if a.get('case_id') else ''}; rule {a.get('rule')}; source {a.get('source')} "
                     f"{a.get('source_ref') or ''}; ATT&CK {a.get('technique') or '-'} {a.get('tactic') or ''}; "
                     f"first {a.get('first_seen') or a.get('created')}, last {a.get('last_seen') or '-'}; seen {a.get('count')}x; "
                     f"owner {a.get('owner') or '-'}; {_ents(a.get('entities'))}")
    return "\n".join(lines)


def _soc_sources():
    import soc
    if not soc.db_path().exists():
        return []
    conn = soc.connect()
    try:
        cases = conn.execute("SELECT c.id, c.title, c.updated, (SELECT COUNT(*) FROM alerts a WHERE a.case_id=c.id) n, "
                             "(SELECT MAX(id) FROM activity WHERE obj='case' AND obj_id=c.id) act FROM cases c").fetchall()
        al = conn.execute("SELECT COUNT(*) n, MAX(id) m, MAX(updated) u FROM alerts").fetchone()
    finally:
        conn.close()
    out = [(f"soc:case:{c['id']}", "soc", str(c["id"]), f"SOC case #{c['id']}: {c['title']}", "report",
            f"{c['updated']}-{c['n']}-{c['act']}", lambda cid=c["id"]: soc_case_text(cid)) for c in cases]
    if al["n"]:
        out.append(("soc:alerts", "soc", "alerts", "Alert Queue: all alerts", "log", f"{al['n']}-{al['m']}-{al['u']}", alerts_text))
    return out


# ------------------------------------------------------------------ vulnerability assessment
def va_text(job):
    r = job.get("result") or {}
    kind = "Device configuration audit" if job.get("kind") == "config" else f"{(job.get('mode') or 'va').upper()} assessment"
    lines = [f"# Vulnerability assessment {job.get('id')}: {kind} of {job.get('target') or r.get('target') or '-'}",
             f"Status {job.get('status')}, started {job.get('created')}, finished {job.get('finished') or '-'}, by {job.get('actor') or '-'}, "
             f"client {job.get('client') or '-'}, assessor {job.get('assessor') or '-'}, reference {job.get('ref') or '-'}, "
             f"device type {job.get('device_type') or '-'}.",
             f"Overall risk {r.get('risk_rating') or '-'} (score {r.get('risk_score')}/100), security grade {r.get('security_grade') or '-'}, "
             f"severity counts {_j(r.get('severity_counts') or {})}."]
    if job.get("error"):
        lines.append(f"Error: {job['error']}")
    cov = r.get("owasp_coverage") or {}
    if cov:
        lines += ["", "## OWASP Top 10 coverage"] + [f"- {k}: {v if not isinstance(v, dict) else _j(v)}" for k, v in list(cov.items())[:12]]
    lines += ["", f"## Findings ({len(r.get('findings') or [])})"]
    for f in r.get("findings") or []:
        lines += [f"### [{f.get('severity')}] {f.get('title')}",
                  f"Category {f.get('category')}; {f.get('cwe') or ''}; CVSS {f.get('cvss_score') or '-'}; confidence {f.get('confidence') or '-'}; "
                  f"affected {f.get('affected') or '-'}",
                  f"Description: {f.get('description') or ''}", f"Impact: {f.get('impact') or ''}",
                  f"Evidence: {str(f.get('evidence') or '')[:600]}", f"Remediation: {f.get('recommendation') or ''}"]
    return "\n".join(str(x) for x in lines)


def _va_sources():
    import vapt_api
    d = vapt_api._dir()
    out = []
    for p in sorted(d.glob("*.json")) if d.is_dir() else []:
        def load(p=p):
            return va_text(json.loads(p.read_text(encoding="utf-8")))
        try:
            job = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if job.get("status") != "done":
            continue
        out.append((f"vapt:{p.stem}", "vapt", p.stem, f"Vulnerability assessment {job.get('target') or p.stem} "
                    f"({(job.get('created') or '')[:10]})", "report", str(p.stat().st_mtime_ns), load))
    return out


# ------------------------------------------------------------------ inventory, trust, systems, hunts
def inventory_text():
    import reports_hub
    inv = reports_hub.inventory()
    lines = ["# Compromised systems inventory (Reports hub)",
             "One row per system named in a case report, Case Builder case, EVTX case or endpoint collection."]
    for e in inv:
        lines.append(f"- {e['system']}: severity {e.get('severity') or '-'}, verdict {e.get('verdict') or '-'}, type {e.get('type') or '-'}, "
                     f"first {e.get('first') or '-'}, last {e.get('last') or '-'}; reports: " +
                     "; ".join(f"{r['title']} ({r['kind']})" for r in e.get("reports") or []))
    return "\n".join(lines) if inv else ""


def trust_text():
    import trust
    data = trust.Inventory.load().data
    lines = ["# Trusted Networks and assets (the organisation's own: never malicious)",
             "These ranges, addresses and assets belong to the organisation or approved services. Activity from them is "
             "reported as context, never labelled malicious, never listed as an IoC and never suggested for blocking."]
    for section in trust.SECTIONS:
        rows = data.get(section) or []
        if not rows:
            continue
        lines += ["", f"## {trust.SECTION_LABELS.get(section, section)}"]
        for e in rows:
            what = e.get("cidr") or e.get("ip") or e.get("value") or e.get("name") or e.get("account") or ""
            lines.append(f"- {what}: " + ", ".join(f"{k} {v}" for k, v in e.items()
                                                    if k not in ("id", "cidr", "ip", "value") and v not in ("", None, [], {})))
    return "\n".join(str(x) for x in lines)


def systems_text():
    import monitor
    st = monitor.status()
    rows = st.get("devices") or []
    lines = ["# Monitored systems (Systems Monitor)"]
    for d in rows:
        lines.append(f"- {d.get('name') or d.get('label') or d['ip']} ({d['ip']}): {d.get('category')}, role {d.get('role') or '-'}, "
                     f"{d.get('brand') or ''} {d.get('model') or ''}, location {d.get('location') or '-'}, status {d.get('status')}"
                     f"{', critical' if d.get('critical') else ''}; open services "
                     f"{', '.join(str(s['port']) + '/' + str(s['name']) for s in d.get('services') or []) or '-'}"
                     f"{'; notes: ' + d['notes'] if d.get('notes') else ''}")
    return "\n".join(lines) if rows else ""


def hunts_text():
    import hunt
    lines = ["# Saved hunts (Threat Hunting)"]
    for h in hunt.list_hunts():
        runs = h.get("runs") or []
        last = runs[0] if runs else {}
        lines.append(f"- {h.get('name')}: query {h.get('query')}; schedule {h.get('schedule') or h.get('every') or 'manual'}; "
                     f"last run {last.get('ts') or '-'} with {last.get('count', '-')} matches ({last.get('new', 0)} new)")
    return "\n".join(lines) if len(lines) > 1 else ""


def _misc_sources():
    import config_store
    out = []
    try:
        import trust
        p = config_store.live_path(trust.FILE)
        if p.exists():
            out.append(("portal:trust", "portal", "trust", "Trusted Networks and assets", "policy", str(p.stat().st_mtime_ns), trust_text))
    except Exception:  # noqa: BLE001
        pass
    try:
        import monitor
        p = monitor.devices_path()
        if p.exists():
            out.append(("portal:systems", "portal", "systems", "Monitored systems", "other", str(p.stat().st_mtime_ns), systems_text))
    except Exception:  # noqa: BLE001
        pass
    try:
        import hunt
        if hunt.db_path().exists():
            hs = hunt.list_hunts()
            if hs:
                sig = _j([(h.get("name"), h.get("query"), (h.get("runs") or [{}])[0].get("ts")) for h in hs])
                out.append(("portal:hunts", "portal", "hunts", "Saved hunts", "other", str(hash(sig)), hunts_text))
    except Exception:  # noqa: BLE001
        pass
    return out


def sources():
    out = []
    for fn in (_soc_sources, _va_sources, _misc_sources):
        try:
            out += fn()
        except Exception:  # noqa: BLE001 - one missing area never stops the rest
            pass
    return out


def inventory_source(sig):
    """The compromised-systems inventory changes whenever any report does: indexed with the library's own signature."""
    return ("portal:inventory", "portal", "inventory", "Compromised systems inventory", "report", sig, inventory_text)


# ------------------------------------------------------------------ live snapshot
def snapshot():
    """A short (~1-2 KB) picture of the whole portal, given to the AI with every question."""
    parts = []
    try:
        import soc
        k = soc.stats()
        sev = k.get("open_by_severity") or {}
        parts.append(f"Alert Queue: {k.get('open', 0)} open alerts (critical {sev.get('critical', 0)}, high {sev.get('high', 0)}), "
                     f"{k.get('new_today', 0)} new today, {k.get('cases_open', 0)} open of {k.get('cases_total', 0)} SOC cases, "
                     f"MTTA {k.get('mtta_min') if k.get('mtta_min') is not None else '-'} min, MTTR {k.get('mttr_min') if k.get('mttr_min') is not None else '-'} min"
                     + (", top entities " + ", ".join(f"{e['value']} ({e['alerts']})" for e in (k.get('top_entities') or [])[:5])
                        if k.get('top_entities') else ""))
        cases = soc.list_cases("open")[:5]
        if cases:
            parts.append("Open SOC cases: " + "; ".join(f"#{c['id']} [{c['severity']}] {c['title']} ({c['alerts']} alerts)" for c in cases))
    except Exception:  # noqa: BLE001
        pass
    try:
        import reports_hub
        rows = reports_hub.reports()
        by = {}
        for r in rows:
            by[r["kind"]] = by.get(r["kind"], 0) + 1
        names = {"analysis": "log analyses", "build": "Case Builder cases", "case": "Case Library reports", "evtx": "EVTX cases",
                 "collection": "endpoint collections", "digest": "report digests"}
        parts.append("Reports held: " + ", ".join(f"{v} {names.get(k, k)}" for k, v in by.items()))
        parts.append("Latest reports: " + "; ".join(f"{r['title']} ({names.get(r['kind'], r['kind'])}, {str(r.get('when') or '')[:10]})"
                                                    for r in rows[:6]))
        inv = reports_hub.inventory(rows)
        if inv:
            parts.append("Compromised systems: " + "; ".join(f"{e['system']} ({e.get('severity') or '-'}, {e.get('verdict') or '-'})"
                                                            for e in inv[:10]))
    except Exception:  # noqa: BLE001
        pass
    try:
        import vapt_api
        jobs = [j for j in vapt_api.list_jobs() if j.get("status") == "done"]
        if jobs:
            parts.append(f"Vulnerability assessments: {len(jobs)}; latest " + "; ".join(
                f"{j.get('target')} risk {j.get('risk_rating') or '-'} grade {j.get('security_grade') or '-'} ({str(j.get('created') or '')[:10]})"
                for j in jobs[:4]))
    except Exception:  # noqa: BLE001
        pass
    try:
        import hunt
        st = hunt.stats() if hunt.db_path().exists() else {}
        if st.get("events"):
            parts.append(f"Threat Hunting store: {st['events']} imported events from {st.get('first') or '?'} to {st.get('last') or '?'}")
    except Exception:  # noqa: BLE001
        pass
    try:
        import monitor
        m = monitor.status().get("summary") or {}
        if m.get("total"):
            parts.append(f"Systems Monitor: {m['total']} systems, {m.get('up', 0)} up, {m.get('down', 0)} down")
    except Exception:  # noqa: BLE001
        pass
    return "\n".join(f"- {p}" for p in parts if p and not p.endswith(": "))
