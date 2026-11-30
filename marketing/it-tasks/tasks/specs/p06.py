import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
W = 'Windows 10 / 11'
ADMIN = lambda: start('{Start|स्टार्ट} में, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और {Yes|यस}।', head='स्टेप 1 · Admin CMD')
CMD = lambda: run('cmd', '{Win + R|विंडोज़ की और आर}, {cmd|सी एम डी}, और {OK|ओके}।', head='स्टेप 1 · Win + R → cmd')
PS = lambda: keys(['⊞ Win', 'X'], 'Terminal चुनें', '{Windows key|विंडोज़ की}, और {X|एक्स} दबाइए, और {Terminal|टर्मिनल} चुनिए।')
NET = 'networking'

# 41 · ping
reel(41, 'Ping Ka Asli Matlab', 'Internet कहाँ टूटा? 3 Ping में पता',
 {'words': ['PING', 'Internet कहाँ टूटा?'], 'sub': '3 Ping का Formula 🎯', 'screen': '🎯 12 ms', 'icon': '📡', 'emoji': '🧐'},
 f'{W} · कुछ Servers ping का जवाब बंद रखते हैं — तब भी Internet चल सकता है',
 hook('PING', 'Internet नहीं चल रहा?', 'गड़बड़ी कहाँ है? Router या ISP?', '📡',
  'इंटरनेट नहीं चल रहा। गड़बड़ी आपके लैपटॉप में है, राउटर में, या इंटरनेट कंपनी में? [SHORT PAUSE] [CONFIDENT] {ping|पिंग}, बता देगा।'),
 '🤫 3 Ping का Formula', [
  CMD(),
  term([['ping google.com', 'Pinging google.com [142.250.183.46] with 32 bytes of data:\nReply from 142.250.183.46: bytes=32 time=12ms TTL=117\nReply from 142.250.183.46: bytes=32 time=14ms TTL=117\n\n    Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)']],
   'लिखिए, {ping google.com|पिंग गूगल डॉट कॉम}। {Reply|रिप्लाई} आया, और {time|टाइम}, कम है, तो सब ठीक। {Lost|लॉस्ट}, शून्य होना चाहिए।', 'स्टेप 2 · Reply = OK ✅', hl='0% loss', h=600, fs=23),
  term([['ping 10.20.30.40', 'Request timed out.\nRequest timed out.\n\n    Packets: Sent = 4, Received = 0, Lost = 4 (100% loss)']],
   'और अगर आए, {Request timed out|रिक्वेस्ट टाइम्ड आउट}, और सौ प्रतिशत {loss|लॉस}, तो रास्ता बंद है।', 'स्टेप 3 · Timed out = बंद ❌', hl='100% loss', h=520),
  card('🎯', '3 Ping Formula', ['1️⃣ ping 192.168.1.1 → Router तक?', '2️⃣ ping 8.8.8.8 → Internet तक?', '3️⃣ ping google.com → DNS ठीक?'],
   'और सीक्रेट! तीन पिंग का फ़ॉर्मूला। पहले, राउटर, {192.168.1.1|एक नौ दो, एक छह आठ, एक, एक}। फिर, {8.8.8.8|आठ आठ आठ आठ}। फिर, {google.com|गूगल डॉट कॉम}। जहाँ फेल, गड़बड़ी वहीं!', '🤫 Secret · 3 Ping Formula')],
 ('PING', '{PING|पिंग}'), 'उस दोस्त', 'Internet रास्ते में कहाँ अटका?')

# 42 · tracert
reel(42, 'Tracert Raasta Dekho', 'Internet का पूरा रास्ता',
 {'words': ['TRACERT', 'Internet का पूरा रास्ता'], 'sub': 'Hop by Hop 🗺️', 'screen': '🗺️ 9 HOPS', 'icon': '🗺️', 'emoji': '🤯'},
 f'{W} · * * * का मतलब हमेशा ख़राबी नहीं — कुछ Routers जवाब नहीं देते',
 hook('HOPS', 'आपका Data कहाँ-कहाँ घूमता है?', 'पूरा रास्ता देखो', '🗺️',
  'जब आप कोई वेबसाइट खोलते हैं, आपका डेटा, कितने राउटर्स से होकर जाता है? [SHORT PAUSE] [CONFIDENT] {tracert|ट्रेस रूट} से, पूरा नक्शा देखिए।'),
 '🤫 2x तेज़ tracert', [
  CMD(),
  term([['tracert google.com', 'Tracing route to google.com [142.250.183.46]\nover a maximum of 30 hops:\n\n  1     2 ms     1 ms     1 ms  192.168.1.1\n  2     8 ms     7 ms     9 ms  10.45.0.1\n  3     *        *        *     Request timed out.\n  4    12 ms    11 ms    13 ms  142.250.183.46\n\nTrace complete.']],
   'लिखिए, {tracert google.com|ट्रेस आर टी, गूगल डॉट कॉम}। हर लाइन, एक {hop|हॉप}, यानी रास्ते का एक राउटर। पहला, आपका अपना राउटर।', 'स्टेप 2 · हर Hop 🗺️', hl='192.168.1.1', h=700, fs=22),
  card('🔍', 'कैसे पढ़ें?', ['बीच में * * * और आगे Reply → ठीक है', 'उसके बाद सब * * * → वहीं रास्ता टूटा', 'ms अचानक बहुत बढ़े → वहाँ Slow'],
   'बीच में {star|स्टार} आए, और आगे जवाब मिले, तो ठीक है। पर उसके बाद, सब स्टार, तो रास्ता वहीं टूटा। और {ms|मिलीसेकंड} अचानक बढ़े, तो वहाँ धीमापन।', 'स्टेप 3 · पढ़ना सीखो'),
  term([['tracert -d 8.8.8.8', '  1     1 ms     1 ms     1 ms  192.168.1.1\n  2     8 ms     7 ms     8 ms  10.45.0.1\n  3    11 ms    12 ms    11 ms  8.8.8.8\n\nTrace complete.']],
   'और सीक्रेट! {d|डी} जोड़िए। ये नाम नहीं ढूँढेगा, इसलिए ट्रेस, कई गुना तेज़ होगा।', '🤫 Secret · -d', h=520, fs=23)],
 ('TRACE', '{TRACE|ट्रेस}'), 'नेटवर्किंग सीखने वाले दोस्त', 'Website का Address कौन बताता है? DNS')

