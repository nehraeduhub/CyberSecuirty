# Threat hunting playbook (hypotheses by ATT&CK tactic)

A hunt starts from a hypothesis, searches the imported logs, and ends with either a finding (open an incident) or a documented "not found" plus a new detection rule.

## Initial access
- Phishing (T1566): Office or browser starting cmd, powershell, wscript, mshta or rundll32; mail attachments with double extensions; users clicking links to new domains.
- Public-facing apps (T1190): web requests with SQL injection, path traversal or command injection followed by status 200 and outbound connections from the web server.
- Valid accounts (T1078): logons at unusual hours, from new countries or IPs, impossible travel, VPN logons followed by internal RDP.

## Execution and persistence
- Encoded PowerShell (-enc), download cradles (IEX, DownloadString, Invoke-WebRequest), LOLBins (certutil -urlcache, bitsadmin, regsvr32 /i:http, mshta http).
- New services (event 7045, 4697), scheduled tasks (4698), Run keys, WMI event subscriptions, new local admins (4732), new domain accounts (4720).

## Credential access
- LSASS access (Sysmon 10 to lsass.exe), procdump/comsvcs MiniDump, mimikatz strings, NTDS.dit copy (ntdsutil, vssadmin), DCSync (4662 with replication GUIDs from a non-DC), Kerberoasting (4769 with RC4 0x17 for many services), brute force and password spraying (4625 bursts, one password many users).

## Lateral movement
- RDP from workstations to servers (4624 type 10), PsExec (service PSEXESVC, 7045), WMI remote execution (wmiprvse spawning cmd), SMB admin shares (5140 on ADMIN$, C$), pass-the-hash (4624 type 9 / NTLM logons from unusual hosts).

## Command and control and exfiltration
- Beaconing: regular connections to one external IP or domain; rare domains; DNS with long or random subdomains; large outbound transfers; uploads to cloud storage, Tor, remote access tools (AnyDesk, TeamViewer) not approved by policy.

## Defense evasion and impact
- Log clearing (1102, 104), stopped security services, disabled Defender, deleted shadow copies (vssadmin delete shadows), mass file renames or encryption notes (ransomware).

## Every hunt records
Hypothesis, data searched (sources and time range), queries used, results, verdict, and the detection rule or alert created from it.
