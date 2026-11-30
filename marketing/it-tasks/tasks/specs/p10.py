import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
SW = 'Cisco Catalyst (IOS) · Packet Tracer / GNS3 में Practice करें · Live Network पर Change Window में ही'
RT = 'Cisco ISR Router (IOS) · Packet Tracer / GNS3 में Practice करें · Live Network पर Change Window में ही'
def ios(lines, vo, head, host='SW-FLOOR1', **k): return term(lines, vo, head, **{'shell': 'cisco', 'title': f'{host} — PuTTY (Console)', **k})
CON = lambda dev='Switch': win('PuTTY Configuration', [{'k': 'h', 't': 'Session › Connection type: Serial'}, {'t': 'Serial line', 'k': 'field', 'v': '', 'to': 'COM3'}, {'t': 'Speed', 'k': 'field', 'v': '9600'}, {'t': 'Open', 'k': 'btn'}],
  f'{{Console cable|कंसोल केबल}} लगाइए, {{PuTTY|पुटी}} खोलिए, {{Serial|सीरियल}} चुनिए, {{COM port|कॉम पोर्ट}}, और स्पीड, {{9600|छियानवे सौ}}। फिर, {{Open|ओपन}}।', 'स्टेप 1 · Console Login 🔌', icon='🖥️')

# 96 · console & modes
reel(96, 'Cisco Switch Pehla Login', 'Console + IOS Modes: > # (config)#',
 {'words': ['CISCO', 'Switch का पहला Login'], 'sub': '> · # · (config)# 🔌', 'screen': '🔌 Switch#', 'icon': '🔌', 'emoji': '🤓'},
 SW,
 hook('CCNA', 'Network Engineer बनना है?', 'Cisco Switch से शुरू', '🔌',
  '{network engineer|नेटवर्क इंजीनियर} बनना है? तो पहला कदम, {Cisco switch|सिस्को स्विच} में, लॉग इन करना। [SHORT PAUSE] [CONFIDENT] और तीन {modes|मोड्स} समझना।'),
 '🤫 Config Mode से show', [
  CON(),
  ios([['', 'Switch>', ''], ['enable', '', 'Switch>'], ['configure terminal', 'Enter configuration commands, one per line.  End with CNTL/Z.', 'Switch#']],
   'तीन मोड। {greater than|ग्रेटर दैन}, यानी, सिर्फ़ देखो। {enable|इनेबल} लिखिए, अब {hash|हैश}, यानी एडमिन। और {configure terminal|कॉन्फ़िगर टर्मिनल}, यानी, बदलाव वाला मोड।', 'स्टेप 2 · 3 Modes 🪜', h=520, fs=24, host='Switch', endp='Switch(config)#'),
  card('🪜', 'याद रखो', ['Switch>  → User (सिर्फ़ देखना)', 'Switch#  → Privileged (Admin)', 'Switch(config)#  → Configuration'], 'याद रखिए। ग्रेटर दैन, यूज़र। हैश, एडमिन। और कॉन्फ़िग, बदलाव।', 'स्टेप 3 · समझो'),
  ios([['do show ip interface brief', 'Interface              IP-Address      OK? Method Status                Protocol\nVlan1                  unassigned      YES unset  administratively down down\nFastEthernet0/1        unassigned      YES unset  up                    up\nFastEthernet0/2        unassigned      YES unset  down                  down', 'Switch(config)#']],
   'और सीक्रेट! कॉन्फ़िग मोड में, {show|शो} नहीं चलता। आगे {do|डू} लगाइए, {do show ip interface brief|डू शो आई पी इंटरफ़ेस ब्रीफ़}। बाहर निकलने की ज़रूरत नहीं!', '🤫 Secret · do', h=560, fs=21, host='Switch', endp='Switch(config)#')],
 ('CISCO', '{CISCO|सिस्को}'), 'नेटवर्किंग सीखने वाले दोस्त', 'Switch पर नाम और Password')

# 97 · hostname / secret / banner
reel(97, 'Switch Ko Naam Aur Password', 'hostname · enable secret · banner',
 {'words': ['SECURE', 'Switch को नाम + Password'], 'sub': 'hostname · enable secret 🔐', 'screen': '🔐 SW-FLOOR1#', 'icon': '🔐', 'emoji': '😎'},
 SW,
 hook('NO PASS', 'आपके Switch पर Password ही नहीं?', 'कोई भी Cable लगाकर बदल दे', '🔐',
  'आपके स्विच पर, पासवर्ड ही नहीं है? कोई भी, केबल लगाकर, पूरा नेटवर्क बिगाड़ सकता है। [SHORT PAUSE] [CONFIDENT] पहले तीन काम, नाम, पासवर्ड, और चेतावनी।'),
 '🤫 सारे Passwords Encrypt', [
  CON(),
  ios([['hostname SW-FLOOR1', '', 'Switch(config)#'], ['enable secret Str0ng@2026', '', 'SW-FLOOR1(config)#'], ['banner motd # Authorized access only! #', '', 'SW-FLOOR1(config)#']],
   '{hostname|होस्टनेम}, यानी स्विच का नाम। {enable secret|इनेबल सीक्रेट}, यानी एडमिन मोड का पासवर्ड, एन्क्रिप्टेड। और {banner motd|बैनर एम ओ टी डी}, यानी, लॉग इन से पहले, चेतावनी।', 'स्टेप 2 · 3 Commands 🔐', h=520, fs=23, endp='SW-FLOOR1(config)#'),
  ios([['', 'Authorized access only!\n\nUser Access Verification\n\nSW-FLOOR1>enable\nPassword: ', '']],
   'अब, लॉग इन करते ही, चेतावनी दिखेगी, और इनेबल पर, पासवर्ड माँगेगा।', 'स्टेप 3 · Result ✅', hl='Authorized access only!', h=520, endp='SW-FLOOR1#'),
  ios([['service password-encryption', '', 'SW-FLOOR1(config)#'], ['do show running-config | include password', ' service password-encryption\n password 7 0822455D0A16', 'SW-FLOOR1(config)#']],
   'और सीक्रेट! {service password-encryption|सर्विस पासवर्ड एन्क्रिप्शन}। कॉन्फ़िग में लिखे, बाकी सारे पासवर्ड भी, अब सीधे नहीं दिखेंगे।', '🤫 Secret · Encrypt All', h=520, fs=23, endp='SW-FLOOR1(config)#')],
 ('SECURE', '{SECURE|सिक्योर}'), 'नेटवर्किंग सीखने वाले दोस्त', 'VLAN बनाओ: Sales और HR अलग')

