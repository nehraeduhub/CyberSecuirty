"""Collected Evidence Report: one endpoint collection (TG-Collect .zip) written up with the findings in priority order
(P1 act now, P2 investigate, P3 record), the key questions, the evidence behind each priority and the chain of custody.
Rendered by case_docs, so it has the same branded format as the case study (HTML, Markdown, PDF)."""
import json
import re
import zipfile
from datetime import datetime

import activity
import case_docs

PRIORITY = {"high": ("P1", "Act now"), "medium": ("P2", "Investigate"), "info": ("P3", "Record")}
PRI_TONE = {"P1": "critical", "P2": "medium", "P3": "low"}
# what to do for a finding, by its area / wording
ACTIONS = [
    (r"remote access|anydesk|teamviewer|rustdesk|screenconnect", "Confirm with the user and IT whether it was authorised; if not, "
     "block its servers, uninstall after imaging and reset the user's passwords."),
    (r"mimikatz|hacking|attacker tool|lazagne|katz|tool", "Treat every credential used on this PC as stolen: reset them, "
     "check the domain logs for their use elsewhere, image memory before shutdown."),
    (r"powershell", "Decode the command, find its parent process and persistence, hunt the same command line on all hosts."),
    (r"autorun|persistence|scheduled task|run key", "Export the entry (and task XML) as evidence, identify the file it starts, "
     "hash it and hunt it estate-wide; remove only after imaging."),
    (r"real-time protection|defender|exclusion", "Find who turned protection off and when (Defender events 5001 / 5007); "
     "re-enable it by policy after the evidence is preserved."),
    (r"hosts file", "Record the entry, check whether it redirects a security or update site, restore the hosts file after imaging."),
    (r"default route|more than one path|non-domain network|wi-?fi|mobile|vpn", "Find the second connection (USB modem, Wi-Fi, "
     "tethering) in network profiles and SetupAPI; block it by policy (NAC / 802.1X / USB control)."),
    (r"connected to|external", "Look the destination up, block it if malicious, and pull proxy / firewall logs for every host "
     "that contacted it."),
    (r"download", "Hash the downloaded file, check Zone.Identifier for its source, and look for it being run (Prefetch, Amcache)."),
    (r"secure channel", "Check the computer account in AD (enabled, last logon, deleted?) and the DC logs for this PC."),
    (r"5719|netlogon", "Compare the dates with the attack dates: boots with no domain controller suggest an off-network session."),
    (r"usb", "Identify the device (vendor, serial) and who used it; check for data copied around those dates."),
]


def _action(area, text):
    s = f"{area} {text}".lower()
    if area.lower() == "persistence":      # the place matters more than the command it starts
        return [a for rx, a in ACTIONS if rx.startswith("autorun")][0]
    for rx, act in ACTIONS:
        if re.search(rx, s):
            return act
    return "Review the item with the evidence; record whether it is explained or malicious."


def _manifest(cid):
    """Files listed in the collector's manifest (path, bytes, SHA-256), read from the stored .zip."""
    zp = activity._dir(cid) / "collection.zip"
    try:
        with zipfile.ZipFile(zp) as z:
            name = next((n for n in z.namelist() if n.replace("\\", "/").rsplit("/", 1)[-1] == "manifest.json"), None)
            if not name:
                return {}
            with z.open(name) as fh:
                return json.loads(fh.read(8_000_000).decode("utf-8-sig", errors="replace"))
    except (OSError, zipfile.BadZipFile, ValueError):
        return {}


def prioritised(summary):
    """Every finding with its priority and action, P1 first (the order the collection was sorted in is kept within a priority)."""
    out = []
    for f in summary.get("flags") or []:
        p, label = PRIORITY.get(f.get("severity"), ("P3", "Record"))
        out.append({"priority": p, "label": label, "area": f.get("area", ""), "text": f.get("text", ""),
                    "action": _action(f.get("area", ""), f.get("text", ""))})
    out.sort(key=lambda x: x["priority"])
    return out


def _yes(v):
    return "Yes" if v else "No"


