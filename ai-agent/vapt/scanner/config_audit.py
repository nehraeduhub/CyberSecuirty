"""Network device configuration audit (offline, file-based).

Parses an uploaded router / switch / firewall configuration and flags insecure
settings against well-known hardening guidance (CIS benchmarks, vendor
hardening guides, NIST 800-53). It is fully offline — no network access, no
device interaction — so it is safe to run on a configuration export the client
provides.

Supported device types (auto-detected or chosen):
  cisco_ios   - Cisco IOS routers & switches
  cisco_asa   - Cisco ASA firewalls
  fortigate   - Fortinet FortiGate firewalls
  juniper     - Juniper JunOS
  iptables    - Linux iptables / netfilter
  generic     - keyword heuristics for any text config
"""
from __future__ import annotations

import re
from datetime import datetime, timezone

from .models import ScanResult, Finding

DEVICE_TYPES = {
    "auto": "Auto-detect",
    "cisco_ios": "Cisco IOS router / switch",
    "cisco_asa": "Cisco ASA firewall",
    "fortigate": "Fortinet FortiGate firewall",
    "juniper": "Juniper JunOS",
    "iptables": "Linux iptables / firewall",
    "generic": "Generic / other device",
}

CAT = "Network Device Hardening (CIS)"


def detect_type(text: str) -> str:
    t = text.lower()
    if "version" in t and ("ios" in t or "interface gigabitethernet" in t
                           or "line vty" in t) and "asa" not in t:
        return "cisco_ios"
    if "asa version" in t or "access-list" in t and "security-level" in t:
        return "cisco_asa"
    if "config system global" in t or "set vdom" in t or "fortigate" in t:
        return "fortigate"
    if "set system" in t or "junos" in t or "set interfaces ge-" in t:
        return "juniper"
    if "iptables" in t or "-A input" in t or "chain input" in t:
        return "iptables"
    return "cisco_ios" if "line vty" in t or "interface" in t else "generic"


def _f(result, title, sev, desc, evidence, rec, cwe="CWE-16: Configuration",
       impact="", refs=None):
    result.add(Finding(
        title=title, severity=sev, category=CAT, cwe=cwe, description=desc,
        evidence=evidence, recommendation=rec, impact=impact, confidence="High",
        references=refs or ["https://www.cisecurity.org/cis-benchmarks"],
        check="config_audit"))


def _lines(text):
    return [ln.rstrip() for ln in text.splitlines()]


