/* Cyber Jaal — shared building blocks for cases 2 onwards:
   form fields, the practice banner, Chakshu and cybercrime-portal practice pages, the 1930 helpline,
   112/100 calls and common phone settings. Every form here is a practice simulation ("अभ्यास"):
   nothing typed is sent anywhere. Numbers used by the cases are fictional. */
(function(){
const CJ=window.CJ=window.CJ||{};
const dg=s=>CJ.digits(s);
const K=CJ.kit={};
K.dg=dg;
K.sel=(id,label,opts)=>`<label class="fld">${label}<select id="${id}"><option value="">— Choose —</option>${opts.map((o,i)=>`<option value="${i}">${o}</option>`).join("")}</select></label>`;
K.inp=(id,label,ph)=>`<label class="fld">${label}<span><input id="${id}" placeholder="${ph}" autocomplete="off"><button type="button" data-a="paste" data-v="${id}">Paste</button></span></label>`;
K.txt=(id,label,ph)=>`<label class="fld">${label}<textarea id="${id}" rows="3" placeholder="${ph}"></textarea></label>`;
K.PRACT=`<div class="prac">Practice simulation: what you fill in here goes nowhere. For a real complaint use the real website or 1930.</div>`;
K.err=(f,m)=>{let e=f.querySelector(".ferr");if(!e){e=document.createElement("p");e.className="ferr";f.appendChild(e)}e.textContent=m;e.style.display=m?"block":"none";if(m)CJ.voice.speak(m,"nar")};
K.shown=r=>{const h=r.querySelector(".wp h3"),ps=[...r.querySelectorAll(".wp p")].filter(p=>!p.querySelector("b"));CJ.voice.speak([h?h.textContent:""].concat(ps.map(p=>p.textContent)),"nar")};
/* does a typed/pasted value match one of these numbers (last 10 digits) */
K.isNum=list=>s=>{const d=dg(s);return d.length>=5&&list.some(n=>{const x=dg(n);return d===x||d.endsWith(x.slice(-10))||x.endsWith(d.slice(-10))})};
K.say1=(lines,ev)=>({start:"n1",nodes:{n1:{say:lines,ev,end:true}}});

/* Chakshu (Sanchar Saathi) practice form: report a suspicious call/SMS/chat number */
K.chakshu=o=>({show:"sancharsaathi.gov.in/chakshu · Practice",
 html:K.PRACT+`<div class="wp"><h3>Chakshu: Report suspected fraud communication</h3><form id="chkF">${K.sel("cMed","Medium",["Call","SMS","WhatsApp / messaging app"])}${K.sel("cCat","Fraud category",o.cats)}${K.inp("cNum","Suspected number","+91 …")}${K.txt("cDesc","Description","What happened? (at least one sentence)")}<button type="button" class="sbtn2" id="cSug">Add suggested description</button><button class="pbtn">Submit report</button></form></div>`,
 bind(r,api){const f=r.querySelector("#chkF");r.querySelector("#cSug").onclick=()=>{r.querySelector("#cDesc").value=o.desc};
  f.onsubmit=e=>{e.preventDefault();const v=id=>r.querySelector("#"+id).value.trim();
   if(v("cMed")==="")return K.err(f,"Choose the medium.");if(+v("cCat")!==o.ok)return K.err(f,o.catHint||"Check the category again.");
   if(!o.isNum(v("cNum")))return K.err(f,o.numHint||"The suspected number is not right. In the Phone app > Recent calls, open the number and tap ‘Copy number’, then ‘Paste’ here.");
   if(v("cDesc").length<15)return K.err(f,"Write at least one sentence in the description, or add the suggested description.");
   K.err(f,"");r.innerHTML=K.PRACT+`<div class="wp"><h3 style="color:#15803d">Report filed</h3><p>Reference number: <b>CHK-${Math.floor(1e6+Math.random()*9e6)}</b></p><p>The Department of Telecommunications checks such numbers and shuts them down. One report from you can save many people.</p></div>`;K.shown(r);api.toast("Report submitted on Chakshu");CJ.emit("web:chakshu",{})}}});

/* National cybercrime portal practice form. fields: [{id,label,ph,check(value)->error text or "", area:true}] */
K.portal=o=>({show:"cybercrime.gov.in · Practice",
 html:K.PRACT+`<div class="wp"><h3>${o.title||"File a cyber crime complaint"}</h3><form id="porF">${K.sel("pCat","Complaint category",o.cats)}${o.fields.map(x=>x.area?K.txt(x.id,x.label,x.ph):K.inp(x.id,x.label,x.ph)).join("")}${o.desc?`<button type="button" class="sbtn2" id="pSug">Add suggested description</button>`:""}<button class="pbtn">Submit complaint</button></form><p class="mut">On the real portal you also upload evidence (screenshots, chats).</p></div>`,
 bind(r,api){const f=r.querySelector("#porF"),sg=r.querySelector("#pSug");if(sg)sg.onclick=()=>{const a=r.querySelector("#"+o.descId);if(a)a.value=o.desc};
  f.onsubmit=e=>{e.preventDefault();const v=id=>r.querySelector("#"+id).value.trim();
   if(+v("pCat")!==o.ok||v("pCat")==="")return K.err(f,o.catHint);
   for(const x of o.fields){const m=x.check(v(x.id));if(m)return K.err(f,m)}
   K.err(f,"");r.innerHTML=K.PRACT+`<div class="wp"><h3 style="color:#15803d">Complaint filed</h3><p>Complaint number: <b>${new Date().getFullYear()}-CC-${Math.floor(1e5+Math.random()*9e5)}</b></p><p>${o.done||"The police will investigate with this number. Keep the evidence safe."}</p></div>`;K.shown(r);api.toast("Complaint submitted on the portal");CJ.emit("web:portal",{})}}});

/* 1930 helpline. lost: money already gone? then a short report call that ends with an acknowledgement SMS (event "ack") */
K.ivr=o=>{o=o||{};if(!o.lost)return {start:"n1",nodes:{n1:{say:["Welcome to the National Cyber Crime Helpline 1930.","If you have been cheated online, tell us at once. If no money has gone, report the suspected number on Sanchar Saathi's ‘Chakshu’, and report other cyber crimes on cybercrime.gov.in."],end:true}}};
 return {start:"n1",nodes:{
  n1:{say:["Welcome to the National Cyber Crime Helpline 1930.","To report online financial fraud, press 1."],keypad:{instant:true,check:k=>k==="1"?"n2":"n1x"}},
  n1x:{say:["Wrong option. For financial fraud, press 1."],keypad:{instant:true,check:k=>k==="1"?"n2":"n1x"}},
  n2:{say:["Please wait, your call is being transferred to an officer.","Hello, this is the cyber helpline. Who cheated you, how much money was taken, and when?"],opts:[{t:o.tell,go:"n3"},{t:"I don't know… some money is gone, that's all.",go:"n2x",ev:"vague"}]},
  n2x:{say:["Every minute of delay lets the money move on to other accounts. Tell me the amount, the time and the transaction details."],opts:[{t:o.tell,go:"n3"}]},
  n3:{say:["Thank you. We have asked the bank to hold this amount.","Your acknowledgement number is being sent by SMS. Within 24 hours, file the full complaint on the cyber crime portal with this acknowledgement number."],ev:"ack",end:true}}}};
K.c112={start:"n1",nodes:{n1:{say:["112 Emergency Service. Tell us, how can we help you?"],opts:[{t:"Someone is trying to cheat me online.",go:"n2"}]},
 n2:{say:["Don't panic. Don't give anyone money, an OTP or personal details. If money has gone, call 1930, and file a complaint at the nearest police station or cyber cell."],end:true}}};
/* 112, 100 and 1930 for any case; returns null for other numbers */
K.std=(num,o={})=>{const d=dg(num);
 if(d==="112")return {id:"c112",name:"112 Emergency Service",col:"#b91c1c",voice:"f",script:K.c112};
 if(d==="100")return {id:"c100",name:"Police 100",col:"#b91c1c",voice:"ivr",script:K.say1(["There is now one emergency number, 112, for police, fire and ambulance. Please dial 112."])};
 if(d==="1930")return {id:"c1930",name:"1930 Cyber Helpline",col:"#0f766e",voice:"ivr",script:K.ivr(o.ivr&&o.ivr())};
 return null};
/* official-looking result pages shared by the cases */
K.pages={
 portalInfo:{title:"National Cyber Crime Reporting Portal: file a complaint",show:"cybercrime.gov.in · Practice",url:"portal",desc:"Online complaints for financial fraud, hacking, social media crime and blackmail."},
 chakshuInfo:{title:"Sanchar Saathi: report suspected calls/messages on Chakshu",show:"sancharsaathi.gov.in · Practice",url:"chk",desc:"Report fraud calls, SMS or WhatsApp messages, even if no money has gone."}};
/* common phone settings items */
K.S={
 silence:{t:"Silence unknown callers",sub:"Calls from unknown numbers won't ring; they only show in the call list",tog:"silence",real:"WhatsApp > Settings > Privacy > Calls > Silence unknown callers"},
 dp:{t:"Who can see my profile photo",radio:"dp",opts:["Everyone","My contacts","Nobody"],desc:"Scammers use your photo to make fake profiles and morphed pictures.",real:"WhatsApp > Settings > Privacy > Profile photo > My contacts"},
 about:{t:"Who can see my ‘About’ and status",radio:"about",opts:["Everyone","My contacts"],desc:"Keep your personal details hidden from strangers.",real:"WhatsApp > Settings > Privacy > About > My contacts"},
 seen:{t:"Who can see my last seen and online",radio:"seen",opts:["Everyone","My contacts","Nobody"],desc:"Scammers watch when you are online to strike at the right moment.",real:"WhatsApp > Settings > Privacy > Last seen and online"},
 spam:{t:"Caller ID and spam protection",sub:"Show a warning on suspected/spam calls",tog:"spam",real:"Phone app > ⋮ > Settings > Caller ID & spam"},
 twostep:{t:"Two-step verification",sub:"So nobody can run your account on another phone",pin:"twostep",real:"WhatsApp > Settings > Account > Two-step verification"}};

/* ---------------- short case (2–3 minutes) ----------------
   K.quick(config) builds a whole case from a little data. Four chapters after the opening scene:
   1. ठगी: the crime happens on the phone (a call, a video call or chat messages); the player picks what to do
   2. समझें: a short talk on how this crime works, and one question
   3. रिपोर्ट: 1930 helpline, Chakshu or the cybercrime portal (practice forms)
   4. सेटिंग्स: the phone settings that stop this crime
   The full story, the steps of the crime and the safety tips are in the case reel (js/reels.js), played after the case. */
K.face=`<svg class="vsc" viewBox="0 0 300 420" preserveAspectRatio="xMidYMid slice"><rect width="300" height="420" fill="#4a2c3f"/><rect y="300" width="300" height="120" fill="#2e1b28"/><path d="M80 420c0-90 30-130 70-130s70 40 70 130z" fill="#be185d"/><circle cx="150" cy="200" r="58" fill="#d9a07a"/><path d="M90 205c-6-80 126-80 120 0-10-40-30-54-60-54s-50 14-60 54z" fill="#1c1210"/><path d="M90 200c-10 60 0 100 10 120M210 200c10 60 0 100-10 120" stroke="#1c1210" stroke-width="16" fill="none"/><circle cx="130" cy="200" r="5" fill="#2b1b14"/><circle cx="170" cy="200" r="5" fill="#2b1b14"/><path class="mouth" d="M132 230q18 14 36 0" stroke="#7f1d1d" stroke-width="4" fill="none"/><circle cx="24" cy="24" r="7" fill="#ef4444"><animate attributeName="opacity" values="1;.2;1" dur="1s" repeatCount="indefinite"/></circle><text x="38" y="29" font-size="14" fill="#fff" font-weight="700">REC</text></svg>`;
K.quick=c=>{const S=c.scam,R=c.rep,L=c.learn,isS=K.isNum([S.num]),GURU="Cyber Dost";
 const NEED=c.set.map(s=>[s.k,s.t,st=>!!st[s.k]]);
 const apps=[...new Set(c.set.map(s=>s.app))],SET={root:{title:"Settings",items:apps.map((a,i)=>({t:a,sub:c.set.filter(s=>s.app===a).map(s=>s.t).join(" · "),go:"a"+i}))}};
 apps.forEach((a,i)=>{SET["a"+i]={title:a,sub:"Settings",items:c.set.filter(s=>s.app===a).map(s=>({t:s.t,sub:s.sub,tog:s.k,real:s.real}))}});
 const ALL=()=>{const o={};c.set.forEach(s=>o[s.k]=true);return o};
 const chat=S.type==="chat",thr=()=>({id:"scam",name:S.name,num:S.num,col:S.col||"#7f1d1d",msgs:[],unread:0,last:0,replies:[]});
 /* the scam as a call script: hear the pitch, then do the safe thing or the risky one */
 const SCRIPT={start:"n1",voice:S.voice,nodes:{n1:{say:S.lines,opts:[{t:S.safe,go:"ok",ev:"safe"},{t:S.bad,go:"push",ev:"bad"}]},
  push:{say:S.push,opts:[{t:S.safe2||S.safe,go:"ok",ev:"safe"}]},ok:{say:S.end,end:true}}};
 const ring=W=>W.phone.ring({id:"scam",kind:S.type==="video"?"video":"voice",name:S.name,num:S.num,col:S.col||"#7f1d1d",voice:S.voice,scene:S.scene,script:SCRIPT});
 const send=(W,lines,gap)=>lines.forEach((t,i)=>W.after(i*(gap||2300),()=>W.phone.typeMsg("scam",{text:t},1200)));
 const startScam=W=>{if(!chat)return ring(W);const t=W.phone.thread("scam");send(W,S.lines);
  W.after(S.lines.length*2300+800,()=>{t.replies=[{t:S.safe,ev:"safe"},{t:S.bad,ev:"bad"}];W.phone.render&&W.phone.render()})};
 const done=W=>{if(W.flags.safe)return;W.flags.safe=1};
 /* learn: how the crime works, then one question (a wrong answer explains and asks again) */
 const ask=W=>W.dialog(GURU,L.q,L.opts.map(o=>({t:o[0],fn:()=>{if(o[1]){W.dialogClose();W.good(o[2],20);CJ.emit("learn:ok",{})}
   else{W.mistake("quiz","Wrong answer: "+o[0],o[2],3);W.dialog(GURU,o[2],[{t:"Let me think again",fn:()=>ask(W)}],"f")}}})),"f");
 const learn=W=>{W.phone.close();W.dialog(GURU,L.text,[{t:"Got it, let's go on",fn:()=>ask(W)}],"f")};
 /* report */
 const via=R.via,pg=via==="chakshu"?"chk":"portal";
 const repStep=via==="1930"?{id:"report",obj:"Call 1930 and report it right away",hint:"Phone (P) > Phone app > Keypad > dial 1930 > press 1 > tell them everything.",
   enter:W=>W.after(900,()=>W.phone.notify("Call 1930",R.why,{a:"phone"})),on:t=>t==="ack"}
  :{id:"report",obj:via==="chakshu"?"Report the scammer's number on Chakshu":"File a complaint on the cyber crime portal",
   hint:(via==="chakshu"?"Phone > Browser > search ‘Chakshu’. Fill in the medium, the category and the scammer's number.":"Phone > Browser > search ‘cyber crime complaint’. Fill in the right category and the scammer's number.")+" The ‘Hint (G)’ button can fill in the form for you.",
   copy:[["Scammer's number / ID",S.num]],form:{url:pg,vals:via==="chakshu"?{cMed:String(R.med),cCat:String(R.ok),cNum:S.num,cDesc:"@sug"}:{pCat:String(R.ok),pNum:S.num,pDesc:"@sug"}},
   enter:W=>W.after(900,()=>W.phone.notify(via==="chakshu"?"Chakshu: report it":"cybercrime.gov.in",R.why,{a:"web",url:pg})),on:t=>t===(via==="chakshu"?"web:chakshu":"web:portal")};
 const C={id:c.id,title:c.title,headline:c.title,mins:3,need:NEED,npcs:[],quick:1,learn:L,
  reset(){},
  world:{hero:c.hero,plates:c.plates||{},places:c.places||{home:"Your home"},
   tod:{land:c.tod||"sunset",scam:c.tod||"sunset",learn:c.tod||"sunset",report:"dusk",settings:"dusk"},
   ch:{land:[c.tease,c.title],scam:["The scammer's move",S.ch||"Spot it, don't fall for it"],learn:["Understand",c.title+" — how it works"],report:["Report it",via==="1930"?"1930: the sooner, the safer":"Your report protects others"],settings:["The phone's armour","So it never happens again"]},
   boss:{winSub:c.winSub||"The scam net is broken",escaped:c.title}},
  phoneData(){const th={};if(chat)th.scam=thr();return {
   homeTip:c.tip||"Beware of unknown calls, links and apps. If money is gone, call 1930 at once.",
   missed:0,recents:[],contacts:(c.contacts||[]),threads:Object.assign(th,c.threads?c.threads():{}),files:{},
   bank:c.bank||{name:"Jan Seva Bank",acc:"XX4410",bal:48200,tx:[{n:"Salary credited",d:"On the 1st",a:32500}]},bankSettings:[],
   set:Object.fromEntries(c.set.map(s=>[s.k,false])),settings:JSON.parse(JSON.stringify(SET)),
   dial(num){if(isS(num))return {id:"scam2",name:S.num,col:"#7f1d1d",voice:S.voice,script:K.say1(["(No answer… the number is switched off)"],"callsus")};
    return K.std(num,{ivr:()=>({lost:true,tell:R.tell||"I have been cheated; I am giving the details."})})},
   web:{suggest:[via==="chakshu"?"Chakshu report":"Cyber crime complaint"],
    search(q){return /चक्षु|chakshu|संचार/i.test(q)?[K.pages.chakshuInfo,K.pages.portalInfo]:[K.pages.portalInfo,K.pages.chakshuInfo]},
    page(u){if(u==="chk")return K.chakshu({cats:["Fake government officer / police","KYC / bank / electricity","Job / loan / prize bait","Sextortion / blackmail","Other"],
      ok:R.via==="chakshu"?R.ok:4,isNum:isS,desc:R.desc,catHint:"Check the category again: what kind of fraud was this?"});
     if(u==="portal")return K.portal({title:R.title,cats:["Online financial fraud","Social media / fake profile","Blackmail / sextortion","Hacking / malware","Crime against women or children","Other cyber crime"],
      ok:R.via==="portal"?R.ok:5,catHint:"Check the category again: what kind of crime was this?",descId:"pDesc",desc:R.desc,done:R.done,
      fields:[{id:"pNum",label:"Scammer's number / ID",ph:"+91 …",check:v=>isS(v)?"":"The scammer's number is not right. Copy the number from ‘Hint (G)’ and press ‘Paste’."},
       {id:"pDesc",area:1,label:"What happened?",ph:"One or two sentences",check:v=>v.length<15?"Write at least one sentence in the description, or add the suggested description.":""}]});
     return null}}}},
  steps:[
   {id:"land",obj:c.land||"The story begins…",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
   {id:"scam",obj:S.obj,hint:S.hint||(chat?"Phone (P) > Messages > "+S.name+". Read the messages, then pick the right reply.":"The phone is ringing: press P to open the phone, listen to the call and pick the right answer. You can also cut the call."),
    enter:W=>W.after(1400,()=>startScam(W)),on:(t,d,W)=>chat?(d.id==="scam"&&(t==="msg:reply"&&d.ev==="safe"||t==="msg:block"||t==="msg:report")):((t==="call:end"||t==="call:decline")&&d.id==="scam")},
   {id:"learn",obj:"Understand: "+c.title+" — how it works",hint:"Listen to Cyber Dost and pick the right answer to the question.",enter:W=>W.after(chat?2600:900,()=>learn(W)),on:t=>t==="learn:ok"},
   repStep,
   {id:"settings",obj:"Turn on the phone's safety settings",hint:"Phone > Settings > "+apps.join(", ")+". Under each setting you will also find where it is on a real phone.",
    quick:{t:"Apply all the safety settings at once",fn:W=>W.applySet(ALL(),c.set.map(s=>s.t).join(", "))},
    enter:W=>W.after(700,()=>W.phone.notify("Safety shield","Now stop this fraud for good with your phone's settings",{a:"set"})),
    progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
    on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))}],
  any(t,d,W){
   if(t==="call:say"&&d.id==="scam"){if(d.ev==="bad")W.mistake("bad",S.badT,S.badFix);if(d.ev==="safe"&&!W.flags.safe){done(W);W.good(S.goodT||"Right decision: you did not fall into the scammer's trap.",25)}}
   if((t==="call:end"||t==="call:decline")&&d.id==="scam"&&d.by==="me"&&!W.flags.safe){done(W);W.good("You cut the scammer's call: exactly right! Cut unknown, threatening or tempting calls at once.",25)}
   if(t==="call:missed"&&d.id==="scam")W.after(1500,()=>ring(W));
   if(t==="msg:reply"&&d.id==="scam"){const th=W.phone.thread("scam");
    if(d.ev==="bad"){W.mistake("bad",S.badT,S.badFix);th.replies=[];send(W,S.push,2000);W.after(S.push.length*2000+900,()=>{th.replies=[{t:S.safe2||S.safe,ev:"safe"}];W.phone.render&&W.phone.render()})}
    if(d.ev==="safe"&&!W.flags.safe){done(W);th.replies=[];W.good(S.goodT||"Right decision: you did not fall into the scammer's trap.",25);send(W,S.end,1500)}}
   if((t==="msg:block"||t==="msg:report")&&d.id==="scam"&&!W.flags.safe){done(W);W.good("You blocked and reported the scammer: exactly right!",25)}
   if(t==="callsus")W.mistake("callsus","Called the scammer's number yourself","Do not contact the scammer again. Report the number directly.",3);
   if(t==="call:say"&&d.ev==="vague")W.mistake("vague","Gave 1930 incomplete details","Clearly give the amount, the time and the transaction details, so the money can be stopped.",3)},
  talk(){},
  quiz:[],loot:c.recap.map((x,i)=>["Clue "+(i+1),"Safety tip "+(i+1),x]),recap:c.recap};
 return C};

/* ---------------- K.story: a full story case (about 10-12 minutes) from data ----------------
   Chapters: the scene, the scam (call/video/chat), the pressure (threats in chat), a talk with family in the 3D town,
   checking with a trusted person by phone, the report, the phone settings, the cyber cell class with Inspector Meera,
   and the final raid with questions. Reuses K.quick for the phone, the report and the settings. */
K.story=c=>{const S=c.scam,P=c.press,F=c.fam,V=c.ver,B=c.boss,MEERA="Inspector Meera";
 const q=K.quick(Object.assign({},c,{learn:{text:"",q:"",opts:[]}})),QS=q.steps,chat=S.type==="chat";
 const byId=id=>QS.find(x=>x.id===id);
 const send=(W,lines,gap)=>lines.forEach((t,i)=>W.after(i*(gap||2200),()=>W.phone.typeMsg("scam",{text:t},1100)));
 const setR=(W,r)=>{W.phone.thread("scam").replies=r;W.phone.render&&W.phone.render()};
 const famDone=W=>{W.dialogClose();CJ.emit("famTalk",{})};
 const C=Object.assign({},q,{mins:11,quick:0,story:1,hook:c.hook,
  npcs:[{id:F.id,name:F.name,place:F.place||"home",at:F.at||[-2.2,.6],look:F.look,voice:F.voice||"m"},
   {id:"cyber",name:MEERA+" (Cyber Cell)",place:"cell",look:"police2",voice:"f"}].concat(c.npcs||[]),
  shield:c.shield?[c.shield]:null,
  world:Object.assign({},q.world,{places:Object.assign({home:"Your home",boss:B.place||"Scammers' den"},c.places||{}),
   tod:Object.assign({land:"sunset",scam:"sunset",press:"sunset",fam:"dusk",ver:"dusk",report:"dusk",settings:"night",cell:"night",boss:"night"},c.tod||{}),
   ch:Object.assign({},q.world.ch,{press:["Pressure",P.ch||"Fear and hurry: the scammer's two tricks"],fam:["Family support",F.ch||"Don't stay alone with your fear"],
    ver:["Check for yourself",V.ch||"The truth is one phone call away"],cell:["Cyber Cell",c.cellCh||"Meera ma'am's class: the signs of fraud"],boss:["Final raid",B.ch||"Scammers' den"]},c.ch||{}),
   boss:{name:B.name,short:B.short,look:B.look,cop:"cyber",hq:B.hq,raid:B.raid,inCap:B.inCap,inSub:B.inSub,shout:B.shout,taunts:B.taunts,
    arrestT:B.arrestT,arrestS:B.arrestS,arrestCap:B.arrestCap,copLine:B.copLine,winSub:c.winSub||"The scam net is broken",escaped:c.title}}),
  phoneData(){const d=q.phoneData();
   if(!d.threads.scam)d.threads.scam={id:"scam",name:S.name,num:S.num,col:S.col||"#7f1d1d",unknown:true,msgs:[],unread:0,last:0,replies:[]};
   d.contacts=[{name:V.name,num:V.num,col:V.col||"#0369a1"},{name:F.name,num:F.num||"+91 9•••• ••204",col:"#db2777"}].concat(d.contacts||[]);
   d.recents=c.recents||[];const dial=d.dial;
   d.dial=num=>{if(num===V.num)return {id:"ver",name:V.name,col:V.col||"#0369a1",voice:V.voice||"m",
     script:{start:"n1",nodes:{n1:{say:V.lines,opts:[{t:V.ask,go:"n2"}]},n2:{say:V.end,ev:"verok",end:true}}}};
    if(num===(F.num||"+91 9•••• ••204"))return {id:"famc",name:F.name,col:"#db2777",voice:F.voice||"m",script:K.say1([F.phone||"I'm at home, come over. Not on the phone, let's talk face to face."])};
    return dial(num)};
   return d},
  steps:[byId("land"),Object.assign({},byId("scam")),
   {id:"press",obj:P.obj,hint:P.hint||"Phone (P) > Messages > "+S.name+". Read the messages and choose your reply carefully. You can also block from ⋮.",
    enter:W=>W.after(1800,()=>{send(W,P.msgs);W.after(P.msgs.length*2200+700,()=>setR(W,[{t:P.safe,ev:"psafe"},{t:P.bad,ev:"pbad"}]))}),
    on:(t,d)=>d&&d.id==="scam"&&((t==="msg:reply"&&d.ev==="psafe")||t==="msg:block")},
   {id:"fam",obj:F.obj,place:F.place||"home",hint:F.hint||"‘Your home’ on the map. "+F.name+", go up and press E (on mobile, ‘Talk’).",on:t=>t==="famTalk",
    done:W=>{if(F.cine)W.cine(W.npcShot(F.id,F.cine[0],F.cine[1]))}},
   {id:"ver",obj:V.obj,hint:V.hint||"Phone > Contacts > ‘"+V.name+"’ > Call. Listen to everything.",
    enter:W=>W.after(900,()=>W.phone.notify(V.name,V.why||"Call yourself and learn the truth",{a:"phone"})),on:t=>t==="verok"},
   byId("report"),byId("settings"),
   {id:"cell",obj:"Go to the cyber cell and meet "+MEERA+" ",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map (auto: T). Press E there.",on:t=>t==="cellTalk"},
   {id:"boss",obj:"Final raid: "+B.obj,place:"boss",hint:"The den with the red light on the map (auto: T). "+B.short+", go near and press E, then answer 3 questions correctly.",on:t=>t==="boss:dead"}],
  any(t,d,W){q.any(t,d,W);
   if(t==="msg:reply"&&d.id==="scam"){
    if(d.ev==="pbad"){W.mistake("pbad",P.badT,P.badFix);setR(W,[]);send(W,P.push||[],2000);W.after((P.push||[]).length*2000+900,()=>setR(W,[{t:P.safe,ev:"psafe"}]))}
    if(d.ev==="psafe"){setR(W,[]);W.good(P.goodT||"Right! You didn't bow to fear.",25);send(W,P.end||[],1600)}}
   if(t==="msg:block"&&d.id==="scam"&&W.step()==="press")W.good("You blocked the scammer: exactly right!",20)},
  talk(id,W){const st=W.step();
   if(id===F.id){if(st==="fam")W.dialog(F.name,F.say,[
     {t:F.good,fn:()=>{W.good(F.goodT||"Telling your family takes the greatest courage.",20);W.dialog(F.name,F.after,[{t:F.next||"Come on, now let's check for ourselves.",fn:()=>famDone(W)}])}},
     {t:F.bad,fn:()=>{W.mistake("fam",F.badT,F.badFix,5);W.dialog(F.name,F.fix,[{t:F.good,fn:()=>W.dialog(F.name,F.after,[{t:F.next||"Come on, now let's check for ourselves.",fn:()=>famDone(W)}])}])}}]);
    else W.dialog(F.name,QS.findIndex(x=>x.id===st)<2?F.idle0||F.idle:F.idle,null)}
   if(id==="cyber"){if(st==="cell")W.dialog(MEERA,c.cell,[{t:"I'll come too.",fn:()=>W.lesson(()=>{CJ.emit("cellTalk",{});W.spawnBoss()})}]);
    else W.dialog(MEERA,"Hello. First file your complaint and secure your phone, then come.",null)}
   if(c.talk)c.talk(id,W,st)},
  quiz:c.quiz});
 C.steps.forEach(s=>{if(s.id==="scam"&&S.obj)s.obj=S.obj});
 return C};

/* phone settings used by the short cases: k key, app (settings screen), t title, sub why, real where it is on a real phone */
K.SQ={
 smsf:{k:"smsf",app:"Messaging app",t:"Turn on SMS spam protection",sub:"A warning on fake SMS and dangerous links, in advance",real:"Messages app > Settings > Spam protection > Enable spam protection"},
 dnd:{k:"dnd",app:"Phone app",t:"DND: block promotional calls and SMS",sub:"Fewer unwanted calls and messages, fewer chances for scammers",real:"SMS to 1909: FULLY BLOCK, or the TRAI DND app"},
 safeb:{k:"safeb",app:"Chrome browser",t:"Safe browsing (Enhanced protection)",sub:"A red warning before a fake website opens",real:"Chrome > Settings > Privacy and security > Safe Browsing > Enhanced protection"},
 silence:{k:"silence",app:"WhatsApp",t:"Silence unknown callers",sub:"Calls and video calls from unknown numbers will not ring",real:"WhatsApp > Settings > Privacy > Calls > Silence unknown callers"},
 spam:{k:"spam",app:"Phone app",t:"Caller ID and spam protection",sub:"A warning before a call from a fraud number",real:"Phone app > ⋮ > Settings > Caller ID & spam"},
 dp:{k:"dp",app:"WhatsApp",t:"Profile photo: my contacts only",sub:"Strangers cannot misuse your photo",real:"WhatsApp > Settings > Privacy > Profile photo > My contacts"},
 seen:{k:"seen",app:"WhatsApp",t:"Last seen and online: my contacts only",sub:"The scammer cannot see when you are online",real:"WhatsApp > Settings > Privacy > Last seen and online"},
 groups:{k:"groups",app:"WhatsApp",t:"Who can add me to groups: my contacts",sub:"Strangers cannot add you to ‘recruitment’ or ‘investment’ groups",real:"WhatsApp > Settings > Privacy > Groups > My contacts"},
 tsv:{k:"tsv",app:"WhatsApp",t:"Two-step verification (6-digit PIN)",sub:"Even if a code reaches someone, your account cannot be taken",real:"WhatsApp > Settings > Account > Two-step verification"},
 linked:{k:"linked",app:"WhatsApp",t:"Logged out of the unknown linked device",sub:"No other computer or phone can read your chats",real:"WhatsApp > Linked devices > unknown device > Log out"},
 applock:{k:"applock",app:"WhatsApp",t:"App lock with fingerprint",sub:"Even if someone else holds your phone, your chats stay closed",real:"WhatsApp > Settings > Privacy > App lock"},
 fblock:{k:"fblock",app:"Social media",t:"Profile lock",sub:"Strangers cannot see your photos, posts and friends",real:"Facebook > Profile > ⋯ > Lock profile"},
 friends:{k:"friends",app:"Social media",t:"Friends list: only me",sub:"The scammer cannot reach your friends and relatives",real:"Facebook > Settings > How people find and contact you > Friends list > Only me"},
 reqs:{k:"reqs",app:"Social media",t:"Friend requests: friends of friends only",sub:"Fake profiles cannot send you requests directly",real:"Facebook > Settings > How people find and contact you > Friend requests"},
 work:{k:"work",app:"Social media",t:"Remove your workplace and posting from your profile",sub:"Scammers pick targets by searching for profiles that say ‘Army’, ‘depot’ or ‘office’",real:"Facebook > Profile > Edit > Work > Only me"},
 posts:{k:"posts",app:"Social media",t:"Who can see posts: friends only",sub:"The enemy also reads posts open to ‘Everyone’",real:"Facebook > Settings > Posts > Who can see your future posts > Friends"},
 priv:{k:"priv",app:"Social media",t:"Make the account private",sub:"Only people you know see your photos, reels and voice",real:"Instagram > Settings > Account privacy > Private account"},
 dl:{k:"dl",app:"Social media",t:"Reel downloads off",sub:"Nobody can copy your face or voice from your reels",real:"Instagram > Settings > Sharing and reuse > Downloads: off"},
 tags:{k:"tags",app:"Social media",t:"Approval before tags",sub:"Nobody can tag you in a photo or place without your OK",real:"Facebook > Settings > Profile and tagging > Review tags"},
 geo:{k:"geo",app:"Camera",t:"Do not add location to photos",sub:"The hidden location in every photo is turned off",real:"Camera > Settings > Location tags: off (iPhone: Settings > Privacy > Location > Camera > Never)"},
 apk:{k:"apk",app:"Phone security",t:"Block installs of unknown apps",sub:"No app can sneak in from an APK file",real:"Settings > Apps > Special app access > Install unknown apps > Not allowed"},
 scan:{k:"scan",app:"Phone security",t:"Scan apps with Play Protect",sub:"The phone warns about and stops harmful apps",real:"Play Store > Profile > Play Protect > Scan apps"},
 upd:{k:"upd",app:"Phone security",t:"Auto-update for phone and apps",sub:"Every security patch is applied by itself",real:"Settings > System > Software update; Play Store > Auto-update apps"},
 perm:{k:"perm",app:"Phone security",t:"Cut app permissions (SMS, mic, screen)",sub:"Take SMS, mic and Accessibility away from apps that do not need them",real:"Settings > Privacy > Permission manager; Settings > Accessibility"},
 remote:{k:"remote",app:"Phone security",t:"Remove screen-share / remote apps",sub:"No stranger can see or control your screen",real:"Settings > Apps > (remote / screen-share app) > Uninstall"},
 simpin:{k:"simpin",app:"Phone security",t:"SIM card lock (SIM PIN)",sub:"Nobody can take out your SIM and use it in another phone",real:"Settings > Security > SIM card lock"},
 limit:{k:"limit",app:"Bank / UPI app",t:"Lower the daily UPI limit",sub:"Even if you are cheated, the loss stays small",real:"UPI app > Settings > Transaction limit"},
 alert:{k:"alert",app:"Bank / UPI app",t:"SMS and email alert for every transaction",sub:"You know at once when money leaves your account",real:"Bank app > Settings > Alerts"},
 card:{k:"card",app:"Bank / UPI app",t:"Card: online and international transactions off",sub:"Turn them on only when needed; keep the ATM limit low",real:"Bank app > Cards > Manage card > Online / International: off"},
 mail2fa:{k:"mail2fa",app:"Email",t:"2-step verification for email",sub:"Your account stays safe even if the password is stolen",real:"Google Account > Security > 2-Step Verification"},
 extwarn:{k:"extwarn",app:"Email",t:"Warning for outside and fake senders",sub:"A clear warning on fake addresses that use government names",real:"Gmail > Settings > keep the ‘Unverified sender’ warning on"}};
})();
