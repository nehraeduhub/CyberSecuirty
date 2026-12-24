"""HTTP routes of the SOC dashboard, alert queue / cases, systems monitor and browser SSH."""
import re
import secrets
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import config_store
import monitor
import soc
import soc_tools
import webssh

STATIC = Path(__file__).resolve().parent / "static"
VENDOR = {"xterm.js": "application/javascript; charset=utf-8", "addon-fit.js": "application/javascript; charset=utf-8",
          "xterm.css": "text/css; charset=utf-8", "LICENSE-xterm.txt": "text/plain; charset=utf-8"}


def _q(h):
    return {k: v[0] for k, v in parse_qs(urlparse(h.path).query).items()}


def _int(v, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def dashboard(h):
    import hunt
    out = {"soc": soc.stats()}
    try:
        st = hunt.stats()
        out["hunt"] = {"events": st.get("events", 0), "first": st.get("first"), "last": st.get("last"),
                       "bytes": st.get("bytes", 0), "files": st.get("files", 0), "ioc_hits": st.get("ioc_hits", 0),
                       "sources": st.get("sources") or {}, "datasets": len(st.get("datasets") or []),
                       "recent_datasets": [{k: d.get(k) for k in ("id", "name", "kind", "created", "events", "files",
                                                                   "first", "last")}
                                           for d in (st.get("datasets") or [])[:6]]}
    except Exception as e:  # noqa: BLE001 - the dashboard always renders
        out["hunt"] = {"error": str(e)[:200]}
    try:
        out["coverage"] = coverage()
    except Exception as e:  # noqa: BLE001
        out["coverage"] = {"error": str(e)[:200]}
    try:
        rec = recommend({})
        out["actions"] = {"summary": rec["summary"], "top": top_actions(rec), "alerts": rec["alerts"],
                          "blocklist": rec["artefacts"].get("blocklist") or {}}
    except Exception as e:  # noqa: BLE001
        out["actions"] = {"error": str(e)[:200], "top": []}
    m = monitor.status()
    roles = {}
    for d in m["devices"]:
        r = roles.setdefault(d.get("role") or d.get("category") or "Unassigned", {"up": 0, "down": 0, "unknown": 0, "total": 0})
        r[d["status"]] = r.get(d["status"], 0) + 1
        r["total"] += 1
    out["monitor"] = {"summary": m["summary"], "running": m["running"],
                      "roles": sorted(({"role": k, **v} for k, v in roles.items()), key=lambda x: (-x["down"], x["role"])),
                      "down": sorted([{"id": d["id"], "name": d.get("name"), "ip": d["ip"],
                                       "category": d.get("role") or d.get("category"), "for_s": d.get("for_s"),
                                       "critical": d.get("critical")}
                                      for d in m["devices"] if d["status"] == "down"],
                                     key=lambda d: -(d["for_s"] or 0))[:10]}
    out["monitor_enabled"] = bool(h.cfg.get("monitor_enabled", True))
    return out


def recommend(q):
    """SOC-tool recommendations and the SOAR playbook for one alert, one case or every open alert."""
    if q.get("alert"):
        a = soc.get_alert(_int(q["alert"]))
        alerts = [a] if a else []
    elif q.get("case"):
        c = soc.get_case(_int(q["case"]))
        alerts = c["alerts"] if c else []
    else:
        alerts = [x for x in soc.list_alerts(status="open", limit=1000)["alerts"] if x["severity"] != "low"]
    rec = soc_tools.for_alerts(alerts)
    rec["markdown"] = soc_tools.markdown(rec)
    rec["alerts"] = len(alerts)
    return rec


def top_actions(rec, n=8):
    """The most urgent recommendations, flattened for the dashboard."""
    out = []
    for t in rec.get("tools") or []:
        for r in t["recommendations"]:
            out.append({"tool": t["name"], "icon": t["icon"], "title": r["title"], "detail": r["detail"],
                        "priority": r["priority"], "severity": r["severity"], "automation": r["automation"],
                        "alerts": r["findings"][:6]})
    rank = {"Now": 0, "This week": 1, "Plan": 2}
    out.sort(key=lambda r: (rank.get(r["priority"], 3), -soc_tools.SEV_RANK.get(r["severity"], 0)))
    return out[:n]


def coverage(days=14):
    """Log sources x days: how many events of each source type were imported for each day (gaps stand out)."""
    import hunt
    if not hunt.db_path().exists():
        return {"days": [], "rows": []}
    from datetime import datetime, timedelta, timezone
    end = datetime.now(timezone.utc)
    start = (end - timedelta(days=days - 1)).strftime("%Y-%m-%d")
    conn = hunt.connect()
    try:
        last = conn.execute("SELECT MAX(substr(ts,1,10)) FROM events").fetchone()[0]
        if last and last < start:              # imported history is older: show its last 14 days instead
            end = datetime.strptime(last, "%Y-%m-%d")
            start = (end - timedelta(days=days - 1)).strftime("%Y-%m-%d")
        hunt._deadline(conn, 8)
        rows = conn.execute("SELECT COALESCE(source_type,'other') st, substr(ts,1,10) d, COUNT(*) FROM events "
                            "WHERE ts >= ? AND ts < ? GROUP BY st, d",
                            (start, (end + timedelta(days=1)).strftime("%Y-%m-%d"))).fetchall()
    finally:
        conn.close()
    dlist = [(end - timedelta(days=days - 1 - i)).strftime("%Y-%m-%d") for i in range(days)]
    by = {}
    for st, d, c in rows:
        by.setdefault(st, {})[d] = c
    return {"days": dlist, "rows": [{"source": k, "counts": [v.get(d, 0) for d in dlist], "total": sum(v.values())}
                                    for k, v in sorted(by.items(), key=lambda kv: -sum(kv[1].values()))][:20]}


# ------------------------------------------------------------------ hunting report

def hunt_report_route(h, q):
    import branding
    import hunt_report
    fmt = (q.get("format") or "json").lower()
    if fmt not in ("json", "md", "html", "pdf"):
        raise ValueError("format must be json, md, html or pdf")
    rep = hunt_report.build(q.get("from") or None, q.get("to") or None, _int(q.get("days"), 30), h.cfg)
    brand = dict(h.cfg.get("report") or {}, **branding.report_brand(branding.load()))
    try:
        body, ctype, name = hunt_report.render(rep, fmt, brand)
    except RuntimeError as e:          # reportlab missing
        return h._send(501, {"error": str(e)})
    config_store.audit(h._actor(), "hunting", "report", fmt, detail=f"{rep['period']['from']} -> {rep['period']['to']}")
    if fmt == "json":
        return h._send(200, body)
    return h._send(200, body, ctype, {"Content-Disposition": f'attachment; filename="{name}"'})


# ------------------------------------------------------------------ GET

def get(h, path):
    q = _q(h)
    try:
        if path == "/api/soc/dashboard":
            return h._send(200, dashboard(h))
        if path == "/api/soc/alerts":
            return h._send(200, soc.list_alerts(q.get("status") or None, q.get("severity") or None,
                                                q.get("source") or None, q.get("q") or None, q.get("owner") or None,
                                                _int(q.get("case")) or None, _int(q.get("limit"), 200),
                                                _int(q.get("offset"), 0)))
        if path == "/api/soc/alert":
            a = soc.get_alert(_int(q.get("id")))
            return h._send(200, a) if a else h._send(404, {"error": "no such alert"})
        if path == "/api/soc/cases":
            return h._send(200, {"cases": soc.list_cases(q.get("status") or None)})
        if path == "/api/soc/case":
            c = soc.get_case(_int(q.get("id")))
            return h._send(200, c) if c else h._send(404, {"error": "no such case"})
        if path == "/api/soc/recommend":
            return h._send(200, recommend(q))
        if path == "/api/soc/stats":
            return h._send(200, soc.stats())
        if path == "/api/soc/hunt-report":
            return hunt_report_route(h, q)
        if path == "/api/monitor/status":
            st = monitor.status()
            ok, why = webssh.available()
            st.update(enabled=bool(h.cfg.get("monitor_enabled", True)),
                      ssh={"enabled": bool(h.cfg.get("ssh_enabled", True)) and ok, "reason": why if ok is False else
                           ("" if h.cfg.get("ssh_enabled", True) else "turned off in Settings (ssh_enabled)"),
                           "sessions": webssh.sessions()},
                      rdp={"enabled": bool(h.cfg.get("rdp_enabled", True)),
                           "clipboard": bool(h.cfg.get("rdp_clipboard", True))})
            return h._send(200, st)
        if path == "/api/monitor/rdp/launcher":
            import branding
            config_store.audit(h._actor(), "rdp", "launcher_download", "")
            return h._send(200, monitor.rdp_launcher_cmd(branding.load().get("organisation_name")),
                           "application/octet-stream",
                           {"Content-Disposition": 'attachment; filename="RDP-Launcher-Install.cmd"'})
        if path in ("/api/monitor/rdp", "/api/monitor/rdp/check"):
            if not h.cfg.get("rdp_enabled", True):
                return h._send(403, {"error": "RDP is turned off (rdp_enabled)"})
            dev = monitor.get_device(q.get("id"))
            if not dev:
                return h._send(404, {"error": "only devices in the Systems monitor list can be opened"})
            if monitor.access_of(dev) not in ("rdp", "both"):
                return h._send(403, {"error": "RDP is not enabled for this device (Remote access: SSH / none)"})
            port = int(dev.get("rdp_port") or 3389)
            if path == "/api/monitor/rdp/check":
                import netscan
                state = netscan._port(dev["ip"], port, 1.5)   # "open", "closed" (refused) or None (no answer)
                return h._send(200, {"open": state == "open", "state": state or "no answer", "ip": dev["ip"],
                                     "port": port, "uri": monitor.rdp_uri(dev)})
            config_store.audit(h._actor(), "rdp", "connection_file", dev["ip"],
                               detail=f"{dev.get('name') or ''} port {port}".strip())
            stem = re.sub(r"[^\w.-]+", "_", dev.get("name") or dev["ip"])[:60] or "device"
            return h._send(200, monitor.rdp_file(dev, h.cfg), "application/x-rdp",
                           {"Content-Disposition": f'attachment; filename="{stem}.rdp"'})
        if path == "/api/monitor/scan":
            import netscan
            st = netscan.status()
            st["networks_allowed"] = [{"cidr": c, "name": n} for c, n in netscan.trusted_networks()]
            return h._send(200, st)
        if path == "/api/monitor/events":
            return h._send(200, {"events": monitor.events(_int(q.get("limit"), 200))})
        if path == "/api/monitor/export":
            return h._send(200, monitor.export_csv(), "text/csv; charset=utf-8",
                           {"Content-Disposition": 'attachment; filename="devices.csv"'})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})


