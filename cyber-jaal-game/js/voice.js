/* Cyber Jaal voice-over engine.
   1. Plays pre-recorded neural voice clips (packed in audio/v*.mp3, made offline by tools/voice) when one exists.
   2. Otherwise falls back to the device's own Hindi speech (speechSynthesis), with pitch/speed per speaker.
   Everything is free and works offline: no paid service, no API key.
   Speaker profiles: nar (narrator), f, girl, ivr (helpline), me (player), m, cop, scam, boss, old, boy (young man), fscam (woman caller on a phone line). */
(function(){
const CJ=window.CJ=window.CJ||{};

/* ---------- text: what is shown -> what is said ---------- */
const DG=["शून्य","एक","दो","तीन","चार","पाँच","छह","सात","आठ","नौ"];
const LT={A:"ए",B:"बी",C:"सी",D:"डी",E:"ई",F:"एफ",G:"जी",H:"एच",I:"आई",J:"जे",K:"के",L:"एल",M:"एम",N:"एन",O:"ओ",P:"पी",Q:"क्यू",R:"आर",S:"एस",T:"टी",U:"यू",V:"वी",W:"डब्ल्यू",X:"एक्स",Y:"वाई",Z:"ज़ेड"};
/* English words that appear in the game, written the way an Indian speaker says them */
const WORDS={digital:"डिजिटल",arrest:"अरेस्ट",mumbai:"मुंबई",police:"पुलिस",hq:"हेडक्वार्टर",cyber:"साइबर",crime:"क्राइम",cell:"सेल",helpline:"हेल्पलाइन",
 national:"नेशनल",safe:"सेफ",custody:"कस्टडी",verify:"वेरिफाई",case:"केस",apk:"ए पी के",pdf:"पी डी एफ",copy:"कॉपी",confidential:"कॉन्फिडेंशियल",
 settings:"सेटिंग्स",setting:"सेटिंग",privacy:"प्राइवेसी",calls:"कॉल्स",call:"कॉल",silence:"साइलेंस",unknown:"अननोन",callers:"कॉलर्स",caller:"कॉलर",whatsapp:"व्हाट्सऐप",
 account:"अकाउंट",two:"टू",step:"स्टेप",verification:"वेरिफिकेशन",profile:"प्रोफ़ाइल",photo:"फोटो",contacts:"कॉन्टैक्ट्स",my:"माय",security:"सिक्योरिटी",
 google:"गूगल",play:"प्ले",protect:"प्रोटेक्ट",scan:"स्कैन",apps:"ऐप्स",app:"ऐप",install:"इंस्टॉल",special:"स्पेशल",access:"एक्सेस",spam:"स्पैम",id:"आई डी",
 live:"लाइव",ok:"ओके",trai:"ट्राई",pin:"पिन",sms:"एस एम एस",otp:"ओ टी पी",utr:"यू टी आर",fir:"एफ आई आर",cbi:"सी बी आई",rbi:"आर बी आई",ips:"आई पी एस",ifsc:"आई एफ एस सी",
 rtgs:"आर टी जी एस",upi:"यू पी आई",kyc:"के वाई सी",phone:"फोन",mobile:"मोबाइल",online:"ऑनलाइन",chakshu:"चक्षु",sanchar:"संचार",saathi:"साथी",portal:"पोर्टल",
 rs:"रुपये",debited:"डेबिटेड",from:"फ्रॉम",on:"ऑन",by:"बाय",to:"टू",a:"ए",not:"नॉट",you:"यू",your:"योर",bank:"बैंक",cards:"कार्ड्स",card:"कार्ड",international:"इंटरनेशनल",
 usage:"यूसेज",manage:"मैनेज",block:"ब्लॉक",report:"रिपोर्ट",help:"हेल्प",xp:"एक्स पी",gold:"गोल्ड",honey:"हनी",trap:"ट्रैप",mission:"मिशन",wasd:"डब्ल्यू ए एस डी",
 shift:"शिफ्ट",enter:"एंटर",esc:"एस्केप",escape:"एस्केप",of:"ऑफ",the:"द",and:"एंड",or:"ऑर",help24x7:"हेल्प चौबीस घंटे",
 gov:"गव",in:"इन",com:"कॉम",www:"डब्ल्यू डब्ल्यू डब्ल्यू",cybercrime:"साइबर क्राइम",sancharsaathi:"संचार साथी",statepolice:"स्टेट पुलिस",cyberpolicehelp:"साइबर पुलिस हेल्प",
 battery:"बैटरी",space:"स्पेस",store:"स्टोर",with:"विद",optimization:"ऑप्टिमाइज़ेशन",android:"एंड्रॉयड",iphone:"आईफोन",ios:"आई ओ एस",dp:"डी पी",nehra:"नेहरा",rj:"आर जे"};
/* the game language: Hindi (default) or English, chosen on the start screen */
const EN=CJ.lang==="en";
const clean=t=>String(t==null?"":t).replace(/<br\s*\/?>/gi,"। ").replace(/<\/(p|div|li|h\d)>/gi,"। ").replace(/<[^>]+>/g," ").replace(/&nbsp;/g," ").replace(/&amp;/g,EN?" and ":"और").replace(/&[a-z]+;/g," ")
 .replace(/\([^)]*\)/g," ").replace(/[‘’“”"]/g,"").replace(/\s+/g," ").replace(/(।\s*)+/g,"। ").replace(/^[\s।]+|[\s।]+$/g,"").trim();
/* rupee amounts in Indian style: 845320 -> "8 लाख 45 हज़ार 3 सौ 20" (small numbers are read fine by any voice) */
const amt=n=>{n=+n;if(!n)return "शून्य";const o=[];const cr=Math.floor(n/1e7);n%=1e7;const l=Math.floor(n/1e5);n%=1e5;const h=Math.floor(n/1e3);n%=1e3;const sa=Math.floor(n/100);n%=100;
 if(cr)o.push(cr+" करोड़");if(l)o.push(l+" लाख");if(h)o.push(h+" हज़ार");if(sa)o.push(sa+" सौ");if(n)o.push(String(n));return o.join(" ")};
const digits=s=>s.replace(/\d/g,d=>" "+DG[+d]+" ");
function sayable(t){let s=clean(t);
 s=s.replace(/https?:\/\//gi,"").replace(/([A-Za-z0-9-]+)\.(?=[A-Za-z]{2,}\b)/g,"$1 डॉट ");
 s=s.replace(/\s*(>|→|›)\s*/g,", फिर, ").replace(/\s*[·|]\s*/g,", ").replace(/•/g,"").replace(/\+91/g,"प्लस नौ एक ").replace(/\+44/g,"प्लस चार चार ");
 s=s.replace(/X{3,}/g,"").replace(/([A-Za-z])-(?=[A-Za-z0-9])/g,"$1 ").replace(/24x7/gi,"चौबीस घंटे सातों दिन").replace(/Rs\.?\s*/g,"रुपये ").replace(/(\d)\.00\b/g,"$1");
 /* amounts keep their value; long numbers (phones, accounts, UTR, helplines) are read digit by digit */
 s=s.replace(/A\/c/g,"खाता").replace(/(?:₹|रुपये)\s*([\d,]+)(\s*(?:लाख|करोड़|हज़ार))?/g,(m,n,u)=>" "+(u?n.replace(/,/g,"")+u:amt(n.replace(/,/g,"")))+" रुपये ").replace(/\b\d{1,3}(?:,\d{2,3})+\b/g,m=>amt(m.replace(/,/g,"")));
 s=s.replace(/\d{3,}/g,m=>digits(m));
 s=s.replace(/[A-Za-z]+/g,w=>{const k=w.toLowerCase();if(WORDS[k])return WORDS[k];if(/^[A-Z]{1,6}$/.test(w)||w.length===1)return w.toUpperCase().split("").map(c=>LT[c]).join(" ");return w});
 return s.replace(/\s+/g," ").trim()}
/* English: numbers in Indian style (lakh, crore), long numbers digit by digit, short forms letter by letter */
const DGE=["zero","one","two","three","four","five","six","seven","eight","nine"];
const amtE=n=>{n=+n;if(!n)return "zero";const o=[];const cr=Math.floor(n/1e7);n%=1e7;const l=Math.floor(n/1e5);n%=1e5;const h=Math.floor(n/1e3);n%=1e3;
 if(cr)o.push("§"+cr+" crore");if(l)o.push("§"+l+" lakh");if(h)o.push("§"+h+" thousand");if(n)o.push("§"+n);return o.join(" ")};
const WE={PIN:"pin",LIVE:"live",OK:"okay",HQ:"headquarters",CONFIDENTIAL:"confidential",DIGITAL:"digital",ARREST:"arrest",NATIONAL:"national",SAFE:"safe",CUSTODY:"custody",
 REC:"rec",HD:"H D",IMPS:"I M P S",RTGS:"R T G S",NSCB:"N S C B",RATHORE:"Rathore",TRADERS:"traders",CYBER:"cyber",INDIA:"India",NEHRA:"Nehra"};
function sayableEn(t){let s=clean(t).replace(/।/g,".");
 s=s.replace(/https?:\/\//gi,"").replace(/([A-Za-z0-9-]+)\.(?=(?:gov|in|com|online|example|org)\b)/g,"$1 dot ");
 s=s.replace(/\s*(>|→|›)\s*/g,", then, ").replace(/\s*[·|]\s*/g,", ").replace(/[•‘’“”"]/g,"").replace(/\+91/g,"plus nine one ").replace(/\+44/g,"plus four four ");
 s=s.replace(/X{3,}/g,"").replace(/24x7/gi,"twenty four by seven").replace(/Rs\.?\s*/g,"rupees ").replace(/(\d)\.00\b/g,"$1").replace(/A\/c/g,"account");
 s=s.replace(/₹\s*([\d,]+)(\s*(?:lakh|crore|thousand))?/g,(m,n,u)=>" "+(u?n.replace(/,/g,"")+u:amtE(n.replace(/,/g,"")))+" rupees ").replace(/\b\d{1,3}(?:,\d{2,3})+\b/g,m=>amtE(m.replace(/,/g,"")));
 /* amounts are marked with § so they keep their value; phone, account, UTR and helpline numbers are read digit by digit (years stay) */
 s=s.replace(/§?\d{4,}|\b(?:112|100)\b/g,m=>m[0]==="§"||/^20\d\d$/.test(m)?m:m.split("").map(d=>DGE[+d]).join(" ")).replace(/§/g,"");
 s=s.replace(/\b[A-Z]{2,}\b/g,w=>WE[w]||w.split("").join(" "));
 return s.replace(/\s+/g," ").trim()}
const fnv=s=>{let h=0x811c9dc5;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return (h>>>0).toString(36)};
const keyOf=(prof,t)=>fnv(prof+"|"+clean(t));
CJ.clean=clean;CJ.sayable=EN?sayableEn:sayable;CJ.voiceKey=keyOf;

/* ---------- playback ---------- */
const SY=window.speechSynthesis;let VS=[];
const FEM=/samantha|victoria|karen|moira|tessa|susan|hazel|libby|sonia|neerja|swara|kalpana|lekha|heera|aditi|veena|female|woman|zira|google\s*(हिन्दी|hindi)|neerja|ananya|kajal|priya/i,MAL=/daniel|alex\b|fred|david|mark|george|ryan|prabhat|madhur|hemant|rishi|prabhat|male|\bman\b|aarav|arjun|kunal|ravi/i;
const load=()=>{try{VS=SY?SY.getVoices().filter(v=>EN?/^en/i.test(v.lang):/^hi/i.test(v.lang)):[];if(EN)VS.sort((a,b)=>/IN/i.test(b.lang)-/IN/i.test(a.lang))}catch(e){VS=[]}};load();if(SY&&SY.addEventListener)SY.addEventListener("voiceschanged",load);
const pick=g=>{if(!VS.length)return null;const re=g==="m"?MAL:FEM,o=g==="m"?FEM:MAL;return VS.find(v=>re.test(v.name)&&!o.test(v.name))||(g==="m"?VS.find(v=>!FEM.test(v.name)):VS.find(v=>!MAL.test(v.name)))||VS[0]};
const PR={nar:{g:"f",p:1.05,r:1.02},f:{g:"f",p:1.12,r:1},girl:{g:"f",p:1.32,r:1.06},ivr:{g:"f",p:1.02,r:.94},me:{g:"m",p:.95,r:1.02},mef:{g:"f",p:1.08,r:1.02},m:{g:"m",p:.82,r:1},
 cop:{g:"m",p:.88,r:1},old:{g:"m",p:.68,r:.9},scam:{g:"m",p:.72,r:1.08},boss:{g:"m",p:.6,r:.96},boy:{g:"m",p:1.12,r:1.08},fscam:{g:"f",p:.98,r:1.02}};
/* clips live in a few packs: CJ_AUDIO.clips lists "id:pack:offset:length"; a pack is fetched once, the first time one of its clips plays */
const CA=window.CJ_AUDIO||{},DIR=CA.dir||"audio/",PACKS=CA.packs||[],CLIP=new Map();
String(CA.clips||"").split(" ").forEach(e=>{const [id,p,o,l]=e.split(":");if(id&&PACKS[+p])CLIP.set(id,[+p,+o,+l])});
const CLIPS={has:id=>CLIP.has(id)},PB=[],CURL=new Map();
const packBlob=i=>PB[i]||(PB[i]=fetch(DIR+PACKS[i]).then(r=>{if(!r.ok)throw new Error("pack "+r.status);return r.blob()}).catch(e=>{PB[i]=null;throw e}));
const clipURL=id=>{if(CURL.has(id))return Promise.resolve(CURL.get(id));const [p,o,l]=CLIP.get(id);
 return packBlob(p).then(b=>{const u=URL.createObjectURL(b.slice(o,o+l,"audio/mpeg"));CURL.set(id,u);return u})};
const AU=typeof Audio!=="undefined"?new Audio():null;
/* mobile browsers only let audio play after a tap: unlock once on the first touch or key */
const unlock=()=>{removeEventListener("pointerdown",unlock,true);removeEventListener("keydown",unlock,true);
 try{if(AU&&!AU.src){AU.src="data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=";const p=AU.play();if(p&&p.catch)p.catch(()=>{})}}catch(e){}
 try{if(SY){const u=new SpeechSynthesisUtterance(" ");u.volume=0;SY.speak(u)}}catch(e){}};
addEventListener("pointerdown",unlock,true);addEventListener("keydown",unlock,true);

let cur=null,Q=[];
/* estimated speaking time of a line in seconds (used when the real length is not known) */
const est=t=>Math.max(.8,clean(t).length*.072/V.rate);
function ttsPart(text,prof,next,tok,op){if(!SY){next();return}try{const P=PR[prof]||PR.nar,u=new SpeechSynthesisUtterance(CJ.sayable(text));u.lang=EN?"en-IN":"hi-IN";const v=pick(P.g);if(v)u.voice=v;
  const same=VS.length<2||pick("m")===pick("f");u.pitch=same?P.p:(P.g==="m"?Math.min(1,P.p+.12):P.p);u.rate=P.r*V.rate;
  u.onstart=()=>{if(cur===tok)op(est(text))};u.onend=u.onerror=()=>{if(cur===tok)next()};SY.speak(u)}catch(e){next()}}
function clipPart(id,text,prof,next,tok,op){let fell=false;const fb=()=>{if(fell||cur!==tok)return;fell=true;ttsPart(text,prof,next,tok,op)};
 try{AU.onended=()=>{if(cur===tok&&!fell)next()};AU.onerror=fb;AU.onplaying=()=>{if(cur===tok&&!fell){AU.onplaying=null;op(isFinite(AU.duration)&&AU.duration>0?AU.duration/V.rate:est(text))}};
  clipURL(id).then(u=>{if(cur!==tok||fell)return;AU.src=u;AU.playbackRate=V.rate;const p=AU.play();if(p&&p.catch)p.catch(fb)},fb)}catch(e){fb()}}
/* Voice is used only where someone talks: phone calls, people you meet, and the final quiz.
   Plain narration ("nar") stays silent unless the caller marks it as part of a question-answer scene (o.qa). */
const V={on:true,dry:false,rate:1.1,profiles:PR,log:new Map(),est,
 has:(prof,t)=>CLIPS.has(keyOf(prof,t)),
 /* speak(text | [parts], profile, onEnd, {low, queue, keep, qa, onPart}) — low: skip if busy; queue: after the current line;
    qa: narration that belongs to a question-answer scene; onPart(i, seconds): called as part i starts, with its length */
 speak(t,prof="nar",onEnd,o={}){const done=()=>{if(onEnd){const f=onEnd;onEnd=null;f()}};
  if(prof==="me"&&CJ.meF)prof="mef";if(prof==="nar"&&!o.qa){done();return false}
  const parts=(Array.isArray(t)?t:[t]).map(clean).filter(Boolean);
  for(const p of parts){const k=prof+"|"+p;if(!this.log.has(k))this.log.set(k,{prof,text:p,id:keyOf(prof,p)})}
  if(!this.on||!parts.length){done();return false}
  if(this.dry){if(o.onPart)parts.forEach((p,i)=>o.onPart(i,.03));setTimeout(done,30);return true}
  const busy=this.speaking();if(o.low&&busy)return false;
  if(o.queue&&busy){if(Q.length<6)Q.push([parts,prof,o]);return true}
  if(!o.keep)Q=[];this._cut();
  const tok={};cur=tok;let i=0;
  const next=()=>{if(cur!==tok)return;if(i>=parts.length){cur=null;done();if(!cur&&Q.length){const q=Q.shift();setTimeout(()=>{if(!cur)V.speak(q[0],q[1],null,Object.assign({},q[2],{keep:1,queue:0}))},160)}return}
   const k=i,p=parts[i++],id=keyOf(prof,p),op=d=>{try{o.onPart&&o.onPart(k,d)}catch(e){}};if(AU&&CLIPS.has(id))clipPart(id,p,prof,next,tok,op);else ttsPart(p,prof,next,tok,op)};
  next();return true},
 _cut(){cur=null;try{if(AU){AU.onended=AU.onerror=null;AU.pause()}}catch(e){}try{SY&&SY.cancel()}catch(e){}},
 stop(){Q=[];this._cut()},
 speaking(){return !!cur}};
CJ.voice=V;

/* karaoke: words of el light up one by one over `secs` seconds, so the text keeps pace with the voice.
   secs===0 only prepares the words (all dim) and waits for the real start. */
CJ.karaoke=function(el,secs){if(!el)return;if(!el.dataset.kw){el.dataset.kw=1;const tw=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),ns=[];while(tw.nextNode())ns.push(tw.currentNode);
  for(const n of ns){if(!n.nodeValue.trim())continue;const f=document.createDocumentFragment();n.nodeValue.split(/(\s+)/).forEach(w=>{if(!w)return;if(/^\s+$/.test(w)){f.appendChild(document.createTextNode(w));return}const s=document.createElement("span");s.className="kw";s.textContent=w;f.appendChild(s)});n.parentNode.replaceChild(f,n)}}
 const ws=[...el.querySelectorAll(".kw")];el.classList.remove("kgo");if(secs===0)return;void el.offsetWidth;const per=Math.max(.02,(secs||est(el.textContent))/Math.max(1,ws.length));
 ws.forEach((w,i)=>w.style.transitionDelay=(i*per).toFixed(3)+"s");el.classList.add("kgo")};
})();
