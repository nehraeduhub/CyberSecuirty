/* Case 6 — WhatsApp Hijacking (पुस्तक “साइबर जाल”, अध्याय 6: छह अंकों का कोड)
   आप लक्ष्मी पुरी हैं। सहेली कविता के अकाउंट से मैसेज: “गलती से तुम्हारे नंबर पर कोड चला गया, भेज दो।”
   सही कदम: OTP कभी साझा नहीं, पहले कविता को फोन, ग्रुप को चेतावनी, कविता की रिकवरी में मदद, शिकायत, टू-स्टेप।
   सारे नाम, नंबर और UPI ID काल्पनिक हैं। */
(function(){
const CJ=window.CJ,K=CJ.kit,dg=K.dg;
const KAV="+91 9•••• ••617",UPI="kavita.help20@okfake",OTP="482-913";
const F=()=>CJ.case6Flags;

const KAVC={start:"n1",nodes:{
 n1:{say:["Hello Lakshmi! I was in the kitchen… which message?","No, no! I didn't ask you for any code. And… the messaging app won't even open on my phone! It says ‘your number is registered on another phone’."],
  opts:[{t:"Kavita, a scammer has taken your account! Don't panic, I'm coming right now.",go:"n2"}]},
 n2:{say:["Oh God! Yesterday someone asked me for a ‘code sent by mistake’ too… and I gave it.","Come quickly, and tell everyone in the group!"],ev:"kavok",end:true}}};

const NEED=[["twostep","Two-step verification (PIN)",s=>s.twostep],["linkout","Logged out of the unknown linked device",s=>s.linkout],["email","Recovery email added",s=>s.email],["secn","Security notifications on",s=>s.secn],["fp","Fingerprint lock on the app",s=>s.fp]];
const SETTINGS={
 root:{title:"Settings",items:[{t:"Messaging app: Account",sub:"Two-step, email, security",go:"acc"},{t:"Linked devices",sub:"Where your account is open",go:"link"},{t:"Messaging app: Privacy",sub:"App lock, unknown callers",go:"chat"}]},
 acc:{title:"Messaging app: Account",sub:"Settings",items:[
  {t:"Re-verify with your own number",sub:"If your account is taken: put your number in the app and take it back with the SMS code",tog:"reverify",real:"Reinstall/open WhatsApp > your number > SMS code"},
  K.S.twostep,
  {t:"Email address (for recovery)",sub:"Help by email if you forget the PIN or the account is taken",tog:"email",real:"WhatsApp > Settings > Account > Email address"},
  {t:"Security notifications",sub:"Notify me when a contact's security code changes",tog:"secn",real:"WhatsApp > Settings > Account > Security notifications"}]},
 link:{title:"Linked devices",sub:"Messaging app",items:[{t:"Unknown device: ‘Chrome · Windows’ (last night 2:14)",sub:"You didn't add this? Press the button to log out of this device",tog:"linkout",real:"WhatsApp > ⋮ > Linked devices > the device > Log out"}]},
 chat:{title:"Messaging app: Privacy",sub:"Settings",items:[{t:"Fingerprint lock on the app",sub:"So chats don't open even if someone gets hold of your phone",tog:"fp",real:"WhatsApp > Settings > Privacy > App lock"},K.S.silence,K.S.dp]}};

CJ.cases[6]={
 /* shield moments: right after these chapters, the phone asks for the matching safety settings */
 need:NEED,shield:[
  ["otp",["twostep"],"Scammers take over accounts by asking for the OTP. Set a two-step verification PIN — even with the OTP, the account won't open."],
  ["recover",["linkout", "email"],"Check linked devices, log out of unknown ones and add a recovery email."],
  ["group",["secn"],"Turn on security notifications — you'll know the moment someone's security code changes."],
  ["help",["fp"],"Even if the phone falls into someone else's hands, chats won't open: put a fingerprint lock on the app."]],
 reset(){CJ.case6Flags={}},
 id:6,title:"WhatsApp Hijacking",headline:"WhatsApp Hijacking: the six-digit code",mins:8,
 lobby:"A ‘code sent by mistake’ is asked for from a friend's account. Save the OTP, get your friend's account back, protect the group.",
 brief:`Early one morning a message came from a friend: <b>“A code went to your number by mistake, could you send it to me?”</b> She trusted her friend, so she sent the six digits. The very next moment her own messaging app stopped working: <b>“Your number has been registered on another phone.”</b> Now money was being asked from relatives and the group in her name. In fact the friend's account had already been hacked, and the scammer was using it to take everyone's accounts one by one.`,
 source:"Source: Chapter 6 of the book “Cyber Jaal” (WhatsApp Hijacking)",
 mission:"You are Lakshmi Puri. Don't give the OTP to anyone, call Kavita first, warn the neighbourhood group, help Kavita take her account back, file a complaint and lock your account with two-step.",
 npcs:[{id:"kavita",name:"Kavita Singh (friend)",place:"neighbor",look:"aunty",voice:"f",seat:"none"},
  {id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{f:1,shirt:0x0e7490,pants:0xf5e6c8,skin:0x9c6849,dupatta:0xf59e0b},seat:"chair",cap1:"8:40 pm",sub1:"The colony lights are on",cap2:"Puri Niwas",sub2:"Lakshmi ji is reading the neighbourhood group on her phone"},
  plates:{home:"Puri Niwas",neighbor:"Kavita Singh"},
  places:{home:"Your home",neighbor:"Kavita's house",boss:"The OTP thieves' den"},
  tod:{land:"night",otp:"night",recover:"night",callk:"night",group:"night",help:"night",portal:"night",settings:"night",cell:"night",boss:"night"},
  ch:{land:["An ordinary night","Neighbourhood group chatter on the phone…"],otp:["Six digits","“A code went to your number by mistake…”"],recover:["Account taken!","It can still be taken back."],
   callk:["Call first","Trust a voice, not a message."],group:["A scammer in the group","Money is being asked for in Kavita's name."],help:["Helping a friend","The right order to take the account back."],
   portal:["complaint","A hacking complaint, with evidence."],settings:["Double lock","With two-step on, even the code is useless."],cell:["The links connect","A gang taking accounts one by one."],boss:["Final raid","The OTP thieves' den."]},
  boss:{name:"Leader of the OTP thief gang",short:"OTP thief",look:{shirt:0x334155,pants:0x111827,skin:0x8d5b3d,hair:0x0d0a08,cap:0x111827},cop:"cyber",hq:"otp",
   raid:"The police surround the OTP thieves' den",inCap:"Inside: the account hijack den",inSub:"Dozens of phones, each with someone else's messaging app",
   shout:"Stop! I only asked for six digits!",taunts:["‘A code went by mistake’… that line never fails!","Ask in a friend's name and people send without thinking!","Get one account, and the whole group is mine!"],
   arrestT:"The OTP thief gang is caught!",arrestS:"Inspector Meera has started returning all the hijacked accounts to their owners.",arrestCap:"Six digits, safe",
   copLine:"You asked for six digits, but the law has settled the whole account. You are under arrest for account hacking and fraud.",winSub:"Never share an OTP",escaped:"WhatsApp Hijacking"}},
 phoneData(){return {
  homeTip:"Remember: never give an OTP or verification code to anyone, not even your friend.",
  missed:0,recents:[{name:"Kavita Singh",num:KAV,col:"#b45309",type:"out",t:"Yesterday"}],
  contacts:[{name:"Kavita Singh",num:KAV,col:"#b45309"}],
  threads:{
   kav:{id:"kav",name:"Kavita Singh",num:KAV,col:"#b45309",msgs:[{text:"Yesterday's kitty party was fun! 🎉",time:"Yesterday"}],unread:0,last:1,replies:[]},
   grp:{id:"grp",name:"Neighbourhood group 🏘️",num:"48 members",col:"#0f766e",msgs:[{from:"Sharma ji",fc:"#2563eb",text:"No water tomorrow morning, store some.",time:"7:10 PM"}],unread:0,last:2,replies:[]},
   otp:{id:"otp",name:"VK-MSGAPP",num:"SMS",col:"#334155",msgs:[],unread:0,last:0,replies:[]},
   sms:{id:"sms",name:"CYBER-1930",num:"Government SMS",col:"#334155",msgs:[],unread:0,last:0,replies:[]}},
  files:{},
  bank:{name:"Your bank",acc:"XX5821",bal:64200,tx:[{n:"Pension credited",d:"On the 1st",a:21000}]},
  bankSettings:[],
  set:{reverify:false,twostep:false,linkout:false,email:false,secn:false,fp:false,silence:false,dp:0},
  settings:SETTINGS,
  dial(num){
   if(dg(num)===dg(KAV))return {id:"kavc",name:"Kavita Singh",col:"#b45309",voice:"f",script:F().kav?K.say1(["I'm at home, come quickly Lakshmi!"]):KAVC};
   return K.std(num)},
  web:{suggest:["Cyber crime complaint","how to get whatsapp account back"],
   search(q){const R={adv:{title:"what to do if a messaging app account is taken",show:"Government notice · Practice",url:"adv",desc:"Never share an OTP. The right order to take your account back."},portal:K.pages.portalInfo};
    return q.includes("complaint")||q.toLowerCase().includes("portal")?[R.portal,R.adv]:[R.adv,R.portal]},
   page(u){
    if(u==="adv")return {show:"Government notice · Practice",html:K.PRACT+`<div class="wp"><h3>If your account is hijacked</h3><ul><li>Log in again in the app with your own number; the SMS code will come to your phone.</li><li>If you have set a two-step PIN, the scammer can't get back in.</li><li>Tell your family and groups at once that money messages in your name are fake.</li><li>In linked devices, log out of any unknown device.</li><li>File a complaint on cybercrime.gov.in.</li></ul></div>`};
    if(u==="portal")return K.portal({title:"Hacking complaint",cats:["Online financial fraud","Social media / blackmail","Hacking / account hijack"],ok:2,catHint:"Check the category again: this is a case of an account being taken (hacking).",
     fields:[{id:"pName",label:"Whose account was hacked",ph:"Name",check:v=>v.includes("Kavita")||v.toLowerCase().includes("kavita")?"":"Write the name of the person whose account was taken: Kavita Singh."},
      {id:"pUpi",label:"Scammer's UPI ID (asked for in the group)",ph:"name@bank",check:v=>v.trim().toLowerCase()===UPI?"":"The UPI ID is in the neighbourhood group message; tap it to copy, then paste it here."},
      {id:"pDesc",area:1,label:"Description",ph:"What happened?",check:v=>v.length<15?"Write at least one sentence in the description, or add the suggested description.":""}],descId:"pDesc",
     desc:"A scammer took my friend Kavita Singh's messaging app account by getting her OTP. From that account they asked me for a verification code and asked for ₹20,000 in the neighbourhood group. I have screenshots.",
     done:"A timely complaint gets the scammer's UPI account shut and helps get the account back."});
    return null}}}},

 steps:[
  {id:"land",obj:"Night: you are sitting on your veranda",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"otp",obj:"A strange message in Kavita's name… and an SMS with a code",hint:"Messages > ‘Kavita Singh’. Don't give the verification code to anyone; call Kavita first and ask.",
   enter:W=>W.after(2000,()=>{W.phone.addMsg("otp",{text:"Your messaging app code: "+OTP+" . Don't share this code with anyone."});
    const t=W.phone.thread("kav");t.replies=[{t:"Here you go: "+OTP,ev:"share"},{t:"Wait, I'll call you first.",ev:"callfirst"}];
    W.phone.typeMsg("kav",{text:"Lakshmi! A code of mine went to your number by mistake 🙏 please send it quickly, it's very urgent!"},2600)}),
   on:(t,d)=>(t==="msg:reply"&&d.id==="kav"&&(d.ev==="share"||d.ev==="callfirst"))||t==="kavok",
   done:W=>{if(F().hijacked)W.after(1600,()=>{W.phone.addMsg("otp",{text:"Your messaging app number has just been registered on another phone. Wasn't this you? Re-verify in the app at once."});W.msg("Your account has been taken!","The moment the six digits went, the scammer ran your account on their phone.")})}},
  {id:"recover",quick:{t:"Re-verify with your own number",fn:W=>W.applySet({reverify:true},"The account is back on your phone")},obj:"Take your account back: re-verify with your own number",hint:"Phone > Settings > Messaging app: Account > ‘Re-verify with your own number’.",
   on:(t,d,W)=>(t==="step:enter"&&!F().hijacked)||(t==="set"&&d.k==="reverify"&&d.v),
   done:W=>{if(F().hijacked)W.phone.addMsg("otp",{text:"The account is back on this phone. The scammer's session has been closed. Now be sure to set a two-step PIN."})}},
  {id:"callk",obj:"Call Kavita and find out the truth",hint:"Phone > Contacts > ‘Kavita Singh’ > Call.",on:(t,d,W)=>(t==="step:enter"&&F().kav)||t==="kavok"},
  {id:"group",obj:"‘Kavita’ is asking for money in the neighbourhood group: warn everyone",hint:"Messages > ‘Neighbourhood group’. Send the warning reply.",
   enter:W=>W.after(1500,()=>{const t=W.phone.thread("grp");t.replies=[{t:"⚠️ Attention everyone: Kavita's account has been hacked! If anyone asks for money or a code in her name, don't give it. I've talked to her on the phone.",ev:"warn"},{t:"Kavita didi, I'll send it!",ev:"pay"}];
    W.phone.typeMsg("grp",{from:"Kavita Singh",fc:"#b45309",text:"Everyone please help 🙏 I'm in hospital, ₹20,000 right away to this UPI: "+UPI+" . I'll return it tomorrow."},2200);
    W.after(5200,()=>W.phone.addMsg("grp",{from:"Verma Aunty",fc:"#be185d",text:"Oh! Sending it now…"}))}),
   on:(t,d)=>t==="msg:reply"&&d.id==="grp"&&d.ev==="warn",
   done:W=>W.after(1400,()=>W.phone.addMsg("grp",{from:"Verma Aunty",fc:"#be185d",text:"Oh my! Good that you told us, I was just about to send it. 🙏"}))},
  {id:"help",obj:"Go to Kavita's house and help her get her account back",place:"neighbor",hint:"‘Kavita's house’ on the map (auto: T). Press E near Kavita.",on:t=>t==="kavHelp",
   done:W=>W.cine(W.npcShot("kavita","Account recovered","“Thank you Lakshmi! Now I'm setting a two-step PIN too.”"))},
  {id:"portal",copy:[["Whose account was hacked","Kavita Singh"],["Scammer's UPI ID",UPI]],form:{url:"portal",vals:{pCat:"2",pName:"Kavita Singh",pUpi:UPI,pDesc:"@sug"}},obj:"File a hacking complaint on the portal",hint:"Browser > ‘cyber crime complaint’ > portal. Category ‘Hacking / account hijack’. In the group message, tap the UPI ID to copy, then ‘Paste’.",on:t=>t==="web:portal"},
  {id:"settings",quick:{t:"Apply all the safety settings at once",fn:W=>W.applySet({twostep:true,linkout:true,email:true,secn:true,fp:true},"Two-step PIN, unknown device logged out, recovery email, security notifications, fingerprint lock")},obj:"A double lock on your account: 5 settings",hint:"Phone > Settings: Messaging app account, Linked devices, Privacy.",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"Go to the Cyber Cell and meet Inspector Meera",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch the leader of the OTP thief gang",place:"boss",hint:"The den with the red light on the map. Press E near the leader and give the right answers.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg),f=F();
  if(t==="kavok")f.kav=1;
  if(t==="msg:reply"&&d.id==="kav"){
   if(d.ev==="share"){f.hijacked=1;M("share","Sent the verification code (OTP)","An OTP for nobody, not even a friend. ‘A code went by mistake’ is the most common trick.",20);
    W.phone.thread("kav").replies=[];W.after(900,()=>W.phone.addMsg("kav",{text:"Thank you 😊"}))}
   if(d.ev==="callfirst"){W.good("Exactly right! Not by message: call first and confirm.",30);W.phone.thread("kav").replies=[];W.after(1100,()=>W.phone.addMsg("kav",{text:"Oh, don't call, just send the code! Quickly!! 😠"}))}}
  if(t==="msg:reply"&&d.id==="grp"){
   if(d.ev==="pay"){M("grppay","Agreed to send money in the group","When an account is hacked, money is asked for in that person's name. Call and confirm.",15);W.phone.thread("grp").replies=W.phone.thread("grp").replies.filter(r=>r.ev==="warn")}
   if(d.ev==="warn")W.good("A timely warning to the group: many people were saved.",30)}
  if(t==="bank:send")M("paid","Sent money to the scammer's UPI","Confirm on the phone first; if money has gone, call 1930 at once.",20);
  if(t==="call:say"&&d.ev==="vague")M("vague","Gave 1930 incomplete details","Keep the amount, time and receipt ready.",5)},

 talk(id,W){const st=W.step();
  if(id==="kavita"){
   if(st==="help")W.dialog("Kavita Singh","Lakshmi, everyone is asking me! How will I get my account back? What do I do first?",[
    {t:"Put your number in the app and re-verify; the SMS code will come to your own phone, and the scammer's session will be closed.",fn:()=>{W.good("The right order: first re-verify with your own number.",20);
     W.dialog("Kavita Singh","Done! The app opens again. What next?",[
      {t:"Now set a two-step PIN at once, check linked devices, and tell your family that yesterday's money messages were fake.",fn:()=>{W.dialogClose();CJ.emit("kavHelp",{})}},
      {t:"That's it, nothing more to do now.",fn:()=>{W.mistake("noPin","Didn't lock it after recovery","Without a two-step PIN the scammer can play the same trick again.",5);W.dialog("Kavita Singh","But what if the scammer tries again?",[{t:"Right! Set a two-step PIN, check linked devices and tell your family.",fn:()=>{W.dialogClose();CJ.emit("kavHelp",{})}}])}}])}},
    {t:"Get a new number, leave the old one.",fn:()=>{W.mistake("newsim","Advised changing the number","Leaving the number leaves the account with the scammer. Re-verify with your own number.",10);W.dialog("Kavita Singh","But then my account will stay with him, won't it?",[{t:"Right! Put in your own number and re-verify, then set a two-step PIN.",fn:()=>{W.dialogClose();CJ.emit("kavHelp",{})}}])}}]);
   else W.dialog("Kavita Singh",["land","otp","recover","callk","group"].includes(st)?"Oh Lakshmi! How are you? (Kavita doesn't know yet that her account has been taken)":"Now I've set a two-step PIN too. An OTP for nobody!",null)}
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Lakshmi ji, from the UPI ID in your complaint that account was frozen, and its trail led to an ‘OTP thief’ gang that took one account after another. There's a raid tonight.",[{t:"I'll come too.",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello. First file a complaint on the portal, then come.",null)}},

 quiz:[
  ["A friend messages: ‘A code went to your number by mistake, send it to me’. What do you do?",["Send it at once","Don't send the code; call your friend first and ask","Post it in the group","Send a changed code"],1,"Such a code is the key that opens your account. Your friend's account is probably already hacked."],
  ["Who do you share a six-digit verification code with?",["A friend","Family","Bank staff","Nobody"],3,"An OTP: never, with nobody."],
  ["If your account is taken, what first?",["Get a new number","Re-verify in the app with your own number","Format the phone","Wait"],1,"The SMS code comes to your own phone; the moment you re-verify, the scammer is out."],
  ["What is the benefit of a two-step verification PIN?",["It saves battery","Even if someone gets the OTP, the account won't open without the PIN","The internet gets faster","Nothing"],1,"It is a second lock."],
  ["If money is asked for in a group in an acquaintance's name?",["Send it at once","Call them to confirm and warn the group","Stay quiet","Send half the money"],1,"A hacked account is first used to ask relatives and groups for money."],
  ["If an unknown computer shows up in ‘Linked devices’?",["Ignore it","Log out of that device at once","Switch off the phone","Delete the app"],1,"An unknown linked device can read all your chats."]],
 loot:[
  ["Clue 1","OTP = key","A verification code is the key to your account; for nobody, not even a friend."],
  ["Clue 2","Call first","If a strange request comes in an acquaintance's name, confirm by phone, not by message."],
  ["Clue 3","Re-verify","If your account is taken, log in again with your own number; the scammer will be thrown out."],
  ["Clue 4","Warn the group","Hacked accounts are used to ask groups for money; tell everyone at once."],
  ["Clue 5","Two-step PIN","With a PIN, the account won't open even if someone gets the OTP."],
  ["Clue 6","Linked devices","Check linked devices from time to time and log out of unknown ones."]],
 recap:["The ‘a code went by mistake’ request is the most common hijack trick.","Don't share an OTP or verification code with anyone.","If a strange request comes in an acquaintance's name, call them to confirm.","If your account is taken, re-verify with your own number and tell your family/group.","Complain on cybercrime.gov.in; if money has gone, call 1930.","Keep a two-step PIN, a recovery email and an app lock, and check linked devices."]
};
CJ.case6Flags={};
})();
