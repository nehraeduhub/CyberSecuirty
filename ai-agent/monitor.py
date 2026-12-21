"""Systems monitor: is every device in your list up or down right now?

The device list lives in data/monitor/devices.json (same shape as the DC-kit devices.json, so that file can be
imported as is). A background thread checks every device every `monitor_interval` seconds:
  1. ICMP ping (system `ping`, 1 s timeout), then
  2. TCP connect to the device's SSH port and 443 / 80 / 3389 / 22 (a refused connection also proves the host
     is up - only silence counts as down).
A device is reported DOWN only after 2 failed checks in a row, so one lost packet never raises an alarm.
State changes (up -> down, down -> up) are kept in data/monitor/events.jsonl for the dashboard.

This is the only part of the portal that talks to the network on its own; turn it off with
"monitor_enabled": false.
"""
import csv
import io
import ipaddress
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import config_store

CATEGORIES = ["Firewall", "Load balancer", "Router", "Switch", "Wireless", "Server", "Storage", "Management",
              "Power", "Printer", "Phone", "Camera", "Workstation", "Other", "Unknown"]
FIELDS = ("ip", "name", "role", "category", "brand", "model", "serial", "mac", "location", "notes", "group",
          "access", "ssh_user", "ssh_port", "rdp_user", "rdp_port", "check_ports", "critical")
ACCESS = ("auto", "rdp", "ssh", "both", "none")
WINDOWS_HINT = re.compile(r"windows|win ?(?:7|8|10|11|server|20\d\d)|domain controller|active directory|\bad\b|\bdc\d*\b|"
                          r"exchange|\biis\b|hyper-?v|sql server|mssql|workstation|desktop|laptop|\bpc\d*\b|"
                          r"rdp|terminal server|remote desktop|citrix|sccm|wsus|file server|print server", re.I)
USER_RDP_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.@\\ -]{0,99}$")
HOST_RE = re.compile(r"^(?=.{1,253}$)[A-Za-z0-9](?:[A-Za-z0-9-]{0,62})(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,62}))*\.?$")
USER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.@\\-]{0,63}$")
MAX_DEVICES = 5000
FAILS_FOR_DOWN = 2
HISTORY = 240                 # samples kept per device (1 h at 15 s)
TCP_PORTS = (443, 80, 22, 3389)

_lock = threading.RLock()
_state = {}                   # id -> {status, rtt_ms, since, last_check, method, fails, hist: deque}
_thread = {}


def mon_dir():
    return config_store.DATA_DIR / "monitor"


def devices_path():
    return mon_dir() / "devices.json"


def events_path():
    return mon_dir() / "events.jsonl"


def valid_host(h):
    h = str(h or "").strip()
    if not h or h.startswith("-"):
        return False
    try:
        ipaddress.ip_address(h)
        return True
    except ValueError:
        return bool(HOST_RE.match(h))


def _clean(dev):
    out = {}
    ip = str(dev.get("ip") or dev.get("host") or dev.get("address") or "").strip()
    if not valid_host(ip):
        raise ValueError(f"'{ip[:60]}' is not an IP address or host name")
    out["ip"] = ip
    for k in ("name", "role", "brand", "model", "serial", "mac", "location", "notes", "group"):
        out[k] = str(dev.get(k) or "").strip()[:200 if k != "notes" else 1000]
    cat = str(dev.get("category") or "Unknown").strip()
    out["category"] = next((c for c in CATEGORIES if c.lower() == cat.lower()), "Other" if cat else "Unknown")
    user = str(dev.get("ssh_user") or "").strip()
    if user and not USER_RE.match(user):
        raise ValueError("SSH user may contain letters, digits, _ . - @ \\ only")
    out["ssh_user"] = user
    try:
        port = int(dev.get("ssh_port") or 22)
    except (TypeError, ValueError):
        port = 22
    out["ssh_port"] = port if 1 <= port <= 65535 else 22
    ports = []
    for p in re.split(r"[,\s;]+", str(dev.get("check_ports") or "")):
        if p.isdigit() and 1 <= int(p) <= 65535 and int(p) not in ports:
            ports.append(int(p))
    out["check_ports"] = ports[:8]
    acc = str(dev.get("access") or "auto").strip().lower().replace("rdp+ssh", "both").replace("rdp + ssh", "both")
    out["access"] = acc if acc in ACCESS else "auto"
    ruser = str(dev.get("rdp_user") or "").strip()
    if ruser and not USER_RDP_RE.match(ruser):
        raise ValueError("RDP user may contain letters, digits, space, _ . - @ and DOMAIN\\user only")
    out["rdp_user"] = ruser
    try:
        rport = int(dev.get("rdp_port") or 3389)
    except (TypeError, ValueError):
        rport = 3389
    out["rdp_port"] = rport if 1 <= rport <= 65535 else 3389
    out["critical"] = str(dev.get("critical") or "").lower() in ("1", "true", "yes", "y")
    return out


