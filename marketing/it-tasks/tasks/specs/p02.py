import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
W = 'Windows 10 / 11'

# 4 · Battery health
reel(4, 'Laptop Battery Health Check', 'Battery की असली Health 1 Command में',
 {'words': ['BATTERY', 'असली Health देखो!'], 'sub': '1 Command · Report 🔋', 'screen': '🔋 76% HEALTH', 'icon': '🔋', 'emoji': '😱'},
 f'{W} · Laptop पर · Report में Design vs Full Charge Capacity देखें',
 lap('100% Charge… फिर भी<br><span style="color:#ff3b4e">2 घंटे में ख़त्म? 🔋</span>',
     scr('Battery', 'Laptop · Plugged in', [['Charge', '100%'], ['Backup', '⏱ 2 hr ?']], '⚠ Health: 76%', '#e11d2e', '🔋'),
     '{battery|बैटरी} सौ प्रतिशत, फिर भी, दो घंटे में ख़त्म? [SHORT PAUSE] [CONFIDENT] असली गड़बड़ी, {battery health|बैटरी हेल्थ} में है। एक {command|कमांड} से, पूरी रिपोर्ट निकालिए।'),
 '🤫 Report सीधे Desktop पर', [
  run('cmd', '{Win + R|विंडोज़ की और आर} दबाइए, {cmd|सी एम डी} लिखिए, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd'),
  term([['powercfg /batteryreport', 'Battery life report saved to file path C:\\Users\\Rahul\\battery-report.html.']],
   'अब लिखिए, {powercfg /batteryreport|पावर सी एफ़ जी, बैटरी रिपोर्ट}। रिपोर्ट, एक {HTML file|एच टी एम एल फ़ाइल} में सेव हो जाती है।', 'स्टेप 2 · Report बनाओ 📄', hl='battery-report.html', h=520),
  win('battery-report.html', [{'k': 'h', 't': 'Installed batteries'}, {'t': 'DESIGN CAPACITY', 'k': 'field', 'v': '50,000 mWh'}, {'t': 'FULL CHARGE CAPACITY', 'k': 'field', 'v': '38,000 mWh'}, {'t': 'CYCLE COUNT', 'k': 'field', 'v': '412'}, {'k': 'text', 't': 'Health ≈ 38,000 ÷ 50,000 = 76%'}],
   'फ़ाइल खोलिए। {design capacity|डिज़ाइन कैपेसिटी}, यानी नई बैटरी, और {full charge capacity|फ़ुल चार्ज कैपेसिटी}, यानी आज की बैटरी। दूसरे को, पहले से भाग दीजिए, यही है, असली हेल्थ।', 'स्टेप 3 · Health समझो 🔍', icon='🌐', url='file:///C:/Users/Rahul/battery-report.html'),
  card('🔋', 'Health 80% से कम?', ['Backup जल्दी गिरेगा', 'Service Center से Battery check कराएँ'], 'अगर हेल्थ, अस्सी प्रतिशत से कम है, तो बैकअप जल्दी गिरेगा। सर्विस सेंटर पर, बैटरी चेक कराइए।', 'मतलब क्या?', bg='#fff7e3'),
  term([['powercfg /batteryreport /output "%USERPROFILE%\\Desktop\\battery.html"', 'Battery life report saved to file path C:\\Users\\Rahul\\Desktop\\battery.html.']],
   'और सीक्रेट! आख़िर में, {output|आउटपुट} देकर, डेस्कटॉप का पाथ लिखिए। रिपोर्ट, सीधे {Desktop|डेस्कटॉप} पर।', '🤫 Secret · सीधे Desktop पर', hl='Desktop\\battery.html', h=520)],
 ('BATTERY', '{BATTERY|बैटरी}'), 'उस दोस्त', 'आपका IP Address क्या है?', music='pulse')

