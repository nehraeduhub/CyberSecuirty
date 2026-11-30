import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *
LX = 'Ubuntu 22.04 / 24.04 · sudo वाले User से · Server पर बदलाव से पहले Backup / Snapshot लें'
def sh(lines, vo, head, **k): return term(lines, vo, head, **{'shell': 'bash', 'title': 'ravi@ubuntu: ~', **k})
OPEN = lambda: keys(['Ctrl', 'Alt', 'T'], 'Terminal खुलेगा', '{Ubuntu|उबुंटू} में, {Ctrl|कंट्रोल}, {Alt|ऑल्ट}, और {T|टी}। टर्मिनल खुल गया।', head='स्टेप 1 · Terminal')
LINUX = '{Linux|लिनक्स}'

# 81 · Navigation
reel(81, 'Linux Pehla Din', 'pwd · ls · cd — Linux की ABC',
 {'words': ['LINUX', 'पहला दिन: ABC'], 'sub': 'pwd · ls · cd 🐧', 'screen': '🐧 $ pwd', 'icon': '🐧', 'emoji': '🤓'},
 LX,
 hook('LINUX', '90% Servers Linux पर चलते हैं', 'आज से सीखना शुरू', '🐧',
  'दुनिया के ज़्यादातर सर्वर, {Linux|लिनक्स} पर चलते हैं। आई टी में आगे बढ़ना है, तो लिनक्स, ज़रूरी है। [SHORT PAUSE] [CONFIDENT] पहला दिन, तीन कमांड।'),
 '🤫 पिछले Folder में वापस', [
  OPEN(),
  sh([['pwd', '/home/ravi'], ['ls -l', 'total 12\ndrwxr-xr-x 2 ravi ravi 4096 Nov 30 09:10 Documents\ndrwxr-xr-x 2 ravi ravi 4096 Nov 30 09:10 Downloads\n-rw-r--r-- 1 ravi ravi  220 Nov 30 09:10 notes.txt']],
   '{pwd|पी डब्ल्यू डी}, यानी, अभी मैं कहाँ हूँ। फिर, {ls -l|एल एस, एल}, यानी, यहाँ क्या क्या है। {d|डी} से शुरू, तो फ़ोल्डर।', 'स्टेप 2 · कहाँ हूँ? 📍', h=640, fs=23),
  sh([['cd /var/log', ''], ['ls -lh', 'total 2.1M\n-rw-r----- 1 syslog adm 412K Nov 30 09:12 auth.log\n-rw-r----- 1 syslog adm 1.6M Nov 30 09:12 syslog']],
   '{cd|सी डी}, यानी फ़ोल्डर बदलो। {cd /var/log|सी डी, स्लैश वार, स्लैश लॉग}, जहाँ सर्वर की सारी डायरी रहती है। और {h|एच}, यानी, साइज़ इंसानों वाली भाषा में।', 'स्टेप 3 · cd 🚶', h=560, fs=23, endp='ravi@ubuntu:/var/log$ '),
  sh([['cd -', '/home/ravi']],
   'और सीक्रेट! {cd minus|सी डी, माइनस}। जिस फ़ोल्डर से आए थे, सीधा वहीं वापस। जैसे, टीवी का, {previous channel|प्रीवियस चैनल}!', '🤫 Secret · cd -', h=460)],
 ('LINUX', '{LINUX|लिनक्स}'), 'लिनक्स सीखने वाले दोस्त', 'Permission denied? chmod समझो', os_='ubuntu')

# 82 · chmod
reel(82, 'Permission Denied Fix', 'chmod · rwx · 755 का मतलब',
 {'words': ['chmod', '"Permission denied" Fix'], 'sub': 'rwx = 7 · 755 🔢', 'screen': '🔢 755', 'icon': '🔑', 'emoji': '😤'},
 LX + ' · chmod 777 कभी न करें — सबको सब कुछ दे देता है',
 hook('DENIED', 'Script चलाई: Permission denied', 'chmod का खेल समझो', '🔑',
  'अपनी ही स्क्रिप्ट चलाई, और लिनक्स बोला, {Permission denied|परमिशन डिनाइड}? [SHORT PAUSE] [CONFIDENT] {chmod|चैमॉड} का खेल समझिए।'),
 '🤫 Numbers में Permission', [
  OPEN(),
  sh([['ls -l backup.sh', '-rw-r--r-- 1 ravi ravi 120 Nov 30 09:20 backup.sh'], ['./backup.sh', 'bash: ./backup.sh: Permission denied']],
   'देखिए, {rw|आर डब्ल्यू}, यानी, पढ़ो और लिखो। पर {x|एक्स} नहीं, यानी, चलाने की इजाज़त नहीं।', 'स्टेप 2 · x नहीं है ❌', hl='Permission denied', h=520, fs=23),
  sh([['chmod +x backup.sh', ''], ['./backup.sh', 'Backup started... done ✅']],
   'लिखिए, {chmod +x|चैमॉड, प्लस एक्स}। अब, चल गया!', 'स्टेप 3 · chmod +x ✅', h=460, fs=24),
  card('🔢', 'Numbers का Formula', ['r = 4 · w = 2 · x = 1', '7 = rwx · 5 = r-x · 4 = r--', '755 = Owner सब · बाकी पढ़ें + चलाएँ'],
   'और सीक्रेट! नंबर वाला फ़ॉर्मूला। आर चार, डब्ल्यू दो, एक्स एक। सात, यानी सब कुछ। पाँच, पढ़ो और चलाओ। तो, {chmod 755|चैमॉड, सात पाँच पाँच}। मालिक को सब, बाकियों को, पढ़ने और चलाने की इजाज़त। पर सात सात सात, कभी नहीं!', '🤫 Secret · 755 Formula')],
 ('CHMOD', '{CHMOD|चैमॉड}'), 'लिनक्स सीखने वाले दोस्त', 'Linux में नया User बनाओ', os_='ubuntu')