# 98 · VLAN
reel(98, 'VLAN Banao Sales HR Alag', 'vlan · switchport access vlan',
 {'words': ['VLAN', '1 Switch, अलग-अलग Network'], 'sub': 'Sales ≠ HR 🧩', 'screen': '🧩 VLAN 10 · 20', 'icon': '🧩', 'emoji': '🤯'},
 SW,
 hook('VLAN', 'HR की Salary File Sales तक पहुँची?', 'एक Switch, अलग Network', '🧩',
  'एच आर, और सेल्स, एक ही स्विच पर? मतलब, एक ही नेटवर्क। सैलरी वाली फ़ाइलें, सब तक पहुँच सकती हैं! [SHORT PAUSE] [CONFIDENT] {VLAN|वी लैन} से, एक ही स्विच में, अलग अलग नेटवर्क।'),
 '🤫 कई VLAN एक Line में', [
  CON(),
  ios([['vlan 10', '', 'SW-FLOOR1(config)#'], ['name SALES', '', 'SW-FLOOR1(config-vlan)#'], ['interface range fa0/1 - 10', '', 'SW-FLOOR1(config-vlan)#'], ['switchport mode access', '', 'SW-FLOOR1(config-if-range)#'], ['switchport access vlan 10', '', 'SW-FLOOR1(config-if-range)#']],
   '{vlan 10|वी लैन दस}, नाम, सेल्स। फिर, {interface range|इंटरफ़ेस रेंज}, पोर्ट एक से दस। {access|एक्सेस} मोड, और {access vlan 10|एक्सेस वी लैन दस}।', 'स्टेप 2 · VLAN 10 = Sales 🧩', h=640, fs=23, endp='SW-FLOOR1(config-if-range)#'),
  ios([['do show vlan brief', 'VLAN Name                             Status    Ports\n---- -------------------------------- --------- -------------------------------\n1    default                          active    Fa0/11, Fa0/12, Fa0/13\n10   SALES                            active    Fa0/1, Fa0/2, Fa0/3, Fa0/4 …\n20   HR                               active    Fa0/14, Fa0/15', 'SW-FLOOR1(config-if-range)#']],
   'इसी तरह, बीस, एच आर। अब, {show vlan brief|शो वी लैन ब्रीफ़}। हर पोर्ट, अपने वी लैन में। सेल्स, और एच आर, अब, एक दूसरे से, अलग!', 'स्टेप 3 · Check ✅', hl='SALES', h=600, fs=21, endp='SW-FLOOR1(config-if-range)#'),
  ios([['vlan 30,40,50', '', 'SW-FLOOR1(config)#']],
   'और सीक्रेट! {vlan 30 comma 40 comma 50|वी लैन तीस, चालीस, पचास}। कई वी लैन, एक ही लाइन में।', '🤫 Secret · कई VLAN', zoom='🧩 VLAN 30 · 40 · 50', h=460, endp='SW-FLOOR1(config-vlan)#')],
 ('VLAN', '{VLAN|वी लैन}'), 'नेटवर्किंग सीखने वाले दोस्त', 'दो Switches के बीच Trunk')

# 99 · Trunk
reel(99, 'Trunk Port Do Switch', 'switchport mode trunk',
 {'words': ['TRUNK', 'दो Switches, सारे VLAN'], 'sub': 'mode trunk · allowed vlan 🛣️', 'screen': '🛣️ TRUNKING', 'icon': '🛣️', 'emoji': '😎'},
 SW,
 hook('TRUNK', 'दूसरी Floor पर भी Sales VLAN चाहिए?', 'Trunk = VLANs का Highway', '🛣️',
  'दूसरी मंज़िल के स्विच पर भी, सेल्स, और एच आर, वी लैन चाहिए? [SHORT PAUSE] [CONFIDENT] दोनों स्विच के बीच, {trunk|ट्रंक} बनाइए। सारे वी लैन का, हाईवे।'),
 '🤫 Native VLAN बदलो', [
  CON(),
  ios([['interface gi0/1', '', 'SW-FLOOR1(config)#'], ['switchport mode trunk', '', 'SW-FLOOR1(config-if)#'], ['switchport trunk allowed vlan 10,20', '', 'SW-FLOOR1(config-if)#']],
   'जो पोर्ट, दूसरे स्विच से जुड़ा है, {interface gi0/1|इंटरफ़ेस जी आई ज़ीरो स्लैश वन}। {mode trunk|मोड ट्रंक}, और सिर्फ़ ज़रूरी वी लैन, दस और बीस।', 'स्टेप 2 · Trunk 🛣️', h=520, fs=23, endp='SW-FLOOR1(config-if)#'),
  ios([['do show interfaces trunk', 'Port        Mode             Encapsulation  Status        Native vlan\nGi0/1       on               802.1q         trunking      1\n\nPort        Vlans allowed on trunk\nGi0/1       10,20', 'SW-FLOOR1(config-if)#']],
   'जाँचिए, {show interfaces trunk|शो इंटरफ़ेसेज़ ट्रंक}। {trunking|ट्रंकिंग}, और वी लैन, दस, बीस।', 'स्टेप 3 · Check ✅', hl='trunking', h=560, fs=21, endp='SW-FLOOR1(config-if)#'),
  ios([['switchport trunk native vlan 999', '', 'SW-FLOOR1(config-if)#']],
   'और सीक्रेट! {native vlan|नेटिव वी लैन}, डिफ़ॉल्ट, एक होता है, जिसका हैकर्स फ़ायदा उठा सकते हैं। इसे, एक बेकार वी लैन, जैसे नौ सौ निन्यानवे पर रखिए। दोनों तरफ़, एक जैसा।', '🤫 Secret · Native 999', zoom='🛡️ Native VLAN 999', h=460, endp='SW-FLOOR1(config-if)#')],
 ('TRUNK', '{TRUNK|ट्रंक}'), 'नेटवर्किंग वाले दोस्त', 'कौन सा PC, किस Port पर?')

