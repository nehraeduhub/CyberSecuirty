"""Offline Active Directory / domain-compromise forensics over Windows .evtx files.

Feed it the event logs collected from domain controllers and member hosts (Security.evtx, System.evtx,
Sysmon, PowerShell Operational, Defender, Directory Service ...). Everything runs offline, on copies:

  * evidence handling: SHA-256 of every file before and after reading, header / checksum / dirty status
  * detections for the domain-compromise kill chain (credential access -> privilege escalation -> lateral
    movement -> domain dominance -> defense evasion), each mapped to MITRE ATT&CK, with the exact records
    (file + EventRecordID) as evidence so every statement can be checked in Event Viewer
  * a timeline of notable events, a logon map (who logged on where, from where, how) and account summaries
  * a verdict (how far the attack got) and the investigation playbook step for every finding

The investigation playbook (phases, questions, read-only commands, containment ideas) is data, not code:
playbooks/domain_compromise.json, which can be replaced by config/domain_playbook.json to follow your own
handbook. Containment steps are recommendations for an authorised person; nothing here changes any system.
"""
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path

import config_store
import evtx
import rules

ROOT = Path(__file__).resolve().parent
PLAYBOOK_FILE = ROOT / "playbooks" / "domain_compromise.json"
PLAYBOOK_OVERRIDE = "domain_playbook.json"           # in config/ - your own handbook, same format

MAX_EVIDENCE = 40         # records kept per finding
MAX_TIMELINE = 5000
MAX_LOGON_ROWS = 2000

# ATT&CK techniques used here that are not in the shared rules catalogue (kept local: the catalogue is not changed)
AD_ATTACK = {
    "T1003.001": ("LSASS Memory", "Credential Access"), "T1003.003": ("NTDS", "Credential Access"),
    "T1003.006": ("DCSync", "Credential Access"), "T1558": ("Steal or Forge Kerberos Tickets", "Credential Access"),
    "T1558.001": ("Golden Ticket", "Credential Access"), "T1558.003": ("Kerberoasting", "Credential Access"),
    "T1558.004": ("AS-REP Roasting", "Credential Access"), "T1550.002": ("Pass the Hash", "Lateral Movement"),
    "T1550.003": ("Pass the Ticket", "Lateral Movement"), "T1110.001": ("Password Guessing", "Credential Access"),
    "T1110.003": ("Password Spraying", "Credential Access"), "T1098": ("Account Manipulation", "Persistence"),
    "T1136.002": ("Create Account: Domain Account", "Persistence"), "T1134.005": ("SID-History Injection", "Privilege Escalation"),
    "T1207": ("Rogue Domain Controller", "Defense Evasion"), "T1484.001": ("Group Policy Modification", "Privilege Escalation"),
    "T1070.001": ("Clear Windows Event Logs", "Defense Evasion"), "T1562.002": ("Disable Windows Event Logging", "Defense Evasion"),
    "T1562.001": ("Disable or Modify Tools", "Defense Evasion"), "T1543.003": ("Windows Service", "Persistence"),
    "T1569.002": ("Service Execution", "Execution"), "T1053.005": ("Scheduled Task", "Persistence"),
    "T1021.001": ("Remote Desktop Protocol", "Lateral Movement"), "T1021.002": ("SMB/Windows Admin Shares", "Lateral Movement"),
    "T1047": ("Windows Management Instrumentation", "Execution"), "T1059.001": ("PowerShell", "Execution"),
    "T1087.002": ("Account Discovery: Domain Account", "Discovery"), "T1069.002": ("Permission Groups Discovery: Domain Groups", "Discovery"),
    "T1482": ("Domain Trust Discovery", "Discovery"), "T1078.002": ("Valid Accounts: Domain Accounts", "Initial Access"),
    "T1556": ("Modify Authentication Process", "Credential Access"), "T1134": ("Access Token Manipulation", "Privilege Escalation"),
    "T1649": ("Steal or Forge Authentication Certificates", "Credential Access"), "T1070.006": ("Timestomp", "Defense Evasion"),
    "T1218": ("System Binary Proxy Execution", "Defense Evasion"), "T1105": ("Ingress Tool Transfer", "Command and Control"),
    "T1027": ("Obfuscated Files or Information", "Defense Evasion"), "T1531": ("Account Access Removal", "Impact"),
    "T1490": ("Inhibit System Recovery", "Impact"), "T1021.006": ("Windows Remote Management", "Lateral Movement"),
}


def technique(tid):
    if tid in AD_ATTACK:
        name, tactic = AD_ATTACK[tid]
        return {"id": tid, "name": name, "tactic": tactic,
                "url": "https://attack.mitre.org/techniques/" + tid.replace(".", "/")}
    return rules.technique(tid)