# 83 · Users & ownership
reel(83, 'Linux Naya User', 'useradd · passwd · chown',
 {'words': ['USERADD', 'Linux में नया User'], 'sub': 'useradd · chown 👤', 'screen': '👤 uid=1001', 'icon': '👤', 'emoji': '😎'},
 LX,
 hook('USER', 'Server पर सब root से काम करते हैं?', 'हर इंसान का अलग User', '👤',
  'सर्वर पर, सब लोग, एक ही {root|रूट} अकाउंट से काम करते हैं? किसने क्या बदला, पता ही नहीं चलता। [SHORT PAUSE] [CONFIDENT] हर इंसान का, अलग यूज़र बनाइए।'),
 '🤫 User की पूरी Detail', [
  OPEN(),
  sh([['sudo useradd -m -s /bin/bash amit', ''], ['sudo passwd amit', 'New password: \nRetype new password: \npasswd: password updated successfully']],
   'लिखिए, {sudo useradd -m -s /bin/bash amit|सूडो यूज़र ऐड, एम, एस, बिन बैश, अमित}। {m|एम}, यानी होम फ़ोल्डर भी बनाओ। फिर {passwd|पासवर्ड} से, पासवर्ड।', 'स्टेप 2 · useradd 👤', hl='updated successfully', h=560, fs=23),
  sh([['sudo chown -R amit:amit /srv/project', ''], ['ls -ld /srv/project', 'drwxr-xr-x 2 amit amit 4096 Nov 30 10:02 /srv/project']],
   'अब, फ़ोल्डर का मालिक बदलिए। {chown -R amit:amit|चाउन, आर, अमित कोलन अमित}। {R|आर} यानी, अंदर की हर फ़ाइल।', 'स्टेप 3 · chown 🏠', h=520, fs=23),
  sh([['id amit', 'uid=1001(amit) gid=1001(amit) groups=1001(amit),27(sudo)']],
   'और सीक्रेट! {id amit|आई डी, अमित}। यूज़र का नंबर, और वो किन ग्रुप्स में है, एक लाइन में।', '🤫 Secret · id', hl='uid=1001(amit)', h=460, fs=24)],
 ('USER', '{USER|यूज़र}'), 'लिनक्स सीखने वाले दोस्त', 'User को sudo की ताक़त दो', os_='ubuntu')

# 84 · sudo
reel(84, 'User Ko Sudo Power', 'usermod -aG sudo',
 {'words': ['SUDO', 'User को Admin Power'], 'sub': 'usermod -aG sudo ⚡', 'screen': '⚡ sudo ✅', 'icon': '⚡', 'emoji': '🦸'},
 LX + ' · -aG में "a" ज़रूर लगाएँ, वरना User बाकी Groups से हट जाएगा',
 hook('SUDO', '"amit is not in the sudoers file"?', 'Admin Power दो', '⚡',
  'नए यूज़र ने, {sudo|सूडो} लगाया, और जवाब आया, {not in the sudoers file|नॉट इन द सूडोअर्स फ़ाइल}? [SHORT PAUSE] [CONFIDENT] उसे, एडमिन की ताक़त, सही तरीके से दीजिए।'),
 '🤫 मेरे पास कौन सी Power?', [
  OPEN(),
  sh([['sudo usermod -aG sudo amit', ''], ['groups amit', 'amit : amit sudo']],
   'लिखिए, {sudo usermod -aG sudo amit|सूडो यूज़र मॉड, ए जी, सूडो, अमित}। ध्यान रहे, {a|ए} ज़रूर, वरना, अमित, बाकी सारे ग्रुप्स से, बाहर हो जाएगा!', 'स्टेप 2 · -aG sudo ⚡', hl='sudo', h=520, fs=23),
  card('🔄', 'Logout → Login', ['Group बदलाव नए Login पर लागू', 'अब amit: sudo apt update ✅'], 'अमित, एक बार लॉग आउट करके, फिर लॉग इन करे। अब, सूडो, चल जाएगा।', 'स्टेप 3 · फिर Login'),
  sh([['sudo -l', 'User amit may run the following commands on ubuntu:\n    (ALL : ALL) ALL']],
   'और सीक्रेट! {sudo -l|सूडो, एल}। आपको, कौन कौन सी कमांड, एडमिन बनकर, चलाने की इजाज़त है, पूरी लिस्ट।', '🤫 Secret · sudo -l', h=460, fs=24, title='amit@ubuntu: ~', endp='amit@ubuntu:~$ ')],
 ('SUDO', '{SUDO|सूडो}'), 'लिनक्स सीखने वाले दोस्त', 'Software Install: apt', os_='ubuntu')

