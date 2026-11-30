import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
FG = 'FortiGate (FortiOS 7.x) · Menu के नाम Version के हिसाब से थोड़े बदल सकते हैं · Lab / Change Window में Practice करें'
URL = 'https://192.168.1.99'
def fgw(title, rows, vo, head, **k): return win(title, rows, vo, head, **{'icon': '🛡️', 'url': URL, 'side': ['Dashboard', 'Network', 'Policy & Objects', 'Security Profiles', 'VPN', 'User & Authentication', 'Log & Report'], 'sideBg': '#1b2a3a', **k})
def cli(lines, vo, head, **k): return term(lines, vo, head, **{'shell': 'forti', 'title': 'FortiGate — CLI Console', **k})

# 114 · First login + interface
reel(114, 'FortiGate Pehla Login', 'Default IP · Interface Setup',
 {'words': ['FORTIGATE', 'Firewall का पहला Login'], 'sub': 'UTM सीखो 🛡️', 'screen': '🛡️ FortiOS', 'icon': '🛡️', 'emoji': '🤓'},
 FG + ' · Default Admin Password पहले Login पर ही बदलें',
 hook('UTM', 'Office का Security Guard', 'FortiGate सीखना शुरू', '🛡️',
  'बड़े ऑफ़िस का, इंटरनेट वाला सिक्योरिटी गार्ड, यानी {UTM firewall|यू टी एम फ़ायरवॉल}। सबसे ज़्यादा इस्तेमाल होने वाला, {FortiGate|फ़ोर्टी गेट}। [SHORT PAUSE] [CONFIDENT] आज, पहला लॉग इन।'),
 '🤫 Device की पूरी Kundli', [
  browser('लैपटॉप को Port से जोड़ो', 'लैपटॉप को, फ़ोर्टी गेट के, अंदर वाले पोर्ट से जोड़िए, और ब्राउज़र में, डिफ़ॉल्ट आई पी खोलिए, {192.168.1.99|एक नौ दो, एक छह आठ, एक, निन्यानवे}।', mode='ok', url='https://192.168.1.99', tab='FortiGate', site='FortiGate · Login', okText='admin / (नया Password)'),
  fgw('FortiGate', [{'k': 'h', 't': 'Network › Interfaces › port1 (LAN)'}, {'t': 'IP/Netmask', 'k': 'field', 'v': '192.168.1.99/24', 'to': '192.168.10.1/24'}, {'t': 'HTTPS', 'k': 'check', 'v': True}, {'t': 'SSH', 'k': 'check', 'v': False, 'to': True}, {'t': 'OK', 'k': 'btn'}],
   'पहले लॉग इन पर, पासवर्ड बदलिए। फिर, {Network|नेटवर्क}, {Interfaces|इंटरफ़ेसेज़}, लैन पोर्ट का आई पी, अपने नेटवर्क का कीजिए, और ज़रूरी {access|एक्सेस}, जैसे {HTTPS|एच टी टी पी एस}, और {SSH|एस एस एच}।', 'स्टेप 2 · LAN IP सेट 🌐', sideSel=1),
  cli([['config system interface', '', 'FortiGate # '], ['edit port1', '', 'FortiGate (interface) # '], ['set ip 192.168.10.1 255.255.255.0', '', 'FortiGate (port1) # '], ['set allowaccess ping https ssh', '', 'FortiGate (port1) # '], ['end', '', 'FortiGate (port1) # ']],
   'यही काम, {CLI|सी एल आई} से। {config system interface|कॉन्फ़िग सिस्टम इंटरफ़ेस}, {edit port1|एडिट पोर्ट वन}, आई पी, और {allowaccess|अलाउ एक्सेस}।', 'स्टेप 3 · CLI ⌨️', h=600, fs=23, endp='FortiGate # '),
  cli([['get system status', 'Version: FortiGate-60F v7.2.8,build1639,240313 (GA.M)\nSerial-Number: FGT60FTK2109XXXX\nHostname: FGT-OFFICE\nOperation Mode: NAT\nSystem time: Mon Nov 30 10:22:41 2026']],
   'और सीक्रेट! {get system status|गेट सिस्टम स्टेटस}। मॉडल, {firmware version|फ़र्मवेयर वर्ज़न}, सीरियल नंबर, सब, एक कमांड में।', '🤫 Secret · get system status', hl='v7.2.8', h=560, fs=22)],
 ('FORTI', '{FORTI|फ़ोर्टी}'), 'नेटवर्किंग वाले दोस्त', 'LAN से Internet: पहली Firewall Policy')

