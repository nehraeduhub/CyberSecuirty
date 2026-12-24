"""Attack map: the ATT&CK kill chain of one investigation (log analysis, EVTX forensic case, Case Builder case or
endpoint collection), tactic by tactic, with the techniques seen and what is not established."""
import json
import re

import rules

TACTIC_ORDER = list(rules.TACTIC_ORDER)
# endpoint-collection flags (activity.py) -> technique
FLAG_TECH = [(r"remote access", "T1219", "Remote Access Software", "Command and Control"),
             (r"powershell", "T1059.001", "PowerShell", "Execution"),
             (r"autorun", "T1547.001", "Registry Run Keys / Startup Folder", "Persistence"),
             (r"real-time protection is off|defender exclusion", "T1562.001", "Disable or Modify Tools", "Defense Evasion"),
             (r"hosts file", "T1565.001", "Stored Data Manipulation (hosts file)", "Impact"),
             (r"^downloaded", "T1105", "Ingress Tool Transfer", "Command and Control"),
             (r"was run", "T1204.002", "User Execution: Malicious File", "Execution"),
             (r"connected to .*\((external|suspicious)\)", "T1071.001", "Application Layer Protocol: Web", "Command and Control"),
             (r"default routes|non-domain network", "T1133", "Alternate network path", "Initial Access"),
             (r"detection", "T1204", "Malware detected by Defender", "Execution"),
             (r"attacker tool|hacking", "T1588.002", "Tool", "Resource Development")]


def build(techs, title="", kind="", ref=""):
    """techs: [{id, name, tactic, count, source, evidence}] -> the map."""
    by = {}
    for t in techs:
        tac = t.get("tactic") or "Other"
        cur = by.setdefault(tac, {})
        k = t.get("id") or t.get("name")
        if t.get("id") and not t.get("name"):
            try:
                t = dict(t, name=rules.technique(t["id"]).get("name") or rules.technique(t["id"].split(".")[0]).get("name") or "")
            except Exception:  # noqa: BLE001
                pass
        if k in cur:
            cur[k]["count"] += int(t.get("count") or 1)
            if t.get("evidence") and len(cur[k]["evidence"]) < 4:
                cur[k]["evidence"].append(str(t["evidence"])[:200])
        else:
            cur[k] = {"id": t.get("id") or "", "name": t.get("name") or "", "count": int(t.get("count") or 1),
                      "source": t.get("source") or "", "evidence": [str(t["evidence"])[:200]] if t.get("evidence") else []}
    tactics, step = [], 0
    for tac in TACTIC_ORDER + sorted(x for x in by if x not in TACTIC_ORDER):
        seen = tac in by
        if not seen and tac not in TACTIC_ORDER:
            continue
        step += 1 if seen else 0
        tactics.append({"tactic": tac, "seen": seen, "step": step if seen else None,
                        "techniques": sorted(by.get(tac, {}).values(), key=lambda x: -x["count"])})
    path = [t["tactic"] for t in tactics if t["seen"]]
    missing = [t for t in ("Initial Access", "Execution", "Persistence", "Command and Control", "Exfiltration") if t not in path]
    return {"title": title, "kind": kind, "ref": ref, "tactics": tactics, "path": path, "techniques": sum(len(t["techniques"]) for t in tactics),
            "not_established": missing}


def _tech(tid):
    try:
        import domain_forensics
        return domain_forensics.technique(tid)
    except Exception:  # noqa: BLE001
        return {"id": tid, "name": "", "tactic": ""}


def from_analysis(aid):
    import history
    a = history.load(aid)
    if not a:
        return None
    techs = [{"id": m["technique"], "name": m.get("name"), "tactic": m.get("tactic"), "count": m.get("events") or 1,
              "source": "logs", "evidence": ", ".join(m.get("findings") or [])[:200]} for m in a.get("attack_mapping") or []]
    m = history.meta(aid) or {}
    return build(techs, m.get("name") or "Log analysis", "analysis", aid)


