/* Case 5 — AI वॉइस क्लोन फ्रॉड (पुस्तक “साइबर जाल”, अध्याय 5). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[5]=K.quick({id:5,title:"AI Voice Clone Fraud",tease:"Papa, Save Me!",tod:"sunset",
 hero:{look:{shirt:0xb8860b,pants:0x3f3f46,skin:0x9c6849,hair:0x6b6b6b},seat:"chair",cap1:"5:10 pm",sub1:"An ordinary evening in the colony",cap2:"Mahesh Gupta's house",sub2:"Son Arjun studies in Kota… then a call from an unknown number"},
 plates:{home:"Mahesh Gupta",neighbor:"Sharma Niwas"},land:"Evening… a crying voice from an unknown number",
 scam:{type:"call",name:"+91 50377 21946",num:"+91 50377 21946",voice:"boy",obj:"A call in your ‘son's’ panicked voice: listen and decide",ch:"The voice is his, the caller is not",
  lines:["Papa! Papa, it's Arjun… I'm in big trouble. The police have caught me!","Send ₹50,000 to this number right now. Don't tell Mummy… please Papa, hurry!"],
  safe:"Son, tell me our code word… no? I am calling Arjun on his own number right now.",
  bad:"Don't panic, son, I'm sending the money now!",
  badT:"Went to send money on hearing the voice, without checking",badFix:"AI can copy a voice from three seconds of audio. Before sending money, call your child on their own number or ask the family code word.",
  push:["Papa, don't ask questions, just send the money! There's no time!"],
  end:[{t:"(The call is cut. You call Arjun: he is safe in his room in Kota.)",v:"nar"}]},
 learn:{text:"This was AI voice clone fraud. Scammers take someone's voice from social media reels or videos and make an exact copy with AI. Then they tell a story of ‘trouble’ and ask the family for money at once. Even if the voice sounds familiar, first check by calling the person's own number.",
  q:"A ‘trouble’ call comes in your child's voice. What do you do?",
  opts:[["I know the voice, send the money at once",0,"No. The voice can be faked with AI."],
   ["Cut the call and call your child on their own number, or ask the code word",1,"Right! Agree on a secret code word in the family."],
   ["Call back the number that called",0,"That number is the scammer's. Call your child's saved number."]]},
 rep:{via:"chakshu",med:0,ok:4,why:"No money was lost, but still report the scammer's number on Chakshu.",
  desc:"A call came from an unknown number in a fake (AI) voice of my son, saying ‘the police have caught me’ and asking for ₹50,000."},
 set:[Q.priv,Q.dl,Q.spam],
 recap:["A voice can be fake: AI can copy it from a few seconds of audio.","On a call full of ‘trouble’ and ‘hurry’, check first.","Call your child or relative on their own saved number.","Agree on a secret family code word.","Keep your reels and videos private.","If money is gone, call 1930 at once; report the scammer's number on Chakshu."]});
})();
