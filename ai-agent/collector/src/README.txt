TG FORENSIC COLLECTOR 1.0 (read-only triage collection for the SOC portal)

WHAT IT COLLECTS
  system    OS, time zone, users, sessions, DOMAIN OR WORKGROUP (domain controller, Azure AD join, GPO)
  network   IP configuration, routing table, TRAFFIC ROUTE (tracert to gateway / DNS / -TraceTarget),
            live connections with the owning program, DNS cache, ARP, proxy, VPN, firewall, Wi-Fi, shares, hosts
  software  installed programs, install / uninstall history, services, drivers, scheduled tasks, autoruns
  activity  downloads (with the web address they came from), programs run, recent files, PowerShell history,
            USB devices, running processes with SHA-256, recycle bin
  browsers  Chrome, Edge, Brave, Opera, Vivaldi, Firefox history and download databases of every user
  eventlogs Security, System, Application, PowerShell, Sysmon, RDP, Defender, Task Scheduler, WMI, BITS, firewall ...
  registry  SYSTEM, SOFTWARE, SAM, SECURITY, Amcache, NTUSER.DAT / UsrClass.dat, SRUM
  Every file is hashed (SHA-256): manifest.json + chain-of-custody.txt. Nothing on the computer is changed.

OUTPUT
  C:\TG-Forensics\<COMPUTER>_<UTC time>\   and   C:\TG-Forensics\<COMPUTER>_<UTC time>.zip (+ .sha256)

RUN
  Double-click TG-Collect.exe (asks for administrator rights), or from an administrator prompt:
    TG-Collect.exe -CaseRef INC-42 -Examiner "A. Analyst" -Destination \\soc-server\collections
  Options: -OutRoot <folder>  -Days <n> (only the last n days of event logs)  -TraceTarget <host/IP>
           -NoHives (skip registry hives)  -NoZip  -Quiet
  MSI, silent, collect at once (GPO / SCCM / Intune):
    msiexec /i TG-Collect.msi /qn COLLECT=1 CASEREF="INC-42" DEST="\\soc-server\collections"
  Without the EXE:  powershell -ExecutionPolicy Bypass -File TG-Collect.ps1

THEN
  Copy the .zip to the analyst PC (use a clean USB stick or the evidence share) and import it in the portal:
  Endpoint Activity -> Import collection. You can also add it as evidence in Case Builder.
