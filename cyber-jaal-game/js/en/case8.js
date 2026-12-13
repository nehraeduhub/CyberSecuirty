/* Case 8 — स्पाइवेयर (पुस्तक “साइबर जाल”, अध्याय 8). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[8]=K.quick({id:8,title:"Spyware",tease:"A hot phone, an open mic",tod:"night",
 hero:{look:{f:1,shirt:0x7c2d12,pants:0x1f2937,skin:0xa36b45,dupatta:0xfbbf24},seat:"chair",cap1:"10:15 PM",sub1:"The story is nearly done",cap2:"Verma home",sub2:"Journalist Neha Verma is going through the notes for her story"},
 plates:{home:"Verma home",neighbor:"Dainik Sach · office"},land:"Late night… a message from a ‘secret source’",
 scam:{type:"chat",name:"Secret Source",num:"+44 7700 900382",col:"#334155",obj:"A link from a ‘secret source’: make the right choice",ch:"One link, a phone that hears everything",
  lines:["Neha ji, I have solid proof for your story.","Open this link: docs-leak.example/file 🔗 Quick, the file will be gone in 10 minutes."],
  safe:"I won't open an unknown link. If you have proof, bring it to the office. I am reporting this number.",
  bad:"Okay, I'll open the link.",
  badT:"Went to open an unknown ‘source's’ link",badFix:"Such a link can put spyware on the phone, which quietly sends out the mic, camera, chats and location. Never open unknown links.",
  push:["Don't be scared, it's just a PDF. Open it and you'll see everything."],
  end:["…","(The number is gone. It was no source; it was a spy ring.)"]},
 learn:{text:"This was spyware. Spies send tempting links or files to people like journalists, officers or soldiers. Once opened, a hidden app settles in the phone and quietly sends out the mic, camera, chats and location. A phone that runs hot or a battery that drains fast can be signs of it.",
  q:"What is the best way to stay safe from spyware?",
  opts:[["Keep more apps on the phone",0,"More apps, more risk."],
   ["Don't open unknown links, keep the phone and apps updated, check permissions",1,"Right! Every update closes a security hole."],
   ["Change the phone cover",0,"A cover does nothing; settings and care do."]]},
 rep:{via:"portal",ok:3,title:"Complaint about spyware / a suspicious link",why:"File a complaint about the suspicious link on cybercrime.gov.in.",
  desc:"Posing as a ‘secret source’, someone sent me a suspicious link from a foreign number and pushed me to open it at once.",done:"If you suspect spyware on your phone, get it checked by a trusted expert."},
 set:[Q.upd,Q.perm,Q.scan],
 recap:["Don't open unknown links and files, however big the temptation.","Always keep the phone and apps updated.","Check the mic, camera, location and Accessibility permissions of apps.","If the phone suddenly runs hot or the battery drains fast, get it checked.","People at high risk should turn on Advanced Protection / Lockdown Mode.","File a complaint about the suspicious link on cybercrime.gov.in."]});
})();