def from_evtx(cid):
    import hunt_api
    c = hunt_api.load_case(cid)
    if not c:
        return None
    res = c.get("result") if isinstance(c.get("result"), dict) else c
    techs = []
    for f in res.get("findings") or []:
        t = f.get("technique") if isinstance(f.get("technique"), dict) else _tech(str(f.get("technique") or ""))
        techs.append({"id": t.get("id"), "name": t.get("name"), "tactic": f.get("tactic") or t.get("tactic"), "count": f.get("count") or 1,
                      "source": "event logs", "evidence": f.get("title")})
    meta = c.get("meta") or {}
    return build(techs, meta.get("name") or c.get("name") or "EVTX forensic case", "evtx", cid)


def from_build(bid):
    import case_builder
    p = case_builder.output(int(bid), "facts", "json")
    if not p:
        return None
    f = json.loads(p.read_text(encoding="utf-8"))
    techs = [{"id": t["id"], "name": t["name"], "tactic": t["tactic"], "count": 1, "source": ", ".join(t.get("sources") or []),
              "evidence": "reported" if t.get("sources") == ["report"] else "seen in " + ", ".join(t.get("sources") or [])}
             for t in f.get("techniques") or []]
    m = build(techs, f.get("meta", {}).get("title") or f"Case Builder #{bid}", "build", str(bid))
    m["questions"] = f.get("questions") or []
    return m


def from_collection(cid):
    import activity
    c = activity.get(cid)
    if not c or not c.get("summary"):
        return None
    techs = []
    for fl in c["summary"].get("flags") or []:
        text = f"{fl.get('area', '')}: {fl.get('text', '')}"
        for rx, tid, name, tac in FLAG_TECH:
            if re.search(rx, fl.get("text", ""), re.I) or (rx == "^downloaded" and fl.get("area") == "Downloaded"):
                techs.append({"id": tid, "name": name, "tactic": tac, "count": 1, "source": "collection", "evidence": text})
                break
    if c.get("evtx_case"):
        ev = from_evtx(c["evtx_case"])
        for t in (ev or {}).get("tactics") or []:
            for x in t["techniques"]:
                techs.append({"id": x["id"], "name": x["name"], "tactic": t["tactic"], "count": x["count"], "source": "event logs",
                              "evidence": "; ".join(x["evidence"][:1])})
    return build(techs, f"Endpoint collection {c.get('host') or cid}", "collection", cid)


LOADERS = {"analysis": from_analysis, "evtx": from_evtx, "build": from_build, "collection": from_collection}


def load(kind, sid):
    fn = LOADERS.get(kind)
    if not fn:
        raise ValueError("unknown source")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", str(sid or "")):
        raise ValueError("bad id")
    return fn(sid)


def sources(include_builds=True):
    out = []
    try:
        import history
        for m in history.list_all():
            if m.get("kind") != "host":
                out.append({"kind": "analysis", "id": m["id"], "title": m.get("name") or m["id"], "when": m.get("time", "")})
    except Exception:  # noqa: BLE001
        pass
    try:
        import hunt_api
        for c in hunt_api.list_cases()["cases"]:
            out.append({"kind": "evtx", "id": c["id"], "title": c.get("name") or c["id"], "when": c.get("created", "")})
    except Exception:  # noqa: BLE001
        pass
    if include_builds:
        try:
            import case_builder
            for b in case_builder.list_builds():
                if b.get("status") == "done":
                    out.append({"kind": "build", "id": str(b["id"]), "title": b.get("title") or f"Build #{b['id']}",
                                "when": b.get("finished") or b.get("created") or ""})
        except Exception:  # noqa: BLE001
            pass
    try:
        import activity
        for c in activity.list_collections():
            if c.get("status") == "done":
                out.append({"kind": "collection", "id": c["id"], "title": f"Collection {c.get('host') or c['id']}",
                            "when": c.get("collected") or c.get("uploaded") or ""})
    except Exception:  # noqa: BLE001
        pass
    out.sort(key=lambda x: str(x["when"]), reverse=True)
    return out
