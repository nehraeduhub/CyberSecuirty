/* Case 19 — ATM स्किमिंग (पुस्तक “साइबर जाल”, अध्याय 19). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं।
   यहाँ ठगी हो चुकी है: कार्ड जेब में है, पर पैसे निकल रहे हैं। सही कदम: कार्ड ब्लॉक और 1930। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[19]=K.quick({id:19,title:"ATM skimming",tease:"Card in the pocket, money gone",tod:"sunset",
 hero:{look:{f:1,shirt:0x15803d,pants:0xfef3c7,skin:0x9c6849,dupatta:0xf97316},seat:"chair",cap1:"8:15 am",sub1:"She took out money from the ATM on Railway Road yesterday evening",cap2:"Savita Devi's home",sub2:"Phone with tea… then a message from the bank"},
 plates:{home:"Devi Niwas",neighbor:"Sharma Niwas"},land:"Morning tea… and messages from the bank",
 scam:{type:"chat",name:"Jan Seva Bank (alerts)",num:"JS-BANK",col:"#0f766e",obj:"The card in her pocket, yet money was taken: take the right step at once",ch:"The card wasn't stolen, it was copied",goodT:"Exactly right: blocking the card as soon as you see the alert is the first step.",
  lines:["Jan Seva Bank: ₹20,000 withdrawn from an ATM with card XX7718.","Jan Seva Bank: ₹20,000 withdrawn again with card XX7718."],
  safe:"But the card is with me! I'll block it in the bank app right now and call 1930.",
  bad:"The card is with me, the bank must have sent the message by mistake.",
  badT:"Ignored the withdrawal alerts",badFix:"In skimming the card stays with you, but the scammers have a copy of it. Block the card as soon as you see an alert.",
  push:["Jan Seva Bank: ₹20,000 more withdrawn with card XX7718."],
  end:["Jan Seva Bank: your card XX7718 has been blocked."]},
 learn:{text:"This was ATM skimming. Scammers fit a small device on the ATM's card slot that reads the card's details, and watch the PIN with a hidden camera or a fake keypad. Then they make a fake card and take out money. That's why money can go even while the card is in your pocket.",
  q:"What should you do when using an ATM?",
  opts:[["Enter the PIN quickly",0,"Not quickly: hide it as you enter it."],
   ["If the card slot looks loose or odd, don't use it, and cover the keypad with your hand while entering the PIN",1,"Right! And keep SMS alerts on for every transaction."],
   ["Take help from a stranger",0,"A stranger's help at an ATM can become a way to cheat you."]]},
 rep:{via:"1930",why:"Money has been taken. The sooner you call 1930, the more hope there is.",
  tell:"My ATM card is with me, yet ₹20,000 was withdrawn three times this morning. I used the ATM on Railway Road yesterday."},
 set:[Q.card,Q.alert,Q.limit],
 recap:["If you see an odd device on an ATM's card slot, don't use it.","Cover the keypad with your hand while entering the PIN.","Always keep SMS alerts on for every transaction.","Block the card as soon as you see a suspicious withdrawal.","Check your bank statement regularly.","If a transaction happens without your permission, tell the bank and 1930 at once."]});
})();
