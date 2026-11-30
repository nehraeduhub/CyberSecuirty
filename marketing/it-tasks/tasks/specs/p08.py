import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
SV = 'Windows Server 2019 / 2022 · Domain Admin · पहले Lab (VM) में Practice करें'
DC = lambda: start('{Server|सर्वर} पर, {PowerShell|पावरशेल} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin PowerShell', app='Windows PowerShell', query='powershell', uacApp='Windows PowerShell')
T_ = dict(shell='ps', title='Administrator: Windows PowerShell')
def ps(lines, vo, head, **k): return term(lines, vo, head, **{**T_, **k})
AD = '{Active Directory|एक्टिव डायरेक्टरी}'

# 66 · Install AD DS role
reel(66, 'Active Directory Install', 'AD DS Role 1 Command में',
 {'words': ['AD DS', 'Active Directory Install'], 'sub': 'IT Job की पहली सीढ़ी 🏢', 'screen': '🏢 AD DS ✅', 'icon': '🏢', 'emoji': '🤓'},
 SV,
 hook('AD', '100 PCs, 100 Passwords?', 'Active Directory सीखो', '🏢',
  'ऑफ़िस में सौ कंप्यूटर, और सबके, अलग अलग यूज़र, अलग पासवर्ड? [SHORT PAUSE] [CONFIDENT] बड़ी कंपनियाँ, ये सब, एक जगह से चलाती हैं। {Active Directory|एक्टिव डायरेक्टरी} से। आज, पहली सीढ़ी।'),
 '🤫 Install से पहले Check', [
  DC(),
  ps([['Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools', '\nSuccess Restart Needed Exit Code      Feature Result\n------- -------------- ---------      --------------\nTrue    No             Success        {Active Directory Domain Services, Group P...']],
   'लिखिए, {Install-WindowsFeature|इंस्टॉल विंडोज़ फ़ीचर}, {AD-Domain-Services|ए डी डोमेन सर्विसेज़}, और {IncludeManagementTools|इन्क्लूड मैनेजमेंट टूल्स}। {Success True|सक्सेस, ट्रू}!', 'स्टेप 2 · Role Install 🏢', hl='True', h=600, fs=22),
  card('🏢', 'अभी क्या हुआ?', ['सिर्फ़ Role Install हुआ', 'Server अभी Domain Controller नहीं है', 'अगला Task: Promote to DC'], 'अभी सिर्फ़, रोल इंस्टॉल हुआ है। सर्वर, अभी {Domain Controller|डोमेन कंट्रोलर} नहीं बना। वो, अगले टास्क में।', 'स्टेप 3 · समझो'),
  ps([['Get-WindowsFeature AD-Domain-Services', '\nDisplay Name                                    Name                Install State\n------------                                    ----                -------------\n[X] Active Directory Domain Services            AD-Domain-Services      Installed']],
   'और सीक्रेट! {Get-WindowsFeature|गेट विंडोज़ फ़ीचर}। कोई भी रोल, इंस्टॉल है या नहीं, {X|एक्स} का निशान बताएगा।', '🤫 Secret · Check', hl='Installed', h=520, fs=21)],
 ('AD', '{AD|ए डी}'), 'आई टी सीखने वाले दोस्त', 'Server को Domain Controller बनाओ')

# 67 · Promote DC
reel(67, 'Server Ko Domain Controller', 'Install-ADDSForest · नया Domain',
 {'words': ['DC', 'Server = Domain Controller'], 'sub': 'company.local 🏰', 'screen': '🏰 DC READY', 'icon': '🏰', 'emoji': '😎'},
 SV + ' · Static IP ज़रूरी · DSRM Password संभालकर रखें',
 hook('DC', 'Domain Controller कैसे बनता है?', 'Interview में Favourite सवाल', '🏰',
  'आई टी इंटरव्यू में, ये सवाल, बार बार आता है। {Domain Controller|डोमेन कंट्रोलर}, कैसे बनाते हैं? [SHORT PAUSE] [CONFIDENT] बस एक कमांड।'),
 '🤫 पहले Test, फिर Install', [
  DC(),
  ps([['Install-ADDSForest -DomainName "company.local" -InstallDns', 'SafeModeAdministratorPassword: ************\nConfirm SafeModeAdministratorPassword: ************\n\nThe target server will be configured as a domain controller and restarted\nwhen this operation is complete.\nDo you want to continue with this operation?\n[Y] Yes  [A] Yes to All  [N] No: Y']],
   'लिखिए, {Install-ADDSForest|इंस्टॉल ए डी डी एस फ़ॉरेस्ट}, डोमेन का नाम, जैसे {company.local|कंपनी डॉट लोकल}, और {InstallDns|इंस्टॉल डी एन एस}। फिर, {DSRM|डी एस आर एम} पासवर्ड। ये, इमरजेंसी में काम आता है।', 'स्टेप 2 · नया Forest 🌳', h=640, fs=22),
  card('🔄', 'Restart के बाद', ['Login: COMPANY\\Administrator', 'Server अब Domain Controller + DNS Server'], 'सर्वर रीस्टार्ट होगा। अब लॉग इन, {COMPANY Administrator|कंपनी, एडमिनिस्ट्रेटर} से। आपका सर्वर, अब डोमेन कंट्रोलर, और डी एन एस सर्वर भी है।', 'स्टेप 3 · Login बदला'),
  ps([['Test-ADDSForestInstallation -DomainName "company.local" -InstallDns', '\nMessage   : Operation completed successfully\nContext   : Test.VerifyDcPromoCore.DCPromo.General.77\nStatus    : Success']],
   'और सीक्रेट! असली इंस्टॉल से पहले, {Test-ADDSForestInstallation|टेस्ट ए डी डी एस फ़ॉरेस्ट इंस्टॉलेशन}। पहले से बता देगा, कोई गड़बड़ तो नहीं।', '🤫 Secret · पहले Test', hl='Success', h=560, fs=22)],
 ('DC', '{DC|डी सी}'), 'आई टी सीखने वाले दोस्त', 'Computer को Domain में जोड़ो')

