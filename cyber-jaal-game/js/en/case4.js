/* Case 4 — डीपफेक स्कैम (पुस्तक “साइबर जाल”, अध्याय 4). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[4]=K.quick({id:4,title:"Deepfake Scam",tease:"The Viral Video",tod:"night",
 hero:{look:{f:1,shirt:0xc7365f,pants:0xf0e2cc,skin:0xa77452,dupatta:0xf2c14e},seat:"chair",cap1:"9:30 pm",sub1:"Dinner is over in the colony; phones are glowing",cap2:"Anjali's house",sub2:"College project done… then a video in the group"},
 plates:{home:"Ramesh Kumar",neighbor:"Kamla Niwas"},land:"Night time… a ‘government’ video in the group",
 scam:{type:"chat",name:"Work From Home Scheme",num:"+91 50918 44016",col:"#b45309",obj:"An ‘IPS officer's’ viral video and an offer: make the right choice",ch:"The face is real, the truth is fake",
  lines:["📹 Video: a woman IPS officer in police uniform says, ‘Work from home and earn up to ₹30,000 a month.’","(Look closely: the lips don't match the voice, the eyes hardly blink, the edges of the face are blurry.)","It's a government scheme! Pay ₹499 on this link to register. Seats are limited."],
  safe:"This video looks like a deepfake. No IPS officer sells earning schemes. I won't pay ₹499, and I'll report it.",
  bad:"If a government officer says so, it must be true. I'll pay the ₹499.",
  badT:"Trusted a viral video and went to pay",badFix:"AI can make a fake video of a real officer. Check any scheme only on the official website or with the department.",
  push:["After registering you must also buy a ₹4,999 ‘work kit’; only then will you get work."],
  end:["…","(Later it turned out: the IPS officer herself said the video was fake; her voice had been made with AI.)"]},
 learn:{text:"This was a deepfake scam. Scammers take a video of a real officer or a famous person and add a fake voice and words with AI, so the lie is believed. Then they collect registration fees for a ‘government scheme’ or ‘earnings’. In a deepfake the lips and voice often don't match, the eyes blink less and the edges of the face are blurry.",
  q:"A video of an officer offering an ‘earning scheme’ arrives. What do you do?",
  opts:[["Trust it, the face is familiar",0,"Both the face and the voice can be faked with AI."],
   ["Check on the official website or with the department, don't pay, and don't forward the video",1,"Right! And report the video on the platform."],
   ["Forward it to the group and ask the others",0,"Forwarding spreads the lie further."]]},
 rep:{via:"chakshu",med:2,ok:2,why:"Report the number that baits you with earnings on Chakshu. If money is gone, call 1930.",
  desc:"A deepfake video of a woman IPS officer was used to push a fake ‘earn ₹30,000 from home’ scheme and ask for a ₹499 registration fee."},
 set:[Q.priv,Q.dl,Q.tags],
 recap:["Spot a deepfake: lips and voice don't match, few blinks, blurry edges.","Even if the face in a video is familiar, don't trust it blindly.","Check any scheme only on the official website or with the department.","If a registration fee is asked for ‘earnings’, know it: a scam.","Don't forward suspicious videos; report them on the platform.","Don't make your photos and videos public without need: keep the account private."]});
})();