# --------------------------------------------------------------------------- #
# Cisco IOS
# --------------------------------------------------------------------------- #
def audit_cisco_ios(text, result):
    low = text.lower()
    L = _lines(text)

    if "service password-encryption" not in low or \
            "no service password-encryption" in low:
        _f(result, "Password encryption disabled", "medium",
           "'service password-encryption' is not enabled, so passwords are stored "
           "in clear text in the configuration.",
           "no service password-encryption / directive absent",
           "Enable 'service password-encryption'.",
           "CWE-256: Plaintext Storage of Password",
           "Anyone who reads the config obtains credentials.")

    if re.search(r"^enable password", text, re.M):
        _f(result, "Weak 'enable password' in use", "high",
           "'enable password' uses weak/reversible encoding. Use 'enable secret' "
           "(type 8/9).",
           "enable password ...",
           "Replace with 'enable secret' using a strong hash.",
           "CWE-326: Inadequate Encryption Strength",
           "Privileged EXEC password can be trivially recovered.")

    if re.search(r"password 7 ", text):
        _f(result, "Type 7 (reversible) passwords present", "high",
           "Type 7 passwords use a trivially reversible cipher.",
           "... password 7 <hash>",
           "Use type 8/9 (scrypt/PBKDF2) secrets instead.",
           "CWE-326: Inadequate Encryption Strength")

    # Telnet on VTY
    vty_block = "\n".join(L)
    if re.search(r"transport input .*telnet", low) or \
            re.search(r"line vty[\s\S]*?transport input telnet", low):
        _f(result, "Telnet remote management enabled", "high",
           "VTY lines accept Telnet, which transmits credentials in clear text.",
           "transport input telnet",
           "Allow only SSH: 'transport input ssh'.",
           "CWE-319: Cleartext Transmission",
           "Management credentials can be sniffed on the network.")

    if "aaa new-model" not in low:
        _f(result, "AAA not enabled", "medium",
           "'aaa new-model' is not configured; centralised authentication/"
           "authorization/accounting is off.",
           "aaa new-model (absent)",
           "Enable AAA and integrate with TACACS+/RADIUS.",
           "CWE-287: Improper Authentication")

    # SNMP
    for m in re.finditer(r"snmp-server community (\S+)( R[OW])?", text):
        comm, perm = m.group(1), (m.group(2) or "").strip()
        if comm.lower() in ("public", "private"):
            _f(result, f"Default SNMP community '{comm}'", "high",
               "A default SNMP community string is configured.",
               m.group(0), "Remove default communities; use SNMPv3 with auth+priv.",
               "CWE-798: Use of Hard-coded Credentials",
               "Attackers can read (or write) device state.")
        if perm == "RW":
            _f(result, "SNMP read-write community configured", "high",
               "An SNMP RW community allows remote configuration changes.",
               m.group(0), "Avoid RW SNMP; use SNMPv3 and restrict with ACLs.",
               "CWE-284: Improper Access Control")
    if re.search(r"snmp-server .*v1|snmp-server community", low) and \
            "snmp-server group" not in low:
        _f(result, "SNMP v1/v2c in use", "medium",
           "SNMP v1/v2c send community strings in clear text.",
           "snmp-server community ...",
           "Migrate to SNMPv3 with authentication and privacy.",
           "CWE-319: Cleartext Transmission")

    if re.search(r"^ip http server", text, re.M):
        _f(result, "HTTP management server enabled", "medium",
           "The clear-text HTTP server is enabled for device management.",
           "ip http server",
           "Disable ('no ip http server'); use 'ip http secure-server' if needed.",
           "CWE-319: Cleartext Transmission")

    if "logging" not in low or ("no logging" in low and "logging host" not in low):
        _f(result, "Logging not configured", "medium",
           "No syslog/logging host is configured; security events are not retained.",
           "logging host (absent)",
           "Configure logging to a central syslog server.",
           "CWE-778: Insufficient Logging")

    if not re.search(r"line con 0[\s\S]*?exec-timeout", low) or \
            re.search(r"exec-timeout 0 0", low):
        _f(result, "Idle session timeout missing or disabled", "low",
           "Console/VTY lines have no (or a disabled) exec-timeout.",
           "exec-timeout 0 0 / absent",
           "Set a short exec-timeout (e.g. 'exec-timeout 5 0').",
           "CWE-613: Insufficient Session Expiration")

    if "no cdp run" not in low and "cdp enable" in low or "cdp run" in low:
        _f(result, "CDP enabled (information disclosure)", "low",
           "Cisco Discovery Protocol leaks device/topology info to the local segment.",
           "cdp run / cdp enable",
           "Disable CDP where not required ('no cdp run').",
           "CWE-200: Information Exposure")

    for svc, name in [("ip source-route", "IP source routing"),
                      ("service finger", "Finger service"),
                      ("ip bootp server", "BOOTP server"),
                      ("ip http server", None)]:
        if name and re.search(rf"^{svc}", text, re.M) and f"no {svc}" not in low:
            _f(result, f"{name} enabled", "low",
               f"{name} is an unnecessary/legacy service that widens attack surface.",
               svc, f"Disable with 'no {svc}'.")

    if re.search(r"ip ssh version 1", low) or ("transport input ssh" in low and
                                               "ip ssh version 2" not in low):
        _f(result, "SSH version 1 allowed", "medium",
           "SSHv1 has known cryptographic weaknesses.",
           "ip ssh version 1 / version 2 not enforced",
           "Enforce 'ip ssh version 2'.",
           "CWE-327: Broken Crypto")

    if "banner" not in low:
        _f(result, "No login banner configured", "info",
           "No legal/login banner is set.",
           "banner login / motd (absent)",
           "Add an authorised-use banner.", "CWE-16: Configuration")

    if "ntp authenticate" not in low and "ntp server" in low:
        _f(result, "NTP without authentication", "low",
           "NTP is configured without authentication; time can be spoofed.",
           "ntp server ... (no ntp authenticate)",
           "Enable NTP authentication keys.", "CWE-345: Insufficient Verification")


# --------------------------------------------------------------------------- #
# Cisco ASA / firewalls
# --------------------------------------------------------------------------- #
def audit_cisco_asa(text, result):
    low = text.lower()
    audit_cisco_ios(text, result)  # shares many checks
    if re.search(r"access-list \S+ extended permit ip any any", low):
        _f(result, "Overly permissive 'permit ip any any' rule", "high",
           "An access-list permits all IP traffic between any sources and "
           "destinations.",
           "access-list ... permit ip any any",
           "Replace with least-privilege rules scoped to required hosts/ports.",
           "CWE-284: Improper Access Control",
           "Firewall provides little segmentation value.")
    if re.search(r"http 0\.0\.0\.0 0\.0\.0\.0|telnet 0\.0\.0\.0", low):
        _f(result, "Management access allowed from any source", "high",
           "HTTP/Telnet management is permitted from 0.0.0.0/0.",
           "http/telnet 0.0.0.0 0.0.0.0 ...",
           "Restrict management to specific admin subnets; prefer SSH/HTTPS.",
           "CWE-284: Improper Access Control")


def audit_fortigate(text, result):
    low = text.lower()
    if re.search(r'set password ENC|set passwd ENC', text):
        pass
    if "set type http" in low or re.search(r"set admin-https-redirect disable", low):
        _f(result, "Insecure admin access on FortiGate", "medium",
           "Administrative HTTP access or HTTPS-redirect-disable detected.",
           "set type http / admin-https-redirect disable",
           "Use HTTPS only and enable HTTPS redirect.",
           "CWE-319: Cleartext Transmission")
    if re.search(r'srcaddr "all"[\s\S]*?dstaddr "all"[\s\S]*?set action accept', low):
        _f(result, "FortiGate policy allows any-to-any accept", "high",
           "A firewall policy permits all source to all destination.",
           'srcaddr "all" dstaddr "all" action accept',
           "Apply least-privilege policies; avoid 'all/all/accept'.",
           "CWE-284: Improper Access Control")
    if "set snmp-index" in low and "public" in low:
        _f(result, "Default SNMP community on FortiGate", "high",
           "Default SNMP community detected.", "snmp community public",
           "Use SNMPv3; remove default communities.",
           "CWE-798: Hard-coded Credentials")
    _generic_keywords(text, result)


