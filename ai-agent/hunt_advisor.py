"""Hunt advisor: after every Log Analysis, decide whether a threat hunt is needed and give the steps.

Input is the analysis result (findings, ATT&CK techniques, attacker IPs, affected users and hosts, IoCs).
Output: a priority (Urgent / Recommended / Routine / Not needed), the reasons, and ordered hunt steps.
Each step is a ready hunt query or ATT&CK hunt pack that the Threat Hunting page can run on the same logs
(the analysed logs are added to the hunting store automatically). Nothing is executed outside the portal.
"""
import ipaddress
import re

LATE = {"lateral-movement", "credential-access", "exfiltration", "impact", "command-and-control", "persistence",
        "privilege-escalation", "defense-evasion"}
# what usually comes next: technique (prefix) -> techniques worth hunting for afterwards
NEXT = {
    "T1110": ["T1078", "T1021.001", "T1021.002", "T1550.002", "T1098", "T1136.002"],
    "T1078": ["T1021.001", "T1021.002", "T1003.001", "T1098", "T1136.002", "T1053.005", "T1543.003", "T1484.001"],
    "T1190": ["T1505.003", "T1059.004", "T1105", "T1071", "T1548.003", "T1611"],
    "T1505": ["T1059.004", "T1105", "T1071", "T1003.001"],
    "T1566": ["T1059.001", "T1105", "T1547.001", "T1071", "T1218"],
    "T1059": ["T1105", "T1547.001", "T1053.005", "T1003.001", "T1071", "T1562.001"],
    "T1046": ["T1110.003", "T1021.002", "T1021.001", "T1047"],
    "T1003": ["T1550.002", "T1021.002", "T1558.003", "T1003.006", "T1484.001"],
    "T1558": ["T1550.002", "T1021.002", "T1003.006"],
    "T1021": ["T1003.001", "T1543.003", "T1053.005", "T1047", "T1486", "T1490"],
    "T1071": ["T1048", "T1567.002", "T1071.004", "T1090.003", "T1571"],
    "T1105": ["T1059.001", "T1547.001", "T1071", "T1219"],
    "T1219": ["T1021.001", "T1048", "T1567.002"],
    "T1486": ["T1490", "T1489", "T1070.001", "T1562.001"],
    "T1490": ["T1486", "T1489", "T1070.001"],
    "T1562": ["T1070.001", "T1486", "T1003.001"],
    "T1098": ["T1136.002", "T1484.001", "T1078"],
    "T1048": ["T1567.002", "T1071.004"],
}
SEV = {"critical": 4, "high": 3, "medium": 2, "low": 1, "info": 0}


def _techs(f):
    out = list(f.get("mitre_list") or [])
    if not out and f.get("mitre") and f["mitre"] != "-":
        out = [f["mitre"]]
    return [t for t in out if re.match(r"^T\d{4}(\.\d{3})?$", str(t))]


_INTERNAL = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10",
                                               "127.0.0.0/8", "169.254.0.0/16", "fc00::/7", "fe80::/10", "::1/128")]


def _external(ip):
    """Not an RFC 1918 / loopback / link-local address (documentation ranges count as external, as in the samples)."""
    try:
        a = ipaddress.ip_address(str(ip))
    except ValueError:
        return False
    return not a.is_multicast and not a.is_unspecified and not any(a.version == n.version and a in n for n in _INTERNAL)


def _safe(v):
    return bool(re.match(r"^[\w.@$\\:-]{1,120}$", str(v or "")))


def packs_for(technique, packs):
    """Hunt packs for this technique: exact match first, then the same parent technique."""
    exact = [p for p in packs if p["technique"] == technique]
    if exact:
        return exact
    base = technique.split(".")[0]
    return [p for p in packs if p["technique"].split(".")[0] == base]


