import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
W = 'Windows 10 / 11'
ADMIN = lambda: start('{Start|स्टार्ट} में, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin CMD')
PSADMIN = lambda: start('{Start|स्टार्ट} में, {PowerShell|पावरशेल} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin PowerShell', app='Windows PowerShell', query='powershell', uacApp='Windows PowerShell')
CMD = lambda: run('cmd', '{Win + R|विंडोज़ की और आर}, {cmd|सी एम डी}, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd')
GP = 'Windows Pro / Enterprise (gpedit) · Admin · Office PCs के लिए · वापस करने के लिए "Not Configured" चुनें'

# 31 · Repair USB with diskpart
reel(31, 'Kharab Pen Drive Zinda Karo', 'diskpart से Pen Drive Repair',
 {'words': ['PEN DRIVE', 'ख़राब Pen Drive ज़िंदा!'], 'sub': 'diskpart clean 💾', 'screen': '💾 WORKING ✅', 'icon': '💾', 'emoji': '😲'},
 f'{W} · ⚠️ clean से Drive का सारा Data मिट जाता है · सही Disk नंबर चुनें (Size देखकर) · C: वाली Disk कभी न चुनें',
 lap('Pen Drive लगाई…<br><span style="color:#ff3b4e">Format भी नहीं हो रही? 😩</span>', scr('USB Drive (E:)', 'Removable', [['Windows', 'was unable to complete the format'], ['Size', '0 bytes ?']], '💾 diskpart से Fix', '#e11d2e', '💾'),
  'पेन ड्राइव, ना खुल रही, ना फ़ॉर्मेट हो रही? विंडोज़ कहता है, {unable to complete the format|अनेबल टू कम्प्लीट द फ़ॉर्मेट}? [SHORT PAUSE] [CONFIDENT] फेंकिए मत! {diskpart|डिस्क पार्ट} से, ज़िंदा कीजिए।'),
 '🤫 4GB से बड़ी File के लिए Format', [
  ADMIN(),
  term([['diskpart', 'DISKPART>'], ['list disk', '  Disk ###  Status         Size     Free\n  --------  -------------  -------  -------\n  Disk 0    Online          476 GB      0 B\n  Disk 1    Online           14 GB      0 B', 'DISKPART> '], ['select disk 1', 'Disk 1 is now the selected disk.', 'DISKPART> ']],
   '{diskpart|डिस्क पार्ट}, फिर {list disk|लिस्ट डिस्क}। साइज़ देखकर, पेन ड्राइव पहचानिए, यहाँ चौदह जी बी वाली, {disk 1|डिस्क वन}। और {select disk 1|सेलेक्ट डिस्क वन}। ध्यान से, गलत डिस्क नहीं!', 'स्टेप 2 · सही Disk चुनो ⚠️', hl='Disk 1', h=700, fs=24, endp='DISKPART> '),
  term([['clean', 'DiskPart succeeded in cleaning the disk.', 'DISKPART> '], ['create partition primary', 'DiskPart succeeded in creating the specified partition.', 'DISKPART> '], ['format fs=fat32 quick', '  100 percent completed\nDiskPart successfully formatted the volume.', 'DISKPART> '], ['assign', 'DiskPart successfully assigned the drive letter or mount point.', 'DISKPART> ']],
   'अब, {clean|क्लीन}, {create partition primary|क्रिएट पार्टीशन प्राइमरी}, {format fs fat32 quick|फ़ॉर्मेट, एफ़ एस, फ़ैट बत्तीस, क्विक}, और {assign|असाइन}। पेन ड्राइव, फिर से ज़िंदा!', 'स्टेप 3 · clean → format ✅', hl='successfully formatted', h=720, fs=23, endp='DISKPART> '),
  term([['format fs=exfat quick', '  100 percent completed\nDiskPart successfully formatted the volume.', 'DISKPART> ']],
   'और सीक्रेट! फ़ैट बत्तीस में, चार जी बी से बड़ी फ़ाइल नहीं जाती। फ़िल्म डालनी है, तो {exfat|एक्स फ़ैट} में फ़ॉर्मेट कीजिए।', '🤫 Secret · exFAT', zoom='🎬 4GB+ Files OK', h=460, endp='DISKPART> ')],
 ('USB', '{USB|यू एस बी}'), 'उस दोस्त', 'Windows Safe Mode में कैसे जाएँ', music='tension')

