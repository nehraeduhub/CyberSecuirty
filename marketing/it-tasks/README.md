# RJ NEHRA | DAILY IT TASK

A daily reel series: every day, one real IT task is performed on screen step by step. The screens show the Run box, the command, the window and the folder or registry path, then a recap and the precautions. Narration is in the owner's cloned voice.

- **Format:** 9:16, 1080×1920, about 60–100 s each, with a blue/red/white thumbnail (`.jpg`).
- **Order:** daily Windows use, then networking and troubleshooting, then security, then Active Directory, Linux, switches, routers and UTM/firewall.
- **Scripts:** `tasks/epNNN.json`. Videos go to `out/NNN-Title.mp4` plus `.jpg`.
- **Pipeline:** the same one as Cyber Jaal (`src/`: narration → owner clone voice → music and typing/click sfx → frames → MP4). The on-screen UI scenes live in `src/it-scenes.js`.

## Hook, title and look (for social media engagement)

- **Hook:** the benefit, with a number, in the first 2 seconds. Examples: "1 CLICK और आपका Laptop / Desktop Safe", "10 सेकंड में Wi-Fi Password", "ये 1 Command Hacker को रोकेगी".
- **Title (top pill and file name):** short, curiosity-led, Hinglish ("Pen Drive Data Chori Band").
- **Thumbnail:** a big number or 1–2 words, plus a benefit line, in blue/red/white.
- **Background:** dotted white (blue dots with some red) behind every working screen. The hook stays dark and punchy.

## Viral script format (about 55–60 s)

1. **Pattern-interrupt hook (0–6 s):** show the danger or benefit happening (`laptop` scene, e.g. "10 सेकंड में आपका DATA चोरी!"), with a big number and short sentences.
2. **Open loop (3 s):** "आख़िर तक देखिए 👀 · एक Secret Command भी है", so people stay to the end.
3. **Fast steps (3–9 s each):** keys → Run → window or registry → change, each synced to the voice.
4. **Payoff:** the result shown (`laptop` with `mode: block`, or a before/after).
5. **Secret command (the promised reward):** a one-line terminal shortcut.
6. **Engagement:** Save · Share · Comment a keyword (e.g. "USB") · Follow (`engage` scene).
7. **Closing:** RJ Nehra plus a teaser of tomorrow's task (`next`).

Safety notes (admin rights, backup) go in the `source` line, which is on screen the whole time.

## On-screen scene types

| type | shows |
|---|---|
| `keys` | keyboard shortcut keycaps being pressed (Win + R) |
| `run` | Windows Run box, command typed, OK clicked |
| `regedit` | Registry Editor: path typed in the address bar, tree opens, value highlighted, optional Edit-value dialog (`edit`), zoom callout |
| `term` | terminal with commands typed and output (`shell`: cmd, ps, bash, cisco, forti, ssh) |
| `explorer` | File Explorer: path typed, items listed, one item highlighted |
| `window` | any settings window or web admin page (`url`), with toggles, checkboxes, radios, fields, drop-downs and buttons changed one by one |
| `recap` | numbered steps with command chips |
| `laptop` | animated laptop + pen drive: `mode: steal` (data copying, red alert) or `mode: block` (BLOCKED stamp) |
| `engage` | Save / Share / Comment / Follow cards |

The Cyber Jaal scene types (`hook`, `presenter`, `cards`, `tips`, `icons`, `closing` and others) are also available.

## Topic catalogue (120 tasks)

### Part 1 · Daily Windows use (1–40)
1. USB storage enable / disable (regedit, `reg add`)
2. Show a saved Wi-Fi password (`netsh wlan show profile name=… key=clear`)
3. Clear the DNS cache (`ipconfig /flushdns`)
4. Network reset (`netsh winsock reset`, `netsh int ip reset`)
5. Check your IP address (`ipconfig /all`)
6. Full system info (`systeminfo`, `msinfo32`)
7. Laptop serial number and model (`Get-CimInstance Win32_BIOS`)
8. Repair corrupt system files (`sfc /scannow`)
9. Windows image repair (`DISM /Online /Cleanup-Image /RestoreHealth`)
10. Disk check (`chkdsk C: /f`)
11. Clean temp files (`%temp%`, `temp`, Disk Cleanup)
12. Turn off startup apps (Task Manager, `shell:startup`)
13. Close a hung app (`tasklist`, `taskkill /im … /f`)
14. Shutdown / restart timer (`shutdown /s /t`, `shutdown /a`)
15. Battery health report (`powercfg /batteryreport`)
16. Show hidden files and file extensions
17. Fix stuck Windows Update (`net stop wuauserv`, SoftwareDistribution)
18. Clear a stuck print queue (`net stop spooler`)
19. Map a network drive (`net use Z: \\server\share`)
20. Share a folder and set permissions
21. Turn on Remote Desktop and connect (`mstsc`)
22. Create a local user from cmd (`net user /add`, `net localgroup`)
23. Reset a local user's password (`lusrmgr.msc`, `net user`)
24. Environment variables / PATH
25. Block a website with the hosts file
26. Defender scan from PowerShell (`Start-MpScan`)
27. BitLocker status and turn on (`manage-bde -status`)
28. Event Viewer: find why the PC shut down (Event ID 41, 6008)
29. Reliability Monitor (`perfmon /rel`)
30. Disk Management: create a new partition (`diskmgmt.msc`)
31. Repair a USB drive (`diskpart`: `clean`, `create partition`)
32. Safe Mode boot (`msconfig`)
33. Group Policy: block Control Panel (`gpedit.msc`)
34. Group Policy: block CMD for users
35. Windows Firewall: block an app's internet access
36. Find open ports and which app owns them (`netstat -ano`)
37. Wi-Fi problem report (`netsh wlan show wlanreport`)
38. Folder backup (`robocopy /MIR`)
39. Daily automatic task (`schtasks /create`)
40. God Mode folder (every setting in one place)

