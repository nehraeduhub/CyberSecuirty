"""When a system is compromised: what to collect, how, and what forensics to do with it.

The guide is shown in the Case Builder tab, and the builder compares the evidence that was uploaded with it, so the
case study and the forensic report can state which evidence is missing and what to collect next ("gap analysis").

Every command here only reads. Collect to external, wiped media; hash what you collect; record who, when and how.
"""
import re

GOLDEN_RULES = [
    ("Do not switch the system off", "Memory (processes, network connections, keys, injected code) is lost at power-off. "
     "Isolate it from the network instead: unplug the cable or move the switch port to a quarantine VLAN, and keep it "
     "powered on until memory has been captured."),
    ("Get approval and name an incident lead", "Containment, account resets and removing malware change evidence. "
     "Act only with the incident lead's approval, and image memory and disk first."),
    ("Follow the order of volatility", "Collect the most volatile evidence first: memory, then the live system state, "
     "then logs, then the disk image (RFC 3227)."),
    ("Do not work on the suspect system", "Do not browse, open files, run antivirus scans or install tools on it. Run "
     "collection tools from external media and write output to external media."),
    ("Hash everything and keep a chain of custody", "Record SHA-256 of every file and image at collection, who "
     "collected it, when (with time zone), from where and how. Re-hash before analysis; work only on copies."),
    ("Record time and time zone", "Note the system clock against a reference clock, the configured time zone and "
     "the NTP source; every log is then put on one timeline."),
    ("Photograph and document", "Photograph the screen, the cabling and labels; note the user logged on, running "
     "programs and anything displayed."),
    ("Preserve logs beyond the endpoint", "Ask the firewall, proxy, DNS, VPN, mail and domain controller owners to "
     "preserve logs for the incident window plus 30 days before rotation deletes them."),
    ("Report on time", "Report cyber incidents to CERT-In within 6 hours of noticing them (CERT-In Directions, "
     "28 April 2022) and preserve logs for 180 days; file a police / cyber-crime complaint where a crime is involved."),
]

VOLATILITY = [
    ("1", "Memory (RAM)", "winpmem / DumpIt / Magnet RAM Capture (Windows), AVML / LiME (Linux)"),
    ("2", "Network state", "connections, listening ports, ARP, DNS cache, routes, sessions"),
    ("3", "Running processes and services", "process list with parent and command line, services, loaded drivers"),
    ("4", "Logged-on users and sessions", "query user, net session, klist, who / w"),
    ("5", "Persistence and configuration", "scheduled tasks, Run keys, services, WMI, cron, systemd"),
    ("6", "Logs", "event logs (.evtx), syslog, application, security agent / EDR logs"),
    ("7", "Disk", "forensic image (E01 / raw) with a write-blocker, verified by hash"),
    ("8", "External and remote evidence", "firewall, proxy, DNS, VPN, mail, DHCP, AD, cloud logs; backups"),
]