# 115 · Firewall policy
reel(115, 'Pehli Firewall Policy', 'LAN → WAN · Policy + NAT',
 {'words': ['POLICY', 'LAN से Internet चालू'], 'sub': 'Firewall Policy + NAT 🧱', 'screen': '🧱 ACCEPT', 'icon': '🧱', 'emoji': '😃'},
 FG,
 hook('NO NET', 'FortiGate लगाया… Internet बंद!', 'क्योंकि Policy नहीं है', '🧱',
  'फ़ोर्टी गेट लगाया, और पूरे ऑफ़िस का इंटरनेट, बंद! [SHORT PAUSE] [CONFIDENT] फ़ायरवॉल का नियम है, जब तक {policy|पॉलिसी} नहीं, तब तक कुछ नहीं जाएगा।'),
 '🤫 Live Packet देखो', [
  fgw('FortiGate', [{'k': 'h', 't': 'Policy & Objects › Firewall Policy › Create New'}, {'t': 'Name', 'k': 'field', 'v': '', 'to': 'LAN-to-Internet'}, {'t': 'Incoming / Outgoing', 'k': 'select', 'v': 'port1 → wan1'}, {'t': 'Source / Destination', 'k': 'select', 'v': 'all → all'}, {'t': 'Action', 'k': 'select', 'v': 'DENY', 'to': 'ACCEPT'}, {'t': 'NAT', 'k': 'toggle', 'v': False, 'to': True}],
   '{Policy and Objects|पॉलिसी एंड ऑब्जेक्ट्स}, {Firewall Policy|फ़ायरवॉल पॉलिसी}, {Create New|क्रिएट न्यू}। नाम, आने वाला लैन, जाने वाला वैन, {Action Accept|एक्शन, एक्सेप्ट}, और {NAT|नैट} ऑन।', 'स्टेप 1 · Policy बनाओ 🧱', sideSel=2),
  card('✅', 'Result', ['सबका Internet चालू', 'Log & Report → Forward Traffic में हर Connection'], 'सबका इंटरनेट चालू! और {Forward Traffic|फ़ॉरवर्ड ट्रैफ़िक} लॉग में, हर कनेक्शन का हिसाब।', 'स्टेप 2 · Result'),
  cli([['config firewall policy', '', 'FortiGate # '], ['edit 0', '', 'FortiGate (policy) # '], ['set name "LAN-to-Internet"', '', 'FortiGate (0) # '], ['set srcintf "port1"', '', 'FortiGate (0) # '], ['set dstintf "wan1"', '', 'FortiGate (0) # '], ['set srcaddr "all"', '', 'FortiGate (0) # '], ['set dstaddr "all"', '', 'FortiGate (0) # '], ['set action accept', '', 'FortiGate (0) # '], ['set schedule "always"', '', 'FortiGate (0) # '], ['set service "ALL"', '', 'FortiGate (0) # '], ['set nat enable', '', 'FortiGate (0) # '], ['end', '', 'FortiGate (0) # ']],
   'यही पॉलिसी, सी एल आई से। एक एक लाइन, वही सेटिंग्स।', 'स्टेप 3 · CLI ⌨️', h=720, fs=21, endp='FortiGate # '),
  cli([["diagnose sniffer packet wan1 'icmp and host 8.8.8.8' 4", 'interfaces=[wan1]\nfilters=[icmp and host 8.8.8.8]\n2.114521 wan1 out 203.0.113.25 -> 8.8.8.8: icmp: echo request\n2.126402 wan1 in 8.8.8.8 -> 203.0.113.25: icmp: echo reply']],
   'और सीक्रेट! {diagnose sniffer packet|डायग्नोज़ स्निफ़र पैकेट}। फ़ायरवॉल से गुज़रता, हर पैकेट, लाइव! {echo reply|इको रिप्लाई} आया, यानी, रास्ता खुला है।', '🤫 Secret · Sniffer', hl='echo reply', h=560, fs=21)],
 ('POLICY', '{POLICY|पॉलिसी}'), 'नेटवर्किंग वाले दोस्त', 'Office में Social Media Block')

