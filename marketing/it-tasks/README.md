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

## All 120 reels (complete)

| # | Title | Video (thumbnail: same name .jpg) |
|---|---|---|
| 1 | Pen Drive Data Chori Band — 1 Click और आपका Laptop / Desktop Safe | `out/001-Pen-Drive-Data-Chori-Band.mp4` (1:05) |
| 2 | Wi-Fi Password 10 Second Mein — भूला हुआ Wi-Fi Password 10 सेकंड में | `out/002-Wi-Fi-Password-10-Second-Mein.mp4` (1:12) |
| 3 | Internet Problem 1 Click Fix — Website नहीं खुल रही? 4 Commands से Fix | `out/003-Internet-Problem-1-Click-Fix.mp4` (1:19) |
| 4 | Laptop Battery Health Check — Battery की असली Health 1 Command में | `out/004-Laptop-Battery-Health-Check.mp4` (1:03) |
| 5 | Apna IP Address Kaise Dekhein — Local IP + Public IP 10 सेकंड में | `out/005-Apna-IP-Address-Kaise-Dekhein.mp4` (0:52) |
| 6 | Laptop Ki Puri Kundli — RAM, Windows, Boot Time — 1 Command | `out/006-Laptop-Ki-Puri-Kundli.mp4` (0:48) |
| 7 | Laptop Serial Number 5 Second — Serial Number और Model बिना पलटे | `out/007-Laptop-Serial-Number-5-Second.mp4` (0:47) |
| 8 | Windows Repair sfc scannow — ख़राब System Files खुद Repair | `out/008-Windows-Repair-sfc-scannow.mp4` (1:01) |
| 9 | DISM Windows Image Repair — जब sfc भी फेल हो जाए | `out/009-DISM-Windows-Image-Repair.mp4` (0:51) |
| 10 | Hard Disk Health Check — Hard Disk / SSD ख़राब तो नहीं? | `out/010-Hard-Disk-Health-Check.mp4` (0:55) |
| 11 | Temp Files Saaf Laptop Fast — GBs का कचरा 30 सेकंड में साफ़ | `out/011-Temp-Files-Saaf-Laptop-Fast.mp4` (0:52) |
| 12 | Laptop Fast Start Karo — Startup Apps बंद, Boot Fast | `out/012-Laptop-Fast-Start-Karo.mp4` (0:52) |
| 13 | Hang App 1 Command Se Band — Not Responding? Force Close | `out/013-Hang-App-1-Command-Se-Band.mp4` (0:44) |
| 14 | Laptop Auto Shutdown Timer — Movie देखते सो गए? Laptop खुद बंद | `out/014-Laptop-Auto-Shutdown-Timer.mp4` (0:58) |
| 15 | Purane Wi-Fi Delete Karo — Saved Wi-Fi की सफ़ाई | `out/015-Purane-Wi-Fi-Delete-Karo.mp4` (0:52) |
| 16 | Photo Nahi Virus Hai — File Extensions दिखाओ, Virus पकड़ो | `out/016-Photo-Nahi-Virus-Hai.mp4` (1:02) |
| 17 | Windows Update Atka Fix — Update 0% पर अटका? Reset करो | `out/017-Windows-Update-Atka-Fix.mp4` (0:55) |
| 18 | Printer Atka 1 Click Fix — Print Queue अटकी? साफ़ करो | `out/018-Printer-Atka-1-Click-Fix.mp4` (0:50) |
| 19 | Network Drive Map Karo — Server Folder अपने PC में Z: Drive | `out/019-Network-Drive-Map-Karo.mp4` (0:49) |
| 20 | Folder Share Karo Network Me — पूरे Office में 1 Folder Share | `out/020-Folder-Share-Karo-Network-Me.mp4` (0:55) |
| 21 | Ghar Baithe Office PC Chalao — Remote Desktop ON + Connect | `out/021-Ghar-Baithe-Office-PC-Chalao.mp4` (0:58) |
| 22 | Naya User 1 Command Me — बच्चों / Guest के लिए अलग Account | `out/022-Naya-User-1-Command-Me.mp4` (0:53) |
| 23 | Local Password Reset — User का Password Reset करो | `out/023-Local-Password-Reset.mp4` (1:00) |
| 24 | PATH Variable Samjho — not recognized Error Fix | `out/024-PATH-Variable-Samjho.mp4` (0:52) |
| 25 | Koi Bhi Website Block Karo — Hosts File से Site Block | `out/025-Koi-Bhi-Website-Block-Karo.mp4` (0:59) |
| 26 | Free Antivirus Already Hai — Windows Defender Scan 1 Command | `out/026-Free-Antivirus-Already-Hai.mp4` (0:56) |
| 27 | Laptop Chori Data Safe — BitLocker Status + Recovery Key | `out/027-Laptop-Chori-Data-Safe.mp4` (0:54) |
| 28 | PC Khud Band Kyun Hua — Event Viewer से असली वजह | `out/028-PC-Khud-Band-Kyun-Hua.mp4` (0:56) |
| 29 | PC Health Ka Graph — Reliability Monitor · Crash History | `out/029-PC-Health-Ka-Graph.mp4` (0:52) |
| 30 | C Drive Se Nayi D Drive — Disk Management · New Partition | `out/030-C-Drive-Se-Nayi-D-Drive.mp4` (0:52) |
| 31 | Kharab Pen Drive Zinda Karo — diskpart से Pen Drive Repair | `out/031-Kharab-Pen-Drive-Zinda-Karo.mp4` (1:00) |
| 32 | Safe Mode Me Kaise Jaayein — Virus / Driver Problem में Safe Mode | `out/032-Safe-Mode-Me-Kaise-Jaayein.mp4` (0:53) |
| 33 | Control Panel Par Taala — Group Policy से Settings Lock | `out/033-Control-Panel-Par-Taala.mp4` (0:47) |
| 34 | Staff Ke Liye CMD Band — Command Prompt + Apps Block | `out/034-Staff-Ke-Liye-CMD-Band.mp4` (0:50) |
| 35 | Kisi App Ka Internet Band — Firewall Rule · App Block | `out/035-Kisi-App-Ka-Internet-Band.mp4` (0:52) |
| 36 | Kaun Sa App Kaun Sa Port — netstat -ano · Port + PID | `out/036-Kaun-Sa-App-Kaun-Sa-Port.mp4` (0:50) |
| 37 | Wi-Fi Baar Baar Katta Hai — Wi-Fi की Medical Report | `out/037-Wi-Fi-Baar-Baar-Katta-Hai.mp4` (0:58) |
| 38 | Super Fast Backup Robocopy — Copy-Paste से 10x तेज़ Backup | `out/038-Super-Fast-Backup-Robocopy.mp4` (0:51) |
| 39 | Har Raat Apne Aap Backup — schtasks · Auto Task | `out/039-Har-Raat-Apne-Aap-Backup.mp4` (0:46) |
| 40 | Windows Ka God Mode — 200+ Settings एक Folder में | `out/040-Windows-Ka-God-Mode.mp4` (0:52) |
| 41 | Ping Ka Asli Matlab — Internet कहाँ टूटा? 3 Ping में पता | `out/041-Ping-Ka-Asli-Matlab.mp4` (0:53) |
| 42 | Tracert Raasta Dekho — Internet का पूरा रास्ता | `out/042-Tracert-Raasta-Dekho.mp4` (0:55) |
| 43 | Nslookup DNS Check — Website नहीं खुल रही? DNS जाँचो | `out/043-Nslookup-DNS-Check.mp4` (0:56) |
| 44 | Packet Loss Kahan Ho Raha — pathping · Loss हर Hop पर | `out/044-Packet-Loss-Kahan-Ho-Raha.mp4` (0:50) |
| 45 | Port Khula Hai Ya Band — Test-NetConnection · Port Test | `out/045-Port-Khula-Hai-Ya-Band.mp4` (0:51) |
| 46 | Network Me Kaun Kaun Hai — arp -a · IP और MAC की List | `out/046-Network-Me-Kaun-Kaun-Hai.mp4` (0:52) |
| 47 | Fixed IP 1 Command Me — Static IP सेट करो / वापस DHCP | `out/047-Fixed-IP-1-Command-Me.mp4` (0:57) |
| 48 | DNS Badlo Browsing Fast — 1.1.1.1 / 8.8.8.8 DNS सेट | `out/048-DNS-Badlo-Browsing-Fast.mp4` (0:53) |
| 49 | Routing Table Ka Raaz — route print · route add -p | `out/049-Routing-Table-Ka-Raaz.mp4` (0:52) |
| 50 | MAC Address 2 Second — getmac · Random MAC Privacy | `out/050-MAC-Address-2-Second.mp4` (0:50) |
| 51 | Wi-Fi Adapter Off On — netsh set interface · Adapter Restart | `out/051-Wi-Fi-Adapter-Off-On.mp4` (0:53) |
| 52 | Kaun Sa App Data Kha Raha — Resource Monitor · Data Usage | `out/052-Kaun-Sa-App-Data-Kha-Raha.mp4` (0:51) |
| 53 | Slow Internet Checklist — Internet Slow? 5 Step Checklist | `out/053-Slow-Internet-Checklist.mp4` (1:05) |
| 54 | No Internet Secured Fix — "No internet, secured" का इलाज | `out/054-No-Internet-Secured-Fix.mp4` (0:58) |
| 55 | Laptop Se Hotspot Chalao — Laptop को Wi-Fi Router बनाओ | `out/055-Laptop-Se-Hotspot-Chalao.mp4` (0:52) |
| 56 | PC Kisse Baat Kar Raha Hai — Hacker वाला Connection पकड़ो | `out/056-PC-Kisse-Baat-Kar-Raha-Hai.mp4` (1:04) |
| 57 | Firewall ON Hai Ya OFF — Windows Firewall Status 1 Command | `out/057-Firewall-ON-Hai-Ya-OFF.mp4` (0:53) |
| 58 | Kamzor Password Band — Password Policy · net accounts | `out/058-Kamzor-Password-Band.mp4` (0:58) |
| 59 | Galat Password Account Lock — Account Lockout Policy | `out/059-Galat-Password-Account-Lock.mp4` (0:53) |
| 60 | Kisne Kab Login Kiya — Event 4624 / 4625 · Login History | `out/060-Kisne-Kab-Login-Kiya.mp4` (0:58) |
| 61 | SMBv1 Band Karo — WannaCry वाला दरवाज़ा बंद | `out/061-SMBv1-Band-Karo.mp4` (0:58) |
| 62 | Chhupa Virus Offline Scan — Microsoft Defender Offline Scan | `out/062-Chhupa-Virus-Offline-Scan.mp4` (0:57) |
| 63 | Download Asli Ya Nakli — certutil -hashfile · SHA256 | `out/063-Download-Asli-Ya-Nakli.mp4` (0:52) |
| 64 | Folder Encrypt Karo — cipher /e · EFS Encryption | `out/064-Folder-Encrypt-Karo.mp4` (0:53) |
| 65 | Deleted Files Hamesha Ke Liye — cipher /w · Free Space Wipe | `out/065-Deleted-Files-Hamesha-Ke-Liye.mp4` (1:03) |
| 66 | Active Directory Install — AD DS Role 1 Command में | `out/066-Active-Directory-Install.mp4` (0:57) |
| 67 | Server Ko Domain Controller — Install-ADDSForest · नया Domain | `out/067-Server-Ko-Domain-Controller.mp4` (1:01) |
| 68 | PC Ko Domain Me Jodo — Add-Computer · Domain Join | `out/068-PC-Ko-Domain-Me-Jodo.mp4` (0:59) |
| 69 | AD Me Naya User — New-ADUser + CSV से 100 Users | `out/069-AD-Me-Naya-User.mp4` (0:58) |
| 70 | AD Password Reset Unlock — Set-ADAccountPassword · Unlock | `out/070-AD-Password-Reset-Unlock.mp4` (0:54) |
| 71 | OU Banao Department Wise — New-ADOrganizationalUnit · Move | `out/071-OU-Banao-Department-Wise.mp4` (0:51) |
| 72 | AD Group Banao — New-ADGroup · Add-ADGroupMember | `out/072-AD-Group-Banao.mp4` (0:51) |
| 73 | Kaun Kaun Locked Hai — Search-ADAccount -LockedOut | `out/073-Kaun-Kaun-Locked-Hai.mp4` (0:50) |
| 74 | Office Me Ek Jaisa Wallpaper — Group Policy · Desktop Wallpaper | `out/074-Office-Me-Ek-Jaisa-Wallpaper.mp4` (0:54) |
| 75 | Poori Company Me USB Block — GPO · Removable Storage Access | `out/075-Poori-Company-Me-USB-Block.mp4` (0:57) |
| 76 | Sabke PC Me Auto Drive — GPO Preferences · Drive Maps | `out/076-Sabke-PC-Me-Auto-Drive.mp4` (0:55) |
| 77 | Policy Lagi Ya Nahi — gpupdate /force · gpresult | `out/077-Policy-Lagi-Ya-Nahi.mp4` (0:59) |
| 78 | Purane Band Computers — Search-ADAccount -AccountInactive | `out/078-Purane-Band-Computers.mp4` (0:57) |
| 79 | DNS Record Banao — Add-DnsServerResourceRecordA | `out/079-DNS-Record-Banao.mp4` (0:51) |
| 80 | DHCP Scope Banao — Add-DhcpServerv4Scope · Reservation | `out/080-DHCP-Scope-Banao.mp4` (0:58) |
| 81 | Linux Pehla Din — pwd · ls · cd — Linux की ABC | `out/081-Linux-Pehla-Din.mp4` (0:58) |
| 82 | Permission Denied Fix — chmod · rwx · 755 का मतलब | `out/082-Permission-Denied-Fix.mp4` (0:55) |
| 83 | Linux Naya User — useradd · passwd · chown | `out/083-Linux-Naya-User.mp4` (0:53) |
| 84 | User Ko Sudo Power — usermod -aG sudo | `out/084-User-Ko-Sudo-Power.mp4` (0:52) |
| 85 | Linux Software Install — apt update · install · autoremove | `out/085-Linux-Software-Install.mp4` (0:48) |
| 86 | Linux Service Control — systemctl status · start · enable | `out/086-Linux-Service-Control.mp4` (0:50) |
| 87 | Linux Me IP Dekho — ip a · ip route · ss -tulpn | `out/087-Linux-Me-IP-Dekho.mp4` (0:51) |
| 88 | Linux Static IP Netplan — netplan · Static IP · netplan try | `out/088-Linux-Static-IP-Netplan.mp4` (0:57) |
| 89 | Linux Firewall UFW — ufw allow · enable · limit | `out/089-Linux-Firewall-UFW.mp4` (0:56) |
| 90 | SSH Bina Password — ssh-keygen · ssh-copy-id | `out/090-SSH-Bina-Password.mp4` (1:03) |
| 91 | Disk Full Kaun Bhari — df -h · du -sh | sort -h | `out/091-Disk-Full-Kaun-Bhari.mp4` (0:54) |
| 92 | Linux Process Kill — top · ps --sort · kill | `out/092-Linux-Process-Kill.mp4` (0:56) |
| 93 | Linux Logs Padho — grep · journalctl · Failed password | `out/093-Linux-Logs-Padho.mp4` (0:58) |
| 94 | Linux Backup Aur Copy — tar -czvf · scp · rsync | `out/094-Linux-Backup-Aur-Copy.mp4` (0:52) |
| 95 | Linux Cron Job — crontab -e · * * * * * | `out/095-Linux-Cron-Job.mp4` (0:56) |
| 96 | Cisco Switch Pehla Login — Console + IOS Modes: > # (config)# | `out/096-Cisco-Switch-Pehla-Login.mp4` (0:59) |
| 97 | Switch Ko Naam Aur Password — hostname · enable secret · banner | `out/097-Switch-Ko-Naam-Aur-Password.mp4` (1:00) |
| 98 | VLAN Banao Sales HR Alag — vlan · switchport access vlan | `out/098-VLAN-Banao-Sales-HR-Alag.mp4` (1:00) |
| 99 | Trunk Port Do Switch — switchport mode trunk | `out/099-Trunk-Port-Do-Switch.mp4` (1:00) |
| 100 | Kaun Sa PC Kis Port Par — show mac address-table | `out/100-Kaun-Sa-PC-Kis-Port-Par.mp4` (0:51) |
| 101 | Anjaan Laptop Port Band — switchport port-security | `out/101-Anjaan-Laptop-Port-Band.mp4` (1:00) |
| 102 | Switch Par SSH Chalu — crypto key · line vty · ssh | `out/102-Switch-Par-SSH-Chalu.mp4` (1:02) |
| 103 | Switch Config Save Backup — copy run start · TFTP Backup | `out/103-Switch-Config-Save-Backup.mp4` (0:57) |
| 104 | PortFast BPDU Guard — PC 30 सेकंड इंतज़ार क्यों? | `out/104-PortFast-BPDU-Guard.mp4` (1:01) |
| 105 | Har Port Par Naam Likho — description · shutdown · notconnect | `out/105-Har-Port-Par-Naam-Likho.mp4` (0:54) |
| 106 | Router Interface IP — ip address · no shutdown | `out/106-Router-Interface-IP.mp4` (1:02) |
| 107 | Static Route Raasta Batao — ip route · Default route · Backup | `out/107-Static-Route-Raasta-Batao.mp4` (1:03) |
| 108 | Router Par DHCP — ip dhcp pool · excluded-address | `out/108-Router-Par-DHCP.mp4` (1:03) |
| 109 | NAT 1 IP 100 PC — ip nat inside/outside · overload | `out/109-NAT-1-IP-100-PC.mp4` (1:03) |
| 110 | VLAN Aapas Me Baat — Router on a Stick · Sub-interfaces | `out/110-VLAN-Aapas-Me-Baat.mp4` (1:08) |
| 111 | ACL Ek PC Block — access-list · ip access-group | `out/111-ACL-Ek-PC-Block.mp4` (1:00) |
| 112 | OSPF Basics — router ospf · network · area 0 | `out/112-OSPF-Basics.mp4` (1:04) |
| 113 | Router Troubleshooting — show ip route · extended ping | `out/113-Router-Troubleshooting.mp4` (1:04) |
| 114 | FortiGate Pehla Login — Default IP · Interface Setup | `out/114-FortiGate-Pehla-Login.mp4` (1:06) |
| 115 | Pehli Firewall Policy — LAN → WAN · Policy + NAT | `out/115-Pehli-Firewall-Policy.mp4` (0:54) |
| 116 | Office Me Social Media Block — Web Filter · FortiGuard Category | `out/116-Office-Me-Social-Media-Block.mp4` (1:00) |
| 117 | Torrent Aur Apps Block — Application Control | `out/117-Torrent-Aur-Apps-Block.mp4` (0:56) |
| 118 | Ghar Se Office VPN — FortiGate Remote Access VPN | `out/118-Ghar-Se-Office-VPN.mp4` (1:07) |
| 119 | Port Forwarding FortiGate — Virtual IP · Port Forward | `out/119-Port-Forwarding-FortiGate.mp4` (1:00) |
| 120 | Firewall Backup Firmware — Config Backup · Firmware Check | `out/120-Firewall-Backup-Firmware.mp4` (1:06) |
