# Firewall requirements for the SOC portal

The deployment server (**PORTAL**) needs the rules below so every portal feature works.
**There is no any / any rule.** Every rule names a source object, a destination object and exact ports.
Whatever is not listed is dropped by the firewall's own final (clean-up) deny. The spreadsheet version, with a status column for the firewall
team, is [`Firewall-Requirements-SOC-Portal.xlsx`](Firewall-Requirements-SOC-Portal.xlsx).

Offline mode stays on. The AI runs on PORTAL or your LAN, and the UI and reports load nothing from the internet.
The one internet exception is the **threat-intel reputation look-up** (`reputation_online: true`). It sends only
public indicators (IPs, domains, URLs, hashes and CVE ids) over HTTPS to the sources you have API keys for.

## Address objects

| Object | What it is |
|---|---|
| `PORTAL` | Deployment server (this portal) |
| `SOC_LAN` | Analyst workstations / SOC room LAN |
| `ADMIN_PC` | Server administrator workstation(s) |
| `DNS_INT` | Internal DNS resolver(s) |
| `NTP_INT` | Internal NTP server |
| `PROXY` | Outbound web proxy (if used) |
| `AI_HOST` | Local AI server (Ollama / LM Studio), if not on PORTAL |
| `MON_DEVICES` | Devices in Systems Monitor (servers, firewalls, switches) |
| `TRUSTED_NETS` | The CIDR ranges in Trusted Networks (only these can be discovery-scanned) |
| `SUSPECT_PC` | Windows PC / server where the forensic collector runs |
| `COLLECT_SHARE` | Evidence file share that receives collector zips (optional) |
| `TI_FQDNS` | Threat-intel FQDN group (see rules R10-R17) — api.abuseipdb.com, www.virustotal.com, otx.alienvault.com, urlhaus-api.abuse.ch, threatfox-api.abuse.ch, mb-api.abuse.ch, checkurl.phishtank.com, cve.circl.lu |

## Rules