# ------------------------------------------------------------------ detection catalogue
# id: (title, severity, confidence, technique, playbook phase, description)
DETECTIONS = {
    "dcsync": ("DCSync - directory replication requested by a non-DC account", "critical", 90, "T1003.006", "domain_dominance",
               "Event 4662 with the replication rights DS-Replication-Get-Changes(-All) used by an account that is not a domain "
               "controller machine account. This is how Mimikatz lsadump::dcsync / secretsdump pull every password hash, "
               "including krbtgt."),
    "dcsync_rights": ("Replication rights granted on the domain object", "critical", 80, "T1098", "domain_dominance",
                      "Event 5136 changed the security descriptor with DS-Replication GUIDs: someone gave an account the "
                      "rights needed for DCSync (a common persistence step)."),
    "ntds_dump": ("NTDS.dit extraction / shadow copy of the domain database", "critical", 85, "T1003.003", "domain_dominance",
                  "Process or script activity that copies the AD database: ntdsutil IFM, vssadmin / diskshadow shadow copies, "
                  "esentutl or copy of ntds.dit, secretsdump."),
    "golden_ticket": ("Possible forged Kerberos ticket (golden / silver ticket indicators)", "high", 55, "T1558.001", "domain_dominance",
                      "Kerberos activity that does not fit normal ticket flow: RC4 tickets for krbtgt, logons with an account "
                      "name that does not exist in the domain format, or a krbtgt password change. Confirm with the DC's 4768/4769 "
                      "history before concluding."),
    "adminsdholder": ("AdminSDHolder object modified", "critical", 85, "T1098", "domain_dominance",
                      "Event 5136 on CN=AdminSDHolder: permissions written here are copied to every protected admin account "
                      "every hour (SDProp) - a stealthy persistence technique."),
    "sid_history": ("SID History added to an account", "critical", 85, "T1134.005", "domain_dominance",
                    "Events 4765/4766: an account received SID History, which can silently grant the rights of another "
                    "account (for example Domain Admins)."),
    "dcshadow": ("Rogue domain controller registration (DCShadow)", "critical", 75, "T1207", "domain_dominance",
                 "A computer account received Global Catalog / DRS service principal names (event 4742), the footprint of "
                 "DCShadow, which pushes changes into AD without normal logging."),
    "kerberoasting": ("Kerberoasting - RC4 service tickets requested", "high", 70, "T1558.003", "credential_access",
                      "Event 4769 service tickets with RC4 encryption (0x17) for user service accounts. Attackers request them "
                      "to crack the service account password offline."),
    "asreproast": ("AS-REP roasting - Kerberos pre-authentication not required", "high", 75, "T1558.004", "credential_access",
                   "Event 4768 with pre-authentication type 0: the account does not require pre-authentication, so anyone can "
                   "request data encrypted with its password and crack it offline."),
    "lsass_access": ("LSASS memory access / credential dumping tool", "critical", 80, "T1003.001", "credential_access",
                     "A process opened lsass.exe with memory-read rights (Sysmon 10) or ran a known credential dumping tool "
                     "(mimikatz, procdump -ma lsass, comsvcs MiniDump, nanodump ...)."),
    "password_spray": ("Password spraying - one source, many accounts", "high", 75, "T1110.003", "initial_access",
                       "Failed logons (4625 / 4771 / 4776) for many different accounts from one source."),
    "brute_force": ("Brute force against an account", "medium", 70, "T1110.001", "initial_access",
                    "Many failed logons for one account."),
    "spray_success": ("Successful logon after repeated failures from the same source", "critical", 80, "T1078.002", "initial_access",
                      "An account logged on successfully from a source that had just produced repeated failures - the guessing "
                      "may have worked."),
    "lockouts": ("Account lockouts", "medium", 60, "T1110", "initial_access",
                 "Event 4740: accounts locked out (often the visible side effect of spraying or brute force)."),
    "pass_the_hash": ("Pass-the-hash / overpass-the-hash logon", "high", 70, "T1550.002", "lateral_movement",
                      "Logon type 9 (NewCredentials) through seclogo - the pattern of sekurlsa::pth / runas /netonly with a "
                      "stolen hash - or NTLM network logons with no key length."),
    "lateral_fanout": ("Account logging on to many hosts (lateral movement)", "high", 65, "T1021.002", "lateral_movement",
                       "One account made network / RDP logons to many different computers in a short time."),
    "rdp_logon": ("Remote Desktop logons", "medium", 50, "T1021.001", "lateral_movement",
                  "Logon type 10 (RemoteInteractive). Review who connected where; RDP from outside the trusted networks is high."),
    "explicit_creds": ("Logons with explicit credentials to many targets", "medium", 55, "T1078.002", "lateral_movement",
                       "Event 4648 (runas / explicit credentials) toward several servers - used by admins, but also by tools "
                       "that move laterally with stolen passwords."),
    "remote_exec": ("Remote execution tooling (PsExec / WMI / WinRM / services)", "high", 70, "T1569.002", "lateral_movement",
                    "PsExec-style services, wmic /node process call create, winrs, Invoke-Command or similar remote execution."),
    "new_service": ("New service installed", "medium", 55, "T1543.003", "persistence",
                    "System 7045 / Security 4697. High when the binary path runs cmd/PowerShell, uses an admin share or a temp "
                    "folder."),
    "sched_task": ("Scheduled task created or changed", "medium", 55, "T1053.005", "persistence",
                   "Events 4698 / 4702 (and TaskScheduler 106). Review the command the task runs."),
    "priv_group_add": ("Member added to a privileged group", "high", 80, "T1098", "privilege_escalation",
                       "Events 4728 / 4732 / 4756 for Domain Admins, Enterprise Admins, Administrators, Schema Admins, "
                       "Account/Backup/Server Operators, DnsAdmins, Group Policy Creator Owners ..."),
    "account_created": ("User account created", "medium", 60, "T1136.002", "persistence",
                        "Event 4720. Attackers create accounts for persistence; check the creator and whether a ticket exists."),
    "computer_created": ("Computer account created by a user", "medium", 55, "T1136.002", "privilege_escalation",
                         "Event 4741 created by a non-machine account - required for RBCD / noPac / KrbRelayUp style attacks."),
    "password_reset": ("Password reset of another account", "medium", 50, "T1098", "privilege_escalation",
                       "Event 4724: an account reset another account's password (take-over of an existing account)."),
    "preauth_disabled": ("Kerberos pre-authentication disabled on an account", "high", 70, "T1558.004", "credential_access",
                         "Event 4738 with 'Don't Require Preauth' enabled: makes the account AS-REP roastable."),
    "shadow_creds": ("Shadow credentials / RBCD attribute written", "high", 75, "T1556", "privilege_escalation",
                     "Event 5136 changing msDS-KeyCredentialLink (shadow credentials) or "
                     "msDS-AllowedToActOnBehalfOfOtherIdentity (resource-based constrained delegation)."),
    "gpo_change": ("Group Policy object modified", "medium", 50, "T1484.001", "privilege_escalation",
                   "Event 5136 on a groupPolicyContainer. A malicious GPO can push code or admin rights to every computer."),
    "cert_abuse": ("Certificate issued with a different subject (AD CS abuse)", "high", 60, "T1649", "credential_access",
                   "Events 4886 / 4887 with a subject alternative name supplied by the requester (ESC1-style)."),
    "log_cleared": ("Event log cleared", "high", 90, "T1070.001", "defense_evasion",
                    "Security 1102 or System 104: the log was cleared - evidence may be missing before this time."),
    "audit_policy": ("Audit policy changed / event logging stopped", "medium", 60, "T1562.002", "defense_evasion",
                     "Events 4719 (audit policy changed), 1100 (event logging service shut down)."),
    "defender_off": ("Microsoft Defender disabled or detection raised", "high", 70, "T1562.001", "defense_evasion",
                     "Defender events 5001 / 5010 / 5012 (protection turned off) or 1116 / 1117 (malware detected)."),
    "time_change": ("System time changed", "low", 40, "T1070.006", "defense_evasion",
                    "Event 4616 by a non-system process: can be used to confuse the timeline."),
    "ad_recon": ("Active Directory reconnaissance", "medium", 60, "T1087.002", "discovery",
                 "Enumeration commands and tools: net group \"domain admins\" /domain, nltest /dclist, dsquery, AdFind, "
                 "PowerView, SharpHound / BloodHound."),
    "suspicious_ps": ("Suspicious PowerShell", "high", 65, "T1059.001", "execution",
                      "Script blocks (4104) or command lines with encoded commands, download-and-execute, AMSI bypass or "
                      "offensive frameworks."),
    "lolbin": ("Living-off-the-land binary used to download or proxy execution", "medium", 60, "T1218", "execution",
               "certutil -urlcache, bitsadmin, mshta, regsvr32 /i:http, rundll32 javascript and similar."),
    "recovery_inhibit": ("Shadow copies / backups deleted", "high", 80, "T1490", "impact",
                         "vssadmin delete shadows, wbadmin delete catalog, bcdedit recoveryenabled no - typical right "
                         "before ransomware."),
}