# 68 · Join domain
reel(68, 'PC Ko Domain Me Jodo', 'Add-Computer · Domain Join',
 {'words': ['JOIN', 'PC को Domain में जोड़ो'], 'sub': 'Add-Computer 🔗', 'screen': '🔗 JOINED', 'icon': '🔗', 'emoji': '🤝'},
 'Windows 10/11 Pro · DNS में DC का IP होना ज़रूरी · Domain Admin Credentials',
 hook('JOIN', '"Domain could not be contacted"?', '90% बार वजह: DNS', '🔗',
  'कंप्यूटर को डोमेन में जोड़ा, और एरर, {domain could not be contacted|डोमेन कुड नॉट बी कॉन्टैक्टेड}? [SHORT PAUSE] [CONFIDENT] ज़्यादातर, वजह होती है, {DNS|डी एन एस}। सही तरीका देखिए।'),
 '🤫 Domain का भरोसा Check', [
  card('🧭', 'पहले DNS', ['Client PC का DNS = DC का IP', 'जैसे 192.168.1.10', 'Google DNS नहीं!'], 'सबसे पहले, क्लाइंट कंप्यूटर का डी एन एस, डोमेन कंट्रोलर का आई पी रखिए। गूगल वाला नहीं!', 'स्टेप 1 · DNS सही करो'),
  start('क्लाइंट पर, {PowerShell|पावरशेल} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 2 · Admin PowerShell', app='Windows PowerShell', query='powershell', uacApp='Windows PowerShell'),
  ps([['Add-Computer -DomainName company.local -Credential COMPANY\\Administrator -Restart', '\nWindows PowerShell credential request\nEnter your credentials.\nPassword for user COMPANY\\Administrator: ********']],
   'लिखिए, {Add-Computer|ऐड कंप्यूटर}, डोमेन का नाम, एडमिन का अकाउंट, और {Restart|रीस्टार्ट}। पासवर्ड डालते ही, कंप्यूटर, डोमेन में!', 'स्टेप 3 · Add-Computer 🔗', h=560, fs=22),
  ps([['Test-ComputerSecureChannel', 'True']],
   'और सीक्रेट! कभी एरर आए, {trust relationship failed|ट्रस्ट रिलेशनशिप फ़ेल्ड}? {Test-ComputerSecureChannel|टेस्ट कंप्यूटर सिक्योर चैनल}। ट्रू, यानी रिश्ता ठीक है। फ़ॉल्स हो, तो {Repair|रिपेयर} जोड़कर चलाइए।', '🤫 Secret · Trust Check', hl='True', h=460, fs=24)],
 ('JOIN', '{JOIN|जॉइन}'), 'आई टी वाले दोस्त', 'AD में नया User बनाओ')

# 69 · New AD user
reel(69, 'AD Me Naya User', 'New-ADUser + CSV से 100 Users',
 {'words': ['100 USERS', '1 Command में 100 Users'], 'sub': 'New-ADUser + CSV 👥', 'screen': '👥 100 CREATED', 'icon': '👥', 'emoji': '🤯'},
 SV + ' · CSV में Passwords Plain Text होते हैं — काम के बाद File मिटा दें',
 hook('100', 'नए 100 Employees आए', 'हाथ से 100 Users बनाओगे?', '👥',
  'कंपनी में, सौ नए लोग आए, और आपको, सौ यूज़र बनाने हैं? [SHORT PAUSE] [CONFIDENT] हाथ से नहीं! एक कमांड, और सौ यूज़र।'),
 '🤫 CSV से 100 Users', [
  run('dsa.msc', 'माउस से, एक यूज़र बनाना है? {Run|रन} में, {dsa.msc|डी एस ए डॉट एम एस सी}, यानी {Active Directory Users and Computers|एक्टिव डायरेक्टरी यूज़र्स एंड कंप्यूटर्स}।', head='स्टेप 1 · ADUC'),
  ps([['New-ADUser -Name "Ravi Kumar" -SamAccountName ravi -UserPrincipalName ravi@company.local -AccountPassword (Read-Host -AsSecureString "Password") -Enabled $true', 'Password: **********']],
   'पावरशेल में, {New-ADUser|न्यू ए डी यूज़र}। नाम, लॉग इन नाम, पासवर्ड, और {Enabled true|इनेबल्ड, ट्रू}। हो गया!', 'स्टेप 2 · New-ADUser 👤', h=520, fs=21),
  card('📄', 'users.csv', ['Name,Sam,Pass', 'Priya Sharma,priya,Welcome@2026', 'Amit Verma,amit,Welcome@2026'], 'अब, सौ लोगों की लिस्ट, एक {CSV|सी एस वी} फ़ाइल में बनाइए। नाम, लॉग इन, और पासवर्ड।', 'स्टेप 3 · CSV बनाओ'),
  ps([['Import-Csv C:\\users.csv | ForEach-Object { New-ADUser -Name $_.Name -SamAccountName $_.Sam -AccountPassword (ConvertTo-SecureString $_.Pass -AsPlainText -Force) -Enabled $true -ChangePasswordAtLogon $true }', '']],
   'और सीक्रेट! {Import-Csv|इम्पोर्ट सी एस वी}, और {ForEach-Object|फ़ॉर ईच ऑब्जेक्ट}। ये एक लाइन, लिस्ट के हर इंसान का, यूज़र बना देगी। और पहली बार लॉग इन पर, पासवर्ड बदलवाएगी।', '🤫 Secret · CSV Import', zoom='👥 100 Users Created', h=560, fs=21)],
 ('AD', '{AD|ए डी}'), 'आई टी वाले दोस्त', 'User Locked? Password Reset + Unlock')