# 43 · nslookup
reel(43, 'Nslookup DNS Check', 'Website नहीं खुल रही? DNS जाँचो',
 {'words': ['DNS', 'Website का पता कौन देता है?'], 'sub': 'nslookup 🔎', 'screen': '🔎 93.184.215.14', 'icon': '🔎', 'emoji': '🤓'},
 f'{W} · अलग DNS से अलग जवाब आए तो Cache/DNS की गड़बड़ हो सकती है',
 hook('DNS', 'Website का असली पता क्या है?', 'nslookup से पूछो', '🔎',
  'आप लिखते हैं, {example.com|एग्ज़ाम्पल डॉट कॉम}, पर कंप्यूटर को, नंबर वाला पता चाहिए। ये पता, {DNS|डी एन एस} देता है। [SHORT PAUSE] [CONFIDENT] {nslookup|एन एस लुकअप} से, खुद पूछिए।'),
 '🤫 Email Server भी पता करो', [
  CMD(),
  term([['nslookup example.com', 'Server:  router.local\nAddress:  192.168.1.1\n\nNon-authoritative answer:\nName:    example.com\nAddress:  93.184.215.14']],
   'लिखिए, {nslookup example.com|एन एस लुकअप, एग्ज़ाम्पल डॉट कॉम}। ऊपर, जवाब देने वाला {DNS server|डी एन एस सर्वर}, और नीचे, वेबसाइट का असली {IP|आई पी}।', 'स्टेप 2 · nslookup 🔎', hl='93.184.215.14', h=600),
  term([['nslookup example.com 8.8.8.8', 'Server:  dns.google\nAddress:  8.8.8.8\n\nNon-authoritative answer:\nName:    example.com\nAddress:  93.184.215.14']],
   'अब, आख़िर में, {8.8.8.8|आठ आठ आठ आठ} लिखिए। यानी, गूगल के डी एन एस से पूछिए। जवाब अलग आए, तो आपके डी एन एस में गड़बड़ है।', 'स्टेप 3 · दूसरे DNS से पूछो', h=600),
  term([['nslookup -type=mx gmail.com', 'gmail.com  MX preference = 5, mail exchanger = gmail-smtp-in.l.google.com\ngmail.com  MX preference = 10, mail exchanger = alt1.gmail-smtp-in.l.google.com']],
   'और सीक्रेट! {type equals mx|टाइप, इक्वल, एम एक्स}। किसी भी डोमेन का, {email server|ईमेल सर्वर} पता कीजिए।', '🤫 Secret · MX Record', h=520, fs=22)],
 ('DNS', '{DNS|डी एन एस}'), 'नेटवर्किंग सीखने वाले दोस्त', 'Packet Loss कहाँ हो रहा है?')

# 44 · pathping
reel(44, 'Packet Loss Kahan Ho Raha', 'pathping · Loss हर Hop पर',
 {'words': ['LOSS %', 'Packet Loss पकड़ो'], 'sub': 'pathping 📉', 'screen': '📉 Hop 2: 30%', 'icon': '📉', 'emoji': '😤'},
 f'{W} · pathping को पूरा होने में कुछ मिनट लगते हैं',
 hook('LAG', 'Game में Lag, Call में आवाज़ कटती?', 'Packet Loss पकड़ो', '🎮',
  'गेम में {lag|लैग}, वीडियो कॉल में, आवाज़ टूटती है? [SHORT PAUSE] [CONFIDENT] शायद, {packet loss|पैकेट लॉस} है। {pathping|पाथ पिंग}, बताएगा, कहाँ।'),
 '🤫 जल्दी Result', [
  CMD(),
  term([['pathping 8.8.8.8', 'Tracing route to dns.google [8.8.8.8]\n  0  RAHUL-PC [192.168.1.7]\n  1  192.168.1.1\n  2  10.45.0.1\n  3  dns.google [8.8.8.8]\n\nComputing statistics for 75 seconds...']],
   'लिखिए, {pathping 8.8.8.8|पाथ पिंग, आठ आठ आठ आठ}। पहले, ये रास्ता ढूँढता है, फिर, हर हॉप पर, पैकेट गिनता है।', 'स्टेप 2 · pathping 📉', h=600, fs=23),
  term([['', 'Hop  RTT    Source to Here   This Node/Link\n                Lost/Sent = Pct  Lost/Sent = Pct  Address\n  1    2ms     0/ 100 =  0%     0/ 100 =  0%  192.168.1.1\n  2   18ms    30/ 100 = 30%    30/ 100 = 30%  10.45.0.1\n  3   21ms    30/ 100 = 30%     0/ 100 =  0%  dns.google']],
   'देखिए, हॉप दो पर, तीस प्रतिशत लॉस। यानी, गड़बड़ी, इंटरनेट कंपनी की तरफ़ है। अब, सबूत के साथ, शिकायत कीजिए!', 'स्टेप 3 · Loss पकड़ा 🎯', hl='30%', h=560, fs=21, endp=''),
  term([['pathping -q 20 8.8.8.8', 'Computing statistics for 15 seconds...']],
   'और सीक्रेट! {q 20|क्यू बीस}। सौ की जगह, बीस पैकेट। रिज़ल्ट, बहुत जल्दी।', '🤫 Secret · -q 20', h=460)],
 ('LAG', '{LAG|लैग}'), 'गेमिंग वाले दोस्त', 'Port खुला है या बंद? 1 Command')

