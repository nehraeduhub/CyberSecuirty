/* Cyber Jaal — shared building blocks for cases 2 onwards:
   form fields, the practice banner, Chakshu and cybercrime-portal practice pages, the 1930 helpline,
   112/100 calls and common phone settings. Every form here is a practice simulation ("अभ्यास"):
   nothing typed is sent anywhere. Numbers used by the cases are fictional. */
(function(){
const CJ=window.CJ=window.CJ||{};
const dg=s=>CJ.digits(s);
const K=CJ.kit={};
K.dg=dg;
K.sel=(id,label,opts)=>`<label class="fld">${label}<select id="${id}"><option value="">— चुनें —</option>${opts.map((o,i)=>`<option value="${i}">${o}</option>`).join("")}</select></label>`;
K.inp=(id,label,ph)=>`<label class="fld">${label}<span><input id="${id}" placeholder="${ph}" autocomplete="off"><button type="button" data-a="paste" data-v="${id}">चिपकाएँ</button></span></label>`;
K.txt=(id,label,ph)=>`<label class="fld">${label}<textarea id="${id}" rows="3" placeholder="${ph}"></textarea></label>`;
K.PRACT=`<div class="prac">अभ्यास सिमुलेशन: यहाँ भरी जानकारी कहीं नहीं जाती। असली शिकायत के लिए असली वेबसाइट या 1930 का उपयोग करें।</div>`;
K.err=(f,m)=>{let e=f.querySelector(".ferr");if(!e){e=document.createElement("p");e.className="ferr";f.appendChild(e)}e.textContent=m;e.style.display=m?"block":"none";if(m)CJ.voice.speak(m,"nar")};
K.shown=r=>{const h=r.querySelector(".wp h3"),ps=[...r.querySelectorAll(".wp p")].filter(p=>!p.querySelector("b"));CJ.voice.speak([h?h.textContent:""].concat(ps.map(p=>p.textContent)),"nar")};
/* does a typed/pasted value match one of these numbers (last 10 digits) */
K.isNum=list=>s=>{const d=dg(s);return d.length>=5&&list.some(n=>{const x=dg(n);return d===x||d.endsWith(x.slice(-10))||x.endsWith(d.slice(-10))})};
K.say1=(lines,ev)=>({start:"n1",nodes:{n1:{say:lines,ev,end:true}}});

/* Chakshu (Sanchar Saathi) practice form: report a suspicious call/SMS/chat number */
K.chakshu=o=>({show:"sancharsaathi.gov.in/chakshu · अभ्यास",
 html:K.PRACT+`<div class="wp"><h3>चक्षु: संदिग्ध धोखाधड़ी संचार की रिपोर्ट</h3><form id="chkF">${K.sel("cMed","माध्यम",["कॉल","SMS","व्हाट्सऐप / मैसेज ऐप"])}${K.sel("cCat","धोखाधड़ी की श्रेणी",o.cats)}${K.inp("cNum","संदिग्ध नंबर","+91 …")}${K.txt("cDesc","विवरण","क्या हुआ? (कम से कम एक वाक्य)")}<button type="button" class="sbtn2" id="cSug">सुझाया गया विवरण जोड़ें</button><button class="pbtn">रिपोर्ट सबमिट करें</button></form></div>`,
 bind(r,api){const f=r.querySelector("#chkF");r.querySelector("#cSug").onclick=()=>{r.querySelector("#cDesc").value=o.desc};
  f.onsubmit=e=>{e.preventDefault();const v=id=>r.querySelector("#"+id).value.trim();
   if(v("cMed")==="")return K.err(f,"माध्यम चुनें।");if(+v("cCat")!==o.ok)return K.err(f,o.catHint||"श्रेणी दोबारा देखें।");
   if(!o.isNum(v("cNum")))return K.err(f,o.numHint||"संदिग्ध नंबर सही नहीं। फोन ऐप > हाल की कॉल में नंबर खोलकर ‘नंबर कॉपी करें’, फिर यहाँ ‘चिपकाएँ’।");
   if(v("cDesc").length<15)return K.err(f,"विवरण में कम से कम एक वाक्य लिखें या सुझाया गया विवरण जोड़ें।");
   K.err(f,"");r.innerHTML=K.PRACT+`<div class="wp"><h3 style="color:#15803d">रिपोर्ट दर्ज हो गई</h3><p>संदर्भ संख्या: <b>CHK-${Math.floor(1e6+Math.random()*9e6)}</b></p><p>दूरसंचार विभाग ऐसे नंबरों की जाँच करके उन्हें बंद करता है। आपकी एक रिपोर्ट कई लोगों को बचा सकती है।</p></div>`;K.shown(r);api.toast("चक्षु पर रिपोर्ट सबमिट हुई");CJ.emit("web:chakshu",{})}}});

/* National cybercrime portal practice form. fields: [{id,label,ph,check(value)->error text or "", area:true}] */
K.portal=o=>({show:"cybercrime.gov.in · अभ्यास",
 html:K.PRACT+`<div class="wp"><h3>${o.title||"साइबर अपराध की शिकायत दर्ज करें"}</h3><form id="porF">${K.sel("pCat","शिकायत की श्रेणी",o.cats)}${o.fields.map(x=>x.area?K.txt(x.id,x.label,x.ph):K.inp(x.id,x.label,x.ph)).join("")}${o.desc?`<button type="button" class="sbtn2" id="pSug">सुझाया गया विवरण जोड़ें</button>`:""}<button class="pbtn">शिकायत सबमिट करें</button></form><p class="mut">असली पोर्टल पर आप सबूत (स्क्रीनशॉट, चैट) अपलोड भी करते हैं।</p></div>`,
 bind(r,api){const f=r.querySelector("#porF"),sg=r.querySelector("#pSug");if(sg)sg.onclick=()=>{const a=r.querySelector("#"+o.descId);if(a)a.value=o.desc};
  f.onsubmit=e=>{e.preventDefault();const v=id=>r.querySelector("#"+id).value.trim();
   if(+v("pCat")!==o.ok||v("pCat")==="")return K.err(f,o.catHint);
   for(const x of o.fields){const m=x.check(v(x.id));if(m)return K.err(f,m)}
   K.err(f,"");r.innerHTML=K.PRACT+`<div class="wp"><h3 style="color:#15803d">शिकायत दर्ज हो गई</h3><p>शिकायत संख्या: <b>${new Date().getFullYear()}-CC-${Math.floor(1e5+Math.random()*9e5)}</b></p><p>${o.done||"पुलिस इस संख्या से जाँच करेगी। सबूत सुरक्षित रखें।"}</p></div>`;K.shown(r);api.toast("पोर्टल पर शिकायत सबमिट हुई");CJ.emit("web:portal",{})}}});

/* 1930 helpline. lost: money already gone? then a short report call that ends with an acknowledgement SMS (event "ack") */
K.ivr=o=>{o=o||{};if(!o.lost)return {start:"n1",nodes:{n1:{say:["राष्ट्रीय साइबर अपराध हेल्पलाइन 1930 में आपका स्वागत है।","अगर आपके साथ ऑनलाइन वित्तीय धोखाधड़ी हुई है, तो तुरंत बताएँ। पैसा नहीं गया हो, तो संदिग्ध नंबर की रिपोर्ट संचार साथी के ‘चक्षु’ पर करें, और दूसरे साइबर अपराध की शिकायत cybercrime.gov.in पर।"],end:true}}};
 return {start:"n1",nodes:{
  n1:{say:["राष्ट्रीय साइबर अपराध हेल्पलाइन 1930 में आपका स्वागत है।","ऑनलाइन वित्तीय धोखाधड़ी की शिकायत के लिए 1 दबाएँ।"],keypad:{instant:true,check:k=>k==="1"?"n2":"n1x"}},
  n1x:{say:["गलत विकल्प। वित्तीय धोखाधड़ी के लिए 1 दबाएँ।"],keypad:{instant:true,check:k=>k==="1"?"n2":"n1x"}},
  n2:{say:["कृपया प्रतीक्षा करें, आपकी कॉल अधिकारी को दी जा रही है।","नमस्ते, मैं साइबर हेल्पलाइन से बोल रही हूँ। किसके साथ, कितनी राशि की और कब धोखाधड़ी हुई?"],opts:[{t:o.tell,go:"n3"},{t:"पता नहीं… बस कुछ पैसे गए हैं।",go:"n2x",ev:"vague"}]},
  n2x:{say:["देर करने से पैसा आगे के खातों में चला जाता है। राशि, समय और लेन-देन का विवरण बताइए।"],opts:[{t:o.tell,go:"n3"}]},
  n3:{say:["धन्यवाद। हमने बैंक को यह राशि रोकने (होल्ड) का अनुरोध भेज दिया है।","आपकी पावती संख्या SMS से भेजी जा रही है। 24 घंटे के अंदर इसी पावती संख्या से साइबर अपराध पोर्टल पर पूरी शिकायत दर्ज करें।"],ev:"ack",end:true}}}};
K.c112={start:"n1",nodes:{n1:{say:["112 आपातकालीन सेवा। बताइए, आपकी क्या सहायता करें?"],opts:[{t:"मेरे साथ ऑनलाइन ठगी की कोशिश हो रही है।",go:"n2"}]},
 n2:{say:["घबराइए मत। किसी को पैसे, OTP या निजी जानकारी न दें। पैसा गया हो तो 1930 पर कॉल करें, और नज़दीकी थाने या साइबर सेल में शिकायत दें।"],end:true}}};
/* 112, 100 and 1930 for any case; returns null for other numbers */
K.std=(num,o={})=>{const d=dg(num);
 if(d==="112")return {id:"c112",name:"112 आपातकालीन सेवा",col:"#b91c1c",voice:"f",script:K.c112};
 if(d==="100")return {id:"c100",name:"पुलिस 100",col:"#b91c1c",voice:"ivr",script:K.say1(["अब पुलिस, फायर और एम्बुलेंस के लिए एक ही आपातकालीन नंबर 112 है। कृपया 112 डायल करें।"])};
 if(d==="1930")return {id:"c1930",name:"1930 साइबर हेल्पलाइन",col:"#0f766e",voice:"ivr",script:K.ivr(o.ivr&&o.ivr())};
 return null};
/* official-looking result pages shared by the cases */
K.pages={
 portalInfo:{title:"राष्ट्रीय साइबर अपराध रिपोर्टिंग पोर्टल: शिकायत दर्ज करें",show:"cybercrime.gov.in · अभ्यास",url:"portal",desc:"वित्तीय धोखाधड़ी, हैकिंग, सोशल मीडिया अपराध और ब्लैकमेल की ऑनलाइन शिकायत।"},
 chakshuInfo:{title:"संचार साथी: चक्षु पर संदिग्ध कॉल/मैसेज की रिपोर्ट करें",show:"sancharsaathi.gov.in · अभ्यास",url:"chk",desc:"धोखाधड़ी वाली कॉल, SMS या व्हाट्सऐप मैसेज की रिपोर्ट करें, भले ही पैसा न गया हो।"}};
/* common phone settings items */
K.S={
 silence:{t:"अनजान कॉलर्स को साइलेंट करें",sub:"अनजान नंबर की कॉल बजेगी नहीं, सिर्फ़ कॉल लिस्ट में दिखेगी",tog:"silence",real:"WhatsApp > Settings > Privacy > Calls > Silence unknown callers"},
 dp:{t:"प्रोफ़ाइल फोटो कौन देखे",radio:"dp",opts:["सभी","मेरे कॉन्टैक्ट्स","कोई नहीं"],desc:"ठग आपकी फोटो से नकली प्रोफ़ाइल और मॉर्फ्ड तस्वीरें बनाते हैं।",real:"WhatsApp > Settings > Privacy > Profile photo > My contacts"},
 about:{t:"‘अबाउट’ और स्टेटस कौन देखे",radio:"about",opts:["सभी","मेरे कॉन्टैक्ट्स"],desc:"आपकी निजी जानकारी अनजान लोगों को न दिखे।",real:"WhatsApp > Settings > Privacy > About > My contacts"},
 seen:{t:"लास्ट सीन और ऑनलाइन कौन देखे",radio:"seen",opts:["सभी","मेरे कॉन्टैक्ट्स","कोई नहीं"],desc:"ठग आपके ऑनलाइन रहने का समय देखकर सही वक़्त पर निशाना बनाते हैं।",real:"WhatsApp > Settings > Privacy > Last seen and online"},
 spam:{t:"कॉलर ID और स्पैम सुरक्षा",sub:"संदिग्ध/स्पैम कॉल पर चेतावनी दिखाएँ",tog:"spam",real:"Phone ऐप > ⋮ > Settings > Caller ID & spam"},
 twostep:{t:"टू-स्टेप वेरिफिकेशन",sub:"कोई आपका अकाउंट दूसरे फोन में न चला सके",pin:"twostep",real:"WhatsApp > Settings > Account > Two-step verification"}};

/* ---------------- short case (2–3 minutes) ----------------
   K.quick(config) builds a whole case from a little data. Four chapters after the opening scene:
   1. ठगी: the crime happens on the phone (a call, a video call or chat messages); the player picks what to do
   2. समझें: a short talk on how this crime works, and one question
   3. रिपोर्ट: 1930 helpline, Chakshu or the cybercrime portal (practice forms)
   4. सेटिंग्स: the phone settings that stop this crime
   The full story, the steps of the crime and the safety tips are in the case reel (js/reels.js), played after the case. */
K.face=`<svg class="vsc" viewBox="0 0 300 420" preserveAspectRatio="xMidYMid slice"><rect width="300" height="420" fill="#4a2c3f"/><rect y="300" width="300" height="120" fill="#2e1b28"/><path d="M80 420c0-90 30-130 70-130s70 40 70 130z" fill="#be185d"/><circle cx="150" cy="200" r="58" fill="#d9a07a"/><path d="M90 205c-6-80 126-80 120 0-10-40-30-54-60-54s-50 14-60 54z" fill="#1c1210"/><path d="M90 200c-10 60 0 100 10 120M210 200c10 60 0 100-10 120" stroke="#1c1210" stroke-width="16" fill="none"/><circle cx="130" cy="200" r="5" fill="#2b1b14"/><circle cx="170" cy="200" r="5" fill="#2b1b14"/><path class="mouth" d="M132 230q18 14 36 0" stroke="#7f1d1d" stroke-width="4" fill="none"/><circle cx="24" cy="24" r="7" fill="#ef4444"><animate attributeName="opacity" values="1;.2;1" dur="1s" repeatCount="indefinite"/></circle><text x="38" y="29" font-size="14" fill="#fff" font-weight="700">REC</text></svg>`;
K.quick=c=>{const S=c.scam,R=c.rep,L=c.learn,isS=K.isNum([S.num]),GURU="साइबर दोस्त";
 const NEED=c.set.map(s=>[s.k,s.t,st=>!!st[s.k]]);
 const apps=[...new Set(c.set.map(s=>s.app))],SET={root:{title:"सेटिंग्स",items:apps.map((a,i)=>({t:a,sub:c.set.filter(s=>s.app===a).map(s=>s.t).join(" · "),go:"a"+i}))}};
 apps.forEach((a,i)=>{SET["a"+i]={title:a,sub:"सेटिंग्स",items:c.set.filter(s=>s.app===a).map(s=>({t:s.t,sub:s.sub,tog:s.k,real:s.real}))}});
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
   else{W.mistake("quiz","गलत जवाब: "+o[0],o[2],3);W.dialog(GURU,o[2],[{t:"फिर से सोचता हूँ",fn:()=>ask(W)}],"f")}}})),"f");
 const learn=W=>{W.phone.close();W.dialog(GURU,L.text,[{t:"समझ गया, आगे बढ़ें",fn:()=>ask(W)}],"f")};
 /* report */
 const via=R.via,pg=via==="chakshu"?"chk":"portal";
 const repStep=via==="1930"?{id:"report",obj:"1930 पर कॉल करके तुरंत रिपोर्ट करें",hint:"फोन (P) > फोन ऐप > कीपैड > 1930 डायल करें > 1 दबाएँ > पूरी बात बताएँ।",
   enter:W=>W.after(900,()=>W.phone.notify("1930 पर कॉल करें",R.why,{a:"phone"})),on:t=>t==="ack"}
  :{id:"report",obj:via==="chakshu"?"चक्षु पर ठग के नंबर की रिपोर्ट करें":"साइबर अपराध पोर्टल पर शिकायत दर्ज करें",
   hint:(via==="chakshu"?"फोन > ब्राउज़र > ‘चक्षु’ खोजें। माध्यम, श्रेणी और ठग का नंबर भरें।":"फोन > ब्राउज़र > ‘साइबर अपराध शिकायत’ खोजें। सही श्रेणी और ठग का नंबर भरें।")+" ‘संकेत (G)’ बटन से फॉर्म अपने-आप भर सकता है।",
   copy:[["ठग का नंबर / ID",S.num]],form:{url:pg,vals:via==="chakshu"?{cMed:String(R.med),cCat:String(R.ok),cNum:S.num,cDesc:"@sug"}:{pCat:String(R.ok),pNum:S.num,pDesc:"@sug"}},
   enter:W=>W.after(900,()=>W.phone.notify(via==="chakshu"?"चक्षु: रिपोर्ट करें":"cybercrime.gov.in",R.why,{a:"web",url:pg})),on:t=>t===(via==="chakshu"?"web:chakshu":"web:portal")};
 const C={id:c.id,title:c.title,headline:c.title,mins:3,need:NEED,npcs:[],quick:1,learn:L,
  reset(){},
  world:{hero:c.hero,plates:c.plates||{},places:c.places||{home:"आपका घर"},
   tod:{land:c.tod||"sunset",scam:c.tod||"sunset",learn:c.tod||"sunset",report:"dusk",settings:"dusk"},
   ch:{land:[c.tease,c.title],scam:["ठगी की चाल",S.ch||"पहचानिए, फँसिए मत"],learn:["समझें",c.title+" कैसे होता है"],report:["रिपोर्ट करें",via==="1930"?"1930: जितनी जल्दी, उतना बचाव":"आपकी रिपोर्ट, दूसरों का बचाव"],settings:["फोन का कवच","यह ठगी दोबारा न हो"]},
   boss:{winSub:c.winSub||"ठगी का जाल टूट गया",escaped:c.title}},
  phoneData(){const th={};if(chat)th.scam=thr();return {
   homeTip:c.tip||"अनजान कॉल, लिंक और ऐप से सावधान। पैसा गया हो तो तुरंत 1930।",
   missed:0,recents:[],contacts:(c.contacts||[]),threads:Object.assign(th,c.threads?c.threads():{}),files:{},
   bank:c.bank||{name:"जन सेवा बैंक",acc:"XX4410",bal:48200,tx:[{n:"वेतन जमा",d:"1 तारीख",a:32500}]},bankSettings:[],
   set:Object.fromEntries(c.set.map(s=>[s.k,false])),settings:JSON.parse(JSON.stringify(SET)),
   dial(num){if(isS(num))return {id:"scam2",name:S.num,col:"#7f1d1d",voice:S.voice,script:K.say1(["(कोई जवाब नहीं… नंबर बंद है)"],"callsus")};
    return K.std(num,{ivr:()=>({lost:true,tell:R.tell||"मेरे साथ ठगी हुई है, विवरण दे रहा हूँ।"})})},
   web:{suggest:[via==="chakshu"?"चक्षु रिपोर्ट":"साइबर अपराध शिकायत"],
    search(q){return /चक्षु|chakshu|संचार/i.test(q)?[K.pages.chakshuInfo,K.pages.portalInfo]:[K.pages.portalInfo,K.pages.chakshuInfo]},
    page(u){if(u==="chk")return K.chakshu({cats:["फर्जी सरकारी अधिकारी / पुलिस","KYC / बैंक / बिजली","नौकरी / लोन / इनाम का लालच","सेक्सटॉर्शन / ब्लैकमेल","दूसरा"],
      ok:R.via==="chakshu"?R.ok:4,isNum:isS,desc:R.desc,catHint:"श्रेणी दोबारा देखें: यह ठगी किस तरह की थी?"});
     if(u==="portal")return K.portal({title:R.title,cats:["ऑनलाइन वित्तीय धोखाधड़ी","सोशल मीडिया / नकली प्रोफ़ाइल","ब्लैकमेल / सेक्सटॉर्शन","हैकिंग / मालवेयर","महिलाओं-बच्चों से जुड़ा अपराध","दूसरा साइबर अपराध"],
      ok:R.via==="portal"?R.ok:5,catHint:"श्रेणी दोबारा देखें: यह अपराध किस तरह का था?",descId:"pDesc",desc:R.desc,done:R.done,
      fields:[{id:"pNum",label:"ठग का नंबर / ID",ph:"+91 …",check:v=>isS(v)?"":"ठग का नंबर सही नहीं। ‘संकेत (G)’ से नंबर कॉपी करके ‘चिपकाएँ’ दबाएँ।"},
       {id:"pDesc",area:1,label:"क्या हुआ?",ph:"एक-दो वाक्य",check:v=>v.length<15?"विवरण में कम से कम एक वाक्य लिखें या सुझाया गया विवरण जोड़ें।":""}]});
     return null}}}},
  steps:[
   {id:"land",obj:c.land||"कहानी शुरू होती है…",hint:"दृश्य पूरा होने दें, या ‘आगे’ बटन दबाएँ।",on:t=>t==="world:land"},
   {id:"scam",obj:S.obj,hint:S.hint||(chat?"फोन (P) > संदेश > "+S.name+"। मैसेज पढ़ें, फिर सही जवाब चुनें।":"फोन बज रहा है: P दबाकर फोन खोलें, कॉल सुनें और सही जवाब चुनें। चाहें तो कॉल काट भी सकते हैं।"),
    enter:W=>W.after(1400,()=>startScam(W)),on:(t,d,W)=>chat?(d.id==="scam"&&(t==="msg:reply"&&d.ev==="safe"||t==="msg:block"||t==="msg:report")):((t==="call:end"||t==="call:decline")&&d.id==="scam")},
   {id:"learn",obj:"समझें: "+c.title+" कैसे होता है",hint:"साइबर दोस्त की बात सुनें और सवाल का सही जवाब चुनें।",enter:W=>W.after(chat?2600:900,()=>learn(W)),on:t=>t==="learn:ok"},
   repStep,
   {id:"settings",obj:"फोन की सुरक्षा सेटिंग्स चालू करें",hint:"फोन > सेटिंग्स > "+apps.join(", ")+"। हर सेटिंग के नीचे असली फोन का रास्ता भी लिखा है।",
    quick:{t:"सारी सुरक्षा सेटिंग्स एक साथ लगाएँ",fn:W=>W.applySet(ALL(),c.set.map(s=>s.t).join(", "))},
    enter:W=>W.after(700,()=>W.phone.notify("सुरक्षा कवच","अब फोन की सेटिंग्स से यह ठगी हमेशा के लिए रोकें",{a:"set"})),
    progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
    on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))}],
  any(t,d,W){
   if(t==="call:say"&&d.id==="scam"){if(d.ev==="bad")W.mistake("bad",S.badT,S.badFix);if(d.ev==="safe"&&!W.flags.safe){done(W);W.good(S.goodT||"सही फैसला: आप ठग के जाल में नहीं फँसे।",25)}}
   if((t==="call:end"||t==="call:decline")&&d.id==="scam"&&d.by==="me"&&!W.flags.safe){done(W);W.good("ठग की कॉल काट दी: बिल्कुल सही! अनजान, डराने या लालच देने वाली कॉल तुरंत काटें।",25)}
   if(t==="call:missed"&&d.id==="scam")W.after(1500,()=>ring(W));
   if(t==="msg:reply"&&d.id==="scam"){const th=W.phone.thread("scam");
    if(d.ev==="bad"){W.mistake("bad",S.badT,S.badFix);th.replies=[];send(W,S.push,2000);W.after(S.push.length*2000+900,()=>{th.replies=[{t:S.safe2||S.safe,ev:"safe"}];W.phone.render&&W.phone.render()})}
    if(d.ev==="safe"&&!W.flags.safe){done(W);th.replies=[];W.good(S.goodT||"सही फैसला: आप ठग के जाल में नहीं फँसे।",25);send(W,S.end,1500)}}
   if((t==="msg:block"||t==="msg:report")&&d.id==="scam"&&!W.flags.safe){done(W);W.good("ठग को ब्लॉक और रिपोर्ट किया: बिल्कुल सही!",25)}
   if(t==="callsus")W.mistake("callsus","ठग के नंबर पर खुद कॉल किया","ठग से दोबारा संपर्क न करें। सीधे रिपोर्ट करें।",3);
   if(t==="call:say"&&d.ev==="vague")W.mistake("vague","1930 पर अधूरी जानकारी दी","राशि, समय और लेन-देन का विवरण साफ़ बताएँ, ताकि पैसा रोका जा सके।",3)},
  talk(){},
  quiz:[],loot:c.recap.map((x,i)=>["सुराग "+(i+1),"बचाव का उपाय "+(i+1),x]),recap:c.recap};
 return C};

