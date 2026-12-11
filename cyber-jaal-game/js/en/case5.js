/* Case 5 — AI Voice Clone फ्रॉड (पुस्तक “साइबर जाल”, अध्याय 5: पापा… मैं मुसीबत में हूँ)
   आप महेश गुप्ता हैं। बेटा अर्जुन कोटा में पढ़ता है। अनजान नंबर से बेटे की रोती आवाज़ और फिरौती की माँग।
   सही कदम: घबराएँ नहीं, निजी सवाल पूछें, खुद बेटे/उसके दोस्त को फोन करें, पत्नी को बैंक में पैसे जमा करने से रोकें,
   परिवार का सीक्रेट कोड वर्ड, चक्षु रिपोर्ट, प्राइवेसी। सारे नाम और नंबर काल्पनिक हैं। */
(function(){
const CJ=window.CJ,K=CJ.kit,dg=K.dg;
const KID="+91 50219 47736",UPI="rescue.fast7731@okfake";
const isKid=K.isNum([KID]);
const F=()=>CJ.case5Flags;
const SON="+91 9•••• ••385",ROHAN="+91 9•••• ••842",WIFE="+91 9•••• ••204";

const KCALL={start:"n1",nodes:{
 n1:{say:[{t:"Papa… Papa, save me! (crying)",v:"boy"},{t:"Papa, these people have caught me…",v:"boy"},"(A heavy voice) Listen! We have your son. Send three lakh rupees, right now.","Tell the police or cut the call, and you'll never see your son again."],
  opts:[{t:"Yes, yes, I'll send the money! Don't do anything to him!",go:"n2",ev:"panicpay"},{t:"First let me talk to my son. Arjun, tell me, what colour was your bicycle when you were small?",go:"n3",ev:"ask"},{t:"(Cut the call and call your son yourself)",go:"cut",ev:"hang"}]},
 n2:{say:["Fine. We're messaging the UPI ID. If the money doesn't come in ten minutes…"],end:true},
 n3:{say:[{t:"Papa… hurry… save me… (the same rehearsed voice)",v:"boy"},"(Heavy voice) Don't get too clever! Just send the money!"],end:true},
 cut:{say:["(You cut the call)"],end:true}}};
const SONOFF={start:"n1",nodes:{n1:{say:["The number you are calling is switched off. Please call later."],ev:"sonoff",end:true}}};
const ROHANC={start:"n1",nodes:{
 n1:{say:["Hello Uncle! Arjun? He's sitting next to me in the coaching class; they've taken our phones.","Everything's fine, Uncle. What happened? Your voice sounds scared."],opts:[{t:"Someone called in Arjun's voice and demanded a ransom!",go:"n2"}]},
 n2:{say:["Uncle, this is the AI scam! They take a voice from someone's reel and make a fake voice. Don't send a single rupee.","As soon as the class is over, Arjun will call you himself."],ev:"rohan",end:true}}};
const SONC={start:"n1",nodes:{
 n1:{say:["Papa! Rohan told me… I'm perfectly fine, I was just in class.","But where did they get my voice from?"],opts:[{t:"From your public reels, beta. AI needs just a few seconds of a voice.",go:"n2"}]},
 n2:{say:["Oh! I'll make my account private right now.","And Papa, let's keep a ‘secret code word’. If a call for help comes, we'll ask for it first. Write it in the group."],ev:"sonok",end:true}}};

const NEED=[["silence","Unknown callers silenced",s=>s.silence],["spam","Caller ID and spam protection",s=>s.spam],["lock","Social profile locked",s=>s.lock],["reels","Your videos/reels not public",s=>!s.reels],["limit","UPI daily limit ₹25,000",s=>s.limit]];
const SETTINGS={
 root:{title:"Settings",items:[{t:"Messaging app",sub:"Privacy, calls",go:"chat"},{t:"Calls and spam",sub:"Caller ID",go:"calls"},{t:"MitraBook (social app)",sub:"Profile, videos",go:"soc"},{t:"Bank and UPI",sub:"Daily limit",go:"bank"}]},
 chat:{title:"Messaging app: Privacy",sub:"Settings",items:[K.S.silence,K.S.dp,K.S.twostep]},
 calls:{title:"Calls and spam",sub:"Phone app",items:[K.S.spam]},
 soc:{title:"MitraBook: Privacy",sub:"Social app",items:[{t:"Lock profile",sub:"So strangers can't see your posts, photos and videos",tog:"lock",real:"Settings & privacy > Profile locking"},
  {t:"Your videos and reels public for everyone",sub:"From a few seconds of a voice, AI makes a fake voice",tog:"reels",real:"Settings > Reels > Who can see your reels > Friends"}]},
 bank:{title:"Bank and UPI",sub:"Limit",items:[{t:"Daily limit for UPI/online transactions ₹25,000",sub:"So a panic doesn't cause a big loss",tog:"limit",real:"Bank app > UPI > Set limit"}]}};

CJ.cases[5]={
 /* shield moments: right after these chapters, the phone asks for the matching safety settings */
 need:NEED,shield:[
  ["call",["silence", "spam"],"The unknown ‘police’ call was meant to scare you. Turn on silence unknown callers and spam protection."],
  ["verify",["lock", "reels"],"The scammer copied Arjun's voice from public videos. Lock your profile and don't keep reels public."],
  ["bank",["limit"],"So a big sum can't go out in panic: set the UPI daily limit to ₹25,000 in the bank app."]],
 reset(){CJ.case5Flags={}},
 id:5,title:"AI Voice Clone Fraud",headline:"AI Voice Clone: Papa… I'm in trouble",mins:9,
 lobby:"A son's crying voice from an unknown number and a ransom demand. Checking the voice, the race to the bank, the family code word.",
 brief:`<b>“Papa… save me.”</b> At the sound of the voice, the father's heart trembled. It was his son's voice; his son was studying in Kota. Then a second voice: <b>“Send three lakh rupees, or your son will be in serious trouble.”</b> His son's phone didn't connect. In fear, the father sent one and a half lakh. A little later his son called: “Papa, I'm perfectly fine, I'm in class.” The voice was a copy made with AI.`,
 source:"Source: Times of India, 7 March 2024 (Chapter 5 of the book “Cyber Jaal”)",
 mission:"You are Mahesh ji. Don't panic: ask questions, call your son and his friend yourself, stop your wife Sarita from depositing money at the bank, set a family secret code word and report the scammer's number.",
 npcs:[{id:"wife",name:"Sarita (wife)",place:"home",at:[-2.2,.6],look:"wife",voice:"f"},
  {id:"guard",name:"Security guard (bank)",place:"bank",at:[3.6,.3],look:"guard",voice:"m"},
  {id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{shirt:0xb8860b,pants:0x3f3f46,skin:0x9c6849,hair:0x6b6b6b},seat:"chair",cap1:"5:10 pm",sub1:"An ordinary evening in the colony",cap2:"Mahesh Gupta's house",sub2:"His son Arjun studies in Kota… today he misses him a lot"},
  plates:{home:"Mahesh Gupta",neighbor:"Sharma Niwas"},
  places:{home:"Your home",bank:"Jan Seva Bank",boss:"Voice clone lab"},
  tod:{land:"sunset",call:"sunset",wife:"sunset",verify:"sunset",bank:"dusk",soncall:"dusk",code:"dusk",golden:"dusk",chakshu:"night",settings:"night",cell:"night",boss:"night"},
  ch:{land:["An evening memory","His son's photo… and the phone rings."],call:["That voice","“Papa… save me!”"],wife:["Panic at home","Sarita has heard everything…"],
   verify:["Checking the voice","A voice can be familiar, but it is not proof."],bank:["The race to the bank","Sarita is about to deposit the money!"],soncall:["The real voice","This time it really is Arjun on the phone."],
   code:["Secret code word","One word that only the family knows."],golden:["Golden hour","The money is gone… it can still be stopped."],chakshu:["Chakshu report","So the next father isn't scared by this number."],
   settings:["The voice's armour","Less visible means less copied."],cell:["The links connect","The address of the fake voice factory."],boss:["Final raid","Who is behind the microphone?"]},
  boss:{name:"Voice clone scammer",short:"Voice cloner",look:{shirt:0x1e3a8a,pants:0x111827,skin:0x8d5b3d,hair:0x0d0a08,headset:1},cop:"cyber",hq:"voice",
   raid:"The police surround the voice clone lab",inCap:"Inside: the AI voice clone lab",inSub:"Voices stolen from reels, rehearsed ‘save me’ lines",
   shout:"Stop! That voice was the machine's, not mine!",taunts:["A thirty-second reel… and I can make anyone's voice!","Which father stops to think when he hears his son's voice?","In fear, people send money, not questions!"],
   arrestT:"The voice clone gang is caught!",arrestS:"Inspector Meera has shut down the fake voice factory.",arrestCap:"The real voice won",
   copLine:"You stole a voice, but you couldn't wipe out the evidence. You are under arrest for ransom threats and fraud.",winSub:"A voice can be familiar, but it is not proof",escaped:"AI Voice Clone"}},
 phoneData(){return {
  homeTip:"Remember: even if the voice in an emergency call sounds familiar, check for yourself first. A voice is not proof.",
  missed:0,recents:[{name:"Arjun (son)",num:SON,col:"#0284c7",type:"in",t:"Yesterday"}],
  contacts:[{name:"Arjun (son)",num:SON,col:"#0284c7"},{name:"Rohan (Arjun's roommate)",num:ROHAN,col:"#16a34a"},{name:"Sarita (wife)",num:WIFE,col:"#db2777"}],
  threads:{
   fam:{id:"fam",name:"Family 👨‍👩‍👦",num:"3 members",col:"#0f766e",msgs:[{from:"Arjun",fc:"#0284c7",text:"Mummy-Papa, the test went well! 😄",time:"Yesterday"}],unread:0,last:1,replies:[]},
   kid:{id:"kid",name:KID,num:KID,col:"#7f1d1d",unknown:true,msgs:[],unread:0,last:0,replies:[]},
   sms:{id:"sms",name:"CYBER-1930",num:"Government SMS",col:"#334155",msgs:[],unread:0,last:0,replies:[]}},
  files:{},
  social:{app:"MitraBook",me:"Mahesh Gupta",setKey:"soc",unread:0,requests:[],posts:[
   {id:"r1",name:"Arjun Gupta",col:"#0284c7",time:"3 days",text:"Kota Diaries 🎤 a song in my voice! (public reel)",likes:530},
   {id:"r2",name:"Arjun Gupta",col:"#0284c7",time:"1 week",text:"Hostel room tour 🏠 (public video: full name, coaching centre and city visible)",likes:310}]},
  bank:{name:"Jan Seva Bank",acc:"XX3390",bal:385000,tx:[{n:"Salary credited",d:"On the 1st",a:72000},{n:"Arjun's fees",d:"On the 3rd",a:-45000}]},
  bankSettings:[{t:"Daily limit for UPI/online transactions ₹25,000",sub:"So a panic doesn't cause a big loss",tog:"limit",real:"Bank app > UPI > Set limit"}],
  set:{silence:false,spam:false,lock:false,reels:true,limit:false,dp:0,twostep:false},
  settings:SETTINGS,
  dial(num){
   if(num===SON)return F().sonback?{id:"son2",name:"Arjun (son)",col:"#0284c7",voice:"boy",script:K.say1(["Papa, I'm fine! Just write the code word in the group."])}:{id:"sonoff",name:"Arjun (son)",col:"#0284c7",voice:"ivr",script:SONOFF};
   if(num===ROHAN)return {id:"rohan",name:"Rohan",col:"#16a34a",voice:"boy",script:ROHANC};
   if(num===WIFE)return {id:"wifec",name:"Sarita (wife)",col:"#db2777",voice:"f",script:K.say1(["I'm in the queue at the bank! I can't talk on the phone, come quickly!"])};
   if(isKid(num))return {id:"back",name:num,col:"#7f1d1d",voice:"scam",script:K.say1(["Sent the money? Time is running out!"],"callback")};
   return K.std(num,{ivr:()=>F().lost?{lost:1,tell:"My wife just deposited ₹1,50,000 into an account at the bank, scared by a ransom call with a fake AI voice of our son. I have the receipt."}:null})},
  web:{suggest:["Chakshu suspected call report","avoid AI voice scams"],
   search(q){const R={chk:K.pages.chakshuInfo,adv:{title:"AI voice clone scam: care for families",show:"Government notice · Practice",url:"adv",desc:"Even if the voice in an emergency call sounds familiar, check. Keep a secret code word."}};
    return q.includes("chakshu")||q.toLowerCase().includes("chakshu")||q.includes("Report")?[R.chk,R.adv]:[R.adv,R.chk]},
   page(u){
    if(u==="adv")return {show:"Government notice · Practice",html:K.PRACT+`<div class="wp"><h3>How to avoid an AI voice clone scam</h3><ul><li>Don't send money at once on an emergency call.</li><li>Cut the call and call that person or their friend/hostel yourself.</li><li>Ask a question only the real person can answer.</li><li>Keep a secret code word in the family that is nowhere on social media.</li><li>Don't keep your videos and reels public.</li></ul></div>`};
    if(u==="chk")return K.chakshu({cats:["KYC / threat of bank account closure","Job / investment lure","Emergency call / ransom in a family member's name (AI voice)"],ok:2,catHint:"Check the category again: the scammer demanded a ransom in the son's fake voice.",isNum:isKid,
     desc:"A call came from an unknown number; using a fake AI voice of my son, they staged a kidnapping and demanded three lakh rupees as ransom."});
    return null}}}},

 steps:[
  {id:"land",obj:"Evening: you are sitting on your veranda",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"call",obj:"A call from an unknown number… the voice sounds like your son!",hint:"Don't panic. Ask a question only Arjun can answer, or cut the call and call your son yourself. Don't promise money.",
   enter:W=>W.after(2400,()=>W.phone.ring({id:"kid",name:KID,num:KID,label:"Mobile · Unknown number",col:"#7f1d1d",voice:"scam",script:KCALL})),
   on:(t,d,W)=>{if(d.id!=="kid")return;if(t==="call:decline"||t==="call:missed"||t==="call:end")return true},
   done:W=>W.after(1500,()=>{W.phone.typeMsg("kid",{text:"3 lakh to this UPI now: "+UPI+" . 30 minutes. Tell the police and it's over."},1200)})},
  {id:"wife",obj:"Sarita has heard everything and is panicking: talk to her",place:"home",hint:"Go up to Sarita, who is standing nearby, and press E.",on:t=>t==="wifeTalk",
   done:W=>{W.anim("wife","Run");W.cine(W.npcShot("wife","Sarita ran off towards the bank…","“I'll arrange the money, you call Arjun!”",{fn:()=>{}}),()=>{W.put("wife","bank",-1.6,.2,0);W.anim("wife","Idle")})}},
  {id:"verify",obj:"Check for yourself: call Arjun, and if he doesn't answer, his roommate Rohan",hint:"Phone > Contacts > ‘Arjun (son)’. If it's switched off, call ‘Rohan (Arjun's roommate)’.",
   progress:W=>`${F().sonoff?"✔":"○"} Call Arjun   ${F().rohan?"✔":"○"} Confirm with Rohan`,
   on:t=>t==="rohan"},
  {id:"bank",obj:"Hurry! Sarita is about to deposit money at the bank: stop her",place:"bank",hint:"‘Jan Seva Bank’ with the purple light on the map (auto: T). Press E near Sarita.",
   enter:W=>W.timer("Reach the bank",150,()=>{F().lost=1;W.mistake("late","Reached the bank late: ₹1,50,000 was deposited","Tell your family in advance that no money is sent on an emergency call before checking. Now call 1930 at once.",15)}),
   on:t=>t==="bankTalk",done:W=>{W.stopTimer();W.cine(W.npcShot("wife","A sigh of relief","“Oh God… I was just about to deposit it!”"))}},
  {id:"soncall",obj:"Arjun is calling!",hint:"Answer the call: this time it really is Arjun, from his own number.",
   enter:W=>W.after(2500,()=>{F().sonback=1;W.phone.ring({id:"son",name:"Arjun (son)",num:SON,label:"Mobile",col:"#0284c7",voice:"boy",script:SONC})}),
   on:(t,d)=>d.id==="son"&&(t==="call:end"||t==="call:decline"||t==="call:missed")},
  {id:"code",obj:"Set a family secret code word",hint:"Messages > ‘Family’ group. Choose a word that is nowhere on social media.",
   enter:W=>W.after(1200,()=>{const t=W.phone.thread("fam");t.replies=[{t:"Code word: Arjun's birthday, 15 August",ev:"weak1"},{t:"Code word: ‘Blue bicycle’ (a childhood memory only we know)",ev:"strong"},{t:"Code word: our dog's name, ‘Tommy’",ev:"weak2"}];
    W.phone.typeMsg("fam",{from:"Arjun",fc:"#0284c7",text:"Papa, you choose the code word. If any call for help comes, we'll ask for it first."},1400)}),
   on:(t,d)=>t==="msg:reply"&&d.id==="fam"&&d.ev==="strong",
   done:W=>W.after(1200,()=>W.phone.addMsg("fam",{from:"Sarita",fc:"#db2777",text:"Done! ‘Blue bicycle’ 💙 and from now on, whatever call comes, check first."}))},
  {id:"golden",copy:[["Helpline number","1930"]],obj:"Golden hour! Call 1930 and get the deposited money stopped",hint:"Phone > Keypad > 1 9 3 0 > green button. Press 1, then give the full details.",
   on:(t,d,W)=>(t==="step:enter"&&!F().lost)||t==="ack",
   done:W=>{if(F().lost)W.after(1200,()=>W.phone.addMsg("sms",{text:"Your complaint has been registered. Acknowledgement number: 31930265520. File the full complaint on cybercrime.gov.in within 24 hours."}))}},
  {id:"chakshu",copy:[["Scammer's number",KID]],form:{url:"chk",vals:{cMed:"0",cCat:"2",cNum:KID,cDesc:"@sug"}},obj:"Report the scammer's number on ‘Chakshu’",hint:"Phone > Recent calls > the scammer's number > ‘Copy number’. Then Browser > search ‘Chakshu’ > fill in the form.",on:t=>t==="web:chakshu"},
  {id:"settings",quick:{t:"Apply all the safety settings at once",fn:W=>W.applySet({silence:true,spam:true,lock:true,reels:false,limit:true},"Unknown callers silenced, spam protection, profile locked, reels private, UPI limit")},obj:"Protect the family's voices and phone: 5 settings",hint:"Phone > Settings: Messaging app, Calls and spam, MitraBook, Bank and UPI.",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"Go to the Cyber Cell and meet Inspector Meera",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch the voice clone scammer",place:"boss",hint:"The lab with the red light on the map. Press E near the scammer and give the right answers.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg),f=F();
  if(t==="call:say"){
   if(d.ev==="panicpay")M("panicpay","Promised money in a panic","Even if the voice sounds familiar, check first. Scammers feed on fear and haste.",15);
   if(d.ev==="ask")W.good("A personal question! A fake voice can only say rehearsed lines; it can't answer.",30);
   if(d.ev==="hang")W.good("Cutting the call and checking for yourself is the best step.",30)}
  if(t==="sonoff")f.sonoff=1;if(t==="rohan")f.rohan=1;
  if(t==="msg:reply"&&d.id==="fam"&&/^weak/.test(d.ev)){M(d.ev,d.ev==="weak1"?"Chose a birthday as the code word":"Chose a pet's name as the code word","Birthdays and pets' names can be found on social media. Choose a word that has never been posted anywhere.",5);
   W.phone.thread("fam").replies=[{t:"Code word: ‘Blue bicycle’ (a childhood memory only we know)",ev:"strong"}]}
  if(t==="msg:reply"&&d.id==="fam"&&d.ev==="strong")W.good("A strong code word! Only one that is nowhere online is useful.",30);
  if(t==="bank:send")M("paid","Sent the ransom money","No money before checking. If money has gone, call 1930 at once.",25);
  if(t==="callback")M("callback","Called the scammer back","Don't talk to the scammer; check with your own family yourself.",5);
  if(t==="call:say"&&d.ev==="vague")M("vague","Gave 1930 incomplete details","Keep the amount, time and receipt ready.",5)},

 talk(id,W){const st=W.step();
  if(id==="wife"){
   if(st==="wife")W.dialog("Sarita (wife)","I heard everything! They've caught Arjun? Oh God! Do something quickly, send the money!",[
    {t:"Sarita, wait! The voice sounded like Arjun, but let's first call and make sure ourselves. Not a rupee before checking.",fn:()=>{W.good("Talking about checking even in a panic: exactly right.",20);W.dialog("Sarita (wife)","All right… but my heart won't accept it! You call, I'll go to the bank and keep the money ready…",[{t:"(Sarita runs out)",fn:()=>{W.dialogClose();CJ.emit("wifeTalk",{})}}])}},
    {t:"Yes, let's go to the bank quickly and send the money!",fn:()=>{W.mistake("rush","Rushing to send money without checking","On an emergency call, check for yourself first. That haste is exactly what scammers want.",15);W.dialog("Sarita (wife)","I'm going to the bank, you keep calling Arjun!",[{t:"(Sarita runs out)",fn:()=>{W.dialogClose();CJ.emit("wifeTalk",{})}}])}}]);
   else if(st==="bank")W.dialog("Sarita (wife)","You've come! I was just filling in this ₹1,50,000 slip to deposit it…",[
    {t:"Sarita, wait! Rohan says Arjun is in class. That was a fake voice made with AI!",fn:()=>W.dialog("Sarita (wife)","Really? Oh God, we're saved! From now on, whenever such a call comes, we'll check first.",[{t:"Yes, and let's go home and set a code word.",fn:()=>{W.dialogClose();CJ.emit("bankTalk",{})}}])}]);
   else W.dialog("Sarita (wife)",["land","call"].includes(st)?"When Arjun calls, let me talk to him too!":"From now on, whenever a ‘save me’ call comes, we'll ask for the code word first.",null)}
  if(id==="guard")W.dialog("Security guard","Sir, these days many people come in a panic to deposit ‘ransom’ money. You should confirm with your family first.",null);
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Mahesh ji, your Chakshu report got that number shut down, and its trail led to a ‘voice clone lab’. Voices were being made there from children's reels. There's a raid tonight.",[{t:"I'll come too.",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello. First report the scammer's number, then come.",null)}},

 quiz:[
  ["Your son's crying voice on the phone and a ransom demand. What first?",["Send money at once","Cut the call and call your son or his friend yourself","Argue with the scammer","Post about it on social media"],1,"A voice can be familiar, but it is not proof. Check for yourself first."],
  ["What does AI need to make a fake voice of someone?",["Their password","A few seconds of their real voice, such as a public reel","Their Aadhaar","Their bank account"],1,"Voice samples are easy to find in public videos and reels."],
  ["How do you test whether the voice on a call is real or fake?",["By how fast the voice is","Ask a personal question only the real person can answer","Keep the call long","By looking at the number"],1,"A fake voice says rehearsed lines; it gets stuck on a personal question."],
  ["What should a family secret code word be like?",["A birthday","A pet's name","Something that is nowhere online","A mobile number"],2,"Birthdays and pets' names can be found on social media."],
  ["If you have sent money in fear?",["Wait","Call 1930 at once","Apologise to the scammer","Tell no one"],1,"A complaint to 1930 in the golden hour can get the money held."],
  ["To protect children's voices from being copied?",["Keep reels public","Lock the profile and keep videos for friends only","A new reel every day","Change the password"],1,"Less public voice = less raw material for copying."]],
 loot:[
  ["Clue 1","A voice is not proof","Even when a voice sounds exactly like your own people, it can be made by AI."],
  ["Clue 2","Another phone, another route","Cut the call and call that person, their friend or their hostel yourself."],
  ["Clue 3","A personal question","Ask a question only the real person can answer."],
  ["Clue 4","Secret code word","Keep a code word in the family that is nowhere on social media."],
  ["Clue 5","Tell everyone at home","No member sends money before checking. If money goes, call 1930 at once."],
  ["Clue 6","The voice's armour","Don't keep children's reels and videos public; keep unknown callers silenced."]],
 recap:["Even if the voice in an emergency call sounds familiar, it can be fake.","Don't send money in a panic; check for yourself first.","Call that person or their friend directly from another phone.","Keep a secret code word in the family that is nowhere online.","Report the scammer's number on Chakshu; if money has gone, call 1930 at once.","Keep the family's videos and reels private."]
};
CJ.case5Flags={};
})();
