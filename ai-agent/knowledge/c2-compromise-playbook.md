# C2 compromise of a workstation: evidence, hunting, forensics and reporting

A playbook for the case the SOC sees most often: an outside notification (for example from CERT-In) says a
workstation is talking to attacker command-and-control (C2). It is written from real compromised-system cases
and is used by the AI Analyst, the Case Builder and the hunt packs.

## 1. What these intrusions look like

Typical chain, as publicly reported for APT groups targeting Indian government and defence networks
(for example APT36 / Transparent Tribe, SideCopy) and for commodity stealers:

| Step | What happens | ATT&CK |
|---|---|---|
| Lure | A policy-, salary- or event-themed archive or document arrives by e-mail, chat or a download link. Inside is an executable dressed as a document (`report.pdf.exe`, a shortcut, an HTA) and a decoy PDF that opens so the user sees nothing odd. | T1566, T1204.002, T1036 |
| Execution | The user opens it from `Downloads` (or a temporary archive folder). | T1204.002 |
| Persistence | A copy of the implant is dropped under the user profile with a trusted name in a slightly wrong folder (a fake `OneDriveStandaloneUpdater.exe` in `AppData\Local\Microsoft\<lookalike>\`), plus a scheduled task or Run key whose name imitates a Microsoft / Google updater (extra letters, plural words). | T1053.005, T1547.001, T1036.004, T1036.005 |
| C2 | The implant talks over HTTPS to legitimate web services so the traffic blends in: Firebase realtime databases (`*.firebaseio.com`), GitHub raw / gists, Google Drive, Telegram bot API, Discord webhooks, Slack, paste sites, dynamic DNS, or a VPS. | T1102, T1071.001, T1573 |
| Tool transfer | Extra tools arrive as archives in `Documents` / `Public` / `ProgramData` (for example `aa.zip`). | T1105 |
| Credential theft | Browser cookie and saved-password stealers (ChromeKatz / CookieKatz, LaZagne, custom stealers), keyloggers, screenshots. | T1539, T1555.003, T1056.001, T1113 |
| Exfiltration | Over the same C2 channel or to cloud storage. Often **not established** by the evidence. | T1041, T1567 |

Remember: the same services are used legitimately by many people. Block or alert on the **exact hostnames and
addresses** from the case, never on the whole platform, unless the network owner approves.

## 2. First hour: collect before you change anything

1. **Do not** reboot, isolate by pulling the cable, delete the task, or reset accounts before collection: each of
   these destroys evidence. Get the incident lead's approval for every change.
2. Volatile data first (order of volatility): memory image (WinPMem / Magnet RAM Capture / DumpIt), then
   `netstat -ano` with the owning process, DNS cache, ARP, running processes with command lines and hashes,
   logged-on sessions, scheduled tasks (`schtasks /query /v /fo csv`).
3. Run the **TG forensic collector** (`TG-Collect.exe -CaseRef <ref>`, as administrator). It collects all of the
   above plus browser history, downloads with their source URL, install / uninstall history, Prefetch,
   UserAssist, BAM, USB history, NETLOGON history, network profiles, profile-to-SID map, task XML, event logs,
   registry hives, Amcache and SRUM, with SHA-256 of every file and a chain-of-custody record.
4. Disk image through a write-blocker (FTK Imager / ewfacquire to E01), verify the acquisition hash.
5. Outside the PC, request now, before they roll over: proxy, firewall, DNS and DHCP logs for the period; EDR / AV
   console events and quarantine (with the endpoint IP and user per date); domain controller Security logs
   (`wevtutil epl Security`) and AD objects (`Get-ADComputer <PC> -Properties *`, deleted objects, `Get-ADUser`).

## 3. Domain membership is not domain contact

A frequent question in these cases is "was the PC on our domain network when it was compromised, or did it use
another connection?". Answer the two questions separately:

| Question | Evidence | Strength |
|---|---|---|
| Was the PC a domain member? | System profile (WinAudit / systeminfo) shows the domain; event records name `PC.domain.fqdn`; `nltest /sc_verify:<domain>` succeeds; local Administrators contains `<DOMAIN>\Domain Admins`; the AD computer object (live or deleted) with its creation and deletion dates. | Direct |
| Was the user a domain user? | The profile path `C:\Users\<account>` maps to the domain SID in `ProfileList` (confirm in the image); `Get-ADUser` shows the account and its creation date. | Direct |
| Did the PC reach a DC on a given date? | DC Security log (4768 / 4769 / 4624 from the PC) **only if the DC log covers that date**; computer `LastLogonDate` (only the latest value, and `lastLogonTimestamp` replicates up to ~14 days late). | Direct only within coverage |
| Was the PC off the domain network at a boot? | NETLOGON 5719 at that boot (no DC answered). It can also appear briefly before the network link is ready, so it **supports** but does not prove an off-network session. | Supporting |
| Did it use another connection? | Network profiles (`NetworkList\Profiles` first / last connected, type Wired / Wireless / Mobile broadband / VPN), WLAN profiles, SRUM network usage per interface, SetupAPI (`setupapi.dev.log`) and USBSTOR for USB modems / tethering, EDR events with the endpoint IP per date, DHCP leases. | Direct when dated |

Rules:
- Always state the **coverage** of each log (oldest and newest event). Absence of a log entry is never proof
  that something did not happen if the log does not cover that day.
- Cached credentials let a domain user log on with no DC, so membership alone says nothing about contact.
- A computer account that was deleted later: find who deleted it (DC event 4743 or the change record).

## 4. Hunting across the estate

Use the portal's hunt packs (Threat Hunting → packs) against all imported logs, not only the reported PC:

| Hunt pack | Looks for |
|---|---|
| HP-T1102-FB | C2 over Firebase, Telegram, Discord, GitHub raw, paste sites, tunnels, dynamic DNS |
| HP-T1036-ONEDRIVE | OneDrive / Edge / Google updaters running from the wrong folder |
| HP-T1053-MASQ | Scheduled tasks named like OneDrive / Microsoft / Google updaters |
| HP-T1204-LURE | Executables launched from Downloads or archive temp folders, double extensions |
| HP-T1539 | Browser cookie / password theft (ChromeKatz, LaZagne, remote-debugging abuse) |
| HP-T1105-STAGE | Tool archives staged in user folders, PowerShell / curl downloads |
| HP-NETLOGON-5719 | Boots where no DC answered, per host per day |
| HP-T1071-RARE | External destinations contacted by only one host |
| HP-T1071 (beaconing) | Regular connections to one destination |
| HP-T1219 | Remote-access tools |

Also: retro-hunt every case indicator (IP, domain, hash, task name, file path) over the whole history, and add
the confirmed ones to the IoC feed so every future import is matched.

## 5. Forensic analysis on the image / collection

- **Execution**: Prefetch (first / last run, run count), Amcache (SHA-1, first run), Shimcache, UserAssist, BAM,
  4688 / Sysmon 1 if enabled.
- **Persistence**: `C:\Windows\System32\Tasks\` XML (author, trigger, action, registration date), Run / RunOnce
  keys, services (7045), WMI subscriptions, Startup folders.
- **Origin of the lure**: `Zone.Identifier` (HostUrl, ReferrerUrl) on the file in Downloads, browser download
  history (Chrome `History` → `downloads`, `downloads_url_chains`), mail client cache, chat downloads.
- **C2**: DNS cache, browser history, SRUM network usage per application, proxy / firewall logs, memory strings
  (URLs, Firebase project names, bot tokens), the implant's config.
- **Credential theft**: access to browser `Login Data` / `Cookies` / `Local State`, LSASS access (Sysmon 10).
- **Second connection**: network profiles, WLAN profiles, SetupAPI / USBSTOR, SRUM per interface (see section 3).
- **Who and when**: correlate every artefact on one timeline (UTC), tag each finding Direct / Supporting /
  Inference / Not established.

## 6. Containment and recovery (after collection, with approval)

1. Isolate the PC through the EDR (network containment keeps the agent connected) rather than pulling power.
2. Block the exact C2 hostnames / addresses at the proxy, firewall and DNS; sinkhole where possible.
3. Reset the user's password, revoke sessions and tokens, and reset every password saved in the browser (stealers
   take them); check mail rules and forwarding.
4. Remove persistence only after imaging; rebuild the PC from a known-good image rather than cleaning it.
5. Check other systems the user logged on to and every host that contacted the same indicators.

## 7. The questions every report must answer

1. Was the system a domain member during the attack? (with the membership period)
2. Which user account was involved, and is it a domain account?
3. When did the malicious activity start, and when was it last seen?
4. How did the attacker get in, and how did it stay (persistence)?
5. Was C2 communication seen, to which hosts, and over which network path?
6. Were credentials or sessions stolen?
7. Did the attacker move to other systems?
8. Did data leave the network? (say **Not established** if no record shows it)
9. Do the logs cover the attack dates? (coverage table)
10. Was the system on the domain network on each attack date, or on another connection?
11. Which indicators must be blocked and hunted?
12. What must be fixed so it does not happen again?

## 8. Typical weaknesses found and their fixes

| Weakness | Fix |
|---|---|
| Detected only by an outside notification after months | Central EDR + SIEM monitoring with alert routing; hunt regularly |
| DC / endpoint logs kept for days | Forward to the SIEM, keep at least 180 days (CERT-In Directions 2022) |
| Host firewall off, RDP open to all | Firewall on; RDP only from admin hosts; NLA |
| No account lockout, no screen lock | Lockout after 5–10 attempts; screen lock by GPO |
| Built-in administrator used daily | Named admin accounts; LAPS for local admin passwords |
| Out-of-support Office / Java / browser | Patch or remove; application allow-listing |
| Users can run executables from Downloads | AppLocker / WDAC rules; block double-extension and archive-executable attachments |
| PC can join other networks (Wi-Fi, USB modem) | 802.1X / NAC, block USB modems and Wi-Fi by GPO on wired workstations |

## 9. Reporting

- Report to CERT-In within 6 hours of noticing (CERT-In Directions, April 2022), with the indicators and the
  log excerpts; follow your department's policy for internal escalation.
- Write the case study in the portal format: case at a glance with the key questions, timeline, attack flow with
  ATT&CK, the system, security findings, domain proof, log coverage and domain contact, indicators, lessons and
  open actions. Every finding carries its evidence tag.
