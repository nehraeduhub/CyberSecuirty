"""Discovery scan of YOUR trusted networks for the Systems monitor.

Only networks listed under Trusted Networks (trusted_networks) can be scanned, and at most
`netscan_max_hosts` addresses per scan. Per address the scan does one ICMP ping and a TCP connect to a
short list of well-known service ports, plus a reverse-DNS look-up on your own DNS. Nothing is
exploited, no banners are read and no credentials are tried. The results only suggest a role
(web server, DB server, domain controller...) from the open ports; the analyst names each machine and
adds it to the Systems monitor.
"""
import ipaddress
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import config_store
import monitor

PORTS = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP", 88: "Kerberos", 110: "POP3",
         135: "RPC", 139: "NetBIOS", 143: "IMAP", 389: "LDAP", 443: "HTTPS", 445: "SMB", 465: "SMTPS", 514: "Syslog",
         587: "Submission", 636: "LDAPS", 993: "IMAPS", 995: "POP3S", 1433: "MS SQL", 1521: "Oracle", 2049: "NFS",
         3268: "Global catalog", 3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 5985: "WinRM",
         6379: "Redis", 8080: "HTTP-alt", 8443: "HTTPS-alt", 9200: "Elasticsearch", 9100: "Printer (JetDirect)",
         10050: "Zabbix agent", 27017: "MongoDB", 902: "VMware ESXi", 8006: "Proxmox", 3128: "Proxy", 1514: "Wazuh"}

ROLES = ["Domain controller", "Web server", "App server", "DB server", "Mail server", "File server", "DNS server",
         "Proxy server", "SIEM / log server", "Backup server", "Hypervisor", "Monitoring server", "Firewall", "Router",
         "Switch", "Wireless", "Storage", "Printer", "Camera", "Workstation", "Linux server", "Windows server",
         "Network device", "Other"]
ROLE_CATEGORY = {"Firewall": "Firewall", "Router": "Router", "Switch": "Switch", "Wireless": "Wireless",
                 "Storage": "Storage", "Printer": "Printer", "Camera": "Camera", "Workstation": "Workstation",
                 "Network device": "Other", "Other": "Other"}

_lock = threading.Lock()
_job = {"id": 0, "status": "idle"}


def category_for(role):
    return ROLE_CATEGORY.get(role, "Server")


def guess_role(ports, name=""):
    """Best guess from the open ports and the host name. The analyst confirms or changes it."""
    p, n = set(ports), (name or "").lower()
    for key, role in (("fw", "Firewall"), ("firewall", "Firewall"), ("rtr", "Router"), ("router", "Router"),
                      ("sw-", "Switch"), ("switch", "Switch"), ("ap-", "Wireless"), ("wlc", "Wireless"),
                      ("prn", "Printer"), ("print", "Printer"), ("cam", "Camera"), ("nvr", "Camera"),
                      ("nas", "Storage"), ("dc", "Domain controller"), ("sql", "DB server"), ("db", "DB server"),
                      ("mail", "Mail server"), ("smtp", "Mail server"), ("web", "Web server"), ("www", "Web server"),
                      ("app", "App server"), ("proxy", "Proxy server"), ("siem", "SIEM / log server"),
                      ("backup", "Backup server"), ("esx", "Hypervisor")):
        if n.startswith(key) or f"-{key}" in n or f".{key}" in n:
            return role
    if {88, 389} <= p or 3268 in p:
        return "Domain controller"
    if p & {1433, 1521, 3306, 5432, 27017, 6379}:
        return "DB server"
    if p & {25, 465, 587, 993, 143, 110, 995}:
        return "Mail server"
    if p & {9200, 514, 1514}:
        return "SIEM / log server"
    if p & {902, 8006}:
        return "Hypervisor"
    if 9100 in p:
        return "Printer"
    if 3128 in p:
        return "Proxy server"
    if 53 in p:
        return "DNS server"
    if p & {8080, 8443}:
        return "App server"
    if p & {80, 443}:
        return "Web server"
    if p & {445, 139, 2049}:
        return "File server" if not p & {3389} else "Windows server"
    if 3389 in p or 5985 in p:
        return "Windows server"
    if 22 in p:
        return "Linux server"
    if 23 in p:
        return "Network device"
    return "Other"


def trusted_networks(inv=None):
    """The scannable networks: enabled entries of Trusted Networks only."""
    import trust
    inv = inv or trust.Inventory.load()
    return [(str(n), e.get("name") or e.get("description") or "") for n, _, sec, e in inv.nets if sec == "trusted_networks"]


def plan(cidrs, inv=None, max_hosts=4096):
    """Validate the requested networks against Trusted Networks; returns the list of addresses."""
    allowed = [ipaddress.ip_network(c) for c, _ in trusted_networks(inv)]
    if not allowed:
        raise ValueError("No Trusted Networks are configured. Add your networks under Trusted Networks first: "
                         "only those can be scanned.")
    nets = []
    for c in (cidrs or [str(a) for a in allowed]):
        try:
            n = ipaddress.ip_network(str(c).strip(), strict=False)
        except ValueError:
            raise ValueError(f"'{c}' is not a network (example: 10.10.20.0/24)") from None
        if not any(n.version == a.version and n.subnet_of(a) for a in allowed):
            raise ValueError(f"{n} is not inside your Trusted Networks - only your own networks can be scanned")
        nets.append(n)
    hosts = []
    for n in nets:
        if n.num_addresses > max_hosts + 2:
            raise ValueError(f"{n} has {n.num_addresses:,} addresses; the limit is {max_hosts:,} per scan "
                             f"(netscan_max_hosts). Scan a smaller range, e.g. one /24 at a time.")
        hosts += [str(h) for h in (n.hosts() if n.num_addresses > 2 else n)]
        if len(hosts) > max_hosts:
            raise ValueError(f"more than {max_hosts:,} addresses in total; scan fewer networks at once")
    return nets, list(dict.fromkeys(hosts))


