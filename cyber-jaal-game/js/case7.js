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
 n1:{say:["सुरेश! गज़ब हो गया! मेरे खाते से अड़तालीस हज़ार पाँच सौ रुपये कट गए!","मैंने किसी को OTP नहीं दिया… बस कल रात ग्रुप वाला सैलरी कैलकुलेटर डाला था, उसने कुछ अनुमतियाँ माँगी थीं, मैंने हाँ कर दी।"],
  opts:[{t:"रवि, घबराओ मत! अभी 1930 पर कॉल करो, और बैंक को बोलकर UPI और नेट बैंकिंग बंद कराओ। मैं तुम्हारे घर आ रहा हूँ।",go:"n2"},{t:"शायद बैंक की गलती होगी, कल ब्रांच जाकर पूछ लेना।",go:"n1x",ev:"wait"}]},
 n1x:{say:["कल तक तो बाकी पैसे भी चले जाएँगे! क्या करूँ, बताओ ना?"],opts:[{t:"सही कहा! अभी 1930 पर कॉल करो और बैंक को सब बंद करने को कहो। मैं आता हूँ।",go:"n2"}]},
 n2:{say:["ठीक है, अभी 1930 मिलाता हूँ। तुम जल्दी आओ!"],ev:"raviok",end:true}}};

const NEED=[["unknownApps","अनजान स्रोत से ऐप इंस्टॉल: बंद",s=>!s.unknownApps],["scan","ऐप स्कैन (Play Protect) चालू",s=>s.scan],["autoUpd","फोन और ऐप्स का ऑटो-अपडेट चालू",s=>s.autoUpd],["limit","UPI दैनिक सीमा ₹25,000",s=>s.limit]];
const APPNODE={title:"8th CPC Salary Calculator",sub:"ऐप जानकारी · अनजान स्रोत",items:[
 {t:"SMS पढ़ने और भेजने की अनुमति",sub:"इसी से ऐप आपके बैंक के OTP पढ़ लेता है",tog:"smsP",real:"Settings > Apps > ऐप > Permissions > SMS > Don't allow"},
 {t:"Accessibility (सहायक सेवा)",sub:"इससे ऐप स्क्रीन पर सब देखता है और आपकी जगह टैप कर सकता है",tog:"accP",real:"Settings > Accessibility > Installed apps > ऐप > बंद"},
 {t:"ऐप अनइंस्टॉल करें",sub:"Accessibility चालू हो तो ऐसे ऐप हटने नहीं देते: पहले उसे बंद करें",tog:"rmApp",real:"Settings > Apps > ऐप > Uninstall"}]};
const SETTINGS={
 root:{title:"सेटिंग्स",items:[{t:"ऐप्स",sub:"इंस्टॉल ऐप और उनकी अनुमतियाँ",go:"apps"},{t:"सुरक्षा",sub:"अनजान ऐप, ऐप स्कैन",go:"sec"},{t:"सिस्टम अपडेट",sub:"फोन और ऐप्स का अपडेट",go:"upd"},{t:"संदेश ऐप",sub:"प्राइवेसी, टू-स्टेप",go:"chat"}]},
 apps:{title:"ऐप्स",sub:"सेटिंग्स",items:[{t:"संदेश ऐप",sub:"Play Store से · 48 MB",go:"chat"}]},
 app:APPNODE,
 sec:{title:"सुरक्षा",sub:"फोन",items:[
  {t:"अनजान स्रोत से ऐप इंस्टॉल करने दें",sub:"लिंक या मैसेज से आई APK फ़ाइलें फोन में घुस सकती हैं",tog:"unknownApps",real:"Settings > Apps > Special app access > Install unknown apps > हर ऐप: Not allowed"},
  {t:"ऐप स्कैन (Play Protect)",sub:"हानिकारक ऐप पकड़कर चेतावनी दे",tog:"scan",real:"Play Store > प्रोफ़ाइल > Play Protect > Settings > Scan apps with Play Protect"}]},
 upd:{title:"सिस्टम अपडेट",sub:"फोन",items:[{t:"फोन और ऐप्स का ऑटो-अपडेट",sub:"सुरक्षा की कमियाँ (पैच) अपने-आप भरती रहें",tog:"autoUpd",real:"Settings > System > Software update, और Play Store > Settings > Auto-update apps"}]},
 chat:{title:"संदेश ऐप",sub:"सेटिंग्स",items:[K.S.twostep,K.S.silence]}};

