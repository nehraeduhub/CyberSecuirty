import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
W = 'Windows 10 / 11'
ADMIN = lambda: start('{Start|स्टार्ट} में, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin CMD')

# 11 · Temp cleanup
reel(11, 'Temp Files Saaf Laptop Fast', 'GBs का कचरा 30 सेकंड में साफ़',
 {'words': ['CLEAN', 'GBs का कचरा साफ़!'], 'sub': '%temp% · temp · cleanmgr 🧹', 'screen': '🧹 5.2 GB FREE', 'icon': '🗑️', 'emoji': '🤩'},
 f'{W} · जो Files इस्तेमाल में हैं, वो Skip होंगी — Skip दबाएँ · Personal Files Temp में न रखें',
 lap('C: Drive Full,<br><span style="color:#ff3b4e">Laptop Slow? 🐢</span>', scr('Local Disk (C:)', 'This PC', [['Free space', '1.2 GB of 237 GB'], ['Status', '🔴 Almost full']], '🧹 कचरा: 5.2 GB', '#e11d2e', '💽'),
  'सी ड्राइव लाल, और लैपटॉप, कछुए की तरह धीमा? [SHORT PAUSE] [CONFIDENT] इसमें, कई जी बी, बेकार की {temp files|टेम्प फ़ाइलें} पड़ी हैं। तीस सेकंड में, साफ़ कीजिए।'),
 '🤫 1 Command से सारा Temp साफ़', [
  run('%temp%', '{Win + R|विंडोज़ की और आर} दबाइए, और लिखिए, {%temp%|परसेंट टेम्प परसेंट}।', head='स्टेप 1 · Win + R → %temp%'),
  exp('C:\\Users\\Rahul\\AppData\\Local\\Temp', [['📁', 'A1B2-temp', ''], ['📄', 'setup_log.txt', '12 MB'], ['📄', 'chrome_installer.log', '4 MB'], ['🗜️', 'update_cache.tmp', '1.8 GB'], ['📁', 'WinGet', '']],
   'यहाँ सारी फ़ाइलें चुनिए, {Ctrl + A|कंट्रोल ए}, और {Delete|डिलीट}। जो फ़ाइल इस्तेमाल में है, उसे {skip|स्किप} कर दीजिए।', 'स्टेप 2 · Ctrl + A → Delete 🗑️', hl=3),
  run('cleanmgr', 'फिर {Run|रन} में लिखिए, {cleanmgr|क्लीन एम जी आर}। {Disk Cleanup|डिस्क क्लीनअप} खुलेगा, सब चुनकर, {OK|ओके}।', head='स्टेप 3 · Disk Cleanup 🧹'),
  term([['del /q /f /s %temp%\\*', 'Deleted file - C:\\Users\\Rahul\\AppData\\Local\\Temp\\setup_log.txt\nDeleted file - C:\\Users\\Rahul\\AppData\\Local\\Temp\\update_cache.tmp\nThe process cannot access the file because it is being used by another process.\nDeleted file - C:\\Users\\Rahul\\AppData\\Local\\Temp\\chrome_installer.log']],
   'और सीक्रेट! {cmd|सी एम डी} में ये एक लाइन, पूरा टेम्प फ़ोल्डर, एक बार में साफ़। जो फ़ाइल चल रही है, वो अपने आप छूट जाएगी।', '🤫 Secret · 1 Command', h=600, fs=24)],
 ('CLEAN', '{CLEAN|क्लीन}'), 'उस दोस्त', 'Laptop Start होने में 5 मिनट? ये बंद करो', music='pulse')

