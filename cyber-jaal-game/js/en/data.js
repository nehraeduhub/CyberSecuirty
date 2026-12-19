/* Cyber Rakshak – डिजिटल सुरक्षा की जंग: 10 stages, 101 levels. Every level is a different cyber crime (no crime twice).
   LEVELS[n-1] = [title, the crime in Hindi]. Level 10 of every stage is its finale; level 101 is the final boss. */
window.CJ_DATA=(function(){
const SNAME=[["Digital Trap","Digital Trap"],["Money Trap","Money Trap"],["Fake Authority","Fake uniform, real fraud"],["Social Media Web","Social media web"],
 ["Defence Front","Defence front"],["Device Hijack","Phone hijack"],["AI Illusion","The AI illusion"],["Everyday Traps","Everyday traps"],["Smart World Attack","Attack on the smart world"],["The Final War","The final war"]];
const LEVELS=[
 /* STAGE 01 – Digital Trap */
 ["The Fake Message","Fake message: the power-cut SMS"],["Phishing Attack","Email phishing"],["The Lottery Trap","Lottery and lucky-draw scam"],["Fake Job Offer","The job trap"],["KYC Scam","KYC update fraud"],
 ["The OTP Trap","OTP fraud"],["Bank Account Alert","Fake bank alert"],["Fake Customer Care","Fake customer care"],["Malicious Link","Malicious link"],["The Digital Trap","Stage finale: the Digital Trap gang"],
 /* STAGE 02 – Money Trap */
 ["UPI Fraud","UPI Fraud"],["QR Code Scam","QR code scam"],["SIM Swap","SIM swap fraud"],["ATM Skimming","ATM skimming"],["Instant Loan App","The loan-app trap"],
 ["Stock Market Guru","Fake stock-market adviser"],["Crypto Investment Scam","Crypto investment fraud"],["Fake Trading App","Fake Trading App"],["Salary Account Fraud","Salary Account Fraud"],["The Money Heist","Stage finale: cyber attack on banking"],
 /* STAGE 03 – Fake Authority */
 ["Digital Arrest","Digital Arrest Scam"],["Fake CBI / ED Officer","Fake CBI / ED officer"],["Fake Police Verification","Fake police verification"],["Tax Refund Trap","Fake income-tax refund"],["Fake Traffic Challan","Fake Traffic Challan"],
 ["Fake Scholarship","Fake scholarship scam"],["FASTag KYC Scam","FASTag KYC Scam"],["Fake Government Loan","Fake government loan scheme"],["Fake Government Website","Fake Government Website"],["The Forged Seal","Stage finale: forged government documents"],
 /* STAGE 04 – Social Media Web */
 ["Honey Trap","Honey Trap"],["Fake Female Profile","Fake female profile"],["Sextortion","Sextortion"],["DM Phishing","Social media DM phishing"],["Like & Earn","Like-and-earn scam"],
 ["Influencer Fraud","Influencer fraud"],["Matrimonial Fraud","Matrimonial Fraud"],["Fake Officer Profile","Fake officer's profile"],["Cyber Bullying","Cyber bullying"],["The Spy Network","Stage finale: social media espionage"],
 /* STAGE 05 – Defence Front */
 ["Geo-tagging","Geo-tagging"],["Fake Defence Recruitment","Fake defence recruitment"],["Families Under Attack","Cyber attack on defence families"],["OSINT Misuse","Misuse of OSINT"],["Pension Scam","Pension Scam"],
 ["Fake Welfare Scheme","Fake welfare scheme"],["Fake Posting Order","Fake transfer order"],["Insider Threat","Data theft and the insider threat"],["Spyware","Spyware"],["Operation Shadow","Stage finale: social media intelligence"],
 /* STAGE 06 – Device Hijack */
 ["WhatsApp Hijack","WhatsApp Hijacking"],["APK Malware","APK malware"],["Remote Access","Remote access scam"],["App Permission Fraud","App permission fraud"],["Password Reuse","One password, a hundred dangers"],
 ["Public Wi-Fi Attack","The public Wi-Fi trap"],["Crypto-mining Malware","Crypto-mining malware"],["eSIM Fraud","eSIM Fraud"],["Fake Meeting Link","Video conference fraud"],["Ransomware Strike","Stage finale: ransomware attack"],
 /* STAGE 07 – AI Illusion */
 ["Deepfake Video","Deepfake video scam"],["AI Voice Clone","AI voice clone"],["AI Video Call","AI Video Call Fraud"],["AI Chatbot Fraud","AI Chatbot Fraud"],["Deepfake News","Deepfake news"],
 ["Fake News","Fake news and rumours"],["Aadhaar Biometric Fraud","Aadhaar biometric fraud"],["PAN Identity Theft","PAN Card Identity Theft"],["Data Broker","Data broker"],["Dark Web Market","Stage finale: data sold on the dark web"],
 /* STAGE 08 – Everyday Traps */
 ["Online Shopping Fraud","Online Shopping Fraud"],["Fake Courier","Fake courier scam"],["Fake Travel Booking","Fake Travel Booking"],["Missed Call Scam","Missed Call Scam"],["Fake Insurance Policy","Fake insurance policy"],
 ["Fake Charity","Fake NGO and crowdfunding"],["QR Sticker Swap","The swapped shop QR"],["Online Gaming Fraud","Online Gaming Fraud"],["Kids' Game Hack","Children's gaming account hack"],["Small Business Attack","Stage finale: attack on small businesses"],
 /* STAGE 09 – Smart World Attack */
 ["Smart Home Hack","Smart home hacking"],["IoT Device Attack","IoT Device Attack"],["CCTV Hack","Smart CCTV Hack"],["Cloud Data Breach","Cloud data breach"],["Website Defacement","Website defacement"],
 ["Attack on Government","Cyber Attacks on Government Bodies"],["Hospital Under Attack","Cyber attack on the health sector"],["School Data Leak","Education Data Leak"],["Supply Chain Attack","Supply chain attack"],["Blackout","Stage finale: attack on critical infrastructure"],
 /* STAGE 10 – The Final War */
 ["Senior Citizen Fraud","Senior Citizen Fraud"],["Online Harassment","Online crimes against women"],["Child Grooming","Luring children online"],["Cyber Stalking","Cyber stalking"],["Profile Clone","A fake account in your name"],
 ["Marketplace Fraud","Online buy-and-sell fraud"],["Digital Legacy Fraud","Misuse of a digital legacy"],["Caller ID Spoofing","Number spoofing"],["The Foreign Gift","Foreign gift and customs scam"],["Mule Account Trap","The rented-account trap"],
 ["The Final Boss","The last chapter: the final boss"]];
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
const TEASE={1:"Your power will be cut tonight…?",2:"Change your password today!",3:"You have won 25 lakh!",4:"₹40,000 a month from home",5:"Your account will be closed today",
 6:"Just tell me that 6-digit number",7:"₹24,999 debited… wasn't you?",8:"A ‘helpline’ number found on Google",9:"The government is giving free recharge!",21:"You are under digital arrest, do not hang up",31:"One friend request… and months of chatting",32:"‘Simran’ just wants to know a little",33:"11 at night… an unknown video call",40:"325 friend requests in two weeks",49:"Something said only on the phone: how do they know?",51:"A code went to your number by mistake",52:"Download the 8th CPC Salary Calculator",61:"An IPS officer's video: ₹30,000 from home",62:"Papa… I'm in trouble",10:"One night, four attacks… and the gang's mastermind"};
/* each playable level: [chapters, minutes] (the level files load only when a level starts) */
const META=Object.fromEntries(PLAYABLE.map(n=>[n,[9,n===21?10:11]]));
const RANKS=[[0,"Recruit"],[300,"Cyber Cadet"],[900,"Cyber Scout"],[2000,"Cyber Rakshak"],[4000,"Cyber Commando"],[8000,"Cyber General"]];
return {BOOK,SAMPLE,META,TEASE,STAGES,CRIME,SNAME,PART,SFIRST,SLAST,PCOL,PNAME,BOSS,PLAYABLE,RANKS};
})();
