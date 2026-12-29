"""The Tech Guardians VAPT tool-kit: the full set of recommended open-source
tools, grouped by domain, with install hints and a readiness check.

The portal uses this to show, before a scan, which kit tools are present on the
machine (green) and which are missing (grey). None are mandatory — the built-in
Python checks and the offline Config Audit always run — but the kit makes the
assessment far deeper.

All tools are free / open-source (Apache-2.0, MIT, GPL, BSD). Use only against
systems you are authorised to test.
"""
from __future__ import annotations

import shutil

# key, name, category, candidate binaries, install hint, core?
VAPT_KIT = [
    # ---- Web / API ----
    ("sqlmap", "SQLMap", "Web / API", ["sqlmap"],
     "apt install sqlmap", True),
    ("nuclei", "Nuclei", "Web / API", ["nuclei"],
     "go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest", True),
    ("ffuf", "FFUF", "Web / API", ["ffuf"],
     "apt install ffuf  (or go install github.com/ffuf/ffuf/v2@latest)", True),
    ("gobuster", "Gobuster", "Web / API", ["gobuster"],
     "apt install gobuster", True),
    ("nikto", "Nikto", "Web / API", ["nikto", "nikto.pl"],
     "apt install nikto", True),
    ("zap", "OWASP ZAP", "Web / API", ["zaproxy", "zap.sh", "zap-baseline.py"],
     "apt install zaproxy  (or docker pull zaproxy/zap-stable)", False),
    ("wapiti", "Wapiti", "Web / API", ["wapiti"], "pipx install wapiti3", False),
    ("dalfox", "Dalfox", "Web / API", ["dalfox"],
     "go install github.com/hahwul/dalfox/v2@latest", False),
    ("commix", "Commix", "Web / API", ["commix"], "apt install commix", False),
    ("whatweb", "WhatWeb", "Web / API", ["whatweb"], "apt install whatweb", False),
    ("wafw00f", "wafw00f", "Web / API", ["wafw00f"], "apt install wafw00f", False),

    # ---- Network / Infrastructure ----
    ("nmap", "Nmap", "Network", ["nmap"], "apt install nmap", True),
    ("openvas", "OpenVAS / GVM", "Network", ["gvm-cli", "openvas", "gvmd"],
     "apt install gvm && gvm-setup  (Greenbone Vulnerability Management)", False),
    ("sslscan", "sslscan", "Network", ["sslscan"], "apt install sslscan", False),
    ("testssl", "testssl.sh", "Network", ["testssl.sh"],
     "apt install testssl.sh", False),
    ("ssh-audit", "ssh-audit", "Network", ["ssh-audit"],
     "apt install ssh-audit", False),
    ("snmp-check", "snmp-check", "Network", ["snmp-check"],
     "apt install snmp snmp-check", False),
    ("onesixtyone", "onesixtyone", "Network", ["onesixtyone"],
     "apt install onesixtyone", False),
    ("enum4linux", "enum4linux", "Network", ["enum4linux", "enum4linux-ng"],
     "apt install enum4linux", False),

    # ---- Network device config / compliance ----
    ("oscap", "OpenSCAP / ComplianceAsCode", "Compliance", ["oscap"],
     "apt install openscap-scanner ssg-base", False),
    ("batfish", "Batfish", "Compliance", ["batfish", "pybatfish"],
     "docker run batfish/allinone  (pip install pybatfish)", False),
    ("suzieq", "SuzieQ", "Compliance", ["suzieq-cli", "sq"],
     "pipx install suzieq", False),
    ("oxidized", "Oxidized", "Compliance", ["oxidized"],
     "gem install oxidized  (config backup/versioning)", False),
    ("napalm", "NAPALM", "Compliance", ["napalm"],
     "pipx install napalm  (multi-vendor network automation)", False),

    # ---- Mobile (APK / IPA) ----
    ("jadx", "JADX", "Mobile", ["jadx", "jadx-gui"],
     "apt install jadx  (Android decompiler)", False),
    ("apktool", "Apktool", "Mobile", ["apktool"],
     "apt install apktool", False),
    ("mobsf", "MobSF", "Mobile", ["mobsf", "mobsfscan"],
     "pip install mobsfscan  (or docker run opensecurity/mobile-security-"
     "framework-mobsf)", False),
    ("frida", "Frida", "Mobile", ["frida", "frida-ps"],
     "pipx install frida-tools", False),

    # ---- Monitoring / SIEM ----
    ("wazuh", "Wazuh agent", "Monitoring", ["wazuh-control", "wazuh-agentd"],
     "see https://documentation.wazuh.com (SIEM/XDR)", False),
]


def _present(bins):
    for b in bins:
        if shutil.which(b):
            return b
    return None


def check_kit() -> dict:
    """Return readiness: per-tool status + summary counts."""
    tools = []
    for key, name, cat, bins, hint, core in VAPT_KIT:
        found = _present(bins)
        tools.append({
            "key": key, "name": name, "category": cat, "core": core,
            "installed": found is not None, "binary": found or "",
            "install": hint,
        })
    core_total = sum(1 for t in tools if t["core"])
    core_ok = sum(1 for t in tools if t["core"] and t["installed"])
    total = len(tools)
    ok = sum(1 for t in tools if t["installed"])
    # group by category preserving order
    cats: dict[str, list] = {}
    for t in tools:
        cats.setdefault(t["category"], []).append(t)
    return {
        "tools": tools, "by_category": cats,
        "core_ok": core_ok, "core_total": core_total,
        "ok": ok, "total": total,
        "core_ready": core_ok == core_total,
    }
