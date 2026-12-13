/* Case 14 — फर्जी CBI / ED अधिकारी स्कैम (पुस्तक “साइबर जाल”, अध्याय 14). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[14]=K.quick({id:14,title:"Fake CBI / ED Officer Scam",tease:"Loot in the name of the law",tod:"dusk",
 hero:{look:{shirt:0x0f766e,pants:0x1f2937,skin:0x9c6849,hair:0x1c1917},seat:"chair",cap1:"8:00 pm",sub1:"Home after closing the shop",cap2:"Anil Mehta's home",sub2:"Small trader Anil ji is going over the day's accounts"},
 plates:{home:"Mehta Niwas",neighbor:"Sharma Niwas"},land:"Night… a message from a ‘CBI officer’",
 scam:{type:"chat",name:"CBI officer (?)",num:"+91 50419 63328",col:"#7f1d1d",obj:"A ‘CBI officer's’ message and ID: make the right choice",ch:"Fake ID, real fear",
  lines:["I am an inspector in the CBI. Your shop's name has come up in a GST scam inquiry.","📎 CBI_ID.jpg (photo, seal, name and rank: all looking real)","If you want the case closed here, send a ₹1,50,000 ‘settlement’ today. Tell any lawyer or family member and you'll be arrested tomorrow."],
  safe:"I will verify your identity on the CBI's official number. I won't pay, and I'll report this to the police.",
  bad:"Sir, don't trap me… I'll send the money, please close the case.",
  badT:"Went to pay a ‘settlement’ out of fear",badFix:"No real officer takes money to close a case. An ID sent on WhatsApp proves nobody's identity.",
  push:["Think about it, the team will come to your shop tomorrow morning. Send it now and you'll be saved."],
  end:["…","(The CBI office confirmed: there is no inspector by that name. The ID was forged.)"]},
 learn:{text:"This was the fake CBI / ED officer scam. Scammers take a picture of an ID card from the internet, alter it and call themselves officers. Then, with the fear of an inquiry, arrest or raid, they ask for ‘settlement’ money. A government identity can be made on paper; authority cannot.",
  q:"Someone calls himself a CBI or ED officer and asks for money. Then?",
  opts:[["Trust him after seeing the ID card",0,"A photo of an ID is easy to forge."],
   ["Don't pay; verify the identity on that agency's official number and tell the police",1,"Right! Asking for money by scaring you with a rank is the sign of a scam."],
   ["Pay half and bargain",0,"Don't pay a single rupee; this is a scam."]]},
 rep:{via:"chakshu",med:2,ok:0,why:"Report the fake officer's number on Chakshu, so it gets blocked.",
  desc:"Posing as a CBI inspector, he sent a forged ID on WhatsApp and demanded a ₹1,50,000 ‘settlement’ to close the case."},
 set:[Q.dp,Q.seen,Q.spam],
 recap:["Verify the identity of a CBI or ED officer independently.","Don't trust an ID sent on WhatsApp or a paper that only looks ‘official’.","If money is demanded by scaring you with an official rank, know it: a scam.","Check a suspicious ID with the agency concerned.","If you find a fake government identity, tell the police.","Confirm before any transaction in an officer's name."]});
})();