# 70 · Reset + unlock
reel(70, 'AD Password Reset Unlock', 'Set-ADAccountPassword · Unlock',
 {'words': ['UNLOCK', 'Helpdesk का रोज़ का काम'], 'sub': 'Reset + Unlock 🔓', 'screen': '🔓 UNLOCKED', 'icon': '🔓', 'emoji': '😅'},
 SV + ' · User की पहचान पक्की करके ही Reset करें',
 hook('HELPDESK', '"Sir, मेरा Account Lock हो गया!"', 'Helpdesk का रोज़ का Call', '🔓',
  'हेल्पडेस्क पर, रोज़ का कॉल। सर, मेरा अकाउंट लॉक हो गया, पासवर्ड भूल गया! [SHORT PAUSE] [CONFIDENT] तीस सेकंड में, निपटाइए।'),
 '🤫 Login पर खुद बदलवाओ', [
  DC(),
  ps([['Unlock-ADAccount -Identity ravi', '']],
   'पहले, {Unlock-ADAccount|अनलॉक ए डी अकाउंट}, और यूज़र का नाम। ताला खुला!', 'स्टेप 2 · Unlock 🔓', zoom='🔓 ravi Unlocked', h=460),
  ps([['Set-ADAccountPassword -Identity ravi -Reset -NewPassword (Read-Host -AsSecureString "New password")', 'New password: **********']],
   'फिर, {Set-ADAccountPassword|सेट ए डी अकाउंट पासवर्ड}, {Reset|रीसेट}, और नया पासवर्ड। पासवर्ड, स्क्रीन पर दिखेगा नहीं।', 'स्टेप 3 · Reset 🔑', h=460, fs=22),
  ps([['Set-ADUser -Identity ravi -ChangePasswordAtLogon $true', '']],
   'और सीक्रेट! {ChangePasswordAtLogon true|चेंज पासवर्ड एट लॉग ऑन, ट्रू}। रवि, पहली बार लॉग इन करते ही, खुद नया पासवर्ड बनाएगा। तो आपको भी, उसका पासवर्ड, पता नहीं रहेगा।', '🤫 Secret · खुद बदलवाओ', zoom='🔑 Change at next logon', h=460, fs=24)],
 ('UNLOCK', '{UNLOCK|अनलॉक}'), 'हेल्पडेस्क वाले दोस्त', 'OU बनाओ, Users को Department में रखो')

# 71 · OU
reel(71, 'OU Banao Department Wise', 'New-ADOrganizationalUnit · Move',
 {'words': ['OU', 'Users को Department में रखो'], 'sub': 'Sales · HR · IT 🗂️', 'screen': '🗂️ OU=Sales', 'icon': '🗂️', 'emoji': '🧐'},
 SV + ' · नई OU "Protect from accidental deletion" के साथ बनती है',
 hook('OU', 'सारे Users एक ही Folder में?', 'Department-wise OU बनाओ', '🗂️',
  'सारे यूज़र्स, एक ही ढेर में? पॉलिसी लगाना, मुश्किल? [SHORT PAUSE] [CONFIDENT] {OU|ओ यू}, यानी, ऑर्गनाइज़ेशनल यूनिट बनाइए। सेल्स, एच आर, आई टी, सबका अलग।'),
 '🤫 सारे OU की List', [
  DC(),
  ps([['New-ADOrganizationalUnit -Name "Sales" -Path "DC=company,DC=local"', '']],
   'लिखिए, {New-ADOrganizationalUnit|न्यू ए डी ऑर्गनाइज़ेशनल यूनिट}, नाम, सेल्स, और {Path|पाथ}, यानी डोमेन।', 'स्टेप 2 · OU बनाओ 🗂️', zoom='🗂️ OU=Sales', h=460, fs=23),
  ps([['Get-ADUser ravi | Move-ADObject -TargetPath "OU=Sales,DC=company,DC=local"', '']],
   'अब, रवि को, सेल्स में भेजिए। {Get-ADUser|गेट ए डी यूज़र}, और {Move-ADObject|मूव ए डी ऑब्जेक्ट}।', 'स्टेप 3 · User Move ➡️', zoom='➡️ ravi → Sales', h=460, fs=22),
  ps([['Get-ADOrganizationalUnit -Filter * | Select-Object Name,DistinguishedName', '\nName               DistinguishedName\n----               -----------------\nDomain Controllers OU=Domain Controllers,DC=company,DC=local\nSales              OU=Sales,DC=company,DC=local\nHR                 OU=HR,DC=company,DC=local']],
   'और सीक्रेट! {Get-ADOrganizationalUnit Filter star|गेट ए डी ऑर्गनाइज़ेशनल यूनिट, फ़िल्टर स्टार}। पूरे डोमेन के, सारे ओ यू, एक लिस्ट में।', '🤫 Secret · सारे OU', h=600, fs=21)],
 ('OU', '{OU|ओ यू}'), 'आई टी वाले दोस्त', 'Group बनाओ, Permission एक बार में')

