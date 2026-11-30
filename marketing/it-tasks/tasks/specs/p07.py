import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
W = 'Windows 10 / 11'
ADMIN = lambda: start('{Start|स्टार्ट} में, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin CMD')
PSADMIN = lambda: start('{Start|स्टार्ट} में, {PowerShell|पावरशेल} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin PowerShell', app='Windows PowerShell', query='powershell', uacApp='Windows PowerShell')
CMD = lambda: run('cmd', '{Win + R|विंडोज़ की और आर}, {cmd|सी एम डी}, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd')

# 56 · Suspicious connections
reel(56, 'PC Kisse Baat Kar Raha Hai', 'Hacker वाला Connection पकड़ो',
 {'words': ['SPY?', 'आपका PC किससे बात कर रहा?'], 'sub': 'netstat -b 🕵️', 'screen': '🕵️ ESTABLISHED', 'icon': '🕵️', 'emoji': '😨'},
 f'{W} · Admin CMD · अनजान .exe मिले तो उसका Path देखें, Defender Scan करें · घबराएँ नहीं, ज़्यादातर Connections Normal Apps के होते हैं',
 steal('कोई चुपके से<br><span style="color:#ff3b4e">Data भेज रहा है? 😨</span>', 'क्या आपका कंप्यूटर, चुपचाप, किसी अनजान सर्वर से, बात कर रहा है? [SHORT PAUSE] [CONFIDENT] एक कमांड से, हर कनेक्शन, और उसका ऐप, सामने लाइए।', count=312),
 '🤫 अनजान App का Path', [
  ADMIN(),
  term([['netstat -b -n', '  Proto  Local Address          Foreign Address        State\n  TCP    192.168.1.7:51522      20.190.160.20:443      ESTABLISHED\n [OneDrive.exe]\n  TCP    192.168.1.7:51601      45.67.89.10:4444       ESTABLISHED\n [svch0st.exe]']],
   'लिखिए, {netstat -b -n|नेटस्टैट, बी, एन}। हर कनेक्शन के नीचे, उसका ऐप। ध्यान से देखिए, {svch0st|एस वी सी एच ज़ीरो एस टी}, ओ की जगह, ज़ीरो! ये नकली नाम है।', 'स्टेप 2 · netstat -b 🕵️', hl='svch0st.exe', h=640, fs=22),
  card('🚩', 'Red Flags', ['नाम में spelling गड़बड़ (svch0st, expl0rer)', 'अजीब Port: 4444, 1337, 6667', 'Path: Temp / AppData में .exe'], 'खतरे के निशान। नाम में गड़बड़ स्पेलिंग, अजीब पोर्ट, जैसे चार हज़ार चार सौ चवालीस, या टेम्प फ़ोल्डर से चलता हुआ ऐप।', 'स्टेप 3 · पहचानो 🚩', bg='#fff1f2'),
  term([['(Get-Process -Name svch0st).Path', 'C:\\Users\\Rahul\\AppData\\Local\\Temp\\svch0st.exe']],
   'और सीक्रेट! पावरशेल की ये लाइन, उस ऐप का असली पता बताएगी। असली {svchost|एस वी सी होस्ट}, हमेशा, {System32|सिस्टम बत्तीस} में होता है, टेम्प में नहीं! तुरंत, डिफ़ेंडर स्कैन कीजिए।', '🤫 Secret · असली Path', shell='ps', hl='AppData\\Local\\Temp', h=460, fs=23)],
 ('SAFE', '{SAFE|सेफ़}'), 'हर उस दोस्त', 'Firewall ON है या OFF?', music='tension')

