/* Case 2 — हनी ट्रैप (पुस्तक “साइबर जाल”, अध्याय 2). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[2]=K.quick({id:2,title:"Honey Trap",tease:"A New Friend",tod:"sunset",
 hero:{look:{shirt:0x6b7a4a,pants:0x2f3440,skin:0x7b4b30,hair:0x0d0a08},seat:"chair",cap1:"6:15 pm",sub1:"The colony of a soldier home on leave",cap2:"Havildar Amit Kumar's house",sub2:"Home-made tea after months… and a new friend on the phone"},
 plates:{home:"Hav. Amit Kumar",neighbor:"Sharma Niwas"},land:"An evening on leave… a message from a new ‘friend’",
 scam:{type:"chat",name:"Priya Sharma (MitraBook)",num:"+44 7700 900213",col:"#be185d",obj:"Read the messages from your new ‘friend’ Priya and reply the right way",ch:"Sweet talk, real motive",
  lines:["Hi Amit ji! I saw your photo in uniform, felt so proud 😊","I am from a defence family too. Where is your posting these days?","Show me some photos of your unit na ❤️ Let's talk on WhatsApp, someone may see us here."],
  safe:"Sorry, I never talk about duty, postings or my unit with strangers. I am blocking and reporting you.",
  bad:"Yes, our unit is near the border right now. Wait, I'll send some photos.",
  badT:"Gave a stranger's profile details of posting and unit",badFix:"In a honey trap, the enemy wins trust with a pretty fake profile and pulls out military information. Never share anything about duty, or any photo.",
  push:["Wow! Send more photos na, the ones with the vehicles and the camp 😍","Don't tell anyone, this is our secret."],
  end:["…","(The profile suddenly disappears.)"]},
 learn:{text:"This was a honey trap. The enemy or scammers make fake profiles with pretty photos and befriend soldiers and government staff in particular. They win trust with sweet talk, then ask for postings, unit details and photos. Later they use the same chats to blackmail.",
  q:"A stranger's profile asks for your posting and unit photos. What do you do?",
  opts:[["It's a friend, give a little information",0,"No. This is exactly what the enemy needs. Share nothing about duty."],
   ["Tell nothing, block and report, and inform your security officer",1,"Right! Save the evidence, block and report, and tell your security officer."],
   ["Delete the chat and forget it",0,"Deleting wipes out the evidence. Save the evidence first, then report."]]},
 rep:{via:"portal",ok:1,title:"Complaint about a fake profile",why:"File a complaint about the fake profile on cybercrime.gov.in, so other soldiers are not trapped.",
  desc:"A fake MitraBook profile named ‘Priya Sharma’ befriended me and asked for my posting and photos of my unit; it gave a foreign number.",done:"In cases linked to the army, be sure to tell your security officer too."},
 set:[Q.fblock,Q.friends,Q.reqs],
 recap:["Be careful when a stranger's pretty profile suddenly becomes your friend.","Never talk about postings, unit, duty or travel with strangers.","Do not post or send photos in uniform or of the camp.","Do not delete the chat: save the evidence, then block and report.","Tell your security officer at once.","Keep your profile locked and your friends list hidden."]});
})();