# 12 · Startup apps
reel(12, 'Laptop Fast Start Karo', 'Startup Apps बंद, Boot Fast',
 {'words': ['FAST BOOT', 'Laptop 2x जल्दी Start'], 'sub': 'Startup Apps बंद करो ⚡', 'screen': '⚡ FAST START', 'icon': '🚀', 'emoji': '😍'},
 f'{W} · Antivirus / Touchpad / Audio Driver वाले Apps बंद न करें',
 lap('Laptop Start होने में<br><span style="color:#ff3b4e">5 मिनट? 😴</span>', scr('Startup', 'Windows', [['Spotify', 'High impact'], ['Teams', 'High impact'], ['OneDrive', 'Medium']], '⚡ 9 Apps साथ में चालू!', '#e11d2e', '⏳'),
  'लैपटॉप ऑन किया, और पाँच मिनट तक, कुछ खुलता ही नहीं? [SHORT PAUSE] [CONFIDENT] वजह है, वो {apps|ऐप्स}, जो चुपचाप, साथ में चालू हो जाते हैं। इन्हें बंद कीजिए।'),
 '🤫 छुपा हुआ Startup Folder', [
  keys(['Ctrl', 'Shift', 'Esc'], 'Task Manager खुलेगा', '{Ctrl|कंट्रोल}, {Shift|शिफ़्ट}, और {Esc|एस्केप}, एक साथ दबाइए।'),
  win('Task Manager', [{'k': 'h', 't': 'Startup apps'}, {'t': 'Spotify', 'sub': 'Startup impact: High', 'k': 'select', 'v': 'Enabled', 'to': 'Disabled'}, {'t': 'Microsoft Teams', 'sub': 'Startup impact: High', 'k': 'select', 'v': 'Enabled', 'to': 'Disabled'}, {'t': 'Windows Security notification', 'sub': 'Startup impact: Low', 'k': 'select', 'v': 'Enabled'}],
   '{Startup apps|स्टार्टअप ऐप्स} में जाइए। जिनका {impact|इम्पैक्ट}, {High|हाई} है, और रोज़ ज़रूरत नहीं, उन पर {right click|राइट क्लिक}, और {Disable|डिसेबल}।', 'स्टेप 2 · Disable करो 🚫', icon='📊', side=['Processes', 'Performance', 'App history', 'Startup apps', 'Users', 'Details', 'Services'], sideSel=3),
  card('⚠️', 'ये बंद मत करना', ['🛡️ Antivirus / Windows Security', '🖱️ Touchpad · 🔊 Audio Driver'], 'लेकिन, {antivirus|एंटीवायरस}, {touchpad|टचपैड}, और ऑडियो वाले ऐप्स, बंद मत कीजिए।', 'ध्यान रहे', bg='#fff7e3'),
  run('shell:startup', 'और सीक्रेट! {Run|रन} में लिखिए, {shell:startup|शेल, स्टार्टअप}। यहाँ छुपे {shortcuts|शॉर्टकट्स} भी, हर बार साथ चलते हैं। बेकार वाले, हटा दीजिए।', head='🤫 Secret · छुपा Folder')],
 ('FAST', '{FAST|फ़ास्ट}'), 'उस दोस्त', 'App Hang? 1 Command से बंद')

# 13 · Kill hung apps
reel(13, 'Hang App 1 Command Se Band', 'Not Responding? Force Close',
 {'words': ['HANG?', 'Not Responding App बंद!'], 'sub': 'taskkill · 1 Command 🔪', 'screen': '✅ CLOSED', 'icon': '🧊', 'emoji': '😤'},
 f'{W} · Force Close से उस App का unsaved काम जा सकता है',
 lap('Not Responding…<br><span style="color:#ff3b4e">क्लिक करते रह गए? 😤</span>', scr('Google Chrome', '(Not Responding)', [['Tabs', '47'], ['CPU', '98%']], '🧊 HANG!', '#e11d2e', '🧊'),
  'कोई {app|ऐप}, {not responding|नॉट रिस्पॉन्डिंग} पर अटका है, और क्रॉस भी काम नहीं कर रहा? [SHORT PAUSE] [CONFIDENT] एक {command|कमांड}, और ज़बरदस्ती बंद।'),
 '🤫 सारे Hang Apps एक साथ बंद', [
  run('cmd', '{Win + R|विंडोज़ की और आर}, {cmd|सी एम डी}, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd'),
  term([['tasklist | findstr chrome', 'chrome.exe                   11240 Console      1    412,880 K\nchrome.exe                    9876 Console      1    128,004 K']],
   'पहले देखिए, क्या चल रहा है, {tasklist|टास्क लिस्ट}। {findstr|फ़ाइंड स्ट्रिंग} से, सिर्फ़ क्रोम ढूँढिए।', 'स्टेप 2 · कौन चल रहा है 🔍', h=520),
  term([['taskkill /im chrome.exe /f', 'SUCCESS: The process "chrome.exe" with PID 11240 has been terminated.\nSUCCESS: The process "chrome.exe" with PID 9876 has been terminated.']],
   'अब, {taskkill /im chrome.exe /f|टास्क किल, आई एम, क्रोम डॉट ई एक्स ई, स्लैश एफ़}। {f|एफ़} यानी, {force|फ़ोर्स}। बंद!', 'स्टेप 3 · taskkill 🔪', hl='SUCCESS', h=520),
  term([['taskkill /f /fi "status eq not responding"', 'SUCCESS: The process with PID 5532 has been terminated.\nSUCCESS: The process with PID 7708 has been terminated.']],
   'और सीक्रेट! ये {filter|फ़िल्टर}, हर वो ऐप बंद करेगा, जो {not responding|नॉट रिस्पॉन्डिंग} है, एक साथ!', '🤫 Secret · सारे Hang Apps', hl='SUCCESS', h=520)],
 ('HANG', '{HANG|हैंग}'), 'उस दोस्त', 'Movie देखते-देखते Laptop खुद बंद हो')

