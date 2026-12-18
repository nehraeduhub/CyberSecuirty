"""Threat-hunting report for a period of the hunting store (imported logs).

What it contains: scope (events, sources, imports), every ATT&CK hunt pack, Sigma rule and saved hunt run over the
period, indicator (IoC) matches, ATT&CK techniques seen, most-involved entities, log-coverage gaps, the SOC alert
queue (MTTA / MTTR / cases) and automatic SOC-tool recommendations with a SOAR playbook.
Formats: JSON (UI), Markdown, standalone HTML (print to PDF from the browser) and branded PDF (needs reportlab).
"""
import html
import json
import time
from collections import Counter
from datetime import datetime, timedelta

import config_store
import hunt
import soc
import soc_tools

BUDGET_S = 150            # total time for all hunts in one report
HIGH_TECH = soc.HIGH_TECH
SEV_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def _day(ts):
    return str(ts or "")[:10]


def _period(time_from, time_to, days):
    """Default period: the last `days` days of the imported history (not of the clock: logs are imported later)."""
    st = hunt.stats()
    if not st.get("events"):
        return None, None, st
    tt = hunt.parse_time(time_to) if time_to else st["last"]
    if time_from:
        tf = hunt.parse_time(time_from)
    else:
        try:
            end = datetime.strptime(_day(tt), "%Y-%m-%d")
        except ValueError:
            end = datetime.utcnow()
        tf = hunt.parse_time((end - timedelta(days=max(1, int(days or 30)) - 1)).strftime("%Y-%m-%d"))
    return tf, tt, st


def _entities(rows):
    out = {"users": [], "hosts": [], "ips": []}
    for r in rows:
        for k, cols in (("users", ("user", "target_user")), ("hosts", ("host", "src_host")), ("ips", ("src_ip", "dst_ip"))):
            for c in cols:
                v = r.get(c)
                if v not in (None, "", "-") and str(v) not in out[k]:
                    out[k].append(str(v))
    return {k: v[:20] for k, v in out.items() if v}