| Rule | Priority | Direction | Source | Destination | Port | Protocol | Purpose | Setting |
|---|---|---|---|---|---|---|---|---|
| R01 | Required | Inbound | SOC_LAN | PORTAL | 8787 | TCP | Portal web UI + REST API (/api/*) + WebSocket (browser SSH): log / evidence uploads, Case Builder, reports | `port: 8787, host: "0.0.0.0"` |
| R02 | Required if feature used | Inbound | SOC_LAN | PORTAL | 80 | TCP | Redirect http:// to https:// | `http_redirect_port: 80` |
| R03 | Required | Inbound | ADMIN_PC | PORTAL | 22 | TCP | Server administration (SSH), updates, backups | `-` |
| R04 | Not required (live logs off) | Inbound | SIEM | PORTAL | 8787 | TCP | Live ingest API /api/live/ingest | `live_enabled: false` |
| R05 | Not required (live logs off) | Inbound | SIEM | PORTAL | 5514 | UDP+TCP | Live syslog receiver | `live_syslog_port: 0` |
| R10 | Required if feature used | Outbound | PORTAL | api.abuseipdb.com | 443 | TCP (HTTPS) | Reputation: AbuseIPDB (IP) | `abuseipdb_key` |
| R11 | Required if feature used | Outbound | PORTAL | www.virustotal.com | 443 | TCP (HTTPS) | Reputation: VirusTotal (IP, domain, URL, hash) | `virustotal_key` |
| R12 | Required if feature used | Outbound | PORTAL | otx.alienvault.com | 443 | TCP (HTTPS) | Reputation: AlienVault OTX (IP, domain, URL, hash) | `otx_key` |
| R13 | Required if feature used | Outbound | PORTAL | urlhaus-api.abuse.ch | 443 | TCP (HTTPS) | Reputation: URLhaus (URL, domain, IP, hash) | `abusech_key` |
| R14 | Required if feature used | Outbound | PORTAL | threatfox-api.abuse.ch | 443 | TCP (HTTPS) | Reputation: ThreatFox (IoCs) | `abusech_key` |
| R15 | Required if feature used | Outbound | PORTAL | mb-api.abuse.ch | 443 | TCP (HTTPS) | Reputation: MalwareBazaar (file hashes) | `abusech_key` |
| R16 | Required if feature used | Outbound | PORTAL | checkurl.phishtank.com | 443 | TCP (HTTPS) | Reputation: PhishTank (URLs) | `phishtank_enabled: true` |
| R17 | Required if feature used | Outbound | PORTAL | cve.circl.lu | 443 | TCP (HTTPS) | CVE details (CIRCL) | `circl_enabled: true` |
| R18 | Required | Outbound | PORTAL | DNS_INT | 53 | UDP+TCP | Name resolution for the threat-intel hosts | `-` |
| R19 | Required | Outbound | PORTAL | NTP_INT | 123 | UDP | Time sync: evidence hashing time, timelines, report dates | `-` |
| R20 | Required if feature used | Outbound | PORTAL | PROXY | 3128 / 8080 (your proxy) | TCP | Threat-intel look-ups through the corporate proxy | `env HTTPS_PROXY=http://PROXY:port` |
| R21 | Required | Local (loopback) | PORTAL 127.0.0.1 | PORTAL 127.0.0.1 | 11434 (Ollama) / 1234 (LM Studio) / 8080 (llama.cpp) | TCP | AI agent installed locally on PORTAL | `base_url: "http://127.0.0.1:11434"` |
| R21A | Required if feature used | Outbound | PORTAL | AI_HOST | 11434 (or the AI server's port) | TCP | Only if the AI runs on a separate LAN server | `base_url: "http://AI_HOST:11434"` |
| R22 | Required if feature used | Outbound | PORTAL | MON_DEVICES | ICMP echo-request + TCP 22, 80, 443, 3389 + the extra check ports you set per device (write them here) | ICMP + TCP | Systems Monitor up / down checks (every 15 s) | `monitor_enabled: true` |
| R23 | Required if feature used | Outbound | PORTAL | MON_DEVICES | 22 (or the device's own SSH port) | TCP | Browser SSH from the portal to monitored devices | `device ssh_port` |
| R24 | Required if feature used | Outbound | PORTAL | TRUSTED_NETS | ICMP echo + 21, 22, 23, 25, 53, 80, 88, 110, 135, 139, 143, 389, 443, 445, 465, 514, 587, 636, 902, 993, 995, 1433, 1514, 1521, 2049, 3128, 3268, 3306, 3389, 5432, 5900, 5985, 6379, 8006, 8080, 8443, 9100, 9200, 10050, 27017 | ICMP + TCP | Systems Monitor → Scan trusted network (machine discovery) | `Trusted Networks list` |
| R25 | Required if feature used | Outbound | SOC_LAN | MON_DEVICES | 3389 (device RDP port) | TCP (+UDP 3389 optional) | Remote Desktop from the analyst PC to Windows devices (RDP button opens mstsc via the launcher, or a .rdp file; the connection does not pass through the portal) | `rdp_enabled: true` |
| R26 | Required if feature used | Outbound | PORTAL | MON_DEVICES | 21, 22, 23, 25, 53, 80, 88, 110, 135, 139, 143, 389, 443, 445, 465, 514, 587, 636, 902, 993, 995, 1433, 1514, 1521, 2049, 3128, 3268, 3306, 3389, 5432, 5900, 5985, 6379, 8006, 8080, 8443, 9100, 9200, 10050, 27017 + the device's extra check ports | TCP | Optional: open-services scan of monitored machines (TCP connect every 10 min, no log-in). Not shown on the dashboard | `monitor_services: true (default false)` |
| R27 | Required if feature used | Outbound | PORTAL (or PROXY) | raw.githubusercontent.com, lolbas-project.github.io, www.cisa.gov, nvlpubs.nist.gov, www.cert-in.org.in | 443 | TCP (HTTPS) | Knowledge Library → expert knowledge packs (MITRE ATT&CK, CISA KEV, LOLBAS, NIST SP 800-61 / 800-86, CERT-In Directions) | `Admin clicks Download on the Knowledge Library page` |
| R28 | Required if feature used | Outbound | SUSPECT_PC | COLLECT_SHARE | 445 | TCP (SMB) | Forensic collector (EXE / MSI) copies the finished .zip to an evidence share | `TG-Collect -Destination \\server\share` |
| R30 | Optional (install / update only) | Outbound | PORTAL | github.com, codeload.github.com | 443 | TCP (HTTPS) | Portal updates (git pull) | `-` |
| R31 | Optional (install / update only) | Outbound | PORTAL | pypi.org, files.pythonhosted.org | 443 | TCP (HTTPS) | Python package for PDF reports (reportlab) | `-` |
| R32 | Optional (install / update only) | Outbound | PORTAL | archive.ubuntu.com, security.ubuntu.com (or your internal mirror) | 80, 443 | TCP | OS packages: tesseract-ocr (OCR), openssh-client, OS security updates | `-` |

Use **FQDN objects** for the threat-intel hosts. These services sit behind CDNs and their IP addresses change.
If PORTAL must use the corporate proxy, set `HTTPS_PROXY=http://PROXY:port` in the portal's service
environment (rule R20). Then either exclude the threat-intel hosts from TLS inspection, or add the proxy CA to
the server's CA store.

## Server host firewall (ufw on PORTAL)

The same rules for the portal server itself, again without any / any: `scripts/portal-host-firewall.sh`.
Fill in the addresses at the top, preview with `sudo DRY_RUN=1 bash scripts/portal-host-firewall.sh`, then
apply with `sudo bash scripts/portal-host-firewall.sh`. Default policy: deny incoming, deny outgoing.
The local AI needs no rule (loopback); the script reminds you to keep it on 127.0.0.1.
Without a proxy, threat-intel rules use today's IPs of the TI hosts, so re-run it daily with `--ti-only`.

## Checks after the rules are in place

| # | Check | Command / action | Expected |
|---|---|---|---|
| 1 | Portal reachable from SOC LAN | `From an analyst PC: open http(s)://PORTAL:8787` | Login page; top bar shows '🔒 Offline · 🌐 Intel' |
| 2 | Threat-intel reachable | `curl -sS -o /dev/null -w '%{http_code}\n' https://otx.alienvault.com/api/v1/pulses/subscribed` | 401 or 403 (reached the service; no key in this test). Timeout = blocked |
| 3 | Every TI host | `for h in api.abuseipdb.com www.virustotal.com otx.alienvault.com urlhaus-api.abuse.ch threatfox-api.abuse.ch mb-api.abuse.ch checkurl.phishtank.com cve.circl.lu; do curl -s -o /dev/null -m 8 -w "$h %{http_code}\n" https://$h/; done` | An HTTP code for each host (not 000) |
| 4 | Through a proxy | `HTTPS_PROXY=http://PROXY:3128 curl -sI https://www.virustotal.com` | HTTP response; then add HTTPS_PROXY to the portal's service environment |
| 5 | Portal look-up | `Threat Hunting → Indicators (retro-hunt) → Reputation check → enter 8.8.8.8 → Check` | Verdict with one row per configured source |
| 6 | Nothing outside the list | `curl -m 5 https://example.com` | Blocked / timeout (dropped by the firewall's final deny; no any / any rule exists) |
| 7 | Local AI | `curl -s http://AI_HOST:11434/api/tags` | JSON model list (skip if AI runs on PORTAL) |
| 8 | Time sync | `timedatectl | grep synchronized` | System clock synchronized: yes |
