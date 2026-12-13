/* Case 20 — पेंशन स्कैम (पुस्तक “साइबर जाल”, अध्याय 20). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[20]=K.quick({id:20,title:"Pension Scam",tease:"An attack on retirement savings",tod:"sunset",
 hero:{look:{shirt:0xf5f5f4,pants:0xd6d3d1,skin:0x9c6849,hair:0xd6d3d1,sc:.97},seat:"rock",cap1:"3:30 pm",sub1:"A quiet life after retirement",cap2:"Omprakash Verma's home",sub2:"Rocking chair, newspaper… then a call from the ‘pension department’"},
 plates:{home:"Ramesh Kumar",neighbor:"Verma home"},places:{home:"Neighbour's house",neighbor:"Your home"},land:"Afternoon calm… a call from the ‘pension department’",
 scam:{type:"call",name:"+91 50731 46628",num:"+91 50731 46628",voice:"scam",obj:"A call from the ‘pension department’: listen and decide right",ch:"An official voice, a fake intent",
  lines:["Hello Verma ji, I'm the treasury officer from the pension department. Your PPO number ends in 1904, right?","New benefits on your pension account need to be activated. I'm sending a link on WhatsApp; fill in your account number, card and the OTP you get."],
  safe:"I won't fill in any link. I'll go to my bank branch or the pension office and ask myself, and I'll tell my son too.",
  bad:"OK, send the link, I'll fill in everything.",
  badT:"Went to fill pension and bank details in an unknown link",badFix:"Scammers win trust by telling you some real details about you. Don't fill any pension-related link or form without confirming with the department, and never give an OTP.",
  push:["Sir, today is the last date, or your pension will stop. Just fill in the OTP."],
  end:[{t:"(The call is cut. The bank branch said: there is no such process at all.)",v:"nar"}]},
 learn:{text:"This was the pension scam. Scammers call themselves officers of the pension department or treasury, win trust by telling you some real details about you, then send a link in the name of ‘activating benefits’ or ‘completing documents’ and get you to fill in bank details and the OTP. Then they take away the savings of a lifetime.",
  q:"On a pension-related call you're asked to fill in a link. Then?",
  opts:[["The caller knows our details, so fill it in",0,"A scammer knowing some details is no proof."],
   ["Don't fill the link; confirm yourself with the pension office or bank branch, and tell the family",1,"Right! Never give anyone your OTP, PIN or bank details."],
   ["Fill in everything except the OTP",0,"Don't fill any information in an unknown link."]]},
 rep:{via:"chakshu",med:0,ok:1,why:"Report the scammer's number on Chakshu. If money is gone, call 1930 at once.",
  desc:"Claiming to be a pension department treasury officer, he asked for the account, card and OTP to be filled in a link to ‘activate benefits’."},
 set:[Q.spam,Q.silence,Q.alert],
 recap:["Confirm pension information only with the official department.","Don't fill pension or bank details in an unknown link.","Don't give anyone your OTP, PIN or bank details.","Check your pension account transactions regularly.","Tell your family about suspicious calls.","If a transaction happens without your permission, tell the bank and 1930 at once."]});
})();
