import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
W = 'Windows 10 / 11'
ADMIN = lambda: start('{Start|स्टार्ट} में, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin CMD')
PSADMIN = lambda: start('{Start|स्टार्ट} में, {PowerShell|पावरशेल} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin PowerShell', app='Windows PowerShell', query='powershell', uacApp='Windows PowerShell')
CMD = lambda: run('cmd', '{Win + R|विंडोज़ की और आर}, {cmd|सी एम डी}, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd')

# 21 · Remote Desktop
reel(21, 'Ghar Baithe Office PC Chalao', 'Remote Desktop ON + Connect',
 {'words': ['REMOTE', 'घर बैठे Office PC'], 'sub': 'Remote Desktop · mstsc 🖥️', 'screen': '🖥️ CONNECTED', 'icon': '🖥️', 'emoji': '😎'},
 f'{W} Pro/Enterprise पर ही RDP चालू होता है · Office VPN से जुड़ें · RDP को सीधा Internet पर Open न करें',
 hook('REMOTE', 'घर बैठे Office का PC चलाओ', 'Windows का अपना Tool', '🖥️',
  'ऑफ़िस की फ़ाइल, ऑफ़िस के कंप्यूटर में रह गई? [SHORT PAUSE] [CONFIDENT] {Windows|विंडोज़} का अपना {Remote Desktop|रिमोट डेस्कटॉप}, आपको घर बैठे, वही कंप्यूटर चलाने देता है।'),
 '🤫 सीधा Full Screen Connect', [
  win('Settings', [{'k': 'h', 't': 'System › Remote Desktop'}, {'t': 'Remote Desktop', 'sub': 'Connect and use this PC from another device', 'k': 'toggle', 'v': False, 'to': True}, {'t': 'PC name', 'k': 'field', 'v': 'OFFICE-PC-07'}],
   'ऑफ़िस के कंप्यूटर में, {Settings|सेटिंग्स}, {System|सिस्टम}, {Remote Desktop|रिमोट डेस्कटॉप}, और इसे ऑन कीजिए। कंप्यूटर का नाम, नोट कर लीजिए।', 'स्टेप 1 · Office PC पर ON', icon='⚙️', side=['Home', 'System', 'Bluetooth & devices', 'Network & internet'], sideSel=1),
  run('mstsc', 'घर वाले कंप्यूटर पर, {Win + R|विंडोज़ की और आर}, और लिखिए, {mstsc|एम एस टी एस सी}।', head='स्टेप 2 · घर से mstsc'),
  win('Remote Desktop Connection', [{'t': 'Computer', 'k': 'field', 'v': '', 'to': 'OFFICE-PC-07'}, {'t': 'User name', 'k': 'field', 'v': 'COMPANY\\rahul'}, {'t': 'Connect', 'k': 'btn'}],
   'कंप्यूटर का नाम, या {IP|आई पी} डालिए, और {Connect|कनेक्ट}। ऑफ़िस वाला पासवर्ड डालते ही, पूरा डेस्कटॉप, आपके सामने!', 'स्टेप 3 · Connect 🔗', icon='🖥️'),
  term([['mstsc /v:OFFICE-PC-07 /f', '']],
   'और सीक्रेट! {mstsc /v|एम एस टी एस सी, स्लैश वी}, और कंप्यूटर का नाम, फिर {f|एफ़}, यानी सीधा {full screen|फ़ुल स्क्रीन}। इसका शॉर्टकट बना लीजिए!', '🤫 Secret · सीधा Connect', zoom='🖥️ Full Screen Connect', h=460)],
 ('REMOTE', '{REMOTE|रिमोट}'), 'ऑफ़िस वाले दोस्त', 'नया User Account 1 Command में')