def build(time_from=None, time_to=None, days=30, cfg=None):
    t_start = time.monotonic()
    tf, tt, st = _period(time_from, time_to, days)
    rep = {"generated": config_store.now_iso(), "period": {"from": tf, "to": tt}, "store": {
        "events_total": st.get("events", 0), "first": st.get("first"), "last": st.get("last")},
        "packs": [], "sigma": [], "saved": [], "iocs": [], "skipped": [], "errors": []}
    if not tf:
        rep.update(summary={"verdict": "no data", "lines": ["The hunting store is empty - import logs first."]},
                   recommendations=soc_tools.recommend([]), alerts=soc.stats(), coverage={"days": [], "rows": []},
                   techniques=[], entities=[], datasets=[], sources={}, events=0)
        return rep
    conn = hunt.connect()
    try:
        hunt._deadline(conn, 30)
        rep["events"] = conn.execute("SELECT COUNT(*) FROM events WHERE ts >= ? AND ts <= ?", (tf, tt)).fetchone()[0]
        rep["sources"] = {k or "unknown": v for k, v in conn.execute(
            "SELECT source_type, COUNT(*) FROM events WHERE ts >= ? AND ts <= ? GROUP BY source_type "
            "ORDER BY 2 DESC", (tf, tt))}
        rep["datasets"] = [dict(r) for r in conn.execute(
            "SELECT id, name, kind, created, files, events, first, last FROM datasets WHERE "
            "(last IS NULL OR last >= ?) AND (first IS NULL OR first <= ?) ORDER BY id DESC LIMIT 100", (tf, tt))]
        daily = conn.execute("SELECT COALESCE(source_type,'unknown'), substr(ts,1,10), COUNT(*) FROM events "
                             "WHERE ts >= ? AND ts <= ? GROUP BY 1, 2", (tf, tt)).fetchall()
        rep["iocs"] = [dict(r) for r in conn.execute(
            "SELECT h.ioc_type, h.ioc_value, h.source, h.description, COUNT(*) AS events, MIN(e.ts) AS first, "
            "MAX(e.ts) AS last, MAX(e.host) AS host, MAX(e.user) AS user, MAX(e.src_ip) AS src_ip FROM ioc_hits h "
            "JOIN events e ON e.id = h.event WHERE e.ts >= ? AND e.ts <= ? GROUP BY h.ioc_type, h.ioc_value "
            "ORDER BY events DESC LIMIT 200", (tf, tt))]
    finally:
        conn.close()
    # coverage: days without any event per source (blind spots)
    try:
        d0, d1 = datetime.strptime(_day(tf), "%Y-%m-%d"), datetime.strptime(_day(tt), "%Y-%m-%d")
        all_days = [(d0 + timedelta(days=i)).strftime("%Y-%m-%d") for i in range((d1 - d0).days + 1)][:400]
    except ValueError:
        all_days = []
    per = {}
    for src, d, c in daily:
        per.setdefault(src, {})[d] = c
    rep["coverage"] = {"days": len(all_days), "rows": sorted(
        [{"source": s, "events": sum(v.values()), "days_with_logs": len(v),
          "missing_days": [d for d in all_days if d not in v][:60],
          "missing": sum(1 for d in all_days if d not in v)} for s, v in per.items()],
        key=lambda r: -r["events"])}

    hits_for_recs, ent = [], Counter()

    def budget_left():
        return time.monotonic() - t_start < BUDGET_S

    for p in hunt.PACKS:
        if not budget_left():
            rep["skipped"].append(p["id"])
            continue
        t0 = time.monotonic()
        try:
            res = hunt.run_pack(p["id"], tf, tt)
        except Exception as e:  # noqa: BLE001
            rep["errors"].append(f"{p['id']}: {str(e)[:120]}")
            continue
        n = res.get("total") or len(res.get("rows") or [])
        sev = "high" if str(p.get("technique", "")).startswith(HIGH_TECH) else "medium"
        rows = (res.get("rows") or [])[:200]
        rep["packs"].append({"id": p["id"], "name": p["name"], "technique": p.get("technique", ""), "hits": n,
                             "severity": sev if n else "clean", "columns": res.get("columns") or [],
                             "sample": rows[:5], "ms": int((time.monotonic() - t0) * 1000)})
        if n:
            e = _entities(rows)
            hits_for_recs.append({"id": p["id"], "source": "hunt_pack", "title": p["name"], "severity": sev,
                                  "technique": p.get("technique", ""), "entities": e})
            for k, vals in e.items():
                for v in vals[:10]:
                    ent[(k[:-1], v)] += 1
    if budget_left():
        try:
            import sigma
            for r in sigma.run_all(tf, tt, seconds=10):
                if r.get("total"):
                    meta = r["rule"]
                    tech = (meta.get("techniques") or [""])[0].upper()
                    sev = meta.get("level") or "medium"
                    rep["sigma"].append({"id": meta.get("id"), "title": meta.get("title"), "level": sev,
                                         "technique": tech, "hits": r["total"], "sample": (r.get("rows") or [])[:3]})
                    e = _entities(r.get("rows") or [])
                    hits_for_recs.append({"id": meta.get("id"), "source": "sigma", "title": meta.get("title"),
                                          "severity": sev if sev in SEV_RANK else "medium", "technique": tech,
                                          "entities": e})
                elif r.get("error"):
                    rep["errors"].append(f"sigma {r['rule'].get('title', '')[:40]}: {str(r['error'])[:100]}")
        except Exception as e:  # noqa: BLE001
            rep["errors"].append(f"sigma: {str(e)[:120]}")
    for h in hunt.list_hunts():
        if not budget_left():
            rep["skipped"].append(h.get("name"))
            continue
        try:
            res = hunt.query(h["query"], tf, tt, limit=50)
        except Exception as e:  # noqa: BLE001
            rep["errors"].append(f"hunt {h.get('name', '')[:40]}: {str(e)[:120]}")
            continue
        rep["saved"].append({"name": h.get("name"), "query": h["query"], "technique": h.get("technique") or "",
                             "hits": res.get("total") or 0, "sample": (res.get("rows") or [])[:3]})
        if res.get("total"):
            hits_for_recs.append({"id": h["id"], "source": "saved_hunt", "title": h.get("name"), "severity": "medium",
                                  "technique": h.get("technique") or "", "entities": _entities(res.get("rows") or [])})
    for x in rep["iocs"]:
        hits_for_recs.append({"id": x["ioc_value"], "source": "ioc", "title": f"Known-bad {x['ioc_type']} {x['ioc_value']}",
                              "severity": "high", "technique": "",
                              "entities": {"ips": [x["ioc_value"]] if x["ioc_type"] == "ip" else [x["src_ip"]] if x["src_ip"] else [],
                                           "domains": [x["ioc_value"]] if x["ioc_type"] in ("domain", "url") else [],
                                           "users": [x["user"]] if x["user"] else [], "hosts": [x["host"]] if x["host"] else []}})
        ent[("ip" if x["ioc_type"] == "ip" else x["ioc_type"], x["ioc_value"])] += x["events"]
    rep["packs"].sort(key=lambda p: (-(p["hits"] > 0), SEV_RANK.get(p["severity"], 5), -p["hits"]))
    rep["sigma"].sort(key=lambda r: (SEV_RANK.get(r["level"], 5), -r["hits"]))
    techs = Counter()
    for x in hits_for_recs:
        if x.get("technique"):
            techs[x["technique"]] += 1
    rep["techniques"] = []
    import rules as rulebook
    for t, c in techs.most_common(40):
        try:
            info = rulebook.technique(t) or {}
        except Exception:  # noqa: BLE001
            info = {}
        rep["techniques"].append({"technique": t, "name": info.get("name", ""), "tactic": info.get("tactic", ""),
                                  "rules": c})
    rep["entities"] = [{"type": k[0], "value": k[1], "detections": c} for k, c in ent.most_common(15)]
    rep["recommendations"] = soc_tools.for_alerts(hits_for_recs)
    rep["alerts"] = soc.stats()
    rep["alerts"].pop("series", None)
    # executive summary
    hit_packs = [p for p in rep["packs"] if p["hits"]]
    high = [p for p in hit_packs if p["severity"] == "high"] + [s for s in rep["sigma"] if s["level"] in ("critical", "high")]
    verdict = "critical" if rep["iocs"] and high else "high" if high or rep["iocs"] else \
        "medium" if hit_packs or rep["sigma"] else "low"
    gaps = [r for r in rep["coverage"]["rows"] if r["missing"]]
    lines = [f"{rep['events']:,} events from {len(rep['sources'])} log source(s) were hunted for "
             f"{_day(tf)} to {_day(tt)}.",
             f"{len(hit_packs)} of {len(rep['packs'])} ATT&CK hunt packs, {len(rep['sigma'])} Sigma rule(s) and "
             f"{sum(1 for s in rep['saved'] if s['hits'])} saved hunt(s) found activity; "
             f"{len(rep['iocs'])} known-bad indicator(s) were seen.",
             f"High-risk detections: {', '.join(p.get('name') or p.get('title') for p in high[:6]) or 'none'}."]
    if gaps:
        lines.append(f"Log coverage gaps: {len(gaps)} source(s) have days without any logs "
                     f"({', '.join(g['source'] for g in gaps[:5])}) - attacks on those days could be missed.")
    a = rep["alerts"]
    lines.append(f"Alert queue: {a['open']} open alert(s) ({a['open_by_severity']['critical']} critical, "
                 f"{a['open_by_severity']['high']} high), {a['cases_open']} open case(s); MTTA "
                 f"{_mins(a['mtta_min'])}, MTTR {_mins(a['mttr_min'])}.")
    rep["summary"] = {"verdict": verdict, "lines": lines}
    rep["duration_s"] = round(time.monotonic() - t_start, 1)
    return rep