# 14 · Shutdown timer
reel(14, 'Laptop Auto Shutdown Timer', 'Movie देखते सो गए? Laptop खुद बंद',
 {'words': ['AUTO OFF', 'Laptop खुद बंद होगा'], 'sub': 'shutdown /s /t ⏲️', 'screen': '⏲️ 60 MIN', 'icon': '⏲️', 'emoji': '😴'},
 f'{W} · Timer से पहले सारा काम Save करें · Cancel: shutdown /a',
 hook('AUTO OFF', 'Movie देखते-देखते सो गए?', 'Laptop खुद बंद हो जाएगा', '😴',
  'रात को फ़िल्म देखते देखते, सो जाते हैं, और लैपटॉप, सारी रात चलता रहता है? [SHORT PAUSE] [CONFIDENT] एक {timer|टाइमर} लगाइए, लैपटॉप, खुद बंद हो जाएगा।'),
 '🤫 सीधा BIOS में Restart', [
  run('cmd', '{Win + R|विंडोज़ की और आर}, {cmd|सी एम डी}, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd'),
  term([['shutdown /s /t 3600', '']],
   'लिखिए, {shutdown /s /t 3600|शटडाउन, स्लैश एस, स्लैश टी, छत्तीस सौ}। {s|एस} यानी शटडाउन, और छत्तीस सौ सेकंड, यानी एक घंटा।', 'स्टेप 2 · 1 घंटे का Timer ⏲️', zoom='⏲️ 3600 sec = 60 min', h=460),
  term([['shutdown /a', '']],
   'प्लान बदल गया? {shutdown /a|शटडाउन, स्लैश ए}। {a|ए} यानी, {abort|अबॉर्ट}, टाइमर कैंसल।', 'स्टेप 3 · Cancel ❌', zoom='❌ Timer Cancelled', h=460),
  term([['shutdown /r /fw /t 0', '']],
   'और सीक्रेट! {shutdown /r /fw /t 0|शटडाउन, स्लैश आर, स्लैश एफ़ डब्ल्यू, स्लैश टी, ज़ीरो}। लैपटॉप, सीधा {BIOS|बायोस} यानी {UEFI|यू ई एफ़ आई} सेटिंग्स में खुलेगा। बार बार {F2|एफ़ टू} दबाने की ज़रूरत नहीं!', '🤫 Secret · सीधा BIOS', zoom='🧬 Restart → UEFI', h=460)],
 ('TIMER', '{TIMER|टाइमर}'), 'रात को फ़िल्म देखने वाले दोस्त', 'पुराने Wi-Fi Networks Delete')