/* ---------------- K.story: a full story case (about 10-12 minutes) from data ----------------
   Chapters: the scene, the scam (call/video/chat), the pressure (threats in chat), a talk with family in the 3D town,
   checking with a trusted person by phone, the report, the phone settings, the cyber cell class with Inspector Meera,
   and the final raid with questions. Reuses K.quick for the phone, the report and the settings. */
K.story=c=>{const S=c.scam,P=c.press,F=c.fam,V=c.ver,B=c.boss,MEERA="इंस्पेक्टर मीरा";
 const q=K.quick(Object.assign({},c,{learn:{text:"",q:"",opts:[]}})),QS=q.steps,chat=S.type==="chat";
 const byId=id=>QS.find(x=>x.id===id);
 const send=(W,lines,gap)=>lines.forEach((t,i)=>W.after(i*(gap||2200),()=>W.phone.typeMsg("scam",{text:t},1100)));
 const setR=(W,r)=>{W.phone.thread("scam").replies=r;W.phone.render&&W.phone.render()};
 const famDone=W=>{W.dialogClose();CJ.emit("famTalk",{})};
 const C=Object.assign({},q,{mins:11,quick:0,story:1,hook:c.hook,
  npcs:[{id:F.id,name:F.name,place:F.place||"home",at:F.at||[-2.2,.6],look:F.look,voice:F.voice||"m"},
   {id:"cyber",name:MEERA+" (साइबर सेल)",place:"cell",look:"police2",voice:"f"}].concat(c.npcs||[]),
  shield:c.shield?[c.shield]:null,
  world:Object.assign({},q.world,{places:Object.assign({home:"आपका घर",boss:B.place||"ठगों का अड्डा"},c.places||{}),
   tod:Object.assign({land:"sunset",scam:"sunset",press:"sunset",fam:"dusk",ver:"dusk",report:"dusk",settings:"night",cell:"night",boss:"night"},c.tod||{}),
   ch:Object.assign({},q.world.ch,{press:["दबाव",P.ch||"डर और जल्दी: ठग की दो चालें"],fam:["अपनों का साथ",F.ch||"डर में अकेले न रहें"],
    ver:["खुद पुष्टि करें",V.ch||"सच एक फोन की दूरी पर है"],cell:["साइबर सेल",c.cellCh||"मीरा जी की क्लास: ठगी के संकेत"],boss:["फाइनल रेड",B.ch||"ठगों का अड्डा"]},c.ch||{}),
   boss:{name:B.name,short:B.short,look:B.look,cop:"cyber",hq:B.hq,raid:B.raid,inCap:B.inCap,inSub:B.inSub,shout:B.shout,taunts:B.taunts,
    arrestT:B.arrestT,arrestS:B.arrestS,arrestCap:B.arrestCap,copLine:B.copLine,winSub:c.winSub||"ठगी का जाल टूट गया",escaped:c.title}}),
  phoneData(){const d=q.phoneData();
   if(!d.threads.scam)d.threads.scam={id:"scam",name:S.name,num:S.num,col:S.col||"#7f1d1d",unknown:true,msgs:[],unread:0,last:0,replies:[]};
   d.contacts=[{name:V.name,num:V.num,col:V.col||"#0369a1"},{name:F.name,num:F.num||"+91 9•••• ••204",col:"#db2777"}].concat(d.contacts||[]);
   d.recents=c.recents||[];const dial=d.dial;
   d.dial=num=>{if(num===V.num)return {id:"ver",name:V.name,col:V.col||"#0369a1",voice:V.voice||"m",
     script:{start:"n1",nodes:{n1:{say:V.lines,opts:[{t:V.ask,go:"n2"}]},n2:{say:V.end,ev:"verok",end:true}}}};
    if(num===(F.num||"+91 9•••• ••204"))return {id:"famc",name:F.name,col:"#db2777",voice:F.voice||"m",script:K.say1([F.phone||"मैं घर पर ही हूँ, आ जाइए। फोन पर नहीं, आमने-सामने बात करते हैं।"])};
    return dial(num)};
   return d},
  steps:[byId("land"),Object.assign({},byId("scam")),
   {id:"press",obj:P.obj,hint:P.hint||"फोन (P) > संदेश > "+S.name+"। मैसेज पढ़ें और सोच-समझकर जवाब चुनें। चाहें तो ⋮ से ब्लॉक भी कर सकते हैं।",
    enter:W=>W.after(1800,()=>{send(W,P.msgs);W.after(P.msgs.length*2200+700,()=>setR(W,[{t:P.safe,ev:"psafe"},{t:P.bad,ev:"pbad"}]))}),
    on:(t,d)=>d&&d.id==="scam"&&((t==="msg:reply"&&d.ev==="psafe")||t==="msg:block")},
   {id:"fam",obj:F.obj,place:F.place||"home",hint:F.hint||"नक्शे पर ‘आपका घर’। "+F.name+" के पास जाकर E (मोबाइल पर ‘बात करें’) दबाएँ।",on:t=>t==="famTalk",
    done:W=>{if(F.cine)W.cine(W.npcShot(F.id,F.cine[0],F.cine[1]))}},
   {id:"ver",obj:V.obj,hint:V.hint||"फोन > संपर्क > ‘"+V.name+"’ > कॉल। पूरी बात सुनें।",
    enter:W=>W.after(900,()=>W.phone.notify(V.name,V.why||"खुद फोन करके सच जानें",{a:"phone"})),on:t=>t==="verok"},
   byId("report"),byId("settings"),
   {id:"cell",obj:"साइबर सेल जाकर "+MEERA+" से मिलें",place:"cell",hint:"नक्शे पर नीली रोशनी वाला ‘साइबर सेल’ (ऑटो: T)। वहाँ E दबाएँ।",on:t=>t==="cellTalk"},
   {id:"boss",obj:"फाइनल रेड: "+B.obj,place:"boss",hint:"नक्शे पर लाल रोशनी वाला अड्डा (ऑटो: T)। "+B.short+" के पास E दबाएँ और 3 सवालों के सही जवाब दें।",on:t=>t==="boss:dead"}],
  any(t,d,W){q.any(t,d,W);
   if(t==="msg:reply"&&d.id==="scam"){
    if(d.ev==="pbad"){W.mistake("pbad",P.badT,P.badFix);setR(W,[]);send(W,P.push||[],2000);W.after((P.push||[]).length*2000+900,()=>setR(W,[{t:P.safe,ev:"psafe"}]))}
    if(d.ev==="psafe"){setR(W,[]);W.good(P.goodT||"सही! डर के आगे झुके नहीं।",25);send(W,P.end||[],1600)}}
   if(t==="msg:block"&&d.id==="scam"&&W.step()==="press")W.good("ठग को ब्लॉक किया: बिल्कुल सही!",20)},
  talk(id,W){const st=W.step();
   if(id===F.id){if(st==="fam")W.dialog(F.name,F.say,[
     {t:F.good,fn:()=>{W.good(F.goodT||"अपनों को बताना सबसे बड़ी हिम्मत है।",20);W.dialog(F.name,F.after,[{t:F.next||"चलिए, अब खुद पुष्टि करते हैं।",fn:()=>famDone(W)}])}},
     {t:F.bad,fn:()=>{W.mistake("fam",F.badT,F.badFix,5);W.dialog(F.name,F.fix,[{t:F.good,fn:()=>W.dialog(F.name,F.after,[{t:F.next||"चलिए, अब खुद पुष्टि करते हैं।",fn:()=>famDone(W)}])}])}}]);
    else W.dialog(F.name,QS.findIndex(x=>x.id===st)<2?F.idle0||F.idle:F.idle,null)}
   if(id==="cyber"){if(st==="cell")W.dialog(MEERA,c.cell,[{t:"मैं भी चलूँगा।",fn:()=>W.lesson(()=>{CJ.emit("cellTalk",{});W.spawnBoss()})}]);
    else W.dialog(MEERA,"नमस्ते। पहले शिकायत दर्ज कीजिए और फोन सुरक्षित कीजिए, फिर आइए।",null)}
   if(c.talk)c.talk(id,W,st)},
  quiz:c.quiz});
 C.steps.forEach(s=>{if(s.id==="scam"&&S.obj)s.obj=S.obj});
 return C};

