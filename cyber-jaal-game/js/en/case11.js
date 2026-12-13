/* Case 11 — जियो-टैगिंग (पुस्तक “साइबर जाल”, अध्याय 11). छोटा केस: js/kit.js का K.quick. सारे नाम और नंबर काल्पनिक हैं। */
(function(){const CJ=window.CJ,K=CJ.kit,Q=K.SQ;
CJ.cases[11]=K.quick({id:11,title:"Geo-tagging",tease:"A selfie that gave away secrets",tod:"sunset",
 hero:{look:{shirt:0x556b2f,pants:0x3f4a2a,skin:0x8d5b3d,hair:0x0d0a08},seat:"chair",cap1:"6:00 pm",sub1:"A talk with home after many days",cap2:"Naik Vijay Singh's home",sub2:"A lighter heart… so he posted a selfie"},
 plates:{home:"Naik Vijay Singh",neighbor:"Sharma Niwas"},land:"A selfie went up… and a message came from a stranger",
 scam:{type:"chat",name:"Karan (MitraBook)",num:"+44 7700 900627",col:"#7c3aed",obj:"A stranger's message about the selfie: reply the right way",ch:"A photo is never just a photo",
  lines:["Bro, awesome selfie! 🔥 The vehicles behind look great too.","Your photo shows the location, that's the post near the border, right? How many vehicles are there? Send more photos na!"],
  safe:"Bro, I don't share my duty location or photos. I am removing the selfie, and reporting your profile.",
  bad:"Yes bro, I'm right there. Wait, I'll send more photos of the camp.",
  badT:"Went to send a stranger the duty location and camp photos",badFix:"From a photo's background and its hidden location, the enemy learns the place, the vehicles and the deployment. Never post photos from duty.",
  push:["Come on yaar, just one more photo, from the side with the vehicles 😎"],
  end:["…","(The profile is gone. Vijay deleted his post.)"]},
 learn:{text:"This was the danger of geo-tagging. Besides your face, a photo shows the background, vehicles, the direction of the road and a hidden location. If the camera's location setting is on, the place is added to every photo. By joining posts over time, anyone can learn your movements and routine. That is why the Army has warned about such photos too.",
  q:"What should you check before posting a photo?",
  opts:[["Only that the face looks good",0,"The background behind the face and the location give away secrets too."],
   ["That no vehicle, equipment or place shows in the background, and location is off",1,"Right! Never post live from a duty location."],
   ["That a nice filter is on the photo",0,"A filter does not hide the location."]]},
 rep:{via:"portal",ok:1,title:"Complaint about a suspicious profile",why:"Report the profile asking for duty information, and tell the unit.",
  desc:"After seeing my selfie's location, an unknown profile named ‘Karan’ asked from a foreign number for photos of my duty location, the vehicles and the camp.",done:"In Army matters, tell your security officer too."},
 set:[Q.geo,Q.posts,Q.tags],
 recap:["Don't post live from a sensitive place.","Keep the location permission of the camera and social media apps off.","Don't share photos of military vehicles, equipment or buildings.","Look carefully at a photo's background before posting.","Don't make the location of your home, school or daily routine public.","Report anyone asking for duty information, and tell your security officer."]});
})();
