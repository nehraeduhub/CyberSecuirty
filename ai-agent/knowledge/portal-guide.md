# AI Guardians SOC portal guide: every tab, how the portal works, and how to do things

AI Guardians SOC is an offline AI security-operations portal, designed and developed by RJ Nehra and the Tech Guardians team. It runs on one server in the organisation's own network. Analysts import log exports and evidence; the portal detects attacks, correlates them into incidents, hunts across the whole history, reconstructs what happened on a compromised computer, writes the case study and forensic report, and assesses websites and devices for vulnerabilities. A local AI model (Ollama, LM Studio or any OpenAI-compatible server on this machine or the LAN) helps the analyst, but every result is produced first by an explainable rules engine.

## Golden rules

- Everything is analysed from imported logs and evidence. There are no agents and no live tapping by default; the separate Live analysis window is off unless an administrator turns it on.
- Trusted Networks are never shown as suspicious or malicious. Their activity is still reported as context, but trusted addresses are never listed as IoCs and never suggested for blocking.
- Offline by default. The interface and reports load nothing from the internet. Exceptions are opt-in: threat-intel reputation of public indicators, knowledge-pack downloads by an administrator, and Vulnerability Assessment of the target you enter (administrators can restrict it to LAN targets).
- Evidence you can defend: original files are kept with SHA-256 hashes, findings carry evidence references (file:line) and evidence tags (Direct, Supporting, Inference, Not established), and every action is in the audit log.
- Absence of a record is not proof: ATT&CK tactics with no record are reported as "Not established".

## Numbers

- 91 detection rules: 49 signature (single-line) rules and 42 behaviour (multi-event) rules, mapped to MITRE ATT&CK.
- 66 ATT&CK hunt packs, plus Sigma rules and saved hunts.
- 18 log families read natively, including Windows .evtx.
- 19 portal tabs. The incident PDF report has 15 sections.

## How the portal works (architecture)

1. Browser: a single-page web app that only calls the portal's own API.
2. Portal web server (pure Python standard library): sign-in and sessions, optional HTTPS, strict Content-Security-Policy, a privilege check on every request, the download policy and the audit log.
3. Modules: Log Analysis (parsers, detection engine, pipeline), Threat Hunting (SQLite event store, hunt packs, Sigma), Forensics (EVTX reader, attack map), Case Builder (evidence, OCR, e-mail forensics), Libraries (Case Library and Knowledge Library full-text index), Vulnerability Assessment (VA / VAPT, config audit). Long jobs run in the background with live progress.
4. Storage: plain files and SQLite under the data folder (analyses with original logs, hunting store, cases, builds, collections, assessments, users, audit log). Settings are in config.json.
5. Local AI (optional): receives only a compact 1-2 KB case summary plus Knowledge Library excerpts, never the whole log set.

## The life of a log file (analysis pipeline)

1. Import: files are streamed to disk (many at once, .gz and .zip included); duplicate files are skipped by hash and duplicate events at event level.
2. Detect format: Windows events, syslog, CEF / LEEF, firewall, VPN, IDS (Suricata, Zeek), proxy, DNS, EDR, web / WAF, cloud (AWS, Azure / Entra, M365, GCP), Kubernetes, mail, DHCP, NetFlow and more. The field mapping can be adjusted.
3. Normalise: one time zone, common field names (user, source IP, host, action); each event keeps its evidence reference to the original file and line.
4. Detect: signature rules, behaviour rules, UEBA baselines, statistics and the local IoC feed.
5. Trust context: Trusted Networks and assets are applied; findings stay but trusted addresses are green.
6. Correlate: events are linked by actor (user, IP, host) across sources into incidents, ordered on the ATT&CK kill chain, with an attack path, attack flow and the action each device took (allowed, blocked, served, executed). Each incident gets a risk score 0-100 and a confidence.
7. Respond: alerts go to the Alert Queue; a SOAR checklist, firewall block commands, Sigma / Splunk / Sentinel queries and SOC tool recommendations are generated (recommendations only).
8. Report: shown in the GUI, stored in History with the original logs, exportable as a branded PDF. AI review is a separate button.