# 57 · Firewall status
reel(57, 'Firewall ON Hai Ya OFF', 'Windows Firewall Status 1 Command',
 {'words': ['FIREWALL', 'आपका Firewall ON है?'], 'sub': 'netsh advfirewall 🧱', 'screen': '🧱 STATE ON', 'icon': '🧱', 'emoji': '😬'},
 f'{W} · Admin CMD · दूसरा Antivirus Firewall हो तो Windows Firewall बंद दिख सकता है',
 hook('ON?', 'आपका Firewall चालू है?', 'ज़्यादातर लोग चेक नहीं करते', '🧱',
  'आपके कंप्यूटर की दीवार, यानी {Firewall|फ़ायरवॉल}, चालू है? किसी सॉफ़्टवेयर ने, बंद तो नहीं कर दी? [SHORT PAUSE] [CONFIDENT] दस सेकंड में, जाँचिए।'),
 '🤫 Block किया हुआ Traffic देखो', [
  ADMIN(),
  term([['netsh advfirewall show allprofiles state', 'Domain Profile Settings:\nState                                 ON\n\nPrivate Profile Settings:\nState                                 ON\n\nPublic Profile Settings:\nState                                 OFF']],
   'लिखिए, {netsh advfirewall show allprofiles state|नेटश, एडव फ़ायरवॉल, शो ऑल प्रोफ़ाइल्स, स्टेट}। तीनों प्रोफ़ाइल, {ON|ऑन} होनी चाहिए। यहाँ, {Public|पब्लिक}, {OFF|ऑफ़} है, ख़तरा!', 'स्टेप 2 · Status 🔍', hl='OFF', h=640, fs=23),
  term([['netsh advfirewall set allprofiles state on', 'Ok.']],
   'चालू कीजिए, {set allprofiles state on|सेट ऑल प्रोफ़ाइल्स, स्टेट ऑन}। ओके!', 'स्टेप 3 · सब ON ✅', hl='Ok.', h=460),
  term([['netsh advfirewall set allprofiles logging droppedconnections enable', 'Ok.']],
   'और सीक्रेट! {logging droppedconnections|लॉगिंग, ड्रॉप्ड कनेक्शन्स}, इनेबल। फ़ायरवॉल ने, जो भी कनेक्शन रोका, उसका पूरा रिकॉर्ड, एक लॉग फ़ाइल में।', '🤫 Secret · Block Log', hl='Ok.', h=460, fs=23)],
 ('FIREWALL', '{FIREWALL|फ़ायरवॉल}'), 'उस दोस्त', 'कमज़ोर Password पर Rule')

# 58 · Password policy
reel(58, 'Kamzor Password Band', 'Password Policy · net accounts',
 {'words': ['12345?', 'कमज़ोर Password बंद!'], 'sub': 'Password Policy 🔐', 'screen': '🔐 MIN 10', 'icon': '🔐', 'emoji': '🙅'},
 f'{W} · Admin · Local Accounts पर लागू · Domain में GPO से (Task 74+)',
 hook('12345', 'Office में Password = 12345?', 'Rule बनाओ', '🙅',
  'ऑफ़िस में, आधे लोगों का पासवर्ड, एक दो तीन चार पाँच? [SHORT PAUSE] [CONFIDENT] {password policy|पासवर्ड पॉलिसी} लगाइए, कमज़ोर पासवर्ड, बनेगा ही नहीं।'),
 '🤫 पुराने Password दोबारा नहीं', [
  ADMIN(),
  term([['net accounts', 'Minimum password age (days):           0\nMaximum password age (days):           42\nMinimum password length:               0\nLength of password history maintained: None\nLockout threshold:                     Never']],
   'लिखिए, {net accounts|नेट अकाउंट्स}। देखिए, {minimum password length|मिनिमम पासवर्ड लेंथ}, शून्य! यानी, ख़ाली पासवर्ड भी चलेगा।', 'स्टेप 2 · अभी क्या है? 🔍', hl='0', h=600, fs=23),
  term([['net accounts /minpwlen:10 /maxpwage:90', 'The command completed successfully.']],
   'अब, {minpwlen 10|मिन पी डब्ल्यू लेन, दस}, यानी कम से कम दस अक्षर, और {maxpwage 90|मैक्स पी डब्ल्यू एज, नब्बे}, यानी हर नब्बे दिन में, नया पासवर्ड।', 'स्टेप 3 · Rule लगाओ 🔐', hl='completed successfully', h=460),
  term([['net accounts /uniquepw:5', 'The command completed successfully.']],
   'और सीक्रेट! {uniquepw 5|यूनीक पी डब्ल्यू, पाँच}। पिछले पाँच पासवर्ड, दोबारा नहीं चलेंगे। यानी, एक दो तीन, फिर से एक दो तीन, बंद!', '🤫 Secret · History', hl='completed successfully', h=460)],
 ('PASSWORD', '{PASSWORD|पासवर्ड}'), 'ऑफ़िस वाले आई टी दोस्त', 'Password Guess करने वाले को Lock')

