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
              "proven": "green", "info": "blue"}
CHIP_COLS = ("risk", "severity", "strength", "priority", "provided", "verified")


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
    return {"kind": kind, "org": brand.get("organisation_name") or "", "author": brand.get("analyst_name") or m.get("actor") or "",
            "author_role": brand.get("report_subtitle") or "", "classification": (brand.get("classification") or "RESTRICTED").upper(),
            "ref": m.get("ref") or "", "system": f.get("system") or "", "generated": m["generated"], "build": m["build"],
            "footer": brand.get("footer_text") or ""}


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
    blocks = [{"t": "table", "head": ["Type", "Indicator", "Named in", "Found in the evidence"],
               "rows": [[i["type"], i["value"], ", ".join(i["sources"]), "; ".join(i["seen_in"]) or "not found"]
                        for i in f["indicators"] if i["hunt"] or i["seen_in_evidence"]][:100], "widths": [0.1, 0.34, 0.18, 0.38]}]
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
    return ""


def to_html(doc, brand=None):
    cls = doc["classification"]
    short_title = doc["title"]
    meta = " · ".join(x for x in (doc["ref"], doc["system"], cls.title()) if x)
    nav = "".join(f'<a href="#{c["id"]}">{i} {_e(c["short"])}</a>' for i, c in enumerate(doc["chapters"], 1))
    total = len(doc["chapters"]) + 2
    parts = [f"""<section class="page cover" aria-label="Cover"><div class="cls">{_e(cls)}</div><div class="cv">
<div class="org">{_e(doc['series'])}{(' · ' + _e(doc['org'])) if doc['org'] else ''}</div>
<h1>{_e(doc['title'])}</h1><div class="sub">{_e(doc['subtitle'])}</div><p>{_e(doc['blurb'])}</p>
{f'<span class="case">{_e(doc["ref"])}</span>' if doc['ref'] else ''}<div class="rule"></div>
<div class="auth">{'Prepared by' if doc['author'] else ''}<b>{_e(doc['author'])}</b><span>{_e(doc['author_role'])}</span><br>
Generated {_e(doc['generated'])} · Case Builder #{_e(doc['build'])}</div></div><div class="cls">{_e(cls)}</div></section>""",
             f"""<section class="page toc" aria-label="Contents"><div class="cls">{_e(cls)}</div><div class="inner">
<h2>Contents</h2><ol>{''.join(f'<li><a href="#{c["id"]}">{_e(c["title"])}</a></li>' for c in doc['chapters'])}</ol>
<div class="pageno"><span>{_e(doc['footer'])}</span><span>2 / {total}</span></div></div><div class="cls">{_e(cls)}</div></section>"""]
    for i, c in enumerate(doc["chapters"], 1):
        body = "".join(_block_html(b) for b in c["blocks"])
        num = c["title"].split(":")[0].replace("Annexure ", "") if c["id"] == "fa" else str(i)
        parts.append(f"""<section class="page" id="{c['id']}"><div class="cls">{_e(cls)}</div><div class="inner">
<div class="runhead"><span>{_e(short_title)}</span><span>{_e(doc['doc_label'])} {i} · {_e(c['short'])}</span></div>
<h2><span class="n">{_e(num if c['id'] != 'fa' else 'A')}</span><span>{_e(c['title'] if c['id'] != 'fa' else c['title'].split(': ', 1)[-1])}</span></h2>
{body}<div class="pageno"><span>{_e(doc['footer'])}</span><span>{i + 2} / {total}</span></div></div><div class="cls">{_e(cls)}</div></section>""")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_e(doc['title'])}</title><style>{CSS}</style></head><body>
<header class="top"><div class="mark">{_e(''.join(w[0] for w in re.findall(r'[A-Za-z]+', doc['title'])[:2]).upper() or 'CS')}</div>
<div style="min-width:0"><b>{_e(doc['title'])}</b><small>{_e(meta)}</small></div></header>
<nav class="scroll" aria-label="Chapters">{nav}</nav><main>{''.join(parts)}</main></body></html>"""


# ====================================================================== Markdown

def to_markdown(doc):
    out = [f"# {doc['title']}", "", f"*{doc['subtitle']}*", "", doc["blurb"], ""]
    meta = [("Reference", doc["ref"]), ("System", doc["system"]), ("Classification", doc["classification"]),
            ("Prepared by", doc["author"]), ("Generated", doc["generated"])]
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
            super().__init__({"kind": "case", "findings": []}, {"ref": doc["ref"] or f"{b.get('doc_prefix', 'TG')}-CB-{doc['build']}"}, "", b)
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
                 self._kv([["Reference", doc["ref"] or "—"], ["System", doc["system"] or "—"], ["Prepared by", doc["author"] or "—"],
                           ["Generated", doc["generated"]], ["Classification", doc["classification"]]]), PageBreak()]
            for c in doc["chapters"]:
                s += self._h1(c["title"])
                for blk in c["blocks"]:
                    s += self.block(blk)
            s += self._end()
            d.build(s, canvasmaker=rp._NumberedCanvas)
            return buf.getvalue()

    return DocPDF().build()