SEV_RANK = {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
DOMINANCE = {"dcsync", "dcsync_rights", "ntds_dump", "golden_ticket", "adminsdholder", "sid_history", "dcshadow"}

PRIV_GROUPS = {"domain admins", "enterprise admins", "schema admins", "administrators", "account operators",
               "backup operators", "server operators", "print operators", "dnsadmins", "group policy creator owners",
               "enterprise key admins", "key admins", "domain controllers", "cert publishers", "exchange windows permissions",
               "organization management", "remote desktop users"}
REPL_GUIDS = ("1131f6aa-9c07-11d1-f79f-00c04fc2dcd2", "1131f6ad-9c07-11d1-f79f-00c04fc2dcd2",
              "89e95b76-444d-4c62-991a-0facbeda640c")
SYSTEM_ACCOUNTS = {"system", "local service", "network service", "anonymous logon", "-", "", "dwm-1", "dwm-2", "dwm-3",
                   "umfd-0", "umfd-1", "umfd-2", "umfd-3"}

EVENT_NAMES = {
    "4624": "Successful logon", "4625": "Failed logon", "4634": "Logoff", "4647": "User logoff",
    "4648": "Logon with explicit credentials", "4662": "Operation on a directory object", "4672": "Special privileges assigned",
    "4688": "Process created", "4697": "Service installed", "4698": "Scheduled task created", "4702": "Scheduled task updated",
    "4719": "Audit policy changed", "4720": "User account created", "4722": "User account enabled", "4724": "Password reset",
    "4725": "User account disabled", "4726": "User account deleted", "4728": "Member added to global security group",
    "4732": "Member added to local security group", "4738": "User account changed", "4740": "Account locked out",
    "4741": "Computer account created", "4742": "Computer account changed", "4756": "Member added to universal security group",
    "4765": "SID History added", "4766": "SID History add failed", "4768": "Kerberos TGT requested",
    "4769": "Kerberos service ticket requested", "4771": "Kerberos pre-authentication failed",
    "4776": "NTLM credential validation", "4616": "System time changed", "4886": "Certificate requested",
    "4887": "Certificate issued", "5136": "Directory object modified", "5140": "Network share accessed",
    "5145": "Network share object checked", "1100": "Event logging service shut down", "1102": "Security log cleared",
    "104": "Event log cleared", "7045": "Service installed", "7036": "Service state changed", "7040": "Service start type changed",
    "6005": "Event log service started (boot)", "6006": "Event log service stopped (shutdown)", "6008": "Unexpected shutdown",
    "4104": "PowerShell script block", "4103": "PowerShell pipeline execution", "1": "Sysmon process created",
    "3": "Sysmon network connection", "10": "Sysmon process accessed", "11": "Sysmon file created", "22": "Sysmon DNS query",
    "5001": "Defender real-time protection disabled", "1116": "Defender detected malware", "1117": "Defender action taken",
}
LOGON_TYPES = {2: "Interactive", 3: "Network", 4: "Batch", 5: "Service", 7: "Unlock", 8: "NetworkCleartext",
               9: "NewCredentials", 10: "RemoteInteractive (RDP)", 11: "CachedInteractive"}

# command line / script patterns
P_NTDS = re.compile(r"ntdsutil.{0,80}(?:ifm|create full)|vssadmin.{0,40}create\s+shadow|diskshadow|"
                    r"\\ntds\.dit|ntds\.dit|esentutl.{0,40}/(?:y|vss)|secretsdump|wmic\s+shadowcopy\s+call\s+create", re.I)
P_LSASS = re.compile(r"sekurlsa::|lsadump::|kerberos::(?:golden|ptt|list)|invoke-mimikatz|mimikatz|procdump.{0,40}lsass|"
                     r"comsvcs(?:\.dll)?.{0,20}minidump|nanodump|pypykatz|out-minidump|dumpert|\blsass\.dmp", re.I)
P_DCSYNC_TOOL = re.compile(r"lsadump::dcsync|secretsdump|invoke-dcsync|dsinternals.{0,30}get-adreplaccount", re.I)
P_KERB_TOOL = re.compile(r"rubeus|kerberoast|asreproast|invoke-kerberoast|get-domainuser.{0,40}-spn|getuserspns|getnpusers", re.I)
P_RECON = re.compile(r"net(?:1)?\s+group\s+.{0,40}/do(?:main)?|net(?:1)?\s+user\s+.{0,40}/do(?:main)?|nltest\s+.{0,10}/"
                     r"(?:dclist|domain_trusts|dsgetdc)|dsquery\s|adfind|sharphound|bloodhound|invoke-bloodhound|"
                     r"get-domain(?:user|group|computer|controller|trust)|find-localadminaccess|get-netuser|get-netgroup|"
                     r"powerview|get-adcomputer.{0,40}-filter\s+\*|whoami\s+/(?:all|groups|priv)", re.I)
P_PS = re.compile(r"-e(?:nc(?:odedcommand)?)?\s+[a-z0-9+/=]{40,}|frombase64string|downloadstring|downloadfile|"
                  r"invoke-expression|\biex\s*\(|net\.webclient|invoke-webrequest.{0,80}\|\s*iex|amsiutils|amsiinitfailed|"
                  r"set-mppreference.{0,60}disable|bypass.{0,20}-nop|-w(?:indowstyle)?\s+hidden|reflection\.assembly\]::load|"
                  r"empire|powersploit|nishang|cobaltstrike|invoke-shellcode|invoke-smbexec|invoke-wmiexec", re.I)
P_LOLBIN = re.compile(r"certutil.{0,40}(?:-urlcache|-decode|-split)|bitsadmin.{0,40}/transfer|mshta\s+(?:http|javascript|vbscript)|"
                      r"regsvr32.{0,40}/i:\s*http|rundll32.{0,40}javascript:|msiexec.{0,20}/q.{0,20}http|"
                      r"wmic.{0,40}format:.{0,10}http|installutil.{0,40}/u", re.I)
P_REMOTE = re.compile(r"psexec|paexec|psexesvc|wmic\s+/node:|process\s+call\s+create|winrs\s|invoke-command\s.{0,60}-computer|"
                      r"enter-pssession|invoke-wmimethod.{0,60}-computer|smbexec|wmiexec|atexec|dcomexec|sc(?:\.exe)?\s+\\\\", re.I)
P_RECOVERY = re.compile(r"vssadmin.{0,20}delete\s+shadows|wmic\s+shadowcopy\s+delete|wbadmin.{0,20}delete\s+(?:catalog|systemstatebackup)|"
                        r"bcdedit.{0,40}recoveryenabled\s+no|bcdedit.{0,40}bootstatuspolicy\s+ignoreallfailures", re.I)
P_BAD_SERVICE = re.compile(r"cmd(?:\.exe)?\s+/[ck]|powershell|pwsh|%comspec%|\\\\127\.0\.0\.1\\|\\admin\$\\|\\c\$\\|\\temp\\|"
                           r"\\appdata\\|\\users\\public\\|psexesvc|rundll32|regsvr32|mshta|\.bat\b|\.vbs\b|\.ps1\b|"
                           r"\\windows\\[a-z0-9]{8}\.exe", re.I)
LSASS_RIGHTS = {"0x1010", "0x1410", "0x1438", "0x143a", "0x1fffff", "0x1f3fff", "0x40", "0x1f0fff", "0x1418", "0x101a"}

DEFAULTS = {"spray_accounts": 8, "brute_failures": 15, "spray_window_min": 60, "success_after_failures": 5,
            "kerberoast_spns": 3, "lateral_hosts": 5, "lateral_window_min": 60, "explicit_targets": 5}


# ------------------------------------------------------------------ helpers

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _v(d, *keys):
    for k in keys:
        v = d.get(k)
        if v not in (None, "", "-", "%%1793", "N/A"):
            return str(v).strip()
    return ""


def _ip(v):
    v = (v or "").strip().removeprefix("::ffff:")
    return "" if v in ("-", "::1", "127.0.0.1", "", "::") else v


def _machine(u):
    return u.endswith("$")


def _human(u):
    return bool(u) and not _machine(u) and u.lower() not in SYSTEM_ACCOUNTS


def _clip(s, n=300):
    s = str(s)
    return s if len(s) <= n else s[:n] + "..."


def load_playbook():
    """Investigation playbook: config/domain_playbook.json (your handbook) wins over the shipped default."""
    override = config_store.CONFIG_DIR / PLAYBOOK_OVERRIDE
    for p in (override, PLAYBOOK_FILE):
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, dict) and isinstance(data.get("phases"), list):
                    data["source"] = "custom" if p == override else "default"
                    return data
            except (OSError, ValueError):
                continue
    return {"title": "Domain compromise investigation", "phases": [], "source": "missing"}