# 100 · MAC table
reel(100, 'Kaun Sa PC Kis Port Par', 'show mac address-table',
 {'words': ['WHICH PORT?', 'कौन सा PC, किस Port पर?'], 'sub': 'mac address-table 🔍', 'screen': '🔍 Fa0/7', 'icon': '🔍', 'emoji': '🧐'},
 SW,
 hook('PORT?', '48 Cables, कौन सी किसकी?', 'MAC Table से पकड़ो', '🔍',
  'अड़तालीस केबल, और पता नहीं, कौन सी केबल, किस कंप्यूटर की? [SHORT PAUSE] [CONFIDENT] स्विच की, {MAC address table|मैक एड्रेस टेबल}, सब जानती है।'),
 '🤫 सीधा MAC से Port', [
  CON(),
  ios([['show interfaces status', 'Port      Name               Status       Vlan       Duplex  Speed Type\nFa0/1     Sales-PC1          connected    10         a-full  a-100 10/100BaseTX\nFa0/7                        connected    10         a-full  a-100 10/100BaseTX\nFa0/12                       notconnect   1            auto   auto 10/100BaseTX', 'SW-FLOOR1#']],
   'पहले, {show interfaces status|शो इंटरफ़ेसेज़ स्टेटस}। कौन से पोर्ट, {connected|कनेक्टेड} हैं, कौन से ख़ाली।', 'स्टेप 2 · Ports Status 📋', h=560, fs=21, endp='SW-FLOOR1#'),
  ios([['show mac address-table', '          Mac Address Table\n-------------------------------------------\nVlan    Mac Address       Type        Ports\n----    -----------       --------    -----\n  10    a45e.6012.3456    DYNAMIC     Fa0/7\n  10    54e1.ad98.7654    DYNAMIC     Fa0/1', 'SW-FLOOR1#']],
   'अब, {show mac address-table|शो मैक एड्रेस टेबल}। हर मैक एड्रेस, और उसका पोर्ट।', 'स्टेप 3 · MAC Table 🔍', h=600, fs=21, endp='SW-FLOOR1#'),
  ios([['show mac address-table address a45e.6012.3456', 'Vlan    Mac Address       Type        Ports\n----    -----------       --------    -----\n  10    a45e.6012.3456    DYNAMIC     Fa0/7', 'SW-FLOOR1#']],
   'और सीक्रेट! कंप्यूटर पर, {getmac|गेट मैक} से मैक निकालिए, और यहाँ, {address|एड्रेस} के साथ डालिए। सीधा जवाब, पोर्ट सात!', '🤫 Secret · सीधा Port', hl='Fa0/7', zoom='🎯 Port Fa0/7', h=520, fs=22, endp='SW-FLOOR1#')],
 ('PORT', '{PORT|पोर्ट}'), 'नेटवर्किंग वाले दोस्त', 'अनजान Laptop लगाया तो Port बंद')

# 101 · Port security
reel(101, 'Anjaan Laptop Port Band', 'switchport port-security',
 {'words': ['PORT SEC', 'अनजान Device = Port बंद'], 'sub': 'sticky MAC · shutdown 🚫', 'screen': '🚫 err-disabled', 'icon': '🚫', 'emoji': '😈'},
 SW,
 hook('INTRUDER', 'कोई Office में अपना Laptop लगा दे?', 'Port खुद बंद हो जाए', '🚫',
  'कोई बाहर वाला, ऑफ़िस के किसी पोर्ट में, अपना लैपटॉप लगा दे तो? [SHORT PAUSE] [CONFIDENT] {port security|पोर्ट सिक्योरिटी}। अनजान डिवाइस लगा, और पोर्ट, ख़ुद बंद।'),
 '🤫 बंद Port फिर से चालू', [
  CON(),
  ios([['interface fa0/5', '', 'SW-FLOOR1(config)#'], ['switchport mode access', '', 'SW-FLOOR1(config-if)#'], ['switchport port-security', '', 'SW-FLOOR1(config-if)#'], ['switchport port-security maximum 1', '', 'SW-FLOOR1(config-if)#'], ['switchport port-security mac-address sticky', '', 'SW-FLOOR1(config-if)#'], ['switchport port-security violation shutdown', '', 'SW-FLOOR1(config-if)#']],
   '{port-security|पोर्ट सिक्योरिटी} चालू। {maximum 1|मैक्सिमम वन}, यानी सिर्फ़ एक डिवाइस। {sticky|स्टिकी}, यानी, पहला डिवाइस याद रखो। और {violation shutdown|वायलेशन शटडाउन}।', 'स्टेप 2 · Port Security 🔐', h=680, fs=22, endp='SW-FLOOR1(config-if)#'),
  ios([['', '%PORT_SECURITY-2-PSECURE_VIOLATION: Security violation occurred, caused by MAC address 3c22.fb11.2233 on port FastEthernet0/5.\n%LINK-3-UPDOWN: Interface FastEthernet0/5, changed state to down', ''], ['show port-security interface fa0/5', 'Port Security              : Enabled\nPort Status                : Secure-shutdown\nViolation Mode             : Shutdown\nSecurity Violation Count   : 1', 'SW-FLOOR1#']],
   'अब कोई दूसरा लैपटॉप लगाए, तो, {security violation|सिक्योरिटी वायलेशन}, और पोर्ट, बंद!', 'स्टेप 3 · पकड़ा गया 🚨', hl='Secure-shutdown', h=640, fs=21, endp='SW-FLOOR1#'),
  ios([['interface fa0/5', '', 'SW-FLOOR1(config)#'], ['shutdown', '', 'SW-FLOOR1(config-if)#'], ['no shutdown', '%LINK-3-UPDOWN: Interface FastEthernet0/5, changed state to up', 'SW-FLOOR1(config-if)#']],
   'और सीक्रेट! गलती से बंद हुआ पोर्ट, खोलना है? अनजान डिवाइस हटाइए, फिर, {shutdown|शटडाउन}, और {no shutdown|नो शटडाउन}। पोर्ट, फिर से ज़िंदा।', '🤫 Secret · Port वापस', h=560, fs=22, endp='SW-FLOOR1(config-if)#')],
 ('SECURITY', '{SECURITY|सिक्योरिटी}'), 'नेटवर्किंग वाले दोस्त', 'Switch पर Telnet बंद, SSH चालू', music='tension')

# 102 · SSH on switch
reel(102, 'Switch Par SSH Chalu', 'crypto key · line vty · ssh',
 {'words': ['SSH', 'Telnet बंद, SSH चालू'], 'sub': 'Encrypted Remote Login 🔐', 'screen': '🔐 SSH v2', 'icon': '🔐', 'emoji': '😎'},
 SW + ' · SSH के लिए IOS में crypto (k9) image ज़रूरी',
 hook('TELNET', 'Telnet = Password खुले में', 'कोई भी पढ़ ले', '🔐',
  'स्विच पर, {Telnet|टेलनेट} से लॉग इन करते हैं? टेलनेट में, पासवर्ड, खुले में जाता है। नेटवर्क पर, कोई भी पढ़ ले! [SHORT PAUSE] [CONFIDENT] {SSH|एस एस एच} चालू कीजिए।'),
 '🤫 Telnet पूरी तरह बंद', [
  CON(),
  ios([['ip domain-name company.local', '', 'SW-FLOOR1(config)#'], ['crypto key generate rsa modulus 2048', 'The name for the keys will be: SW-FLOOR1.company.local\n% Generating 2048 bit RSA keys, keys will be non-exportable...[OK]', 'SW-FLOOR1(config)#'], ['username admin privilege 15 secret Adm1n@2026', '', 'SW-FLOOR1(config)#'], ['ip ssh version 2', '', 'SW-FLOOR1(config)#']],
   'डोमेन नाम, फिर, {crypto key generate rsa|क्रिप्टो की जनरेट, आर एस ए}, दो हज़ार अड़तालीस बिट। एक लोकल यूज़र, और {ssh version 2|एस एस एच वर्ज़न टू}।', 'स्टेप 2 · Keys + User 🔑', h=640, fs=22, endp='SW-FLOOR1(config)#'),
  ios([['line vty 0 4', '', 'SW-FLOOR1(config)#'], ['login local', '', 'SW-FLOOR1(config-line)#'], ['transport input ssh', '', 'SW-FLOOR1(config-line)#']],
   'अब, {line vty 0 4|लाइन वी टी वाई, ज़ीरो फ़ोर}, यानी रिमोट लाइनें। {login local|लॉग इन लोकल}, और {transport input ssh|ट्रांसपोर्ट इनपुट, एस एस एच}।', 'स्टेप 3 · vty Lines 🛂', h=520, fs=23, endp='SW-FLOOR1(config-line)#'),
  ios([['do show ip ssh', 'SSH Enabled - version 2.0\nAuthentication timeout: 120 secs; Authentication retries: 3', 'SW-FLOOR1(config-line)#']],
   'और सीक्रेट! {transport input ssh|ट्रांसपोर्ट इनपुट, एस एस एच} लिखने से, टेलनेट, अपने आप बंद हो गया। जाँचिए, {show ip ssh|शो आई पी एस एस एच}, वर्ज़न टू!', '🤫 Secret · Telnet Off', hl='SSH Enabled - version 2.0', h=460, fs=22, endp='SW-FLOOR1(config-line)#')],
 ('SSH', '{SSH|एस एस एच}'), 'नेटवर्किंग वाले दोस्त', 'Config Save नहीं किया? सब गया!')