# 85 · apt
reel(85, 'Linux Software Install', 'apt update · install · autoremove',
 {'words': ['APT', 'Linux में Software Install'], 'sub': 'apt update · install 📦', 'screen': '📦 INSTALLED', 'icon': '📦', 'emoji': '😃'},
 LX,
 hook('APT', 'Linux में .exe नहीं चलता', 'तो Software कैसे डालें?', '📦',
  'लिनक्स में, {setup.exe|सेटअप डॉट ई एक्स ई} नहीं चलता। तो सॉफ़्टवेयर, डालते कैसे हैं? [SHORT PAUSE] [CONFIDENT] {apt|ऐप्ट}, लिनक्स का ऐप स्टोर है।'),
 '🤫 कचरा साफ़ करो', [
  OPEN(),
  sh([['sudo apt update', 'Hit:1 http://archive.ubuntu.com/ubuntu noble InRelease\nGet:2 http://security.ubuntu.com/ubuntu noble-security InRelease [126 kB]\nReading package lists... Done\n12 packages can be upgraded.']],
   'पहले, {sudo apt update|सूडो ऐप्ट अपडेट}। ये, नई लिस्ट लाता है, कि क्या क्या उपलब्ध है।', 'स्टेप 2 · update 🔄', h=560, fs=22),
  sh([['sudo apt install htop -y', 'Reading package lists... Done\nThe following NEW packages will be installed:\n  htop\nSetting up htop (3.3.0-4) ...']],
   'अब, {sudo apt install htop|सूडो ऐप्ट इंस्टॉल, एच टॉप}। {y|वाई}, यानी, हर सवाल का जवाब, हाँ।', 'स्टेप 3 · install 📦', hl='Setting up htop', h=560, fs=23),
  sh([['sudo apt autoremove -y', 'The following packages will be REMOVED:\n  linux-image-6.8.0-31-generic  libllvm17\n0 upgraded, 0 newly installed, 2 to remove.\nAfter this operation, 512 MB disk space will be freed.']],
   'और सीक्रेट! {sudo apt autoremove|सूडो ऐप्ट ऑटो रिमूव}। पुराने, बेकार पैकेज साफ़। यहाँ, पाँच सौ बारह एम बी, ख़ाली!', '🤫 Secret · autoremove', hl='512 MB', h=560, fs=22)],
 ('APT', '{APT|ऐप्ट}'), 'लिनक्स सीखने वाले दोस्त', 'Service Start / Stop: systemctl', os_='ubuntu')

# 86 · systemctl
reel(86, 'Linux Service Control', 'systemctl status · start · enable',
 {'words': ['SYSTEMCTL', 'Service Start / Stop'], 'sub': 'status · enable ⚙️', 'screen': '⚙️ active (running)', 'icon': '⚙️', 'emoji': '😎'},
 LX,
 hook('DOWN?', 'Website Down! Nginx चल रहा है?', 'systemctl से पूछो', '⚙️',
  'वेबसाइट बंद! सर्वर पर, {nginx|एन्जिन एक्स} चल रहा है, या नहीं? [SHORT PAUSE] [CONFIDENT] {systemctl|सिस्टम सी टी एल}, सर्विसेज़ का रिमोट कंट्रोल है।'),
 '🤫 सारी Failed Services', [
  OPEN(),
  sh([['sudo systemctl status nginx', '● nginx.service - A high performance web server\n     Loaded: loaded (/usr/lib/systemd/system/nginx.service; disabled)\n     Active: inactive (dead) since Mon 2026-11-30 09:41:12 IST']],
   'लिखिए, {systemctl status nginx|सिस्टम सी टी एल स्टेटस, एन्जिन एक्स}। {inactive dead|इनएक्टिव, डेड}, यानी बंद पड़ा है।', 'स्टेप 2 · status 🔍', hl='inactive (dead)', h=520, fs=22),
  sh([['sudo systemctl start nginx', ''], ['sudo systemctl enable nginx', 'Created symlink /etc/systemd/system/multi-user.target.wants/nginx.service'], ['systemctl is-active nginx', 'active']],
   '{start|स्टार्ट}, यानी अभी चालू। और {enable|इनेबल}, यानी, सर्वर रीस्टार्ट हो, तो भी, अपने आप चालू।', 'स्टेप 3 · start + enable ✅', hl='active', h=600, fs=22),
  sh([['systemctl --failed', '  UNIT              LOAD   ACTIVE SUB    DESCRIPTION\n● mysql.service     loaded failed failed MySQL Community Server\n\n1 loaded units listed.']],
   'और सीक्रेट! {systemctl --failed|सिस्टम सी टी एल, फ़ेल्ड}। सर्वर की, जितनी भी सर्विसेज़ फेल हैं, सब एक लिस्ट में।', '🤫 Secret · --failed', hl='failed', h=520, fs=22)],
 ('SERVICE', '{SERVICE|सर्विस}'), 'लिनक्स सीखने वाले दोस्त', 'Linux में IP देखो: ip a', os_='ubuntu')