# 116 · Web filter
reel(116, 'Office Me Social Media Block', 'Web Filter · FortiGuard Category',
 {'words': ['WEB FILTER', 'Office में Social Media बंद'], 'sub': 'FortiGuard Categories 🚫', 'screen': '🚫 BLOCKED', 'icon': '🌐', 'emoji': '😏'},
 FG + ' · Web Filter के लिए FortiGuard License · HTTPS के लिए SSL Inspection (certificate-inspection) Profile',
 hook('BLOCK', 'Staff दिन भर Reels देखता है?', 'Category से पूरा Block', '🚫',
  'ऑफ़िस में, स्टाफ़, दिन भर, सोशल मीडिया पर? एक एक साइट ब्लॉक करना, नामुमकिन। [SHORT PAUSE] [CONFIDENT] फ़ोर्टी गेट में, पूरी {category|कैटेगरी}, एक क्लिक में ब्लॉक।'),
 '🤫 एक Specific Site', [
  fgw('FortiGate', [{'k': 'h', 't': 'Security Profiles › Web Filter › FortiGuard Category Based Filter'}, {'t': 'Social Networking', 'k': 'select', 'v': 'Allow', 'to': 'Block'}, {'t': 'Streaming Media and Download', 'k': 'select', 'v': 'Allow', 'to': 'Monitor'}, {'t': 'Malicious Websites', 'k': 'select', 'v': 'Block'}, {'t': 'OK', 'k': 'btn'}],
   '{Security Profiles|सिक्योरिटी प्रोफ़ाइल्स}, {Web Filter|वेब फ़िल्टर}। {Social Networking|सोशल नेटवर्किंग} पर, {Block|ब्लॉक}। स्ट्रीमिंग पर, {Monitor|मॉनिटर}, यानी, चलेगा, पर लॉग बनेगा।', 'स्टेप 1 · Category Block 🚫', sideSel=3),
  fgw('FortiGate', [{'k': 'h', 't': 'Firewall Policy › LAN-to-Internet › Security Profiles'}, {'t': 'Web Filter', 'k': 'toggle', 'v': False, 'to': True}, {'t': 'SSL Inspection', 'k': 'select', 'v': 'no-inspection', 'to': 'certificate-inspection'}, {'t': 'OK', 'k': 'btn'}],
   'अब, लैन टू इंटरनेट पॉलिसी में, वेब फ़िल्टर ऑन कीजिए, और {SSL inspection|एस एस एल इंस्पेक्शन} में, {certificate inspection|सर्टिफ़िकेट इंस्पेक्शन}।', 'स्टेप 2 · Policy में लगाओ 🧱', sideSel=2),
  browser('Staff Site खोले… 🚫', 'अब, कोई भी, सोशल मीडिया खोलेगा, तो फ़ोर्टी गेट का, ब्लॉक पेज दिखेगा।', mode='block', url='www.social-site.com', tab='Web Page Blocked!', category='Social Networking'),
  fgw('FortiGate', [{'k': 'h', 't': 'Web Filter › Static URL Filter › Create'}, {'t': 'URL', 'k': 'field', 'v': '', 'to': '*.games-site.com'}, {'t': 'Type', 'k': 'select', 'v': 'Wildcard'}, {'t': 'Action', 'k': 'select', 'v': 'Block'}],
   'और सीक्रेट! कोई एक ख़ास साइट? {Static URL Filter|स्टैटिक यू आर एल फ़िल्टर}, और {wildcard|वाइल्डकार्ड} के साथ, स्टार डॉट। उसकी हर सब साइट भी, ब्लॉक।', '🤫 Secret · URL Filter', sideSel=3)],
 ('FILTER', '{FILTER|फ़िल्टर}'), 'ऑफ़िस वाले आई टी दोस्त', 'Torrent और गलत Apps Block')

