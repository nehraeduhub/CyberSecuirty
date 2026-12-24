"""Case study and forensic report documents for the Case Builder.

One document model (chapters of blocks) is built from the builder's facts and rendered three ways:
  to_html     the case-study page format used by the Case Library case studies: navy and gold cover, white paper
              pages with blue tables, classification bands, a chapter bar; works offline and prints page by page
  to_markdown plain Markdown
  to_pdf      A4 PDF on the portal's branded report template (needs reportlab)
"""
import html
import re
from datetime import datetime

RISK_WORDS = {"critical": "red", "high": "red", "p1": "red", "medium": "amber", "p2": "amber", "low": "green", "p3": "green",
              "direct": "green", "supporting": "blue", "supporting (stated)": "blue", "yes": "green", "no": "red",
              "proven": "green", "info": "blue", "pass": "green", "fail": "red", "softfail": "amber", "neutral": "blue",
              "none": "blue", "note": "blue", "n/a": "blue", "temperror": "amber", "permerror": "red", "intact": "green",
              "altered": "red", "malicious": "red", "suspicious": "amber", "no malicious indicator found": "green",
              "clean": "green", "done": "green", "error": "red", "deleted": "red", "cancelled": "amber", "running": "blue",
              "draft": "blue", "queued": "blue", "interrupted": "amber", "hunt": "red", "record": "blue"}
CHIP_COLS = ("risk", "severity", "strength", "priority", "provided", "verified", "result", "verdict", "status", "ioc use")


def _theme(brand=None):
    try:
        import branding
        return branding.html_theme(brand or None)
    except Exception:  # noqa: BLE001
        return {"org": "Tech Guardians", "app": "CyberSec AI Agent", "subtitle": "Security Operations & Incident Response",
                "logo": "", "primary": "#123E6B", "secondary": "#EEF3F9", "accent": "#1E9E4F", "highlight": "#F59E1E",
                "footer": "", "header": "", "notice": "", "contact": "", "address": "", "classification": "CONFIDENTIAL",
                "analyst": "", "version": "1.0"}


