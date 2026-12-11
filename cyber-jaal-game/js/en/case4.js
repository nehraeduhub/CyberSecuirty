/* Case 4 — Deepfake स्कैम (पुस्तक “साइबर जाल”, अध्याय 4: जब चेहरा आपका हो, सच आपका न हो)
   आप अंजलि हैं (कॉलेज छात्रा)। सोशल फ़ीड पर एक ‘IPS अधिकारी’ का वीडियो: “घर बैठे ₹30,000 महीना, रजिस्ट्रेशन ₹499”।
   सही कदम: वीडियो की जाँच, परिवार/मोहल्ले को सावधान करना, आधिकारिक वेबसाइट से पुष्टि, रिपोर्ट, आंटी को रोकना, 1930,
   अपनी फोटो-वीडियो की प्राइवेसी। ‘IPS कविता राठौर’ काल्पनिक पात्र है; सारे नंबर काल्पनिक हैं। */
(function(){
const CJ=window.CJ,K=CJ.kit,dg=K.dg;
const WA="+91 50873 21904",UPI="sarkarikaam.reg@okfake";
const isWa=K.isNum([WA]);
const F=()=>CJ.case4Flags;

/* a uniformed officer speaking; the lips lag the words and the eyes never blink */
const OFFICER=(big)=>`<svg viewBox="0 0 300 ${big?200:170}"><rect width="300" height="200" fill="#1e3a5f"/><rect x="0" y="0" width="300" height="34" fill="#13284a"/><text x="10" y="22" font-size="13" fill="#fde68a" font-weight="700">“Government scheme” · earn from home</text>
 <path d="M90 200c0-46 26-74 60-74s60 28 60 74z" fill="#b39a62"/><rect x="138" y="118" width="24" height="16" fill="#c08a60"/><ellipse cx="150" cy="96" rx="30" ry="36" fill="#c68e5d"/><path d="M118 92c0-42 64-42 64 0-8-18-20-22-32-22s-24 4-32 22z" fill="#1b130e"/><path d="M116 80c4-24 64-24 68 0z" fill="#3b4a2a"/><rect x="113" y="76" width="74" height="9" rx="4" fill="#2c3820"/>
 <ellipse cx="139" cy="96" rx="4" ry="3.4" fill="#111"/><ellipse cx="161" cy="96" rx="4" ry="3.4" fill="#111"/><ellipse cx="150" cy="116" rx="8" ry="2.6" fill="#7a2e2e"><animate attributeName="ry" values="2.6;2.6;6;2.6" dur="1.3s" repeatCount="indefinite"/></ellipse>
 <rect x="168" y="150" width="30" height="9" fill="#1e3a5f"/><text x="183" y="157" font-size="6" fill="#fff" text-anchor="middle">K RATHORE</text><path d="M120 140 l6 26 M180 140 l-6 26" stroke="#c9a54a" stroke-width="3"/>
 <rect x="0" y="${big?170:140}" width="300" height="30" fill="#000a"/><text x="10" y="${big?190:160}" font-size="12" fill="#fff">₹30,000/month · registration ₹499 · WhatsApp ${WA}</text></svg>`;
const VLINES=[
 ["The lips and the voice don't match: the words are heard first, the lips move later",1,"In a deepfake the voice is made separately and added, so the lips and the words often don't match."],
 ["The eyes don't blink even once in the whole video; the edges of the face are blurred",1,"A face made by AI shows glitches in the blinking, the edges of the hair and near the neck."],
 ["The voice is flat, with no sound of breathing, and a robot-like stretch here and there",1,"An AI voice often has no feeling and no breathing; the words sound stretched."],
 ["The uniform, badge and nameplate look exactly right",0,"This is not suspicious, but it is not proof either: criminals take a real video and change the face or the voice in it."],
 ["The page says ‘Official’, but it is 6 days old and not verified",1,"Officers' real pages are old and verified; anyone can put ‘Official’ in a name."],
 ["A private WhatsApp number for contact, no .gov.in website",1,"Information about a government scheme is on a .gov.in website, not on a private number."],
 ["A ₹499 registration fee for a ‘government scheme’",1,"Asking for a fee in the name of a government job or scheme is a sure sign of fraud."]];

const NEED=[["lock","Profile lock",s=>s.lock],["posts","Posts: friends only",s=>s.posts>0],["guard","Profile photo guard",s=>s.guard],["reels","Reels/videos not public",s=>!s.reels],["tags","Review tags",s=>s.tags]];
const REAL="In the real app: Settings & privacy > Privacy Checkup";
const SETTINGS={
 root:{title:"Settings",items:[{t:"MitraBook (social app)",sub:"Profile lock, posts, reels, tags",go:"soc"},{t:"Messaging app",sub:"Privacy",go:"chat"}]},
 soc:{title:"MitraBook: Privacy",sub:"Protect your photos and videos",items:[
  {t:"Lock profile",sub:"So strangers can't see your photos and videos",tog:"lock",real:REAL+" > Profile locking"},
  {t:"Who can see your posts",radio:"posts",opts:["Everyone (public)","Friends only"],desc:"Deepfakes of people are made from their own public photos and videos.",real:REAL+" > Who can see your future posts"},
  {t:"Profile photo guard",sub:"So nobody can download your profile photo",tog:"guard",real:"Profile picture > Turn on profile picture guard (where available)"},
  {t:"Reels and videos public for everyone",sub:"Your face and voice become raw material for AI",tog:"reels",real:"Settings > Reels > Who can see / Allow downloads off"},
  {t:"My approval first when someone tags me",sub:"So your photos don't appear in others' posts without asking",tog:"tags",real:REAL+" > Review tags"}]},
 chat:{title:"Messaging app",sub:"Privacy",items:[K.S.dp,K.S.silence,K.S.twostep]}};

CJ.cases[4]={
 /* shield moments: right after these chapters, the phone asks for the matching safety settings */
 need:NEED,shield:[
  ["feed",["reels", "guard"],"Deepfakes are made from your public videos and photos. Don't keep reels public, and turn on profile photo guard."],
  ["group",["tags"],"So nobody can tag you in a fake video: turn on tag review."],
  ["verify",["posts"],"Show posts to friends only, so scammers can't lift your pictures."],
  ["report",["lock"],"Lock your profile — strangers won't be able to see any of your photos now."]],
 reset(){CJ.case4Flags={}},
 id:4,title:"Deepfake Scam",headline:"Deepfake: when the face is yours, but the truth isn't",mins:9,
 lobby:"A viral video shows an ‘IPS officer’ promising money from home. Checking the video, confirming with the true source, reporting and protecting the neighbourhood.",
 brief:`At night a video shows up on the phone: a woman officer in police uniform says, <b>“Work from home and earn up to thirty thousand rupees a month.”</b> The face looks real, and so does the voice. But the story is false: criminals added a fake AI voice to a real officer's video and spread it on social media. People believed it.`,
 source:"Source: Times of India, 14 August 2024 (Chapter 4 of the book “Cyber Jaal”)",
 mission:"You are Anjali. Catch the lies in the viral video, warn the neighbourhood group, confirm with the official website, report the video, stop Kamla Aunty from sending money and protect your photos and videos.",
 npcs:[{id:"kamla",name:"Kamla Aunty (neighbour)",place:"neighbor",look:"aunty",voice:"f",seat:"none"},
  {id:"officer",name:"Head Constable Yadav",place:"police",look:"police",voice:"cop"},
  {id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{f:1,shirt:0xc7365f,pants:0xf0e2cc,skin:0xa77452,dupatta:0xf2c14e},seat:"chair",cap1:"9:30 pm",sub1:"Dinner is over in the colony; phones are glowing",cap2:"Anjali's house",sub2:"The college project is done… now just a little time on the phone"},
  plates:{home:"Ramesh Kumar",neighbor:"Kamla Niwas"},
  places:{home:"Your home",neighbor:"Kamla Aunty's house",boss:"Deepfake studio"},
  tod:{land:"dusk",feed:"dusk",group:"dusk",verify:"night",report:"night",aunty:"night",c1930:"night",privacy:"night",cell:"night",boss:"night"},
  ch:{land:["Late-night scrolling","One video is at the top of the feed…"],feed:["The Viral Video","The face looks real… but is the truth real too?"],group:["The neighbourhood group","One forward reaches a hundred people."],
   verify:["The source of truth","What does the real police website say?"],report:["Report","Stopping a lie is a responsibility too."],aunty:["Kamla Aunty","She is about to send ₹4,999!"],
   c1930:["Golden hour","₹499 is gone… it can still be stopped."],privacy:["The face's armour","Your photo, your voice: don't let them become someone else's weapon."],cell:["The links connect","The video is down… now it's the makers' turn."],boss:["Final raid","Who is behind the green screen?"]},
  boss:{name:"Deepfake video editor",short:"Deepfake editor",look:{shirt:0x0f766e,pants:0x1f2937,skin:0x9c6849,hair:0x0d0a08},cop:"cyber",join:["officer"],hq:"deep",
   raid:"The police surround the deepfake studio",inCap:"Inside: the AI deepfake studio",inSub:"Green screens, face maps and fake voices",
   shout:"Stop! The AI made the video, not me!",taunts:["People believe whatever their eyes see!","Real face, real voice… how will you catch it?","One video, lakhs of shares, thousands of registrations!"],
   arrestT:"The deepfake is exposed!",arrestS:"Inspector Meera has caught the deepfake gang.",arrestCap:"The truth is out",
   copLine:"AI was your weapon, but the eye of the law is faster. You are under arrest for fake identity and fraud.",winSub:"Not everything you see is true",escaped:"Deepfake"}},
 phoneData(){return {
  homeTip:"Remember: don't trust a video because of a uniform, a face or a voice. Confirm with the official website.",
  missed:0,recents:[{name:"Papa",num:"+91 9•••• ••101",col:"#1d4ed8",type:"in",t:"19:05"}],
  contacts:[{name:"Papa",num:"+91 9•••• ••101",col:"#1d4ed8"},{name:"Kamla Aunty",num:"+91 9•••• ••560",col:"#0e7490"}],
  threads:{
   grp:{id:"grp",name:"Neighbourhood group 🏠",num:"38 members",col:"#15803d",msgs:[{from:"Gupta Aunty",fc:"#b45309",text:"No water tomorrow morning, store some.",time:"18:20"}],unread:0,last:1,replies:[]},
   papa:{id:"papa",name:"Papa",num:"+91 9•••• ••101",col:"#1d4ed8",msgs:[{text:"Beta, is the project done? Sleep early.",time:"21:02"}],unread:0,last:2,replies:[]},
   sms:{id:"sms",name:"CYBER-1930",num:"Government SMS",col:"#334155",msgs:[],unread:0,last:0,replies:[]}},
  files:{dfv:{kind:"fir",style:"soc",name:"Video: IPS Kavita Rathore (Official)",top:`<div class="ptop">${OFFICER(1)}</div>`,lines:VLINES,found:{},help:"Watch the video carefully. Tap whatever seems wrong.",say:["The video is playing.","Tap whatever seems wrong."]}},
  social:{app:"MitraBook",me:"Anjali Kumar",setKey:"soc",unread:0,requests:[],posts:[
   {id:"q1",name:"College Cultural Club",col:"#7c3aed",time:"2 hours",text:"The annual fest photos are up! 🎉",likes:212}]},
  bank:{name:"Your bank",acc:"XX2203",bal:8400,tx:[{n:"From Papa",d:"On the 1st",a:3000}]},
  bankSettings:[],
  set:{lock:false,posts:0,guard:false,reels:true,tags:false,dp:0,silence:false,twostep:false},
  settings:SETTINGS,
  dial(num){
   if(num==="+91 9•••• ••101")return {id:"papac",name:"Papa",col:"#1d4ed8",voice:"m",script:K.say1(["Yes beta? That video? Someone sent it to me too. If they ask for a fee in the name of a government job, know that it's a scam."])};
   if(num==="+91 9•••• ••560")return {id:"kamlac",name:"Kamla Aunty",col:"#0e7490",voice:"f",script:K.say1(["Yes beta, I'm at home. Come over, I was just about to send the money."])};
   if(isWa(num))return {id:"wa",name:num,col:"#7f1d1d",voice:"scam",script:K.say1(["Government scheme helpdesk. Send ₹499 for registration and you'll get work today."],"callwa")};
   return K.std(num,{ivr:()=>F().aunty?{lost:1,tell:"My neighbour Kamla ji sent ₹499 by UPI tonight, fooled by a deepfake video's ‘government scheme’. I have the UPI ID."}:null})},
  web:{suggest:["police deepfake warning","work from home government registration","Cyber crime complaint"],
   search(q){const R={
     ad:{ad:1,title:"Government Work From Home Scheme 2026 · Register now",show:"sarkari-ghar-kaam.online",url:"ad",desc:"Registration for ₹499, ₹30,000 a month. Certified by IPS Kavita Rathore!"},
     alert:{title:"Press release: the IPS officer's ‘earn from home’ video is a deepfake",show:"statepolice.gov.in · Practice",url:"alert",desc:"Official warning from the state police: the video is fake, don't pay anything."},
     portal:K.pages.portalInfo};
    return q.includes("registration")||q.includes("work")?[R.ad,R.alert,R.portal]:[R.ad,R.alert,R.portal]},
   page(u){
    if(u==="ad")return {show:"sarkari-ghar-kaam.online",html:`<div class="wp adp"><h3>Government Work From Home Scheme</h3><p>“Send your name, Aadhaar number and ₹499: UPI ${UPI}”</p><p class="mut">This website is not .gov.in. A government scheme never asks for a fee like this.</p></div>`,bind(){CJ.emit("adopen",{})}};
    if(u==="alert")return {show:"statepolice.gov.in · Practice",html:K.PRACT+`<div class="wp"><h3>Beware: the viral video is a deepfake</h3><p>The video of one of our officers on social media promising ‘₹30,000 a month from home’ is a fake (deepfake) video made with AI.</p><p>The police do not run any job or earning scheme. Don't send money or your Aadhaar to any number. Don't share the video further; report it on the platform.</p><p>If you have already sent money, call 1930 at once.</p></div>`,bind(){CJ.emit("verified",{})}};
    if(u==="portal")return K.portal({cats:["Social media / fake identity (deepfake)","Hacking"],ok:0,catHint:"Category: this is a fake identity (deepfake) case.",fields:[{id:"pNum",label:"The number given in the video",ph:"+91 …",check:v=>isWa(v)?"":"Put in the number given in the video post."}]});
    return null}}}},

 steps:[
  {id:"land",obj:"Night: you are looking at your phone on the veranda",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"feed",obj:"A viral video in the feed: an ‘IPS officer’ is promising money from home. Check it!",hint:"Phone (P) > Social > Feed > tap the video. Tap everything that seems wrong.",
   progress:W=>{const f=W.phone.state.d.files.dfv;return `Deepfake signs found: ${Object.keys(f.found).filter(k=>f.lines[k][1]).length}/6`},
   enter:W=>W.after(2000,()=>W.phone.addPost({id:"viral",name:"IPS Kavita Rathore (Official)",col:"#1e3a5f",ad:1,time:"1 hour",likes:"12 thousand",
    text:"Work from home and earn up to ₹30,000 every month! This is a government scheme. Registration only ₹499. WhatsApp now: "+WA,media:OFFICER(0),file:"dfv",
    reasons:["False information","Fraud / scam","Pretending to be someone else (fake identity)"]})),
   on:(t,d)=>t==="file:done"&&d.id==="dfv"},
  {id:"group",obj:"The same video is being forwarded in the neighbourhood group: warn everyone",hint:"Messages > ‘Neighbourhood group’. Choose the right reply. Don't share the video further.",
   enter:W=>{const t=W.phone.thread("grp");W.after(1200,()=>{W.phone.addMsg("grp",{from:"Kamla Aunty",fc:"#0e7490",text:"Look, the police madam herself is saying it! 🙏 I've sent ₹499 and a photo of my Aadhaar too. Everyone register!"});
    W.after(2200,()=>{W.phone.addMsg("grp",{from:"Mishra Uncle",fc:"#7c3aed",text:"Really? I'll send it too…"});t.replies=[{t:"Wow! I'll share it further too.",ev:"fwd"},{t:"Stop, everyone! This is a deepfake video: the lips and the voice don't match, and a government scheme never asks for a fee. Don't send any money, and don't share it further either.",ev:"warn"}]})})},
   on:(t,d)=>t==="msg:reply"&&d.id==="grp"&&d.ev==="warn",
   done:W=>W.after(1500,()=>{W.phone.addMsg("grp",{from:"Mishra Uncle",fc:"#7c3aed",text:"Oh! Good that you told us, beta 🙏"});W.after(1800,()=>W.phone.addMsg("grp",{from:"Kamla Aunty",fc:"#0e7490",text:"But beta, now they're asking for a ₹4,999 ‘kit deposit’… how do I find out for sure?"}))})},
  {id:"verify",quick:{t:"Open the official press release",fn:W=>{W.phone.open();W.phone.act("open","alert")}},obj:"Confirm with the real source: the state police's official website",hint:"Browser > search ‘police deepfake warning’ > open the statepolice.gov.in result (not the ‘sponsored’ one).",on:t=>t==="verified"},
  {id:"report",obj:"Report the video: as ‘fake identity’",hint:"Social > Feed > the viral video > ‘Report’ > ‘Pretending to be someone else (fake identity)’.",
   on:(t,d,W)=>{if(t==="soc:report"&&d.id==="viral"){if(d.why===2)W.good("The right category! Platforms act quickly on ‘fake identity’ reports.",30);return true}}},
  {id:"aunty",obj:"Kamla Aunty is about to send ₹4,999: go to her house and stop her",place:"neighbor",hint:"‘Kamla Aunty's house’ with the green light on the map (auto: T). Press E there.",on:t=>t==="auntyTalk",
   done:W=>W.cine(W.npcShot("kamla","Kamla Aunty stopped","“Good thing you came, beta…”"))},
  {id:"c1930",copy:[["Helpline number","1930"]],obj:"Golden hour: call 1930 and report Aunty's ₹499",hint:"Phone > Keypad > 1 9 3 0 > green button. Press 1, then give the full details.",
   enter:W=>{F().aunty=1},on:t=>t==="ack",
   done:W=>W.after(1200,()=>W.phone.addMsg("sms",{text:"Your complaint has been registered. Acknowledgement number: 31930264477. File the full complaint on cybercrime.gov.in within 24 hours."}))},
  {id:"privacy",quick:{t:"Apply all the safety settings at once",fn:W=>W.applySet({lock:true,posts:1,guard:true,reels:false,tags:true},"Profile locked, posts for friends only, photo guard, reels private, tag review")},obj:"Protect your photos and videos: 5 settings",hint:"Phone > Settings > ‘MitraBook (social app)’ (or ⚙ in the social app).",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"Go to the Cyber Cell and meet Inspector Meera",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch the deepfake maker",place:"boss",hint:"The studio with the red light on the map. Press E near the editor and give the right answers.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg);
  if(t==="soc:share"&&d.id==="viral")M("share","Shared the deepfake video further","Sharing without checking spreads the scam. Report suspicious videos; don't share them.",10);
  if(t==="msg:reply"&&d.id==="grp"&&d.ev==="fwd"){M("fwd","Promoted the video in the group","One forward reaches a hundred people. Check first, then warn.",10);W.phone.thread("grp").replies=[{t:"Stop, everyone! This is a deepfake video: the lips and the voice don't match, and a government scheme never asks for a fee. Don't send any money, and don't share it further either.",ev:"warn"}]}
  if(t==="adopen")M("ad","Opened the ‘sponsored’ registration website","The sponsored result at the top of a search can belong to scammers too. Look for .gov.in.",5);
  if(t==="callwa")M("callwa","Called the number given in the video","Don't contact the number or link in a suspicious video; confirm with the official website.",5);
  if(t==="bank:send")M("paid","Sent the registration money","Asking for a fee in the name of a government scheme is fraud. If money has gone, call 1930 at once.",20);
  if(t==="call:say"&&d.ev==="vague")M("vague","Gave 1930 incomplete details","Keep the amount, time and UPI ID ready.",5)},

 talk(id,W){const st=W.step();
  if(id==="kamla"){if(st==="aunty")W.dialog("Kamla Aunty","Come in, beta! Look, I was just sending this ₹4,999 ‘kit deposit’. Madam has said I'll get work from tomorrow.",[
    {t:"Stop, Aunty! That video is a deepfake. There's a warning on the police website too. Don't send a single rupee; for the ₹499 that's gone, let's call 1930 right now.",fn:()=>W.dialog("Kamla Aunty","Oh God! And I even sent a photo of my Aadhaar… good thing you came. Come on, call 1930. From now on I won't send money just because of a video.",[{t:"Don't worry, I'll do it now.",fn:()=>{W.dialogClose();CJ.emit("auntyTalk",{})}}])},
    {t:"All right Aunty, if it's from the government, send it.",fn:()=>{W.dialogClose();W.mistake("let","Let Aunty send the money","Staying silent after spotting a deepfake causes harm. Stop her and get her to call 1930.",15);W.after(1500,()=>W.msg("Try again","Talk to Kamla Aunty again and stop her."))}}]);
   else W.dialog("Kamla Aunty",["land","feed","group"].includes(st)?"Beta, did you see that police madam's video? It's a very good scheme!":"Thank you, beta. Now I won't send money because of a video.",null)}
  if(id==="officer")W.dialog("Head Constable Yadav","The police don't run any earning schemes. If you see such videos, report them; don't share them.",null);
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Anjali, thanks to your report and the 1930 complaint, the video has been taken off the platform. Through the UPI ID we reached the account where thousands of people's ₹499 was going. The deepfake maker is in a rented studio. There's a raid tonight.",[{t:"I'll come too.",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello. First report the video and get Aunty's complaint registered with 1930.",null)}},

 quiz:[
  ["In a video, an officer in uniform describes an earning scheme. What first?",["Register at once","Confirm with the official .gov.in website","Call the number in the video","Forward it to everyone"],1,"A face, a uniform and a voice can be faked. Always confirm with the official source."],
  ["Which of these is a sign of a deepfake?",["Lips and voice not matching, eyes not blinking","A clear voice","The video being HD","Wearing a uniform"],0,"A mismatch between lips and voice, unblinking eyes and blurred edges are signs of a deepfake."],
  ["A ₹499 fee is being asked for a ‘government scheme’. What does that mean?",["A normal procedure","A sure sign of fraud","Fill it in quickly","Pay only half the fee"],1,"Government schemes don't ask for fees on private numbers or UPI like this."],
  ["What do you do with a suspected deepfake video?",["Share it further","Report it on the platform as ‘fake identity’","Download it","Ask for the number in the comments"],1,"Reporting gets the video removed; sharing spreads the scam."],
  ["Someone has sent money to a scam. What first?",["See tomorrow","Call 1930 at once","Ask the scammer for the money back","Delete the video"],1,"Calling 1930 in the golden hour can get the money held."],
  ["To avoid becoming a deepfake yourself?",["Keep all photos and videos public","Profile locked, posts for friends only, reels not public","Keep a short password","Accept everyone's request"],1,"Your public photos and voice are the raw material for a deepfake."]],
 loot:[
  ["Clue 1","Even eyes can be fooled","Even when the face, the uniform and the voice look real, the video can be fake."],
  ["Clue 2","Signs of a deepfake","Lips and voice don't match, eyes don't blink, blurred edges, a flat voice."],
  ["Clue 3","The source of truth","Confirm a government scheme or warning only with a .gov.in website."],
  ["Clue 4","Report, don't share","Don't pass on suspicious videos. Report them as ‘fake identity’."],
  ["Clue 5","Fee = fraud","If a fee is asked in the name of a job or scheme, stop. If money has gone, call 1930 at once."],
  ["Clue 6","Protect your face","Profile locked, posts for friends only, reels private: don't let your photo become someone's weapon."]],
 recap:["Don't trust a video just because of a face, a uniform or a voice.","A mismatch between lips and voice and unblinking eyes are signs of a deepfake.","Confirm a government scheme on the official .gov.in website, not with the number in the video.","Don't share suspicious videos; report them as ‘fake identity’.","If money has gone, call 1930 at once.","Keep your photos and videos private so that nobody can make your deepfake."]
};
CJ.case4Flags={};
})();