# ------------------------------------------------------------------ POST

def post(h, path, body):
    actor = h._actor()
    try:
        if path == "/api/soc/alerts/update":
            n = soc.update_alerts(body.get("ids") or [], actor, body.get("status"),
                                  body.get("owner") if "owner" in body else None,
                                  body.get("case_id") if "case_id" in body else None,
                                  str(body.get("note") or "")[:4000] or None)
            return h._send(200, {"updated": n})
        if path == "/api/soc/cases/create":
            cid = soc.create_case(str(body.get("title") or ""), actor, body.get("severity") or "medium",
                                  str(body.get("owner") or ""), str(body.get("description") or ""),
                                  body.get("alert_ids") or [])
            return h._send(200, {"id": cid})
        if path == "/api/soc/cases/update":
            ok = soc.update_case(_int(body.get("id")), actor, body.get("status"),
                                 body.get("owner") if "owner" in body else None, body.get("severity"),
                                 body.get("title"), str(body.get("note") or "")[:4000] or None,
                                 body.get("checklist"), str(body.get("closure") or "")[:4000] or None,
                                 body.get("close_alerts"))
            return h._send(200, {"ok": True}) if ok else h._send(404, {"error": "no such case"})
        if path == "/api/monitor/rdp/open":
            if not h.cfg.get("rdp_enabled", True):
                return h._send(403, {"error": "RDP is turned off (rdp_enabled)"})
            dev = monitor.get_device(body.get("id"))
            if not dev:
                return h._send(404, {"error": "only devices in the Systems monitor list can be opened"})
            if monitor.access_of(dev) not in ("rdp", "both"):
                return h._send(403, {"error": "RDP is not enabled for this device (Remote access: SSH / none)"})
            ok, why = monitor.launch_mstsc(dev, h.client_address[0], h.cfg)
            port = int(dev.get("rdp_port") or 3389)
            cmd = "mstsc /v:" + (f"[{dev['ip']}]" if ":" in dev["ip"] else dev["ip"]) + (f":{port}" if port != 3389 else "")
            config_store.audit(actor, "rdp", "open" if ok else "command", dev["ip"], detail=why)
            return h._send(200, {"launched": ok, "reason": why, "command": cmd, "ip": dev["ip"], "port": port})
        if path == "/api/monitor/device":
            if body.get("id"):
                d = monitor.update(body["id"], body, actor)
                return h._send(200, d) if d else h._send(404, {"error": "no such device"})
            return h._send(200, monitor.add(body, actor))
        if path == "/api/monitor/delete":
            return h._send(200, {"deleted": monitor.delete(body.get("ids") or [], actor)})
        if path == "/api/monitor/import":
            text = str(body.get("text") or "")
            if len(text) > 8 * 1024 * 1024:
                raise ValueError("file too large (max 8 MB)")
            return h._send(200, monitor.import_text(text, actor))
        if path == "/api/monitor/scan":
            import netscan
            nets = body.get("networks") or []
            if isinstance(nets, str):
                nets = [x for x in nets.replace(",", " ").split() if x]
            return h._send(200, netscan.start(nets[:32], actor, h.cfg))
        if path == "/api/monitor/services":
            if body.get("id"):
                dev = monitor.get_device(body["id"])
                if not dev:
                    return h._send(404, {"error": "no such device"})
                rec = monitor.scan_services(dev)
                return h._send(200, {"device": dev["id"], "answered": rec is not None,
                                     "open": [{"port": p, "name": monitor.service_name(p)} for p in (rec or {}).get("open", [])]})
            return h._send(200, {"started": monitor.start_services_round(dict(h.cfg), True)})
        if path == "/api/monitor/scan/stop":
            import netscan
            return h._send(200, {"stopped": netscan.stop()})
        if path == "/api/monitor/scan/add":
            import netscan
            return h._send(200, netscan.add_found(body.get("items") or [], actor))
        if path == "/api/monitor/check":
            n = monitor.check_all()
            return h._send(200, {"checked": n})
    except ValueError as e:
        return h._send(400, {"error": str(e)})
    return h._send(404, {"error": "not found"})