# 103 · Save & backup
reel(103, 'Switch Config Save Backup', 'copy run start · TFTP Backup',
 {'words': ['SAVE!', 'Restart हुआ, Config गया?'], 'sub': 'copy run start 💾', 'screen': '💾 [OK]', 'icon': '💾', 'emoji': '😱'},
 SW + ' · TFTP Server (जैसे Tftpd64) Network पर चालू हो',
 hook('GONE', 'घंटों Config किया… बिजली गई', 'सब गायब! 😱', '💾',
  'घंटों मेहनत से, स्विच कॉन्फ़िगर किया, बिजली गई, और सब, ग़ायब! [SHORT PAUSE] [CONFIDENT] क्योंकि, आपने सेव ही नहीं किया।'),
 '🤫 सबसे छोटा Save', [
  CON(),
  ios([['copy running-config startup-config', 'Destination filename [startup-config]? \nBuilding configuration...\n[OK]', 'SW-FLOOR1#']],
   '{running config|रनिंग कॉन्फ़िग}, यानी अभी की मेमोरी, जो बिजली जाते ही मिट जाती है। {copy running-config startup-config|कॉपी रनिंग कॉन्फ़िग, स्टार्टअप कॉन्फ़िग}। अब, पक्का सेव।', 'स्टेप 2 · Save 💾', hl='[OK]', h=520, fs=23, endp='SW-FLOOR1#'),
  ios([['copy running-config tftp:', 'Address or name of remote host []? 192.168.1.10\nDestination filename [sw-floor1-confg]? \n!!\n3412 bytes copied in 0.512 secs (6664 bytes/sec)', 'SW-FLOOR1#']],
   'स्विच ही ख़राब हो जाए, तो? {copy running-config tftp|कॉपी रनिंग कॉन्फ़िग, टी एफ़ टी पी}। कॉन्फ़िग की कॉपी, आपके कंप्यूटर पर।', 'स्टेप 3 · TFTP Backup 🗄️', hl='bytes copied', h=560, fs=22, endp='SW-FLOOR1#'),
  ios([['wr', 'Building configuration...\n[OK]', 'SW-FLOOR1#']],
   'और सीक्रेट! इतना लंबा नहीं लिखना? बस, {wr|डब्ल्यू आर}, यानी {write memory|राइट मेमोरी}। वही काम, दो अक्षर में!', '🤫 Secret · wr', hl='[OK]', h=460, endp='SW-FLOOR1#')],
 ('SAVE', '{SAVE|सेव}'), 'नेटवर्किंग वाले दोस्त', 'PC जल्दी Network से जुड़े: PortFast')

# 104 · PortFast + BPDU guard
reel(104, 'PortFast BPDU Guard', 'PC 30 सेकंड इंतज़ार क्यों?',
 {'words': ['PORTFAST', '30 सेकंड का इंतज़ार ख़त्म'], 'sub': 'PortFast + BPDU Guard ⚡', 'screen': '⚡ FORWARDING', 'icon': '⚡', 'emoji': '🤩'},
 SW + ' · PortFast सिर्फ़ PC/Printer वाले Access Ports पर, Switch-to-Switch पर कभी नहीं',
 hook('30 SEC', 'Cable लगाई… 30 सेकंड Network नहीं?', 'PortFast चालू करो', '⚡',
  'केबल लगाई, और तीस सेकंड तक, नेटवर्क नहीं? कई बार, कंप्यूटर को, आई पी ही नहीं मिलता! [SHORT PAUSE] [CONFIDENT] वजह है, {spanning tree|स्पैनिंग ट्री}। इलाज है, {PortFast|पोर्ट फ़ास्ट}।'),
 '🤫 एक बार में पूरे Switch पर', [
  CON(),
  ios([['interface range fa0/1 - 24', '', 'SW-FLOOR1(config)#'], ['spanning-tree portfast', '%Warning: portfast should only be enabled on ports connected to a single\n host. Connecting hubs, concentrators, switches, bridges, etc... to this\n interface  when portfast is enabled, can cause temporary bridging loops.', 'SW-FLOOR1(config-if-range)#']],
   'कंप्यूटर्स वाले पोर्ट्स पर, {spanning-tree portfast|स्पैनिंग ट्री, पोर्ट फ़ास्ट}। देखिए, स्विच खुद चेतावनी देता है, सिर्फ़ कंप्यूटर वाले पोर्ट पर।', 'स्टेप 2 · PortFast ⚡', h=600, fs=21, endp='SW-FLOOR1(config-if-range)#'),
  ios([['spanning-tree bpduguard enable', '', 'SW-FLOOR1(config-if-range)#']],
   'साथ में, {bpduguard|बी पी डी यू गार्ड}। कोई, इन पोर्ट्स पर, दूसरा स्विच लगाए, तो पोर्ट, तुरंत बंद। लूप से, नेटवर्क बचेगा।', 'स्टेप 3 · BPDU Guard 🛡️', zoom='🛡️ bpduguard enabled', h=460, endp='SW-FLOOR1(config-if-range)#'),
  ios([['spanning-tree portfast default', '', 'SW-FLOOR1(config)#'], ['spanning-tree portfast bpduguard default', '', 'SW-FLOOR1(config)#']],
   'और सीक्रेट! ग्लोबल मोड में, {default|डिफ़ॉल्ट}। सारे एक्सेस पोर्ट्स पर, पोर्ट फ़ास्ट, और बी पी डी यू गार्ड, एक साथ।', '🤫 Secret · default', h=520, fs=23, endp='SW-FLOOR1(config)#')],
 ('FAST', '{FAST|फ़ास्ट}'), 'नेटवर्किंग वाले दोस्त', 'हर Port पर नाम लिखो')

