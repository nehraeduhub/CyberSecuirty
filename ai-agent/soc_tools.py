"""SOC tool recommendations: what to configure in SOAR, NDR, EDR/XDR, SIEM, perimeter controls (firewall / WAF /
proxy / DNS), identity (IAM / PAM), email security, vulnerability management, threat-intel platforms and deception,
for the findings of one analysis or one EVTX forensic case.

Everything here is a recommendation. The platform never pushes a rule or runs an action in another tool.
Ready-to-paste artefacts are generated from the evidence (Suricata rules, a Zeek Intel file, Splunk / Sentinel /
Elastic / hunt queries, a block list and a vendor-neutral SOAR playbook). Trusted networks, ISP addresses and
assets are never put in a block list or an indicator rule.
"""
import ipaddress
import json
import re

import knowledge
import rules

SEV_RANK = {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
PRIORITY = {4: "Now", 3: "Now", 2: "This week", 1: "Plan", 0: "Plan"}
TRUSTED = {"configured_internal", "approved_asset", "configured_isp", "known_external_service"}

TOOLS = {
    "soar": {"name": "SOAR", "icon": "🤖", "examples": "Cortex XSOAR, Splunk SOAR, Microsoft Sentinel playbooks, "
             "IBM QRadar SOAR, Tines; open source: Shuffle, TheHive + Cortex",
             "role": "Automates enrichment, containment and case handling, with an analyst approval step for "
                     "disruptive actions."},
    "ndr": {"name": "NDR", "icon": "🛰️", "examples": "Darktrace, Vectra AI, ExtraHop Reveal(x), Corelight, Cisco "
            "Secure Network Analytics; open source: Zeek, Suricata, Arkime, Security Onion",
            "role": "Watches east-west and north-south traffic for C2, lateral movement, tunnelling and exfiltration "
                    "that logs alone miss."},
    "edr": {"name": "EDR / XDR", "icon": "💻", "examples": "Microsoft Defender for Endpoint, CrowdStrike Falcon, "
            "SentinelOne, Sophos Intercept X; open source: Wazuh, Velociraptor, Sysmon",
            "role": "Process, memory and file telemetry on endpoints and servers; host isolation and remote forensics."},
    "siem": {"name": "SIEM", "icon": "📊", "examples": "Splunk, Microsoft Sentinel, Elastic Security, IBM QRadar, "
             "Wazuh, this agent's Threat Hunting store",
             "role": "Correlation rules, retention and hunting across every log source."},
    "perimeter": {"name": "Firewall / WAF / proxy / DNS", "icon": "🧱",
                  "examples": "NGFW (Palo Alto, Fortinet, Check Point, pfSense), WAF (ModSecurity + OWASP CRS, "
                              "Cloudflare, AWS WAF), web proxy, DNS firewall (RPZ, Infoblox, Pi-hole)",
                  "role": "Blocks known-bad addresses, domains and requests at the edge."},
    "iam": {"name": "Identity (IAM / PAM)", "icon": "🔑", "examples": "Active Directory / Entra ID with MFA and "
            "Conditional Access, Okta, CyberArk / Delinea PAM, Microsoft LAPS, Defender for Identity",
            "role": "Stops credential abuse: MFA, privileged-access control, tiering and account hygiene."},
    "email": {"name": "Email security", "icon": "✉️", "examples": "Microsoft Defender for Office 365, Proofpoint, "
              "Mimecast, SPF / DKIM / DMARC", "role": "Blocks phishing and malicious attachments before delivery."},
    "vuln": {"name": "Vulnerability management", "icon": "🩹", "examples": "Tenable Nessus, Qualys, Rapid7, "
             "OpenVAS / Greenbone", "role": "Finds and tracks the weaknesses that were exploited."},
    "tip": {"name": "Threat intelligence platform", "icon": "🌐", "examples": "MISP, OpenCTI, ThreatConnect, "
            "Anomali", "role": "Stores the incident indicators and shares them with every other control."},
    "deception": {"name": "Deception", "icon": "🪤", "examples": "Thinkst Canary / canarytokens, honey accounts, "
                  "honey SPNs, decoy file shares", "role": "Cheap, high-fidelity alerts on attackers moving inside."},
    "backup": {"name": "Backup & recovery", "icon": "💾", "examples": "immutable / offline backups (Veeam hardened "
               "repository, object lock), tested restore runbooks", "role": "Guarantees recovery from destruction."},
}

# (tool, tactics, technique prefixes, title, detail, automation)
# detail may use {users} {hosts} {ips} {domains} - filled from the matching findings.
RECS = [
    # ---------- SOAR
    ("soar", {"Credential Access", "Authentication", "Initial Access"}, ("T1110", "T1078"),
     "Playbook: account compromise / brute force",
     "Trigger on 'successful logon after failures', password spray and impossible-travel alerts. Steps: enrich the "
     "source IP (threat intel + your trusted inventory) -> if not trusted, block it on the firewall for 24 h -> "
     "disable or reset {users}, revoke sessions and tokens -> notify the user's manager -> open a case with the "
     "evidence attached.", "approval"),
    ("soar", {"Execution", "Persistence", "Command and Control", "Impact", "Defense Evasion"}, (),
     "Playbook: malware / hands-on-keyboard on a host",
     "Trigger on EDR or IDS high-severity alerts. Steps: collect process tree + memory triage -> isolate {hosts} "
     "through the EDR (keep the management channel) -> hash and submit dropped files to the sandbox -> search the "
     "SIEM for the same hashes / domains on other hosts -> create the eradication ticket.", "approval"),
    ("soar", {"Command and Control", "Exfiltration"}, ("T1071", "T1568", "T1572", "T1048", "T1041"),
     "Playbook: C2 / exfiltration indicator",
     "Trigger on beaconing, DNS tunnelling or large outbound transfers. Steps: resolve and enrich {ips} {domains} -> "
     "add them to the DNS firewall / proxy block list -> find every internal host that contacted them in the last "
     "30 days -> isolate those hosts -> legal / data-protection assessment if data left the network.", "approval"),
    ("soar", {"Web Attack"}, ("T1190",),
     "Playbook: web application attack",
     "Trigger on WAF / web-log attack alerts. Steps: enrich the attacker IP -> rate-limit or block at the WAF -> "
     "check the response codes and application logs for success -> open a vulnerability ticket for the targeted "
     "URL and component.", "automatic"),
    ("soar", {"Lateral Movement", "Privilege Escalation"}, ("T1021", "T1550", "T1003", "T1558"),
     "Playbook: lateral movement / credential theft",
     "Trigger on pass-the-hash, Kerberoasting, DCSync or one account reaching many hosts. Steps: list every host "
     "{users} logged on to -> reset those passwords (twice for krbtgt) -> rotate local admin passwords with LAPS "
     "-> isolate {hosts} if malware is confirmed -> raise to the incident commander.", "approval"),
    ("soar", {"Defense Evasion"}, ("T1070", "T1562"),
     "Playbook: log tampering",
     "Trigger on audit-log cleared or logging disabled. Steps: pull the copy held by the SIEM / collector -> "
     "re-enable the audit policy on {hosts} via GPO -> raise the incident severity automatically (log clearing "
     "almost always follows a compromise).", "automatic"),
    # ---------- NDR
    ("ndr", {"Command and Control"}, ("T1071", "T1568", "T1573", "T1095"),
     "Detect C2 beaconing and DGA traffic",
     "Enable beacon / periodicity analytics and JA3/JA4 + certificate profiling; watch {ips} {domains}. Load the "
     "generated Suricata rules and Zeek Intel file below so any further contact alerts at once.", "automatic"),
    ("ndr", {"Exfiltration", "Collection"}, ("T1048", "T1041", "T1567", "T1572"),
     "Detect exfiltration and tunnelling",
     "Alert on large or unusual outbound volume per host, long DNS queries / TXT floods and uploads to cloud "
     "storage. Baseline the normal egress of {hosts}.", "automatic"),
    ("ndr", {"Lateral Movement", "Discovery", "Reconnaissance"}, ("T1021", "T1046", "T1018", "T1550", "T1135"),
     "Watch east-west traffic",
     "Place sensors on core / data-centre segments (SPAN or TAP), not only the internet edge. Alert on SMB/RPC/WinRM "
     "/RDP from workstations to many hosts, internal port scans and new admin-protocol pairs - activity like "
     "{users} on {hosts}.", "automatic"),
    ("ndr", set(), ("T1558", "T1003.006", "T1110.003", "T1550", "T1557"),
     "Kerberos and NTLM protocol analytics",
     "Turn on Kerberos analytics (RC4 TGS requests = Kerberoasting, AS-REP without pre-auth), DRSUAPI replication "
     "from non-DC addresses (DCSync) and NTLM relay / spray detection.", "automatic"),
    # ---------- EDR
    ("edr", {"Execution", "Persistence", "Defense Evasion", "Privilege Escalation"}, ("T1059", "T1543", "T1053", "T1218"),
     "Hunt and contain on the endpoints",
     "Isolate {hosts} if malicious execution is confirmed. Hunt for the same command lines, services and scheduled "
     "tasks fleet-wide. Enable attack-surface-reduction rules (block Office child processes, obfuscated scripts, "
     "LSASS credential theft) and PowerShell script-block logging.", "approval"),
    ("edr", set(), ("T1003", "T1555", "T1552"),
     "Protect credentials on endpoints and domain controllers",
     "Enable LSA protection (RunAsPPL) and Credential Guard; alert on LSASS access, ntdsutil / vssadmin IFM and "
     "shadow-copy access on domain controllers. Collect a memory image from {hosts} before reboot.", "approval"),
    ("edr", {"Impact"}, ("T1486", "T1490", "T1485"),
     "Ransomware / destruction protection",
     "Turn on ransomware protection (controlled folder access / rollback), alert on vssadmin / bcdedit / wbadmin "
     "deletion, and isolate {hosts} immediately on encryption behaviour.", "automatic"),
    ("edr", {"Command and Control", "Exfiltration"}, ("T1105", "T1071"),
     "Find the process behind the traffic",
     "Use EDR network telemetry to tie the connections to {ips} {domains} to a process and user, then hunt that "
     "binary's hash on every host.", "manual"),
    # ---------- SIEM
    ("siem", {"Credential Access", "Authentication"}, ("T1110", "T1078"),
     "Correlation rules for authentication attacks",
     "Rules: >10 failures from one source then a success (15 min); one source failing on >5 accounts (spray); "
     "logons from public addresses not in your trusted inventory; first-seen country / ASN per user. Use the "
     "generated queries below to check the last 90 days.", "automatic"),
    ("siem", {"Lateral Movement", "Privilege Escalation", "Persistence"}, ("T1021", "T1098", "T1136", "T1543", "T1053"),
     "Correlation rules for lateral movement and persistence",
     "Rules: one account logging on to >3 hosts in 15 min; changes to privileged groups (4728/4732/4756); new "
     "services (7045/4697) and scheduled tasks (4698) on servers; account creation outside change windows.",
     "automatic"),
    ("siem", {"Command and Control", "Exfiltration", "Collection"}, (),
     "Correlation rules for C2 and exfiltration",
     "Rules: periodic connections to one destination (beaconing); NXDOMAIN bursts / long DNS labels; outbound "
     "volume >3x the host's baseline; any hit on the indicators below. Keep DNS and proxy logs at least 90 days.",
     "automatic"),
    ("siem", {"Defense Evasion"}, ("T1070", "T1562"),
     "Protect the logging pipeline",
     "Alert on 1102 / 104, audit-policy changes (4719) and agents that stop sending. Forward logs in near real time "
     "so clearing a local log never destroys the only copy.", "automatic"),
    # ---------- perimeter
    ("perimeter", {"Command and Control", "Exfiltration", "Initial Access", "Credential Access", "Authentication",
                   "Reconnaissance", "Web Attack"}, (),
     "Block the attacker infrastructure",
     "Block {ips} at the firewall and {domains} on the proxy / DNS firewall (see the block list below; trusted "
     "networks are never included). Review allow-rules that let the traffic through and restrict outbound DNS to "
     "your resolvers.", "approval"),
    ("perimeter", {"Web Attack"}, ("T1190",),
     "Harden the WAF",
     "Run the OWASP Core Rule Set in blocking mode for the targeted application, add virtual patches for the "
     "exploited paths and rate-limit authentication endpoints.", "approval"),
    ("perimeter", {"Lateral Movement"}, ("T1021",),
     "Segment admin protocols",
     "Allow RDP / SMB / WinRM / SSH to servers only from jump hosts; block workstation-to-workstation SMB.",
     "manual"),
    # ---------- identity
    ("iam", {"Credential Access", "Authentication", "Initial Access"}, ("T1110", "T1078", "T1558", "T1003"),
     "Credential hygiene and MFA",
     "Reset {users}; enforce MFA on VPN, RDP gateways, email and admin portals; block legacy authentication; set a "
     "smart lockout policy. Give service accounts long random passwords or gMSA, and AES-only Kerberos.", "approval"),
    ("iam", {"Privilege Escalation", "Lateral Movement", "Persistence"}, ("T1098", "T1003.006", "T1484", "T1134"),
     "Privileged access control",
     "Remove unexpected members from privileged groups, apply the AD tier model (no domain admins on workstations), "
     "deploy LAPS, vault privileged credentials in a PAM and require just-in-time elevation. After DCSync or NTDS "
     "theft reset krbtgt twice (10+ hours apart).", "approval"),
    # ---------- email
    ("email", set(), ("T1566", "T1204", "T1534"),
     "Stop the phishing path",
     "Block the sender and lookalike domains, detonate attachments and URLs in a sandbox, purge delivered messages, "
     "and enforce DMARC p=reject for your own domains.", "approval"),
    # ---------- vulnerability management
    ("vuln", {"Web Attack"}, ("T1190", "T1068", "T1133", "T1210"),
     "Close the exploited weakness",
     "Scan the targeted systems ({hosts}), patch or mitigate the exploited component first, and track the fix to "
     "closure. Remove internet exposure that is not needed.", "manual"),
    # ---------- TIP
    ("tip", set(), (), "Share the incident indicators",
     "Add the non-trusted indicators of this incident ({ips} {domains}) to MISP / OpenCTI with a sighting, so the "
     "firewall, proxy, EDR and SIEM feeds pick them up automatically.", "automatic"),
    # ---------- deception
    ("deception", {"Lateral Movement", "Discovery"}, ("T1558", "T1003", "T1087", "T1021", "T1110.003"),
     "Plant tripwires",
     "Create a honey account with a registered SPN (any Kerberoast of it is malicious), canary tokens on file "
     "shares and a decoy admin host. Alert on any use.", "manual"),
    # ---------- backup
    ("backup", {"Impact"}, ("T1486", "T1490", "T1485"),
     "Protect the recovery path",
     "Verify immutable / offline backups of {hosts}, restrict backup-console access to PAM, and test a restore.",
     "manual"),
]

GAPS = {   # coverage area of the analysis -> what to deploy
    "Network / firewall": ("ndr", "No network telemetry: deploy NDR sensors (Zeek / Suricata or a commercial NDR) on "
                                  "the internet edge and core switches, and forward firewall allow + deny logs."),
    "Process / endpoint": ("edr", "No endpoint process telemetry: deploy an EDR (or Sysmon + Wazuh) on servers and "
                                  "workstations, and enable process-creation auditing with command lines (4688)."),
    "DNS": ("perimeter", "No DNS logs: enable resolver query logging and send it to the SIEM; consider a DNS firewall."),
    "IDS / EDR alerts": ("ndr", "No IDS / EDR alerts in the data: forward Suricata / NDR and EDR alerts to the SIEM."),
    "Web / API": ("perimeter", "No web logs: forward web-server, reverse-proxy and WAF logs."),
    "Authentication & UEBA": ("iam", "No authentication logs: forward domain-controller, IdP (Entra / Okta) and VPN "
                                     "authentication events."),
    "VPN": ("iam", "No VPN logs: forward VPN authentication and session logs (assigned IP mapping)."),
    "Windows": ("siem", "No Windows logs: forward Security, System, Sysmon and PowerShell logs from DCs and servers."),
}

_DOMAIN_RE = re.compile(r"^(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")
_USER_RE = re.compile(r"^[\w.$@\\ -]{1,64}$")


def _public(ip):
    try:
        ipaddress.ip_address(str(ip).strip())
    except ValueError:
        return False
    return knowledge.is_public_ip(str(ip).strip())


def _tactics_of(techs):
    out = set()
    for t in techs:
        try:
            tac = rules.technique(t).get("tactic")
        except Exception:  # noqa: BLE001 - unknown technique id
            tac = None
        if tac:
            out.add(tac)
    return out


# ------------------------------------------------------------------ adapters

def items_from_analysis(a):
    """Normalise the findings of a log analysis."""
    trusted_ips = set(a.get("iocs", {}).get("trusted") or [])
    items = []
    for f in a.get("findings", []):
        techs = list(f.get("mitre_list") or ([f["mitre"]] if f.get("mitre") and f["mitre"] != "-" else []))
        ips = []
        for c in f.get("trust_context") or []:
            if c.get("ip") and c.get("category") not in TRUSTED:
                ips.append(c["ip"])
        for ip in f.get("ips") or []:
            if ip not in trusted_ips and ip not in ips and not any(
                    c.get("ip") == ip and c.get("category") in TRUSTED for c in f.get("trust_context") or []):
                ips.append(ip)
        items.append({"ref": f.get("fid") or f.get("id"), "title": f.get("title", ""), "severity": f.get("severity", "info"),
                      "tactics": {f.get("category", "")} | _tactics_of(techs), "techniques": techs,
                      "users": list(f.get("users") or [])[:20], "hosts": list(f.get("hosts") or [])[:20], "ips": ips[:30]})
    return items


def items_from_evtx(res):
    """Normalise the findings of an EVTX domain-compromise case."""
    items = []
    for f in res.get("findings", []):
        tech = f.get("technique") or {}
        ips = [x["ip"] for x in f.get("ips") or [] if x.get("class") not in TRUSTED and x.get("ip")]
        items.append({"ref": f.get("id"), "title": f.get("title", ""), "severity": f.get("severity", "info"),
                      "tactics": {f.get("tactic") or tech.get("tactic") or ""}, "techniques": [tech.get("id", "")],
                      "users": list(f.get("users") or [])[:20], "hosts": list(f.get("hosts") or [])[:20], "ips": ips})
    return items


# ------------------------------------------------------------------ core

def _fmt_list(vals, n=6, empty=""):
    seen, out = set(), []
    for v in vals:                       # CORP\svc_sql, corp\svc_sql and svc_sql@corp.local are one account
        key = str(v).split("\\")[-1].split("@")[0].lower() if v else ""
        if key and key not in seen:
            seen.add(key)
            out.append(str(v).split("\\")[-1])
    vals = out
    if not vals:
        return empty
    return ", ".join(vals[:n]) + (f" (+{len(vals) - n} more)" if len(vals) > n else "")


def recommend(items, coverage=None, domains=None, urls=None, hashes=None, block_ips=None):
    """items: normalised findings. Returns {tools: [...], gaps: [...], artefacts: {...}, summary}."""
    domains = [d for d in (domains or []) if _DOMAIN_RE.match(str(d).lower())]
    by_tool = {}
    for tool, tactics, prefixes, title, detail, automation in RECS:
        if tool == "tip":
            match = [i for i in items if i["ips"] or domains]
        else:
            match = [i for i in items if (i["tactics"] & tactics) or
                     any(t.startswith(p) for t in i["techniques"] for p in prefixes)]
        if not match:
            continue
        sev = max(SEV_RANK.get(i["severity"], 0) for i in match)
        if tool == "tip" and sev < 2:
            continue
        users = [u for i in match for u in i["users"]]
        hosts = [h for i in match for h in i["hosts"]]
        ips = [ip for i in match for ip in i["ips"] if _public(ip)]
        text = detail.format(users=_fmt_list(users, empty="the affected accounts"),
                             hosts=_fmt_list(hosts, empty="the affected hosts"),
                             ips=_fmt_list(ips, empty="the external addresses"),
                             domains=_fmt_list(domains, 4, empty=""))
        text = re.sub(r"\s{2,}", " ", text).replace(" ,", ",")
        by_tool.setdefault(tool, []).append({
            "title": title, "detail": text, "priority": PRIORITY[sev], "severity": [k for k, v in SEV_RANK.items() if v == sev][0],
            "automation": automation, "findings": list(dict.fromkeys(i["ref"] for i in match))[:12]})
    gaps = []
    for c in coverage or []:
        if not c.get("available") and c.get("area") in GAPS:
            tool, text = GAPS[c["area"]]
            gaps.append({"area": c["area"], "tool": TOOLS[tool]["name"], "recommendation": text})
    order = list(TOOLS)
    tools = []
    for t in order:
        if t in by_tool:
            recs = sorted(by_tool[t], key=lambda r: -SEV_RANK[r["severity"]])
            tools.append(dict(TOOLS[t], id=t, recommendations=recs))
    tools.sort(key=lambda t: -max(SEV_RANK[r["severity"]] for r in t["recommendations"]))
    # block candidates: external addresses of medium+ findings; when the caller knows which addresses were judged
    # malicious / suspicious (attacker side), only those - a victim host is never proposed for blocking
    cand = {ip for i in items if SEV_RANK.get(i["severity"], 0) >= 2 for ip in i["ips"] if _public(ip)}
    if block_ips is not None:
        cand &= set(block_ips)
    bad_ips = sorted(cand, key=lambda x: ipaddress.ip_address(x))
    users = sorted({u for i in items if SEV_RANK.get(i["severity"], 0) >= 3 for u in i["users"]
                    if _USER_RE.match(str(u)) and not str(u).endswith("$")})
    hosts = sorted({h for i in items if SEV_RANK.get(i["severity"], 0) >= 3 for h in i["hosts"] if _USER_RE.match(str(h))})
    art = artefacts(bad_ips, domains, users, hosts, [h for h in (hashes or []) if re.fullmatch(r"[a-fA-F0-9]{32,64}", str(h))],
                    items)
    n = sum(len(t["recommendations"]) for t in tools)
    summary = (f"{n} recommendation(s) for {len(tools)} SOC tool(s)" + (f", {len(gaps)} telemetry gap(s)" if gaps else "")
               + (f"; {len(bad_ips)} address(es) and {len(domains)} domain(s) for blocking" if bad_ips or domains else "")
               + ". Recommendations only - nothing is executed in other tools.") if tools or gaps else \
        "No findings that need SOC-tool changes."
    return {"summary": summary, "tools": tools, "gaps": gaps, "artefacts": art}


def for_analysis(a):
    iocs = a.get("iocs") or {}
    attackers = {p["ip"] for p in a.get("ip_profiles") or []
                 if p.get("verdict") in ("Malicious", "Suspicious") and not p.get("trusted")}
    return recommend(items_from_analysis(a), a.get("coverage"), iocs.get("domains"), iocs.get("urls"),
                     iocs.get("hashes"), block_ips=attackers)


def for_evtx(res):
    gaps = " ".join(str(g) for g in res.get("coverage_gaps") or [])
    cov = [{"area": "Process / endpoint", "available": "No Sysmon" not in gaps},
           {"area": "Windows", "available": "No Security log" not in gaps}]
    return recommend(items_from_evtx(res), cov)


def items_from_alerts(alerts):
    """Normalise alert-queue alerts (any source: analysis, hunt packs, Sigma, saved hunts, IoC, EVTX cases)."""
    items = []
    for a in alerts:
        e = a.get("entities") or {}
        techs = [a["technique"]] if a.get("technique") else []
        tactics = {x.strip() for x in str(a.get("tactic") or "").split(",") if x.strip()} | _tactics_of(techs)
        if a.get("source") == "ioc":
            tactics.add("Command and Control")
        items.append({"ref": f"#{a.get('id')}", "title": a.get("title", ""), "severity": a.get("severity", "medium"),
                      "tactics": tactics, "techniques": techs, "users": list(e.get("users") or [])[:20],
                      "hosts": list(e.get("hosts") or [])[:20], "ips": list(e.get("ips") or [])[:30]})
    return items


def for_alerts(alerts, inventory=None):
    """Recommendations + SOAR playbook for a set of alerts (one alert, a case, or the whole open queue).
    Trusted networks / ISP / approved assets are never proposed for blocking."""
    if inventory is None:
        try:
            import trust
            inventory = trust.Inventory.load()
        except Exception:  # noqa: BLE001 - recommendations still work without the inventory
            inventory = None
    block, domains = set(), set()
    for a in alerts:
        e = a.get("entities") or {}
        if a.get("source") == "ioc" or SEV_RANK.get(a.get("severity"), 0) >= 3:
            for ip in e.get("ips") or []:
                if not _public(ip):
                    continue
                cat = inventory.classify(ip)["category"] if inventory else "public_unknown"
                if cat not in TRUSTED:
                    block.add(ip)
        if a.get("source") == "ioc":
            domains.update(e.get("domains") or [])
    return recommend(items_from_alerts(alerts), None, sorted(domains), block_ips=block)


# ------------------------------------------------------------------ artefacts

def _q(v):
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'


def artefacts(ips, domains, users, hosts, hashes, items):
    out = {"blocklist": {"ips": ips, "domains": domains}}
    rules_ = []
    sid = 9100001
    for ip in ips[:200]:
        rules_.append(f'alert ip [{ip}] any -> $HOME_NET any (msg:"TG IOC inbound from {ip}"; '
                      f'classtype:trojan-activity; sid:{sid}; rev:1;)')
        rules_.append(f'alert ip $HOME_NET any -> [{ip}] any (msg:"TG IOC outbound to {ip}"; '
                      f'classtype:trojan-activity; sid:{sid + 1}; rev:1;)')
        sid += 2
    for d in domains[:200]:
        rules_.append(f'alert dns $HOME_NET any -> any any (msg:"TG IOC DNS lookup {d}"; dns.query; '
                      f'content:"{d}"; nocase; endswith; classtype:trojan-activity; sid:{sid}; rev:1;)')
        sid += 1
    out["suricata"] = "\n".join(rules_)
    intel = ["#fields\tindicator\tindicator_type\tmeta.source\tmeta.desc"]
    intel += [f"{ip}\tIntel::ADDR\tcybersec-agent\tincident indicator" for ip in ips[:500]]
    intel += [f"{d}\tIntel::DOMAIN\tcybersec-agent\tincident indicator" for d in domains[:500]]
    intel += [f"{h.lower()}\tIntel::FILE_HASH\tcybersec-agent\tincident indicator" for h in hashes[:500]]
    out["zeek_intel"] = "\n".join(intel) if len(intel) > 1 else ""
    q = {}
    if ips or domains or users or hashes:
        ipl, dl, ul, hl = ([_q(x) for x in v[:100]] for v in (ips, domains, users, hashes))
        spl = []
        if ipl:
            spl.append(f"src_ip IN ({', '.join(ipl)}) OR dest_ip IN ({', '.join(ipl)})")
        if dl:
            spl.append(f"query IN ({', '.join(dl)}) OR dest_host IN ({', '.join(dl)})")
        if ul:
            spl.append(f"user IN ({', '.join(ul)})")
        if hl:
            spl.append(f"file_hash IN ({', '.join(hl)})")
        q["splunk"] = "index=* earliest=-90d (" + " OR ".join(spl) + ")\n| stats count min(_time) as first max(_time) " \
                      "as last values(sourcetype) as sources by src_ip, dest_ip, user, host"
        kql = []
        if ipl:
            kql.append(f"let iocIPs = dynamic([{', '.join(ipl)}]);")
        if dl:
            kql.append(f"let iocDomains = dynamic([{', '.join(dl)}]);")
        if ul:
            kql.append(f"let iocUsers = dynamic([{', '.join(ul)}]);")
        conds = []
        if ipl:
            conds.append("SourceIP in (iocIPs) or DestinationIP in (iocIPs) or RemoteIP in (iocIPs) or IPAddress in (iocIPs)")
        if dl:
            conds.append("Name in (iocDomains) or RemoteUrl has_any (iocDomains) or DestinationHostName in (iocDomains)")
        if ul:
            conds.append("AccountName in (iocUsers) or UserPrincipalName has_any (iocUsers) or TargetUserName in (iocUsers)")
        kql.append("union isfuzzy=true SecurityEvent, SigninLogs, CommonSecurityLog, DeviceNetworkEvents, DnsEvents, "
                   "DeviceLogonEvents\n| where TimeGenerated > ago(90d)\n| where " + "\n    or ".join(conds) +
                   "\n| summarize count(), min(TimeGenerated), max(TimeGenerated) by Type, Computer")
        q["sentinel_kql"] = "\n".join(kql)
        el = []
        if ips:
            el.append("source.ip:(" + " or ".join(ips[:100]) + ") or destination.ip:(" + " or ".join(ips[:100]) + ")")
        if domains:
            el.append("dns.question.name:(" + " or ".join(dl) + ") or url.domain:(" + " or ".join(dl) + ")")
        if users:
            el.append("user.name:(" + " or ".join(ul) + ")")
        if hashes:
            el.append("hash.sha256:(" + " or ".join(hl) + ") or file.hash.sha256:(" + " or ".join(hl) + ")")
        q["elastic_kql"] = " or ".join(el)
        hunt = []
        if ipl:
            hunt.append(f"ip in ({', '.join(ipl)})")
        if dl:
            hunt.append(f"domain in ({', '.join(dl)})")
        if ul:
            hunt.append(f"any_user in ({', '.join(ul)})")
        if hl:
            hunt.append(f"hash in ({', '.join(hl)})")
        q["hunt"] = " OR ".join(hunt) + " | count by dataset, source_type"
    out["queries"] = q
    sev = max([SEV_RANK.get(i["severity"], 0) for i in items] + [0])
    steps = [{"id": 1, "type": "trigger", "name": "Alert from SIEM / this agent", "condition": "severity >= high"},
             {"id": 2, "type": "enrich", "name": "Enrich indicators", "actions": ["threat-intel lookup",
                                                                                   "trusted-inventory check (skip trusted)",
                                                                                   "asset owner lookup"]}]
    if ips or domains:
        steps.append({"id": len(steps) + 1, "type": "contain", "name": "Block external indicators",
                      "targets": {"ips": ips[:50], "domains": domains[:50]}, "tool": "firewall / proxy / DNS firewall",
                      "approval_required": True, "rollback": "remove after 30 days if no further hits"})
    if users:
        steps.append({"id": len(steps) + 1, "type": "contain", "name": "Disable / reset accounts and revoke sessions",
                      "targets": {"users": users[:50]}, "tool": "AD / IdP", "approval_required": True})
    if hosts:
        steps.append({"id": len(steps) + 1, "type": "contain", "name": "Isolate hosts after evidence capture",
                      "targets": {"hosts": hosts[:50]}, "tool": "EDR", "approval_required": True})
    steps += [{"id": len(steps) + 1, "type": "investigate", "name": "Run the generated SIEM / hunt queries for 90 days"},
              {"id": len(steps) + 2, "type": "notify", "name": "Open case, notify incident commander"
               + (" and management (critical)" if sev >= 4 else "")}]
    out["soar_playbook"] = json.dumps({"name": "cybersec-agent incident response", "version": 1,
                                       "note": "Vendor-neutral outline: rebuild it in your SOAR. Disruptive steps need "
                                               "analyst approval.", "steps": steps}, indent=2)
    return out


def markdown(rec):
    """Markdown section for reports."""
    if not rec or not (rec.get("tools") or rec.get("gaps")):
        return ""
    lines = ["## SOC tool recommendations", "", rec["summary"], ""]
    for t in rec["tools"]:
        lines += [f"### {t['name']}", f"_{t['role']} Examples: {t['examples']}._", ""]
        for r in t["recommendations"]:
            lines.append(f"- **[{r['priority']}] {r['title']}** ({r['automation']}; findings "
                         f"{', '.join(map(str, r['findings']))}): {r['detail']}")
        lines.append("")
    if rec["gaps"]:
        lines += ["### Telemetry gaps", ""] + [f"- **{g['area']}** -> {g['tool']}: {g['recommendation']}"
                                               for g in rec["gaps"]] + [""]
    a = rec.get("artefacts") or {}
    for key, title, lang in (("suricata", "Suricata / NDR rules", ""), ("zeek_intel", "Zeek Intel file", "")):
        if a.get(key):
            lines += [f"### {title}", "", "```" + lang, a[key], "```", ""]
    for key, title in (("splunk", "Splunk SPL"), ("sentinel_kql", "Microsoft Sentinel KQL"),
                       ("elastic_kql", "Elastic KQL"), ("hunt", "Threat Hunting query (this agent)")):
        if (a.get("queries") or {}).get(key):
            lines += [f"### {title}", "", "```", a["queries"][key], "```", ""]
    return "\n".join(lines)
