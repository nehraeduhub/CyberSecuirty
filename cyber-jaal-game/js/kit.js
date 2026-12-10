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
})();