# 5 · IP address
reel(5, 'Apna IP Address Kaise Dekhein', 'Local IP + Public IP 10 सेकंड में',
 {'words': ['MY IP?', 'IP Address 10 सेकंड में'], 'sub': 'Local + Public IP 🌐', 'screen': '🌐 192.168.1.7', 'icon': '🌐', 'emoji': '🤔'},
 f'{W} · Public IP वाली कमांड के लिए Internet चालू हो · ये पते किसी अनजान को न बताएँ',
 hook('IP?', 'आपका IP Address क्या है?', 'ज़्यादातर लोग नहीं जानते', '🌐',
  'आपके कंप्यूटर का, {IP address|आई पी एड्रेस} क्या है? [SHORT PAUSE] [CONFIDENT] आई टी वाले पूछें, तो दस सेकंड में बताइए।'),
 '🤫 Public IP भी 1 Command में', [
  run('cmd', '{Win + R|विंडोज़ की और आर} दबाइए, {cmd|सी एम डी} लिखिए, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd'),
  term([['ipconfig', 'Wireless LAN adapter Wi-Fi:\n\n   IPv4 Address. . . . . . . . : 192.168.1.7\n   Subnet Mask . . . . . . . . : 255.255.255.0\n   Default Gateway . . . . . . : 192.168.1.1']],
   'लिखिए, {ipconfig|आई पी कॉन्फ़िग}। {IPv4 address|आई पी वी फ़ोर एड्रेस}, आपके कंप्यूटर का पता है, और {default gateway|डिफ़ॉल्ट गेटवे}, आपके राउटर का।', 'स्टेप 2 · ipconfig', hl='192.168.1.7', zoom='💻 192.168.1.7', h=560),
  term([['ipconfig /all', '   Physical Address. . . . . . : A4-5E-60-12-34-56\n   DHCP Enabled. . . . . . . . : Yes\n   DHCP Server . . . . . . . . : 192.168.1.1\n   DNS Servers . . . . . . . . : 192.168.1.1']],
   'पूरी जानकारी चाहिए, तो {ipconfig /all|आई पी कॉन्फ़िग, स्लैश ऑल}। यहाँ {MAC address|मैक एड्रेस}, यानी {physical address|फ़िज़िकल एड्रेस}, और {DNS server|डी एन एस सर्वर} भी दिखेगा।', 'स्टेप 3 · पूरी Detail', hl='A4-5E-60-12-34-56', h=560),
  term([['curl ifconfig.me', '203.0.113.25']],
   'और सीक्रेट! इंटरनेट पर आपका, {public IP|पब्लिक आई पी} जानना है? बस लिखिए, {curl ifconfig.me|कर्ल, आई एफ़ कॉन्फ़िग डॉट मी}।', '🤫 Secret · Public IP', zoom='🌍 203.0.113.25', h=460)],
 ('IP', '{IP|आई पी}'), 'उस दोस्त', 'Laptop की पूरी Kundli 1 Command में')

# 6 · System info
reel(6, 'Laptop Ki Puri Kundli', 'RAM, Windows, Boot Time — 1 Command',
 {'words': ['KUNDLI', 'Laptop की पूरी जानकारी'], 'sub': 'खरीदने से पहले ज़रूर देखें 🔍', 'screen': '🧾 SYSTEM INFO', 'icon': '💻', 'emoji': '🧐'},
 f'{W} · Second-hand Laptop खरीदने से पहले भी काम आता है',
 lap('Second-hand Laptop<br><span style="color:#ff3b4e">खरीदने जा रहे हो? 🧐</span>',
     scr('Seller कहता है', 'OLX · Used Laptop', [['RAM', '16 GB ✅'], ['Windows', '11 Pro ✅']], '❓ सच क्या है?', '#e11d2e'),
     '{second hand laptop|सेकंड हैंड लैपटॉप} खरीदने जा रहे हैं? बेचने वाला कहता है, सोलह {GB RAM|जी बी रैम}? [SHORT PAUSE] [CONFIDENT] एक {command|कमांड} से, पूरी कुंडली खुद देखिए।'),
 '🤫 सिर्फ़ ज़रूरी 3 Lines', [
  run('cmd', '{Win + R|विंडोज़ की और आर}, {cmd|सी एम डी}, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd'),
  term([['systeminfo', 'Host Name:                 RAHUL-PC\nOS Name:                   Microsoft Windows 11 Pro\nOS Version:                10.0.22631 Build 22631\nSystem Manufacturer:       Dell Inc.\nSystem Model:              Inspiron 15 3520\nTotal Physical Memory:     8,018 MB\nSystem Boot Time:          30-11-2026, 09:12:44']],
   'लिखिए, {systeminfo|सिस्टम इन्फ़ो}। {Windows version|विंडोज़ वर्ज़न}, कंपनी, मॉडल, और {RAM|रैम}, सब सामने। यहाँ, रैम आठ {GB|जी बी} है, सोलह नहीं!', 'स्टेप 2 · systeminfo', hl='8,018 MB', zoom='🧠 RAM = 8 GB', h=720, fs=24),
  run('msinfo32', 'ग्राफ़िकल रूप में देखना है? {Run|रन} में लिखिए, {msinfo32|एम एस इन्फ़ो बत्तीस}।', head='स्टेप 3 · msinfo32 🖥️'),
  term([['systeminfo | findstr /C:"OS Name" /C:"Total Physical Memory" /C:"System Boot Time"', 'OS Name:                   Microsoft Windows 11 Pro\nTotal Physical Memory:     8,018 MB\nSystem Boot Time:          30-11-2026, 09:12:44']],
   'और सीक्रेट! {findstr|फ़ाइंड स्ट्रिंग} जोड़िए, और सिर्फ़ काम की, तीन लाइनें देखिए।', '🤫 Secret · सिर्फ़ 3 Lines', h=560, fs=25)],
 ('KUNDLI', '{KUNDLI|कुंडली}'), 'लैपटॉप खरीदने वाले दोस्त', 'Laptop का Serial Number 5 सेकंड में')