def _port(host, port, timeout):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return "open"
    except ConnectionRefusedError:
        return "closed"
    except OSError:
        return None


QUICK = (445, 3389, 22, 443, 80, 135)


def probe(host, timeout=0.6):
    rtt = monitor._ping(host)
    res = {}
    if rtt is None:            # no ping reply: the host is live only if a common port answers
        for p in QUICK:
            res[p] = _port(host, p, timeout)
            if res[p]:
                break
        if not any(res.values()):
            return None
    for p in PORTS:
        if p not in res:
            res[p] = _port(host, p, timeout)
    opened = [p for p, r in res.items() if r == "open"]
    try:
        name = socket.gethostbyaddr(host)[0]
    except (OSError, UnicodeError):
        name = ""
    return {"ip": host, "rtt_ms": rtt, "ping": rtt is not None, "ports": sorted(opened),
            "services": [f"{p}/{PORTS[p]}" for p in sorted(opened)], "hostname": name, "role": guess_role(opened, name)}


def start(cidrs, actor, cfg=None, inv=None):
    cfg = cfg or {}
    nets, hosts = plan(cidrs, inv, int(cfg.get("netscan_max_hosts", 4096) or 4096))
    with _lock:
        if _job.get("status") == "running":
            raise ValueError("a scan is already running")
        job = {"id": _job.get("id", 0) + 1, "status": "running", "networks": [str(n) for n in nets], "total": len(hosts),
               "done": 0, "found": [], "started": config_store.now_iso(), "finished": "", "actor": actor, "stop": False,
               "t0": time.monotonic()}
        _job.clear()
        _job.update(job)
    config_store.audit(actor, "monitor", "network_scan", ", ".join(job["networks"]), detail=f"{len(hosts)} addresses")
    workers = max(4, min(128, int(cfg.get("netscan_workers", 64) or 64)))

    def run():
        known = {d["ip"] for d in monitor.devices()}
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for r in ex.map(lambda h: None if _job.get("stop") else probe(h), hosts):
                with _lock:
                    _job["done"] += 1
                    if r:
                        r["in_monitor"] = r["ip"] in known
                        _job["found"].append(r)
        with _lock:
            _job["status"] = "stopped" if _job.get("stop") else "done"
            _job["finished"] = config_store.now_iso()
            _job["found"].sort(key=lambda x: ipaddress.ip_address(x["ip"]))
        config_store.audit(actor, "monitor", "network_scan_done", ", ".join(job["networks"]),
                           detail=f"{len(_job['found'])} live hosts")
    threading.Thread(target=run, daemon=True, name="netscan").start()
    return status()


def stop():
    with _lock:
        if _job.get("status") == "running":
            _job["stop"] = True
            return True
    return False


def status():
    with _lock:
        j = {k: v for k, v in _job.items() if k not in ("t0", "stop")}
        j["found"] = list(_job.get("found") or [])
        if _job.get("status") == "running" and _job.get("done"):
            el = time.monotonic() - _job["t0"]
            j["eta_s"] = round(el / _job["done"] * (_job["total"] - _job["done"]))
    j["roles"] = ROLES
    return j


def _access_from_ports(ports, role=""):
    """Open 3389 -> RDP, open 22 -> SSH, both -> both; nothing known -> auto (decided from role / name)."""
    ports = {int(p) for p in ports if str(p).isdigit()}
    rdp, ssh = 3389 in ports, 22 in ports
    if rdp and ssh:
        return "both"
    if rdp:
        return "rdp"
    if ssh:
        return "ssh"
    return "auto"


def add_found(items, actor):
    """Add the analyst-named scan results to the Systems monitor. items: [{ip, name, role, critical, group}]"""
    added, errors = [], []
    for it in items or []:
        role = str(it.get("role") or "Other").strip()[:60]
        try:
            d = monitor.add({"ip": it.get("ip"), "name": str(it.get("name") or "").strip()[:200],
                             "label": str(it.get("label") or "").strip()[:120],
                             "category": category_for(role), "role": role, "group": it.get("group") or "",
                             "check_ports": " ".join(str(p) for p in (it.get("ports") or [])[:8]),
                             "critical": bool(it.get("critical")), "notes": "added from network scan",
                             "access": _access_from_ports(it.get("ports") or [], role)}, actor)
            open_ports = [int(p) for p in (it.get("ports") or []) if str(p).isdigit()]
            monitor.record_services(d["id"], open_ports)       # the scan already knows the open services
            added.append(d)
        except ValueError as e:
            errors.append(f"{it.get('ip')}: {e}")
    with _lock:
        ips = {d["ip"] for d in added}
        for r in _job.get("found") or []:
            if r["ip"] in ips:
                r["in_monitor"] = True
    return {"added": len(added), "errors": errors}
