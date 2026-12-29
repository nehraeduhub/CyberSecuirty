# 🛡️ AI Guardians SOC — offline SIEM log analysis platform

A **portable, offline cybersecurity analysis platform** with a professional web UI. Upload log
exports from your SIEM (CSV, JSON, JSON Lines, Windows Event XML, syslog, CEF/LEEF, firewall, VPN,
IDS, proxy, DNS, EDR, web) and it will:

- detect attacks with about 70 documented rules
- correlate events into incidents and reconstruct the attack timeline
- score user behaviour (UEBA)
- apply your **trusted networks, ISP addresses and assets** as context
- let a **local, uncensored AI model** investigate the evidence
- produce a **branded 15-section A4 PDF report**

**Offline mode is on by default** (`"offline_mode": true`):
- the AI server must run on this machine or your LAN (a public AI address is refused)
- the web UI and every report load nothing from the internet (fonts, logos and scripts are built in)

The one exception is **threat-intel reputation look-ups** (`"reputation_online": true`, the default). They use
the API keys saved in Settings (OTX, AbuseIPDB, VirusTotal, abuse.ch, PhishTank, CIRCL). Only public
indicators (IPs, domains, URLs, hashes, CVE IDs) are sent; private and Trusted Networks addresses are refused.

The top bar shows **🔒 Offline · 🌐 Intel**. Set `"reputation_online": false` for a fully air-gapped portal.

Where look-ups are used:
- **Log Analysis**: the reputation card (click, or automatic with `reputation_auto`)
- **Case Builder**: the case's hunt indicators are looked up automatically (`builder_reputation`, at most
  `builder_reputation_max` = 25 per build, cached for 24 h). The verdicts appear in the Reputation column
  of the forensic, e-mail and case-study reports.
- **Threat Hunting → Indicators (retro-hunt)**: a Reputation check box, and a 🌐 button on every indicator

Malicious results join the local IoC feed, which is matched in every later import and retro-hunt.

🧱 Firewall rules the deployment server needs: [docs/FIREWALL-REQUIREMENTS.md](docs/FIREWALL-REQUIREMENTS.md). No any / any rule. Host firewall for the server itself (ufw): `scripts/portal-host-firewall.sh`.
The same rules, with a status column for the firewall team, are in
[docs/Firewall-Requirements-SOC-Portal.xlsx](docs/Firewall-Requirements-SOC-Portal.xlsx).

📘 **Full guide: [docs/SIEM-ANALYSIS-GUIDE.md](docs/SIEM-ANALYSIS-GUIDE.md)** · 🐧 CPU-only Linux setup: [docs/LINUX-GUIDE.md](docs/LINUX-GUIDE.md)

![Dashboard](docs/screenshot-dashboard.jpg)

📑 Example report: [docs/sample-report.pdf](docs/sample-report.pdf), generated from the seven-source sample incident in `samples/siem/`.

| ✅ | Feature |
|---|---|
| 🖥️ | Runs a local, uncensored AI (Ollama, LM Studio, llama.cpp, KoboldCpp, Jan…) |
| 🦙 | Works with any open-source model: Dolphin, Llama, Qwen, Mistral, Phi… |
| ⚙️ | Talks to the local AI's API server (Ollama or OpenAI-compatible) |
| 🐍 | **Pure Python standard library**: nothing to build. Only the PDF export uses one optional library (`reportlab`) |
| 📄 | Analyzes Linux auth/syslog, Apache/Nginx, UFW/iptables, Windows events, shell history |
| 🛡️ | Detects ~30 attack patterns instantly (brute force, SQLi, Log4Shell, reverse shells, mimikatz…) mapped to MITRE ATT&CK |
| 🖥️ | **Live Linux host audit**: SSH, accounts, sudo, exposed services, firewall, kernel hardening, SUID, malware processes, cron backdoors, updates, plus the system's own logs |
| 🔎 | Attacker IP profiles, attack timeline, IOC extraction (IPs, URLs, domains, files, accounts) |
| ⚡ | **Instant local answers** without AI: response plan, firewall block commands (ufw/iptables/nftables/fail2ban/Windows), IOCs, explanations and fixes |
| 📥 | **SIEM ingestion**: streamed multi-file upload, automatic format and log-source detection, configurable field mapping, timestamp and time-zone normalisation, parse-failure reporting, evidence references to the original `file:line` |
| 🧭 | **Action taken and attack flow**: every event shows what the firewall, IDS, VPN, server or machine did (allowed, blocked, served HTTP 200, executed…), and every incident gets an attack path and a step-by-step flow (source → firewall → server → URL/path or command → outcome) in the GUI and the PDF |
| 🔗 | **Correlation and incidents**: actor-based linking across sources, ATT&CK kill-chain ordering, an attack timeline with evidence IDs, and a SOAR checklist (recommendations only) |
| 👤 | **UEBA**: explainable per-account baselines (hours, sources, hosts, privileges, peers), with thin-history detection |
| 🏢 | **Trusted Networks & Assets**: CIDR/IP inventory with precedence, import/export with preview, and a change history. Trust is context and never suppresses a finding |
| 🎨 | **Branding**: app and organisation names, logo (validated PNG/JPEG), colours and report labels, all editable in the UI. Hide it from the web UI with `"ui_show_branding": false`, and lock the Branding page with `"ui_hide_branding_page": true` in `config.json` |
| 🗂️ | **History**: every analysis is stored with its original logs (SHA-256), so you can open it again, re-analyse it with the current rules, download the logs or delete it. Retention by age or size |
| 🌐 | **Threat intelligence**: AlienVault OTX, AbuseIPDB, VirusTotal, abuse.ch URLhaus / ThreatFox / MalwareBazaar, PhishTank and CVE details from cve.circl.lu, for IPs, domains, URLs, file hashes and CVEs. Optional and only on request; internal and your own addresses are never sent |
| 📡 | **Live analysis window**: your SIEM forwards suspicious logs (HTTP webhook with token, or syslog UDP/TCP) and they are analysed continuously, with live alerts, action taken, a flagged event stream, incidents and snapshots to the History |
| 🔬 | **Forensics page**: one tab per attack type (type of attack, actions taken by devices, recommendations, further suggestions, ordered forensic steps, read-only collection commands) and a **visual attack diagram** per incident: attacker → gateway → server → URL/path → C2/exfiltration, coloured by outcome. Also in the PDF |
| 🟢 | **Trusted always green**: your networks, ISP addresses and assets are never shown as malicious, never listed as IOCs and never block targets. Their findings are still reported |
| 🧠 | **Learns from your data**: your true/false-positive verdicts, confirmed and reputation-malicious indicators (a local IoC feed) and earlier sightings feed into every new analysis and the AI's case file. Reviewable and removable; nothing is ever hidden |
| 📑 | **15-section A4 PDF report**: finding cards that paginate correctly, timeline, UEBA, trust context, ATT&CK, threat intelligence, risk, false positives, remediation, evidence appendix, limitations. Markdown export too |
| 💬 | Chat with the agent: exploits, hardening, Sigma/Splunk rules, attacker intent, CTFs |
| 🎯 | **Threat Hunting tab** (built into the main window): a searchable store of your whole SIEM history (CSV to date), a hunt query language, 27 ATT&CK hunt packs, saved and scheduled hunts, retro-hunting of new IoCs against old logs, Sigma rules, an ATT&CK coverage map and a read-only AI hunter |
| 📂 | **Every log type**: SIEM exports, Windows `.evtx` (read natively), Event XML/CSV, syslog, CEF/LEEF, firewall, VPN, IDS/NDR (Suricata, Zeek), proxy, DNS, EDR, web/WAF, cloud (AWS CloudTrail, Azure / Entra ID, Microsoft 365, GCP), Kubernetes audit, mail, DHCP, NetFlow, `.gz` and `.zip` archives — in both Log Analysis and Threat Hunting |
| 🧰 | **SOC tool recommendations**: for every analysis and EVTX case, what to configure in SOAR, NDR, EDR/XDR, SIEM, firewall/WAF/proxy/DNS, identity (IAM/PAM), email security, vulnerability management, threat-intel platform, deception and backup — with priorities, automation level, telemetry gaps and ready-to-paste Suricata rules, a Zeek Intel file, Splunk / Sentinel / Elastic queries, a block list and a SOAR playbook outline |
| 🪟 | **Offline EVTX forensics**: reads `Security.evtx`, `System.evtx`, Sysmon and PowerShell logs directly (no Windows needed), detects the domain-compromise chain (spray, Kerberoast, AS-REP, pass-the-hash, lateral movement, DCSync, NTDS dump, AdminSDHolder, log clearing…) and maps it to a 12-phase response playbook |

**Why it's fast:** the rule engine scans about 30,000 log lines per second and explains
every finding from an offline knowledge base, all without AI. The AI only receives a
compact summary (1–2 KB), the model stays loaded in RAM, repeated questions come from a
cache, and "thinking" models answer directly. Even CPU-only machines reply quickly.

---

## 🚀 Quick start (3 steps)