# 45 · Test-NetConnection
reel(45, 'Port Khula Hai Ya Band', 'Test-NetConnection · Port Test',
 {'words': ['PORT OPEN?', '1 Command में पता'], 'sub': 'Test-NetConnection 🔌', 'screen': '🔌 443 ✅', 'icon': '🔌', 'emoji': '🤔'},
 f'{W} · PowerShell · अपने / Office के Systems पर ही Test करें',
 hook('OPEN?', 'Server चालू है पर App नहीं जुड़ रहा?', 'Port Test करो', '🔌',
  'सर्वर चालू है, पिंग भी जा रहा है, पर ऐप नहीं जुड़ रहा? [SHORT PAUSE] [CONFIDENT] शायद, {port|पोर्ट} बंद है। एक कमांड से, जाँचिए।'),
 '🤫 छोटा नाम: tnc', [
  PS(),
  term([['Test-NetConnection example.com -Port 443', '\nComputerName     : example.com\nRemoteAddress    : 93.184.215.14\nRemotePort       : 443\nTcpTestSucceeded : True']],
   'लिखिए, {Test-NetConnection|टेस्ट नेट कनेक्शन}, सर्वर, और {Port 443|पोर्ट चार सौ तैंतालीस}। {TcpTestSucceeded True|टी सी पी टेस्ट सक्सीडेड, ट्रू}, यानी पोर्ट खुला है।', 'स्टेप 2 · Port Test 🔌', shell='ps', hl='True', h=560),
  term([['Test-NetConnection 192.168.1.20 -Port 3389', '\nWARNING: TCP connect to 192.168.1.20:3389 failed\nComputerName     : 192.168.1.20\nPingSucceeded    : True\nTcpTestSucceeded : False']],
   'और {False|फ़ॉल्स}, यानी, कंप्यूटर तो ज़िंदा है, पर पोर्ट बंद। फ़ायरवॉल, या सर्विस देखिए।', 'स्टेप 3 · False = बंद ❌', shell='ps', hl='False', h=560),
  term([['tnc 192.168.1.20 -Port 445', '\nTcpTestSucceeded : True']],
   'और सीक्रेट! इतना लंबा नाम? बस {tnc|टी एन सी} लिखिए। वही कमांड, छोटा नाम।', '🤫 Secret · tnc', shell='ps', hl='True', h=460)],
 ('PORT', '{PORT|पोर्ट}'), 'नेटवर्किंग सीखने वाले दोस्त', 'आपके Network में कौन-कौन है?')

# 46 · arp -a
reel(46, 'Network Me Kaun Kaun Hai', 'arp -a · IP और MAC की List',
 {'words': ['WHO?', 'आपके Wi-Fi पर कौन-कौन?'], 'sub': 'arp -a 👀', 'screen': '👀 5 DEVICES', 'icon': '👀', 'emoji': '😳'},
 f'{W} · ARP सिर्फ़ उन Devices को दिखाता है जिनसे हाल में बात हुई · पूरी List Router के Admin Page में',
 hook('WHO?', 'आपके Wi-Fi पर कौन-कौन जुड़ा है?', 'arp से झाँको', '👀',
  'आपके {Wi-Fi|वाई फ़ाई} पर, कौन कौन से डिवाइस जुड़े हैं? पड़ोसी तो नहीं? [SHORT PAUSE] [CONFIDENT] {arp|ए आर पी}, से झाँकिए।'),
 '🤫 पुरानी List साफ़ करो', [
  CMD(),
  term([['arp -a', 'Interface: 192.168.1.7 --- 0x12\n  Internet Address      Physical Address      Type\n  192.168.1.1           a4-2b-b0-11-22-33     dynamic\n  192.168.1.5           d8-3c-69-44-55-66     dynamic\n  192.168.1.9           5c-cf-7f-77-88-99     dynamic\n  192.168.1.255         ff-ff-ff-ff-ff-ff     static']],
   'लिखिए, {arp -a|ए आर पी, ए}। हर लाइन, एक डिवाइस। बाएँ, उसका {IP|आई पी}, और बीच में, उसका {MAC address|मैक एड्रेस}।', 'स्टेप 2 · arp -a 👀', h=640, fs=22),
  card('🕵️', 'पहचानो', ['.1 = Router', 'अनजान MAC? Router Admin Page में नाम देखें', 'Wi-Fi Password बदलें'],
   'पहला, आपका राउटर। अनजान डिवाइस दिखे, तो राउटर के एडमिन पेज पर, उसका नाम देखिए। ज़रूरत हो, तो वाई फ़ाई पासवर्ड बदलिए।', 'स्टेप 3 · अनजान कौन?'),
  term([['arp -d *', '']],
   'और सीक्रेट! एडमिन {cmd|सी एम डी} में, {arp -d star|ए आर पी, डी, स्टार}। पुरानी लिस्ट साफ़, फिर नई लिस्ट, ताज़ा जानकारी के साथ।', '🤫 Secret · arp -d *', zoom='🧹 ARP Cache Clear', h=460)],
 ('WHO', '{WHO|हू}'), 'उस दोस्त', 'Fixed IP 1 Command में')

