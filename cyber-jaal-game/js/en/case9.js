/* Case 9 — फर्जी महिला प्रोफ़ाइल जाल (पुस्तक “साइबर जाल”, अध्याय 9). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[9]=K.quick({id:9,title:"Fake female profile trap",tease:"Behind the smile",tod:"sunset",
 hero:{look:{shirt:0x334155,pants:0x1f2937,skin:0x8d5b3d,hair:0x0d0a08},seat:"chair",cap1:"7:10 PM",sub1:"Home from the depot",cap2:"Chauhan home",sub2:"‘Simran's’ message is lighting up Deepak's phone"},
 plates:{home:"Chauhan home",neighbor:"Pal home"},land:"Evening… a message from ‘Simran’",
 scam:{type:"chat",name:"Simran (MitraBook)",num:"+44 7700 900514",col:"#be185d",obj:"Messages from a new friend ‘Simran’: reply the right way",ch:"A spy behind the smile",
  lines:["Hi Deepak! You are at the depot, right? 😊 I work in a defence office too.","What stock came in today? Send a photo of the stock register na, just to see ❤️"],
  safe:"Sorry, I never share anything about work, or any photo, with anyone. I am reporting your profile.",
  bad:"Wait, I'll send a photo of the stock register.",
  badT:"Went to send work photos to a stranger's profile",badFix:"With fake women's profiles, the enemy pulls secret information out of defence staff. Never give anyone anything about work, or any photo or document.",
  push:["Oh, nobody will know 😘 And yes, when is the next consignment coming?"],
  end:["…","(The profile ‘Simran’ is suddenly deleted.)"]},
 learn:{text:"This was the fake female profile trap. Enemy agencies make fake women's profiles with pretty photos and befriend staff of depots, offices and the Army. Then, ‘just to see’, they ask for documents, stock and duty details. The signs: a foreign number, a new profile, love too soon and interest in work matters.",
  q:"Which of these is a sure sign of a fake profile?",
  opts:[["She talks in Hindi",0,"Language proves nothing."],
   ["She asks for work, stock or duty details and photos",1,"Right! Asking for work information is the biggest warning sign."],
   ["Her profile photo is nice",0,"Photos are often stolen; the real sign is what she asks for."]]},
 rep:{via:"portal",ok:1,title:"Complaint about a fake profile",why:"Report the fake profile, and tell your security officer too.",
  desc:"A fake profile named ‘Simran’ befriended me from a foreign number and asked for photos of the depot's stock register and details of the stock.",done:"In defence matters, tell your security officer at once."},
 set:[Q.fblock,Q.work,Q.reqs],
 recap:["Sudden friendship and love from an unknown woman's profile: be careful.","A foreign or virtual number is a big sign.","Nothing about work, stock, duty or documents, and no photos.","Remove your workplace and posting from your profile.","Don't delete the chat: keep the evidence, block and report.","Tell your security officer at once."]});
})();