# 32 · Safe Mode
reel(32, 'Safe Mode Me Kaise Jaayein', 'Virus / Driver Problem में Safe Mode',
 {'words': ['SAFE MODE', 'Windows का Emergency Room'], 'sub': 'msconfig · shutdown /o 🩺', 'screen': '🩺 SAFE MODE', 'icon': '🩺', 'emoji': '😮'},
 f'{W} · Safe Mode से निकलने के लिए msconfig में Safe boot का टिक हटाना न भूलें',
 hook('SAFE MODE', 'Windows खुलते ही Hang?', 'Safe Mode = Emergency Room', '🩺',
  'नया {driver|ड्राइवर}, या कोई वायरस, और विंडोज़, खुलते ही अटक जाता है? [SHORT PAUSE] [CONFIDENT] {Safe Mode|सेफ़ मोड}, विंडोज़ का, इमरजेंसी रूम है। चलिए, अंदर चलते हैं।'),
 '🤫 सीधा Advanced Startup Menu', [
  run('msconfig', '{Run|रन} में लिखिए, {msconfig|एम एस कॉन्फ़िग}।', head='स्टेप 1 · msconfig'),
  win('System Configuration', [{'k': 'h', 't': 'Boot › Boot options'}, {'t': 'Safe boot', 'k': 'check', 'v': False, 'to': True}, {'t': 'Minimal', 'k': 'radio', 'opts': ['Minimal', 'Network'], 'v': 0}, {'t': 'OK', 'k': 'btn'}],
   '{Boot|बूट} टैब में, {Safe boot|सेफ़ बूट} पर टिक, {Minimal|मिनिमल} चुनिए, और {OK|ओके}। फिर रीस्टार्ट।', 'स्टेप 2 · Safe boot ✅', icon='🛠️'),
  card('⚠️', 'Safe Mode से बाहर कैसे?', ['msconfig → Boot → Safe boot का ✓ हटाएँ', 'वरना हर बार Safe Mode में ही खुलेगा'], 'काम होने के बाद, फिर {msconfig|एम एस कॉन्फ़िग} खोलिए, और सेफ़ बूट का टिक हटाइए। वरना, हर बार, सेफ़ मोड में ही खुलेगा।', 'स्टेप 3 · बाहर निकलना', bg='#fff7e3'),
  term([['shutdown /r /o /t 0', '']],
   'और सीक्रेट! {shutdown /r /o /t 0|शटडाउन, स्लैश आर, स्लैश ओ, स्लैश टी, ज़ीरो}। सीधा, {Advanced Startup|एडवांस्ड स्टार्टअप} मेन्यू, जहाँ सेफ़ मोड, सिस्टम रिस्टोर, सब मिलेगा।', '🤫 Secret · Advanced Startup', zoom='🩺 Restart → Recovery Menu', h=460)],
 ('SAFE', '{SAFE|सेफ़}'), 'उस दोस्त', 'Control Panel पर ताला')