# 47 · Static IP
reel(47, 'Fixed IP 1 Command Me', 'Static IP सेट करो / वापस DHCP',
 {'words': ['STATIC IP', 'IP बार-बार बदले नहीं'], 'sub': 'netsh set address 📌', 'screen': '📌 192.168.1.50', 'icon': '📌', 'emoji': '😎'},
 f'{W} · Admin CMD · ऐसा IP चुनें जो Router की DHCP Range से बाहर हो · Adapter का नाम "Wi-Fi" / "Ethernet" जाँचें',
 hook('FIXED', 'Printer/Camera का IP बदल जाता है?', 'Static IP दो', '📌',
  'प्रिंटर, या कैमरा, रोज़ नया {IP|आई पी} ले लेता है, और कनेक्शन टूट जाता है? [SHORT PAUSE] [CONFIDENT] {static IP|स्टैटिक आई पी}, यानी पक्का पता, सेट कीजिए।'),
 '🤫 1 Line में वापस Automatic', [
  ADMIN(),
  term([['netsh interface ip set address name="Wi-Fi" static 192.168.1.50 255.255.255.0 192.168.1.1', '']],
   'लिखिए, {netsh interface ip set address|नेटश इंटरफ़ेस, आई पी, सेट एड्रेस}, एडैप्टर का नाम, {static|स्टैटिक}, फिर आई पी, {subnet mask|सबनेट मास्क}, और गेटवे।', 'स्टेप 2 · Static सेट 📌', zoom='📌 192.168.1.50', h=460, fs=23),
  term([['ipconfig', 'Wireless LAN adapter Wi-Fi:\n   IPv4 Address. . . . . . . . : 192.168.1.50\n   Subnet Mask . . . . . . . . : 255.255.255.0\n   Default Gateway . . . . . . : 192.168.1.1']],
   'जाँचिए, {ipconfig|आई पी कॉन्फ़िग}। ये रहा, आपका पक्का पता। ध्यान रहे, ये आई पी, राउटर की {DHCP range|डी एच सी पी रेंज} से बाहर हो।', 'स्टेप 3 · Check ✅', hl='192.168.1.50', h=520),
  term([['netsh interface ip set address name="Wi-Fi" dhcp', '']],
   'और सीक्रेट! वापस ऑटोमैटिक करना है? बस आख़िर में, {dhcp|डी एच सी पी}। राउटर फिर से, आई पी देने लगेगा।', '🤫 Secret · वापस DHCP', zoom='🔄 Back to Automatic', h=460)],
 ('IP', '{IP|आई पी}'), 'नेटवर्किंग वाले दोस्त', 'DNS बदलो, Browsing Fast')

# 48 · Change DNS
reel(48, 'DNS Badlo Browsing Fast', '1.1.1.1 / 8.8.8.8 DNS सेट',
 {'words': ['DNS', 'DNS बदलो, Sites जल्दी खुलें'], 'sub': '1.1.1.1 · 8.8.8.8 ⚡', 'screen': '⚡ 1.1.1.1', 'icon': '⚡', 'emoji': '🤩'},
 f'{W} · Admin CMD · Office Network में IT की DNS Policy मानें · DNS से Internet Speed (Mbps) नहीं बढ़ती, Sites जल्दी Resolve होती हैं',
 hook('DNS', 'Website खुलने में देर?', 'DNS बदलकर देखो', '⚡',
  'वेबसाइट, खुलने से पहले, कुछ सेकंड अटकती है? [SHORT PAUSE] [CONFIDENT] इंटरनेट कंपनी का {DNS|डी एन एस} धीमा हो सकता है। एक कमांड में, बदलिए।'),
 '🤫 वापस Automatic', [
  ADMIN(),
  term([['netsh interface ip set dns name="Wi-Fi" static 1.1.1.1', ''], ['netsh interface ip add dns name="Wi-Fi" 8.8.8.8 index=2', '']],
   'लिखिए, {set dns|सेट डी एन एस}, {static 1.1.1.1|स्टैटिक, एक एक एक एक}। फिर {add dns|ऐड डी एन एस}, {8.8.8.8|आठ आठ आठ आठ}, दूसरे नंबर पर, बैकअप के लिए।', 'स्टेप 2 · DNS सेट ⚡', h=600, fs=23),
  term([['ipconfig /all | findstr /C:"DNS Servers"', '   DNS Servers . . . . . . . . : 1.1.1.1']],
   'जाँचिए, {DNS Servers|डी एन एस सर्वर्स}। हो गया। अब {flushdns|फ़्लश डी एन एस} भी कर दीजिए।', 'स्टेप 3 · Check ✅', hl='1.1.1.1', h=460),
  term([['netsh interface ip set dns name="Wi-Fi" dhcp', '']],
   'और सीक्रेट! वापस पहले जैसा? आख़िर में {dhcp|डी एच सी पी}, और डी एन एस, फिर से ऑटोमैटिक।', '🤫 Secret · वापस DHCP', zoom='🔄 DNS Automatic', h=460)],
 ('DNS', '{DNS|डी एन एस}'), 'उस दोस्त', 'Routing Table का राज़')

