/* Cyber Rakshak – डिजिटल सुरक्षा की जंग: 10 stages, 101 levels. Every level is a different cyber crime (no crime twice).
   LEVELS[n-1] = [title, the crime in Hindi]. Level 10 of every stage is its finale; level 101 is the final boss. */
window.CJ_DATA=(function(){
const SNAME=[["Digital Trap","डिजिटल जाल"],["Money Trap","पैसों का जाल"],["Fake Authority","नकली वर्दी, असली ठगी"],["Social Media Web","सोशल मीडिया का जाल"],
 ["Defence Front","रक्षा मोर्चा"],["Device Hijack","फोन पर कब्ज़ा"],["AI Illusion","AI का भ्रम"],["Everyday Traps","रोज़ की ठगी"],["Smart World Attack","स्मार्ट दुनिया पर हमला"],["The Final War","अंतिम जंग"]];
const LEVELS=[
 /* STAGE 01 – Digital Trap */
 ["The Fake Message","फर्जी मैसेज: बिजली कटने का SMS"],["Phishing Attack","ईमेल फ़िशिंग"],["The Lottery Trap","लॉटरी और लकी ड्रॉ स्कैम"],["Fake Job Offer","नौकरी का झाँसा"],["KYC Scam","KYC अपडेट ठगी"],
 ["The OTP Trap","OTP ठगी"],["Bank Account Alert","नकली बैंक अलर्ट"],["Fake Customer Care","नकली कस्टमर केयर"],["Malicious Link","खतरनाक लिंक"],["The Digital Trap","स्टेज फ़िनाले: डिजिटल जाल गिरोह"],
 /* STAGE 02 – Money Trap */
 ["UPI Fraud","UPI फ्रॉड"],["QR Code Scam","QR कोड स्कैम"],["SIM Swap","SIM स्वैप फ्रॉड"],["ATM Skimming","ATM स्किमिंग"],["Instant Loan App","लोन ऐप का जाल"],
 ["Stock Market Guru","फर्जी शेयर मार्केट एडवाइज़र"],["Crypto Investment Scam","क्रिप्टो निवेश ठगी"],["Fake Trading App","फर्जी ट्रेडिंग ऐप"],["Salary Account Fraud","सैलरी अकाउंट फ्रॉड"],["The Money Heist","स्टेज फ़िनाले: बैंकिंग साइबर हमला"],
 /* STAGE 03 – Fake Authority */
 ["Digital Arrest","डिजिटल अरेस्ट स्कैम"],["Fake CBI / ED Officer","फर्जी CBI / ED अधिकारी"],["Fake Police Verification","फर्जी पुलिस वेरिफ़िकेशन"],["Tax Refund Trap","फर्जी इनकम टैक्स रिफंड"],["Fake Traffic Challan","फर्जी ट्रैफिक चालान"],
 ["Fake Scholarship","फर्जी छात्रवृत्ति स्कैम"],["FASTag KYC Scam","FASTag KYC स्कैम"],["Fake Government Loan","फर्जी सरकारी लोन योजना"],["Fake Government Website","फर्जी सरकारी वेबसाइट"],["The Forged Seal","स्टेज फ़िनाले: सरकारी दस्तावेज़ फर्जीवाड़ा"],
 /* STAGE 04 – Social Media Web */
 ["Honey Trap","हनी ट्रैप"],["Fake Female Profile","फर्जी महिला प्रोफ़ाइल"],["Sextortion","सेक्सटॉर्शन"],["DM Phishing","सोशल मीडिया DM फ़िशिंग"],["Like & Earn","लाइक करो, कमाओ स्कैम"],
 ["Influencer Fraud","इन्फ्लुएंसर फ्रॉड"],["Matrimonial Fraud","मैट्रिमोनियल फ्रॉड"],["Fake Officer Profile","फर्जी अधिकारी की प्रोफ़ाइल"],["Cyber Bullying","साइबर बुलिंग"],["The Spy Network","स्टेज फ़िनाले: सोशल मीडिया जासूसी"],
 /* STAGE 05 – Defence Front */
 ["Geo-tagging","जियो-टैगिंग"],["Fake Defence Recruitment","फर्जी रक्षा भर्ती"],["Families Under Attack","रक्षा परिवारों पर साइबर हमला"],["OSINT Misuse","OSINT का दुरुपयोग"],["Pension Scam","पेंशन स्कैम"],
 ["Fake Welfare Scheme","फर्जी कल्याण योजना"],["Fake Posting Order","फर्जी तबादला आदेश"],["Insider Threat","डेटा चोरी और इनसाइडर खतरा"],["Spyware","स्पाइवेयर"],["Operation Shadow","स्टेज फ़िनाले: सोशल मीडिया इंटेलिजेंस"],
 /* STAGE 06 – Device Hijack */
 ["WhatsApp Hijack","व्हाट्सऐप हाईजैकिंग"],["APK Malware","APK मालवेयर"],["Remote Access","रिमोट एक्सेस स्कैम"],["App Permission Fraud","ऐप परमिशन फ्रॉड"],["Password Reuse","एक पासवर्ड, सौ खतरे"],
 ["Public Wi-Fi Attack","पब्लिक Wi-Fi का जाल"],["Crypto-mining Malware","क्रिप्टो माइनिंग मालवेयर"],["eSIM Fraud","eSIM फ्रॉड"],["Fake Meeting Link","वीडियो कॉन्फ्रेंस फ्रॉड"],["Ransomware Strike","स्टेज फ़िनाले: रैनसमवेयर हमला"],
 /* STAGE 07 – AI Illusion */
 ["Deepfake Video","डीपफेक वीडियो स्कैम"],["AI Voice Clone","AI वॉइस क्लोन"],["AI Video Call","AI वीडियो कॉल फ्रॉड"],["AI Chatbot Fraud","AI चैटबॉट धोखाधड़ी"],["Deepfake News","डीपफेक न्यूज़"],
 ["Fake News","फेक न्यूज़ और अफ़वाह"],["Aadhaar Biometric Fraud","आधार बायोमेट्रिक फ्रॉड"],["PAN Identity Theft","PAN कार्ड पहचान चोरी"],["Data Broker","डेटा ब्रोकर"],["Dark Web Market","स्टेज फ़िनाले: डार्क वेब पर डेटा बिक्री"],
 /* STAGE 08 – Everyday Traps */
 ["Online Shopping Fraud","ऑनलाइन शॉपिंग फ्रॉड"],["Fake Courier","फर्जी कूरियर स्कैम"],["Fake Travel Booking","फर्जी ट्रैवल बुकिंग"],["Missed Call Scam","मिसकॉल स्कैम"],["Fake Insurance Policy","फर्जी बीमा पॉलिसी"],
 ["Fake Charity","फर्जी NGO और क्राउडफंडिंग"],["QR Sticker Swap","दुकान का QR बदलना"],["Online Gaming Fraud","ऑनलाइन गेमिंग फ्रॉड"],["Kids' Game Hack","बच्चों का गेमिंग अकाउंट हैक"],["Small Business Attack","स्टेज फ़िनाले: छोटे व्यापारियों पर हमला"],
 /* STAGE 09 – Smart World Attack */
 ["Smart Home Hack","स्मार्ट होम हैकिंग"],["IoT Device Attack","IoT डिवाइस अटैक"],["CCTV Hack","स्मार्ट CCTV हैक"],["Cloud Data Breach","क्लाउड डेटा ब्रीच"],["Website Defacement","वेबसाइट डिफ़ेसमेंट"],
 ["Attack on Government","सरकारी संस्थानों पर साइबर हमला"],["Hospital Under Attack","हेल्थ सेक्टर पर साइबर हमला"],["School Data Leak","शिक्षा संस्थानों का डेटा लीक"],["Supply Chain Attack","सप्लाई चेन अटैक"],["Blackout","स्टेज फ़िनाले: क्रिटिकल इंफ्रास्ट्रक्चर पर हमला"],
 /* STAGE 10 – The Final War */
 ["Senior Citizen Fraud","वरिष्ठ नागरिक फ्रॉड"],["Online Harassment","महिलाओं के खिलाफ ऑनलाइन अपराध"],["Child Grooming","बच्चों को ऑनलाइन फँसाना"],["Cyber Stalking","साइबर स्टॉकिंग"],["Profile Clone","आपके नाम का नकली अकाउंट"],
 ["Marketplace Fraud","ऑनलाइन खरीद-बिक्री ठगी"],["Digital Legacy Fraud","डिजिटल वसीयत का दुरुपयोग"],["Caller ID Spoofing","नंबर स्पूफ़िंग"],["The Foreign Gift","विदेशी गिफ्ट और कस्टम स्कैम"],["Mule Account Trap","किराये के खाते का जाल"],
 ["The Final Boss","अंतिम अध्याय: फाइनल बॉस"]];
const STAGES=LEVELS.map(l=>l[0]),CRIME=LEVELS.map(l=>l[1]);
/* stage of a level (0-9) and its levels */
const PART=n=>Math.min(9,Math.floor((n-1)/10)),SFIRST=k=>k*10+1,SLAST=k=>k===9?101:k*10+10;
const PCOL=["#38bdf8","#f2c14e","#f97316","#ec4899","#84cc16","#a78bfa","#22d3ee","#fb7185","#facc15","#ef4444"];
const PNAME=SNAME.map((s,k)=>`STAGE ${String(k+1).padStart(2,"0")} – ${s[0]}`);
const BOSS=[10,20,30,40,50,60,70,80,90,101];
/* SAMPLE: the book's first 10 stories (chapters 1-10), each a voiced story and then its level, open now in Hindi only.
   BOOK[k] = the level of chapter k+1 */
const BOOK=[21,31,33,61,62,51,52,49,32,40];
const SAMPLE=window.CJ&&CJ.lang==="en"?[]:BOOK.slice();
const PLAYABLE=[1,2,3,4,5,6,7,8,9,10].concat(SAMPLE);
/* the hook line of each level, shown on the level board (a teaser, not the answer) */
const TEASE={1:"आज रात बिजली कट जाएगी…?",2:"पासवर्ड आज ही बदलें!",3:"आपने 25 लाख जीते हैं!",4:"घर बैठे ₹40,000 महीना",5:"आपका खाता आज बंद हो जाएगा",
 6:"बस वह 6 अंकों वाला नंबर बता दीजिए",7:"₹24,999 कट गए… आप नहीं थे?",8:"गूगल पर मिला ‘हेल्पलाइन’ नंबर",9:"सरकार दे रही है मुफ़्त रिचार्ज!",21:"आप डिजिटल अरेस्ट में हैं, फोन मत काटिए",31:"एक फ्रेंड रिक्वेस्ट… और महीनों की बातचीत",32:"‘सिमरन’ बस थोड़ा-सा जानना चाहती है",33:"रात 11 बजे… एक अनजान वीडियो कॉल",40:"दो हफ़्ते में 325 फ्रेंड रिक्वेस्ट",49:"जो बात सिर्फ़ फोन पर हुई, वो उन्हें कैसे पता?",51:"गलती से तुम्हारे नंबर पर कोड चला गया",52:"8th CPC Salary Calculator डाउनलोड करें",61:"IPS अधिकारी का वीडियो: घर बैठे ₹30,000",62:"पापा… मैं मुसीबत में हूँ",10:"एक रात, चार हमले… और गिरोह का सरगना"};
/* each playable level: [chapters, minutes] (the level files load only when a level starts) */
const META=Object.fromEntries(PLAYABLE.map(n=>[n,[9,n===21?10:11]]));
const RANKS=[[0,"रिक्रूट"],[300,"साइबर कैडेट"],[900,"साइबर स्काउट"],[2000,"साइबर रक्षक"],[4000,"साइबर कमांडो"],[8000,"साइबर जनरल"]];
return {BOOK,SAMPLE,META,TEASE,STAGES,CRIME,SNAME,PART,SFIRST,SLAST,PCOL,PNAME,BOSS,PLAYABLE,RANKS};
})();