# 7 · Serial number & model
reel(7, 'Laptop Serial Number 5 Second', 'Serial Number और Model बिना पलटे',
 {'words': ['SERIAL NO.', 'Laptop पलटने की ज़रूरत नहीं'], 'sub': '1 PowerShell Command ⚡', 'screen': '🔢 5CD1234XYZ', 'icon': '💻', 'emoji': '😮'},
 f'{W} · PowerShell · Warranty / Service के लिए काम आता है',
 hook('5 SEC', 'Serial Number के लिए Laptop मत पलटो', 'Sticker मिट गया? कोई बात नहीं', '🔢',
  'सर्विस सेंटर ने, {serial number|सीरियल नंबर} माँगा, और लैपटॉप के नीचे का {sticker|स्टिकर} मिट चुका है? [SHORT PAUSE] [CONFIDENT] पाँच सेकंड में, स्क्रीन पर निकालिए।'),
 '🤫 Brand + Model + Serial एक साथ', [
  keys(['⊞ Win', 'X'], 'Terminal चुनें', '{Windows key|विंडोज़ की}, और {X|एक्स} दबाइए, और {Terminal|टर्मिनल} चुनिए।'),
  term([['Get-CimInstance Win32_BIOS | Select-Object SerialNumber', '\nSerialNumber\n------------\n5CD1234XYZ']],
   'लिखिए, {Get-CimInstance Win32_BIOS|गेट सिम इंस्टेंस, विन बत्तीस बायोस}, और {SerialNumber|सीरियल नंबर} चुनिए। ये रहा, आपका सीरियल नंबर।', 'स्टेप 2 · Serial Number', shell='ps', title='Windows PowerShell', hl='5CD1234XYZ', zoom='🔢 5CD1234XYZ', h=560),
  term([['Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer,Model', '\nManufacturer Model\n------------ -----\nHP           HP Laptop 15s-fq5xxx']],
   'और कंपनी, और मॉडल के लिए, {Win32_ComputerSystem|विन बत्तीस कंप्यूटर सिस्टम}।', 'स्टेप 3 · Brand + Model', shell='ps', title='Windows PowerShell', h=560),
  term([['Get-CimInstance Win32_ComputerSystemProduct | Select-Object Vendor,Name,IdentifyingNumber', '\nVendor Name                 IdentifyingNumber\n------ ----                 -----------------\nHP     HP Laptop 15s-fq5xxx 5CD1234XYZ']],
   'और सीक्रेट! {Win32_ComputerSystemProduct|विन बत्तीस, कंप्यूटर सिस्टम प्रोडक्ट}। कंपनी, मॉडल, और सीरियल, तीनों एक साथ!', '🤫 Secret · तीनों एक साथ', shell='ps', title='Windows PowerShell', hl='5CD1234XYZ', h=560, fs=24)],
 ('SERIAL', '{SERIAL|सीरियल}'), 'उस दोस्त', 'Windows Files ख़राब? sfc से Repair')

