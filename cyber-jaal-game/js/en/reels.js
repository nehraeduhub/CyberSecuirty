/* Cyber Jaal: the revision reel of every case. It unlocks once the case is solved.
   crime: the crime's name, revealed only at the end
   line: one line on what the crime is
   how: how the crime is done, step by step [icon, title, line]
   you: what the player did to solve the case (the chapters they played)
   flags: the warning signs
   safe: the phone settings that protect you
   help: where to get help for this crime
   tags: hashtags shown under the reel */
(function(){
const CJ=window.CJ=window.CJ||{};
CJ.reels={
1:{crime:"Digital Arrest Scam",line:"Scammers pose as fake police or CBI, ‘arrest’ people on video calls and extort money by scaring them.",
 how:[["📞","Unknown call","A call from ‘police headquarters’: terror funding has happened through your Aadhaar."],
  ["📄","Fake FIR","An FIR arrives by message, with your real name and address, so that the fear feels real."],
  ["🎥","‘Arrest’ on a video call","An ‘officer’ in uniform: keep the camera on, don't talk to anyone."],
  ["💸","The ‘safe account’","In the name of the investigation, they get all your savings sent to their account."]],
 you:["Gave no personal details on the call","Caught the FIR's lies, blocked and reported the number","Checked for yourself with 112 and the police post","Didn't accept the video call ‘arrest’, told the family everything","Reported the scammer's number on Chakshu","For Sharma ji: a 1930 call in the golden hour and a portal complaint","Changed the phone's safety settings"],
 flags:["There is nothing like ‘digital arrest’ in the law","The police never arrest or question anyone on a video call","If they say ‘don't tell anyone’, it is surely a scam","No agency asks for money in a ‘safe account’"],
 safe:["Silence unknown callers","Profile photo visible to contacts only","Keep two-step verification on","Keep caller ID and spam protection on","Keep app installs from unknown sources off"],
 help:"If a scary call comes, cut it and ask 112. If money has gone, call 1930 at once.",tags:"#DigitalArrest #CyberJaal #1930"},
2:{crime:"Honey Trap",line:"A beautiful fake profile lays a trap of friendship and love to extract secret information or money.",
 how:[["💌","Friend requests","An unknown profile with beautiful photos: brand new, with only a few friends."],
  ["💬","Sweet talk","Winning trust, then slowly asking about duty, postings and the camp."],
  ["💰","Unknown money","Sending money to the account to claim a favour and create evidence to trap you."],
  ["⚠️","Blackmail","Then more information is demanded in the name of that same chat and money."]],
 you:["Checked the profile before accepting the request","Gave no duty information in the chat","Told the security officer about the unknown money","Saved the chat, then blocked and reported","Locked your social profile","Handed the evidence to the Cyber Cell"],
 flags:["A new profile, few friends, only beautiful photos","Love and personal talk too soon","Questions about work, location and the camp","Money arriving in your account for no reason"],
 safe:["Lock profile","Hide your friend list","Hide your phone number","Keep location tags off","Limit requests from strangers"],
 help:"If you are a soldier, tell your unit's security officer at once. Complain on cybercrime.gov.in.",tags:"#HoneyTrap #CyberJaal #StaySafe"},
3:{crime:"Sextortion",line:"Recording an unknown video call and extorting money with threats of shame through a fake obscene video.",
 how:[["📹","Unknown video call","A video call at night from an unknown number, with an obscene recording playing."],
  ["🎬","Recording","Your face is added and a fake video is made in a few seconds."],
  ["⏰","Threat and deadline","‘Send money, or we'll send the video to your relatives.’"],
  ["👮","Fake police","Then more money, from the ‘police’, to ‘close the case’."]],
 you:["Cut the unknown video call at once","Sent no money when threatened, saved the evidence","Recognised the fake police asking for money","Told a trusted neighbour everything","Went to the police post and complained","Filed a complaint on the portal with the number and UPI ID","Strengthened the privacy settings"],
 flags:["A video call from an unknown number","A money deadline and threats","‘Police’ who ‘close the case’ for money","Pay once, and the demands keep growing"],
 safe:["Silence unknown callers","Profile photo for contacts only","About for contacts only","Last seen for contacts only","Keep spam protection on"],
 help:"Not shame: complain. Don't pay the blackmailer; complain at the police station and on cybercrime.gov.in.",tags:"#Sextortion #CyberJaal #DontPay"},
4:{crime:"Deepfake Scam",line:"Cheating people with a fake AI video of a real officer or a famous face.",
 how:[["📱","The Viral Video","An ‘IPS officer's’ video: a ‘government scheme’ to earn from home."],
  ["🤖","AI's fake face","The lips and voice don't match, the eyes don't blink."],
  ["🔁","The forward trap","As it spreads through the neighbourhood group, trust in the video grows."],
  ["💸","Registration fee","First ₹499, then ₹4,999… the money goes, the earnings never come."]],
 you:["Caught the deepfake signs in the video","Warned the neighbourhood group","Confirmed with the official .gov.in website","Reported the video as ‘fake identity’","Stopped Kamla Aunty from sending money","Got the complaint filed by calling 1930","Set the privacy of your photos and videos"],
 flags:["Lips and voice don't match","Eyes don't blink, edges of the face are blurred","Asking a fee for a ‘government scheme’","A number or link given only in the video"],
 safe:["Lock profile","Posts for friends only","Turn on profile picture guard","Turn off reel and video downloads","Turn on approval before tags"],
 help:"Check any scheme on a .gov.in website first. If money has gone, call 1930 at once.",tags:"#Deepfake #CyberJaal #VerifyFirst"},
5:{crime:"AI Voice Clone Fraud",line:"Copying a loved one's voice with AI, staging an ‘emergency’ and demanding money at once.",
 how:[["🎙️","Stealing the voice","A few seconds of voice from social media reels is enough."],
  ["📞","A crying call","A son's voice from an unknown number: ‘Papa, I'm in trouble.’"],
  ["⏱️","Pressure to hurry","‘Send the money now, and don't tell anyone.’"],
  ["🏦","Money gone","In a panic, the family deposits the money at once."]],
 you:["Asked the caller questions without panicking","Calmed your wife Sarita","Checked by calling Arjun and his friend Rohan yourself","Stopped the money from being deposited at the bank","Set a family secret code word","Called 1930 in the golden hour","Reported the scammer's number on Chakshu"],
 flags:["A familiar voice, but an unknown number","Crying, shouting and pressure to hurry","‘Don't tell anyone’","Dodging when you ask questions"],
 safe:["Silence unknown callers","Keep spam protection on","Lock profile","Turn off reel downloads","Keep a family secret code word"],
 help:"First cut the call and call that person yourself. If money has gone, call 1930 at once.",tags:"#VoiceClone #CyberJaal #CodeWord"},
6:{crime:"WhatsApp Hijacking",line:"Asking for an OTP by saying ‘I sent a code by mistake’, then taking your account and asking for money in your name.",
 how:[["💬","A message from someone you know","From a friend's hacked account: ‘A code went to your number by mistake.’"],
  ["🔢","The Six-Digit Code","The moment you give that OTP, your account moves to their phone."],
  ["👥","Demands in the group","Money is asked from relatives and groups in your name."],
  ["🔗","The chain goes on","Every new victim becomes the trap for the next one."]],
 you:["Took the account back by re-verifying with your own number","Called Kavita and found out the truth","Warned the neighbourhood group","Helped Kavita get her account back","Filed a hacking complaint on the portal","Put a double lock of a two-step PIN on the account"],
 flags:["The ‘a code went by mistake’ message","A demand for an OTP or verification code","A sudden demand for money in an acquaintance's name","Your account logging out by itself"],
 safe:["Turn on a two-step PIN","Keep checking linked devices","Add a recovery email","Turn on security notifications","Lock the app with your fingerprint"],
 help:"Don't give an OTP to anyone, not even someone you know. If your account is taken, re-verify at once.",tags:"#WhatsAppHijack #CyberJaal #NeverShareOTP"}};
})();