# 49 · route print / add
reel(49, 'Routing Table Ka Raaz', 'route print · route add -p',
 {'words': ['ROUTE', 'Data किस रास्ते जाता है?'], 'sub': 'route print / add 🛣️', 'screen': '🛣️ 10.10.0.0', 'icon': '🛣️', 'emoji': '🤓'},
 f'{W} · route add के लिए Admin CMD · गलत Route से Network कट सकता है',
 hook('ROUTE', 'VPN जुड़ा, पर Office Server नहीं खुला?', 'Route जोड़ो', '🛣️',
  'वी पी एन जुड़ा, पर ऑफ़िस का एक सर्वर, नहीं खुल रहा? [SHORT PAUSE] [CONFIDENT] कंप्यूटर को, रास्ता नहीं पता। {route|रूट} जोड़िए।'),
 '🤫 Restart के बाद भी Route', [
  ADMIN(),
  term([['route print -4', 'IPv4 Route Table\n===========================================================================\nNetwork Destination        Netmask          Gateway       Interface  Metric\n          0.0.0.0          0.0.0.0      192.168.1.1    192.168.1.7     35\n      192.168.1.0    255.255.255.0         On-link     192.168.1.7    291']],
   'लिखिए, {route print|रूट प्रिंट}। ये है, आपके कंप्यूटर का नक्शा। {0.0.0.0|शून्य, शून्य, शून्य, शून्य}, यानी, बाकी सब ट्रैफ़िक, राउटर से।', 'स्टेप 2 · route print 🛣️', h=600, fs=21),
  term([['route add 10.10.0.0 mask 255.255.0.0 192.168.1.254', ' OK!']],
   'अब, {route add|रूट ऐड}, ऑफ़िस नेटवर्क, {mask|मास्क}, और जिस गेटवे से जाना है। ओके!', 'स्टेप 3 · route add ➕', hl='OK!', h=460, fs=24),
  term([['route -p add 10.10.0.0 mask 255.255.0.0 192.168.1.254', ' OK!']],
   'और सीक्रेट! {p|पी}, यानी {persistent|पर्सिस्टेंट}। रीस्टार्ट के बाद भी, ये रास्ता, याद रहेगा।', '🤫 Secret · -p', hl='OK!', h=460, fs=24)],
 ('ROUTE', '{ROUTE|रूट}'), 'नेटवर्किंग सीखने वाले दोस्त', 'MAC Address 2 सेकंड में')

# 50 · getmac
reel(50, 'MAC Address 2 Second', 'getmac · Random MAC Privacy',
 {'words': ['MAC', 'MAC Address 2 सेकंड में'], 'sub': 'getmac /v 🏷️', 'screen': '🏷️ A4-5E-60-…', 'icon': '🏷️', 'emoji': '😮'},
 f'{W} · Office में MAC Filtering हो तो Random MAC बंद रखें',
 hook('MAC', 'IT ने MAC Address माँगा?', '2 सेकंड में दो', '🏷️',
  'ऑफ़िस के आई टी ने कहा, अपना {MAC address|मैक एड्रेस} भेजिए? [SHORT PAUSE] [CONFIDENT] दो सेकंड में, निकालिए।'),
 '🤫 Public Wi-Fi पर Privacy', [
  CMD(),
  term([['getmac /v', 'Connection Name Network Adapter Physical Address    Transport Name\n=============== =============== =================== ==========================\nWi-Fi           Intel(R) Wi-Fi  A4-5E-60-12-34-56   \\Device\\Tcpip_{4F1A...}\nEthernet        Realtek PCIe    54-E1-AD-98-76-54   Media disconnected']],
   'लिखिए, {getmac /v|गेट मैक, स्लैश वी}। {Wi-Fi|वाई फ़ाई}, और {Ethernet|ईथरनेट}, दोनों के {physical address|फ़िज़िकल एड्रेस}, यानी मैक, एक साथ।', 'स्टेप 2 · getmac /v 🏷️', hl='A4-5E-60-12-34-56', h=600, fs=20),
  card('🏷️', 'MAC क्या है?', ['हर Network Card का Unique पता', 'Router इसी से Device पहचानता है'], 'मैक एड्रेस, हर नेटवर्क कार्ड का, अपना पक्का पता है। राउटर, इसी से, आपके डिवाइस को पहचानता है।', 'स्टेप 3 · समझो'),
  win('Settings', [{'k': 'h', 't': 'Network & internet › Wi-Fi'}, {'t': 'Random hardware addresses', 'sub': 'Makes it harder to track your location', 'k': 'toggle', 'v': False, 'to': True}],
   'और सीक्रेट! {Settings|सेटिंग्स}, वाई फ़ाई में, {Random hardware addresses|रैंडम हार्डवेयर एड्रेसेज़} ऑन कीजिए। पब्लिक वाई फ़ाई पर, आपको ट्रैक करना, मुश्किल।', '🤫 Secret · Random MAC', icon='⚙️', side=['Home', 'System', 'Bluetooth & devices', 'Network & internet'], sideSel=3)],
 ('MAC', '{MAC|मैक}'), 'उस दोस्त', 'Wi-Fi Adapter Off/On 1 Command')