# 8 · sfc
reel(8, 'Windows Repair sfc scannow', 'ख़राब System Files खुद Repair',
 {'words': ['REPAIR', 'Windows खुद ठीक करेगा!'], 'sub': 'sfc /scannow 🛠️', 'screen': '🛠️ REPAIRED', 'icon': '🪟', 'emoji': '😃'},
 f'{W} · Admin CMD ज़रूरी · Scan में 10–20 मिनट लग सकते हैं · बीच में बंद न करें',
 lap('Windows Hang,<br><span style="color:#ff3b4e">Error पर Error? 😩</span>',
     scr('Windows', 'Error', [['explorer.exe', 'Not responding'], ['System file', 'corrupt ?']], '🛠️ Repair: sfc', '#e11d2e', '⚠️'),
     '{Windows|विंडोज़} बार बार अटक रहा है? अजीब {errors|एरर्स} आ रहे हैं? [SHORT PAUSE] [CONFIDENT] नया विंडोज़ डालने से पहले, ये कमांड चलाइए। विंडोज़, खुद को खुद रिपेयर करेगा।'),
 '🤫 क्या Repair हुआ, उसकी List', [
  start('{Start|स्टार्ट} में, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin CMD'),
  term([['sfc /scannow', 'Beginning system scan.  This process will take some time.\n\nBeginning verification phase of system scan.\nVerification 100% complete.\n\nWindows Resource Protection found corrupt files and successfully repaired them.']],
   'लिखिए, {sfc /scannow|एस एफ़ सी, स्लैश स्कैन नाउ}। ये विंडोज़ की, हर ज़रूरी फ़ाइल जाँचता है, और ख़राब फ़ाइल को, असली कॉपी से बदल देता है।', 'स्टेप 2 · sfc /scannow 🛠️', hl='successfully repaired', h=640),
  card('✅', 'Result का मतलब', ['did not find any integrity violations = सब ठीक', 'successfully repaired = ठीक कर दिया', 'Restart करें'], 'अगर लिखा आए, {did not find any integrity violations|डिड नॉट फ़ाइंड एनी इंटेग्रिटी वायलेशन्स}, तो सब ठीक है। और {successfully repaired|सक्सेसफ़ुली रिपेयर्ड}, यानी ठीक कर दिया। फिर {restart|रीस्टार्ट} कीजिए।', 'स्टेप 3 · Result पढ़ो'),
  term([['findstr /c:"[SR]" %windir%\\Logs\\CBS\\CBS.log >"%userprofile%\\Desktop\\sfcdetails.txt"', '']],
   'और सीक्रेट! ये कमांड, रिपेयर हुई फ़ाइलों की पूरी लिस्ट, डेस्कटॉप पर, {sfcdetails|एस एफ़ सी डिटेल्स} फ़ाइल में डाल देगी।', '🤫 Secret · Repair List', h=460, fs=25)],
 ('REPAIR', '{REPAIR|रिपेयर}'), 'उस दोस्त', 'sfc फेल? DISM से Repair')

# 9 · DISM
reel(9, 'DISM Windows Image Repair', 'जब sfc भी फेल हो जाए',
 {'words': ['DISM', 'sfc फेल? ये चलाओ!'], 'sub': 'Windows Image Repair 🧰', 'screen': '🧰 HEALTHY', 'icon': '🪟', 'emoji': '🤯'},
 f'{W} · Admin CMD · Internet चालू रखें (Windows Update से files आती हैं) · 15–30 मिनट',
 hook('sfc FAIL?', 'Windows ने कहा: Repair नहीं हो पाया', 'घबराओ मत, DISM है', '🧰',
  'एस एफ़ सी चलाया, और लिखा आया, कुछ फ़ाइलें ठीक नहीं हो पाईं? [SHORT PAUSE] [CONFIDENT] घबराइए मत। अब बारी है, {DISM|डिज़्म} की।'),
 '🤫 सही Order में 1 Line', [
  start('{Start|स्टार्ट} में, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin CMD'),
  term([['DISM /Online /Cleanup-Image /CheckHealth', 'No component store corruption detected.\nThe operation completed successfully.'], ['DISM /Online /Cleanup-Image /ScanHealth', '[==========================100.0%==========================]\nThe component store is repairable.']],
   'पहले, {CheckHealth|चेक हेल्थ}, और {ScanHealth|स्कैन हेल्थ}। ये बताते हैं, कि विंडोज़ की {image|इमेज} में, गड़बड़ी है या नहीं।', 'स्टेप 2 · Check करो 🔍', h=700, fs=25),
  term([['DISM /Online /Cleanup-Image /RestoreHealth', '[==========================100.0%==========================]\nThe restore operation completed successfully.\nThe operation completed successfully.']],
   'अब, {RestoreHealth|रिस्टोर हेल्थ}। ये, {Windows Update|विंडोज़ अपडेट} से, सही फ़ाइलें लाकर, इमेज रिपेयर करता है।', 'स्टेप 3 · RestoreHealth 🧰', hl='completed successfully', h=560, fs=25),
  term([['DISM /Online /Cleanup-Image /RestoreHealth && sfc /scannow', '...\nThe restore operation completed successfully.\n\nWindows Resource Protection found corrupt files and successfully repaired them.']],
   'और सीक्रेट! सही क्रम है, पहले डिज़्म, फिर एस एफ़ सी। ये एक लाइन, दोनों को, एक के बाद एक चला देगी।', '🤫 Secret · DISM + sfc', hl='successfully repaired', h=560, fs=25)],
 ('DISM', '{DISM|डिज़्म}'), 'उस दोस्त', 'Hard Disk ख़राब तो नहीं? 1 Command')

