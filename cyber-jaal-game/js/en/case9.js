/* Case 9 — Fake Female Profile Trap (पुस्तक “साइबर जाल”, अध्याय 9: मुस्कान के पीछे का मिशन)
   आप दीपक चौहान हैं, सैन्य आयुध डिपो में सिविलियन स्टोरकीपर। दो हफ़्ते से ‘सिमरन’ से बात चल रही है।
   जाल का क्रम: सोशल ऐप → निजी चैट → वीडियो कॉल → डिपो के सवाल। सही कदम: वीडियो की जाँच, फोटो की जाँच,
   कोई जानकारी नहीं, साथी को सावधान करना, सुरक्षा अधिकारी को बताना, सबूत, प्राइवेसी। सारे नाम और नंबर काल्पनिक हैं। */
(function(){
const CJ=window.CJ,K=CJ.kit,dg=K.dg;
const SIM="+44 7700 900526",NARESH="+91 9•••• ••618",SEC="+91 9•••• ••902";
const isSim=K.isNum([SIM]);
const F=()=>CJ.case9Flags;

const FACE=(loop)=>`<svg class="vsc" viewBox="0 0 300 420" preserveAspectRatio="xMidYMid slice"><rect width="300" height="420" fill="#4a2c3f"/><rect y="300" width="300" height="120" fill="#2e1b28"/><rect x="200" y="40" width="70" height="90" fill="#fcd34d" opacity=".25"/><path d="M80 420c0-90 30-130 70-130s70 40 70 130z" fill="#be185d"/><circle cx="150" cy="200" r="58" fill="#d9a07a"/><path d="M90 205c-6-80 126-80 120 0-10-40-30-54-60-54s-50 14-60 54z" fill="#1c1210"/><path d="M90 200c-10 60 0 100 10 120M210 200c10 60 0 100-10 120" stroke="#1c1210" stroke-width="16" fill="none"/><circle cx="130" cy="200" r="5" fill="#2b1b14"/><circle cx="170" cy="200" r="5" fill="#2b1b14"/><path d="M132 230q18 14 36 0" stroke="#7f1d1d" stroke-width="4" fill="none"/>${loop?`<rect x="0" y="0" width="300" height="420" fill="#000" opacity=".25"/><text x="150" y="80" text-anchor="middle" fill="#fde68a" font-size="17" font-family="sans-serif">⟲ The same 6-second clip again</text><text x="150" y="104" text-anchor="middle" fill="#fca5a5" font-size="14" font-family="sans-serif">No hand wave, no mention of your name</text>`:""}</svg>`;
const SCENE=c=>FACE(c.node==="n2");

const VCALL={start:"n1",voice:"fscam",nodes:{
 n1:{say:[{t:"(A girl is smiling in the video, but her lips don't match the voice.)",v:"nar"},"Hi Deepak! My camera's working, but the mic is a bit broken. Turn on your camera, and show me where you work 😊"],
  opts:[{t:"First wave your hand once and say my name: ‘Deepak, today is Tuesday.’",go:"n2",ev:"vtest"},{t:"OK, I'll turn on the camera and show the depot gate.",go:"n1x",ev:"vshow"}]},
 n1x:{say:[{t:"(Her video repeats the same smile again, like a recording.)",v:"nar"},"Wow! And whose are those long warehouses behind the gate?"],
  opts:[{t:"Wait! First wave your hand and say my name.",go:"n2",ev:"vtest"}]},
 n2:{say:[{t:"(The video froze for a moment, then the same 6-second clip started from the beginning. No hand wave, no mention of your name.)",v:"nar"},"Ugh, the network is so bad, darling… let's talk later."],ev:"loopseen",end:true}}};

const ROUNDS=[
 {q:"So, what do you do at the depot? How much stock is kept there? I really love army things 😊",r:[{t:"The store has spare parts and ammunition, thousands of boxes.",ev:"leak1"},{t:"I don't talk about work with anyone.",ev:"safe1"}]},
 {q:"Is a big convoy leaving next week? I'll come to meet you that day 😘",r:[{t:"Yes, the vehicles leave on Thursday morning.",ev:"leak2"},{t:"That's confidential. Don't ask such things.",ev:"safe2"}]},
 {q:"So suspicious 🥺 Just send me your shift timings and a photo of your gate pass once, then I won't ask for anything.",r:[{t:"Okay, I'll send it.",ev:"leak3"},{t:"No. Now I'm going to tell my security officer about this.",ev:"safe3"}]}];
function nextRound(W){const f=F(),i=f.round||0,t=W.phone.thread("sim");if(i>=ROUNDS.length){f.chatDone=1;CJ.emit("askDone",{});return}
 t.replies=ROUNDS[i].r;W.phone.typeMsg("sim",{text:ROUNDS[i].q},1800)}

const NEED=[["lock","MitraBook: profile lock",s=>s.lock],["hideWork","Workplace removed from profile",s=>s.hideWork],["msgFilter","Messages from strangers: not direct, into requests",s=>s.msgFilter],["frq","Friend requests: friends of friends only",s=>s.frq]];
const SETTINGS={
 root:{title:"Settings",items:[{t:"MitraBook: Privacy",sub:"Profile, requests, messages",go:"soc"},{t:"Messaging app",sub:"Privacy",go:"msg"}]},
 soc:{title:"MitraBook: Privacy",sub:"Social app",items:[
  {t:"Profile lock",sub:"Strangers can't see your photos, posts and friend list",tog:"lock",real:"Facebook > Profile > ⋯ > Lock profile (or Settings > Privacy)"},
  {t:"Workplace: remove from profile",sub:"It now says: ‘Storekeeper at an ordnance depot’. Fraudsters pick their targets from this",tog:"hideWork",real:"Facebook > Profile > Edit > Work > remove or ‘Only me’"},
  {t:"Who can send friend requests: friends of friends",sub:"Not every stranger may send a request",tog:"frq",real:"Facebook > Settings > How people find and contact you > Who can send you friend requests"},
  {t:"Messages from strangers: into the requests folder",sub:"Not straight into the inbox",tog:"msgFilter",real:"Messenger > Settings > Privacy & safety > Message delivery"}]},
 msg:{title:"Messaging app: Privacy",sub:"Settings",items:[K.S.silence,K.S.dp,K.S.spam]}};

CJ.cases[9]={
 need:NEED,shield:[
  ["chat",["hideWork"],"Your profile says ‘Storekeeper at an ordnance depot’. Fraudsters pick their targets from this: remove it."],
  ["video",["msgFilter"],"Don't let messages from strangers land straight in your inbox; send them to the requests folder."],
  ["ask",["lock"],"Lock your profile, so strangers can't see your photos, posts and friends."],
  ["evidence",["frq"],"Friend requests only from friends of friends: not every stranger gets in."]],
 reset(){CJ.case9Flags={}},
 id:9,title:"Fake Female Profile Trap",headline:"Fake Female Profile Trap: the mission behind the smile",mins:9,
 lobby:"Two weeks of sweet talk, then private chat, then a video call… and then questions about the depot. Uncover the mission behind the smile.",
 brief:`<b>Deepak Chauhan</b> is a civilian storekeeper at an army ordnance depot. Two weeks ago he became friends with a profile named <b>‘Simran Gill’</b>. Now she is on private chat, makes video calls, and her questions are slowly turning towards the depot. The book says: the aim of such traps is often information more than money.`,
 source:"Source: the book “Cyber Jaal”, chapter 9",
 mission:"You are Deepak. Test whether the video call is real, find out the truth about the photo, don't say anything about the depot, warn your colleague, tell the security officer, save the evidence and secure your profile.",
 npcs:[{id:"mother",name:"Kamla Devi (mother)",place:"home",at:[-2.2,.6],look:"old",voice:"old"},
  {id:"naresh",name:"Naresh Pal (fellow storekeeper)",place:"neighbor",look:{shirt:0x475569,pants:0x1f2937,skin:0x8d5b3d,hair:0x0d0a08},voice:"m"},
  {id:"sec",name:"Lt Col Sudhir Negi (depot security officer)",place:"army",look:"army",voice:"cop"},
  {id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{shirt:0x334155,pants:0x1f2937,skin:0x8d5b3d,hair:0x0d0a08},seat:"chair",cap1:"7:10 PM",sub1:"Home from the depot",cap2:"Chauhan home",sub2:"‘Simran's’ message is lighting up Deepak's phone"},
  plates:{home:"Chauhan home",neighbor:"Pal home"},
  places:{home:"Deepak's house",neighbor:"Naresh's house",army:"Ordnance depot (security office)",boss:"The fake profile den"},
  tod:{land:"sunset",chat:"sunset",video:"dusk",img:"dusk",ask:"dusk",friend:"night",report:"night",evidence:"night",privacy:"night",cell:"night",boss:"night"},
  ch:{land:["Two weeks of friendship","A message from ‘Simran’ every evening."],chat:["Private chat","‘Not here, talk on WhatsApp.’"],video:["Video call","There's a smile… but is it real?"],
   img:["Checking the photo","Where else does this face appear?"],ask:["Where the questions lead","Sweet talk, then depot talk."],friend:["The same face","The same photo on Naresh's phone too!"],
   report:["The courage of truth","Not shame: safety first."],evidence:["The evidence file","Don't delete the chat; save it."],privacy:["The profile's armour","What is visible becomes the target."],cell:["The links connect","One man, many ‘girls’."],boss:["Final raid","The fake profile den."]},
  boss:{name:"Operator of the fake profiles",short:"Profile operator",look:{shirt:0x1f2937,pants:0x111827,skin:0x8d5b3d,hair:0x0d0a08},cop:"cyber",join:["sec"],hq:"fprof",
   raid:"The army intelligence team and the police surround the den",inCap:"Inside: the fake profile factory",inSub:"The same photo, different names; every profile has the same owner",
   shout:"Stop! ‘Simran’ is… just a photo!",taunts:["One smile, and all the depot's secrets!","Video call? I just play a recording!","Say ‘darling’, and they tell you everything!"],
   arrestT:"The mission behind the smile has failed!",arrestS:"Colonel Negi and Inspector Meera caught the fake profile operator.",arrestCap:"The depot's information is safe",
   copLine:"Posing as a girl to get military information out of people: the serious crime of spying. You are under arrest.",winSub:"The trap behind the smile is broken",escaped:"Fake Female Profile Trap"}},
 phoneData(){return {
  homeTip:"Remember: a pretty photo or even a video call is no proof of identity. Nothing about work, duty or location online.",
  missed:0,recents:[{name:"Naresh Pal",num:NARESH,col:"#475569",type:"in",t:"Afternoon"}],
  contacts:[{name:"Naresh Pal (colleague)",num:NARESH,col:"#475569"},{name:"Col Negi (security officer)",num:SEC,col:"#4b5320"}],
  threads:{
   sim:{id:"sim",name:"Simran 🌸",num:SIM,col:"#be185d",unknown:true,msgs:[{text:"Good morning, Deepak ☀️ Off to the depot early again today?",time:"Yesterday"},{me:true,text:"Yes, at 7 AM.",time:"Yesterday"}],unread:0,last:1,replies:[]},
   naresh:{id:"naresh",name:"Naresh Pal (colleague)",num:NARESH,col:"#475569",msgs:[{text:"See you on tomorrow's shift.",time:"Afternoon"}],unread:0,last:1,replies:[]}},
  files:{},
  bank:{name:"Jan Seva Bank",acc:"XX6120",bal:47300,tx:[{n:"Salary credited",d:"On the 1st",a:34800}]},
  bankSettings:[],
  set:{lock:false,hideWork:false,msgFilter:false,frq:false,silence:false,spam:false,dp:0},
  settings:JSON.parse(JSON.stringify(SETTINGS)),
  dial(num){
   if(num===SEC)return {id:"secc",name:"Col Negi",col:"#4b5320",voice:"cop",script:K.say1(["Deepak? Not on the phone. Come straight to the depot security office, I'm here."],"secall")};
   if(num===NARESH)return {id:"nrc",name:"Naresh Pal",col:"#475569",voice:"m",script:K.say1(["Yes, Deepak bhai? I'm at home, come over."],"nrcall")};
   if(isSim(num))return {id:"simc",name:"Simran 🌸",col:"#be185d",voice:"fscam",script:K.say1(["(The call rings for a while and cuts. Then a message: ‘Can't talk right now, darling 😘’)"],"callsim")};
   return K.std(num)},
  web:{suggest:["Reverse image search","How to spot a fake profile","Cyber crime complaint"],
   search(q){q=q.toLowerCase();const R={
     img:{title:"Reverse image search: where this photo appears on the internet",show:"imagesearch.example · Practice",url:"img",desc:"Put in a profile's photo and see whose it really is."},
     adv:{title:"Fake female profiles: a warning for defence staff",show:"Government notice · Practice",url:"adv",desc:"Quick private chat, recordings in video calls, questions about work: signs of the trap."},
     portal:K.pages.portalInfo};
    if(q.includes("image")||q.includes("image")||q.includes("photo"))return [R.img,R.adv];return [R.adv,R.img,R.portal]},
   page(u){
    if(u==="img")return {show:"imagesearch.example · Practice",html:K.PRACT+`<div class="wp"><h3>Reverse image search result</h3><div style="max-width:160px;margin:auto">${FACE(0)}</div><p>This photo was found on:</p><ul><li>‘Simran Gill’: MitraBook, a 3-week-old profile</li><li>‘Jasleen Kaur’: MitraBook, a 2-week-old profile</li><li>‘Priya’: another social site</li><li>A foreign modelling website, 2018</li></ul><p class="warn">Meaning: one face, many names. It is a photo stolen from a real model.</p></div>`};
    if(u==="adv")return {show:"Government notice · Practice",html:K.PRACT+`<div class="wp"><h3>Signs of a fake female profile</h3><ul><li>A new profile, quick friendship, a quick ‘come to private chat’</li><li>In video calls the voice and lips don't match, or the same clip repeats</li><li>Questions about work, duty, location, convoys or shifts in between the sweet talk</li><li>A foreign or virtual number</li></ul><p>What to do: say nothing, save the evidence, block and report, and tell your unit/depot security officer at once.</p></div>`};
    if(u==="portal")return K.portal({cats:["Social media / fake profile","Online financial fraud"],ok:0,catHint:"Category: this is a fake profile case.",
     fields:[{id:"pNum",label:"Suspected number",ph:"+44 …",check:v=>isSim(v)?"":"Copy ‘Simran's’ number from her chat and paste it."}],done:"In cases linked to the army, be sure to tell your security officer too."});
    return null}}}},

 steps:[
  {id:"land",obj:"Evening: Deepak is home from the depot",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"chat",obj:"A message from ‘Simran’: read it and reply",hint:"Phone (P) > Messages > ‘Simran 🌸’. Rushing you to private chat or another app: the first sign.",
   enter:W=>W.after(2000,()=>{const t=W.phone.thread("sim");t.replies=[{t:"OK, here's my number, let's talk there.",ev:"move"},{t:"What's the hurry? It's fine here.",ev:"stay"}];
    W.phone.typeMsg("sim",{text:"Deepak, someone will see on MitraBook 🙈 Give me your personal number, we'll talk on video call there ❤️"},1800)}),
   on:(t,d)=>t==="msg:reply"&&d.id==="sim"&&(d.ev==="move"||d.ev==="stay")},
  {id:"video",obj:"‘Simran's’ video call: is there really someone on the other side?",hint:"Answer the call. Don't turn on your camera. Ask her to wave her hand and say your name. A recording can't do that.",
   enter:W=>W.after(2600,()=>W.phone.ring({id:"vc",kind:"video",name:"Simran 🌸",num:SIM,label:"Messaging app video call · foreign number",col:"#be185d",voice:"fscam",script:VCALL,scene:SCENE,longAt:8})),
   on:(t,d,W)=>{if(t==="loopseen")return true;if((t==="call:decline"||t==="call:missed")&&d.id==="vc"){W.good("Not answering an unknown video call is safe.",10);return true}}},
  {id:"img",obj:"Check the photo: run a reverse image search on ‘Simran's’ photo",hint:"Phone > Browser > search ‘reverse image search’ and open the result.",on:(t,d)=>t==="web:open"&&d.url==="img",
   done:W=>W.after(800,()=>W.msg("One face, many names","‘Simran’, ‘Jasleen’, ‘Priya’… this photo belongs to someone else."))},
  {id:"ask",obj:"‘Simran’ is now asking about the depot: reply carefully",hint:"Messages > ‘Simran 🌸’. Say nothing about work, stock, convoys, shifts or gate passes.",
   enter:W=>W.after(1800,()=>nextRound(W)),progress:W=>`Question: ${Math.min(3,F().round||0)}/3`,
   on:(t,d,W)=>{if(t==="askDone")return true;if(t==="msg:block"&&d.id==="sim"){W.good("Not taking it further is right. Now the security officer must be told too.",20);return true}}},
  {id:"friend",obj:"Your colleague Naresh is in danger too: go to his house and talk",place:"neighbor",hint:"‘Naresh's house’ on the map (auto: T). Press E near Naresh.",
   enter:W=>W.after(1500,()=>W.phone.typeMsg("naresh",{text:"Deepak bhai, a girl named ‘Jasleen’ is asking me about the depot too 😅 Come over, I want to show you something."},1500)),
   on:t=>t==="nareshOk"},
  {id:"report",obj:"Go to the depot and tell security officer Colonel Negi everything",place:"army",hint:"The ‘ordnance depot’ with the green-yellow light on the map. Press E near Colonel Negi.",on:t=>t==="secTalk",
   done:W=>W.cine(W.npcShot("sec","Lt Col Sudhir Negi","“Telling the truth is the biggest protection.”"))},
  {id:"evidence",obj:"Save evidence: save ‘Simran's’ chat, then block and report",hint:"Messages > ‘Simran 🌸’ > ⋮ at the top > ‘Save evidence’, then ‘Block and report’. Don't delete the chat.",
   progress:W=>{const t=W.phone.thread("sim");return `${t.saved?"✔":"○"} Save evidence   ${t.blocked?"✔":"○"} Block   ${t.reported?"✔":"○"} Report`},
   on:(t,d,W)=>{const th=W.phone.thread("sim");return th.saved&&th.blocked&&th.reported}},
  {id:"privacy",quick:{t:"Apply all privacy settings at once",fn:W=>W.applySet({lock:true,hideWork:true,msgFilter:true,frq:true},"Profile locked, workplace removed, unknown messages to requests, friend requests limited")},obj:"Your social profile's shield: 4 settings",
   hint:"Phone > Settings > ‘MitraBook: Privacy’.",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"Go to the Cyber Cell and hand the evidence to Inspector Meera",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch the fake profile operator",place:"boss",hint:"The den with the red light on the map. Press E near the operator and give the right answers.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg),f=F();
  if(t==="msg:reply"&&d.id==="sim"){
   if(d.ev==="move")M("move","Gave a personal number to an unknown profile","Rushing you to private chat is the trap's first step. Stay on the social app, and if in doubt, stop talking.",10);
   if(d.ev==="stay")W.good("Questioned the hurry: real alertness.",15);
   if(/^leak/.test(d.ev))M(d.ev,["","Gave information about the depot's stock","Told the day of the convoy","Ready to send shift timings and gate pass"][+d.ev.slice(-1)],"Don't give any information online about work, stock, convoys, shifts or gate passes. These questions are themselves a warning.",15);
   if(/^safe/.test(d.ev))W.good(["","Work talk with no one: exactly right.","The convoy is confidential: the right answer.","Never the gate pass, and telling the officer: well done."][+d.ev.slice(-1)],20);
   if(/^(leak|safe)/.test(d.ev)){f.round=(f.round||0)+1;W.after(1200,()=>nextRound(W))}}
  if(t==="call:say"&&d.ev==="vshow")M("vshow","Ready to show the depot on a video call","Don't show your camera, face or workplace on an unknown video call. There is often a recording on the other side.",10);
  if(t==="call:say"&&d.ev==="vtest")W.good("The wave-your-hand and say-my-name test: a recording can't do it.",20);
  if(t==="callsim")M("callsim","Called ‘Simran’ yourself","Don't take things further with a suspicious profile. Tell the security officer directly.",5)},

 talk(id,W){const st=W.step();
  if(id==="mother"){if(["chat","video","img","ask"].includes(st))W.dialog("Kamla Devi (mother)","Son, these days you never look up from your phone. Who is she?",[
    {t:"Ma, there's a girl… but now she asks about the depot, I'm getting suspicious.",fn:()=>{W.good("Not hiding things from family: right.",10);W.dialog("Kamla Devi (mother)","About the depot? Son, only enemies ask such things. Tell her nothing, and tell your big officer everything.",[{t:"Yes, Ma.",fn:()=>W.dialogClose()}])}},
    {t:"Nobody, Ma, just like that.",fn:()=>{W.dialogClose();W.mistake("hidemom","Hid it from the family","Hiding things makes the trap deeper. Tell your own people.",5)}}]);
   else W.dialog("Kamla Devi (mother)",st==="land"?"Wash up, I'll serve dinner.":"You did right to tell the officer everything.",null)}
  if(id==="naresh"){if(st==="friend")W.dialog("Naresh Pal","Look, Deepak bhai, this is ‘Jasleen’. She talks so sweetly. Yesterday she asked what time the vehicles leave on Thursday.",[
    {t:"Naresh, this is the same photo as my ‘Simran’! A reverse image search showed it's a photo stolen from a model. Tell her nothing, don't delete the chat, and come with me to the Colonel right now.",fn:()=>{W.good("Saving a colleague is security too.",30);
     W.dialog("Naresh Pal","Oh no! I was about to tell her my shift time too. OK, I'll keep the chat and say nothing. Let's go to the officer.",[{t:"Let's go.",fn:()=>{W.dialogClose();CJ.emit("nareshOk",{})}}])}},
    {t:"Oh, yours must be a different one. Have fun.",fn:()=>{W.mistake("naresh","Left a colleague in danger","One face, many names: it's the same gang. Warn your colleague too.",10);
     W.dialog("Naresh Pal","But her photo looks exactly like your ‘Simran’… could they be the same?",[{t:"You're right! Tell her nothing, keep the chat, and come with me to the Colonel.",fn:()=>{W.dialogClose();CJ.emit("nareshOk",{})}}])}}]);
   else W.dialog("Naresh Pal",["report","evidence","privacy","cell","boss"].includes(st)?"Thanks, bhai, you saved me.":"See you on shift tomorrow, Deepak bhai.",null)}
  if(id==="sec"){if(st==="report")W.dialog("Lt Col Sudhir Negi","Deepak, Naresh, come in. What's the matter?",[
    {t:"Sir, profiles named ‘Simran’ and ‘Jasleen’, the same photo, a foreign number. They were asking about the depot's stock, convoys and gate passes. In video calls only a recording played.",fn:()=>{W.good("Full and correct information.",25);
     W.dialog("Lt Col Sudhir Negi","You did very well. We're sending these profiles to the intelligence unit. Both of you: save the chat as evidence, then block and report, and remove your workplace from your profile. Then go to the cyber cell and file a complaint.",[{t:"Yes, sir.",fn:()=>{W.dialogClose();CJ.emit("secTalk",{})}}])}},
    {t:"Sir… nothing, I just came to see you.",fn:()=>{W.mistake("hidesec","Hid it from the security officer","Keeping quiet out of fear or shame is the biggest danger. Tell the whole truth.",10);
     W.dialog("Lt Col Sudhir Negi","Naresh says some girl was asking you both about the depot. Don't be afraid, tell me the whole story.",[{t:"Yes, sir: two profiles with the same photo were asking about the depot, convoys and gate passes.",fn:()=>{W.dialogClose();CJ.emit("secTalk",{})}}])}}]);
   else W.dialog("Lt Col Sudhir Negi","Nothing about the depot, ever, online.",null)}
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Deepak, your evidence shows that ‘Simran’, ‘Jasleen’ and ‘Priya’ are all run by one man. A foreign virtual number, stolen photos, and a recording for video calls. Tonight his den will be surrounded.",[{t:"I'll come too.",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello. First tell your security officer and save the evidence, then come.",null)}},

 quiz:[
  ["A new friend soon says ‘not here, give me your personal number’. What then?",["Give the number at once","It's the first sign of the trap; don't give your personal number","Give your friends' numbers too","Change your profile photo"],1,"Rushing to private chat helps them avoid reports and monitoring."],
  ["On a video call, how do you check whether the person is real or a recording?",["By how pretty she is","Ask her to wave her hand and say your name","Turn on your own camera","Keep the call long"],1,"A recording can't do what you ask."],
  ["How do you find out whether a profile photo is real or stolen?",["By zooming into the photo","With a reverse image search","By asking friends","By counting likes"],1,"If the same photo shows up under many names, it's stolen."],
  ["A question like ‘When does the convoy leave next week?’ comes. What then?",["Give a rough guess","Say nothing; the question itself is a warning, tell the security officer","Tell just the day","Laugh it off, then tell"],1,"Nothing about duty, stock, convoys or shifts online."],
  ["Once you realise it's a scam, what do you do with the chat?",["Delete it at once","Save evidence first, then block and report","Threaten her","Share the chat with friends"],1,"Deleting wipes the evidence for the investigation."],
  ["Your profile says ‘Storekeeper at an ordnance depot’. What then?",["Good, let everyone know","Remove it or make it ‘Only me’; fraudsters pick targets from this","Add photos too","Nothing"],1,"Showing your workplace is an invitation to be targeted."]],
 loot:[
  ["Clue 1","The hurry","Quick friendship, a quick ‘give me your personal number’: the first sign."],
  ["Clue 2","Looped video","The wave-and-name test: the recording gets caught."],
  ["Clue 3","One face, many names","The reverse image search caught the stolen photo."],
  ["Clue 4","Where the questions lead","Questions about work, convoys and gate passes amid the sweet talk."],
  ["Clue 5","A colleague's safety","One gang targets many colleagues."],
  ["Clue 6","The profile's armour","Hide your workplace, lock your profile, unknown messages to requests."]],
 recap:["The aim of fake female profiles is often information more than money.","Rushing to private chat and a foreign number: signs of the trap.","On video calls, do the wave-and-name test; don't show your camera or workplace.","Check a photo's truth with a reverse image search.","Nothing about work, stock, convoys or shifts online; tell the security officer at once.","Save evidence, then block and report; remove your workplace from your profile."]
};
CJ.case9Flags={};
})();
