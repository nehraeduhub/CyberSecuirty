/* Case 3 — सेक्सटॉर्शन (पुस्तक “साइबर जाल”, अध्याय 3). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[3]=K.quick({id:3,title:"Sextortion",tease:"The Midnight Video Call",tod:"night",
 hero:{look:{shirt:0xefede6,pants:0xe8e4da,skin:0x8d5b3d,hair:0xb9b6b0,sc:.97},seat:"rock",cap1:"11:00 pm",sub1:"The town is pulling on the blanket of sleep",cap2:"Vinod Sharma's house",sub2:"A rocking chair, a cool breeze… and an unknown video call"},
 plates:{home:"Ramesh Kumar",neighbor:"Vinod Sharma"},places:{home:"Ramesh's house (neighbour)",neighbor:"Your home"},land:"Midnight… a video call from an unknown number",
 scam:{type:"video",name:"+91 50733 12890",num:"+91 50733 12890",voice:"fscam",scene:K.face,col:"#be185d",obj:"A video call from an unknown number: make the right choice",ch:"One video call, then a threat",
  lines:[{t:"(An unknown girl is on the screen, and REC is running in the corner.)",v:"nar"},"Hi! Didn't recognise me? Bring the camera close to your face na… let's talk for a while."],
  safe:"I don't talk on video calls from unknown numbers. I am cutting the call.",
  bad:"Okay… tell me, who are you?",
  badT:"Kept talking on an unknown video call",badFix:"Scammers record your face, paste it into an obscene video and blackmail you. Do not pick up unknown video calls; if one gets picked up, cut it at once.",
  push:[{t:"(The girl is gone. Now a man's voice.)",v:"nar"},{t:"Your face has been recorded. Send ₹50,000, or we will make a dirty video and send it to all your relatives!",v:"scam"}],
  safe2:"I will not be scared. I won't pay a single rupee; I'll report this to the police.",
  end:[{t:"(The call is cut.)",v:"nar"}]},
 learn:{text:"This was sextortion. Scammers video-call from unknown numbers, record your face and paste it into an obscene video. Then they demand money with the fear of shame. Pay once, and the demands never stop. Don't be scared, don't be ashamed: report it.",
  q:"The blackmailer wants money. What is the right step?",
  opts:[["Pay a little and end the matter",0,"No. Paying makes the demands grow; they never end."],
   ["Don't pay, save the evidence, tell your family and report it",1,"Right! Keep the chat and the number as evidence and complain on cybercrime.gov.in."],
   ["Switch off the phone out of fear and sit quietly",0,"Staying silent helps the scammer. Tell your family and report it."]]},
 rep:{via:"portal",ok:2,title:"Complaint about blackmail / sextortion",why:"Report sextortion on cybercrime.gov.in. Your identity stays confidential.",
  desc:"A video call came from an unknown number, then a man said my face was recorded, demanded ₹50,000 and threatened to spread a video.",done:"Do not talk to the scammer, do not pay. Keep the evidence safe."},
 set:[Q.silence,Q.dp,Q.seen],
 recap:["Do not pick up video calls from unknown numbers.","If a call gets picked up, cut it at once; don't bring the camera close to your face.","Never pay a single rupee to a blackmailer: the demands never end.","Save screenshots of the chat, the number and the threat.","Tell your family; this needs courage, not shame.","Complain on cybercrime.gov.in; if money has gone, call 1930."]});
})();
