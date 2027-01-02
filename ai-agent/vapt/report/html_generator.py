"""Self-contained HTML report for a VAPT assessment.

Groups findings by OWASP (WSTG / MASTG / API) and CIS mapping, shows the tool
coverage (what ran, what was skipped for being missing, what is advisory /
manual), and records the scope + written authorization. No external CSS/JS, no
network — safe to open offline and to archive with the engagement.
"""
from __future__ import annotations

import html
from datetime import datetime, timezone

from .. import config

SEV_ORDER = ["critical", "high", "medium", "low", "info"]
SEV_COLOR = {"critical": "#8e1b1b", "high": "#c0392b", "medium": "#d98324",
             "low": "#3a7bd5", "info": "#6b7785"}


def _e(v) -> str:
    return html.escape(str(v if v is not None else ""))


def _owasp_of(f) -> str:
    for r in f.get("references", []):
        if isinstance(r, str) and (r.upper().startswith("WSTG") or r.upper().startswith("MASTG")
                                   or r.upper().startswith("API") or "OWASP" in r.upper()):
            return r
    return "Unmapped"


def _cis_of(f) -> str:
    for r in f.get("references", []):
        if isinstance(r, str) and "CIS" in r.upper():
            return r
    return ""


def _group(findings, keyfn):
    out: dict[str, list] = {}
    for f in findings:
        out.setdefault(keyfn(f) or "Unmapped", []).append(f)
    return dict(sorted(out.items(), key=lambda kv: kv[0]))


def _sev_rank(f):
    try:
        return SEV_ORDER.index((f.get("severity") or "info").lower())
    except ValueError:
        return len(SEV_ORDER)