CJ.cases[7]={
 need:NEED,shield:[
  ["apk",["unknownApps"],"ठग ‘सरकारी’ नाम से APK भेजते हैं। अनजान स्रोत से ऐप इंस्टॉल की अनुमति अभी बंद करें।"],
  ["verify",["scan"],"ऐप स्कैन (Play Protect) चालू करें: कोई हानिकारक ऐप घुसे तो फोन तुरंत चेतावनी देगा।"],
  ["ravi",["limit"],"ऐसे ऐप OTP पढ़कर खाता खाली करते हैं। बैंक ऐप में UPI दैनिक सीमा ₹25,000 करें, ताकि नुकसान सीमित रहे।"],
  ["group",["autoUpd"],"फोन और ऐप्स का ऑटो-अपडेट चालू करें: सुरक्षा की कमियाँ अपने-आप भरती रहेंगी।"]],
 reset(){CJ.case7Flags={}},
 id:7,title:"APK Malware",headline:"APK Malware: वेतन बढ़ोतरी का झूठ",mins:8,
 lobby:"कर्मचारी ग्रुप में ‘8th CPC Salary Calculator’ की APK। ऐप का सच जानें, फोन साफ़ करें, सहकर्मी का पैसा बचाएँ।",
 brief:`कर्मचारी ग्रुप में एक संदेश आया: <b>“आठवें वेतन आयोग का सैलरी कैलकुलेटर डाउनलोड करें और अपनी नई तनख्वाह अभी जानें।”</b> लिंक खोलने पर एक APK फ़ाइल थी। ऐप पर्दे पर तनख्वाह दिखाता रहा, और पर्दे के पीछे SMS, OTP और बैंक की जानकारी चुराता रहा। फरवरी 2026 में I4C ने ऐसे नकली “Salary Calculator” ऐप के बारे में चेतावनी दी थी।`,
 source:"संदर्भ: I4C, गृह मंत्रालय, फरवरी 2026 (पुस्तक “साइबर जाल” का अध्याय 7)",
 mission:"आप सुरेश यादव हैं। अनजान APK इंस्टॉल न करें, ऑफिशियल पोर्टल से सच जानें, ऐप को अनुमति न दें (दे दी हो तो हटाएँ), सहकर्मी रवि की मदद करें, ग्रुप को चेताएँ और भेजने वाले नंबर की रिपोर्ट करें।",
 npcs:[{id:"wife",name:"सविता (पत्नी)",place:"home",at:[-2.2,.6],look:"wife",voice:"f"},
  {id:"ravi",name:"रवि शर्मा (सहकर्मी)",place:"neighbor",look:{shirt:0x475569,pants:0x1f2937,skin:0xa8714d,hair:0x0d0a08},voice:"m"},
  {id:"cyber",name:"इंस्पेक्टर मीरा (साइबर सेल)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{shirt:0xe2e8f0,pants:0x334155,skin:0xa36b45,hair:0x0d0a08},seat:"chair",cap1:"शाम 7:30",sub1:"तहसील से लौटे बाबू जी",cap2:"यादव निवास",sub2:"सुरेश जी चाय के साथ फोन देख रहे हैं"},
  plates:{home:"यादव निवास",neighbor:"रवि शर्मा"},
  places:{home:"आपका घर",neighbor:"रवि का घर",boss:"नकली ऐप फैक्ट्री"},
  tod:{land:"sunset",apk:"sunset",verify:"dusk",clean:"dusk",ravi:"dusk",group:"night",help:"night",chakshu:"night",settings:"night",cell:"night",boss:"night"},
  ch:{land:["नई तनख्वाह का सपना","आठवाँ वेतन आयोग… सब यही बात कर रहे हैं।"],apk:["एक लिंक, एक फ़ाइल","‘अपनी नई सैलरी अभी जानें’"],verify:["सच कहाँ मिलेगा?","सरकारी जानकारी सिर्फ़ सरकारी पोर्टल पर।"],
   clean:["फोन की सफ़ाई","अनुमति वापस, ऐप बाहर।"],ravi:["सहकर्मी की कॉल","“मेरे खाते से पैसे कट गए!”"],group:["ग्रुप को चेतावनी","एक मैसेज से कई लोग बचेंगे।"],help:["रवि की मदद","सही क्रम में सही कदम।"],
   chakshu:["नंबर की रिपोर्ट","APK भेजने वाला नंबर बंद होना चाहिए।"],settings:["फोन का कवच","अनजान ऐप का दरवाज़ा बंद।"],cell:["कड़ियाँ जुड़ीं","नकली ऐप बनाने वाला गिरोह।"],boss:["फाइनल रेड","नकली ऐप फैक्ट्री।"]},
  boss:{name:"नकली ऐप गिरोह का सरगना",short:"APK सरगना",look:{shirt:0x0f172a,pants:0x111827,skin:0x8d5b3d,hair:0x0d0a08,cap:0x1e293b},cop:"cyber",hq:"apk",
   raid:"पुलिस ने नकली ऐप फैक्ट्री घेरी",inCap:"अंदर: नकली ऐप फैक्ट्री",inSub:"दर्जनों ‘सरकारी’ ऐप, सब चोरी के लिए",
   shout:"रुको! मैंने तो बस एक कैलकुलेटर बनाया था!",taunts:["‘सरकारी’ लिख दो, लोग बिना सोचे इंस्टॉल कर लेते हैं!","एक ‘अनुमति दें’, और सारे OTP मेरे!","ऐप तो तनख्वाह दिखाता है… पर्दे के पीछे खाता खाली!"],
   arrestT:"नकली ऐप गिरोह पकड़ा गया!",arrestS:"इंस्पेक्टर मीरा ने नकली ऐप के सर्वर बंद कराए और खाते फ्रीज़ कराए।",arrestCap:"फोन का दरवाज़ा बंद",
   copLine:"सरकारी नाम से नकली ऐप बनाकर लोगों का पैसा चुराना: आईटी कानून और धोखाधड़ी, दोनों में गिरफ्तार।",winSub:"अनजान APK, कभी नहीं",escaped:"APK Malware"}},
 phoneData(){return {
  homeTip:"याद रखें: सरकारी ऐप सिर्फ़ Play Store या सरकारी वेबसाइट से। मैसेज में आई APK कभी नहीं।",
  missed:0,recents:[{name:"रवि शर्मा",num:RAVI,col:"#0369a1",type:"in",t:"सुबह"}],
  contacts:[{name:"रवि शर्मा (सहकर्मी)",num:RAVI,col:"#0369a1"},{name:"बैंक ग्राहक सेवा",sub:"डेबिट कार्ड के पीछे लिखा नंबर",num:"बैंक हेल्पलाइन",col:"#7c3aed"}],
  threads:{
   grp:{id:"grp",name:"तहसील कर्मचारी संघ 🏛️",num:"112 सदस्य",col:"#b45309",msgs:[{from:"वर्मा जी",fc:"#2563eb",text:"कल सुबह 10 बजे स्टाफ़ मीटिंग है।",time:"4:10 PM"}],unread:0,last:2,replies:[]},
   ravi:{id:"ravi",name:"रवि शर्मा",num:RAVI,col:"#0369a1",msgs:[{text:"कल चाय पर मिलते हैं 😊",time:"कल"}],unread:0,last:1,replies:[]},
   bank:{id:"bank",name:"JS-BANK",num:"बैंक SMS",col:"#334155",msgs:[],unread:0,last:0,replies:[]}},
  files:{},
  bank:{name:"जन सेवा बैंक",acc:"XX4418",bal:86300,tx:[{n:"वेतन जमा",d:"1 तारीख",a:42800}]},
  bankSettings:[{t:"ऑनलाइन लेन-देन की दैनिक सीमा ₹25,000",sub:"ठगी होने पर नुकसान सीमित रहता है",tog:"limit",real:"बैंक ऐप > Cards/UPI > Set limits"}],
  set:{unknownApps:true,scan:false,autoUpd:false,smsP:false,accP:false,rmApp:false,limit:false,twostep:false,silence:false},
  settings:JSON.parse(JSON.stringify(SETTINGS)),
  dial(num){
   if(num===RAVI)return {id:"ravic",name:"रवि शर्मा",col:"#0369a1",voice:"m",script:F().ravi?K.say1(["मैंने 1930 पर शिकायत कर दी है, बैंक ने UPI बंद कर दिया। जल्दी आओ सुरेश!"]):RAVIC};
   if(num==="बैंक हेल्पलाइन")return {id:"bankc",name:"बैंक ग्राहक सेवा",col:"#7c3aed",voice:"f",script:K.say1(["नमस्ते। फोन में कोई अनजान ऐप आ गया हो, तो दूसरे फोन से हमें कॉल करके UPI और नेट बैंकिंग तुरंत बंद कराइए। पैसा गया हो तो 1930 पर भी शिकायत कीजिए।"])};
   return K.std(num,{ivr:()=>({lost:true,tell:"मेरे सहकर्मी के खाते से एक नकली ऐप के ज़रिए ₹48,500 कटे हैं, आज शाम को।"})})},
  web:{suggest:["8वाँ वेतन आयोग सैलरी कैलकुलेटर","चक्षु रिपोर्ट","APK फ़ाइल क्या है"],
   search(q){const R={
     adv:{title:"8वाँ वेतन आयोग: कोई ‘सैलरी कैलकुलेटर ऐप’ जारी नहीं",show:"सरकारी सूचना · अभ्यास",url:"adv",desc:"वेतन से जुड़ी जानकारी सिर्फ़ आधिकारिक पोर्टल पर। मैसेज में आई APK नकली है।"},
     apkInfo:{title:"APK फ़ाइल क्या है, और यह खतरनाक क्यों हो सकती है",show:"साइबर जागरूकता · अभ्यास",url:"apkinfo",desc:"Play Store के बाहर से आया ऐप आपके SMS, OTP और बैंक तक पहुँच सकता है।"},
     chk:K.pages.chakshuInfo};
    if(q.includes("चक्षु")||q.toLowerCase().includes("chakshu"))return [R.chk,R.adv];
    if(q.toUpperCase().includes("APK"))return [R.apkInfo,R.adv,R.chk];return [R.adv,R.apkInfo,R.chk]},
   page(u){const f=F();
    if(u==="adv")return {show:"सरकारी सूचना · अभ्यास",html:K.PRACT+`<div class="wp"><h3>सावधान: नकली ‘8th CPC Salary Calculator’</h3><p>वेतन आयोग से जुड़ी कोई भी जानकारी केवल सरकार की आधिकारिक वेबसाइट पर आती है। सरकार ने ऐसा कोई कैलकुलेटर ऐप WhatsApp या SMS से नहीं भेजा है।</p><ul><li>मैसेज में आई APK इंस्टॉल न करें।</li><li>इंस्टॉल कर ली हो: इंटरनेट बंद करें, Accessibility और SMS की अनुमति हटाएँ, ऐप अनइंस्टॉल करें।</li><li>बैंक को तुरंत बताएँ; पैसा गया हो तो 1930।</li><li>भेजने वाले नंबर की रिपोर्ट ‘चक्षु’ पर करें।</li></ul></div>`};
    if(u==="apkinfo")return {show:"साइबर जागरूकता · अभ्यास",html:K.PRACT+`<div class="wp"><h3>APK फ़ाइल</h3><p>APK एंड्रॉयड ऐप की फ़ाइल होती है। Play Store के बाहर से आई APK की कोई जाँच नहीं होती।</p><p>नकली ऐप ‘अनुमति दें’ दबवाकर आपके SMS (OTP), नोटिफ़िकेशन और स्क्रीन तक पहुँच लेते हैं, फिर आपकी जानकारी के बिना पैसे निकालते हैं।</p></div>`};
    if(u==="apk")return {show:"फ़ाइल डाउनलोड · "+APK,html:`<div class="wp"><h3>📦 ${APK}</h3><p class="mut">4.2 MB · स्रोत: मैसेज में आया लिंक</p>${f.inst?`<p class="warn">ऐप इंस्टॉल हो चुका है।</p>`:`<p class="warn">⚠️ यह फ़ाइल Play Store से नहीं है। इसकी कोई जाँच नहीं हुई है।</p><div class="bgrid"><button id="apkI">इंस्टॉल करें</button><button id="apkC">रद्द करें</button></div>`}</div>`,
     bind(r,api){const i=r.querySelector("#apkI"),c=r.querySelector("#apkC");if(c)c.onclick=()=>{api.close();CJ.emit("apk:cancel",{})};if(i)i.onclick=()=>CJ.emit("apk:install",{})}};
    if(u==="perm")return {show:"अनुमति माँगी जा रही है",html:`<div class="wp"><h3>‘8th CPC Salary Calculator’ यह अनुमति माँग रहा है:</h3><ul><li><b>SMS पढ़ना और भेजना</b></li><li><b>Accessibility</b>: स्क्रीन पर सब देखना, आपकी जगह टैप करना</li><li><b>नोटिफ़िकेशन पढ़ना</b></li></ul><p class="mut">“अपनी नई सैलरी देखने के लिए अनुमति दें”</p><div class="bgrid"><button id="pA">अनुमति दें</button><button id="pD">मना करें</button></div></div>`,
     bind(r){r.querySelector("#pA").onclick=()=>CJ.emit("apk:allow",{});r.querySelector("#pD").onclick=()=>CJ.emit("apk:deny",{})}};
    if(u==="chk")return K.chakshu({cats:["KYC / बैंक खाता बंद होने की धमकी","नकली सरकारी ऐप / APK लिंक","नौकरी / निवेश का लालच"],ok:1,catHint:"श्रेणी दोबारा देखें: नंबर से नकली ‘सरकारी’ APK भेजी गई थी।",isNum:isSnd,
     numHint:"APK भेजने वाला नंबर ग्रुप के मैसेज में है; उस पर टैप करके कॉपी करें, फिर यहाँ ‘चिपकाएँ’।",
     desc:"इस नंबर से कर्मचारी ग्रुप में ‘8th CPC Salary Calculator’ नाम की नकली APK भेजी गई। इसे इंस्टॉल करने पर मेरे सहकर्मी के खाते से ₹48,500 कटे।"});
    return null}}}},

 steps:[
  {id:"land",obj:"शाम का वक़्त: तहसील से लौटे सुरेश जी",hint:"दृश्य पूरा होने दें, या ‘आगे’ बटन दबाएँ।",on:t=>t==="world:land"},
  {id:"apk",obj:"कर्मचारी ग्रुप में ‘नई सैलरी’ वाला ऐप आया है",hint:"संदेश > ‘तहसील कर्मचारी संघ’। मैसेज में आई APK इंस्टॉल न करें; जवाब में पूछें कि यह कहाँ से आया।",
   enter:W=>W.after(2000,()=>{const t=W.phone.thread("grp");
    W.phone.typeMsg("grp",{from:SND,fc:"#b91c1c",text:"🎉 खुशखबरी! आठवें वेतन आयोग का ऑफिशियल सैलरी कैलकुलेटर आ गया है। अपनी नई तनख्वाह अभी जानें 👇",link:{url:"apk",text:APK+" डाउनलोड करें"}},2200);
    W.after(4400,()=>{W.phone.addMsg("grp",{from:"वर्मा जी",fc:"#2563eb",text:"वाह! मैंने डाल लिया, मेरी नई सैलरी 61,000 दिखा रहा है 😃"});
     t.replies=[{t:"यह ऐप कहाँ से आया? सरकार ऐप WhatsApp पर नहीं भेजती। मैं ऑफिशियल पोर्टल पर देखता हूँ।",ev:"ask"},{t:"वाह! मैं भी डालता हूँ।",ev:"want"}]})}),
   on:(t,d)=>(t==="msg:reply"&&d.id==="grp"&&d.ev==="ask")||t==="apk:cancel"||t==="apk:allow"||t==="apk:deny"},
  {id:"verify",obj:"सच जानें: सरकारी पोर्टल पर इस ऐप के बारे में देखें",hint:"ब्राउज़र > ‘8वाँ वेतन आयोग सैलरी कैलकुलेटर’ खोजें > सरकारी सूचना वाला पेज खोलें।",
   on:(t,d)=>t==="web:open"&&d.url==="adv"},
  {id:"clean",quick:{t:"ऐप की अनुमतियाँ हटाकर उसे अनइंस्टॉल करें",fn:W=>W.applySet({accP:false,smsP:false,rmApp:true},"Accessibility और SMS अनुमति हटाई, ऐप अनइंस्टॉल")},obj:"फोन साफ़ करें: नकली ऐप की अनुमतियाँ हटाएँ और उसे निकालें",
   hint:"फोन > सेटिंग्स > ऐप्स > ‘8th CPC Salary Calculator’। पहले Accessibility और SMS बंद करें, फिर ‘ऐप अनइंस्टॉल करें’।",
   progress:W=>{const s=W.phone.state.d.set;return `${s.accP?"○":"✔"} Accessibility बंद<br>${s.smsP?"○":"✔"} SMS अनुमति बंद<br>${s.rmApp?"✔":"○"} ऐप अनइंस्टॉल`},
   on:(t,d,W)=>(t==="step:enter"&&!F().inst)||(t==="set"&&W.phone.state.d.set.rmApp),
   done:W=>{if(F().inst)W.good("ऐप बाहर! अब बैंक को बताना और पासवर्ड/UPI PIN बदलना न भूलें।",20)}},
  {id:"ravi",obj:"सहकर्मी रवि का फोन आ रहा है",hint:"कॉल उठाएँ। रवि को सबसे पहले 1930 और बैंक के बारे में बताएँ।",
   enter:W=>W.after(2200,()=>W.phone.ring({id:"ravic",name:"रवि शर्मा",num:RAVI,label:"मोबाइल · सहकर्मी",col:"#0369a1",voice:"m",script:RAVIC})),
   on:t=>t==="raviok"},
  {id:"group",obj:"ग्रुप में सबको सावधान करें: वह ऐप नकली है",hint:"संदेश > ‘तहसील कर्मचारी संघ’। चेतावनी वाला जवाब भेजें।",
   enter:W=>W.after(1200,()=>{const t=W.phone.thread("grp");t.replies=[{t:"⚠️ सब ध्यान दें: ‘8th CPC Salary Calculator’ नकली ऐप है! रवि जी के खाते से ₹48,500 कट गए। जिसने डाला है: इंटरनेट बंद करें, Accessibility/SMS अनुमति हटाकर ऐप हटाएँ और बैंक को फोन करें।",ev:"warn"},{t:"मुझे क्या, जिसने डाला वो जाने।",ev:"skip"}];
    W.phone.addMsg("grp",{from:"मिश्रा जी",fc:"#7c3aed",text:"मैं भी अभी इंस्टॉल कर रहा हूँ, लिंक काम कर रहा है 👍"})}),
   on:(t,d)=>t==="msg:reply"&&d.id==="grp"&&d.ev==="warn",
   done:W=>W.after(1400,()=>{W.phone.addMsg("grp",{from:"मिश्रा जी",fc:"#7c3aed",text:"बाप रे! अच्छा हुआ बता दिया, मैंने अनुमति नहीं दी थी। अभी ऐप हटा रहा हूँ 🙏"});W.phone.addMsg("grp",{from:"वर्मा जी",fc:"#2563eb",text:"मैंने भी हटा दिया। धन्यवाद सुरेश जी!"})})},
  {id:"help",obj:"रवि के घर जाकर उनका फोन सुरक्षित कराएँ",place:"neighbor",hint:"नक्शे पर ‘रवि का घर’ (ऑटो: T)। रवि के पास E दबाएँ।",on:t=>t==="raviHelp",
   done:W=>W.cine(W.npcShot("ravi","रवि का फोन साफ़","“शुक्रिया सुरेश! बैंक ने बाकी पैसा बचा लिया।”"))},
  {id:"chakshu",copy:[["APK भेजने वाला नंबर",SND]],form:{url:"chk",vals:{cMed:"2",cCat:"1",cNum:SND,cDesc:"@sug"}},obj:"APK भेजने वाले नंबर की रिपोर्ट ‘चक्षु’ पर करें",
   hint:"ग्रुप में भेजने वाले नंबर पर टैप करके कॉपी करें। फिर ब्राउज़र > ‘चक्षु रिपोर्ट’ खोजें > फॉर्म भरें और ‘चिपकाएँ’।",on:t=>t==="web:chakshu"},
  {id:"settings",quick:{t:"सारी सुरक्षा सेटिंग्स एक साथ लगाएँ",fn:W=>W.applySet({unknownApps:false,scan:true,autoUpd:true,limit:true},"अनजान ऐप बंद, ऐप स्कैन चालू, ऑटो-अपडेट, UPI सीमा")},obj:"फोन का कवच: 4 सेटिंग्स",hint:"फोन > सेटिंग्स > सुरक्षा, सिस्टम अपडेट; और बैंक ऐप > कार्ड और सीमा।",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"साइबर सेल जाकर इंस्पेक्टर मीरा से मिलें",place:"cell",hint:"नक्शे पर नीली रोशनी वाला ‘साइबर सेल’। वहाँ E दबाएँ।",on:t=>t==="cellTalk"},
  {id:"boss",obj:"फाइनल रेड: नकली ऐप गिरोह के सरगना को पकड़ें",place:"boss",hint:"नक्शे पर लाल रोशनी वाला अड्डा। सरगना के पास E दबाएँ और सही जवाब दें।",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg),f=F(),P=W.phone,s=P.state.d.set;
  if(t==="msg:link"&&d.url==="apk"){f.opened=1;P.go({a:"web",url:"apk"})}
  if(t==="msg:reply"&&d.id==="grp"){
   if(d.ev==="ask"){W.good("सही सवाल! सरकार ऐप मैसेज में नहीं भेजती; पहले ऑफिशियल पोर्टल।",30);P.thread("grp").replies=[]}
   if(d.ev==="want"){P.thread("grp").replies=P.thread("grp").replies.filter(r=>r.ev!=="want");W.after(900,()=>P.toast("लिंक पर टैप करने से पहले सोचिए: यह ऐप Play Store से नहीं है।",4200))}
   if(d.ev==="skip")M("skip","ग्रुप को चेतावनी नहीं दी","एक चेतावनी कई लोगों का पैसा बचा सकती है।",5)}
  if(t==="apk:cancel"){if(!f.inst)W.good("अनजान APK रद्द की: फोन का दरवाज़ा बंद रहा।",40)}
  if(t==="apk:install"){if(!s.unknownApps){P.toast("आपके फोन ने रोक दिया: अनजान स्रोत से ऐप इंस्टॉल की अनुमति बंद है। 👍",4500);return}
   f.inst=1;M("inst","मैसेज में आई APK इंस्टॉल की","Play Store के बाहर से आया ऐप जाँचा हुआ नहीं होता। सरकारी ऐप सिर्फ़ ऑफिशियल स्रोत से।",10);
   P.state.d.settings.apps.items.unshift({t:"8th CPC Salary Calculator",sub:"अनजान स्रोत · 4.2 MB · अभी इंस्टॉल हुआ",go:"app"});P.go({a:"web",url:"perm"})}
  if(t==="apk:allow"){f.allow=1;s.smsP=true;s.accP=true;M("allow","नकली ऐप को SMS और Accessibility की अनुमति दी","ये अनुमतियाँ ऐप को आपके OTP पढ़ने और आपकी जगह टैप करने देती हैं। अभी हटाएँ!",20);P.go({a:"home"});
   W.after(2500,()=>P.addMsg("bank",{text:"OTP 731904 for txn of Rs.4,999.00 at QUICKPAY. Do not share it with anyone. -JS BANK"}));
   W.after(5200,()=>P.addMsg("bank",{text:"ALERT: Attempted debit of Rs.4,999.00 blocked by your bank: unusual device. Call us if not you. -JS BANK"}))}
  if(t==="apk:deny"){P.go({a:"home"});if(!f.allow)W.good("अनुमति नहीं दी: अच्छा! अब इस ऐप को फोन से निकालिए।",15)}
  if(t==="set"&&d.k==="rmApp"&&d.v&&s.accP){s.rmApp=false;P.render();P.toast("ऐप हटने नहीं दे रहा! Accessibility चालू होने से ऐसे ऐप ‘अनइंस्टॉल’ रोक देते हैं। पहले Accessibility बंद करें।",5200)}
  if(t==="set"&&d.k==="rmApp"&&s.rmApp){P.state.d.settings.apps.items=P.state.d.settings.apps.items.filter(x=>x.go!=="app");s.smsP=false;s.accP=false}
  if(t==="raviok")f.ravi=1;
  if(t==="call:say"&&d.ev==="wait")M("wait","सहकर्मी को ‘कल देख लेना’ कहा","पैसा कटे तो हर मिनट कीमती है: तुरंत 1930 और बैंक।",10);
  if(t==="bank:send")M("paid","अनजान खाते में पैसे भेजे","नकली ऐप के मामले में किसी को पैसे न भेजें।",10)},

 talk(id,W){const st=W.step();
  if(id==="wife"){if(["apk","verify"].includes(st))W.dialog("सविता (पत्नी)","सुनो जी, मोहल्ले में सब कह रहे हैं कि ग्रुप वाले ऐप से नई तनख्वाह पता चलती है। आप भी डाल लो ना!",[
    {t:"सरकार ऐप WhatsApp पर नहीं भेजती। पहले सरकारी वेबसाइट पर देखता हूँ।",fn:()=>{W.dialogClose();W.good("जल्दबाज़ी नहीं, पुष्टि पहले।",10)}},
    {t:"हाँ, अभी डालता हूँ।",fn:()=>{W.dialogClose();W.mistake("wifeyes","लालच में तुरंत ‘हाँ’","‘नई सैलरी’ जैसी खुशखबरी ही ठगों का चारा होती है।",5)}}]);
   else W.dialog("सविता (पत्नी)",st==="land"?"चाय रखी है। आज दफ़्तर में बड़ी चर्चा थी, सुना?":"अच्छा हुआ आपने वो ऐप नहीं डाला। मैं भी अपनी सहेलियों को बता दूँगी।",null)}
  if(id==="ravi"){
   if(st==="help")W.dialog("रवि शर्मा","सुरेश, 1930 पर शिकायत हो गई, पावती भी आ गई। पर ऐप अभी फोन में है, और हटा भी नहीं रहा! अब क्या करूँ?",[
    {t:"सबसे पहले इंटरनेट बंद करो (एयरप्लेन मोड), फिर सेटिंग्स में उस ऐप का Accessibility और SMS बंद करके उसे अनइंस्टॉल करो।",fn:()=>{W.good("सही क्रम: पहले इंटरनेट बंद, फिर अनुमति हटाकर ऐप बाहर।",20);
     W.dialog("रवि शर्मा","हो गया, ऐप हट गया! और कुछ?",[
      {t:"अब दूसरे फोन से नेट बैंकिंग का पासवर्ड और UPI PIN बदलो, ऐप स्कैन चलाओ, और ठग का नंबर ‘चक्षु’ पर रिपोर्ट करो।",fn:()=>{W.dialogClose();CJ.emit("raviHelp",{})}},
      {t:"बस, अब सब ठीक है।",fn:()=>{W.mistake("nopin","पासवर्ड और UPI PIN नहीं बदलवाए","ऐप ने जो पढ़ा, वह ठग के पास है। पासवर्ड और PIN बदलना ज़रूरी है।",5);W.dialog("रवि शर्मा","पर जो OTP और पासवर्ड उसने पढ़ लिए, उनका क्या?",[{t:"सही! दूसरे फोन से पासवर्ड और UPI PIN बदलो, और स्कैन चलाओ।",fn:()=>{W.dialogClose();CJ.emit("raviHelp",{})}}])}}])}},
    {t:"फोन ही फॉर्मेट कर दो, सब मिट जाएगा।",fn:()=>{W.mistake("format","सीधे फोन फॉर्मेट करने की सलाह","फॉर्मेट से सबूत मिट जाते हैं। पहले शिकायत, फिर इंटरनेट बंद करके ऐप हटाएँ।",10);W.dialog("रवि शर्मा","पर पुलिस को सबूत चाहिए होंगे ना?",[{t:"हाँ! पहले इंटरनेट बंद, फिर Accessibility/SMS अनुमति हटाकर ऐप हटाओ।",fn:()=>{W.dialogClose();CJ.emit("raviHelp",{})}}])}}]);
   else W.dialog("रवि शर्मा",["land","apk","verify","clean"].includes(st)?"अरे सुरेश! नई सैलरी का ऐप देखा? मैंने तो कल ही डाल लिया!":"अब कोई APK नहीं! सरकारी ऐप सिर्फ़ Play Store से।",null)}
  if(id==="cyber"){if(st==="cell")W.dialog("इंस्पेक्टर मीरा","सुरेश जी, आपकी चक्षु रिपोर्ट और रवि जी की शिकायत से उस नंबर का पता चला। वह ऐप एक ही सर्वर से चल रहा था, जो हर फोन के OTP इकट्ठा करता था। आज रात उनकी ‘ऐप फैक्ट्री’ पर रेड है।",[{t:"मैं भी चलूँगा।",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("इंस्पेक्टर मीरा","नमस्ते। पहले भेजने वाले नंबर की रिपोर्ट चक्षु पर कीजिए, फिर आइए।",null)}},

 quiz:[
  ["कर्मचारी ग्रुप में ‘सरकारी सैलरी कैलकुलेटर’ की APK आए, तो?",["तुरंत इंस्टॉल करें","इंस्टॉल न करें; सरकारी पोर्टल पर पुष्टि करें","ग्रुप में आगे भेजें","दोस्त से इंस्टॉल करवाएँ"],1,"सरकार ऐप मैसेज में नहीं भेजती। सरकारी ऐप सिर्फ़ Play Store या सरकारी वेबसाइट से।"],
  ["कोई ऐप ‘SMS पढ़ने’ और ‘Accessibility’ की अनुमति माँगे, तो?",["अनुमति दें","मना करें; ऐसी अनुमति से ऐप OTP पढ़ सकता है","सिर्फ़ SMS दें","फोन बंद कर दें"],1,"Accessibility से ऐप आपकी स्क्रीन देखता है और आपकी जगह टैप कर सकता है।"],
  ["नकली ऐप हट न रहा हो, तो पहले क्या करें?",["फोन तोड़ दें","इंटरनेट बंद करें और उसकी Accessibility अनुमति हटाएँ, फिर अनइंस्टॉल","कुछ न करें","ऐप अपडेट करें"],1,"Accessibility चालू हो तो ऐसे ऐप अनइंस्टॉल रोक देते हैं।"],
  ["नकली ऐप से पैसा कट जाए, तो सबसे पहले?",["अगले दिन ब्रांच जाएँ","तुरंत 1930 पर कॉल और बैंक से UPI/नेट बैंकिंग बंद","ऐप वाले को मैसेज","चुप रहें"],1,"पहले घंटे में शिकायत से पैसा रुकने की संभावना सबसे ज़्यादा होती है।"],
  ["APK भेजने वाले नंबर की रिपोर्ट कहाँ करें?",["संचार साथी के ‘चक्षु’ पर","कहीं नहीं","उसी नंबर पर","सोशल मीडिया पर"],0,"चक्षु पर रिपोर्ट से ऐसे नंबर बंद किए जाते हैं।"],
  ["कौन-सी सेटिंग मैसेज से आई APK को रोकती है?",["डार्क मोड","‘अनजान स्रोत से ऐप इंस्टॉल’ बंद","ब्राइटनेस","वॉलपेपर"],1,"यह दरवाज़ा बंद हो तो APK इंस्टॉल ही नहीं होगी।"]],
 loot:[
  ["सुराग 1","सरकारी = ऑफिशियल","सरकारी ऐप सिर्फ़ Play Store या सरकारी वेबसाइट से, मैसेज के लिंक से कभी नहीं।"],
  ["सुराग 2","लालच का चारा","‘नई सैलरी’, ‘बोनस’, ‘पेंशन’ जैसे शब्द ठगों का पसंदीदा चारा हैं।"],
  ["सुराग 3","खतरनाक अनुमतियाँ","SMS, Accessibility और नोटिफ़िकेशन पढ़ने की अनुमति अनजान ऐप को कभी नहीं।"],
  ["सुराग 4","पहले इंटरनेट बंद","शक हो तो एयरप्लेन मोड, फिर ऐप की अनुमति हटाकर अनइंस्टॉल।"],
  ["सुराग 5","1930 और बैंक","पैसा कटे तो तुरंत 1930 और बैंक; पासवर्ड और UPI PIN बदलें।"],
  ["सुराग 6","चक्षु रिपोर्ट","APK भेजने वाले नंबर की रिपोर्ट चक्षु पर करें।"]],
 recap:["‘सरकारी’ नाम से मैसेज में आई APK नकली हो सकती है।","सरकारी जानकारी और ऐप सिर्फ़ ऑफिशियल पोर्टल या Play Store से।","अनजान ऐप को SMS और Accessibility की अनुमति कभी न दें।","इंस्टॉल हो जाए: इंटरनेट बंद, अनुमति हटाएँ, ऐप हटाएँ, बैंक को बताएँ।","पैसा कटे तो तुरंत 1930; भेजने वाले नंबर की चक्षु पर रिपोर्ट।","अनजान स्रोत से इंस्टॉल बंद, ऐप स्कैन और ऑटो-अपडेट चालू रखें।"]
};
CJ.case7Flags={};
})();