# 22 · Create local user
reel(22, 'Naya User 1 Command Me', 'बच्चों / Guest के लिए अलग Account',
 {'words': ['NEW USER', '1 Command में नया Account'], 'sub': 'net user /add 👤', 'screen': '👤 USER ADDED', 'icon': '👤', 'emoji': '🤓'},
 f'{W} · Admin CMD · Password मज़बूत रखें · हर किसी को Administrator न बनाएँ',
 hook('NEW USER', 'अपना Account सबको मत दो', 'सबका अलग User बनाओ', '👤',
  'बच्चे, या मेहमान, आपके ही {account|अकाउंट} से, कंप्यूटर चलाते हैं? [SHORT PAUSE] [CONFIDENT] उनकी गलती, आपकी फ़ाइलें मिटा सकती है। सबका, अलग यूज़र बनाइए।'),
 '🤫 Account बिना Delete किए बंद', [
  ADMIN(),
  term([['net user Ravi Ravi@2026 /add', 'The command completed successfully.']],
   'लिखिए, {net user|नेट यूज़र}, नाम, पासवर्ड, और {add|ऐड}। बस, नया यूज़र तैयार।', 'स्टेप 2 · net user /add 👤', hl='completed successfully', h=460),
  term([['net localgroup administrators Ravi /add', 'The command completed successfully.'], ['net user', 'User accounts for \\\\RAHUL-PC\n----------------------------------------\nAdministrator   Guest   Rahul   Ravi']],
   'एडमिन बनाना हो, तो {net localgroup administrators|नेट लोकल ग्रुप, एडमिनिस्ट्रेटर्स}। पर ध्यान रहे, बच्चों को, एडमिन मत बनाइए।', 'स्टेप 3 · Admin बनाना हो तो', h=600),
  term([['net user Ravi /active:no', 'The command completed successfully.']],
   'और सीक्रेट! {active no|एक्टिव, नो}। अकाउंट डिलीट नहीं होगा, बस बंद हो जाएगा। वापस चालू करना हो, तो {active yes|एक्टिव, यस}।', '🤫 Secret · Account बंद', zoom='🔒 /active:no', h=460)],
 ('USER', '{USER|यूज़र}'), 'उस दोस्त', 'Password भूल गए? Reset करो')

# 23 · Reset local password
reel(23, 'Local Password Reset', 'User का Password Reset करो',
 {'words': ['RESET', 'User Password Reset'], 'sub': 'net user * 🔑', 'screen': '🔑 RESET ✅', 'icon': '🔑', 'emoji': '😅'},
 f'{W} · Admin account से · सिर्फ़ अपने / Office के PC पर, permission के साथ',
 hook('RESET', 'Staff ने Password भूल गया?', 'Admin 10 सेकंड में Reset करे', '🔑',
  'ऑफ़िस में किसी ने, अपना {Windows password|विंडोज़ पासवर्ड} भूल गया? [SHORT PAUSE] [CONFIDENT] एडमिन, दस सेकंड में, नया पासवर्ड सेट कर सकता है।'),
 '🤫 अगली Login पर खुद बदलवाओ', [
  ADMIN(),
  term([['net user Ravi *', 'Type a password for the user: ********\nRetype the password to confirm: ********\nThe command completed successfully.']],
   'लिखिए, {net user|नेट यूज़र}, यूज़र का नाम, और {star|स्टार}। नया पासवर्ड, दो बार डालिए। स्क्रीन पर दिखेगा नहीं, यही सुरक्षित तरीका है।', 'स्टेप 2 · net user * 🔑', hl='completed successfully', h=520),
  run('lusrmgr.msc', 'माउस से करना है? {Run|रन} में, {lusrmgr.msc|एल यू एस आर एम जी आर डॉट एम एस सी}, यूज़र पर राइट क्लिक, और {Set Password|सेट पासवर्ड}।', head='स्टेप 3 · lusrmgr (Pro)'),
  term([['net user Ravi /logonpasswordchg:yes', 'The command completed successfully.']],
   'और सीक्रेट! {logonpasswordchg yes|लॉग ऑन पासवर्ड चेंज, यस}। अगली बार लॉग इन करते ही, यूज़र से, खुद नया पासवर्ड बनवाएगा। तो एडमिन को, पासवर्ड पता ही नहीं रहेगा।', '🤫 Secret · खुद बदलवाओ', h=460)],
 ('RESET', '{RESET|रीसेट}'), 'आई टी वाले दोस्त', 'Python/Java चलाने वाला PATH')

