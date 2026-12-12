/* Case 8 — Spyware (पुस्तक “साइबर जाल”, अध्याय 8: जेब में बैठा जासूस)
   आप नेहा वर्मा हैं, एक खोजी पत्रकार। जो मुलाकात सिर्फ़ फोन पर तय हुई थी, उसकी धमकी किसी अनजान नंबर से आती है।
   सही कदम: धमकी का सबूत, फोन के संकेत पहचानना, सूत्र को उस फोन से नहीं बल्कि आमने-सामने बचाना, फोरेंसिक जाँच,
   स्पाइवेयर हटाना, अपडेट, पासवर्ड बदलना, शिकायत। सारे नाम और नंबर काल्पनिक हैं। */
(function(){
const CJ=window.CJ,K=CJ.kit,dg=K.dg;
const ANON="+44 7700 900742",EDN="+91 9•••• ••455";
const isAnon=K.isNum([ANON]);
const F=()=>CJ.case8Flags;

const HEALTH=[
 ["Battery: the phone was lying unused, still 40% gone in 2 hours",1,"If the battery drains fast without use, an app may be working non-stop in the background."],
 ["The phone stays hot even when not in use",1,"Secret recording or sending data makes a phone hot."],
 ["The green dot at the top (mic on) lights up even with no call",1,"A green or orange dot means the mic/camera is on. If it lights up for no reason, someone is listening."],
 ["An app called ‘System Sync’: sent 3.2 GB of data last night",1,"Spyware hides behind names like ‘System’. Sending that much data is a big sign."],
 ["‘System Sync’ has: mic, camera, location, Accessibility and device admin",1,"No ‘sync’ app needs all of these. As device admin it also avoids being removed."],
 ["10 days ago: tapped the link in a ‘parcel on hold’ SMS",1,"Spyware often gets into phones through links like this. The phone has acted strange since that day."],
 ["Wallpaper: a photo of mountains",0,"The wallpaper is no danger."],
 ["Screen brightness: auto",0,"This is a normal setting."]];

const NEED=[["osUpd","System update (security patch) installed",s=>s.osUpd],["autoUpd","Auto-update for phone and apps",s=>s.autoUpd],["advProt","Advanced Protection / Lockdown Mode",s=>s.advProt],["pwd","All passwords changed from a clean device",s=>s.pwd]];
const SETTINGS={
 root:{title:"Settings",items:[{t:"Apps",sub:"Installed apps and their permissions",go:"apps"},{t:"System update",sub:"Security patch 3 months old",go:"upd"},{t:"Security and privacy",sub:"Advanced Protection",go:"sec"},{t:"Accounts and passwords",sub:"Email, social, two-step",go:"acc"}]},
 apps:{title:"Apps",sub:"Settings",items:[{t:"System Sync",sub:"Installed: 10 days ago · unknown source",go:"spy"},{t:"Messaging app",sub:"From Play Store",go:"acc"}]},
 spy:{title:"System Sync",sub:"App info · unknown source",items:[
  {t:"Microphone permission",sub:"Can record what you say even without a call",tog:"micP",real:"Settings > Apps > app > Permissions > Microphone > Don't allow"},
  {t:"Camera permission",sub:"Secret photos/videos",tog:"camP",real:"Settings > Apps > app > Permissions > Camera > Don't allow"},
  {t:"Location permission",sub:"Where you are, every moment",tog:"locP",real:"Settings > Apps > app > Permissions > Location > Don't allow"},
  {t:"Device admin app",sub:"While this is on, the app cannot be removed",tog:"devA",real:"Settings > Security & privacy > Device admin apps > app > Deactivate"},
  {t:"Uninstall app",sub:"Turn off device admin first",tog:"rmSpy",real:"Settings > Apps > app > Uninstall"}]},
 upd:{title:"System update",sub:"Phone",items:[
  {t:"Install system update",sub:"New security patch: closes the phone's known holes",tog:"osUpd",real:"Settings > System > Software update > Download and install"},
  {t:"Auto-update for phone and apps",sub:"Patches automatically from now on",tog:"autoUpd",real:"Settings > System > Software update > Auto download, and Play Store > Auto-update apps"}]},
 sec:{title:"Security and privacy",sub:"Phone",items:[
  {t:"Advanced Protection (Lockdown Mode)",sub:"For high-risk people like journalists and officials: strict blocks on unknown links, attachments and apps",tog:"advProt",real:"Android: Settings > Security & privacy > Advanced Protection · iPhone: Settings > Privacy & Security > Lockdown Mode"},
  K.S.spam]},
 acc:{title:"Accounts and passwords",sub:"Settings",items:[
  {t:"All passwords changed (from another, clean phone or computer)",sub:"So the passwords the spyware read become useless",tog:"pwd",real:"Email, social media, bank: from a clean device, Settings > Security > Change password"},
  K.S.twostep]}};

CJ.cases[8]={
 need:NEED,shield:[
  ["signs",["osUpd"],"An old security patch opens a road for spyware. Install the phone's system update now."],
  ["editor",["autoUpd"],"Turn on auto-update for the phone and apps, so every security patch gets applied automatically from now on."],
  ["forensic",["advProt"],"You are at high risk: turn on Advanced Protection (Lockdown Mode)."],
  ["clean",["pwd"],"The spyware may have read your passwords. Change all passwords from a clean device."]],
 reset(){CJ.case8Flags={}},
 id:8,title:"Spyware",headline:"Spyware: the spy in your pocket",mins:8,
 lobby:"A meeting fixed only over the phone, and a threat about it from an unknown number. Spot the phone's signs, protect the source, get the spy out of the phone.",
 brief:`Investigative journalist <b>Neha Verma</b> is working on a land scam story. One night a message comes from an unknown number: <b>“Don't go to the old warehouse at 10 tomorrow morning.”</b> She had fixed this meeting with her source only over the phone. The 2021 Pegasus affair showed that a phone can be in your hand and still be watched by someone else.`,
 source:"Source: Supreme Court, 27 October 2021 (chapter 8 of the book “Cyber Jaal”)",
 mission:"You are Neha Verma. Keep the threat as evidence, spot the phone's signs, warn the source in person and not from that phone, get a forensic check, remove the spyware, update the phone and file a complaint.",
 npcs:[{id:"editor",name:"Vinod Tripathi (editor)",place:"neighbor",look:"old",voice:"old",seat:"none"},
  {id:"expert",name:"Arjun Mehta (cyber forensics expert)",place:"neighbor",at:[2.4,.8],look:{shirt:0x1e293b,pants:0x111827,skin:0x9c6849,hair:0x0d0a08},voice:"m"},
  {id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{f:1,shirt:0x7c2d12,pants:0x1f2937,skin:0xa36b45,dupatta:0xfbbf24},seat:"chair",cap1:"10:15 PM",sub1:"The story is nearly done",cap2:"Verma home",sub2:"Neha is going over the notes for her story"},
  plates:{home:"Verma home",neighbor:"Dainik Sach · office"},
  places:{home:"Your home",neighbor:"The newspaper office",boss:"The spy gang's room"},
  tod:{land:"night",threat:"night",signs:"night",editor:"night",forensic:"night",clean:"night",settings:"night",portal:"night",cell:"night",boss:"night"},
  ch:{land:["Midnight story","The land scam file is almost complete."],threat:["An unknown threat","“Don't go to the warehouse at 10 tomorrow.”"],signs:["The phone's signs","A hot phone, an open mic, an unknown app."],
   editor:["Protecting the source","Not from the spied-on phone, but face to face."],forensic:["Forensic check","Evidence first, then cleaning."],clean:["Spy out","Remove device admin, get the app out."],
   settings:["The phone's armour","Updates, Advanced Protection, new passwords."],portal:["complaint","A hacking complaint, with evidence."],cell:["The links connect","The link's server and the threat's number."],boss:["Final raid","The spy gang's room."]},
  boss:{name:"Operator of the spy gang",short:"Spyware operator",look:{shirt:0x111827,pants:0x0f172a,skin:0x8d5b3d,hair:0x0d0a08},cop:"cyber",hq:"spy",
   raid:"Police surround the spy gang's room",inCap:"Inside: the spying control room",inSub:"Conversations, locations and photos from dozens of phones",
   shout:"Stop! I was only… ‘syncing’ data!",taunts:["One ‘parcel’ link, and the whole phone is mine!","The mic is mine, the camera is mine, the location is mine!","Nobody suspects a name like ‘System Sync’!"],
   arrestT:"Spy gang caught!",arrestS:"Inspector Meera had the spyware's server shut down and informed the owners of the phones being watched.",arrestCap:"Your phone is yours again",
   copLine:"Getting into people's phones to listen to them and threaten them: a serious crime under the IT Act. You are under arrest.",winSub:"The spy in the pocket is caught",escaped:"Spyware"}},
 phoneData(){return {
  homeTip:"Remember: no unknown links, keep the phone updated, and no sensitive talk on a phone you suspect.",
  missed:0,recents:[{name:"Vinod sir (editor)",num:EDN,col:"#0f766e",type:"out",t:"Evening"}],
  contacts:[{name:"Vinod sir (editor)",num:EDN,col:"#0f766e"}],
  threads:{
   src:{id:"src",name:"Source ‘R’",num:"+91 9•••• ••730",col:"#475569",msgs:[{text:"I'll show the papers at the old warehouse at 10 tomorrow morning. Don't tell anyone.",time:"Yesterday"},{me:true,text:"OK, 10 o'clock.",time:"Yesterday"}],unread:0,last:1,replies:[]},
   anon:{id:"anon",name:ANON,num:ANON,col:"#7f1d1d",unknown:true,msgs:[],unread:0,last:0,replies:[]},
   care:{id:"care",name:"Device care",num:"Phone notice",col:"#0369a1",msgs:[],unread:0,last:0,replies:[]},
   sms:{id:"sms",name:"VK-DLVRY",num:"SMS",col:"#334155",msgs:[{text:"Your parcel is on hold because the address is incomplete. Update the address within 24 hours:",link:{url:"parcel",text:"dlvry-update.example/track"},time:"10 days ago"}],unread:0,last:0,replies:[]}},
  files:{health:{kind:"fir",name:"Phone health report",title:"Phone health report",sub:"Device care · last 24 hours",lines:HEALTH,found:{},help:"Tap whatever makes you suspect the phone is spying.",say:["The phone's health report is open.","Tap whatever looks suspicious."]}},
  bank:{name:"Jan Seva Bank",acc:"XX9930",bal:54100,tx:[{n:"Salary credited",d:"On the 1st",a:39500}]},
  bankSettings:[],
  set:{micP:true,camP:true,locP:true,devA:true,rmSpy:false,osUpd:false,autoUpd:false,advProt:false,pwd:false,twostep:false,spam:false},
  settings:JSON.parse(JSON.stringify(SETTINGS)),
  dial(num){
   if(num===EDN)return {id:"edc",name:"Vinod sir (editor)",col:"#0f766e",voice:"old",script:K.say1(["Neha? Don't say anything on this phone. Come straight to the office, I'm here."],"edcall")};
   if(isAnon(num))return {id:"anonc",name:ANON,col:"#7f1d1d",voice:"scam",script:K.say1(["(laughs) We know everything, madam. Drop the story."],"callanon")};
   return K.std(num)},
  web:{suggest:["Signs of spyware in a phone","Cyber crime complaint"],
   search(q){const R={adv:{title:"Signs of spyware in a phone, and what to do",show:"CERT-In style advice · practice",url:"adv",desc:"Battery, a hot phone, the mic dot, unknown apps and data: spot them and take safe steps."},portal:K.pages.portalInfo};
    return q.includes("complaint")||q.toLowerCase().includes("portal")?[R.portal,R.adv]:[R.adv,R.portal]},
   page(u){
    if(u==="parcel")return {show:"dlvry-update.example",html:`<div class="wp"><h3>⚠️ This page has been taken down</h3><p class="warn">This is the same link that was tapped 10 days ago. Pages like this work once and disappear.</p></div>`};
    if(u==="adv")return {show:"Cyber advice · practice",html:K.PRACT+`<div class="wp"><h3>If you suspect spyware</h3><ul><li>Don't talk about sensitive things on that phone, and don't message sources from it.</li><li>Before resetting the phone, get an expert to make a forensic copy (evidence).</li><li>Remove the unknown app's permissions and ‘device admin’, then uninstall it.</li><li>Install system updates; high-risk people should turn on Advanced Protection/Lockdown Mode.</li><li>Change all passwords from a clean device; complain on cybercrime.gov.in.</li></ul></div>`};
    if(u==="portal")return K.portal({title:"Hacking / spying complaint",cats:["Online financial fraud","Hacking / spyware / data theft","Social media / fake profile"],ok:1,catHint:"Check the category again: spyware was put on the phone to spy.",
     fields:[{id:"pApp",label:"Name of the suspicious app",ph:"App name",check:v=>v.toLowerCase().includes("sync")?"":"Find the app's name in the phone health report or Settings > Apps: System Sync."},
      {id:"pNum",label:"Number that sent the threat",ph:"+44 …",check:v=>isAnon(v)?"":"Copy the threat number from its chat and paste it."},
      {id:"pDesc",area:1,label:"Description",ph:"What happened?",check:v=>v.length<15?"Write at least one sentence in the description, or add the suggested description.":""}],descId:"pDesc",
     desc:"Spyware called ‘System Sync’ was found on my phone. It came through a ‘parcel’ SMS link. My conversations were listened to and I got a threat from a foreign number. The expert has the forensic copy.",
     done:"Keep the forensic copy and the complaint number safe; the investigation will rely on them."});
    return null}}}},

 steps:[
  {id:"land",obj:"Night: journalist Neha is working on her story",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"threat",obj:"A threat from an unknown number: open the chat and save the evidence",hint:"Messages > the unknown number > ⋮ at the top > ‘Save evidence’. Don't reply.",
   enter:W=>W.after(2000,()=>W.phone.typeMsg("anon",{text:"Don't go to meet ‘R’ at the old warehouse at 10 tomorrow morning, madam. And forget the story. 🙂"},2000)),
   progress:W=>`${W.phone.thread("anon").saved?"✔":"○"} Save evidence`,
   on:(t,d,W)=>W.phone.thread("anon").saved,
   done:W=>W.after(900,()=>W.msg("How do they know this?","You fixed this meeting with ‘R’ only over the phone… could your phone itself be the spy?"))},
  {id:"signs",obj:"Check the phone's signs: read the device care report",hint:"Messages > ‘Device care’ > open the report. Tap everything suspicious.",
   progress:W=>{const f=W.phone.state.d.files.health;return `Signs found: ${Object.keys(f.found).filter(k=>f.lines[k][1]).length}/6`},
   enter:W=>W.after(1800,()=>W.phone.addMsg("care",{text:"The battery is draining unusually and the phone is hot. See the full report.",file:{id:"health",name:"Phone health report",kind:"fir",icon:"⚕",size:"Last 24 hours"}})),
   on:(t,d)=>t==="file:done"&&d.id==="health"},
  {id:"editor",obj:"Source ‘R’ is in danger: talk to the editor face to face",place:"neighbor",hint:"Don't message ‘R’ from this phone. ‘The newspaper office’ on the map (auto: T). Press E near the editor.",
   enter:W=>W.after(2500,()=>{const t=W.phone.thread("src");t.replies=[{t:"Tomorrow's meeting is cancelled! My phone is hacked.",ev:"msgsrc"}];W.phone.typeMsg("src",{text:"10 tomorrow, confirmed? The papers are ready."},1500)}),
   on:t=>t==="edOk"},
  {id:"forensic",obj:"Get the phone checked by forensics expert Arjun",place:"neighbor",hint:"In the office, press E near Arjun Mehta (or the editor).",on:t=>t==="forOk",
   done:W=>W.cine(W.npcShot("expert","Forensic copy ready","“Evidence first, then cleaning. Now get the spy out.”"))},
  {id:"clean",quick:{t:"Remove device admin and permissions, get the spyware out",fn:W=>W.applySet({devA:false,micP:false,camP:false,locP:false,rmSpy:true},"Device admin off, mic/camera/location off, System Sync uninstalled")},obj:"Spy out: get ‘System Sync’ off the phone",
   hint:"Phone > Settings > Apps > ‘System Sync’. First turn off ‘Device admin’, then ‘Uninstall app’.",
   progress:W=>{const s=W.phone.state.d.set;return `${s.devA?"○":"✔"} Device admin off<br>${s.micP||s.camP||s.locP?"○":"✔"} Mic, camera, location off<br>${s.rmSpy?"✔":"○"} App uninstalled`},
   on:(t,d,W)=>t==="set"&&W.phone.state.d.set.rmSpy},
  {id:"settings",quick:{t:"Apply all the safety settings at once",fn:W=>W.applySet({osUpd:true,autoUpd:true,advProt:true,pwd:true},"System update, auto-update, Advanced Protection, new passwords")},obj:"The phone's shield: 4 settings",hint:"Phone > Settings: System update, Security and privacy, Accounts and passwords.",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"portal",copy:[["Suspicious app","System Sync"],["Threat number",ANON]],form:{url:"portal",vals:{pCat:"1",pApp:"System Sync",pNum:ANON,pDesc:"@sug"}},obj:"File a hacking/spying complaint on the portal",
   hint:"Browser > ‘cyber crime complaint’ > portal. Category ‘Hacking / spyware’. Copy the threat number from its chat.",on:t=>t==="web:portal"},
  {id:"cell",obj:"Go to the Cyber Cell and meet Inspector Meera",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch the spy gang's operator",place:"boss",hint:"The room with the red light on the map. Press E near the operator and give the right answers.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg),f=F(),P=W.phone,s=P.state.d.set;
  if(t==="msg:open"&&d.id==="anon"&&!f.seen){f.seen=1;P.thread("anon").replies=[{t:"How do you know this?! Who are you?",ev:"argue"}]}
  if(t==="msg:reply"&&d.id==="anon"&&d.ev==="argue")M("argue","Argued with the person making threats","Replying tells them you are scared. Don't reply; save the evidence.",5);
  if(t==="msg:reply"&&d.id==="src"&&d.ev==="msgsrc"){f.leak=1;M("msgsrc","Messaged the source from the spied-on phone","The spyware is reading this message too! Get word to the source in person, through someone you trust.",15);P.thread("src").replies=[]}
  if(t==="msg:link"&&d.url==="parcel"){P.go({a:"web",url:"parcel"});M("parcel","Opened the same suspicious link again","Never open links in unknown SMS, especially ‘parcel on hold’ ones.",5)}
  if(t==="callanon")M("callanon","Called the threat number yourself","Don't contact people making threats. Keep the evidence and complain.",5);
  if(t==="set"&&d.k==="rmSpy"&&d.v&&s.devA){s.rmSpy=false;P.render();P.toast("The app won't uninstall! It has made itself ‘device admin’. Turn off device admin first.",5200)}
  if(t==="set"&&d.k==="rmSpy"&&s.rmSpy){P.state.d.settings.apps.items=P.state.d.settings.apps.items.filter(x=>x.go!=="spy");s.micP=s.camP=s.locP=false}},

 talk(id,W){const st=W.step(),f=F();
  if(id==="editor"&&st==="forensic")id="expert";
  if(id==="editor"){if(st==="editor")W.dialog("Vinod Tripathi (editor)","Neha? At the office this late? And where is your phone?",[
    {t:"Sir, I think my phone is spying on me. I left it locked in the car. Please send someone you trust to tell ‘R’ in person that tomorrow's meeting is cancelled.",fn:()=>{W.good("Right! Away from the suspect phone, face to face.",30);
     W.dialog("Vinod Tripathi (editor)","That was wise. I'll send a man I trust to ‘R’'s house. And I've called Arjun from cyber forensics, he's here. Show him the phone.",[{t:"Yes, sir.",fn:()=>{W.dialogClose();CJ.emit("edOk",{})}}])}},
    {t:"Sir, I'll message ‘R’ from my phone right now not to come.",fn:()=>{W.mistake("edmsg","Thought of warning the source from the spied-on phone","Telling through the phone that is listening means telling the fraudster.",10);
     W.dialog("Vinod Tripathi (editor)","No, no! That very phone is listening to everything. I'll send someone I trust to ‘R’'s house. And show the phone to Arjun from forensics, he's here.",[{t:"You're right.",fn:()=>{W.dialogClose();CJ.emit("edOk",{})}}])}}]);
   else W.dialog("Vinod Tripathi (editor)",["land","threat","signs"].includes(st)?"The story will be done by tomorrow, won't it, Neha?":"‘R’ is safe. Now the story will be printed, and the spies will be caught.",null)}
  if(id==="expert"){if(st==="forensic")W.dialog("Arjun Mehta","Give me the phone… yes, ‘System Sync’ is spyware. It has made itself device admin, and the mic and location are on. I've made a forensic copy as evidence. What will you do next?",[
    {t:"I'll remove device admin and the permissions and get the app out, update the phone, and change all passwords from a clean device.",fn:()=>{W.dialogClose();W.good("Exactly the right order.",20);CJ.emit("forOk",{})}},
    {t:"I'll just factory reset the phone.",fn:()=>{W.mistake("reset","Thought of resetting straight away without evidence","A reset wipes the evidence of spying. Forensic copy first, then cleaning.",5);
     W.dialog("Arjun Mehta","I've taken the copy, so the evidence is safe now. But a reset alone isn't enough: the passwords must change and the phone must be updated too.",[{t:"Got it: I'll remove the app, update, and change the passwords.",fn:()=>{W.dialogClose();CJ.emit("forOk",{})}}])}}]);
   else W.dialog("Arjun Mehta",st==="editor"?"Hello. Talk to Vinod first.":"Always keep the phone and apps updated. Unknown links, never.",null)}
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Neha, your complaint and Arjun's forensic report show that the ‘parcel’ link's server and the threat number belong to the same gang. They were paid to watch the phones of journalists and officials. The raid is tonight.",[{t:"I'll come too.",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello. First file a complaint on the portal, then come.",null)}},

 quiz:[
  ["The phone stays hot without use, the battery drains fast and the mic dot lights up. What then?",["Nothing, it's an old phone","It may be a sign of spyware; check the apps and permissions","Put the phone in cold water","Lower the brightness"],1,"Together these three are a big sign."],
  ["If you suspect a spy in your phone, how do you talk about important things with a source or family?",["Message from the same phone","Call from the same phone","Away from the suspect phone, face to face or from a clean device","Post on social media"],2,"Talking on the phone that is listening means telling the spy."],
  ["Spyware is found. Before resetting the phone?",["Nothing","Get an expert to make a forensic copy (evidence)","Sell the phone","Break the SIM"],1,"A reset wipes the evidence."],
  ["An app has made itself ‘device admin’ and won't uninstall. What then?",["Throw away the phone","First turn off device admin, then uninstall","Update the app","Wait"],1,"While device admin is on, the app cannot be removed."],
  ["After removing spyware, where do you change passwords from?",["From the same phone, at once","From a clean phone or computer","No need to change passwords","Tell a friend"],1,"The spy may have read the old passwords."],
  ["Which setting should high-risk people like journalists or officials keep on?",["Dark mode","Advanced Protection / Lockdown Mode","Live wallpaper","Auto-brightness"],1,"It puts strict blocks on unknown links, attachments and apps."]],
 loot:[
  ["Clue 1","The phone's signs","A hot phone, fast battery drain, the mic dot for no reason: pay attention."],
  ["Clue 2","Fooled by a name","Spy apps hide behind names like ‘System’ or ‘Sync’."],
  ["Clue 3","In through a link","Spyware comes in through SMS links like ‘parcel on hold’."],
  ["Clue 4","Face to face","No sensitive talk on a suspect phone."],
  ["Clue 5","Evidence first","Forensic copy before a reset; then remove device admin and get the app out."],
  ["Clue 6","Updates and passwords","System update, Advanced Protection, and new passwords from a clean device."]],
 recap:["Spyware can reach the mic, camera, location and messages without telling you.","A hot phone, fast battery drain, the mic dot and unknown apps: learn to spot these signs.","Don't talk about sensitive things with sources or family on a suspect phone.","Before a reset, get an expert to make a forensic copy, then remove the app.","Keep the phone updated; at high risk, Advanced Protection/Lockdown Mode.","Change passwords from a clean device and complain on cybercrime.gov.in."]
};
CJ.case8Flags={};
})();