# 117 · Application control
reel(117, 'Torrent Aur Apps Block', 'Application Control',
 {'words': ['APP CONTROL', 'Torrent और गलत Apps बंद'], 'sub': 'Application Control 🎯', 'screen': '🎯 P2P BLOCKED', 'icon': '🎯', 'emoji': '😈'},
 FG + ' · Application Control के लिए FortiGuard License',
 hook('P2P', 'Office का Internet Torrent खा रहा है?', 'App पहचानकर बंद', '🎯',
  'ऑफ़िस का पूरा इंटरनेट, कोई {torrent|टॉरेंट} पर खा रहा है? वेबसाइट ब्लॉक से, ये नहीं रुकता। [SHORT PAUSE] [CONFIDENT] {Application Control|एप्लिकेशन कंट्रोल}, ऐप को ही पहचानकर, बंद करता है।'),
 '🤫 गलत Port पर छुपे Apps', [
  fgw('FortiGate', [{'k': 'h', 't': 'Security Profiles › Application Control › Categories'}, {'t': 'P2P', 'k': 'select', 'v': 'Monitor', 'to': 'Block'}, {'t': 'Proxy', 'k': 'select', 'v': 'Monitor', 'to': 'Block'}, {'t': 'Video/Audio', 'k': 'select', 'v': 'Monitor'}, {'t': 'OK', 'k': 'btn'}],
   '{Application Control|एप्लिकेशन कंट्रोल} में, {P2P|पी टू पी}, यानी टॉरेंट, {Block|ब्लॉक}। {Proxy|प्रॉक्सी}, यानी ब्लॉक से बचने वाले ऐप्स, वो भी ब्लॉक।', 'स्टेप 1 · Category Block 🎯', sideSel=3),
  fgw('FortiGate', [{'k': 'h', 't': 'Firewall Policy › LAN-to-Internet'}, {'t': 'Application Control', 'k': 'toggle', 'v': False, 'to': True}, {'t': 'SSL Inspection', 'k': 'select', 'v': 'certificate-inspection'}, {'t': 'OK', 'k': 'btn'}],
   'पॉलिसी में, एप्लिकेशन कंट्रोल ऑन कीजिए।', 'स्टेप 2 · Policy में ON 🧱', sideSel=2),
  card('📊', 'Result', ['Torrent → Connect ही नहीं होगा', 'FortiView → Applications में Top Apps'], 'अब, टॉरेंट, जुड़ ही नहीं पाएगा। और {FortiView|फ़ोर्टी व्यू} में, कौन सा ऐप, कितना इंटरनेट खा रहा है, सब दिखेगा।', 'स्टेप 3 · Result'),
  fgw('FortiGate', [{'k': 'h', 't': 'Application Control › Options'}, {'t': 'Block applications detected on non-default ports', 'k': 'toggle', 'v': False, 'to': True}],
   'और सीक्रेट! {Block applications detected on non-default ports|ब्लॉक ऐप्लिकेशन्स डिटेक्टेड ऑन नॉन डिफ़ॉल्ट पोर्ट्स}। जो ऐप, गलत पोर्ट पर छुपकर चलते हैं, वो भी पकड़े जाएँगे।', '🤫 Secret · Non-default Ports', sideSel=3)],
 ('APPS', '{APPS|ऐप्स}'), 'ऑफ़िस वाले आई टी दोस्त', 'घर से Office: VPN')