# Each item: id, priority (P1 = collect now, P2 = collect, P3 = if relevant), what, why, how (read-only commands),
# tags (what the builder looks for in the uploads to decide it was provided).
PLATFORMS = [
    {"id": "windows", "name": "Windows endpoint / server", "items": [
        {"id": "win_mem", "priority": "P1", "what": "Memory image", "tags": ["mem_image"],
         "why": "Running malware, injected code, network connections, command history and keys exist only in memory.",
         "how": ["winpmem_mini_x64.exe E:\\evidence\\%COMPUTERNAME%-mem.raw", "or DumpIt.exe / Magnet RAM Capture to external media",
                 "certutil -hashfile E:\\evidence\\%COMPUTERNAME%-mem.raw SHA256"]},
        {"id": "win_live", "priority": "P1", "what": "Live system state", "tags": ["live_state"],
         "why": "Maps processes to network connections and shows who is logged on before anything changes.",
         "how": ["ipconfig /all > E:\\evidence\\ipconfig.txt", "netstat -anob > E:\\evidence\\netstat.txt",
                 "tasklist /v /fo csv > E:\\evidence\\tasklist.csv",
                 "powershell \"Get-CimInstance Win32_Process | Select ProcessId,ParentProcessId,Name,CommandLine,CreationDate | Export-Csv E:\\evidence\\processes.csv -NoType\"",
                 "ipconfig /displaydns > E:\\evidence\\dnscache.txt", "arp -a > E:\\evidence\\arp.txt", "route print > E:\\evidence\\routes.txt",
                 "query user > E:\\evidence\\users.txt & net session >> E:\\evidence\\users.txt", "klist > E:\\evidence\\klist.txt"]},
        {"id": "win_persist", "priority": "P1", "what": "Persistence: tasks, services, autoruns", "tags": ["autoruns", "tasks"],
         "why": "Shows how the attacker survives reboots (scheduled tasks, Run keys, services, WMI).",
         "how": ["schtasks /query /v /fo csv > E:\\evidence\\schtasks.csv",
                 "autorunsc64.exe -accepteula -a * -c -h -s -nobanner > E:\\evidence\\autoruns.csv",
                 "powershell \"Get-CimInstance -Namespace root\\subscription -Class __EventFilter,__EventConsumer,__FilterToConsumerBinding | Out-File E:\\evidence\\wmi.txt\"",
                 "copy C:\\Windows\\System32\\Tasks folder (e.g. with KAPE) for the task XML files"]},
        {"id": "win_evtx", "priority": "P1", "what": "Event logs (.evtx)", "tags": ["evtx_security", "evtx_system"],
         "why": "Logons, account and group changes, services, tasks, PowerShell, RDP, Defender and log clearing.",
         "how": ["wevtutil epl Security E:\\evidence\\Security.evtx", "wevtutil epl System E:\\evidence\\System.evtx",
                 "wevtutil epl Application E:\\evidence\\Application.evtx",
                 "wevtutil epl Microsoft-Windows-PowerShell/Operational E:\\evidence\\PowerShell-Operational.evtx",
                 "wevtutil epl Microsoft-Windows-TaskScheduler/Operational E:\\evidence\\TaskScheduler.evtx",
                 "wevtutil epl Microsoft-Windows-TerminalServices-LocalSessionManager/Operational E:\\evidence\\RDP-LSM.evtx",
                 "wevtutil epl \"Microsoft-Windows-Windows Defender/Operational\" E:\\evidence\\Defender.evtx",
                 "wevtutil epl Microsoft-Windows-Sysmon/Operational E:\\evidence\\Sysmon.evtx  (if Sysmon is installed)"]},
        {"id": "win_extra_evtx", "priority": "P2", "what": "Sysmon, PowerShell, RDP and Defender logs",
         "tags": ["evtx_sysmon", "evtx_powershell", "evtx_rdp", "evtx_defender", "evtx_taskscheduler"],
         "why": "Process command lines, script blocks, RDP sessions and detections that Security.evtx does not hold.",
         "how": ["see the wevtutil commands above"]},
        {"id": "win_triage", "priority": "P1", "what": "Triage collection (KAPE / Velociraptor / CyLR)", "tags": ["triage", "registry", "prefetch", "mft"],
         "why": "Registry hives, $MFT, prefetch, Amcache, LNK files, jump lists, browser history and task XML in minutes.",
         "how": ["kape.exe --tsource C: --tdest E:\\evidence\\kape --target KapeTriage --vhdx %COMPUTERNAME%",
                 "or a Velociraptor offline collector (Windows.KapeFiles.Targets) / CyLR.exe -od E:\\evidence"]},
        {"id": "win_audit", "priority": "P2", "what": "System audit report (WinAudit or similar)", "tags": ["audit_report"],
         "why": "Configuration snapshot: OS build, domain, network adapters, firewall, open ports, software, accounts, "
                "lockout policy, uptime record.",
         "how": ["run WinAudit from external media with all sections and save the report as HTML or PDF",
                 "systeminfo > E:\\evidence\\systeminfo.txt", "netsh advfirewall show allprofiles > E:\\evidence\\firewall.txt",
                 "net accounts > E:\\evidence\\policy.txt", "net localgroup administrators > E:\\evidence\\admins.txt"]},
        {"id": "win_browser", "priority": "P2", "what": "Browser history, downloads and the lure", "tags": ["browser", "lure"],
         "why": "Shows how the malware arrived (phishing link, download) and browser credential or cookie theft.",
         "how": ["collected by KAPE (WebBrowsers target): Chrome/Edge 'History', 'Login Data', 'Cookies'; Firefox places.sqlite",
                 "copy the lure (attachment / download) as found, zipped with password 'infected', and hash it"]},
        {"id": "win_usb", "priority": "P3", "what": "USB and network history", "tags": ["registry", "triage"],
         "why": "Removable drives and other networks (Wi-Fi, USB tethering) the system used.",
         "how": ["collected by KAPE: SYSTEM and SOFTWARE hives (USBSTOR, NetworkList), C:\\Windows\\INF\\setupapi.dev.log"]},
        {"id": "win_disk", "priority": "P2", "what": "Disk image", "tags": ["disk_image"],
         "why": "Complete evidence for the timeline, deleted files and anything triage missed; needed for court.",
         "how": ["FTK Imager / ewfacquire to E01 through a hardware write-blocker; verify the acquisition hash",
                 "for a live system that cannot be shut down: FTK Imager logical image of C: from external media"]},
        {"id": "win_edr", "priority": "P2", "what": "Antivirus / EDR alerts and quarantine", "tags": ["edr"],
         "why": "Detections, quarantined samples and the agent's own process telemetry.",
         "how": ["export alerts and the device timeline from the EDR / AV console (CSV / JSON)",
                 "powershell \"Get-MpThreatDetection | Export-Csv E:\\evidence\\defender-detections.csv -NoType\""]},
        {"id": "win_hashes", "priority": "P1", "what": "Hash list of all collected files", "tags": ["hash_list"],
         "why": "Chain of custody: proves the evidence has not changed since collection.",
         "how": ["powershell \"Get-ChildItem E:\\evidence -Recurse -File | Get-FileHash -Algorithm SHA256 | Export-Csv E:\\evidence\\hashes.csv -NoType\""]},
    ]},
    {"id": "dc", "name": "Domain controller / Active Directory", "items": [
        {"id": "dc_sec", "priority": "P1", "what": "DC Security logs", "tags": ["dc_logs"],
         "why": "Kerberos (4768/4769/4771), NTLM (4776), logons (4624/4625), account and group changes (4720/4728/4732/4756), "
                "computer accounts (4741/4742/4743), directory changes (5136), DCSync (4662).",
         "how": ["on every DC: wevtutil epl Security E:\\evidence\\%COMPUTERNAME%-Security.evtx",
                 "wevtutil epl \"Directory Service\" E:\\evidence\\%COMPUTERNAME%-DS.evtx", "wevtutil epl \"DNS Server\" E:\\evidence\\%COMPUTERNAME%-DNS.evtx"]},
        {"id": "dc_objects", "priority": "P1", "what": "AD objects of the affected computer and users", "tags": ["ad_export"],
         "why": "Creation, last logon, password age, group membership and replication metadata (who changed what, when).",
         "how": ["powershell \"Get-ADComputer <PC> -Properties * | Out-File E:\\evidence\\ad-computer.txt\"",
                 "powershell \"Get-ADUser <user> -Properties * | Out-File E:\\evidence\\ad-user.txt\"",
                 "repadmin /showobjmeta <DC> \"<distinguished name>\" > E:\\evidence\\objmeta.txt",
                 "powershell \"Get-ADObject -Filter 'isDeleted -eq $true' -IncludeDeletedObjects -Properties * | Export-Csv E:\\evidence\\deleted.csv -NoType\""]},
        {"id": "dc_dns_dhcp", "priority": "P2", "what": "DNS query and DHCP logs", "tags": ["dns", "dhcp"],
         "why": "Which internal host resolved the attacker's domains, and which host held an IP address at a given time.",
         "how": ["DNS: enable / export DNS debug or analytic logs for the window", "DHCP: C:\\Windows\\System32\\dhcp\\DhcpSrvLog-*.log"]},
        {"id": "dc_gpo", "priority": "P3", "what": "Group Policy and privileged groups", "tags": ["ad_export"],
         "why": "Malicious GPOs and unexpected members of Domain Admins / Enterprise Admins.",
         "how": ["powershell \"Get-GPOReport -All -ReportType Html -Path E:\\evidence\\gpo.html\"",
                 "powershell \"Get-ADGroupMember 'Domain Admins' -Recursive | Out-File E:\\evidence\\da.txt\""]},
    ]},
    {"id": "linux", "name": "Linux server", "items": [
        {"id": "lx_mem", "priority": "P1", "what": "Memory image", "tags": ["mem_image"],
         "why": "Fileless malware, deleted binaries still running, connections.",
         "how": ["avml /mnt/evidence/$(hostname)-mem.lime   (or LiME kernel module)", "sha256sum /mnt/evidence/*.lime"]},
        {"id": "lx_live", "priority": "P1", "what": "Live state", "tags": ["live_state"],
         "why": "Processes, connections, users and deleted-but-running binaries.",
         "how": ["ss -tupan > /mnt/evidence/ss.txt", "ps auxwwf > /mnt/evidence/ps.txt", "lsof -nP > /mnt/evidence/lsof.txt",
                 "ls -la /proc/*/exe 2>/dev/null | grep deleted > /mnt/evidence/deleted-exe.txt",
                 "who -a > /mnt/evidence/who.txt; last -F > /mnt/evidence/last.txt; lastb -F > /mnt/evidence/lastb.txt",
                 "ip a > /mnt/evidence/ip.txt; ip r >> /mnt/evidence/ip.txt; iptables-save > /mnt/evidence/iptables.txt"]},
        {"id": "lx_logs", "priority": "P1", "what": "System logs", "tags": ["linux_logs"],
         "why": "SSH logons, sudo, service changes, kernel and audit events.",
         "how": ["tar czf /mnt/evidence/varlog.tgz /var/log", "journalctl --since '<start>' -o export > /mnt/evidence/journal.export",
                 "cp /var/log/audit/audit.log* /mnt/evidence/  (if auditd runs)"]},
        {"id": "lx_persist", "priority": "P1", "what": "Persistence and accounts", "tags": ["linux_persist"],
         "why": "Cron, systemd units, SSH keys, new accounts and shell histories.",
         "how": ["tar czf /mnt/evidence/persist.tgz /etc/cron* /var/spool/cron /etc/systemd/system /etc/rc.local /etc/ld.so.preload "
                 "/root/.ssh /home/*/.ssh /root/.bash_history /home/*/.bash_history /etc/passwd /etc/shadow /etc/sudoers*",
                 "systemctl list-unit-files --state=enabled > /mnt/evidence/units.txt"]},
        {"id": "lx_integrity", "priority": "P2", "what": "Package integrity and recent files", "tags": ["linux_integrity"],
         "why": "Replaced system binaries and files changed during the incident.",
         "how": ["debsums -c > /mnt/evidence/debsums.txt  (Debian/Ubuntu)  or  rpm -Va > /mnt/evidence/rpmva.txt",
                 "find / -xdev -newermt '<start>' -type f -printf '%T+ %u %m %p\\n' 2>/dev/null | sort > /mnt/evidence/recent.txt",
                 "ls -la /tmp /var/tmp /dev/shm > /mnt/evidence/tmp.txt"]},
        {"id": "lx_disk", "priority": "P2", "what": "Disk image", "tags": ["disk_image"],
         "why": "Complete evidence and deleted files.", "how": ["dc3dd if=/dev/sda hash=sha256 of=/mnt/evidence/disk.dd  (or ewfacquire)"]},
    ]},
    {"id": "network", "name": "Network and perimeter", "items": [
        {"id": "net_fw", "priority": "P1", "what": "Firewall logs (allowed and denied)", "tags": ["firewall"],
         "why": "Connections to attacker infrastructure, exposed services, data volumes leaving the network.",
         "how": ["export the incident window plus 30 days before it, for the affected IPs and the indicators"]},
        {"id": "net_proxy_dns", "priority": "P1", "what": "Proxy / web gateway and DNS logs", "tags": ["proxy", "dns", "web"],
         "why": "URLs visited and domains resolved: phishing, payload download, C2 and exfiltration.",
         "how": ["export proxy and DNS resolver logs for the window; include user and source IP"]},
        {"id": "net_vpn", "priority": "P2", "what": "VPN and remote-access logs", "tags": ["vpn"],
         "why": "Remote logons with stolen credentials, impossible travel.", "how": ["export VPN gateway logs for the window"]},
        {"id": "net_ids", "priority": "P2", "what": "IDS / IPS and NDR alerts", "tags": ["ids"],
         "why": "Signatures and anomalies for the affected hosts.", "how": ["export alerts (CEF / JSON / CSV)"]},
        {"id": "net_dhcp_nat", "priority": "P2", "what": "DHCP leases and NAT translations", "tags": ["dhcp", "nat"],
         "why": "Ties an IP address at a given time to a machine (MAC) and a public address.",
         "how": ["export DHCP lease history and NAT/PAT translation logs"]},
        {"id": "net_pcap", "priority": "P3", "what": "Packet capture (ongoing activity)", "tags": ["pcap"],
         "why": "Content of C2 traffic while the attacker is still active.",
         "how": ["SPAN / mirror port: tcpdump -i <if> -w case.pcap host <ip>  (with approval)"]},
    ]},
    {"id": "email", "name": "E-mail incident (phishing / spoofing / BEC) — incl. NIC mail", "items": [
        {"id": "em_original", "priority": "P1", "what": "The original message(s) with full headers (.eml / .msg)", "tags": ["email"],
         "why": "Headers prove where the mail really came from (Received hops, SPF / DKIM / DMARC, X-Originating-IP); the body "
                "and attachments are the lure. A forwarded copy or a screenshot loses all of this.",
         "how": ["NIC webmail (Zimbra, email.gov.in): open the mail > More actions (⋮) > Show original > save the page as "
                 "<subject>.eml; or select the mail and drag it to the desktop",
                 "Outlook: drag the mail to a folder (saves .msg); File > Save As > Outlook Message Format - Unicode (.msg)",
                 "Thunderbird: File > Save As > File (.eml)", "Gmail: ⋮ > Download message (.eml)",
                 "Collect every copy reported by users; do not forward the mail - attach it as .eml",
                 "certutil -hashfile <file>.eml SHA256   (or sha256sum <file>.eml)"]},
        {"id": "em_trace", "priority": "P1", "what": "Message trace / mail-server delivery logs", "tags": ["mail_logs"],
         "why": "Shows every mailbox that received the same message and what the server did with it (delivered, quarantined).",
         "how": ["NIC mail: request the delivery log for the Message-ID, sender and time window from NIC through the nodal "
                 "officer / NIC-CERT (incident@nic-cert.nic.in)",
                 "Exchange: Get-MessageTrackingLog -MessageId '<id>' -Start '<from>' -End '<to>' -ResultSize Unlimited | "
                 "Export-Csv E:\\evidence\\message-tracking.csv -NoType",
                 "Microsoft 365: Get-MessageTraceV2 -SenderAddress <sender> -StartDate <from> -EndDate <to> | Export-Csv "
                 "E:\\evidence\\message-trace.csv -NoType",
                 "Postfix / Zimbra MTA: grep -E '<queue-id>|<sender>' /var/log/maillog* /var/log/zimbra.log* > /mnt/evidence/maillog.txt"]},
        {"id": "em_audit", "priority": "P1", "what": "Mailbox log-in history and audit log (sender and recipients)", "tags": ["mailbox_audit"],
         "why": "Proves a mailbox takeover: log-ins from unusual IPs, user agents and countries; who read, moved or deleted mail.",
         "how": ["NIC mail: ask NIC for the Zimbra audit.log / mailbox.log (account=, oip=, ua=) and Kavach sign-in history of "
                 "the sender and affected recipients for the incident window",
                 "Zimbra (own server): grep -h '<account>' /opt/zimbra/log/audit.log* /opt/zimbra/log/mailbox.log* > "
                 "/mnt/evidence/zimbra-audit-<account>.log",
                 "Microsoft 365: Search-UnifiedAuditLog -StartDate <from> -EndDate <to> -UserIds <upn> -ResultSize 5000 | "
                 "Export-Csv E:\\evidence\\unified-audit.csv -NoType; and the Entra ID sign-in log export"]},
        {"id": "em_rules", "priority": "P1", "what": "Inbox rules, forwarding, filters and delegates", "tags": ["mailbox_rules"],
         "why": "Attackers hide replies and keep copies through rules and auto-forwarding.",
         "how": ["Zimbra webmail: Preferences > Filters and Preferences > Mail > Forwarding - screenshot both",
                 "Exchange / 365: Get-InboxRule -Mailbox <upn> | fl * > E:\\evidence\\inbox-rules.txt; Get-Mailbox <upn> | fl "
                 "ForwardingSmtpAddress,DeliverToMailboxAndForward > E:\\evidence\\forwarding.txt"]},
        {"id": "em_gateway", "priority": "P2", "what": "Mail gateway / anti-spam / sandbox and URL-click logs", "tags": ["mail_gateway"],
         "why": "Gateway verdicts, attachment detonation results and who clicked rewritten links.",
         "how": ["export the gateway logs for the sender, subject, Message-ID and link domains for the incident window"]},
        {"id": "em_web", "priority": "P1", "what": "Proxy / DNS / firewall logs for the link domains and origin IP", "tags": ["proxy", "dns", "firewall"],
         "why": "Shows which users and machines opened the links or reached the attacker's servers after the mail arrived.",
         "how": ["export proxy, DNS and firewall logs from the delivery time to now, filtered on the link domains and IPs"]},
        {"id": "em_endpoint", "priority": "P2", "what": "Endpoint evidence of recipients who opened the attachment",
         "tags": ["evtx_security", "evtx_sysmon", "edr", "triage", "prefetch"],
         "why": "Proves whether the attachment ran (process creation, macros, downloads, persistence).",
         "how": ["collect as for a compromised Windows endpoint (memory, .evtx, triage) from each recipient who opened it"]},
        {"id": "em_sample", "priority": "P2", "what": "The attachment / downloaded file (in a password-protected ZIP)", "tags": ["sample"],
         "why": "Hash, static analysis and sandbox; the IoCs for blocking.",
         "how": ["the portal extracts attachments from the .eml automatically; zip any downloaded payload with the password 'infected'"]},
        {"id": "em_dns", "priority": "P3", "what": "Sender domain records at the time (SPF, DKIM, DMARC, WHOIS)", "tags": ["dns_records"],
         "why": "Records what the domain published when the mail was sent (records change later).",
         "how": ["nslookup -type=txt <domain> > E:\\evidence\\dns-<domain>.txt", "nslookup -type=txt _dmarc.<domain> >> E:\\evidence\\dns-<domain>.txt",
                 "nslookup -type=txt <selector>._domainkey.<domain> >> E:\\evidence\\dns-<domain>.txt"]},
        {"id": "em_report", "priority": "P3", "what": "User report, screenshots and helpdesk ticket", "tags": ["screenshot", "user_report"],
         "why": "What the user saw and did (clicked, entered the password, opened the file) and when.",
         "how": ["written statement of the user with times; screenshots of the mail and any page they opened"]},
    ]},
    {"id": "web", "name": "Web server / application", "items": [
        {"id": "web_logs", "priority": "P1", "what": "Web server, WAF and application logs", "tags": ["web"],
         "why": "Exploitation, web shells, injection and data theft.", "how": ["tar czf /mnt/evidence/weblogs.tgz /var/log/nginx /var/log/apache2 /var/log/httpd <app logs>"]},
        {"id": "web_root", "priority": "P1", "what": "Web root listing with times and hashes", "tags": ["web_root"],
         "why": "Finds web shells and modified files.",
         "how": ["find /var/www -type f -printf '%T+ %u %m %s %p\\n' | sort > /mnt/evidence/webroot.txt",
                 "find /var/www -type f -exec sha256sum {} + > /mnt/evidence/webroot.sha256"]},
        {"id": "web_db", "priority": "P2", "what": "Database logs and recent changes", "tags": ["db_logs"],
         "why": "Data accessed or altered; new admin users in the application.", "how": ["export DB general / audit logs for the window"]},
    ]},
]