# 24 · PATH / where
reel(24, 'PATH Variable Samjho', 'not recognized Error Fix',
 {'words': ['PATH', '"not recognized" Error Fix'], 'sub': 'Environment Variables 🧭', 'screen': '🧭 PATH SET', 'icon': '🧭', 'emoji': '🤯'},
 f'{W} · PATH में सिर्फ़ Folder जोड़ें, पुरानी entries न मिटाएँ · बदलाव के बाद नया CMD खोलें',
 lap('python लिखा…<br><span style="color:#ff3b4e">not recognized! 🤯</span>', scr('Command Prompt', 'cmd', [['C:\\> python', ''], ["'python' is not recognized", '']], '🧭 PATH Fix', '#e11d2e', '⬛'),
  'सॉफ़्टवेयर इंस्टॉल किया, फिर भी {cmd|सी एम डी} बोलता है, {not recognized|नॉट रिकग्नाइज़्ड}? [SHORT PAUSE] [CONFIDENT] गड़बड़ी है, {PATH|पाथ} में। चलिए, ठीक करते हैं।'),
 '🤫 कौन सी File चल रही है?', [
  run('sysdm.cpl', '{Run|रन} में लिखिए, {sysdm.cpl|सिस डी एम डॉट सी पी एल}, फिर {Advanced|एडवांस्ड}, और {Environment Variables|एनवायरनमेंट वेरिएबल्स}।', head='स्टेप 1 · sysdm.cpl'),
  win('Edit environment variable', [{'k': 'h', 't': 'Path'}, {'k': 'text', 't': 'C:\\Windows\\system32'}, {'k': 'text', 't': 'C:\\Windows'}, {'t': 'New', 'k': 'field', 'v': '', 'to': 'C:\\Python312'}, {'t': 'OK', 'k': 'btn'}],
   '{Path|पाथ} चुनिए, {Edit|एडिट}, फिर {New|न्यू}, और उस फ़ोल्डर का पता डालिए, जहाँ प्रोग्राम है। फिर {OK|ओके}।', 'स्टेप 2 · New → Folder ➕', icon='🧭'),
  term([['python --version', 'Python 3.12.4']],
   'अब, नया {cmd|सी एम डी} खोलिए, और चलाइए। ये रहा, चल गया!', 'स्टेप 3 · नया CMD ✅', hl='Python 3.12.4', h=460),
  term([['where python', 'C:\\Python312\\python.exe\nC:\\Users\\Rahul\\AppData\\Local\\Microsoft\\WindowsApps\\python.exe']],
   'और सीक्रेट! {where|वेयर}, और प्रोग्राम का नाम। ये बताएगा, असल में, कौन सी फ़ाइल चल रही है। दो दिखें, तो ऊपर वाली चलेगी।', '🤫 Secret · where', h=460)],
 ('PATH', '{PATH|पाथ}'), 'कोडिंग वाले दोस्त', 'कोई भी Website Block करो')