Every import also feeds the Threat Hunting store. Hunt packs run automatically on new data, matches become alerts, alerts are grouped into SOC cases with a checklist, and cases end in reports. Analyst verdicts (true / false positive), confirmed indicators and earlier sightings feed every new import (learning). Nothing is ever hidden by learning.

## Detection layers

- Signature rules (49): regex rules on single log lines, for example SQL injection, Log4Shell, reverse shells, mimikatz, web shells, encoded PowerShell.
- Behaviour rules (42): counts, sequences, time windows, for example password spray, brute force then success, Kerberoasting, DCSync, log clearing, beaconing.
- UEBA: per-account baselines of hours, sources, hosts, privileges and peers; thin history is flagged rather than guessed.
- Statistics: rare values, spikes and long tails.
- Threat intelligence: the local IoC feed on every import; online reputation (OTX, AbuseIPDB, VirusTotal, abuse.ch, PhishTank) is opt-in and sends only public indicators, never private or trusted addresses.
- Hunting: 66 ATT&CK hunt packs, Sigma and saved hunts over the whole history, on a schedule and on every import.
- EVTX forensics: a native .evtx reader rebuilds the Windows domain-compromise chain (spray, AS-REP roasting, pass-the-hash, NTDS dump) and maps it to a 12-phase response playbook.

## Tabs and what each does

### SOC
- SOC Dashboard: open alerts, critical / high, new today, MTTA, MTTR, open cases, stored events, systems up; recommended actions now (SOAR, EDR, firewall, identity). Refreshes every 30 seconds.
- Alert Queue & Cases: alerts from analyses, hunt packs, Sigma, saved hunts, IoC matches and EVTX cases. Triage statuses: new, in progress, true positive, false positive, closed. Bulk actions. SOC cases have an owner, severity, checklist (SOAR playbook) and activity log.
- Systems Monitor: up / down status of servers, firewalls, switches and workstations by category; discovery from Trusted Networks; open RDP (mstsc) or SSH in the browser (needs the remote privilege).

### Investigate
- Log Analysis: upload or paste any log. Shows findings, correlated incidents, attack flow, UEBA, IoCs, response plan, block commands, reputation card, hunt advisor and the PDF report.
- AI Analyst: chat with the analyst AI, grounded in the Knowledge Library with citations. Modes include SOC triage and VAPT / red team. Every answer can cite portal records.
- Reports: the Reports hub lists every report the portal holds (case studies, Case Library reports, EVTX cases, collections, digests, analyses), the compromised-systems inventory, one-click key questions, AI answers to all questions, Report Digest (.docx) and PDF export.
- Live analysis: separate window for logs a SIEM forwards (HTTP webhook with token, or syslog). Off by default.
- Threat Hunting: hunt query language over the whole history (for example `failed | count by src_ip`, `user:admin AND event_id:4625`), 66 ATT&CK hunt packs, saved and scheduled hunts, retro-hunt of new IoCs against old logs, Sigma import, ATT&CK coverage, AI hunter (read-only), EVTX forensics, hunting report. Results show up to 10,000 raw events. The "Search by date & time" bar finds every event (or only those matching the query) between two times to the second, in local time or UTC, with quick ranges (15 min, 1 h, 24 h, 7 d, whole day); typed times also accept 2026-10-18 13:05:09, 18-10-2026 13:05 and 24h / 7d.
- Forensics: one tab per attack type with device actions, recommendations, ordered forensic steps and read-only collection commands; the attack diagram and the ATT&CK attack map picture. Built from any investigation.
- Endpoint Activity: import TG-Collect collections (from the read-only PowerShell / EXE / MSI collector run on a suspected PC): installed, downloaded, uninstalled, programs run, USB, network, browser history, traffic route, domain contact; the Collected Evidence Report with P1 / P2 / P3 priorities.
- Case Library: import CERT-In, incident and cyber-crime reports (PDF, HTML, DOCX, scanned PDF, images with OCR). Extracts crime type, threat actor, malware, ATT&CK techniques, weaknesses, indicators and timeline.
- Knowledge Library: department policy, CERT-In advisories, playbooks, knowledge packs (MITRE ATT&CK, CISA KEV, LOLBAS, NIST, CERT-In directions) and all portal records. The AI answers from it.
- Case Builder: upload the evidence of a compromised system or an e-mail incident (phishing, spoofing, BEC; .eml, .msg, .mbox) and get a handbook-format case study and forensic report in the background, recorded in the case register.