# ------------------------------------------------------------------ record -> forensic event

def fevent(rec, file_name):
    ts = evtx.parse_time(rec.get("TimeCreated"))
    try:
        eid = int(rec.get("EventID") or 0)
    except ValueError:
        eid = 0
    return {"ts": ts, "eid": eid, "ch": (rec.get("Channel") or "").lower(), "prov": rec.get("Provider") or "",
            "comp": rec.get("Computer") or "", "rid": rec.get("EventRecordID"), "file": file_name,
            "d": rec.get("Data") or {}, "user_sid": rec.get("UserID") or ""}


def summary(e):
    """One line in plain words for an event (used in evidence and the timeline)."""
    d, eid = e["d"], str(e["eid"])
    name = EVENT_NAMES.get(eid, f"Event {eid}")
    if "sysmon" in e["prov"].lower() or "sysmon" in e["ch"]:
        name = EVENT_NAMES.get(eid, f"Sysmon {eid}") if eid in ("1", "3", "10", "11", "22") else f"Sysmon {eid}"
    parts = []
    user = _v(d, "TargetUserName", "SubjectUserName", "User", "AccountName")
    if eid in ("4728", "4732", "4756", "4729", "4733", "4757"):
        m = re.match(r"CN=([^,]+)", _v(d, "MemberName"))
        parts.append(f"group {_v(d, 'TargetUserName')}, member {m.group(1) if m else _v(d, 'MemberName', 'MemberSid')}, "
                     f"by {_v(d, 'SubjectUserName')}")
        user = ""
    if user:
        dom = _v(d, "TargetDomainName", "SubjectDomainName")
        parts.append(f"user {dom + chr(92) if dom and eid in ('4624', '4625', '4648') else ''}{user}")
    lt = _v(d, "LogonType")
    if lt.isdigit():
        parts.append(f"type {lt} {LOGON_TYPES.get(int(lt), '')}".strip())
    src = _ip(_v(d, "IpAddress", "SourceIp", "ClientAddress", "SourceAddress")) or _v(d, "WorkstationName", "Workstation")
    if src:
        parts.append(f"from {src}")
    for k in ("ServiceName", "TaskName", "ImagePath", "TargetImage", "MemberName", "ObjectDN", "QueryName"):
        val = _v(d, k)
        if val:
            parts.append(f"{k} {val}")
            break
    cmd = _v(d, "CommandLine", "ScriptBlockText", "ProcessCommandLine")
    if cmd:
        parts.append("cmd: " + cmd.replace("\n", " "))
    if eid == "4769":
        parts.append(f"enc {_v(d, 'TicketEncryptionType')}")
    status = _v(d, "Status", "FailureReason", "SubStatus")
    if status and eid in ("4625", "4771", "4776", "4768"):
        parts.append(f"status {status}")
    return _clip(f"{name} on {e['comp'] or '?'}" + (": " + ", ".join(parts) if parts else ""), 400)


def _evidence(e):
    keep = {k: _clip(v, 300) for k, v in list(e["d"].items())[:16] if v not in ("", "-")}
    return {"ref": f"{e['file']}#{e['rid']}", "ts": evtx._iso(e["ts"]) if e["ts"] else "", "eid": e["eid"],
            "computer": e["comp"], "channel": e["ch"], "summary": summary(e), "fields": keep}


# ------------------------------------------------------------------ analyser

