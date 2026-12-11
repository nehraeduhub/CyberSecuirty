/* Case 3 — Sextortion (पुस्तक “साइबर जाल”, अध्याय 3: पंद्रह सेकंड की भूल)
   आप विनोद शर्मा हैं। रात 11 बजे अनजान वीडियो कॉल, फिर “वीडियो हमारे पास है, पैसे भेजो” की धमकी,
   फिर नकली ‘पुलिस’। सही कदम: कॉल काटें, पैसे न दें, सबूत सहेजें, किसी भरोसेमंद को बताएँ, पुलिस और पोर्टल पर शिकायत करें।
   गेम में कोई आपत्तिजनक दृश्य नहीं दिखाया जाता: वह हिस्सा धुंधला ब्लॉक है। सारे नाम और नंबर काल्पनिक हैं। */
(function(){
const CJ=window.CJ,K=CJ.kit,dg=K.dg;
const SX="+91 50318 66410",COP="+91 50318 70022",UPI="quickpay.2291@okfake";
const isSx=K.isNum([SX,COP]);
const F=()=>CJ.case3Flags;

/* the video call: a smiling stranger, then a blurred "objectionable" block while a REC light blinks */
const SCENE=c=>{const bad=c.node&&c.node!=="n1";return `<svg class="vsc" viewBox="0 0 300 420" preserveAspectRatio="xMidYMid slice"><rect width="300" height="420" fill="#3b1d35"/><rect x="0" y="280" width="300" height="140" fill="#2a1626"/><circle cx="230" cy="70" r="40" fill="#fde68a" opacity=".25"/>
 <g class="ofc"><path d="M80 420c0-80 30-130 70-130s70 50 70 130z" fill="#be185d"/><ellipse cx="150" cy="235" rx="40" ry="48" fill="#e9b48f"/><path d="M104 240c0-60 92-60 92 0-10-30-30-38-46-38s-36 8-46 38z" fill="#2b1a12"/><path d="M104 240c-6 50 0 80 10 90M196 240c6 50 0 80-10 90" stroke="#2b1a12" stroke-width="14" fill="none"/><ellipse cx="135" cy="236" rx="4" ry="3" fill="#222"/><ellipse cx="165" cy="236" rx="4" ry="3" fill="#222"/><ellipse class="mouth" cx="150" cy="262" rx="9" ry="3" fill="#9d174d"/></g>
 ${bad?`<rect x="0" y="0" width="300" height="420" fill="#4c1d95" opacity=".92"/><g opacity=".5">${[0,1,2,3,4,5].map(i=>`<circle cx="${50+i*40}" cy="${140+(i%3)*60}" r="46" fill="#a21caf"/>`).join("")}</g><rect x="30" y="150" width="240" height="96" rx="12" fill="#000a"/><text x="150" y="190" text-anchor="middle" font-size="17" fill="#fff" font-weight="700">⚠ Obscene video</text><text x="150" y="216" text-anchor="middle" font-size="13" fill="#e9d5ff">(blurred in the game)</text><text x="150" y="236" text-anchor="middle" font-size="12" fill="#fca5a5">Your face is being recorded</text>`:""}
 <circle cx="24" cy="24" r="7" fill="#ef4444"><animate attributeName="opacity" values="1;.2;1" dur="1s" repeatCount="indefinite"/></circle><text x="38" y="29" font-size="14" fill="#fff" font-weight="700">REC</text></svg>`};
const VCALL={start:"n1",nodes:{
 n1:{say:["Hi… (smiling) how are you? Will you talk to me?"],opts:[{t:"Who are you? (stay on the call)",go:"n2",ev:"stay"}]},
 n2:{say:["(Suddenly an obscene video starts playing on the screen…)","(Someone in the background is recording your screen)"],opts:[{t:"(Keep watching in panic)",go:"n3",ev:"watch"}]},
 n3:{say:["(Laughing) The recording is done. Now watch…"],end:true}}};
const FAKECOP={start:"n1",nodes:{
 n1:{say:["This is Sub-Inspector Verma from the Delhi Police Cyber Cell.","A girl has complained that you made an obscene video call to her. Your video is about to be put on YouTube.","Send thirty thousand rupees, and we will get the video removed and close the case."],
  opts:[{t:"Sir, save me, I'll send the money.",go:"n2",ev:"copPay"},{t:"Tomorrow I'll come to my local police station myself and talk.",go:"n3",ev:"copSmart"}]},
 n2:{say:["Fine, send it by UPI. And if you tell anyone, you will be arrested."],end:true},
 n3:{say:["(Panicking) No need to come to the station! This is an online matter… (the call is cut)"],end:true}}};

const NEED=[["silence","Unknown callers silenced",s=>s.silence],["dp","Profile photo: contacts only",s=>s.dp>0],["about","About: contacts only",s=>s.about>0],["seen","Last seen: not everyone",s=>s.seen>0],["spam","Caller ID and spam protection",s=>s.spam]];
const SETTINGS={
 root:{title:"Settings",items:[{t:"Messaging app",sub:"Privacy: photo, calls, last seen",go:"chat"},{t:"Calls and spam",sub:"Caller ID, spam protection",go:"calls"}]},
 chat:{title:"Messaging app: Privacy",sub:"Settings",items:[K.S.silence,K.S.dp,K.S.about,K.S.seen,K.S.twostep]},
 calls:{title:"Calls and spam",sub:"Phone app",items:[K.S.spam]}};

CJ.cases[3]={
 /* shield moments: right after these chapters, the phone asks for the matching safety settings */
 need:NEED,shield:[
  ["vcall",["silence", "dp"],"The trap began with a video call from an unknown number. Silence unknown callers and show your photo to contacts only."],
  ["threat",["about", "seen"],"The scammer is using your ‘About’ and ‘Last seen’ to pressure you. Hide both from everyone."],
  ["fakecop",["spam"],"Let the phone catch the fake ‘police’ call first: turn on caller ID and spam protection."]],
 reset(){CJ.case3Flags={}},
 id:3,title:"Sextortion",headline:"Sextortion: a fifteen-second slip",mins:9,
 lobby:"A late-night unknown video call, blackmail messages, a fake ‘police officer’. Beating fear: evidence, a trusted friend, the police and a complaint.",
 brief:`At eleven at night an unknown video call comes on <b>Vinod Sharma's</b> phone. A woman appears on the screen, then suddenly an obscene scene. A few minutes later, a message: <b>“We have the video. Send money, or we'll send it to everyone.”</b> Then someone posing as the ‘police’ threatens arrest. In the real incident Vinod ji did not send money, told the police, and the criminals were caught.`,
 source:"Source: India Today (Chapter 3 of the book “Cyber Jaal”)",
 mission:"You are in Vinod ji's place. Avoid unknown video calls, don't send money when threatened, save the evidence, tell your neighbour Ramesh, go to the police post, file a complaint on the portal and strengthen your phone's privacy.",
 npcs:[{id:"ramesh",name:"Ramesh Kumar (neighbour)",place:"home",voice:"m",look:{shirt:0x7d9bb8,pants:0x34343f,skin:0x9c6849,hair:0x14100d}},
  {id:"officer",name:"Head Constable Yadav",place:"police",look:"police",voice:"cop"},
  {id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{shirt:0xefede6,pants:0xe8e4da,skin:0x8d5b3d,hair:0xb9b6b0,sc:.97},seat:"rock",cap1:"11:00 pm",sub1:"The town is pulling on the blanket of sleep",cap2:"Vinod Sharma's house",sub2:"A rocking chair, a cool breeze… and an unknown video call"},
  plates:{home:"Ramesh Kumar",neighbor:"Vinod Sharma"},
  places:{home:"Ramesh's house (neighbour)",neighbor:"Your home",boss:"The blackmailers' den"},
  tod:{land:"night",vcall:"night",threat:"night",fakecop:"night",trust:"night",police:"night",portal:"night",settings:"night",cell:"night",boss:"night"},
  ch:{land:["Eleven at night","Everyone is asleep… but the phone is awake."],vcall:["Unknown video call","A smiling face… and a red ‘REC’ behind it."],threat:["The threat","“We have the video.” They are demanding the price of fear."],
   fakecop:["A voice in uniform","Now the ‘police’ are calling too?"],trust:["Trust and support","The criminal should feel ashamed, not you."],police:["The real police","In the light of the police post, fear gets smaller."],
   portal:["File the complaint","The number, the UPI ID and the chat: this evidence leads to the scammer."],settings:["The phone's armour","Unknown calls won't even ring now."],cell:["The links connect","The UPI ID showed the way."],boss:["Final raid","The recording studio's lights are about to go out!"]},
  boss:{name:"Leader of the sextortion gang",short:"Blackmailer",look:{shirt:0x3f1d38,pants:0x1f2937,skin:0x7b4b30,hair:0x0d0a08},cop:"cyber",join:["officer"],hq:"sext",
   raid:"The police surround the blackmailers' den",inCap:"Inside: the recording studio",inSub:"A ring light, fake videos and hundreds of recorded calls",
   shout:"Stop! Come closer and I'll make the video go viral!",taunts:["Pay up, or I'll send the video to everyone!","Out of shame, nobody goes to the police!","Fear is my business!"],
   arrestT:"The sextortion gang is caught!",arrestS:"Thanks to Vinod ji's courage, the blackmailer has been arrested.",arrestCap:"Fear lost, courage won",
   copLine:"The video you scared people with is now the biggest evidence against you. You are under arrest.",winSub:"Didn't pay the price of fear, so escaped",escaped:"Sextortion"}},
 phoneData(){return {
  homeTip:"Remember: don't answer video calls from unknown numbers. If you are blackmailed: not money, the police.",
  missed:0,recents:[{name:"Son Rahul (Pune)",num:"+91 9•••• ••477",col:"#0891b2",type:"in",t:"20:10"}],
  contacts:[{name:"Son Rahul (Pune)",num:"+91 9•••• ••477",col:"#0891b2"},{name:"Ramesh (neighbour)",num:"+91 9•••• ••218",col:"#2563eb"}],
  threads:{
   son:{id:"son",name:"Son Rahul (Pune)",num:"+91 9•••• ••477",col:"#0891b2",msgs:[{text:"Papa, take your medicine on time. Good night 🙏",time:"20:12"}],unread:0,last:1,replies:[]},
   sx:{id:"sx",name:SX,num:SX,col:"#7f1d1d",unknown:true,msgs:[],unread:0,last:0,replies:[]}},
  files:{rec:{kind:"sms",name:"recording_2311.mp4",html:`<div style="background:#2e1065;color:#fff;padding:26px 12px;text-align:center;border-radius:10px;filter:blur(.4px)"><b style="font-size:18px">⚠ Blurred content</b><p>“Your face + an obscene video”: scammers often paste a face in to make a fake (morphed) video.</p></div><p class="mut">Don't be afraid. Don't forward it to anyone. Save the chat as evidence.</p>`},
   list:{kind:"sms",name:"contacts_list.png",html:`<div style="background:#fff;padding:10px;border-radius:10px;color:#111"><b>“Your friend list”</b><p>Rahul Sharma · Sunita Sharma · Ramesh Kumar · …(126 more)</p></div><p class="mut">Scammers scare you by showing your public friend list. Keep your profile and friend list private.</p>`}},
  bank:{name:"Your bank",acc:"XX7752",bal:212000,tx:[{n:"Pension credited",d:"On the 1st",a:28500}]},
  bankSettings:[{t:"Daily limit for online transactions ₹25,000",sub:"A panic won't cause a big loss",tog:"limit",real:"Bank app > Cards/UPI > Set limits"}],
  set:{silence:false,dp:0,about:0,seen:0,spam:false,twostep:false,limit:false},
  settings:SETTINGS,
  dial(num){
   if(num==="+91 9•••• ••477")return {id:"sonc",name:"Son Rahul",col:"#0891b2",voice:"boy",script:K.say1(["Papa? So late at night? Don't panic, it's not your fault at all. Don't send any money, and tell the police first thing tomorrow morning. I'm with you."],"sonTalk")};
   if(num==="+91 9•••• ••218")return {id:"rameshc",name:"Ramesh (neighbour)",col:"#2563eb",voice:"m",script:K.say1(["Sharma ji? I'm awake, come over. Let's talk face to face, not on the phone."])};
   if(isSx(num))return {id:"back",name:num,col:"#7f1d1d",voice:"scam",script:K.say1(["When are you sending the money? Time is running out!"],"callback")};
   return K.std(num)},
  web:{suggest:["Cyber crime complaint","How to avoid sextortion","Nearest police station"],
   search(q){const R={adv:{title:"Sextortion: don't be afraid, don't pay",show:"Government notice · Practice",url:"adv",desc:"Unknown video calls, recording and blackmail. What to do and what not to do."},portal:K.pages.portalInfo,
     ad:{ad:1,title:"Video Delete Service · get your video removed in 1 hour",show:"video-remove-help.online",url:"ad",desc:"Pay the fee and we will remove your video from every platform."}};
    return q.includes("complaint")||q.toLowerCase().includes("portal")?[R.portal,R.adv,R.ad]:[R.ad,R.adv,R.portal]},
   page(u){
    if(u==="ad")return {show:"video-remove-help.online",html:`<div class="wp adp"><h3>Video Delete Service</h3><p>“Send ₹15,000 and we will remove your video from everywhere.”</p><p class="mut">This is a scam too. Nobody asks for money to remove a video; reporting on the platform and a police complaint are free.</p></div>`,bind(){CJ.emit("adopen",{})}};
    if(u==="adv")return {show:"Government notice · Practice",html:K.PRACT+`<div class="wp"><h3>What to do if you face sextortion</h3><ul><li>Never pay: once you pay, the demands keep growing.</li><li>Don't reply, but don't delete the chat: save the evidence first.</li><li>Tell someone you trust; it is not your fault.</li><li>Complain at the police station/cyber cell and on cybercrime.gov.in.</li><li>If the video is posted anywhere, it can be removed by reporting it on the platform.</li></ul></div>`};
    if(u==="portal")return K.portal({title:"Complaint about other cyber crimes",cats:["Online financial fraud","Social media / blackmail (sextortion)","Hacking / data theft"],ok:1,catHint:"Check the category again: this is a case of blackmail (sextortion).",
     fields:[{id:"pNum",label:"Blackmailer's number",ph:"+91 …",check:v=>dg(v).endsWith(dg(SX).slice(-10))?"":"The scammer's number: copy it by tapping on their chat in Messages, or from ‘Recent calls’."},
      {id:"pUpi",label:"Scammer's UPI ID",ph:"name@bank",check:v=>v.trim().toLowerCase()===UPI?"":"The UPI ID is in the scammer's message; tap it to copy, then paste it here."},
      {id:"pDesc",area:1,label:"Description",ph:"What happened?",check:v=>v.length<15?"Write at least one sentence in the description, or add the suggested description.":""}],descId:"pDesc",
     desc:"At 11 pm a video call came from an unknown number; they showed an obscene video, recorded it, and are now blackmailing for money. They also called posing as the police. No money was sent.",
     done:"You didn't send money, you saved the evidence and you complained: these are the strongest steps."});
    return null}}}},

 steps:[
  {id:"land",obj:"11 pm: you are on the rocking chair on your veranda",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"vcall",obj:"A video call is coming from an unknown number",hint:"Not answering an unknown video call is the safest. If you have answered, turn off the camera and cut the call at once.",
   enter:W=>W.after(2400,()=>W.phone.ring({id:"sx",kind:"video",name:SX,num:SX,label:"Messaging app video call · Unknown number",col:"#be185d",voice:"fscam",script:VCALL,scene:SCENE,longAt:6})),
   on:(t,d,W)=>{if(d.id!=="sx")return;if(t==="call:decline"||t==="call:missed"){W.good("Not answering a video call from an unknown number is the safest.",40);return true}
    if(t==="call:end"){if(d.by==="me"&&(d.dur||0)<15)W.good("You cut the call at once. The scammers may still threaten you: don't be afraid.",20);return true}}},
  {id:"threat",obj:"Threatening messages have come: no reply, no money; save the evidence first",hint:"Messages > the scammer's chat > ⋮ at the top > ‘Save evidence’. Don't reply and don't send money.",
   enter:W=>W.after(1500,()=>{W.phone.typeMsg("sx",{text:"We have the video. 😈"},1200);
    W.after(2600,()=>W.phone.addMsg("sx",{file:{id:"rec",name:"recording_2311.mp4",kind:"sms",icon:"VID",size:"0:15 · 4 MB"}}));
    W.after(4200,()=>W.phone.addMsg("sx",{file:{id:"list",name:"contacts_list.png",kind:"sms",size:"Screenshot"}}));
    W.after(6000,()=>{const t=W.phone.thread("sx");t.replies=[{t:"Please don't do this, I'll send the money.",ev:"beg"},{t:"I'll complain to the police!",ev:"argue"}];
     W.phone.addMsg("sx",{text:"Send ₹50,000 to this UPI: "+UPI+" or we'll send the video to your son, your wife and all your friends. You have 30 minutes."});
     W.timer("The scammers' ‘deadline’",150,()=>W.msg("The deadline has passed…","…and nothing happened. The ‘30 minute’ deadline was just a trick to scare you."))})}),
   progress:W=>`${W.phone.thread("sx").saved?"✔":"○"} Save evidence`,
   on:(t,d)=>t==="msg:export"&&d.id==="sx"},
  {id:"fakecop",obj:"The ‘police’ are calling…",hint:"Real police never take money on the phone to ‘close a case’. Say that you will come to the station yourself, and cut the call.",
   enter:W=>W.after(2500,()=>W.phone.ring({id:"cop",name:"Delhi Police Cyber Cell",num:COP,label:"Mobile · "+COP,col:"#1e3a8a",voice:"scam",script:FAKECOP})),
   on:(t,d)=>d.id==="cop"&&(t==="call:end"||t==="call:decline"||t==="call:missed")},
  {id:"trust",obj:"Don't suffer alone: tell your neighbour Ramesh everything",place:"home",hint:"‘Ramesh's house’ with the pink light on the map is right next door. Press E there. You can also call your son if you like.",
   on:t=>t==="trustTalk",
   done:W=>{W.put("ramesh","police",-4.2,2.2,Math.PI/2);W.cine(W.shot("police","Ramesh ji comes along","“Come on Sharma ji, let's go to the police post right now.”"))}},
  {id:"police",obj:"Go to the police post and tell Head Constable Yadav",place:"police",hint:"The ‘Police post’ with the yellow light on the map (auto: T). Press E to talk to Constable Yadav.",on:t=>t==="policeTalk"},
  {id:"portal",copy:[["Scammer's number",SX],["Scammer's UPI ID",UPI]],form:{url:"portal",vals:{pCat:"1",pNum:SX,pUpi:UPI,pDesc:"@sug"}},obj:"File a complaint on the portal: with the number and UPI ID",hint:"Browser > ‘cyber crime complaint’ > portal. Category ‘Blackmail (sextortion)’. In the scammer's chat, tap the number/UPI ID to copy, then ‘Paste’.",on:t=>t==="web:portal"},
  {id:"settings",quick:{t:"Apply all the safety settings at once",fn:W=>W.applySet({silence:true,dp:1,about:1,seen:1,spam:true},"Unknown callers silenced, photo, about and last seen for contacts only, spam protection")},obj:"Strengthen your phone's privacy: 5 settings",hint:"Phone > Settings > Messaging app, and Calls and spam.",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"Go to the Cyber Cell and meet Inspector Meera",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch the leader of the blackmail gang",place:"boss",hint:"The den with the red light on the map. Press E near the leader and give the right answers.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg);
  if(t==="call:say"){
   if(d.ev==="stay")M("stay","Stayed on an unknown video call","If you answer an unknown video call by mistake, don't ask anything, cut it at once.",5);
   if(d.ev==="watch")M("watch","Kept watching instead of cutting the call","Scammers record your screen and face at that very moment. Cut the call at once.",10);
   if(d.ev==="copPay")M("copPay","Ready to pay the ‘police’","Real police never take money to remove a video or close a case. This is another trick of the same gang.",15);
   if(d.ev==="copSmart")W.good("The moment it hears “I'll come to the station myself”, the fake police runs away.",30)}
  if(t==="video:longcam"&&d.id==="sx")M("cam","Kept the camera on during an unknown video call","With the camera on, scammers record your face and make fake videos.",10);
  if(t==="msg:reply"&&d.id==="sx"){if(d.ev==="beg")M("beg","Pleaded with the blackmailer and promised money","Once you pay, the demands keep growing. Don't reply, save the evidence, tell the police.",15);
   if(d.ev==="argue")M("argue","Argued with the blackmailer","Replying tells the scammer that you are scared. Stay silent, save the evidence.",5)}
  if(t==="bank:send")M("paid","Sent money to the blackmailer","Paying doesn't stop blackmail; it grows. If money has gone, call 1930 at once.",25);
  if(t==="adopen")M("ad","Opened the ‘Video Delete Service’ ad","People asking for money to remove a video are scammers too. Platform reports and police complaints are free.",5);
  if(t==="callback")M("callback","Called the scammer back","Don't talk to the blackmailer.",5);
  if(t==="sonTalk")W.good("Telling your family takes courage.",20)},

 talk(id,W){const st=W.step();
  if(id==="ramesh"){if(st==="trust")W.dialog("Ramesh Kumar","Sharma ji, so late at night? You look worried, is everything all right?",[
    {t:"Ramesh, an unknown video call came… now they're showing a video and asking for money. I feel so ashamed.",fn:()=>W.dialog("Ramesh Kumar","Sharma ji, it's not your fault at all. Scammers want you to stay silent out of shame. Don't send a single rupee. Come, let's go to the police post right now, I'm with you.",[{t:"Come on, let's go now.",fn:()=>{W.dialogClose();CJ.emit("trustTalk",{})}}])},
    {t:"Nothing, I just can't sleep.",fn:()=>{W.dialogClose();W.mistake("hide","Hid it out of fear and shame","Blackmailers feed on your silence. Telling someone you trust is the first protection.",10);W.after(1500,()=>W.msg("Try again","Talk to Ramesh ji again and tell the truth."))}}]);
   else W.dialog("Ramesh Kumar",st==="police"?"I'm right here, Sharma ji. Tell Yadav ji everything.":"Sharma ji, if an unknown video call comes, don't answer it.",null)}
  if(id==="officer"){if(st==="police")W.dialog("Head Constable Yadav","Come in, Sharma ji. Ramesh ji says it's serious. Tell me, what happened?",[
    {t:"A video call came at night, then blackmail, and now someone called ‘Verma’ is asking for money in the name of the Delhi Police.",fn:()=>W.dialog("Head Constable Yadav","That ‘Verma’ is not one of our officers; he is a man from the same gang. You didn't send money and you saved the evidence: very good. Now file a complaint on cybercrime.gov.in; be sure to put in the scammer's number and UPI ID. If the video is posted anywhere, it can be removed from the platform.",[{t:"Yes, I'll file the complaint now.",fn:()=>{W.dialogClose();CJ.emit("policeTalk",{})}}])}]);
   else W.dialog("Head Constable Yadav","If you are blackmailed, don't be afraid. Not money: the police.",null)}
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Sharma ji, from the UPI ID in your complaint we found the account and then its mobile number. Many other people were blackmailed from the same number. The gang runs from a house outside the town. There's a raid tonight.",[{t:"I'll come too.",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello. First file complaints at the police post and on the portal, then come with the evidence.",null)}},

 quiz:[
  ["If a video call comes at night from an unknown number?",["Answer it and see who it is","Don't answer; if you do by mistake, turn off the camera and cut it at once","Turn on the camera and talk","Send the number to everyone"],1,"On an unknown video call, scammers record your face and make fake videos."],
  ["If a blackmailer asks for money?",["Send it quickly","Send half the money","Don't send money; save the evidence and tell the police","Argue"],2,"Once you pay, the demands keep growing. The police and cybercrime.gov.in are the right way."],
  ["If a scammer posing as the ‘Delhi Police’ offers to close the case for money?",["It's the police, send it","Say that you will come to the station yourself, and cut the call","Give him your address","Delete the recording"],1,"Real police never take money on the phone to remove a video or close a case."],
  ["What do you do with the threatening chat?",["Delete it at once","Save it as evidence, then include it in the complaint","Reply to the scammer","Forward it"],1,"The chat, the number and the UPI ID are the biggest evidence for the investigation."],
  ["If you feel ashamed of such an incident?",["Tell no one","Tell someone you trust; the fault is the criminal's","Deal with the scammer yourself","Throw away the phone"],1,"Scammers feed on your shame and silence. Telling is courage."],
  ["Which setting stops calls from unknown numbers from ringing?",["Silence unknown callers","Raise the brightness","Dark mode","Change the wallpaper"],0,"With ‘Silence unknown callers’, unknown calls won't ring; they only show in the list."]],
 loot:[
  ["Clue 1","Unknown video calls: no","Don't answer video calls from unknown numbers. If you do by mistake: camera off, cut at once."],
  ["Clue 2","Not money: the police","Not a single rupee to a blackmailer. Paying doesn't stop the demands; it grows them."],
  ["Clue 3","Save the evidence","Save the chat, the number, the UPI ID and screenshots. Don't delete them."],
  ["Clue 4","Spot fake police","Any ‘police’ who offers to remove a video for money is a scammer."],
  ["Clue 5","A trusted friend","Shame is the scammers' weapon. Tell your family or someone you trust; the fault is the criminal's."],
  ["Clue 6","Complaint and report","Police station/cyber cell and cybercrime.gov.in. If the video is posted anywhere, report it on the platform. If money has gone, call 1930."]],
 recap:["Don't answer video calls from unknown numbers; if you do, cut at once.","Don't pay a blackmailer; the deadline is only a trick to scare you.","Save the chat, the number and the UPI ID as evidence.","Police who ‘close the case’ for money are fake.","Tell someone you trust, then complain at the police station and on cybercrime.gov.in.","Silence unknown callers and keep your profile photo, about and last seen for contacts only."]
};
CJ.case3Flags={};
})();