def build_html(job: dict) -> str:
    r = job.get("result") or {}
    findings = sorted(r.get("findings", []), key=_sev_rank)
    counts = r.get("severity_counts", {})
    meta = r.get("meta", {})
    toolkit = meta.get("toolkit", {})
    auth = (toolkit.get("authorization") or {})
    brand = _e(config.BRAND_NAME)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    chips = "".join(
        f'<span class="chip" style="background:{SEV_COLOR[s]}">{s.upper()} {counts.get(s, 0)}</span>'
        for s in SEV_ORDER)

    # Authorization block
    auth_rows = ""
    if auth:
        auth_rows = f"""
      <div class="auth">
        <h3>Scope &amp; authorization</h3>
        <table>
          <tr><th>Assessor</th><td>{_e(auth.get('assessor'))}</td><th>Client / owner</th><td>{_e(auth.get('client'))}</td></tr>
          <tr><th>Authorization ref.</th><td>{_e(auth.get('reference'))}</td><th>Confirmed</th><td>{'Yes' if auth.get('confirmed') else 'No'}</td></tr>
          <tr><th>Targets in scope</th><td colspan="3">{_e(', '.join(auth.get('hosts', [])))}</td></tr>
          <tr><th>Authorised at</th><td colspan="3">{_e(auth.get('created'))}</td></tr>
        </table>
      </div>"""

    # Tool coverage
    def _cov_table(rows, cols):
        body = "".join("<tr>" + "".join(f"<td>{_e(row.get(c, ''))}</td>" for c in cols) + "</tr>" for row in rows)
        head = "".join(f"<th>{_e(c)}</th>" for c in cols)
        return f"<table><tr>{head}</tr>{body}</table>" if rows else "<p class='muted'>None.</p>"

    ran = toolkit.get("ran", [])
    skipped = toolkit.get("skipped", [])
    advisory = toolkit.get("advisory", [])
    coverage = ""
    if toolkit:
        coverage = f"""
      <h2>Tool coverage</h2>
      <h3>Tools run ({len(ran)})</h3>
      {_cov_table(ran, ['name', 'category', 'target', 'findings'])}
      <h3>Skipped — tool not installed ({len(skipped)})</h3>
      {_cov_table(skipped, ['name', 'reason', 'install'])}
      <h3>Advisory / manual — operator-driven, not run by the portal ({len(advisory)})</h3>
      {_cov_table(advisory, ['name', 'category', 'note'])}"""

    # Findings grouped by OWASP then CIS shown per finding
    owasp_groups = _group(findings, _owasp_of)
    sections = ""
    for cat, items in owasp_groups.items():
        cards = ""
        for f in items:
            cis = _cis_of(f)
            refs = " · ".join(_e(x) for x in f.get("references", []))
            cards += f"""
        <div class="finding">
          <div class="fhead"><span class="sev" style="background:{SEV_COLOR.get((f.get('severity') or 'info').lower(), '#6b7785')}">{_e((f.get('severity') or 'info').upper())}</span>
            <span class="ftitle">{_e(f.get('title'))}</span><span class="fcat">{_e(f.get('category'))}</span></div>
          <div class="fbody">
            <p>{_e(f.get('description'))}</p>
            {f'<p><b>Affected:</b> {_e(f.get("affected"))}</p>' if f.get('affected') else ''}
            {f'<p><b>Recommendation:</b> {_e(f.get("recommendation"))}</p>' if f.get('recommendation') else ''}
            {f'<pre>{_e(f.get("evidence"))}</pre>' if f.get('evidence') else ''}
            <p class="refs">{refs}{(' · ' + _e(cis)) if cis and cis not in refs else ''}</p>
          </div>
        </div>"""
        sections += f'<section><h3 class="owasp">{_e(cat)} <span class="n">{len(items)}</span></h3>{cards}</section>'

    if not findings:
        sections = "<p class='muted'>No findings were produced. A manual review is still recommended.</p>"

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{brand} — VAPT Toolkit Report — {_e(job.get('target'))}</title>
<style>
 :root{{--p:{config.COLOR_PRIMARY};--a:{config.COLOR_ACCENT};--l:{config.COLOR_LIGHT};--ink:{config.COLOR_INK}}}
 *{{box-sizing:border-box}} body{{font:14px/1.5 -apple-system,Segoe UI,Roboto,Arial,sans-serif;color:var(--ink);margin:0;background:#fff}}
 header{{background:var(--p);color:#fff;padding:22px 28px}} header h1{{margin:0;font-size:20px}} header .sub{{opacity:.85;font-size:12px;margin-top:4px}}
 .classif{{background:var(--a);color:#fff;text-align:center;font-weight:700;font-size:12px;letter-spacing:.06em;padding:4px}}
 main{{max-width:980px;margin:0 auto;padding:22px 28px}}
 h2{{color:var(--p);border-bottom:2px solid var(--l);padding-bottom:4px;margin-top:26px}}
 h3.owasp{{color:var(--p);margin:18px 0 8px}} h3.owasp .n{{background:var(--l);border-radius:10px;padding:1px 8px;font-size:12px;color:var(--p)}}
 .chip,.sev{{display:inline-block;color:#fff;border-radius:10px;padding:2px 9px;font-size:11px;font-weight:700;margin-right:6px}}
 table{{border-collapse:collapse;width:100%;margin:8px 0;font-size:13px}} th,td{{border:1px solid #dde3ea;padding:6px 8px;text-align:left;vertical-align:top}} th{{background:var(--l);color:var(--p)}}
 .auth table th{{width:130px}}
 .finding{{border:1px solid #e2e8f0;border-radius:8px;margin:8px 0;overflow:hidden}}
 .fhead{{background:#f7f9fc;padding:8px 10px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}}
 .ftitle{{font-weight:700}} .fcat{{margin-left:auto;color:#6b7785;font-size:12px}}
 .fbody{{padding:10px}} .fbody pre{{background:#0f1b2a;color:#e6edf3;padding:10px;border-radius:6px;overflow:auto;font-size:12px;white-space:pre-wrap}}
 .refs{{color:#6b7785;font-size:12px}} .muted{{color:#6b7785}}
 footer{{border-top:2px solid var(--l);margin-top:30px;padding:16px 28px;text-align:center;color:#6b7785;font-size:12px}}
 footer b{{color:var(--p)}}
</style></head><body>
<div class="classif">{_e(config.REPORT_CLASSIFICATION)} — VAPT Toolkit Assessment</div>
<header><h1>{brand} — VAPT Toolkit Report</h1>
  <div class="sub">Target scope: {_e(job.get('target'))} · Generated {now} · by {_e(job.get('actor'))}</div></header>
<main>
  <div class="summary"><h2>Summary</h2>{chips}
    <p class="muted">{_e(r.get('risk_rating',''))}{' · score ' + _e(r.get('risk_score')) if r.get('risk_score') is not None else ''} · {len(findings)} finding(s) · {len(ran)} tool run(s)</p>
  </div>
  {auth_rows}
  {coverage}
  <h2>Findings by OWASP / CIS mapping</h2>
  {sections}
</main>
<footer><b>{_e(config.AUTHOR_MARK)}</b><br>Automated results — confirm critical/high findings manually. Use only against systems you are authorised to test.</footer>
</body></html>"""