# 15 · Forget Wi-Fi
reel(15, 'Purane Wi-Fi Delete Karo', 'Saved Wi-Fi की सफ़ाई',
 {'words': ['FORGET', 'पुराने Wi-Fi Delete'], 'sub': 'netsh wlan delete 📶', 'screen': '📶 DELETED', 'icon': '📶', 'emoji': '🧐'},
 f'{W} · Delete के बाद उस Wi-Fi से जुड़ने के लिए Password दोबारा डालना होगा',
 hook('50 Wi-Fi?', 'Laptop में कितने पुराने Wi-Fi Saved?', 'Cafe, Hotel, Station… सब', '📶',
  'आपके लैपटॉप में, कितने पुराने {Wi-Fi|वाई फ़ाई} सेव हैं? कैफ़े, होटल, स्टेशन? [SHORT PAUSE] [CONFIDENT] अनजान {free Wi-Fi|फ़्री वाई फ़ाई} से, अपने आप जुड़ना, ख़तरनाक है। इन्हें हटाइए।'),
 '🤫 सारे Wi-Fi एक साथ Delete', [
  run('cmd', '{Win + R|विंडोज़ की और आर}, {cmd|सी एम डी}, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd'),
  term([['netsh wlan show profiles', 'User profiles\n-------------\n    All User Profile     : HomeWiFi_5G\n    All User Profile     : Cafe_Free\n    All User Profile     : Railway_WiFi\n    All User Profile     : Hotel_Guest']],
   'लिखिए, {netsh wlan show profiles|नेटश, डब्ल्यू लैन, शो प्रोफ़ाइल्स}। सारे सेव्ड वाई फ़ाई, सामने।', 'स्टेप 2 · List देखो 📋', h=560),
  term([['netsh wlan delete profile name="Cafe_Free"', 'Profile "Cafe_Free" is deleted from interface "Wi-Fi".']],
   'अब, {delete profile|डिलीट प्रोफ़ाइल}, और नाम। बस, वो वाई फ़ाई, हमेशा के लिए भूल गया।', 'स्टेप 3 · Delete 🗑️', hl='is deleted', h=460),
  term([['netsh wlan delete profile name=* i=*', 'Profile "HomeWiFi_5G" is deleted from interface "Wi-Fi".\nProfile "Railway_WiFi" is deleted from interface "Wi-Fi".\nProfile "Hotel_Guest" is deleted from interface "Wi-Fi".']],
   'और सीक्रेट! नाम की जगह, {star|स्टार} लगाइए, और सारे वाई फ़ाई, एक साथ डिलीट। पर ध्यान रहे, घर वाले का पासवर्ड, फिर डालना होगा!', '🤫 Secret · सब एक साथ', h=520)],
 ('WIFI', '{WIFI|वाई फ़ाई}'), 'उस दोस्त', 'ये Photo नहीं, Virus है!')

# 16 · Hidden files & extensions (fake photo trick)
reel(16, 'Photo Nahi Virus Hai', 'File Extensions दिखाओ, Virus पकड़ो',
 {'words': ['.jpg.exe', 'ये Photo नहीं, Virus है!'], 'sub': 'Extensions ON करो 👀', 'screen': '⚠️ .jpg.exe', 'icon': '🖼️', 'emoji': '😱'},
 f'{W} · अनजान Pen Drive / WhatsApp File पर Double-click से पहले Extension ज़रूर देखें',
 lap('ये Photo है…<br><span style="color:#ff3b4e">या Virus? 😱</span>', scr('Downloads', 'File Explorer', [['🖼️ Holiday_Pics.jpg', '?'], ['Type', 'Application ❗']], '⚠️ Holiday_Pics.jpg.exe', '#e11d2e', '📁'),
  'दोस्त ने, {Holiday_Pics.jpg|हॉलिडे पिक्स, डॉट जे पी जी} भेजी। आपने डबल क्लिक किया? [SHORT PAUSE] [SERIOUS] रुकिए! ये फ़ोटो नहीं, {virus|वायरस} हो सकता है। असली नाम है, डॉट जे पी जी, डॉट ई एक्स ई!'),
 '🤫 Pen Drive में छुपी Files वापस', [
  exp('This PC > Downloads', [['🖼️', 'Holiday_Pics', 'Application'], ['📄', 'Report', 'Microsoft Word'], ['🎵', 'song', 'MP3 File']],
   'विंडोज़, {file extension|फ़ाइल एक्सटेंशन} छुपाता है, इसलिए धोखा होता है। देखिए, टाइप लिखा है, {Application|एप्लिकेशन}।', 'Extension छुपा है 🙈', hl=0),
  win('File Explorer', [{'k': 'h', 't': 'View › Show'}, {'t': 'File name extensions', 'k': 'check', 'v': False, 'to': True}, {'t': 'Hidden items', 'k': 'check', 'v': False, 'to': True}],
   '{File Explorer|फ़ाइल एक्सप्लोरर} में, {View|व्यू}, फिर {Show|शो}। {File name extensions|फ़ाइल नेम एक्सटेंशन्स}, और {Hidden items|हिडन आइटम्स}, दोनों पर टिक कीजिए।', 'स्टेप 1 · दोनों ON ✅', icon='📁'),
  exp('This PC > Downloads', [['⚙️', 'Holiday_Pics.jpg.exe', 'Application'], ['📄', 'Report.docx', 'Microsoft Word'], ['🎵', 'song.mp3', 'MP3 File']],
   'अब असली नाम दिखेगा, {Holiday_Pics.jpg.exe|डॉट जे पी जी, डॉट ई एक्स ई}। ऐसी फ़ाइल, तुरंत डिलीट कीजिए।', 'पकड़ा गया! 🚨', hl=0),
  term([['attrib -h -s -r /s /d E:\\*.*', '']],
   'और सीक्रेट! पेन ड्राइव का वायरस, आपकी फ़ाइलें छुपा देता है? {cmd|सी एम डी} में, {attrib|ऐट्रिब} की ये लाइन, ड्राइव लेटर बदलकर चलाइए, सारी फ़ाइलें वापस!', '🤫 Secret · छुपी Files वापस', zoom='📂 Files वापस दिखेंगी', h=460)],
 ('VIRUS', '{VIRUS|वायरस}'), 'हर उस दोस्त', 'Windows Update अटका? Fix करो', music='tension')