# 59 · Account lockout
reel(59, 'Galat Password Account Lock', 'Account Lockout Policy',
 {'words': ['LOCKOUT', '5 गलत Password = Lock'], 'sub': 'Brute-force से बचाव 🛑', 'screen': '🛑 LOCKED', 'icon': '🛑', 'emoji': '😈'},
 f'{W} · Admin · Lockout बहुत कम रखेंगे तो असली User भी बार-बार Lock होंगे — 5 से 10 ठीक',
 hook('5 TRY', 'कोई बार-बार Password Guess कर रहा है?', '5 गलती = Account Lock', '🛑',
  'कोई, आपके कंप्यूटर पर, बार बार पासवर्ड, अंदाज़े से डाल रहा है? [SHORT PAUSE] [CONFIDENT] पाँच गलत कोशिश, और अकाउंट, लॉक!'),
 '🤫 Lock कितनी देर रहे', [
  ADMIN(),
  term([['net accounts /lockoutthreshold:5', 'The command completed successfully.']],
   'लिखिए, {net accounts /lockoutthreshold:5|नेट अकाउंट्स, लॉकआउट थ्रेशोल्ड, पाँच}। पाँच गलत पासवर्ड, और अकाउंट बंद।', 'स्टेप 2 · 5 Tries 🛑', hl='completed successfully', h=460, fs=24),
  card('🛑', 'Result', ['5 गलत Password →', '"The referenced account is currently locked out"'], 'अब, पाँच बार गलत पासवर्ड पर, लिखा आएगा, {account is currently locked out|अकाउंट इज़ करंटली लॉक्ड आउट}।', 'स्टेप 3 · Result', bg='#fff1f2'),
  term([['net accounts /lockoutduration:30 /lockoutwindow:30', 'The command completed successfully.']],
   'और सीक्रेट! {lockoutduration 30|लॉकआउट ड्यूरेशन, तीस}, यानी तीस मिनट बाद, अपने आप खुलेगा। एडमिन, {net user|नेट यूज़र}, नाम, {active yes|एक्टिव यस} से, तुरंत भी खोल सकता है।', '🤫 Secret · 30 मिनट', hl='completed successfully', h=460, fs=24)],
 ('LOCK', '{LOCK|लॉक}'), 'आई टी वाले दोस्त', 'किसने, कब, Login किया?')

