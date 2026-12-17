/* Cyber Jaal: the phone-settings guide shown after a case. It tells the player, step by step, which settings to turn on
   in their own (real) phone for the crime they just saw, on Android and on iPhone, with a checklist they can tick.
   CJ.guide.open(caseNumber, {onClose})   CJ.guide.has(caseNumber)   CJ.guide.done(caseNumber) -> [ticked, total]
   Menu names change a little between phone makers and app versions, so the guide says so. */
(function(){
const CJ=window.CJ=window.CJ||{};const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
/* every setting: t title, w why it helps, a Android steps, i iPhone steps (steps are separated by ›) */
const S={
smsf:{t:"SMS स्पैम सुरक्षा चालू करें",w:"फर्जी SMS और उनमें आए खतरनाक लिंक पर फोन पहले ही चेतावनी देता है।",
 a:"Messages ऐप › प्रोफ़ाइल फोटो › Messages settings › Protection & safety › Spam protection: चालू",i:"Settings › Apps › Messages › Unknown & Spam › Filter Unknown Senders: चालू"},
dnd:{t:"DND चालू करें: प्रमोशनल कॉल और SMS बंद",w:"अनचाहे कॉल और मैसेज कम होंगे, तो ठगी वाले भी कम पहुँचेंगे। कोई स्पैम आए तो उसी से रिपोर्ट भी कर सकते हैं।",
 a:"1909 पर SMS भेजें: FULLY BLOCK (या TRAI DND ऐप से)",i:"1909 पर SMS भेजें: FULLY BLOCK (या TRAI DND ऐप से)"},
safeb:{t:"ब्राउज़र में सुरक्षित ब्राउज़िंग चालू करें",w:"नकली बैंक या ईमेल पेज खुलने से पहले ब्राउज़र लाल चेतावनी दिखाता है।",
 a:"Chrome › ⋮ › Settings › Privacy and security › Safe Browsing › Enhanced protection",i:"Settings › Apps › Safari › Fraudulent Website Warning: चालू"},
silent:{t:"अनजान कॉलर्स साइलेंट करें",w:"अनजान नंबर की कॉल बिना घंटी के आएगी, ठग की वीडियो कॉल अचानक नहीं उठेगी।",
 a:"WhatsApp › ⋮ › Settings › Privacy › Calls › Silence unknown callers: चालू",i:"WhatsApp › Settings › Privacy › Calls › Silence Unknown Callers: चालू"},
spam:{t:"कॉलर ID और स्पैम सुरक्षा चालू करें",w:"फ्रॉड नंबर से कॉल आने पर फोन पहले ही चेतावनी देता है।",
 a:"Phone ऐप › ⋮ › Settings › Caller ID & spam › Filter spam calls: चालू",i:"Settings › Apps › Phone › Silence Unknown Callers: चालू (पुराने iOS में Settings › Phone)"},
dp:{t:"प्रोफ़ाइल फोटो सिर्फ़ कॉन्टैक्ट्स को",w:"अनजान लोग आपकी फोटो लेकर नकली वीडियो या प्रोफ़ाइल नहीं बना पाएँगे।",
 a:"WhatsApp › ⋮ › Settings › Privacy › Profile photo › My contacts",i:"WhatsApp › Settings › Privacy › Profile Photo › My Contacts"},
about:{t:"‘अबाउट’ सिर्फ़ कॉन्टैक्ट्स को",w:"आपकी निजी जानकारी अनजान नंबरों को नहीं दिखेगी।",
 a:"WhatsApp › ⋮ › Settings › Privacy › About › My contacts",i:"WhatsApp › Settings › Privacy › About › My Contacts"},
seen:{t:"लास्ट सीन सिर्फ़ कॉन्टैक्ट्स को",w:"ठग यह नहीं जान पाएगा कि आप कब ऑनलाइन रहते हैं।",
 a:"WhatsApp › ⋮ › Settings › Privacy › Last seen and online › My contacts",i:"WhatsApp › Settings › Privacy › Last Seen & Online › My Contacts"},
tsv:{t:"टू-स्टेप वेरिफिकेशन (6 अंकों का PIN) चालू करें",w:"OTP चला भी जाए, तो भी PIN के बिना कोई आपका WhatsApp नहीं ले पाएगा।",
 a:"WhatsApp › ⋮ › Settings › Account › Two-step verification › Turn on › 6 अंकों का PIN",i:"WhatsApp › Settings › Account › Two-Step Verification › Turn On › 6 अंकों का PIN"},
linked:{t:"लिंक्ड डिवाइस जाँचें",w:"कोई अनजान कंप्यूटर या फोन दिखे, तो उस पर टैप करके Log out करें।",
 a:"WhatsApp › ⋮ › Linked devices",i:"WhatsApp › Settings › Linked Devices"},
email:{t:"रिकवरी ईमेल जोड़ें",w:"PIN भूल जाएँ या अकाउंट छिने, तो ईमेल से वापस मिल सकेगा।",
 a:"WhatsApp › ⋮ › Settings › Account › Email address › Add email",i:"WhatsApp › Settings › Account › Email Address › Add Email"},
secnot:{t:"सिक्योरिटी नोटिफ़िकेशन चालू करें",w:"किसी दोस्त का सिक्योरिटी कोड बदले तो आपको पता चल जाएगा।",
 a:"WhatsApp › ⋮ › Settings › Account › Security notifications: चालू",i:"WhatsApp › Settings › Account › Security Notifications: चालू"},
applock:{t:"फिंगरप्रिंट या फेस से ऐप लॉक करें",w:"फोन किसी के हाथ लग जाए, तब भी चैट नहीं खुलेगी।",
 a:"WhatsApp › ⋮ › Settings › Privacy › App lock › Unlock with biometric: चालू",i:"WhatsApp › Settings › Privacy › Screen Lock › Require Face ID / Touch ID"},
apk:{t:"अनजान स्रोत से ऐप इंस्टॉल बंद रखें",w:"ठग की भेजी APK फाइल फोन में चुपके से नहीं घुस पाएगी।",
 a:"Settings › Apps › Special app access › Install unknown apps › हर ऐप: Not allowed",i:"iPhone पर App Store के बाहर से ऐप नहीं आते। कोई ‘प्रोफ़ाइल’ इंस्टॉल करने को कहे, तो मना करें।"},
bank:{t:"बैंक/UPI ऐप में लिमिट और अलर्ट",w:"धोखे से पैसा भेजने पर भी नुकसान सीमित रहेगा, और हर लेन-देन का मैसेज तुरंत आएगा।",
 a:"अपना बैंक या UPI ऐप › Settings / Manage › Transaction limit कम करें › SMS और ईमेल अलर्ट चालू",i:"अपना बैंक या UPI ऐप › Settings / Manage › Transaction limit कम करें › SMS और ईमेल अलर्ट चालू"},
chakshu:{t:"संदिग्ध कॉल की रिपोर्ट: संचार साथी (चक्षु)",w:"सरकार ऐसे नंबर बंद करती है, ताकि दूसरे लोग न फँसें।",
 a:"sancharsaathi.gov.in या ‘Sanchar Saathi’ ऐप › Chakshu › संदिग्ध कॉल/मैसेज रिपोर्ट करें",i:"sancharsaathi.gov.in या ‘Sanchar Saathi’ ऐप › Chakshu › संदिग्ध कॉल/मैसेज रिपोर्ट करें"},
fblock:{t:"फेसबुक प्रोफ़ाइल लॉक करें",w:"अनजान लोग आपकी फोटो, पोस्ट और दोस्तों की लिस्ट नहीं देख पाएँगे।",
 a:"Facebook › अपनी प्रोफ़ाइल › ⋯ › Lock profile › Lock your profile",i:"Facebook › अपनी प्रोफ़ाइल › ⋯ › Lock Profile › Lock Your Profile"},
friends:{t:"फ्रेंड लिस्ट छिपाएँ",w:"ठग आपके दोस्तों और रिश्तेदारों तक नहीं पहुँच पाएगा।",
 a:"Facebook › ☰ › Settings & privacy › Settings › How people find and contact you › Who can see your friends list › Only me",i:"Facebook › ☰ › Settings & Privacy › Settings › How People Find and Contact You › Who can see your friends list › Only me"},
phone:{t:"फोन नंबर से खोज बंद करें",w:"आपका नंबर जानकर कोई आपकी प्रोफ़ाइल नहीं ढूँढ पाएगा।",
 a:"Facebook › Settings › How people find and contact you › Who can look you up using the phone number › Only me",i:"Facebook › Settings › How People Find and Contact You › Who can look you up using the phone number › Only me"},
reqs:{t:"फ्रेंड रिक्वेस्ट सीमित करें",w:"अनजान, नकली प्रोफ़ाइल आपको सीधे रिक्वेस्ट नहीं भेज पाएँगी।",
 a:"Facebook › Settings › How people find and contact you › Who can send you friend requests › Friends of friends",i:"Facebook › Settings › How People Find and Contact You › Who can send you friend requests › Friends of friends"},
loc:{t:"फोटो में लोकेशन टैग बंद करें",w:"फोटो से आपकी जगह, घर या ड्यूटी की लोकेशन पता नहीं चलेगी।",
 a:"Camera ऐप › Settings › Location tags / Save location: बंद",i:"Settings › Privacy & Security › Location Services › Camera › Never"},
posts:{t:"पोस्ट सिर्फ़ दोस्तों को",w:"आपकी फोटो और वीडियो अनजान लोगों तक नहीं पहुँचेंगी।",
 a:"Facebook › Settings › Audience and visibility › Posts › Who can see your future posts? › Friends",i:"Facebook › Settings › Audience and Visibility › Posts › Who can see your future posts? › Friends"},
priv:{t:"इंस्टाग्राम अकाउंट प्राइवेट करें",w:"आपकी रील्स और आवाज़ सिर्फ़ आपके जानने वाले देख-सुन पाएँगे।",
 a:"Instagram › प्रोफ़ाइल › ☰ › Account privacy › Private account: चालू",i:"Instagram › प्रोफ़ाइल › ☰ › Account Privacy › Private Account: चालू"},
dl:{t:"रील्स डाउनलोड बंद करें",w:"कोई आपकी रील डाउनलोड करके चेहरे या आवाज़ की नकल नहीं बना पाएगा।",
 a:"Instagram › ☰ › Sharing and reuse › Allow people to download your reels: बंद",i:"Instagram › ☰ › Sharing and Reuse › Allow people to download your reels: बंद"},
tags:{t:"टैग से पहले मंज़ूरी चालू करें",w:"आपकी मर्ज़ी के बिना कोई आपको किसी फोटो या वीडियो में नहीं जोड़ पाएगा।",
 a:"Facebook › Settings › Profile and tagging › Review tags people add to your posts: चालू",i:"Facebook › Settings › Profile and Tagging › Review tags people add to your posts: चालू"},
code:{t:"परिवार का सीक्रेट कोड वर्ड तय करें",w:"आवाज़ नकली हो सकती है, कोड वर्ड नहीं। ‘मुसीबत’ वाली कॉल पर पहले वही पूछें।",
 a:"यह फोन की सेटिंग नहीं: परिवार में एक शब्द तय करें जो सोशल मीडिया पर कहीं न हो, और जन्मदिन या पालतू का नाम न हो।",i:"यह फोन की सेटिंग नहीं: परिवार में एक शब्द तय करें जो सोशल मीडिया पर कहीं न हो, और जन्मदिन या पालतू का नाम न हो।"},
scan:{t:"Play Protect से ऐप स्कैन चालू रखें",w:"फोन में कोई खतरनाक ऐप आए, तो फोन चेतावनी देगा और उसे रोक देगा।",
 a:"Play Store › प्रोफ़ाइल फोटो › Play Protect › ⚙ › Scan apps with Play Protect: चालू",i:"iPhone में ऐप सिर्फ़ App Store से आते हैं; iOS अपडेट रखें।"},
upd:{t:"फोन और ऐप्स का ऑटो-अपडेट चालू करें",w:"हर सुरक्षा पैच अपने-आप लगेगा; पुरानी कमियों से जासूसी ऐप नहीं घुस पाएँगे।",
 a:"Settings › System › Software update › Auto download; Play Store › Settings › Network › Auto-update apps",i:"Settings › General › Software Update › Automatic Updates: सब चालू"},
perm:{t:"ऐप्स की अनुमतियाँ जाँचें (SMS, माइक, Accessibility)",w:"जिस ऐप को SMS, माइक या Accessibility की ज़रूरत नहीं, उससे छीन लें। ऐसे ही ऐप OTP पढ़ते और जासूसी करते हैं।",
 a:"Settings › Security & privacy › Privacy › Permission manager; Settings › Accessibility › Installed apps",i:"Settings › Privacy & Security › Microphone / Camera / Location: हर ऐप जाँचें"},
adv:{t:"एडवांस्ड प्रोटेक्शन / लॉकडाउन मोड (ऊँचे खतरे वालों के लिए)",w:"पत्रकार, अधिकारी या फौजी के फोन पर अनजान लिंक, अटैचमेंट और ऐप पर कड़ी रोक।",
 a:"Settings › Security & privacy › Advanced Protection (Android 16+)",i:"Settings › Privacy & Security › Lockdown Mode › Turn On"},
work:{t:"प्रोफ़ाइल से काम की जगह और पोस्टिंग हटाएँ",w:"ठग ‘फौज’, ‘डिपो’ या ‘यूनिट’ लिखी प्रोफ़ाइल ढूँढकर ही निशाना चुनते हैं।",
 a:"Facebook › Profile › Edit › Work: हटाएँ या Only me; Instagram › Edit profile › Bio",i:"वही: Facebook/Instagram ऐप › Edit profile"},
msgreq:{t:"अनजान लोगों के मैसेज रिक्वेस्ट फ़ोल्डर में",w:"अनजान प्रोफ़ाइल सीधे आपके इनबॉक्स में नहीं आ पाएगी।",
 a:"Messenger › Settings › Privacy & safety › Message delivery; Instagram › Settings › Messages and story replies",i:"वही: Messenger/Instagram ऐप की सेटिंग"},
groups:{t:"ग्रुप में कौन जोड़े: मेरे कॉन्टैक्ट्स",w:"अनजान लोग आपको ‘भर्ती’, ‘निवेश’ या ‘कमाई’ वाले ग्रुप में नहीं जोड़ पाएँगे।",
 a:"WhatsApp › ⋮ › Settings › Privacy › Groups › My contacts",i:"WhatsApp › Settings › Privacy › Groups › My Contacts"},
simlock:{t:"SIM कार्ड लॉक (SIM PIN) चालू करें",w:"फोन चोरी हो जाए, तब भी कोई आपकी SIM दूसरे फोन में नहीं चला पाएगा। नेटवर्क अचानक जाए तो तुरंत ऑपरेटर को फोन करें।",
 a:"Settings › Security & privacy › More security settings › SIM card lock › Lock SIM card",i:"Settings › Mobile Service (या Cellular) › SIM PIN: चालू"},
remote:{t:"स्क्रीन शेयर / रिमोट ऐप हटाएँ",w:"अनजान के कहने पर इंस्टॉल हुआ रिमोट ऐप ठग को आपकी स्क्रीन और UPI ऐप दिखा देता है।",
 a:"Settings › Apps › रिमोट/स्क्रीन शेयर वाला ऐप › Uninstall; Settings › Accessibility में अनजान ऐप बंद",i:"Settings › General › VPN & Device Management: अनजान प्रोफ़ाइल हटाएँ"},
card:{t:"डेबिट कार्ड: ऑनलाइन, विदेशी और कॉन्टैक्टलेस लेन-देन कंट्रोल करें",w:"ज़रूरत न हो तो बंद रखें, ATM लिमिट कम रखें; स्किमिंग हो भी जाए तो नुकसान कम होगा।",
 a:"अपना बैंक ऐप › Cards › Manage card › Online / International / Contactless: बंद; Limits कम करें",i:"अपना बैंक ऐप › Cards › Manage card › Online / International / Contactless: बंद; Limits कम करें"},
mail2fa:{t:"ईमेल में 2-स्टेप वेरिफिकेशन चालू करें",w:"पासवर्ड चोरी हो जाए, तब भी कोई आपके ईमेल से नकली आदेश नहीं भेज पाएगा।",
 a:"Google Account › Security › 2-Step Verification › Turn on",i:"Google Account (Gmail ऐप) › Security › 2-Step Verification › Turn on"},
extwarn:{t:"आदेश और भुगतान का अलग से सत्यापन",w:"सरकारी नाम वाले ईमेल या PDF पर भरोसा नहीं; जारी करने वाले कार्यालय को उसके आधिकारिक नंबर पर फोन करें।",
 a:"यह फोन की सेटिंग नहीं: ईमेल में ‘Unverified sender’ जैसी चेतावनी को नज़रअंदाज़ न करें, और बड़े भुगतान से पहले फोन पर पुष्टि करें।",i:"वही"},
sec:{t:"शक हो तो सुरक्षा अधिकारी को तुरंत बताएँ",w:"यूनिट, डिपो या दफ़्तर का सुरक्षा अधिकारी पूरे नेटवर्क को रोक सकता है। शर्म नहीं, सुरक्षा पहले।",
 a:"चैट का सबूत सेव करें, फिर ब्लॉक और रिपोर्ट; cybercrime.gov.in पर शिकायत",i:"वही"}};
const CASES={1:["smsf","spam","dnd","chakshu"],2:["mail2fa","safeb","upd"],3:["silent","groups","spam","chakshu"],4:["groups","bank","chakshu"],
 5:["bank","apk","spam"],6:["bank","spam","chakshu"],7:["safeb","smsf","bank"],8:["remote","bank","card"],9:["safeb","perm","apk","scan"],10:["silent","smsf","safeb","bank","tsv"]};

const css=`
#guide{position:fixed;inset:0;z-index:95;display:flex;align-items:center;justify-content:center;background:#05070cd9;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);font-family:Hind,system-ui,sans-serif;color:#e5e7eb}
#guide.hide{display:none}
#guide .gbox{width:min(640px,96vw);max-height:94vh;display:flex;flex-direction:column;background:#0f1420;border:1px solid #ffffff22;border-radius:18px;box-shadow:0 20px 60px #000c;overflow:hidden}
#guide .ghd{display:flex;align-items:flex-start;gap:10px;padding:14px 16px 10px;background:linear-gradient(135deg,#0e7490,#4338ca)}
#guide .ghd h3{margin:0;font:600 24px/1.1 Teko,Hind,sans-serif;color:#fff}
#guide .ghd p{margin:2px 0 0;font-size:13px;color:#e0f2fe}
#guide .gx{margin-left:auto;flex:none;width:42px;height:42px;border-radius:50%;border:0;background:#0004;color:#fff;font-size:22px;cursor:pointer}
#guide .gos{display:flex;gap:6px;padding:10px 16px 6px;align-items:center;flex-wrap:wrap}
#guide .gos button{min-height:36px;padding:0 14px;border-radius:20px;border:1px solid #ffffff33;background:#ffffff0d;color:#e5e7eb;font:600 14px Hind,sans-serif;cursor:pointer}
#guide .gos button.on{background:#22d3ee;border-color:#22d3ee;color:#062a33}
#guide .gpr{margin-left:auto;font-size:13px;color:#a5f3fc}
#guide .gls{overflow:auto;padding:4px 16px 14px;-webkit-overflow-scrolling:touch}
#guide .gi{display:flex;gap:10px;align-items:flex-start;background:#ffffff08;border:1px solid #ffffff14;border-radius:12px;padding:10px;margin:8px 0;cursor:pointer}
#guide .gi.ok{border-color:#22c55e66;background:#22c55e12}
#guide .gck{flex:none;width:26px;height:26px;border-radius:8px;border:2px solid #94a3b8;display:grid;place-items:center;font-size:16px;color:#052e16;margin-top:2px}
#guide .gi.ok .gck{background:#22c55e;border-color:#22c55e}
#guide .gi b{display:block;font-size:16px;color:#fff}
#guide .gi small{display:block;font-size:13px;color:#cbd5e1;margin:2px 0 6px}
#guide .gp{display:flex;flex-wrap:wrap;gap:4px;align-items:center}
#guide .gp span{font-size:12.5px;background:#1e293b;border:1px solid #334155;border-radius:6px;padding:2px 7px;color:#e2e8f0}
#guide .gp i{font-style:normal;color:#64748b;font-size:12px}
#guide .gnote{font-size:12px;color:#94a3b8;padding:4px 2px 0}
#guide .gft{display:flex;gap:8px;justify-content:flex-end;padding:10px 16px;border-top:1px solid #ffffff14}
#guide .gft button{min-height:42px;padding:0 18px;border-radius:24px;border:0;font:600 15px Hind,sans-serif;cursor:pointer;background:#ff5a1f;color:#1a0d05}
@media (max-height:520px){#guide .gbox{max-height:98vh}#guide .ghd{padding:8px 12px 6px}#guide .ghd h3{font-size:20px}#guide .gft{padding:6px 12px}}
`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
const root=document.createElement("div");root.id="guide";root.className="hide";root.setAttribute("role","dialog");root.setAttribute("aria-label","फोन सेटिंग्स गाइड");
const mount=()=>{if(!root.parentNode)document.body.appendChild(root)};
let N=0,os="a",opt={};
try{os=/iPhone|iPad|iPod/.test(navigator.userAgent)?"i":"a"}catch(e){}
const load=()=>{try{return JSON.parse(localStorage.getItem("cjSet")||"{}")}catch(e){return {}}};
const save=v=>{try{localStorage.setItem("cjSet",JSON.stringify(v))}catch(e){}};
const done=n=>{const L=CASES[n]||[],d=load()[n]||[];return [L.filter(k=>d.includes(k)).length,L.length]};
const path=p=>p.split("›").map(s=>`<span>${esc(s.trim())}</span>`).join("<i>›</i>");
function draw(){const L=CASES[N]||[],d=load()[N]||[],[a,b]=done(N);
 root.innerHTML=`<div class="gbox"><div class="ghd"><div><h3>📱 अपने फोन में ये सेटिंग्स करें</h3><p>लेवल ${N} से सीख: ये ${b} सेटिंग्स आपको इसी ठगी से बचाएँगी। करते जाइए और टिक लगाते जाइए।</p></div><button class="gx" data-g="x" aria-label="बंद करें">✕</button></div>
 <div class="gos" role="tablist"><button data-os="a" class="${os==="a"?"on":""}">🤖 Android</button><button data-os="i" class="${os==="i"?"on":""}">📱 iPhone</button><span class="gpr">${a}/${b} पूरी</span></div>
 <div class="gls">${L.map(k=>{const s=S[k];return `<div class="gi ${d.includes(k)?"ok":""}" data-k="${k}" role="checkbox" aria-checked="${d.includes(k)}" tabindex="0"><span class="gck">${d.includes(k)?"✓":""}</span><div><b>${esc(s.t)}</b><small>${esc(s.w)}</small><div class="gp">${path(os==="i"?s.i:s.a)}</div></div></div>`}).join("")}
 <div class="gnote">फोन कंपनी और ऐप के वर्ज़न के हिसाब से मेनू के नाम थोड़े अलग हो सकते हैं। ऐप की सेटिंग्स में ऊपर ‘सर्च’ में नाम लिखकर भी ढूँढ सकते हैं।</div></div>
 <div class="gft"><button data-g="x">${a===b?"शाबाश! हो गया ✓":"बाद में करूँगा"}</button></div></div>`}
root.addEventListener("click",e=>{const t=e.target;if(t===root){close();return}const x=t.closest("[data-g=x]");if(x){close();return}
 const o=t.closest("[data-os]");if(o){os=o.dataset.os;draw();return}
 const g=t.closest(".gi");if(g){const v=load(),L=v[N]||[],k=g.dataset.k;v[N]=L.includes(k)?L.filter(z=>z!==k):L.concat(k);save(v);draw()}});
root.addEventListener("keydown",e=>{if(e.key==="Escape"){e.stopPropagation();close()}if((e.key==="Enter"||e.key===" ")&&e.target.classList.contains("gi")){e.preventDefault();e.target.click()}});
function close(){root.classList.add("hide");const f=opt.onClose;opt={};f&&f()}
CJ.guide={has:n=>!!CASES[n],done,open(n,o){if(!CASES[n])return false;mount();N=n;opt=o||{};draw();root.classList.remove("hide");const b=root.querySelector(".gx");b&&b.focus();return true},close,items:S,cases:CASES};
})();