# 72 · Groups
reel(72, 'AD Group Banao', 'New-ADGroup · Add-ADGroupMember',
 {'words': ['GROUP', '50 लोगों को 1 बार में Access'], 'sub': 'Security Groups 👨‍👩‍👧‍👦', 'screen': '👥 Sales-Team', 'icon': '👥', 'emoji': '😎'},
 SV + ' · Permission हमेशा Group को दें, अकेले User को नहीं',
 hook('GROUP', '50 लोगों को Folder Access देना है', '50 बार नहीं, 1 Group', '👥',
  'सेल्स के पचास लोगों को, एक फ़ोल्डर का एक्सेस देना है? पचास बार परमिशन? [SHORT PAUSE] [CONFIDENT] नहीं! एक {group|ग्रुप} बनाइए, और परमिशन, ग्रुप को।'),
 '🤫 User किन Groups में है?', [
  DC(),
  ps([['New-ADGroup -Name "Sales-Team" -GroupScope Global -Path "OU=Sales,DC=company,DC=local"', '']],
   'लिखिए, {New-ADGroup|न्यू ए डी ग्रुप}, नाम, {GroupScope Global|ग्रुप स्कोप, ग्लोबल}, और सेल्स वाला ओ यू।', 'स्टेप 2 · Group बनाओ 👥', zoom='👥 Sales-Team', h=460, fs=22),
  ps([['Add-ADGroupMember -Identity "Sales-Team" -Members ravi,priya,amit', '']],
   'अब, {Add-ADGroupMember|ऐड ए डी ग्रुप मेंबर}, और नाम। एक साथ, कई लोग।', 'स्टेप 3 · Members जोड़ो ➕', zoom='➕ ravi, priya, amit', h=460, fs=23),
  ps([['Get-ADPrincipalGroupMembership ravi | Select-Object Name', '\nName\n----\nDomain Users\nSales-Team\nVPN-Users']],
   'और सीक्रेट! {Get-ADPrincipalGroupMembership|गेट ए डी प्रिंसिपल ग्रुप मेम्बरशिप}। रवि, किन किन ग्रुप्स में है, पूरी लिस्ट। एक्सेस की गड़बड़ी, यहीं पकड़ में आती है।', '🤫 Secret · किन Groups में?', hl='Sales-Team', h=560, fs=23)],
 ('GROUP', '{GROUP|ग्रुप}'), 'आई टी वाले दोस्त', 'कौन-कौन Lock है? 1 Command')

# 73 · Locked out users
reel(73, 'Kaun Kaun Locked Hai', 'Search-ADAccount -LockedOut',
 {'words': ['LOCKED', 'सारे Locked Users 1 बार में'], 'sub': 'Search-ADAccount 🔒', 'screen': '🔒 3 USERS', 'icon': '🔒', 'emoji': '😬'},
 SV + ' · बार-बार Lock हो तो पुराना Password किसी Device / Mapped Drive में सेव हो सकता है',
 hook('LOCKED', 'सोमवार सुबह 10 Lock Calls?', 'सबको एक बार में देखो', '🔒',
  'सोमवार सुबह, दस लोगों के, अकाउंट लॉक? [SHORT PAUSE] [CONFIDENT] एक एक करके मत ढूँढिए। एक कमांड, सारे लॉक्ड यूज़र्स।'),
 '🤫 सबको एक साथ Unlock', [
  DC(),
  ps([['Search-ADAccount -LockedOut | Select-Object Name,SamAccountName', '\nName          SamAccountName\n----          --------------\nRavi Kumar    ravi\nPriya Sharma  priya\nAmit Verma    amit']],
   'लिखिए, {Search-ADAccount -LockedOut|सर्च ए डी अकाउंट, लॉक्ड आउट}। अभी, जितने भी अकाउंट लॉक हैं, सब सामने।', 'स्टेप 2 · कौन Locked? 🔍', h=560, fs=23),
  card('🕵️', 'बार-बार Lock क्यों?', ['फ़ोन / Laptop में पुराना Password सेव', 'Mapped Drive / Outlook पुराने Password से'], 'कोई बार बार लॉक हो, तो ज़्यादातर, उसके फ़ोन, या किसी ऐप में, पुराना पासवर्ड सेव है।', 'स्टेप 3 · वजह'),
  ps([['Search-ADAccount -LockedOut | Unlock-ADAccount', '']],
   'और सीक्रेट! पाइप लगाइए, {Unlock-ADAccount|अनलॉक ए डी अकाउंट}। सारे लॉक्ड यूज़र्स, एक ही बार में, अनलॉक!', '🤫 Secret · सब Unlock', zoom='🔓 3 Users Unlocked', h=460, fs=24)],
 ('LOCKED', '{LOCKED|लॉक्ड}'), 'हेल्पडेस्क वाले दोस्त', 'पूरे Office में एक जैसा Wallpaper')

