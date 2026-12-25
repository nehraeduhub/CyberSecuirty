# AI Guardians SOC: detection content

Generated from the code: `detector.LINE_RULES`, `rules.RULES`, `hunt.PACKS` and the log-source classifier in `parsers.py`.

| Content | Count |
|---|---|
| Signature rules (line level) | 49 |
| Behaviour and correlation rules | 42 |
| **Detection rules in total** | **91** |
| MITRE ATT&CK hunt packs | 66 |
| Log source families | 18 |

## 1. Signature rules (49)

Matched on every log line.

| # | Rule | Severity | ATT&CK |
|---|---|---|---|
| 1 | SQL injection attempt | high | T1190 |
| 2 | Cross-site scripting (XSS) attempt | medium | T1059.007 |
| 3 | Path traversal / sensitive file read | high | T1083 |
| 4 | Log4Shell (JNDI) exploit attempt | critical | T1190 |
| 5 | Command injection attempt | critical | T1059 |
| 6 | Web shell command execution | critical | T1505.003 |
| 7 | Attack tool / scanner detected | medium | T1595 |
| 8 | Probe for sensitive files | medium | T1595.003 |
| 9 | Failed SSH login | low | T1110 |
| 10 | SSH login with invalid username | low | T1110.001 |
| 11 | Successful root login over SSH | high | T1078.003 |
| 12 | Failed / unauthorized sudo | medium | T1548.003 |
| 13 | User account created / privileged group change | medium | T1136 |
| 14 | User added to privileged group (Windows) | high | T1098 |
| 15 | Security log cleared (Windows) | critical | T1070.001 |
| 16 | Failed Windows logon | low | T1110 |
| 17 | Download piped to shell | critical | T1105 |
| 18 | Reverse shell | critical | T1059.004 |
| 19 | Encoded PowerShell command | high | T1059.001 |
| 20 | Credential dumping tool | critical | T1003 |
| 21 | Persistence mechanism (cron/service/run key) | medium | T1053 |
| 22 | Executable dropped in temp directory | high | T1059 |
| 23 | Log tampering / anti-forensics | high | T1070 |
| 24 | Cryptocurrency miner | high | T1496 |
| 25 | SSRF to cloud metadata service | high | T1190 |
| 26 | XML external entity (XXE) attempt | high | T1190 |
| 27 | Template injection / deserialisation payload | high | T1190 |
| 28 | Known exploit path probed (VPN / firewall / app CVE) | high | T1190 |
| 29 | Script file uploaded to the web server | high | T1505.003 |
| 30 | WordPress / XML-RPC login attempt | low | T1110.001 |
| 31 | Active Directory reconnaissance | medium | T1087.002 |
| 32 | Remote execution (PsExec / WMI / WinRM / Impacket) | high | T1021.002 |
| 33 | Remote-access tool (AnyDesk / TeamViewer / ngrok / ScreenConnect) | medium | T1219 |
| 34 | Registry Run key / Startup folder persistence | medium | T1547.001 |
| 35 | Office application spawned a script / shell | high | T1566.001 |
| 36 | Ransomware note / encrypted-file extension | critical | T1486 |
| 37 | Backup / database / security services stopped | high | T1489 |
| 38 | Browser password / cookie theft | high | T1555.003 |
| 39 | Kerberos pre-authentication failure | low | T1110 |
| 40 | Group Policy object modified | medium | T1484.001 |
| 41 | Antivirus / EDR malware detection | high | T1204 |
| 42 | MFA prompt denied / not answered | medium | T1621 |
| 43 | Mailbox inbox / forwarding rule created | medium | T1564.008 |
| 44 | Upload to file-sharing / paste site | medium | T1567.002 |
| 45 | Tor / anonymiser use | medium | T1090.003 |
| 46 | Linux privilege-escalation tool or SUID abuse | high | T1068 |
| 47 | Kernel module / LD_PRELOAD rootkit | high | T1547.006 |
| 48 | Container escape / privileged container | high | T1611 |
| 49 | Credential file access (shadow, SSH keys, cloud keys) | high | T1552.001 |

## 2. Behaviour and correlation rules (42)

Thresholds, sequences, baselines (UEBA) and multi-source correlation.