# 17 · Windows Update fix
reel(17, 'Windows Update Atka Fix', 'Update 0% पर अटका? Reset करो',
 {'words': ['UPDATE STUCK', 'Windows Update Fix'], 'sub': 'SoftwareDistribution Reset 🔄', 'screen': '🔄 0% → 100%', 'icon': '🪟', 'emoji': '😩'},
 f'{W} · Admin CMD · पहले Settings → Troubleshoot → Windows Update भी आज़माएँ',
 lap('Update 0% पर…<br><span style="color:#ff3b4e">3 दिन से! 😩</span>', scr('Windows Update', 'Settings', [['2026-11 Cumulative Update', 'Downloading 0%'], ['Error', '0x80070002']], '🔄 Reset करो', '#e11d2e', '🪟'),
  '{Windows Update|विंडोज़ अपडेट}, शून्य प्रतिशत पर अटका है? या बार बार, एरर आ रहा है? [SHORT PAUSE] [CONFIDENT] अपडेट की कैश फ़ाइलें, ख़राब हो गई हैं। इन्हें, रीसेट कीजिए।'),
 '🤫 पूरा Reset 1 Line में', [
  ADMIN(),
  term([['net stop wuauserv', 'The Windows Update service is stopping.\nThe Windows Update service was stopped successfully.'], ['net stop bits', 'The Background Intelligent Transfer Service service was stopped successfully.']],
   'पहले, अपडेट की {services|सर्विसेज़} रोकिए, {net stop wuauserv|नेट स्टॉप, डब्ल्यू यू ए यू सर्व}, और {bits|बिट्स}।', 'स्टेप 2 · Services रोको ⏸️', h=600, fs=25),
  term([['ren C:\\Windows\\SoftwareDistribution SoftwareDistribution.old', ''], ['net start wuauserv', 'The Windows Update service was started successfully.'], ['net start bits', 'The Background Intelligent Transfer Service service was started successfully.']],
   'अब, {SoftwareDistribution|सॉफ़्टवेयर डिस्ट्रीब्यूशन} फ़ोल्डर का नाम बदलिए, और सर्विसेज़, फिर चालू कीजिए। विंडोज़, नया फ़ोल्डर बना लेगा।', 'स्टेप 3 · Cache Reset 🔄', h=640, fs=24),
  term([['net stop wuauserv & net stop bits & net stop cryptsvc & ren %windir%\\SoftwareDistribution SD.old & ren %windir%\\System32\\catroot2 catroot2.old & net start wuauserv & net start bits & net start cryptsvc', 'The Windows Update service was started successfully.\nThe Cryptographic Services service was started successfully.']],
   'और सीक्रेट! {catroot2|कैट रूट टू} भी रीसेट कीजिए। ये एक लाइन, सब कुछ, एक बार में। फिर, {Check for updates|चेक फ़ॉर अपडेट्स}।', '🤫 Secret · पूरा Reset', h=640, fs=23)],
 ('UPDATE', '{UPDATE|अपडेट}'), 'उस दोस्त', 'Printer अटका? 1 Click Fix')