class Analyzer:
    def __init__(self, thresholds=None, trust=None):
        self.t = dict(DEFAULTS, **(thresholds or {}))
        self.trust = trust
        self.hits = {}
        self.timeline = []
        self.timeline_dropped = 0
        self.by_eid = Counter()
        self.by_channel = Counter()
        self.computers = Counter()
        self.first = self.last = None
        self.events = 0
        # state for correlations
        self.fail_by_src = defaultdict(list)          # src -> [(ts, user, e)]
        self.fail_by_user = defaultdict(list)         # user -> [(ts, src, e)]
        self.kerb = defaultdict(dict)                 # requester -> {spn: e}
        self.net_logons = defaultdict(list)           # user -> [(ts, host, e)]
        self.explicit = defaultdict(dict)             # user -> {target: e}
        self.logon_map = {}
        self.accounts = defaultdict(lambda: {"success": 0, "failed": 0, "hosts": set(), "sources": set(),
                                             "privileged": False, "created": False, "logon_types": Counter()})
        self.enc_types = Counter()

    # ---------------------------------------------------------- recording
    def hit(self, det, e, user="", host="", ip="", detail="", severity=None):
        h = self.hits.get(det)
        if h is None:
            h = self.hits[det] = {"count": 0, "first": None, "last": None, "evidence": [], "users": Counter(),
                                  "hosts": Counter(), "ips": Counter(), "details": Counter(), "severity": None,
                                  "refs": set()}
        user = user.split("\\")[-1].split("@")[0] if user else user
        ref = f"{e['file']}#{e['rid']}"
        if ref in h["refs"]:
            return
        h["refs"].add(ref)
        h["count"] += 1
        ts = e["ts"]
        if ts:
            h["first"] = min(h["first"] or ts, ts)
            h["last"] = max(h["last"] or ts, ts)
        if len(h["evidence"]) < MAX_EVIDENCE:
            h["evidence"].append(_evidence(e))
        for c, v in (("users", user), ("hosts", host or e["comp"]), ("ips", ip), ("details", detail)):
            if v:
                h[c][v] += 1
        if severity and SEV_RANK[severity] > SEV_RANK.get(h["severity"] or DETECTIONS[det][1], 0):
            h["severity"] = severity
        e.setdefault("_dets", []).append(det)

    def _note(self, e, force=False):
        if not (force or e.get("_dets")):
            return
        if len(self.timeline) >= MAX_TIMELINE:
            self.timeline_dropped += 1
            return
        d = e["d"]
        dets = e.get("_dets") or []
        sev = max((self.hits[x]["severity"] or DETECTIONS[x][1] for x in dets), key=lambda s: SEV_RANK[s], default="info")
        self.timeline.append({"ts": evtx._iso(e["ts"]) if e["ts"] else "", "eid": e["eid"], "computer": e["comp"],
                              "channel": e["ch"], "user": _v(d, "TargetUserName", "SubjectUserName", "User"),
                              "src": _ip(_v(d, "IpAddress", "SourceIp")) or _v(d, "WorkstationName"),
                              "summary": summary(e), "detections": dets, "severity": sev,
                              "ref": f"{e['file']}#{e['rid']}"})

    def _ipclass(self, ip):
        if not ip or not self.trust:
            return ""
        try:
            return self.trust.classify(ip)["category"]
        except Exception:  # noqa: BLE001 - classification is context only
            return ""

    # ---------------------------------------------------------- per event
    def feed(self, e):
        self.events += 1
        eid, d, ch = e["eid"], e["d"], e["ch"]
        self.by_eid[(e["ch"] or "?", eid)] += 1
        self.by_channel[e["ch"] or "?"] += 1
        if e["comp"]:
            self.computers[e["comp"]] += 1
        if e["ts"]:
            self.first = min(self.first or e["ts"], e["ts"])
            self.last = max(self.last or e["ts"], e["ts"])
        sysmon = "sysmon" in ch or "sysmon" in e["prov"].lower()
        ps = "powershell" in ch or "powershell" in e["prov"].lower()
        defender = "defender" in ch or "defender" in e["prov"].lower()
        security = ch == "security" or e["prov"] == "Microsoft-Windows-Security-Auditing"
        system = ch == "system"
        force = False

        if security:
            force = self._security(e, eid, d)
        elif system:
            force = self._system(e, eid, d)
        if sysmon:
            force = self._sysmon(e, eid, d) or force
        if ps and eid in (4104, 4103, 800, 400, 403, 600):
            self._commands(e, _v(d, "ScriptBlockText", "Payload", "HostApplication", "Data1", "Data2"), _v(d, "Path"))
        if defender and eid in (5001, 5010, 5012, 5007, 1116, 1117, 1118, 1119):
            text = " ".join(str(v) for v in d.values())
            if eid != 5007 or re.search(r"disable|exclusion", text, re.I):
                self.hit("defender_off", e, user=_v(d, "Detection User", "User"),
                         detail=_v(d, "Threat Name", "New Value") or str(eid),
                         severity="critical" if re.search(r"mimikatz|cobalt|rubeus|hacktool|lsass", text, re.I) else None)
        if "taskscheduler" in ch and eid in (106, 140, 141, 200):
            if eid == 106:
                self.hit("sched_task", e, user=_v(d, "UserContext", "UserName"), detail=_v(d, "TaskName"))
        self._note(e, force)

    def _security(self, e, eid, d):
        force = False
        if eid == 4624:
            self._logon(e, d)
            lt = _v(d, "LogonType")
            force = lt == "10"
        elif eid in (4625, 4771, 4776):
            self._failure(e, eid, d)
        elif eid == 4662:
            props = _v(d, "Properties", "AccessList").lower()
            user = _v(d, "SubjectUserName")
            if any(g in props for g in REPL_GUIDS) and user and not _machine(user):
                self.hit("dcsync", e, user=user, detail=_v(d, "ObjectName"))
        elif eid == 5136:
            self._dir_change(e, d)
        elif eid == 4769:
            enc = _v(d, "TicketEncryptionType").lower()
            svc = _v(d, "ServiceName")
            req = _v(d, "TargetUserName").split("@")[0]
            status = _v(d, "Status").lower()
            self.enc_types[enc] += 1
            if enc in ("0x17", "0x18") and status in ("0x0", "", "0"):
                if svc.lower() == "krbtgt" or svc.lower().startswith("krbtgt/"):
                    self.hit("golden_ticket", e, user=req, ip=_ip(_v(d, "IpAddress")), detail="RC4 ticket for krbtgt")
                elif svc and not svc.endswith("$"):
                    self.kerb[req.lower()][svc.lower()] = e
        elif eid == 4768:
            pre = _v(d, "PreAuthType")
            if pre == "0" and _v(d, "Status").lower() in ("0x0", "0"):
                self.hit("asreproast", e, user=_v(d, "TargetUserName"), ip=_ip(_v(d, "IpAddress")))
        elif eid in (4728, 4732, 4756):
            group = _v(d, "TargetUserName").lower()
            if group in PRIV_GROUPS:
                member = _v(d, "MemberName", "MemberSid")
                m = re.match(r"CN=([^,]+)", member)
                self.hit("priv_group_add", e, user=m.group(1) if m else member, detail=_v(d, "TargetUserName"),
                         severity="critical" if group in ("domain admins", "enterprise admins", "schema admins") else None)
                key = (m.group(1) if m else member).lower()
                self.accounts[key]["privileged"] = True
            force = True
        elif eid == 4720:
            u = _v(d, "TargetUserName")
            self.hit("account_created", e, user=u, detail=f"by {_v(d, 'SubjectUserName')}")
            self.accounts[u.lower()]["created"] = True
        elif eid == 4741:
            creator = _v(d, "SubjectUserName")
            if creator and not _machine(creator):
                self.hit("computer_created", e, user=creator, detail=_v(d, "TargetUserName"))
            force = True
        elif eid == 4724:
            if _v(d, "SubjectUserName").lower() != _v(d, "TargetUserName").lower():
                self.hit("password_reset", e, user=_v(d, "TargetUserName"), detail=f"by {_v(d, 'SubjectUserName')}",
                         severity="critical" if _v(d, "TargetUserName").lower() == "krbtgt" else None)
            if _v(d, "TargetUserName").lower() == "krbtgt":
                self.hit("golden_ticket", e, user="krbtgt", detail="krbtgt password reset")
        elif eid == 4738:
            uac = _v(d, "UserAccountControl")
            if "%%2096" in uac or "don't require preauth" in uac.lower() or "dont_req_preauth" in uac.lower():
                self.hit("preauth_disabled", e, user=_v(d, "TargetUserName"), detail=f"by {_v(d, 'SubjectUserName')}")
            if _v(d, "TargetUserName").lower() == "krbtgt":
                force = True
        elif eid in (4765, 4766):
            self.hit("sid_history", e, user=_v(d, "TargetUserName"), detail=_v(d, "SidHistory", "SourceUserName"))
        elif eid == 4742:
            spns = _v(d, "ServicePrincipalNames").lower()
            if "e3514235-4b06-11d1-ab04-00c04fc2dcd2" in spns and "gc/" in spns:
                self.hit("dcshadow", e, user=_v(d, "SubjectUserName"), detail=_v(d, "TargetUserName"))
        elif eid == 4740:
            self.hit("lockouts", e, user=_v(d, "TargetUserName"), detail=_v(d, "TargetDomainName"))
        elif eid == 4648:
            u = _v(d, "SubjectUserName")
            target = _v(d, "TargetServerName", "TargetInfo")
            if _human(u) and target and target.lower() not in ("localhost", e["comp"].lower()):
                self.explicit[u.lower()].setdefault(target.lower(), e)
        elif eid == 4697:
            self._service(e, _v(d, "ServiceName"), _v(d, "ServiceFileName"), _v(d, "SubjectUserName"))
        elif eid in (4698, 4702):
            content = _v(d, "TaskContent", "TaskContentNew")
            m = re.search(r"<Command>(.*?)</Command>\s*(?:<Arguments>(.*?)</Arguments>)?", content, re.S | re.I)
            cmd = (m.group(1) + " " + (m.group(2) or "")).strip() if m else ""
            bad = bool(P_BAD_SERVICE.search(cmd) or P_PS.search(cmd))
            self.hit("sched_task", e, user=_v(d, "SubjectUserName"), detail=f"{_v(d, 'TaskName')} -> {_clip(cmd, 160)}",
                     severity="high" if bad else None)
            self._commands(e, cmd, "")
        elif eid == 1102:
            self.hit("log_cleared", e, user=_v(d, "SubjectUserName"), detail="Security")
        elif eid in (4719, 1100):
            self.hit("audit_policy", e, user=_v(d, "SubjectUserName"), detail=str(eid))
        elif eid == 4688:
            self._commands(e, _v(d, "CommandLine") or _v(d, "NewProcessName"), _v(d, "NewProcessName"),
                           user=_v(d, "SubjectUserName"))
        elif eid in (4886, 4887):
            attrs = _v(d, "Attributes", "RequestAttributes")
            if re.search(r"san:|upn=|dns=", attrs, re.I):
                self.hit("cert_abuse", e, user=_v(d, "Requester"), detail=_clip(attrs, 160))
        elif eid == 4616:
            proc = _v(d, "ProcessName").lower()
            if proc and not proc.endswith(("svchost.exe", "vmtoolsd.exe")) and "-" != proc:
                self.hit("time_change", e, user=_v(d, "SubjectUserName"), detail=proc)
        elif eid == 4672:
            u = _v(d, "SubjectUserName")
            if _human(u):
                self.accounts[u.lower()]["privileged"] = True
        return force

    def _system(self, e, eid, d):
        if eid == 104:
            self.hit("log_cleared", e, user=_v(d, "SubjectUserName"), detail=_v(d, "Channel") or "System")
        elif eid == 7045:
            self._service(e, _v(d, "ServiceName"), _v(d, "ImagePath"), _v(d, "AccountName"))
        elif eid == 7040:
            text = " ".join(d.values()).lower()
            if re.search(r"windows event log|eventlog|windefend|microsoft defender|sense", text) and "disabled" in text:
                self.hit("audit_policy", e, detail=_clip(text, 120))
        return eid in (6005, 6006, 6008)

    def _sysmon(self, e, eid, d):
        if eid == 1:
            self._commands(e, _v(d, "CommandLine"), _v(d, "Image"), user=_v(d, "User"), parent=_v(d, "ParentImage"))
        elif eid == 10:
            target = _v(d, "TargetImage").lower()
            src = _v(d, "SourceImage").lower()
            rights = _v(d, "GrantedAccess").lower()
            if target.endswith("\\lsass.exe") and rights in LSASS_RIGHTS and not re.search(
                    r"\\(?:wmiprvse|svchost|msmpeng|csrss|wininit|lsm|mrt|vmtoolsd|taskmgr|procexp64?)\.exe$|"
                    r"\\windows defender\\|\\microsoft\\windows defender", src):
                self.hit("lsass_access", e, user=_v(d, "SourceUser"), detail=f"{src} rights {rights}")
        elif eid == 11:
            tf = _v(d, "TargetFilename").lower()
            if re.search(r"ntds\.dit$|\\lsass.*\.dmp$|\.kirbi$", tf):
                self.hit("ntds_dump" if "ntds" in tf else "lsass_access", e, detail=tf)
        return False

    def _logon(self, e, d):
        user = _v(d, "TargetUserName")
        lt = _v(d, "LogonType")
        ip = _ip(_v(d, "IpAddress"))
        ws = _v(d, "WorkstationName")
        src = ip or ws
        if not _human(user):
            return
        acct = self.accounts[user.lower()]
        acct["success"] += 1
        acct["hosts"].add(e["comp"])
        if src:
            acct["sources"].add(src)
        acct["logon_types"][lt] += 1
        if lt in ("2", "3", "7", "9", "10", "11"):
            key = (user.lower(), src.lower(), e["comp"].lower(), lt)
            row = self.logon_map.get(key)
            if row is None and len(self.logon_map) < MAX_LOGON_ROWS:
                row = self.logon_map[key] = {"user": user, "source": src, "ip_class": self._ipclass(ip),
                                             "host": e["comp"], "logon_type": int(lt),
                                             "logon_type_name": LOGON_TYPES.get(int(lt), lt), "count": 0,
                                             "first": e["ts"], "last": e["ts"],
                                             "auth": _v(d, "AuthenticationPackageName", "LogonProcessName")}
            if row:
                row["count"] += 1
                if e["ts"]:
                    row["first"] = min(row["first"] or e["ts"], e["ts"])
                    row["last"] = max(row["last"] or e["ts"], e["ts"])
        if lt == "9" and _v(d, "LogonProcessName").lower().startswith("seclogo"):
            self.hit("pass_the_hash", e, user=user, ip=ip, detail="logon type 9 seclogo")
        elif lt == "3" and _v(d, "AuthenticationPackageName").upper() == "NTLM" and _v(d, "KeyLength") == "0" \
                and ip and not _machine(user):
            self.net_logons_ntlm = getattr(self, "net_logons_ntlm", Counter())
            self.net_logons_ntlm[(user.lower(), ip)] += 1
            if self.net_logons_ntlm[(user.lower(), ip)] == 1:
                self.hit("pass_the_hash", e, user=user, ip=ip, detail="NTLM network logon, key length 0",
                         severity="medium")
        if lt in ("3", "10") and e["ts"]:
            self.net_logons[user.lower()].append((e["ts"], e["comp"].lower(), e))
        if lt == "10":
            cls = self._ipclass(ip)
            external = cls in ("public_unknown", "suspicious_indicator")
            if ip and cls and external:
                self.hit("rdp_logon", e, user=user, ip=ip, detail=f"from {cls}", severity="high")
            else:
                self.hit("rdp_logon", e, user=user, ip=ip, detail=src)
        # success after repeated failures from the same source
        if src:
            fails = [f for f in self.fail_by_user.get(user.lower(), ()) if f[1] == src.lower()
                     and e["ts"] and f[0] and timedelta(0) <= e["ts"] - f[0] <= timedelta(minutes=self.t["spray_window_min"])]
            if len(fails) >= self.t["success_after_failures"]:
                for f in fails[-5:]:
                    self.hit("spray_success", f[2], user=user, ip=ip)
                self.hit("spray_success", e, user=user, ip=ip, detail=f"{len(fails)} failures before success")

    def _failure(self, e, eid, d):
        user = _v(d, "TargetUserName")
        if eid == 4776:
            user = _v(d, "TargetUserName", "LogonAccount")
            if _v(d, "Status").lower() in ("0x0", "0"):
                return
        if eid == 4771 and _v(d, "Status").lower() in ("0x0", "0"):
            return
        ip = _ip(_v(d, "IpAddress"))
        src = (ip or _v(d, "WorkstationName", "Workstation")).lower()
        if not user:
            return
        user = user.split("@")[0]
        self.accounts[user.lower()]["failed"] += 1
        if src:
            self.fail_by_src[src].append((e["ts"], user.lower(), e))
        self.fail_by_user[user.lower()].append((e["ts"], src, e))

    def _dir_change(self, e, d):
        attr = _v(d, "AttributeLDAPDisplayName").lower()
        dn = _v(d, "ObjectDN")
        val = _v(d, "AttributeValue").lower()
        user = _v(d, "SubjectUserName")
        cls = _v(d, "ObjectClass").lower()
        if "cn=adminsdholder" in dn.lower():
            self.hit("adminsdholder", e, user=user, detail=attr)
        elif attr == "ntsecuritydescriptor" and any(g in val for g in REPL_GUIDS):
            self.hit("dcsync_rights", e, user=user, detail=dn)
        elif attr in ("msds-keycredentiallink", "msds-allowedtoactonbehalfofotheridentity"):
            self.hit("shadow_creds", e, user=user, detail=f"{attr} on {dn}")
        elif cls == "grouppolicycontainer" or "cn=policies,cn=system" in dn.lower():
            self.hit("gpo_change", e, user=user, detail=f"{attr} on {dn}")
        elif attr in ("serviceprincipalname",) and "gc/" in val:
            self.hit("dcshadow", e, user=user, detail=dn)
        elif attr == "sidhistory":
            self.hit("sid_history", e, user=user, detail=dn)

    def _service(self, e, name, path, account):
        bad = bool(P_BAD_SERVICE.search(path or ""))
        remote = bool(re.search(r"psexesvc|paexec|remcom|csexec|\\admin\$|\\\\127\.0\.0\.1", path or "", re.I)) or \
            bool(re.fullmatch(r"[A-Za-z]{8}|[A-Za-z0-9]{16}", name or "") and bad)
        self.hit("new_service", e, user=account, detail=f"{name} -> {_clip(path, 160)}", severity="high" if bad else None)
        if remote:
            self.hit("remote_exec", e, user=account, detail=f"service {name}")
        self._commands(e, path, "")

    def _commands(self, e, cmd, image, user="", parent=""):
        text = f"{image} {cmd}".strip()
        if not text:
            return
        if P_NTDS.search(text):
            self.hit("ntds_dump", e, user=user, detail=_clip(cmd or image, 160))
        if P_DCSYNC_TOOL.search(text):
            self.hit("dcsync", e, user=user, detail="tool: " + _clip(cmd, 120))
        if P_LSASS.search(text):
            self.hit("lsass_access", e, user=user, detail=_clip(cmd or image, 160))
            if re.search(r"kerberos::golden|/krbtgt:", text, re.I):
                self.hit("golden_ticket", e, user=user, detail="kerberos::golden")
        if P_KERB_TOOL.search(text):
            self.hit("kerberoasting" if "asrep" not in text.lower() and "getnpusers" not in text.lower() else "asreproast",
                     e, user=user, detail="tool: " + _clip(cmd, 120))
        if P_RECON.search(text):
            self.hit("ad_recon", e, user=user, detail=_clip(P_RECON.search(text).group(0), 80))
        if P_PS.search(text):
            self.hit("suspicious_ps", e, user=user, detail=_clip(P_PS.search(text).group(0), 80))
        if P_LOLBIN.search(text):
            self.hit("lolbin", e, user=user, detail=_clip(P_LOLBIN.search(text).group(0), 80))
        if P_REMOTE.search(text) and "psexesvc" not in (image or "").lower():
            self.hit("remote_exec", e, user=user, detail=_clip(P_REMOTE.search(text).group(0), 80))
        if P_RECOVERY.search(text):
            self.hit("recovery_inhibit", e, user=user, detail=_clip(P_RECOVERY.search(text).group(0), 80))

    # ---------------------------------------------------------- correlation at the end
    def _window_max(self, items, minutes, key):
        """Largest number of distinct `key` values inside any sliding window. items: [(ts, value, e)] sorted."""
        items = sorted((i for i in items if i[0]), key=lambda x: x[0])
        best, best_slice, j = 0, (0, 0), 0
        counts = Counter()
        for i, it in enumerate(items):
            counts[key(it)] += 1
            while items[j][0] < it[0] - timedelta(minutes=minutes):
                k = key(items[j])
                counts[k] -= 1
                if not counts[k]:
                    del counts[k]
                j += 1
            if len(counts) > best:
                best, best_slice = len(counts), (j, i + 1)
        return best, items[best_slice[0]:best_slice[1]]

    def finish(self):
        w = self.t["spray_window_min"]
        for src, items in self.fail_by_src.items():
            n, window = self._window_max(items, w, lambda x: x[1])
            if n >= self.t["spray_accounts"]:
                for ts, user, e in window:
                    self.hit("password_spray", e, user=user, ip=src if re.match(r"[\d.:a-f]+$", src) else "", detail=src)
        for user, items in self.fail_by_user.items():
            if len(items) >= self.t["brute_failures"]:
                for ts, src, e in items[:MAX_EVIDENCE]:
                    self.hit("brute_force", e, user=user, detail=src)
                self.hits["brute_force"]["count"] = max(self.hits["brute_force"]["count"], len(items))
        for req, spns in self.kerb.items():
            n = len(spns)
            for spn, e in spns.items():
                self.hit("kerberoasting", e, user=req, detail=spn,
                         severity="high" if n >= self.t["kerberoast_spns"] else "medium")
        for user, items in self.net_logons.items():
            n, window = self._window_max(items, self.t["lateral_window_min"], lambda x: x[1])
            if n >= self.t["lateral_hosts"]:
                for ts, host, e in window:
                    self.hit("lateral_fanout", e, user=user, host=host)
        for user, targets in self.explicit.items():
            if len(targets) >= self.t["explicit_targets"]:
                for target, e in targets.items():
                    self.hit("explicit_creds", e, user=user, detail=target)
        # events that only became findings now still belong on the timeline
        noted = {t["ref"] for t in self.timeline}
        for det in ("password_spray", "brute_force", "kerberoasting", "lateral_fanout", "explicit_creds", "spray_success"):
            h = self.hits.get(det)
            if not h:
                continue
            for ev in h["evidence"]:
                if ev["ref"] not in noted and len(self.timeline) < MAX_TIMELINE:
                    noted.add(ev["ref"])
                    self.timeline.append({"ts": ev["ts"], "eid": ev["eid"], "computer": ev["computer"],
                                          "channel": ev["channel"],
                                          "user": ev["fields"].get("TargetUserName") or ev["fields"].get("SubjectUserName", ""),
                                          "src": ev["fields"].get("IpAddress", ""), "summary": ev["summary"],
                                          "detections": [det], "severity": h["severity"] or DETECTIONS[det][1],
                                          "ref": ev["ref"]})
        self.timeline.sort(key=lambda t: t["ts"] or "")
        return self.report()

    # ---------------------------------------------------------- report
    def report(self):
        playbook = load_playbook()
        phase_title = {p.get("id"): p.get("title") for p in playbook.get("phases", [])}
        findings = []
        for det, h in self.hits.items():
            title, sev, conf, tid, phase, desc = DETECTIONS[det]
            sev = h["severity"] or sev
            tech = technique(tid)
            findings.append({
                "id": det, "title": title, "severity": sev, "confidence": conf, "technique": tech,
                "tactic": tech["tactic"], "phase": phase, "phase_title": phase_title.get(phase, phase),
                "description": desc, "count": h["count"],
                "first": evtx._iso(h["first"]) if h["first"] else "", "last": evtx._iso(h["last"]) if h["last"] else "",
                "users": [u for u, _ in h["users"].most_common(15)], "hosts": [x for x, _ in h["hosts"].most_common(15)],
                "ips": [{"ip": ip, "class": self._ipclass(ip)} for ip, _ in h["ips"].most_common(15)],
                "details": [x for x, _ in h["details"].most_common(15)], "evidence": h["evidence"],
                "domain_dominance": det in DOMINANCE})
        findings.sort(key=lambda f: (-SEV_RANK[f["severity"]], -f["confidence"], f["first"] or ""))
        order = {t: i for i, t in enumerate(rules.TACTIC_ORDER)}
        tactics = sorted({f["tactic"] for f in findings if f["tactic"]}, key=lambda t: order.get(t, 99))
        if any(f["domain_dominance"] and SEV_RANK[f["severity"]] >= 3 for f in findings):
            level, text = "critical", ("Domain-level compromise indicated: the logs show techniques that give an attacker "
                                       "control of the whole domain (see Domain dominance findings). Treat every domain "
                                       "credential, including krbtgt, as compromised until proven otherwise.")
        elif any(SEV_RANK[f["severity"]] >= 4 for f in findings):
            level, text = "high", ("Credential theft or account take-over indicated. No proof of domain dominance in these "
                                   "logs, but the attacker may already hold privileged credentials.")
        elif any(SEV_RANK[f["severity"]] >= 3 for f in findings):
            level, text = "medium", "Suspicious activity that needs investigation; no confirmed compromise in these logs."
        elif findings:
            level, text = "low", "Only low-severity or informational activity was found."
        else:
            level, text = "none", "No domain-compromise indicators were found in these logs."
        logons = sorted(self.logon_map.values(), key=lambda r: -r["count"])
        for r in logons:
            r["first"] = evtx._iso(r["first"]) if r["first"] else ""
            r["last"] = evtx._iso(r["last"]) if r["last"] else ""
        accounts = []
        for name, a in self.accounts.items():
            if a["failed"] or a["privileged"] or a["created"] or len(a["hosts"]) > 1:
                accounts.append({"account": name, "success": a["success"], "failed": a["failed"],
                                 "hosts": sorted(a["hosts"])[:20], "sources": sorted(a["sources"])[:20],
                                 "privileged": a["privileged"], "created": a["created"],
                                 "logon_types": dict(a["logon_types"])})
        accounts.sort(key=lambda a: (-int(a["privileged"]), -a["failed"], -len(a["hosts"])))
        coverage_gaps = []
        chans = set(self.by_channel)
        if "security" not in chans:
            coverage_gaps.append("No Security log: logons, Kerberos, group and directory changes cannot be checked.")
        if not any(k[1] == 4662 for k in self.by_eid):
            coverage_gaps.append("No 4662 events: DCSync cannot be confirmed or excluded (enable 'Audit Directory "
                                 "Service Access' with a SACL on the domain object).")
        if not any(k[1] in (4768, 4769) for k in self.by_eid):
            coverage_gaps.append("No Kerberos events (4768/4769): collect the Security log from every domain controller.")
        if not any("sysmon" in c for c in chans):
            coverage_gaps.append("No Sysmon log: LSASS access and process details rely on 4688 (with command line auditing).")
        if not any("powershell" in c for c in chans):
            coverage_gaps.append("No PowerShell Operational log (4104 script blocks).")
        if "system" not in chans:
            coverage_gaps.append("No System log: service installs (7045) and log clearing (104) are not visible.")
        return {
            "verdict": {"level": level, "text": text, "tactics": tactics,
                        "dominance": [f["id"] for f in findings if f["domain_dominance"]]},
            "findings": findings,
            "timeline": self.timeline, "timeline_dropped": self.timeline_dropped,
            "logon_map": logons, "accounts": accounts[:300],
            "stats": {"events": self.events, "first": evtx._iso(self.first) if self.first else "",
                      "last": evtx._iso(self.last) if self.last else "",
                      "channels": dict(self.by_channel.most_common()),
                      "computers": dict(self.computers.most_common(50)),
                      "event_ids": [{"channel": c, "eid": i, "name": EVENT_NAMES.get(str(i), ""), "count": n}
                                    for (c, i), n in self.by_eid.most_common(60)],
                      "kerberos_encryption": dict(self.enc_types)},
            "coverage_gaps": coverage_gaps,
            "playbook": {"title": playbook.get("title"), "source": playbook.get("source"),
                         "phases": playbook.get("phases", [])},
        }