| # | ID | Rule | Category | Severity | ATT&CK |
|---|---|---|---|---|---|
| 1 | TG-AUTH-001 | Brute-force authentication | Authentication | high | T1110.001 |
| 2 | TG-AUTH-002 | Password spraying | Authentication | high | T1110.003 |
| 3 | TG-AUTH-003 | Account enumeration | Authentication | medium | T1087 |
| 4 | TG-AUTH-004 | Successful logon after repeated failures | Authentication | critical | T1078, T1110 |
| 5 | TG-AUTH-005 | Account lockout | Authentication | medium | T1110 |
| 6 | TG-AUTH-006 | Remote Desktop logon from unapproved source | Lateral Movement | high | T1021.001, T1133 |
| 7 | TG-LAT-001 | Lateral movement: one account to many hosts | Lateral Movement | high | T1021.002, T1078.002 |
| 8 | TG-AUTH-007 | Service account used interactively | UEBA | high | T1078.002 |
| 9 | TG-VPN-001 | VPN account used from multiple public sources | Authentication | medium | T1133, T1078 |
| 10 | TG-EXE-001 | PowerShell download cradle or obfuscation | Execution | high | T1059.001, T1105, T1027 |
| 11 | TG-EXE-002 | Living-off-the-land binary abuse | Defense Evasion | high | T1218 |
| 12 | TG-EXE-003 | Process started from a user-writable location | Execution | medium | T1036 |
| 13 | TG-EXE-004 | Web or Office process spawned a shell | Execution | high | T1505.003, T1059 |
| 14 | TG-MAL-001 | Ransomware preparation: recovery inhibition | Impact | critical | T1490, T1486 |
| 15 | TG-DEF-001 | Security control tampering | Defense Evasion | high | T1562.001, T1562.004 |
| 16 | TG-CRED-001 | Credential dumping tool or technique | Credential Access | critical | T1003.001 |
| 17 | TG-PER-001 | New Windows service installed | Persistence | high | T1543.003 |
| 18 | TG-PER-002 | Scheduled task created | Persistence | medium | T1053.005 |
| 19 | TG-IAM-001 | Privileged logon by an account outside the admin baseline | Privilege Escalation | medium | T1078.002 |
| 20 | TG-NET-001 | Port scan | Reconnaissance | medium | T1046, T1595 |
| 21 | TG-NET-002 | Repeated denied connections | Command and Control | medium | T1071 |
| 22 | TG-C2-001 | Beaconing (regular outbound connections) | Command and Control | high | T1071, T1573 |
| 23 | TG-EXF-001 | Large outbound data transfer | Exfiltration | high | T1048, T1041 |
| 24 | TG-NET-003 | Possible denial of service | Impact | high | T1498 |
| 25 | TG-NET-004 | Cross-segment administrative traffic | Lateral Movement | medium | T1021.002, T1021.001 |
| 26 | TG-NET-005 | Inbound traffic to unapproved service on public server | Initial Access | medium | T1190 |
| 27 | TG-NET-006 | Firewall / network device configuration change | Defense Evasion | medium | T1562.004 |
| 28 | TG-DNS-001 | DNS tunnelling indicators | Command and Control | high | T1071.004, T1572 |
| 29 | TG-DNS-002 | Algorithmically generated domains (NXDOMAIN burst) | Command and Control | medium | T1568.002 |
| 30 | TG-IDS-001 | IDS / EDR alert | Detection | medium |  |
| 31 | TG-API-001 | API abuse / endpoint enumeration | Reconnaissance | medium | T1595.003 |
| 32 | TG-DB-001 | Suspicious database export | Collection | high | T1213, T1005 |
| 33 | TG-EXF-002 | Password-protected archive created | Collection | high | T1560.001 |
| 34 | TG-LNX-001 | Critical Linux configuration change | Persistence | medium | T1098, T1556 |
| 35 | TG-UEBA-001 | Anomalous user behaviour | UEBA | medium | T1078 |
| 36 | TG-STAT-001 | Unusual event volume | Anomaly | low |  |
| 37 | TG-TI-001 | Threat-intelligence indicator match | Threat Intelligence | high |  |
| 38 | TG-TI-002 | Configured suspicious / blocked indicator observed | Threat Intelligence | high |  |
| 39 | TG-FOR-001 | Audit policy changed | Defense Evasion | high | T1562.002 |
| 40 | TG-FOR-002 | Logging interruption | Defense Evasion | high | T1562.002, T1070 |
| 41 | TG-FOR-003 | Log collection gap | Forensics | low |  |
| 42 | TG-FOR-004 | Timestamp inconsistencies | Forensics | low |  |

