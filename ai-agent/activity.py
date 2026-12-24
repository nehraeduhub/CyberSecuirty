"""Endpoint Activity: what was installed, downloaded, uninstalled, used and connected to - in plain words.

Two sources:
  * collections made by the forensic collector (collector/TG-Collect.ps1, .exe, .msi): the .zip is imported,
    extracted safely, every section is parsed (system, domain, network and traffic route, software, install
    history, downloads, programs run, USB, browser history from the SQLite databases, persistence), and its
    .evtx files become an EVTX forensic case that is also indexed into the hunting store;
  * logs already imported into the hunting store (Security / System / Application / Sysmon / Defender /
    BITS / DNS / firewall / proxy events), summarised per computer.

Everything is offline. Trusted networks (Trusted Networks page) are never flagged.
"""
import json
import re
import secrets
import shutil
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

import config_store

MAX_UPLOAD = 16 * 1024 ** 3
LIMIT = 3000                     # rows kept per list in a summary
REMOTE_TOOLS = re.compile(r"anydesk|teamviewer|rustdesk|ultravnc|tightvnc|realvnc|vnc server|splashtop|screenconnect|"
                          r"connectwise|logmein|remote utilities|ammyy|supremo|atera|meshagent|action1|ngrok|radmin|"
                          r"dameware|zoho assist|getscreen", re.I)
HACK_TOOLS = re.compile(r"mimikatz|rubeus|sharphound|bloodhound|lazagne|procdump|psexec|paexec|nmap|masscan|advanced ip scanner|"
                        r"angry ip|netscan|cobalt|metasploit|sliver|chisel|plink|rclone|megasync|mega\.nz|winscp|filezilla|"
                        r"7-?zip|winrar|nirsoft|processhacker|system informer|wireshark|tor browser|cain|hashcat|john", re.I)
EXEC_EXT = re.compile(r"\.(exe|msi|dll|scr|bat|cmd|ps1|vbs|js|jse|hta|lnk|iso|img|zip|rar|7z|jar|docm|xlsm)$", re.I)
WEBKIT_EPOCH = datetime(1601, 1, 1, tzinfo=timezone.utc)
_lock = threading.RLock()
_jobs = {}


# ------------------------------------------------------------------ storage
def _root():
    d = config_store.DATA_DIR / "collections"
    d.mkdir(parents=True, exist_ok=True)
    try:
        d.chmod(0o700)
    except OSError:
        pass
    return d


def _dir(cid):
    if not re.fullmatch(r"[0-9a-f]{12}", str(cid or "")):
        raise ValueError("bad collection id")
    return _root() / cid