### Assess
- Vulnerability Assessment: web / network scan in VA (safe) or VAPT mode with live progress; report with risk rating, score, A-F grade, OWASP Top 10 coverage and findings with CWE, CVSS and remediation; branded PDF / JSON; offline device Config Audit (paste a router, switch or firewall config); Kit Readiness (installed tools such as Nmap); list of assessments. Needs written authorisation and the vapt privilege.

### Records and configuration
- History: every analysis with its original logs: open, re-analyse with current rules, download (if allowed), delete. Retention by age or size.
- Trusted Networks: LAN ranges, ISP public IPs, servers and DCs, approved external services, suspicious indicators, service accounts. Import / export and change history.
- Users & access: roles administrator, analyst, viewer; extra privileges; download policy.
- Branding: application and organisation name, logo, colours, report title, classification, footer, applied to the UI and every report.
- Settings: AI provider and model, offline mode, reputation keys, history retention, VA public targets.

## Roles and privileges

- view: dashboards, alerts, cases, reports, libraries (all roles).
- analyse: upload and analyse, hunts, cases, ask the AI (administrator, analyst).
- library: add and remove Knowledge Library documents.
- monitor: manage Systems Monitor and discovery. remote: open RDP / SSH.
- vapt: vulnerability assessments and config audits (administrator, analyst).
- download: download files when allowed in Settings. Administrators may always download generated reports.
- evidence: open original Case Builder evidence (administrators only).
- admin: users, branding, settings, knowledge packs.

## Reports the portal produces

Incident analysis report (PDF / Markdown, 15 sections) from Log Analysis; hunting report from Threat Hunting; forensic report and case study from Case Builder; e-mail forensic report; Collected Evidence Report from Endpoint Activity; EVTX case report with the 12-phase playbook; Report Digest (.docx: conclusion, short report, handy report); attack map picture (PNG); vulnerability assessment report (PDF / JSON).

## How do I ... (common tasks)

- Investigate a new log file: Log Analysis, upload, wait for the pipeline, read Correlated incidents, then press AI review. Open the hunt advisor for follow-up hunts.
- See what happened at a given date and time: Threat Hunting, Search by date & time, pick From and To (to the second), Show events; add a query such as `host=web01` to narrow it.
- Follow an indicator across all history: Threat Hunting, query the IP / user / host in quotes, or add it as an IoC and run a retro-hunt.
- Check whether a system was compromised: Reports, Compromised systems inventory; or Endpoint Activity with a TG-Collect collection from that PC; or Case Builder with its evidence.
- Build a case study for management or CERT-In: Case Builder, upload evidence, build, then Reports for the digest. CERT-In incident reporting is within 6 hours (CERT-In Directions 70B, 28 April 2022).
- Triage alerts: Alert Queue, filter by severity, mark true / false positive, group into a SOC case, work the checklist.
- Assess a website or device: Vulnerability Assessment, tick authorisation, choose VA or VAPT, start; or Config Audit for a device configuration.
- Ask the AI about any earlier work: AI Analyst. The AI can see the portal snapshot and search every analysis, SOC case, alert, assessment, case study, collection, EVTX case, digest, Trusted Networks entry, monitored system and saved hunt in the Knowledge Library, and it cites the record it used.
- Teach the AI something new: Knowledge Library, upload the document (policy, SOP, advisory, report). It is indexed at once.

## What the AI can and cannot do

- It answers from the portal's records and documents and cites them as [1], [2]. If the records do not contain the answer it says so and marks general guidance.
- It never invents facts about the organisation's systems; only records and logs are evidence.
- It cannot change data, run scans, block addresses or delete anything; those are analyst actions in the tabs.
- Without the AI engine the portal still answers with the best-matching passages from the library.