## 3. MITRE ATT&CK hunt packs (66)

Ready-made hunts in the Threat Hunting tab.

| # | ID | Hunt | Technique |
|---|---|---|---|
| 1 | HP-T1110-003 | Password spraying: one source, many accounts | T1110.003 |
| 2 | HP-T1110-001 | Brute force: many failures for one account | T1110.001 |
| 3 | HP-T1078 | Successful logon after repeated failures | T1078 |
| 4 | HP-T1558-003 | Kerberoasting (RC4 service tickets) | T1558.003 |
| 5 | HP-T1558-004 | AS-REP roasting (pre-auth not required) | T1558.004 |
| 6 | HP-T1003-006 | DCSync replication by a user account | T1003.006 |
| 7 | HP-T1003-001 | LSASS access / credential dumping | T1003.001 |
| 8 | HP-T1003-003 | NTDS.dit extraction | T1003.003 |
| 9 | HP-T1059-001 | Encoded / download-and-execute PowerShell | T1059.001 |
| 10 | HP-T1218 | LOLBin download / proxy execution | T1218 |
| 11 | HP-T1021-002 | Lateral movement: account on many hosts (network logons) | T1021.002 |
| 12 | HP-T1550-002 | Pass-the-hash pattern (logon type 9 / seclogo) | T1550.002 |
| 13 | HP-T1021-001 | RDP from outside the trusted networks | T1021.001 |
| 14 | HP-T1048 | Large outbound transfers to external addresses | T1048 |
| 15 | HP-T1136 | Accounts created | T1136.002 |
| 16 | HP-T1098 | Members added to privileged groups | T1098 |
| 17 | HP-T1070-001 | Event logs cleared | T1070.001 |
| 18 | HP-T1053-005 | Scheduled tasks created | T1053.005 |
| 19 | HP-T1543-003 | New services (PsExec-style and others) | T1543.003 |
| 20 | HP-T1505-003 | Web shell requests | T1505.003 |
| 21 | HP-T1190 | Exploit attempts in URLs | T1190 |
| 22 | HP-T1046 | Port scanning: one source, many ports | T1046 |
| 23 | HP-T1071-004 | DNS tunnelling / DGA-looking domains | T1071.004 |
| 24 | HP-T1071 | Beaconing: regular connections to one destination | T1071 |
| 25 | HP-T1036 | Rare processes (seen on few hosts) | T1036 |
| 26 | HP-T1562-001 | Security tools disabled | T1562.001 |
| 27 | HP-T1490 | Shadow copies / backups deleted | T1490 |
| 28 | HP-T1087-002 | Active Directory reconnaissance (net group / nltest / AdFind / BloodHound) | T1087.002 |
| 29 | HP-T1082 | Host discovery burst (many recon commands by one user) | T1082 |
| 30 | HP-T1047 | Remote execution: PsExec / WMI / WinRM / Impacket | T1047 |
| 31 | HP-T1219 | Remote-access tools (AnyDesk, TeamViewer, ngrok, ScreenConnect…) | T1219 |
| 32 | HP-T1105 | Tool download with certutil / bitsadmin / curl / wget | T1105 |
| 33 | HP-T1547-001 | Registry Run keys / Startup folder persistence | T1547.001 |
| 34 | HP-T1566-001 | Office application spawned a shell (macro / phishing) | T1566.001 |
| 35 | HP-T1486 | Ransomware notes / encrypted-file extensions | T1486 |
| 36 | HP-T1489 | Backup / database / security services stopped | T1489 |
| 37 | HP-T1555-003 | Browser password / cookie theft | T1555.003 |
| 38 | HP-T1110-LOCK | Account lockout storm (4740) | T1110 |
| 39 | HP-T1110-KRB | Kerberos pre-auth failures - spraying via Kerberos (4771) | T1110.003 |
| 40 | HP-T1078-4648 | Explicit credentials used towards many targets (4648) | T1078 |
| 41 | HP-T1484-001 | Group Policy objects modified (5136 / 5137) | T1484.001 |
| 42 | HP-T1621 | MFA fatigue: many denied / unanswered MFA prompts | T1621 |
| 43 | HP-T1564-008 | Mailbox inbox / forwarding rules created | T1564.008 |
| 44 | HP-T1567-002 | Uploads to cloud storage / file-sharing sites | T1567.002 |
| 45 | HP-T1098-004 | SSH authorized_keys modified | T1098.004 |
| 46 | HP-T1548-003 | sudoers / privileged config edited | T1548.003 |
| 47 | HP-T1070-003 | Shell history cleared / logging disabled (Linux) | T1070.003 |
| 48 | HP-T1059-004 | Execution from /tmp, /dev/shm (chmod +x and run) | T1059.004 |
| 49 | HP-T1611 | Container escape / privileged containers | T1611 |
| 50 | HP-T1496 | Crypto-mining (pools, stratum, miners) | T1496 |
| 51 | HP-T1090-003 | Tor / anonymiser traffic | T1090.003 |
| 52 | HP-T1021-SMB-OUT | SMB / RDP / WinRM allowed to the internet | T1021 |
| 53 | HP-T1571 | Outbound to unusual ports (non-standard port C2) | T1571 |
| 54 | HP-T1190-SSRF | SSRF to cloud metadata (169.254.169.254) | T1190 |
| 55 | HP-T1190-XXE | XXE / template injection / deserialisation payloads | T1190 |
| 56 | HP-T1190-CVE | Known exploit paths (VPN/firewall/app CVE probes) | T1190 |
| 57 | HP-T1505-UPL | Script files uploaded to the web server | T1505.003 |
| 58 | HP-T1110-WP | WordPress / XML-RPC login brute force | T1110.001 |
| 59 | HP-T1102-FB | C2 over cloud databases / web services (Firebase, Pastebin, Telegram, Discord, GitHub raw) | T1102 |
| 60 | HP-T1036-ONEDRIVE | Fake OneDrive / Microsoft updater outside its real folder | T1036.005 |
| 61 | HP-T1053-MASQ | Scheduled tasks posing as OneDrive / Microsoft / Google updates | T1053.005 |
| 62 | HP-T1204-LURE | Lure opened from Downloads: executable or script launched from Downloads / archive temp | T1204.002 |
| 63 | HP-T1539 | Browser cookie / credential theft (ChromeKatz, stealers, Login Data access) | T1539 |
| 64 | HP-T1105-STAGE | Tools staged as archives in user folders (aa.zip-style, PowerShell / curl downloads) | T1105 |
| 65 | HP-NETLOGON-5719 | Domain controller unreachable at boot (NETLOGON 5719): off-network sessions | T1078.002 |
| 66 | HP-T1071-RARE | Rare external destinations contacted by one host only | T1071.001 |