# 87 · ip a / ss
reel(87, 'Linux Me IP Dekho', 'ip a · ip route · ss -tulpn',
 {'words': ['ip a', 'ifconfig गया, ip आया'], 'sub': 'ip a · ss -tulpn 🌐', 'screen': '🌐 192.168.1.50', 'icon': '🌐', 'emoji': '🤓'},
 LX,
 hook('ifconfig?', '"ifconfig: command not found"?', 'नया तरीका: ip', '🌐',
  'लिनक्स में, {ifconfig|इफ़ कॉन्फ़िग} लिखा, और जवाब, {command not found|कमांड नॉट फ़ाउंड}? [SHORT PAUSE] [CONFIDENT] नए लिनक्स में, {ip|आई पी} कमांड है।'),
 '🤫 कौन सा Port खुला है?', [
  OPEN(),
  sh([['ip -br a', 'lo               UNKNOWN        127.0.0.1/8 ::1/128\nens33            UP             192.168.1.50/24 fe80::20c:29ff:fe4a:1b2c/64']],
   'लिखिए, {ip -br a|आई पी, बी आर, ए}। {br|बी आर}, यानी, छोटा और साफ़। ये रहा, आपका आई पी, {192.168.1.50|एक नौ दो, एक छह आठ, एक, पचास}।', 'स्टेप 2 · ip a 🌐', hl='192.168.1.50/24', h=460, fs=22),
  sh([['ip route', 'default via 192.168.1.1 dev ens33 proto static\n192.168.1.0/24 dev ens33 proto kernel scope link src 192.168.1.50']],
   'और {ip route|आई पी रूट}। {default via|डिफ़ॉल्ट वाया}, यानी, आपका गेटवे।', 'स्टेप 3 · Gateway 🧭', hl='default via 192.168.1.1', h=460, fs=22),
  sh([['sudo ss -tulpn', 'Netid State  Local Address:Port  Process\ntcp   LISTEN 0.0.0.0:22          users:(("sshd",pid=812))\ntcp   LISTEN 0.0.0.0:80          users:(("nginx",pid=1290))\ntcp   LISTEN 127.0.0.1:3306      users:(("mysqld",pid=944))']],
   'और सीक्रेट! {sudo ss -tulpn|सूडो, एस एस, टी यू एल पी एन}। सर्वर पर, कौन सा पोर्ट खुला है, और कौन सा प्रोग्राम, उसे खोले बैठा है।', '🤫 Secret · ss -tulpn', h=560, fs=21)],
 ('IP', '{IP|आई पी}'), 'लिनक्स सीखने वाले दोस्त', 'Linux Server का Static IP', os_='ubuntu')

# 88 · netplan
NP = 'network:\n  version: 2\n  ethernets:\n    ens33:\n      addresses: [192.168.1.50/24]\n      routes:\n        - to: default\n          via: 192.168.1.1\n      nameservers:\n        addresses: [1.1.1.1, 8.8.8.8]'
reel(88, 'Linux Static IP Netplan', 'netplan · Static IP · netplan try',
 {'words': ['NETPLAN', 'Server का पक्का IP'], 'sub': 'netplan try 🛟', 'screen': '🛟 AUTO ROLLBACK', 'icon': '📌', 'emoji': '😅'},
 LX + ' · YAML में Spaces ही चलेंगे, Tab नहीं · Remote पर हैं तो netplan try ज़रूर',
 hook('LOCKOUT', 'Remote Server का IP बदला…', 'और Connection ही कट गया! 😱', '📌',
  'रिमोट सर्वर का आई पी बदला, एक गलती, और कनेक्शन कट! अब, सर्वर रूम तक जाना पड़ेगा? [SHORT PAUSE] [CONFIDENT] सही तरीका, और एक सेफ़्टी नेट।'),
 '🤫 Auto Rollback', [
  OPEN(),
  sh([['sudo nano /etc/netplan/01-netcfg.yaml', ''], ['cat /etc/netplan/01-netcfg.yaml', NP]],
   '{netplan|नेटप्लान} की फ़ाइल खोलिए, और आई पी, गेटवे, और डी एन एस लिखिए। ध्यान रहे, {YAML|यामल} में, सिर्फ़ स्पेस, टैब नहीं।', 'स्टेप 2 · YAML लिखो 📝', h=700, fs=22),
  sh([['sudo netplan apply', ''], ['ip -br a', 'ens33            UP             192.168.1.50/24']],
   'फिर, {sudo netplan apply|सूडो नेटप्लान अप्लाई}। आई पी, पक्का।', 'स्टेप 3 · apply ✅', hl='192.168.1.50/24', h=460, fs=23),
  sh([['sudo netplan try', 'Do you want to keep these settings?\n\nPress ENTER before the timeout to accept the new configuration\n\nChanges will revert in 118 seconds']],
   'और सीक्रेट! अप्लाई की जगह, {netplan try|नेटप्लान ट्राई}। एक सौ बीस सेकंड में, आपने {Enter|एंटर} नहीं दबाया, तो पुरानी सेटिंग, अपने आप वापस। कनेक्शन कटा, तो भी, सर्वर खुद बचा लेगा!', '🤫 Secret · netplan try', hl='revert in 118 seconds', h=520, fs=23)],
 ('NETPLAN', '{NETPLAN|नेटप्लान}'), 'लिनक्स सीखने वाले दोस्त', 'Linux Firewall: ufw', os_='ubuntu')

