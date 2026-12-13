/* Case 18 — SIM स्वैप फ्रॉड (पुस्तक “साइबर जाल”, अध्याय 18). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं।
   यहाँ ठगी हो चुकी है: नेटवर्क गायब है और बैंक के अलर्ट Wi-Fi पर आ रहे हैं। सही कदम: तुरंत कार्रवाई और 1930। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[18]=K.quick({id:18,title:"SIM swap fraud",tease:"Same number, new owner",tod:"dusk",
 hero:{look:{shirt:0x4b5320,pants:0x3f4a2a,skin:0x7b4b30,hair:0x0d0a08},seat:"chair",cap1:"7:30 pm",sub1:"A soldier home on leave",cap2:"Shyam Kumar's home",sub2:"The network suddenly gone from the phone… only Wi-Fi is working"},
 plates:{home:"Shyam Kumar",neighbor:"Sharma Niwas"},land:"No network on the phone… and bank alerts",
 scam:{type:"chat",name:"Jan Seva Bank (alerts)",num:"JS-BANK",col:"#0f766e",obj:"Network gone and bank alerts: take the right step at once",ch:"Same number, the OTP with someone else",goodT:"Exactly right: if the network suddenly goes and money is cut, call the bank, the operator and 1930 at once.",
  lines:["SIM: No network (not even emergency calls)","Jan Seva Bank: ₹49,000 debited from your account. A new device was added with an OTP.","Jan Seva Bank: ₹38,500 more debited from your account."],
  safe:"I'll call the bank over Wi-Fi to freeze the account, get the operator to block the SIM, and report on 1930.",
  bad:"It must be some network glitch. I'll see to it tomorrow morning.",
  badT:"Ignored the network suddenly going and money being cut",badFix:"In a SIM swap the scammer gets a new SIM issued for your number and receives your OTPs. Every minute of delay loses more money: the bank, the operator and 1930 at once.",
  push:["Jan Seva Bank: ₹50,000 more debited from your account."],
  end:["Jan Seva Bank: your account and card have been temporarily frozen."]},
 learn:{text:"This was SIM swap fraud. Criminals use your personal details and fake documents to get a duplicate SIM issued for your number. Your SIM suddenly stops working, and the bank's OTPs start going to their phone. That's why, if the network goes for no reason, don't treat it as just a technical problem.",
  q:"If your phone's network vanishes for a long time for no reason, the first step?",
  opts:[["Restart the phone and wait",0,"While you wait, the scammer keeps taking money with OTPs."],
   ["Contact the mobile operator and the bank at once and check account activity",1,"Right! And if money was cut, call 1930 at once."],
   ["Buy a new SIM",0,"First save the old number and the account: the operator and the bank."]]},
 rep:{via:"1930",why:"Money has been cut. Calling 1930 within the first hour (the golden hour) can stop the money.",
  tell:"My SIM suddenly stopped working and this evening ₹1,37,500 was taken from my account in three goes. I suspect a SIM swap."},
 set:[Q.simpin,Q.alert,Q.limit],
 recap:["If your SIM suddenly loses network, contact the mobile operator at once.","Check your bank account transactions at once.","Don't depend fully on SMS OTPs alone; use app-based security too.","Keep your personal documents and KYC details safe.","Don't give any stranger information related to changing your SIM.","Tell the bank and 1930 at once about a suspicious transaction."]});
})();
