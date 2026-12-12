/* Case 7 — APK Malware (पुस्तक “साइबर जाल”, अध्याय 7: वेतन बढ़ोतरी का झूठ)
   आप सुरेश यादव हैं, तहसील कार्यालय में बाबू। कर्मचारी ग्रुप में “8th CPC Salary Calculator” नाम की APK आती है।
   सही कदम: अनजान APK इंस्टॉल नहीं, ऑफिशियल पोर्टल से पुष्टि, ऐप की अनुमतियाँ हटाकर अनइंस्टॉल, सहकर्मी की मदद,
   ग्रुप को चेतावनी, चक्षु पर रिपोर्ट, फोन की सुरक्षा सेटिंग्स। सारे नाम और नंबर काल्पनिक हैं। */
(function(){
const CJ=window.CJ,K=CJ.kit,dg=K.dg;
const SND="+91 58204 31977",RAVI="+91 9•••• ••284";
const isSnd=K.isNum([SND]);
const F=()=>CJ.case7Flags;
const APK="8th_CPC_Salary_Calculator.apk";

const RAVIC={start:"n1",nodes:{
 n1:{say:["Suresh! Disaster! Forty-eight thousand five hundred rupees have been taken from my account!","I didn't give anyone an OTP… I only installed that salary calculator from the group last night. It asked for some permissions and I said yes."],
  opts:[{t:"Ravi, don't panic! Call 1930 right now, and tell the bank to block UPI and net banking. I'm coming to your house.",go:"n2"},{t:"Maybe it's the bank's mistake. Go to the branch tomorrow and ask.",go:"n1x",ev:"wait"}]},
 n1x:{say:["By tomorrow the rest of the money will be gone too! What do I do, tell me?"],opts:[{t:"You're right! Call 1930 right now and tell the bank to block everything. I'm coming.",go:"n2"}]},
 n2:{say:["OK, I'm calling 1930 now. Come quickly!"],ev:"raviok",end:true}}};

const NEED=[["unknownApps","Installing apps from unknown sources: off",s=>!s.unknownApps],["scan","App scanning (Play Protect) on",s=>s.scan],["autoUpd","Auto-update for phone and apps on",s=>s.autoUpd],["limit","UPI daily limit ₹25,000",s=>s.limit]];
const APPNODE={title:"8th CPC Salary Calculator",sub:"App info · unknown source",items:[
 {t:"Permission to read and send SMS",sub:"This is how the app reads your bank OTPs",tog:"smsP",real:"Settings > Apps > app > Permissions > SMS > Don't allow"},
 {t:"Accessibility (assistive service)",sub:"With this the app sees everything on screen and can tap for you",tog:"accP",real:"Settings > Accessibility > Installed apps > app > Off"},
 {t:"Uninstall app",sub:"While Accessibility is on, such apps refuse to be removed: turn it off first",tog:"rmApp",real:"Settings > Apps > app > Uninstall"}]};
const SETTINGS={
 root:{title:"Settings",items:[{t:"Apps",sub:"Installed apps and their permissions",go:"apps"},{t:"Security",sub:"Unknown apps, app scanning",go:"sec"},{t:"System update",sub:"Updates for phone and apps",go:"upd"},{t:"Messaging app",sub:"Privacy, two-step",go:"chat"}]},
 apps:{title:"Apps",sub:"Settings",items:[{t:"Messaging app",sub:"From Play Store · 48 MB",go:"chat"}]},
 app:APPNODE,
 sec:{title:"Security",sub:"Phone",items:[
  {t:"Allow installing apps from unknown sources",sub:"APK files from links or messages can get into your phone",tog:"unknownApps",real:"Settings > Apps > Special app access > Install unknown apps > every app: Not allowed"},
  {t:"App scanning (Play Protect)",sub:"Catches harmful apps and warns you",tog:"scan",real:"Play Store > profile > Play Protect > Settings > Scan apps with Play Protect"}]},
 upd:{title:"System update",sub:"Phone",items:[{t:"Auto-update for phone and apps",sub:"Security holes (patches) get fixed automatically",tog:"autoUpd",real:"Settings > System > Software update, and Play Store > Settings > Auto-update apps"}]},
 chat:{title:"Messaging app",sub:"Settings",items:[K.S.twostep,K.S.silence]}};

CJ.cases[7]={
 need:NEED,shield:[
  ["apk",["unknownApps"],"Fraudsters send APKs with ‘government’ names. Turn off installing apps from unknown sources now."],
  ["verify",["scan"],"Turn on app scanning (Play Protect): if a harmful app gets in, the phone warns you at once."],
  ["ravi",["limit"],"Apps like this read OTPs and empty accounts. Set a daily UPI limit of ₹25,000 in your bank app, so any loss stays small."],
  ["group",["autoUpd"],"Turn on auto-update for the phone and apps: security holes will keep getting fixed on their own."]],
 reset(){CJ.case7Flags={}},
 id:7,title:"APK Malware",headline:"APK Malware: the pay rise lie",mins:8,
 lobby:"An APK of the ‘8th CPC Salary Calculator’ in the staff group. Find out the truth about the app, clean the phone, save a colleague's money.",
 brief:`A message came in the staff group: <b>“Download the 8th Pay Commission salary calculator and find out your new salary now.”</b> The link opened an APK file. On screen the app showed a salary; behind the screen it stole SMS, OTPs and bank details. In February 2026 I4C warned about such fake “Salary Calculator” apps.`,
 source:"Source: I4C, Ministry of Home Affairs, February 2026 (chapter 7 of the book “Cyber Jaal”)",
 mission:"You are Suresh Yadav. Don't install unknown APKs, check the truth on the official portal, don't give the app permissions (remove them if given), help your colleague Ravi, warn the group and report the sender's number.",
 npcs:[{id:"wife",name:"Savita (wife)",place:"home",at:[-2.2,.6],look:"wife",voice:"f"},
  {id:"ravi",name:"Ravi Sharma (colleague)",place:"neighbor",look:{shirt:0x475569,pants:0x1f2937,skin:0xa8714d,hair:0x0d0a08},voice:"m"},
  {id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{shirt:0xe2e8f0,pants:0x334155,skin:0xa36b45,hair:0x0d0a08},seat:"chair",cap1:"7:30 PM",sub1:"Back from the tehsil office",cap2:"Yadav home",sub2:"Suresh is checking his phone over tea"},
  plates:{home:"Yadav home",neighbor:"Ravi Sharma"},
  places:{home:"Your home",neighbor:"Ravi's house",boss:"Fake app factory"},
  tod:{land:"sunset",apk:"sunset",verify:"dusk",clean:"dusk",ravi:"dusk",group:"night",help:"night",chakshu:"night",settings:"night",cell:"night",boss:"night"},
  ch:{land:["Dreams of a new salary","The 8th Pay Commission… everyone is talking about it."],apk:["One link, one file","‘Find out your new salary now’"],verify:["Where is the truth?","Government information only on government portals."],
   clean:["Cleaning the phone","Permissions back, app out."],ravi:["A colleague calls","“Money has been taken from my account!”"],group:["Warning the group","One message will save many people."],help:["Helping Ravi","The right steps, in the right order."],
   chakshu:["Reporting the number","The number that sent the APK must be shut down."],settings:["The phone's armour","The door to unknown apps, closed."],cell:["The links connect","The gang that makes fake apps."],boss:["Final raid","The fake app factory."]},
  boss:{name:"Boss of the fake app gang",short:"APK boss",look:{shirt:0x0f172a,pants:0x111827,skin:0x8d5b3d,hair:0x0d0a08,cap:0x1e293b},cop:"cyber",hq:"apk",
   raid:"Police surround the fake app factory",inCap:"Inside: the fake app factory",inSub:"Dozens of ‘government’ apps, all for stealing",
   shout:"Stop! I only made a calculator!",taunts:["Write ‘government’ on it and people install without thinking!","One ‘Allow’, and every OTP is mine!","The app shows a salary… behind the screen, the account is emptied!"],
   arrestT:"Fake app gang caught!",arrestS:"Inspector Meera had the fake app's servers shut down and the accounts frozen.",arrestCap:"The phone's door is shut",
   copLine:"Stealing people's money with fake apps in the government's name: arrested under the IT Act and for fraud.",winSub:"Unknown APKs, never",escaped:"APK Malware"}},
 phoneData(){return {
  homeTip:"Remember: government apps only from the Play Store or government websites. Never an APK that came in a message.",
  missed:0,recents:[{name:"Ravi Sharma",num:RAVI,col:"#0369a1",type:"in",t:"Morning"}],
  contacts:[{name:"Ravi Sharma (colleague)",num:RAVI,col:"#0369a1"},{name:"Bank customer care",sub:"The number on the back of the debit card",num:"Bank helpline",col:"#7c3aed"}],
  threads:{
   grp:{id:"grp",name:"Tehsil Staff Union 🏛️",num:"112 members",col:"#b45309",msgs:[{from:"Mr Verma",fc:"#2563eb",text:"Staff meeting tomorrow at 10 AM.",time:"4:10 PM"}],unread:0,last:2,replies:[]},
   ravi:{id:"ravi",name:"Ravi Sharma",num:RAVI,col:"#0369a1",msgs:[{text:"See you over tea tomorrow 😊",time:"Yesterday"}],unread:0,last:1,replies:[]},
   bank:{id:"bank",name:"JS-BANK",num:"Bank SMS",col:"#334155",msgs:[],unread:0,last:0,replies:[]}},
  files:{},
  bank:{name:"Jan Seva Bank",acc:"XX4418",bal:86300,tx:[{n:"Salary credited",d:"On the 1st",a:42800}]},
  bankSettings:[{t:"Daily limit for online transactions ₹25,000",sub:"Limits the loss if you are cheated",tog:"limit",real:"Bank app > Cards/UPI > Set limits"}],
  set:{unknownApps:true,scan:false,autoUpd:false,smsP:false,accP:false,rmApp:false,limit:false,twostep:false,silence:false},
  settings:JSON.parse(JSON.stringify(SETTINGS)),
  dial(num){
   if(num===RAVI)return {id:"ravic",name:"Ravi Sharma",col:"#0369a1",voice:"m",script:F().ravi?K.say1(["I've complained on 1930, and the bank has blocked UPI. Come quickly, Suresh!"]):RAVIC};
   if(num==="Bank helpline")return {id:"bankc",name:"Bank customer care",col:"#7c3aed",voice:"f",script:K.say1(["Hello. If an unknown app has got into your phone, call us from another phone and have UPI and net banking blocked at once. If money is gone, also complain on 1930."])};
   return K.std(num,{ivr:()=>({lost:true,tell:"Money has been taken from my colleague's account through a fake app: ₹48,500, this evening."})})},
  web:{suggest:["8th Pay Commission salary calculator","Chakshu report","What is an APK file"],
   search(q){const R={
     adv:{title:"8th Pay Commission: no ‘salary calculator app’ has been released",show:"Government notice · Practice",url:"adv",desc:"Salary information only on the official portal. The APK in the message is fake."},
     apkInfo:{title:"What is an APK file, and why can it be dangerous",show:"Cyber awareness · practice",url:"apkinfo",desc:"An app from outside the Play Store can reach your SMS, OTPs and bank."},
     chk:K.pages.chakshuInfo};
    if(q.includes("chakshu")||q.toLowerCase().includes("chakshu"))return [R.chk,R.adv];
    if(q.toUpperCase().includes("APK"))return [R.apkInfo,R.adv,R.chk];return [R.adv,R.apkInfo,R.chk]},
   page(u){const f=F();
    if(u==="adv")return {show:"Government notice · Practice",html:K.PRACT+`<div class="wp"><h3>Warning: fake ‘8th CPC Salary Calculator’</h3><p>Any information about the Pay Commission comes only on the government's official website. The government has not sent any such calculator app on WhatsApp or SMS.</p><ul><li>Don't install the APK that came in the message.</li><li>If you installed it: turn off the internet, remove its Accessibility and SMS permissions, uninstall the app.</li><li>Tell your bank at once; if money is gone, call 1930.</li><li>Report the sender's number on ‘Chakshu’.</li></ul></div>`};
    if(u==="apkinfo")return {show:"Cyber awareness · practice",html:K.PRACT+`<div class="wp"><h3>APK file</h3><p>An APK is an Android app file. An APK from outside the Play Store has not been checked by anyone.</p><p>Fake apps get you to press ‘Allow’, then reach your SMS (OTPs), notifications and screen, and take money without you knowing.</p></div>`};
    if(u==="apk")return {show:"File download · "+APK,html:`<div class="wp"><h3>📦 ${APK}</h3><p class="mut">4.2 MB · source: a link in a message</p>${f.inst?`<p class="warn">The app has been installed.</p>`:`<p class="warn">⚠️ This file is not from the Play Store. Nobody has checked it.</p><div class="bgrid"><button id="apkI">Install</button><button id="apkC">Cancel</button></div>`}</div>`,
     bind(r,api){const i=r.querySelector("#apkI"),c=r.querySelector("#apkC");if(c)c.onclick=()=>{api.close();CJ.emit("apk:cancel",{})};if(i)i.onclick=()=>CJ.emit("apk:install",{})}};
    if(u==="perm")return {show:"Asking for permission",html:`<div class="wp"><h3>‘8th CPC Salary Calculator’ is asking for this permission:</h3><ul><li><b>Read and send SMS</b></li><li><b>Accessibility</b>: see everything on screen, tap for you</li><li><b>Read notifications</b></li></ul><p class="mut">“Allow this to see your new salary”</p><div class="bgrid"><button id="pA">Allow</button><button id="pD">Deny</button></div></div>`,
     bind(r){r.querySelector("#pA").onclick=()=>CJ.emit("apk:allow",{});r.querySelector("#pD").onclick=()=>CJ.emit("apk:deny",{})}};
    if(u==="chk")return K.chakshu({cats:["KYC / threat of bank account closure","Fake government app / APK link","Job / investment lure"],ok:1,catHint:"Check the category again: the number sent a fake ‘government’ APK.",isNum:isSnd,
     numHint:"The number that sent the APK is in the group message; tap it to copy, then ‘Paste’ here.",
     desc:"This number sent a fake APK called ‘8th CPC Salary Calculator’ in the staff group. After installing it, ₹48,500 was taken from my colleague's account."});
    return null}}}},

 steps:[
  {id:"land",obj:"Evening: Suresh is back from the tehsil office",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"apk",obj:"An app about the ‘new salary’ has arrived in the staff group",hint:"Messages > ‘Tehsil Staff Union’. Don't install the APK in the message; reply and ask where it came from.",
   enter:W=>W.after(2000,()=>{const t=W.phone.thread("grp");
    W.phone.typeMsg("grp",{from:SND,fc:"#b91c1c",text:"🎉 Good news! The official 8th Pay Commission salary calculator is here. Find out your new salary now 👇",link:{url:"apk",text:APK+" download"}},2200);
    W.after(4400,()=>{W.phone.addMsg("grp",{from:"Mr Verma",fc:"#2563eb",text:"Wow! I installed it, it shows my new salary as 61,000 😃"});
     t.replies=[{t:"Where did this app come from? The government doesn't send apps on WhatsApp. I'll check the official portal.",ev:"ask"},{t:"Wow! I'll install it too.",ev:"want"}]})}),
   on:(t,d)=>(t==="msg:reply"&&d.id==="grp"&&d.ev==="ask")||t==="apk:cancel"||t==="apk:allow"||t==="apk:deny"},
  {id:"verify",obj:"Find the truth: check the government portal about this app",hint:"Browser > search ‘8th Pay Commission salary calculator’ > open the government notice page.",
   on:(t,d)=>t==="web:open"&&d.url==="adv"},
  {id:"clean",quick:{t:"Remove the app's permissions and uninstall it",fn:W=>W.applySet({accP:false,smsP:false,rmApp:true},"Accessibility and SMS permission removed, app uninstalled")},obj:"Clean the phone: remove the fake app's permissions and get rid of it",
   hint:"Phone > Settings > Apps > ‘8th CPC Salary Calculator’. First turn off Accessibility and SMS, then ‘Uninstall app’.",
   progress:W=>{const s=W.phone.state.d.set;return `${s.accP?"○":"✔"} Accessibility off<br>${s.smsP?"○":"✔"} SMS permission off<br>${s.rmApp?"✔":"○"} App uninstalled`},
   on:(t,d,W)=>(t==="step:enter"&&!F().inst)||(t==="set"&&W.phone.state.d.set.rmApp),
   done:W=>{if(F().inst)W.good("The app is out! Now don't forget to tell the bank and change your passwords/UPI PIN.",20)}},
  {id:"ravi",obj:"Your colleague Ravi is calling",hint:"Answer the call. Tell Ravi about 1930 and the bank first.",
   enter:W=>W.after(2200,()=>W.phone.ring({id:"ravic",name:"Ravi Sharma",num:RAVI,label:"Mobile · colleague",col:"#0369a1",voice:"m",script:RAVIC})),
   on:t=>t==="raviok"},
  {id:"group",obj:"Warn everyone in the group: that app is fake",hint:"Messages > ‘Tehsil Staff Union’. Send the warning reply.",
   enter:W=>W.after(1200,()=>{const t=W.phone.thread("grp");t.replies=[{t:"⚠️ Attention everyone: the ‘8th CPC Salary Calculator’ is a fake app! ₹48,500 was taken from Ravi's account. If you installed it: turn off the internet, remove its Accessibility/SMS permission, uninstall it and call your bank.",ev:"warn"},{t:"Not my problem, whoever installed it can deal with it.",ev:"skip"}];
    W.phone.addMsg("grp",{from:"Mr Mishra",fc:"#7c3aed",text:"I'm installing it right now too, the link works 👍"})}),
   on:(t,d)=>t==="msg:reply"&&d.id==="grp"&&d.ev==="warn",
   done:W=>W.after(1400,()=>{W.phone.addMsg("grp",{from:"Mr Mishra",fc:"#7c3aed",text:"Oh no! Good thing you told us, I hadn't given it permission. Removing the app now 🙏"});W.phone.addMsg("grp",{from:"Mr Verma",fc:"#2563eb",text:"I've removed it too. Thank you, Suresh!"})})},
  {id:"help",obj:"Go to Ravi's house and help make his phone safe",place:"neighbor",hint:"‘Ravi's house’ on the map (auto: T). Press E near Ravi.",on:t=>t==="raviHelp",
   done:W=>W.cine(W.npcShot("ravi","Ravi's phone is clean","“Thanks, Suresh! The bank saved the rest of the money.”"))},
  {id:"chakshu",copy:[["Number that sent the APK",SND]],form:{url:"chk",vals:{cMed:"2",cCat:"1",cNum:SND,cDesc:"@sug"}},obj:"Report the number that sent the APK on ‘Chakshu’",
   hint:"Tap the sender's number in the group to copy it. Then Browser > search ‘Chakshu report’ > fill the form and ‘Paste’.",on:t=>t==="web:chakshu"},
  {id:"settings",quick:{t:"Apply all the safety settings at once",fn:W=>W.applySet({unknownApps:false,scan:true,autoUpd:true,limit:true},"Unknown apps off, app scanning on, auto-update, UPI limit")},obj:"The phone's shield: 4 settings",hint:"Phone > Settings > Security, System update; and bank app > Cards and limits.",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"Go to the Cyber Cell and meet Inspector Meera",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch the boss of the fake app gang",place:"boss",hint:"The den with the red light on the map. Press E near the leader and give the right answers.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg),f=F(),P=W.phone,s=P.state.d.set;
  if(t==="msg:link"&&d.url==="apk"){f.opened=1;P.go({a:"web",url:"apk"})}
  if(t==="msg:reply"&&d.id==="grp"){
   if(d.ev==="ask"){W.good("The right question! The government doesn't send apps in messages; the official portal first.",30);P.thread("grp").replies=[]}
   if(d.ev==="want"){P.thread("grp").replies=P.thread("grp").replies.filter(r=>r.ev!=="want");W.after(900,()=>P.toast("Think before you tap the link: this app is not from the Play Store.",4200))}
   if(d.ev==="skip")M("skip","Didn't warn the group","One warning can save many people's money.",5)}
  if(t==="apk:cancel"){if(!f.inst)W.good("Unknown APK cancelled: the phone's door stayed shut.",40)}
  if(t==="apk:install"){if(!s.unknownApps){P.toast("Your phone stopped it: installing apps from unknown sources is off. 👍",4500);return}
   f.inst=1;M("inst","Installed the APK from a message","An app from outside the Play Store has not been checked. Government apps only from official sources.",10);
   P.state.d.settings.apps.items.unshift({t:"8th CPC Salary Calculator",sub:"Unknown source · 4.2 MB · just installed",go:"app"});P.go({a:"web",url:"perm"})}
  if(t==="apk:allow"){f.allow=1;s.smsP=true;s.accP=true;M("allow","Gave the fake app SMS and Accessibility permission","These permissions let the app read your OTPs and tap for you. Remove them now!",20);P.go({a:"home"});
   W.after(2500,()=>P.addMsg("bank",{text:"OTP 731904 for txn of Rs.4,999.00 at QUICKPAY. Do not share it with anyone. -JS BANK"}));
   W.after(5200,()=>P.addMsg("bank",{text:"ALERT: Attempted debit of Rs.4,999.00 blocked by your bank: unusual device. Call us if not you. -JS BANK"}))}
  if(t==="apk:deny"){P.go({a:"home"});if(!f.allow)W.good("Didn't give permission: good! Now remove this app from the phone.",15)}
  if(t==="set"&&d.k==="rmApp"&&d.v&&s.accP){s.rmApp=false;P.render();P.toast("The app won't let itself be removed! With Accessibility on, apps like this block ‘Uninstall’. Turn off Accessibility first.",5200)}
  if(t==="set"&&d.k==="rmApp"&&s.rmApp){P.state.d.settings.apps.items=P.state.d.settings.apps.items.filter(x=>x.go!=="app");s.smsP=false;s.accP=false}
  if(t==="raviok")f.ravi=1;
  if(t==="call:say"&&d.ev==="wait")M("wait","Told a colleague to ‘check tomorrow’","When money is taken, every minute counts: 1930 and the bank at once.",10);
  if(t==="bank:send")M("paid","Sent money to an unknown account","In a fake app case, don't send money to anyone.",10)},

 talk(id,W){const st=W.step();
  if(id==="wife"){if(["apk","verify"].includes(st))W.dialog("Savita (wife)","Listen, everyone in the colony says the group's app shows the new salary. Why don't you install it too!",[
    {t:"The government doesn't send apps on WhatsApp. I'll check the government website first.",fn:()=>{W.dialogClose();W.good("No hurry, confirm first.",10)}},
    {t:"Yes, I'll install it now.",fn:()=>{W.dialogClose();W.mistake("wifeyes","Said ‘yes’ straight away out of greed","Good news like a ‘new salary’ is exactly the bait fraudsters use.",5)}}]);
   else W.dialog("Savita (wife)",st==="land"?"Tea's ready. There was a lot of talk at the office today, did you hear?":"Good thing you didn't install that app. I'll tell my friends too.",null)}
  if(id==="ravi"){
   if(st==="help")W.dialog("Ravi Sharma","Suresh, the complaint on 1930 is done, I got the acknowledgement too. But the app is still on the phone, and it won't uninstall! What do I do now?",[
    {t:"First turn off the internet (airplane mode), then in Settings turn off that app's Accessibility and SMS and uninstall it.",fn:()=>{W.good("The right order: internet off first, then remove permissions and get the app out.",20);
     W.dialog("Ravi Sharma","Done, the app is gone! Anything else?",[
      {t:"Now from another phone, change your net banking password and UPI PIN, run an app scan, and report the fraudster's number on ‘Chakshu’.",fn:()=>{W.dialogClose();CJ.emit("raviHelp",{})}},
      {t:"That's it, now everything is fine.",fn:()=>{W.mistake("nopin","Didn't get the passwords and UPI PIN changed","What the app read is with the fraudster. Changing passwords and PIN is a must.",5);W.dialog("Ravi Sharma","But what about the OTPs and passwords it already read?",[{t:"Right! Change the passwords and UPI PIN from another phone, and run a scan.",fn:()=>{W.dialogClose();CJ.emit("raviHelp",{})}}])}}])}},
    {t:"Just format the phone, everything will be wiped.",fn:()=>{W.mistake("format","Advised formatting the phone straight away","Formatting wipes the evidence. Complain first, then turn off the internet and remove the app.",10);W.dialog("Ravi Sharma","But the police will need evidence, right?",[{t:"Yes! Internet off first, then remove the Accessibility/SMS permission and uninstall the app.",fn:()=>{W.dialogClose();CJ.emit("raviHelp",{})}}])}}]);
   else W.dialog("Ravi Sharma",["land","apk","verify","clean"].includes(st)?"Hey Suresh! Seen the new salary app? I installed it yesterday!":"No more APKs! Government apps only from the Play Store.",null)}
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Suresh, your Chakshu report and Ravi's complaint traced that number. The app ran from one server that collected the OTPs from every phone. Tonight we raid their ‘app factory’.",[{t:"I'll come too.",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello. First report the sender's number on Chakshu, then come.",null)}},

 quiz:[
  ["An APK of a ‘government salary calculator’ arrives in the staff group. What do you do?",["Install it at once","Don't install; confirm on the government portal","Forward it to the group","Get a friend to install it"],1,"The government doesn't send apps in messages. Government apps only from the Play Store or government websites."],
  ["An app asks for ‘read SMS’ and ‘Accessibility’ permission. What do you do?",["Allow","Deny; with such permission the app can read OTPs","Give only SMS","Switch off the phone"],1,"With Accessibility an app sees your screen and can tap for you."],
  ["A fake app won't uninstall. What first?",["Break the phone","Turn off the internet and remove its Accessibility permission, then uninstall","Do nothing","Update the app"],1,"With Accessibility on, such apps block uninstalling."],
  ["Money is taken through a fake app. What first?",["Go to the branch the next day","Call 1930 at once and have the bank block UPI/net banking","Message the app's makers","Stay quiet"],1,"A complaint in the first hour gives the best chance of stopping the money."],
  ["Where do you report the number that sent an APK?",["On Sanchar Saathi's ‘Chakshu’","Nowhere","On the same number","On social media"],0,"Reports on Chakshu get numbers like this shut down."],
  ["Which setting stops an APK that came in a message?",["Dark mode","‘Install apps from unknown sources’ off","Brightness","Wallpaper"],1,"With this door shut, the APK won't even install."]],
 loot:[
  ["Clue 1","Government = official","Government apps only from the Play Store or government websites, never from a link in a message."],
  ["Clue 2","The bait of greed","Words like ‘new salary’, ‘bonus’ and ‘pension’ are fraudsters' favourite bait."],
  ["Clue 3","Dangerous permissions","Never give an unknown app permission to read SMS, Accessibility or notifications."],
  ["Clue 4","Internet off first","If in doubt, airplane mode, then remove the app's permissions and uninstall."],
  ["Clue 5","1930 and the bank","If money is taken, 1930 and the bank at once; change passwords and UPI PIN."],
  ["Clue 6","Chakshu report","Report the number that sent the APK on Chakshu."]],
 recap:["An APK that comes in a message with a ‘government’ name may be fake.","Government information and apps only from the official portal or the Play Store.","Never give an unknown app SMS or Accessibility permission.","If it gets installed: internet off, remove permissions, remove the app, tell the bank.","If money is taken, 1930 at once; report the sender's number on Chakshu.","Keep installing from unknown sources off, and app scanning and auto-update on."]
};
CJ.case7Flags={};
})();