# 33 · GPO block Control Panel
reel(33, 'Control Panel Par Taala', 'Group Policy से Settings Lock',
 {'words': ['LOCKED', 'Settings पर ताला 🔒'], 'sub': 'gpedit.msc · Group Policy', 'screen': '🔒 RESTRICTED', 'icon': '⚙️', 'emoji': '😏'},
 GP,
 hook('LOCK', 'Staff हर Setting बदल देता है?', 'Control Panel पर ताला', '🔒',
  'ऑफ़िस में कोई भी, {Control Panel|कंट्रोल पैनल} खोलकर, सेटिंग बदल देता है? [SHORT PAUSE] [CONFIDENT] {Group Policy|ग्रुप पॉलिसी} से, ताला लगाइए।'),
 '🤫 तुरंत लागू करो', [
  run('gpedit.msc', '{Run|रन} में लिखिए, {gpedit.msc|जी पी एडिट डॉट एम एस सी}।', head='स्टेप 1 · gpedit.msc'),
  win('Local Group Policy Editor', [{'k': 'h', 't': 'User Configuration › Administrative Templates › Control Panel'}, {'t': 'Prohibit access to Control Panel and PC settings', 'k': 'radio', 'opts': ['Not Configured', 'Enabled', 'Disabled'], 'v': 0, 'to': 1}, {'t': 'OK', 'k': 'btn'}],
   '{User Configuration|यूज़र कॉन्फ़िगरेशन}, {Administrative Templates|एडमिनिस्ट्रेटिव टेम्प्लेट्स}, {Control Panel|कंट्रोल पैनल}। {Prohibit access|प्रोहिबिट एक्सेस} वाली पॉलिसी, {Enabled|इनेबल्ड} कीजिए।', 'स्टेप 2 · Enabled 🔒', icon='📜'),
  card('🔒', 'Result', ['Control Panel / Settings खोलने पर: "This operation has been cancelled due to restrictions"'], 'अब कोई कंट्रोल पैनल खोलेगा, तो लिखा आएगा, {restrictions|रिस्ट्रिक्शन्स}। ताला लग गया!', 'स्टेप 3 · Result', bg='#fff1f2'),
  term([['gpupdate /force', 'Updating policy...\n\nComputer Policy update has completed successfully.\nUser Policy update has completed successfully.']],
   'और सीक्रेट! {gpupdate /force|जी पी अपडेट, स्लैश फ़ोर्स}। रीस्टार्ट किए बिना, पॉलिसी, तुरंत लागू।', '🤫 Secret · gpupdate', hl='completed successfully', h=520)],
 ('LOCK', '{LOCK|लॉक}'), 'ऑफ़िस वाले आई टी दोस्त', 'Staff के लिए CMD बंद')

# 34 · GPO block CMD and apps
reel(34, 'Staff Ke Liye CMD Band', 'Command Prompt + Apps Block',
 {'words': ['NO CMD', 'Staff के लिए CMD बंद'], 'sub': 'Group Policy · App Block 🚫', 'screen': '🚫 BLOCKED', 'icon': '⬛', 'emoji': '😎'},
 GP,
 hook('NO CMD', 'Staff CMD से छेड़छाड़ करता है?', 'CMD और Apps Block करो', '⬛',
  'कोई कर्मचारी, {CMD|सी एम डी} से, सिस्टम में छेड़छाड़ करता है? [SHORT PAUSE] [CONFIDENT] {Group Policy|ग्रुप पॉलिसी} से, सी एम डी, और कोई भी ऐप, ब्लॉक कीजिए।'),
 '🤫 कोई भी App Block', [
  run('gpedit.msc', '{Run|रन} में लिखिए, {gpedit.msc|जी पी एडिट डॉट एम एस सी}।', head='स्टेप 1 · gpedit.msc'),
  win('Local Group Policy Editor', [{'k': 'h', 't': 'User Configuration › Administrative Templates › System'}, {'t': 'Prevent access to the command prompt', 'k': 'radio', 'opts': ['Not Configured', 'Enabled', 'Disabled'], 'v': 0, 'to': 1}, {'t': 'Disable the command prompt script processing also', 'k': 'select', 'v': 'No'}, {'t': 'OK', 'k': 'btn'}],
   '{System|सिस्टम} में, {Prevent access to the command prompt|प्रिवेंट एक्सेस टू द कमांड प्रॉम्प्ट}, {Enabled|इनेबल्ड}।', 'स्टेप 2 · CMD Block ⬛', icon='📜'),
  card('🚫', 'Result', ['"The command prompt has been disabled by your administrator."'], 'अब सी एम डी खोलने पर, लिखा आएगा, {disabled by your administrator|डिसेबल्ड बाय योर एडमिनिस्ट्रेटर}।', 'स्टेप 3 · Result', bg='#fff1f2'),
  win('Local Group Policy Editor', [{'k': 'h', 't': "Don't run specified Windows applications"}, {'t': 'Enabled', 'k': 'radio', 'opts': ['Not Configured', 'Enabled'], 'v': 0, 'to': 1}, {'t': 'List of disallowed applications', 'k': 'field', 'v': '', 'to': 'powershell.exe'}],
   'और सीक्रेट! उसी जगह, {Don\'t run specified Windows applications|डोंट रन स्पेसिफ़ाइड विंडोज़ ऐप्लिकेशन्स}। लिस्ट में, ऐप की फ़ाइल का नाम डालिए, जैसे {powershell.exe|पावरशेल डॉट ई एक्स ई}। वो भी बंद!', '🤫 Secret · कोई भी App', icon='📜')],
 ('BLOCK', '{BLOCK|ब्लॉक}'), 'ऑफ़िस वाले आई टी दोस्त', 'किसी App का Internet बंद')

