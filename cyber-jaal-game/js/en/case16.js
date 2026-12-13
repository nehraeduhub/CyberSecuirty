/* Case 16 — QR कोड स्कैम (पुस्तक “साइबर जाल”, अध्याय 16). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[16]=K.quick({id:16,title:"QR code scam",tease:"Scanned… and everything was gone",tod:"sunset",
 hero:{look:{shirt:0x0369a1,pants:0x334155,skin:0x8d5b3d,hair:0x1c1917},seat:"chair",cap1:"4:30 pm",sub1:"He had posted an ad to rent out his house",cap2:"Parveen Kumar's home",sub2:"The first ‘tenant’ found… online"},
 plates:{home:"Kumar Niwas",neighbor:"Sharma Niwas"},land:"The first ‘tenant’… and a QR code",
 scam:{type:"chat",name:"Rakesh (tenant)",num:"+91 50357 18842",col:"#166534",obj:"A QR code from the ‘tenant’: make the right choice",ch:"You don't scan to receive money",
  lines:["Hello, I'm Rakesh, I'm in the Army. I've been posted to your city and I liked the house.","I'm sending one month's rent and a ₹20,000 deposit. 📎 QR code","Scan this QR and enter your UPI PIN, and the money will come into your account."],
  safe:"You don't need to scan a QR or enter a PIN to receive money. Please send it to my UPI ID.",
  bad:"OK, I'll scan it and enter the PIN.",
  badT:"Went to scan a QR and enter the PIN to receive money",badFix:"Scanning a QR and entering the PIN doesn't bring money in; it takes money out of your account. After scanning, read ‘payment’ on the screen carefully.",
  push:["Oh, from the Army camp it doesn't go to a UPI ID. Only the QR will work, hurry up."],
  end:["…","(The ‘tenant's’ number is off. He had done the same thing to someone else too.)"]},
 learn:{text:"This was the QR code scam. Scammers send a QR code in the name of rent, a purchase, a refund or an advance, and say: scan it and enter the PIN, and the money will come. In fact that QR is for a payment, and as soon as you enter the PIN, money is cut from your account. Remember: never scan or enter a PIN to receive money.",
  q:"What if someone says ‘scan the QR to receive money’?",
  opts:[["Scan it and enter the PIN",0,"The moment you enter the PIN, money leaves your account."],
   ["Refuse: you don't need to scan or enter a PIN to receive money",1,"Right! Just give your UPI ID."],
   ["Decide by the QR's colour",0,"Looking at a QR tells you nothing; remember the rule."]]},
 rep:{via:"chakshu",med:2,ok:4,why:"Report the scammer's number on Chakshu. If money was cut, call 1930 at once.",
  desc:"Posing as ‘Rakesh in the Army’, a tenant sent a QR code on the pretext of paying rent and asked him to scan it and enter the UPI PIN."},
 set:[Q.limit,Q.alert,Q.spam],
 recap:["Don't scan an unknown QR code to receive money.","Read the payment screen carefully after scanning.","Enter your UPI PIN only when you yourself are paying.","Verify the identity of a tenant or buyer yourself.","Don't trust a payment link sent by a stranger.","Tell the bank and 1930 as soon as a wrong transaction happens."]});
})();
