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
})();