# 25 · Hosts file block
reel(25, 'Koi Bhi Website Block Karo', 'Hosts File से Site Block',
 {'words': ['BLOCK', 'कोई भी Website Block'], 'sub': 'Hosts File 🚫', 'screen': '🚫 BLOCKED', 'icon': '🌐', 'emoji': '😏'},
 f'{W} · Admin CMD · हटाने के लिए hosts File से वो Line मिटाएँ · कुछ Browsers Secure DNS से इसे Bypass कर सकते हैं',
 hook('BLOCK', 'बच्चे पढ़ाई छोड़ Social Media पर?', 'कोई भी Site Block करो', '🚫',
  'बच्चे पढ़ाई छोड़कर, सारा दिन, {social media|सोशल मीडिया} पर? या ऑफ़िस में, कोई साइट बंद करनी है? [SHORT PAUSE] [CONFIDENT] बिना किसी सॉफ़्टवेयर के, {website|वेबसाइट} ब्लॉक कीजिए।'),
 '🤫 Block हटाना भी आसान', [
  ADMIN(),
  term([['echo 127.0.0.1 www.instagram.com>> %windir%\\System32\\drivers\\etc\\hosts', ''], ['echo 127.0.0.1 instagram.com>> %windir%\\System32\\drivers\\etc\\hosts', '']],
   'ये लाइन, {hosts|होस्ट्स} फ़ाइल में जोड़िए। {127.0.0.1|एक सौ सत्ताईस, शून्य, शून्य, एक}, यानी, खुद का कंप्यूटर। साइट का रास्ता, यहीं ख़त्म!', 'स्टेप 2 · hosts में जोड़ो ✍️', h=600, fs=24),
  term([['ipconfig /flushdns', 'Successfully flushed the DNS Resolver Cache.']],
   'फिर, {ipconfig /flushdns|आई पी कॉन्फ़िग, फ़्लश डी एन एस}, ताकि पुराना रास्ता भी, मिट जाए।', 'स्टेप 3 · flushdns 🧹', h=460),
  browser('Site खोलो… 🚫', 'अब साइट खोलिए। नहीं खुलेगी!', mode='fail', url='www.instagram.com', tab='Instagram', msg='www.instagram.com refused to connect.', code='ERR_CONNECTION_REFUSED'),
  run('notepad C:\\Windows\\System32\\drivers\\etc\\hosts', 'और सीक्रेट! ब्लॉक हटाना है? {Notepad|नोटपैड} को एडमिन से खोलकर, होस्ट्स फ़ाइल में, वो लाइन मिटा दीजिए। बस!', head='🤫 Secret · Block हटाओ', admin=True)],
 ('BLOCK', '{BLOCK|ब्लॉक}'), 'हर पेरेंट', 'Free Antivirus जो पहले से है')

# 26 · Defender scan from PowerShell
reel(26, 'Free Antivirus Already Hai', 'Windows Defender Scan 1 Command',
 {'words': ['FREE', 'Antivirus पहले से है!'], 'sub': 'Defender Scan · PowerShell 🛡️', 'screen': '🛡️ NO THREATS', 'icon': '🛡️', 'emoji': '😲'},
 f'{W} · Admin PowerShell · Microsoft Defender चालू होना चाहिए (दूसरा Antivirus होने पर नहीं)',
 hook('FREE', 'Antivirus खरीदने से पहले रुको', 'Windows में पहले से है', '🛡️',
  'एंटीवायरस खरीदने की सोच रहे हैं? [SHORT PAUSE] [CONFIDENT] रुकिए! {Windows|विंडोज़} में, {Microsoft Defender|माइक्रोसॉफ़्ट डिफ़ेंडर}, पहले से है। और ये, एक कमांड से चलता है।'),
 '🤫 Pen Drive अलग से Scan', [
  PSADMIN(),
  term([['Update-MpSignature', ''], ['Start-MpScan -ScanType QuickScan', '']],
   'पहले, {Update-MpSignature|अपडेट, एम पी सिग्नेचर}, ताकि नए वायरस की जानकारी आ जाए। फिर, {Start-MpScan|स्टार्ट, एम पी स्कैन}, {QuickScan|क्विक स्कैन}।', 'स्टेप 2 · Update + Scan 🛡️', shell='ps', title='Administrator: Windows PowerShell', h=520),
  term([['Get-MpThreatDetection', ''], ['Get-MpComputerStatus | Select-Object AntivirusEnabled,RealTimeProtectionEnabled', '\nAntivirusEnabled RealTimeProtectionEnabled\n---------------- -------------------------\n            True                      True']],
   'कुछ मिला? {Get-MpThreatDetection|गेट, एम पी थ्रेट डिटेक्शन}। ख़ाली आए, तो सब साफ़। और ये देखिए, {real time protection|रियल टाइम प्रोटेक्शन}, ट्रू।', 'स्टेप 3 · Status ✅', shell='ps', title='Administrator: Windows PowerShell', hl='True', h=600, fs=24),
  term([['Start-MpScan -ScanType CustomScan -ScanPath E:\\', '']],
   'और सीक्रेट! अनजान {pen drive|पेन ड्राइव} लगाई? {CustomScan|कस्टम स्कैन}, और {ScanPath E|स्कैन पाथ, ई}। सिर्फ़ पेन ड्राइव, अलग से स्कैन।', '🤫 Secret · Pen Drive Scan', shell='ps', title='Administrator: Windows PowerShell', zoom='🛡️ E:\\ Scan', h=460)],
 ('SCAN', '{SCAN|स्कैन}'), 'उस दोस्त', 'Laptop चोरी हुआ तो Data Safe?')

