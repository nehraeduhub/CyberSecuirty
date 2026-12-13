/* Case 6 — व्हाट्सऐप हाईजैकिंग (पुस्तक “साइबर जाल”, अध्याय 6). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[6]=K.quick({id:6,title:"WhatsApp Hijacking",tease:"The Six-Digit Code",tod:"dusk",
 hero:{look:{f:1,shirt:0x0e7490,pants:0xf5e6c8,skin:0x9c6849,dupatta:0xf59e0b},seat:"chair",cap1:"8:40 pm",sub1:"The colony lights are on",cap2:"Puri Niwas",sub2:"Lakshmi ji is reading the neighbourhood group on her phone"},
 plates:{home:"Puri Niwas",neighbor:"Kavita Singh"},land:"Night… a message from her friend Kavita",
 scam:{type:"chat",name:"Kavita Singh",num:"+91 9•••• ••318",col:"#0f766e",obj:"An urgent message from her friend Kavita: read it and reply the right way",ch:"They asked for a code, they took the account",
  lines:["Lakshmi ji, namaste 🙏 By mistake a 6-digit code of mine went to your number.","Please tell me the code that came by SMS, it's very urgent!"],
  safe:"This code is for my own WhatsApp; I won't tell anyone. I'll call Kavita directly.",
  bad:"Oh, I'll tell you now, here is the code…",
  badT:"Went to share the 6-digit WhatsApp code",badFix:"That code is for your own account. Once you give it, the scammer runs your WhatsApp on their phone and asks everyone for money in your name.",
  push:["Hurry up na, the code will expire in 2 minutes!"],
  end:["…","(You call Kavita: her account was hacked yesterday. The scammer is asking everyone for codes in her name.)"]},
 learn:{text:"This was WhatsApp hijacking. Scammers hack a friend's account and message you in their name: ‘a code came to you by mistake’. In fact that code is for your own WhatsApp. Once you give it, your account moves to their phone, and then they ask everyone for money in your name.",
  q:"Who can ask for your 6-digit WhatsApp code?",
  opts:[["A good friend, if she asks",0,"No. A friend's account can be hacked; the code is for no one."],
   ["Nobody: never give the WhatsApp code to anyone",1,"Right! And keep two-step verification on."],
   ["A WhatsApp company employee",0,"WhatsApp never asks for the code either."]]},
 rep:{via:"portal",ok:3,title:"Hacking complaint",why:"File a complaint about the hacked account on cybercrime.gov.in, so the scammer is caught.",
  desc:"The scammer hacked my friend Kavita Singh's WhatsApp and was asking me for a 6-digit code in her name.",done:"For the hacked account, ask your friend to verify again with her own number."},
 set:[Q.tsv,Q.linked,Q.applock],
 recap:["Never give your 6-digit WhatsApp code to anyone.","If a friend asks for a code or money, call them first to check.","Keep two-step verification (PIN) on.","Check linked devices; log out of unknown ones.","If the account is taken, verify again with your own number.","Tell everyone not to send money in your name; complain on cybercrime.gov.in."]});
})();