# 74 · GPO wallpaper
reel(74, 'Office Me Ek Jaisa Wallpaper', 'Group Policy · Desktop Wallpaper',
 {'words': ['GPO', 'पूरे Office में 1 Wallpaper'], 'sub': 'Group Policy Management 🖼️', 'screen': '🖼️ APPLIED', 'icon': '🖼️', 'emoji': '😍'},
 SV + ' · Wallpaper File ऐसे Share पर रखें जहाँ Users को Read access हो',
 hook('GPO', '200 PCs पर एक Wallpaper', 'एक-एक PC पर जाओगे?', '🖼️',
  'दो सौ कंप्यूटर्स पर, कंपनी का एक जैसा वॉलपेपर लगाना है? हर कंप्यूटर पर, जाएँगे? [SHORT PAUSE] [CONFIDENT] नहीं, एक {GPO|जी पी ओ}, और सब पर।'),
 '🤫 तुरंत लागू करो', [
  run('gpmc.msc', 'डोमेन कंट्रोलर पर, {Run|रन} में, {gpmc.msc|जी पी एम सी डॉट एम एस सी}।', head='स्टेप 1 · GPMC'),
  win('Group Policy Management', [{'k': 'h', 't': 'company.local › Sales'}, {'t': 'Create a GPO in this domain, and Link it here…', 'k': 'btn', 'align': 'left'}, {'t': 'Name', 'k': 'field', 'v': '', 'to': 'Company Wallpaper'}],
   'सेल्स वाले ओ यू पर, राइट क्लिक, {Create a GPO and Link it here|क्रिएट अ जी पी ओ, एंड लिंक इट हियर}। नाम दीजिए।', 'स्टेप 2 · GPO बनाओ 📜', icon='📜'),
  win('Group Policy Management Editor', [{'k': 'h', 't': 'User Configuration › Policies › Administrative Templates › Desktop › Desktop'}, {'t': 'Desktop Wallpaper', 'k': 'radio', 'opts': ['Not Configured', 'Enabled'], 'v': 0, 'to': 1}, {'t': 'Wallpaper Name', 'k': 'field', 'v': '', 'to': '\\\\DC01\\Share\\wall.jpg'}],
   'एडिट में, {User Configuration|यूज़र कॉन्फ़िगरेशन}, {Desktop|डेस्कटॉप}, और {Desktop Wallpaper|डेस्कटॉप वॉलपेपर}। इनेबल कीजिए, और वॉलपेपर का नेटवर्क पाथ डालिए।', 'स्टेप 3 · Wallpaper Path 🖼️', icon='📜'),
  term([['gpupdate /force', 'Updating policy...\n\nComputer Policy update has completed successfully.\nUser Policy update has completed successfully.']],
   'और सीक्रेट! क्लाइंट पर, {gpupdate /force|जी पी अपडेट, स्लैश फ़ोर्स}, और फिर लॉग ऑफ़, लॉग इन। वॉलपेपर, तुरंत लग जाएगा।', '🤫 Secret · gpupdate', hl='completed successfully', h=520)],
 ('GPO', '{GPO|जी पी ओ}'), 'आई टी वाले दोस्त', 'पूरी Company में USB Block')

# 75 · GPO removable storage
reel(75, 'Poori Company Me USB Block', 'GPO · Removable Storage Access',
 {'words': ['USB BLOCK', 'पूरी Company में 1 बार में'], 'sub': 'GPO · Deny all access 🚫', 'screen': '🚫 USB DENIED', 'icon': '💾', 'emoji': '😈'},
 SV + ' · Exceptions के लिए अलग OU / Group रखें · Task 1 का Domain-wide तरीका',
 hook('500 PCs', 'Task 1 में 1 PC पर USB बंद किया', 'अब 500 PCs पर एक साथ', '🚫',
  'टास्क एक में, एक कंप्यूटर पर, यू एस बी बंद किया था। [SHORT PAUSE] [CONFIDENT] अब, पूरी कंपनी के, पाँच सौ कंप्यूटर्स पर, एक साथ!'),
 '🤫 पढ़ सकें, Copy न कर सकें', [
  run('gpmc.msc', '{Run|रन} में, {gpmc.msc|जी पी एम सी डॉट एम एस सी}, और एक नया {GPO|जी पी ओ}, कंप्यूटर्स वाले ओ यू पर।', head='स्टेप 1 · नया GPO'),
  win('Group Policy Management Editor', [{'k': 'h', 't': 'Computer Configuration › Policies › Administrative Templates › System › Removable Storage Access'}, {'t': 'All Removable Storage classes: Deny all access', 'k': 'radio', 'opts': ['Not Configured', 'Enabled'], 'v': 0, 'to': 1}, {'t': 'OK', 'k': 'btn'}],
   '{Computer Configuration|कंप्यूटर कॉन्फ़िगरेशन}, {System|सिस्टम}, {Removable Storage Access|रिमूवेबल स्टोरेज एक्सेस}, और {All Removable Storage classes Deny all access|ऑल रिमूवेबल स्टोरेज क्लासेज़, डिनाय ऑल एक्सेस}, इनेबल।', 'स्टेप 2 · Deny all 🚫', icon='📜'),
  card('🚫', 'Result', ['Pen Drive लगाओ → "Access is denied"', 'Keyboard / Mouse चलते रहेंगे'], 'अब, पेन ड्राइव लगाते ही, {Access is denied|एक्सेस इज़ डिनाइड}। कीबोर्ड, माउस, सब चलेंगे।', 'स्टेप 3 · Result', bg='#fff1f2'),
  win('Group Policy Management Editor', [{'k': 'h', 't': 'Removable Storage Access'}, {'t': 'Removable Disks: Deny write access', 'k': 'radio', 'opts': ['Not Configured', 'Enabled'], 'v': 0, 'to': 1}],
   'और सीक्रेट! पूरा बंद नहीं करना? {Removable Disks Deny write access|रिमूवेबल डिस्क्स, डिनाय राइट एक्सेस}। पेन ड्राइव पढ़ सकेंगे, पर कंपनी का डेटा, उसमें कॉपी नहीं होगा!', '🤫 Secret · सिर्फ़ Write बंद', icon='📜')],
 ('USB', '{USB|यू एस बी}'), 'आई टी वाले दोस्त', 'सबके PC में अपने आप Z: Drive')