def load():
    data, err = config_store.load_json(devices_path(), {"devices": [], "next_id": 1})
    if err:                              # never overwrite a file we could not read
        raise ValueError(f"cannot read the device list: {err}")
    if not isinstance(data, dict) or not isinstance(data.get("devices"), list):
        data = {"devices": [], "next_id": 1}
    return data


def _save(data):
    mon_dir().mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(mon_dir(), 0o700)
    except OSError:
        pass
    config_store.save_json(devices_path(), data)


def devices():
    return load()["devices"]


def get_device(did):
    return next((d for d in devices() if str(d.get("id")) == str(did)), None)


def add(dev, actor):
    with _lock:
        data = load()
        if len(data["devices"]) >= MAX_DEVICES:
            raise ValueError(f"at most {MAX_DEVICES} devices")
        d = _clean(dev)
        if any(x["ip"].lower() == d["ip"].lower() for x in data["devices"]):
            raise ValueError(f"{d['ip']} is already in the list")
        d["id"] = int(data.get("next_id") or 1)
        data["next_id"] = d["id"] + 1
        d["added"] = config_store.now_iso()
        data["devices"].append(d)
        _save(data)
    config_store.audit(actor, "monitor", "device_add", d["ip"], detail=d["name"])
    return d


def update(did, dev, actor):
    with _lock:
        data = load()
        for i, x in enumerate(data["devices"]):
            if str(x.get("id")) == str(did):
                d = _clean({**x, **dev})
                if any(o["ip"].lower() == d["ip"].lower() and o["id"] != x["id"] for o in data["devices"]):
                    raise ValueError(f"{d['ip']} is already in the list")
                d["id"], d["added"] = x["id"], x.get("added")
                data["devices"][i] = d
                _save(data)
                if d["ip"] != x["ip"]:
                    _state.pop(x["id"], None)
                config_store.audit(actor, "monitor", "device_update", d["ip"])
                return d
    return None


def delete(ids, actor):
    ids = {str(i) for i in ids}
    with _lock:
        data = load()
        keep = [d for d in data["devices"] if str(d.get("id")) not in ids]
        n = len(data["devices"]) - len(keep)
        data["devices"] = keep
        _save(data)
        for i in ids:
            _state.pop(int(i) if i.isdigit() else i, None)
    config_store.audit(actor, "monitor", "device_delete", f"{n} devices")
    return n


def import_rows(rows, actor):
    """rows: list of dicts (CSV or DC-kit devices.json). Existing IPs are updated, new ones added."""
    added = updated = 0
    errors = []
    with _lock:
        data = load()
        by_ip = {d["ip"].lower(): d for d in data["devices"]}
        for n, r in enumerate(rows, 1):
            if not isinstance(r, dict):
                continue
            r = {str(k or "").strip().lower().replace(" ", "_"): v for k, v in r.items()}
            r.setdefault("ip", r.get("ip_address") or r.get("address") or r.get("host"))
            r.setdefault("name", r.get("hostname") or r.get("device") or "")
            try:
                d = _clean(r)
            except ValueError as e:
                if any(v for v in r.values()):
                    errors.append(f"row {n}: {e}")
                continue
            old = by_ip.get(d["ip"].lower())
            if old:
                old.update({k: v for k, v in d.items() if (v not in ("", [], None) or k == "critical")
                            and (k not in ("access", "rdp_port", "ssh_port") or k in r)})
                updated += 1
            else:
                if len(data["devices"]) >= MAX_DEVICES:
                    errors.append(f"device limit {MAX_DEVICES} reached")
                    break
                d["id"] = int(data.get("next_id") or 1)
                data["next_id"] = d["id"] + 1
                d["added"] = config_store.now_iso()
                data["devices"].append(d)
                by_ip[d["ip"].lower()] = d
                added += 1
        _save(data)
    config_store.audit(actor, "monitor", "device_import", f"{added} added, {updated} updated")
    return {"added": added, "updated": updated, "errors": errors[:50]}