# 118 · Remote VPN
reel(118, 'Ghar Se Office VPN', 'FortiGate Remote Access VPN',
 {'words': ['VPN', 'घर से Office, सुरक्षित'], 'sub': 'FortiClient VPN 🔐', 'screen': '🔐 CONNECTED', 'icon': '🔐', 'emoji': '😎'},
 FG + ' · नए FortiOS (7.6+) में SSL-VPN Tunnel की जगह IPsec (IKEv2) VPN की सलाह · MFA (FortiToken) ज़रूर लगाएँ',
 hook('VPN', 'घर से Office की Files चाहिए', 'सुरक्षित सुरंग: VPN', '🔐',
  'घर से, ऑफ़िस की फ़ाइलें, और सर्वर चाहिए? पर ऑफ़िस का नेटवर्क, इंटरनेट पर खोलना, ख़तरनाक। [SHORT PAUSE] [CONFIDENT] {VPN|वी पी एन}, यानी, एक सुरक्षित सुरंग।'),
 '🤫 VPN पर MFA', [
  fgw('FortiGate', [{'k': 'h', 't': 'User & Authentication › User Definition › Create New'}, {'t': 'Username', 'k': 'field', 'v': '', 'to': 'ravi.vpn'}, {'t': 'Password', 'k': 'field', 'v': '', 'to': '••••••••••'}, {'t': 'User Group', 'k': 'select', 'v': '', 'to': 'VPN-Users'}],
   'पहले, {User and Authentication|यूज़र एंड ऑथेंटिकेशन} में, वी पी एन यूज़र बनाइए, और उसे, {VPN-Users|वी पी एन यूज़र्स} ग्रुप में डालिए।', 'स्टेप 1 · VPN User 👤', sideSel=5),
  fgw('FortiGate', [{'k': 'h', 't': 'VPN › VPN Wizard › Remote Access'}, {'t': 'Template', 'k': 'select', 'v': 'Remote Access'}, {'t': 'Remote device type', 'k': 'select', 'v': 'FortiClient'}, {'t': 'Incoming interface', 'k': 'select', 'v': 'wan1'}, {'t': 'User group', 'k': 'select', 'v': '', 'to': 'VPN-Users'}, {'t': 'Local subnet', 'k': 'field', 'v': '192.168.10.0/24'}],
   'फिर, {VPN Wizard|वी पी एन विज़र्ड}, {Remote Access|रिमोट ऐक्सेस}, {FortiClient|फ़ोर्टी क्लाइंट}। वैन पोर्ट, यूज़र ग्रुप, और ऑफ़िस का नेटवर्क। विज़र्ड, पॉलिसी भी, खुद बना देगा।', 'स्टेप 2 · VPN Wizard 🧙', sideSel=4),
  win('FortiClient VPN', [{'t': 'Remote Gateway', 'k': 'field', 'v': '', 'to': 'vpn.company.com'}, {'t': 'Username', 'k': 'field', 'v': 'ravi.vpn'}, {'t': 'Connect', 'k': 'btn'}, {'k': 'text', 't': '🔐 VPN Connected · IP: 10.212.134.200'}],
   'घर के लैपटॉप पर, {FortiClient|फ़ोर्टी क्लाइंट} में, ऑफ़िस का पता, यूज़र, और {Connect|कनेक्ट}। अब, ऑफ़िस के सर्वर, ऐसे खुलेंगे, जैसे आप ऑफ़िस में हों!', 'स्टेप 3 · Connect ✅', icon='🔐'),
  fgw('FortiGate', [{'k': 'h', 't': 'User Definition › ravi.vpn › Two-factor Authentication'}, {'t': 'Two-factor Authentication', 'k': 'toggle', 'v': False, 'to': True}, {'t': 'Authentication type', 'k': 'select', 'v': 'FortiToken'}],
   'और सीक्रेट! सबसे ज़रूरी, यूज़र पर, {Two-factor authentication|टू फ़ैक्टर ऑथेंटिकेशन}। पासवर्ड चोरी हो जाए, तब भी, बिना फ़ोन के कोड के, कोई अंदर नहीं आएगा।', '🤫 Secret · MFA', sideSel=5)],
 ('VPN', '{VPN|वी पी एन}'), 'रिमोट काम करने वाले दोस्त', 'CCTV / Server बाहर से खोलो: Port Forward')