# 89 · ufw
reel(89, 'Linux Firewall UFW', 'ufw allow · enable · limit',
 {'words': ['UFW', 'Linux Server की दीवार'], 'sub': 'ufw · 3 Commands 🧱', 'screen': '🧱 Status: active', 'icon': '🧱', 'emoji': '😎'},
 LX + ' · ⚠️ enable से पहले SSH (22) Allow करें, वरना Remote Connection कट जाएगा',
 hook('UFW', 'Server Internet पर खुला पड़ा है?', 'दीवार खड़ी करो', '🧱',
  'आपका लिनक्स सर्वर, इंटरनेट पर, बिना दीवार के खड़ा है? [SHORT PAUSE] [CONFIDENT] {ufw|यू एफ़ डब्ल्यू}, तीन कमांड में, {firewall|फ़ायरवॉल}।'),
 '🤫 Password Guessing पर Limit', [
  OPEN(),
  sh([['sudo ufw allow 22/tcp', 'Rules updated\nRules updated (v6)'], ['sudo ufw allow 80,443/tcp', 'Rules updated'], ['sudo ufw enable', 'Command may disrupt existing ssh connections. Proceed with operation (y|n)? y\nFirewall is active and enabled on system startup']],
   'सबसे पहले, {allow 22|अलाउ, बाईस}, यानी {SSH|एस एस एच}। वरना, ख़ुद ही, बाहर लॉक हो जाएँगे! फिर वेबसाइट के पोर्ट, और {enable|इनेबल}।', 'स्टेप 2 · पहले 22, फिर enable ⚠️', hl='Firewall is active', h=640, fs=22),
  sh([['sudo ufw status numbered', 'Status: active\n\n     To                         Action      From\n     --                         ------      ----\n[ 1] 22/tcp                     ALLOW IN    Anywhere\n[ 2] 80,443/tcp                 ALLOW IN    Anywhere']],
   'जाँचिए, {ufw status numbered|यू एफ़ डब्ल्यू स्टेटस, नंबर्ड}। सिर्फ़ ये पोर्ट खुले हैं, बाकी सब बंद।', 'स्टेप 3 · status ✅', hl='Status: active', h=600, fs=22),
  sh([['sudo ufw limit 22/tcp', 'Rule updated\nRule updated (v6)']],
   'और सीक्रेट! {ufw limit 22|यू एफ़ डब्ल्यू लिमिट, बाईस}। कोई, तीस सेकंड में, छह से ज़्यादा बार, एस एस एच लॉग इन की कोशिश करे, तो ब्लॉक! पासवर्ड गेस करने वालों का, इलाज।', '🤫 Secret · limit', h=460, fs=23)],
 ('UFW', '{UFW|यू एफ़ डब्ल्यू}'), 'लिनक्स वाले दोस्त', 'Password के बिना SSH Login', os_='ubuntu')

# 90 · SSH keys
reel(90, 'SSH Bina Password', 'ssh-keygen · ssh-copy-id',
 {'words': ['SSH KEY', 'Password के बिना Login'], 'sub': 'ssh-keygen 🔐', 'screen': '🔐 KEY LOGIN', 'icon': '🔐', 'emoji': '🤯'},
 LX + ' · Private Key (id_ed25519) किसी को न दें · Password Login बंद करने से पहले Key Login टेस्ट करें',
 hook('NO PASS', 'Hackers रोज़ SSH Password Guess करते हैं', 'Key से Login करो', '🔐',
  'इंटरनेट पर खुले सर्वर्स पर, रोज़ हज़ारों बार, पासवर्ड गेस होते हैं। [SHORT PAUSE] [CONFIDENT] पासवर्ड छोड़िए, {SSH key|एस एस एच की} से लॉग इन कीजिए। ज़्यादा सुरक्षित, और आसान।'),
 '🤫 Password Login बंद', [
  OPEN(),
  sh([['ssh-keygen -t ed25519', 'Generating public/private ed25519 key pair.\nEnter file in which to save the key (/home/ravi/.ssh/id_ed25519):\nYour identification has been saved in /home/ravi/.ssh/id_ed25519\nYour public key has been saved in /home/ravi/.ssh/id_ed25519.pub']],
   'अपने कंप्यूटर पर, {ssh-keygen -t ed25519|एस एस एच की जेन, टी, ई डी पच्चीस पाँच एक नौ}। दो चाबियाँ बनीं। प्राइवेट, आपके पास, और पब्लिक, सर्वर के लिए।', 'स्टेप 2 · Key बनाओ 🔑', h=600, fs=22),
  sh([['ssh-copy-id ravi@192.168.1.50', "Number of key(s) added: 1\n\nNow try logging into the machine, with:   \"ssh 'ravi@192.168.1.50'\""], ['ssh ravi@192.168.1.50', 'Welcome to Ubuntu 24.04 LTS']],
   'अब, {ssh-copy-id|एस एस एच कॉपी आई डी}, और सर्वर। आख़िरी बार पासवर्ड, फिर, एस एस एच लिखते ही, सीधा अंदर!', 'स्टेप 3 · Copy + Login ✅', hl='Welcome to Ubuntu', h=600, fs=22),
  sh([["sudo sed -i 's/^#\\?PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config", ''], ['sudo systemctl restart ssh', '']],
   'और सीक्रेट! सर्वर पर, {PasswordAuthentication no|पासवर्ड ऑथेंटिकेशन, नो}, और एस एस एच रीस्टार्ट। अब, पासवर्ड से कोई घुस ही नहीं सकता। पर पहले, की वाला लॉग इन, ज़रूर टेस्ट कर लीजिए!', '🤫 Secret · Password Off', h=520, fs=22, title='ravi@server: ~', endp='ravi@server:~$ ')],
 ('SSH', '{SSH|एस एस एच}'), 'लिनक्स वाले दोस्त', 'Disk Full! कौन सा Folder भारी?', os_='ubuntu')