# 60 · Logon audit
reel(60, 'Kisne Kab Login Kiya', 'Event 4624 / 4625 · Login History',
 {'words': ['WHO LOGIN?', 'किसने, कब Login किया?'], 'sub': 'Event 4624 · 4625 🕵️', 'screen': '🕵️ 4625 ❌', 'icon': '🕵️', 'emoji': '😳'},
 f'{W} · Admin PowerShell · 4624 = सफल Login · 4625 = गलत Password (Security Log)',
 hook('4625', 'आपकी गैरमौजूदगी में किसी ने PC खोला?', 'Windows के पास सबूत है', '🕵️',
  'आप ऑफ़िस से बाहर थे, और किसी ने, आपका कंप्यूटर खोलने की कोशिश की? [SHORT PAUSE] [CONFIDENT] विंडोज़, हर {login|लॉग इन}, और हर गलत पासवर्ड, लिखकर रखता है।'),
 '🤫 सिर्फ़ गलत Password वाले', [
  PSADMIN(),
  term([["Get-WinEvent -FilterHashtable @{LogName='Security';Id=4624} -MaxEvents 3 | Format-Table TimeCreated,Id -AutoSize", '\nTimeCreated           Id\n-----------           --\n30-11-2026 09:12:51 4624\n29-11-2026 18:40:07 4624\n29-11-2026 09:05:33 4624']],
   'ये लाइन, {Security log|सिक्योरिटी लॉग} से, {4624|छियालीस चौबीस}, यानी सफल लॉग इन, समय के साथ।', 'स्टेप 2 · 4624 = Login ✅', shell='ps', title='Administrator: Windows PowerShell', h=600, fs=22),
  card('🔢', 'Event IDs', ['4624 → सफल Login', '4625 → गलत Password ❌', '4740 → Account Lock'], 'याद रखिए। छियालीस चौबीस, सफल लॉग इन। छियालीस पच्चीस, गलत पासवर्ड। और सैंतालीस चालीस, अकाउंट लॉक।', 'स्टेप 3 · IDs याद रखो'),
  term([["Get-WinEvent -FilterHashtable @{LogName='Security';Id=4625} -MaxEvents 3 | Format-Table TimeCreated,Id -AutoSize", '\nTimeCreated           Id\n-----------           --\n29-11-2026 13:22:10 4625\n29-11-2026 13:21:58 4625\n29-11-2026 13:21:41 4625']],
   'और सीक्रेट! आई डी, {4625|छियालीस पच्चीस} कीजिए। दोपहर एक बजकर इक्कीस मिनट पर, तीन बार गलत पासवर्ड! जब आप, लंच पर थे।', '🤫 Secret · 4625 ❌', shell='ps', title='Administrator: Windows PowerShell', hl='4625', h=600, fs=22)],
 ('AUDIT', '{AUDIT|ऑडिट}'), 'ऑफ़िस वाले दोस्त', 'पुराना ख़तरनाक SMBv1 बंद करो')

# 61 · Disable SMBv1
reel(61, 'SMBv1 Band Karo', 'WannaCry वाला दरवाज़ा बंद',
 {'words': ['SMBv1', 'WannaCry वाला दरवाज़ा'], 'sub': 'बंद है या खुला? 🚪', 'screen': '🚪 DISABLED', 'icon': '🚪', 'emoji': '😱'},
 f'{W} · Admin PowerShell · बहुत पुराने NAS / Printer SMBv1 पर चल सकते हैं — पहले IT से पूछें · Restart ज़रूरी',
 hook('2017', 'WannaCry ने लाखों PCs Lock किए', 'पुराना दरवाज़ा अब भी खुला?', '🚪',
  'दो हज़ार सत्रह में, {WannaCry|वाना क्राई} रैनसमवेयर, एक पुराने दरवाज़े से, लाखों कंप्यूटर्स में घुसा। उस दरवाज़े का नाम, {SMBv1|एस एम बी वन}। [SHORT PAUSE] [CONFIDENT] आपके कंप्यूटर में, खुला तो नहीं?'),
 '🤫 Server Side भी जाँचो', [
  PSADMIN(),
  term([['Get-WindowsOptionalFeature -Online -FeatureName SMB1Protocol', '\nFeatureName : SMB1Protocol\nDisplayName : SMB 1.0/CIFS File Sharing Support\nState       : Enabled']],
   'लिखिए, {Get-WindowsOptionalFeature|गेट विंडोज़ ऑप्शनल फ़ीचर}, {SMB1Protocol|एस एम बी वन प्रोटोकॉल}। {State Enabled|स्टेट इनेबल्ड}? यानी, दरवाज़ा खुला है!', 'स्टेप 2 · Check 🔍', shell='ps', title='Administrator: Windows PowerShell', hl='Enabled', h=560, fs=23),
  term([['Disable-WindowsOptionalFeature -Online -FeatureName SMB1Protocol', '\nDo you want to restart the computer to complete this operation now?\n[Y] Yes  [N] No  [?] Help (default is "Y"): Y']],
   'बंद कीजिए, {Disable-WindowsOptionalFeature|डिसेबल विंडोज़ ऑप्शनल फ़ीचर}। फिर, रीस्टार्ट।', 'स्टेप 3 · Disable 🚪', shell='ps', title='Administrator: Windows PowerShell', h=560, fs=23),
  term([['Get-SmbServerConfiguration | Select-Object EnableSMB1Protocol,EnableSMB2Protocol', '\nEnableSMB1Protocol EnableSMB2Protocol\n------------------ ------------------\n             False               True']],
   'और सीक्रेट! {Get-SmbServerConfiguration|गेट एस एम बी सर्वर कॉन्फ़िगरेशन}। एस एम बी वन, {False|फ़ॉल्स}, और एस एम बी टू, {True|ट्रू}। यही सही, और सुरक्षित, हालत है।', '🤫 Secret · Final Check', shell='ps', title='Administrator: Windows PowerShell', hl='False', h=560, fs=22)],
 ('SMB', '{SMB|एस एम बी}'), 'आई टी वाले दोस्त', 'Antivirus से छुपा Virus? Offline Scan', music='tension')

