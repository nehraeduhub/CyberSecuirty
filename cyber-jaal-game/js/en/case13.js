/* Case 13 — सरकारी दस्तावेज़ फर्जीवाड़ा (पुस्तक “साइबर जाल”, अध्याय 13). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[13]=K.quick({id:13,title:"Government Document Forgery",tease:"The price of a signature",tod:"sunset",
 hero:{look:{f:1,shirt:0x7e22ce,pants:0xe9d5ff,skin:0xa77452,dupatta:0xfde68a},seat:"chair",cap1:"6:20 pm",sub1:"Office work comes home",cap2:"Sunita Sharma's home",sub2:"The office accountant Sunita ji is checking her email"},
 plates:{home:"Sharma Niwas",neighbor:"Pal home"},land:"An ‘urgent’ order from the office",
 scam:{type:"chat",name:"Ministry of Research (email)",num:"+91 50266 81340",col:"#1e3a8a",obj:"An urgent order from the ‘ministry’: make the right choice",ch:"A seal makes a paper official, not true",
  lines:["Subject: Most urgent payment order","📎 Order_No_4471.pdf (government letterhead, seal and the ‘Director's’ signature)","Release the project amount of ₹12,00,000 to this new account by this evening. No need to confirm by phone; the order is confidential."],
  safe:"Before such a big payment, I will verify the order by calling the office on its official number.",
  bad:"It has both a seal and a signature; I'll release the payment.",
  badT:"Went to pay just by looking at the seal and signature",badFix:"Anyone can copy a seal, a letterhead and a scanned signature. Confirm every big order separately with the office that issued it.",
  push:["If you delay, disciplinary action will be taken against you. Pay at once."],
  end:["…","(The office confirmed: no such order was ever issued. The document was forged.)"]},
 learn:{text:"This was government document forgery. Criminals copy government letterheads, seals and signatures to make fake orders, certificates or bills, and use them to get money released. Digital documents are easy to copy today, so any important order must be confirmed independently. Being told ‘don't confirm by phone’ is itself a warning sign.",
  q:"How do you decide a government order is genuine?",
  opts:[["It has a seal and a signature",0,"Seals and signatures are easy to copy."],
   ["Confirm with the issuing office on its official number or address",1,"Right! Check the document's source and the officer who issued it."],
   ["The email says ‘confidential’, so it must be true",0,"‘Confidential’ and ‘urgent’ are scammers' favourite words."]]},
 rep:{via:"portal",ok:5,title:"Complaint about a forged government document",why:"Report the forged government document and inform your department too.",
  desc:"In the name of the ‘Ministry of Research’, an order with a forged letterhead, seal and signature asked for ₹12 lakh to be released to a new account.",done:"Inform your department's vigilance officer in writing too."},
 set:[Q.extwarn,Q.mail2fa,Q.alert],
 recap:["Confirm government documents independently.","Don't trust only a seal and a signature.","Check the source of a digital document and the officer who issued it.","Verify a suspicious order with the office concerned.","Never make or use a document in someone else's name.","If you find a forged document, tell the department and the police."]});
})();