# 105 · description / unused ports
reel(105, 'Har Port Par Naam Likho', 'description · shutdown · notconnect',
 {'words': ['LABEL', 'हर Port का नाम'], 'sub': 'description · unused ports 🏷️', 'screen': '🏷️ HR-Printer', 'icon': '🏷️', 'emoji': '😌'},
 SW,
 hook('LABEL', '6 महीने बाद: ये Port किसका था?', 'आज ही नाम लिखो', '🏷️',
  'छह महीने बाद, कोई पूछे, पोर्ट बारह पर, क्या जुड़ा है? और आपको, याद ही नहीं? [SHORT PAUSE] [CONFIDENT] हर पोर्ट पर, नाम लिखिए। और ख़ाली पोर्ट, बंद कीजिए।'),
 '🤫 ख़ाली Ports एक झटके में', [
  CON(),
  ios([['interface fa0/12', '', 'SW-FLOOR1(config)#'], ['description HR-Printer', '', 'SW-FLOOR1(config-if)#'], ['do show interfaces description', 'Interface   Status         Protocol Description\nFa0/1       up             up       Sales-PC1\nFa0/12      up             up       HR-Printer\nFa0/20      down           down', 'SW-FLOOR1(config-if)#']],
   '{description HR-Printer|डिस्क्रिप्शन, एच आर प्रिंटर}। अब, {show interfaces description|शो इंटरफ़ेसेज़ डिस्क्रिप्शन} में, हर पोर्ट का नाम।', 'स्टेप 2 · नाम लिखो 🏷️', h=600, fs=22, endp='SW-FLOOR1(config-if)#'),
  ios([['interface range fa0/20 - 24', '', 'SW-FLOOR1(config)#'], ['description UNUSED', '', 'SW-FLOOR1(config-if-range)#'], ['shutdown', '', 'SW-FLOOR1(config-if-range)#']],
   'ख़ाली पोर्ट्स पर, {UNUSED|अनयूज़्ड} लिखिए, और {shutdown|शटडाउन}। कोई, चुपके से केबल लगाए, तो भी, कुछ नहीं होगा।', 'स्टेप 3 · ख़ाली = बंद 🔒', h=520, fs=23, endp='SW-FLOOR1(config-if-range)#'),
  ios([['show interfaces status | include notconnect', 'Fa0/13                       notconnect   1            auto   auto 10/100BaseTX\nFa0/16                       notconnect   1            auto   auto 10/100BaseTX', 'SW-FLOOR1#']],
   'और सीक्रेट! {include notconnect|इन्क्लूड, नॉट कनेक्ट}। सारे ख़ाली पोर्ट्स की लिस्ट, एक झटके में।', '🤫 Secret · notconnect', h=520, fs=21, endp='SW-FLOOR1#')],
 ('LABEL', '{LABEL|लेबल}'), 'नेटवर्किंग वाले दोस्त', 'Router: पहला IP Address')

# ---------------------------------------------------------------- Routers
def rtr(lines, vo, head, **k): return ios(lines, vo, head, host='R1', **k)

# 106 · Router interface IP
reel(106, 'Router Interface IP', 'ip address · no shutdown',
 {'words': ['ROUTER', 'पहला IP Address'], 'sub': 'ip address · no shutdown 🌐', 'screen': '🌐 up / up', 'icon': '🌐', 'emoji': '🤓'},
 RT,
 hook('DOWN', 'Router पर IP डाला… फिर भी Down?', 'एक Command भूल गए', '🌐',
  'राउटर के पोर्ट पर, आई पी डाला, फिर भी, {down|डाउन}? [SHORT PAUSE] [CONFIDENT] नए लोग, अक्सर, एक कमांड भूल जाते हैं। {no shutdown|नो शटडाउन}।'),
 '🤫 WAN पर DHCP से IP', [
  CON('Router'),
  rtr([['interface gi0/0', '', 'R1(config)#'], ['ip address 192.168.1.1 255.255.255.0', '', 'R1(config-if)#'], ['no shutdown', '%LINK-5-CHANGED: Interface GigabitEthernet0/0, changed state to up', 'R1(config-if)#']],
   '{interface gi0/0|इंटरफ़ेस जी आई ज़ीरो स्लैश ज़ीरो}, आई पी, और {subnet mask|सबनेट मास्क}। फिर, सबसे ज़रूरी, {no shutdown|नो शटडाउन}। राउटर के पोर्ट, शुरू में, बंद रहते हैं।', 'स्टेप 2 · IP + no shut 🌐', hl='changed state to up', h=560, fs=22, endp='R1(config-if)#'),
  rtr([['do show ip interface brief', 'Interface              IP-Address      OK? Method Status                Protocol\nGigabitEthernet0/0     192.168.1.1     YES manual up                    up\nGigabitEthernet0/1     unassigned      YES unset  administratively down down', 'R1(config-if)#']],
   'जाँचिए, {show ip interface brief|शो आई पी इंटरफ़ेस ब्रीफ़}। {up up|अप, अप}, यानी सब ठीक। {administratively down|एडमिनिस्ट्रेटिवली डाउन}, यानी, नो शटडाउन भूल गए।', 'स्टेप 3 · up/up ✅', hl='manual up', h=560, fs=21, endp='R1(config-if)#'),
  rtr([['interface gi0/1', '', 'R1(config)#'], ['ip address dhcp', '', 'R1(config-if)#'], ['no shutdown', '%DHCP-6-ADDRESS_ASSIGN: Interface GigabitEthernet0/1 assigned DHCP address 203.0.113.25', 'R1(config-if)#']],
   'और सीक्रेट! इंटरनेट वाला पोर्ट, यानी {WAN|वैन}, उस पर, {ip address dhcp|आई पी एड्रेस, डी एच सी पी}। आई पी, इंटरनेट कंपनी से, अपने आप।', '🤫 Secret · WAN DHCP', hl='assigned DHCP address', h=560, fs=22, endp='R1(config-if)#')],
 ('ROUTER', '{ROUTER|राउटर}'), 'नेटवर्किंग सीखने वाले दोस्त', 'Static Route: रास्ता बताओ')