# 62 · Defender Offline scan
reel(62, 'Chhupa Virus Offline Scan', 'Microsoft Defender Offline Scan',
 {'words': ['OFFLINE', 'छुपा हुआ Virus पकड़ो'], 'sub': 'Defender Offline Scan 🛡️', 'screen': '🛡️ ROOTKIT?', 'icon': '🛡️', 'emoji': '😨'},
 f'{W} · PC Restart होगा, लगभग 15 मिनट · पहले सारा काम Save करें',
 hook('ROOTKIT', 'कुछ Virus Windows में छुप जाते हैं', 'Windows के बाहर से Scan', '🛡️',
  'कुछ ख़तरनाक वायरस, जैसे {rootkit|रूटकिट}, विंडोज़ के अंदर, ख़ुद को छुपा लेते हैं। चालू विंडोज़ में, स्कैन उन्हें, पकड़ ही नहीं पाता। [SHORT PAUSE] [CONFIDENT] इलाज है, {offline scan|ऑफ़लाइन स्कैन}।'),
 '🤫 1 Command से Offline Scan', [
  win('Windows Security', [{'k': 'h', 't': 'Virus & threat protection › Scan options'}, {'t': 'Microsoft Defender Antivirus (offline scan)', 'k': 'radio', 'opts': ['Quick scan', 'Full scan', 'Custom scan', 'Microsoft Defender Antivirus (offline scan)'], 'v': 0, 'to': 3}, {'t': 'Scan now', 'k': 'btn', 'align': 'left'}],
   '{Windows Security|विंडोज़ सिक्योरिटी}, {Virus and threat protection|वायरस एंड थ्रेट प्रोटेक्शन}, {Scan options|स्कैन ऑप्शन्स}, और आख़िरी वाला, {offline scan|ऑफ़लाइन स्कैन}। फिर, {Scan now|स्कैन नाउ}।', 'स्टेप 1 · Offline चुनो 🛡️', icon='🛡️'),
  card('🔄', 'क्या होगा?', ['PC Restart होगा', 'Windows चालू होने से पहले Scan (~15 मिनट)', 'फिर Normal Windows'], 'कंप्यूटर रीस्टार्ट होगा, और विंडोज़ चालू होने से पहले ही, करीब पंद्रह मिनट, स्कैन चलेगा। फिर, सामान्य विंडोज़।', 'स्टेप 2 · Restart'),
  PSADMIN(),
  term([['Start-MpWDOScan', '']],
   'और सीक्रेट! एडमिन पावरशेल में, बस {Start-MpWDOScan|स्टार्ट, एम पी डब्ल्यू डी ओ स्कैन}। सीधा, ऑफ़लाइन स्कैन शुरू!', '🤫 Secret · Start-MpWDOScan', shell='ps', title='Administrator: Windows PowerShell', zoom='🛡️ Restarting for Offline Scan', h=460)],
 ('SCAN', '{SCAN|स्कैन}'), 'उस दोस्त', 'Download असली है या नकली? Hash')

