/* Cyber Jaal — in-game smartphone simulator.
   Reusable for every case: calls (voice/video/IVR), chat, files, browser, bank, settings.
   A case supplies data (contacts, threads, web pages, settings tree, call scripts). */
(function(){
const CJ=window.CJ=window.CJ||{};
const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const digits=s=>String(s==null?"":s).replace(/\D/g,"");
CJ.esc=esc;CJ.digits=digits;
const SP=()=>CJ.speed||1;
const now=()=>{const d=new Date();return String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0")};
CJ.now=now;

/* voice + sounds */
/* Voice-over: each speaker has a profile. Male/female voices are picked from the device's Hindi voices by name;
   if the device has only one Hindi voice, pitch and speed make the speakers sound different. */
CJ.voice=(function(){const SY=window.speechSynthesis;let VS=[],cur=null,Q=[];
 const FEM=/swara|kalpana|lekha|heera|aditi|veena|female|woman|zira|google\s*(हिन्दी|hindi)|neerja|ananya|kajal|priya/i,MAL=/madhur|hemant|rishi|prabhat|male|\bman\b|aarav|arjun|kunal|ravi/i;
 const load=()=>{try{VS=SY?SY.getVoices().filter(v=>/^hi/i.test(v.lang)):[]}catch(e){VS=[]}};load();if(SY&&SY.addEventListener)SY.addEventListener("voiceschanged",load);
 const pick=g=>{if(!VS.length)return null;const re=g==="m"?MAL:FEM,o=g==="m"?FEM:MAL;return VS.find(v=>re.test(v.name)&&!o.test(v.name))||(g==="m"?VS.find(v=>!FEM.test(v.name)):VS.find(v=>!MAL.test(v.name)))||VS[0]};
 /* g = gender, p = pitch, r = rate */
 const PR={nar:{g:"f",p:1.05,r:1.02,n:"सूत्रधार"},f:{g:"f",p:1.12,r:1,n:""},girl:{g:"f",p:1.32,r:1.06,n:""},m:{g:"m",p:.82,r:1,n:""},old:{g:"m",p:.68,r:.9,n:""},
  scam:{g:"m",p:.72,r:1.08,n:""},boss:{g:"m",p:.6,r:.96,n:""},ivr:{g:"f",p:1.02,r:.94,n:""},cop:{g:"m",p:.88,r:1,n:""}};
 const clean=t=>String(t).replace(/<[^>]+>/g," ").replace(/\([^)]*\)/g,"").replace(/[‘’“”]/g,"").replace(/\s+/g," ").trim();
 const V={on:true,profiles:PR,
  /* speak(text, profile, onEnd, {low, queue}) — low: skip if busy; queue: wait for the current line */
  speak(t,prof="nar",onEnd,o={}){const done=()=>{if(onEnd){const f=onEnd;onEnd=null;f()}};
   if(!this.on||!SY){done();return false}const s=clean(t);if(!s){done();return false}
   try{const busy=!!cur||SY.speaking;if(o.low&&busy)return false;if(o.queue&&busy){if(Q.length<4)Q.push([s,prof]);return true}if(!o.keep)Q=[];SY.cancel();const P=PR[prof]||PR.nar,u=new SpeechSynthesisUtterance(s);u.lang="hi-IN";const v=pick(P.g);if(v)u.voice=v;
    /* one shared voice: lean harder on pitch so male and female still differ */
    const same=VS.length<2||pick("m")===pick("f");u.pitch=same?P.p:(P.g==="m"?Math.min(1,P.p+.12):P.p);u.rate=P.r;
    u.onend=u.onerror=()=>{if(cur===u){cur=null;done();if(!cur&&Q.length){const q=Q.shift();setTimeout(()=>{if(!cur)V.speak(q[0],q[1],null,{keep:1})},250)}}};cur=u;SY.speak(u);return true}catch(e){done();return false}},
  stop(){cur=null;Q=[];try{SY&&SY.cancel()}catch(e){}},
  speaking(){try{return !!(SY&&SY.speaking)}catch(e){return false}}};
 return V})();
let AC=null;
function tone(f,d,v=.1,type="sine"){try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();const o=AC.createOscillator(),g=AC.createGain();o.type=type;o.frequency.value=f;g.gain.setValueAtTime(v,AC.currentTime);g.gain.exponentialRampToValueAtTime(.0001,AC.currentTime+d);o.connect(g).connect(AC.destination);o.start();o.stop(AC.currentTime+d+.02)}catch(e){}}
CJ.tone=tone;

const IC={
 phone:'<path d="M9 5h4l2 5-2.6 1.8a12 12 0 0 0 5.8 5.8L20 15l5 2v4a2.5 2.5 0 0 1-2.6 2.4C13 23 5 15 4.6 7.6A2.5 2.5 0 0 1 7 5z" fill="#fff"/>',
 msgs:'<path d="M6 6h16a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3h-9l-6 4v-4H6a3 3 0 0 1-3-3V9a3 3 0 0 1 3-3z" fill="#fff"/>',
 web:'<circle cx="14" cy="14" r="9.5" fill="none" stroke="#fff" stroke-width="2.2"/><path d="M4.5 14h19M14 4.5c4.5 4.5 4.5 14.5 0 19M14 4.5c-4.5 4.5-4.5 14.5 0 19" fill="none" stroke="#fff" stroke-width="2"/>',
 bank:'<path d="M3.5 11 14 4.5 24.5 11z" fill="#fff"/><rect x="6" y="12.5" width="3.2" height="8" fill="#fff"/><rect x="12.4" y="12.5" width="3.2" height="8" fill="#fff"/><rect x="18.8" y="12.5" width="3.2" height="8" fill="#fff"/><rect x="3.5" y="21.5" width="21" height="2.6" fill="#fff"/>',
 set:'<circle cx="14" cy="14" r="4" fill="none" stroke="#fff" stroke-width="2.6"/>'+[0,45,90,135].map(a=>`<rect x="12.3" y="3.5" width="3.4" height="21" rx="1" fill="#fff" transform="rotate(${a} 14 14)"/>`).join("")+'<circle cx="14" cy="14" r="7" fill="#fff"/><circle cx="14" cy="14" r="3.2" fill="#6b7280"/>',
 cam:'<rect x="3" y="8" width="15" height="12" rx="2" fill="#fff"/><path d="m18 12 7-4v12l-7-4z" fill="#fff"/>',
 end:'<path d="M3 15c6-5 16-5 22 0l-2.6 3.4-4.4-1.8v-3c-2.6-.8-5.4-.8-8 0v3l-4.4 1.8z" fill="#fff"/>',
 mic:'<rect x="10.5" y="4" width="7" height="12" rx="3.5" fill="#fff"/><path d="M7 13a7 7 0 0 0 14 0M14 20v4" stroke="#fff" stroke-width="2" fill="none"/>',
 spk:'<path d="M5 11h4l6-5v16l-6-5H5z" fill="#fff"/><path d="M18 10a5 5 0 0 1 0 8M20.5 7a9 9 0 0 1 0 14" stroke="#fff" stroke-width="2" fill="none"/>',
 kp:[0,1,2].map(r=>[0,1,2].map(c=>`<circle cx="${8+c*6}" cy="${8+r*6}" r="1.9" fill="#fff"/>`).join("")).join(""),
 share:'<rect x="4" y="5" width="20" height="14" rx="2" fill="none" stroke="#fff" stroke-width="2"/><path d="M14 16V9m-3.5 3L14 8.5l3.5 3.5M9 23h10" stroke="#fff" stroke-width="2" fill="none"/>'
};
const svg=(k,s=28)=>`<svg width="${s}" height="${s}" viewBox="0 0 28 28" aria-hidden="true">${IC[k]}</svg>`;
const APPS=[["phone","फोन","#16a34a"],["msgs","संदेश","#2563eb"],["web","ब्राउज़र","#ea580c"],["bank","बैंक","#7c3aed"],["set","सेटिंग्स","#6b7280"]];
const avatar=(name,col,big)=>`<span class="pav${big?" big":""}" style="background:${col||"#64748b"}">${esc(String(name||"?").replace(/^\+/,"").trim().charAt(0)||"?")}</span>`;
/* make tokens like UTR / account numbers tappable to copy */
const linkify=t=>esc(t).replace(/\b([A-Z0-9][A-Z0-9 ]{5,}[0-9])\b/g,(m)=>/\d{4}/.test(m.replace(/ /g,""))?`<span class="cpy" data-a="copy" data-v="${m.replace(/ /g,"")}">${m}</span>`:m);

CJ.makePhone=function(el,cb){
 const S={open:false,view:{a:"home"},stack:[],call:null,sheet:null,d:null,clip:"",dial:"",showBal:false};
 const emit=(t,d)=>cb.emit&&cb.emit(t,d||{});
 el.innerHTML=`<div class="pf" id="pf"><div class="psb"><span class="pclk"></span><span class="pnet">4G <b>▮▮▮▯</b> 82%</span></div><div class="pscr"></div><div class="pban hide"></div><div class="ptoast"></div><div class="pnav"><button data-a="back" aria-label="वापस">‹ वापस</button><button data-a="home" aria-label="होम">होम</button><button data-a="close" aria-label="फोन रखें">फोन रखें ✕</button></div></div>`;
 const scr=el.querySelector(".pscr"),pf=el.querySelector(".pf"),ban=el.querySelector(".pban"),tst=el.querySelector(".ptoast");
 const D=()=>S.d;
 function toast(t,ms=2600){tst.innerHTML=t;tst.classList.add("on");clearTimeout(toast.t);toast.t=setTimeout(()=>tst.classList.remove("on"),ms)}
 function badges(){if(!D())return 0;let n=Object.values(D().threads).reduce((a,t)=>a+t.unread,0)+D().missed;cb.onBadge&&cb.onBadge(n);return n}
 function go(v){S.stack.push(S.view);S.view=v;S.sheet=null;render()}
 function back(){if(S.call&&S.call.stage!=="ended")return;if(S.sheet){S.sheet=null;render();return}S.view=S.stack.pop()||{a:"home"};render()}
 function home(){S.stack=[];S.view={a:"home"};S.sheet=null;render()}
 function open(v){if(!S.open){S.open=true;el.classList.remove("hide");cb.onOpen&&cb.onOpen(true)}if(v){S.stack=[{a:"home"}];S.view=v}render()}
 function close(){if(S.call&&S.call.stage!=="ended"){toast("पहले कॉल काटें या उठाएँ");return}S.open=false;el.classList.add("hide");CJ.voice.stop();cb.onOpen&&cb.onOpen(false)}
 /* ---------- views ---------- */
 const head=(t,sub,extra="")=>`<div class="ah"><button class="ab" data-a="back" aria-label="वापस">‹</button><div class="at"><b>${t}</b>${sub?`<small>${sub}</small>`:""}</div>${extra}</div>`;
 const V={};
 V.home=()=>{const n=(id)=>id==="msgs"?Object.values(D().threads).reduce((a,t)=>a+t.unread,0):id==="phone"?D().missed:0;const d=new Date();
  return `<div class="hm"><div class="hclk">${now()}</div><div class="hdt">${d.toLocaleDateString("hi-IN",{weekday:"long",day:"numeric",month:"long"})}</div>
  <div class="hgrid">${APPS.map(a=>`<button class="happ" data-a="app" data-v="${a[0]}"><span class="hic" style="background:${a[2]}">${svg(a[0])}${n(a[0])?`<i>${n(a[0])}</i>`:""}</span>${a[1]}</button>`).join("")}</div>
  <div class="hdock">${D().homeTip||"टिप: अनजान नंबर से आई धमकी भरी कॉल पर घबराएँ नहीं।"}</div></div>`};
 V.phone=v=>{const tab=v.tab||"keypad";const tabs=`<div class="tabs">${[["keypad","कीपैड"],["recents","हाल की कॉल"],["contacts","संपर्क"]].map(t=>`<button data-a="tab" data-v="${t[0]}" class="${t[0]===tab?"on":""}">${t[1]}${t[0]==="recents"&&D().missed?` <i class="bd">${D().missed}</i>`:""}</button>`).join("")}</div>`;
  let b="";
  if(tab==="keypad")b=`<div class="dsp">${esc(S.dial)||"<span style='color:#9aa1ac'>नंबर डायल करें</span>"}</div><div class="kpd">${"123456789*0#".split("").map(k=>`<button data-a="key" data-v="${k}">${k}</button>`).join("")}</div><div class="kpa"><span></span><button class="cbg" data-a="dialcall" aria-label="कॉल करें">${svg("phone")}</button><button class="kdel" data-a="del" aria-label="मिटाएँ">⌫</button></div>`;
  if(tab==="recents"){D().missed=0;b=D().recents.length?D().recents.map((r,i)=>`<button class="li" data-a="recent" data-v="${i}">${avatar(r.name,r.col)}<span class="lt"><b style="${r.type==="missed"?"color:#dc2626":""}">${esc(r.name)}</b><small>${r.type==="missed"?"मिस्ड कॉल":r.type==="out"?"आउटगोइंग":"इनकमिंग"}${r.video?" · वीडियो":""} · ${esc(r.num)}</small></span><span class="lr">${r.t}</span></button>`).join(""):`<p class="emp">अभी कोई कॉल नहीं।</p>`;badges()}
  if(tab==="contacts")b=D().contacts.map((c,i)=>`<button class="li" data-a="ccall" data-v="${i}">${avatar(c.name,c.col)}<span class="lt"><b>${esc(c.name)}</b><small>${esc(c.sub||"मोबाइल")}</small></span><span class="lr" style="color:#16a34a">${svg("phone",20).replace(/#fff/g,"#16a34a")}</span></button>`).join("");
  return `<div class="ah"><div class="at"><b>फोन</b></div></div>${tabs}<div class="sc">${b}</div>`};
 V.recent=v=>{const r=D().recents[v.i];return head("कॉल विवरण")+`<div class="sc"><div class="det">${avatar(r.name,r.col,1)}<h4>${esc(r.name)}</h4><p class="num">${esc(r.num)}</p><p class="mut">${r.t} · ${r.type==="missed"?"मिस्ड कॉल":r.type==="out"?"आउटगोइंग":"इनकमिंग"}${r.dur?" · "+r.dur+" सेकंड":""}</p></div>
  <button class="li" data-a="callnum" data-v="${esc(r.num)}"><span class="lt"><b>कॉल करें</b></span></button><button class="li" data-a="copy" data-v="${esc(r.num)}"><span class="lt"><b>नंबर कॉपी करें</b><small>किसी फॉर्म में चिपकाने के लिए</small></span></button><button class="li" data-a="spam" data-v="${esc(r.num)}"><span class="lt"><b style="color:#dc2626">ब्लॉक करें और स्पैम रिपोर्ट करें</b></span></button></div>`};
 V.msgs=()=>`<div class="ah"><div class="at"><b>संदेश</b></div></div><div class="sc">${Object.values(D().threads).sort((a,b)=>b.last-a.last).map(t=>{const m=t.msgs[t.msgs.length-1]||{};return `<button class="li" data-a="thread" data-v="${t.id}">${avatar(t.name,t.col)}<span class="lt"><b>${esc(t.name)}${t.blocked?' <em class="tg">ब्लॉक</em>':""}</b><small>${esc(m.file?"फ़ाइल: "+m.file.name:m.text||"")}</small></span><span class="lr">${m.time||""}${t.unread?`<i class="bd">${t.unread}</i>`:""}</span></button>`}).join("")||`<p class="emp">कोई संदेश नहीं</p>`}</div>`;
 V.thread=v=>{const t=D().threads[v.id];t.unread=0;badges();
  const msgs=t.msgs.map(m=>`<div class="bub ${m.me?"me":""}">${m.file?`<button class="fcard" data-a="file" data-v="${m.file.id}"><span class="fic">${m.file.kind==="fir"?"PDF":"IMG"}</span><span><b>${esc(m.file.name)}</b><small>${esc(m.file.size||"1 पेज")} · खोलने के लिए टैप करें</small></span></button>`:""}${m.text?`<p>${linkify(m.text)}</p>`:""}${m.link?`<button class="lnk" data-a="link" data-v="${esc(m.link.url)}">${esc(m.link.text)}</button>`:""}<small>${m.time||""}${m.me?" ✓✓":""}</small></div>`).join("");
  const warn=t.unknown&&!t.blocked?`<div class="unk">यह नंबर आपके संपर्कों में नहीं है।<div><button data-a="block" data-v="${t.id}">ब्लॉक करें</button><button data-a="report" data-v="${t.id}">रिपोर्ट करें</button></div></div>`:"";
  return `<div class="ah"><button class="ab" data-a="back" aria-label="वापस">‹</button>${avatar(t.name,t.col)}<div class="at"><b>${esc(t.name)}</b><small>${t.typing?"टाइप कर रहे हैं…":esc(t.num)}</small></div><button class="ab" data-a="menu" data-v="${t.id}" aria-label="मेनू">⋮</button></div>
  <div class="sc chat">${warn}${msgs}${t.typing?`<div class="bub typ"><p>• • •</p></div>`:""}</div>
  <div class="cin">${t.blocked?`<p class="mut" style="text-align:center;width:100%">आपने इस संपर्क को ब्लॉक किया है${t.reported?" और रिपोर्ट किया है":""}।</p>`:`<div class="qr">${(t.replies||[]).map((r,i)=>`<button data-a="reply" data-v="${i}">${esc(r.t)}</button>`).join("")}</div><div class="fake">संदेश लिखें…</div>`}</div>`};
 V.file=v=>{const f=D().files[v.id];
  if(f.kind==="fir"){const n=f.lines.filter(l=>l[1]).length,got=Object.keys(f.found).filter(k=>f.lines[k][1]).length;
   return head(esc(f.name),`रेड फ्लैग मिले: ${got}/${n}`)+`<div class="sc" style="background:#525659;padding:12px"><div class="firdoc"><h4>प्रथम सूचना रिपोर्ट (FIR)</h4><p class="fs">CONFIDENTIAL · केवल अभियुक्त के लिए</p>${f.lines.map((l,i)=>`<button class="fl ${f.found[i]?(l[1]?"hit":"miss"):""}" data-a="fir" data-v="${i}">${l[0]}</button>`).join("")}<div class="stamp">SEAL</div></div><p class="fhelp">जो पंक्ति शक पैदा करे, उस पर टैप करें।</p></div>`}
  if(f.kind==="sms")return head(esc(f.name))+`<div class="sc" style="padding:14px"><div class="smsimg">${f.html}</div></div>`;
  return head(esc(f.name))+`<div class="sc" style="padding:14px">${f.html}</div>`};
 V.web=v=>{const W=D().web;let body="",bar=v.url||"";
  if(!v.url){body=`<div class="srch"><div class="slogo">खोज</div><form data-f="search"><input id="wq" placeholder="खोजें या वेब पता लिखें" autocomplete="off"><button class="sbtn">खोजें</button></form><div class="sug">${(W.suggest||[]).map(s=>`<button data-a="search" data-v="${esc(s)}">${esc(s)}</button>`).join("")}</div></div>`;bar="खोज"}
  else if(v.url.startsWith("q:")){const q=v.url.slice(2),res=W.search(q);bar="खोज: "+q;
   body=`<form data-f="search" class="rbar"><input id="wq" value="${esc(q)}" autocomplete="off"><button class="sbtn">खोजें</button></form>${res.map(r=>`<div class="wres">${r.ad?'<span class="adl">प्रायोजित</span>':""}<small>${esc(r.show)}</small><button class="rt" data-a="open" data-v="${esc(r.url)}">${esc(r.title)}</button><p>${r.desc}</p>${r.call?`<button class="rcall" data-a="callnum" data-v="${esc(r.call)}">${svg("phone",16)} कॉल करें ${esc(r.call)}</button>`:""}</div>`).join("")||"<p class='emp'>कोई परिणाम नहीं</p>"}`}
  else{const p=W.page(v.url)||{title:"पेज नहीं मिला",html:"<p class='emp'>यह पेज मौजूद नहीं है।</p>"};bar=p.show||v.url;body=`<div class="page">${p.html}</div>`;if(p.bind)S.after=r=>p.bind(r.querySelector(".page"),API);emit("web:open",{url:v.url})}
  return `<div class="wbar"><button class="ab" data-a="back" aria-label="वापस">‹</button><span class="wurl">${v.url&&!v.url.startsWith("q:")?'<svg class="lock" width="12" height="14" viewBox="0 0 12 14"><rect x="1" y="6" width="10" height="8" rx="1.5" fill="#15803d"/><path d="M3.5 6V4a2.5 2.5 0 0 1 5 0v2" stroke="#15803d" stroke-width="1.6" fill="none"/></svg>':""}${esc(bar)}</span><button class="ab" data-a="webhome" aria-label="नया खोज">⌂</button></div><div class="sc web">${body}</div>`};
 V.bank=()=>{const b=D().bank;return `<div class="ah bankh"><div class="at"><b>${esc(b.name)}</b><small>बचत खाता ${esc(b.acc)}</small></div></div><div class="sc"><div class="bal"><small>उपलब्ध बैलेंस</small><b>${S.showBal?"₹"+b.bal.toLocaleString("en-IN"):"₹ ••••••"}</b><button data-a="showbal">${S.showBal?"छिपाएँ":"बैलेंस देखें"}</button></div>
  <div class="bgrid"><button data-a="bsend">पैसे भेजें</button><button data-a="bset">कार्ड और सीमा</button></div><h5 class="sh">हाल के लेन-देन</h5>${b.tx.map(t=>`<div class="li"><span class="lt"><b>${esc(t.n)}</b><small>${esc(t.d)}</small></span><span class="lr" style="color:${t.a<0?"#dc2626":"#16a34a"}">${t.a<0?"−":"+"}₹${Math.abs(t.a).toLocaleString("en-IN")}</span></div>`).join("")}</div>`};
 const fld=(id,l,ph,val="")=>`<label class="fld">${l}<span><input id="${id}" value="${esc(val)}" placeholder="${esc(ph)}" autocomplete="off"><button type="button" data-a="paste" data-v="${id}">चिपकाएँ</button></span></label>`;
 V.bsend=()=>head("पैसे भेजें","RTGS / NEFT / IMPS")+`<div class="sc pad"><form data-f="bsend">${fld("bAcc","लाभार्थी खाता नंबर","खाता नंबर")}${fld("bIfsc","IFSC कोड","IFSC")}${fld("bName","लाभार्थी का नाम","नाम")}${fld("bAmt","राशि (₹)","0")}<button class="pbtn">आगे बढ़ें</button></form><p class="mut">सावधान: पुलिस, CBI या RBI कभी “जाँच” के लिए पैसे ट्रांसफर नहीं करवाते।</p></div>`;
 V.bpin=v=>head("लेन-देन PIN दर्ज करें")+`<div class="sc pad"><div class="cnf">₹${Number(v.amt).toLocaleString("en-IN")} → ${esc(v.name||v.acc)}<small>${esc(v.acc)} · ${esc(v.ifsc)}</small></div><div class="dsp">${"●".repeat(S.pin.length)||"<span style='color:#9aa1ac'>4 अंकों का PIN</span>"}</div><div class="kpd">${"123456789C0✓".split("").map(k=>`<button data-a="bpk" data-v="${k}">${k}</button>`).join("")}</div></div>`;
 V.bset=()=>{const s=D().set;return head("कार्ड और सीमा")+`<div class="sc">${(D().bankSettings||[]).map(it=>tog(it,s)).join("")}</div>`};
 function tog(it,s){return `<div class="li tg2"><span class="lt"><b>${it.t}</b><small>${it.sub||""}</small></span><button class="sw ${s[it.tog]?"on":""}" data-a="tog" data-v="${it.tog}" role="switch" aria-checked="${!!s[it.tog]}" aria-label="${esc(it.t)}"><i></i></button></div>`}
 V.set=v=>{const node=D().settings[v.k||"root"],s=D().set;
  return (v.k&&v.k!=="root"?head(node.title,node.sub):`<div class="ah"><div class="at"><b>${node.title}</b></div></div>`)+`<div class="sc">${node.items.map(it=>{
   if(it.tog)return tog(it,s);
   if(it.radio)return `<button class="li" data-a="radio" data-v="${it.radio}"><span class="lt"><b>${it.t}</b><small>${esc(it.opts[s[it.radio]]||"")}</small></span><span class="lr">›</span></button>`;
   if(it.pin)return `<button class="li" data-a="pinset" data-v="${it.pin}"><span class="lt"><b>${it.t}</b><small>${s[it.pin]?"चालू":"बंद"} · ${it.sub||""}</small></span><span class="lr">›</span></button>`;
   return `<button class="li" data-a="setgo" data-v="${it.go}"><span class="lt"><b>${it.t}</b><small>${it.sub||""}</small></span><span class="lr">›</span></button>`}).join("")}</div>`};
 V.radio=v=>{const it=findItem("radio",v.k),s=D().set;return head(it.t)+`<div class="sc">${it.desc?`<p class="mut pad">${it.desc}</p>`:""}${it.opts.map((o,i)=>`<button class="li" data-a="radioset" data-v="${v.k}|${i}"><span class="lt"><b>${o}</b></span><span class="rad ${s[v.k]===i?"on":""}"></span></button>`).join("")}</div>`};
 V.pin=v=>{const it=findItem("pin",v.k);return head(it.t)+`<div class="sc pad">${D().set[v.k]?`<p class="ok">टू-स्टेप वेरिफिकेशन चालू है।</p>`:`<p class="mut">${v.step===2?"PIN दोबारा डालकर पुष्टि करें":"एक 6 अंकों का PIN बनाएँ जिसे कोई अंदाज़ा न लगा सके (जन्मतिथि नहीं)।"}</p><div class="dsp">${"●".repeat(S.pin.length)||"<span style='color:#9aa1ac'>6 अंक</span>"}</div><div class="kpd">${"123456789C0✓".split("").map(k=>`<button data-a="pk" data-v="${k}">${k}</button>`).join("")}</div>`}</div>`};
 function findItem(kind,k){for(const n of Object.values(D().settings))for(const it of n.items)if(it[kind]===k)return it;return {t:k,opts:[]}}
 /* ---------- calls ---------- */
 function videoScene(c){return `<svg class="vsc" viewBox="0 0 300 420" preserveAspectRatio="xMidYMid slice"><rect width="300" height="420" fill="#1e3a5f"/><rect y="270" width="300" height="150" fill="#5b4632"/><circle cx="150" cy="95" r="62" fill="#284b77" stroke="#c9a54a" stroke-width="5"/><path d="m150 55 11 24 26 3-19 18 5 26-23-13-23 13 5-26-19-18 26-3z" fill="#c9a54a"/><rect x="20" y="40" width="40" height="150" fill="#ff9933" opacity=".7"/><rect x="20" y="90" width="40" height="50" fill="#fff" opacity=".7"/><rect x="20" y="140" width="40" height="50" fill="#138808" opacity=".7"/>
  <g class="ofc"><path d="M90 420c0-70 25-120 60-120s60 50 60 120z" fill="#b49a6a"/><rect x="140" y="290" width="20" height="22" fill="#c08a60"/><ellipse cx="150" cy="255" rx="34" ry="42" fill="#c68e5d"/><path d="M112 232c4-30 72-30 76 0z" fill="#3b4a2a"/><rect x="108" y="226" width="84" height="12" rx="5" fill="#2c3820"/><ellipse cx="137" cy="252" rx="4" ry="3" fill="#222"/><ellipse cx="163" cy="252" rx="4" ry="3" fill="#222"/><path d="M138 238h-12M174 238h-12" stroke="#222" stroke-width="3"/><ellipse class="mouth" cx="150" cy="278" rx="10" ry="3" fill="#7a2e2e"/><rect x="104" y="340" width="26" height="8" fill="#c9a54a"/><rect x="170" y="340" width="24" height="10" fill="#1e3a5f"/><text x="182" y="348" font-size="7" fill="#fff" text-anchor="middle">IPS</text></g>
  <rect x="0" y="380" width="300" height="40" fill="#0008"/><text x="12" y="405" font-size="14" fill="#ff4d4d" font-weight="700">● LIVE · DIGITAL ARREST · DO NOT DISCONNECT</text></svg>`}
 V.call=()=>{const c=S.call;
  if(c.stage==="incoming")return `<div class="cv ${c.kind}"><div class="cvt">${c.kind==="video"?"इनकमिंग वीडियो कॉल":"इनकमिंग कॉल"}</div>${avatar(c.name,c.col,1)}<div class="cvn">${esc(c.name)}</div><div class="cvl">${esc(c.label||c.num)}</div><div class="cvs">${c.note||""}</div><div class="cbtns"><button class="cbr" data-a="decline">${svg("end")}<span>काटें</span></button><button class="cbg" data-a="answer">${svg(c.kind==="video"?"cam":"phone")}<span>उठाएँ</span></button></div></div>`;
  if(c.stage==="outgoing")return `<div class="cv"><div class="cvt">कॉल किया जा रहा है…</div>${avatar(c.name,c.col,1)}<div class="cvn">${esc(c.name)}</div><div class="cvl">${esc(c.num)}</div><div class="cbtns one"><button class="cbr" data-a="end">${svg("end")}<span>काटें</span></button></div></div>`;
  if(c.stage==="ended")return `<div class="cv"><div class="cvt">कॉल समाप्त</div>${avatar(c.name,c.col,1)}<div class="cvn">${esc(c.name)}</div><div class="cvl">${c.dur||0} सेकंड</div></div>`;
  const n=c.script.nodes[c.node]||{};
  const lines=`<div class="ctr">${c.lines.map(l=>`<p class="${l.me?"me":""}">${l.me?"आप: ":""}${l.t}</p>`).join("")}${c.busy?`<p class="dots">• • •</p>`:""}</div>`;
  const opts=c.opts&&c.opts.length?`<div class="copt">${c.opts.map((o,i)=>`<button data-a="opt" data-v="${i}">${esc(o.t)}</button>`).join("")}</div>`:"";
  const kp=n.keypad&&!c.busy?`<div class="ckp"><div class="dsp dk">${esc(c.kp)||"<span>अंक दबाएँ</span>"}</div><div class="kpd dk">${"123456789*0#".split("").map(k=>`<button data-a="ckey" data-v="${k}">${k}</button>`).join("")}</div></div>`:"";
  const ctl=`<div class="cctl">${c.kind==="video"?`<button class="${c.cam?"on":""}" data-a="cam">${svg("cam",22)}<span>कैमरा ${c.cam?"चालू":"बंद"}</span></button><button data-a="share">${svg("share",22)}<span>स्क्रीन शेयर</span></button>`:`<button class="${c.mute?"on":""}" data-a="mute">${svg("mic",22)}<span>म्यूट</span></button><button class="${c.spk?"on":""}" data-a="spk">${svg("spk",22)}<span>स्पीकर</span></button>`}<button class="cbr" data-a="end">${svg("end",26)}<span>काटें</span></button></div>`;
  if(c.kind==="video")return `<div class="cv vid">${videoScene(c)}<div class="self">${c.cam?'<svg viewBox="0 0 60 80"><rect width="60" height="80" fill="#3a3f47"/><circle cx="30" cy="30" r="13" fill="#c68e5d"/><path d="M8 80c0-22 10-32 22-32s22 10 22 32z" fill="#6b6f3a"/></svg>':"<span>कैमरा बंद</span>"}</div><div class="vtop"><b>${esc(c.name)}</b><span class="ctm">00:00</span></div><div class="vbot">${lines}${opts}</div>${ctl}</div>`;
  return `<div class="cv act"><div class="cah">${avatar(c.name,c.col)}<div><b>${esc(c.name)}</b><small>${esc(c.num)} · <span class="ctm">00:00</span></small></div></div>${lines}${opts}${kp}${ctl}</div>`};
 function ringStart(){ringStop();pf.classList.add("vib");const r=()=>{tone(880,.3,.08);setTimeout(()=>tone(700,.3,.08),380)};r();S.ringI=setInterval(r,1700)}
 function ringStop(){clearInterval(S.ringI);pf.classList.remove("vib")}
 function ring(o){if(S.call&&S.call.stage!=="ended"){setTimeout(()=>ring(o),4000);return}
  S.call=Object.assign({stage:"incoming",kind:"voice",lines:[],kp:"",cam:true,reached:{},dir:"in"},o);open();ringStart();emit("call:ring",{id:o.id});
  const c=S.call;c.miss=setTimeout(()=>{if(S.call===c&&c.stage==="incoming"){ringStop();addRecent(c,"missed");D().missed++;S.call=null;render();badges();emit("call:missed",{id:c.id})}},30000)}
 function addRecent(c,type){D().recents.unshift({name:c.name,num:c.num,col:c.col,type,video:c.kind==="video",t:now(),dur:c.dur})}
 function dial(num,name){num=String(num).trim();if(!num)return;const r=D().dial(num)||{};
  S.call={id:r.id||"dial:"+digits(num),stage:"outgoing",kind:"voice",name:r.name||name||num,num,col:r.col,script:r.script,voice:r.voice,lines:[],kp:"",reached:{},dir:"out"};open();render();emit("call:out",{id:S.call.id,num});
  const c=S.call;let k=0;const rt=()=>{if(S.call!==c||c.stage!=="outgoing")return;tone(425,.8,.05);if(++k<3)setTimeout(rt,1500)};rt();
  setTimeout(()=>{if(S.call!==c||c.stage!=="outgoing")return;if(!c.script){c.script={start:"x",nodes:{x:{say:["यह नंबर मौजूद नहीं है। कृपया नंबर जाँचकर फिर से डायल करें।"],end:true}}}}c.stage="active";c.t0=Date.now();runNode(c.script.start)},3200*SP())}
 function runNode(id){const c=S.call;if(!c)return;const n=c.script.nodes[id];if(!n){endCall("them");return}c.node=id;c.reached[id]=1;c.opts=null;c.busy=true;c.kp="";if(n.ev)emit(n.ev,{id:c.id});emit("call:node",{id:c.id,node:id});
  const L=(typeof n.say==="function"?n.say():n.say)||[];let k=0;
  const step=()=>{if(S.call!==c||c.stage!=="active")return;if(k<L.length){const line=L[k];c.lines.push({t:line});render();k++;
    const base=(1100+String(line).length*48)*SP();let gone=false;const nx=()=>{if(gone)return;gone=true;clearTimeout(c.tm);c.tm=setTimeout(step,350*SP())};
    const talking=CJ.speed&&CJ.speed<1?false:CJ.voice.speak(line,c.voice||(c.script&&c.script.voice)||"m",nx);
    c.tm=setTimeout(nx,talking?Math.max(base,String(line).length*110+2500):base)}
   else{c.busy=false;if(n.end){render();c.tm=setTimeout(()=>endCall("them"),1400*SP())}else{c.opts=n.opts||[];render()}}};
  render();c.tm=setTimeout(step,500*SP())}
 function endCall(by){const c=S.call;if(!c||c.stage==="ended")return;clearTimeout(c.tm);clearTimeout(c.miss);CJ.voice.stop();ringStop();
  const wasIn=c.stage==="incoming";c.dur=c.t0?Math.round((Date.now()-c.t0)/1000):0;c.stage="ended";addRecent(c,c.dir==="out"?"out":wasIn?"missed":"in");render();
  emit(wasIn?"call:decline":"call:end",{id:c.id,by,dur:c.dur,node:c.node,reached:c.reached});
  setTimeout(()=>{if(S.call===c){S.call=null;render()}},1400)}
 setInterval(()=>{const c=S.call;el.querySelectorAll(".pclk").forEach(e=>e.textContent=now());if(c&&c.stage==="active"&&c.t0){const s=Math.round((Date.now()-c.t0)/1000),e=el.querySelector(".ctm");if(e)e.textContent=String(Math.floor(s/60)).padStart(2,"0")+":"+String(s%60).padStart(2,"0");
  if(c.kind==="video"&&c.cam&&s===25&&!c.longcam){c.longcam=1;emit("video:longcam",{id:c.id})}}},1000);
 /* ---------- sheet ---------- */
 function sheet(){const s=S.sheet;if(!s)return "";if(s.kind==="thread"){const t=D().threads[s.id];
  return `<div class="sht"><div class="shb"><b>${esc(t.name)}</b><button data-a="block" data-v="${t.id}">${t.blocked?"अनब्लॉक करें":"ब्लॉक करें"}</button><button data-a="report" data-v="${t.id}">रिपोर्ट करें</button><button data-a="blockrep" data-v="${t.id}" style="color:#dc2626">ब्लॉक करें और रिपोर्ट करें</button><button data-a="shclose">रद्द करें</button></div></div>`}return ""}
 /* ---------- render ---------- */
 function render(){if(!D())return;S.after=null;const v=S.view;const h=S.call?V.call():(V[v.a]||V.home)(v);scr.innerHTML=h+sheet();
  const sc=scr.querySelector(".chat,.ctr");if(sc)sc.scrollTop=sc.scrollHeight;if(S.after)S.after(scr);el.querySelectorAll(".pclk").forEach(e=>e.textContent=now());badges()}
 /* ---------- actions ---------- */
 const ACT={
  back,home,close,shclose:()=>{S.sheet=null;render()},
  app:v=>go({a:v}),tab:v=>{S.view.tab=v;render()},
  key:v=>{if(S.dial.length<16){S.dial+=v;tone(700+Number(v||5)*40,.08,.05)}render()},del:()=>{S.dial=S.dial.slice(0,-1);render()},
  dialcall:()=>{if(!S.dial)return toast("पहले नंबर डायल करें");const n=S.dial;S.dial="";dial(n)},
  recent:v=>go({a:"recent",i:+v}),callnum:v=>dial(v),ccall:v=>{const c=D().contacts[+v];dial(c.num,c.name)},
  copy:v=>{S.clip=v;toast("कॉपी किया गया: "+esc(v));emit("clip",{v})},
  spam:v=>{const t=Object.values(D().threads).find(t=>digits(t.num)===digits(v));if(t){t.blocked=t.reported=true}D().spam=D().spam||{};D().spam[digits(v)]=1;toast("नंबर ब्लॉक हुआ और स्पैम रिपोर्ट किया गया");emit("call:spam",{num:v});render()},
  thread:v=>go({a:"thread",id:v}),file:v=>{go({a:"file",id:v});emit("file:open",{id:v})},
  menu:v=>{S.sheet={kind:"thread",id:v};render()},
  block:v=>{const t=D().threads[v];t.blocked=!t.blocked;S.sheet=null;toast(t.blocked?"ब्लॉक किया गया। अब यह नंबर संदेश/कॉल नहीं कर पाएगा।":"अनब्लॉक किया गया");emit(t.blocked?"msg:block":"msg:unblock",{id:v});render()},
  report:v=>{const t=D().threads[v];t.reported=true;S.sheet=null;toast("रिपोर्ट भेजी गई। आख़िरी संदेश जाँच के लिए भेजे गए।");emit("msg:report",{id:v});render()},
  blockrep:v=>{const t=D().threads[v];t.blocked=t.reported=true;S.sheet=null;toast("ब्लॉक और रिपोर्ट किया गया");emit("msg:block",{id:v});emit("msg:report",{id:v});render()},
  reply:v=>{const t=D().threads[S.view.id],r=t.replies[+v];t.msgs.push({me:1,text:r.t,time:now()});t.last=Date.now();t.replies=r.keep?t.replies:t.replies.filter((x,i)=>i!==+v);render();emit("msg:reply",{id:t.id,ev:r.ev})},
  link:v=>emit("msg:link",{url:v}),
  fir:v=>{const f=D().files[S.view.id],i=+v,l=f.lines[i];if(f.found[i])return;f.found[i]=1;toast((l[1]?"<b style='color:#fca5a5'>रेड फ्लैग!</b> ":"<b style='color:#93c5fd'>यह रेड फ्लैग नहीं:</b> ")+l[2],5200);emit("file:tap",{id:S.view.id,i,flag:!!l[1]});
   if(f.lines.every((x,k)=>!x[1]||f.found[k])&&!f.done){f.done=1;emit("file:done",{id:S.view.id})}render()},
  search:v=>{go({a:"web",url:"q:"+v});emit("web:search",{q:v})},open:v=>go({a:"web",url:v}),webhome:()=>go({a:"web",url:""}),
  showbal:()=>{S.showBal=!S.showBal;render()},bsend:()=>go({a:"bsend"}),bset:()=>go({a:"bset"}),
  paste:v=>{const i=scr.querySelector("#"+v);if(!i)return;if(!S.clip)return toast("क्लिपबोर्ड खाली है। पहले कोई नंबर कॉपी करें।");i.value=S.clip;i.dispatchEvent(new Event("input",{bubbles:true}))},
  bpk:v=>{if(v==="C")S.pin="";else if(v==="✓"){if(S.pin.length<4)return toast("4 अंकों का PIN डालें");const d=S.view;const b=D().bank;b.bal-=Number(d.amt);b.tx.unshift({n:"→ "+(d.name||d.acc),d:"आज "+now()+" · RTGS",a:-Number(d.amt)});S.pin="";emit("bank:send",d);toast("₹"+Number(d.amt).toLocaleString("en-IN")+" भेजे गए");home();return}else if(S.pin.length<4)S.pin+=v;render()},
  tog:v=>{const s=D().set;s[v]=!s[v];const it=findItem("tog",v);const b=(D().bankSettings||[]).find(x=>x.tog===v);const real=(it&&it.real)||(b&&b.real);if(real)toast((s[v]?"चालू: ":"बंद: ")+"असली फोन में यहाँ मिलेगा → "+real,4200);emit("set",{k:v,v:s[v]});render()},
  setgo:v=>go({a:"set",k:v}),radio:v=>go({a:"radio",k:v}),
  radioset:v=>{const [k,i]=v.split("|");D().set[k]=+i;const it=findItem("radio",k);if(it.real)toast("असली फोन में: "+it.real,4200);emit("set",{k,v:+i});render()},
  pinset:v=>{S.pin="";go({a:"pin",k:v,step:1})},
  pk:v=>{const p=S.view;if(v==="C")S.pin="";else if(v==="✓"){if(S.pin.length<6)return toast("6 अंक डालें");if(p.step===1){p.first=S.pin;p.step=2;S.pin=""}else if(S.pin===p.first){D().set[p.k]=true;S.pin="";const it=findItem("pin",p.k);toast("टू-स्टेप वेरिफिकेशन चालू! "+(it.real?"असली फोन में → "+it.real:""),4200);emit("set",{k:p.k,v:true})}else{S.pin="";p.step=1;toast("PIN मेल नहीं खाया, फिर से बनाएँ")}}else if(S.pin.length<6)S.pin+=v;render()},
  answer:()=>{const c=S.call;if(!c)return;clearTimeout(c.miss);ringStop();c.stage="active";c.t0=Date.now();emit("call:answer",{id:c.id});runNode(c.script.start)},
  decline:()=>endCall("me"),end:()=>endCall("me"),
  opt:v=>{const c=S.call,o=c.opts[+v];c.lines.push({me:1,t:esc(o.t)});c.opts=null;emit("call:say",{id:c.id,ev:o.ev||""});render();c.tm=setTimeout(()=>runNode(o.go),700*SP())},
  ckey:v=>{const c=S.call,n=c.script.nodes[c.node];tone(900,.08,.05);if(v==="#"){const nx=n.keypad.check(c.kp,c);c.lines.push({me:1,t:"डायल किया: "+esc(c.kp||"-")});runNode(nx);return}if(c.kp.length<20)c.kp+=v;if(n.keypad.instant){const nx=n.keypad.check(c.kp,c);c.lines.push({me:1,t:"दबाया: "+esc(c.kp)});runNode(nx);return}render()},
  cam:()=>{const c=S.call;c.cam=!c.cam;emit("video:cam",{id:c.id,on:c.cam});render()},share:()=>{toast("स्क्रीन शेयर करने से ठग आपके बैंक ऐप और OTP देख सकते हैं!",4000);emit("video:share",{id:S.call.id})},
  mute:()=>{S.call.mute=!S.call.mute;render()},spk:()=>{S.call.spk=!S.call.spk;render()}
 };
 el.addEventListener("click",e=>{const a=e.target.closest("[data-a]");if(!a||!el.contains(a))return;e.preventDefault();const f=ACT[a.dataset.a];if(f)f(a.dataset.v,a)});
 el.addEventListener("submit",e=>{e.preventDefault();const f=e.target.dataset.f;
  if(f==="search"){const q=(e.target.querySelector("#wq").value||"").trim();if(q)ACT.search(q)}
  if(f==="bsend"){const g=id=>(scr.querySelector("#"+id).value||"").trim();const d={a:"bpin",acc:g("bAcc"),ifsc:g("bIfsc"),name:g("bName"),amt:digits(g("bAmt"))};if(!d.acc||!d.amt)return toast("खाता नंबर और राशि भरें");S.pin="";go(d)}});
 ban.addEventListener("click",()=>{const g=ban.dataset.go;ban.classList.add("hide");if(g){open(JSON.parse(g))}});
 const API={
  el,render,open,close,go,toast,ring,dial,end:()=>endCall("me"),
  isOpen:()=>S.open,inCall:()=>!!(S.call&&S.call.stage!=="ended"),get clip(){return S.clip},set clip(v){S.clip=v},state:S,
  setData(d){S.d=d;S.view={a:"home"};S.stack=[];S.call=null;S.sheet=null;S.dial="";S.clip="";S.showBal=false;ringStop();render()},
  thread(id){return S.d.threads[id]},
  notify(title,text,goView){ban.innerHTML=`<b>${title}</b><span>${text}</span>`;ban.dataset.go=goView?JSON.stringify(goView):"";ban.classList.remove("hide");tone(1250,.12,.07);setTimeout(()=>tone(1550,.14,.07),140);clearTimeout(ban.t);ban.t=setTimeout(()=>ban.classList.add("hide"),5200);cb.onNotify&&cb.onNotify(title,text,goView)},
  addMsg(id,m,silent){const t=S.d.threads[id];if(!t)return;if(t.blocked&&!m.me){emit("msg:dropped",{id});return}m.time=m.time||now();t.msgs.push(m);t.last=Date.now();
   const viewing=S.open&&!S.call&&S.view.a==="thread"&&S.view.id===id;if(!viewing&&!m.me){t.unread++;if(!silent)API.notify(t.name,m.file?"फ़ाइल: "+m.file.name:String(m.text||"").slice(0,70),{a:"thread",id})}if(S.open)render();badges()},
  typeMsg(id,m,ms=1800){const t=S.d.threads[id];if(!t||t.blocked)return API.addMsg(id,m);t.typing=true;if(S.open)render();setTimeout(()=>{t.typing=false;API.addMsg(id,m)},ms*SP())},
  badges
 };
 return API};
})();
