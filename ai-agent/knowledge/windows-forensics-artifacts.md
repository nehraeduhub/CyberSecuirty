# Windows forensic artifacts and collection order

## Order of volatility (collect first to last)
1. Memory (RAM image with WinPmem / DumpIt / Magnet RAM Capture) and running processes, network connections (netstat -ano), logged-on users.
2. Event logs: Security, System, Application, PowerShell/Operational, Sysmon, TerminalServices, Windows Defender, Task Scheduler, WMI-Activity.
3. Registry hives: SYSTEM, SOFTWARE, SAM, SECURITY, NTUSER.DAT and UsrClass.dat of each user, Amcache.hve.
4. File system metadata: $MFT, $UsnJrnl:$J, $LogFile; Prefetch; LNK files; Jump Lists; Recycle Bin.
5. Browser history, mail stores, scheduled tasks folder, services, startup folders, WMI repository.
6. Full disk image (E01) when the case needs it.

## Key event IDs
- 4624 / 4625 logon success / failure (type 2 interactive, 3 network, 10 RDP); 4648 explicit credentials; 4672 special privileges.
- 4720 user created, 4722 enabled, 4724 password reset, 4728/4732/4756 added to a group, 4740 account locked.
- 4688 process creation (with command line), 4697/7045 service installed, 4698 scheduled task created, 1102 Security log cleared.
- 4768/4769/4771 Kerberos TGT / service ticket / pre-auth failure; 4776 NTLM validation.
- 5140/5145 network share access; 4662 directory service object access (DCSync).
- Sysmon 1 process, 3 network, 7 image load, 8 remote thread, 10 process access, 11 file create, 13 registry, 22 DNS.

## Execution evidence
Prefetch (last 8 run times), Amcache and Shimcache (presence and SHA-1), UserAssist (GUI programs per user), BAM/DAM (last run per user), SRUM (network and application use per hour).

## Persistence locations
Run / RunOnce keys, services, scheduled tasks, WMI subscriptions, startup folders, Winlogon Userinit / Shell, Image File Execution Options, AppInit_DLLs, GPO scripts.

## Rules
Hash every item (SHA-256) at collection, write the chain of custody, work on copies, keep times in UTC, and note the tool and version used.