# 107 · Static route
reel(107, 'Static Route Raasta Batao', 'ip route · Default route · Backup',
 {'words': ['ROUTE', 'Router को रास्ता बताओ'], 'sub': 'ip route · 0.0.0.0 🛣️', 'screen': '🛣️ S* 0.0.0.0/0', 'icon': '🛣️', 'emoji': '🤓'},
 RT,
 hook('NO ROUTE', 'Branch Office से Server नहीं मिल रहा?', 'Router को रास्ता नहीं पता', '🛣️',
  'ब्रांच ऑफ़िस से, हेड ऑफ़िस का सर्वर, नहीं मिल रहा? राउटर को, रास्ता ही नहीं पता। [SHORT PAUSE] [CONFIDENT] {static route|स्टैटिक रूट} से, रास्ता बताइए।'),
 '🤫 Backup Internet Route', [
  CON('Router'),
  rtr([['ip route 10.10.0.0 255.255.0.0 192.168.1.254', '', 'R1(config)#'], ['ip route 0.0.0.0 0.0.0.0 203.0.113.1', '', 'R1(config)#']],
   '{ip route|आई पी रूट}, मंज़िल का नेटवर्क, मास्क, और अगला राउटर। और {0.0.0.0|शून्य, शून्य, शून्य, शून्य}, यानी {default route|डिफ़ॉल्ट रूट}, बाकी पूरी दुनिया, इंटरनेट की तरफ़।', 'स्टेप 2 · ip route 🛣️', h=520, fs=23, endp='R1(config)#'),
  rtr([['do show ip route static', 'Gateway of last resort is 203.0.113.1 to network 0.0.0.0\n\nS*    0.0.0.0/0 [1/0] via 203.0.113.1\n      10.0.0.0/16 is subnetted, 1 subnets\nS        10.10.0.0 [1/0] via 192.168.1.254', 'R1(config)#']],
   'जाँचिए, {show ip route static|शो आई पी रूट, स्टैटिक}। {S|एस}, यानी स्टैटिक, और {S star|एस स्टार}, यानी डिफ़ॉल्ट।', 'स्टेप 3 · Check ✅', hl='Gateway of last resort', h=560, fs=21, endp='R1(config)#'),
  rtr([['ip route 0.0.0.0 0.0.0.0 198.51.100.1 10', '', 'R1(config)#']],
   'और सीक्रेट! दूसरा इंटरनेट कनेक्शन है? उसी रूट के आख़िर में, दस लिखिए। ये, {floating route|फ़्लोटिंग रूट} है। पहला इंटरनेट गया, तो ये, अपने आप, चालू।', '🤫 Secret · Floating Route', zoom='🛟 Backup ISP (AD 10)', h=460, endp='R1(config)#')],
 ('ROUTE', '{ROUTE|रूट}'), 'नेटवर्किंग सीखने वाले दोस्त', 'Router खुद IP बाँटे: DHCP')

# 108 · DHCP on router
reel(108, 'Router Par DHCP', 'ip dhcp pool · excluded-address',
 {'words': ['DHCP', 'Router खुद IP बाँटे'], 'sub': 'ip dhcp pool 🎟️', 'screen': '🎟️ BINDINGS', 'icon': '🎟️', 'emoji': '😎'},
 RT,
 hook('DHCP', 'छोटा Office, Server नहीं', 'Router ही DHCP बनेगा', '🎟️',
  'छोटा ऑफ़िस, अलग सर्वर नहीं? [SHORT PAUSE] [CONFIDENT] {Cisco router|सिस्को राउटर} ही, {DHCP|डी एच सी पी} सर्वर बन जाएगा, और सबको, आई पी बाँटेगा।'),
 '🤫 Central DHCP से जोड़ो', [
  CON('Router'),
  rtr([['ip dhcp excluded-address 192.168.1.1 192.168.1.20', '', 'R1(config)#'], ['ip dhcp pool LAN', '', 'R1(config)#'], ['network 192.168.1.0 255.255.255.0', '', 'R1(dhcp-config)#'], ['default-router 192.168.1.1', '', 'R1(dhcp-config)#'], ['dns-server 1.1.1.1 8.8.8.8', '', 'R1(dhcp-config)#']],
   'पहले, {excluded-address|एक्सक्लूडेड एड्रेस}, यानी एक से बीस तक, प्रिंटर, सर्वर्स के लिए, अलग रखो। फिर, {dhcp pool|डी एच सी पी पूल}, नेटवर्क, गेटवे, और डी एन एस।', 'स्टेप 2 · Pool 🎟️', h=640, fs=22, endp='R1(dhcp-config)#'),
  rtr([['do show ip dhcp binding', 'IP address       Client-ID/Hardware address  Lease expiration        Type\n192.168.1.21     01a4.5e60.1234.56           Dec 01 2026 10:12 AM    Automatic\n192.168.1.22     0154.e1ad.9876.54           Dec 01 2026 10:14 AM    Automatic', 'R1(dhcp-config)#']],
   'जाँचिए, {show ip dhcp binding|शो आई पी डी एच सी पी बाइंडिंग}। किसे, कौन सा आई पी मिला। इक्कीस से शुरू!', 'स्टेप 3 · Bindings ✅', hl='192.168.1.21', h=560, fs=21, endp='R1(dhcp-config)#'),
  rtr([['interface gi0/1', '', 'R1(config)#'], ['ip helper-address 10.10.1.10', '', 'R1(config-if)#']],
   'और सीक्रेट! बड़ी कंपनी, जहाँ डी एच सी पी, हेड ऑफ़िस के सर्वर पर है? ब्रांच राउटर पर, {ip helper-address|आई पी हेल्पर एड्रेस}। कंप्यूटर्स की आई पी की माँग, सीधे, उस सर्वर तक।', '🤫 Secret · helper-address', h=460, endp='R1(config-if)#')],
 ('DHCP', '{DHCP|डी एच सी पी}'), 'नेटवर्किंग वाले दोस्त', '1 Public IP, 100 PCs: NAT')