# 119 · VIP port forward
reel(119, 'Port Forwarding FortiGate', 'Virtual IP · Port Forward',
 {'words': ['PORT FWD', 'अंदर का Server बाहर से'], 'sub': 'Virtual IP (VIP) 🔀', 'screen': '🔀 :8443 → .50', 'icon': '🔀', 'emoji': '🤓'},
 FG + ' · सिर्फ़ ज़रूरी Port खोलें · Source को Office/Known IPs तक सीमित रखें',
 hook('VIP', 'Office का Server बाहर से खोलना है?', 'Virtual IP से रास्ता', '🔀',
  'ऑफ़िस का कोई सर्वर, या कैमरा सिस्टम, बाहर से खोलना है? [SHORT PAUSE] [CONFIDENT] फ़ोर्टी गेट में, {Virtual IP|वर्चुअल आई पी} से, सिर्फ़ एक पोर्ट का, सुरक्षित रास्ता।'),
 '🤫 सिर्फ़ Known IP से', [
  fgw('FortiGate', [{'k': 'h', 't': 'Policy & Objects › Virtual IPs › Create New'}, {'t': 'Interface', 'k': 'select', 'v': 'wan1'}, {'t': 'Mapped IP address', 'k': 'field', 'v': '', 'to': '192.168.10.50'}, {'t': 'Port Forwarding', 'k': 'toggle', 'v': False, 'to': True}, {'t': 'External → Map to port', 'k': 'field', 'v': '', 'to': '8443 → 443'}],
   '{Virtual IPs|वर्चुअल आई पीज़}, {Create New|क्रिएट न्यू}। वैन इंटरफ़ेस, अंदर वाले सर्वर का आई पी, {Port Forwarding|पोर्ट फ़ॉरवर्डिंग} ऑन, बाहर का पोर्ट, अस्सी चार तीन, अंदर, चार सौ तैंतालीस।', 'स्टेप 1 · VIP बनाओ 🔀', sideSel=2),
  fgw('FortiGate', [{'k': 'h', 't': 'Firewall Policy › Create New'}, {'t': 'Incoming / Outgoing', 'k': 'select', 'v': 'wan1 → port1'}, {'t': 'Destination', 'k': 'select', 'v': '', 'to': 'VIP-Server-8443'}, {'t': 'Service', 'k': 'select', 'v': 'HTTPS'}, {'t': 'Action', 'k': 'select', 'v': 'ACCEPT'}],
   'अब, एक पॉलिसी, वैन से लैन। {Destination|डेस्टिनेशन} में, वही वर्चुअल आई पी।', 'स्टेप 2 · Policy 🧱', sideSel=2),
  card('🔀', 'Result', ['https://<Public IP>:8443', '→ अंदर 192.168.10.50:443 खुलेगा'], 'अब, बाहर से, पब्लिक आई पी, कोलन, अस्सी चार तीन, और अंदर का सर्वर, सामने।', 'स्टेप 3 · Result'),
  fgw('FortiGate', [{'k': 'h', 't': 'Firewall Policy › VIP-Server › Source'}, {'t': 'Source', 'k': 'select', 'v': 'all', 'to': 'Branch-Office-IP'}],
   'और सीक्रेट! {Source|सोर्स}, सब के लिए मत खोलिए। सिर्फ़, ब्रांच ऑफ़िस, या जाने पहचाने आई पी। बाकी दुनिया के लिए, दरवाज़ा, बंद ही रहेगा।', '🤫 Secret · Source Restrict', sideSel=2)],
 ('PORT', '{PORT|पोर्ट}'), 'नेटवर्किंग वाले दोस्त', 'Firewall का Backup: सबसे ज़रूरी')