def _mins(m):
    if m is None:
        return "n/a"
    return f"{m:.0f} min" if m < 60 else f"{m / 60:.1f} h" if m < 1440 else f"{m / 1440:.1f} d"


# ------------------------------------------------------------------ Markdown

def _row_text(r, n=6):
    return ", ".join(f"{k}={str(v)[:60]}" for k, v in list(r.items())[:n] if v not in (None, ""))


def markdown(rep, brand=None):
    b = brand or {}
    p = rep["period"]
    L = [f"# {b.get('brand_name') or 'Tech Guardians'} - Threat Hunting Report", "",
         f"**Period (event time):** {p['from']} -> {p['to']}  ", f"**Generated:** {rep['generated']}  ",
         f"**Verdict:** {rep['summary']['verdict'].upper()}", "", "## 1. Executive summary", ""]
    L += [f"- {x}" for x in rep["summary"]["lines"]] + [""]
    L += ["## 2. Scope", "", f"Events in period: **{rep.get('events', 0):,}** (store total "
          f"{rep['store']['events_total']:,}, {rep['store']['first']} -> {rep['store']['last']})", "",
          "| Log source | Events |", "|---|---:|"] + [f"| {k} | {v:,} |" for k, v in (rep.get("sources") or {}).items()]
    L += ["", "| Import | Kind | Events | First | Last |", "|---|---|---:|---|---|"] + [
        f"| {d['name']} | {d['kind']} | {d['events'] or 0:,} | {d['first'] or ''} | {d['last'] or ''} |"
        for d in rep.get("datasets") or []]
    L += ["", "## 3. ATT&CK hunt packs", "", "| Hunt | Technique | Severity | Hits |", "|---|---|---|---:|"]
    L += [f"| {x['name']} | {x['technique']} | {x['severity']} | {x['hits']:,} |" for x in rep["packs"]]
    for x in rep["packs"]:
        if x["hits"] and x["sample"]:
            L += ["", f"**{x['name']}** - sample:"] + [f"- `{_row_text(r)}`" for r in x["sample"]]
    L += ["", "## 4. Sigma rules with matches", ""]
    L += (["| Rule | Level | Technique | Hits |", "|---|---|---|---:|"] +
          [f"| {x['title']} | {x['level']} | {x['technique']} | {x['hits']:,} |" for x in rep["sigma"]]) \
        if rep["sigma"] else ["No Sigma rule matched in this period."]
    L += ["", "## 5. Saved hunts", ""]
    L += (["| Hunt | Hits | Query |", "|---|---:|---|"] +
          [f"| {x['name']} | {x['hits']:,} | `{x['query']}` |" for x in rep["saved"]]) if rep["saved"] else ["No saved hunts."]
    L += ["", "## 6. Indicator (IoC) matches", ""]
    L += (["| Type | Indicator | Source | Events | First | Last |", "|---|---|---|---:|---|---|"] +
          [f"| {x['ioc_type']} | {x['ioc_value']} | {x['source'] or ''} | {x['events']:,} | {x['first']} | {x['last']} |"
           for x in rep["iocs"]]) if rep["iocs"] else ["No known-bad indicators were seen."]
    L += ["", "## 7. ATT&CK techniques observed", ""]
    L += (["| Technique | Name | Tactic | Rules |", "|---|---|---|---:|"] +
          [f"| {t['technique']} | {t['name']} | {t['tactic']} | {t['rules']} |" for t in rep["techniques"]]) \
        if rep["techniques"] else ["None."]
    L += ["", "## 8. Most-involved entities", ""]
    L += (["| Type | Value | Detections |", "|---|---|---:|"] +
          [f"| {e['type']} | {e['value']} | {e['detections']} |" for e in rep["entities"]]) if rep["entities"] else ["None."]
    L += ["", "## 9. Log coverage", "", f"Period length: {rep['coverage']['days']} day(s).", "",
          "| Source | Events | Days with logs | Days missing |", "|---|---:|---:|---:|"]
    L += [f"| {r['source']} | {r['events']:,} | {r['days_with_logs']} | {r['missing']} |" for r in rep["coverage"]["rows"]]
    a = rep["alerts"]
    L += ["", "## 10. SOC alert queue", "",
          f"- Open alerts: {a['open']} (critical {a['open_by_severity']['critical']}, high "
          f"{a['open_by_severity']['high']}, medium {a['open_by_severity']['medium']})",
          f"- Cases: {a['cases_open']} open of {a['cases_total']}", f"- MTTA {_mins(a['mtta_min'])}, MTTR {_mins(a['mttr_min'])}"
          + (f", false-positive rate {a['false_positive_rate']}%" if a.get("false_positive_rate") is not None else ""), ""]
    rec = soc_tools.markdown(rep["recommendations"])
    L += [rec.replace("## SOC tool recommendations", "## 11. Recommendations and SOAR playbook", 1) if rec else
          "## 11. Recommendations\n\nNo SOC-tool changes needed for this period."]
    if rep["errors"] or rep["skipped"]:
        L += ["", "## Notes", ""] + [f"- {e}" for e in rep["errors"]] + \
             ([f"- Not run (time budget reached): {', '.join(map(str, rep['skipped']))}"] if rep["skipped"] else [])
    L += ["", f"_{b.get('author_mark') or ''}_"]
    return "\n".join(L)