def _meta(cid):
    try:
        return json.loads((_dir(cid) / "meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _save_meta(cid, m):
    p = _dir(cid) / "meta.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(m, default=str), encoding="utf-8")
    tmp.replace(p)


def list_collections():
    out = []
    for d in sorted(_root().iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        m = _meta(d.name) if d.is_dir() and re.fullmatch(r"[0-9a-f]{12}", d.name) else None
        if m:
            if m.get("status") == "running" and d.name in _jobs:
                m.update(_jobs[d.name])
            out.append(m)
    return out


def get(cid):
    m = _meta(cid)
    if not m:
        return None
    try:
        m["summary"] = json.loads((_dir(cid) / "summary.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        m["summary"] = None
    if cid in _jobs:
        m.update(_jobs[cid])
    return m


def delete(cid, actor=""):
    m = _meta(cid)
    if not m:
        raise ValueError("no such collection")
    shutil.rmtree(_dir(cid), ignore_errors=True)
    config_store.audit(actor, "activity", "delete", m.get("host") or cid, None, None)


# ------------------------------------------------------------------ import
def receive(stream, length, name, actor, cfg):
    """Stream an uploaded collection .zip to disk and start the background import."""
    if length > MAX_UPLOAD:
        raise ValueError("the collection is larger than 16 GB")
    cid = secrets.token_hex(6)
    d = _dir(cid)
    d.mkdir(mode=0o700)
    zp = d / "collection.zip"
    import hashlib
    sha = hashlib.sha256()
    left = length
    with open(zp, "wb") as fh:
        while left > 0:
            chunk = stream.read(min(1 << 20, left))
            if not chunk:
                break
            fh.write(chunk)
            sha.update(chunk)
            left -= len(chunk)
    if left:
        shutil.rmtree(d, ignore_errors=True)
        raise ValueError("the upload was cut off")
    with open(zp, "rb") as fh:
        if fh.read(2) != b"PK":
            shutil.rmtree(d, ignore_errors=True)
            raise ValueError("this is not a .zip collection (made by TG-Collect)")
    zp.chmod(0o400)
    replaced = _drop_duplicates(sha.hexdigest(), cid, actor)
    m = {"id": cid, "name": name, "bytes": length, "sha256": sha.hexdigest(), "uploaded": config_store.now_iso(),
         "actor": actor, "status": "running", "host": "", "error": ""}
    _save_meta(cid, m)
    _jobs[cid] = {"status": "running", "stage": "extracting"}
    threading.Thread(target=_import, args=(cid, actor, cfg), daemon=True, name=f"collection-{cid}").start()
    config_store.audit(actor, "activity", "import", name, None, {"bytes": length, "sha256": m["sha256"]})
    return dict(m, replaced=replaced)


def _drop_duplicates(sha, keep, actor):
    """Remove earlier imports of the same .zip (same SHA-256) and their EVTX cases: the new upload overwrites them."""
    n = 0
    for old in list_collections():
        if old["id"] != keep and old.get("sha256") == sha and old.get("status") != "running":
            if old.get("evtx_case"):
                try:
                    import hunt_api
                    hunt_api.delete_case(old["evtx_case"], actor)
                except Exception:  # noqa: BLE001
                    pass
            shutil.rmtree(_dir(old["id"]), ignore_errors=True)
            config_store.audit(actor, "activity", "replace", old.get("host") or old["id"], None, {"sha256": sha})
            n += 1
    return n


def safe_extract(zpath, dest, max_total=64 * 1024 ** 3, max_members=200_000, max_ratio=400):
    """Extract keeping the folder layout. Refuses absolute paths, '..', drive letters, links, encrypted members and
    zip bombs. Windows PowerShell 5.1 writes '\\' in member names: they are treated as folders."""
    import stat
    import zipfile
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    errors, total = [], 0
    with zipfile.ZipFile(zpath) as zf:
        infos = zf.infolist()
        if len(infos) > max_members:
            errors.append(f"{len(infos)} members - only the first {max_members} are read")
            infos = infos[:max_members]
        for info in infos:
            name = info.filename.replace("\\", "/")
            parts = [p for p in name.split("/") if p not in ("", ".")]
            if info.is_dir() or name.endswith("/") or not parts:
                continue
            if name.startswith("/") or ".." in parts or re.match(r"^[A-Za-z]:", parts[0]):
                errors.append(f"{info.filename}: unsafe path skipped")
                continue
            if stat.S_ISLNK(info.external_attr >> 16) or info.flag_bits & 0x1:
                errors.append(f"{info.filename}: link or encrypted member skipped")
                continue
            if info.file_size > 50 * 1024 ** 2 and info.compress_size and info.file_size / info.compress_size > max_ratio:
                errors.append(f"{info.filename}: refused (compression ratio over {max_ratio}:1)")
                continue
            target = dest.joinpath(*[re.sub(r'[<>:"|?*\x00-\x1f]', "_", p)[:200] for p in parts])
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                with zf.open(info) as src, open(target, "wb") as dst:
                    while True:
                        chunk = src.read(1 << 20)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > max_total:
                            raise ValueError("the collection expands to more than the allowed size")
                        dst.write(chunk)
            except ValueError:
                target.unlink(missing_ok=True)
                errors.append("size limit reached - extraction stopped")
                break
            except (zipfile.BadZipFile, OSError, NotImplementedError, EOFError) as e:
                target.unlink(missing_ok=True)
                errors.append(f"{info.filename}: {str(e)[:150]}")
    return errors


def _import(cid, actor, cfg):
    d = _dir(cid)
    m = _meta(cid)
    try:
        x = d / "x"
        errs = safe_extract(d / "collection.zip", x)
        root = _collection_root(x)
        if not root:
            raise ValueError("no manifest.json found: this zip was not made by the TG forensic collector")
        _jobs[cid]["stage"] = "reading artefacts"
        summary = parse_collection(root)
        summary["extract_errors"] = errs[:20]
        (d / "summary.json").write_text(json.dumps(summary, default=str), encoding="utf-8")
        m.update(host=summary["overview"].get("hostname") or "", case_ref=summary["overview"].get("case_ref") or "",
                 collected=summary["overview"].get("collected_utc") or "", counts=summary["counts"],
                 flags=len(summary["flags"]))
        evtx = sorted((root / "eventlogs").glob("*.evtx")) if (root / "eventlogs").is_dir() else []
        if evtx and cfg.get("collection_evtx_case", True):
            _jobs[cid]["stage"] = f"EVTX forensic case + hunting index ({len(evtx)} logs)"
            import hunt_api
            try:
                case = hunt_api.run_case([(p, f"{m['host'] or 'host'}-{p.name}") for p in evtx],
                                         f"Collection {m['host'] or cid} {m.get('collected', '')[:10]}", actor, cfg,
                                         index=True, move=False)
                m["evtx_case"] = (case or {}).get("id")
            except Exception as e:  # noqa: BLE001 - the summary is still useful without it
                m["evtx_error"] = str(e)[:300]
        m["status"] = "done"
    except Exception as e:  # noqa: BLE001
        m.update(status="error", error=str(e)[:500])
    finally:
        m["finished"] = config_store.now_iso()
        _save_meta(cid, m)
        _jobs.pop(cid, None)


def _collection_root(x):
    for p in [x] + sorted(q for q in x.rglob("manifest.json"))[:5]:
        p = p if p.is_dir() else p.parent
        if (p / "manifest.json").exists():
            return p
    return None


# ------------------------------------------------------------------ parsing helpers
def _j(root, rel, default=None):
    p = root / rel
    if not p.exists():
        return default
    try:
        v = json.loads(p.read_text(encoding="utf-8-sig", errors="replace") or "null")
    except ValueError:
        return default
    return _fix_dates(v) if v is not None else default


_MSDATE = re.compile(r"^/Date\((-?\d+)\)/$")


def _fix_dates(v):
    if isinstance(v, dict):
        return {k: _fix_dates(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_fix_dates(x) for x in v]
    if isinstance(v, str):
        mm = _MSDATE.match(v)
        if mm:
            return datetime.fromtimestamp(int(mm.group(1)) / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return v


def _list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def _t(root, rel):
    p = root / rel
    try:
        return p.read_text(encoding="utf-8-sig", errors="replace") if p.exists() else ""
    except OSError:
        return ""


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ") if dt else None


def _webkit(us):
    try:
        us = int(us or 0)
        return _iso(WEBKIT_EPOCH + timedelta(microseconds=us)) if us > 0 else None
    except (ValueError, OverflowError):
        return None


def _unix_us(us):
    try:
        us = int(us or 0)
        return _iso(datetime.fromtimestamp(us / 1e6, timezone.utc)) if us > 0 else None
    except (ValueError, OverflowError, OSError):
        return None


def _regdate(s):
    s = str(s or "")
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}" if re.fullmatch(r"(19|20)\d{6}", s) else (s or None)


def _host_of(url):
    mm = re.match(r"^[a-z][a-z0-9+.-]*://([^/:?#]+)", str(url or ""), re.I)
    return mm.group(1).lower() if mm else ""


def _sqlite_rows(path, sql, limit=LIMIT):
    """Rows from a copied browser database (opened from a private copy, never in place)."""
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="tgdb-"))
    try:
        dst = tmp / path.name
        shutil.copyfile(path, dst)
        wal = path.with_name(path.name + "-wal")
        if wal.exists():
            shutil.copyfile(wal, tmp / wal.name)
        conn = sqlite3.connect(str(dst), timeout=5)
        try:
            return [dict(zip([c[0] for c in cur.description], r)) for cur in [conn.execute(sql + f" LIMIT {int(limit)}")]
                    for r in cur.fetchall()]
        finally:
            conn.close()
    except (sqlite3.DatabaseError, OSError):
        return []
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def browser_history(root):
    """-> (visits, downloads) from the Chromium History and Firefox places databases in browsers/."""
    visits, downloads = [], []
    base = root / "browsers"
    if not base.is_dir():
        return visits, downloads
    for hist in base.rglob("History"):
        parts = hist.relative_to(base).parts            # user / browser / profile / History
        user, browser = (parts + ("", ""))[:2]
        for r in _sqlite_rows(hist, "SELECT url, title, visit_count, last_visit_time FROM urls ORDER BY last_visit_time DESC"):
            visits.append({"time": _webkit(r["last_visit_time"]), "user": user, "browser": browser, "url": r["url"],
                           "title": r["title"] or "", "visits": r["visit_count"], "site": _host_of(r["url"])})
        for r in _sqlite_rows(hist, "SELECT d.id, d.target_path, d.start_time, d.total_bytes, d.tab_url, d.referrer, d.mime_type, "
                                    "d.danger_type, (SELECT url FROM downloads_url_chains c WHERE c.id=d.id ORDER BY chain_index DESC LIMIT 1) AS src "
                                    "FROM downloads d ORDER BY d.start_time DESC"):
            downloads.append({"time": _webkit(r["start_time"]), "user": user, "via": browser, "file": r["target_path"] or "",
                              "url": r["src"] or r["tab_url"] or "", "referrer": r["referrer"] or "", "bytes": r["total_bytes"],
                              "type": r["mime_type"] or "", "danger": r["danger_type"]})
    for pl in base.rglob("places.sqlite"):
        parts = pl.relative_to(base).parts
        user = parts[0] if parts else ""
        for r in _sqlite_rows(pl, "SELECT url, title, visit_count, last_visit_date FROM moz_places WHERE last_visit_date IS NOT NULL "
                                  "ORDER BY last_visit_date DESC"):
            visits.append({"time": _unix_us(r["last_visit_date"]), "user": user, "browser": "Firefox", "url": r["url"],
                           "title": r["title"] or "", "visits": r["visit_count"], "site": _host_of(r["url"])})
        for r in _sqlite_rows(pl, "SELECT p.url, a.content, a.dateAdded FROM moz_annos a JOIN moz_places p ON p.id=a.place_id "
                                  "JOIN moz_anno_attributes n ON n.id=a.anno_attribute_id WHERE n.name='downloads/destinationFileURI' "
                                  "ORDER BY a.dateAdded DESC"):
            downloads.append({"time": _unix_us(r["dateAdded"]), "user": user, "via": "Firefox",
                              "file": re.sub(r"^file:///", "", str(r["content"] or "")), "url": r["url"], "referrer": "", "bytes": None,
                              "type": "", "danger": None})
    visits.sort(key=lambda v: v["time"] or "", reverse=True)
    downloads.sort(key=lambda v: v["time"] or "", reverse=True)
    return visits[:LIMIT * 3], downloads[:LIMIT]


def parse_traceroute(text):
    """'tracert -d' output -> [{target, hops: [{n, ip, ms}]}]"""
    out = []
    parts = re.split(r"=+ tracert (\S+) =+", text or "")
    for i in range(1, len(parts) - 1, 2):
        hops = []
        for line in parts[i + 1].splitlines():
            mm = re.match(r"\s*(\d+)\s+(.*?)\s+(\d{1,3}(?:\.\d{1,3}){3}|[0-9a-f:]{3,})\s*$", line, re.I)
            if mm:
                ms = [int(x) for x in re.findall(r"(\d+) ms", mm.group(2))]
                hops.append({"n": int(mm.group(1)), "ip": mm.group(3), "ms": min(ms) if ms else None})
            elif re.match(r"\s*(\d+)\s+(\*\s+){2,}", line):
                hops.append({"n": int(line.split()[0]), "ip": "*", "ms": None})
        out.append({"target": parts[i], "hops": hops})
    return out


def _trust():
    try:
        import trust
        return trust.Inventory.load()
    except Exception:  # noqa: BLE001
        return None


def _nets(*cidrs):
    import ipaddress
    return [ipaddress.ip_network(c) for c in cidrs]


_PRIVATE = _nets("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10", "fc00::/7")


def _ip_class(inv, ip):
    ip = str(ip or "").strip("[]")
    if not ip or ip in ("0.0.0.0", "::", "*") or ip.startswith(("127.", "::1", "fe80", "169.254")):
        return "local"
    try:
        import ipaddress
        a = ipaddress.ip_address(ip)
    except ValueError:
        return "local"
    if inv:
        c = inv.classify(ip)
        if c.get("trusted_context"):
            return "trusted"
        if c.get("category") == "suspicious_indicator":
            return "suspicious"
    return "private" if (a.is_multicast or any(a in n for n in _PRIVATE if n.version == a.version)) else "external"


# ------------------------------------------------------------------ collection -> summary
def parse_collection(root):
    man = _j(root, "manifest.json", {}) or {}
    si = _j(root, "system/systeminfo.json", {}) or {}
    si = si[0] if isinstance(si, list) and si else si
    dom = _j(root, "system/domain.json", {}) or {}
    dom = dom[0] if isinstance(dom, list) and dom else dom
    inv = _trust()
    flags = []

    def flag(sev, area, text):
        flags.append({"severity": sev, "area": area, "text": text})

    # --- software
    installed = []
    for s in _list(_j(root, "software/installed.json", [])):
        if not isinstance(s, dict) or not s.get("name"):
            continue
        row = {"name": s.get("name"), "version": s.get("version") or "", "publisher": s.get("publisher") or "",
               "installed": _regdate(s.get("install_date")), "scope": s.get("scope") or "", "location": s.get("location") or ""}
        tag = "remote access tool" if REMOTE_TOOLS.search(row["name"]) else "dual-use / attacker tool" if HACK_TOOLS.search(row["name"]) else ""
        if tag:
            row["tag"] = tag
            flag("high" if tag == "remote access tool" else "medium", "Installed", f"{row['name']} ({tag}) installed {row['installed'] or ''}".strip())
        installed.append(row)
    installed.sort(key=lambda r: r["installed"] or "", reverse=True)
    history = []
    for e in _list(_j(root, "software/install_history.json", [])) + _list(_j(root, "software/service_installs.json", [])):
        if isinstance(e, dict):
            prod = re.search(r"Product: ([^-–]+?)(?: -- | – |\s+-+\s+|$)", e.get("message") or "")
            name = (prod.group(1).strip() if prod else "") or re.sub(r"^.*?Service Name:\s*", "", e.get("message") or "")[:120]
            history.append({"time": e.get("time"), "action": e.get("action"), "name": name, "user": e.get("user") or "",
                            "detail": (e.get("message") or "")[:400]})
            if e.get("action") == "service installed" and REMOTE_TOOLS.search(e.get("message") or ""):
                flag("high", "Installed", f"Remote access service installed: {name}")
    history.sort(key=lambda r: r["time"] or "", reverse=True)
    uninstalled = [h for h in history if h["action"] in ("uninstalled", "update removed")]

    # --- downloads
    visits, bdl = browser_history(root)
    downloads = []
    for d in _list(_j(root, "activity/downloads.json", [])):
        if isinstance(d, dict):
            downloads.append({"time": d.get("created"), "user": d.get("user"), "via": "file on disk", "file": d.get("file"),
                              "url": d.get("url") or "", "referrer": d.get("referrer") or "", "bytes": d.get("bytes"),
                              "zone": {"3": "Internet", "2": "Trusted sites", "1": "Intranet", "4": "Restricted"}.get(str(d.get("zone") or ""), ""),
                              "sha256": d.get("sha256") or ""})
    downloads += bdl
    for d in downloads:
        f = str(d.get("file") or "")
        if EXEC_EXT.search(f):
            d["tag"] = "executable / archive"
        if REMOTE_TOOLS.search(f) or HACK_TOOLS.search(f + " " + str(d.get("url"))):
            d["tag"] = "tool"
            flag("high", "Downloaded", f"{Path(f.replace(chr(92), '/')).name} from {_host_of(d.get('url')) or 'unknown source'}")
    downloads.sort(key=lambda r: r.get("time") or "", reverse=True)

    # --- used / executed
    used = []
    for p in _list(_j(root, "activity/prefetch.json", [])):
        if isinstance(p, dict):
            used.append({"time": p.get("last_run"), "program": p.get("program"), "evidence": "Prefetch", "first": p.get("first_run"), "count": None, "user": ""})
    for u in _list(_j(root, "activity/userassist.json", [])):
        if isinstance(u, dict) and u.get("program"):
            used.append({"time": u.get("last_run"), "program": u.get("program"), "evidence": "UserAssist", "count": u.get("run_count"), "user": u.get("sid") or ""})
    for b in _list(_j(root, "activity/bam.json", [])):
        if isinstance(b, dict):
            used.append({"time": b.get("last_run"), "program": b.get("program"), "evidence": "BAM", "count": None, "user": b.get("sid") or ""})
    for u in used:
        if REMOTE_TOOLS.search(str(u["program"])) or HACK_TOOLS.search(str(u["program"])):
            u["tag"] = "tool"
    used.sort(key=lambda r: r["time"] or "", reverse=True)
    for u in used:
        if u.get("tag") == "tool":
            flag("high", "Used", f"{Path(str(u['program']).replace(chr(92), '/')).name} was run ({u['evidence']}, {u['time'] or 'time unknown'})")
            break
    recent = [r for r in _list(_j(root, "activity/recent_files.json", [])) if isinstance(r, dict)]
    recent.sort(key=lambda r: r.get("opened") or "", reverse=True)
    procs = [p for p in _list(_j(root, "activity/processes.json", [])) if isinstance(p, dict)]
    ps_hist = {}
    for f in (root / "activity").glob("powershell_history_*.txt") if (root / "activity").is_dir() else []:
        lines = _t(root, f"activity/{f.name}").splitlines()
        ps_hist[f.stem.replace("powershell_history_", "")] = lines[-300:]
        bad = [ln for ln in lines if re.search(r"-enc|downloadstring|iex|invoke-webrequest|bitsadmin|certutil.+-urlcache|mimikatz|"
                                               r"set-mppreference|add-mppreference|vssadmin|wevtutil cl|net user .+ /add", ln, re.I)]
        if bad:
            flag("high", "Used", f"Suspicious PowerShell commands by {f.stem.replace('powershell_history_', '')}: {bad[-1][:140]}")

    # --- network
    conns = []
    for c in _list(_j(root, "network/connections.json", [])):
        if isinstance(c, dict):
            cls = _ip_class(inv, c.get("remote_ip"))
            row = {"proto": c.get("proto"), "local": c.get("local"), "remote": c.get("remote"), "state": c.get("state"),
                   "process": c.get("process"), "path": c.get("path"), "pid": c.get("pid"), "class": cls, "since": c.get("created")}
            conns.append(row)
    ext = [c for c in conns if c["class"] in ("external", "suspicious") and c["state"] in ("Established", "SynSent", "CloseWait")]
    for c in ext:
        if REMOTE_TOOLS.search(str(c["process"])) or c["class"] == "suspicious":
            flag("high", "Network", f"{c['process']} connected to {c['remote']} ({c['class']})")
    conns.sort(key=lambda c: {"suspicious": 0, "external": 1, "private": 2, "trusted": 3}.get(c["class"], 4))
    ifaces = [i for i in _list(_j(root, "network/interfaces.json", [])) if isinstance(i, dict)]
    routes = [r for r in _list(_j(root, "network/routes.json", [])) if isinstance(r, dict)]
    default_routes = [r for r in routes if r.get("destination") in ("0.0.0.0/0", "::/0")]
    trace = parse_traceroute(_t(root, "network/traceroute.txt"))
    dns = [d for d in _list(_j(root, "network/dns_cache.json", [])) if isinstance(d, dict)]
    proxy = _j(root, "network/proxy_user.json", {}) or {}
    proxy = proxy[0] if isinstance(proxy, list) and proxy else proxy
    vpn = [v for v in _list(_j(root, "network/vpn.json", [])) if isinstance(v, dict)]
    if len(default_routes) > 1:
        flag("medium", "Network", f"{len(default_routes)} default routes: traffic can leave by more than one path "
                                  f"({', '.join(sorted({str(r.get('next_hop')) for r in default_routes}))})")
    if proxy.get("proxy_enable") and proxy.get("proxy_server"):
        flag("info", "Network", f"User proxy set: {proxy.get('proxy_server')}")
    hosts_extra = [ln for ln in _t(root, "network/hosts.txt").splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if hosts_extra:
        flag("medium", "Network", f"hosts file has {len(hosts_extra)} entr{'y' if len(hosts_extra) == 1 else 'ies'}: {hosts_extra[0][:100]}")

    # --- persistence, usb, security
    autoruns = [a for a in _list(_j(root, "software/autoruns.json", [])) if isinstance(a, dict)]
    for a in autoruns:
        cmd = str(a.get("command") or "")
        if re.search(r"\\(temp|appdata\\local\\temp|users\\public|programdata)\\|powershell.+-(enc|w hidden)|mshta|rundll32 .+,|regsvr32 /s /i", cmd, re.I) or REMOTE_TOOLS.search(cmd):
            a["tag"] = "suspicious"
            flag("high", "Persistence", f"Autorun {a.get('name')}: {cmd[:140]}")
    tasks = [t for t in _list(_j(root, "software/scheduled_tasks.json", [])) if isinstance(t, dict) and not str(t.get("path") or "").startswith("\\Microsoft\\")]
    usb = [u for u in _list(_j(root, "activity/usb_devices.json", [])) if isinstance(u, dict)]
    usb_ev = [u for u in _list(_j(root, "activity/usb_events.json", [])) if isinstance(u, dict)]
    defender = _j(root, "system/defender_status.json", {}) or {}
    defender = defender[0] if isinstance(defender, list) and defender else defender
    det = [d for d in _list(_j(root, "system/defender_detections.json", [])) if isinstance(d, dict)]
    excl = _j(root, "system/defender_exclusions.json", {}) or {}
    excl = excl[0] if isinstance(excl, list) and excl else excl
    if defender and defender.get("RealTimeProtectionEnabled") is False:
        flag("high", "Security", "Microsoft Defender real-time protection is OFF")
    for k in ("ExclusionPath", "ExclusionProcess", "ExclusionExtension"):
        if excl.get(k):
            flag("medium", "Security", f"Defender {k}: {', '.join(map(str, _list(excl.get(k))))[:160]}")
    if det:
        flag("high", "Security", f"{len(det)} Defender detection(s), latest {max(str(d.get('time') or '') for d in det)}")
    admins = [g for g in _list(_j(root, "system/privileged_groups.json", [])) if isinstance(g, dict)]
    users = [u for u in _list(_j(root, "system/local_users.json", [])) if isinstance(u, dict)]
    recycle = [r for r in _list(_j(root, "activity/recycle_bin.json", [])) if isinstance(r, dict)]
    evtx = [e for e in _list(_j(root, "eventlogs/index.json", [])) if isinstance(e, dict)]
    # domain contact: membership is not contact (NETLOGON 5719 = no domain controller answered at that boot)
    netlogon = [e for e in _list(_j(root, "system/netlogon_events.json", [])) if isinstance(e, dict)]
    n5719 = [e for e in netlogon if str(e.get("event_id")) == "5719"]
    by_month = {}
    for e in n5719:
        m = str(e.get("time") or "")[:7]
        if m:
            by_month[m] = by_month.get(m, 0) + 1
    nprof = [x for x in _list(_j(root, "network/network_profiles.json", [])) if isinstance(x, dict)]
    sids = [x for x in _list(_j(root, "system/profile_sids.json", [])) if isinstance(x, dict)]
    sc = _t(root, "system/secure_channel.txt")
    contact = {"netlogon": netlogon[:LIMIT], "n5719": len(n5719), "by_month": dict(sorted(by_month.items())),
               "first_5719": min((e.get("time") or "" for e in n5719), default=""), "last_5719": max((e.get("time") or "" for e in n5719), default=""),
               "network_profiles": nprof, "profile_sids": sids, "secure_channel": sc.strip()[:2000],
               "secure_channel_ok": bool(re.search(r"NERR_Success|completed successfully", sc, re.I)) if sc else None}
    if n5719:
        flag("info", "Domain", f"{len(n5719)} NETLOGON 5719 events ({contact['first_5719'][:10]} to {contact['last_5719'][:10]}): "
                               "at those boots no domain controller answered (off the domain network, or the link was not ready)")
    if sc and contact["secure_channel_ok"] is False and dom.get("part_of_domain"):
        flag("medium", "Domain", "The domain secure channel test failed (nltest /sc_verify)")
    other_nets = [x for x in nprof if x.get("category") != "Domain" and x.get("type") in ("Wireless", "Mobile broadband", "VPN")]
    if dom.get("part_of_domain") and other_nets:
        flag("medium", "Network", f"This domain PC has joined {len(other_nets)} non-domain network(s) "
                                  f"({', '.join(str(x.get('name')) for x in other_nets[:4])}): a second internet path bypasses the "
                                  "perimeter. Check the first / last connected dates against the attack dates.")
    if not man.get("admin", True):
        flag("info", "Collection", "Collected without administrator rights: Security log, hives and some files are missing")

    overview = {"hostname": man.get("hostname") or si.get("hostname"), "case_ref": man.get("case_ref"), "examiner": man.get("examiner"),
                "collected_utc": man.get("started_utc"), "finished_utc": man.get("finished_utc"), "collector": man.get("version"),
                "admin": man.get("admin"), "os": si.get("os"), "os_version": si.get("version"), "build": si.get("build"),
                "installed_os": si.get("install_date"), "last_boot": si.get("last_boot"), "timezone": si.get("timezone"),
                "utc_offset": si.get("utc_offset"), "model": " ".join(x for x in (si.get("manufacturer"), si.get("model")) if x),
                "serial": si.get("serial"), "logged_on_user": si.get("logged_on_user"),
                "domain_state": dom.get("state") or ("Domain joined" if dom.get("part_of_domain") else "Workgroup (not in a domain)" if dom else "unknown"),
                "domain": dom.get("domain") if dom.get("part_of_domain") else "", "workgroup": dom.get("workgroup") or "",
                "domain_role": dom.get("role"), "azure_ad": dom.get("azure_ad_joined"), "logon_server": dom.get("logon_server"),
                "domain_controller": (dom.get("domain_controller") or "")[:600], "files": len(_list(man.get("files"))),
                "collection_errors": [e.get("step") for e in _list(man.get("errors")) if isinstance(e, dict)][:30]}
    timeline = []
    for r in installed:
        if r["installed"]:
            timeline.append({"time": r["installed"], "kind": "installed", "text": f"{r['name']} {r['version']}".strip(), "tag": r.get("tag", "")})
    for h in history:
        timeline.append({"time": h["time"], "kind": h["action"], "text": h["name"], "tag": ""})
    for d in downloads[:500]:
        timeline.append({"time": d.get("time"), "kind": "downloaded", "text": f"{Path(str(d.get('file') or '').replace(chr(92), '/')).name} ← {_host_of(d.get('url')) or d.get('via')}", "tag": d.get("tag", "")})
    for u in used[:800]:
        timeline.append({"time": u["time"], "kind": "used", "text": f"{Path(str(u['program']).replace(chr(92), '/')).name} ({u['evidence']})", "tag": u.get("tag", "")})
    for u in usb_ev[:200]:
        timeline.append({"time": u.get("time"), "kind": "usb", "text": (u.get("message") or "")[:160], "tag": ""})
    for e in n5719[:300]:
        timeline.append({"time": e.get("time"), "kind": "domain", "text": "NETLOGON 5719: no domain controller answered", "tag": ""})
    for x in nprof:
        if x.get("first_connected"):
            timeline.append({"time": x["first_connected"], "kind": "network", "text": f"First joined network '{x.get('name')}' "
                             f"({x.get('type') or '?'}, {x.get('category') or '?'})", "tag": ""})
    for r in recycle[:200]:
        timeline.append({"time": r.get("deleted"), "kind": "deleted", "text": str(r.get("original") or ""), "tag": ""})
    timeline = sorted((t for t in timeline if t["time"]), key=lambda t: t["time"], reverse=True)[:LIMIT]
    sites = {}
    for v in visits:
        s = sites.setdefault(v["site"] or "(other)", {"site": v["site"] or "(other)", "visits": 0, "last": None, "pages": 0})
        s["visits"] += int(v.get("visits") or 1)
        s["pages"] += 1
        s["last"] = max(s["last"] or "", v["time"] or "") or None
    sev = {"high": 0, "medium": 1, "info": 2}
    flags.sort(key=lambda f: sev.get(f["severity"], 3))
    counts = {"installed": len(installed), "install_events": len(history), "uninstalled": len(uninstalled), "downloads": len(downloads),
              "used": len(used), "connections": len(conns), "external_connections": len(ext), "browser_visits": len(visits),
              "usb": len(usb), "autoruns": len(autoruns), "event_logs": len(evtx)}
    return {"overview": overview, "flags": flags[:200], "counts": counts, "timeline": timeline,
            "installed": installed[:LIMIT], "install_history": history[:LIMIT], "uninstalled": uninstalled[:LIMIT],
            "downloads": downloads[:LIMIT], "used": used[:LIMIT], "recent_files": recent[:LIMIT], "processes": procs[:LIMIT],
            "powershell_history": ps_hist,
            "network": {"interfaces": ifaces, "default_routes": default_routes, "routes": routes[:500], "traceroute": trace,
                        "connections": conns[:LIMIT], "dns_cache": dns[:LIMIT], "proxy": proxy, "vpn": vpn, "hosts": hosts_extra[:200]},
            "browser": {"visits": visits[:LIMIT], "sites": sorted(sites.values(), key=lambda s: -s["visits"])[:300]},
            "usb": {"devices": usb, "events": usb_ev[:500]}, "persistence": {"autoruns": autoruns, "tasks": tasks[:500]},
            "security": {"defender": defender, "detections": det, "exclusions": excl, "privileged": admins, "users": users},
            "recycle_bin": recycle[:LIMIT], "event_logs": evtx, "domain_contact": contact}


# ------------------------------------------------------------------ imported logs -> activity
def from_store(host="", days=0, limit=200):
    """Simplified activity from the logs already imported into the hunting store."""
    import hunt
    if not hunt.db_path().exists():
        return {"hosts": [], "sections": {}, "empty": True}
    conn = hunt.connect()
    try:
        where, params = [], []
        if host:
            where.append("(host = ? COLLATE NOCASE OR device = ? COLLATE NOCASE)")
            params += [host, host]
        if days:
            where.append("ts >= ?")
            params.append((datetime.now(timezone.utc) - timedelta(days=int(days))).strftime("%Y-%m-%d %H:%M:%S"))
        base = (" AND " + " AND ".join(where)) if where else ""

        def q(sql, extra=()):
            try:
                return [dict(r) for r in conn.execute(sql.replace("{W}", base), list(extra) + params)]
            except sqlite3.OperationalError:
                return []
        L = int(limit)
        sec = {
            "installed": q("SELECT ts, host, user, event_id, vendor, service, command, message FROM events WHERE "
                           "((event_id IN ('11707','1033') AND vendor LIKE '%MsiInstaller%') OR event_id IN ('7045','4697','4698','106')){W} "
                           f"ORDER BY ts DESC LIMIT {L}"),
            "uninstalled": q("SELECT ts, host, user, event_id, vendor, message FROM events WHERE event_id IN ('11724','1034') "
                             f"AND vendor LIKE '%MsiInstaller%'{{W}} ORDER BY ts DESC LIMIT {L}"),
            "downloaded": q("SELECT ts, host, user, event_id, vendor, url, file_path, process, message FROM events WHERE "
                            "((event_id IN ('11','15') AND vendor LIKE '%Sysmon%' AND (file_path LIKE '%\\Downloads\\%' OR file_path LIKE '%Zone.Identifier%')) "
                            "OR (event_id IN ('59','60') AND vendor LIKE '%Bits%') "
                            "OR (url != '' AND (url LIKE '%.exe' OR url LIKE '%.msi' OR url LIKE '%.zip' OR url LIKE '%.ps1' OR url LIKE '%.dll' "
                            "OR url LIKE '%.iso' OR url LIKE '%.rar' OR url LIKE '%.7z' OR url LIKE '%.bat' OR url LIKE '%.hta'))){W} "
                            f"ORDER BY ts DESC LIMIT {L}"),
            "used": q("SELECT process, host, COUNT(*) AS runs, MIN(ts) AS first, MAX(ts) AS last, MAX(user) AS user, MAX(command) AS example FROM events "
                      "WHERE ((event_id = '4688') OR (event_id = '1' AND vendor LIKE '%Sysmon%')) AND process != ''{W} "
                      f"GROUP BY process, host ORDER BY last DESC LIMIT {L}"),
            "powershell": q("SELECT ts, host, user, command FROM events WHERE event_id = '4104' AND command != ''{W} "
                            f"ORDER BY ts DESC LIMIT {L}"),
            "network": q("SELECT dst_ip, dst_port, MAX(process) AS process, host, COUNT(*) AS events, MIN(ts) AS first, MAX(ts) AS last FROM events "
                         "WHERE dst_ip != '' AND ((event_id IN ('3','5156') ) OR source_type IN ('firewall','network','proxy','netflow')){W} "
                         f"GROUP BY dst_ip, dst_port, host ORDER BY events DESC LIMIT {L}"),
            "dns": q("SELECT domain, host, COUNT(*) AS queries, MAX(ts) AS last FROM events WHERE domain != '' AND "
                     "(event_id = '22' OR query_type != '' OR source_type = 'dns'){W} "
                     f"GROUP BY domain, host ORDER BY queries DESC LIMIT {L}"),
            "logons": q("SELECT user, host, src_ip, logon_type, SUM(event_id='4624') AS success, SUM(event_id='4625') AS failed, MAX(ts) AS last "
                        "FROM events WHERE event_id IN ('4624','4625') AND user != '' AND user NOT LIKE '%$'{W} "
                        f"GROUP BY user, host, src_ip, logon_type ORDER BY last DESC LIMIT {L}"),
            "usb": q("SELECT ts, host, event_id, vendor, message FROM events WHERE (event_id IN ('6416','20001','20003','2003','2100','2102') "
                     f"OR vendor LIKE '%DriverFrameworks%'){{W}} ORDER BY ts DESC LIMIT {L}"),
            "security": q("SELECT ts, host, user, event_id, vendor, message FROM events WHERE (event_id IN ('1102','104','4720','4726','4732','4728','4756',"
                          "'1116','1117','5001','5007','4719','4738') ){W} "
                          f"ORDER BY ts DESC LIMIT {L}"),
        }
        hosts = [dict(r) for r in conn.execute("SELECT host, COUNT(*) AS events, MIN(ts) AS first, MAX(ts) AS last FROM events "
                                               "WHERE host != '' GROUP BY host ORDER BY events DESC LIMIT 500")]
    finally:
        conn.close()
    inv = _trust()
    for r in sec["network"]:
        r["class"] = _ip_class(inv, r.get("dst_ip"))
    sec["network"].sort(key=lambda r: ({"suspicious": 0, "external": 1, "private": 2, "trusted": 3}.get(r["class"], 4), -(r["events"] or 0)))
    for k in ("installed", "uninstalled"):
        for r in sec[k]:
            m = re.search(r"Product: ([^-–]+?)(?: -- | – |\s+-+\s+|$)", r.get("message") or "")
            r["name"] = (m.group(1).strip() if m else "") or r.get("service") or (r.get("message") or "")[:120]
            r["action"] = {"7045": "service installed", "4697": "service installed", "4698": "scheduled task created",
                           "106": "scheduled task registered"}.get(str(r.get("event_id")), "installed" if k == "installed" else "uninstalled")
            if REMOTE_TOOLS.search(r["name"] + " " + str(r.get("command") or "")):
                r["tag"] = "remote access tool"
    for r in sec["used"]:
        if REMOTE_TOOLS.search(str(r["process"])) or HACK_TOOLS.search(str(r["process"])):
            r["tag"] = "tool"
    return {"hosts": hosts, "sections": sec, "host": host, "days": days}