# ------------------------------------------------------------------ entry point

def analyse_files(paths, thresholds=None, trust=None, progress=None, on_record=None):
    """Analyse .evtx files. paths: [(path, display_name)]. Files are only read.
    progress(done_files, total, records) is called after each file; on_record(rec, name) sees every parsed record
    (used to index the events for threat hunting)."""
    an = Analyzer(thresholds, trust)
    files = []
    for i, (path, name) in enumerate(paths):
        path = Path(path)
        info = {"name": name, "bytes": path.stat().st_size, "sha256_before": sha256(path)}
        try:
            reader = evtx.Reader(path)
            info["header"] = reader.header
            for rec in reader:
                e = fevent(rec, name)
                an.feed(e)
                if on_record:
                    on_record(rec, name)
            info["stats"] = {k: v for k, v in reader.stats.items()}
        except (evtx.EvtxError, OSError) as ex:
            info["error"] = str(ex)
        info["sha256_after"] = sha256(path)
        info["unchanged"] = info["sha256_before"] == info["sha256_after"]
        files.append(info)
        if progress:
            progress(i + 1, len(paths), an.events)
    res = an.finish()
    res["files"] = files
    try:
        import soc_tools
        res["soc"] = soc_tools.for_evtx(res)
    except Exception as ex:  # noqa: BLE001 - recommendations never break a case
        res["soc"] = {"summary": f"SOC recommendations unavailable: {ex}", "tools": [], "gaps": [], "artefacts": {}}
    return res