# 27 · BitLocker
reel(27, 'Laptop Chori Data Safe', 'BitLocker Status + Recovery Key',
 {'words': ['BITLOCKER', 'Laptop चोरी, Data Safe'], 'sub': 'manage-bde 🔐', 'screen': '🔐 ENCRYPTED', 'icon': '🔐', 'emoji': '😰'},
 f'{W} Pro पर BitLocker · Home पर "Device encryption" · Recovery Key सुरक्षित जगह रखें, किसी को न भेजें',
 steal('Laptop चोरी हुआ…<br><span style="color:#ff3b4e">Data किसके पास? 😰</span>', 'लैपटॉप चोरी हो जाए, तो फ़ोटो, बैंक की फ़ाइलें, सब, चोर के हाथ? [SHORT PAUSE] [CONFIDENT] नहीं, अगर {BitLocker|बिटलॉकर} चालू है। चलिए, जाँचते हैं।'),
 '🤫 Recovery Key कहाँ है?', [
  ADMIN(),
  term([['manage-bde -status C:', 'Volume C: [Windows]\n    Size:                 237.86 GB\n    Conversion Status:    Fully Encrypted\n    Percentage Encrypted: 100.0%\n    Protection Status:    Protection On\n    Lock Status:          Unlocked']],
   'लिखिए, {manage-bde -status|मैनेज बी डी ई, स्टेटस}। अगर लिखा है, {Fully Encrypted|फ़ुली एन्क्रिप्टेड}, और {Protection On|प्रोटेक्शन ऑन}, तो आपका डेटा, सुरक्षित है।', 'स्टेप 2 · Status 🔍', hl='Protection On', h=600, fs=25),
  win('Control Panel', [{'k': 'h', 't': 'BitLocker Drive Encryption'}, {'t': 'Operating system drive  C:', 'sub': 'BitLocker off', 'k': 'btn', 'align': 'left'}, {'k': 'text', 't': 'Turn on BitLocker → Recovery key save करें → Encrypt'}],
   '{Protection Off|प्रोटेक्शन ऑफ़} है? {Control Panel|कंट्रोल पैनल}, {BitLocker|बिटलॉकर}, और {Turn on BitLocker|टर्न ऑन बिटलॉकर}।', 'स्टेप 3 · Turn On 🔐', icon='🛡️'),
  term([['manage-bde -protectors -get C:', 'Volume C: [Windows]\nAll Key Protectors\n\n    Numerical Password:\n      ID: {5A1B...}\n      Password:\n        123456-123456-123456-123456-...']],
   'और सीक्रेट! {protectors get|प्रोटेक्टर्स, गेट}। ये दिखाएगा, आपकी {recovery key|रिकवरी की}। इसे, सुरक्षित जगह लिखकर रखिए, किसी को मत भेजिए।', '🤫 Secret · Recovery Key', h=600, fs=24)],
 ('SAFE', '{SAFE|सेफ़}'), 'हर लैपटॉप वाले दोस्त', 'PC अपने आप बंद क्यों हुआ?', music='tension')