def _mix(hexc, other, t):
    """Blend two #rrggbb colours (t = share of `other`)."""
    try:
        a = [int(hexc.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
        b = [int(other.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
        return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))
    except (ValueError, IndexError):
        return hexc


def _e(s):
    return html.escape(str(s if s is not None else ""))


def _month(d):
    try:
        return datetime.strptime(d[:10], "%Y-%m-%d").strftime("%b %Y")
    except (ValueError, TypeError):
        return ""


def _size(n):
    n = float(n or 0)
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024


def _common(f, brand, kind):
    m = f["meta"]
    t = _theme(brand)
    return {"kind": kind, "org": t["org"], "author": t["analyst"] or m.get("actor") or "",
            "author_role": t["subtitle"], "classification": t["classification"],
            "ref": m.get("ref") or "", "system": f.get("system") or "", "generated": m["generated"], "build": m["build"],
            "footer": t["footer"], "reg_no": m.get("reg_no") or "", "theme": t,
            "author_role_title": t.get("analyst_title") or "", "period": f.get("period") or {},
            "domain": (f.get("audit") or {}).get("domain") or "",
            "sources": [e["name"] for e in f.get("evidence") or [] if not e.get("parent")][:12]}


# ====================================================================== case study

def case_study(f, brand):
    n = f["narrative"]["sections"]
    sysn = f["system"] or "the affected system"
    first, last = f["period"]["first"], f["period"]["last"]
    span = f"{_month(first)} to {_month(last)}" if first and last and _month(first) != _month(last) else _month(first or last)
    d = _common(f, brand, "case_study")
    d.update({"series": "Cyber Security Case Study Series", "title": f["meta"]["title"],
              "subtitle": (f"{f['actors'][0]} compromise of {sysn}" if f["actors"] else f"{f['crime_type']} — {sysn}"),
              "blurb": n["cover"], "doc_label": "Case Study", "chapters": []})
    ch = d["chapters"]
    hunt_n = sum(1 for i in f["indicators"] if i["hunt"])
    c2 = any(t["tactic"] == "Command and Control" for t in f["techniques"])
    d.update({"cover_threat": "C2 over the web" if c2 else ("Phishing mail" if f.get("kind") == "email" else "Attacker"),
              "cover_server": "DC" if f.get("domain_case") else "SRV", "cover_badge": "@" if f.get("kind") == "email" else ".exe"})
    days = None
    try:
        days = (datetime.strptime(last[:10], "%Y-%m-%d") - datetime.strptime(first[:10], "%Y-%m-%d")).days if first and last else None
    except ValueError:
        pass
    # 1
    kv = [["Case", f["meta"]["title"]], ["Reference", f["meta"]["ref"] or "—"], ["System", sysn],
          ["Type of crime", f["crime_type"]], ["Severity", f["severity"].upper()],
          ["Threat actor", ", ".join(f["actors"]) or "not named in the evidence"],
          ["Malware / tools", ", ".join(f["malware"]) or "—"], ["Period", f"{first or '?'} → {last or '?'}"],
          ["Evidence analysed", f"{len(f['evidence'])} items: " + ", ".join(sorted({e['kind'] for e in f['evidence']}))],
          ["Verdict", f["verdict"]]]
    first_ev = next((t for t in f["timeline"] if t["date"][:10] == (first or "")[:10]), None)
    stats = [["First activity" + (f": {first_ev['event'][:70]}" if first_ev else ""), _dmy(first) or "unknown", ""],
             ["From first to last recorded activity", f"{days} days" if days is not None else "—", ""],
             ["ATT&CK techniques mapped" + (f" across {len(f['tactics'])} tactics" if f["tactics"] else ""), len(f["techniques"]), ""],
             [f"Indicators for hunting; {len(f['evidence'])} evidence items analysed", hunt_n, ""]]
    blocks = [{"t": "lead", "text": n["glance"]}, {"t": "stats", "items": stats}]
    if f.get("questions"):
        blocks.append({"t": "qa", "rows": f["questions"]})
    blocks += [{"t": "kv", "rows": kv},
               {"t": "callout", "tone": "red" if f["severity"] in ("critical", "high") else "amber", "title": "Verdict",
                "text": f["verdict"] + "."}]
    if f.get("domain_case"):
        blocks.append({"t": "callout", "tone": "amber", "title": "Key point for the report",
                       "text": "Domain membership and domain contact are different questions. Membership is shown in chapter 6; "
                               "whether the system was on the domain network on each attack date needs logs that cover those dates "
                               "(chapter 7)."})
    ch.append({"id": "c1", "title": "Case at a glance", "short": "Case at a glance", "blocks": blocks})
    # 2
    tl = _key_timeline([{"date": t["date"], "text": t["event"], "source": t["source"], "c": _tl_class(t)} for t in f["timeline"]])
    ch.append({"id": "c2", "title": "Attack timeline" + (f", {span}" if span else ""), "short": "Timeline", "blocks": [
        {"t": "lead", "text": n["timeline"]},
        {"t": "timeline", "items": tl} if tl else {"t": "p", "text": "No dated events were found in the evidence."}]})
    # 3
    blocks = [{"t": "lead", "text": n["flow"]}]
    if f["tactics"]:
        names = {t["id"]: t["name"] for t in f["techniques"]}
        blocks.append({"t": "flow", "steps": [dict(s, text="; ".join(f"{x} {names.get(x) or ''}".strip() for x in s["techniques"][:3]))
                                              for s in f["tactics"][:8]]})
        rows = [[t["tactic"], f"{t['id']} {t['name']}".strip(), ", ".join(t["sources"]),
                 "Direct" if any(x != "report" for x in t["sources"]) else "Supporting"] for t in f["techniques"]]
        for tac in ("Command and Control", "Exfiltration"):
            if tac not in [t["tactic"] for t in f["techniques"]]:
                rows.append([tac, "—", "no record in the evidence", "Not established"])
        blocks.append({"t": "table", "head": ["Tactic", "Technique", "Seen in", "Evidence"], "rows": rows,
                       "widths": [0.22, 0.42, 0.2, 0.16]})
    else:
        blocks.append({"t": "p", "text": "No ATT&CK technique could be mapped from the evidence."})
    if f["patterns"]:
        blocks += [{"t": "h3", "text": "Attack patterns described in the reports"},
                   {"t": "table", "head": ["Pattern", "Technique", "Evidence"],
                    "rows": [[p["name"], p.get("technique") or "", (p.get("evidence") or "")[:220]] for p in f["patterns"][:20]],
                    "widths": [0.3, 0.14, 0.56]}]
    ch.append({"id": "c3", "title": "Attack flow and ATT&CK mapping", "short": "Attack flow", "blocks": blocks})
    if f.get("kind") == "email":
        _email_chapters_for_case_study(f, ch, n)
        return d
    # 4
    a = f["audit"]
    tool = "WinAudit profile" if any("winaudit" in s.lower() for s in a["sources"]) else ("audit profile" if a["profile"] else "")
    blocks = [{"t": "lead", "text": n["system"]}]
    if a["profile"]:
        blocks.append({"t": "kv", "rows": a["profile"]})
        blocks.append({"t": "note", "text": "Source: " + ", ".join(a["sources"])})
    comps = (f["evtx_summary"]["stats"] or {}).get("computers") or {}
    if comps:
        blocks += [{"t": "h3", "text": "Computers in the event logs"},
                   {"t": "table", "head": ["Computer", "Events"], "rows": [[k, f"{v:,}"] for k, v in list(comps.items())[:15]],
                    "widths": [0.7, 0.3]}]
    assets = [x for x in f["assets"] if x["type"] in ("host", "internal_ip", "account", "internal_domain")]
    if assets:
        blocks += [{"t": "h3", "text": "Hosts, accounts and internal addresses in the evidence"},
                   {"t": "table", "head": ["Type", "Value"], "rows": [[x["type"].replace("_", " "), x["value"]] for x in assets[:30]],
                    "widths": [0.3, 0.7]}]
    ch.append({"id": "c4", "title": "The system" + (f": {tool}" if tool else ""), "short": "The system", "blocks": blocks})
    # 5
    blocks = [{"t": "lead", "text": n["findings"]}]
    rows = [[x["finding"], x["detail"], x["risk"]] for x in a["findings"]]
    rows += [[w["name"], (w.get("evidence") or "")[:200], "Reported"] for w in f["weaknesses"] if w["name"] not in {r[0] for r in rows}]
    if rows:
        blocks.append({"t": "table", "head": ["Finding", "Detail", "Risk"], "rows": rows, "widths": [0.3, 0.55, 0.15]})
    lf = [[x["title"], (x["first"] or "")[:16], x["severity"].title(), "logs" if x["source"] == "logs" else "event logs"]
          for x in f["findings"][:20]]
    if lf:
        blocks += [{"t": "h3", "text": "Findings in the logs"},
                   {"t": "table", "head": ["Finding", "First seen", "Severity", "Source"], "rows": lf, "widths": [0.52, 0.18, 0.14, 0.16]}]
    if not rows and not lf:
        blocks.append({"t": "p", "text": "No security findings: provide a system audit report and the event logs."})
    if f["not_seen"]:
        blocks += [{"t": "h3", "text": "Not seen in this evidence"}, {"t": "list", "items": f["not_seen"]}]
    blocks.append({"t": "callout", "tone": "amber", "title": "Handling",
                   "text": "Isolating the system, removing tasks or resetting accounts changes evidence. Image memory and "
                           "disk first, and act only with the incident lead's approval."})
    ch.append({"id": "c5", "title": "Security findings on the endpoint", "short": "Security findings", "blocks": blocks})
    # 6
    if f["domain_case"]:
        dom = f["audit"].get("domain") or next((x["value"] for x in f["assets"] if x["type"] == "internal_domain"), "the domain")
        blocks = [{"t": "dverdict", "label": "Domain PC", "text": f"{sysn} was a member of {dom}, as the evidence below shows."}]
        title, short = "Proof that the system was a domain member", "Domain proof"
    else:
        blocks, title, short = [], "Evidence and proof", "Proof"
    blocks.append({"t": "table", "head": ["Evidence", "Source", "Strength"],
                   "rows": [[p["evidence"], p["source"], p["strength"]] for p in f["proof"]], "widths": [0.58, 0.27, 0.15]}
                  if f["proof"] else {"t": "p", "text": "The evidence holds no direct proof items."})
    if f["domain_case"]:
        blocks.append({"t": "callout", "tone": "amber", "title": "Limit",
                       "text": "A domain user can log on with cached credentials while the computer is off the network, so "
                               "membership alone does not show that the computer reached a domain controller on a given date. "
                               "To tie a user profile to the exact account, confirm in the disk image that ProfileList maps the "
                               "account SID to its C:\\Users folder."})
    ch.append({"id": "c6", "title": title, "short": short, "blocks": blocks})
    # 7
    blocks = []
    if f["coverage"]:
        blocks.append({"t": "table", "head": ["Source", "File", "Events", "First", "Last"],
                       "rows": [[c["source"], c["file"], f"{c['events']:,}", c["first"], c["last"]] for c in f["coverage"]],
                       "widths": [0.18, 0.34, 0.12, 0.18, 0.18]})
    else:
        blocks.append({"t": "p", "text": "No logs were uploaded."})
    if f["monthly"]:
        srcs = sorted({s for m in f["monthly"].values() for s in m})[:6]
        blocks += [{"t": "h3", "text": "Events by month"},
                   {"t": "table", "head": ["Month"] + srcs, "rows": [[m] + [f"{v.get(s, 0):,}" for s in srcs] for m, v in f["monthly"].items()],
                    "widths": [0.2] + [0.8 / max(1, len(srcs))] * len(srcs)}]
    if f["evtx_summary"]["coverage_gaps"]:
        blocks += [{"t": "h3", "text": "Gaps in the event logs"}, {"t": "list", "items": f["evtx_summary"]["coverage_gaps"]}]
    n5719 = [x for x in ((f.get("evtx_summary") or {}).get("event_ids") or []) if str(x.get("eid")) == "5719"]
    if f["domain_case"]:
        blocks.append({"t": "callout", "tone": "blue", "title": "Why NETLOGON 5719 matters, and its limit",
                       "text": "Only a domain member logs 5719, so each one proves membership on that date and that no domain "
                               "controller answered at that boot. It can also appear briefly at start-up before the network link "
                               "is ready, so it supports, but does not prove, an off-network session."})
    ch.append({"id": "c7", "title": "Log coverage and domain contact" if f["domain_case"] else "Log coverage and contact",
               "short": "Log coverage", "blocks": blocks})
    # 8
    inds = [i for i in f["indicators"] if i["hunt"]] + [i for i in f["indicators"] if not i["hunt"]]
    blocks = [{"t": "table", "head": ["Type", "Indicator", "Context", "Seen in"],
               "rows": [[i["type"].replace("_", " "), i["value"], i["context"][:160], "; ".join(i["seen_in"]) or "reports only"]
                        for i in inds[:80]], "widths": [0.11, 0.3, 0.37, 0.22]} if inds else
              {"t": "p", "text": "No indicators of compromise were found."},
              {"t": "note", "text": "Private and trusted addresses are never listed as indicators. The indicators are in the "
                                    "portal's IoC feed and are matched against every log import."}]
    ch.append({"id": "c8", "title": "Indicators of compromise", "short": "Indicators", "blocks": blocks})
    # 9
    blocks = [{"t": "lead", "text": n["lessons"]}]
    if f["lessons"]:
        blocks.append({"t": "cards", "items": [_card(x) for x in f["lessons"][:10]]})
    if f["actions"]:
        blocks += [{"t": "h3", "text": "Open actions"},
                   {"t": "table", "head": ["Priority", "Action", "Why"], "rows": [[x["priority"], x["action"], x["why"]] for x in f["actions"]],
                    "widths": [0.11, 0.64, 0.25]}]
    lg = f["legal"]
    if lg["quoted"] or lg["suggested"]:
        blocks.append({"t": "callout", "tone": "blue", "title": "Legal sections",
                       "text": ("Quoted in the reports: " + ", ".join(lg["quoted"]) + ". " if lg["quoted"] else "") +
                               ("Suggested (verify with legal): " + ", ".join(lg["suggested"]) + "." if lg["suggested"] else "")})
    ch.append({"id": "c9", "title": "Lessons and open actions", "short": "Lessons", "blocks": blocks})
    return d


def _tl_class(t):
    ev = str(t.get("event") or "")
    if re.search(r"\b(report(ed)?|notif|cert-?in|collect(ed|ion)|winaudit|audit (ran|run)|triage|imag(ed|ing))\b", ev, re.I) \
            and t.get("source") != "report" or re.search(r"\breports? the compromise|\bcase (opened|reported)", ev, re.I):
        return "r"
    if t.get("source") == "report" or (t.get("severity") or "").lower() in ("critical", "high"):
        return "a"
    return "e"


def _key_timeline(items, limit=40):
    """The case study shows the key events (the forensic report keeps every one): all report and collection events,
    and the first event of each kind per day from the logs."""
    if len(items) <= limit:
        return items
    out, seen = [], set()
    for x in items:
        k = (x["date"][:10], x["c"], x["text"].split(" on ")[0][:40])
        if x["c"] == "r" or x["source"] == "report" or k not in seen:
            seen.add(k)
            out.append(x)
    if len(out) > limit:
        firsts, seen_d = [], set()
        for x in out:
            if x["c"] != "e" or (x["date"][:10], x["c"]) not in seen_d:
                seen_d.add((x["date"][:10], x["c"]))
                firsts.append(x)
        out = firsts[:limit]
    return out


def _card(x):
    a, _, b = str(x).partition(": ")
    return [a, b] if b and len(a) < 70 else ["Lesson", str(x)]


# ====================================================================== forensic report

def forensic_report(f, brand):
    n = f["narrative"]["sections"]
    m = f["meta"]
    d = _common(f, brand, "forensic_report")
    d.update({"series": "Digital Forensic Examination", "title": f"Forensic Report: {m['title']}",
              "subtitle": f"{f['crime_type']} — {f['system'] or 'affected system'}",
              "blurb": "What the evidence shows, how it was examined, what is proven and what is still missing.",
              "doc_label": "Forensic Report", "chapters": []})
    ch = d["chapters"]
    ch.append({"id": "f1", "title": "Case details and scope", "short": "Scope", "blocks": [
        {"t": "kv", "rows": [["Case", m["title"]], ["Reference", m["ref"] or "—"], ["System(s)", f["system"] or "—"],
                             ["Examination", f"build #{m['build']}, started {m['started']}, report {m['generated']}"],
                             ["Examiner", d["author"] or "—"], ["Evidence items", str(len(f["evidence"]))],
                             ["Type of crime", f["crime_type"]], ["Severity", f["severity"].upper()], ["Verdict", f["verdict"]]]},
        {"t": "h3", "text": "Questions examined"},
        {"t": "list", "items": ["Was the system compromised, and when?", "How did the attacker get in and what did they do?",
                                "Which indicators of compromise are present in the evidence?",
                                "Which accounts, hosts and data are affected?",
                                "What evidence is missing, and what must be collected next?"]}]
        + ([{"t": "h3", "text": "Analyst notes"}, {"t": "p", "text": m["notes"]}] if m["notes"] else [])})
    ch.append({"id": "f2", "title": "Evidence register and chain of custody", "short": "Evidence", "blocks": [
        {"t": "table", "head": ["ID", "File", "Type", "Size", "SHA-256", "Verified"],
         "rows": [[e["id"], e["name"] + (f" (in {e['parent']})" if e.get("parent") else ""), e["kind"], _size(e["bytes"]),
                   e["sha256"], "Yes" if e.get("unchanged") else ("—" if e.get("parent") else "No")] for e in f["evidence"]],
         "widths": [0.07, 0.26, 0.09, 0.09, 0.39, 0.1], "mono": [4]},
        {"t": "note", "text": "Each uploaded file was hashed (SHA-256) on intake and again after the examination; "
                              "'Verified: Yes' means the hash is unchanged. Archive members are hashed on extraction."}]})
    tools = ["Hashing: SHA-256 (Python hashlib) at intake and after the examination."]
    if f["documents"]:
        tools.append("Reports and images read with: " + ", ".join(sorted({x["method"] for x in f["documents"]})) + ".")
    if f["logs"].get("files"):
        tools.append(f"Log Analysis engine: rules, UEBA and correlation over {f['logs']['files']} log files "
                     f"({f['logs'].get('events', 0):,} events).")
    if f["evtx"].get("files"):
        tools.append(f"EVTX forensics: pure-Python .evtx reader and domain-compromise detections over {f['evtx']['files']} "
                     f"files ({f['evtx'].get('events', 0):,} records).")
    if f["hunt"]:
        tools.append(f"Threat hunting: events indexed (duplicates skipped), ATT&CK hunt packs, Sigma rules and IoC retro-hunt.")
    if f["image_hits"] or any(e["kind"] in ("memory", "disk") for e in f["evidence"]):
        tools.append("Memory / disk images: searched for the case indicators in ASCII and UTF-16 (byte offsets recorded).")
    tools.append("Narrative: " + (f"local AI model {f['narrative']['model']}, every sentence checked against the facts"
                                  f" ({f['narrative']['dropped']} unsupported sentences removed)"
                                  if f["narrative"]["model"] else "written from rules (no AI)") + ".")
    tools.append("All processing ran offline on the examiner's machine; the evidence was only read.")
    ch.append({"id": "f3", "title": "Methodology and tools", "short": "Method", "blocks": [{"t": "list", "items": tools}]})
    blocks = []
    for p in f["gaps"]:
        blocks += [{"t": "h3", "text": f"{p['name']} — {p['provided']} of {p['total']} provided"},
                   {"t": "table", "head": ["Priority", "Evidence", "Provided", "Files"],
                    "rows": [[i["priority"], i["what"], "Yes" if i["provided"] else "No", ", ".join(i["files"][:4])] for i in p["items"]],
                    "widths": [0.1, 0.42, 0.12, 0.36]}]
    ch.append({"id": "f4", "title": "Collection completeness", "short": "Completeness", "blocks": blocks})
    blocks = []
    for x in f["findings"][:30]:
        rows = [["Severity", x["severity"].upper()], ["Source", "uploaded logs" if x["source"] == "logs" else "event logs (.evtx)"],
                ["When", f"{x['first'] or '?'} → {x['last'] or '?'}"], ["Events", str(x["count"] or "—")]]
        if x["technique"]:
            rows.append(["ATT&CK", x["technique"]])
        for k in ("hosts", "users", "ips"):
            if x[k]:
                rows.append([k.title() if k != "ips" else "IP addresses", ", ".join(map(str, x[k][:10]))])
        blocks += [{"t": "h3", "text": x["title"]}, {"t": "kv", "rows": rows}]
        if x["description"]:
            blocks.append({"t": "p", "text": x["description"][:600]})
        if x["evidence"]:
            blocks.append({"t": "code", "lines": x["evidence"]})
    if f["audit"]["findings"]:
        blocks += [{"t": "h3", "text": "System audit findings"},
                   {"t": "table", "head": ["Finding", "Detail", "Risk"], "rows": [[a["finding"], a["detail"], a["risk"]] for a in f["audit"]["findings"]],
                    "widths": [0.3, 0.55, 0.15]}]
    if f["documents"]:
        blocks += [{"t": "h3", "text": "Reports and images read"},
                   {"t": "table", "head": ["Evidence", "Document", "Read with", "Characters"],
                    "rows": [[x["ev"], x["name"], x["method"], f"{x['chars']:,}"] for x in f["documents"]], "widths": [0.1, 0.45, 0.27, 0.18]}]
    if not blocks:
        blocks.append({"t": "p", "text": "The examination found no malicious activity in the uploaded evidence."})
    ch.append({"id": "f5", "title": "Examination findings", "short": "Findings", "blocks": blocks})
    ch.append({"id": "f6", "title": "Timeline of events", "short": "Timeline", "blocks": [
        {"t": "table", "head": ["Date", "Event", "Source"], "rows": [[t["date"], t["event"], t["source"]] for t in f["timeline"]],
         "widths": [0.2, 0.6, 0.2]} if f["timeline"] else {"t": "p", "text": "No dated events."}]})
    blocks = [{"t": "table", "head": ["Type", "Indicator", "Named in", "Found in the evidence", "Reputation"],
               "rows": [[i["type"], i["value"], ", ".join(i["sources"]), "; ".join(i["seen_in"]) or "not found", _rep(i)]
                        for i in f["indicators"] if i["hunt"] or i["seen_in_evidence"]][:100], "widths": [0.1, 0.3, 0.15, 0.3, 0.15]}]
    blocks += _rep_note(f)
    for evid, hits in f["image_hits"].items():
        e = next((x for x in f["evidence"] if x["id"] == evid), {"name": evid})
        if hits:
            blocks += [{"t": "h3", "text": f"Image {e['name']}"},
                       {"t": "table", "head": ["Indicator", "Count", "First offsets", "Encoding"],
                        "rows": [[v, str(h["count"]), ", ".join(f"{o:,}" for o in h["offsets"]), ", ".join(h["encodings"])]
                                 for v, h in hits.items()], "widths": [0.4, 0.1, 0.32, 0.18]}]
    ch.append({"id": "f7", "title": "Indicators and where they were found", "short": "Indicators", "blocks": blocks})
    c = f["conclusions"]
    ch.append({"id": "f8", "title": "Conclusions", "short": "Conclusions", "blocks": [
        {"t": "lead", "text": n["conclusion"]},
        {"t": "h3", "text": "Proven by the evidence"}, {"t": "list", "items": c["proven"] or ["Nothing is proven by the uploaded evidence alone."]},
        {"t": "h3", "text": "Supported (by the reports, not by the evidence itself)"}, {"t": "list", "items": c["supported"] or ["—"]},
        {"t": "h3", "text": "Not determined"}, {"t": "list", "items": c["not_determined"] or ["—"]},
        {"t": "callout", "tone": "red" if f["severity"] in ("critical", "high") else "amber", "title": "Verdict", "text": f["verdict"] + "."}]})
    import compromise_guide
    kinds = {e["kind"] for e in f["evidence"]}
    nxt = []
    if "memory" in kinds:
        nxt.append("Analyse the memory image with Volatility 3 (pslist, pstree, cmdline, netscan, malfind, svcscan) and YARA.")
    if "disk" in kinds:
        nxt.append("Build a super-timeline from the disk image (Plaso / log2timeline; MFTECmd, PECmd, AmcacheParser, LECmd).")
    for p in f["gaps"]:
        for i in p["items"]:
            if not i["provided"] and i["priority"] in ("P1", "P2"):
                nxt.append(f"Collect {i['what'].lower()} ({p['name']}): {i['why']}")
    ch.append({"id": "f9", "title": "Recommendations and next forensic steps", "short": "Next steps", "blocks": [
        {"t": "table", "head": ["Priority", "Action", "Why"], "rows": [[x["priority"], x["action"], x["why"]] for x in f["actions"]],
         "widths": [0.11, 0.64, 0.25]} if f["actions"] else {"t": "p", "text": "No actions."},
        {"t": "h3", "text": "Next forensic steps"}, {"t": "list", "items": nxt[:20] or ["None: the evidence set is complete."]}]})
    cmds = []
    for p in f["gaps"]:
        for i in p["items"]:
            if not i["provided"] and i["priority"] in ("P1", "P2"):
                cmds += [{"t": "h3", "text": f"[{i['priority']}] {i['what']} — {p['name']}"}, {"t": "code", "lines": i["how"]}]
    if cmds:
        ch.append({"id": "fa", "title": "Annexure A: commands to collect the missing evidence", "short": "Annexure",
                   "blocks": [{"t": "p", "text": "Every command only reads. Run from external media, write to external media, "
                                                 "hash the output and record it in the chain of custody."}] + cmds})
    _ = compromise_guide
    return d


# ====================================================================== HTML

CSS = """
:root{color-scheme:light dark;
--stage:light-dark(#eef2f7,#0e141b);--bar:light-dark(#ffffff,#141c25);--barline:light-dark(#dde3ea,#253140);--barink:light-dark(#0f172a,#e6edf5);
--ink:#0f172a;--muted:#475569;--line:#e2e8f0;--soft:#f1f5f9;--navy:#0b2350;--navy2:#06275e;
--blue:#0b57d0;--blue2:#0842a0;--sky:#e8f0fe;--green:#15803d;--gsoft:#ecfdf3;--red:#c62828;--rsoft:#fdecec;--amber:#b45309;--asoft:#fff7e6;--gold:#d4a017;--gold2:#f3c74d;
--bf:"Noto Sans","Segoe UI",system-ui,-apple-system,Arial,sans-serif;--tf:"Noto Serif",Georgia,Cambria,"Times New Roman",serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;margin:0;padding:0;min-width:0}
html{scroll-padding-top:72px}
body{background:var(--stage);color:var(--barink);font:16px/1.55 var(--bf);overflow-x:clip;-webkit-font-smoothing:antialiased;
background-image:radial-gradient(light-dark(#d6dde6,#1c2632) 1px,transparent 1px);background-size:22px 22px}
.top{position:sticky;top:0;z-index:20;background:var(--bar);border-bottom:1px solid var(--barline);padding:10px max(5vw,16px);display:flex;align-items:center;gap:12px}
.top b{font:700 15px var(--tf);white-space:nowrap}
.top small{display:block;font-size:13px;color:light-dark(#475569,#9fb0c3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.top img{height:38px;width:auto;flex:none}
.scroll{display:flex;gap:6px;overflow-x:auto;padding:8px max(5vw,16px);background:var(--bar);border-bottom:1px solid var(--barline);scrollbar-width:thin}
.scroll a{flex:none;font:600 13px var(--bf);color:light-dark(var(--blue2),#8ab4f8);text-decoration:none;border:1px solid var(--barline);border-radius:16px;padding:6px 12px;min-height:34px;display:inline-flex;align-items:center}
.scroll a:hover,.scroll a:focus-visible{border-color:var(--blue);outline:none}
main{padding:24px max(5vw,16px) 48px;display:flex;flex-direction:column;align-items:center;gap:28px}
.page{width:100%;max-width:820px;background:#fff;color:var(--ink);color-scheme:light;border-radius:4px;box-shadow:0 10px 30px rgba(15,23,42,.18),0 1px 3px rgba(15,23,42,.12);position:relative;overflow:hidden}
.cls{text-align:center;font:700 12px/24px var(--bf);letter-spacing:2px;color:var(--red)}
.ph{margin:0 clamp(18px,5vw,48px);display:flex;justify-content:space-between;gap:10px;border-bottom:1px solid var(--line);font:500 13px/30px var(--bf);color:var(--muted)}
.ph span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ph b{color:var(--blue2);font-weight:600}
.pb{padding:18px clamp(18px,5vw,48px) 22px}
.pf{margin:0 clamp(18px,5vw,48px);border-top:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:10px;font:500 13px/34px var(--bf);color:var(--muted)}
.pf .c{color:var(--red);font-weight:700;letter-spacing:1.5px}
.pf .n{font:600 13px var(--bf);color:var(--ink);background:var(--soft);border-radius:10px;padding:1px 10px;line-height:20px}
.pf .o{flex:1;text-align:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:12px}
h2{font:700 clamp(22px,3.4vw,28px)/1.2 var(--tf);color:var(--navy);padding-bottom:8px;margin-bottom:10px;border-bottom:2px solid var(--navy);display:flex;gap:12px;align-items:baseline}
h2 i{font-style:normal;color:var(--blue)}
h3{font:700 17px/1.3 var(--tf);color:var(--navy);margin:20px 0 8px;position:relative;padding-left:12px}
h3::before{content:"";position:absolute;left:0;top:3px;bottom:3px;width:4px;border-radius:2px;background:linear-gradient(180deg,var(--blue),#5b8fe6)}
p{margin-bottom:10px;text-align:justify;hyphens:auto}
.lead{font-size:17px;color:#1e293b}
.mut{color:var(--muted)}
ul.b{list-style:none;margin:0 0 10px}
ul.b li{position:relative;padding-left:18px;margin-bottom:6px}
ul.b li::before{content:"";position:absolute;left:3px;top:10px;width:6px;height:6px;border-radius:50%;background:var(--blue)}
code{font:14px/1.4 ui-monospace,Consolas,monospace;background:var(--soft);border-radius:4px;padding:1px 5px;overflow-wrap:anywhere}
pre{background:#0f172a;color:#e2e8f0;border-radius:8px;padding:10px 12px;font:12.5px/1.5 ui-monospace,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:8px 0 12px}
.note{border-radius:10px;padding:12px 14px;margin:12px 0;background:var(--sky);color:#102a5c;border-left:4px solid var(--blue)}
.note.red{background:var(--rsoft);color:#5f1313;border-left-color:#dc3b3b}.note.green{background:var(--gsoft);color:#0f3d22;border-left-color:#22a35a}.note.amber{background:var(--asoft);color:#5a3306;border-left-color:#e08a17}
.note b{color:inherit}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:14px 0}
.stat{background:var(--sky);border-radius:10px;padding:12px}
.stat b{display:block;font:700 24px/1.15 var(--bf);color:var(--blue2);overflow-wrap:anywhere}
.stat span{font-size:13px;line-height:1.35;display:block;color:#334155;margin-top:3px}
.tw{overflow-x:auto;border-radius:10px;border:1px solid #dbe5f3;box-shadow:0 1px 2px rgba(15,42,92,.06),0 4px 14px rgba(15,42,92,.07);margin:10px 0 14px}
table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.42}
th{background:linear-gradient(180deg,var(--blue),var(--blue2));color:#fff;font-weight:600;text-align:left;padding:8px 10px}
td{padding:7px 10px;border-bottom:1px solid #e6edf7;vertical-align:top;overflow-wrap:anywhere}
tr:nth-child(even) td{background:#f5f8fe}
tr:last-child td{border-bottom:0}
td.k{font-weight:600;color:var(--navy);background:#eef3fc!important;width:30%}
td.mono{font:12.5px ui-monospace,Consolas,monospace}
.tag{display:inline-block;font:700 12px/20px var(--bf);padding:0 8px;border-radius:10px;white-space:nowrap}
.t-d{background:#dcfce7;color:#166534}.t-s{background:#dbeafe;color:#1d4ed8}.t-i{background:#fef3c7;color:#92400e}.t-n{background:#fee2e2;color:#991b1b}
.t-h{background:#fee2e2;color:#991b1b}.t-m{background:#ffedd5;color:#9a3412}.t-l{background:#e0f2fe;color:#075985}
.g2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:10px 0}
.card{border:1px solid var(--line);border-radius:10px;padding:12px 14px;background:#fff}
.card b.t{display:block;font:600 15px var(--bf);color:var(--navy);margin-bottom:3px}
.card .d{font-size:14px;color:var(--muted);line-height:1.45}
.cover,.back{background:linear-gradient(165deg,var(--navy) 0%,var(--blue2) 58%,var(--navy2) 100%);color:#fff}
.cover .cls,.back .cls{color:#ffb4b4}
.cv{padding:clamp(28px,6vw,64px) clamp(22px,6vw,64px) 28px;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:24px;align-items:center}
.cv .org{font:600 13px var(--bf);letter-spacing:.6px;color:var(--gold2)}
.cv .brand{display:flex;align-items:center;gap:10px;margin-bottom:14px}.cv .brand img{height:48px;width:auto}.cv .brand b{font:700 15px var(--tf)}
.cv h1{font:700 clamp(32px,5.6vw,48px)/1.08 var(--tf);margin:14px 0 6px;text-shadow:0 2px 10px rgba(0,0,0,.25);overflow-wrap:anywhere}
.cv .sub{font:600 clamp(18px,3vw,22px)/1.3 var(--tf);color:var(--gold2)}
.cv .sub::after{content:"";display:block;width:70px;height:3px;border-radius:2px;background:var(--gold);margin-top:14px}
.cv p{color:#c7d6f2;margin-top:14px;text-align:left}
.cv .case{display:inline-block;margin:16px 6px 0 0;border:1px solid rgba(255,255,255,.3);border-radius:18px;padding:6px 14px;font:600 14px var(--bf);background:rgba(255,255,255,.08)}
.cv svg{width:100%;height:auto;display:block}
.cv .auth{margin-top:22px;padding-left:12px;border-left:3px solid var(--gold);font:500 13px/1.4 var(--bf);color:#c7d6f2}
.cv .auth b{display:block;font:700 19px var(--tf);color:#fff;margin-top:2px}.cv .auth span{color:var(--gold2);font-weight:600}
.cvf{margin:0 clamp(22px,6vw,64px);border-top:1px solid rgba(255,255,255,.22);display:flex;flex-wrap:wrap;gap:6px 18px;justify-content:space-between;font:500 13px/1.5 var(--bf);color:#b8c8e8;padding:12px 0 18px}
.cvf b{color:#fff}
.back .bq{padding:clamp(36px,7vw,72px) clamp(22px,6vw,64px);text-align:center}
.back .bq b{display:block;font:700 clamp(24px,4vw,30px) var(--tf)}
.back .bq i{display:block;font:italic 500 16px var(--tf);color:var(--gold2);margin-top:6px}
.back .bh{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:26px;text-align:left}
.back .bh div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:10px;padding:12px}
.back .bh b{font:700 15px var(--bf)}.back .bh span{display:block;font-size:13px;color:#dbe7ff;margin-top:3px}
.back .bn{font-size:12.5px;color:#c7d6f2;margin-top:22px}
.toc{columns:2;column-gap:28px}
.toc a{display:flex;align-items:baseline;gap:8px;padding:9px 2px;border-bottom:1px solid var(--line);text-decoration:none;color:#1e293b;break-inside:avoid;min-height:44px}
.toc a em{font-style:normal;font-weight:700;color:var(--blue);min-width:26px}
.toc a span{flex:1}
.toc a:hover span,.toc a:focus-visible span{color:var(--blue2);text-decoration:underline}
.strip{position:relative;height:74px;margin:8px 0 4px}
.strip .ax{position:absolute;left:0;right:0;top:34px;height:4px;border-radius:2px;background:#dbe5f3}
.strip .m{position:absolute;top:44px;font:600 12px var(--bf);color:var(--muted);transform:translateX(-50%);white-space:nowrap}
.strip .tk{position:absolute;top:30px;width:1px;height:12px;background:#b6c6de}
.strip .dt{position:absolute;width:14px;height:14px;border-radius:50%;transform:translate(-50%,0);border:2px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.25)}
.strip .a{top:12px;background:var(--red)}.strip .e{top:29px;background:var(--blue)}.strip .r{top:12px;background:var(--gold)}
.key{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;color:var(--muted);margin-bottom:8px}
.key i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.tl{list-style:none;border-left:3px solid #dbe5f3;margin:6px 0 6px 8px}
.tl li{position:relative;padding:4px 0 10px 20px}
.tl li::before{content:"";position:absolute;left:-9px;top:9px;width:15px;height:15px;border-radius:50%;border:3px solid #fff;box-shadow:0 0 0 1px #c9d8f2;background:var(--blue)}
.tl li.a::before{background:var(--red)}.tl li.r::before{background:var(--gold)}
.tl b{color:var(--navy)}.tl .w{font:700 13px var(--bf);color:var(--muted);display:block}
.flow{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:12px 0}
.fs{border:1px solid #dbe5f3;border-top:4px solid var(--blue);border-radius:10px;padding:10px;background:#fff;box-shadow:0 2px 6px rgba(15,42,92,.08)}
.fs .n{font:700 12px var(--bf);color:var(--blue)}
.fs b{display:block;font:600 14px/1.3 var(--bf);color:var(--navy);margin:2px 0 4px}
.fs span{display:block;font-size:13px;color:var(--muted);line-height:1.4}
.fs.x{border-top-color:var(--red)}.fs.x .n{color:var(--red)}.fs.g{border-top-color:#94a3b8;opacity:.75}
.verdict{display:grid;grid-template-columns:auto minmax(0,1fr);gap:14px;align-items:center;background:linear-gradient(90deg,var(--navy),var(--blue));color:#fff;border-radius:12px;padding:16px 18px;margin:12px 0}
.verdict .v{font:700 22px var(--tf);color:var(--gold2);white-space:nowrap}
.verdict p{margin:0;text-align:left;color:#e6eefc}
.verdict.red{background:linear-gradient(90deg,#5f1313,#c62828)}.verdict.amber{background:linear-gradient(90deg,#5a3306,#b45309)}
.meter{height:8px;border-radius:4px;background:rgba(255,255,255,.25);margin-top:8px;overflow:hidden}.meter i{display:block;height:100%;background:var(--gold2)}
.bars{margin:8px 0 12px}
.bar{display:grid;grid-template-columns:90px minmax(0,1fr) 44px;gap:8px;align-items:center;font-size:14px;margin-bottom:5px}
.bar div{height:14px;border-radius:3px;background:var(--soft)}
.bar div i{display:block;height:100%;border-radius:3px;background:var(--navy)}
.bar b{text-align:right;color:var(--navy)}
ol.path{list-style:none;margin:10px 0;padding:0;counter-reset:hop}
ol.path li{position:relative;padding:8px 10px 8px 40px;border-left:3px solid var(--blue);margin-left:12px;counter-increment:hop}
ol.path li:before{content:counter(hop);position:absolute;left:-14px;top:8px;width:24px;height:24px;border-radius:50%;background:var(--blue);color:#fff;font:700 12px/24px var(--bf);text-align:center}
ol.path li.red{border-left-color:var(--red)}ol.path li.red:before{background:var(--red)}
ol.path li.amber{border-left-color:var(--amber)}ol.path li.amber:before{background:var(--amber)}
ol.path li.green{border-left-color:var(--green)}ol.path li.green:before{background:var(--green)}
ol.path b{display:block;font:600 14px var(--bf);color:var(--ink);overflow-wrap:anywhere}ol.path span{display:block;font:12.5px ui-monospace,Consolas,monospace;color:var(--muted);overflow-wrap:anywhere}
ol.path em{display:block;font-style:normal;font-size:12.5px;color:var(--amber)}
@media (max-width:700px){
.cv{grid-template-columns:minmax(0,1fr)}.cv svg{max-width:300px;margin:0 auto}
.stats{grid-template-columns:repeat(2,minmax(0,1fr))}
.g2,.back .bh{grid-template-columns:minmax(0,1fr)}
.toc{columns:1}.flow{grid-template-columns:minmax(0,1fr)}
.strip .m{font-size:11px}table{font-size:13px}
.stack thead{display:none}.stack tr{display:grid;padding-block:8px}.stack td{display:flow-root;border:0;padding:3px 10px;padding-inline-start:8.5em;text-align:start;background:transparent!important}
.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;white-space:normal;font-weight:600;color:var(--navy)}
.stack td:empty{display:none}.stack tr:nth-child(even){background:#f5f8fe}.stack td.k{width:auto}
p{text-align:left}}
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
@media print{body{background:#fff}.top,.scroll{display:none}main{padding:0;gap:0}.page{box-shadow:none;border-radius:0;max-width:none;break-after:page}
th,.cls,.cover,.back,.tag,.note,.stat,.verdict,.fs,.strip .dt{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""

STRENGTH_TAG = {"direct": "t-d", "proven": "t-d", "supporting": "t-s", "supporting (stated)": "t-s", "inference": "t-i",
                "not established": "t-n", "not shown": "t-n", "critical": "t-h", "high": "t-h", "p1": "t-h", "medium": "t-m",
                "p2": "t-m", "low": "t-l", "p3": "t-l", "info": "t-s"}
TONE_TAG = {"red": "t-h", "amber": "t-m", "green": "t-d", "blue": "t-s"}
TAG_COLS = CHIP_COLS + ("evidence", "strength", "risk", "priority")
COVER_SVG = """<svg viewBox="0 0 300 300" role="img" aria-label="{label}">
<defs><linearGradient id="scr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b3f86"/><stop offset="1" stop-color="#0b2350"/></linearGradient>
<linearGradient id="srv" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e8eefb"/><stop offset="1" stop-color="#b9c9ea"/></linearGradient></defs>
<circle cx="150" cy="150" r="140" fill="rgba(255,255,255,.06)" stroke="rgba(243,199,77,.5)" stroke-width="2"/>
<ellipse cx="150" cy="252" rx="112" ry="12" fill="rgba(0,0,0,.25)"/>
<rect x="182" y="96" width="70" height="150" rx="8" fill="url(#srv)"/><rect x="182" y="96" width="12" height="150" rx="6" fill="#9fb3dd"/>
<g fill="#0b2350"><rect x="200" y="112" width="42" height="12" rx="3"/><rect x="200" y="132" width="42" height="12" rx="3"/><rect x="200" y="152" width="42" height="12" rx="3"/></g>
<g fill="#22c55e"><circle cx="236" cy="118" r="2.5"/><circle cx="236" cy="138" r="2.5"/></g><circle cx="236" cy="158" r="2.5" fill="#f3c74d"/>
<text x="217" y="226" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" font-weight="700" fill="#0b2350">{server}</text>
<rect x="40" y="110" width="120" height="84" rx="8" fill="#dbe5f7"/><rect x="47" y="117" width="106" height="68" rx="4" fill="url(#scr)"/>
<rect x="88" y="194" width="24" height="30" fill="#b9c9ea"/><rect x="66" y="222" width="68" height="10" rx="5" fill="#dbe5f7"/>
<rect x="58" y="130" width="54" height="6" rx="3" fill="#5b8fe6"/><rect x="58" y="142" width="74" height="6" rx="3" fill="#3a63b0"/><rect x="58" y="154" width="40" height="6" rx="3" fill="#3a63b0"/>
<rect x="108" y="158" width="38" height="20" rx="3" fill="#c62828"/><text x="127" y="172" text-anchor="middle" font-family="Arial,sans-serif" font-size="11" font-weight="700" fill="#fff">{badge}</text>
<path d="M160 150 C172 150 172 140 182 140" stroke="#f3c74d" stroke-width="3" fill="none" stroke-dasharray="6 5"/>
<path d="M100 110 C100 70 70 54 46 40" stroke="#ff6b6b" stroke-width="3" fill="none"/>
<circle cx="40" cy="36" r="16" fill="#c62828"/><path d="M33 36h14M40 29v14" stroke="#fff" stroke-width="3" transform="rotate(45 40 36)"/>
<text x="64" y="30" font-family="Arial,sans-serif" font-size="12" font-weight="600" fill="#ffd2d2">{threat}</text></svg>"""
STACK_JS = ("<script>for(const t of document.querySelectorAll('table.stack')){const h=[...t.querySelectorAll('thead th')].map(x=>x.textContent);"
            "for(const r of t.querySelectorAll('tbody tr')){let i=0;for(const c of r.cells){c.dataset.l=h[i]||'';i+=c.colSpan||1}}}</script>")


def _tag(v, col=""):
    s = str(v if v is not None else "")
    key = s.strip().lower()
    cls = STRENGTH_TAG.get(key)
    if not cls and col.lower() in TAG_COLS and key in RISK_WORDS:
        cls = TONE_TAG.get(RISK_WORDS[key])
    return f'<span class="tag {cls}">{_e(s)}</span>' if cls and (col.lower() in TAG_COLS or key in STRENGTH_TAG and len(s) < 20) else None


def _cell_html(v, col, mono=False):
    t = _tag(v, col or "")
    if t:
        return f"<td>{t}</td>"
    return f'<td class="mono">{_e(v)}</td>' if mono else f"<td>{_e(v if v is not None else '')}</td>"


def _ts(d):
    try:
        return datetime.strptime(str(d)[:10], "%Y-%m-%d")
    except ValueError:
        return None


def _strip_html(items):
    pts = [(c, _ts(d)) for c, d in items if _ts(d)]
    if len(pts) < 2:
        return ""
    lo, hi = min(p[1] for p in pts), max(p[1] for p in pts)
    start = datetime(lo.year, lo.month, 1)
    end = datetime(hi.year + (hi.month == 12), hi.month % 12 + 1, 1)
    span = (end - start).total_seconds() or 1
    pct = lambda d: f"{max(0, min(100, (d - start).total_seconds() / span * 100)):.2f}%"
    h, m = [], start
    months = 0
    while m < end and months < 36:
        nxt = datetime(m.year + (m.month == 12), m.month % 12 + 1, 1)
        h.append(f'<span class="tk" style="left:{pct(m)}"></span>')
        mid = m + (nxt - m) / 2
        months += 1
        m = nxt
        if months <= 12 or months % 3 == 1:
            h.append(f'<span class="m" style="left:{pct(mid)}">{mid.strftime("%b" if lo.year == hi.year else "%b %y")}</span>')
    seen = set()
    for c, d in pts:
        k = (c, d.date())
        if k not in seen:
            seen.add(k)
            h.append(f'<span class="dt {c}" style="left:{pct(d)}"></span>')
    return f'<div class="strip" aria-hidden="true"><div class="ax"></div>{"".join(h)}</div>'


def _table_html(head, rows, mono=(), stack=True):
    th = "".join(f"<th>{_e(x)}</th>" for x in head)
    body = "".join("<tr>" + "".join(_cell_html(c, head[i] if i < len(head) else "", i in mono) for i, c in enumerate(r)) + "</tr>"
                   for r in rows)
    cl = ' class="stack"' if stack else ""
    return f'<div class="tw"><table{cl}><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def _block_html(b):
    t = b["t"]
    if t == "p":
        return f"<p>{_e(b['text'])}</p>"
    if t == "lead":
        return f'<p class="lead">{_e(b["text"])}</p>'
    if t == "note":
        return f'<p class="mut">{_e(b["text"])}</p>'
    if t == "h3":
        return f"<h3>{_e(b['text'])}</h3>"
    if t == "list":
        return '<ul class="b">' + "".join(f"<li>{_e(x)}</li>" for x in b["items"]) + "</ul>"
    if t == "kv":
        return '<div class="tw"><table><tbody>' + "".join(
            f'<tr><td class="k">{_e(k)}</td>{_cell_html(v, "")}</tr>' for k, v in b["rows"]) + "</tbody></table></div>"
    if t == "table":
        return _table_html(b["head"], b["rows"], set(b.get("mono") or []))
    if t == "qa":
        return _table_html(["Question", "Answer", "Evidence"], b["rows"]).replace("<tr><td>", '<tr><td class="k">')
    if t == "stats":
        return '<div class="stats">' + "".join(f'<div class="stat"><b>{_e(v)}</b><span>{_e(a)}{(" " + _e(s)) if s else ""}</span></div>'
                                               for a, v, s in b["items"]) + "</div>"
    if t == "callout":
        tone = b.get("tone", "blue")
        return f'<div class="note {tone if tone in ("red", "amber", "green") else ""}"><b>{_e(b["title"])}.</b> {_e(b["text"])}</div>'
    if t == "flow":
        steps = b["steps"]
        return '<div class="flow">' + "".join(
            f'<div class="fs {"g" if s.get("absent") else "x"}"><span class="n">Step {i}</span><b>{_e(s["tactic"])}</b>'
            f'<span>{_e(s.get("text") or ", ".join(s["techniques"][:6]))}</span></div>' for i, s in enumerate(steps, 1)) + "</div>"
    if t == "timeline":
        key = ('<div class="key"><span><i style="background:var(--red)"></i>Attack activity</span><span><i style="background:var(--blue)"></i>'
               'Evidence (logs, system)</span><span><i style="background:var(--gold)"></i>Report and collection</span></div>')
        items = "".join(f'<li class="{x["c"]}"><span class="w">{_e(x["date"])}</span>{_e(x["text"])}'
                        + (f' <span class="mut">({_e(x["source"])})</span>' if x.get("source") else "") + "</li>" for x in b["items"])
        return key + _strip_html([(x["c"], x["date"]) for x in b["items"]]) + f'<ol class="tl">{items}</ol>'
    if t == "cards":
        return '<div class="g2">' + "".join(f'<div class="card"><b class="t">{_e(c[0])}</b><div class="d">{_e(c[1])}</div></div>'
                                            for c in b["items"]) + "</div>"
    if t == "bars":
        mx = max([v for _, v in b["items"]] + [1])
        return '<div class="bars">' + "".join(f'<div class="bar"><span>{_e(k)}</span><div><i style="width:{v / mx * 100:.0f}%"></i></div><b>{v:,}</b></div>'
                                              for k, v in b["items"]) + "</div>"
    if t == "dverdict":
        return (f'<div class="verdict {b.get("tone", "")}"><span class="v">{_e(b["label"])}</span><p>{_e(b["text"])}</p></div>')
    if t == "code":
        return "<pre>" + _e("\n".join(b["lines"])) + "</pre>"
    if t == "verdict":
        tone = {"Malicious": "red", "Suspicious": "amber"}.get(b["verdict"], "")
        sc = max(0, min(100, int(b.get("score") or 0)))
        return (f'<div class="verdict {tone}"><span class="v">{_e(b["verdict"])}</span><p>{_e(b.get("label") or "Verdict")}: '
                f'{_e(b.get("kind") or "")}. {_e(b.get("text") or "")} Risk score <b>{sc}</b> / 100.'
                f'<span class="meter" style="display:block"><i style="width:{sc}%"></i></span></p></div>')
    if t == "path":
        items = "".join(f'<li class="{_e(x.get("tone") or "")}"><b>{_e(x["title"])}</b><span>{_e(x.get("sub") or "")}</span>'
                        + (f'<em>{_e(x["note"])}</em>' if x.get("note") else "") + "</li>" for x in b["steps"])
        return f'<ol class="path">{items}</ol>'
    return ""


def lower_block(b):
    """New handbook blocks -> the plain blocks the Markdown and PDF renderers know."""
    t = b["t"]
    if t == "qa":
        return {"t": "table", "head": ["Question", "Answer", "Evidence"], "rows": b["rows"], "widths": [0.32, 0.53, 0.15]}
    if t == "timeline":
        return {"t": "table", "head": ["Date", "What happened", "Source"], "rows": [[x["date"], x["text"], x.get("source", "")] for x in b["items"]],
                "widths": [0.18, 0.62, 0.2]}
    if t == "cards":
        return {"t": "list", "items": [f"{a}: {d}" for a, d in b["items"]]}
    if t == "bars":
        return {"t": "table", "head": ["", "Count"], "rows": [[k, f"{v:,}"] for k, v in b["items"]], "widths": [0.6, 0.4]}
    if t == "dverdict":
        return {"t": "callout", "tone": b.get("tone") or "blue", "title": b["label"], "text": b["text"]}
    return b


def _initials(s):
    w = [x for x in re.findall(r"[A-Za-z]+", s or "") if x.lower() not in ("the", "of", "and", "a", "an", "on", "in", "case", "study")]
    return ("".join(x[0] for x in w[:2]) or "CS").upper()


def to_html(doc, brand=None):
    t = doc.get("theme") or _theme(brand)
    cls = doc["classification"]
    label = doc["doc_label"]
    title = doc["title"]
    prim = t.get("primary") or "#0b2350"
    gold = t.get("highlight") or "#d4a017"
    theme_css = (f":root{{--navy:{_mix(prim, '#000000', 0.25)};--navy2:{_mix(prim, '#000000', 0.4)};--blue:{_mix(prim, '#ffffff', 0.18)};"
                 f"--blue2:{prim};--sky:{_mix(prim, '#ffffff', 0.9)};--gold:{gold};--gold2:{_mix(gold, '#ffffff', 0.3)}}}")
    author = doc.get("author") or ""
    role = doc.get("author_role_title") or ""
    by = "Case study completed by" if doc["kind"] == "case_study" else "Prepared by"
    edition = t.get("version") or "1.0"
    when = _month(doc["generated"]) or doc["generated"][:7]
    period = doc.get("period") or {}
    per = " to ".join(x for x in (_dmy(period.get("first")), _dmy(period.get("last"))) if x)
    meta = " · ".join(x for x in (doc.get("reg_no"), doc["ref"], doc["system"], cls.title()) if x)
    chapters = doc["chapters"]
    nav = "".join(f'<a href="#{c["id"]}">{_num(c, i)} {_e(c["short"])}</a>' for i, c in enumerate(chapters, 1))
    org = t.get("org") or ""
    foot = _e(" · ".join(x for x in (org, t.get("footer")) if x))
    logo = f'<img src="{t["logo"]}" alt="">' if t.get("logo") else ""
    shield = (f'<svg width="34" height="38" viewBox="0 0 34 38" aria-hidden="true"><path d="M17 1 32 6v11c0 10-6.5 16.5-15 20C8.5 33.5 2 27 2 17V6Z" '
              f'fill="{_e(_mix(prim, "#000000", 0.25))}" stroke="{_e(gold)}" stroke-width="2"/><text x="17" y="24" text-anchor="middle" '
              f'font-family="Georgia,serif" font-weight="700" font-size="13" fill="{_e(_mix(gold, "#ffffff", 0.3))}">{_e(_initials(title))}</text></svg>')
    svg = COVER_SVG.format(label=_e(doc.get("cover_label") or "Drawing of a compromised workstation, a server and a hostile link from outside"),
                           server=_e(doc.get("cover_server") or "DC"), badge=_e(doc.get("cover_badge") or ".exe"),
                           threat=_e(doc.get("cover_threat") or "Attacker"))
    chips = "".join(f'<span class="case">{_e(x)}</span>' for x in (doc.get("reg_no"), (("Ref. " + doc["ref"]) if doc["ref"] else "")) if x)
    cvf_mid = " · ".join(x for x in ((f"System: <b>{_e(doc['system'])}</b>" if doc["system"] else ""),
                                     (f"Domain <b>{_e(doc['domain'])}</b>" if doc.get("domain") else "")) if x)
    head = lambda right: (f'<div class="cls">{_e(cls)}</div><div class="ph"><span><b>{_e(title)}</b> · {_e(label)}</span>'
                          f'<span>{_e(right)}</span></div>')
    page_foot = lambda n: f'<div class="pf"><span class="c">{_e(cls)}</span><span class="o">{foot}</span><span class="n">{n}</span></div>'
    parts = [f"""<section class="page cover" aria-label="Cover"><div class="cls">{_e(cls)}</div><div class="cv"><div>
{f'<div class="brand">{logo}<b>{_e(org)}</b></div>' if logo else ''}<div class="org">{_e(doc['series'])}</div>
<h1>{_e(title)}</h1><div class="sub">{_e(doc['subtitle'])}</div><p>{_e(doc['blurb'])}</p>{chips}
{f'<div class="auth">{by}<b>{_e(author)}</b><span>{_e(role)}</span></div>' if author else ''}</div>{svg}</div>
<div class="cvf"><span><b>Edition {_e(edition)}</b> · {_e(when)}{f' · by <b>{_e(author)}</b>' if author else ''}</span>{f'<span>{cvf_mid}</span>' if cvf_mid else ''}
{f'<span>Period studied: <b>{_e(per)}</b></span>' if per else ''}</div><div class="cls">{_e(cls)}</div></section>"""]
    sources = doc.get("sources") or []
    toc = "".join(f'<a href="#{c["id"]}"><em>{_num(c, i)}</em><span>{_e(c["title"])}</span></a>' for i, c in enumerate(chapters, 1))
    parts.append(f"""<section class="page" aria-label="Contents">{head('Contents')}<div class="pb"><h2>Contents</h2><div class="toc">{toc}</div>
<div class="note"><b>How to read the evidence tags.</b> <span class="tag t-d">Direct</span> the record itself proves it. <span class="tag t-s">Supporting</span>
consistent with it, needs corroboration. <span class="tag t-i">Inference</span> reasoned from other facts. <span class="tag t-n">Not established</span>
no record covers it. Absence of a log entry is never reported as proof that something did not happen.</div>
{f'<p class="mut">Sources: {_e("; ".join(sources))}.</p>' if sources else ''}
<p class="mut">{_e(label)}{f' {_e(doc["reg_no"])}' if doc.get('reg_no') else ''} generated {_e(doc['generated'])} with {_e(t.get('app') or 'the portal')} (offline){f', Case Builder #{_e(doc["build"])}' if doc.get('build') else ''}.</p>
{f'<p class="mut">{by} <b style="color:var(--navy)">{_e(author)}</b>{(", " + _e(role)) if role else ""}.</p>' if author else ''}
{f'<p class="mut" style="font-size:13px">{_e(t["notice"])}</p>' if t.get('notice') else ''}</div>{page_foot(2)}</section>""")
    for i, c in enumerate(chapters, 1):
        body = "".join(_block_html(b) for b in c["blocks"])
        n = _num(c, i)
        ctitle = c["title"].split(": ", 1)[-1] if c["id"] == "fa" else c["title"]
        parts.append(f"""<section class="page" id="{_e(c['id'])}" aria-label="Chapter {n}">{head(f'{n} · {c["short"]}')}<div class="pb">
<h2><i>{n}</i>{_e(ctitle)}</h2>{body}</div>{page_foot(i + 2)}</section>""")
    principles = doc.get("principles") or [("Collect first", "Image disk and memory before any change to the system."),
                                           ("Prove coverage", "No log entry means nothing until the log is shown to cover that day."),
                                           ("Report honestly", "Mark every finding Direct, Supporting, Inference or Not established.")]
    parts.append(f"""<section class="page back" aria-label="Back cover"><div class="cls">{_e(cls)}</div><div class="bq"><b>{_e(title)}</b>
<i>Edition {_e(edition)}{f' · {by} {_e(author)}' if author else ''}{(', ' + _e(role)) if role and author else ''}</i>
<div class="bh">{''.join(f'<div><b>{_e(a)}</b><span>{_e(s)}</span></div>' for a, s in principles)}</div>
{f'<div class="bn">{_e(org)}{(" · " + _e(t.get("contact"))) if t.get("contact") else ""}{(" · " + _e(t.get("address"))) if t.get("address") else ""}</div>' if org else ''}</div>
<div class="cvf"><span>{('Ref. <b>' + _e(doc['ref']) + '</b>') if doc['ref'] else _e(label)}</span><span>{_e(label)}{f' by <b>{_e(author)}</b>' if author else ''}{(', ' + _e(role)) if role and author else ''} · {_e(when)}</span></div>
<div class="cls">{_e(cls)}</div></section>""")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_e(title)}</title><style>{CSS}{theme_css}</style></head><body>
<header class="top">{logo or shield}<div style="min-width:0"><b>{_e(title)}</b><small>{_e(meta)}</small></div></header>
<nav class="scroll" aria-label="Chapters">{nav}</nav><main>{''.join(parts)}</main>{STACK_JS}</body></html>"""


def _num(c, i):
    return "A" if c["id"] == "fa" else str(i)


def _dmy(d):
    x = _ts(d)
    return x.strftime("%d %b %Y").lstrip("0") if x else ""


# ====================================================================== Markdown

def to_markdown(doc):
    th = doc.get("theme") or _theme()
    out = [f"**{th['org']}** · {th['subtitle']} · {doc['classification']}", "", f"# {doc['title']}", "",
           f"*{doc['subtitle']}*", "", doc["blurb"], ""]
    meta = [("Register No.", doc.get("reg_no")), ("Reference", doc["ref"]), ("System", doc["system"]),
            ("Classification", doc["classification"]), ("Prepared by", doc["author"]), ("Generated", doc["generated"]),
            ("Contact", th.get("contact"))]
    out += [f"- **{k}:** {v}" for k, v in meta if v] + [""]
    for i, c in enumerate(doc["chapters"], 1):
        out += [f"## {i}. {c['title']}", ""]
        for b in map(lower_block, c["blocks"]):
            t = b["t"]
            if t in ("p", "lead", "note"):
                out += [("*" + b["text"] + "*") if t == "note" else b["text"], ""]
            elif t == "h3":
                out += [f"### {b['text']}", ""]
            elif t == "list":
                out += [f"- {x}" for x in b["items"]] + [""]
            elif t == "kv":
                out += ["| | |", "|---|---|"] + [f"| **{_md(k)}** | {_md(v)} |" for k, v in b["rows"]] + [""]
            elif t == "table":
                out += ["| " + " | ".join(map(_md, b["head"])) + " |", "|" + "---|" * len(b["head"])]
                out += ["| " + " | ".join(_md(x) for x in r) + " |" for r in b["rows"]] + [""]
            elif t == "stats":
                out += [" · ".join(f"**{v}** {a.lower()}" for a, v, _ in b["items"]), ""]
            elif t == "callout":
                out += [f"> **{b['title']}.** {b['text']}", ""]
            elif t == "flow":
                out += [" → ".join(f"{s['tactic']} ({', '.join(s['techniques'][:4])})" for s in b["steps"]), ""]
            elif t == "code":
                out += ["```"] + b["lines"] + ["```", ""]
            elif t == "verdict":
                out += [f"> **{b.get('label') or 'Verdict'}: {b['verdict']}** — {b.get('kind') or ''} (risk score {b.get('score', 0)}/100)"
                        + (f". {b['text']}" if b.get("text") else ""), ""]
            elif t == "path":
                out += [f"{n}. **{x['title']}** — {x.get('sub') or ''}" + (f" *({x['note']})*" if x.get("note") else "")
                        for n, x in enumerate(b["steps"], 1)] + [""]
    out += ["---", "", f"*{' · '.join(x for x in (th['org'], th['footer']) if x)}. Produced offline with {th['app']}.*"]
    if th.get("notice"):
        out += ["", f"*{th['notice']}*"]
    return "\n".join(out)


def _md(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


# ====================================================================== PDF

def to_pdf(doc, brand=None):
    import io

    import report_pdf as rp
    if not rp.AVAILABLE:
        raise RuntimeError("PDF needs reportlab:  pip install reportlab  (the HTML version prints to PDF too)")
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle
    b = dict(rp.BRAND)
    try:
        import branding
        b.update({k: v for k, v in branding.report_brand(brand or branding.load()).items() if v not in (None, "")})
    except Exception:  # noqa: BLE001
        pass
    b["classification"] = doc["classification"]

    class DocPDF(rp._Report):
        def __init__(self):
            super().__init__({"kind": "case", "findings": []}, {"ref": doc.get("reg_no") or doc["ref"] or f"{b.get('doc_prefix', 'TG')}-CB-{doc.get('build', '')}"}, "", b)
            self.title = doc["doc_label"]

        def block(self, blk):
            blk = lower_block(blk)
            t = blk["t"]
            if t in ("p", "lead"):
                return [self._p(blk["text"])]
            if t == "note":
                return [Paragraph(f"<i>{rp._esc(blk['text'])}</i>", self.st["TGBody"])]
            if t == "h3":
                return [Paragraph(rp._esc(blk["text"]), self.st["TGH2"])]
            if t == "list":
                return self._bullets(blk["items"])
            if t == "kv":
                return [self._kv([[k, str(v)] for k, v in blk["rows"]]), Spacer(1, 2 * mm)]
            if t == "table":
                rows = []
                for r in blk["rows"]:
                    row = []
                    for i, c in enumerate(r):
                        col = blk["head"][i].lower() if i < len(blk["head"]) else ""
                        key = str(c).strip().lower()
                        if col in CHIP_COLS and key in ("critical", "high", "medium", "low", "info"):
                            row.append(self._chip(key, 18 * mm))
                        elif i in (blk.get("mono") or []):
                            row.append(Paragraph(rp._esc(str(c)), self.st["TGCode"]))
                        else:
                            row.append(str(c))
                    rows.append(row)
                w = blk.get("widths") or [1 / len(blk["head"])] * len(blk["head"])
                return [self._table(blk["head"], rows or [["—"] * len(blk["head"])], w, font_small=True), Spacer(1, 2 * mm)]
            if t == "stats":
                return [self._kv([[a, f"{v} {s}"] for a, v, s in blk["items"]], 0.3), Spacer(1, 2 * mm)]
            if t == "callout":
                tone = {"red": "#fdecec", "amber": "#fff7e6", "green": "#ecfdf3"}.get(blk.get("tone"), "#e8f0fe")
                tb = Table([[Paragraph(f"<b>{rp._esc(blk['title'])}.</b> {rp._esc(blk['text'])}", self.st["TGBody"])]],
                           colWidths=[self.W])
                tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(tone)),
                                        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6),
                                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
                return [tb, Spacer(1, 2 * mm)]
            if t == "flow":
                return [self._table(["Tactic", "Techniques"], [[s["tactic"], ", ".join(s["techniques"])] for s in blk["steps"]],
                                    [0.35, 0.65]), Spacer(1, 2 * mm)]
            if t == "code":
                return [Paragraph(rp._esc("\n".join(blk["lines"]), 4000).replace("\n", "<br/>"), self.st["TGCode"])]
            if t == "verdict":
                return self.block({"t": "callout", "tone": {"Malicious": "red", "Suspicious": "amber"}.get(blk["verdict"], "green"),
                                   "title": f"{blk.get('label') or 'Verdict'}: {blk['verdict']} (risk {blk.get('score', 0)}/100)",
                                   "text": " ".join(x for x in (blk.get("kind"), blk.get("text")) if x)})
            if t == "path":
                return [self._table(["#", "Server", "Detail"], [[str(n), x["title"], (x.get("sub") or "") + (f" ({x['note']})" if x.get("note") else "")]
                                                               for n, x in enumerate(blk["steps"], 1)], [0.06, 0.4, 0.54], font_small=True),
                        Spacer(1, 2 * mm)]
            return []

        def build(self):
            buf = io.BytesIO()
            d = BaseDocTemplate(buf, pagesize=rp.A4, leftMargin=rp.MARGIN * mm, rightMargin=rp.MARGIN * mm,
                                topMargin=22 * mm, bottomMargin=17 * mm, title=rp._clean(doc["title"]))
            frame = Frame(d.leftMargin, d.bottomMargin, d.width, d.height, id="m", leftPadding=0, rightPadding=0)
            d.addPageTemplates([PageTemplate(id="tg", frames=[frame], onPage=self._page)])
            s = [Spacer(1, 8 * mm), self._logo(26 * mm), Spacer(1, 5 * mm),
                 Paragraph(rp._esc(doc["series"]), self.st["TGTitle"]), Paragraph(rp._esc(doc["title"]), self.st["TGH1"]),
                 Paragraph(rp._esc(doc["subtitle"]), self.st["TGH2"]), self._p(doc["blurb"]), Spacer(1, 4 * mm),
                 self._kv([["Register No.", doc.get("reg_no") or "—"], ["Reference", doc["ref"] or "—"], ["System", doc["system"] or "—"],
                           ["Organisation", (doc.get("theme") or {}).get("org") or b.get("brand_name") or "—"],
                           ["Prepared by", doc["author"] or "—"], ["Generated", doc["generated"]],
                           ["Classification", doc["classification"]]]), PageBreak()]
            for c in doc["chapters"]:
                s += self._h1(c["title"])
                for blk in c["blocks"]:
                    s += self.block(blk)
            s += self._end()
            d.build(s, canvasmaker=rp._NumberedCanvas)
            return buf.getvalue()

    return DocPDF().build()


# ====================================================================== e-mail forensic report

def _rep(i):
    r = i.get("reputation") or {}
    return r.get("verdict") or ("—" if not i.get("hunt") else "not checked")


def _rep_note(f):
    r = f.get("reputation") or {}
    if r.get("checked"):
        return [{"t": "note", "text": f"Reputation: {r['checked']} indicator(s) checked with {', '.join(r.get('providers') or [])}: "
                                      f"{r.get('malicious', 0)} malicious, {r.get('suspicious', 0)} suspicious. Only public "
                                      "indicators were sent. Reputation is context and never changes a finding's severity."}]
    if r.get("note"):
        return [{"t": "note", "text": f"Reputation look-ups: {r['note']}."}]
    return []


def _df(v):
    """Defang for printed indicators (hxxp, [.]) so nothing in the report is clickable."""
    try:
        import email_forensics
        return email_forensics.defang(v)
    except Exception:  # noqa: BLE001
        return str(v)


def _secs(s):
    if s is None:
        return ""
    s = int(s)
    sign = "-" if s < 0 else ""
    s = abs(s)
    return f"{sign}{s} s" if s < 90 else (f"{sign}{s // 60} min" if s < 5400 else f"{sign}{s / 3600:.1f} h")


def _msg_blocks(r, i):
    """All the blocks of one examined message."""
    a, nic = r["auth"], r["nic"]
    B = [{"t": "verdict", "label": f"Message {i} verdict", "verdict": r["verdict"], "score": r["score"], "kind": r["kind"],
          "text": f"{len(r['reasons'])} observations"}]
    B += [{"t": "h3", "text": "Header summary"},
          {"t": "kv", "rows": [[k, v] for k, v in (
              ("Subject", r["subject"]), ("From", (f"{r['from_name']} " if r["from_name"] else "") + f"<{r['from']}>"),
              ("Return-Path", r["return_path"]), ("Reply-To", r["reply_to"]), ("Sender", r["sender"]),
              ("To / Cc", ", ".join(r["to"][:12])), ("Date (header)", r["date_raw"]), ("Date (UTC)", r["date"]),
              ("Message-ID", r["message_id"]), ("Mailer / client", r["mailer"]), ("X-Originating-IP", r["x_originating_ip"]),
              ("Evidence file", f"{r['label']} ({r['format']})")) if v]}]
    B += [{"t": "h3", "text": "Sender identity checks"},
          {"t": "table", "head": ["Check", "Result", "Detail"], "rows": [[c["check"], c["result"], c["detail"]] for c in r["checks"]]
           or [["Identity", "n/a", "no identity headers"]], "widths": [0.26, 0.12, 0.62]}]
    rows = [["SPF", a["spf"] or "none", f"envelope domain {a['spf_domain'] or r['return_path'] or '—'}"],
            ["DKIM", a["dkim"] or ("signed" if r["dkim"] else "none"), f"signing domain {a['dkim_domain'] or ', '.join(d['domain'] for d in r['dkim']) or '—'}"
             + ("; aligned with From" if r["dkim_aligned"] else "")],
            ["DMARC", a["dmarc"] or "none", f"From domain {r['from_domain'] or '—'}" + (f", policy p={a['dmarc_policy']}" if a["dmarc_policy"] else "")]]
    if a["compauth"]:
        rows.append(["Composite (Microsoft)", a["compauth"], ""])
    for d in r["dkim"]:
        if d["body_hash_ok"] is not None:
            rows.append([f"DKIM body hash ({d['domain']})", "intact" if d["body_hash_ok"] else "altered",
                         f"selector {d['selector']}, {d['algorithm']}, canonicalisation {d['canon']}; checked offline"])
        else:
            rows.append([f"DKIM body hash ({d['domain']})", "n/a", "not checkable from this file format"])
    B += [{"t": "h3", "text": "Authentication (as recorded by the receiving server)"},
          {"t": "table", "head": ["Mechanism", "Result", "Detail"], "rows": rows, "widths": [0.26, 0.14, 0.6]},
          {"t": "note", "text": f"Authentication-Results added by {a['server'] or 'the receiving server'}. The DKIM signature itself "
                                "needs the sender's public key from DNS and is not re-verified offline; the body hash is."}]
    if nic["claims_gov"] or nic["imitation"] or nic["webmail"] or any(t.endswith(("gov.in", "nic.in")) for t in r["to"]):
        tone = "red" if nic["spoofed"] or nic["imitation"] or nic["account_compromise_suspected"] else "blue"
        title = ("Spoofed Government sender" if nic["spoofed"] else "Imitation of a Government domain" if nic["imitation"]
                 else "Genuine NIC mailbox, probably compromised" if nic["account_compromise_suspected"]
                 else "Government (NIC) mail")
        rows = [["Claims gov.in / nic.in sender", "Yes" if nic["claims_gov"] else "No"],
                ["Originated from NIC servers", "Yes" if nic.get("origin_nic") else "No"],
                ["NIC servers in the path", "; ".join(nic["nic_hops"]) or "none"]]
        if nic["webmail"]:
            rows.append(["Webmail client", nic["webmail"]])
        if nic["client_ip"]:
            rows.append(["Sender's client IP", nic["client_ip"]])
        B += [{"t": "h3", "text": "NIC / Government mail"}, {"t": "callout", "tone": tone, "title": title,
                                                             "text": " ".join(nic["notes"]) or "See the checks below."},
              {"t": "kv", "rows": rows}]
    hops = r["path"]["hops"]
    if hops:
        steps = []
        for h in hops:
            tone = "red" if any("back" in n for n in h["note"]) else ("amber" if h["kind"] == "public" and h is hops[0] else
                                                                     "green" if "NIC mail server" in h["note"] else "")
            steps.append({"title": f"{h['from'] or '?'}" + (f" [{h['ip']}]" if h["ip"] else "") + f"  →  {h['by'] or '?'}",
                          "sub": " · ".join(x for x in (h["date"], h["with"], f"+{_secs(h['delay'])}" if h["delay"] is not None else "") if x),
                          "note": ", ".join(h["note"]), "tone": tone})
        o = r["path"]["origin"]
        B += [{"t": "h3", "text": "Delivery path (oldest hop first)"}, {"t": "path", "steps": steps},
              {"t": "table", "head": ["Hop", "From (IP)", "By", "Protocol", "Time (UTC)", "Delay", "Note"],
               "rows": [[str(h["n"]), f"{h['from']} {('[' + h['ip'] + ']') if h['ip'] else ''}".strip(), h["by"], h["with"],
                         h["date"], _secs(h["delay"]), ", ".join(h["note"])] for h in hops],
               "widths": [0.06, 0.25, 0.2, 0.09, 0.18, 0.08, 0.14], "mono": [1]},
              {"t": "p", "text": (f"Origin: {o['ip']} ({o.get('rdns') or o.get('from') or 'no reverse name'}), handed to {o['by']}."
                                  if o else "No public origin IP in the Received chain (internal mail or a trusted relay only).")
                                 + (f" Total transit time {_secs(r['path']['total_seconds'])}." if r["path"]["total_seconds"] is not None else "")}]
    else:
        B.append({"t": "note", "text": "The message has no Received headers (a draft, a sent-items copy or stripped headers)."})
    if r["links"]:
        B += [{"t": "h3", "text": f"Links ({len(r['links'])})"},
              {"t": "table", "head": ["Shown text", "Real target (defanged)", "Risk", "Why"],
               "rows": [[x["shown"][:80] or "—", _df(x["url"])[:160], x["risk"], "; ".join(t for _, t in x["issues"]) or "—"]
                        for x in r["links"][:40]], "widths": [0.2, 0.37, 0.1, 0.33], "mono": [1]}]
    c = r["content"]
    cont = [f"{x['cue']} ({x.get('where', 'body')}): “{x['quote']}”" for x in c["cues"]]
    if c["forms"]:
        cont.append(f"{c['forms']} HTML form(s) in the body" + (" with a password field" if c["password_field"] else ""))
    if c["tracking_pixels"]:
        cont.append(f"{c['tracking_pixels']} tracking pixel(s): opening the mail tells the sender")
    if c["hidden_text"]:
        cont.append("Hidden text in the HTML body")
    if c["qr"]:
        cont.append("Asks the reader to scan a QR code")
    B += [{"t": "h3", "text": "Content and social engineering"}, {"t": "list", "items": cont or ["No social-engineering cue found."]}]
    if r["body_preview"]:
        import email_forensics as _ef
        B.append({"t": "code", "lines": [_ef.RX_URL.sub(lambda m: _ef.defang(m.group(0)), r["body_preview"][:900])]})
    if r["attachments"]:
        B += [{"t": "h3", "text": f"Attachments ({len(r['attachments'])})"},
              {"t": "table", "head": ["Name", "Real type", "Size", "SHA-256", "Risk", "Findings"],
               "rows": [[x["name"], x["real_type"], _size(x["bytes"]), x["sha256"], x["risk"],
                         "; ".join(f["text"] for f in x["findings"]) or x.get("note") or "—"] for x in r["attachments"]],
               "widths": [0.17, 0.15, 0.07, 0.3, 0.08, 0.23], "mono": [3]}]
        for x in r["attachments"]:
            if x["members"]:
                B += [{"t": "note", "text": f"Inside {x['name']}:"},
                      {"t": "table", "head": ["File in archive", "Size", "Encrypted", "Risk"],
                       "rows": [[m["name"], _size(m["bytes"]), "yes" if m["encrypted"] else "no", "high" if m["risky"] else "low"]
                                for m in x["members"][:30]], "widths": [0.55, 0.15, 0.15, 0.15]}]
        B.append({"t": "note", "text": "MD5 / SHA-1 are in the facts file. Attachments were examined statically; nothing was opened or run."})
    if r["reasons"]:
        B += [{"t": "h3", "text": "Why: observations behind the verdict"},
              {"t": "table", "head": ["Severity", "Observation", "Area", "ATT&CK"],
               "rows": [[x["severity"], x["text"], x["area"], x["technique"]] for x in r["reasons"][:40]],
               "widths": [0.11, 0.6, 0.13, 0.16]}]
    sc = r.get("scope") or {}
    if sc.get("recipients") or sc.get("link_clients") or sc.get("sender_logins") or sc.get("status"):
        B += [{"t": "h3", "text": "Delivery scope and activity in the logs"},
              {"t": "kv", "rows": [[k, v] for k, v in (
                  ("Recipients found in the logs", ", ".join(sc.get("recipients", [])[:40]) or "—"),
                  ("Delivery actions", ", ".join(f"{k} {v}" for k, v in (sc.get("status") or {}).items()) or "—"),
                  ("Clients that reached the link domains / origin", ", ".join(sc.get("link_clients", [])[:30]) or "—"))]}]
        if sc.get("sender_logins"):
            B += [{"t": "table", "head": ["Sender login IP", "Logins", "First", "Last", "Client"],
                   "rows": [[x["ip"], str(x["count"]), x["first"], x["last"], x.get("ua") or ""] for x in sc["sender_logins"][:20]],
                   "widths": [0.18, 0.08, 0.2, 0.2, 0.34], "mono": [0]}]
    if r.get("raw_headers"):
        lines = r["raw_headers"].splitlines()
        B += [{"t": "h3", "text": "Original headers (as received)"},
              {"t": "code", "lines": lines[:160] + ([f"… {len(lines) - 160} more lines in the evidence file"] if len(lines) > 160 else [])}]
    return B


def email_report(f, brand):
    E = f["email"]
    msgs = E["messages"]
    ov = E["overall"]
    m = f["meta"]
    n = f["narrative"]["sections"]
    d = _common(f, brand, "email_report")
    d.update({"series": "E-mail Forensic Examination", "title": f"E-mail Forensic Report: {m['title']}",
              "subtitle": f"{ov['kind'] or 'E-mail examination'} — {len(msgs)} message{'s' if len(msgs) != 1 else ''} examined",
              "blurb": n.get("email") or f"Verdict: {ov['verdict']}.", "doc_label": "E-mail Forensic Report", "chapters": []})
    ch = d["chapters"]
    flagged_links = sum(1 for r in msgs for x in r["links"] if x["risk"] in ("critical", "high"))
    flagged_att = sum(1 for r in msgs for x in r["attachments"] if x["risk"] in ("critical", "high"))
    iocs = [i for i in f["indicators"] if "email" in i["sources"]]
    prim = msgs[ov.get("primary") or 0] if msgs else None
    key = [x["text"] for x in (prim["reasons"] if prim else [])[:6]]
    blocks = [{"t": "verdict", "label": "Overall verdict", "verdict": ov["verdict"], "score": ov.get("score", 0), "kind": ov["kind"],
               "text": f"{ov['counts'].get('Malicious', 0)} malicious · {ov['counts'].get('Suspicious', 0)} suspicious · "
                       f"{ov['counts'].get('No malicious indicator found', 0)} without malicious indicators"},
              {"t": "lead", "text": n.get("email") or ""},
              {"t": "stats", "items": [["Messages", len(msgs), "examined"], ["Links flagged", flagged_links, "high / critical"],
                                       ["Attachments flagged", flagged_att, "high / critical"],
                                       ["Indicators", sum(1 for i in iocs if i["hunt"]), "for blocking & hunting"]]}]
    if key:
        blocks += [{"t": "h3", "text": "Key findings" + (f" (message '{prim['subject'][:60]}')" if prim else "")}, {"t": "list", "items": key}]
    nicm = [r for r in msgs if r["nic"]["claims_gov"] or r["nic"]["imitation"]]
    if nicm:
        blocks.append({"t": "callout", "tone": "red" if any(r["nic"]["spoofed"] or r["nic"]["imitation"] or r["nic"]["account_compromise_suspected"]
                                                            for r in nicm) else "blue",
                       "title": "Government (NIC) mail",
                       "text": " ".join(("Spoofed gov.in / nic.in sender in " if r["nic"]["spoofed"] else
                                         "Government-domain imitation in " if r["nic"]["imitation"] else
                                         "Genuine NIC mailbox, probably compromised, sent " if r["nic"]["account_compromise_suspected"] else
                                         "Genuine NIC route for ") + f"'{r['subject'][:50]}'." for r in nicm[:4])})
    ch.append({"id": "e1", "title": "Executive summary", "short": "Summary", "blocks": blocks})
    ch.append({"id": "e2", "title": "Case details, scope and evidence", "short": "Evidence", "blocks": [
        {"t": "kv", "rows": [["Case", m["title"]], ["Register No.", m.get("reg_no") or "—"], ["Reference", m["ref"] or "—"],
                             ["Mailbox(es)", f["system"] or "—"], ["Examiner", d["author"] or "—"],
                             ["Examination", f"build #{m['build']}, started {m['started']}, report {m['generated']}"],
                             ["Type of incident", f["crime_type"]], ["Severity", f["severity"].upper()]]},
        {"t": "h3", "text": "Questions examined"},
        {"t": "list", "items": ["Is the message genuine, spoofed or sent from a compromised account?",
                                "Where did it really come from (origin server and IP) and how was it delivered?",
                                "What do its links and attachments do?", "Who else received it, and who opened it?",
                                "Which indicators must be blocked and hunted, and what must be collected next?"]},
        {"t": "h3", "text": "Evidence register"},
        {"t": "table", "head": ["ID", "File", "Type", "Size", "SHA-256", "Verified"],
         "rows": [[e["id"], e["name"] + (f" (in {e['parent']})" if e.get("parent") else ""), e["kind"], _size(e["bytes"]),
                   e["sha256"], "Yes" if e.get("unchanged") else ("—" if e.get("parent") else "No")] for e in f["evidence"]],
         "widths": [0.07, 0.26, 0.09, 0.09, 0.39, 0.1], "mono": [4]},
        {"t": "note", "text": "Each file was hashed (SHA-256) on intake and again after the examination. The examination ran "
                              "offline: no link was opened, no attachment was run and nothing was looked up on the internet."}]})
    ch.append({"id": "e3", "title": "Messages examined", "short": "Messages", "blocks": [
        {"t": "table", "head": ["#", "Date (UTC)", "From", "Subject", "Verdict", "Score"],
         "rows": [[str(k), r["date"][:16], r["from"], r["subject"][:90], r["verdict"], str(r["score"])] for k, r in enumerate(msgs, 1)],
         "widths": [0.05, 0.17, 0.24, 0.32, 0.14, 0.08]}]})
    for k, r in enumerate(msgs[:12], 1):
        ch.append({"id": f"m{k}", "title": f"Message {k}: {r['subject'][:70] or '(no subject)'}", "short": f"Message {k}",
                   "blocks": _msg_blocks(r, k)})
    if len(msgs) > 12:
        ch[-1]["blocks"].append({"t": "note", "text": f"{len(msgs) - 12} further messages are summarised in chapter 3 and the facts file."})
    techs = {}
    for r in msgs:
        for t in r["techniques"]:
            techs.setdefault(t["id"], {"name": t["name"], "n": 0})["n"] += 1
    ch.append({"id": "ei", "title": "Indicators of compromise and ATT&CK", "short": "Indicators", "blocks": [
        {"t": "table", "head": ["Type", "Indicator (defanged)", "Context", "IoC use", "Seen in", "Reputation"],
         "rows": [[i["type"], _df(i["value"]), i["context"][:120], "hunt" if i["hunt"] else "record", "; ".join(i["seen_in"])[:120], _rep(i)]
                  for i in sorted(iocs, key=lambda i: (not i["hunt"], i["type"]))[:120]] or [["—", "—", "no indicators", "", "", ""]],
         "widths": [0.08, 0.3, 0.26, 0.08, 0.16, 0.12], "mono": [1]},
        *_rep_note(f),
        {"t": "note", "text": "'hunt' indicators are in the portal's IoC feed and are matched against every log import; Government "
                              "and impersonated addresses, private and trusted IPs are kept as 'record' only and never blocked."},
        {"t": "h3", "text": "ATT&CK techniques"},
        {"t": "table", "head": ["ID", "Technique", "Messages"], "rows": [[t, v["name"], str(v["n"])] for t, v in sorted(techs.items())]
         or [["—", "no technique mapped", ""]], "widths": [0.18, 0.62, 0.2]}]})
    c = f["conclusions"]
    ch.append({"id": "ec", "title": "Conclusions", "short": "Conclusions", "blocks": [
        {"t": "lead", "text": n.get("conclusion") or ""},
        {"t": "h3", "text": "Proven by the evidence"}, {"t": "list", "items": c["proven"][:14] or ["Nothing is proven by the evidence alone."]},
        {"t": "h3", "text": "Supported"}, {"t": "list", "items": c["supported"][:10] or ["—"]},
        {"t": "h3", "text": "Not determined"}, {"t": "list", "items": c["not_determined"][:14] or ["—"]},
        {"t": "callout", "tone": "red" if ov["verdict"] == "Malicious" else ("amber" if ov["verdict"] == "Suspicious" else "green"),
         "title": "Verdict", "text": f["verdict"] + "."}]})
    ch.append({"id": "ea", "title": "Response actions and lessons", "short": "Actions", "blocks": [
        {"t": "table", "head": ["Priority", "Action", "Why"], "rows": [[x["priority"], x["action"], x["why"]] for x in f["actions"]],
         "widths": [0.11, 0.64, 0.25]} if f["actions"] else {"t": "p", "text": "No actions."},
        {"t": "h3", "text": "Lessons"}, {"t": "list", "items": f["lessons"] or ["—"]}]})
    blocks = []
    for p in f["gaps"]:
        blocks += [{"t": "h3", "text": f"{p['name']} — {p['provided']} of {p['total']} provided"},
                   {"t": "table", "head": ["Priority", "Evidence", "Provided", "Files"],
                    "rows": [[i["priority"], i["what"], "Yes" if i["provided"] else "No", ", ".join(i["files"][:4])] for i in p["items"]],
                    "widths": [0.1, 0.42, 0.12, 0.36]}]
    ch.append({"id": "eg", "title": "Collection completeness", "short": "Completeness", "blocks": blocks or [{"t": "p", "text": "—"}]})
    cmds = []
    for p in f["gaps"]:
        for i in p["items"]:
            if not i["provided"] and i["priority"] in ("P1", "P2"):
                cmds += [{"t": "h3", "text": f"[{i['priority']}] {i['what']}"}, {"t": "p", "text": i["why"]}, {"t": "code", "lines": i["how"]}]
    if cmds:
        ch.append({"id": "fa", "title": "Annexure A: how to collect the missing evidence", "short": "Annexure",
                   "blocks": [{"t": "p", "text": "Collect from the mail service (for NIC mail: through the nodal officer / NIC-CERT), "
                                                 "hash what you receive and record it in the chain of custody."}] + cmds})
    return d


def _email_chapters_for_case_study(f, ch, n):
    """Case study chapters 4-9 for an e-mail incident (chapters 1-3 are shared with the system case study)."""
    msgs = f["email"]["messages"]
    blocks = [{"t": "lead", "text": n.get("system") or ""}]
    for k, r in enumerate(msgs[:6], 1):
        o = r["path"]["origin"]
        blocks += [{"t": "h3", "text": f"Message {k}: {r['subject'][:80] or '(no subject)'}"},
                   {"t": "kv", "rows": [["From", f"{r['from_name']} <{r['from']}>".strip()], ["To", ", ".join(r["to"][:8]) or "—"],
                                        ["Date", r["date"] or r["date_raw"]], ["Origin", f"{o['ip']} ({o.get('rdns') or o.get('from') or ''})" if o else "—"],
                                        ["SPF / DKIM / DMARC", f"{r['auth']['spf'] or 'none'} / {r['auth']['dkim'] or 'none'} / {r['auth']['dmarc'] or 'none'}"],
                                        ["Verdict", f"{r['verdict']} — {r['kind']} (score {r['score']})"]]}]
    ch.append({"id": "c4", "title": "The message and its sender", "short": "The message", "blocks": blocks})
    rows = [[x["text"], x["area"], x["severity"]] for r in msgs for x in r["reasons"] if x["severity"] in ("critical", "high", "medium")][:40]
    ch.append({"id": "c5", "title": "Security findings in the e-mail", "short": "Findings", "blocks": [
        {"t": "lead", "text": n.get("findings") or ""},
        {"t": "table", "head": ["Finding", "Area", "Severity"], "rows": rows, "widths": [0.68, 0.14, 0.18]} if rows else
        {"t": "p", "text": "No finding of medium or higher severity."},
        {"t": "callout", "tone": "amber", "title": "Handling",
         "text": "Do not forward the mail or open its links and attachments; keep the .eml files and purge the message only after "
                 "every copy is recorded."}]})
    ch.append({"id": "c6", "title": "Evidence and proof", "short": "Proof", "blocks": [
        {"t": "table", "head": ["Evidence", "Source", "Strength"], "rows": [[p["evidence"], p["source"], p["strength"]] for p in f["proof"]],
         "widths": [0.58, 0.27, 0.15]} if f["proof"] else {"t": "p", "text": "The evidence holds no direct proof items."}]})
    scope = [[r["subject"][:50], ", ".join((r.get("scope") or {}).get("recipients", [])[:10]) or "—",
              ", ".join((r.get("scope") or {}).get("link_clients", [])[:8]) or "—"] for r in msgs]
    ch.append({"id": "c7", "title": "Delivery scope and log coverage", "short": "Scope", "blocks": [
        {"t": "table", "head": ["Message", "Recipients in the logs", "Clients that reached the links"], "rows": scope,
         "widths": [0.3, 0.4, 0.3]},
        {"t": "table", "head": ["Source", "File", "Events", "First", "Last"],
         "rows": [[c["source"], c["file"], f"{c['events']:,}", c["first"], c["last"]] for c in f["coverage"]],
         "widths": [0.18, 0.34, 0.12, 0.18, 0.18]} if f["coverage"] else {"t": "note", "text": "No logs were uploaded: the delivery scope "
                                                                                            "needs the message trace and proxy / DNS logs."}]})
    inds = [i for i in f["indicators"] if i["hunt"]] + [i for i in f["indicators"] if not i["hunt"]]
    ch.append({"id": "c8", "title": "Indicators of compromise", "short": "Indicators", "blocks": [
        {"t": "table", "head": ["Type", "Indicator (defanged)", "Context", "Seen in", "Reputation"],
         "rows": [[i["type"], _df(i["value"]), i["context"][:140], "; ".join(i["seen_in"]) or "—", _rep(i)] for i in inds[:80]],
         "widths": [0.1, 0.3, 0.3, 0.18, 0.12], "mono": [1]} if inds else {"t": "p", "text": "No indicators."}, *_rep_note(f)]})
    ch.append({"id": "c9", "title": "Lessons and open actions", "short": "Lessons", "blocks": [
        {"t": "lead", "text": n.get("lessons") or ""}, {"t": "list", "items": f["lessons"] or ["—"]},
        {"t": "h3", "text": "Open actions"},
        {"t": "table", "head": ["Priority", "Action", "Why"], "rows": [[x["priority"], x["action"], x["why"]] for x in f["actions"]],
         "widths": [0.11, 0.64, 0.25]}]})


# ====================================================================== case register

def register_doc(reg, brand=None):
    t = _theme(brand)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st = reg["stats"]
    rows = reg["rows"]
    d = {"kind": "register", "org": t["org"], "author": t["analyst"], "author_role": t["subtitle"], "classification": t["classification"],
         "ref": "", "system": "", "generated": now, "build": "", "footer": t["footer"], "reg_no": "", "theme": t,
         "series": "Case Register", "title": "Register of Cases Built in the Portal",
         "subtitle": f"{st['total']} cases · {st['system']} compromised systems · {st['email']} e-mail incidents",
         "blurb": "Every case opened in the Case Builder, with its register number, analyst, timings, verdict and reports. "
                  "Deleted cases stay on the register, marked as deleted.", "doc_label": "Case Register", "chapters": []}
    d["chapters"].append({"id": "r1", "title": "Summary", "short": "Summary", "blocks": [
        {"t": "stats", "items": [["Cases", st["total"], "on the register"], ["Completed", st["done"], "reports ready"],
                                 ["Critical / high", st["critical_high"], "severity"], ["Malicious e-mail", st["malicious_email"], "confirmed"]]},
        {"t": "table", "head": ["Case type", "Cases"], "rows": [["Compromised system", str(st["system"])], ["E-mail incident", str(st["email"])]],
         "widths": [0.7, 0.3]}]})
    d["chapters"].append({"id": "r2", "title": "Register", "short": "Register", "blocks": [
        {"t": "table", "head": ["Register No.", "Opened", "Case", "Type", "Analyst", "Status", "Severity", "Verdict / crime"],
         "rows": [[r["reg_no"], r["created"][:16], r["title"][:60] + (f" ({r['ref']})" if r["ref"] else ""),
                   "E-mail" if r["kind_key"] == "email" else "System", r["actor"] or "—", r["status"], r["severity"] or "—",
                   r["email_verdict"] or r["crime_type"] or "—"] for r in rows] or [["—"] * 8],
         "widths": [0.14, 0.12, 0.24, 0.07, 0.1, 0.09, 0.09, 0.15], "mono": [0]}]})
    det = []
    for r in rows[:200]:
        det += [{"t": "h3", "text": f"{r['reg_no']} — {r['title'][:80]}"},
                {"t": "kv", "rows": [[h, str(r[k])] for k, h in reg["columns"] if r.get(k) not in (None, "")]
                 + ([["Deleted", f"{r['deleted']} by {r['deleted_by'] or '—'}"]] if r["deleted"] else [])}]
    d["chapters"].append({"id": "r3", "title": "Case details", "short": "Details", "blocks": det or [{"t": "p", "text": "No cases."}]})
    return d
