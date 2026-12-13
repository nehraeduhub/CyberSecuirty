/* Case 17 — रिमोट एक्सेस स्कैम (पुस्तक “साइबर जाल”, अध्याय 17). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[17]=K.quick({id:17,title:"Remote access scam",tease:"The refund trap",tod:"sunset",
 hero:{look:{shirt:0x475569,pants:0x1f2937,skin:0x9c6849,hair:0x78716c},seat:"chair",cap1:"5:45 pm",sub1:"He had returned an item bought online a few days ago",cap2:"Subedar (Retd) Karan Thapa's home",sub2:"Waiting for a refund… then a call"},
 plates:{home:"Thapa Niwas",neighbor:"Sharma Niwas"},land:"Waiting for a refund… and a call from ‘customer care’",
 scam:{type:"call",name:"+91 50692 33087",num:"+91 50692 33087",voice:"scam",obj:"A call from the ‘refund desk’: listen and decide right",ch:"The phone in your hand, the control with the scammer",
  lines:["Sir, I'm calling from the refund desk of an online shopping company. Your refund of ₹3,499 is stuck.","For the refund, install the ‘QuickDesk’ app and tell me the 9-digit code it shows. Then open your UPI app, I'll guide you on the screen."],
  safe:"A refund doesn't need any app or screen access. I'll check it myself in the company's app.",
  bad:"OK, I'm installing the app, I'll tell you the code.",
  badT:"Went to install a remote app because a stranger said so",badFix:"With a remote app the scammer sees and runs your screen, then takes money out through your UPI app. Never install such an app because a stranger asks.",
  push:["Sir, it's just 2 minutes' work. Tell me the code, then open the UPI app and enter the PIN, and the refund will come."],
  end:[{t:"(The call is cut. He checked the company's app: the refund had already reached his account.)",v:"nar"}]},
 learn:{text:"This was the remote access scam. Scammers use the name of a shopping company, a bank or tech support with the excuse of a refund or fixing a problem, and get you to install a screen-share or remote-control app. Then, watching your screen, they get you to open the UPI app and take the money. A real refund never needs control of your phone.",
  q:"Where should you get a customer care number from?",
  opts:[["The number shown at the top on Google",0,"Scammers can make fake numbers show at the top too."],
   ["From the company's official website or app",1,"Right! And if someone asks you to install a remote app, hang up."],
   ["The number that called you itself",0,"‘Customer care’ that calls you on its own is often a scammer."]]},
 rep:{via:"chakshu",med:0,ok:1,why:"Report the fake customer care number on Chakshu. If money is gone, call 1930 at once.",
  desc:"Claiming to be a shopping company's refund desk, he asked him to install the remote app ‘QuickDesk’, share the code and open the UPI app."},
 set:[Q.remote,Q.apk,Q.alert],
 recap:["Don't install a remote or screen-share app because a stranger asks.","Don't give anyone your screen or a remote ID/code.","Don't give your MPIN, OTP or bank details for a refund.","Take customer care numbers only from the official website or app.","If a sudden transaction shows on your phone, switch off the internet at once and tell the bank.","If you are cheated, call 1930 at once."]});
})();