# 109 · NAT overload
reel(109, 'NAT 1 IP 100 PC', 'ip nat inside/outside · overload',
 {'words': ['NAT', '1 Public IP, 100 PCs'], 'sub': 'PAT · overload 🔁', 'screen': '🔁 TRANSLATIONS', 'icon': '🔁', 'emoji': '🤯'},
 RT,
 hook('1 → 100', 'ISP ने 1 IP दिया, PCs 100', 'सब Internet कैसे चलाएँ?', '🔁',
  'इंटरनेट कंपनी ने, एक {public IP|पब्लिक आई पी} दिया, और ऑफ़िस में, सौ कंप्यूटर। सब, इंटरनेट कैसे चलाएँगे? [SHORT PAUSE] [CONFIDENT] {NAT|नैट} का जादू।'),
 '🤫 Port Forward भी', [
  CON('Router'),
  rtr([['interface gi0/0', '', 'R1(config)#'], ['ip nat inside', '', 'R1(config-if)#'], ['interface gi0/1', '', 'R1(config-if)#'], ['ip nat outside', '', 'R1(config-if)#']],
   'पहले, अंदर वाला पोर्ट, {ip nat inside|आई पी नैट इनसाइड}, और इंटरनेट वाला, {ip nat outside|आई पी नैट आउटसाइड}।', 'स्टेप 2 · inside / outside 🚪', h=560, fs=23, endp='R1(config-if)#'),
  rtr([['access-list 1 permit 192.168.1.0 0.0.0.255', '', 'R1(config)#'], ['ip nat inside source list 1 interface gi0/1 overload', '', 'R1(config)#'], ['do show ip nat translations', 'Pro Inside global        Inside local         Outside local      Outside global\ntcp 203.0.113.25:1024  192.168.1.21:51522   93.184.215.14:443  93.184.215.14:443\ntcp 203.0.113.25:1025  192.168.1.22:51601   142.250.183.46:443 142.250.183.46:443', 'R1(config)#']],
   'फिर, {access-list|ऐक्सेस लिस्ट}, कौन से कंप्यूटर। और {overload|ओवरलोड}, यानी, सब, एक ही आई पी से, अलग अलग पोर्ट नंबर के साथ। देखिए, एक आई पी, कई कंप्यूटर!', 'स्टेप 3 · overload 🔁', h=640, fs=20, endp='R1(config)#'),
  rtr([['ip nat inside source static tcp 192.168.1.50 80 interface gi0/1 80', '', 'R1(config)#']],
   'और सीक्रेट! बाहर से, अंदर के वेब सर्वर तक पहुँचना है? {static|स्टैटिक} नैट, यानी {port forwarding|पोर्ट फ़ॉरवर्डिंग}। पब्लिक आई पी का पोर्ट अस्सी, सीधा, उस सर्वर पर।', '🤫 Secret · Port Forward', zoom='🔀 :80 → 192.168.1.50', h=460, fs=23, endp='R1(config)#')],
 ('NAT', '{NAT|नैट}'), 'नेटवर्किंग वाले दोस्त', 'अलग VLANs आपस में बात कैसे करें?')

# 110 · Router on a stick
reel(110, 'VLAN Aapas Me Baat', 'Router on a Stick · Sub-interfaces',
 {'words': ['INTER-VLAN', 'Sales ↔ HR बात कैसे?'], 'sub': 'Router on a Stick 🍭', 'screen': '🍭 gi0/0.10', 'icon': '🍭', 'emoji': '🤓'},
 RT + ' · Switch का Port Trunk होना चाहिए (Task 99)',
 hook('ROAS', 'VLAN बनाए… अब बात ही नहीं होती?', 'Router on a Stick', '🍭',
  'वी लैन बनाकर, सेल्स और एच आर, अलग कर दिए। पर अब, प्रिंटर, एक वी लैन में है, और लोग, दूसरे में! [SHORT PAUSE] [CONFIDENT] बात कैसे हो? {Router on a stick|राउटर ऑन अ स्टिक}।'),
 '🤫 Layer 3 Switch से', [
  CON('Router'),
  rtr([['interface gi0/0.10', '', 'R1(config)#'], ['encapsulation dot1Q 10', '', 'R1(config-subif)#'], ['ip address 192.168.10.1 255.255.255.0', '', 'R1(config-subif)#'], ['interface gi0/0.20', '', 'R1(config-subif)#'], ['encapsulation dot1Q 20', '', 'R1(config-subif)#'], ['ip address 192.168.20.1 255.255.255.0', '', 'R1(config-subif)#']],
   'एक ही पोर्ट के, दो टुकड़े, यानी {sub-interface|सब इंटरफ़ेस}। {gi0/0.10|जी आई ज़ीरो स्लैश ज़ीरो, डॉट दस}, {encapsulation dot1Q 10|एनकैप्सुलेशन, डॉट वन क्यू, दस}, और उस वी लैन का गेटवे आई पी। बीस के लिए भी, वैसे ही।', 'स्टेप 2 · Sub-interfaces 🍭', h=680, fs=22, endp='R1(config-subif)#'),
  card('✅', 'Result', ['Sales PC gateway = 192.168.10.1', 'HR PC gateway = 192.168.20.1', 'ping 192.168.20.5 → Reply ✅'], 'अब, सेल्स के कंप्यूटर का गेटवे, दस डॉट एक, और एच आर का, बीस डॉट एक। सेल्स से, एच आर का प्रिंटर, पिंग हो गया!', 'स्टेप 3 · Result'),
  ios([['ip routing', '', 'L3-SW(config)#'], ['interface vlan 10', '', 'L3-SW(config)#'], ['ip address 192.168.10.1 255.255.255.0', '', 'L3-SW(config-if)#']],
   'और सीक्रेट! {Layer 3 switch|लेयर थ्री स्विच} है? तो राउटर की ज़रूरत नहीं। {ip routing|आई पी रूटिंग}, और {interface vlan 10|इंटरफ़ेस वी लैन दस}। ज़्यादा तेज़!', '🤫 Secret · L3 Switch (SVI)', h=520, fs=23, host='L3-SW', endp='L3-SW(config-if)#')],
 ('VLAN', '{VLAN|वी लैन}'), 'नेटवर्किंग वाले दोस्त', 'एक PC का Internet Router से बंद: ACL')

# 111 · ACL
reel(111, 'ACL Ek PC Block', 'access-list · ip access-group',
 {'words': ['ACL', 'Router से 1 PC Block'], 'sub': 'access-list 110 🚫', 'screen': '🚫 DENY', 'icon': '🚫', 'emoji': '😏'},
 RT + ' · ACL के आख़िर में छुपा "deny any" होता है — permit any ज़रूर जोड़ें',
 hook('ACL', 'एक PC से गड़बड़ी हो रही है', 'Router पर ही रोक दो', '🚫',
  'नेटवर्क का एक कंप्यूटर, वायरस फैला रहा है, या गड़बड़ कर रहा है? [SHORT PAUSE] [CONFIDENT] राउटर पर ही, {ACL|ए सी एल} से, रोक दीजिए।'),
 '🤫 कितना Traffic रुका?', [
  CON('Router'),
  rtr([['access-list 110 deny ip host 192.168.1.66 any', '', 'R1(config)#'], ['access-list 110 permit ip any any', '', 'R1(config)#']],
   '{access-list 110 deny|ऐक्सेस लिस्ट एक सौ दस, डिनाय}, उस एक कंप्यूटर का आई पी। और फिर, सबसे ज़रूरी, {permit ip any any|परमिट आई पी, एनी एनी}। वरना, बाकी सब भी, बंद हो जाएँगे!', 'स्टेप 2 · deny + permit ⚠️', h=520, fs=23, endp='R1(config)#'),
  rtr([['interface gi0/0', '', 'R1(config)#'], ['ip access-group 110 in', '', 'R1(config-if)#']],
   'अब, अंदर वाले पोर्ट पर, {ip access-group 110 in|आई पी ऐक्सेस ग्रुप, एक सौ दस, इन}। लागू!', 'स्टेप 3 · Apply 🚫', zoom='🚫 192.168.1.66 Blocked', h=460, endp='R1(config-if)#'),
  rtr([['do show access-lists 110', 'Extended IP access list 110\n    10 deny ip host 192.168.1.66 any (1284 matches)\n    20 permit ip any any (95211 matches)', 'R1(config-if)#']],
   'और सीक्रेट! {show access-lists|शो ऐक्सेस लिस्ट्स}। हर लाइन ने, कितने पैकेट पकड़े, {matches|मैचेज़} में। यहाँ, बारह सौ चौरासी पैकेट, रोके गए!', '🤫 Secret · matches', hl='1284 matches', h=520, fs=22, endp='R1(config-if)#')],
 ('ACL', '{ACL|ए सी एल}'), 'नेटवर्किंग वाले दोस्त', 'Routers खुद रास्ते सीखें: OSPF')