# 10 · chkdsk / disk health
reel(10, 'Hard Disk Health Check', 'Hard Disk / SSD ख़राब तो नहीं?',
 {'words': ['DISK OK?', 'Hard Disk की Health देखो'], 'sub': 'chkdsk + 1 Secret Command 💾', 'screen': '💾 HEALTHY', 'icon': '💾', 'emoji': '😨'},
 f'{W} · Admin CMD · ज़रूरी Data का Backup पहले लें · C: की Repair Restart पर होती है',
 lap('Laptop Slow,<br><span style="color:#ff3b4e">Files ग़ायब? 😨</span>',
     scr('Local Disk (C:)', 'Drive', [['Files', 'Not responding'], ['Disk', '100% usage']], '💾 Check: chkdsk', '#e11d2e', '💾'),
     'फ़ाइलें अचानक ग़ायब, या खुल ही नहीं रहीं? लैपटॉप, बहुत धीमा? [SHORT PAUSE] [CONFIDENT] हो सकता है, {hard disk|हार्ड डिस्क} में, गड़बड़ी हो। चलिए, जाँचते हैं।'),
 '🤫 Disk की Health 1 Line में', [
  start('{Start|स्टार्ट} में, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin CMD'),
  term([['chkdsk C:', 'The type of the file system is NTFS.\nStage 1: Examining basic file system structure ...\n...\nWindows has scanned the file system and found no problems.\nNo further action is required.']],
   'पहले, सिर्फ़ जाँच, {chkdsk C:|चेक डिस्क, सी}। अगर लिखा आए, {no problems|नो प्रॉब्लम्स}, तो सब ठीक।', 'स्टेप 2 · सिर्फ़ Check 🔍', hl='found no problems', h=600),
  term([['chkdsk C: /f', 'Chkdsk cannot run because the volume is in use by another\nprocess.  Would you like to schedule this volume to be\nchecked the next time the system restarts? (Y/N) Y\n\nThis volume will be checked the next time the system restarts.']],
   'गड़बड़ी मिली, तो {chkdsk C: /f|चेक डिस्क, सी, स्लैश एफ़}। सी ड्राइव चल रही है, इसलिए पूछेगा, {Y|वाई} दबाइए। अगले {restart|रीस्टार्ट} पर, रिपेयर होगा।', 'स्टेप 3 · Repair 🛠️', hl='next time the system restarts', h=600),
  term([['Get-PhysicalDisk | Select-Object FriendlyName,MediaType,HealthStatus', '\nFriendlyName        MediaType HealthStatus\n------------        --------- ------------\nNVMe SSD 512GB      SSD       Healthy']],
   'और सीक्रेट! पावरशेल में, {Get-PhysicalDisk|गेट फ़िज़िकल डिस्क}। अगर {Healthy|हेल्दी} लिखा है, तो डिस्क ठीक है। वर्ना, तुरंत बैकअप लीजिए।', '🤫 Secret · Disk Health', shell='ps', hl='Healthy', zoom='💾 Healthy ✅', h=560)],
 ('DISK', '{DISK|डिस्क}'), 'उस दोस्त', 'Temp Files साफ़, Laptop Fast')
print('ok')
