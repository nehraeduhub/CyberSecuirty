/* Case 7 — APK मालवेयर (पुस्तक “साइबर जाल”, अध्याय 7). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[7]=K.quick({id:7,title:"APK malware",tease:"The new salary app",tod:"sunset",
 hero:{look:{shirt:0xe2e8f0,pants:0x334155,skin:0xa36b45,hair:0x0d0a08},seat:"chair",cap1:"7:30 PM",sub1:"Back from the tehsil office",cap2:"Yadav home",sub2:"Suresh is checking his phone over tea"},
 plates:{home:"Yadav home",neighbor:"Ravi Sharma"},land:"Evening tea… a message about the ‘new salary’",
 scam:{type:"chat",name:"Pay Department Update",num:"+91 50822 40917",col:"#1d4ed8",obj:"A ‘pay department’ message with an app: make the right choice",ch:"One file, the whole phone",
  lines:["Hello Suresh ji, to see your raised salary in the new pay scale, install this app 📎 Salary_Calc.apk","While installing, allow ‘unknown sources’ and permission to read SMS, or the app will not work."],
  safe:"Government apps don't come as APK files. I won't open it, and I'll block and report this number.",
  bad:"Okay, I'll install it now.",
  badT:"Went to install an unknown APK file",badFix:"An APK app reads your SMS, steals OTPs and empties your bank account. Get apps only from the Play Store or App Store.",
  push:["Hurry, after today the new salary will stop. Do give the SMS permission."],
  end:["…","(The number is switched off soon after.)"]},
 learn:{text:"This was APK malware. Scammers send APK files named ‘salary’, ‘electricity bill’, ‘wedding card’ or ‘traffic challan’. Once installed, the app reads your SMS and OTPs and quietly takes money from your bank. Get apps only from the Play Store or App Store.",
  q:"An .apk file arrives on WhatsApp. What do you do?",
  opts:[["It has a government name, so install it",0,"No. Government apps never come as APK files on WhatsApp."],
   ["Don't open or install it; delete it and report the number",1,"Right! And keep ‘install unknown apps’ turned off in the phone."],
   ["Install it and see; remove it if you don't like it",0,"The damage begins the moment it is installed."]]},
 rep:{via:"portal",ok:3,title:"Complaint about malware",why:"File a complaint about the sender of the fake app on cybercrime.gov.in.",
  desc:"An unknown number named ‘Pay Department Update’ sent the file Salary_Calc.apk and asked for permission to read SMS.",done:"If the app got installed by mistake, turn off the phone's internet, remove the app and tell your bank."},
 set:[Q.apk,Q.scan,Q.perm],
 recap:["Get apps only from the Play Store or App Store.","Never open an .apk file that comes on WhatsApp or SMS.","Keep ‘install unknown apps’ turned off in the phone.","Give an app SMS or Accessibility permission only after careful thought.","Keep Play Protect and auto-update on.","If money is taken, tell 1930 and your bank at once."]});
})();