# 76 · GPO drive maps
reel(76, 'Sabke PC Me Auto Drive', 'GPO Preferences · Drive Maps',
 {'words': ['AUTO Z:', 'सबके PC में अपने आप Drive'], 'sub': 'GPO · Drive Maps 🗂️', 'screen': '🗂️ Z: MAPPED', 'icon': '🗂️', 'emoji': '🤩'},
 SV + ' · Users को उस Share पर Permission होनी चाहिए',
 hook('Z:', 'हर नए Employee को Drive Map करना?', 'GPO खुद करेगा', '🗂️',
  'हर नए कर्मचारी के कंप्यूटर पर, जाकर, ड्राइव मैप करते हैं? [SHORT PAUSE] [CONFIDENT] {GPO|जी पी ओ} से, लॉग इन करते ही, ड्राइव, अपने आप।'),
 '🤫 सिर्फ़ Sales वालों को', [
  run('gpmc.msc', '{Run|रन} में, {gpmc.msc|जी पी एम सी डॉट एम एस सी}, और नया {GPO|जी पी ओ}, यूज़र्स वाले ओ यू पर।', head='स्टेप 1 · नया GPO'),
  win('New Drive Properties', [{'k': 'h', 't': 'User Configuration › Preferences › Windows Settings › Drive Maps'}, {'t': 'Action', 'k': 'select', 'v': 'Update'}, {'t': 'Location', 'k': 'field', 'v': '', 'to': '\\\\FILESERVER\\Accounts'}, {'t': 'Reconnect', 'k': 'check', 'v': False, 'to': True}, {'t': 'Drive Letter', 'k': 'select', 'v': 'E', 'to': 'Z'}],
   '{User Configuration|यूज़र कॉन्फ़िगरेशन}, {Preferences|प्रेफ़रेंसेज़}, {Drive Maps|ड्राइव मैप्स}, {New Mapped Drive|न्यू मैप्ड ड्राइव}। एक्शन, {Update|अपडेट}, लोकेशन, सर्वर का शेयर, {Reconnect|रिकनेक्ट} पर टिक, और लेटर, ज़ेड।', 'स्टेप 2 · Drive Map 🗂️', icon='📜'),
  card('✅', 'Result', ['Login करते ही This PC में Z: Drive', 'हर नए User पर अपने आप'], 'अब, कोई भी लॉग इन करे, {This PC|दिस पीसी} में, ज़ेड ड्राइव, पहले से तैयार।', 'स्टेप 3 · Result'),
  win('New Drive Properties', [{'k': 'h', 't': 'Common › Item-level targeting › Targeting…'}, {'t': 'Security Group', 'k': 'field', 'v': '', 'to': 'COMPANY\\Sales-Team'}, {'t': 'OK', 'k': 'btn'}],
   'और सीक्रेट! {Common|कॉमन} टैब में, {Item-level targeting|आइटम लेवल टारगेटिंग}, और {Security Group|सिक्योरिटी ग्रुप}, सेल्स टीम। अब, ये ड्राइव, सिर्फ़ सेल्स वालों को मिलेगी!', '🤫 Secret · Targeting', icon='📜')],
 ('DRIVE', '{DRIVE|ड्राइव}'), 'आई टी वाले दोस्त', 'Policy लगी या नहीं? gpresult')