# 35 · Firewall block app
reel(35, 'Kisi App Ka Internet Band', 'Firewall Rule · App Block',
 {'words': ['NO NET', 'किसी भी App का Internet बंद'], 'sub': 'Windows Firewall 🧱', 'screen': '🧱 BLOCKED', 'icon': '🧱', 'emoji': '😏'},
 f'{W} · Admin PowerShell · Program का पूरा Path सही लिखें',
 hook('NO NET', 'Game दिन भर Update खाता है?', 'उस App का Internet बंद', '🧱',
  'कोई {game|गेम}, या ऐप, चुपचाप, सारा {data|डेटा} खा जाता है? [SHORT PAUSE] [CONFIDENT] बाकी सब चलेगा, बस उस ऐप का इंटरनेट, {Firewall|फ़ायरवॉल} से बंद।'),
 '🤫 Rule हटाना भी 1 Line', [
  PSADMIN(),
  term([['New-NetFirewallRule -DisplayName "Block GameX" -Direction Outbound -Program "C:\\Games\\GameX\\GameX.exe" -Action Block', '\nName        : {8f3a...}\nDisplayName : Block GameX\nEnabled     : True\nDirection   : Outbound\nAction      : Block']],
   'लिखिए, {New-NetFirewallRule|न्यू नेट फ़ायरवॉल रूल}। नाम दीजिए, {Outbound|आउटबाउंड}, यानी बाहर जाने वाला इंटरनेट, प्रोग्राम का पूरा पाथ, और {Block|ब्लॉक}।', 'स्टेप 2 · Rule बनाओ 🧱', shell='ps', title='Administrator: Windows PowerShell', hl='Block', h=640, fs=24),
  card('🧱', 'Result', ['GameX → "No internet connection"', 'बाकी सब Apps का Internet चालू ✅'], 'अब, वो गेम कहेगा, {no internet|नो इंटरनेट}। बाकी सब, आराम से चलेगा।', 'स्टेप 3 · Result'),
  term([['Remove-NetFirewallRule -DisplayName "Block GameX"', '']],
   'और सीक्रेट! वापस खोलना है? {Remove-NetFirewallRule|रिमूव नेट फ़ायरवॉल रूल}, और वही नाम। इंटरनेट, फिर चालू।', '🤫 Secret · Rule हटाओ', shell='ps', title='Administrator: Windows PowerShell', zoom='✅ Internet वापस', h=460)],
 ('FIREWALL', '{FIREWALL|फ़ायरवॉल}'), 'उस दोस्त', 'कौन सा App कौन सा Port खोले बैठा है?')

