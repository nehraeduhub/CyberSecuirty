/* Case 15 — UPI फ्रॉड (पुस्तक “साइबर जाल”, अध्याय 15). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[15]=K.quick({id:15,title:"UPI Fraud",tease:"One click… and the account is empty",tod:"sunset",
 hero:{look:{shirt:0x92400e,pants:0x44403c,skin:0x9c6849,hair:0x57534e},seat:"chair",cap1:"6:50 pm",sub1:"An ordinary evening in the colony",cap2:"Harish Pandey's home",sub2:"His son Rahul is at a college in the city… then a call"},
 plates:{home:"Pandey Niwas",neighbor:"Sharma Niwas"},land:"Evening… a panicked call from ‘his son's friend’",
 scam:{type:"call",name:"+91 50583 27714",num:"+91 50583 27714",voice:"m",obj:"A panicked call from ‘Devendra’: listen and decide right",ch:"A familiar name, an unknown voice",
  lines:["Uncle, this is Devendra, Rahul's friend. Rahul has been taken to hospital!","I need ₹10,000 right now. I'm sending a UPI ID, send it now, the doctors are waiting!"],
  safe:"Son, I'll first call Rahul and the hospital myself. Money only after I confirm.",
  bad:"Oh God! Tell me the UPI ID, I'll send it now!",
  badT:"Went to send money on UPI without confirming",badFix:"If money is suddenly asked for in someone's name, first call that person on their own number. The moment you enter the UPI PIN, the money is gone.",
  push:["Uncle, don't ask questions, it's getting late! Just enter the PIN and send it!"],
  end:[{t:"(The call is cut. He called Rahul: he is in the college library, perfectly fine.)",v:"nar"}]},
 learn:{text:"This was UPI fraud. Scammers call in the name of an acquaintance, relative or friend, tell a story of a hospital or some trouble, and ask for money on UPI at once. UPI's speed itself becomes the danger here: enter the PIN and the money is gone. Confirm before sending money, and read the receiver's name carefully.",
  q:"When should you enter your UPI PIN?",
  opts:[["When someone on the phone tells you to",0,"No. Never enter the PIN because someone told you to."],
   ["Only when you yourself are sending money to someone and have checked the name",1,"Right! You never need a PIN to receive money."],
   ["To receive money too",0,"You never need a PIN to receive money."]]},
 rep:{via:"chakshu",med:0,ok:4,why:"No money was lost, but still report the scammer's number. If money is gone, call 1930 at once.",
  desc:"An unknown number called in the name of his son's friend ‘Devendra’ and demanded ₹10,000 on UPI at once for a ‘hospital’."},
 set:[Q.limit,Q.alert,Q.spam],
 recap:["If an acquaintance suddenly asks for money, call them on their own number to confirm.","Check the UPI ID and the receiver's name carefully.","Don't accept payment requests from strangers.","Enter your UPI PIN only when you yourself are sending money.","Don't make money decisions in a hurry or under pressure.","If a wrong transaction happens, tell the bank and 1930 at once."]});
})();