def import_text(text, actor):
    """CSV (header row: ip,name,category,...) or JSON (DC-kit devices.json, or a list of devices)."""
    text = (text or "").lstrip("\ufeff").strip()
    if not text:
        raise ValueError("empty file")
    if text[:1] in "[{":
        try:
            obj = json.loads(text)
        except ValueError:
            raise ValueError("not valid JSON") from None
        rows = obj.get("devices") if isinstance(obj, dict) else obj
        if not isinstance(rows, list):
            raise ValueError("JSON must be a list of devices or {\"devices\": [...]}")
        return import_rows(rows, actor)
    sample = text[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(text), dialect=dialect)
    if not reader.fieldnames or not any(str(f).strip().lower() in ("ip", "ip_address", "address", "host")
                                        for f in reader.fieldnames):
        # no header: one IP (and optional name) per line
        rows = []
        for line in text.splitlines():
            parts = [p.strip() for p in re.split(r"[,;\t]", line)]
            if parts and parts[0]:
                rows.append({"ip": parts[0], "name": parts[1] if len(parts) > 1 else "",
                             "category": parts[2] if len(parts) > 2 else ""})
        return import_rows(rows, actor)
    return import_rows(list(reader)[:MAX_DEVICES + 1], actor)


def export_csv():
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=("id",) + FIELDS, extrasaction="ignore")
    w.writeheader()
    for d in devices():
        row = dict(d)
        row["check_ports"] = " ".join(str(p) for p in d.get("check_ports") or [])
        w.writerow(row)
    return out.getvalue()


# ------------------------------------------------------------------ checks

_PING = shutil.which("ping")


def _ping(host, timeout=1):
    if not _PING:
        return None
    if sys.platform == "darwin":
        args = [_PING, "-c", "1", "-t", str(timeout), host]
    elif os.name == "nt":
        args = [_PING, "-n", "1", "-w", str(timeout * 1000), host]
    else:
        args = [_PING, "-c", "1", "-W", str(timeout), host]
        try:
            if ":" in host and ipaddress.ip_address(host).version == 6:
                args.insert(1, "-6")
        except ValueError:
            pass
    t0 = time.monotonic()
    try:
        r = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=timeout + 2,
                           env={"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LC_ALL": "C"})
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    m = re.search(rb"time[=<]\s*([\d.]+)\s*ms", r.stdout)
    return float(m.group(1)) if m else round((time.monotonic() - t0) * 1000, 1)


def _tcp(host, port, timeout=0.8):
    t0 = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
        return round((time.monotonic() - t0) * 1000, 1)
    except ConnectionRefusedError:      # the host answered with a reset: it is up
        return round((time.monotonic() - t0) * 1000, 1)
    except OSError:
        return None


def access_of(dev):
    """Effective remote access: 'rdp', 'ssh', 'both' or 'none'. 'auto' guesses from role, category, name and ports."""
    acc = (dev.get("access") or "auto").lower()
    if acc in ("rdp", "ssh", "both", "none"):
        return acc
    ports = set(dev.get("check_ports") or [])
    rdp_port = dev.get("rdp_port") or 3389
    ssh_port = dev.get("ssh_port") or 22
    text = " ".join(str(dev.get(k) or "") for k in ("role", "name", "model", "brand", "notes", "group"))
    rdp = rdp_port in ports or dev.get("category") == "Workstation" or bool(WINDOWS_HINT.search(text))
    ssh = ssh_port in ports or not rdp
    return "both" if rdp and ssh else ("rdp" if rdp else "ssh")


def rdp_file(dev, cfg=None):
    """A .rdp connection file (mstsc, Remmina, FreeRDP). Never contains a password; drives and printers stay
    unshared so nothing is copied to or from a possibly compromised host."""
    cfg = cfg or {}
    port = int(dev.get("rdp_port") or 3389)
    addr = dev["ip"] if port == 3389 else f"{dev['ip']}:{port}"
    lines = [f"full address:s:{addr}", "prompt for credentials:i:1", "authentication level:i:2",
             "enablecredsspsupport:i:1", "negotiate security layer:i:1", "screen mode id:i:2", "use multimon:i:0",
             "session bpp:i:32", "audiomode:i:2", "audiocapturemode:i:0", "redirectprinters:i:0",
             "redirectcomports:i:0", "redirectsmartcards:i:0", "redirectposdevices:i:0", "drivestoredirect:s:",
             f"redirectclipboard:i:{1 if cfg.get('rdp_clipboard', True) else 0}", "autoreconnection enabled:i:1",
             "connection type:i:7", "networkautodetect:i:1", "bandwidthautodetect:i:1",
             f"title:s:{(dev.get('name') or dev['ip'])[:60]}"]
    if dev.get("rdp_user"):
        lines.insert(1, f"username:s:{dev['rdp_user']}")
    return b"\xff\xfe" + ("\r\n".join(lines) + "\r\n").encode("utf-16-le")