# What forensics to do with the evidence. "portal" says what this portal does automatically.
ANALYSIS = [
    {"phase": "Integrity", "steps": ["Verify every hash against the collection record; work only on copies.",
                                     "Record tools and versions used for each step."],
     "portal": "Hashes every uploaded file before and after analysis and lists them in the evidence register."},
    {"phase": "Scope and timeline", "steps": [
        "Build one timeline from event logs, $MFT/USN, prefetch, Amcache/Shimcache, LNK, jump lists, browser history "
        "and network logs (Plaso / log2timeline, EZ Tools, Hayabusa / Chainsaw).",
        "Fix the first and last malicious activity and every affected host and account."],
     "portal": "Merges log findings, EVTX detections and dates from the uploaded reports into one timeline."},
    {"phase": "Initial access", "steps": [
        "Find the lure: email, download (Zone.Identifier / Mark-of-the-Web), USB, exposed service (RDP, VPN, web).",
        "Logons from outside (4624 type 10 / 3), VPN logons, web exploitation in access logs."],
     "portal": "Log analysis rules: brute force, password spray, RDP from outside, web attacks, phishing indicators."},
    {"phase": "Execution", "steps": [
        "Prefetch, Amcache, 4688 / Sysmon 1 command lines, PowerShell 4104 script blocks, scheduled task actions."],
     "portal": "EVTX detections for encoded PowerShell, LOLBins, suspicious processes."},
    {"phase": "Persistence", "steps": [
        "Scheduled tasks (Tasks folder XML, 4698/4702, TaskScheduler 106/140/200), services (7045/4697), Run keys, "
        "WMI subscriptions, startup folders, new accounts (4720), cron / systemd / SSH keys on Linux."],
     "portal": "Detects new services, tasks, accounts and group changes in .evtx; hunt packs for persistence."},
    {"phase": "Credential access and privilege", "steps": [
        "LSASS access (Sysmon 10), credential dumping tools, browser credential / cookie theft (Login Data, Cookies), "
        "special privileges (4672), DCSync (4662 with replication rights), Kerberoasting (4769 RC4)."],
     "portal": "Domain-compromise detections: DCSync, Kerberoasting, AS-REP roasting, pass-the-hash patterns."},
    {"phase": "Lateral movement", "steps": [
        "Network logons between hosts (4624 type 3/10, 4648), RDP (1149, LSM 21/22/25), admin shares, PsExec "
        "(7045 PSEXESVC), WinRM, SSH between servers."],
     "portal": "Hunt packs: account on many hosts, RDP / SMB / WinRM movement."},
    {"phase": "Command and control, exfiltration", "steps": [
        "Map processes to connections (netstat / memory netscan); DNS and proxy for the indicators; beaconing "
        "(regular intervals); SRUM and firewall byte counts for data leaving; cloud storage and paste sites."],
     "portal": "IoC matching on every import, retro-hunt of case indicators, DNS tunnelling / DGA and rare-destination hunts."},
    {"phase": "Defence evasion", "steps": [
        "Log clearing (1102 / 104), Defender disabled (5001 / 5007), timestomping ($SI vs $FN), masquerading names "
        "and paths, deleted tools."],
     "portal": "EVTX detections for log clearing and security-tool tampering."},
    {"phase": "Memory analysis", "steps": [
        "Volatility 3: windows.pslist / pstree / cmdline / netscan / malfind / svcscan / dlllist; YARA over memory; "
        "compare with the disk."],
     "portal": "Searches uploaded memory and disk images for the case indicators (strings, ASCII and UTF-16)."},
    {"phase": "Malware triage", "steps": [
        "Hash, strings, PE metadata, YARA; detonate only in an isolated lab; never run samples on production."],
     "portal": "Hashes and indicators from reports and logs go into the IoC feed for hunting."},
    {"phase": "Impact", "steps": [
        "Files accessed or staged (LNK, jump lists, ShellBags, 4663), archives created, USB use, data sent out, "
        "encryption or destruction."],
     "portal": "Exfiltration and impact detections; data volume hunts."},
    {"phase": "Conclusions", "steps": [
        "State what is proven, what is likely and what cannot be determined from the evidence; list the evidence "
        "still missing; root cause; lessons; IoCs for the estate."],
     "portal": "The case study and forensic report state proven / supported / not determined and the evidence gaps."},
]