# 77 · gpupdate / gpresult
reel(77, 'Policy Lagi Ya Nahi', 'gpupdate /force · gpresult',
 {'words': ['GPRESULT', 'Policy लगी या नहीं?'], 'sub': 'gpresult /r · /h 🔍', 'screen': '🔍 APPLIED ✅', 'icon': '🔍', 'emoji': '🤔'},
 'Windows 10/11 + Domain · gpresult /h के लिए Admin CMD',
 hook('WHY?', 'GPO बनाया… पर लगा ही नहीं?', 'gpresult से पूछो', '🔍',
  'जी पी ओ बनाया, पर यूज़र के कंप्यूटर पर, लगा ही नहीं? [SHORT PAUSE] [CONFIDENT] अंदाज़ा मत लगाइए। {gpresult|जी पी रिज़ल्ट} से, पक्का पता कीजिए।'),
 '🤫 पूरी HTML Report', [
  start('यूज़र के कंप्यूटर पर, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin CMD'),
  term([['gpupdate /force', 'Updating policy...\n\nComputer Policy update has completed successfully.\nUser Policy update has completed successfully.']],
   'पहले, {gpupdate /force|जी पी अपडेट, स्लैश फ़ोर्स}। नई पॉलिसी, तुरंत खींचिए।', 'स्टेप 2 · gpupdate 🔄', hl='completed successfully', h=520),
  term([['gpresult /r', 'USER SETTINGS\n--------------\n    Applied Group Policy Objects\n    -----------------------------\n        Company Wallpaper\n        Default Domain Policy\n\n    The following GPOs were not applied because they were filtered out\n    -------------------------------------------------------------------\n        Map Z Drive\n            Filtering:  Denied (Security)']],
   'अब, {gpresult /r|जी पी रिज़ल्ट, स्लैश आर}। ऊपर, कौन सी पॉलिसी लगीं। नीचे, कौन सी नहीं लगी, और क्यों। यहाँ, {Denied Security|डिनाइड, सिक्योरिटी}, यानी परमिशन की गड़बड़।', 'स्टेप 3 · gpresult /r 🔍', hl='Denied (Security)', h=700, fs=21),
  term([['gpresult /h "%USERPROFILE%\\Desktop\\gp-report.html"', '']],
   'और सीक्रेट! {gpresult /h|जी पी रिज़ल्ट, स्लैश एच}। पूरी रिपोर्ट, एक सुंदर {HTML|एच टी एम एल} फ़ाइल में, डेस्कटॉप पर। हर सेटिंग, किस जी पी ओ से आई, सब कुछ।', '🤫 Secret · HTML Report', zoom='📄 gp-report.html', h=460)],
 ('GPO', '{GPO|जी पी ओ}'), 'आई टी वाले दोस्त', '90 दिन से बंद पड़े Computers ढूँढो')

# 78 · Inactive computers
reel(78, 'Purane Band Computers', 'Search-ADAccount -AccountInactive',
 {'words': ['90 DAYS', 'बंद पड़े Computers ढूँढो'], 'sub': 'AD की सफ़ाई 🧹', 'screen': '🧹 12 FOUND', 'icon': '🧹', 'emoji': '🧐'},
 SV + ' · Delete से पहले Disable करें और कुछ दिन रुकें · पहले -WhatIf से जाँचें',
 hook('GHOST', 'AD में 50 "भूत" Computers?', 'जो सालों से बंद हैं', '👻',
  'आपके {Active Directory|एक्टिव डायरेक्टरी} में, ऐसे कंप्यूटर्स हैं, जो सालों पहले कबाड़ में गए? ये, सुरक्षा के लिए ख़तरा हैं। [SHORT PAUSE] [CONFIDENT] चलिए, ढूँढते हैं।'),
 '🤫 पहले -WhatIf', [
  DC(),
  ps([['Search-ADAccount -AccountInactive -ComputersOnly -TimeSpan 90.00:00:00 | Select-Object Name,LastLogonDate', '\nName          LastLogonDate\n----          -------------\nOLD-PC-07     12-03-2026 10:15:02\nACCT-PC-02    04-01-2026 09:44:51\nTEST-VM-11    18-08-2025 16:20:33']],
   'लिखिए, {Search-ADAccount|सर्च ए डी अकाउंट}, {AccountInactive|अकाउंट इनएक्टिव}, {ComputersOnly|कंप्यूटर्स ओनली}, और नब्बे दिन। जो नब्बे दिन से, लॉग इन नहीं हुए, सब सामने।', 'स्टेप 2 · ढूँढो 🔍', h=600, fs=22),
  card('⚠️', 'सीधे Delete मत करो', ['पहले Disable करें', '30 दिन रुकें, कोई शिकायत न आए तो Delete'], 'सीधे डिलीट मत कीजिए। पहले, {disable|डिसेबल}, फिर तीस दिन रुकिए।', 'स्टेप 3 · सावधानी', bg='#fff7e3'),
  ps([['Search-ADAccount -AccountInactive -ComputersOnly -TimeSpan 90.00:00:00 | Disable-ADAccount -WhatIf', 'What if: Performing the operation "Set" on target "CN=OLD-PC-07,CN=Computers,DC=company,DC=local".\nWhat if: Performing the operation "Set" on target "CN=ACCT-PC-02,CN=Computers,DC=company,DC=local".']],
   'और सीक्रेट! {Disable-ADAccount|डिसेबल ए डी अकाउंट}, पर पहले, {WhatIf|व्हाट इफ़}। ये, असल में कुछ नहीं बदलेगा, सिर्फ़ बताएगा, क्या होगा। सही लगे, तो व्हाट इफ़ हटाइए।', '🤫 Secret · -WhatIf', h=600, fs=21)],
 ('CLEAN', '{CLEAN|क्लीन}'), 'आई टी वाले दोस्त', 'Printer को नाम से खोलो: DNS Record')