# 120 · Backup & firmware
reel(120, 'Firewall Backup Firmware', 'Config Backup · Firmware Check',
 {'words': ['BACKUP', 'Firewall मरा, Config ज़िंदा'], 'sub': 'Backup + Firmware 💾', 'screen': '💾 BACKUP OK', 'icon': '💾', 'emoji': '😅'},
 FG + ' · Firmware Upgrade से पहले Backup + Release Notes का Upgrade Path ज़रूर देखें',
 hook('BACKUP', 'Firewall ख़राब हुआ… Backup नहीं?', '200 Policies फिर से? 😱', '💾',
  'फ़ायरवॉल ख़राब हुआ, और बैकअप नहीं? दो सौ पॉलिसीज़, वी पी एन, सब, फिर से बनानी पड़ेंगी! [SHORT PAUSE] [CONFIDENT] आज ही, बैकअप लीजिए।'),
 '🤫 Password वाला Backup', [
  fgw('FortiGate', [{'k': 'h', 't': 'admin › Configuration › Backup'}, {'t': 'Backup to', 'k': 'select', 'v': 'Local PC'}, {'t': 'Encryption', 'k': 'toggle', 'v': False, 'to': True}, {'t': 'Password', 'k': 'field', 'v': '', 'to': '••••••••'}, {'t': 'OK', 'k': 'btn'}],
   'ऊपर दाएँ, {admin|एडमिन} मेन्यू, {Configuration|कॉन्फ़िगरेशन}, {Backup|बैकअप}। {Encryption|एन्क्रिप्शन} ऑन, और पासवर्ड। कॉन्फ़िग फ़ाइल, आपके कंप्यूटर पर।', 'स्टेप 1 · GUI Backup 💾', sideSel=0),
  cli([['get system status | grep Version', 'Version: FortiGate-60F v7.2.8,build1639,240313 (GA.M)']],
   'फिर, {firmware|फ़र्मवेयर} जाँचिए। {get system status|गेट सिस्टम स्टेटस}। पुराना वर्ज़न, यानी, सुरक्षा की कमज़ोरियाँ। फ़ोर्टीनेट की वेबसाइट पर, नया वर्ज़न, और अपग्रेड का रास्ता देखिए।', 'स्टेप 2 · Firmware Check 🔍', hl='v7.2.8', h=460, fs=22),
  card('⚠️', 'Upgrade से पहले', ['पहले Backup', 'Release Notes में Upgrade Path', 'Maintenance Window में ही'], 'अपग्रेड से पहले, बैकअप, {release notes|रिलीज़ नोट्स} में, अपग्रेड का रास्ता, और ऑफ़िस बंद होने के बाद, ही।', 'स्टेप 3 · सावधानी', bg='#fff7e3'),
  cli([['execute backup config tftp fgt-backup.conf 192.168.10.5 MyB@ckupPass', 'Please wait...\n\nConnect to tftp server 192.168.10.5 ...\n#\nSend config file to tftp server OK.']],
   'और सीक्रेट! सी एल आई से, {execute backup config tftp|एक्ज़िक्यूट बैकअप कॉन्फ़िग, टी एफ़ टी पी}, फ़ाइल का नाम, सर्वर, और आख़िर में, पासवर्ड। एन्क्रिप्टेड बैकअप, सीधे, सर्वर पर।', '🤫 Secret · Encrypted Backup', hl='OK.', h=520, fs=22)],
 ('BACKUP', '{BACKUP|बैकअप}'), 'हर आई टी वाले दोस्त', 'Series पूरी! 120 Tasks')
print('ok')