/* phone settings used by the short cases: k key, app (settings screen), t title, sub why, real where it is on a real phone */
K.SQ={
 smsf:{k:"smsf",app:"संदेश ऐप",t:"SMS स्पैम सुरक्षा चालू करें",sub:"फर्जी SMS और खतरनाक लिंक पर पहले ही चेतावनी",real:"Messages ऐप > Settings > Spam protection > Enable spam protection"},
 dnd:{k:"dnd",app:"फोन ऐप",t:"DND: प्रमोशनल कॉल और SMS बंद",sub:"अनचाहे कॉल-मैसेज कम, ठगों को मौका कम",real:"1909 पर SMS: FULLY BLOCK, या TRAI DND ऐप"},
 safeb:{k:"safeb",app:"Chrome ब्राउज़र",t:"सुरक्षित ब्राउज़िंग (Enhanced protection)",sub:"नकली वेबसाइट खुलने से पहले लाल चेतावनी",real:"Chrome > Settings > Privacy and security > Safe Browsing > Enhanced protection"},
 silence:{k:"silence",app:"WhatsApp",t:"अनजान कॉलर्स साइलेंट करें",sub:"अनजान नंबर की कॉल और वीडियो कॉल बजेगी नहीं",real:"WhatsApp > Settings > Privacy > Calls > Silence unknown callers"},
 spam:{k:"spam",app:"फोन ऐप",t:"कॉलर ID और स्पैम सुरक्षा",sub:"फ्रॉड नंबर की कॉल पर पहले ही चेतावनी",real:"Phone ऐप > ⋮ > Settings > Caller ID & spam"},
 dp:{k:"dp",app:"WhatsApp",t:"प्रोफ़ाइल फोटो: सिर्फ़ मेरे कॉन्टैक्ट्स",sub:"अनजान लोग आपकी फोटो का गलत इस्तेमाल न कर सकें",real:"WhatsApp > Settings > Privacy > Profile photo > My contacts"},
 seen:{k:"seen",app:"WhatsApp",t:"लास्ट सीन और ऑनलाइन: सिर्फ़ मेरे कॉन्टैक्ट्स",sub:"ठग यह न जान सके कि आप कब ऑनलाइन रहते हैं",real:"WhatsApp > Settings > Privacy > Last seen and online"},
 groups:{k:"groups",app:"WhatsApp",t:"ग्रुप में कौन जोड़े: मेरे कॉन्टैक्ट्स",sub:"अनजान लोग आपको ‘भर्ती’ या ‘निवेश’ ग्रुप में न जोड़ सकें",real:"WhatsApp > Settings > Privacy > Groups > My contacts"},
 tsv:{k:"tsv",app:"WhatsApp",t:"टू-स्टेप वेरिफिकेशन (6 अंकों का PIN)",sub:"कोड किसी को चला भी जाए, अकाउंट न छिने",real:"WhatsApp > Settings > Account > Two-step verification"},
 linked:{k:"linked",app:"WhatsApp",t:"अनजान लिंक्ड डिवाइस से लॉग आउट",sub:"कोई दूसरा कंप्यूटर या फोन आपकी चैट न पढ़ सके",real:"WhatsApp > Linked devices > अनजान डिवाइस > Log out"},
 applock:{k:"applock",app:"WhatsApp",t:"फिंगरप्रिंट से ऐप लॉक",sub:"फोन किसी और के हाथ में हो, तब भी चैट न खुले",real:"WhatsApp > Settings > Privacy > App lock"},
 fblock:{k:"fblock",app:"सोशल मीडिया",t:"प्रोफ़ाइल लॉक",sub:"अनजान लोग आपकी फोटो, पोस्ट और दोस्त न देख सकें",real:"Facebook > Profile > ⋯ > Lock profile"},
 friends:{k:"friends",app:"सोशल मीडिया",t:"फ्रेंड लिस्ट: सिर्फ़ मैं",sub:"ठग आपके दोस्तों और रिश्तेदारों तक न पहुँचे",real:"Facebook > Settings > How people find and contact you > Friends list > Only me"},
 reqs:{k:"reqs",app:"सोशल मीडिया",t:"फ्रेंड रिक्वेस्ट: सिर्फ़ फ्रेंड्स ऑफ़ फ्रेंड्स",sub:"अनजान नकली प्रोफ़ाइल सीधे रिक्वेस्ट न भेज सकें",real:"Facebook > Settings > How people find and contact you > Friend requests"},
 work:{k:"work",app:"सोशल मीडिया",t:"प्रोफ़ाइल से काम की जगह और पोस्टिंग हटाएँ",sub:"ठग ‘फौज’, ‘डिपो’ या ‘दफ़्तर’ लिखी प्रोफ़ाइल ढूँढकर ही निशाना चुनते हैं",real:"Facebook > Profile > Edit > Work > Only me"},
 posts:{k:"posts",app:"सोशल मीडिया",t:"पोस्ट कौन देखे: सिर्फ़ फ्रेंड्स",sub:"‘सभी’ के लिए खुली पोस्ट दुश्मन भी पढ़ता है",real:"Facebook > Settings > Posts > Who can see your future posts > Friends"},
 priv:{k:"priv",app:"सोशल मीडिया",t:"अकाउंट प्राइवेट करें",sub:"आपकी फोटो, रील्स और आवाज़ सिर्फ़ जानने वाले देखें",real:"Instagram > Settings > Account privacy > Private account"},
 dl:{k:"dl",app:"सोशल मीडिया",t:"रील्स डाउनलोड बंद",sub:"कोई आपकी रील से चेहरे या आवाज़ की नकल न बना सके",real:"Instagram > Settings > Sharing and reuse > Downloads: बंद"},
 tags:{k:"tags",app:"सोशल मीडिया",t:"टैग से पहले मंज़ूरी",sub:"आपकी मर्ज़ी के बिना कोई आपको फोटो या जगह पर टैग न करे",real:"Facebook > Settings > Profile and tagging > Review tags"},
 geo:{k:"geo",app:"कैमरा",t:"फोटो में लोकेशन न जोड़ें",sub:"हर फोटो में छिपी जगह की जानकारी बंद",real:"Camera > Settings > Location tags: बंद (iPhone: Settings > Privacy > Location > Camera > Never)"},
 apk:{k:"apk",app:"फोन सुरक्षा",t:"अनजान ऐप इंस्टॉल पर रोक",sub:"APK फाइल से कोई ऐप चुपके से न आए",real:"Settings > Apps > Special app access > Install unknown apps > Not allowed"},
 scan:{k:"scan",app:"फोन सुरक्षा",t:"Play Protect से ऐप स्कैन",sub:"खतरनाक ऐप पर फोन चेतावनी दे और रोके",real:"Play Store > Profile > Play Protect > Scan apps"},
 upd:{k:"upd",app:"फोन सुरक्षा",t:"फोन और ऐप्स का ऑटो-अपडेट",sub:"हर सुरक्षा पैच अपने-आप लगे",real:"Settings > System > Software update; Play Store > Auto-update apps"},
 perm:{k:"perm",app:"फोन सुरक्षा",t:"ऐप अनुमतियाँ कम करें (SMS, माइक, स्क्रीन)",sub:"जिस ऐप को ज़रूरत नहीं, उससे SMS, माइक और Accessibility छीन लें",real:"Settings > Privacy > Permission manager; Settings > Accessibility"},
 remote:{k:"remote",app:"फोन सुरक्षा",t:"स्क्रीन शेयर / रिमोट ऐप हटाएँ",sub:"अनजान व्यक्ति आपकी स्क्रीन देख या चला न सके",real:"Settings > Apps > (रिमोट/स्क्रीन शेयर ऐप) > Uninstall"},
 simpin:{k:"simpin",app:"फोन सुरक्षा",t:"SIM कार्ड लॉक (SIM PIN)",sub:"SIM निकालकर कोई दूसरे फोन में इस्तेमाल न कर सके",real:"Settings > Security > SIM card lock"},
 limit:{k:"limit",app:"बैंक / UPI ऐप",t:"रोज़ की UPI लिमिट कम करें",sub:"धोखा हो भी जाए, तो नुकसान सीमित रहे",real:"UPI ऐप > Settings > Transaction limit"},
 alert:{k:"alert",app:"बैंक / UPI ऐप",t:"हर लेन-देन का SMS और ईमेल अलर्ट",sub:"खाते से पैसा जाते ही तुरंत पता चले",real:"बैंक ऐप > Settings > Alerts"},
 card:{k:"card",app:"बैंक / UPI ऐप",t:"कार्ड: ऑनलाइन और विदेशी लेन-देन बंद",sub:"ज़रूरत पर ही चालू करें; ATM लिमिट कम रखें",real:"बैंक ऐप > Cards > Manage card > Online / International: बंद"},
 mail2fa:{k:"mail2fa",app:"ईमेल",t:"ईमेल में 2-स्टेप वेरिफिकेशन",sub:"पासवर्ड चोरी हो जाए, तब भी अकाउंट सुरक्षित",real:"Google Account > Security > 2-Step Verification"},
 extwarn:{k:"extwarn",app:"ईमेल",t:"बाहरी और नकली भेजने वाले की चेतावनी",sub:"सरकारी नाम वाले नकली पते पर साफ़ चेतावनी दिखे",real:"Gmail > Settings > ‘Unverified sender’ चेतावनी चालू रखें"}};
})();