# 79 · DNS A record
reel(79, 'DNS Record Banao', 'Add-DnsServerResourceRecordA',
 {'words': ['DNS A', 'IP की जगह नाम से खोलो'], 'sub': 'printer01.company.local 🏷️', 'screen': '🏷️ printer01', 'icon': '🏷️', 'emoji': '😎'},
 SV + ' · DNS Server Role · Device का IP Static / DHCP Reserved हो',
 hook('NAME', '192.168.1.60 याद रखना मुश्किल?', 'नाम दो: printer01', '🏷️',
  'प्रिंटर का आई पी, {192.168.1.60|एक नौ दो, एक छह आठ, एक, साठ}, किसे याद रहता है? [SHORT PAUSE] [CONFIDENT] {DNS|डी एन एस} में नाम दीजिए, {printer01|प्रिंटर ज़ीरो वन}।'),
 '🤫 Reverse Record भी साथ', [
  DC(),
  ps([['Add-DnsServerResourceRecordA -Name "printer01" -ZoneName "company.local" -IPv4Address "192.168.1.60"', '']],
   'लिखिए, {Add-DnsServerResourceRecordA|ऐड डी एन एस सर्वर रिसोर्स रिकॉर्ड ए}, नाम, {zone|ज़ोन}, और आई पी।', 'स्टेप 2 · A Record ➕', zoom='🏷️ printer01 → 192.168.1.60', h=460, fs=21),
  term([['nslookup printer01', 'Server:  DC01.company.local\nAddress:  192.168.1.10\n\nName:    printer01.company.local\nAddress:  192.168.1.60']],
   'किसी भी कंप्यूटर से जाँचिए, {nslookup printer01|एन एस लुकअप, प्रिंटर ज़ीरो वन}। नाम से, आई पी मिल गया!', 'स्टेप 3 · Check ✅', hl='192.168.1.60', h=560),
  ps([['Add-DnsServerResourceRecordA -Name "nas01" -ZoneName "company.local" -IPv4Address "192.168.1.70" -CreatePtr', '']],
   'और सीक्रेट! आख़िर में, {CreatePtr|क्रिएट पी टी आर}। साथ में, उल्टा रिकॉर्ड भी बनेगा, यानी, आई पी से नाम भी पता चलेगा।', '🤫 Secret · -CreatePtr', zoom='🔁 PTR भी बना', h=460, fs=21)],
 ('DNS', '{DNS|डी एन एस}'), 'आई टी वाले दोस्त', 'DHCP Server: अपने आप IP बाँटो')

# 80 · DHCP scope
reel(80, 'DHCP Scope Banao', 'Add-DhcpServerv4Scope · Reservation',
 {'words': ['DHCP', 'अपने आप IP बाँटो'], 'sub': 'Scope + Reservation 🎟️', 'screen': '🎟️ .100 – .200', 'icon': '🎟️', 'emoji': '🤓'},
 SV + ' · DHCP Server Role · Domain में DHCP Authorize करें · Router का DHCP बंद रखें (दो DHCP = गड़बड़)',
 hook('DHCP', 'हर PC में हाथ से IP डालते हो?', 'DHCP Server बनाओ', '🎟️',
  'नया कंप्यूटर आया, और हर बार, हाथ से आई पी डालते हैं? [SHORT PAUSE] [CONFIDENT] {DHCP|डी एच सी पी} सर्वर, खुद बाँटेगा। दो कमांड में।'),
 '🤫 Printer का पक्का IP', [
  DC(),
  ps([['Add-DhcpServerv4Scope -Name "Office LAN" -StartRange 192.168.1.100 -EndRange 192.168.1.200 -SubnetMask 255.255.255.0 -State Active', '']],
   'लिखिए, {Add-DhcpServerv4Scope|ऐड डी एच सी पी सर्वर वी फ़ोर स्कोप}। नाम, और रेंज, एक सौ से, दो सौ तक। यानी, सौ आई पी, बाँटने के लिए तैयार।', 'स्टेप 2 · Scope 🎟️', zoom='🎟️ .100 → .200', h=460, fs=21),
  ps([['Set-DhcpServerv4OptionValue -ScopeId 192.168.1.0 -Router 192.168.1.1 -DnsServer 192.168.1.10', '']],
   'फिर, {Set-DhcpServerv4OptionValue|सेट डी एच सी पी सर्वर वी फ़ोर ऑप्शन वैल्यू}। गेटवे, यानी राउटर, और डी एन एस, यानी डोमेन कंट्रोलर।', 'स्टेप 3 · Gateway + DNS 🧭', h=460, fs=21),
  ps([['Add-DhcpServerv4Reservation -ScopeId 192.168.1.0 -IPAddress 192.168.1.150 -ClientId "A4-5E-60-12-34-56" -Name "HR-Printer"', '']],
   'और सीक्रेट! {Reservation|रिज़र्वेशन}। प्रिंटर के मैक एड्रेस को, हमेशा, एक ही आई पी मिलेगा। डी एच सी पी भी, और पक्का पता भी!', '🤫 Secret · Reservation', zoom='📌 HR-Printer = .150', h=460, fs=21)],
 ('DHCP', '{DHCP|डी एच सी पी}'), 'आई टी वाले दोस्त', 'Linux सीखो: पहला दिन')
print('ok')