def check(dev):
    """One check -> (up: bool, rtt_ms, method)."""
    host = dev["ip"]
    rtt = _ping(host)
    if rtt is not None:
        return True, rtt, "icmp"
    ports = list(dev.get("check_ports") or [])
    acc = access_of(dev)
    first = ((dev.get("rdp_port") or 3389,) if acc in ("rdp", "both") else ()) + \
        ((dev.get("ssh_port") or 22,) if acc in ("ssh", "both") else ())
    for p in first + TCP_PORTS:
        if p not in ports:
            ports.append(p)
    ports = ports[:6]
    with ThreadPoolExecutor(max_workers=len(ports)) as ex:      # all ports at once: a down host costs < 1 s
        for p, rtt in zip(ports, ex.map(lambda p: _tcp(host, p), ports)):
            if rtt is not None:
                return True, rtt, f"tcp/{p}"
    return False, None, "no answer"


def _event(dev, status, prev, since):
    rec = {"ts": config_store.now_iso(), "id": dev["id"], "ip": dev["ip"], "name": dev.get("name", ""),
           "category": dev.get("category", ""), "status": status, "prev": prev, "prev_since": since}
    p = events_path()
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        if p.stat().st_size > 4 * 1024 * 1024:            # keep the last ~2 MB
            lines = p.read_text(encoding="utf-8").splitlines()[-10000:]
            p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.chmod(p, 0o600)
    except OSError:
        pass


def _apply(dev, up, rtt, method):
    now = time.time()
    with _lock:
        st = _state.setdefault(dev["id"], {"status": "unknown", "since": now, "fails": 0,
                                           "hist": deque(maxlen=HISTORY), "ip": dev["ip"]})
        st["last_check"], st["method"] = now, method
        st["hist"].append(1 if up else 0)
        if up:
            st["fails"], st["rtt_ms"] = 0, rtt
            new = "up"
        else:
            st["fails"] += 1
            st["rtt_ms"] = None
            new = "down" if st["fails"] >= FAILS_FOR_DOWN else st["status"]
        if new != st["status"]:
            prev, since = st["status"], st["since"]
            st["status"], st["since"] = new, now
            if prev != "unknown" or new == "down":
                _event(dev, new, prev, since)


def check_all(max_workers=48):
    devs = devices()
    if not devs:
        return 0
    with ThreadPoolExecutor(max_workers=max(1, min(max_workers, len(devs)))) as ex:
        for dev, res in zip(devs, ex.map(check, devs)):
            _apply(dev, *res)
    live_ids = {d["id"] for d in devs}
    with _lock:
        for k in [k for k in _state if k not in live_ids]:
            _state.pop(k, None)
    return len(devs)


def status():
    """Device list with live state, plus summary counts."""
    now = time.time()
    out, summary, by_cat = [], {"up": 0, "down": 0, "unknown": 0, "total": 0}, {}
    with _lock:
        for d in devices():
            st = _state.get(d["id"]) or {}
            s = st.get("status", "unknown")
            hist = list(st.get("hist") or [])
            row = dict(d)
            row.update(remote=access_of(d), status=s, rtt_ms=st.get("rtt_ms"), method=st.get("method", ""),
                       since=st.get("since"), for_s=int(now - st["since"]) if st.get("since") else None,
                       last_check=st.get("last_check"),
                       availability=round(100 * sum(hist) / len(hist), 1) if hist else None,
                       spark=hist[-60:])
            out.append(row)
            summary[s] = summary.get(s, 0) + 1
            summary["total"] += 1
            c = by_cat.setdefault(d.get("category") or "Unknown", {"up": 0, "down": 0, "unknown": 0})
            c[s] = c.get(s, 0) + 1
    t = _thread.get("t")
    return {"devices": out, "summary": summary, "by_category": by_cat, "categories": CATEGORIES,
            "running": bool(t and t.is_alive()), "interval": _thread.get("interval"),
            "last_round": _thread.get("last_round"), "round_ms": _thread.get("round_ms"),
            "ping": bool(_PING), "now": now}


def events(limit=200):
    p = events_path()
    if not p.exists():
        return []
    try:
        lines = p.read_text(encoding="utf-8").splitlines()[-int(limit):]
    except OSError:
        return []
    out = []
    for ln in reversed(lines):
        try:
            out.append(json.loads(ln))
        except ValueError:
            pass
    return out


def start(cfg_getter):
    """Start the background checker (once)."""
    t = _thread.get("t")
    if t and t.is_alive():
        return

    def loop():
        while True:
            cfg = cfg_getter() or {}
            interval = max(5, int(cfg.get("monitor_interval") or 15))
            _thread["interval"] = interval
            t0 = time.monotonic()
            if cfg.get("monitor_enabled", True):
                try:
                    check_all()
                    _thread["last_round"] = time.time()
                    _thread["round_ms"] = int((time.monotonic() - t0) * 1000)
                except Exception:  # noqa: BLE001 - the monitor never dies
                    pass
            time.sleep(max(1.0, interval - (time.monotonic() - t0)))

    t = threading.Thread(target=loop, daemon=True, name="systems-monitor")
    _thread["t"] = t
    t.start()