# 63 · File hash
reel(63, 'Download Asli Ya Nakli', 'certutil -hashfile · SHA256',
 {'words': ['HASH', 'Download असली या नकली?'], 'sub': 'SHA256 मिलाओ 🔍', 'screen': '🔍 MATCH ✅', 'icon': '🔍', 'emoji': '🤔'},
 f'{W} · Hash हमेशा Official Website से मिलाएँ · एक भी अक्षर अलग = File बदली गई',
 hook('FAKE?', 'Software Download किया…', 'रास्ते में किसी ने बदला तो?', '🔍',
  'आपने कोई सॉफ़्टवेयर डाउनलोड किया। पर कैसे पता, रास्ते में, किसी ने उसमें, वायरस नहीं मिलाया? [SHORT PAUSE] [CONFIDENT] {hash|हैश} मिलाइए, फ़ाइल का फ़िंगरप्रिंट।'),
 '🤫 PowerShell वाला तरीका', [
  CMD(),
  term([['certutil -hashfile Downloads\\setup.exe SHA256', 'SHA256 hash of Downloads\\setup.exe:\n9f2b6c1a7e4d3c8b0a5f6e7d8c9b0a1f2e3d4c5b6a7f8e9d0c1b2a3f4e5d6c7b\nCertUtil: -hashfile command completed successfully.']],
   'लिखिए, {certutil -hashfile|सर्ट यूटिल, हैश फ़ाइल}, फ़ाइल का नाम, और {SHA256|शा दो सौ छप्पन}। ये लंबा कोड, फ़ाइल का फ़िंगरप्रिंट है।', 'स्टेप 2 · Hash निकालो 🔍', h=560, fs=22),
  card('✅', 'मिलाओ', ['Official Website पर लिखा SHA256', '= आपका Hash → File असली ✅', 'एक भी अक्षर अलग → Delete ❌'], 'अब, कंपनी की असली वेबसाइट पर लिखा हैश, इससे मिलाइए। एक जैसा, तो फ़ाइल असली। एक भी अक्षर अलग, तो तुरंत डिलीट।', 'स्टेप 3 · Match करो'),
  term([['Get-FileHash .\\Downloads\\setup.exe -Algorithm SHA256', '\nAlgorithm Hash                                                              Path\n--------- ----                                                              ----\nSHA256    9F2B6C1A7E4D3C8B0A5F6E7D8C9B0A1F2E3D4C5B6A7F8E9D0C1B2A3F4E5D6C7B  C:\\Users\\…']],
   'और सीक्रेट! पावरशेल में, {Get-FileHash|गेट फ़ाइल हैश}। वही हैश, साफ़ टेबल में।', '🤫 Secret · Get-FileHash', shell='ps', h=560, fs=20)],
 ('HASH', '{HASH|हैश}'), 'उस दोस्त', 'Folder को Lock करो, Encrypt')

# 64 · EFS encrypt
reel(64, 'Folder Encrypt Karo', 'cipher /e · EFS Encryption',
 {'words': ['ENCRYPT', 'Folder पर Digital ताला'], 'sub': 'cipher /e 🔐', 'screen': '🔐 ENCRYPTED', 'icon': '🔐', 'emoji': '🤫'},
 f'{W} Pro · EFS Certificate का Backup ज़रूर लें, वरना Windows Reinstall पर Files नहीं खुलेंगी',
 hook('LOCK', 'Shared PC पर Personal Files?', 'Folder Encrypt करो', '🔐',
  'घर, या ऑफ़िस का कंप्यूटर, कई लोग चलाते हैं, और आपकी पर्सनल फ़ाइलें, खुली पड़ी हैं? [SHORT PAUSE] [CONFIDENT] एक कमांड, और फ़ोल्डर, {encrypt|एन्क्रिप्ट}।'),
 '🤫 Encryption Key का Backup', [
  CMD(),
  term([['cipher /e "D:\\Personal"', ' Setting the directory D:\\Personal to encrypt new files [OK]\n\nEncrypting files in D:\\Personal\\\n\nBank_Statements.pdf     [OK]\nPassport_Scan.jpg       [OK]']],
   'लिखिए, {cipher /e|साइफ़र, स्लैश ई}, और फ़ोल्डर का पाथ। फ़ाइलें, ताले में! दूसरे यूज़र, इन्हें नहीं खोल पाएँगे।', 'स्टेप 2 · cipher /e 🔐', hl='[OK]', h=600, fs=23),
  card('🔒', 'Result', ['आपके Account से → सामान्य खुलेगी', 'दूसरे User से → "Access is denied"', 'File पर 🔒 निशान'], 'आपके अकाउंट से, फ़ाइलें, आराम से खुलेंगी। दूसरे यूज़र को, {Access is denied|एक्सेस इज़ डिनाइड}।', 'स्टेप 3 · Result'),
  term([['cipher /x "%USERPROFILE%\\Desktop\\EFS-Backup"', 'Your .PFX file has been created at C:\\Users\\Rahul\\Desktop\\EFS-Backup.PFX']],
   'और सीक्रेट! सबसे ज़रूरी, {cipher /x|साइफ़र, स्लैश एक्स}। आपकी {encryption key|एन्क्रिप्शन की} का बैकअप। इसके बिना, विंडोज़ दोबारा डालने पर, आपकी ही फ़ाइलें, नहीं खुलेंगी!', '🤫 Secret · Key Backup', hl='.PFX', h=520, fs=23)],
 ('LOCK', '{LOCK|लॉक}'), 'उस दोस्त', 'Delete की हुई Files हमेशा के लिए मिटाओ')