**1. Install a local AI server**: [Ollama](https://ollama.com/download) (recommended)

```bash
# Linux
curl -fsSL https://ollama.com/install.sh | sh
# macOS / Windows: download the installer from https://ollama.com/download
```

**2. Download an uncensored model** (one time)

```bash
ollama pull dolphin-phi        # 1.6 GB, fastest, runs on any laptop CPU
```

**3. Start the agent**

```bash
git clone https://github.com/nehraeduhub/CyberSecuirty.git
cd CyberSecuirty/ai-agent
./start.sh          # Linux / macOS
start.bat           # Windows (double-click)
# or simply:  python agent.py
```

Your browser opens **http://127.0.0.1:8787**. Click a sample log (for example `auth.log`),
press **⚡ Analyze**, then **🤖 AI Investigate**.

> The start scripts launch Ollama for you and download `dolphin-phi` on first run if
> you have no models. Use a different model with `AGENT_MODEL=dolphin3 ./start.sh`.

Only **Python 3.8+** is required. It's preinstalled on Linux and macOS; on Windows get it
from [python.org](https://www.python.org/downloads/) and tick "Add to PATH".

For **PDF reports**, install one library: `sudo apt install python3-reportlab` (Ubuntu/Debian)
or `pip install reportlab`. Everything else works without it.

---


### Fresh install on a new machine

Step-by-step for Windows (and Ubuntu) with Ollama or LM Studio, first-time setup, branding, moving data and LAN
access: **[docs/INSTALL-NEW-MACHINE.md](docs/INSTALL-NEW-MACHINE.md)**.

### Detection content

Every built-in rule, hunt pack and log family, generated from the code: 49 signature rules, 42 behaviour and
correlation rules (91 in total), 66 MITRE ATT&CK hunt packs and 18 log source families:
**[docs/DETECTION-CONTENT.md](docs/DETECTION-CONTENT.md)**.

### Sales deck and introduction video

[docs/AI-Guardians-SOC-Sales-Deck.pptx](docs/AI-Guardians-SOC-Sales-Deck.pptx) is a tab-by-tab sales presentation that ends with an appendix of the detection content. [docs/promo/AI-Guardians-SOC-Intro.mp4](docs/promo/AI-Guardians-SOC-Intro.mp4) is a 3-minute introduction with a voice-over. Both were designed and developed by RJ Nehra and the Tech Guardians team.

### Attack map picture

Forensics → **Attack map** shows the investigation as a **diagram**: your logo and organisation name in the header, the
numbered attack steps (ATT&CK tactics) joined by arrows, each step's techniques under it, and what is not established.
**⬇ PNG picture** saves it as an image for reports and presentations; **▦ Kill-chain grid** shows the full ATT&CK grid.

### Branding for administrators

Administrators always have **Branding** (sidebar, and **Users & access → Open Branding**). `"ui_hide_branding_page": true`
hides it from other accounts only; `"branding_locked": true` makes branding server-only (`config/branding.json`).

### Report downloads for administrators

With file downloads **off** (the default), administrators can still download the **reports the portal generates**:
the Log Analysis PDF / Markdown report, Collected Evidence Report, case study and case register, hunting and forensic
reports, Report Digest, SOC recommendations and playbooks. Raw evidence, uploaded files and data exports (CSV / JSON)
still follow **Users & access → Downloads**. Set `"report_download": "policy"` in the config to make reports follow that
setting for everyone too.

### Log Analysis: live progress, background run, AI only on request

* **⚡ Analyze** uses the portal's own offline rules engine (detections, UEBA, correlation, ATT&CK). It **never needs the AI**.
* **🤖 Analyze + AI review** runs the same analysis, then hands the result to the local AI (Ollama / LM Studio). On a
  finished analysis, **🤖 AI review** does the same at any time. If the AI is offline the button says so; the analysis is
  complete without it.
* Uploaded files are analysed **in the background on the server**. A progress card shows the stage (read events →
  evidence → correlate → score & ATT&CK → save & hunt), the file being read, events read, MB done / total, elapsed time
  and time left. You can open other pages or close the tab: the analysis keeps going and is saved in **History**;
  reopening Log Analysis picks the progress up again (or offers the finished result). One analysis runs at a time;
  more uploads wait in the queue. API: `POST /api/analyze-batch {"batch", "background": true}`, then
  `GET /api/analyze/job?id=` (add `&result=1` once finished) and `GET /api/analyze/jobs`.

## 🧰 Tools for reports, PDFs and images (OCR)

The portal runs without these tools, but it then **cannot read scanned PDFs or images**. The Case Library and Case
Builder then show "OCR not installed". Install everything with one command:

```bash
cd CyberSecuirty/ai-agent
sudo ./scripts/install-tools.sh                 # English + Hindi OCR
sudo ./scripts/install-tools.sh --lang "eng hin ben tam"   # more OCR languages
sudo ./scripts/install-tools.sh --office        # + LibreOffice for old .doc / .xls / .ppt
./scripts/install-tools.sh --check              # show what is installed
# then restart the portal
```

The script works with apt (Ubuntu / Debian), dnf / yum (RHEL / Rocky / Alma, where Tesseract comes from EPEL) and
zypper (openSUSE). `setup-linux.sh` runs it too.

| Tool | Ubuntu / Debian package | Used for |
|---|---|---|
| Tesseract OCR | `tesseract-ocr`, `tesseract-ocr-eng`, `tesseract-ocr-hin` | Scanned PDF pages, screenshots and photos (.png .jpg .tif .bmp .webp) |
| Poppler | `poppler-utils` | `pdftoppm` (PDF page → image for OCR), `pdftotext` (PDFs with a text layer) |
| pypdf | `python3-pypdf` or `pip install pypdf` | Normal PDF reports (CERT-In advisories, case reports) |
| ReportLab | `python3-reportlab` | Branded PDF reports (forensic, case study, hunting, e-mail) |
| Pillow | `python3-pil` | Logo on the Branding page |
| PyYAML | `python3-yaml` | Sigma rules in YAML |
| OpenSSH client | `openssh-client` | Browser SSH in Systems Monitor |
| OpenSSL | `openssl` | Self-signed HTTPS certificate |
| catdoc | `catdoc` | Old Word `.doc` / Excel `.xls` text for Report Digest (light) |
| LibreOffice (optional) | `install-tools.sh --office` | Best reader for old `.doc` / `.xls` / `.ppt` (about 300 MB) |

After the restart, the Case Builder shows **OCR: Tesseract (eng+hin)**.

**Server with no internet (air-gapped).**
1. On a machine with internet and the **same OS version**, download the packages:
   ```bash
   mkdir debs && cd debs
   apt-get download $(apt-cache depends --recurse --no-recommends --no-suggests --no-conflicts \
     --no-breaks --no-replaces --no-enhances tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin \
     poppler-utils python3-reportlab python3-pil python3-yaml | grep "^\w" | sort -u)
   ```
2. Copy the `debs` folder to the server (about 150 files, about 100 MB on Ubuntu 24.04) and install it:
   `sudo dpkg -i *.deb`.
3. Run `./scripts/install-tools.sh --check` to confirm.

For pypdf, run `pip download pypdf` on the internet machine. On the server, run `pip install --user pypdf-*.whl`.

## 🦙 Recommended models

| Model | Size | RAM | Notes |
|---|---|---|---|
| `dolphin-phi` | 2.7B | ~3 GB | Uncensored, **fastest**, good on CPU-only machines |
| `dolphin-mistral` | 7B | ~6 GB | Uncensored, better reasoning |
| `dolphin3` | 8B | ~6 GB | Uncensored (Llama 3.1 based), **best quality/speed balance** |
| `llama2-uncensored` | 7B | ~6 GB | Classic uncensored model |
| `qwen2.5:3b` / `llama3.2:3b` | 3B | ~3 GB | Not uncensored, but fast and strong at analysis |
| `qwen3:30b-a3b` | 30B MoE (3B active) | ~19 GB | Best quality at high speed on CPU machines with 32 GB+ RAM |

Switch models any time from the drop-down in the sidebar. Everything you've pulled
with `ollama pull` appears there automatically.

## 🔌 Using LM Studio, llama.cpp, KoboldCpp, Jan, vLLM…

Any OpenAI-compatible server works. Open **⚙️ Settings** in the UI → Provider
**OpenAI-compatible**, then set the URL:

| Server | URL |
|---|---|
| LM Studio | `http://127.0.0.1:1234/v1` (enable "Local Server") |
| llama.cpp `llama-server` | `http://127.0.0.1:8080/v1` |
| KoboldCpp | `http://127.0.0.1:5001/v1` |
| Jan | `http://127.0.0.1:1337/v1` |

Settings are saved to `config.json`. You can also use environment variables:
`AGENT_PROVIDER`, `AGENT_BASE_URL`, `AGENT_MODEL`, `AGENT_API_KEY`, `AGENT_HOST`, `AGENT_PORT`, `AGENT_TOKEN`.

---

## 💻 Command-line mode

```bash
python agent.py scan export.csv firewall.jsonl dns.json --pdf report.pdf   # SIEM exports, several at once
python agent.py scan /var/log/auth.log                    # instant rule-based scan
python agent.py scan access.log --ai --pdf incident.pdf   # + AI assessment + PDF report
python agent.py scan access.log --json > out.json
sudo python agent.py audit --pdf audit.pdf --client "ACME" --assessor "SOC team"   # Linux host audit
python agent.py set-password                              # web login with username + password instead of the token
python agent.py make-cert --port 443                      # HTTPS on port 443 with a self-signed certificate
python agent.py hunt-import /srv/siem-exports --name history   # load SIEM history for threat hunting
python agent.py hunt "event_id=4625 | count by src_ip" --from 30d
python agent.py evtx Security.evtx System.evtx --report case.md # offline domain-compromise forensics
python agent.py --port 9000 --model dolphin3 --no-browser
python scripts/benchmark.py                               # measure each model's speed
```

PDF branding (name, tagline, author line, colours) can be changed under `"report"` in
`config.json`. See `BRAND` in [`report_pdf.py`](report_pdf.py) for the keys.

## 🎯 Threat hunting and offline EVTX forensics

Open **Threat Hunting** in the left menu of the main window (direct link: `/#hunt`; the old `/hunt` address
redirects there). It sits next to **Log Analysis** (formerly "Threat Analysis"), which analyses one upload; Threat
Hunting searches your whole history. Everything stays local, in `data/hunt/events.db` (SQLite, owner-only).

**1. Load your history.** Export from your SIEM to CSV (any columns: the same auto-detection and field mapping
as the analyser) and import it once. Files already imported (same SHA-256) are skipped, so re-importing a
folder only adds new exports.

```bash
python3 agent.py hunt-import /srv/siem-exports --name "SIEM 2024-to-date"   # folders, CSV/JSON/syslog/.gz/.evtx
```

Or use the **Data & import** tab, or list folders in `"hunt_import_dirs"` in `config.json`; they are checked every
`"hunt_watch_minutes"` and new files are imported automatically.

**2. Hunt.** Examples of the query language (full help is in the window):

```
event_id=4625 src_ip=@external | dcount user by src_ip | where dcount >= 10 | sort -dcount
process=*\powershell.exe command~"-enc\s" last=30d
any_user=svc_* AND event_id in (4624, 4648) AND logon_type=3 | count by host
src_ip=203.0.113.0/24 | timechart span=1h count
mimikatz OR "net group"
```

`@external` means public addresses that are not in your trusted inventory; `@trusted`, `@internal`,
`@suspicious` and `@private` are also available. Click any IP, user or host in the results for its timeline.

| Tab | What it does |
|---|---|
| Hunt | queries, CSV export, entity timelines |
| ATT&CK hunt packs | 27 ready hunts (password spray, Kerberoasting, DCSync, beaconing, DNS tunnelling, webshells…) |
| Saved hunts | save a query, schedule it, and see only the rows that are new since the last run |
| Indicators | **retro-hunt**: when your IoC feeds change, the whole history is re-checked. Trusted networks are never reported |
| Sigma rules | drop Sigma YAML into `config/sigma/` (or paste it in) and run it against the history |
| ATT&CK coverage | which techniques your rules, packs and Sigma rules cover, and where the gaps are |
| AI hunter | asks the local model to investigate with read-only tools; every cited `[EV-id]` is checked against what the tools actually returned |
| EVTX forensics | upload `.evtx` files for an offline domain-compromise case |

**3. Offline EVTX forensics.** Copy the logs from the suspect machines (`C:\Windows\System32\winevt\Logs\`) and run:

```bash
python3 agent.py evtx Security.evtx System.evtx Microsoft-Windows-Sysmon%4Operational.evtx \
        --name "DC01 incident" --report case.md --xml xml-export/
python3 agent.py hunt "event_id=4662 dataset=\"DC01 incident\"" --csv dcsync.csv
```

The files are only read (SHA-256 before and after is in the report). The reader is pure Python, recovers
records from dirty or truncated logs, and also exports Event Viewer XML. The result gives a verdict, findings
with evidence references (`file#EventRecordID`), a timeline, a logon map, the accounts involved, gaps in log
coverage and the response playbook. Uploaded cases are kept in `data/evtx_cases/` and their events are added
to the hunting store.

**SOC tool recommendations.** Every Log Analysis result (and every EVTX case) ends with a
*SOC tool recommendations* card: per tool (SOAR, NDR, EDR/XDR, SIEM, firewall/WAF/proxy/DNS, identity, email,
vulnerability management, threat-intel platform, deception, backup) what to configure, how urgent it is
(Now / This week / Plan), whether it can be automated or needs analyst approval, and which findings it answers.
Missing telemetry becomes "tool to deploy" advice (e.g. no network logs -> NDR sensors). Ready-to-paste artefacts:
block list, Suricata rules, Zeek Intel file, Splunk SPL, Sentinel KQL, Elastic KQL, a hunt query and a
vendor-neutral SOAR playbook (JSON). It is also in the PDF (section 12) and the Markdown export. These are
recommendations only - nothing is pushed to another tool - and trusted networks are never in a block list.

**Your own handbook:** the playbook ships in `playbooks/domain_compromise.json`. To use your organisation's
domain-compromise handbook instead, save the same structure as `config/domain_playbook.json`; it overrides the
shipped one.

| `config.json` key | Default | Meaning |
|---|---|---|
| `hunt_retention_days` | `0` | delete hunting data older than this (0 = keep everything) |
| `hunt_max_gb` | `0` | size cap for the hunting store (0 = no cap) |
| `hunt_import_dirs` | `[]` | folders that are watched and imported automatically |
| `hunt_watch_minutes` | `15` | how often those folders are checked |
| `hunt_fulltext` | `true` | full-text index for word searches (turn off to save disk) |
| `hunt_retro_on_import` | `true` | check new events against your IoC feeds while importing |
| `hunt_agent_steps` | `8` | maximum tool calls for the AI hunter |

## 🔁 Duplicate-free imports, automatic playbooks, hunting report and new attack patterns

**Duplicate events are skipped on import.** Every event gets a fingerprint of its original record. When you import
logs again (or files that overlap, such as a rotated log plus its newer copy), only the *new* events are added; the
import result says `N new events, X duplicate events skipped`. Identical lines inside one log are real repeats and are
kept (the 2nd copy of a line is only new once). Events imported by older versions are fingerprinted once,
automatically. In Log Analysis, events repeated across the uploaded files of one analysis are counted once.

**Recommendations and SOAR playbooks show automatically** - on the dashboard ("Recommended actions now"), inside every
alert and case, and in the report. They include the SOAR playbook (JSON), block list, firewall / EDR / identity / SIEM
actions and ready-made Splunk / Sentinel / Elastic queries. Trusted networks are never put on a block list.
API: `GET /api/soc/recommend` (`?alert=ID`, `?case=ID`, or all open alerts).

**Threat hunting report** - "📄 Hunting report" on the Dashboard and on the Threat Hunting page. For a period of event
time (default: the last 30 days of imported data) it runs every ATT&CK hunt pack, Sigma rule, saved hunt and indicator
match, and adds: executive summary and verdict, scope, techniques and entities seen, log-coverage gaps (days without
logs per source), alert-queue KPIs (MTTA / MTTR) and the recommended response + SOAR playbook.
Download as **PDF** (branded), **HTML** (print-ready), **Markdown** or **JSON**:
`GET /api/soc/hunt-report?from=2026-10-01&to=2026-10-31&format=pdf|html|md|json`.

**More attack patterns.** Threat Hunting now has 58 ATT&CK hunt packs (31 new): AD reconnaissance, PsExec / WMI / WinRM /
Impacket, remote-access tools (AnyDesk, ngrok, ScreenConnect…), certutil/curl downloads, Run-key persistence, Office
spawning shells, ransomware notes, backup/database services stopped, browser credential theft, 4740 lockout storms,
Kerberos 4771 spraying, 4648 explicit credentials, GPO changes, MFA fatigue, inbox/forwarding rules, cloud-storage
exfiltration, authorized_keys / sudoers changes, history clearing, /tmp execution, container escape, crypto-mining,
Tor, SMB/RDP to the internet, non-standard-port C2, SSRF to cloud metadata, XXE / template injection, known VPN /
firewall CVE exploit paths, script uploads and WordPress brute force. Log Analysis has 26 matching new signature rules
(TG-WEB-010..015, TG-DISC-001, TG-LAT-002, TG-C2-001/002, TG-PER-004, TG-EXE-009, TG-MAL-003/004, TG-CRED-003/004,
TG-AUTH-009, TG-IAM-004, TG-EDR-001, TG-IDP-001/002, TG-EXF-003, TG-LNX-007..009), each with an explanation, impact,
recommendation and ATT&CK mapping. Auto-hunt runs the new packs on every import.

## 📚 Case Library — import CERT-In / incident / cyber-crime case reports

Open the **Case Library** tab and drop one or more PDF, HTML, TXT or MD reports on it. Each report is read **on this machine** and turned into a structured case:

- **Type of crime** (APT / espionage, ransomware, phishing, UPI / banking fraud, sextortion, data breach, defacement, DDoS and others), with a score for each candidate, the severity, and the **threat actor** and **malware / tools** named.
- **ATT&CK techniques** quoted in the report, plus any inferred from the attack patterns found (marked "inferred").
- **Attack patterns** and **weaknesses** that made the attack possible.
- **Indicators**: IPs, domains, URLs, hashes, emails, files, scheduled tasks and registry keys. **Assets**: hosts, domain accounts, internal IPs and the victim domain.
- The **timeline**, **recommendations**, **references** (CERT-In / CIVN / FIR / NCRP numbers), and legal sections. Sections quoted in the report are kept as they are; suggested IT Act / BNS sections are marked "verify with legal".
- **Related cases**: other cases that share an indicator, host or account. A "recurring" panel lists them across the library.

The same file is never imported twice (it is matched by SHA-256). You can correct the crime type and severity, add notes, untick an indicator to stop hunting it, re-analyse a case, or export it as Markdown or JSON. The original file stays downloadable.

**Hunting with case intelligence (imported logs only).** The indicators of every case go into the IoC feed `config/ioc/case-library.csv`, with source `CASE-<id>`. They are then matched automatically against every log you import. **🔎 Hunt for this case** checks the logs already imported for:
- the case indicators, raising an alert for each hit
- the case hosts and accounts
- the hunt packs for the case techniques

**Private addresses and anything in Trusted Networks are never used as indicators.** They are kept only as assets. To keep cases out of the feed, set `"cases_feed_enabled": false` in `config.json`.

**PDF reading and OCR.** Install the tools with `sudo ./scripts/install-tools.sh` (see
[Tools for reports, PDFs and images](#-tools-for-reports-pdfs-and-images-ocr)). Without them, a built-in reader handles
plain text PDFs, but not PDFs that use CID fonts or scanned pages. Images (PNG, JPG, TIFF, BMP, WEBP) and `.docx` files
are accepted too. On Windows, install Tesseract from UB Mannheim (default path `C:\Program Files\Tesseract-OCR`), plus
`pip install pypdfium2` to render PDF pages.

`ocr_enabled` (default `true`) and `ocr_languages` (`"auto"` = English, plus Hindi when installed, or for example `"eng+hin"`) are set in `config.json`.

Cases are stored in `data/cases/` (cases.db and the original files). This folder is git-ignored and readable only by the agent's user.

Routes:
- `POST /api/upload/case?name=` (octet-stream body)
- `GET /api/cases/list|stats|get|export|file`
- `POST /api/cases/update|delete|reanalyse|hunt`

## 🧩 Case Builder — evidence of a compromised system → case study + forensic report

Open the **Case Builder** tab when a system is compromised.

1. Give the case a title, and optionally the reference (CERT-In / CIVN), the system name and notes.
2. Upload everything you collected:
   - logs and `.evtx` files
   - memory and disk images
   - the WinAudit / systeminfo audit report
   - the CERT-In or other reports (PDF, scanned PDF, HTML, DOCX)
   - screenshots and phishing `.eml` files
3. Press **Build**. The work runs **in the backend**, one build at a time, and you can leave the page.

The page shows:
- the **elapsed time**
- the **time left** (estimated from the file sizes, then from the measured speed)
- the current stage, as a stepper
- a live console of **what the backend is doing**

The stages are:
1. **Intake & hashing**: SHA-256 of each file, and classification.
2. **Reports, images & OCR**: text from PDFs, scans, screenshots and email (headers and attachment hashes). The audit report becomes the system profile plus its findings: firewall, RDP, lockout, password age, guest account, SMB1, UAC, AV, updates, out-of-support software and risky listening ports.
3. **Log analysis**: stored in History, with alerts raised in the Alert Queue.
4. **EVTX forensics**: the domain-compromise detections.
5. **Threat hunting**: events indexed into the hunting store; duplicates are skipped.
6. **Intelligence extraction**: crime type, actors, malware, ATT&CK techniques and indicators.
7. **Memory / disk image search**: every indicator is searched in ASCII and UTF-16, with byte offsets. Limit: `builder_image_scan_gb`.
8. **Correlation**: timeline, attack flow, proof, evidence completeness and conclusions (proven, supported or not determined).
9. **Local AI narrative**: the local model writes each section from the facts only. **Every sentence that names an IP, domain, hash, technique, CVE, year or host that is not in the evidence is removed.** Without the AI (or with `case_builder_ai: false`), the text is written from rules.
10. **Reports**: the **Case study** (9 chapters, the same layout as the domain case study) and the **Forensic report**. The forensic report covers scope, evidence register with SHA-256, methodology, collection completeness, findings, timeline, indicators, conclusions, next steps, and an annexure of commands for missing evidence. Each comes as PDF, HTML and Markdown, plus `facts.json`.
11. **Case Library**: the result is added as a case and hunted against the imported logs. The case shows buttons for both reports.

As everywhere in the portal, **only imported evidence is analysed**: no live collection is done. **Private addresses and anything in Trusted Networks are never reported as indicators.** Evidence files are hashed again at the end to show they were not changed.

**What to collect / which forensics to do.** The **Collection & forensics guide** on the same tab gives:
- the golden rules (including the CERT-In 6-hour reporting and 180-day log retention)
- the order of volatility
- a prioritised checklist (P1 / P2 / P3) with read-only collection commands for Windows endpoints, domain controllers, Linux, network devices, email and web servers
- the analysis phases

Every build also lists which checklist items were provided and which are missing. The guide can be downloaded as Markdown.

Config (`config.json`):
- `case_builder_ai`: `true`
- `builder_max_upload_mb`: `8192`
- `builder_image_scan_gb`: `64`
- `ocr_enabled`: `true`
- `ocr_languages`: `"auto"`

Builds are stored in `data/cases/builds/` (git-ignored).

Routes:
- `POST /api/upload/builder?id=&name=` (octet-stream body)
- `GET /api/builder/list|get|guide|guide.md|file` (`guide` and `guide.md` take `?kind=email`)
- `GET /api/builder/register?format=json|csv|html|pdf&q=&kind=&status=&year=`
- `POST /api/builder/create|start|cancel|delete|remove_file` (`create` takes `"kind": "system"|"email"`)

### ✉️ E-mail forensics (phishing, spoofing, BEC), with NIC / gov.in mail

In the Case Builder, choose **E-mail incident**. The checklist below the form switches to what to collect for
an e-mail incident, including NIC (Zimbra) mail.

Upload:
- the original message: `.eml` (NIC / Zimbra webmail: ⋯ → *Show original* → download), Outlook `.msg`, or an `.mbox` export
- or press **Paste e-mail headers**
- the NIC / Zimbra mail logs, message trace, mailbox audit and inbox rules, and proxy / DNS logs, for correlation

The **E-mail forensics** stage checks, fully offline:
- **Delivery path**: the `Received` hops, oldest first, with delays, clock problems and the real origin server
- **Authentication**: SPF, DKIM and DMARC results and alignment, plus an offline DKIM body-hash (`bh=`) check that shows if the body was changed
- **Identity**: From / Reply-To / Return-Path mismatches, display-name tricks, free-mail senders and look-alike domains (punycode, typos, brand names)
- **NIC mail**:
  - a gov.in / nic.in sender whose first hop is not a NIC mail server is **spoofed**
  - domains that imitate gov.in or nic.in are flagged
  - Zimbra webmail and the `X-Originating-IP` client address are read
  - a genuine NIC message that carries a malicious link or attachment is flagged as a possible **account compromise**
- **Links**: the real target behind the shown text, shorteners, file-hosting sites and risky TLDs. Links are defanged (`hxxp`) in the reports.
- **Attachments**, examined statically and never opened: real file type, double extensions, macros, remote templates, PDF actions, RTF objects, HTML smuggling, and the contents of zip files (including password-protected ones)
- **Correlation with your logs**: Message-ID, sender, link domains, origin IP and attachment hash.
  This shows who else received the message, who opened the link, and the sender's log-ins (Zimbra `oip=`).

Government domains are never turned into block indicators. A spoofed government address is listed only as a
"search mailboxes, do not block" indicator.

The build produces a branded **E-mail forensic report** (PDF / HTML / Markdown). It has:
- an executive summary with a score meter
- one chapter per message: headers, checks, authentication, the NIC section, the delivery path, links, attachments, the reasons and the original headers
- indicators and ATT&CK techniques
- conclusions, actions and lessons (purge, block, password reset, inbox rules, reporting to NIC / CERT-In, Kavach)
- an evidence-completeness check

The case study is built as well.

Optional config: `email_protected_domains` lists your own domains, so that look-alikes of them are flagged.

### 🗂 Case register

Every build gets a register number, `{ORG}-CB-{YYYY}-{NNNN}` for systems and `{ORG}-EM-{YYYY}-{NNNN}` for e-mail
incidents. ORG is the initials of your organisation name in Branding.

The **Case register** panel lists every case ever built: type, case, system or mailbox, dates, status, type of crime,
severity, e-mail verdict, IoCs, analyst and reports. You can search and filter it, and export it as CSV, HTML or PDF.

Deleting a build removes its evidence copy and reports. The register keeps the record, marked *deleted*, with who
deleted it and when.

### 🎨 Portal branding on every report

The logo, organisation name, colours, contact, address, footer, notice and classification from **Branding** are applied to:
- the case study, forensic report and e-mail forensic report
- the case register
- the threat hunting report
- the analysis PDF

The logo is embedded in each file, so the reports open offline.

## 📑 Report Digest — any report → conclusion, short report, handy report (.docx)

**Reports → Report Digest.** Drop in any report: one made by this agent or by someone else, typed or handwritten.

| Format | How it is read |
|---|---|
| PDF | Text layer (pypdf / pdftotext); scanned pages go through OCR |
| Word `.docx` `.odt` `.rtf` | Built-in reader |
| Old Word `.doc` | LibreOffice (`install-tools.sh --office`) or catdoc |
| Excel `.xlsx` `.ods` `.csv` | Built-in reader with column statistics |
| Old Excel `.xls` | LibreOffice or xls2csv (catdoc) |
| PowerPoint `.pptx` | Built-in reader, slide by slide |
| Old PowerPoint `.ppt` | LibreOffice |
| Images `.png` `.jpg` `.tif` `.bmp` `.webp` | OCR (Tesseract, English + Hindi): photos, scans, handwritten notes |
| `.txt` `.md` `.html` `.json` `.log` | Built-in reader |

Everything runs on this machine, in the background, one report after another. The portal writes three outputs:

* **Conclusion.** One paragraph:
  * the author's own conclusion if the report has one
  * the severity spread, for example "2 critical, 4 high, 5 medium, 3 low"
  * the overall risk and the priority action
* **Short report.** It contains:
  * a summary
  * the key findings: titled findings such as "3.1 SQL Injection (Critical)" first, highest severity first
  * what the data shows, for spreadsheets (for example "6 of 8 items are still open, including 3 critical / high")
  * key numbers, a timeline and recommendations
  * the indicators and ATT&CK techniques mentioned
* **Handy report.** The report on one page: one line, 5–6 key points, "Do this now" actions and an at-a-glance table.

**Local AI.** When the local AI (Ollama / LM Studio) is reachable, it writes the wording. Every AI sentence or bullet
that names a number, date, IP, domain, hash or ID that is not in the uploaded report is removed. Without AI, the rules
text is used, so the feature also works with no model.

**Review and finalise.** Edit the title, conclusion, summary, findings, key points and actions. For handwriting or a
poor scan, the portal warns when OCR read fewer than 70 % of the words cleanly. Open **Extracted text**, correct it and
press **Re-run with this text**. **✔ Finalise** locks the digest. The document then says "reviewed and finalised by the
analyst".

**Download** as Word (.docx) in four versions:
* **Full digest**: all three outputs
* **Conclusion**
* **Short report**
* **Handy report**

Each file has the portal branding: logo, organisation name, colours, classification, footer and page numbers. It opens
in MS Word, LibreOffice and Google Docs. Uploaded reports and digests are kept in `data/digests/` (git-ignored), and
every upload, finalise and delete is written to the audit log.

Settings in `config.json`:
* `digest_ai` (default `true`): let the local AI write the wording
* `digest_max_upload_mb` (default `150`): largest report that can be uploaded

API routes:
* `POST /api/upload/digest?name=&ai=1`
* `GET /api/digest/list|get|text|file?part=brief|conclusion|short|handy`
* `POST /api/digest/update|rerun|cancel|delete`

## 👥 Users, roles and privileges (administrators)

* **First administrator.** Open **Users & access** and create the first account. It must be an administrator. From
  then on everyone signs in with their own user name and password (at least 10 characters); the access token and the
  old single login stop working. An existing single login (`username` / `password_hash` in the config) is moved into
  the user store automatically as an administrator.
* **Roles.** **Administrator** (everything), **Analyst** (view, analyse, library, monitor, RDP / SSH, vulnerability
  assessment) and **Viewer** (read only). Tick extra privileges or remove some per user: `view`, `analyse`, `library`,
  `monitor`, `remote`, `vapt`, `download`. `evidence` and `admin` belong to administrators only.
* **Only administrators** manage users, branding, settings and trusted networks, download knowledge packs and see the
  evidence uploaded to Case Builder. The server checks every request; hiding the buttons is only for convenience.
* Disabling a user, changing their role or password signs them out at once. The last active administrator cannot be
  removed. Everyone can change their own password (**Password** next to the user name). Every change is in the audit
  log. Users are kept in `data/users/users.json` (salted PBKDF2 hashes only).
* Locked out? `python agent.py set-password` on the server resets (or creates) an administrator.

### 🚫 No file downloads

* By default **nothing can be downloaded** from the portal: case files, Case Builder outputs, report digests, history
  logs, exports, `.rdp` files. Reports are read **inside the portal** (PDF viewer, "👁 Read"). The server refuses
  every download (HTTP 403), whatever the browser sends.
* **Users & access → File downloads**: *Off* (default), *Administrators only*, or *Users with the download privilege*.
* The only exception is the RDP launcher for users with the `remote` privilege.

## 📖 Knowledge Library — the AI answers from your own documents

* **Upload** your department policy, the **CERT-In recommendations for compromised systems**, SOPs, playbooks,
  standards, reports and log extracts (PDF, scanned PDF, Word, Excel, CSV, text, HTML, images). Pick the type:
  *Department policy / SOP*, *CERT-In advisory*, *Playbook*, *Framework*, *Report*, *Log extract*.
* The AI Analyst also searches, automatically:
  * every Case Library report, Case Builder report and text evidence, Report Digest and stored log analysis
  * the imported log events, for any IP, hash, domain or host named in the question
  * **built-in expert playbooks**: SOC triage, incident response plan, threat hunting by ATT&CK tactic, Windows
    forensic artefacts, CERT-In reporting (`knowledge/*.md`; add your own `.md` files there)
* **Policy first.** Department policy and CERT-In documents are always given to the AI. It is told to check every
  recommendation against them, name the clause it comes from, and flag what in the case breaks the policy.
* **Cited answers.** Every answer ends with *Sources from your library* and cites excerpts like `[2]`. If the AI
  engine is not running, the portal still answers with the best-matching passages from the library.
* **Expert modes** (AI Analyst → Expert): SOC analyst, threat hunter, incident response planner, forensic
  examiner, malware analyst, policy & compliance (GRC), VAPT / red team. Untick *Answer from my library* for a
  general answer.
* **Expert knowledge packs** (administrators, one-time download, firewall rule R27): MITRE ATT&CK Enterprise and ICS,
  CISA Known Exploited Vulnerabilities, LOLBAS, NIST SP 800-61r3 and 800-86, CERT-In Directions 2022. They are stored
  and searched offline. On an air-gapped server, download the JSON / PDF elsewhere and drop it into *Add to the
  library*; ATT&CK, KEV and LOLBAS JSON files are recognised automatically.
* Search is a local full-text index (SQLite FTS5, BM25) in `data/library/`. Nothing leaves the server.

### 💬 Ask this case (Case Library)

Open a case in the Case Library and type a question in **Ask this case** ("How did the attacker get in?", "Which
accounts were used?", "What does our policy require?"). The answer comes only from that case's report, its Case
Builder reports and uploaded evidence, plus the policy and CERT-In guidance, with citations.

### 🔒 Case Builder evidence stays on the server

Uploaded evidence is kept in `data/cases/builds/<id>/evidence/` until the build is deleted. Only administrators see
the file list and can view a file **inside the portal** (text, PDF, images; binary evidence shows its SHA-256 only).
Each view is written to the audit log.

### 🔬 Forensics tab: stored forensic data

The Forensics tab always lists the stored forensic data: log analyses (**Open forensics** loads one), EVTX forensic
cases, and Case Builder forensic and e-mail reports (read inside the portal).

## 🧰 Forensic collector (EXE / MSI) and Endpoint Activity

### Collect from the suspected computer

`collector/` holds a read-only triage collector for Windows (PowerShell 5.1, Windows 10 / 11 / Server 2016+):

| File | Use |
|---|---|
| `collector/dist/TG-Collect.exe` | Double-click (asks for administrator rights) or run from a prompt. The script is embedded. |
| `collector/dist/TG-Collect.msi` | Installs to *Program Files\TG Forensic Collector* with a Start-menu entry. Silent collection at install: `msiexec /i TG-Collect.msi /qn COLLECT=1 CASEREF="INC-42" DEST="\\soc-server\collections"` (runs as SYSTEM; for GPO / SCCM / Intune / psexec). |
| `collector/TG-Collect.ps1` | The same collector without the EXE: `powershell -ExecutionPolicy Bypass -File TG-Collect.ps1` |

Administrators can also take the files from the portal: **Endpoint Activity → Forensic collector**.

```
TG-Collect.exe -CaseRef INC-42 -Examiner "A. Analyst" -Destination \\soc-server\collections
   -OutRoot D:\Evidence   -Days 30 (event logs of the last 30 days only)   -TraceTarget 10.1.1.1
   -NoHives (skip registry hives)   -NoZip   -Quiet
```

It writes `C:\TG-Forensics\<PC>_<UTC time>\` and a `.zip` with its SHA-256, and changes nothing else on the computer:

* **system and domain**: OS, time zone, boot time, users, sessions, whether the PC is **in a domain or a workgroup**
  (domain, role, domain controller, Azure AD / hybrid join, GPO result, trusts), local administrators
* **network and traffic route**: IP configuration, **routing table and default routes**, **tracert** to the gateway,
  DNS servers, logon server and `-TraceTarget`, connections with the owning program, DNS cache, ARP, proxy, VPN,
  firewall, Wi-Fi profiles, shares, hosts file
* **software**: installed programs with install date (machine and every user), Store apps, hotfixes,
  **install / uninstall history** (MsiInstaller events), new services, drivers, scheduled tasks, autoruns, WMI
* **activity**: **downloads with the web address they came from** (Zone.Identifier), programs run (Prefetch,
  UserAssist, BAM), recent files, PowerShell history, USB devices and plug-in events, processes with SHA-256, recycle bin
* **browsers**: Chrome, Edge, Brave, Opera, Vivaldi and Firefox history and download databases of every user
* **event logs** (.evtx): Security, System, Application, PowerShell, Sysmon, RDP, Defender, Task Scheduler, WMI,
  BITS, firewall, DNS client, SMB, WinRM, NTLM, AppLocker …
* **registry**: SYSTEM, SOFTWARE, SAM, SECURITY, Amcache, NTUSER.DAT / UsrClass.dat, SRUM (locked files are copied
  with `esentutl` / a shadow copy)
* `manifest.json` (SHA-256 of every file, steps, errors) and `chain-of-custody.txt`

Rebuild: `collector/build.sh` on Linux (`apt install gcc-mingw-w64-x86-64 wixl`) or `collector/build.ps1` on Windows
(MinGW-w64 + WiX v3). The binaries are not code-signed: sign them with your certificate, or antivirus may warn. Firewall
rule R28 is needed only for `-Destination` to a share.

### Endpoint Activity tab

* **Collected systems.** Drop the collection `.zip`. The portal extracts it safely (no paths outside the folder, no
  links, zip-bomb limits), and shows in plain words:
  * the computer, **domain or workgroup**, OS, time zone, who collected it and when, the zip's SHA-256
  * **What needs attention**: remote-access tools installed, downloaded, run or connected out; hacking tools; suspicious
    PowerShell; suspicious autoruns; Defender off or excluded paths; more than one default route; hosts-file entries
  * tabs: **Timeline**, **Installed**, **Install / uninstall history**, **Downloaded**, **Used / run**,
    **Network & route** (default routes, tracert hops, connections by program with external / private / trusted class,
    DNS, proxy, VPN, hosts), **Browser history**, **USB**, **Persistence**, **Security & accounts**,
    **Files & PowerShell**
  * its event logs become an **EVTX forensic case** and are indexed for Threat Hunting, so alerts and hunts work on them
  * the summary is added to the **Knowledge Library**, so the AI Analyst can answer questions about the computer
* **From imported logs.** The same plain view for logs already imported, per computer and period: installed
  (MSI, services, scheduled tasks), uninstalled, downloaded (Sysmon, BITS, proxy downloads of executables), programs run
  (4688 / Sysmon 1), PowerShell script blocks, network destinations, DNS look-ups, logons, security changes and USB.
* **📄 Collected Evidence Report** for every collection (**👁 View report**, **⬇ PDF / HTML / Markdown**, also in the
  Reports hub): findings in priority order — **P1 act now** (attacker or remote-access tools, hidden persistence,
  protection off), **P2 investigate**, **P3 record** — each with what to do, the key questions, the evidence behind each
  priority, the chain of custody (zip SHA-256 and every file's SHA-256 from the collector manifest) and next steps.
  Administrators can always download it, like every report the portal generates (see below). The "What needs attention" list is grouped the same way.
* **Domain contact** tab (new collections): the `nltest /sc_verify` secure-channel result, NETLOGON 5719 events by
  month (boots where no domain controller answered), every network the PC has joined with its type (wired, Wi-Fi, mobile
  broadband, VPN), category and first / last connection, and the profile-folder ↔ account SID map. A domain PC that joined
  a non-domain Wi-Fi, mobile or VPN network is flagged. Membership is not contact: compare the dates with the attack dates.
* Addresses in your Trusted Networks are shown as *trusted* and are never flagged.

## 🗂 Reports hub, compromised systems inventory and one-click questions

The **Reports** tab now starts with every report the portal holds:

* **Compromised systems inventory**: one row per system named in a Case Library report, a Case Builder case study, an
  EVTX case or a TG-Collect collection, worst severity first, with type, verdict, activity dates, its reports, its
  status and the next step (collect evidence → build the case study). Click a system to list its reports.
* **All reports**: case studies, Case Library reports, EVTX cases, collections, digests and log analyses, with a filter.
  Each has:
  * **❓ Key questions** — the standard questions of a compromise case answered in one click: domain member during the
    attack, user account, first / last activity, way in, persistence, C2, credentials, lateral movement, data leaving,
    log coverage, indicators, fixes. Case Builder cases answer from their evidence facts with the evidence tag
    (Direct / Supporting / Inference / Not established); EVTX cases from their findings; other reports with the best
    matching passage of the report (works without the AI).
  * **🤖 AI answers all questions** and **💬 Ask** — the AI answers only from that report, its evidence and your policy /
    CERT-In documents, cites the passages and tags each answer. With the AI off, the most relevant passages are shown.
  * **👁 Read** and **🗺 Attack map**.
* **Ctrl + K** (or **/**) anywhere: type a page name and press Enter to jump to it.

### 🗺 Attack map (Forensics)

The **Forensics** tab opens with an attack map of any investigation — log analysis, EVTX case, Case Builder case or
endpoint collection. It is the ATT&CK kill chain from Reconnaissance to Impact: tactics seen are red and numbered as
steps, with their techniques and where each was seen; tactics with no record are grey. Initial Access, Execution,
Persistence, C2 and Exfiltration with no record are listed as **Not established** — absence of a record is not proof.

### 📘 Case study format

Case studies follow the handbook format: classification bands, cover with the attack picture and the author line
(**Branding → Author title**, e.g. "Master in Cyber Security"), contents, *case at a glance* with the key questions
table, a dated timeline strip, the attack flow, ATT&CK table with *Not established* rows, domain proof, log coverage and
domain contact, indicators, lessons as cards and a back cover. Every finding carries its evidence tag.

### 📚 C2 compromise library and hunt packs

* `knowledge/c2-compromise-playbook.md`: C2 over web services, lure → fake updater → masqueraded task, browser stealers,
  collection order, domain membership vs contact (5719, nltest, AD objects, ProfileList, NetworkList, SRUM, SetupAPI),
  forensics, containment cautions, the key questions and CERT-In 6-hour reporting. The AI Analyst reads it.
* New hunt packs: `HP-T1102-FB` (Firebase / Telegram / Discord / paste / tunnel C2), `HP-T1036-ONEDRIVE` (updaters in
  the wrong folder), `HP-T1053-MASQ` (tasks posing as updates), `HP-T1204-LURE`, `HP-T1539` (cookie / password theft),
  `HP-T1105-STAGE`, `HP-NETLOGON-5719`, `HP-T1071-RARE`.
* The collector also saves NETLOGON events, network profiles, profile SIDs, `NetSetup.LOG`, `setupapi.dev.log`, the
  secure-channel test and non-Microsoft scheduled-task XML.

## 🛡 Vulnerability Assessment (VA / VAPT)

The Tech Guardians VAPT portal is built in as the **Vulnerability Assessment** tab, with the same windows:
**Web / Network Scan** (VA or VAPT with the penetration-test scope confirmation, sector, client, options),
live **progress**, the **report** (risk, score, A–F grade, OWASP coverage, findings with evidence, CWE, CVSS and
remediation, sector PT recommendations) with a branded **PDF** and JSON, offline **Config Audit** of router / switch /
firewall configurations, **Kit Readiness** and the list of **Assessments**. It needs no extra Python package (a
standard-library HTTP and DNS client replaces `requests` / `dnspython`); reportlab builds the PDF. Installed Kali tools
(nmap, nikto, nuclei, sqlmap…) are used automatically: `vapt/install-vapt-kit.sh`.

Every scan needs the authorisation tick and the **vapt** privilege (administrators and analysts). In offline mode the
scanner connects only to the target you enter; switch off **Settings → Vulnerability Assessment may scan public targets**
to allow LAN targets only. Details: [docs/VULNERABILITY-ASSESSMENT.md](docs/VULNERABILITY-ASSESSMENT.md).

## 🛡️ SOC dashboard, alert queue and systems monitor

The portal opens on the **SOC Dashboard** (Tech Guardians theme: navy, orange and green; 🌓 switches to night mode).
Everything on it comes from **imported logs**. The portal does not watch live logs.

* **Dashboard.** Shows:
  * open alerts by severity, alerts raised today, MTTA (time to first triage) and MTTR (time to close)
  * open cases, events in the hunting store, and systems up / down
  * a 14-day alert chart, priority alerts, systems down now, top ATT&CK techniques and the most-alerted users, hosts and IPs
  * a **log-coverage heat map** (source × day). A striped cell means no logs that day, which is a blind spot.
  * the result of every import
* **Alert Queue.** Every detection lands here:
  * log analyses (`analysis`)
  * EVTX forensic cases (`evtx_case`)
  * **auto-hunt on import** (`hunt_pack`, `sigma`, `saved_hunt`, `ioc`). Every import into the hunting store, whether
    from the UI, `agent.py hunt-import` or a watch folder, is hunted at once, on the new events only. The hunt runs all
    ATT&CK hunt packs, all Sigma rules, the enabled saved hunts and the indicator matches.
  * An alert that is still open and seen again is **updated, not duplicated**. Re-importing the same logs adds nothing.
  * Triage: filters, bulk status and owner, notes, and an activity history per alert. "Hunt this entity" jumps to the
    hunting page with the query ready.
* **Cases.** Group alerts into a case. Each case has an owner, severity, a response checklist (scope → contain →
  evidence → eradicate → recover → lessons learned / CERT-In), notes and a mandatory closure note. Closing a case also
  closes its alerts as true or false positive.
* **Systems Monitor** (new tab). Shows whether each of your systems is up or down right now:
  * Add devices one by one, or import a CSV
    (`ip,name,label,category,role,location,group,access,rdp_user,rdp_port,ssh_user,ssh_port,check_ports,critical`).
    The DC-kit `devices.json` also imports as it is. Export the list as CSV.
  * Checks run every 15 s: ICMP ping first, then TCP to the SSH port and 443 / 80 / 22 / 3389. A refused connection
    still means the host is up. A device turns **DOWN** only after 2 missed checks in a row.
  * **Custom name.** Give any server a name of your own (`label`, e.g. "Main Web Server", "Payroll App"), in the
    Add / Edit dialog or in the scan results. The card, search, history and SOC dashboard show it; the host name and
    IP stay underneath.
  * Each device card shows a status stripe, its category icon, role and site tags, how long it has been up or down,
    latency, availability and a sparkline. The page also has an up / down history and a **⛶ full-screen** mode for
    the SOC wall screen.
  * Open services are **not** shown on the dashboard. The optional port scan (`monitor_services: true`, default off)
    only records opened / closed ports in the history; firewall rule R26 is needed only then.
  * The list is kept in `data/monitor/devices.json`, and state changes in `data/monitor/events.jsonl`.
* **Remote access per device: RDP or SSH.** Each device has a **Remote access** setting:
  * **Auto** (default): Windows machines get **RDP only**, and SSH is skipped. A machine counts as Windows when its
    role, name or model points to Windows (domain controller, workstation, PC, Exchange, IIS, Hyper-V, SQL Server…), or
    when port 3389 is open. Linux servers and network devices (firewall, router, switch) get SSH.
  * **RDP only**, **SSH only**, **RDP + SSH** or **None** (monitor only).
  * The trusted-network scan sets it from the open ports: 3389 → RDP, 22 → SSH.
  * Devices show only the buttons that apply. The server also refuses SSH to an RDP-only device.
* **🖥 RDP button: opens Remote Desktop straight away.** No `.rdp` file and nothing to install.
  * When you use the portal on the Windows PC where it runs (`http://127.0.0.1:8787`), the RDP button starts
    `mstsc /v:IP[:port]` itself — exactly like Win + R → `mstsc /v:IP` → OK. You only click Connect and type the
    password. The address comes from the Systems monitor list and is checked strictly; mstsc is started without a shell.
    Turn it off with `"rdp_direct_launch": false`.
  * From another PC (the portal on a server), the server cannot open a window on your screen. The command is copied
    and a panel shows the three steps: **Win + R**, **Ctrl + V**, **Enter**. The same command works in `cmd`.
  * Optional for those analysts: the one-click helper (**optional one-click helper** on the Systems page, allowed for
    users with the `remote` privilege even when downloads are off). Run `RDP-Launcher-Install.cmd`
    for the current Windows user (no admin rights): it puts `tg-rdp.ps1` in `%LOCALAPPDATA%\TechGuardians` and
    registers `tgrdp://` under `HKCU\Software\Classes`. Remove it with `RDP-Launcher-Install.cmd /uninstall`.
  * The launcher accepts only `tgrdp://host[:port]/[?user=…]` (strict pattern check) and never runs the link as a
    command. Drives, printers, smart cards and COM ports are **not shared** with the remote host; the clipboard is on
    (`rdp_clipboard`). The connection goes straight from the analyst PC to the device (firewall rule R25). Every RDP
    use is written to the audit log.
* **Browser SSH.** The **>_ SSH** button opens a terminal in a new tab, using xterm.js 5.5 from `static/vendor`, MIT
  licensed.
  * The agent runs the system `ssh` client in a pseudo-terminal: `sudo apt install -y openssh-client`. Linux and macOS
    only.
  * The password, key passphrase and host-key question are typed in the terminal and go straight to ssh. The portal
    never sees or stores them.
  * Host keys are kept in `data/ssh/known_hosts`. For key login, put a key in `data/ssh/.ssh/`.
  * Limits:
    * signed-in users only
    * same-origin WebSocket only (no cross-site hijacking)
    * only devices in the monitor list
    * `-F /dev/null`, no agent, port or X11 forwarding, no ProxyCommand
    * at most 8 sessions, closed after 30 idle minutes
  * The start and end of every session are written to the audit log (not the keystrokes).

Settings in `config.json`:

| Setting | Default | Meaning |
|---|---|---|
| `alert_queue_enabled` | `true` | Analyses, EVTX cases and imports raise alerts |
| `auto_hunt_on_import` / `auto_hunt_sigma` | `true` | Hunt every import (packs, Sigma, saved hunts, IoCs) |
| `monitor_enabled` / `monitor_interval` | `true` / `15` | Systems monitor and its check interval (seconds) |
| `ssh_enabled` / `ssh_max_sessions` / `ssh_idle_minutes` | `true` / `8` / `30` | Browser SSH |
| `rdp_enabled` / `rdp_clipboard` | `true` / `true` | RDP button (.rdp file) and clipboard in RDP sessions |
| `monitor_services` / `monitor_services_interval` | `true` / `600` | Open-service scan of each machine and how often (seconds) |
| `netscan_max_hosts` / `netscan_workers` | `4096` / `64` | Trusted-network scan: addresses per scan, parallel probes |
| `analysis_to_hunt` | `true` | Log Analysis uploads are also imported into the hunting store (auto-hunt + retro-hunt) |

### 🔍 Discover machines in your Trusted Networks

**Systems Monitor → 🔍 Scan trusted network.**

* Only networks listed under **Trusted Networks** can be scanned. A smaller range inside them is also allowed, for
  example `10.10.20.0/24`.
* Each address gets one ICMP ping and a TCP connect to about 40 common service ports. It also gets a reverse-DNS
  name. There is no exploitation and no log-in attempt.
* The portal guesses a **role** from the open ports and the host name: Domain controller, Web server, App server,
  DB server, Mail server, File server, Firewall and others.
* You type the machine name, confirm or change the role, tick **critical** and press **+ Add selected to monitor**.
* Every device has a **role**. The Systems page shows role chips with up / down counts and a role filter. The SOC
  dashboard shows the same role breakdown.
* API routes:
  * `GET/POST /api/monitor/scan`
  * `POST /api/monitor/scan/stop`
  * `POST /api/monitor/scan/add`
* Every scan is written to the audit log. On the firewall, allow ICMP and the scanned TCP ports from the portal to
  your trusted networks.

### 🎯 Threat hunt advisor (Log Analysis)

Every Log Analysis result now has a **🎯 Threat hunt advisor** card.

* It says whether a hunt is needed: **Urgent**, **Recommended**, **Routine** or **Not needed**, and why.
* It gives numbered steps:
  * **Scope**: every host and account each external attacker IP touched.
  * **Confirm**: the ATT&CK hunt packs for the techniques found.
  * **Next stage**: what attackers usually do next.
  * **Retro-hunt** of the extracted indicators.
* **▶ Run** opens Threat Hunting with the query or pack ready.
* Uploaded logs are imported into the hunting store automatically (`analysis_to_hunt`). This means the auto-hunt and
  the alert queue run on them too.

### ⚠️ "Error: not found" after an update

The web page is read fresh on every request, but the Python code is only loaded when `agent.py` starts. After
`git pull`, **restart the portal** (stop `agent.py` and start it again, or `systemctl restart` your service).

If the page and the server are different builds, a red banner at the top says so. A missing API route then says
"restart the portal" instead of a bare "not found".

## 🔍 What it detects

| Category | Examples |
|---|---|
| Brute force | SSH/Windows password guessing, **successful login after brute force** (likely compromise), invalid users |
| Web attacks | SQL injection, XSS, path traversal, command injection, Log4Shell, scanners (sqlmap, nikto, gobuster…), `.env`/`.git` probes, directory enumeration |
| Network | Port scans from firewall logs |
| Post-exploitation | `curl \| bash`, reverse shells, encoded PowerShell, mimikatz/LSASS dumping, crypto miners, binaries in `/tmp` |
| Persistence & privilege | New accounts, admin group changes, cron/scheduled tasks, `authorized_keys`, unauthorized sudo |
| Anti-forensics | Log deletion, `history -c`, Windows audit log cleared (1102) |

Rules live in [`detector.py`](detector.py) as plain regexes, so it's easy to add your own.

## 🎒 Make it fully portable (USB stick)

1. Copy the `ai-agent` folder to the USB drive.
2. Store the models on the drive too: set `OLLAMA_MODELS=/path/to/usb/models`
   (Windows: `set OLLAMA_MODELS=E:\models`) before `ollama serve` / `ollama pull`.
3. On any machine with Python and Ollama, run `start.sh` / `start.bat` from the drive.

## 🔒 Security notes

- The agent listens on `127.0.0.1` only by default, so other machines can't reach it.
- **To open it on the host IP:** set `"host": "0.0.0.0"` (or the server's IP) in `config.json`, or run
  `python agent.py --host 0.0.0.0`. Other computers then need the **access token** to sign in.
  It is generated on first start, printed in the terminal, and stored in `config.json`.
  **To sign in with a username and password instead**, run `python3 agent.py set-password` and restart
  (only a salted hash is stored; `python3 agent.py remove-password` goes back to the token). Use
  this only on a trusted LAN/VPN, or turn on **HTTPS**: `python agent.py make-cert --port 443` (or your own
  certificate via `"tls_cert"` / `"tls_key"`). Details: [docs/LINUX-GUIDE.md](docs/LINUX-GUIDE.md).
- Requests from other websites are blocked (Host header + JSON content-type checks), so a
  malicious page can't drive your agent or change its settings.
- Log content is always HTML-escaped in the UI, so attacker-controlled log lines can't
  run scripts in your browser.
- **Sessions** are signed, expiring, HttpOnly/SameSite=Strict cookies (Secure on HTTPS) in both password
  and token mode. Repeated wrong passwords lock the address out for a while. To end every session on
  every browser, use **Sign out everywhere**.
- Every response carries a strict nonce-based Content-Security-Policy and the usual security headers
  (frame-ancestors, nosniff, no-referrer, HSTS on HTTPS). Request bodies are size-checked before they are read, and slow
  clients are timed out.
- `config/`, `data/` and uploads are owner-only (0700, files 0600). `config.json` is written atomically.
- The local AI URL must be `http(s)` and can't point at cloud metadata addresses. Changing its host clears
  the stored API key.
- The full assessment, every finding and its fix, and the regression tests are in
  [docs/SECURITY-VAPT-REPORT.md](docs/SECURITY-VAPT-REPORT.md).
- Use the agent only on systems you own or are authorised to assess.

## 🎞️ Presentation

[docs/CyberSec-AI-Agent.pptx](docs/CyberSec-AI-Agent.pptx): 18 slides on the working process, features,
architecture (behind and in front of the agent), framework, security results and roadmap.

## 🧪 Tests

```bash
python -m unittest discover -s tests -v
```

## 📁 Files

```
ai-agent/
├── agent.py               # web server + API, local AI client (cache, warm-up), CLI
├── parsers.py             # SIEM format detection, streaming readers, field mapping, timestamps
├── engine.py              # structured rules, UEBA, statistics, threat intel, forensics
├── rules.py               # detection rule catalogue (IDs, severity, confidence, ATT&CK, FP guidance)
├── forensics.py           # forensic view per attack type (steps, read-only commands, suggestions)
├── live.py                # live analysis of SIEM-forwarded logs (HTTP ingest, syslog, rolling window, alerts)
├── users.py               # user accounts, roles, privileges, per-request access rules
├── library.py             # Knowledge Library: FTS5 index of policy, CERT-In, packs, cases, digests, analyses, logs
├── activity.py            # Endpoint Activity: collector zip import, browser DBs, route, simplified imported-log view
├── activity_api.py        # Endpoint Activity routes
├── vapt_api.py            # Vulnerability Assessment routes: scan jobs, config audit, kit, PDF / JSON reports
├── vapt/                  # VA / VAPT scanner, stdlib HTTP + DNS clients, config audit, kit, branded PDF report
├── reports_hub.py         # Reports hub: all reports, compromised systems inventory, one-click key questions
├── analysis_jobs.py       # background log analysis with live progress
├── collection_report.py   # Collected Evidence Report of an endpoint collection, findings in priority order
├── attack_map.py          # ATT&CK kill-chain attack map of any investigation (Forensics tab)
├── collector/             # TG-Collect.ps1, EXE launcher + MSI sources, build.sh / build.ps1, dist/
├── library_api.py         # Knowledge Library routes and "Ask this case"
├── knowledge/             # built-in expert playbooks (SOC triage, IR plan, hunting, forensics, CERT-In)
├── history.py             # stored analyses + original logs (open, re-analyse, download, delete, retention)
├── reputation.py          # AbuseIPDB / VirusTotal look-ups (opt-in, public indicators only, cached)
├── memory.py              # learning: analyst verdicts, learned IoC feed, sightings across analyses
├── pipeline.py            # upload-to-report pipeline: correlation, risk, evidence register, SOAR
├── flow.py                # action taken per event (firewall/server/machine) and incident attack flow
├── investigator.py        # AI investigation agent: case file, deterministic investigation, answer checks
├── trust.py               # Trusted Networks & Assets (validation, precedence, import/export, history)
├── branding.py            # branding settings and safe logo handling
├── config_store.py        # atomic config files + audit trail
├── config/examples/       # example trusted assets, branding, field mappings, rule overrides
├── detector.py            # log rule engine, correlation, timeline, attacker profiles, IOCs
├── knowledge.py           # offline knowledge base + instant answers (fixes, block commands)
├── host_audit.py          # live Linux host security audit
├── report_pdf.py          # Tech Guardians branded PDF report (optional: reportlab)
├── static/index.html      # the web UI (single file, no build step) incl. the Threat Hunting tab
├── static/live.html       # the separate Live analysis window
├── hunt.py                # hunting store (SQLite), query language, packs, saved hunts, retro-hunt
├── sigma.py               # Sigma rule compiler and ATT&CK coverage
├── hunt_agent.py          # read-only AI hunter (tool loop + citation check)
├── hunt_api.py            # /api/hunt and /api/forensics routes
├── hunt_cli.py            # hunt-import / hunt / evtx commands
├── evtx.py                # pure-Python Windows .evtx reader (Log Analysis, hunting, forensics)
├── archives.py            # safe .zip expansion (no path traversal, zip-bomb limits)
├── soc_tools.py           # SOC tool recommendations (SOAR, NDR, EDR, SIEM, perimeter, IAM...) + artefacts
├── domain_forensics.py    # offline domain-compromise detections on .evtx
├── case_intel.py          # Case Library: PDF/HTML case reports → crime type, ATT&CK, patterns, IoCs, hunting
├── case_api.py            # /api/cases, /api/builder and upload routes
├── ocr.py                 # offline OCR (Tesseract) for scanned PDFs and images
├── compromise_guide.py    # what to collect when a system is compromised + forensic checklist / gap analysis
├── case_builder.py        # background evidence → case build (stages, live log, ETA, correlation, local AI)
├── case_docs.py           # case study, forensic report, e-mail forensic report, case register (HTML, Markdown, PDF)
├── email_forensics.py     # offline e-mail forensics: .eml / .msg / .mbox / pasted headers, NIC mail checks
├── report_digest.py       # Report Digest: any report → conclusion, short report, handy report
├── docx_writer.py         # branded Word (.docx) writer, standard library only
├── netscan.py             # trusted-network discovery scan (ping + TCP ports + reverse DNS, role guess)
├── hunt_advisor.py        # after Log Analysis: is a hunt needed, and the steps to run
├── playbooks/             # domain-compromise response playbook (override: config/domain_playbook.json)
├── samples/               # example attack logs; samples/siem/ = seven-source SIEM incident
├── scripts/setup-linux.sh # one-command, speed-tuned Linux install
├── scripts/install-tools.sh # OCR (Tesseract + Hindi), PDF readers, report and SSH tools
├── scripts/benchmark.py   # tokens/second per model on this machine
├── docs/LINUX-GUIDE.md    # guide for CPU-only Linux servers
├── tests/                 # unit tests
├── start.sh               # Linux/macOS launcher
└── start.bat              # Windows launcher
```