# ------------------------------------------------------------------ HTML (standalone, print-ready)

def _e(x):
    return html.escape(str(x if x is not None else ""))


def _tbl(head, rows, num=()):
    if not rows:
        return '<p class="muted">None.</p>'
    h = "".join(f'<th class="{"n" if i in num else ""}">{_e(c)}</th>' for i, c in enumerate(head))
    b = "".join("<tr>" + "".join(f'<td class="{"n" if i in num else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>"
                for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


def _sev(s):
    return f'<span class="sev sev-{_e(s)}">{_e(s)}</span>'


def to_html(rep, brand=None):
    b = brand or {}
    try:
        import branding
        th = branding.html_theme()
    except Exception:  # noqa: BLE001
        th = {"org": b.get("brand_name") or "Tech Guardians", "logo": "", "primary": "#0b1f3a", "highlight": "#f7931e",
              "accent": "#2e9e44", "notice": "", "contact": "", "address": "", "app": "", "subtitle": "", "footer": ""}
    p = rep["period"]
    a = rep["alerts"]
    v = rep["summary"]["verdict"]
    packs_hit = [x for x in rep["packs"] if x["hits"]]
    rec = rep["recommendations"]
    rec_html = ""
    for t in rec.get("tools") or []:
        rec_html += f"<h3>{_e(t['icon'])} {_e(t['name'])}</h3><p class='muted'>{_e(t['role'])}</p><ul>" + "".join(
            f"<li><span class='pr pr-{_e(r['priority'].replace(' ', ''))}'>{_e(r['priority'])}</span> <b>{_e(r['title'])}</b>"
            f" <span class='muted'>({_e(r['automation'])})</span><br>{_e(r['detail'])}</li>" for r in t["recommendations"]) + "</ul>"
    art = rec.get("artefacts") or {}
    for key, title in (("soar_playbook", "SOAR playbook (JSON)"), ("suricata", "Suricata / NDR rules"),
                       ("zeek_intel", "Zeek Intel file")):
        if art.get(key):
            rec_html += f"<h3>{_e(title)}</h3><pre>{_e(art[key])}</pre>"
    bl = art.get("blocklist") or {}
    if bl.get("ips") or bl.get("domains"):
        rec_html += f"<h3>Block list</h3><pre>{_e(chr(10).join((bl.get('ips') or []) + (bl.get('domains') or [])))}</pre>"
    for k, t in (("splunk", "Splunk SPL"), ("sentinel_kql", "Microsoft Sentinel KQL"), ("elastic_kql", "Elastic KQL"),
                 ("hunt", "Threat Hunting query")):
        if (art.get("queries") or {}).get(k):
            rec_html += f"<h3>{_e(t)}</h3><pre>{_e(art['queries'][k])}</pre>"
    samples = "".join(
        f"<h3>{_e(x['name'])} <span class='muted'>{_e(x['technique'])} · {x['hits']:,} hits</span></h3>"
        + "".join(f"<div class='code'>{_e(_row_text(r, 8))}</div>" for r in x["sample"]) for x in packs_hit[:15])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Threat Hunting Report {_e(_day(p['from']))} - {_e(_day(p['to']))}</title>
<style>
:root{{--navy:{th['primary']};--orange:{th['highlight']};--green:{th['accent']};--ink:#0f1f3d;--muted:#5d6b80;--border:#dde4ee;--light:#f3f6fa}}
*{{box-sizing:border-box}} body{{margin:0;font-family:Inter,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:#fff;font-size:13.5px;line-height:1.5}}
header{{background:var(--navy);color:#fff;padding:26px 40px 22px;border-bottom:5px solid var(--orange)}}
header .k{{color:var(--orange);font-weight:800;letter-spacing:2px;font-size:11px;text-transform:uppercase}}
header h1{{margin:6px 0 4px;font-size:26px}} header p{{margin:0;color:#c3cfe0}}
main{{padding:24px 40px 40px;max-width:1100px}}
h2{{color:#12346b;font-size:18px;margin:28px 0 10px;padding-bottom:6px;border-bottom:3px solid var(--orange);display:inline-block}}
h3{{font-size:14px;margin:16px 0 6px;color:#12346b}}
.muted{{color:var(--muted)}} table{{width:100%;border-collapse:collapse;margin:8px 0 14px;font-size:12.5px}}
th{{background:var(--navy);color:#fff;text-align:left;padding:7px 9px;font-weight:600}} td{{padding:6px 9px;border-bottom:1px solid var(--border);vertical-align:top}}
tr:nth-child(even) td{{background:var(--light)}} .n{{text-align:right;font-variant-numeric:tabular-nums}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0}}
.kpi{{border:1px solid var(--border);border-top:3px solid var(--orange);border-radius:8px;padding:10px 12px}}
.kpi b{{display:block;font-size:22px;color:#12346b}} .kpi span{{font-size:11px;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);font-weight:700}}
.verdict{{display:inline-block;padding:4px 12px;border-radius:999px;font-weight:800;color:#fff;background:#5d6b80;text-transform:uppercase;letter-spacing:.6px}}
.v-critical{{background:#c4122f}} .v-high{{background:#d4561b}} .v-medium{{background:#b58400}} .v-low{{background:var(--green)}}
.sev{{display:inline-block;padding:1px 8px;border-radius:999px;font-size:11px;font-weight:700;text-transform:uppercase;background:#eef1f6;color:#5d6b80}}
.sev-critical{{background:#fde4e8;color:#c4122f}} .sev-high{{background:#fdeadf;color:#d4561b}} .sev-medium{{background:#fbf1d6;color:#8a6500}}
.pr{{display:inline-block;padding:0 7px;border-radius:6px;font-size:11px;font-weight:800;color:#fff;background:#2f6db0}} .pr-Now{{background:#c4122f}} .pr-Thisweek{{background:#b58400}}
pre,.code{{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;background:var(--light);border:1px solid var(--border);border-radius:6px;padding:8px 10px;white-space:pre-wrap;word-break:break-all;margin:4px 0}}
ul{{padding-left:20px}} li{{margin:6px 0}} footer{{margin-top:30px;padding-top:10px;border-top:2px solid var(--green);font-size:12px;color:var(--muted)}}
@media print{{header{{-webkit-print-color-adjust:exact;print-color-adjust:exact}} th,.verdict,.pr,.sev{{-webkit-print-color-adjust:exact;print-color-adjust:exact}} h2{{break-after:avoid}} table{{break-inside:auto}} tr{{break-inside:avoid}}}}
</style></head><body>
<header><div style="display:flex;align-items:center;gap:14px;margin-bottom:10px">{f'<img src="{th["logo"]}" alt="" style="height:48px">' if th.get('logo') else ''}<div><b style="font-size:17px">{_e(th['org'])}</b><div style="color:#c3cfe0;font-size:12px">{_e(th.get('subtitle') or '')}</div></div></div><div class="k">{_e(th['org'])} · Threat Hunting Report · {_e(b.get('classification') or 'CONFIDENTIAL')}</div>
<h1>Threat Hunting Report</h1><p>Imported logs, event time {_e(p['from'])} → {_e(p['to'])} · generated {_e(rep['generated'])}</p></header>
<main>
<h2>1. Executive summary</h2>
<p>Verdict: <span class="verdict v-{_e(v)}">{_e(v)}</span></p>
<div class="kpis"><div class="kpi"><span>Events hunted</span><b>{rep.get('events', 0):,}</b></div>
<div class="kpi"><span>Hunt packs hit</span><b>{len(packs_hit)}/{len(rep['packs'])}</b></div>
<div class="kpi"><span>Sigma rules hit</span><b>{len(rep['sigma'])}</b></div>
<div class="kpi"><span>IoC matches</span><b>{len(rep['iocs'])}</b></div>
<div class="kpi"><span>Open alerts</span><b>{a['open']}</b></div>
<div class="kpi"><span>MTTA / MTTR</span><b style="font-size:16px">{_e(_mins(a['mtta_min']))} / {_e(_mins(a['mttr_min']))}</b></div></div>
<ul>{''.join(f'<li>{_e(x)}</li>' for x in rep['summary']['lines'])}</ul>
<h2>2. Scope</h2>
{_tbl(['Log source', 'Events'], [[_e(k), f'{v:,}'] for k, v in (rep.get('sources') or {}).items()], (1,))}
{_tbl(['Import', 'Kind', 'Events', 'First', 'Last'], [[_e(d['name']), _e(d['kind']), f"{d['events'] or 0:,}", _e(d['first']), _e(d['last'])] for d in rep.get('datasets') or []], (2,))}
<h2>3. ATT&amp;CK hunt packs</h2>
{_tbl(['Hunt', 'Technique', 'Severity', 'Hits'], [[_e(x['name']), _e(x['technique']), _sev(x['severity']), f"{x['hits']:,}"] for x in rep['packs']], (3,))}
{samples}
<h2>4. Sigma rules with matches</h2>
{_tbl(['Rule', 'Level', 'Technique', 'Hits'], [[_e(x['title']), _sev(x['level']), _e(x['technique']), f"{x['hits']:,}"] for x in rep['sigma']], (3,))}
<h2>5. Saved hunts</h2>
{_tbl(['Hunt', 'Hits', 'Query'], [[_e(x['name']), f"{x['hits']:,}", f"<code>{_e(x['query'])}</code>"] for x in rep['saved']], (1,))}
<h2>6. Indicator (IoC) matches</h2>
{_tbl(['Type', 'Indicator', 'Source', 'Events', 'First', 'Last'], [[_e(x['ioc_type']), _e(x['ioc_value']), _e(x['source']), f"{x['events']:,}", _e(x['first']), _e(x['last'])] for x in rep['iocs']], (3,))}
<h2>7. ATT&amp;CK techniques observed</h2>
{_tbl(['Technique', 'Name', 'Tactic', 'Rules'], [[_e(t['technique']), _e(t['name']), _e(t['tactic']), t['rules']] for t in rep['techniques']], (3,))}
<h2>8. Most-involved entities</h2>
{_tbl(['Type', 'Value', 'Detections'], [[_e(e['type']), _e(e['value']), e['detections']] for e in rep['entities']], (2,))}
<h2>9. Log coverage</h2>
<p class="muted">{rep['coverage']['days']} day(s) in the period. Days without logs are blind spots.</p>
{_tbl(['Source', 'Events', 'Days with logs', 'Days missing'], [[_e(r['source']), f"{r['events']:,}", r['days_with_logs'], f"<b style='color:#c4122f'>{r['missing']}</b>" if r['missing'] else '0'] for r in rep['coverage']['rows']], (1, 2, 3))}
<h2>10. SOC alert queue</h2>
<p>{a['open']} open alerts (critical {a['open_by_severity']['critical']}, high {a['open_by_severity']['high']}, medium {a['open_by_severity']['medium']}) · {a['cases_open']} open of {a['cases_total']} cases · MTTA {_e(_mins(a['mtta_min']))} · MTTR {_e(_mins(a['mttr_min']))}</p>
<h2>11. Recommendations and SOAR playbook</h2>
<p>{_e(rec.get('summary', ''))}</p>{rec_html or '<p class="muted">No SOC-tool changes needed.</p>'}
{('<h2>Notes</h2><ul>' + ''.join(f'<li>{_e(e)}</li>' for e in rep['errors']) + (f"<li>Not run (time budget): {_e(', '.join(map(str, rep['skipped'])))}</li>" if rep['skipped'] else '') + '</ul>') if rep['errors'] or rep['skipped'] else ''}
<footer>{_e(' · '.join(x for x in (th['org'], th.get('footer') or b.get('author_mark') or '', th.get('contact'), th.get('address')) if x))} · Produced offline with {_e(th.get('app') or 'the portal')} · Recommendations only — nothing was executed in other tools.{f'<p>{_e(th["notice"])}</p>' if th.get('notice') else ''}</footer>
</main></body></html>"""


# ------------------------------------------------------------------ PDF (reuses the branded report engine)

def to_pdf(rep, brand=None):
    import report_pdf as rp
    if not rp.AVAILABLE:
        raise RuntimeError("PDF reports need reportlab:  pip install reportlab  (or use the HTML report and print it)")
    from reportlab.lib.units import mm
    from reportlab.platypus import (BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Spacer)
    import io

    b = dict(rp.BRAND)
    b.update({k: v for k, v in (brand or {}).items() if v is not None})

    class HuntPDF(rp._Report):
        def __init__(self):
            super().__init__({"kind": "hunt", "findings": []},
                             {"ref": f"{b['doc_prefix']}-HUNT-{datetime.now():%Y%m%d-%H%M}"}, "", b)
            self.title = "Threat Hunting Report"

        def build(self):
            buf = io.BytesIO()
            doc = BaseDocTemplate(buf, pagesize=rp.A4, leftMargin=rp.MARGIN * mm, rightMargin=rp.MARGIN * mm,
                                  topMargin=22 * mm, bottomMargin=17 * mm, title=rp._clean(f"{b['brand_name']} {self.title}"))
            frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="m", leftPadding=0, rightPadding=0)
            doc.addPageTemplates([PageTemplate(id="tg", frames=[frame], onPage=self._page)])
            p, a = rep["period"], rep["alerts"]
            s = [Spacer(1, 8 * mm), self._logo(28 * mm), Spacer(1, 5 * mm),
                 Paragraph(rp._esc(b["brand_name"]), self.st["TGTitle"]),
                 Paragraph(rp._esc(self.title), self.st["TGH1"]),
                 self._kv([("Period (event time)", f"{p['from']} -> {p['to']}"), ("Generated", rep["generated"]),
                           ("Verdict", rep["summary"]["verdict"].upper()), ("Events hunted", f"{rep.get('events', 0):,}"),
                           ("Reference", self.meta["ref"]), ("Classification", b["classification"])]),
                 Spacer(1, 4 * mm)]
            s += self._h1("Executive summary") + self._bullets(rep["summary"]["lines"])
            s += self._h1("Scope") + [self._table(["Log source", "Events"], [[k, f"{v:,}"] for k, v in (rep.get("sources") or {}).items()] or [["-", "0"]], [0.7, 0.3])]
            if rep.get("datasets"):
                s += [Spacer(1, 3 * mm), self._table(["Import", "Kind", "Events", "First", "Last"],
                                                     [[d["name"], d["kind"], f"{d['events'] or 0:,}", d["first"] or "", d["last"] or ""]
                                                      for d in rep["datasets"][:40]], [0.32, 0.12, 0.12, 0.22, 0.22], True)]
            s += self._h1("ATT&CK hunt packs") + [self._table(
                ["Hunt", "Technique", "Severity", "Hits"],
                [[x["name"], x["technique"], self._chip(x["severity"], 20 * mm), f"{x['hits']:,}"] for x in rep["packs"]],
                [0.55, 0.15, 0.17, 0.13])]
            for x in [x for x in rep["packs"] if x["hits"]][:12]:
                s += [Paragraph(rp._esc(f"{x['name']} ({x['technique']}) - {x['hits']:,} hits"), self.st["TGH3"])]
                s += [Paragraph(rp._esc(_row_text(r, 8), 600), self.st["TGCode"]) for r in x["sample"][:3]]
            s += self._h1("Sigma rules with matches") + ([self._table(
                ["Rule", "Level", "Technique", "Hits"],
                [[x["title"], self._chip(x["level"] if x["level"] in self.SEV else "medium", 20 * mm), x["technique"], f"{x['hits']:,}"]
                 for x in rep["sigma"]], [0.55, 0.17, 0.15, 0.13])] if rep["sigma"] else [self._p("No Sigma rule matched.")])
            s += self._h1("Saved hunts") + ([self._table(["Hunt", "Hits", "Query"], [[x["name"], f"{x['hits']:,}", x["query"]] for x in rep["saved"]],
                                                         [0.3, 0.1, 0.6])] if rep["saved"] else [self._p("No saved hunts.")])
            s += self._h1("Indicator (IoC) matches") + ([self._table(
                ["Type", "Indicator", "Source", "Events", "Last seen"],
                [[x["ioc_type"], x["ioc_value"], x["source"] or "", f"{x['events']:,}", x["last"] or ""] for x in rep["iocs"][:60]],
                [0.1, 0.34, 0.2, 0.12, 0.24])] if rep["iocs"] else [self._p("No known-bad indicators were seen.")])
            s += self._h1("ATT&CK techniques observed") + ([self._table(
                ["Technique", "Name", "Tactic", "Rules"], [[t["technique"], t["name"], t["tactic"], t["rules"]] for t in rep["techniques"]],
                [0.15, 0.45, 0.28, 0.12])] if rep["techniques"] else [self._p("None.")])
            s += self._h1("Most-involved entities") + ([self._table(
                ["Type", "Value", "Detections"], [[e["type"], e["value"], e["detections"]] for e in rep["entities"]],
                [0.2, 0.6, 0.2])] if rep["entities"] else [self._p("None.")])
            s += self._h1("Log coverage") + [self._p(f"{rep['coverage']['days']} day(s) in the period; days without logs are blind spots."),
                                             self._table(["Source", "Events", "Days with logs", "Days missing"],
                                                         [[r["source"], f"{r['events']:,}", r["days_with_logs"], r["missing"]] for r in rep["coverage"]["rows"]],
                                                         [0.4, 0.2, 0.2, 0.2])]
            s += self._h1("SOC alert queue") + self._bullets([
                f"Open alerts: {a['open']} (critical {a['open_by_severity']['critical']}, high {a['open_by_severity']['high']}, "
                f"medium {a['open_by_severity']['medium']})", f"Cases: {a['cases_open']} open of {a['cases_total']}",
                f"MTTA {_mins(a['mtta_min'])}, MTTR {_mins(a['mttr_min'])}"])
            rec = rep["recommendations"]
            s += self._h1("Recommendations and SOAR playbook") + [self._p(rec.get("summary", ""))]
            for t in rec.get("tools") or []:
                s += [Paragraph(rp._esc(t["name"]), self.st["TGH2"])]
                s += [self._table(["Priority", "Recommendation", "Automation"],
                                  [[r["priority"], Paragraph(f"<b>{rp._esc(r['title'])}</b><br/>{rp._esc(r['detail'], 700)}", self.st["TGCell"]),
                                    r["automation"]] for r in t["recommendations"]], [0.13, 0.67, 0.2])]
            art = rec.get("artefacts") or {}
            if art.get("soar_playbook"):
                s += [Paragraph("SOAR playbook (JSON)", self.st["TGH2"]),
                      Paragraph(rp._esc(art["soar_playbook"], 6000).replace("\n", "<br/>"), self.st["TGCode"])]
            bl = art.get("blocklist") or {}
            if bl.get("ips") or bl.get("domains"):
                s += [Paragraph("Block list", self.st["TGH2"]),
                      Paragraph(rp._esc(", ".join((bl.get("ips") or []) + (bl.get("domains") or [])), 3000), self.st["TGCode"])]
            s += self._end()
            doc.build(s, canvasmaker=rp._NumberedCanvas)
            return buf.getvalue()

    return HuntPDF().build()


def render(rep, fmt, brand=None):
    """-> (bytes, content_type, filename)"""
    stamp = f"{_day(rep['period']['from'])}_{_day(rep['period']['to'])}" if rep["period"]["from"] else "empty"
    if fmt == "md":
        return markdown(rep, brand).encode(), "text/markdown; charset=utf-8", f"threat-hunting-report_{stamp}.md"
    if fmt == "html":
        return to_html(rep, brand).encode(), "text/html; charset=utf-8", f"threat-hunting-report_{stamp}.html"
    if fmt == "pdf":
        return to_pdf(rep, brand), "application/pdf", f"threat-hunting-report_{stamp}.pdf"
    return json.dumps(rep, default=str).encode(), "application/json", f"threat-hunting-report_{stamp}.json"