# 51 · Adapter disable/enable
reel(51, 'Wi-Fi Adapter Off On', 'netsh set interface · Adapter Restart',
 {'words': ['OFF / ON', 'Adapter Restart 1 Command'], 'sub': 'netsh set interface 🔁', 'screen': '🔁 ENABLED', 'icon': '🔁', 'emoji': '😃'},
 f'{W} · Admin CMD · Remote Desktop पर हैं तो Adapter Disable न करें — Connection टूट जाएगा',
 hook('RESTART', 'Wi-Fi जुड़ा है पर चल नहीं रहा?', 'Adapter को Restart करो', '🔁',
  '{Wi-Fi|वाई फ़ाई} जुड़ा दिखता है, पर कुछ नहीं चलता? पूरा लैपटॉप रीस्टार्ट करने की ज़रूरत नहीं। [SHORT PAUSE] [CONFIDENT] सिर्फ़, {adapter|एडैप्टर} रीस्टार्ट कीजिए।'),
 '🤫 सारे Adapters की Window', [
  ADMIN(),
  term([['netsh interface show interface', 'Admin State    State          Type             Interface Name\n-------------------------------------------------------------------------\nEnabled        Connected      Dedicated        Wi-Fi\nEnabled        Disconnected   Dedicated        Ethernet']],
   'लिखिए, {netsh interface show interface|नेटश इंटरफ़ेस, शो इंटरफ़ेस}। एडैप्टर्स के नाम देखिए।', 'स्टेप 2 · नाम देखो 📋', h=560, fs=22),
  term([['netsh interface set interface "Wi-Fi" disable', ''], ['netsh interface set interface "Wi-Fi" enable', '']],
   'अब, {set interface|सेट इंटरफ़ेस}, {Wi-Fi|वाई फ़ाई}, {disable|डिसेबल}, फिर {enable|इनेबल}। कुछ सेकंड, और वाई फ़ाई, ताज़ा।', 'स्टेप 3 · Off → On 🔁', h=520, fs=24),
  run('ncpa.cpl', 'और सीक्रेट! {Run|रन} में, {ncpa.cpl|एन सी पी ए डॉट सी पी एल}। सारे नेटवर्क एडैप्टर्स, पुरानी वाली खिड़की में, जहाँ से सब सेटिंग्स बदलती हैं।', head='🤫 Secret · ncpa.cpl')],
 ('WIFI', '{WIFI|वाई फ़ाई}'), 'उस दोस्त', 'कौन सा App Internet खा रहा है?')

# 52 · Resource Monitor network
reel(52, 'Kaun Sa App Data Kha Raha', 'Resource Monitor · Data Usage',
 {'words': ['DATA CHOR', 'कौन सा App Data खा रहा?'], 'sub': 'resmon · Data usage 📊', 'screen': '📊 3.2 GB', 'icon': '📊', 'emoji': '😡'},
 f'{W} · resmon Live दिखाता है · Data usage पिछले 30 दिन का',
 hook('DATA', 'Hotspot का Data 1 घंटे में ख़त्म?', 'Data चोर App पकड़ो', '📊',
  'मोबाइल {hotspot|हॉटस्पॉट} का डेटा, एक घंटे में ख़त्म? कोई ऐप, चुपचाप, डेटा खा रहा है। [SHORT PAUSE] [CONFIDENT] चलिए, पकड़ते हैं।'),
 '🤫 30 दिन का पूरा हिसाब', [
  run('resmon', '{Run|रन} में लिखिए, {resmon|रेस मॉन}।', head='स्टेप 1 · resmon'),
  win('Resource Monitor', [{'k': 'h', 't': 'Network › Processes with Network Activity'}, {'t': 'OneDrive.exe', 'sub': 'Total (B/sec)', 'k': 'field', 'v': '2,410,882'}, {'t': 'msedge.exe', 'sub': 'Total (B/sec)', 'k': 'field', 'v': '312,004'}, {'t': 'svchost.exe (wuauserv)', 'sub': 'Total (B/sec)', 'k': 'field', 'v': '1,120,554'}],
   '{Network|नेटवर्क} टैब में, {Total|टोटल} पर क्लिक कीजिए। सबसे ऊपर, सबसे बड़ा डेटा चोर। यहाँ, {OneDrive|वन ड्राइव}, और विंडोज़ अपडेट।', 'स्टेप 2 · Live पकड़ो 📊', icon='📊'),
  win('Settings', [{'k': 'h', 't': 'Network & internet › Wi-Fi › Properties'}, {'t': 'Metered connection', 'sub': 'Some apps might work differently to reduce data usage', 'k': 'toggle', 'v': False, 'to': True}],
   'हॉटस्पॉट पर हैं, तो {metered connection|मीटर्ड कनेक्शन} ऑन कीजिए। विंडोज़ अपडेट, और कई ऐप्स, डेटा बचाएँगे।', 'स्टेप 3 · Metered ON 💰', icon='⚙️'),
  win('Settings', [{'k': 'h', 't': 'Network & internet › Advanced network settings › Data usage'}, {'t': 'OneDrive', 'k': 'field', 'v': '3.2 GB'}, {'t': 'Microsoft Edge', 'k': 'field', 'v': '1.1 GB'}, {'t': 'Windows Update', 'k': 'field', 'v': '940 MB'}],
   'और सीक्रेट! {Advanced network settings|एडवांस्ड नेटवर्क सेटिंग्स}, फिर {Data usage|डेटा यूसेज}। हर ऐप ने, पिछले तीस दिन में, कितना डेटा खाया, पूरा हिसाब।', '🤫 Secret · 30 दिन', icon='⚙️')],
 ('DATA', '{DATA|डेटा}'), 'हॉटस्पॉट वाले दोस्त', 'Slow Internet का पूरा Checklist')