EMAIL_RULES = [
    ("Keep the original, not a forward", "Forwarding or copy-pasting destroys the headers. Save the original message as .eml "
     "(or .msg) from the recipient's mailbox and hash it."),
    ("Do not click, open or reply", "Do not open links or attachments on a normal computer, and never reply: it confirms the "
     "mailbox to the attacker. The portal examines everything offline."),
    ("Find every copy", "Search all mailboxes for the same Message-ID, sender and subject before purging; record who received it."),
    ("Secure the accounts", "If anyone entered a password or opened an attachment: reset the password, end all sessions, "
     "enforce two-factor sign-in (Kavach for NIC mail) and check inbox rules and forwarding."),
    ("NIC / Government mail", "For gov.in / nic.in mailboxes, request the login history (client IPs) and delivery logs from NIC "
     "through the nodal officer, and report to NIC-CERT and CERT-In within 6 hours."),
    ("Preserve the logs", "Ask for message trace, gateway, proxy and DNS logs for the incident window before rotation deletes them."),
]


def guide(kind="system"):
    if kind == "email":
        return {"golden_rules": [{"title": t, "text": x} for t, x in EMAIL_RULES],
                "volatility": [{"order": "1", "what": "Original messages (.eml / .msg)", "how": "from every recipient mailbox"},
                               {"order": "2", "what": "Mailbox log-in history and audit logs", "how": "sender and recipients"},
                               {"order": "3", "what": "Inbox rules and forwarding", "how": "before the attacker removes them"},
                               {"order": "4", "what": "Message trace / gateway logs", "how": "short retention on most services"},
                               {"order": "5", "what": "Proxy / DNS / firewall logs", "how": "who opened the links"},
                               {"order": "6", "what": "Endpoints of users who opened attachments", "how": "as for a compromised system"}],
                "platforms": [x for x in PLATFORMS if x["id"] in ("email",)], "analysis": EMAIL_ANALYSIS}
    return {"golden_rules": [{"title": t, "text": x} for t, x in GOLDEN_RULES],
            "volatility": [{"order": o, "what": w, "how": h} for o, w, h in VOLATILITY],
            "platforms": PLATFORMS, "analysis": ANALYSIS}