# 18 · Print spooler
PRINT = "@echo off\nnet stop spooler\ndel /Q /F %systemroot%\\System32\\spool\\PRINTERS\\*\nnet start spooler\necho Printer queue cleared!\npause"
reel(18, 'Printer Atka 1 Click Fix', 'Print Queue अटकी? साफ़ करो',
 {'words': ['PRINTER', 'अटकी Printing 1 Click में'], 'sub': 'Spooler Reset 🖨️', 'screen': '🖨️ PRINTING ✅', 'icon': '🖨️', 'emoji': '😤'},
 f'{W} · Admin rights ज़रूरी · इससे Queue के सारे Print jobs हट जाएँगे',
 lap('Print दबाया…<br><span style="color:#ff3b4e">कुछ नहीं निकला! 🖨️</span>', scr('Print queue', 'HP LaserJet', [['Invoice.pdf', 'Error - Printing'], ['Report.docx', 'Waiting']], '❌ Queue अटकी', '#e11d2e', '🖨️'),
  'प्रिंट दबाया, और कुछ नहीं निकला? {queue|क्यू} में, फ़ाइल अटकी है, और डिलीट भी नहीं हो रही? [SHORT PAUSE] [CONFIDENT] प्रिंटर का {spooler|स्पूलर}, रीसेट कीजिए।'),
 '🤫 Office के लिए 1-Click File', [
  ADMIN(),
  term([['net stop spooler', 'The Print Spooler service is stopping.\nThe Print Spooler service was stopped successfully.'], ['del /Q /F %systemroot%\\System32\\spool\\PRINTERS\\*', ''], ['net start spooler', 'The Print Spooler service was started successfully.']],
   'तीन कमांड। {spooler|स्पूलर} रोकिए, {PRINTERS|प्रिंटर्स} फ़ोल्डर की अटकी फ़ाइलें मिटाइए, और स्पूलर, फिर चालू।', 'स्टेप 2 · Queue साफ़ 🧹', h=700, fs=24),
  note(PRINT, 'PrintFix.bat', 'अब सीक्रेट! {Notepad|नोटपैड} में, ये लाइनें लिखिए, और {PrintFix.bat|प्रिंट फ़िक्स डॉट बैट} नाम से, सेव कीजिए।'),
  desk('PrintFix.bat', ['The Print Spooler service was stopped successfully.', 'The Print Spooler service was started successfully.', 'Printer queue cleared!', 'Press any key to continue . . .'], 'Printer तैयार! 🖨️',
   'ऑफ़िस में, अगली बार प्रिंटर अटके, बस {right click|राइट क्लिक}, {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और प्रिंटिंग चालू!', head='अगली बार · बस 1 Click 🖱️')],
 ('PRINT', '{PRINT|प्रिंट}'), 'ऑफ़िस वाले दोस्त', 'Office Server का Drive अपने PC में')