# 36 · Open ports
reel(36, 'Kaun Sa App Kaun Sa Port', 'netstat -ano · Port + PID',
 {'words': ['PORTS', 'कौन App क्या खोले बैठा?'], 'sub': 'netstat -ano 🔌', 'screen': '🔌 :8080 → PID', 'icon': '🔌', 'emoji': '🧐'},
 f'{W} · अनजान Program के लिए उसका Path देखें और ज़रूरत हो तो Antivirus Scan करें',
 hook('PORT', '"Port 8080 already in use"?', 'कौन बैठा है? पकड़ो', '🔌',
  'प्रोग्राम चलाया, और एरर, {port already in use|पोर्ट ऑलरेडी इन यूज़}? या जानना है, कौन सा ऐप, चुपचाप नेटवर्क पर, बात कर रहा है? [SHORT PAUSE] [CONFIDENT] चलिए, पकड़ते हैं।'),
 '🤫 Port से सीधे App का नाम', [
  CMD(),
  term([['netstat -ano | findstr :8080', '  TCP    0.0.0.0:8080     0.0.0.0:0     LISTENING     4321']],
   'लिखिए, {netstat -ano|नेटस्टैट, ए एन ओ}, और {findstr|फ़ाइंड स्ट्रिंग} से, पोर्ट ढूँढिए। आख़िरी नंबर, यानी {PID|पी आई डी}, चार हज़ार तीन सौ इक्कीस।', 'स्टेप 2 · Port → PID 🔍', hl='4321', h=460),
  term([['tasklist /fi "pid eq 4321"', 'Image Name                     PID Session Name\n========================= ======== ============\njava.exe                      4321 Console']],
   'अब, {tasklist /fi pid eq|टास्क लिस्ट, फ़िल्टर, पी आई डी, ई क्यू}, और वो नंबर। ये रहा, {java.exe|जावा डॉट ई एक्स ई}।', 'स्टेप 3 · PID → App 🎯', hl='java.exe', h=520),
  term([['Get-Process -Id (Get-NetTCPConnection -LocalPort 8080).OwningProcess', '\nHandles  NPM(K)    PM(K)      WS(K)     CPU(s)     Id ProcessName\n-------  ------    -----      -----     ------     -- -----------\n    812      58   312440     298220      42.11   4321 java']],
   'और सीक्रेट! पावरशेल की ये एक लाइन, पोर्ट से, सीधे ऐप का नाम बता देगी।', '🤫 Secret · 1 Line', shell='ps', hl='java', h=560, fs=23)],
 ('PORT', '{PORT|पोर्ट}'), 'कोडिंग वाले दोस्त', 'Wi-Fi बार-बार कटता है? Report निकालो')

# 37 · WLAN report
reel(37, 'Wi-Fi Baar Baar Katta Hai', 'Wi-Fi की Medical Report',
 {'words': ['WIFI DROP', 'Wi-Fi की Medical Report'], 'sub': 'netsh wlan show wlanreport 📶', 'screen': '📶 SIGNAL 62%', 'icon': '📶', 'emoji': '😤'},
 f'{W} · Admin CMD · Report पिछले 3 दिन का होता है',
 hook('DROP', 'Wi-Fi बार-बार कटता है?', 'Windows की Secret Report', '📶',
  'मीटिंग के बीच, {Wi-Fi|वाई फ़ाई}, बार बार कट जाता है? [SHORT PAUSE] [CONFIDENT] विंडोज़, हर डिसकनेक्शन, रिकॉर्ड करता है। उसकी पूरी मेडिकल रिपोर्ट निकालिए।'),
 '🤫 Signal Strength Live', [
  ADMIN(),
  term([['netsh wlan show wlanreport', 'Generating report ...\nReport written to: C:\\ProgramData\\Microsoft\\Windows\\WlanReport\\wlan-report-latest.html']],
   'लिखिए, {netsh wlan show wlanreport|नेटश, डब्ल्यू लैन, शो, डब्ल्यू लैन रिपोर्ट}। पिछले तीन दिन की, पूरी रिपोर्ट, एक {HTML|एच टी एम एल} फ़ाइल में।', 'स्टेप 2 · Report बनाओ 📄', hl='wlan-report-latest.html', h=520, fs=24),
  win('wlan-report-latest.html', [{'k': 'h', 't': 'Wireless Sessions'}, {'t': '🔴 Disconnect reason', 'k': 'field', 'v': 'The network is disconnected by the driver'}, {'t': '🔴 Disconnect reason', 'k': 'field', 'v': 'Roamed to a weaker AP'}, {'k': 'text', 't': 'लाल लकीरें = Disconnect · कारण पढ़ें'}],
   'फ़ाइल खोलिए। हर लाल लकीर, एक डिसकनेक्शन है, और नीचे, उसकी वजह। ड्राइवर की गड़बड़ी, या कमज़ोर सिग्नल।', 'स्टेप 3 · वजह पढ़ो 🔍', icon='🌐', url='file:///C:/ProgramData/Microsoft/Windows/WlanReport/wlan-report-latest.html'),
  term([['netsh wlan show interfaces', '    SSID                   : HomeWiFi_5G\n    Radio type             : 802.11ac\n    Receive rate (Mbps)    : 433\n    Signal                 : 62%']],
   'और सीक्रेट! {netsh wlan show interfaces|नेटश, डब्ल्यू लैन, शो इंटरफ़ेसेज़}। अभी का {signal|सिग्नल}, प्रतिशत में। साठ से कम हो, तो राउटर के पास जाइए।', '🤫 Secret · Live Signal', hl='62%', zoom='📶 Signal 62%', h=520)],
 ('WIFI', '{WIFI|वाई फ़ाई}'), 'उस दोस्त', 'Backup जो कभी Miss न हो')