# ------------------------------------------------------------------ evidence tagging (gap analysis)

EMAIL_ANALYSIS = [
    {"phase": "Integrity", "steps": ["Hash each .eml / .msg on receipt; examine copies only."],
     "portal": "Hashes every message before and after the examination."},
    {"phase": "Header analysis", "steps": ["Read the Received chain bottom-up: the first external hop is the origin.",
                                           "Compare From, Return-Path, Reply-To, Sender and Message-ID domains; check the display name.",
                                           "Read Authentication-Results: SPF, DKIM, DMARC and their alignment with From."],
     "portal": "Parses every hop (IP, server, delay, time going back), checks identity, SPF / DKIM / DMARC and alignment, "
               "and verifies the DKIM body hash offline."},
    {"phase": "NIC / Government mail", "steps": ["Mail claiming gov.in / nic.in must originate from NIC servers; otherwise it is spoofed.",
                                                 "Look for gov.in look-alikes (gov-in, email-gov, kavach, nic-in) in sender and link domains.",
                                                 "For genuine NIC mail with a lure, the account is compromised: get its login history."],
     "portal": "Flags spoofed gov.in / nic.in senders, look-alike domains, Zimbra webmail client IPs and probable account takeover."},
    {"phase": "Content and links", "steps": ["Compare link text with the real target; expand shorteners offline; note look-alike domains.",
                                             "Note credential forms, QR codes and pressure wording."],
     "portal": "Lists every link with its real host and issues, forms, tracking pixels and social-engineering cues."},
    {"phase": "Attachments", "steps": ["Hash, identify the real type, check extension tricks, macros, remote templates, PDF "
                                       "actions, RTF objects, HTML smuggling and archive contents; detonate in a sandbox if needed."],
     "portal": "Does all of these statically and offline; nothing is executed."},
    {"phase": "Scope", "steps": ["Find every recipient (message trace) and every user who clicked or opened (proxy, DNS, EDR)."],
     "portal": "Searches the uploaded logs for the Message-ID, sender, link domains, origin IP and hashes, and the "
               "sender's log-ins (Zimbra audit oip=, sign-in logs)."},
    {"phase": "Reporting", "steps": ["Report to CERT-In (and NIC-CERT for NIC mail) within 6 hours; keep the chain of custody."],
     "portal": "Writes the e-mail forensic report and the case study and adds the case to the Case Library."},
]