# 91 · df / du
reel(91, 'Disk Full Kaun Bhari', 'df -h · du -sh | sort -h',
 {'words': ['DISK 100%', 'कौन सा Folder भारी?'], 'sub': 'df · du · sort 💽', 'screen': '💽 /var/log 18G', 'icon': '💽', 'emoji': '😱'},
 LX + ' · Logs मिटाने से पहले देखें — journalctl --vacuum-time से सुरक्षित सफ़ाई',
 hook('100%', 'Server: No space left on device', 'कौन सा Folder भारी?', '💽',
  'सर्वर पर एरर, {No space left on device|नो स्पेस लेफ़्ट ऑन डिवाइस}। डिस्क, सौ प्रतिशत भरी! [SHORT PAUSE] [CONFIDENT] चोर फ़ोल्डर, कैसे पकड़ें?'),
 '🤫 Top 5 भारी Folders', [
  OPEN(),
  sh([['df -h', 'Filesystem      Size  Used Avail Use% Mounted on\n/dev/sda2        50G   49G  1.0G  98% /\ntmpfs           2.0G     0  2.0G   0% /dev/shm']],
   'पहले, {df -h|डी एफ़, एच}। कौन सी डिस्क, कितनी भरी। यहाँ, रूट, अट्ठानवे प्रतिशत!', 'स्टेप 2 · df -h 💽', hl='98%', h=460, fs=23),
  sh([['sudo du -sh /var/* | sort -h', '4.0K\t/var/mail\n1.2G\t/var/cache\n2.1G\t/var/lib\n18G\t/var/log']],
   'अब, {du -sh|डी यू, एस एच}, और {sort -h|सॉर्ट, एच}। हर फ़ोल्डर का साइज़, छोटे से बड़ा। सबसे नीचे, असली चोर, {var log|वार लॉग}, अठारह जी बी!', 'स्टेप 3 · du + sort 🔍', hl='18G', h=520, fs=23),
  sh([['sudo journalctl --vacuum-time=7d', 'Vacuuming done, freed 14.2G of archived journals from /var/log/journal.']],
   'और सीक्रेट! {journalctl --vacuum-time=7d|जर्नल सी टी एल, वैक्यूम टाइम, सात डी}। सात दिन से पुराने लॉग्स, सुरक्षित तरीके से साफ़। चौदह जी बी, वापस!', '🤫 Secret · Log Vacuum', hl='freed 14.2G', h=460, fs=23)],
 ('DISK', '{DISK|डिस्क}'), 'लिनक्स वाले दोस्त', 'कौन सा Process RAM खा रहा है?', os_='ubuntu')