# 65 · Secure wipe free space
reel(65, 'Deleted Files Hamesha Ke Liye', 'cipher /w · Free Space Wipe',
 {'words': ['WIPE', 'Delete के बाद भी Recover?'], 'sub': 'cipher /w 🧽', 'screen': '🧽 WIPED', 'icon': '🧽', 'emoji': '😱'},
 f'{W} · Laptop बेचने से पहले · Wipe में समय लगता है (Drive के Size के हिसाब से) · HDD के लिए असरदार',
 hook('RECOVER', 'Laptop बेचा… Delete की Photos वापस?', 'Delete ≠ मिटाना', '🧽',
  'लैपटॉप बेचने से पहले, फ़ोटो डिलीट कीं? पर डिलीट की हुई फ़ाइलें, {recovery software|रिकवरी सॉफ़्टवेयर} से, वापस आ सकती हैं! [SHORT PAUSE] [CONFIDENT] खाली जगह को, हमेशा के लिए साफ़ कीजिए।'),
 '🤫 बेचने से पहले पूरा Reset', [
  ADMIN(),
  term([['cipher /w:D:\\', 'To remove as much data as possible, please close all other applications while\nrunning CIPHER /W.\nWriting 0x00\n.................................\nWriting 0xFF\n.................................\nWriting Random Numbers\n.................................']],
   'लिखिए, {cipher /w|साइफ़र, स्लैश डब्ल्यू}, और ड्राइव। ये, ख़ाली जगह पर, तीन बार लिखता है। पहले ज़ीरो, फिर एफ़ एफ़, फिर रैंडम। पुराना डेटा, हमेशा के लिए गया।', 'स्टेप 2 · cipher /w 🧽', h=640, fs=22),
  card('💡', 'ध्यान रहे', ['ये सिर्फ़ खाली जगह साफ़ करता है', 'आपकी मौजूदा Files सुरक्षित', 'बड़ी Drive पर घंटों लग सकते हैं'], 'ये सिर्फ़, ख़ाली जगह साफ़ करता है। आपकी मौजूदा फ़ाइलें, सुरक्षित रहेंगी। बड़ी ड्राइव पर, घंटों लग सकते हैं।', 'स्टेप 3 · समझो'),
  win('Settings', [{'k': 'h', 't': 'System › Recovery › Reset this PC'}, {'t': 'Remove everything', 'k': 'btn', 'align': 'left', 'color': '#e11d2e'}, {'t': 'Clean data?', 'sub': 'Remove files and clean the drive', 'k': 'toggle', 'v': False, 'to': True}],
   'और सीक्रेट! लैपटॉप बेच रहे हैं? {Reset this PC|रीसेट दिस पीसी}, {Remove everything|रिमूव एवरीथिंग}, और {Clean data|क्लीन डेटा} ऑन। पूरी ड्राइव, साफ़।', '🤫 Secret · बेचने से पहले', icon='⚙️')],
 ('WIPE', '{WIPE|वाइप}'), 'लैपटॉप बेचने वाले दोस्त', 'Active Directory: Server को DC बनाओ')
print('ok')