def audit_iptables(text, result):
    low = text.lower()
    if re.search(r"-p input accept|chain input \(policy accept", low) or \
            re.search(r":INPUT ACCEPT", text):
        _f(result, "Default INPUT policy is ACCEPT", "high",
           "The firewall's default INPUT policy accepts all traffic.",
           ":INPUT ACCEPT / policy ACCEPT",
           "Set default DROP and explicitly allow required traffic.",
           "CWE-1188: Insecure Default",
           "All unlisted inbound traffic is permitted.")
    if re.search(r"-s 0\.0\.0\.0/0 .*-j accept", low):
        _f(result, "Rule accepts from any source (0.0.0.0/0)", "medium",
           "An ACCEPT rule matches any source address.",
           "-s 0.0.0.0/0 ... -j ACCEPT",
           "Scope ACCEPT rules to specific sources/ports.",
           "CWE-284: Improper Access Control")
    _generic_keywords(text, result)


def audit_juniper(text, result):
    low = text.lower()
    if "set system services telnet" in low:
        _f(result, "Telnet service enabled (JunOS)", "high",
           "Telnet is enabled for management.", "set system services telnet",
           "Disable telnet; use SSH only.", "CWE-319: Cleartext Transmission")
    if "set system services web-management http " in low:
        _f(result, "HTTP web management enabled (JunOS)", "medium",
           "Clear-text HTTP management is enabled.",
           "set system services web-management http",
           "Use HTTPS only.", "CWE-319: Cleartext Transmission")
    if "snmp" in low and "community public" in low:
        _f(result, "Default SNMP community (JunOS)", "high",
           "Default SNMP community 'public'.", "set snmp community public",
           "Use SNMPv3; remove defaults.", "CWE-798: Hard-coded Credentials")
    _generic_keywords(text, result)


def _generic_keywords(text, result):
    low = text.lower()
    if "telnet" in low and "no telnet" not in low and \
            not any(f.check == "config_audit" and "Telnet" in f.title
                    for f in result.findings):
        _f(result, "Telnet references found", "medium",
           "The configuration references Telnet, a clear-text protocol.",
           "telnet ...", "Disable Telnet; use SSH.",
           "CWE-319: Cleartext Transmission")
    for comm in ("public", "private"):
        if f"community {comm}" in low or f"community \"{comm}\"" in low:
            if not any("SNMP community" in f.title for f in result.findings):
                _f(result, f"Default SNMP community '{comm}'", "high",
                   "A default SNMP community string is present.",
                   f"community {comm}", "Use SNMPv3; remove defaults.",
                   "CWE-798: Hard-coded Credentials")
    if re.search(r"password[=: ]+\S", low) and "secret" not in low:
        _f(result, "Possible plaintext password in config", "medium",
           "A password keyword appears with an inline value.",
           "password ...", "Store secrets hashed/encrypted; rotate exposed ones.",
           "CWE-256: Plaintext Storage of Password")


_DISPATCH = {
    "cisco_ios": audit_cisco_ios, "cisco_asa": audit_cisco_asa,
    "fortigate": audit_fortigate, "juniper": audit_juniper,
    "iptables": audit_iptables,
}


def audit_config(text: str, filename: str = "config.txt",
                 device_type: str = "auto") -> ScanResult:
    if device_type == "auto" or device_type not in DEVICE_TYPES:
        device_type = detect_type(text)
    dtype = device_type if device_type in _DISPATCH else "generic"
    result = ScanResult(target=filename,
                        normalized_url=f"config://{dtype}/{filename}")
    result.started_at = datetime.now(timezone.utc).isoformat()
    result.meta["mode"] = "Device Configuration Audit"
    result.meta["device_type"] = DEVICE_TYPES.get(device_type, device_type)
    result.mark_check(f"Config audit: {DEVICE_TYPES.get(dtype, dtype)}")
    result.log(f"Auditing {filename} as {DEVICE_TYPES.get(dtype, dtype)} "
               f"({len(text.splitlines())} lines)")

    try:
        if dtype in _DISPATCH:
            _DISPATCH[dtype](text, result)
        else:
            _generic_keywords(text, result)
    except Exception as exc:  # noqa: BLE001
        result.errors.append(f"Config audit error: {exc}")

    if not result.findings:
        result.log("No hardening issues detected by the automated checks")
    result.finished_at = datetime.now(timezone.utc).isoformat()
    result.log(f"Config audit complete: {len(result.findings)} finding(s), "
               f"rating {result.risk_rating()}, grade {result.security_grade()}")
    return result