# 92 · processes
reel(92, 'Linux Process Kill', 'top · ps --sort · kill',
 {'words': ['RAM 99%', 'कौन Process खा रहा?'], 'sub': 'ps · kill 🔪', 'screen': '🔪 KILLED', 'icon': '🔪', 'emoji': '😤'},
 LX + ' · kill -9 आख़िरी उपाय — पहले सामान्य kill से बंद करें',
 hook('SLOW', 'Server अचानक बहुत Slow?', 'भारी Process पकड़ो', '🔪',
  'सर्वर अचानक, बहुत धीमा? कोई प्रोसेस, सारी {RAM|रैम} खा रहा है। [SHORT PAUSE] [CONFIDENT] पकड़िए, और बंद कीजिए।'),
 '🤫 Top 5 RAM खाने वाले', [
  OPEN(),
  sh([['top -o %MEM', 'top - 10:12:01 up 12 days,  load average: 4.21, 3.90, 3.10\n    PID USER      %CPU  %MEM COMMAND\n   2241 www-data  96.0  71.2 php-fpm\n    944 mysql      4.1   9.8 mysqld']],
   '{top|टॉप}, यानी, लाइव टास्क मैनेजर। {o MEM|ओ, मेम}, यानी, रैम के हिसाब से। सबसे ऊपर, {PID|पी आई डी} बाईस इकतालीस, इकहत्तर प्रतिशत रैम!', 'स्टेप 2 · top 📊', hl='71.2', h=520, fs=22),
  sh([['kill 2241', ''], ['ps -p 2241', '    PID TTY          TIME CMD']],
   '{q|क्यू} से बाहर आइए, और {kill 2241|किल, बाईस इकतालीस}। ये, प्रोसेस को, आराम से बंद होने को कहता है। न माने, तब, {kill -9|किल, नाइन}।', 'स्टेप 3 · kill 🔪', h=460, fs=23),
  sh([['ps aux --sort=-%mem | head -5', 'USER       PID %CPU %MEM    VSZ   RSS COMMAND\nwww-data  2241 96.0 71.2 4.1G  2.8G php-fpm: pool www\nmysql      944  4.1  9.8 1.9G  390M /usr/sbin/mysqld\nroot       812  0.0  0.3  15M   12M sshd: /usr/sbin/sshd']],
   'और सीक्रेट! {ps aux --sort=-%mem|पी एस, ए यू एक्स, सॉर्ट, माइनस मेम}, और {head -5|हेड, पाँच}। सबसे ज़्यादा रैम खाने वाले, टॉप पाँच, एक झटके में।', '🤫 Secret · Top 5', h=560, fs=21)],
 ('KILL', '{KILL|किल}'), 'लिनक्स वाले दोस्त', 'Hacker ने Login की कोशिश की? Logs पढ़ो', os_='ubuntu')

# 93 · logs
reel(93, 'Linux Logs Padho', 'grep · journalctl · Failed password',
 {'words': ['ATTACK?', 'कौन Login Try कर रहा?'], 'sub': 'grep auth.log 🕵️', 'screen': '🕵️ 1,284 FAILED', 'icon': '🕵️', 'emoji': '😨'},
 LX + ' · अनजान IP बार-बार दिखे तो ufw / fail2ban से Block करें',
 hook('1284', 'आपके Server पर कल 1284 Failed Logins!', 'Logs में सबूत है', '🕵️',
  'क्या आप जानते हैं, आपके सर्वर पर, कल रात, हज़ार से ज़्यादा बार, कोई अंदर घुसने की कोशिश कर रहा था? [SHORT PAUSE] [CONFIDENT] {logs|लॉग्स} में, सबूत है।'),
 '🤫 कौन से IP सबसे ज़्यादा?', [
  OPEN(),
  sh([['sudo grep "Failed password" /var/log/auth.log | tail -3', 'Nov 30 02:14:51 ubuntu sshd[3021]: Failed password for root from 203.0.113.77 port 51122 ssh2\nNov 30 02:14:53 ubuntu sshd[3021]: Failed password for root from 203.0.113.77 port 51122 ssh2\nNov 30 02:14:58 ubuntu sshd[3024]: Failed password for invalid user admin from 198.51.100.9 port 40210 ssh2']],
   'लिखिए, {grep|ग्रेप}, {Failed password|फ़ेल्ड पासवर्ड}, {auth.log|ऑथ डॉट लॉग} में, और आख़िरी तीन लाइनें। देखिए, रात दो बजे, {root|रूट} बनकर, कोई घुसने की कोशिश!', 'स्टेप 2 · grep 🔍', hl='Failed password', h=600, fs=21),
  sh([['journalctl -u ssh --since "1 hour ago" | tail -3', 'Nov 30 10:02:11 ubuntu sshd[4410]: Accepted publickey for ravi from 192.168.1.7 port 52211\nNov 30 10:05:40 ubuntu sshd[4471]: Connection closed by 198.51.100.9 port 40991']],
   'और {journalctl -u ssh|जर्नल सी टी एल, यू, एस एस एच}, पिछले एक घंटे का। {Accepted|एक्सेप्टेड}, यानी सही लॉग इन।', 'स्टेप 3 · journalctl 📜', hl='Accepted publickey', h=520, fs=21),
  sh([['sudo grep "Failed password" /var/log/auth.log | grep -oE "from [0-9.]+" | sort | uniq -c | sort -rn | head -3', '    912 from 203.0.113.77\n    301 from 198.51.100.9\n     71 from 192.0.2.44']],
   'और सीक्रेट! ये एक लाइन, बताएगी, किस आई पी ने, कितनी बार, कोशिश की। सबसे ऊपर, नौ सौ बारह बार! अब, इसे, फ़ायरवॉल में ब्लॉक कीजिए।', '🤫 Secret · Top Attackers', hl='912', h=560, fs=21)],
 ('LOGS', '{LOGS|लॉग्स}'), 'लिनक्स वाले दोस्त', 'Backup बनाओ और दूसरे Server पर भेजो', music='tension', os_='ubuntu')