# 38 · Robocopy backup
reel(38, 'Super Fast Backup Robocopy', 'Copy-Paste से 10x तेज़ Backup',
 {'words': ['ROBOCOPY', 'Copy-Paste से तेज़ Backup'], 'sub': '/MIR · /MT ⚡', 'screen': '⚡ BACKUP DONE', 'icon': '🗂️', 'emoji': '🤯'},
 f'{W} · ⚠️ /MIR Destination में वो Files मिटा देता है जो Source में नहीं हैं · पहले /L से Test करें',
 hook('10x', 'Copy-Paste अटक जाता है?', 'Robocopy आज़माओ', '⚡',
  'हज़ारों फ़ाइलें, {copy paste|कॉपी पेस्ट} कीं, और बीच में, अटक गया? [SHORT PAUSE] [CONFIDENT] विंडोज़ का छुपा हुआ, सुपर फ़ास्ट हथियार, {robocopy|रोबोकॉपी}।'),
 '🤫 Multi-thread Speed', [
  CMD(),
  term([['robocopy D:\\Office E:\\Backup\\Office /MIR /R:1 /W:1', '               Total    Copied   Skipped  Mismatch    FAILED    Extras\n    Dirs :       124       124         0         0         0         0\n   Files :      8642      8642         0         0         0         0\n   Bytes :   12.40 g   12.40 g         0         0         0         0']],
   'लिखिए, {robocopy|रोबोकॉपी}, सोर्स, फिर डेस्टिनेशन, और {MIR|मिर}, यानी हूबहू कॉपी। अगली बार, सिर्फ़ बदली हुई फ़ाइलें ही कॉपी होंगी।', 'स्टेप 2 · /MIR 🪞', h=600, fs=21),
  card('⚠️', '/MIR से पहले', ['Destination की extra Files मिट जाती हैं', 'पहले /L जोड़कर Test करें (कुछ Copy नहीं होगा)'], 'ध्यान रहे, {MIR|मिर}, डेस्टिनेशन की वो फ़ाइलें मिटा देता है, जो सोर्स में नहीं हैं। पहले, {L|एल} जोड़कर, टेस्ट कीजिए।', 'स्टेप 3 · सावधान', bg='#fff7e3'),
  term([['robocopy D:\\Office E:\\Backup\\Office /MIR /MT:16 /R:1 /W:1', '   Speed :          312.418 MegaBytes/min.\n   Ended : Monday, 30 November 2026 9:41:02 PM']],
   'और सीक्रेट! {MT 16|एम टी सोलह}। सोलह फ़ाइलें, एक साथ कॉपी। बड़े बैकअप, कई गुना तेज़!', '🤫 Secret · /MT:16', h=520, fs=24)],
 ('BACKUP', '{BACKUP|बैकअप}'), 'उस दोस्त', 'हर रात अपने आप Backup')

