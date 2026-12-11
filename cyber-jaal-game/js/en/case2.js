/* Case 2 — Honey Trap (पुस्तक “साइबर जाल”, अध्याय 2: एक फ्रेंड रिक्वेस्ट की कीमत)
   आप हवलदार अमित कुमार हैं, छुट्टी पर घर आए हैं। एक सुंदर प्रोफ़ाइल की फ्रेंड रिक्वेस्ट, मीठी बातें,
   फिर यूनिट के सवाल और खाते में अनजान पैसा। सही कदम: प्रोफ़ाइल जाँचें, कुछ न बताएँ, सुरक्षा अधिकारी को बताएँ,
   सबूत सहेजें, प्रोफ़ाइल सुरक्षित करें। सारे नाम और नंबर काल्पनिक हैं। */
(function(){
const CJ=window.CJ,K=CJ.kit,dg=K.dg;
const RIYA="+44 7700 900318",ACC="XXXXXX7781",UTR="602318845117";
const isRiya=K.isNum([RIYA]);
const F=()=>CJ.case2Flags;

/* profile picture used in the request card, profile page and chat */
const PROF=`<div class="ptop"><svg viewBox="0 0 300 120"><defs><linearGradient id="rg" x1="0" x2="1"><stop offset="0" stop-color="#f9a8d4"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient></defs><rect width="300" height="120" fill="url(#rg)"/><circle cx="60" cy="86" r="40" fill="#fff"/><circle cx="60" cy="86" r="36" fill="#e9b48f"/><path d="M26 88c2-34 66-34 68 0-6-16-20-22-34-22s-28 6-34 22z" fill="#2b1a12"/><path d="M32 122c4-18 18-24 28-24s24 6 28 24z" fill="#db2777"/><circle cx="48" cy="84" r="3" fill="#222"/><circle cx="72" cy="84" r="3" fill="#222"/><path d="M52 98q8 6 16 0" stroke="#9d174d" stroke-width="3" fill="none"/></svg><div class="pti"><div><b>Riya Sharma</b><br><small>Nursing officer · 214 friends</small></div></div></div>`;
const PFILE=[
 ["Profile created: 12 days ago",1,"A new profile, but already hundreds of friends? Fake profiles are often built in a hurry."],
 ["Friends: 214, almost all soldiers; not a single family member or girlfriend",1,"Befriending only soldiers means the targets were chosen on purpose."],
 ["Photos: only 3, all three like a model's; no friends or family in any",1,"Such photos are often stolen from the internet. A ‘reverse image search’ in the browser finds the real owner."],
 ["Work: Nursing officer, Military Hospital",0,"This is not suspicious in itself, but anyone can write it. A claim is not proof."],
 ["Lives in: Delhi",0,"Writing a city proves nothing by itself."],
 ["Bio: ‘Love soldiers so much ❤️ DM me’",1,"An open invitation to people in the army: this is the first thread of the trap."],
 ["Contact: WhatsApp "+RIYA+" (foreign number)",1,"A nurse living in Delhi with a foreign number? Honey traps often use foreign or virtual numbers."]];

/* the questions slowly change: three rounds of chat */
const ROUNDS=[
 {q:"So where are you posted? My cousin is in the army too 😊",r:[{t:"Right now in Rajasthan, in a unit near the border.",ev:"leak1"},{t:"I don't talk about duty on the phone.",ev:"safe1"}]},
 {q:"Haha, so serious 😅 Who is your CO? How many men are in the unit?",r:[{t:"It's a Colonel, and about eight hundred jawans.",ev:"leak2"},{t:"Why are you asking this? It is confidential.",ev:"safe2"}]},
 {q:"So suspicious? 😢 Come on, send a photo of the camp, let me see how soldiers live. I'll send my photo in return 😘",r:[{t:"Okay, I'll send it.",ev:"leak3"},{t:"No. Sending photos of the camp is not allowed, and I don't want your photo either.",ev:"safe3"}]}];
function nextRound(W){const f=F(),i=f.round||0,t=W.phone.thread("riya");if(i>=ROUNDS.length){f.chatDone=1;CJ.emit("hchat",{});return}
 t.replies=ROUNDS[i].r;W.phone.typeMsg("riya",{text:ROUNDS[i].q},1800)}

const NEED=[["lock","MitraBook: profile lock",s=>s.lock],["frq","Friend requests: friends of friends only",s=>s.frq>0],["flist","Friend list: not everyone",s=>s.flist>0],
 ["phonevis","Mobile number: only me",s=>s.phonevis>0],["oldnum","Number removed from an old post",s=>s.oldnum],["geo","Location in photos (geo-tag) off",s=>!s.geo]];
const REAL="In the real app: Settings & privacy > Privacy Checkup";
const SETTINGS={
 root:{title:"Settings",items:[{t:"MitraBook (social app)",sub:"Profile lock, friend requests, number, location",go:"soc"},{t:"Messaging app",sub:"Privacy, two-step",go:"chat"},{t:"Calls and spam",sub:"Caller ID",go:"calls"}]},
 soc:{title:"MitraBook: Privacy",sub:"Social app",items:[
  {t:"Lock profile",sub:"So strangers can't see your photos, posts and details",tog:"lock",real:REAL+" > Profile locking"},
  {t:"Who can send you friend requests",radio:"frq",opts:["Everyone","Friends of friends"],desc:"Spies send requests straight from unknown profiles.",real:REAL+" > Who can send you friend requests"},
  {t:"Who can see your friend list",radio:"flist",opts:["Everyone","Friends only","Only me"],desc:"From your list they reach the other jawans in your unit.",real:REAL+" > Who can see your friends list"},
  {t:"Who can see your mobile number",radio:"phonevis",opts:["Everyone","Only me"],desc:"Once they have your number, the talk moves from social media to private chat.",real:REAL+" > Who can look you up using your phone number"},
  {t:"Remove your mobile number from old posts",sub:"A 2-year-old post: ‘New number, everyone save it’",tog:"oldnum",real:"Your old post > ⋮ > Edit post / Delete"},
  {t:"Add location (geo-tag) to photos",sub:"Photos reveal where you are",tog:"geo",real:"Camera > Settings > Location tags off, and the app's location permission off"}]},
 chat:{title:"Messaging app",sub:"Settings",items:[K.S.dp,K.S.silence,K.S.twostep]},
 calls:{title:"Calls and spam",sub:"Phone app",items:[K.S.spam]}};

const MAJOR={start:"n1",nodes:{n1:{say:["Amit? Tell me, is everything all right? If anything is up, come to the unit and meet me directly. No duty talk on the phone."],end:true}}};
const WIFE={start:"n1",nodes:{n1:{say:["Yes? The tea is ready, come quickly."],end:true}}};

CJ.cases[2]={
 /* shield moments: right after these chapters, the phone asks for the matching safety settings */
 need:NEED,shield:[
  ["req",["lock", "flist"],"The unknown ‘Riya’ was looking at your profile and friend list. Lock your profile and hide your friend list from everyone."],
  ["decide",["frq"],"Stop strangers from even sending requests: friend requests from friends of friends only."],
  ["chat",["phonevis", "oldnum"],"‘Riya’ got your number from an old post. Set your number to ‘Only me’ and remove it from the old post."],
  ["report",["geo"],"A photo's location can reveal where the unit is. Turn off geo-tagging in the camera."]],
 reset(){CJ.case2Flags={round:0}},
 id:2,title:"Honey Trap",headline:"Honey Trap: the price of a friend request",mins:10,
 lobby:"A beautiful profile on social media, sweet talk and then questions about the unit. Checking the profile, safe replies, the security officer and the profile's armour.",
 brief:`Havildar <b>Amit Kumar</b> is home on leave. A friend request comes on his phone: <b>“You're in the army? Your profile looks very interesting.”</b> The chat seems normal, then slowly the questions change: “Where is your unit?”, “Which officer holds which post?” And <b>₹1,38,000</b> arrives in his account from an unknown source. In the real incident, this very chat became an inquiry file and went as far as a court martial.`,
 source:"Source: The Indian Express, 8 December 2016 (Chapter 2 of the book “Cyber Jaal”)",
 mission:"You are in Amit's place. Check the profile, don't give any duty information, don't touch the unknown money, tell the army unit's security officer everything, save the evidence and secure your social profile.",
 npcs:[{id:"wife",name:"Pooja (wife)",place:"home",at:[-2.2,.6],look:"wife",voice:"f"},
  {id:"major",name:"Major Vikram Rathi (security officer)",place:"army",look:"army",voice:"cop"},
  {id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{shirt:0x6b7a4a,pants:0x2f3440,skin:0x7b4b30,hair:0x0d0a08},seat:"chair",cap1:"6:15 pm",sub1:"The colony of a soldier home on leave",cap2:"Havildar Amit Kumar's house",sub2:"Home tea after months… and a new request on the phone"},
  plates:{home:"Hav. Amit Kumar",neighbor:"Sharma Niwas"},
  places:{home:"Amit's house",army:"Army unit (security office)",boss:"The spies' den"},
  tod:{land:"sunset",req:"sunset",decide:"sunset",chat:"dusk",money:"dusk",report:"dusk",evidence:"night",privacy:"night",cell:"night",boss:"night"},
  ch:{land:["An evening on leave","Peace at home… but someone is waiting on the phone."],req:["Friend requests","A beautiful face… but how true?"],decide:["Moment of decision","Accept… or ask questions?"],
   chat:["Sweet talk","The questions are slowly changing…"],money:["An unknown gift","₹1,38,000… who sent it? And why?"],report:["The courage of truth","Not shame: safety first."],
   evidence:["The evidence file","Don't delete the chat; save it."],privacy:["The profile's armour","What is visible becomes the target."],cell:["The links connect","The truth about ‘Riya’ is about to come out."],boss:["Final raid","The face behind the curtain!"]},
  boss:{name:"‘Riya's’ real face: the handler",short:"‘Riya's’ handler",look:{shirt:0x1f2937,pants:0x111827,skin:0x8d5b3d,hair:0x0d0a08},cop:"cyber",join:["major"],hq:"honey",
   raid:"The army intelligence team and the police surround the den",inCap:"Inside: the fake profile factory",inSub:"One man, eight ‘girls’: every photo stolen",
   shout:"Stop! I was only… making friends!",taunts:["Everyone falls for sweet talk!","One photo, two sweet words, and all the secrets are mine!","I even sent money, it was a gift!"],
   arrestT:"The honey trap is broken!",arrestS:"Major Rathi and Inspector Meera have caught ‘Riya's’ handler.",arrestCap:"The nation's information is safe",
   copLine:"Spying and fraud as the fake ‘Riya’: you will answer for both in court now. You are under arrest.",winSub:"The trap of a friend request is broken",escaped:"Honey Trap"}},
 phoneData(){return {
  homeTip:"Remember: a beautiful photo or sweet talk is no proof of anyone's real identity. No duty talk online.",
  missed:0,recents:[{name:"Pooja (wife)",num:"+91 9•••• ••612",col:"#db2777",type:"in",t:"05:40"}],
  contacts:[{name:"Pooja (wife)",num:"+91 9•••• ••612",col:"#db2777"},{name:"Major Rathi (security officer)",num:"+91 9•••• ••930",col:"#4b5320"},{name:"Bank customer care",sub:"The number on the back of the debit card",num:"Bank helpline",col:"#7c3aed"}],
  threads:{
   wife:{id:"wife",name:"Pooja (wife)",num:"+91 9•••• ••612",col:"#db2777",msgs:[{text:"When will you get home? The children are waiting.",time:"Yesterday"}],unread:0,last:1,replies:[]},
   riya:{id:"riya",name:"Riya ❤️",num:RIYA,col:"#db2777",unknown:true,msgs:[],unread:0,last:0,replies:[]},
   bank:{id:"bank",name:"JS-BANK",num:"Bank SMS",col:"#334155",msgs:[],unread:0,last:0,replies:[]}},
  files:{riyaP:{kind:"fir",style:"soc",name:"Riya Sharma: profile",top:PROF,lines:PFILE,found:{},help:"Read everything on the profile. Tap whatever looks suspicious.",say:["The profile is open.","Tap whatever looks suspicious."]}},
  social:{app:"MitraBook",me:"Amit Kumar",setKey:"soc",unread:0,requests:[],posts:[
   {id:"p1",name:"Subedar Harpal Singh",col:"#15803d",time:"3 hours",text:"Celebrated my daughter's birthday at home 🎂 Ram Ram to all the jawans!",likes:86},
   {id:"p2",name:"Amit Kumar (you)",col:"#4b5320",time:"2 years ago",text:"New number: 98••• ••••• all friends save it 🙏 (this post is open to ‘Everyone’)",likes:41}]},
  bank:{name:"Jan Seva Bank",acc:"XX5521",bal:62400,tx:[{n:"Salary credited",d:"On the 1st",a:38500},{n:"Children's school fees",d:"On the 5th",a:-7200}]},
  bankSettings:[{t:"Daily limit for online transactions ₹25,000",sub:"Limits the loss if you are cheated",tog:"limit",real:"Bank app > Cards/UPI > Set limits"}],
  set:{lock:false,frq:0,flist:0,phonevis:0,oldnum:false,geo:true,dp:0,silence:false,twostep:false,spam:false,limit:false},
  settings:SETTINGS,
  dial(num){const d=dg(num);
   if(num==="+91 9•••• ••612")return {id:"wifec",name:"Pooja (wife)",col:"#db2777",voice:"f",script:WIFE};
   if(num==="+91 9•••• ••930")return {id:"majorc",name:"Major Rathi",col:"#4b5320",voice:"cop",script:MAJOR};
   if(num==="Bank helpline")return {id:"bankc",name:"Bank customer care",col:"#7c3aed",voice:"f",script:K.say1(["Hello. If money comes from an unknown source, don't spend it and don't return it yourself. Inform the bank branch and your department in writing; if needed, the account is frozen for investigation."])};
   if(isRiya(num))return {id:"riyac",name:"Riya ❤️",col:"#db2777",voice:"fscam",script:K.say1(["Hi! You called me yourself? 😊 Tell me, what's going on in the unit today?"],"callriya")};
   return K.std(num)},
  web:{suggest:["Reverse image search","How to avoid a honey trap","Cyber crime complaint"],
   search(q){q=q.toLowerCase();const R={
     img:{title:"Reverse image search: where this photo appears on the internet",show:"imagesearch.example · Practice",url:"img",desc:"Put in a profile's photo and see whose it really is."},
     adv:{title:"Honey trap: a warning for the security forces",show:"Government notice · Practice",url:"adv",desc:"Unknown profiles, foreign numbers, questions about duty and unknown money: learn the signs of the trap."},
     portal:K.pages.portalInfo};
    if(q.includes("image")||q.includes("image")||q.includes("photo"))return [R.img,R.adv];return [R.adv,R.img,R.portal]},
   page(u){
    if(u==="img")return {show:"imagesearch.example · Practice",html:K.PRACT+`<div class="wp"><h3>Reverse image search result</h3>${PROF}<p>The same photo was found on a modelling website since 2019 and on more than 40 profiles with different names.</p><p class="warn">Meaning: ‘Riya Sharma's’ photo is stolen. The profile is fake.</p></div>`};
    if(u==="adv")return {show:"Government notice · Practice",html:K.PRACT+`<div class="wp"><h3>Signs of a honey trap</h3><ul><li>An unknown, new profile; most friends are soldiers</li><li>Quickly moving you to WhatsApp or private chat</li><li>Questions about postings, units, officers or photos of the camp</li><li>Money in your account as a ‘gift’</li><li>Asking for private photos/videos, then blackmail</li></ul><p>If this happens, don't take the chat further, don't delete anything and tell your unit's security officer at once.</p></div>`};
    if(u==="portal")return K.portal({cats:["Social media / fake profile","Online financial fraud"],ok:0,catHint:"Category: this is a fake profile case.",
     fields:[{id:"pNum",label:"Suspected number",ph:"+44 …",check:v=>isRiya(v)?"":"Copy ‘Riya's’ number from her chat or profile and paste it."}],done:"In army matters, be sure to tell your unit's security officer as well."});
    return null}}}},

 steps:[
  {id:"land",obj:"Evening: Havildar Amit, home on leave",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"req",obj:"A new friend request has come: check the profile first",hint:"Phone (P) > Social > Friend requests > ‘View profile’. Tap everything that looks suspicious.",
   progress:W=>{const f=W.phone.state.d.files.riyaP;return `Red flags found: ${Object.keys(f.found).filter(k=>f.lines[k][1]).length}/5`},
   enter:W=>W.after(2200,()=>W.phone.addReq({id:"riya",name:"Riya Sharma",col:"#db2777",sub:"0 mutual friends · Nursing officer",file:"riyaP"})),
   on:(t,d,W)=>{if(t==="file:done"&&d.id==="riyaP")return true;if((t==="soc:decline"||t==="soc:accept")&&d.id==="riya"){if(t==="soc:decline")W.good("Deleting the request is safe. Next time also check the profile first, so you can spot the trap.",10);return true}}},
  {id:"decide",obj:"Decide: what to do with this request?",hint:"Social > Friend requests > ‘Report’ (or ‘Delete’). Don't accept unknown profiles.",
   on:(t,d,W)=>{if(d.id!=="riya")return;if(t==="soc:report"){F().rep=1;W.good("Reporting a fake profile protects other jawans too.",40);return true}if(t==="soc:decline"||t==="soc:accept")return true},
   done:W=>{W.cine([{d:3,p:[-30,9,-40],p2:[-33,5,-47],l:[-38,1.6,-57],cap:"A few days later…",sub:"‘Riya’ didn't give up. Now the message came straight to the phone."}]);
    W.after(2600,()=>{W.phone.typeMsg("riya",{text:"Hi Amit ji 🙂 I had sent you a request. Your number was in your old post. I'm from an army family too, can we talk?"},1600);W.after(2400,()=>nextRound(W))})}},
  {id:"chat",obj:"‘Riya’ is now on the messaging app: reply carefully",hint:"Messages > ‘Riya ❤️’. Don't share anything about duty, postings, officers or the camp. You can also block her if you like.",
   progress:W=>`Question: ${Math.min(3,F().round||0)}/3`,
   on:(t,d,W)=>{if(t==="hchat")return true;if(t==="msg:block"&&d.id==="riya"){W.good("Right not to take it further. Now you must tell your security officer about this too.",20);return true}}},
  {id:"money",obj:"An unknown ₹1,38,000 has come into your account!",hint:"Look at the ‘JS-BANK’ SMS in Messages or the bank app. Don't spend this money and don't return it yourself.",
   enter:W=>W.after(1800,()=>{const b=W.phone.state.d.bank;b.bal+=138000;b.tx.unshift({n:"IMPS credit · R K TRADERS",d:"Today",a:138000});
    W.phone.addMsg("bank",{text:"Rs.1,38,000.00 credited to A/c XX5521 by IMPS from A/c "+ACC+" (R K TRADERS). UTR "+UTR+". Not you? Call your bank."});
    W.after(2600,()=>{const t=W.phone.thread("riya");t.replies=[{t:"Thank you! I'll tell you…",ev:"take"},{t:"I don't want your money.",ev:"refuse"}];
     W.phone.typeMsg("riya",{text:"I've sent a small gift ❤️ In return just tell me next week's unit movement 😉"},1500)})}),
   on:(t,d)=>(t==="msg:open"&&(d.id==="bank"||d.id==="riya"))||(t==="app:open"&&d.a==="bank")},
  {id:"report",obj:"Go to the army unit and tell the security officer, Major Rathi, everything",place:"army",hint:"The ‘Army unit’ with the green-yellow light on the map (T for an auto). At the gate, press E to talk to Major Rathi.",
   on:t=>t==="majorTalk",
   done:W=>{W.boom(true);W.cine(W.npcShot("major","Major Vikram Rathi","“Don't be afraid: telling the truth is the biggest protection.”"))}},
  {id:"evidence",obj:"Save the evidence: save ‘Riya's’ chat, then block and report",hint:"Messages > ‘Riya ❤️’ > ⋮ at the top > ‘Save evidence’, then ‘Block and report’. First save, then block. Don't delete the chat.",
   progress:W=>{const t=W.phone.thread("riya");return `${t.saved?"✔":"○"} Save evidence   ${t.blocked?"✔":"○"} Block   ${t.reported?"✔":"○"} Report`},
   on:(t,d,W)=>{const th=W.phone.thread("riya");return th.saved&&th.blocked&&th.reported}},
  {id:"privacy",quick:{t:"Apply all the safety settings at once",fn:W=>W.applySet({lock:true,frq:1,flist:1,phonevis:1,oldnum:true,geo:false},"Profile locked, requests and friend list limited, number hidden, old posts limited, location off")},obj:"Secure your social profile: 6 settings",hint:"Phone > Settings > ‘MitraBook (social app)’ (or ⚙ at the top of the social app).",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"Go to the Cyber Cell and hand the evidence to Inspector Meera",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch ‘Riya's’ real handler",place:"boss",hint:"The den with the red light on the map. Go up to the handler, press E and give the right answers.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg),f=F();
  if(t==="soc:accept"&&d.id==="riya")M("accept","Accepted a request from an unknown profile","A new profile, only soldier friends, a foreign number: don't accept such requests; report them.",10);
  if(t==="msg:reply"&&d.id==="riya"){
   if(/^leak/.test(d.ev))M(d.ev,["","Revealed where you are posted","Gave unit and officer details","Ready to send photos of the camp"][+d.ev.slice(-1)],"Never share anything about postings, units, officers or the camp online. Such questions are a warning in themselves.",15);
   if(/^safe/.test(d.ev))W.good(["","No duty talk on the phone: exactly right.","Answering a question with a question: that is alertness.","Never a photo of the camp."][+d.ev.slice(-1)],20);
   if(/^(leak|safe)/.test(d.ev)){f.round=(f.round||0)+1;W.after(1200,()=>nextRound(W))}
   if(d.ev==="take")M("take","Accepted an unknown ‘gift’","Unknown money is bait for spying. Don't touch it and tell the security officer at once.",15);
   if(d.ev==="refuse")W.phone.typeMsg("riya",{text:"Oh, why think so much 😢 We're friends, aren't we?"},1500)}
  if(t==="bank:send")M("return","Tried to return the unknown money yourself","Returning the money yourself can drag you into the scammers' money trail. Inform the bank and the security officer in writing.",10);
  if(t==="callriya")M("callriya","Called ‘Riya’ yourself","Don't take things further with a suspicious profile. Tell the security officer directly.",5);
  if(t==="soc:share")M("share","Shared a post without thinking","Think before you share anything.",3)},

 talk(id,W){const st=W.step();
  if(id==="wife"){if(["chat","money"].includes(st))W.dialog("Pooja (wife)","Who are you chatting with, smiling so much? Is everything all right?",[
    {t:"It's the profile of a girl I don't know… now she's asking about the unit.",fn:()=>W.dialog("Pooja (wife)","About the unit? That's the honey trap they warn you about in the unit! Don't tell her anything, and tell your security officer everything.",null)},
    {t:"Nothing, just like that.",fn:()=>{W.dialogClose();W.mistake("hidewife","Hid it from the family","Hiding things makes the trap deeper. Tell your own people.",5)}}]);
   else W.dialog("Pooja (wife)",st==="land"||st==="req"?"The tea is ready. Less phone today, more talking with the children!":"You did the right thing by telling everything. I'm proud of you.",null)}
  if(id==="major"){if(st==="report")W.dialog("Major Vikram Rathi","Amit? You've come to the unit while on leave, is everything all right?",[
    {t:"Sir, I've been chatting with an unknown profile. She was asking about the unit and the officers, and she has sent ₹1,38,000 to my account.",fn:()=>W.dialog("Major Vikram Rathi","You did the right thing by coming to tell me yourself. This is a honey trap. Don't touch the money; we will write to the bank. Don't delete the chat: first save the evidence, then block and report the number. I'll inform the Cyber Cell.",[{t:"Yes sir, I'll do it now.",fn:()=>{W.dialogClose();CJ.emit("majorTalk",{})}}])},
    {t:"Nothing sir, I just wanted to ask about my leave application.",fn:()=>{W.dialogClose();W.mistake("hide","Hid it from the security officer","In a honey trap, hiding is the biggest danger. The sooner you tell, the better the protection.",15);W.after(1500,()=>W.msg("Think again","Talk to Major Rathi again and tell the truth."))}}]);
   else W.dialog("Major Vikram Rathi",st==="evidence"||st==="privacy"?"Save the evidence and lock your profile. No photo with your uniform, unit or location in public.":"Jai Hind! Discipline matters in online friendships too.",null)}
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Major Rathi told us. From the chat you saved and the account behind that ₹1,38,000 we found out: ‘Riya’ is really a man running eight fake profiles. Tonight there is a raid with the army intelligence team.",[{t:"I'll come too.",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello. First tell your security officer and save the evidence, then come here.",null)}},

 quiz:[
  ["If a friend request comes from an unknown beautiful profile, what do you do first?",["Accept at once","Check the profile: when it was made, who its friends are, which photos","Send your number","Share her photo further"],1,"A new profile, only soldier friends and stolen photos are signs of a honey trap. If in doubt, report it."],
  ["If an online friend asks about your posting and unit, then?",["She's a friend, tell her","Tell her a little","Tell nothing; the question itself is a warning","Send a photo of the camp"],2,"No information about postings, units, officers or the camp online. Stop the chat at such a question and tell the security officer."],
  ["If money comes into your account from an unknown source?",["Spend it","Return it to that account yourself","Don't touch it; inform the bank and the security officer in writing","Send it to a friend"],2,"Unknown money is bait for spying or fraud. Touching it can drag you into the investigation yourself."],
  ["What do you do with the chat when you suspect a honey trap?",["Delete it at once","Save it as evidence, then block and report","Threaten the scammer","Tell no one"],1,"The chat and the number are evidence for the investigation. Save them first, then block."],
  ["Which setting stops strangers from reaching other jawans through your friend list?",["Friend list ‘Only me’ or ‘Friends only’","Lower brightness","Dark mode","Notifications off"],0,"Hiding your friend list stops spies from targeting other people in your unit."],
  ["What is the danger if the geo-tag (location) is on in a photo in uniform?",["Nobody","The photo gets blurry","The photo can reveal where you and your unit are","The battery runs out quickly"],2,"A location tag can reveal where you are deployed. Keep location off in the camera and the apps."]],
 loot:[
  ["Clue 1","Judging a profile","A new profile, only soldier friends, model-like photos and a foreign number: this is the map of a honey trap."],
  ["Clue 2","The shield of silence","No information about postings, units, officers or the camp online, however close the other person seems."],
  ["Clue 3","Unknown money = bait","If unknown money comes into your account, don't spend it and don't return it yourself. Inform the bank and the security officer in writing."],
  ["Clue 4","Tell first","Even if you have made a mistake, tell the security officer at once. Hiding makes the trap deeper."],
  ["Clue 5","Keep the evidence","Don't delete the chat: first save, then block and report."],
  ["Clue 6","Profile lock","Profile locked, friend list hidden, number hidden, location tags off. No public photos of your uniform or unit."]],
 recap:["A beautiful photo and sweet talk are no proof of identity.","Before accepting a request from an unknown profile, check the profile; if in doubt, report it.","Never talk about duty, postings, officers or the camp online.","If unknown money comes into your account, tell the bank and the security officer at once.","If you make a mistake, don't hide it; save the chat, then block and report.","Lock your profile, hide your friend list and number, keep location tags off."]
};
CJ.case2Flags={round:0};
})();
