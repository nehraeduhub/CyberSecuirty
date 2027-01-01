"""Network device configuration audit (offline, file-based).

Parses an uploaded router / switch / firewall configuration and flags insecure
settings against well-known hardening guidance (CIS benchmarks, vendor
hardening guides, NIST 800-53). Cisco IOS / ASA findings include the named
observations of a configuration review: No Console Connection Timeout, STP Was
Disabled, TFTP Service Was Enabled, No Administrative Service Network Access
Restrictions, Syslog Logging Not Enabled, No Time Synchronization Configured,
No Pre-Logon Banner Message, ICMP Unreachable Messages Were Enabled and STP
BPDU Guard Was Not Enabled. No external tool and no network access is needed. It is fully offline — no network access, no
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

import ipaddress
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
       impact="", refs=None, fix=None):
    """fix: [(section or None, command)] — the commands that remove this finding on THIS device."""
    fix = [x for x in (fix or []) if x and x[1]]
    result.add(Finding(
        title=title, severity=sev, category=CAT, cwe=cwe, description=desc,
        evidence=evidence, recommendation=rec, impact=impact, confidence="High",
        references=refs or ["https://www.cisecurity.org/cis-benchmarks"],
        check="config_audit", fix_commands=_render(fix)))
    if fix:
        if not hasattr(result, "_fixes"):
            result._fixes = []
        result._fixes.extend(fix)


# --------------------------------------------------------------------------- #
# Fix commands
# --------------------------------------------------------------------------- #
PH_MGMT, PH_SYSLOG, PH_NTP = "<MGMT-SUBNET> <WILDCARD>", "<SYSLOG-SERVER-IP>", "<NTP-SERVER-IP>"
ACL = "MGMT-ACCESS"
_HOST_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]{0,252}$")


def clean_params(params):
    """Validate the optional values used in fix commands: management subnet (CIDR), syslog and NTP server."""
    out = {}
    params = params or {}
    net = str(params.get("mgmt_net") or "").strip()
    if net:
        try:
            n = ipaddress.ip_network(net, strict=False)
        except ValueError:
            raise ValueError("Management subnet must look like 10.99.0.0/24")
        if n.version != 4:
            raise ValueError("Management subnet must be an IPv4 subnet, e.g. 10.99.0.0/24")
        out["mgmt_net"] = n
    for k, label in (("syslog", "Syslog server"), ("ntp", "NTP server")):
        v = str(params.get(k) or "").strip()
        if v:
            try:
                out[k] = str(ipaddress.ip_address(v))
            except ValueError:
                if not _HOST_RX.match(v):
                    raise ValueError(f"{label} must be an IP address or host name")
                out[k] = v
    return out


def _p(result):
    return getattr(result, "_params", {}) or {}


def _mgmt_wild(result):
    n = _p(result).get("mgmt_net")
    return f"{n.network_address} {n.hostmask}" if n else PH_MGMT


def _mgmt_mask(result):
    n = _p(result).get("mgmt_net")
    return f"{n.network_address} {n.netmask}" if n else "<MGMT-SUBNET> <NETMASK>"


def _render(fix):
    out, cur = [], None
    for sec, cmd in fix:
        if sec is None:
            out.append(cmd)
            cur = None
        else:
            if sec != cur:
                out.append(sec)
                cur = sec
            out.append(" " + cmd)
    return "\n".join(out)


def _hostname(text):
    m = re.search(r"^hostname\s+(\S+)", text, re.M | re.I)
    return m.group(1) if m else ""


def fix_script(result, text, dtype):
    """One ready-to-paste block with every fix for this device: access lists first, then global
    commands, then each line / interface section once."""
    fixes = getattr(result, "_fixes", [])
    if not fixes:
        return ""
    glob, secs = [], {}
    for sec, cmd in fixes:
        if sec is None:
            if cmd not in glob:
                glob.append(cmd)
        else:
            lst = secs.setdefault(sec, [])
            if cmd not in lst:
                lst.append(cmd)
    acl = [x for x in secs if x.lower().startswith("ip access-list")]
    body = []
    for x in acl:
        body += [x] + [" " + c for c in secs[x]] + ["!"]
    body += glob + (["!"] if glob else [])
    for x in [x for x in secs if x not in acl]:
        body += [x] + [" " + c for c in secs[x]] + ["!"]
    host = _hostname(text)
    todo = sorted({m for m in re.findall(r"<[A-Z][A-Z0-9-]+>", "\n".join(body))})
    head = [f"! Fix commands for {host or 'this device'} ({DEVICE_TYPES.get(dtype, dtype)})",
            f"! Generated {datetime.now().strftime('%d-%m-%Y %H:%M')} from the configuration review. Nothing was sent to the device.",
            "! Before applying: take a backup (show running-config), keep a console session open,",
            "! apply in a maintenance window and check access after each block."]
    if todo:
        head.append("! Replace before use: " + ", ".join(todo))
    if any(x.lower().startswith("line vty") for x in secs) and any(c.startswith("access-class") for c in sum(secs.values(), [])):
        head.append(f"! Make sure your own admin PC is inside the {ACL} subnet, or you will lock yourself out of SSH.")
    return "\n".join(head + ["configure terminal"] + body + ["end", "write memory"])


def _lines(text):
    return [ln.rstrip() for ln in text.splitlines()]


# --------------------------------------------------------------------------- #
# Section parser shared by the IOS / ASA checks
# --------------------------------------------------------------------------- #
def _blocks(text, head_rx):
    """{header: [body lines]} for every top-level section whose header matches head_rx (e.g. 'line con', 'interface')."""
    out, cur = {}, None
    for ln in text.splitlines():
        if not ln.strip() or ln.strip() == "!":
            cur = None if not ln.startswith(" ") else cur
            continue
        if not ln[:1].isspace():
            cur = ln.strip() if re.match(head_rx, ln.strip(), re.I) else None
            if cur is not None:
                out.setdefault(cur, [])
            continue
        if cur is not None:
            out[cur].append(ln.strip())
    return out


def _has(lines, rx):
    return any(re.search(rx, ln, re.I) for ln in lines)


def _short(items, n=6):
    items = list(items)
    return ", ".join(items[:n]) + (f" (+{len(items) - n} more)" if len(items) > n else "")


ADMIN_REFS = ["https://www.cisecurity.org/cis-benchmarks",
              "https://www.cisco.com/c/en/us/support/docs/ip/access-lists/13608-21.html"]


def _named_observations(text, result, asa=False):
    """The device-hardening observations a configuration review reports, one finding each, with the lines involved."""
    low = text.lower()
    glob = [ln.strip() for ln in text.splitlines() if ln and not ln[:1].isspace()]

    # 1. No Console Connection Timeout
    if asa:
        m = re.search(r"^console timeout (\d+)", text, re.M | re.I)
        no_to = not m or m.group(1) == "0"
        ev = m.group(0) if m else "console timeout (absent; default 0 = never)"
    else:
        cons = _blocks(text, r"^line con")
        body = [ln for b in cons.values() for ln in b]
        to = [ln for ln in body if re.match(r"exec-timeout\s", ln, re.I)]
        no_to = not cons or not to or any(re.match(r"exec-timeout\s+0(\s+0)?\s*$", ln, re.I) for ln in to)
        ev = (f"{_short(cons) or 'line con 0'}: " + (", ".join(to) if to else "no exec-timeout (IOS default 10 min may be overridden)"))
        if cons and not to:
            no_to = True
    if no_to:
        _f(result, "No Console Connection Timeout", "medium",
           "The console line has no idle timeout (or the timeout is disabled), so an unattended, logged-in console session "
           "stays open indefinitely for anyone with physical access.",
           ev, "Set a console idle timeout, e.g. under 'line con 0': 'exec-timeout 5 0'" +
           (" (ASA: 'console timeout 5')." if asa else "."),
           "CWE-613: Insufficient Session Expiration", "Physical access gives a privileged session without credentials.",
           fix=[(None, "console timeout 5")] if asa else [(h, "exec-timeout 5 0") for h in (list(cons) or ["line con 0"])])

    if not asa:
        # 2. STP Was Disabled
        off = [ln for ln in glob if re.match(r"no spanning-tree vlan\s+\S+", ln, re.I) or re.match(r"spanning-tree mode none", ln, re.I)]
        ifs = _blocks(text, r"^interface\s")
        bpdufilter = [h for h, b in ifs.items() if _has(b, r"^spanning-tree bpdufilter enable")]
        if off or bpdufilter:
            _f(result, "STP Was Disabled", "medium",
               "Spanning Tree Protocol is switched off for one or more VLANs (or BPDUs are filtered on ports), so a "
               "cabling mistake or a rogue switch can create a Layer 2 loop and a broadcast storm.",
               _short(off + [f"{h}: spanning-tree bpdufilter enable" for h in bpdufilter]),
               "Re-enable STP on every VLAN ('spanning-tree vlan <id>'), prefer Rapid-PVST+ "
               "('spanning-tree mode rapid-pvst'), and remove BPDU filtering from access ports.",
               "CWE-400: Uncontrolled Resource Consumption", "A loop can take the whole switched network down (denial of service).",
               fix=[(None, ("spanning-tree mode rapid-pvst" if re.match(r"spanning-tree mode none", ln, re.I)
                            else re.sub(r"^no\s+", "", ln, flags=re.I))) for ln in off]
                   + [(h, "no spanning-tree bpdufilter enable") for h in bpdufilter])

        # 3. TFTP Service Was Enabled
        tftp = [ln for ln in glob if re.match(r"(tftp-server\s|service tftp)", ln, re.I)]
        if tftp:
            _f(result, "TFTP Service Was Enabled", "medium",
               "The device runs a TFTP server. TFTP has no authentication or encryption, so anyone who can reach it can "
               "download the files it serves (images, configurations).",
               _short(tftp), "Remove the TFTP server ('no tftp-server ...'); transfer files with SCP/SFTP instead.",
               "CWE-306: Missing Authentication for Critical Function", "Configuration or image files can be read without credentials.",
               fix=[(None, "no " + ln) for ln in tftp])

        # 4. No Administrative Service Network Access Restrictions
        gaps, afix = [], []
        for h, b in _blocks(text, r"^line vty").items():
            if not _has(b, r"^access-class\s+\S+\s+in") and not _has(b, r"^transport input none"):
                gaps.append(f"{h} (no access-class ... in)")
                afix.append((h, f"access-class {ACL} in"))
        if re.search(r"^ip http (secure-)?server", text, re.M | re.I) and not re.search(r"^ip http access-class", text, re.M | re.I) \
                and not re.search(r"^no ip http (secure-)?server", text, re.M | re.I):
            gaps.append("ip http/https server (no ip http access-class)")
            afix.append((None, f"ip http access-class {ACL}"))
        for m in re.finditer(r"^snmp-server community (\S+)(?:\s+(?:view\s+\S+\s+)?(R[OW]))?\s*$", text, re.M | re.I):
            gaps.append(f"snmp-server community {m.group(1)[:2]}*** (no ACL)")
            if m.group(1).lower() not in ("public", "private"):       # default communities are removed, not restricted
                    afix.append((None, f"snmp-server community <COMMUNITY-STRING> {(m.group(2) or 'RO').upper()} {ACL}"))
        if afix:
            afix = [(f"ip access-list standard {ACL}", f"permit {_mgmt_wild(result)}"),
                    (f"ip access-list standard {ACL}", "deny any log")] + afix
        if gaps:
            _f(result, "No Administrative Service Network Access Restrictions", "high",
               "Management services (SSH/Telnet on the VTY lines, the web server, SNMP) accept connections from any "
               "address. Without an access list, every host that can reach the device can try to log in or poll it.",
               _short(gaps),
               "Create an ACL that permits only the management subnet / jump hosts and apply it: under each 'line vty': "
               "'access-class MGMT-ACCESS in'; 'ip http access-class MGMT-ACCESS'; 'snmp-server community <string> RO MGMT-ACCESS'.",
               "CWE-284: Improper Access Control", "Brute force and exploit attempts against management services from anywhere.",
               ADMIN_REFS, fix=afix)

    # 5. Syslog Logging Not Enabled
    hosts = [ln for ln in glob if re.match(r"logging (host\s+)?(\S+\s+)?\d{1,3}(\.\d{1,3}){3}\b", ln, re.I)
             or re.match(r"logging host\s+\S+", ln, re.I) or re.match(r"logging server\s+\S+", ln, re.I)]
    disabled = [ln for ln in glob if re.match(r"no logging (on|enable)\b", ln, re.I)]
    if asa and not re.search(r"^logging enable", text, re.M | re.I):
        disabled.append("logging enable (absent)")
    if not hosts or disabled:
        _f(result, "Syslog Logging Not Enabled", "medium",
           "Events are not sent to a central syslog server" + (" and logging is disabled" if disabled else "") +
           ", so log-ins, configuration changes and attacks are lost on reboot and cannot be investigated.",
           _short(disabled) if disabled else "logging host <server> (absent)",
           "Send logs to the central syslog/SIEM: 'logging host <ip>', 'logging trap informational', "
           "'service timestamps log datetime msec localtime show-timezone'" + (" (ASA: 'logging enable', 'logging host <if> <ip>')." if asa else "."),
           "CWE-778: Insufficient Logging", "Incidents on the device cannot be detected or reconstructed.",
           fix=([(None, "logging enable"), (None, "logging timestamp"), (None, "logging trap informational"),
                 (None, f"logging host inside {_p(result).get('syslog') or PH_SYSLOG}")] if asa else
                ([(None, "logging on")] if disabled else []) +
                [(None, f"logging host {_p(result).get('syslog') or PH_SYSLOG}"), (None, "logging trap informational"),
                 (None, "service timestamps log datetime msec localtime show-timezone")]))
    # 6. No Time Synchronization Configured
    if not re.search(r"^(ntp (server|peer)|sntp server|clock protocol ptp|ptp )", text, re.M | re.I):
        _f(result, "No Time Synchronization Configured", "low",
           "No NTP/SNTP server is configured, so the device clock drifts and its log timestamps cannot be correlated "
           "with other systems during an investigation.",
           "ntp server <ip> (absent)",
           "Configure two or more internal NTP servers with authentication: 'ntp server <ip> key <n>', "
           "'ntp authenticate', 'ntp authentication-key ...', 'ntp trusted-key ...'.",
           "CWE-778: Insufficient Logging", "Unreliable timestamps weaken forensic timelines and certificate/time-based controls.",
           fix=[(None, f"ntp server {_p(result).get('ntp') or PH_NTP}")])

    # 7. No Pre-Logon Banner Message
    if not re.search(r"^banner (motd|login)\b", text, re.M | re.I):
        post = re.search(r"^banner (exec|incoming|asdm)\b", text, re.M | re.I)
        _f(result, "No Pre-Logon Banner Message", "info",
           "No banner is shown before log-in, so users are not warned that access is restricted and monitored. "
           "Legal action against unauthorised access can depend on such a notice.",
           (post.group(0) + " only (shown after log-in)") if post else "banner motd / banner login (absent)",
           "Add an authorised-use notice: 'banner login ^C Authorised access only. Activity is monitored. ^C' "
           "(do not reveal device names or versions).",
           "CWE-16: Configuration",
           fix=[(None, "banner login Authorised access only. All activity is monitored and logged.")] if asa else
               [(None, "banner login ^C\nAuthorised access only. All activity on this device is monitored and logged.\n"
                       "Disconnect now if you are not authorised.\n^C")])

    if not asa:
        # 8. ICMP Unreachable Messages Were Enabled
        ifs = _blocks(text, r"^interface\s")
        l3 = [h for h, b in ifs.items() if _has(b, r"^ip address\s+\d") and not _has(b, r"^shutdown$")]
        noun = [h for h in l3 if not _has(ifs[h], r"^no ip unreachables")]
        if noun:
            _f(result, "ICMP Unreachable Messages Were Enabled", "low",
               "Interfaces with an IP address send ICMP unreachable messages, which help an attacker map the network "
               "and filtering rules and can be abused to load the device's CPU.",
               _short(noun), "On every Layer 3 interface: 'no ip unreachables' (keep 'ip icmp rate-limit unreachable' where "
               "unreachables are needed for path MTU discovery).",
               "CWE-200: Information Exposure", "Easier network reconnaissance; possible CPU load from crafted traffic.",
               fix=[(h, "no ip unreachables") for h in noun])

        # 9. STP BPDU Guard Was Not Enabled
        is_switch = bool(re.search(r"^spanning-tree\s|switchport", text, re.M | re.I))
        if is_switch and not re.search(r"^spanning-tree portfast (edge )?bpduguard default", text, re.M | re.I):
            edge = [h for h, b in ifs.items() if _has(b, r"^switchport mode access") and not _has(b, r"^shutdown$")]
            unguarded = [h for h in edge if not _has(ifs[h], r"^spanning-tree bpduguard enable")]
            if unguarded or not edge:
                _f(result, "STP BPDU Guard Was Not Enabled", "medium",
                   "BPDU Guard is not enabled on access (edge) ports. A switch plugged into a user port can send BPDUs, "
                   "take over as root bridge or create a loop.",
                   _short(unguarded) if unguarded else "spanning-tree portfast bpduguard default (absent)",
                   "Enable it globally for PortFast ports: 'spanning-tree portfast bpduguard default' (or per access port: "
                   "'spanning-tree portfast' + 'spanning-tree bpduguard enable'), with 'errdisable recovery cause bpduguard'.",
                   "CWE-284: Improper Access Control", "Rogue switches can redirect or disrupt Layer 2 traffic.",
                   fix=[(None, "spanning-tree portfast bpduguard default"), (None, "errdisable recovery cause bpduguard"),
                        (None, "errdisable recovery interval 300")]
                       + [(h, "spanning-tree bpduguard enable") for h in unguarded if not _has(ifs[h], r"^spanning-tree portfast")])


# --------------------------------------------------------------------------- #
# Cisco IOS
# --------------------------------------------------------------------------- #
def audit_cisco_ios(text, result, asa=False):
    low = text.lower()
    _named_observations(text, result, asa=asa)
    L = _lines(text)

    if "service password-encryption" not in low or \
            "no service password-encryption" in low:
        _f(result, "Password encryption disabled", "medium",
           "'service password-encryption' is not enabled, so passwords are stored "
           "in clear text in the configuration.",
           "no service password-encryption / directive absent",
           "Enable 'service password-encryption'.",
           "CWE-256: Plaintext Storage of Password",
           "Anyone who reads the config obtains credentials.",
           fix=[(None, "key config-key password-encryption <MASTER-KEY>"), (None, "password encryption aes")] if asa
           else [(None, "service password-encryption")])

    if re.search(r"^enable password", text, re.M):
        _f(result, "Weak 'enable password' in use", "high",
           "'enable password' uses weak/reversible encoding. Use 'enable secret' "
           "(type 8/9).",
           "enable password ...",
           "Replace with 'enable secret' using a strong hash.",
           "CWE-326: Inadequate Encryption Strength",
           "Privileged EXEC password can be trivially recovered.",
           fix=[(None, "enable algorithm-type scrypt secret <NEW-ENABLE-SECRET>"), (None, "no enable password")])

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
           "Management credentials can be sniffed on the network.",
           fix=[(h, "transport input ssh") for h, b in _blocks(text, r"^line vty").items() if _has(b, r"transport input .*telnet")]
               or [("line vty 0 4", "transport input ssh")])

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
               "Attackers can read (or write) device state.", fix=[(None, f"no snmp-server community {comm}")])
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
           "CWE-319: Cleartext Transmission", fix=[(None, "no ip http server")])

    vty_to = [ln for b in _blocks(text, r"^line vty").values() for ln in b if re.match(r"exec-timeout\s", ln, re.I)]
    if any(re.match(r"exec-timeout\s+0(\s+0)?\s*$", ln, re.I) for ln in vty_to):
        _f(result, "Remote (VTY) session timeout disabled", "low",
           "One or more VTY lines have 'exec-timeout 0 0', so idle remote sessions never close.",
           ", ".join(vty_to), "Set 'exec-timeout 5 0' (or shorter) on every 'line vty'.",
           "CWE-613: Insufficient Session Expiration",
           fix=[(h, "exec-timeout 5 0") for h, b in _blocks(text, r"^line vty").items() if _has(b, r"^exec-timeout\s+0(\s+0)?\s*$")])

    if "no cdp run" not in low and "cdp enable" in low or "cdp run" in low:
        _f(result, "CDP enabled (information disclosure)", "low",
           "Cisco Discovery Protocol leaks device/topology info to the local segment.",
           "cdp run / cdp enable",
           "Disable CDP where not required ('no cdp run').",
           "CWE-200: Information Exposure", fix=[(None, "no cdp run")])

    for svc, name in [("ip source-route", "IP source routing"),
                      ("service finger", "Finger service"),
                      ("ip bootp server", "BOOTP server"),
                      ("ip http server", None)]:
        if name and re.search(rf"^{svc}", text, re.M) and f"no {svc}" not in low:
            _f(result, f"{name} enabled", "low",
               f"{name} is an unnecessary/legacy service that widens attack surface.",
               svc, f"Disable with 'no {svc}'.", fix=[(None, f"no {svc}")])

    if re.search(r"ip ssh version 1", low) or ("transport input ssh" in low and
                                               "ip ssh version 2" not in low):
        _f(result, "SSH version 1 allowed", "medium",
           "SSHv1 has known cryptographic weaknesses.",
           "ip ssh version 1 / version 2 not enforced",
           "Enforce 'ip ssh version 2'.",
           "CWE-327: Broken Crypto", fix=[(None, "ip ssh version 2")])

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
    audit_cisco_ios(text, result, asa=True)  # shares many checks
    if re.search(r"access-list \S+ extended permit ip any any", low):
        _f(result, "Overly permissive 'permit ip any any' rule", "high",
           "An access-list permits all IP traffic between any sources and "
           "destinations.",
           "access-list ... permit ip any any",
           "Replace with least-privilege rules scoped to required hosts/ports.",
           "CWE-284: Improper Access Control",
           "Firewall provides little segmentation value.")
    anyw = [m.group(0) for m in re.finditer(r"^(?:http|ssh|telnet) 0\.0\.0\.0 0\.0\.0\.0 \S+", text, re.M | re.I)]
    if anyw:
        _f(result, "No Administrative Service Network Access Restrictions", "high",
           "ASDM/HTTPS, SSH or Telnet management is permitted from any address (0.0.0.0/0).",
           ", ".join(anyw[:6]),
           "Allow management only from the admin subnet, e.g. 'ssh 10.99.0.0 255.255.255.0 inside'; never on the "
           "outside interface; prefer SSH/HTTPS over Telnet.",
           "CWE-284: Improper Access Control", "Brute force and exploit attempts against management services from anywhere.",
           ADMIN_REFS, fix=[(None, f"{svc} {_mgmt_mask(result)} inside") for svc in dict.fromkeys(
               x.split()[0].lower() for x in anyw if x.split()[0].lower() != "telnet")]
           + [(None, "no " + ln) for ln in anyw])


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
                 device_type: str = "auto", params=None) -> ScanResult:
    if device_type == "auto" or device_type not in DEVICE_TYPES:
        device_type = detect_type(text)
    dtype = device_type if device_type in _DISPATCH else "generic"
    result = ScanResult(target=filename,
                        normalized_url=f"config://{dtype}/{filename}")
    result.started_at = datetime.now(timezone.utc).isoformat()
    result._params = clean_params(params)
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

    script = fix_script(result, text, dtype)
    if script:
        result.meta["fix_script"] = script
        if _hostname(text):
            result.meta["hostname"] = _hostname(text)
        result.log(f"Fix commands prepared: {script.count(chr(10)) + 1} lines (review before applying)")
    if not result.findings:
        result.log("No hardening issues detected by the automated checks")
    result.finished_at = datetime.now(timezone.utc).isoformat()
    result.log(f"Config audit complete: {len(result.findings)} finding(s), "
               f"rating {result.risk_rating()}, grade {result.security_grade()}")
    return result