MEM_EXT = (".mem", ".vmem", ".lime", ".dmp", ".raw", ".avml", ".core")
DISK_EXT = (".e01", ".ex01", ".dd", ".img", ".001", ".vmdk", ".vhd", ".vhdx", ".aff", ".aff4", ".s01", ".l01", ".dmg")

_NAME_TAGS = [
    (r"security\.evtx$|-security\.evtx$", "evtx_security"), (r"system\.evtx$", "evtx_system"),
    (r"sysmon", "evtx_sysmon"), (r"powershell", "evtx_powershell"), (r"terminalservices|rdp|localsessionmanager", "evtx_rdp"),
    (r"defender", "evtx_defender"), (r"taskscheduler", "evtx_taskscheduler"),
    (r"\bkape\b|velociraptor|cylr|triage", "triage"), (r"(^|[\\/])(system|software|sam|security|ntuser\.dat|usrclass\.dat|amcache\.hve)$", "registry"),
    (r"\.pf$", "prefetch"), (r"\$mft", "mft"), (r"autoruns", "autoruns"), (r"schtasks|scheduled.?tasks|[\\/]tasks[\\/]", "tasks"),
    (r"winaudit|audit.?report|systeminfo", "audit_report"), (r"netstat|tasklist|processes|ipconfig|dnscache|arp\.txt|klist|ss\.txt|ps\.txt|lsof", "live_state"),
    (r"hash(es)?\.(csv|txt)|\.sha256$|sha256sums|md5sums", "hash_list"), (r"history$|places\.sqlite|login data|cookies$", "browser"),
    (r"\.eml$|\.msg$|\.mbox$|\.emlx$", "email"),
    (r"message.?trac(e|king)|maillog|mail\.log|zimbra\.log|postfix|exchange|smtp|delivery.?log", "mail_logs"),
    (r"unified.?audit|mailbox.?(audit|log)|audit\.log|login.?history|sign.?in|signin|kavach|zimbra.?audit", "mailbox_audit"),
    (r"inbox.?rule|forwarding|mail.?filter|delegate", "mailbox_rules"),
    (r"gateway|proofpoint|mimecast|barracuda|fortimail|ironport|sophos.?email|url.?click|safelinks|sandbox", "mail_gateway"),
    (r"whois|spf|dmarc|dkim|dig\b|nslookup|dns-", "dns_records"), (r"statement|ticket|user.?report|complaint", "user_report"),
    (r"(^|[\\/])(sample|payload|infected)|\.(exe|dll|js|vbs|hta|lnk|iso|docm|xlsm)$", "sample"),
    (r"\.pcapng?$|\.cap$", "pcap"), (r"dhcp", "dhcp"), (r"\bnat\b", "nat"), (r"edr|crowdstrike|sentinelone|defender-detections|apex|trend|kaspersky|quarantine", "edr"),
    (r"auth\.log|secure$|syslog|messages$|journal|audit\.log|wtmp|btmp|lastlog|last\.txt", "linux_logs"),
    (r"crontab|cron\.|systemd|authorized_keys|bash_history|persist", "linux_persist"), (r"debsums|rpmva|recent\.txt", "linux_integrity"),
    (r"webroot|www", "web_root"), (r"ad-computer|ad-user|objmeta|deleted\.csv|gpo|get-ad", "ad_export"),
    (r"(^|[^a-z])dc\d*[^a-z]|domain.?controller", "dc_logs"), (r"mysql|postgres|mssql|oracle|db.?log", "db_logs"),
]
_TEXT_TAGS = [
    (r"WinAudit|Computer Name\s*[|:]|System Overview|Operating System\s*[|:].*Windows", "audit_report"),
    (r"Active Connections|Proto\s+Local Address", "live_state"), (r"Image Name\s+PID|USER\s+PID\s+%CPU", "live_state"),
    (r"TaskName\s*[,|].*Next Run Time|HostName,TaskName", "tasks"), (r"Entry Location.*Image Path|Autorun Entry", "autoruns"),
    (r"^Received: from |^Message-ID:", "email"),
    (r"status=(sent|bounced|deferred)|MessageTrackingLog|RecipientAddress|message-?id\s*[,=:]", "mail_logs"),
    (r"cmd=Auth|\boip=\d|UserLoggedIn|MailItemsAccessed|New-InboxRule|Set-InboxRule|UpdateInboxRules", "mailbox_audit"), (r"Get-ADComputer|DistinguishedName\s*:.*DC=", "ad_export"),
]
_LOGTYPE_TAGS = {"firewall": "firewall", "proxy": "proxy", "dns": "dns", "vpn": "vpn", "ids": "ids", "web": "web",
                 "windows": "evtx_security", "linux": "linux_logs", "auth": "linux_logs", "syslog": "linux_logs",
                 "mail": "mail_logs", "edr": "edr", "dhcp": "dhcp"}