# 28 · Why did the PC shut down
reel(28, 'PC Khud Band Kyun Hua', 'Event Viewer से असली वजह',
 {'words': ['WHY OFF?', 'PC खुद बंद क्यों हुआ?'], 'sub': 'Event ID 41 · 1074 · 6008 🕵️', 'screen': '🕵️ EVENT 41', 'icon': '🕵️', 'emoji': '🤔'},
 f'{W} · Event 41 = अचानक बंद (Power/Heat) · 1074 = किसी App/User ने बंद किया · 6008 = अनपेक्षित Shutdown',
 hook('WHY?', 'PC अपने आप बंद हुआ?', 'Windows सब लिखकर रखता है', '🕵️',
  'कंप्यूटर, काम करते करते, अपने आप बंद, या रीस्टार्ट हो गया? [SHORT PAUSE] [CONFIDENT] {Windows|विंडोज़}, हर बात, अपनी डायरी में लिखता है। चलिए, पढ़ते हैं।'),
 '🤫 1 Command से पूरी History', [
  run('eventvwr.msc', '{Run|रन} में लिखिए, {eventvwr.msc|इवेंट वी डब्ल्यू आर डॉट एम एस सी}।', head='स्टेप 1 · Event Viewer'),
  win('Event Viewer', [{'k': 'h', 't': 'Windows Logs › System › Filter Current Log'}, {'t': 'Event IDs', 'k': 'field', 'v': '', 'to': '41,1074,6008'}, {'t': 'OK', 'k': 'btn'}],
   '{Windows Logs|विंडोज़ लॉग्स}, {System|सिस्टम}, और {Filter Current Log|फ़िल्टर करंट लॉग}। इवेंट आई डी में, इकतालीस, दस चौहत्तर, और साठ आठ, डालिए।', 'स्टेप 2 · Filter 🔍', icon='🕵️', side=['Custom Views', 'Windows Logs', 'Application', 'System'], sideSel=3),
  card('🕵️', 'ID का मतलब', ['41 → अचानक बंद (Power / Heat)', '1074 → किसी App/User ने बंद किया', '6008 → Unexpected Shutdown'], 'इकतालीस, यानी अचानक बिजली गई, या ज़्यादा गर्मी। दस चौहत्तर, यानी किसी ऐप ने, या किसी ने, बंद किया। और साठ आठ, यानी अनपेक्षित शटडाउन।', 'स्टेप 3 · मतलब समझो'),
  term([["Get-WinEvent -FilterHashtable @{LogName='System';Id=41,1074,6008} -MaxEvents 3 | Format-Table TimeCreated,Id -AutoSize", '\nTimeCreated           Id\n-----------           --\n30-11-2026 08:41:12 1074\n29-11-2026 22:10:05   41\n29-11-2026 22:10:03 6008']],
   'और सीक्रेट! पावरशेल में ये एक लाइन, आख़िरी तीन बार की, पूरी हिस्ट्री, तारीख़ और समय के साथ!', '🤫 Secret · पूरी History', shell='ps', h=600, fs=23)],
 ('WHY', '{WHY|वाई}'), 'उस दोस्त', 'PC की Health का Graph')

# 29 · Reliability Monitor
reel(29, 'PC Health Ka Graph', 'Reliability Monitor · Crash History',
 {'words': ['HEALTH', 'PC की Health का Graph'], 'sub': 'perfmon /rel 📉', 'screen': '📉 7/10', 'icon': '📈', 'emoji': '😮'},
 f'{W} · हर लाल ❌ पर Click करके "View technical details" देखें',
 hook('📉', 'आपका PC कितना Stable?', '1 से 10 तक Score', '📉',
  'आपका कंप्यूटर, कितना {stable|स्टेबल} है? कौन सा ऐप, कब क्रैश हुआ? [SHORT PAUSE] [CONFIDENT] विंडोज़ में, एक छुपा हुआ {graph|ग्राफ़} है, जो सब बताता है।'),
 '🤫 60 सेकंड की पूरी Report', [
  run('perfmon /rel', '{Run|रन} में लिखिए, {perfmon /rel|पर्फ़ मॉन, स्लैश रेल}।', head='स्टेप 1 · perfmon /rel'),
  win('Reliability Monitor', [{'k': 'h', 't': 'Stability index: 7.1 / 10'}, {'t': '❌ Critical: Chrome stopped working', 'sub': '29-11-2026', 'k': 'btn', 'align': 'left', 'color': '#e11d2e'}, {'t': '⚠️ Warning: Update failed', 'sub': '28-11-2026'}, {'t': 'ℹ️ Driver installed', 'sub': '27-11-2026'}],
   'ये रहा, {stability index|स्टेबिलिटी इंडेक्स}, एक से दस। लाल क्रॉस, यानी क्रैश। उस पर क्लिक करके, वजह देखिए।', 'स्टेप 2 · Graph पढ़ो 📉', icon='📈'),
  card('🧠', 'क्या करें?', ['बार-बार वही App ❌ → Update / Reinstall', 'Windows ❌ → sfc + DISM (Task 8, 9)'], 'अगर बार बार, वही ऐप क्रैश हो, तो उसे अपडेट, या दोबारा इंस्टॉल कीजिए। विंडोज़ ही क्रैश हो, तो टास्क आठ, और नौ, देखिए।', 'स्टेप 3 · Fix'),
  run('perfmon /report', 'और सीक्रेट! {perfmon /report|पर्फ़ मॉन, स्लैश रिपोर्ट}। साठ सेकंड में, पूरे सिस्टम की, डॉक्टर वाली रिपोर्ट तैयार!', head='🤫 Secret · 60 sec Report')],
 ('HEALTH', '{HEALTH|हेल्थ}'), 'उस दोस्त', 'C: Drive से नई D: Drive बनाओ')

