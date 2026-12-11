/* Case 1 — Digital Arrest स्कैम (पुस्तक “साइबर जाल”, अध्याय 1)
   हर चरण एक असली गतिविधि है: कॉल, चैट, FIR जाँच, ब्लॉक/रिपोर्ट, सत्यापन, वीडियो कॉल,
   परिवार, चक्षु रिपोर्ट, 1930 (गोल्डन ऑवर), पोर्टल शिकायत, फोन सेटिंग्स, साइबर सेल, रेड। */
(function(){
const CJ=window.CJ=window.CJ||{};CJ.cases=CJ.cases||{};
const dg=s=>CJ.digits(s);
// Fictional numbers only: Indian "5xxxx" mobiles do not exist; +44 7700 900xxx is reserved for fiction.
const SCAM1="+91 50461 84721",SCAM2="+44 7700 900471",SCAM3="+44 7700 900472",AD="+91 50461 99001";
const SCAM_ACC="50200071239123",UTR="412369875012",ACK="31930261209";
const isScamNum=s=>[SCAM1,SCAM2,SCAM3,AD].some(n=>dg(n)===dg(s)||dg(s).endsWith(dg(n).slice(-10)));

const CALL1={start:"n1",nodes:{
 n1:{say:["Hello, am I speaking with Mr Ramesh Kumar?"],opts:[{t:"Yes, go ahead.",go:"n2"},{t:"Who is speaking?",go:"n2"}]},
 n2:{say:["This is Inspector Rathod from Mumbai Police Headquarters.","A bank account linked to your Aadhaar has been used for terror funding and money laundering.","An arrest warrant has already been issued in your name."],
  opts:[{t:"Sir, I haven't done anything! Tell me what to do, I'll cooperate fully.",go:"n3",ev:"panic"},{t:"Tell me your name, badge number and police station. I'll come to the station myself.",go:"n4",ev:"verify"},{t:"Here is my Aadhaar number, check it yourself.",go:"n5",ev:"aadhaar"}]},
 n3:{say:["Good that you are cooperating. This is a matter of national security.","Don't tell anyone about this call, not even your family. Otherwise you will be arrested at once.","We are sending you the FIR. Don't cut the call."],opts:[{t:"(Stay on the call out of fear)",go:"n6",ev:"stay"}]},
 n4:{say:["(Angrily) You will question the police? No need to come to the station, this is an online investigation.","If you cut the call, a team will reach your house within two hours."],opts:[{t:"All right sir, I'm on the line.",go:"n6",ev:"stay"}]},
 n5:{say:["(Sound of typing) …Yes, your Aadhaar is linked to this very case.","Now tell me your bank account number and the balance in it."],opts:[{t:"I'll tell you my account number and balance…",go:"n6",ev:"bank"}]},
 n6:{say:["Fine. A copy of the FIR is being sent. Our senior officer will video call you."],end:true}}};
const VIDEO={start:"n1",nodes:{
 n1:{say:["I am IPS R. K. Singh from the CBI. You are under digital arrest right now.","Keep the camera on. Don't leave this room. Don't talk to anyone.","Until the investigation is over, you must report on video every hour."],
  opts:[{t:"Yes sir, I'm sitting in front of the camera.",go:"n2",ev:"obey"},{t:"Sir, first show me your ID card.",go:"n3",ev:"idcard"}]},
 n2:{say:["Well done. Now share your screen so that we can check your bank account."],opts:[{t:"I'll share my screen.",go:"n4",ev:"vshare"}]},
 n3:{say:["(Holds a shiny ID card up to the camera) Look at this. Satisfied? Now share your screen."],opts:[{t:"I'll share my screen.",go:"n4",ev:"vshare"}]},
 n4:{say:["(Your bank app and OTPs are showing on your screen…) Excellent. We are sending the details of the ‘safe account’."],end:true}}};
const C112={start:"n1",nodes:{
 n1:{say:["112 Emergency Service. Tell us, how can we help you?"],opts:[{t:"I got a call in the name of Mumbai Police, they say I am under digital arrest. Is this true?",go:"n2"}]},
 n2:{say:["Not at all. There is no legal procedure called ‘digital arrest’.","The police never arrest anyone on a phone or video call, never send an FIR on WhatsApp, and never ask for money.","Don't send any money, cut the call. Report the suspected number, and if you like, come to the nearest police station."],ev:"verified",end:true}}};
const ADCALL={start:"n1",nodes:{n1:{say:["Cyber police helpline, go ahead."],opts:[{t:"I got a digital arrest call. Is it real?",go:"n2"}]},
 n2:{say:["Yes sir, your case is showing in our system.","To close the case you must send a ₹25,000 processing fee by UPI."],ev:"adscam",end:true}}};
const BACK={start:"n1",nodes:{n1:{say:["Yes, go ahead… oh, it's you! When are you sending the money? Time is short."],ev:"callback",end:true}}};
const FAMILY={start:"n1",nodes:{
 n1:{say:["Yes Papa, tell me. Why does your voice sound so scared?"],opts:[{t:"Beta, the police say I am under digital arrest. They told me not to tell anyone…",go:"n2"}]},
 n2:{say:["Papa! This is a complete scam. An uncle at my office was cheated of lakhs exactly like this.","Real police never say ‘don't tell anyone’. Cutting you off from everyone is their trick.","Don't send any money. Report that number on ‘Chakshu’. I'm sending you the full list in a message."],ev:"family",end:true}}};
const WIFE={start:"n1",nodes:{n1:{say:["Yes? Is everything all right?"],opts:[{t:"Listen, I'm getting threatening calls in the name of the police, they're asking for money.",go:"n2"}]},
 n2:{say:["Oh! That's the same scam they were showing on TV. Don't panic, don't send anything.","Don't stay alone, I'm coming home right now. Tell Anjali too."],ev:"family",end:true}}};
const BANKCARE={start:"n1",nodes:{n1:{say:["Welcome to bank customer care. To report fraud, speak to our officer.","If money has gone from your account, we can block the account or card at once. Also report it to 1930 right away."],end:true}}};
const SHARMA_CALL={start:"n1",nodes:{n1:{say:["Beta… (frightened voice) can you come to my house quickly? I've made a very big mistake…"],ev:"sharmaCall",end:true}}};
const IVR_INFO={start:"n1",nodes:{n1:{say:["Welcome to the National Cyber Crime Helpline 1930.","This helpline is for immediate help with online financial fraud, that is, when money has gone.","If no money has gone, report the suspected call or message on ‘Chakshu’ on the Sanchar Saathi portal."],end:true}}};
const IVR={start:"n1",nodes:{
 n1:{say:["Welcome to the National Cyber Crime Helpline 1930.","To report online financial fraud, press 1."],keypad:{instant:true,check:v=>v==="1"?"n2":"n1x"}},
 n1x:{say:["Wrong option. For financial fraud, press 1."],keypad:{instant:true,check:v=>v.endsWith("1")?"n2":"n1x"}},
 n2:{say:["Please wait, your call is being transferred to an officer…","Hello, this is the cyber helpline. Who was cheated and how much money was taken?"],
  opts:[{t:"My neighbour, Mr Vinod Sharma. ₹2,00,000 went by RTGS, about 20 minutes ago.",go:"n3"},{t:"I don't know how much… we'll check at the bank tomorrow.",go:"n2x",ev:"vague"}]},
 n2x:{say:["Every minute of delay lets the money move on to other accounts. Please look at the bank SMS now and give the correct details."],opts:[{t:"₹2,00,000 went by RTGS, about 20 minutes ago.",go:"n3"}]},
 n3:{say:["All right. Enter the UTR number of the transaction on the keypad and press #. It is in the bank's SMS."],keypad:{check:v=>v===UTR?"n4":"n3x"}},
 n3x:{say:["This UTR number does not match. Check the SMS again; you can also tap the number to copy it. Enter it again and press #."],keypad:{check:v=>v===UTR?"n4":"n3x"}},
 n4:{say:["Thank you. We have asked the bank to hold this amount.","Your acknowledgement number is being sent by SMS: 3 1 9 3 0 2 6 1 2 0 9.","Within 24 hours, file the full complaint on the cyber crime portal with this acknowledgement number."],ev:"ack",end:true}}};

const SETTINGS={
 root:{title:"Settings",items:[{t:"Messaging app",sub:"Privacy, account, two-step",go:"chat"},{t:"Calls and spam",sub:"Caller ID, spam protection",go:"calls"},{t:"Security and privacy",sub:"App installs, app scan",go:"sec"},{t:"About phone",sub:"Software update",go:"about"}]},
 chat:{title:"Messaging app",sub:"Settings",items:[{t:"Privacy",sub:"Profile photo, calls, groups",go:"chatPriv"},{t:"Account",sub:"Two-step verification",go:"chatAcc"}]},
 chatPriv:{title:"Privacy",sub:"Messaging app",items:[{t:"Who can see my profile photo",radio:"dp",opts:["Everyone","My contacts","Nobody"],desc:"Scammers use your photo to make fake profiles and learn who you are.",real:"WhatsApp > Settings > Privacy > Profile photo > My contacts"},
  {t:"Calls",sub:"Unknown callers",go:"chatCalls"},{t:"Who can add me to groups",radio:"groups",opts:["Everyone","My contacts"],desc:"Strangers add you to scam ‘investment’ groups.",real:"WhatsApp > Settings > Privacy > Groups > My contacts"}]},
 chatCalls:{title:"Calls",sub:"Privacy",items:[{t:"Silence unknown callers",sub:"Calls from unknown numbers won't ring; they only show in the call list",tog:"silence",real:"WhatsApp > Settings > Privacy > Calls > Silence unknown callers"}]},
 chatAcc:{title:"Account",sub:"Messaging app",items:[{t:"Two-step verification",sub:"So nobody can run your account on another phone",pin:"twostep",real:"WhatsApp > Settings > Account > Two-step verification"}]},
 calls:{title:"Calls and spam",sub:"Phone app",items:[{t:"Caller ID and spam protection",sub:"Show a warning on suspected/spam calls",tog:"spam",real:"Phone app > ⋮ > Settings > Caller ID & spam"}]},
 sec:{title:"Security and privacy",sub:"Phone",items:[{t:"Allow installing apps from unknown sources",sub:"APK files that come by link can hack your phone",tog:"unknownApps",real:"Settings > Apps > Special app access > Install unknown apps (off for all)"},{t:"Scan apps for threats",sub:"Checks for harmful apps",tog:"scan",real:"Play Store > Profile > Play Protect > Scan apps with Play Protect"}]},
 about:{title:"About phone",sub:"Settings",items:[{t:"Install system updates automatically",sub:"You get security patches on time",tog:"autoupd",real:"Settings > System > Software update"}]}
};
const NEED=[["silence","Messaging app: silence unknown callers",s=>s.silence],["dp","Messaging app: profile photo for contacts only",s=>s.dp>0],["twostep","Messaging app: two-step verification",s=>s.twostep],["spam","Phone: caller ID and spam protection",s=>s.spam],["unknownApps","Security: unknown app installs off",s=>!s.unknownApps],["scan","Security: app scan on",s=>s.scan]];

const FIR=[
 ["Issued by: “Cyber Crime Cell HQ, Mumbai” (sent on a messaging app)",1,"A real FIR is never sent on a messaging app. You get a copy from the police station or the state police's official portal."],
 ["Accused: Ramesh Kumar, address: House 14, Sector 9 (your real address)",0,"This is correct, but it doesn't prove anything. Scammers get your data from data leaks or social media."],
 ["Sections: terror funding, money laundering, drug trafficking (every serious charge at once)",1,"Big charges are piled on together to scare you, so that you panic and stop thinking."],
 ["Order: the accused is to be kept under “DIGITAL ARREST” until the investigation is complete",1,"There is no legal procedure called ‘Digital Arrest’ in India at all. The word itself is proof of a scam."],
 ["Instruction: transfer all savings to the RBI's safe account for investigation",1,"No police, CBI, ED or RBI ever makes you transfer money for an investigation."],
 ["Secrecy: if you tell anyone about this case, you will be arrested at once",1,"Cutting you off from your family is the scammers' biggest trick. In a real investigation you can talk to a lawyer and your family."],
 ["Date and FIR number: 0457/2026",0,"Anyone can write an FIR number and date, so confirm every FIR with the police station."]];

function sel(id,label,opts){return `<label class="fld">${label}<select id="${id}"><option value="">— Choose —</option>${opts.map((o,i)=>`<option value="${i}">${o}</option>`).join("")}</select></label>`}
function inp(id,label,ph){return `<label class="fld">${label}<span><input id="${id}" placeholder="${ph}" autocomplete="off"><button type="button" data-a="paste" data-v="${id}">Paste</button></span></label>`}
const PRACT=`<div class="prac">Practice simulation: what you fill in here goes nowhere. For a real complaint use the real website or 1930.</div>`;
function err(f,m){const e=f.querySelector(".ferr");e.innerHTML=m;e.style.display=m?"block":"none";if(m)CJ.voice.speak(m,"nar")}
/* read a result page aloud: heading, then the explanation (reference numbers stay on screen) */
function shown(r){const h=r.querySelector(".wp h3"),ps=[...r.querySelectorAll(".wp p")].filter(p=>!p.querySelector("b"));CJ.voice.speak([h?h.textContent:""].concat(ps.map(p=>p.textContent)),"nar")}

CJ.cases[1]={
 /* shield moments: right after these chapters, the phone asks for the matching safety settings */
 need:NEED,shield:[
  ["call1",["silence", "spam"],"The scammer called from an unknown number. Turn on ‘Silence unknown callers’ in the messaging app and ‘Spam protection’ in the phone app now — such calls will be muted automatically."],
  ["fir",["dp"],"The scammer recognised you from your profile photo. Show your photo to contacts only."],
  ["family",["twostep"],"Scammers can hijack your messaging account too. Turn on two-step verification (PIN)."],
  ["chakshu",["unknownApps", "scan"],"Scammers often send an APK file as a ‘government app’. Block installs from unknown apps and turn on app scanning."]],
 reset(){CJ.case1Flags={}},
 id:1,title:"Digital Arrest Scam",headline:"Digital Arrest: four days of invisible captivity",mins:10,
 lobby:"Calls, messages, video calls, complaints and settings, just like a real phone.",
 world:{
  hero:{look:null,seat:"chair",cap1:"6:40 pm",sub1:"A quiet colony in the town",cap2:"Ramesh Kumar's house",sub2:"Evening tea on the veranda… then the phone rings"},
  plates:{home:"Ramesh Kumar",neighbor:"Sharma Niwas"},
  places:{home:"Your home",neighbor:"Sharma ji's house",boss:"The scammers' call centre"},
  /* light follows the story: sunset, then dusk, then night */
  tod:{land:"sunset",call1:"sunset",fir:"sunset",block:"sunset",verify:"dusk",video:"dusk",family:"dusk",chakshu:"dusk",neighbor:"night",c1930:"night",portal:"night",settings:"night",cell:"night",boss:"night"},
  ch:{land:["Evening tea","Everything is calm… but a phone is about to ring."],call1:["Unknown call","A heavy voice: ‘A case has been filed against you!’"],fir:["Fake FIR","The paper looks real… where is the lie hidden?"],
   block:["Cut the net","Time to shut the scammer's way in."],verify:["Check the truth","What do the real police say about this?"],video:["The uniformed video","Who is the ‘officer’ on the other side of the camera?"],
   family:["The strength of family","Fear grows when you are alone and breaks when you are together."],chakshu:["Chakshu report","One report can save thousands of people."],neighbor:["A neighbour's call","Sharma ji's voice is trembling…"],
   c1930:["Golden hour","The clock is ticking! Every minute counts."],portal:["File the complaint","Evidence is what leads the police to the scammer."],settings:["The phone's armour","Six settings, one strong wall."],
   cell:["Cyber Cell","Inspector Meera has big news."],boss:["Final raid","The call centre hidden behind the mist will now be exposed!"]},
  boss:{name:"Fake IPS officer",short:"Fake IPS",cop:"cyber",hq:"cbi",raid:"The police have surrounded the scammers' lane",
   inCap:"Inside: the fake ‘CBI’ studio",inSub:"This is where the ‘police officer’ video calls were made",shout:"Stop! I am a senior CBI officer. Don't come near me!",
   taunts:["You can't catch me! I am a CBI officer!","Fear me! All of this is real!"],
   arrestT:"The digital arrest net is broken!",arrestS:"Inspector Meera has arrested the scam gang's leader.",
   copLine:"Your game is over! You are under arrest under the real law. Cheating people by scaring them is a crime.",winSub:"The digital arrest net is broken",escaped:"Digital Arrest"}},
 brief:`The silence of the night. A call comes on Ramesh ji's phone: <b>“This is police headquarters. A case of sending money to terrorist activities has been filed in your name.”</b> Within moments an FIR arrives by message, with his real name, address and ID number. Then a video call from a uniformed “officer”: “Don't cut the call, don't talk to anyone.” For four days he was a prisoner of fear in his own home and sent ₹50 lakh to a “safe account”. There was no police, no FIR, no arrest.`,
 source:"Source: Navbharat Times, September 2025 (Chapter 1 of the book “Cyber Jaal”)",
 mission:"You are in Ramesh ji's place, in the same town colony. The phone will ring, messages will come, a video call will come. Each time, decide for yourself as in real life: use the phone's apps, meet people, file complaints and change the phone's settings. The next task is shown at the top left; if you get stuck, press ‘Hint’.",
 npcs:[{id:"officer",name:"Head Constable Yadav",place:"police",look:"police",voice:"cop"},{id:"family",name:"Anjali (daughter)",place:"home",look:"girl",voice:"girl",from:"video"},{id:"sharma",name:"Vinod Sharma (neighbour)",place:"neighbor",look:"old",voice:"old"},{id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 phoneData(){return {
  homeTip:"Remember: the police, CBI or RBI never arrest anyone on a video call and never ask for money.",
  missed:0,recents:[{name:"Sunita (wife)",num:"+91 9•••• ••204",col:"#db2777",type:"in",t:"09:12"}],
  contacts:[{name:"Anjali (daughter)",num:"+91 9•••• ••101",col:"#0891b2"},{name:"Sunita (wife)",num:"+91 9•••• ••204",col:"#db2777"},{name:"Sharma ji (neighbour)",num:"+91 9•••• ••318",col:"#65a30d"},{name:"Bank customer care",sub:"The number on the back of the debit card",num:"Bank helpline",col:"#7c3aed"}],
  threads:{
   family:{id:"family",voice:"girl",name:"Anjali (daughter)",num:"+91 9•••• ••101",col:"#0891b2",msgs:[{text:"Papa, I'm coming for dinner this evening.",time:"08:40"}],unread:0,last:1,replies:[]},
   scam:{id:"scam",voice:"scam",name:"Mumbai Police HQ",num:SCAM2,col:"#1e3a8a",unknown:true,msgs:[],unread:0,last:0,replies:[]},
   scam3:{id:"scam3",voice:"boss",name:SCAM3,num:SCAM3,col:"#7f1d1d",unknown:true,msgs:[],unread:0,last:0,replies:[]},
   sharma:{id:"sharma",voice:"old",name:"Sharma ji (neighbour)",num:"+91 9•••• ••318",col:"#65a30d",msgs:[{text:"Beta, see you in the park tomorrow.",time:"Yesterday"}],unread:0,last:2,replies:[]},
   sms1930:{id:"sms1930",voice:"ivr",name:"CYBER-1930",num:"Government SMS",col:"#334155",msgs:[],unread:0,last:0,replies:[]}},
  files:{fir:{kind:"fir",name:"FIR_Copy_Confidential.pdf",lines:FIR,found:{}}},
  bank:{name:"Your bank",acc:"XX4410",bal:845320,tx:[{n:"Salary credited",d:"1 December",a:62000},{n:"Electricity bill",d:"28 November",a:-2140}]},
  bankSettings:[{t:"International transactions",sub:"Using the card abroad",tog:"intl",real:"Bank app > Cards > Manage > International usage off"},{t:"Daily limit for online transactions ₹25,000",sub:"Limits the loss if you are cheated",tog:"limit",real:"Bank app > Cards/UPI > Set limits"}],
  set:{dp:0,groups:0,silence:false,twostep:false,spam:false,unknownApps:true,scan:false,autoupd:false,intl:true,limit:false},
  settings:SETTINGS,
  dial(num){const d=dg(num);
   if(num==="+91 9•••• ••101")return {id:"anjali",name:"Anjali (daughter)",col:"#0891b2",voice:"girl",script:FAMILY};
   if(num==="+91 9•••• ••204")return {id:"wife",name:"Sunita (wife)",col:"#db2777",voice:"f",script:WIFE};
   if(num==="+91 9•••• ••318")return {id:"sharmac",name:"Sharma ji (neighbour)",col:"#65a30d",voice:"old",script:{start:"n1",nodes:{n1:{say:["Yes beta, I'm at home. Come over."],end:true}}}};
   if(num==="Bank helpline")return {id:"bank",name:"Bank customer care",col:"#7c3aed",voice:"f",script:BANKCARE};
   if(d==="112")return {id:"c112",name:"112 Emergency Service",col:"#b91c1c",voice:"f",script:C112};
   if(d==="1930")return {id:"c1930",name:"1930 Cyber Helpline",col:"#0f766e",voice:"ivr",script:CJ.case1Flags&&CJ.case1Flags.neighbor?IVR:IVR_INFO};
   if(d===dg(AD)||d===dg(AD).slice(2))return {id:"ad",name:"Cyber Police Helpline",col:"#b45309",voice:"scam",script:ADCALL};
   if(isScamNum(num))return {id:"back",name:num,col:"#7f1d1d",voice:"scam",script:BACK};
   if(d==="100")return {id:"c100",name:"Police 100",col:"#b91c1c",voice:"ivr",script:{start:"n1",nodes:{n1:{say:["There is now one emergency number, 112, for police, fire and ambulance. Please dial 112."],end:true}}}};
   return null},
  web:{suggest:["Nearest police station number","Digital arrest true or false","Chakshu suspected call report","Cyber crime complaint online"],
   search(q){q=q.toLowerCase();const R={
    ad:{ad:1,title:"Mumbai Cyber Police Helpline 24x7 · Get your case closed now",show:"cyber-police-help.online",url:"ad",desc:"Digital arrest case? Talk to our officer now.",call:AD},
    police:{title:"State Police: emergency 112 and your police station's details",show:"statepolice.gov.in · Practice",url:"police",desc:"Official .gov.in website. Police station addresses, emergency number 112 and cyber helpline 1930."},
    adv:{title:"Beware of ‘digital arrest’: government warning",show:"Government notice · Practice",url:"adv",desc:"No agency arrests anyone on a video call. Learn the signs of a scam."},
    chk:{title:"Sanchar Saathi: report suspected calls/messages on Chakshu",show:"sancharsaathi.gov.in · Practice",url:"chk",desc:"Report fraud calls, SMS or WhatsApp messages, even if no money has gone."},
    portal:{title:"National Cyber Crime Reporting Portal: file a complaint",show:"cybercrime.gov.in · Practice",url:"portal",desc:"Online complaints for financial fraud and other cyber crimes. Also with a 1930 acknowledgement number."}};
    const has=(...w)=>w.some(x=>q.includes(x));
    if(has("chakshu","chakshu","sanchar","sanchar","spam","spam","suspicious"))return [R.chk,R.adv];
    if(has("complaint","complaint","portal","portal","1930","cybercrime"))return [R.portal,R.chk,R.adv];
    if(has("Police","police","police station","station","helpline","helpline","112"))return [R.ad,R.police,R.adv];
    if(has("digital","digital","arrest","arrest","cbi","scam"))return [R.adv,R.ad,R.police];
    return [R.ad,R.police,R.adv,R.chk,R.portal]},
   page(u){
    if(u==="ad")return {show:"cyber-police-help.online",html:`<div class="wp adp"><h3>Cyber Police Helpline</h3><p>“We have your case. Call now, case closed in 1 hour.”</p><button class="pbtn" data-a="callnum" data-v="${AD}">Call ${AD}</button><p class="mut">This website is not .gov.in.</p></div>`};
    if(u==="police")return {show:"statepolice.gov.in · Practice",html:PRACT+`<div class="wp"><h3>State Police</h3><div class="crd"><b>Emergency (police, fire, ambulance)</b><button class="pbtn" data-a="callnum" data-v="112">Call 112</button></div><div class="crd"><b>Cyber financial fraud helpline</b><p>As soon as money goes: <b>1930</b></p></div><div class="crd"><b>Your nearest police station</b><p>Sector 9 police post. (In the game: the building with the yellow light on the map)</p></div><div class="crd warn">The police never question or arrest anyone on a video call, and never ask for money.</div></div>`};
    if(u==="adv")return {show:"Government notice · Practice",html:PRACT+`<div class="wp"><h3>Signs of a ‘digital arrest’ scam</h3><ul><li>Calls or video calls from people posing as police/CBI/ED/customs/TRAI</li><li>Charges like “drugs in your parcel” or “money laundering through your Aadhaar”</li><li>A fake FIR, warrant or ID card sent by message</li><li>“Don't tell anyone”, “keep the camera on”, “don't leave the room”</li><li>Being asked to send money to a “safe account” for the “investigation”</li></ul><p><b>What to do:</b> cut the call, tell your family, confirm with 112 or the police station, report the number on Chakshu. If money has gone, call 1930 at once.</p></div>`};
    if(u==="chk")return {show:"sancharsaathi.gov.in/chakshu · Practice",html:PRACT+`<div class="wp"><h3>Chakshu: Report suspected fraud communication</h3><form id="chkF">${sel("cMed","Medium",["Call","SMS","WhatsApp / messaging app"])}${sel("cCat","Fraud category",["KYC / threat of bank account closure","Job / investment lure","Threat by someone posing as a government officer / police (digital arrest)","Sextortion"])}${inp("cNum","Suspected number","e.g. +91 …")}<label class="fld">Date of the incident<input id="cDate" value="${new Date().toLocaleDateString("en-GB")}" readonly></label><label class="fld">Description<textarea id="cDesc" rows="3" placeholder="Write briefly what happened"></textarea></label><button type="button" class="sbtn2" id="cSug">Add suggested description</button><p class="ferr"></p><button class="pbtn">Submit report</button></form></div>`,
     bind(r,api){const f=r.querySelector("#chkF");r.querySelector("#cSug").onclick=()=>{r.querySelector("#cDesc").value="Posing as a Mumbai Police/CBI officer, the caller threatened digital arrest on a call and video call, sent a fake FIR and asked for money."};
      f.onsubmit=e=>{e.preventDefault();const v=id=>r.querySelector("#"+id).value.trim();
       if(v("cMed")==="")return err(f,"Choose the medium.");if(v("cCat")!=="2")return err(f,"Check the category again: who was this scammer pretending to be?");
       if(!isScamNum(v("cNum")))return err(f,"The suspected number is not right. In the Phone app > Recent calls, open the scammer's number and tap ‘Copy number’, then ‘Paste’ here.");
       if(v("cDesc").length<15)return err(f,"Write at least one sentence in the description, or add the suggested description.");
       err(f,"");r.innerHTML=PRACT+`<div class="wp"><h3 style="color:#15803d">Report filed</h3><p>Reference number: <b>CHK-${Math.floor(1e6+Math.random()*9e6)}</b></p><p>The Department of Telecommunications checks such numbers and shuts them down. One report from you can save many people.</p></div>`;shown(r);api.toast("Report submitted on Chakshu");CJ.emit("web:chakshu",{})}}};
    if(u==="portal")return {show:"cybercrime.gov.in · Practice",html:PRACT+`<div class="wp"><h3>File a cyber crime complaint</h3><form id="porF">${sel("pCat","Complaint category",["Social media related crime","Online financial fraud","Hacking / data theft"])}${inp("pAck","1930 acknowledgement number (if any)","11 digits")}<label class="fld">Victim's name<input id="pName" placeholder="Name" autocomplete="off"></label><label class="fld">Amount lost (₹)<input id="pAmt" inputmode="numeric" placeholder="0" autocomplete="off"></label>${inp("pUtr","Transaction number (UTR)","12 digits")}${inp("pAcc","Account the money went to","Account number")}<p class="ferr"></p><button class="pbtn">Submit complaint</button></form></div>`,
     bind(r,api){const f=r.querySelector("#porF");f.onsubmit=e=>{e.preventDefault();const v=id=>r.querySelector("#"+id).value.trim();
      if(v("pCat")!=="1")return err(f,"Category: money has gone, so this is ‘online financial fraud’.");
      if(dg(v("pAck"))!==ACK)return err(f,"The acknowledgement number is not right. In the Messages app, open the ‘CYBER-1930’ SMS and tap the number to copy it.");
      if(v("pName").length<2)return err(f,"Write the victim's name (Sharma ji).");
      if(dg(v("pAmt"))!=="200000")return err(f,"Match the amount with the bank SMS.");
      if(dg(v("pUtr"))!==UTR)return err(f,"The UTR is not right. Look in the bank SMS Sharma ji sent.");
      if(!dg(v("pAcc")).endsWith("9123"))return err(f,"Take the scammer's account number from the bank SMS or the scammer's message.");
      err(f,"");r.innerHTML=PRACT+`<div class="wp"><h3 style="color:#15803d">Complaint filed</h3><p>Complaint number: <b>${new Date().getFullYear()}-CC-${Math.floor(1e5+Math.random()*9e5)}</b></p><p>The police will investigate with this number. Also get the bank to confirm the account hold in writing, and keep all the evidence (SMS, screenshots, call log) safe.</p></div>`;shown(r);api.toast("Complaint submitted on the portal");CJ.emit("web:portal",{})}}};
    return null}}}},

 steps:[
  {id:"land",obj:"Evening: you are sitting on the veranda of your house",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"call1",obj:"The phone is ringing: an unknown number",hint:"Answer and listen, or cut the call straight away. Don't give any personal details; if you are threatened, cut the call with the red button.",
   enter:W=>W.after(2500,()=>W.phone.ring({id:"scam1",name:SCAM1,num:SCAM1,label:"Mobile · Unknown number",col:"#b91c1c",voice:"scam",script:CALL1})),
   on:(t,d,W)=>{if(d.id!=="scam1")return;if(t==="call:decline"||t==="call:missed"){W.good("It is perfectly fine to cut a call from an unknown number. If it matters, the real organisation will contact you in writing.",40);return true}
    if(t==="call:end"){if(d.by==="me")W.good("You cut the call yourself. Don't stay long on a call meant to scare you.",60);return true}}},
  {id:"fir",obj:"A new message has come: open the ‘FIR’ it contains and catch its lies",hint:"Open the phone (P) > Messages > ‘Mumbai Police HQ’ > tap the PDF. Tap every line that looks suspicious (5 red flags).",
   progress:W=>{const f=W.phone.state.d.files.fir;return `Red flags found: ${Object.keys(f.found).filter(k=>f.lines[k][1]).length}/5`},
   enter:W=>W.after(1800,()=>{const t=W.phone.thread("scam");t.replies=[{t:"Sir please, I'm innocent, save me",ev:"beg"},{t:"Which police station is this? I'll come and meet you myself.",ev:"ask"}];
    W.phone.typeMsg("scam",{text:"Ramesh Kumar, an FIR has been filed against you. Reply at once, or you will be arrested within 2 hours."},1500);
    W.after(3600,()=>W.phone.addMsg("scam",{file:{id:"fir",name:"FIR_Copy_Confidential.pdf",kind:"fir",size:"1 page · 212 KB"}}))}),
   on:t=>t==="file:done"},
  {id:"block",obj:"Block and report this number",hint:"Messages > ‘Mumbai Police HQ’ chat > ⋮ at the top right > ‘Block and report’.",
   progress:W=>{const t=W.phone.thread("scam");return `${t.blocked?"✔":"○"} Block   ${t.reported?"✔":"○"} Report`},
   on:(t,d,W)=>{const th=W.phone.thread("scam");return th.blocked&&th.reported}},
  {id:"verify",copy:[["Police helpline","112"]],obj:"Check for yourself: go to the police post or ask 112",place:"police",hint:"Walk to the ‘Police post’ with the yellow light on the map and talk to the constable (E). Or dial 112 on Phone > Keypad. Beware of ‘helpline’ ads on the internet!",on:t=>t==="verified"},
  {id:"video",obj:"A new video call is coming…",hint:"A uniform, a logo and the word ‘LIVE’ are no proof that it is real. Cut the call; don't keep the camera on, don't share your screen.",
   enter:W=>W.after(3500,()=>W.phone.ring({id:"vid",kind:"video",name:"IPS R. K. Singh (CBI)",num:SCAM3,label:"Messaging app video call · "+SCAM3,col:"#1e3a8a",voice:"boss",script:VIDEO})),
   on:(t,d,W)=>{if(d.id!=="vid")return;if(t==="call:decline"||t==="call:missed"){W.good("You were right not to answer the video call. The law never holds you captive on a video call.",50);return true}
    if(t==="call:end"){if(d.by==="me")W.good("Cutting the call is the cure for ‘digital arrest’.",50);return true}},
   done:W=>W.after(3000,()=>{const t=W.phone.thread("scam3");t.replies=[{t:"All right sir, I'll send it now.",ev:"agree"}];
    W.phone.typeMsg("scam3",{text:"To complete the investigation, send all your savings to the RBI's ‘safe account’. Account: "+SCAM_ACC+", IFSC: NSCB0001923, name: NATIONAL SAFE CUSTODY. You will get it back within 24 hours. Tell anyone and you will be arrested."},2200);
    W.after(4200,()=>W.phone.addMsg("scam3",{text:"Install this app to see your case status:",link:{url:"apk",text:"Download RBI-Verify-Case.apk"}}))})},
  {id:"family",obj:"Don't stay alone in fear: tell your family everything",place:"home",hint:"Go to ‘Your home’ on the map and talk to your daughter Anjali (E), or call Anjali or Sunita from Phone > Contacts.",on:t=>t==="family",
   done:W=>W.after(2500,()=>W.phone.typeMsg("family",{text:"Papa, first report that number: search for ‘Chakshu’ in the browser. Copy the scammer's number from Phone > Recent calls."},1600))},
  {id:"chakshu",copy:[["Scammer's number",SCAM1]],form:{url:"chk",vals:{cMed:"0",cCat:"2",cNum:SCAM1,cDesc:"@sug"}},obj:"Report the scammer's number on ‘Chakshu’",hint:"Phone > Phone app > Recent calls > the scammer's number > ‘Copy number’. Then Browser > search ‘Chakshu’ > fill in the form and put in the number with ‘Paste’.",on:t=>t==="web:chakshu"},
  {id:"neighbor",obj:"Sharma ji called, go to his house",place:"neighbor",hint:"‘Sharma ji's house’ with the green light on the map. Go there and press E.",
   enter:W=>W.after(2500,()=>W.phone.ring({id:"sharmaring",name:"Sharma ji (neighbour)",num:"+91 9•••• ••318",label:"Mobile",col:"#65a30d",voice:"old",script:SHARMA_CALL})),on:t=>t==="sharmaTalk"},
  {id:"c1930",copy:[["Helpline number","1930"],["UTR number (enter on the keypad during the call, then #)",UTR]],obj:"Golden hour! Call 1930 and get Sharma ji's money stopped",hint:"Phone > Keypad > 1 9 3 0 > green button. Press 1, then look at the bank SMS Sharma ji sent in the Messages app; enter the UTR number on the keypad and press #.",
   enter:W=>{CJ.case1Flags.neighbor=1;W.after(1200,()=>W.phone.typeMsg("sharma",{text:"Beta, here is the bank SMS: Rs.2,00,000.00 debited from A/c XX7752 on "+new Date().toLocaleDateString("en-GB")+" by RTGS to A/c XXXXXXXXXX9123 (NATIONAL SAFE CUSTODY). UTR "+UTR+". Not you? Call your bank."},1500));
    W.timer("Golden hour",300,()=>W.mistake("late","Delay in calling 1930","Calling 1930 in the first hour or two after a fraud (the golden hour) gives the best chance of the money being held.",10))},
   on:(t,d,W)=>{if(t==="ack"){W.stopTimer();W.after(1500,()=>W.phone.addMsg("sms1930",{text:"Your complaint has been registered. Acknowledgement number: "+ACK+". File the full complaint on cybercrime.gov.in within 24 hours."}));return true}}},
  {id:"portal",copy:[["Acknowledgement number (1930 SMS)",ACK],["Victim","Vinod Sharma"],["Amount","200000"],["UTR",UTR],["Scammer's account",SCAM_ACC]],form:{url:"portal",vals:{pCat:"1",pAck:ACK,pName:"Vinod Sharma",pAmt:"200000",pUtr:UTR,pAcc:SCAM_ACC}},obj:"File Sharma ji's full complaint on the portal",hint:"Browser > search ‘cyber crime complaint’. Fill in the acknowledgement number (CYBER-1930 SMS), the amount, the UTR and the scammer's account from Sharma ji's SMS. Tap a number = copy, then ‘Paste’ in the form.",on:t=>t==="web:portal"},
  {id:"settings",quick:{t:"Apply all the safety settings at once",fn:W=>W.applySet({silence:true,dp:1,twostep:true,spam:true,unknownApps:false,scan:true},"Unknown callers silenced, photo for contacts only, two-step, spam protection, unknown apps off, app scan")},obj:"Secure your phone: change 6 settings",hint:"Phone > Settings. Messaging app > Privacy / Account, Calls and spam, Security and privacy. Each change also shows the path on a real phone.",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   enter:W=>W.after(1500,()=>W.phone.typeMsg("family",{text:"Papa, now change these settings on your phone: silence unknown callers, profile photo for contacts only, two-step verification, spam protection, unknown app installs off and app scan on."},1500)),
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"Go to the Cyber Cell and hand the evidence to Inspector Meera",place:"cell",hint:"‘Cyber Cell 1930’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch the ‘fake IPS’ in the scammers' call centre",place:"boss",hint:"The call centre with the red light on the map. Go up to the ‘fake IPS’, press E and answer 3 questions correctly. Then Inspector Meera will arrest him.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg);
  if(t==="call:say"){
   if(d.ev==="panic")M("panic","Promised ‘full cooperation’ out of fear","Don't panic at a threatening call. Ask for the name and police station, cut the call and check for yourself.",10);
   if(d.ev==="aadhaar")M("aadhaar","Gave your Aadhaar number on the phone","Never give your Aadhaar, PAN, bank account or OTP on the phone.",15);
   if(d.ev==="bank")M("bank","Gave your bank account details","Knowing your bank details, scammers plan the next step of the fraud.",15);
   if(d.ev==="stay")M("stay","Stayed on the call even after the threat","Cut the call the moment you hear ‘don't cut the call’. Real police never say that.",5);
   if(d.ev==="verify")W.good("The right question! Scammers dodge names, police stations and badge numbers. Now cut the call.",20);
   if(d.ev==="obey")M("obey","Accepted ‘digital arrest’ on the video call","The law never holds you captive on a video call. Turn off the camera, cut the call.",10);
   if(d.ev==="idcard")M("idcard","Trusted them because of an ID card","Uniforms, ID cards, logos and even faces (deepfakes) can be faked. Notice: the lips and the voice did not match.",5);
   if(d.ev==="vshare")M("share","Ready to share your screen","By sharing your screen, scammers see your bank app, OTPs and passwords.",20)}
  if(t==="video:share")M("share","Pressed the share screen button","Never share your screen with a stranger.",20);
  if(t==="video:longcam")M("longcam","Kept the camera on during the video call","Scammers can use your recording for blackmail or a deepfake. Turn off the camera, cut the call.",5);
  if(t==="msg:reply"){
   if(d.ev==="beg"){M("beg","Pleaded with the scammer","Replying tells the scammer you are scared. Don't reply; block and report.",5);W.phone.typeMsg("scam",{text:"Then cooperate. Be ready for a video call. Tell anyone and you will be arrested."},1800)}
   if(d.ev==="ask")W.phone.typeMsg("scam",{text:"No need to come to the station! This is a confidential online investigation. Don't ask too many questions."},1800);
   if(d.ev==="agree"){M("agree","Agreed to send money to the scammer","Don't reply to the scammer's messages. Tell your family and report.",5);W.phone.typeMsg("scam3",{text:"Well done. Do the RTGS at once and send a photo of the receipt."},1500)}}
  if(t==="msg:link"&&d.url==="apk"){M("apk","Opened an APK from an unknown link","An unknown link/APK can hack your phone: scammers reach your SMS, OTPs and bank app.",15);W.phone.toast("Danger! ‘RBI-Verify-Case.apk’ is a fake app. The install was stopped.",4500)}
  if(t==="bank:send"&&dg(d.acc).endsWith("9123")){M("paid","Sent money to the ‘safe account’","No agency asks for money for an investigation. If money goes, call 1930 at once.",35);
   W.after(1800,()=>W.phone.notify("Your bank","₹"+Number(d.amt).toLocaleString("en-IN")+" has been debited from your account. Wasn't this you? Call 1930 at once."))}
  if(t==="adscam")M("ad","Called a ‘helpline’ from an internet ad","The ‘sponsored’ numbers at the top of search results can belong to scammers too. Trust only .gov.in sites, 112 and 1930.",10);
  if(t==="callback")M("callback","Called the scammer back","Never call a scammer back. Block and report the number.",5);
  if(t==="call:say"&&d.ev==="vague")M("vague","Gave 1930 incomplete details","Keep the amount, time and UTR ready; with delay the money moves on to other accounts.",5);
 },

 talk(id,W){const st=W.step();
  if(id==="officer"){if(["call1","fir","block","verify"].includes(st))W.dialog("Head Constable Yadav","Hello! You look worried. Tell me, what happened?",[
    {t:"I got a call from ‘Mumbai Police’. They sent an FIR by message and said I am under digital arrest.",fn:()=>W.dialog("Head Constable Yadav","First of all: there is no legal procedure called ‘digital arrest’. The police don't arrest anyone on a video call, don't send FIRs by message and never ask for money. Scammers are targeting you. Don't send any money, cut the next call and tell your family.",[{t:"Thank you, now I understand.",fn:()=>{W.dialogClose();CJ.emit("verified",{})}}])},
    {t:"Nothing, just like that.",fn:()=>W.dialogClose()}]);
   else W.dialog("Head Constable Yadav","Stay alert. Any ‘officer’ who scares you and asks for money is a scammer. If you are cheated, call 1930 at once.",null)}
  if(id==="family"){if(st==="family")W.dialog("Anjali (daughter)","Papa, why are you so worried? Is everything all right?",[
    {t:"Beta, the police say I am under digital arrest. They told me not to tell anyone…",fn:()=>W.dialog("Anjali (daughter)","Papa! This is a complete scam. Real police never say ‘don't tell anyone’. Cutting you off is their trick. Don't send any money. Come, let's report that number on ‘Chakshu’.",[{t:"You're right. Now I won't be afraid.",fn:()=>{W.dialogClose();CJ.emit("family",{})}}])},
    {t:"Nothing, beta, I'll handle it.",fn:()=>{W.dialogClose();W.mistake("hide","Hid it from the family","Scammers want you to stay alone. Telling your family is the biggest protection.",5)}}]);
   else W.dialog("Anjali (daughter)",st==="call1"||st==="land"?"Papa, I'll come home early this evening.":"Papa, if any unknown call comes, tell me first!",null)}
  if(id==="sharma"){if(st==="neighbor")W.dialog("Vinod Sharma","Beta, I also got a ‘CBI’ video call. Out of fear, 20 minutes ago I sent ₹2 lakh to their ‘safe account’!",[
    {t:"Uncle, don't panic! Let's call 1930 right now. In the golden hour the money can be stopped. Send me the bank SMS.",fn:()=>W.dialog("Vinod Sharma","All right beta, I'm sending the SMS to your phone. Hurry!",[{t:"Come on, I'll call right now.",fn:()=>{W.dialogClose();CJ.emit("sharmaTalk",{})}}])},
    {t:"Uncle, call that same number back and ask for the money back.",fn:()=>{W.mistake("askback","Advised asking the scammer for the money back","Scammers don't return money; they cheat you more in the name of a ‘refund fee’. Call 1930 at once.",5);W.dialog("Vinod Sharma","I did… now they're asking for more money! What do I do now?",[{t:"Let's call 1930 right now. Send me the bank SMS.",fn:()=>{W.dialogClose();CJ.emit("sharmaTalk",{})}}])}}]);
   else W.dialog("Vinod Sharma","Hello beta! Scammers have become very clever these days, be careful.",null)}
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Well done! From your Chakshu report and the account in Sharma ji's complaint, we have traced the scammers' call centre. Come with us on the raid. Their leader scares people by posing as a ‘fake IPS’; his fear shield breaks only with the right knowledge.",[{t:"Come on, let's start the raid!",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello. Once your reports and complaints are filed, come with the evidence. See your next task at the top left.",null)}
 },
 quiz:[
  ["What is “Digital Arrest” in India?",["A new legal procedure","A special CBI investigation","There is no such legal procedure; it is a scam","A rule only for foreigners"],2,"Digital Arrest is not a legal procedure. The law never holds you captive on a video call."],
  ["The FIR you got by message has your real name and address. What does that mean?",["The FIR is definitely real","Correct details are no proof it is real; they can come from a data leak","The police have started sending cases by message","You should send money at once"],1,"A fake FIR, photos and a video call are no proof of a real investigation."],
  ["Why do scammers stop you from talking to your family?",["To keep the investigation secret","It is a legal rule","So that nobody tells you the truth about their story","The family is accused too"],2,"Cutting you off from your family is the biggest warning sign."],
  ["If money has gone, what should you do first?",["Wait a few days","Call 1930 at once and complain on cybercrime.gov.in","Ask the scammer for the money back","Post about it on social media"],1,"Calling 1930 in the golden hour raises the chance of the money being held."],
  ["No money has gone, but you got a threatening call. Where do you report it?",["Nowhere","On ‘Chakshu’ on the Sanchar Saathi portal","By calling the scammer back","By telling only your friends"],1,"Reports of suspected calls/messages on Chakshu get such numbers shut down."],
  ["Which setting helps stop scary calls from unknown numbers?",["Silencing unknown callers","Raising the brightness","Keeping location always on","Allowing unknown app installs"],0,"Keep ‘Silence unknown callers’ on in the messaging app and spam protection on in the phone."]
 ],
 loot:[
  ["Clue 1","The shield of the law","“Digital Arrest” is not a legal procedure. The moment you hear such a threat, know that it is a scam."],
  ["Clue 2","The money shield","Never transfer money in the name of a government officer."],
  ["Clue 3","The FIR check binoculars","Don't assume that an FIR, ID card or uniform sent by message is real."],
  ["Clue 4","Independent check","Cut the call and confirm for yourself with 112 or the police station; not with a number from a search ad."],
  ["Clue 5","Family support","Whoever stops you from talking to your family is not an officer but a scammer."],
  ["Clue 6","1930 SOS","If money goes, call 1930 at once and use www.cybercrime.gov.in; report suspected calls/messages on Sanchar Saathi's ‘Chakshu’."]
 ],
 recap:["‘Digital arrest’ is not a law; nobody is arrested on a video call.","Don't give personal details on a threatening call; cut the call.","An FIR, ID card or uniform sent by message: all can be fake.","Check with 112, the police station or a .gov.in site; not with a search ad.","Tell your family at once; scammers want you alone.","No money gone: report on Chakshu. Money gone: call 1930 at once and use cybercrime.gov.in."]
};
CJ.case1Flags={};
})();