# ------------------------------------------------------------------ pages, vendor files, WebSocket

def vendor(h, path):
    name = path.rsplit("/", 1)[-1]
    if name not in VENDOR:
        return h._send(404, {"error": "not found"})
    data = (STATIC / "vendor" / name).read_bytes()
    h.send_response(200)
    h.send_header("Content-Type", VENDOR[name])
    h.send_header("Content-Length", str(len(data)))
    h.send_header("X-Content-Type-Options", "nosniff")
    h.send_header("Cache-Control", "private, max-age=86400")
    h.send_header("Cross-Origin-Resource-Policy", "same-origin")
    h.end_headers()
    h.wfile.write(data)
    return None


def _same_origin(h):
    """Cross-site WebSocket hijacking: the browser always sends Origin on a WebSocket; it must be this server."""
    origin = (h.headers.get("Origin") or "").strip().lower()
    host = (h.headers.get("Host") or "").strip().lower()
    if not origin or not host:
        return False
    return re.sub(r"^https?://", "", origin).rstrip("/") == host


def websocket(h):
    """GET /api/ssh/ws?device=ID&user=NAME[&port=22]"""
    cfg = h.cfg
    if not cfg.get("ssh_enabled", True):
        return h._send(403, {"error": "browser SSH is turned off (ssh_enabled)"})
    ok, why = webssh.available()
    if not ok:
        return h._send(503, {"error": why})
    if not _same_origin(h):
        config_store.audit(h._actor(), "ssh", "rejected", "", detail=f"origin {h.headers.get('Origin')!r}")
        return h._send(403, {"error": "cross-origin WebSocket refused"})
    if (h.headers.get("Upgrade") or "").lower() != "websocket" or not h.headers.get("Sec-WebSocket-Key"):
        return h._send(400, {"error": "WebSocket upgrade expected"})
    q = _q(h)
    dev = monitor.get_device(q.get("device"))
    if not dev:
        return h._send(404, {"error": "only devices in the Systems monitor list can be opened"})
    if monitor.access_of(dev) not in ("ssh", "both"):
        return h._send(403, {"error": "SSH is not enabled for this device (Remote access: RDP / none)"})
    user = (q.get("user") or dev.get("ssh_user") or "").strip()
    if not monitor.USER_RE.match(user):
        return h._send(400, {"error": "invalid SSH user name"})
    port = _int(q.get("port"), dev.get("ssh_port") or 22)
    if not 1 <= port <= 65535:
        return h._send(400, {"error": "invalid port"})
    if len(webssh.sessions()) >= int(cfg.get("ssh_max_sessions") or 8):
        return h._send(429, {"error": "too many SSH sessions are open - close one first"})
    key = h.headers.get("Sec-WebSocket-Key").strip()
    h.wfile.write(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                   f"Sec-WebSocket-Accept: {webssh.accept_key(key)}\r\n\r\n").encode())
    h.wfile.flush()
    h.close_connection = True
    webssh.run(h.connection, user, dev["ip"], port, h._actor(), dev.get("name") or "",
               idle_minutes=max(1, int(cfg.get("ssh_idle_minutes") or 30)),
               cols=max(20, min(_int(q.get("cols"), 120), 500)), rows=max(5, min(_int(q.get("rows"), 32), 200)))
    return None


def ssh_page(h):
    """The terminal page (opens in its own browser tab). Its CSP also allows the WebSocket to this server."""
    nonce = secrets.token_urlsafe(16)
    html = (STATIC / "ssh.html").read_text(encoding="utf-8").replace("<script", f'<script nonce="{nonce}"')
    host = re.sub(r"[^A-Za-z0-9.:\[\]-]", "", h.headers.get("Host") or "")
    body = html.encode()
    h.send_response(200)
    h.send_header("Content-Type", "text/html; charset=utf-8")
    h.send_header("Content-Length", str(len(body)))
    for k, v in (("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "DENY"),
                 ("Referrer-Policy", "no-referrer"), ("Cross-Origin-Opener-Policy", "same-origin")):
        h.send_header(k, v)
    h.send_header("Content-Security-Policy",
                  f"default-src 'self'; script-src 'nonce-{nonce}'; style-src 'self' 'unsafe-inline'; "
                  f"img-src 'self' data:; connect-src 'self' ws://{host} wss://{host}; font-src 'self' data:; "
                  "object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
    h.end_headers()
    h.wfile.write(body)
    return None