# 30 · New partition
reel(30, 'C Drive Se Nayi D Drive', 'Disk Management · New Partition',
 {'words': ['D: DRIVE', 'C: से नई Drive बनाओ'], 'sub': 'Shrink + New Volume 💽', 'screen': '💽 D: READY', 'icon': '💽', 'emoji': '🤩'},
 f'{W} · पहले Backup लें · C: को Windows के लिए कम से कम 60–80 GB खाली छोड़ें',
 hook('1 → 2', 'पूरा Data सिर्फ़ C: Drive में?', 'Windows ख़राब, Data भी गया', '💽',
  'सारी फ़ाइलें, सिर्फ़ {C drive|सी ड्राइव} में? विंडोज़ ख़राब हुआ, तो डेटा भी जाएगा। [SHORT PAUSE] [CONFIDENT] बिना फ़ॉर्मेट, सी में से, नई {D drive|डी ड्राइव} बनाइए।'),
 '🤫 Disks की पूरी Detail', [
  run('diskmgmt.msc', '{Run|रन} में लिखिए, {diskmgmt.msc|डिस्क एम जी एम टी डॉट एम एस सी}।', head='स्टेप 1 · Disk Management'),
  win('Shrink C:', [{'t': 'Total size before shrink', 'k': 'field', 'v': '476,000 MB'}, {'t': 'Amount of space to shrink in MB', 'k': 'field', 'v': '', 'to': '200000'}, {'t': 'Shrink', 'k': 'btn'}],
   'सी ड्राइव पर राइट क्लिक, {Shrink Volume|श्रिंक वॉल्यूम}। जितनी जगह चाहिए, {MB|एम बी} में लिखिए, जैसे दो लाख, यानी करीब दो सौ {GB|जी बी}।', 'स्टेप 2 · Shrink ✂️', icon='💽'),
  win('New Simple Volume Wizard', [{'t': 'Assign drive letter', 'k': 'select', 'v': 'E', 'to': 'D'}, {'t': 'File system', 'k': 'select', 'v': 'NTFS'}, {'t': 'Volume label', 'k': 'field', 'v': '', 'to': 'Data'}, {'t': 'Finish', 'k': 'btn'}],
   'अब {Unallocated|अनएलोकेटेड} जगह पर राइट क्लिक, {New Simple Volume|न्यू सिंपल वॉल्यूम}। लेटर डी चुनिए, नाम दीजिए, और {Finish|फ़िनिश}।', 'स्टेप 3 · New Volume ➕', icon='💽'),
  term([['diskpart', 'Microsoft DiskPart version 10.0.22621.1\n\nDISKPART>'], ['list volume', '  Volume ###  Ltr  Label   Fs     Type       Size     Status\n  ----------  ---  ------  -----  ---------  -------  -------\n  Volume 0     C   Windows NTFS   Partition   276 GB  Healthy\n  Volume 1     D   Data    NTFS   Partition   195 GB  Healthy', 'DISKPART> ']],
   'और सीक्रेट! एडमिन {cmd|सी एम डी} में, {diskpart|डिस्क पार्ट}, और {list volume|लिस्ट वॉल्यूम}। हर ड्राइव, उसका साइज़, और हेल्थ, एक लिस्ट में।', '🤫 Secret · diskpart', hl='Healthy', h=640, fs=22, endp='DISKPART> ')],
 ('DRIVE', '{DRIVE|ड्राइव}'), 'उस दोस्त', 'ख़राब Pen Drive वापस ज़िंदा')
print('ok')
