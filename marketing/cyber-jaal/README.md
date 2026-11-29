# RJ NEHRA | 101 CYBER CRIME STORIES (Cyber Jaal)

These are awareness videos from the book **"साइबर जाल — 101 साइबर अपराध"**, one for each chapter. Each video:

- is at most 2:50, 1080×1920 (Reels / Shorts / WhatsApp Status);
- follows the series format: hook → original shayari → RJ Nehra intro → story → how the crime worked (flowchart) → prevention → help → closing;
- is narrated in the owner's voice (existing clone), sped up 5 % (`TEMPO=1.05`);
- has no presenter photo (owner's choice): the intro and closing are title cards;
- has no Tech Guardians branding;
- tells the true story, then the lesson, the ways to stay safe, and help (1930 / cybercrime.gov.in);
- ends with the next story.

- `stories/epNN.json`: one chapter, written as scenes.
  - Each scene has a `type` (call, chat, videocall, days, transfer, reveal, lesson, tips, help, cta), a heading, and the visual's data.
  - `vo` is the narration in Devanagari, with voice direction tags (see `../reels/tools/speak.py`).
- `src/build-story.sh stories/ep01.json <work> out/01-Name.mp4` runs these steps:
  1. narration (Kokoro + QC);
  2. owner's voice (kNN-VC, +3 Hz);
  3. music + sfx;
  4. frames from `src/story.html`;
  5. MP4 + cover JPG.

## All 101 reels (complete)

9:16 1080×1920, owner clone voice, 1.05× tempo, each with a blue/red/white thumbnail (`.jpg`).

| # | Chapter | Video · Thumbnail |
|---|---|---|
| 1 | 1. Digital Arrest स्कैम — चार दिन की अदृश्य कैद | `out/001-Digital-Arrest.mp4` (2:41) · `out/001-Digital-Arrest.jpg` |
| 2 | 2. Honey Trap — एक फ्रेंड रिक्वेस्ट की कीमत | `out/002-Honey-Trap.mp4` (2:37) · `out/002-Honey-Trap.jpg` |
| 3 | 3. Sextortion — पंद्रह सेकंड की भूल | `out/003-Sextortion.mp4` (2:19) · `out/003-Sextortion.jpg` |
| 4 | 4. Deepfake स्कैम — जब चेहरा आपका हो, सच आपका न हो | `out/004-Deepfake-Scam.mp4` (2:10) · `out/004-Deepfake-Scam.jpg` |
| 5 | 5. AI Voice Clone फ्रॉड — पापा… मैं मुसीबत में हूँ | `out/005-AI-Voice-Clone-Fraud.mp4` (1:58) · `out/005-AI-Voice-Clone-Fraud.jpg` |
| 6 | 6. WhatsApp Hijacking — OTP जिसने भरोसा चुरा लिया | `out/006-WhatsApp-Hijacking.mp4` (2:06) · `out/006-WhatsApp-Hijacking.jpg` |
| 7 | 7. APK Malware — वेतन बढ़ोतरी का झूठ | `out/007-APK-Malware.mp4` (2:13) · `out/007-APK-Malware.jpg` |
| 8 | 8. Spyware — जेब में बैठा जासूस | `out/008-Spyware.mp4` (2:18) · `out/008-Spyware.jpg` |
| 9 | 9. Fake Female Profile Trap — मुस्कान के पीछे का मिशन | `out/009-Fake-Female-Profile-Trap.mp4` (2:15) · `out/009-Fake-Female-Profile-Trap.jpg` |
| 10 | 10. सोशल मीडिया जासूसी — दुश्मन अब सीमा पर नहीं था | `out/010-Social-Media-Espionage.mp4` (2:22) · `out/010-Social-Media-Espionage.jpg` |
| 11 | 11. Geo-tagging — एक सेल्फी जिसने राज़ खोल दिए | `out/011-Geo-tagging.mp4` (2:00) · `out/011-Geo-tagging.jpg` |
| 12 | 12. फर्जी रक्षा भर्ती स्कैम — वर्दी का स्वप्न, ठगी का जाल | `out/012-Fake-Defence-Recruitment.mp4` (2:17) · `out/012-Fake-Defence-Recruitment.jpg` |
| 13 | 13. सरकारी दस्तावेज़ फर्जीवाड़ा — एक हस्ताक्षर की कीमत | `out/013-Government-Document-Forgery.mp4` (2:09) · `out/013-Government-Document-Forgery.jpg` |
| 14 | 14. फर्जी CBI / ED अधिकारी स्कैम — कानून के नाम पर लूट | `out/014-Fake-CBI-Officer.mp4` (2:17) · `out/014-Fake-CBI-Officer.jpg` |
| 15 | 15. UPI फ्रॉड — एक क्लिक… और खाता खाली | `out/015-UPI-Fraud.mp4` (2:11) · `out/015-UPI-Fraud.jpg` |
| 16 | 16. QR Code स्कैम — स्कैन किया… और सब चला गया | `out/016-QR-Code-Scam.mp4` (2:06) · `out/016-QR-Code-Scam.jpg` |
| 17 | 17. Remote Access स्कैम — धनवापसी का झाँसा | `out/017-Remote-Access-Scam.mp4` (2:12) · `out/017-Remote-Access-Scam.jpg` |
| 18 | 18. SIM Swap फ्रॉड — नंबर वही… मालिक कोई और | `out/018-SIM-Swap-Fraud.mp4` (2:16) · `out/018-SIM-Swap-Fraud.jpg` |
| 19 | 19. ATM Skimming — कार्ड जेब में था, पैसा गायब था | `out/019-ATM-Skimming.mp4` (2:23) · `out/019-ATM-Skimming.jpg` |
| 20 | 20. पेंशन स्कैम — रिटायरमेंट की कमाई पर हमला | `out/020-Pension-Scam.mp4` (2:23) · `out/020-Pension-Scam.jpg` |
| 21 | 21. सैलरी अकाउंट फ्रॉड — तनख्वाह आने से पहले चोरी | `out/021-Salary-Account-Fraud.mp4` (2:38) · `out/021-Salary-Account-Fraud.jpg` |
| 22 | 22. फर्जी सरकारी लोन स्कैम — आसान लोन, भारी नुकसान | `out/022-Fake-Government-Loan.mp4` (2:22) · `out/022-Fake-Government-Loan.jpg` |
| 23 | 23. फर्जी पुलिस Verification स्कैम — दरवाज़े पर नहीं… मोबाइल पर आई पुलिस | `out/023-Fake-Police-Verification.mp4` (2:15) · `out/023-Fake-Police-Verification.jpg` |
| 24 | 24. KYC स्कैम — आपका KYC आज ही बंद हो जाएगा | `out/024-KYC-Scam.mp4` (2:25) · `out/024-KYC-Scam.jpg` |
| 25 | 25. फर्जी Income Tax Refund स्कैम — सरकार के नाम पर | `out/025-Fake-Income-Tax-Refund.mp4` (2:13) · `out/025-Fake-Income-Tax-Refund.jpg` |
| 26 | 26. PAN कार्ड पहचान चोरी — एक दस्तावेज़… कई मुसीबतें | `out/026-PAN-Identity-Theft.mp4` (2:17) · `out/026-PAN-Identity-Theft.jpg` |
| 27 | 27. ऑनलाइन निवेश घोटाला — दोगुना मुनाफ़ा… आधी सच्चाई | `out/027-Online-Investment-Scam.mp4` (2:16) · `out/027-Online-Investment-Scam.jpg` |
| 28 | 28. फर्जी शेयर मार्केट एडवाइजर — WhatsApp वाला एक्सपर्ट | `out/028-Fake-Stock-Market-Advisor.mp4` (2:20) · `out/028-Fake-Stock-Market-Advisor.jpg` |
| 29 | 29. Cryptocurrency फ्रॉड — करोड़पति बनने का सपना | `out/029-Cryptocurrency-Fraud.mp4` (2:17) · `out/029-Cryptocurrency-Fraud.jpg` |
| 30 | 30. फर्जी ट्रेडिंग ऐप — ऐप डाउनलोड किया… पैसा गायब | `out/030-Fake-Trading-App.mp4` (2:11) · `out/030-Fake-Trading-App.jpg` |
| 31 | 31. Ransomware हमला — जब पूरा दफ्तर बंद हो गया | `out/031-Ransomware-Attack.mp4` (2:23) · `out/031-Ransomware-Attack.jpg` |
| 32 | 32. डेटा चोरी और Insider Threat — दुश्मन ऑफिस के अंदर था | `out/032-Insider-Data-Theft.mp4` (2:31) · `out/032-Insider-Data-Theft.jpg` |
| 33 | 33. रक्षा कर्मियों के परिवारों पर साइबर हमला — जवान सीमा पर था… निशाना घर बना | `out/033-Attack-on-Soldier-Families.mp4` (2:09) · `out/033-Attack-on-Soldier-Families.jpg` |
| 34 | 34. ईमेल Phishing हमला — एक मेल जिसने सब बदल दिया | `out/034-Email-Phishing-Attack.mp4` (2:13) · `out/034-Email-Phishing-Attack.jpg` |
| 35 | 35. भाग–1 का निष्कर्ष — सबसे बड़ा हथियार : जागरूकता | `out/035-Part-1-Conclusion.mp4` (2:15) · `out/035-Part-1-Conclusion.jpg` |
| 36 | 36. फेक बिजली बिल स्कैम — आखिरी चेतावनी वाला मैसेज | `out/036-Fake-Electricity-Bill.mp4` (2:14) · `out/036-Fake-Electricity-Bill.jpg` |
| 37 | 37. फेक कूरियर स्कैम — आपका पार्सल जब्त कर लिया गया है | `out/037-Fake-Courier-Scam.mp4` (2:14) · `out/037-Fake-Courier-Scam.jpg` |
| 38 | 38. जॉब फ्रॉड — सपनों की नौकरी का झूठ | `out/038-Job-Fraud.mp4` (2:16) · `out/038-Job-Fraud.jpg` |
| 39 | 39. ऑनलाइन गेमिंग फ्रॉड — एक गेम… लाखों का नुकसान | `out/039-Online-Gaming-Fraud.mp4` (2:19) · `out/039-Online-Gaming-Fraud.jpg` |
| 40 | 40. बच्चों की साइबर सुरक्षा — मासूमियत की कीमत | `out/040-Child-Cyber-Safety.mp4` (2:15) · `out/040-Child-Cyber-Safety.jpg` |
| 41 | 41. महिलाओं के खिलाफ साइबर अपराध — सोशल मीडिया की परछाई | `out/041-Cyber-Crime-Against-Women.mp4` (2:12) · `out/041-Cyber-Crime-Against-Women.jpg` |
| 42 | 42. वरिष्ठ नागरिक फ्रॉड — रिटायरमेंट के बाद की ठगी | `out/042-Senior-Citizen-Fraud.mp4` (2:09) · `out/042-Senior-Citizen-Fraud.jpg` |
| 43 | 43. ऑनलाइन शॉपिंग फ्रॉड — सस्ता सौदा, महँगी गलती | `out/043-Online-Shopping-Fraud.mp4` (2:08) · `out/043-Online-Shopping-Fraud.jpg` |
| 44 | 44. फर्जी अधिकारी की प्रोफाइल — नाम आपका… इरादा उसका | `out/044-Fake-Officer-Profile.mp4` (2:16) · `out/044-Fake-Officer-Profile.jpg` |
| 45 | 45. मैट्रिमोनियल फ्रॉड — रिश्ते की तलाश, धोखे का सफर | `out/045-Matrimonial-Fraud.mp4` (2:28) · `out/045-Matrimonial-Fraud.jpg` |
| 46 | 46. लकी ड्रॉ स्कैम — बधाई हो… आप जीत गए! | `out/046-Lucky-Draw-Scam.mp4` (2:11) · `out/046-Lucky-Draw-Scam.jpg` |
| 47 | 47. फर्जी ट्रैवल बुकिंग — छुट्टियाँ शुरू होने से पहले खत्म हो गईं | `out/047-Fake-Travel-Booking.mp4` (2:21) · `out/047-Fake-Travel-Booking.jpg` |
| 48 | 48. फर्जी सरकारी वेबसाइट — असली जैसी दिखने वाली नकली दुनिया | `out/048-Fake-Government-Website.mp4` (2:14) · `out/048-Fake-Government-Website.jpg` |
| 49 | 49. वेबसाइट Defacement — जब सरकारी वेबसाइट पर कब्ज़ा हुआ | `out/049-Website-Defacement.mp4` (2:02) · `out/049-Website-Defacement.jpg` |
| 50 | 50. सरकारी संस्थानों पर साइबर हमला — सिस्टम बंद… देश परेशान | `out/050-AIIMS-Ransomware-Attack.mp4` (2:22) · `out/050-AIIMS-Ransomware-Attack.jpg` |
| 51 | 51. बैंकिंग साइबर अटैक — जब बैंक ही निशाने पर आ गया | `out/051-Cosmos-Bank-Cyber-Attack.mp4` (2:26) · `out/051-Cosmos-Bank-Cyber-Attack.jpg` |
| 52 | 52. हेल्थ सेक्टर साइबर हमला — अस्पताल की साँसें थम गईं | `out/052-Hospital-Ransomware.mp4` (2:11) · `out/052-Hospital-Ransomware.jpg` |
| 53 | 53. शिक्षा संस्थानों का डेटा लीक — छात्रों का भविष्य बिक गया | `out/053-University-Data-Leak.mp4` (2:09) · `out/053-University-Data-Leak.jpg` |
| 54 | 54. Critical Infrastructure पर हमला — अँधेरे की साजिश | `out/054-Critical-Infrastructure-Attack.mp4` (2:24) · `out/054-Critical-Infrastructure-Attack.jpg` |
| 55 | 55. Supply Chain Attack — हमला किसी और पर… नुकसान आपका | `out/055-Supply-Chain-Attack.mp4` (2:12) · `out/055-Supply-Chain-Attack.jpg` |
| 56 | 56. सोशल मीडिया Intelligence — आपकी पोस्ट… उनकी जानकारी | `out/056-Social-Media-Intelligence.mp4` (2:09) · `out/056-Social-Media-Intelligence.jpg` |
| 57 | 57. OSINT का दुरुपयोग — आपने खुद ही सब बता दिया | `out/057-OSINT-Misuse.mp4` (2:10) · `out/057-OSINT-Misuse.jpg` |
| 58 | 58. Dark Web डेटा बिक्री — आपकी पहचान बिक चुकी है | `out/058-Dark-Web-Data-Sale.mp4` (2:20) · `out/058-Dark-Web-Data-Sale.jpg` |
| 59 | 59. फर्जी NGO और चैरिटी फ्रॉड — मदद के नाम पर धोखा | `out/059-Fake-NGO-Fraud.mp4` (2:04) · `out/059-Fake-NGO-Fraud.jpg` |
| 60 | 60. क्रिप्टो माइनिंग Malware — आपका कंप्यूटर… किसी और की कमाई | `out/060-Cryptojacking-Malware.mp4` (2:08) · `out/060-Cryptojacking-Malware.jpg` |
| 61 | 61. फेक न्यूज़ और Misinformation — एक झूठ जिसने शहर हिला दिया | `out/061-Fake-News-Kills.mp4` (2:23) · `out/061-Fake-News-Kills.jpg` |
| 62 | 62. Video Conference फ्रॉड — मीटिंग में बैठा अनजान मेहमान | `out/062-Video-Conference-Intrusion.mp4` (2:06) · `out/062-Video-Conference-Intrusion.jpg` |
| 63 | 63. सोशल मीडिया DM Phishing — इनबॉक्स का जाल | `out/063-Social-Media-DM-Phishing.mp4` (2:04) · `out/063-Social-Media-DM-Phishing.jpg` |
| 64 | 64. आधार Biometric फ्रॉड — आपकी उँगली… उनका पैसा | `out/064-Aadhaar-Biometric-Fraud.mp4` (2:26) · `out/064-Aadhaar-Biometric-Fraud.jpg` |
| 65 | 65. पब्लिक Wi-Fi अटैक — फ्री इंटरनेट की भारी कीमत | `out/065-Public-Wi-Fi-Attack.mp4` (2:02) · `out/065-Public-Wi-Fi-Attack.jpg` |
| 66 | 66. Like & Earn स्कैम — लाइक करते-करते कर्ज़ में | `out/066-Like-and-Earn-Scam.mp4` (2:25) · `out/066-Like-and-Earn-Scam.jpg` |
| 67 | 67. FASTag KYC स्कैम — सफर शुरू होने से पहले ठगी | `out/067-FASTag-KYC-Scam.mp4` (2:05) · `out/067-FASTag-KYC-Scam.jpg` |
| 68 | 68. फर्जी ट्रैफिक चालान — एक SMS… और खाली खाता | `out/068-Fake-Traffic-Challan.mp4` (2:03) · `out/068-Fake-Traffic-Challan.jpg` |
| 69 | 69. मिसकॉल स्कैम — सिर्फ एक मिस्ड कॉल | `out/069-Missed-Call-Scam.mp4` (2:08) · `out/069-Missed-Call-Scam.jpg` |
| 70 | 70. फर्जी बीमा और पॉलिसी स्कैम — सुरक्षा के नाम पर नुकसान | `out/070-Fake-Insurance-Scam.mp4` (2:17) · `out/070-Fake-Insurance-Scam.jpg` |
| 71 | 71. भाग–2 का निष्कर्ष — लालच, भरोसा और जल्दबाज़ी | `out/071-Part-2-Conclusion.mp4` (2:08) · `out/071-Part-2-Conclusion.jpg` |
| 72 | 72. AI Voice Clone स्कैम — पापा… मैं मुसीबत में हूँ | `out/072-AI-Voice-Clone-Scam.mp4` (2:08) · `out/072-AI-Voice-Clone-Scam.jpg` |
| 73 | 73. AI वीडियो कॉल फ्रॉड — कैमरे के सामने कोई और था | `out/073-AI-Video-Call-Fraud.mp4` (2:09) · `out/073-AI-Video-Call-Fraud.jpg` |
| 74 | 74. AI चैटबॉट धोखाधड़ी — जिसने इंसान बनकर भरोसा जीता | `out/074-AI-Chatbot-Fraud.mp4` (2:06) · `out/074-AI-Chatbot-Fraud.jpg` |
| 75 | 75. Deepfake न्यूज़ — एक झूठ जिसने देश को हिला दिया | `out/075-Deepfake-News.mp4` (2:14) · `out/075-Deepfake-News.jpg` |
| 76 | 76. QR Code रिप्लेसमेंट स्कैम — एक स्टिकर… लाखों का नुकसान | `out/076-QR-Code-Replacement-Scam.mp4` (2:08) · `out/076-QR-Code-Replacement-Scam.jpg` |
| 77 | 77. eSIM फ्रॉड — बिना फोन छुए नंबर चोरी | `out/077-eSIM-Fraud.mp4` (2:28) · `out/077-eSIM-Fraud.jpg` |
| 78 | 78. क्लाउड Data Breach — जब आपकी फाइलें किसी और की हो गईं | `out/078-Cloud-Data-Breach.mp4` (2:09) · `out/078-Cloud-Data-Breach.jpg` |
| 79 | 79. स्मार्टफोन ऐप परमिशन फ्रॉड — आपने खुद दरवाज़ा खोल दिया | `out/079-App-Permission-Fraud.mp4` (2:21) · `out/079-App-Permission-Fraud.jpg` |
| 80 | 80. Smart Home हैकिंग — जब आपका घर आपको ही देखने लगा | `out/080-Smart-Home-Hacking.mp4` (2:13) · `out/080-Smart-Home-Hacking.jpg` |
| 81 | 81. IoT डिवाइस अटैक — इंटरनेट से जुड़ी हर चीज़ सुरक्षित नहीं होती | `out/081-IoT-Device-Attack.mp4` (2:20) · `out/081-IoT-Device-Attack.jpg` |
| 82 | 82. स्मार्ट CCTV हैक — कैमरा सुरक्षा का था… निगरानी अपराधी कर रहे थे | `out/082-Smart-CCTV-Hack.mp4` (2:08) · `out/082-Smart-CCTV-Hack.jpg` |
| 83 | 83. बच्चों के गेमिंग अकाउंट हैक — खेल-खेल में पहचान चोरी | `out/083-Kids-Gaming-Account-Hack.mp4` (2:02) · `out/083-Kids-Gaming-Account-Hack.jpg` |
| 84 | 84. सोशल मीडिया Influencer फ्रॉड — फॉलोअर्स के नाम पर धोखा | `out/084-Fake-Followers-Fraud.mp4` (2:02) · `out/084-Fake-Followers-Fraud.jpg` |
| 85 | 85. फर्जी NGO और Crowdfunding स्कैम — मदद की अपील… ठगी का खेल | `out/085-Fake-Crowdfunding-Scam.mp4` (2:17) · `out/085-Fake-Crowdfunding-Scam.jpg` |
| 86 | 86. Digital Arrest 2.0 — AI के साथ लौटे अपराधी | `out/086-Digital-Arrest-2-0.mp4` (2:31) · `out/086-Digital-Arrest-2-0.jpg` |
| 87 | 87. Cyber Bullying — शब्दों के घाव | `out/087-Cyber-Bullying.mp4` (2:22) · `out/087-Cyber-Bullying.jpg` |
| 88 | 88. ऑनलाइन स्टॉक मार्केट गुरु — करोड़ों के सपनों का कारोबार | `out/088-Fake-Stock-Market-Guru.mp4` (2:02) · `out/088-Fake-Stock-Market-Guru.jpg` |
| 89 | 89. क्रिप्टो इन्वेस्टमेंट स्कैम — रातों-रात अमीर बनने का सपना | `out/089-Crypto-Investment-Scam.mp4` (2:02) · `out/089-Crypto-Investment-Scam.jpg` |
| 90 | 90. Dark Web — जहाँ आपकी पहचान बिकती है | `out/090-Dark-Web-Data-Racket.mp4` (2:18) · `out/090-Dark-Web-Data-Racket.jpg` |
| 91 | 91. Data Broker — आपकी जानकारी की खुली नीलामी | `out/091-Data-Broker.mp4` (2:00) · `out/091-Data-Broker.jpg` |
| 92 | 92. पासवर्ड री-यूज़ का खतरा — एक पासवर्ड… सौ मुसीबतें | `out/092-Password-Reuse-Danger.mp4` (2:07) · `out/092-Password-Reuse-Danger.jpg` |
| 93 | 93. सार्वजनिक Wi-Fi का जाल — फ्री इंटरनेट की असली कीमत | `out/093-Public-Wi-Fi-Trap.mp4` (2:13) · `out/093-Public-Wi-Fi-Trap.jpg` |
| 94 | 94. डिजिटल वसीयत — मौत के बाद भी ज़िंदा रहता डेटा | `out/094-Digital-Will.mp4` (2:13) · `out/094-Digital-Will.jpg` |
| 95 | 95. बच्चों के लिए साइबर सुरक्षा — अगली पीढ़ी की डिजिटल ढाल | `out/095-Cyber-Safety-for-Kids.mp4` (2:08) · `out/095-Cyber-Safety-for-Kids.jpg` |
| 96 | 96. वरिष्ठ नागरिकों की डिजिटल सुरक्षा — अनुभव बड़ा, लेकिन खतरा नया | `out/096-Digital-Safety-for-Seniors.mp4` (2:10) · `out/096-Digital-Safety-for-Seniors.jpg` |
| 97 | 97. महिलाओं की साइबर सुरक्षा — ऑनलाइन सम्मान की रक्षा | `out/097-Cyber-Safety-for-Women.mp4` (2:02) · `out/097-Cyber-Safety-for-Women.jpg` |
| 98 | 98. छोटे व्यापारियों पर साइबर हमला — दुकान बंद नहीं हुई… सिस्टम बंद हो गया | `out/098-Cyber-Attack-on-Small-Business.mp4` (2:11) · `out/098-Cyber-Attack-on-Small-Business.jpg` |
| 99 | 99. परिवार की डिजिटल सुरक्षा योजना — पूरे परिवार की साइबर ढाल | `out/099-Family-Cyber-Safety-Plan.mp4` (2:15) · `out/099-Family-Cyber-Safety-Plan.jpg` |
| 100 | 100. Cyber Hygiene — रोज़ की छोटी आदतें, बड़ी सुरक्षा | `out/100-Cyber-Hygiene.mp4` (2:05) · `out/100-Cyber-Hygiene.jpg` |
| 101 | 101. अंतिम अध्याय — सबसे बड़ा एंटीवायरस : जागरूक इंसान | `out/101-The-Final-Chapter.mp4` (2:20) · `out/101-The-Final-Chapter.jpg` |