# 19 · Map network drive
reel(19, 'Network Drive Map Karo', 'Server Folder अपने PC में Z: Drive',
 {'words': ['Z: DRIVE', 'Server Folder अपने PC में'], 'sub': 'net use · Map Drive 🗂️', 'screen': '🗂️ Z: CONNECTED', 'icon': '🗄️', 'emoji': '😎'},
 f'{W} · Office Network में · Server का नाम और Share आपके IT Admin से लें',
 hook('Z:', 'Office Server का Folder', 'हर बार ढूँढना बंद', '🗂️',
  'ऑफ़िस के {server|सर्वर} का फ़ोल्डर, हर बार, नेटवर्क में ढूँढते हैं? [SHORT PAUSE] [CONFIDENT] उसे, अपने कंप्यूटर में, {Z drive|ज़ेड ड्राइव} बना लीजिए।'),
 '🤫 सारे Mapped Drives की List', [
  run('cmd', '{Win + R|विंडोज़ की और आर}, {cmd|सी एम डी}, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd'),
  term([['net use Z: \\\\FILESERVER\\Accounts /persistent:yes', 'The command completed successfully.']],
   'लिखिए, {net use Z:|नेट यूज़, ज़ेड}, फिर, दो बैकस्लैश, सर्वर का नाम, और {share|शेयर} का नाम। {persistent yes|पर्सिस्टेंट यस}, यानी, रीस्टार्ट के बाद भी, बना रहेगा।', 'स्टेप 2 · net use 🔗', hl='completed successfully', h=460),
  exp('This PC', [['💽', 'Local Disk (C:)', '120 GB free'], ['💽', 'New Volume (D:)', '310 GB free'], ['🗂️', 'Accounts (\\\\FILESERVER) (Z:)', 'Network']],
   '{This PC|दिस पीसी} खोलिए। ये रहा, {Z drive|ज़ेड ड्राइव}, सीधा सर्वर से जुड़ा।', 'स्टेप 3 · Z: तैयार ✅', hl=2),
  term([['net use', 'Status       Local     Remote                    Network\n-------------------------------------------------------\nOK           Z:        \\\\FILESERVER\\Accounts     Microsoft Windows Network'], ['net use Z: /delete', 'Z: was deleted successfully.']],
   'और सीक्रेट! सिर्फ़ {net use|नेट यूज़} लिखिए, सारे जुड़े ड्राइव्स की लिस्ट। और हटाना हो, तो {delete|डिलीट}।', '🤫 Secret · List + Delete', h=600, fs=24)],
 ('DRIVE', '{DRIVE|ड्राइव}'), 'ऑफ़िस वाले दोस्त', 'Folder Share करो पूरे Office में')

# 20 · Share a folder
reel(20, 'Folder Share Karo Network Me', 'पूरे Office में 1 Folder Share',
 {'words': ['SHARE', 'Folder Share 1 Command'], 'sub': 'net share 📂', 'screen': '📂 SHARED', 'icon': '📂', 'emoji': '🤝'},
 f'{W} · Admin CMD · Everyone को सिर्फ़ READ दें, ज़रूरत हो तभी CHANGE',
 hook('SHARE', 'Pen Drive से File देना बंद', 'Network पर Share करो', '📂',
  'हर बार, पेन ड्राइव में फ़ाइल डालकर, दूसरे कंप्यूटर तक ले जाते हैं? [SHORT PAUSE] [CONFIDENT] फ़ोल्डर को, नेटवर्क पर {share|शेयर} कीजिए।'),
 '🤫 PC के छुपे Shares देखो', [
  ADMIN(),
  term([['net share Accounts=D:\\Accounts /grant:Everyone,READ', 'Accounts was shared successfully.']],
   'लिखिए, {net share|नेट शेयर}, शेयर का नाम, बराबर, फ़ोल्डर का पाथ, और {grant Everyone READ|ग्रांट, एवरीवन, रीड}। यानी, सब देख सकेंगे, बदल नहीं सकेंगे।', 'स्टेप 2 · net share 📂', hl='shared successfully', h=460),
  exp('\\\\RAHUL-PC', [['📂', 'Accounts', 'Shared folder'], ['🖨️', 'HP LaserJet', 'Printer']],
   'दूसरे कंप्यूटर से, {Run|रन} में, दो बैकस्लैश, और आपके कंप्यूटर का नाम। ये रहा, शेयर्ड फ़ोल्डर।', 'स्टेप 3 · दूसरे PC से खोलो', hl=0),
  term([['net share', 'Share name   Resource                        Remark\n-----------------------------------------------------\nC$           C:\\                             Default share\nIPC$                                         Remote IPC\nADMIN$       C:\\Windows                      Remote Admin\nAccounts     D:\\Accounts']],
   'और सीक्रेट! सिर्फ़ {net share|नेट शेयर} लिखिए। देखिए, {C dollar|सी डॉलर}, और {ADMIN dollar|एडमिन डॉलर} जैसे, छुपे {admin shares|एडमिन शेयर्स} भी दिखेंगे।', '🤫 Secret · छुपे Shares', hl='C$', h=600, fs=24)],
 ('SHARE', '{SHARE|शेयर}'), 'ऑफ़िस वाले दोस्त', 'घर बैठे Office PC चलाओ')
print('ok')