### Part 2 · Networking & troubleshooting (41–55)
41. `ping`: what the result means
42. `tracert`: where the path breaks
43. `nslookup`: DNS check
44. `pathping`: packet loss
45. Port test (`Test-NetConnection -Port`)
46. ARP table (`arp -a`)
47. Set a static IP from cmd (`netsh interface ip set address`)
48. Change the DNS server (`netsh interface ip set dns`)
49. Routing table (`route print`, `route add`)
50. MAC address (`getmac`)
51. Turn a network adapter off and on (`netsh interface set interface`)
52. Who is using the internet (Resource Monitor)
53. Slow internet checklist
54. Fix "No internet, secured"
55. Turn the laptop into a hotspot (Mobile hotspot)

### Part 3 · Security (56–65)
56. Find suspicious connections (`netstat -b`)
57. Firewall status (`netsh advfirewall show allprofiles`)
58. Password policy (`net accounts`, `secpol.msc`)
59. Account lockout policy
60. Login audit: Event ID 4624 / 4625
61. Turn off SMBv1 (`Disable-WindowsOptionalFeature`)
62. Microsoft Defender Offline scan
63. Check a file's hash (`certutil -hashfile`)
64. Encrypt a folder (`cipher /e`, EFS)
65. Securely wipe free space (`cipher /w`)

### Part 4 · Active Directory (66–80)
66. Install the AD DS role (`Install-WindowsFeature AD-Domain-Services`)
67. Promote a server to Domain Controller
68. Join a PC to the domain
69. Create a user (ADUC and `New-ADUser`)
70. Reset a password and unlock an account
71. Create an OU and move users
72. Create a group and add members
73. Find locked-out users (`Search-ADAccount -LockedOut`)
74. GPO: same wallpaper for everyone
75. GPO: block USB across the whole domain
76. GPO: map a network drive automatically
77. `gpupdate /force` and `gpresult /r`
78. Find inactive computers (`Search-ADAccount -AccountInactive`)
79. DNS: create an A record
80. DHCP: create a scope

### Part 5 · Linux (81–95)
81. Basic navigation (`pwd`, `ls`, `cd`)
82. File permissions (`chmod`)
83. Users and ownership (`useradd`, `passwd`, `chown`)
84. Give a user sudo (`usermod -aG sudo`)
85. Packages (`apt update`, `apt install`)
86. Services (`systemctl start / enable / status`)
87. IP and routes (`ip a`, `ip route`)
88. Static IP (netplan)
89. Firewall (`ufw`)
90. SSH and key login
91. Disk usage (`df -h`, `du -sh`)
92. Processes (`top`, `kill`)
93. Search logs (`find`, `grep`, `journalctl`)
94. Backup (`tar`) and copy (`scp`)
95. Scheduled jobs (`cron`)

### Part 6 · Switches, Cisco IOS (96–105)
96. Console connection and IOS modes
97. Hostname, enable secret, banner
98. Create a VLAN and assign ports
99. Trunk port
100. `show interfaces status`, `show mac address-table`
101. Port security
102. Turn on SSH on the switch
103. Save and back up the config (`copy run start`, TFTP)
104. PortFast and BPDU Guard
105. Port description and shutdown / no shutdown

### Part 7 · Routers (106–113)
106. Interface IP configuration
107. Static route
108. DHCP server on the router
109. NAT overload (PAT)
110. Inter-VLAN routing (router on a stick)
111. ACL: block one host
112. OSPF basics
113. `show ip route` and troubleshooting

### Part 8 · UTM / Firewall, FortiGate (114–120)
114. First login and interface setup
115. Firewall policy LAN → WAN
116. Web filter: block social media
117. Application control
118. SSL VPN user setup
119. Port forwarding (Virtual IP)
120. Config backup and firmware check
