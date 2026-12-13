/* Case 12 — फर्जी रक्षा भर्ती स्कैम (पुस्तक “साइबर जाल”, अध्याय 12). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[12]=K.quick({id:12,title:"Fake Defence Recruitment Scam",tease:"The dream of a uniform",tod:"sunset",
 hero:{look:{shirt:0xf8fafc,pants:0x1e3a8a,skin:0x9c6849,hair:0x0d0a08,sc:.96},seat:"chair",cap1:"5:30 pm",sub1:"A young man back from running practice",cap2:"Rohit Yadav's home",sub2:"A dream of the uniform since childhood… then a message"},
 plates:{home:"Yadav home",neighbor:"Sharma Niwas"},land:"The dream of a uniform… and a ‘selection’ message",
 scam:{type:"chat",name:"Army Recruitment Help Centre",num:"+91 50144 70923",col:"#166534",obj:"A message from the ‘recruitment centre’: make the right choice",ch:"The dream is real, the appointment letter is fake",
  lines:["Congratulations Rohit! 🎉 You have been selected in the Agniveer recruitment.","📎 Appointment_letter.pdf (the Army's name on top, a seal and signature below)","Send the medical and document fee of ₹25,000 to this UPI today, or the seat will go to someone else."],
  safe:"Real recruitment never takes money for selection. I will check on the official recruitment website myself.",
  bad:"Really? I'll send the money now, don't give the seat to anyone!",
  badT:"Went to send money for a job",badFix:"In Army recruitment no agent gets you selected for money. An appointment letter on WhatsApp is no proof of selection.",
  push:["By 12 tonight. After that the medical will cost another ₹15,000."],
  end:["…","(When no money came, the ‘recruitment centre’ switched off its number.)"]},
 learn:{text:"This was the fake defence recruitment scam. Scammers win trust with the Army's logo, fake appointment letters, seals and officers' names, then ask for money again and again for medicals, documents or training. Every notice of real recruitment is only on the official website, and money is never taken for selection.",
  q:"How do you check whether a recruitment notice is true?",
  opts:[["It has a seal on the letter, so it's true",0,"Anyone can copy a seal and a logo."],
   ["Check yourself on the Army's official recruitment website or at the recruitment office",1,"Right! And never pay anyone for selection."],
   ["Ask the agent again",0,"The agent is the scammer. Ask the official source directly."]]},
 rep:{via:"chakshu",med:2,ok:2,why:"Report the number that cheats with jobs on Chakshu. If money is gone, call 1930.",
  desc:"In the name of ‘Army Recruitment Help Centre’, a fake Agniveer appointment letter was sent and a ₹25,000 fee was demanded."},
 set:[Q.groups,Q.spam,Q.limit],
 recap:["Check Army recruitment information only on the official website.","Never pay anyone for selection.","Don't treat an appointment letter on WhatsApp as proof.","Don't trust any ‘agent’ outside the recruitment process.","Report fake websites and documents to the police.","If money is gone, call 1930 at once."]});
})();