# 112 · OSPF
reel(112, 'OSPF Basics', 'router ospf · network · area 0',
 {'words': ['OSPF', 'Routers खुद रास्ते सीखें'], 'sub': 'area 0 · neighbors 🤝', 'screen': '🤝 FULL', 'icon': '🤝', 'emoji': '🤓'},
 RT,
 hook('OSPF', '20 Routers, 200 Static Routes?', 'OSPF खुद सीख लेगा', '🤝',
  'बीस राउटर्स, और हर एक पर, हाथ से, सैकड़ों रूट? [SHORT PAUSE] [CONFIDENT] {OSPF|ओ एस पी एफ़}। राउटर्स, आपस में बात करके, रास्ते, खुद सीख लेते हैं।'),
 '🤫 LAN पर Hello बंद', [
  CON('Router'),
  rtr([['router ospf 1', '', 'R1(config)#'], ['network 192.168.1.0 0.0.0.255 area 0', '', 'R1(config-router)#'], ['network 10.0.0.0 0.0.0.3 area 0', '', 'R1(config-router)#']],
   '{router ospf 1|राउटर ओ एस पी एफ़ वन}। फिर, हर जुड़ा नेटवर्क, {wildcard mask|वाइल्डकार्ड मास्क} के साथ, और {area 0|एरिया ज़ीरो}। दूसरे राउटर पर भी, ऐसे ही।', 'स्टेप 2 · router ospf 🤝', h=560, fs=23, endp='R1(config-router)#'),
  rtr([['do show ip ospf neighbor', 'Neighbor ID     Pri   State           Dead Time   Address         Interface\n2.2.2.2           1   FULL/DR         00:00:35    10.0.0.2        GigabitEthernet0/1', 'R1(config-router)#'], ['do show ip route ospf', 'O     172.16.0.0/24 [110/2] via 10.0.0.2, 00:01:12, GigabitEthernet0/1', 'R1(config-router)#']],
   '{show ip ospf neighbor|शो आई पी ओ एस पी एफ़ नेबर}। {FULL|फ़ुल}, यानी दोस्ती पक्की। और रूटिंग टेबल में, {O|ओ}, यानी, ओ एस पी एफ़ से सीखा हुआ रास्ता!', 'स्टेप 3 · FULL ✅', hl='FULL/DR', h=600, fs=21, endp='R1(config-router)#'),
  rtr([['passive-interface gi0/0', '', 'R1(config-router)#']],
   'और सीक्रेट! कंप्यूटर्स वाले पोर्ट पर, {passive-interface|पैसिव इंटरफ़ेस}। वहाँ, ओ एस पी एफ़ के संदेश, नहीं जाएँगे। सुरक्षित भी, और साफ़ भी।', '🤫 Secret · passive-interface', zoom='🔇 gi0/0 passive', h=460, endp='R1(config-router)#')],
 ('OSPF', '{OSPF|ओ एस पी एफ़}'), 'नेटवर्किंग वाले दोस्त', 'Router Troubleshooting: show ip route')

# 113 · Routing troubleshooting
reel(113, 'Router Troubleshooting', 'show ip route · extended ping',
 {'words': ['TROUBLESHOOT', 'Router पर गड़बड़ कहाँ?'], 'sub': 'show ip route 🔍', 'screen': '🔍 C · S · O', 'icon': '🔍', 'emoji': '🧐'},
 RT,
 hook('WHERE?', 'Router से Internet ठीक, PCs से नहीं?', 'असली Test करो', '🔍',
  'राउटर से, इंटरनेट पिंग हो रहा है, पर कंप्यूटर्स से नहीं? [SHORT PAUSE] [CONFIDENT] रूटिंग टेबल पढ़िए, और असली टेस्ट कीजिए।'),
 '🤫 LAN से Ping करो', [
  CON('Router'),
  rtr([['show ip route', 'Codes: C - connected, S - static, O - OSPF, L - local\n\nGateway of last resort is 203.0.113.1 to network 0.0.0.0\n\nS*    0.0.0.0/0 [1/0] via 203.0.113.1\nC        192.168.1.0/24 is directly connected, GigabitEthernet0/0\nO        172.16.0.0/24 [110/2] via 10.0.0.2', 'R1#']],
   '{show ip route|शो आई पी रूट}। {C|सी}, सीधे जुड़े। {S|एस}, स्टैटिक। {O|ओ}, ओ एस पी एफ़। और {gateway of last resort|गेटवे ऑफ़ लास्ट रिज़ॉर्ट}, यानी, डिफ़ॉल्ट रास्ता। ये नहीं, तो इंटरनेट नहीं!', 'स्टेप 2 · Codes पढ़ो 📖', h=640, fs=20, endp='R1#'),
  rtr([['show ip route 8.8.8.8', 'Routing entry for 0.0.0.0/0, supernet\n  Known via "static", distance 1, metric 0, candidate default path\n  Routing Descriptor Blocks:\n  * 203.0.113.1', 'R1#']],
   'किसी एक आई पी का रास्ता, {show ip route 8.8.8.8|शो आई पी रूट, आठ आठ आठ आठ}। कौन सा रूट, इस्तेमाल होगा, सीधा जवाब।', 'स्टेप 3 · एक IP का रास्ता', h=520, fs=21, endp='R1#'),
  rtr([['ping 8.8.8.8 source gi0/0', 'Type escape sequence to abort.\nSending 5, 100-byte ICMP Echos to 8.8.8.8, timeout is 2 seconds:\nPacket sent with a source address of 192.168.1.1\n.....\nSuccess rate is 0 percent (0/5)', 'R1#']],
   'और सीक्रेट! {ping source gi0/0|पिंग, सोर्स, जी आई ज़ीरो स्लैश ज़ीरो}। अब, पिंग, लैन के आई पी से जाएगा, बिल्कुल कंप्यूटर्स की तरह। फेल? तो गड़बड़ी, {NAT|नैट} में है!', '🤫 Secret · source ping', hl='Success rate is 0 percent', h=560, fs=21, endp='R1#')],
 ('ROUTER', '{ROUTER|राउटर}'), 'नेटवर्किंग वाले दोस्त', 'FortiGate Firewall: पहला Login')
print('ok')