# 53 · Slow internet checklist
reel(53, 'Slow Internet Checklist', 'Internet Slow? 5 Step Checklist',
 {'words': ['SLOW?', '5 Step Checklist'], 'sub': 'Wi-Fi या ISP? पता करो 🐢', 'screen': '🐢 → ⚡', 'icon': '🐢', 'emoji': '😩'},
 f'{W} · Plan की Speed Router तक मिलती है · Wi-Fi Signal और Band (2.4 / 5 GHz) से Speed बदलती है',
 hook('SLOW', '100 Mbps Plan, Speed 5 Mbps?', 'गड़बड़ी कहाँ? Checklist', '🐢',
  'प्लान सौ {Mbps|एम बी पी एस} का, और स्पीड, पाँच? [SHORT PAUSE] [CONFIDENT] गड़बड़ी, लैपटॉप में है, वाई फ़ाई में, या कंपनी में? पाँच स्टेप में, पता कीजिए।'),
 '🤫 Wi-Fi की असली Speed', [
  card('1️⃣', 'Router Restart', ['Power बंद → 30 सेकंड → चालू'], 'पहला, राउटर का पावर बंद, तीस सेकंड रुकिए, फिर चालू।', 'स्टेप 1'),
  CMD(),
  term([['ping -t 192.168.1.1', 'Reply from 192.168.1.1: bytes=32 time=2ms TTL=64\nReply from 192.168.1.1: bytes=32 time=148ms TTL=64\nRequest timed out.\nReply from 192.168.1.1: bytes=32 time=3ms TTL=64']],
   'अब, {ping -t|पिंग, टी}, राउटर तक, लगातार। समय, बार बार उछले, या {timed out|टाइम्ड आउट} आए, तो गड़बड़ी, आपके वाई फ़ाई में है। राउटर के पास जाइए, या {5 GHz|पाँच गीगाहर्ट्ज़} चुनिए।', 'स्टेप 2 · Wi-Fi Stable? 📶', hl='Request timed out.', h=560, fs=23),
  card('🔌', 'Cable से Test', ['LAN Cable लगाकर Speed Test', 'Cable पर भी Slow → ISP को Complaint'], 'अब, लैन केबल लगाकर, स्पीड टेस्ट कीजिए। केबल पर भी धीमा, तो इंटरनेट कंपनी को, शिकायत कीजिए।', 'स्टेप 3 · Cable Test'),
  term([['netsh wlan show interfaces | findstr /C:"Receive rate" /C:"Signal" /C:"Band"', '    Band                   : 2.4 GHz\n    Receive rate (Mbps)    : 72.2\n    Signal                 : 41%']],
   'और सीक्रेट! ये लाइन बताएगी, आपका लैपटॉप, राउटर से, असल में, कितनी स्पीड पर जुड़ा है। यहाँ, सिर्फ़ बहत्तर, और सिग्नल इकतालीस प्रतिशत। प्लान नहीं, वाई फ़ाई ही धीमा है!', '🤫 Secret · Link Speed', hl='72.2', h=520, fs=22)],
 ('SPEED', '{SPEED|स्पीड}'), 'उस दोस्त', '"No internet, secured" का इलाज')