## 4. Log source families (18)

Recognised automatically from the content of each file.

| # | Family | Examples |
|---|---|---|
| 1 | Windows event logs | Security, System, Sysmon, PowerShell (.evtx or exported) |
| 2 | EDR | Defender, CrowdStrike, SentinelOne, Carbon Black, Sophos |
| 3 | Cloud | AWS CloudTrail, Azure / Entra ID, Microsoft 365, Google Cloud, Okta |
| 4 | Kubernetes | kube-apiserver audit logs |
| 5 | E-mail | Postfix, Exchange message tracking, Proofpoint, Mimecast, SPF / DKIM / DMARC |
| 6 | Web application firewall | ModSecurity, Cloudflare, Akamai, Imperva, F5 ASM |
| 7 | IDS / IPS | Snort, Suricata, Zeek alerts |
| 8 | Network detection (NDR) | Darktrace, Vectra, ExtraHop, Corelight, Zeek conn.log |
| 9 | NetFlow / IPFIX | NetFlow, IPFIX, sFlow records |
| 10 | DHCP | DHCP lease logs |
| 11 | VPN | AnyConnect, GlobalProtect, OpenVPN, IPsec, WireGuard, SSL-VPN |
| 12 | DNS | BIND, Windows DNS, dnsmasq, Unbound query logs |
| 13 | Web proxy | Squid, Blue Coat, Zscaler |
| 14 | Firewall | FortiGate, Palo Alto, Cisco ASA / FTD, Check Point, iptables, ufw |
| 15 | Linux authentication | sshd, sudo, PAM, user and group changes |
| 16 | Web server | Apache, Nginx, IIS access logs |
| 17 | Database | MySQL, PostgreSQL, SQL Server, Oracle, MongoDB |
| 18 | Linux system | kernel, systemd, cron, auditd, rsyslog |