# 94 · tar + scp + rsync
reel(94, 'Linux Backup Aur Copy', 'tar -czvf · scp · rsync',
 {'words': ['BACKUP', 'Zip बनाओ, Server भेजो'], 'sub': 'tar · scp · rsync 📦', 'screen': '📦 backup.tar.gz', 'icon': '📦', 'emoji': '😎'},
 LX,
 hook('BACKUP', 'Server का Backup कैसे लें?', 'tar + scp, बस दो Commands', '📦',
  'सर्वर का डेटा, उड़ गया, तो? [SHORT PAUSE] [CONFIDENT] दो कमांड। पहले, एक {zip|ज़िप} बनाइए, फिर, दूसरे सर्वर पर भेजिए।'),
 '🤫 टूटा Transfer फिर से', [
  OPEN(),
  sh([['tar -czvf backup-2026-11-30.tar.gz /srv/data', 'tar: Removing leading `/\' from member names\n/srv/data/\n/srv/data/clients.csv\n/srv/data/invoices/'], ['ls -lh backup-2026-11-30.tar.gz', '-rw-rw-r-- 1 ravi ravi 412M Nov 30 10:20 backup-2026-11-30.tar.gz']],
   'लिखिए, {tar -czvf|टार, सी ज़ेड वी एफ़}। {c|सी} यानी बनाओ, {z|ज़ेड} यानी दबाओ, और फ़ाइल का नाम। पूरा फ़ोल्डर, एक फ़ाइल में।', 'स्टेप 2 · tar 📦', h=600, fs=22),
  sh([['scp backup-2026-11-30.tar.gz ravi@192.168.1.60:/backups/', 'backup-2026-11-30.tar.gz            100%  412MB  98.4MB/s   00:04']],
   'अब, {scp|एस सी पी}, फ़ाइल, और दूसरे सर्वर का पता। चार सेकंड में, पहुँच गई!', 'स्टेप 3 · scp 🚀', hl='100%', h=460, fs=22),
  sh([['rsync -avz --progress /srv/data/ ravi@192.168.1.60:/backups/data/', 'sending incremental file list\ninvoices/nov.pdf\n     2,412,880 100%   18.2MB/s    0:00:00\nsent 2.41M bytes  received 112 bytes\ntotal size is 1.2G  speedup is 498.13']],
   'और सीक्रेट! {rsync|आर सिंक}। ये, सिर्फ़ बदली हुई फ़ाइलें भेजता है, और बीच में टूटे, तो वहीं से शुरू। रोज़ के बैकअप के लिए, सबसे बढ़िया!', '🤫 Secret · rsync', h=560, fs=21)],
 ('BACKUP', '{BACKUP|बैकअप}'), 'लिनक्स वाले दोस्त', 'हर रात 2 बजे अपने आप: cron', os_='ubuntu')

# 95 · cron
reel(95, 'Linux Cron Job', 'crontab -e · * * * * *',
 {'words': ['CRON', 'हर रात 2 बजे अपने आप'], 'sub': '* * * * * समझो ⏰', 'screen': '⏰ 0 2 * * *', 'icon': '⏰', 'emoji': '🤓'},
 LX + ' · Script का पूरा Path लिखें · Output Log File में भेजें',
 hook('0 2 * * *', 'ये 5 Stars क्या हैं?', 'Linux का Alarm Clock', '⏰',
  'लिनक्स में, ये पाँच {stars|स्टार्स}, क्या हैं? [SHORT PAUSE] [CONFIDENT] ये है, {cron|क्रॉन}, लिनक्स की अलार्म घड़ी। कोई भी काम, अपने आप, तय समय पर।'),
 '🤫 Restart पर अपने आप', [
  OPEN(),
  card('⏰', '5 Stars का मतलब', ['मिनट · घंटा · तारीख़ · महीना · हफ़्ते का दिन', '0 2 * * * = रोज़ रात 2:00', '*/15 * * * * = हर 15 मिनट'],
   'पाँच खाने। मिनट, घंटा, तारीख़, महीना, और हफ़्ते का दिन। तो, शून्य, दो, स्टार, स्टार, स्टार, यानी, रोज़ रात, ठीक दो बजे।', 'स्टेप 2 · Formula'),
  sh([['crontab -e', ''], ['crontab -l', '# m h dom mon dow command\n0 2 * * * /home/ravi/backup.sh >> /home/ravi/backup.log 2>&1']],
   '{crontab -e|क्रॉन टैब, ई}, और ये लाइन जोड़िए। स्क्रिप्ट का पूरा पाथ, और आउटपुट, एक लॉग फ़ाइल में। {crontab -l|क्रॉन टैब, एल} से, जाँचिए।', 'स्टेप 3 · crontab 📝', h=520, fs=22),
  sh([['crontab -l | tail -1', '@reboot /home/ravi/start-app.sh']],
   'और सीक्रेट! पाँच स्टार्स की जगह, {@reboot|ऐट रीबूट}। सर्वर, जब भी चालू हो, ये काम, अपने आप। और भी हैं, {@daily|ऐट डेली}, {@weekly|ऐट वीकली}।', '🤫 Secret · @reboot', hl='@reboot', h=460, fs=24)],
 ('CRON', '{CRON|क्रॉन}'), 'लिनक्स वाले दोस्त', 'Cisco Switch: पहला Login', os_='ubuntu')
print('ok')