# 54 · No internet, secured
reel(54, 'No Internet Secured Fix', '"No internet, secured" का इलाज',
 {'words': ['NO INTERNET', 'Secured… पर Internet नहीं?'], 'sub': '4 Fix + Network Reset 🛠️', 'screen': '✅ CONNECTED', 'icon': '🌐', 'emoji': '🤬'},
 f'{W} · Network Reset से सारे Wi-Fi Passwords और VPN Settings हट जाती हैं · Restart होगा',
 hook('SECURED?', 'Wi-Fi: "No internet, secured"', 'जुड़ा है, पर चलता नहीं!', '🌐',
  'वाई फ़ाई पर लिखा है, {No internet, secured|नो इंटरनेट, सिक्योर्ड}? जुड़ा है, पर कुछ नहीं चलता! [SHORT PAUSE] [CONFIDENT] बाकी डिवाइस पर चल रहा है, तो गड़बड़ी, लैपटॉप में है। ये चार इलाज।'),
 '🤫 पूरा Network Reset', [
  card('📶', 'Forget → Reconnect', ['Wi-Fi पर Right-click → Forget', 'Password डालकर फिर जोड़ें'], 'पहला, वाई फ़ाई को {Forget|फ़ॉरगेट} कीजिए, और पासवर्ड डालकर, फिर जोड़िए।', 'इलाज 1'),
  ADMIN(),
  term([['ipconfig /release & ipconfig /renew & ipconfig /flushdns', 'Successfully flushed the DNS Resolver Cache.']],
   'दूसरा, {release|रिलीज़}, {renew|रिन्यू}, और {flushdns|फ़्लश डी एन एस}, एक लाइन में।', 'इलाज 2 · नया IP 🔄', hl='Successfully flushed', h=460, fs=24),
  term([['netsh interface ip set dns name="Wi-Fi" static 1.1.1.1', '']],
   'तीसरा, डी एन एस बदलकर देखिए, {1.1.1.1|एक एक एक एक}।', 'इलाज 3 · DNS बदलो', h=460, fs=24),
  win('Settings', [{'k': 'h', 't': 'Network & internet › Advanced network settings'}, {'t': 'Network reset', 'sub': 'Reset all network adapters to factory settings', 'k': 'btn', 'align': 'left', 'color': '#e11d2e'}, {'k': 'text', 't': 'Reset now → Restart'}],
   'और सीक्रेट! कुछ काम न आए, तो {Settings|सेटिंग्स}, {Advanced network settings|एडवांस्ड नेटवर्क सेटिंग्स}, {Network reset|नेटवर्क रीसेट}। सब कुछ, फ़ैक्ट्री जैसा। बस, वाई फ़ाई पासवर्ड, फिर डालना होगा।', '🤫 Secret · Network Reset', icon='⚙️')],
 ('FIX', '{FIX|फ़िक्स}'), 'उस दोस्त', 'Laptop से Hotspot चलाओ')

# 55 · Mobile hotspot
reel(55, 'Laptop Se Hotspot Chalao', 'Laptop को Wi-Fi Router बनाओ',
 {'words': ['HOTSPOT', 'Laptop = Wi-Fi Router'], 'sub': 'Mobile hotspot 📡', 'screen': '📡 2 DEVICES', 'icon': '📡', 'emoji': '🤩'},
 f'{W} · मज़बूत Password रखें · ज़रूरत न हो तो Hotspot बंद रखें',
 hook('HOTSPOT', 'Hotel में सिर्फ़ 1 LAN Cable?', 'Laptop से Wi-Fi बाँटो', '📡',
  'होटल में, सिर्फ़ एक {LAN cable|लैन केबल}, और फ़ोन में, नेट नहीं? [SHORT PAUSE] [CONFIDENT] लैपटॉप को ही, {Wi-Fi router|वाई फ़ाई राउटर} बना दीजिए।'),
 '🤫 Battery बचाने वाली Setting', [
  win('Settings', [{'k': 'h', 't': 'Network & internet › Mobile hotspot'}, {'t': 'Mobile hotspot', 'k': 'toggle', 'v': False, 'to': True}, {'t': 'Share my internet connection from', 'k': 'select', 'v': 'Ethernet'}, {'t': 'Network name', 'k': 'field', 'v': 'RAHUL-LAPTOP'}],
   '{Settings|सेटिंग्स}, {Network and internet|नेटवर्क एंड इंटरनेट}, {Mobile hotspot|मोबाइल हॉटस्पॉट}। ऊपर का बटन ऑन कीजिए। इंटरनेट कहाँ से बाँटना है, वो चुनिए।', 'स्टेप 1 · Hotspot ON 📡', icon='⚙️', side=['Home', 'System', 'Bluetooth & devices', 'Network & internet'], sideSel=3),
  win('Edit network info', [{'t': 'Network name', 'k': 'field', 'v': 'RAHUL-LAPTOP', 'to': 'Rahul_Hotspot'}, {'t': 'Network password', 'k': 'field', 'v': '', 'to': 'Strong@Pass26'}, {'t': 'Save', 'k': 'btn'}],
   '{Edit|एडिट} में, नाम, और एक मज़बूत पासवर्ड रखिए, फिर {Save|सेव}।', 'स्टेप 2 · नाम + Password 🔑', icon='📡'),
  card('📱', 'जोड़ो', ['फ़ोन में Wi-Fi → Rahul_Hotspot', 'Settings में दिखेगा: Devices connected 1 of 8'], 'अब फ़ोन में, ये वाई फ़ाई जोड़िए। सेटिंग्स में, जुड़े हुए डिवाइस भी दिखेंगे।', 'स्टेप 3 · Connect'),
  win('Settings', [{'k': 'h', 't': 'Mobile hotspot › Power saving'}, {'t': 'When no devices are connected, automatically turn off mobile hotspot', 'k': 'toggle', 'v': False, 'to': True}],
   'और सीक्रेट! {Power saving|पावर सेविंग} ऑन कीजिए। कोई जुड़ा नहीं, तो हॉटस्पॉट, खुद बंद। बैटरी भी बचेगी, और सुरक्षा भी।', '🤫 Secret · Auto Off', icon='⚙️')],
 ('HOTSPOT', '{HOTSPOT|हॉटस्पॉट}'), 'घूमने वाले दोस्त', 'आपका PC किससे बात कर रहा है?')
print('ok')
