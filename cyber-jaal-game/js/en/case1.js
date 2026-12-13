/* Case 1 — डिजिटल अरेस्ट स्कैम (पुस्तक “साइबर जाल”, अध्याय 1). छोटा केस (2–3 मिनट): js/kit.js का K.quick देखें.
   पूरी कहानी केस रील (js/reels.js) में है। सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[1]=K.quick({id:1,title:"Digital Arrest Scam",tease:"That Night's Call",tod:"sunset",
 hero:{look:null,seat:"chair",cap1:"6:40 pm",sub1:"A quiet colony in the town",cap2:"Ramesh Kumar's house",sub2:"Evening tea on the veranda… then the phone rings"},
 plates:{home:"Ramesh Kumar",neighbor:"Sharma Niwas"},land:"Evening tea… then a video call on the phone",
 scam:{type:"video",name:"Mumbai Police HQ",num:"+91 50461 84721",voice:"scam",obj:"A ‘police’ video call from an unknown number: listen and decide",ch:"Uniform, fake FIR and fear",
  lines:["This is Inspector Vikram from Mumbai Police headquarters. Crores have been laundered through a bank account opened with your Aadhaar.","From now on you are under digital arrest. Keep the camera on and do not tell anyone about this.","Until the inquiry is over, send all your savings to the RBI's ‘safe account’, or you will be arrested right now."],
  safe:"There is no such thing as ‘digital arrest’ in the law. I am cutting this call and will ask the police myself.",
  bad:"Sir, please don't arrest me… tell me, how much money should I send?",
  badT:"Got ready to send money out of fear",badFix:"Real police never arrest anyone on a video call, and never ask for money. Cut such calls at once.",
  push:["Good. Don't tell anyone anything. I am sending the account number; transfer the whole amount now."],
  end:[{t:"(The scammer angrily cuts the call.)",v:"nar"}]},
 learn:{text:"This was the Digital Arrest scam. Scammers pose as police, CBI or customs officers on a video call, show a fake FIR and say you are under ‘digital arrest’. Out of fear, people send their savings to a ‘safe account’. Remember: there is no such thing as digital arrest in the law.",
  q:"Which of these is true about the real police or CBI?",
  opts:[["They can arrest you on a video call",0,"No. The police do not arrest or question anyone on a video call."],
   ["They never ask you to move money to a ‘safe account’",1,"Right! No government agency makes you transfer money for an inquiry."],
   ["They tell you not to tell anyone",0,"‘Don't tell anyone’ is itself the sign of a scam. Tell your family at once."]]},
 rep:{via:"chakshu",med:2,ok:0,why:"No money was lost, but still report the scammer's number, so it gets blocked and others are not cheated.",
  desc:"Posing as a Mumbai Police officer on a video call, he threatened ‘digital arrest’ and told me to send money to a ‘safe account’."},
 set:[Q.silence,Q.spam,Q.dp],
 recap:["There is no such thing as ‘digital arrest’ in the law.","The police, CBI or ED never arrest or question anyone on a video call.","No agency ever asks for money in a ‘safe account’.","The moment you hear ‘don't tell anyone’, know it: this is a scam. Tell your family.","If in doubt, check with 112 or your nearest police station yourself.","If money is gone, call 1930 at once; report the scammer's number on Chakshu."]});
})();