# 39 · Scheduled task
reel(39, 'Har Raat Apne Aap Backup', 'schtasks · Auto Task',
 {'words': ['AUTO', 'हर रात 9 बजे अपने आप'], 'sub': 'schtasks /create ⏰', 'screen': '⏰ DAILY 21:00', 'icon': '⏰', 'emoji': '😎'},
 f'{W} · Script का Path सही हो · PC उस समय चालू होना चाहिए',
 hook('AUTO', 'Backup लेना भूल जाते हो?', 'Windows खुद लेगा', '⏰',
  'रोज़ {backup|बैकअप} लेना, भूल जाते हैं? [SHORT PAUSE] [CONFIDENT] एक बार {task|टास्क} बनाइए, और विंडोज़, हर रात नौ बजे, खुद काम करेगा।'),
 '🤫 Login होते ही चलाओ', [
  CMD(),
  term([['schtasks /create /tn "DailyBackup" /tr "C:\\Scripts\\backup.bat" /sc daily /st 21:00', 'SUCCESS: The scheduled task "DailyBackup" has successfully been created.']],
   'लिखिए, {schtasks /create|एस सी एच टास्क्स, क्रिएट}, टास्क का नाम, कौन सी फ़ाइल चलानी है, {sc daily|एस सी डेली}, और समय, इक्कीस बजे।', 'स्टेप 2 · Task बनाओ ⏰', hl='SUCCESS', h=520, fs=24),
  term([['schtasks /query /tn "DailyBackup"', 'TaskName                                 Next Run Time          Status\n======================================== ====================== =======\nDailyBackup                              30-11-2026 21:00:00    Ready'], ['schtasks /run /tn "DailyBackup"', 'SUCCESS: Attempted to run the scheduled task "DailyBackup".']],
   'जाँचिए, {query|क्वेरी}, अगली बार कब चलेगा। और अभी टेस्ट करना हो, तो {run|रन}।', 'स्टेप 3 · Check + Test ✅', hl='Ready', h=640, fs=22),
  term([['schtasks /create /tn "CleanTemp" /tr "C:\\Scripts\\clean.bat" /sc onlogon', 'SUCCESS: The scheduled task "CleanTemp" has successfully been created.']],
   'और सीक्रेट! {sc onlogon|एस सी, ऑन लॉग ऑन}। जैसे ही आप लॉग इन करें, वो काम, अपने आप।', '🤫 Secret · onlogon', hl='SUCCESS', h=460, fs=24)],
 ('AUTO', '{AUTO|ऑटो}'), 'उस दोस्त', 'Windows का God Mode')

# 40 · God Mode
reel(40, 'Windows Ka God Mode', '200+ Settings एक Folder में',
 {'words': ['GOD MODE', '200+ Settings एक जगह'], 'sub': 'Secret Folder 😈', 'screen': '😈 GOD MODE', 'icon': '😈', 'emoji': '🤯'},
 f'{W} · ये बस एक Shortcut Folder है · Settings सोच-समझकर बदलें',
 hook('GOD MODE', 'Windows का छुपा God Mode', '200+ Settings, 1 Folder', '😈',
  'क्या आप जानते हैं, {Windows|विंडोज़} में, एक {God Mode|गॉड मोड} है? [SHORT PAUSE] [CONFIDENT] दो सौ से ज़्यादा सेटिंग्स, एक ही फ़ोल्डर में।'),
 '🤫 सारे Apps एक जगह', [
  CMD(),
  term([['md "%USERPROFILE%\\Desktop\\GodMode.{ED7BA470-8E54-465E-825C-99712043E01C}"', '']],
   'ये लाइन, डेस्कटॉप पर, एक फ़ोल्डर बनाएगी। नाम, {GodMode|गॉड मोड}, डॉट, और ये लंबा कोड। हाथ से नया फ़ोल्डर बनाकर, ये नाम भी दे सकते हैं।', 'स्टेप 2 · Folder बनाओ 📁', zoom='😈 GodMode.{ED7BA470-…}', h=460, fs=24),
  exp('Desktop > GodMode', [['🛡️', 'Administrative Tools', '12 items'], ['🔋', 'Power Options', '9 items'], ['🖨️', 'Devices and Printers', '14 items'], ['🌐', 'Network and Sharing Center', '11 items'], ['👤', 'User Accounts', '10 items']],
   'फ़ोल्डर खोलिए। एडमिन टूल्स, पावर, प्रिंटर्स, नेटवर्क, यूज़र्स। सब कुछ, एक ही जगह!', 'स्टेप 3 · खोलो 😈', hl=0),
  run('shell:AppsFolder', 'और सीक्रेट! {Run|रन} में, {shell:AppsFolder|शेल, ऐप्स फ़ोल्डर}। कंप्यूटर के सारे ऐप्स, एक फ़ोल्डर में। यहीं से, डेस्कटॉप शॉर्टकट भी बनाइए।', head='🤫 Secret · सारे Apps')],
 ('GOD', '{GOD|गॉड}'), 'उस दोस्त', 'ping का असली मतलब')
print('ok')