def markdown(res, name=""):
    """Plain report (Markdown) for the case file."""
    v = res["verdict"]
    out = [f"# Offline domain-compromise forensics{': ' + name if name else ''}", "",
           f"**Verdict: {v['level'].upper()}** - {v['text']}", "",
           f"Events: {res['stats']['events']} | Period (UTC): {res['stats']['first']} -> {res['stats']['last']}", "",
           "## Evidence files", ""]
    for f in res.get("files", []):
        st = f.get("stats", {})
        h = f.get("header", {})
        out.append(f"- `{f['name']}` {f['bytes']} bytes, SHA-256 `{f['sha256_before']}` "
                   f"({'unchanged after reading' if f.get('unchanged') else 'CHANGED during reading'}); "
                   f"records {st.get('records', 0)}, errors {st.get('record_errors', 0)}, "
                   f"dirty {h.get('dirty')}, header checksum {'ok' if h.get('checksum_ok') else 'BAD'}"
                   + (f"; ERROR {f['error']}" if f.get("error") else ""))
    out += ["", "## Attack path (ATT&CK tactics reached)", "", " -> ".join(v["tactics"]) or "none", "", "## Findings", ""]
    for f in res["findings"]:
        out += [f"### [{f['severity'].upper()}] {f['title']}",
                f"{f['technique']['id']} {f['technique']['name']} ({f['tactic']}) - confidence {f['confidence']}% - "
                f"{f['count']} event(s), {f['first']} -> {f['last']}", "", f["description"], ""]
        if f["users"]:
            out.append("Accounts: " + ", ".join(f["users"]))
        if f["hosts"]:
            out.append("Hosts: " + ", ".join(f["hosts"]))
        if f["details"]:
            out.append("Details: " + "; ".join(f["details"][:8]))
        out.append("")
        for ev in f["evidence"][:8]:
            out.append(f"- `{ev['ref']}` {ev['ts']} {ev['summary']}")
        out.append("")
    if res.get("coverage_gaps"):
        out += ["## Coverage gaps", ""] + [f"- {g}" for g in res["coverage_gaps"]] + [""]
    out += ["## Timeline (notable events)", ""]
    for t in res["timeline"][:400]:
        out.append(f"- {t['ts']} [{t['severity']}] {t['summary']} (`{t['ref']}`)")
    pb = res.get("playbook") or {}
    if pb.get("phases"):
        hit_phases = {f["phase"] for f in res["findings"]}
        out += ["", f"## Investigation playbook: {pb.get('title')}", ""]
        for p in pb["phases"]:
            mark = " (findings in this phase)" if p.get("id") in hit_phases else ""
            out.append(f"### {p.get('title')}{mark}")
            for s in p.get("steps", []):
                out.append(f"- {s}")
            out.append("")
    out.append("_Containment and eradication steps are recommendations for an authorised person; this report "
               "changed nothing on any system._")
    if res.get("soc"):
        import soc_tools
        out += ["", soc_tools.markdown(res["soc"])]
    return "\n".join(out)
