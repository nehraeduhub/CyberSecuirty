import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spec import *

NETFIX = "@echo off\nipconfig /flushdns\nipconfig /release\nipconfig /renew\nnetsh winsock reset\nnetsh int ip reset\necho Done! Please restart your PC.\npause"
reel(3, title='Internet Problem 1 Click Fix', tagline='Website नहीं खुल रही? 4 Commands से Fix',
 thumb={'words': ['1 CLICK FIX', 'Internet Problem ख़त्म!'], 'sub': '4 Commands + Secret File 🤫', 'screen': '✅ FIXED', 'icon': '📶', 'emoji': '😤'},
 source='Windows 10 / 11 · Admin CMD ज़रूरी · release के समय कुछ सेकंड Internet कटेगा · आख़िर में Restart करें',
 hook=browser('Internet है, पर<br>Website नहीं खुल रही? 😤',
   '{Wi-Fi|वाई फ़ाई} फ़ुल, पर {website|वेबसाइट} नहीं खुल रही? बार बार लोडिंग? [SHORT PAUSE] [CONFIDENT] रुकिए, {router|राउटर} मत तोड़िए! ये चार {commands|कमांड्स}, ज़्यादातर {network|नेटवर्क} प्रॉब्लम ठीक कर देती हैं।', mode='fail', tab='www.example.com'),
 loop='🤫 1-Click Fix File बनाना सीखो',
 loop_vo='और आख़िर में, एक ऐसी {file|फ़ाइल} बनाएँगे, जो एक क्लिक में, सब ठीक कर देगी।',
 steps=[
  start('{Start|स्टार्ट} में, {cmd|सी एम डी} सर्च कीजिए। {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर} पर क्लिक कीजिए, और {Yes|यस}।', head='स्टेप 1 · Admin CMD'),
  term([['ipconfig /flushdns', 'Windows IP Configuration\n\nSuccessfully flushed the DNS Resolver Cache.']],
   'पहली {command|कमांड}, {ipconfig /flushdns|आई पी कॉन्फ़िग, फ़्लश डी एन एस}। ये पुराना, ख़राब {DNS cache|डी एन एस कैश}, साफ़ कर देती है।',
   'स्टेप 2 · DNS साफ़ 🧹', hl='Successfully flushed', h=560),
  term([['ipconfig /release', 'Windows IP Configuration\n\nWireless LAN adapter Wi-Fi:\n   IPv4 Address. . . . . : (released)'], ['ipconfig /renew', 'Wireless LAN adapter Wi-Fi:\n   IPv4 Address. . . . . : 192.168.1.7\n   Default Gateway . . . : 192.168.1.1']],
   'फिर, {ipconfig /release|आई पी कॉन्फ़िग रिलीज़}, और {renew|रिन्यू}। इससे {router|राउटर} से, नया {IP address|आई पी एड्रेस} मिलता है।', 'स्टेप 3 · नया IP 🔄', h=700),
  term([['netsh winsock reset', 'Successfully reset the Winsock Catalog.\nYou must restart the computer in order to complete the reset.'], ['netsh int ip reset', 'Resetting Interface, OK!\nResetting Unicast Address, OK!\nRestart the computer to complete this action.']],
   'अब, {netsh winsock reset|नेटश विनसॉक रीसेट}, और {netsh int ip reset|नेटश इंट आई पी रीसेट}। ये {Windows|विंडोज़} की {network settings|नेटवर्क सेटिंग्स} रीसेट कर देती हैं। फिर {computer restart|कंप्यूटर रीस्टार्ट} कीजिए।',
   'स्टेप 4 · Network Reset ♻️', h=700),
  browser('Restart के बाद… ⚡', '{Restart|रीस्टार्ट} के बाद, ज़्यादातर मामलों में, {website|वेबसाइट} फिर से फटाफट खुलेगी।', mode='ok', okText='Page Loaded!'),
  note(NETFIX, 'NetFix.bat', 'अब सीक्रेट! {Notepad|नोटपैड} खोलिए, ये लाइनें लिखिए, और {NetFix.bat|नेट फ़िक्स डॉट बैट} नाम से {save|सेव} कीजिए।'),
  desk('NetFix.bat', ['Successfully flushed the DNS Resolver Cache.', 'Windows IP Configuration', '   IPv4 Address. . . : 192.168.1.7', 'Successfully reset the Winsock Catalog.', 'Resetting Interface, OK!', 'Done! Please restart your PC.', 'Press any key to continue . . .'],
   'Done! अब Restart करें', 'अगली बार, बस इस {file|फ़ाइल} पर {right click|राइट क्लिक}, {Run as administrator|रन ऐज़ एडमिनिस्ट्रेटर}, और काम ख़त्म!', head='अगली बार · बस 1 Click 🖱️'),
 ],
 word=('FIX', '{FIX|फ़िक्स}'), friend='उस दोस्त', nxt='Laptop Battery की असली Health')
