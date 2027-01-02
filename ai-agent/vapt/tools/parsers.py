"""Normalize each tool's raw output into the portal's common finding schema.

A parser takes ``(tool, raw_text, outfile_text, target)`` and returns a list of
``Finding`` objects. ``raw_text`` is stdout+stderr; ``outfile_text`` is the
content the tool wrote to its ``{outfile}`` (JSON/JSONL/XML), when it uses one.

Parsers never crash the scan: on any error they fall back to a single summary
finding, so an unrecognised version of a tool still shows up in the report.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET

from ..scanner.models import Finding

CAT = "External tool"

_SEV = {"critical": "critical", "high": "high", "medium": "medium", "low": "low",
        "info": "info", "informational": "info", "warning": "low", "unknown": "info"}


def _sev(v, default="info") -> str:
    return _SEV.get(str(v or "").strip().lower(), default)


def _mk(tool, sev, title, evidence="", affected="", desc="", rec="") -> Finding:
    return Finding(
        title=title[:180], severity=_sev(sev), category=f"{CAT}: {tool['name']}",
        description=desc or title, evidence=str(evidence)[:2000], affected=affected,
        recommendation=rec, confidence="Medium", check=f"tool:{tool['key']}",
        references=[x for x in [tool.get("owasp"), tool.get("cis")] if x])


def _lines(text):
    return [ln.strip() for ln in (text or "").splitlines() if ln.strip()]


def _json_lines(text):
    for ln in _lines(text):
        try:
            yield json.loads(ln)
        except (ValueError, TypeError):
            continue


# --------------------------------------------------------------------------- #
# Generic fallbacks
# --------------------------------------------------------------------------- #
def summary(tool, raw, out, target):
    body = (out or raw or "").strip()
    if not body:
        return []
    head = "\n".join(_lines(body)[:40])
    return [_mk(tool, "info", f"{tool['name']} output for {target['host']}",
                evidence=head, affected=target["host"],
                desc=f"{tool['name']} ran against {target['host']}. Review the evidence for issues.")]


def lines_hosts(tool, raw, out, target):
    hosts = _lines(out or raw)
    if not hosts:
        return []
    return [_mk(tool, "info", f"{tool['name']}: {len(hosts)} host(s) discovered for {target['host']}",
                evidence=", ".join(hosts[:60]) + (" …" if len(hosts) > 60 else ""),
                affected=target["host"],
                desc="Subdomains / hosts discovered. Confirm each is in scope before testing.")]


# --------------------------------------------------------------------------- #
# Specific tools
# --------------------------------------------------------------------------- #
def nmap_xml(tool, raw, out, target):
    findings = []
    try:
        root = ET.fromstring(out or raw)
    except ET.ParseError:
        return summary(tool, raw, out, target)
    for host in root.findall("host"):
        addr = (host.find("address").get("addr") if host.find("address") is not None else target["host"])
        open_ports = []
        for port in host.findall("./ports/port"):
            st = port.find("state")
            if st is None or st.get("state") != "open":
                continue
            svc = port.find("service")
            name = svc.get("name", "") if svc is not None else ""
            ver = " ".join(x for x in [svc.get("product", ""), svc.get("version", "")] if x) if svc is not None else ""
            open_ports.append(f"{port.get('portid')}/{port.get('protocol')} {name} {ver}".strip())
            for scr in port.findall("script"):
                sid, outp = scr.get("id", ""), scr.get("output", "")
                if re.search(r"VULNERABLE|CVE-\d{4}-\d+", outp):
                    findings.append(_mk(tool, "high", f"nmap {sid}: possible vulnerability on {addr}:{port.get('portid')}",
                                        evidence=outp.strip()[:800], affected=f"{addr}:{port.get('portid')}",
                                        rec="Confirm and patch the affected service."))
        for scr in host.findall("./hostscript/script"):
            if re.search(r"VULNERABLE|CVE-\d{4}-\d+", scr.get("output", "")):
                findings.append(_mk(tool, "high", f"nmap {scr.get('id')}: host-level finding on {addr}",
                                    evidence=scr.get("output", "").strip()[:800], affected=addr))
        if open_ports:
            findings.append(_mk(tool, "info", f"nmap: {len(open_ports)} open port(s) on {addr}",
                                evidence="; ".join(open_ports[:40]), affected=addr,
                                rec="Close or firewall services that need not be exposed."))
    return findings or summary(tool, raw, out, target)


def nuclei_jsonl(tool, raw, out, target):
    findings = []
    for obj in _json_lines(out or raw):
        info = obj.get("info", {}) if isinstance(obj, dict) else {}
        findings.append(_mk(
            tool, info.get("severity", "info"),
            info.get("name") or obj.get("template-id", "nuclei finding"),
            evidence=obj.get("matched-at") or obj.get("host", ""),
            affected=obj.get("host", target["host"]),
            desc=info.get("description", "") or info.get("name", ""),
            rec=(info.get("remediation") or "")))
    return findings or ([] if (out or raw) else [])


def nikto_json(tool, raw, out, target):
    findings = []
    try:
        data = json.loads(out or raw)
        vulns = data[0]["vulnerabilities"] if isinstance(data, list) else data.get("vulnerabilities", [])
    except (ValueError, KeyError, IndexError, TypeError):
        return summary(tool, raw, out, target)
    for v in vulns:
        findings.append(_mk(tool, "low", (v.get("msg") or v.get("id", "Nikto finding"))[:160],
                            evidence=f"{v.get('method','GET')} {v.get('url','')}", affected=target["host"],
                            rec="Review the server configuration item flagged by Nikto."))
    return findings or summary(tool, raw, out, target)


def wpscan_json(tool, raw, out, target):
    findings = []
    try:
        data = json.loads(out or raw)
    except (ValueError, TypeError):
        return summary(tool, raw, out, target)
    for section in ("main_theme", "plugins", "themes"):
        block = data.get(section) or {}
        items = block.values() if isinstance(block, dict) else []
        for it in items:
            for v in (it.get("vulnerabilities") or []):
                findings.append(_mk(tool, "high", f"WordPress: {v.get('title','vulnerability')}",
                                    evidence=(it.get("slug", "") + " " + (v.get("references", {}).get("cve", [""])[0] if isinstance(v.get("references"), dict) else "")).strip(),
                                    affected=target["host"], rec="Update the affected plugin/theme/core."))
    iv = (data.get("interesting_findings") or [])
    for it in iv[:10]:
        findings.append(_mk(tool, "info", f"WPScan: {it.get('type','finding')}",
                            evidence=it.get("to_s", "")[:300], affected=target["host"]))
    return findings or summary(tool, raw, out, target)


def sqlmap_log(tool, raw, out, target):
    body = raw or ""
    if re.search(r"is vulnerable|sqlmap identified the following injection", body, re.I):
        m = re.findall(r"Parameter:.*|Type:.*|Title:.*", body)
        return [_mk(tool, "critical", f"SQL injection indicated on {target['host']}",
                    evidence="\n".join(m[:12])[:1200], affected=target["host"],
                    rec="Use parameterised queries / prepared statements; validate and escape input.")]
    if re.search(r"all tested parameters (do not appear|appear) to be|not injectable", body, re.I):
        return [_mk(tool, "info", f"SQLMap: no injection confirmed on {target['host']}",
                    evidence="SQLMap completed without confirming an injection point.", affected=target["host"])]
    return summary(tool, raw, out, target)


def ffuf_json(tool, raw, out, target):
    try:
        data = json.loads(out or raw)
        results = data.get("results", [])
    except (ValueError, TypeError):
        return summary(tool, raw, out, target)
    hits = [f"{r.get('status')} {r.get('url')}" for r in results]
    if not hits:
        return []
    return [_mk(tool, "info", f"Content discovery: {len(hits)} path(s) on {target['host']}",
                evidence="\n".join(hits[:60]), affected=target["host"],
                rec="Remove or protect content that should not be publicly reachable.")]


def httpx_json(tool, raw, out, target):
    findings = []
    for obj in _json_lines(out or raw):
        if not isinstance(obj, dict):
            continue
        tech = ", ".join(obj.get("tech", []) or [])
        findings.append(_mk(tool, "info", f"httpx: {obj.get('url','')} [{obj.get('status_code','')}]",
                            evidence=(obj.get("title", "") + (" | " + tech if tech else "")).strip(" |"),
                            affected=obj.get("host", target["host"])))
    return findings


def whatweb_json(tool, raw, out, target):
    try:
        data = json.loads(out or raw)
    except (ValueError, TypeError):
        return summary(tool, raw, out, target)
    rows = data if isinstance(data, list) else [data]
    techs = set()
    for row in rows:
        for plugin in (row.get("plugins") or {}):
            techs.add(plugin)
    if not techs:
        return summary(tool, raw, out, target)
    return [_mk(tool, "info", f"Technology fingerprint for {target['host']}",
                evidence=", ".join(sorted(techs)[:60]), affected=target["host"],
                rec="Hide version banners; keep exposed software patched.")]


def sslscan(tool, raw, out, target):
    body = raw or ""
    bad = []
    for proto in ("SSLv2", "SSLv3", "TLSv1.0", "TLSv1.1"):
        if re.search(rf"{re.escape(proto)}\s+enabled", body):
            bad.append(proto)
    weak = re.findall(r"Accepted\s+\S+\s+\d+\s+bits\s+(RC4|DES|3DES|NULL|EXPORT)\S*", body)
    findings = []
    if bad:
        findings.append(_mk(tool, "medium", f"Weak TLS/SSL protocol(s) enabled on {target['host']}",
                            evidence=", ".join(bad), affected=target["host"],
                            rec="Disable SSLv2/SSLv3/TLS1.0/1.1; allow only TLS 1.2+."))
    if weak:
        findings.append(_mk(tool, "medium", f"Weak cipher(s) accepted on {target['host']}",
                            evidence=", ".join(sorted(set(weak))), affected=target["host"],
                            rec="Remove RC4/DES/3DES/NULL/EXPORT ciphers."))
    return findings or [_mk(tool, "info", f"sslscan completed for {target['host']}",
                            evidence="No weak protocol/cipher flagged by sslscan.", affected=target["host"])]


def ssh_audit(tool, raw, out, target):
    body = raw or ""
    fails = re.findall(r"\(fail\)\s+(.*)", body)
    warns = re.findall(r"\(warn\)\s+(.*)", body)
    findings = []
    if fails:
        findings.append(_mk(tool, "medium", f"SSH weak configuration on {target['host']}",
                            evidence="\n".join(fails[:15])[:1000], affected=target["host"],
                            rec="Remove weak KEX/cipher/MAC algorithms; keep only strong ones."))
    if warns:
        findings.append(_mk(tool, "low", f"SSH configuration warnings on {target['host']}",
                            evidence="\n".join(warns[:15])[:1000], affected=target["host"]))
    return findings or [_mk(tool, "info", f"ssh-audit completed for {target['host']}",
                            evidence="No failed algorithm flagged.", affected=target["host"])]


PARSERS = {
    "summary": summary, "lines_hosts": lines_hosts, "nmap_xml": nmap_xml,
    "nuclei_jsonl": nuclei_jsonl, "nikto_json": nikto_json, "wpscan_json": wpscan_json,
    "sqlmap_log": sqlmap_log, "ffuf_json": ffuf_json, "httpx_json": httpx_json,
    "whatweb_json": whatweb_json, "sslscan": sslscan, "ssh_audit": ssh_audit,
}


def parse(tool, raw, out, target):
    fn = PARSERS.get(tool.get("parser") or "summary", summary)
    try:
        return fn(tool, raw, out, target)
    except Exception:  # noqa: BLE001 - a parser must never break the scan
        return summary(tool, raw, out, target)