def tags_for(name, kind="", text="", log_types=(), channels=()):
    low = name.lower().replace("\\", "/")
    tags = set()
    if kind == "memory" or low.endswith(MEM_EXT) or re.search(r"(^|[^a-z])(mem|memory|ram)([^a-z]|$)", low) and low.endswith((".raw", ".bin")):
        tags.add("mem_image")
    if kind == "disk" or low.endswith(DISK_EXT):
        tags.add("disk_image")
    for rx, t in _NAME_TAGS:
        if re.search(rx, low):
            tags.add(t)
    for rx, t in _TEXT_TAGS:
        if text and re.search(rx, text[:200000], re.I | re.M):
            tags.add(t)
    for lt in log_types or ():
        for k, t in _LOGTYPE_TAGS.items():
            if k in str(lt).lower():
                tags.add(t)
    for ch in channels or ():
        c = str(ch).lower()
        if c == "security":
            tags.add("evtx_security")
        elif c == "system":
            tags.add("evtx_system")
        elif "sysmon" in c:
            tags.add("evtx_sysmon")
        elif "powershell" in c:
            tags.add("evtx_powershell")
        elif "terminalservices" in c:
            tags.add("evtx_rdp")
        elif "defender" in c:
            tags.add("evtx_defender")
        elif "taskscheduler" in c:
            tags.add("evtx_taskscheduler")
        elif "directory service" in c or "dns server" in c:
            tags.add("dc_logs")
    if kind == "image":
        tags.add("screenshot")
    return tags