def build(cid, brand=None):
    c = activity.get(cid)
    if not c or not c.get("summary"):
        return None
    s = c["summary"]
    o = s.get("overview") or {}
    n = s.get("network") or {}
    sec = s.get("security") or {}
    dc = s.get("domain_contact") or {}
    pri = prioritised(s)
    cnt = {p: sum(1 for x in pri if x["priority"] == p) for p in ("P1", "P2", "P3")}
    t = case_docs._theme(brand)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    host = o.get("hostname") or c.get("host") or cid
    doc = {"kind": "evidence_report", "org": t["org"], "author": t["analyst"] or c.get("actor") or "", "author_role": t["subtitle"],
           "author_role_title": t.get("analyst_title") or "", "classification": t["classification"], "ref": o.get("case_ref") or "",
           "system": host, "generated": now, "build": "", "footer": t["footer"], "reg_no": "", "theme": t,
           "domain": o.get("domain") or "", "period": {"first": (o.get("collected_utc") or "")[:10], "last": ""},
           "sources": [c.get("name") or "collection.zip"],
           "series": "Collected Evidence Report", "title": f"Collected Evidence Report: {host}",
           "subtitle": f"{cnt['P1']} act-now · {cnt['P2']} investigate · {cnt['P3']} record",
           "blurb": "What the forensic collection of this computer shows, most urgent first, with the evidence behind each "
                    "item and the chain of custody.", "doc_label": "Evidence Report", "chapters": []}
    ch = doc["chapters"]

    # 1 priorities at a glance
    if cnt["P1"]:
        verdict = (f"{cnt['P1']} priority-1 finding(s): treat {host} as compromised until each is explained. Preserve memory and "
                   "disk before any change, isolate through the EDR (not by pulling power), then work the list below in order.")
        tone = "red"
    elif cnt["P2"]:
        verdict = f"No priority-1 finding; {cnt['P2']} item(s) to investigate before the computer is cleared."
        tone = "amber"
    else:
        verdict = "Nothing in this collection needs urgent action. Keep it as the baseline for this computer."
        tone = "green"
    ext = [x for x in n.get("connections") or [] if x.get("class") in ("external", "suspicious")]
    top = [x for x in pri if x["priority"] == "P1"][:10] or [x for x in pri if x["priority"] == "P2"][:10]
    ch.append({"id": "e1", "title": "Priorities at a glance", "short": "Priorities", "blocks": [
        {"t": "stats", "items": [["P1 · act now", cnt["P1"], "findings"], ["P2 · investigate", cnt["P2"], "findings"],
                                 ["P3 · record", cnt["P3"], "items"], ["External connections", len(ext), "at collection time"]]},
        {"t": "callout", "tone": tone, "title": "Verdict", "text": verdict},
        {"t": "h3", "text": "Do these first"},
        {"t": "table", "head": ["#", "Priority", "Finding", "What to do"],
         "rows": [[str(i), x["priority"], f"{x['area']}: {x['text']}", x["action"]] for i, x in enumerate(top, 1)]
         or [["—", "—", "Nothing urgent", "—"]], "widths": [0.05, 0.09, 0.4, 0.46]}]})

    # 2 all findings in priority order
    ch.append({"id": "e2", "title": "All findings in priority order", "short": "Findings", "blocks": [
        {"t": "table", "head": ["#", "Priority", "Area", "Finding", "What to do"],
         "rows": [[str(i), f"{x['priority']} {x['label']}", x["area"], x["text"], x["action"]] for i, x in enumerate(pri, 1)]
         or [["—", "—", "—", "No finding", "—"]], "widths": [0.04, 0.12, 0.12, 0.36, 0.36]},
        {"t": "note", "text": "P1 = act now (an attacker tool, remote-access tool, hidden persistence or disabled protection). "
                              "P2 = investigate (needs an explanation). P3 = record (context for the case). Addresses in your "
                              "Trusted Networks are never flagged."}]})

    # 3 key questions
    tools = [x for x in s.get("installed") or [] if x.get("tag")]
    ran = [x for x in s.get("used") or [] if x.get("tag")]
    auto = [x for x in (s.get("persistence") or {}).get("autoruns") or [] if x.get("tag")]
    defender = sec.get("defender") or {}
    rtp = defender.get("RealTimeProtectionEnabled") if isinstance(defender, dict) else None
    ev = s.get("event_logs") or []
    qa = [["Is the computer a domain member?", f"{o.get('domain_state') or 'unknown'} {o.get('domain') or o.get('workgroup') or ''}"
           f"{(' · logon server ' + o['logon_server']) if o.get('logon_server') else ''}".strip(), "Direct" if o.get("domain_state") else "Not established"],
          ["Did it reach the domain recently?", ("Secure channel working" if dc.get("secure_channel_ok") else "Secure channel FAILED"
                                                 if dc.get("secure_channel_ok") is False else "Secure channel not tested")
           + (f"; {dc.get('n5719')} NETLOGON 5719 boot(s) with no DC, {str(dc.get('first_5719') or '')[:10]} to {str(dc.get('last_5719') or '')[:10]}"
              if dc.get("n5719") else ""), "Direct" if dc.get("secure_channel_ok") is not None else "Not established"],
          ["Who was signed in?", o.get("logged_on_user") or "Not recorded by the collector", "Direct" if o.get("logged_on_user") else "Not established"],
          ["Remote-access or attacker tools present?", "; ".join(f"{x['name']} ({x['tag']})" for x in tools[:5])
           + ("; run: " + "; ".join(f"{x['program'].split(chr(92))[-1]} ({x['tag']})" for x in ran[:5]) if ran else "") or "None found",
           "Direct" if tools or ran else "Not established"],
          ["Talking to the internet at collection time?", "; ".join(f"{x.get('process')} → {x.get('remote')}" for x in ext[:6]) or "No external connection",
           "Direct" if ext else "Not established"],
          ["Hidden persistence?", "; ".join(f"{x.get('key')} {x.get('name')}: {x.get('command')}" for x in auto[:4]) or "None flagged",
           "Direct" if auto else "Not established"],
          ["Protection on?", "Real-time protection OFF" if rtp is False else "Real-time protection on" if rtp else "Not recorded",
           "Direct" if rtp is not None else "Not established"],
          ["Traffic paths", f"{len(n.get('default_routes') or [])} default route(s): " + ", ".join(str(r.get("next_hop")) for r in n.get("default_routes") or [])
           if n.get("default_routes") else "Not recorded", "Direct" if n.get("default_routes") else "Not established"],
          ["Is the collection complete?", f"{len(ev)} event log(s), {o.get('files') or 0} file(s) in the manifest, "
           f"{len(o.get('collection_errors') or [])} collector error(s); run as administrator: {_yes(o.get('admin'))}", "Direct"]]
    ch.append({"id": "e3", "title": "Key questions", "short": "Questions", "blocks": [{"t": "qa", "rows": qa}]})

    # 4 the evidence behind the priorities
    blocks = []

    def table(title, head, rows, widths=None, mono=()):
        if rows:
            blocks.extend([{"t": "h3", "text": title}, {"t": "table", "head": head, "rows": rows[:200],
                                                       **({"widths": widths} if widths else {}), "mono": list(mono)}])
    table("Remote-access and attacker tools installed", ["Program", "Version", "Installed", "Why"],
          [[x["name"], x.get("version") or "", x.get("installed") or "", x["tag"]] for x in tools])
    table("Tools and programs run", ["When", "Program", "Evidence", "Why"],
          [[x.get("time") or "", x["program"], x.get("evidence") or "", x["tag"]] for x in ran], mono=[1])
    table("Hidden persistence", ["Where", "Name", "Command", "Why"],
          [[x.get("key") or "", x.get("name") or "", x.get("command") or "", x["tag"]] for x in auto], mono=[2])
    table("External connections at collection time", ["Program", "Remote", "State", "Class"],
          [[x.get("process") or "", x.get("remote") or "", x.get("state") or "", x.get("class") or ""] for x in ext], mono=[1])
    table("Downloads to check", ["When", "File", "From", "Why"],
          [[x.get("time") or "", x.get("file") or "", x.get("url") or x.get("via") or "", x["tag"]] for x in s.get("downloads") or [] if x.get("tag")], mono=[1])
    if dc.get("network_profiles"):
        table("Networks this computer has joined", ["Network", "Type", "Category", "First", "Last"],
              [[x.get("name") or "", x.get("type") or "", x.get("category") or "", x.get("first_connected") or "", x.get("last_connected") or ""]
               for x in dc["network_profiles"]])
    table("USB devices", ["Device", "ID"], [[x.get("device") or "", x.get("id") or ""] for x in (s.get("usb") or {}).get("devices") or []], mono=[1])
    cn = s.get("counts") or {}
    blocks += [{"t": "h3", "text": "Everything else collected"},
               {"t": "table", "head": ["Evidence", "Items"], "rows": [[k.replace("_", " ").capitalize(), str(v)] for k, v in cn.items()],
                "widths": [0.7, 0.3]},
               {"t": "note", "text": "Full lists are in the portal: Endpoint Activity → this collection (timeline, installed, downloads, "
                                     "programs run, network and route, browser history, USB, persistence, security, files)."}]
    ch.append({"id": "e4", "title": "Evidence behind the priorities", "short": "Evidence", "blocks": blocks})

    # 5 chain of custody
    man = _manifest(cid)
    mf = [x for x in man.get("files") or [] if isinstance(x, dict)]
    ch.append({"id": "e5", "title": "Chain of custody", "short": "Custody", "blocks": [
        {"t": "kv", "rows": [["Collection file", c.get("name") or "collection.zip"], ["Size", case_docs._size(c.get("bytes") or 0)],
                             ["SHA-256 (as received)", c.get("sha256") or ""], ["Received by the portal", f"{c.get('uploaded') or ''} by {c.get('actor') or '—'}"],
                             ["Collected on the computer", f"{o.get('collected_utc') or ''} UTC by {o.get('examiner') or '—'}"],
                             ["Collector", f"TG forensic collector {o.get('collector') or ''}, administrator: {_yes(o.get('admin'))}"],
                             ["Case reference", o.get("case_ref") or "—"]]},
        {"t": "h3", "text": f"Files in the collection manifest ({len(mf)})"},
        {"t": "table", "head": ["File", "Bytes", "SHA-256"],
         "rows": [[x.get("path") or "", str(x.get("bytes") or ""), x.get("sha256") or ""] for x in mf[:400]] or [["—", "—", "—"]],
         "widths": [0.4, 0.12, 0.48], "mono": [2]}]
        + ([{"t": "h3", "text": "Collector errors"}, {"t": "list", "items": [str(e)[:200] for e in o.get("collection_errors")[:50]]}]
           if o.get("collection_errors") else [])
        + [{"t": "note", "text": "The .zip is stored read-only on the portal server exactly as received; its SHA-256 above was "
                                 "computed on arrival. Each file's SHA-256 was computed on the computer by the collector."}]})

    # 6 next steps
    steps = []
    if cnt["P1"]:
        steps += ["Image memory (WinPMem / DumpIt) and the disk (write-blocker, E01) before any change; verify the hashes.",
                  "Isolate the computer through the EDR console; keep it powered on.",
                  "Reset the passwords of every account used on this computer, including the passwords saved in its browsers."]
    if ext:
        steps.append("Block the external destinations above at the proxy / firewall and retro-hunt them across all imported logs.")
    steps += ["Build the case study: Case Builder → add this .zip and the other evidence (DC logs, EDR, proxy / firewall logs).",
              "Run the hunt packs HP-T1102-FB, HP-T1036-ONEDRIVE, HP-T1053-MASQ, HP-T1219 and HP-NETLOGON-5719 over the imported logs.",
              "Report to CERT-In within 6 hours of noticing the incident, following the department policy."]
    ch.append({"id": "e6", "title": "Next steps", "short": "Next steps", "blocks": [{"t": "list", "items": steps}]})
    return doc


def render(cid, fmt, brand=None):
    """-> (bytes, content type, file name) or None."""
    doc = build(cid, brand)
    if not doc:
        return None
    stem = re.sub(r"[^\w.-]+", "_", f"Evidence_Report_{doc['system']}_{doc['generated'][:10]}")[:90]
    if fmt == "md":
        return case_docs.to_markdown(doc).encode("utf-8"), "text/markdown; charset=utf-8", stem + ".md"
    if fmt == "pdf":
        return case_docs.to_pdf(doc, brand), "application/pdf", stem + ".pdf"
    return case_docs.to_html(doc, brand).encode("utf-8"), "application/octet-stream", stem + ".html"
