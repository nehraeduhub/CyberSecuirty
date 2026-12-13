/* Case 10 — सोशल मीडिया जासूसी (पुस्तक “साइबर जाल”, अध्याय 10). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[10]=K.quick({id:10,title:"Social Media Spying",tease:"325 friend requests",tod:"sunset",
 hero:{look:{f:1,shirt:0x4b5320,pants:0x3f4a2a,skin:0xa36b45,hair:0x0d0a08},seat:"chair",cap1:"9:30 AM",sub1:"The unit's security office is close by",cap2:"Rana home",sub2:"Major Anjali Rana is checking social media on her phone"},
 plates:{home:"Maj A. Rana",neighbor:"Hav. Yadav"},land:"Morning… a message from an unknown ‘fan’",
 scam:{type:"chat",name:"Riya (Fauji Fan Page)",num:"+44 7700 900861",col:"#be185d",obj:"A message from an unknown ‘fan page’: reply the right way",ch:"The enemy is now in your friends list",
  lines:["Jai Hind Ma'am! 🇮🇳 I run the ‘Fauji Fan Page’. 40 people from your unit are my friends 😊","I read your post: ‘exercise from tomorrow’. Where are you going, how many people? Send some photos of the unit too, I'll put them on the page."],
  safe:"I never share anything about duty, travel or the unit. I am reporting your profile, and I'll warn the unit.",
  bad:"Yes, we are going to Rajasthan, about 200 people. Wait, I'll send photos.",
  badT:"Gave an unknown page details of the exercise and the unit",badFix:"By joining such small bits of information, the enemy builds a full map of the unit. Never share travel, places or numbers.",
  push:["Very good! And which officers are going? Send their profiles too na."],
  end:["…","(The page and the profile suddenly vanish. It turns out the same network had already sent 325 requests to people in the unit.)"]},
 learn:{text:"This was social media espionage. The enemy makes fake profiles and ‘fan pages’ and sends requests to hundreds of soldiers and their families at once. Then, from their public posts, it pieces together the unit, exercises, travel, locations and family. One post looks small, but together they make a full map.",
  q:"Which of these posts helps the enemy?",
  opts:[["Diwali greetings",0,"There is no sensitive information in it."],
   ["‘2 weeks of exercises from tomorrow, off to Rajasthan’",1,"Right! Exercise, place and date: exactly what spies look for."],
   ["A cricket match photo, without location",0,"It has no place or unit information."]]},
 rep:{via:"portal",ok:1,title:"Complaint about a fake profile / page",why:"Report the fake page and tell the unit's security office too.",
  desc:"A fake profile named ‘Fauji Fan Page’ asked from a foreign number for details and photos of the unit's exercise and travel.",done:"Also send details of Army-related matters to your security unit."},
 set:[Q.fblock,Q.posts,Q.geo],
 recap:["Lots of unknown requests at once: a sign of planned spying.","No postings, unit, exercises, travel or locations online.","Don't post photos in uniform, or of vehicles or the camp.","Families too should not post the children's school or the husband's travel.","Profile locked, posts for friends only, location off in photos.","If you have already chatted, don't delete it: tell the security office."]});
})();