def advise(result, packs=None, max_steps=18, caps=None):
    caps = {"scope": 6, "confirm": 6, "next": 4, "ioc": 1, **(caps or {})}
    if packs is None:
        import hunt
        packs = hunt.PACKS
    import rules as rulebook
    findings = [f for f in result.get("findings") or [] if not f.get("suppressed")]
    sev = {k: 0 for k in SEV}
    for f in findings:
        sev[f.get("severity", "info")] = sev.get(f.get("severity", "info"), 0) + 1
    techs, tactics = {}, set()
    for f in findings:
        if SEV.get(f.get("severity"), 0) < 2 and int(f.get("confidence") or 0) < 60:
            continue
        for t in _techs(f):
            techs.setdefault(t, {"findings": [], "sev": 0})
            techs[t]["findings"].append(f.get("title", ""))
            techs[t]["sev"] = max(techs[t]["sev"], SEV.get(f.get("severity"), 0))
            try:
                tactics.add(rulebook.technique(t)["tactic"])
            except Exception:  # noqa: BLE001 - unknown technique ids just have no tactic
                pass
    ips, users, hosts = {}, {}, {}
    for f in sorted(findings, key=lambda f: -SEV.get(f.get("severity"), 0)):
        w = SEV.get(f.get("severity"), 0)
        if w < 2:
            continue
        for ip in f.get("ips") or []:
            if _external(ip) and _safe(ip):
                ips[ip] = ips.get(ip, 0) + w
        for u in f.get("users") or []:
            if _safe(u) and u.lower() not in ("-", "unknown", "system", "anonymous logon"):
                users[u] = users.get(u, 0) + w
        for h in f.get("hosts") or []:
            if _safe(h) and h not in ("-", "unknown"):
                hosts[h] = hosts.get(h, 0) + w
    iocs = result.get("iocs") or {}
    ioc_n = sum(len(iocs.get(k) or []) for k in ("ips", "urls", "domains", "files"))
    late = sorted(tactics & LATE)

    reasons = []
    if sev["critical"] or sev["high"]:
        reasons.append(f"{sev['critical']} critical and {sev['high']} high findings in the logs")
    if techs:
        reasons.append(f"{len(techs)} ATT&CK techniques seen: {', '.join(sorted(techs)[:8])}")
    if late:
        reasons.append("later attack stages present (" + ", ".join(late) + "): the attacker may already be inside")
    if ips:
        reasons.append(f"{len(ips)} external source(s) involved - check where else they appear")
    if ioc_n:
        reasons.append(f"{ioc_n} indicators extracted - retro-hunt them across all stored logs")
    if sev["critical"] or (late and sev["high"]):
        priority = "Urgent"
    elif sev["high"] or techs:
        priority = "Recommended"
    elif findings:
        priority = "Routine"
    else:
        priority = "Not needed"
    if priority == "Not needed":
        reasons.append("no finding of medium severity or above: a scheduled hunt with the ATT&CK packs is enough")

    steps, seen = [], set()

    def add(kind, title, why, query=None, pack=None, technique=""):
        key = pack or query
        if key in seen or len(steps) >= max_steps or sum(1 for x in steps if x["kind"] == kind) >= caps[kind]:
            return
        seen.add(key)
        steps.append({"n": len(steps) + 1, "kind": kind, "title": title, "why": why, "query": query,
                      "pack": pack, "technique": technique})

    if priority != "Not needed":
        for ip in sorted(ips, key=lambda k: -ips[k])[:3]:
            add("scope", f"Scope attacker {ip}: every host and account it touched",
                "Shows how far this source got beyond the findings (other hosts, other accounts, successful logons).",
                f"ip={ip} | count by host, user, event_id")
        for u in sorted(users, key=lambda k: -users[k])[:2]:
            add("scope", f"Trace account '{u}': where it logged on and from which sources",
                "A compromised account is the usual path to lateral movement.",
                f"any_user={u} | count by host, src_ip, event_id")
        for h in sorted(hosts, key=lambda k: -hosts[k])[:2]:
            add("scope", f"Timeline of host {h}: what happened before and after",
                "Finds the first sign of compromise and what the attacker did next on the machine.",
                f"any_host={h} | count by event_id, user")
        for t in sorted(techs, key=lambda k: -techs[k]["sev"]):
            for p in packs_for(t, packs)[:2]:
                add("confirm", f"{p['name']} ({p['technique']})",
                    f"Confirms and widens '{techs[t]['findings'][0][:90]}' across all stored logs.", p.get("query"), p["id"], p["technique"])
        follow = []
        for t in techs:
            for pre, nxt in NEXT.items():
                if t.startswith(pre):
                    follow += [x for x in nxt if x not in techs]
        for t in dict.fromkeys(follow):
            for p in packs_for(t, packs)[:1]:
                add("next", f"Next stage? {p['name']} ({p['technique']})",
                    "Attackers who did what the findings show usually do this next - hunt for it before it is confirmed.",
                    p.get("query"), p["id"], p["technique"])
        if ioc_n:
            add("ioc", "Retro-hunt the extracted indicators across all stored logs",
                "Indicators from this analysis are matched against every event ever imported.", None, "@retro")
    return {"priority": priority, "needed": priority in ("Urgent", "Recommended"), "reasons": reasons, "steps": steps,
            "techniques": sorted(techs), "tactics": sorted(tactics), "counts": sev}
