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
            "footer": t["footer"], "reg_no": m.get("reg_no") or "", "theme": t}


# ====================================================================== case study

def case_study(f, brand):
    n = f["narrative"]["sections"]
    sysn = f["system"] or "the affected system"
    first, last = f["period"]["first"], f["period"]["last"]
    span = f"{_month(first)} to {_month(last)}" if first and last and _month(first) != _month(last) else _month(first or last)
    d = _common(f, brand, "case_study")
    d.update({"series": "Cyber Security Case Study Series", "title": f["meta"]["title"],
              "subtitle": f"{f['crime_type']}" + (f" ({', '.join(f['actors'][:2])})" if f["actors"] else "") + f" — {sysn}",
              "blurb": n["cover"], "doc_label": "Case Study", "chapters": []})
    ch = d["chapters"]
    hunt_n = sum(1 for i in f["indicators"] if i["hunt"])
    # 1
    kv = [["Case", f["meta"]["title"]], ["Reference", f["meta"]["ref"] or "—"], ["System", sysn],
          ["Type of crime", f["crime_type"]], ["Severity", f["severity"].upper()],
          ["Threat actor", ", ".join(f["actors"]) or "not named in the evidence"],
          ["Malware / tools", ", ".join(f["malware"]) or "—"], ["Period", f"{first or '?'} → {last or '?'}"],
          ["Evidence analysed", f"{len(f['evidence'])} items: " + ", ".join(sorted({e['kind'] for e in f['evidence']}))],
          ["Verdict", f["verdict"]]]
    ch.append({"id": "c1", "title": "Case at a glance", "short": "Case at a glance", "blocks": [
        {"t": "lead", "text": n["glance"]},
        {"t": "stats", "items": [["Findings", len(f["findings"]), "in the evidence"],
                                 ["ATT&CK", len(f["techniques"]), "techniques"], ["Indicators", hunt_n, "for hunting"],
                                 ["Evidence", len(f["evidence"]), "items"]]},
        {"t": "kv", "rows": kv},
        {"t": "callout", "tone": "red" if f["severity"] in ("critical", "high") else "amber", "title": "Verdict",
         "text": f["verdict"] + "."}]})
    # 2
    tl = [[t["date"], t["event"], t["source"]] for t in f["timeline"]]
    ch.append({"id": "c2", "title": "Attack timeline" + (f", {span}" if span else ""), "short": "Timeline", "blocks": [
        {"t": "lead", "text": n["timeline"]},
        {"t": "table", "head": ["Date", "What happened", "Source"], "rows": tl, "widths": [0.2, 0.6, 0.2]} if tl else
        {"t": "p", "text": "No dated events were found in the evidence."}]})
    # 3
    blocks = [{"t": "lead", "text": n["flow"]}]
    if f["tactics"]:
        blocks.append({"t": "flow", "steps": f["tactics"]})
        blocks.append({"t": "table", "head": ["ID", "Technique", "Tactic", "Seen in"],
                       "rows": [[t["id"], t["name"], t["tactic"], ", ".join(t["sources"])] for t in f["techniques"]],
                       "widths": [0.14, 0.42, 0.24, 0.2]})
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
        blocks = [{"t": "callout", "tone": "blue", "title": "Domain member",
                   "text": f"{sysn} was a member of {dom}, as the evidence below shows."}]
        title, short = "Proof that the system was a domain member", "Domain proof"
    else:
        blocks, title, short = [], "Evidence and proof", "Proof"
    blocks.append({"t": "table", "head": ["Evidence", "Source", "Strength"],
                   "rows": [[p["evidence"], p["source"], p["strength"]] for p in f["proof"]], "widths": [0.58, 0.27, 0.15]}
                  if f["proof"] else {"t": "p", "text": "The evidence holds no direct proof items."})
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
    ch.append({"id": "c7", "title": "Log coverage and contact", "short": "Log coverage", "blocks": blocks})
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
        blocks.append({"t": "list", "items": f["lessons"]})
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
:root{color-scheme:light dark;--stage:#eef2f7;--bar:#fff;--barline:#dde3ea;--barink:#0f172a;--ink:#0f172a;--muted:#475569;
--line:#e2e8f0;--soft:#f1f5f9;--navy:#0b2350;--blue:#0b57d0;--blue2:#0842a0;--sky:#e8f0fe;--green:#15803d;--gsoft:#ecfdf3;
--red:#c62828;--rsoft:#fdecec;--amber:#b45309;--asoft:#fff7e6;--gold:#d4a017;--gold2:#f3c74d;
--bf:"Noto Sans","Segoe UI",system-ui,-apple-system,Arial,sans-serif;--tf:"Noto Serif",Georgia,Cambria,"Times New Roman",serif}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--stage:#0e141b;--bar:#141c25;--barline:#253140;--barink:#e6edf5}}
:root[data-theme=dark]{--stage:#0e141b;--bar:#141c25;--barline:#253140;--barink:#e6edf5}
*{box-sizing:border-box;margin:0;padding:0;min-width:0}
html{scroll-padding-top:110px}
body{background:var(--stage);color:var(--barink);font:16px/1.55 var(--bf);overflow-x:clip;-webkit-font-smoothing:antialiased}
.top{position:sticky;top:0;z-index:20;background:var(--bar);border-bottom:1px solid var(--barline);padding:10px max(5vw,16px);display:flex;align-items:center;gap:12px}
.top .mark{width:34px;height:34px;border-radius:8px;background:var(--navy);color:var(--gold2);display:grid;place-items:center;font:700 13px var(--tf);flex:none}
.top b{font:700 15px var(--tf);display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.top small{display:block;font-size:13px;opacity:.75;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.scroll{position:sticky;top:55px;z-index:19;display:flex;gap:6px;overflow-x:auto;padding:8px max(5vw,16px);background:var(--bar);border-bottom:1px solid var(--barline)}
.scroll a{flex:none;font:600 13px var(--bf);color:var(--blue2);text-decoration:none;border:1px solid var(--barline);border-radius:16px;padding:6px 12px}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .scroll a{color:#8ab4f8}}
main{padding:24px max(5vw,16px) 48px;display:flex;flex-direction:column;align-items:center;gap:28px}
.page{width:100%;max-width:820px;background:#fff;color:var(--ink);border-radius:6px;box-shadow:0 1px 2px rgba(15,23,42,.08),0 8px 24px rgba(15,23,42,.08);position:relative;overflow:hidden}
.cls{background:var(--red);color:#fff;font:700 11px var(--bf);letter-spacing:.18em;text-align:center;padding:4px}
.inner{padding:34px 44px 30px}
.runhead{display:flex;justify-content:space-between;gap:12px;font-size:12px;color:var(--muted);border-bottom:1px solid var(--line);padding-bottom:8px;margin-bottom:22px}
.runhead span:last-child{text-align:right}
.pageno{display:flex;justify-content:space-between;font-size:11px;color:var(--muted);border-top:1px solid var(--line);padding-top:8px;margin-top:26px}
h2{font:700 24px/1.25 var(--tf);color:var(--navy);display:flex;gap:12px;align-items:baseline;margin-bottom:14px}
h2 .n{flex:none;background:var(--navy);color:var(--gold2);font:700 15px var(--bf);border-radius:6px;padding:3px 9px}
h3{font:700 16px var(--bf);color:var(--blue2);margin:22px 0 8px}
p{margin:8px 0}.lead{font-size:16px;color:#1e293b;margin-bottom:14px}
.note{font-size:13px;color:var(--muted);margin-top:8px}
ul.list{margin:8px 0 8px 20px}ul.list li{margin:4px 0}
.tw{overflow-x:auto;margin:10px 0;border:1px solid var(--line);border-radius:6px}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th{background:var(--blue);color:#fff;text-align:left;font-weight:600;padding:8px 10px;white-space:nowrap}
td{padding:7px 10px;border-top:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}
tr:nth-child(even) td{background:#f8fafc}
td.mono{font:12px ui-monospace,Consolas,monospace}
table.kv th{width:30%;background:var(--sky);color:var(--navy);white-space:normal;border-top:1px solid #fff}
.chip{display:inline-block;font:700 11.5px var(--bf);border-radius:10px;padding:2px 9px;white-space:nowrap}
.chip.red{background:var(--rsoft);color:var(--red)}.chip.amber{background:var(--asoft);color:var(--amber)}
.chip.green{background:var(--gsoft);color:var(--green)}.chip.blue{background:var(--sky);color:var(--blue2)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0}
.stat{border:1px solid var(--line);border-top:3px solid var(--gold);border-radius:6px;padding:10px 12px}
.stat b{display:block;font:700 26px var(--tf);color:var(--navy)}.stat span{font-size:12px;color:var(--muted)}
.stat i{display:block;font-style:normal;font:600 12px var(--bf);text-transform:uppercase;letter-spacing:.06em;color:var(--blue2)}
.callout{border-left:4px solid var(--blue);background:var(--sky);border-radius:6px;padding:12px 14px;margin:14px 0}
.callout.red{border-color:var(--red);background:var(--rsoft)}.callout.amber{border-color:var(--amber);background:var(--asoft)}
.callout.green{border-color:var(--green);background:var(--gsoft)}
.callout b{display:block;margin-bottom:2px}
.flow{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch;margin:12px 0}
.step{flex:1 1 130px;border:1px solid var(--line);border-radius:6px;padding:8px 10px;background:var(--soft);position:relative}
.step b{display:block;font:700 12.5px var(--bf);color:var(--navy)}.step span{font:12px ui-monospace,Consolas,monospace;color:var(--blue2)}
pre{background:#0f172a;color:#e2e8f0;border-radius:6px;padding:10px 12px;font:12px/1.5 ui-monospace,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:8px 0}
.cover{background:linear-gradient(160deg,#0b2350,#13377a);color:#fff}
.cover .cv{padding:56px 48px 48px;min-height:520px;display:flex;flex-direction:column;justify-content:center}
.cover .org{font:600 13px var(--bf);letter-spacing:.16em;text-transform:uppercase;color:var(--gold2)}
.cover h1{font:700 40px/1.15 var(--tf);margin:14px 0 8px}
.cover .sub{font:600 18px var(--bf);color:#cfe0ff}
.cover p{max-width:560px;color:#e2e8f0;margin:16px 0}
.cover .case{display:inline-block;align-self:flex-start;border:1px solid var(--gold2);color:var(--gold2);border-radius:16px;padding:4px 12px;font:600 13px var(--bf);margin-top:6px}
.cover .auth{margin-top:34px;font-size:13px;color:#cbd5e1}.cover .auth b{display:block;color:#fff;font:700 18px var(--tf)}
.cover .rule{align-self:flex-start;height:4px;width:90px;background:var(--gold);border-radius:2px;margin-top:18px}
.vbox{border:1px solid var(--line);border-left:6px solid var(--green);border-radius:8px;padding:14px 16px;margin:12px 0;background:var(--gsoft)}
.vbox.red{border-left-color:var(--red);background:var(--rsoft)}.vbox.amber{border-left-color:var(--amber);background:var(--asoft)}
.vtop{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px}.vtop b{font:700 22px var(--tf);color:var(--ink)}
.vlabel{font:700 11px var(--bf);letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}.vkind{font-size:14px;color:var(--muted)}
.meter{height:8px;border-radius:4px;background:#e2e8f0;margin:10px 0 6px;overflow:hidden}
.meter i{display:block;height:100%;background:linear-gradient(90deg,#16a34a,#f59e0b 55%,#dc2626)}
.vfoot{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;font-size:13px;color:var(--muted)}
ol.path{list-style:none;margin:10px 0;padding:0;counter-reset:hop}
ol.path li{position:relative;padding:8px 10px 8px 40px;border-left:3px solid var(--blue);margin-left:12px;counter-increment:hop}
ol.path li:before{content:counter(hop);position:absolute;left:-14px;top:8px;width:24px;height:24px;border-radius:50%;background:var(--blue);color:#fff;font:700 12px/24px var(--bf);text-align:center}
ol.path li.red{border-left-color:var(--red)}ol.path li.red:before{background:var(--red)}
ol.path li.amber{border-left-color:var(--amber)}ol.path li.amber:before{background:var(--amber)}
ol.path li.green{border-left-color:var(--green)}ol.path li.green:before{background:var(--green)}
ol.path b{display:block;font:600 14px var(--bf);color:var(--ink);overflow-wrap:anywhere}ol.path span{display:block;font:12.5px ui-monospace,Consolas,monospace;color:var(--muted);overflow-wrap:anywhere}
ol.path em{display:block;font-style:normal;font-size:12.5px;color:var(--amber)}
.brandrow{display:flex;align-items:center;gap:14px;margin-bottom:26px}.brandrow img{height:64px;width:auto}
.brandrow .bn{font:700 18px var(--tf);color:#fff}.brandrow .ba{font:600 12px var(--bf);letter-spacing:.14em;text-transform:uppercase;color:var(--gold2)}
.cover .contact{margin-top:18px;font-size:12.5px;color:#cbd5e1}
.about{border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin-top:22px;background:var(--soft);font-size:13.5px}
.about h3{margin-top:0}.notice{font-size:12.5px;color:var(--muted);margin-top:8px}
.top img{height:34px;width:auto;flex:none}.runhead img{height:16px;width:auto;vertical-align:-3px;margin-right:6px}
.toc ol{margin:6px 0 0 22px}.toc li{margin:6px 0}.toc a{color:var(--blue2);text-decoration:none;font-weight:600}
@media (max-width:640px){.inner{padding:24px 18px}.cover .cv{padding:36px 22px;min-height:420px}.cover h1{font-size:30px}
.stats{grid-template-columns:repeat(2,1fr)}h2{font-size:20px}.runhead{flex-direction:column}}
@media print{body{background:#fff}.top,.scroll{display:none}main{padding:0;gap:0}.page{box-shadow:none;border-radius:0;max-width:none;break-after:page}
th{-webkit-print-color-adjust:exact;print-color-adjust:exact}.cls,.cover,.chip,.callout,.stat,h2 .n{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""


def _cell_html(v, col, mono=False):
    s = str(v if v is not None else "")
    key = s.strip().lower()
    if col and col.lower() in CHIP_COLS and key in RISK_WORDS:
        return f'<td><span class="chip {RISK_WORDS[key]}">{_e(s)}</span></td>'
    return f'<td class="mono">{_e(s)}</td>' if mono else f"<td>{_e(s)}</td>"


def _block_html(b):
    t = b["t"]
    if t == "p":
        return f"<p>{_e(b['text'])}</p>"
    if t == "lead":
        return f'<p class="lead">{_e(b["text"])}</p>'
    if t == "note":
        return f'<p class="note">{_e(b["text"])}</p>'
    if t == "h3":
        return f"<h3>{_e(b['text'])}</h3>"
    if t == "list":
        return '<ul class="list">' + "".join(f"<li>{_e(x)}</li>" for x in b["items"]) + "</ul>"
    if t == "kv":
        return '<div class="tw"><table class="kv">' + "".join(
            f"<tr><th>{_e(k)}</th><td>{_e(v)}</td></tr>" for k, v in b["rows"]) + "</table></div>"
    if t == "table":
        mono = set(b.get("mono") or [])
        head = "".join(f"<th>{_e(h)}</th>" for h in b["head"])
        rows = "".join("<tr>" + "".join(_cell_html(c, b["head"][i] if i < len(b["head"]) else "", i in mono)
                                        for i, c in enumerate(r)) + "</tr>" for r in b["rows"])
        return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
    if t == "stats":
        return '<div class="stats">' + "".join(f'<div class="stat"><i>{_e(a)}</i><b>{_e(v)}</b><span>{_e(s)}</span></div>'
                                               for a, v, s in b["items"]) + "</div>"
    if t == "callout":
        return f'<div class="callout {b.get("tone", "blue")}"><b>{_e(b["title"])}</b>{_e(b["text"])}</div>'
    if t == "flow":
        return '<div class="flow">' + "".join(f'<div class="step"><b>{_e(s["tactic"])}</b><span>{_e(", ".join(s["techniques"][:6]))}</span></div>'
                                              for s in b["steps"]) + "</div>"
    if t == "code":
        return "<pre>" + _e("\n".join(b["lines"])) + "</pre>"
    if t == "verdict":
        tone = {"Malicious": "red", "Suspicious": "amber"}.get(b["verdict"], "green")
        sc = max(0, min(100, int(b.get("score") or 0)))
        return (f'<div class="vbox {tone}"><div class="vtop"><span class="vlabel">{_e(b.get("label") or "Verdict")}</span>'
                f'<b>{_e(b["verdict"])}</b><span class="vkind">{_e(b.get("kind") or "")}</span></div>'
                f'<div class="meter" role="img" aria-label="Risk score {sc} of 100"><i style="width:{sc}%"></i></div>'
                f'<div class="vfoot"><span>Risk score <b>{sc}</b> / 100</span><span>{_e(b.get("text") or "")}</span></div></div>')
    if t == "path":
        items = "".join(f'<li class="{_e(x.get("tone") or "")}"><b>{_e(x["title"])}</b><span>{_e(x.get("sub") or "")}</span>'
                        + (f'<em>{_e(x["note"])}</em>' if x.get("note") else "") + "</li>" for x in b["steps"])
        return f'<ol class="path">{items}</ol>'
    return ""


def to_html(doc, brand=None):
    t = doc.get("theme") or _theme(brand)
    cls = doc["classification"]
    short_title = doc["title"]
    meta = " · ".join(x for x in (doc.get("reg_no"), doc["ref"], doc["system"], cls.title()) if x)
    nav = "".join(f'<a href="#{c["id"]}">{i} {_e(c["short"])}</a>' for i, c in enumerate(doc["chapters"], 1))
    total = len(doc["chapters"]) + 2
    prim = t["primary"] or "#123E6B"
    theme_css = (f":root{{--navy:{prim};--navy2:{_mix(prim, '#000000', 0.35)};--blue:{_mix(prim, '#ffffff', 0.12)};"
                 f"--blue2:{prim};--sky:{_mix(prim, '#ffffff', 0.9)};--gold:{t['highlight']};--gold2:{_mix(t['highlight'], '#ffffff', 0.25)}}}")
    logo = f'<img src="{t["logo"]}" alt="">' if t.get("logo") else ""
    small_logo = f'<img src="{t["logo"]}" alt="">' if t.get("logo") else ""
    foot_left = " · ".join(x for x in (t["org"], doc["footer"]) if x)
    contact = " · ".join(x for x in (t.get("contact"), t.get("address")) if x)
    about_rows = [("Organisation", t["org"]), ("Prepared by", doc["author"]), ("Role", doc["author_role"]),
                  ("Register No.", doc.get("reg_no")), ("Reference", doc["ref"]), ("Generated", doc["generated"]),
                  ("Classification", cls), ("Contact", t.get("contact")), ("Address", t.get("address")),
                  ("Produced with", f"{t['app']} (offline)" + (f", report version {t['version']}" if t.get("version") else ""))]
    about = ('<div class="about"><h3>About this document</h3><div class="tw"><table class="kv">'
             + "".join(f"<tr><th>{_e(k)}</th><td>{_e(v)}</td></tr>" for k, v in about_rows if v) + "</table></div>"
             + (f'<p class="notice">{_e(t["notice"])}</p>' if t.get("notice") else "") + "</div>")
    parts = [f"""<section class="page cover" aria-label="Cover"><div class="cls">{_e(cls)}</div><div class="cv">
<div class="brandrow">{logo}<div><div class="bn">{_e(t['org'])}</div><div class="ba">{_e(t['subtitle'])}</div></div></div>
<div class="org">{_e(doc['series'])}</div>
<h1>{_e(doc['title'])}</h1><div class="sub">{_e(doc['subtitle'])}</div><p>{_e(doc['blurb'])}</p>
{''.join(f'<span class="case">{_e(x)}</span> ' for x in (doc.get('reg_no'), doc['ref']) if x)}<div class="rule"></div>
<div class="auth">{'Prepared by' if doc['author'] else ''}<b>{_e(doc['author'])}</b><span>{_e(doc['author_role'])}</span><br>
Generated {_e(doc['generated'])}{(' · Case Builder #' + _e(doc['build'])) if doc.get('build') else ''}</div>
{f'<div class="contact">{_e(contact)}</div>' if contact else ''}</div><div class="cls">{_e(cls)}</div></section>""",
             f"""<section class="page toc" aria-label="Contents"><div class="cls">{_e(cls)}</div><div class="inner">
<div class="runhead"><span>{small_logo}{_e(t['org'])}</span><span>{_e(doc['doc_label'])}</span></div>
<h2>Contents</h2><ol>{''.join(f'<li><a href="#{c["id"]}">{_e(c["title"])}</a></li>' for c in doc['chapters'])}</ol>{about}
<div class="pageno"><span>{_e(foot_left)}</span><span>2 / {total}</span></div></div><div class="cls">{_e(cls)}</div></section>"""]
    for i, c in enumerate(doc["chapters"], 1):
        body = "".join(_block_html(b) for b in c["blocks"])
        num = "A" if c["id"] == "fa" else str(i)
        title = c["title"].split(": ", 1)[-1] if c["id"] == "fa" else c["title"]
        parts.append(f"""<section class="page" id="{c['id']}"><div class="cls">{_e(cls)}</div><div class="inner">
<div class="runhead"><span>{small_logo}{_e(short_title)}</span><span>{_e(doc['doc_label'])} {i} · {_e(c['short'])}</span></div>
<h2><span class="n">{_e(num)}</span><span>{_e(title)}</span></h2>
{body}<div class="pageno"><span>{_e(foot_left)}</span><span>{i + 2} / {total}</span></div></div><div class="cls">{_e(cls)}</div></section>""")
    mark = logo or f'<div class="mark">{_e("".join(w[0] for w in re.findall(r"[A-Za-z]+", t["org"])[:2]).upper() or "TG")}</div>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_e(doc['title'])}</title><style>{CSS}{theme_css}
.cover{{background:linear-gradient(160deg,var(--navy2),var(--navy))}}</style></head><body>
<header class="top">{mark}
<div style="min-width:0"><b>{_e(doc['title'])}</b><small>{_e(t['org'])} · {_e(meta)}</small></div></header>
<nav class="scroll" aria-label="Chapters">{nav}</nav><main>{''.join(parts)}</main></body></html>"""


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
        for b in c["blocks"]:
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