def platforms_for(tags, text="", kind="system"):
    """Which platforms the evidence concerns (used to choose the checklist to check against)."""
    if kind == "email":
        p = ["email"]
        if tags & {"evtx_security", "evtx_sysmon", "edr", "triage", "prefetch", "mem_image", "audit_report"}:
            p.append("windows")
        return p
    p = []
    win = {"evtx_security", "evtx_system", "evtx_sysmon", "evtx_powershell", "audit_report", "registry", "prefetch", "mft",
           "autoruns", "tasks", "triage"}
    if tags & win or re.search(r"\bwindows\b", text or "", re.I):
        p.append("windows")
    if "dc_logs" in tags or "ad_export" in tags or re.search(r"domain controller|active directory|\bdomain[- ]joined", text or "", re.I):
        p.append("dc")
    if tags & {"linux_logs", "linux_persist", "linux_integrity"}:
        p.append("linux")
    p.append("network")
    if "email" in tags or "mail_logs" in tags or re.search(r"phishing|spear[- ]?phish|e-?mail lure", text or "", re.I):
        p.append("email")
    if "web_root" in tags or re.search(r"web ?shell|defacement|sql injection|web server", text or "", re.I):
        p.append("web")
    if p == ["network"]:
        p.insert(0, "windows")
    return p


def gap_analysis(evidence, kind="system"):
    """evidence: [{"name", "tags": set|list}] -> per platform item: provided (with files) or missing."""
    all_tags = set()
    for e in evidence:
        all_tags |= set(e.get("tags") or ())
    text = " ".join(e.get("hint", "") for e in evidence)
    out = []
    for pid in platforms_for(all_tags, text, kind):
        plat = next(x for x in PLATFORMS if x["id"] == pid)
        items = []
        for it in plat["items"]:
            files = [e["name"] for e in evidence if set(e.get("tags") or ()) & set(it["tags"])]
            items.append({"id": it["id"], "priority": it["priority"], "what": it["what"], "why": it["why"],
                          "how": it["how"], "provided": bool(files), "files": files[:12]})
        out.append({"platform": pid, "name": plat["name"], "items": items,
                    "provided": sum(1 for i in items if i["provided"]), "total": len(items)})
    return out


def markdown(kind="system"):
    g = guide(kind)
    out = ["# " + ("E-mail incident (phishing / spoofing / BEC, NIC mail): what to collect and what forensics to do"
                   if kind == "email" else "When a system is compromised: what to collect and what forensics to do"), "",
           "## Golden rules", ""]
    out += [f"- **{r['title']}.** {r['text']}" for r in g["golden_rules"]]
    out += ["", "## Order of volatility (collect top to bottom)", "", "| # | Evidence | How |", "|---|---|---|"]
    out += [f"| {v['order']} | {v['what']} | {v['how']} |" for v in g["volatility"]]
    for p in g["platforms"]:
        out += ["", f"## {p['name']}", ""]
        for it in p["items"]:
            out += [f"### [{it['priority']}] {it['what']}", "", it["why"], ""] + [f"    {c}" for c in it["how"]] + [""]
    out += ["## Forensic analysis", ""]
    for a in g["analysis"]:
        out += [f"### {a['phase']}", ""] + [f"- {s}" for s in a["steps"]] + [f"- *In this portal:* {a['portal']}", ""]
    out += ["All commands only read. Run them from external media, write to external media, hash the output, and "
            "keep a chain-of-custody record."]
    return "\n".join(out)
