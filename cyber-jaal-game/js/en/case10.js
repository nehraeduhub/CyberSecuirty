/* Case 10 — सोशल मीडिया जासूसी (पुस्तक “साइबर जाल”, अध्याय 10: दुश्मन अब सीमा पर नहीं था)
   आप मेजर अंजलि राणा हैं, एक यूनिट की सुरक्षा अधिकारी। दो हफ़्तों में यूनिट के लोगों को 325 से ज़्यादा
   फ्रेंड रिक्वेस्ट आई हैं, लगभग सब महिला नामों वाली प्रोफ़ाइलों से। सही कदम: प्रोफ़ाइलों की जाँच, यूनिट की ऑनलाइन
   छाप (OSINT) देखना, सलाह, जवान और परिवार को समझाना, रिपोर्ट, प्राइवेसी। सारे नाम और नंबर काल्पनिक हैं। */
(function(){
const CJ=window.CJ,K=CJ.kit,dg=K.dg;
const SUS="+44 7700 900861";
const isSus=K.isNum([SUS]);
const F=()=>CJ.case10Flags;

const LIST=[
 ["In two weeks, 41 people in the unit got 325 friend requests",1,"So many requests, in so little time, to one unit: this is a plan, not a coincidence."],
 ["All the profiles were made in the last 3 weeks",1,"Brand-new profiles are often made for a particular purpose."],
 ["Almost all female names; model-like photos",1,"Female names and pretty photos build trust quickly: that is their method."],
 ["The same photo under 6 different names",1,"One face, many names: the photo is stolen and all are profiles of the same gang."],
 ["Almost all friends are from the Army, Navy and Air Force",1,"The target was chosen deliberately."],
 ["The same foreign number on many profiles: "+SUS,1,"A foreign or virtual number is the mark of this trap."],
 ["Language of the profiles: Hindi and English",0,"Language alone proves nothing."],
 ["City given: Delhi, Jaipur",0,"Anyone can write any city; this is not a sign."]];
const OSINT=[
 ["Bio: ‘412 Field Company · proud soldier’",1,"The unit's name in the bio: the enemy learns where you are from."],
 ["A selfie at the camp gate, with a location tag",1,"A location tag and a photo of the gate show the place and its security."],
 ["Post: ‘2 weeks of exercises from tomorrow, off to Rajasthan 💪’",1,"Exercises, travel and dates: exactly the information spies look for."],
 ["Daughter's photo in school uniform, the school's name visible",1,"The family's location and routine: this can be used for pressure or threats."],
 ["The unit vehicle's number is clearly visible in a photo",1,"A vehicle number and markings reveal the unit."],
 ["Railway station check-in: ‘Leave over, back to duty’",1,"When, from where, to where: a full map of movements."],
 ["A Diwali greetings post",0,"A festival greeting has no sensitive information."],
 ["A cricket match photo, without location",0,"It has no information about place, unit or travel."]];

const NEED=[["lock","Profile lock",s=>s.lock],["posts","Old and new posts: friends only",s=>s.posts],["geo","Location in photos: off",s=>!s.geo],["tagRev","Approval before tags",s=>s.tagRev]];
const SETTINGS={
 root:{title:"Settings",items:[{t:"MitraBook: Privacy",sub:"Profile, posts, tags",go:"soc"},{t:"Camera",sub:"Location in photos",go:"cam"}]},
 soc:{title:"MitraBook: Privacy",sub:"Social app",items:[
  {t:"Profile lock",sub:"Strangers can't see your photos, posts and friend list",tog:"lock",real:"Facebook > Profile > ⋯ > Lock profile"},
  {t:"Who can see posts: friends only (old posts too)",sub:"The enemy also reads posts open to ‘Everyone’",tog:"posts",real:"Facebook > Settings > Privacy > Limit past posts, and Who can see your future posts > Friends"},
  {t:"Approval before tags (tag review)",sub:"If someone tags you in a photo or place, you are asked first",tog:"tagRev",real:"Facebook > Settings > Profile and tagging > Review tags"}]},
 cam:{title:"Camera",sub:"Settings",items:[
  {t:"Save location in photos",sub:"When on, every photo hides your location in it",tog:"geo",real:"Camera > Settings > Location tags > Off (iPhone: Settings > Privacy > Location > Camera > Never)"}]}};

CJ.cases[10]={
 need:NEED,shield:[
  ["osint",["geo"],"The camera hides your location in every photo. Turn off location in photos now."],
  ["advise",["posts"],"Your old posts are open to ‘Everyone’. Make posts friends only."],
  ["jawan",["lock"],"Lock your profile, so strangers can't see your photos and friends."],
  ["family",["tagRev"],"If someone tags you in a family photo, you should be asked first: turn on tag review."]],
 reset(){CJ.case10Flags={}},
 id:10,title:"Social Media Spying",headline:"Social media espionage: the enemy is no longer at the border",mins:8,
 lobby:"325 friend requests in two weeks, all to one unit. The enemy is no longer at the border; it is in your friend list.",
 brief:`<b>Major Anjali Rana</b> is her unit's security officer. A report comes from the unit's IT team: in two weeks the unit's people got <b>more than 325 friend requests</b>, almost all from profiles with female names. The book says that in September 2023 a list of such profiles was sent to the Army, Navy and Air Force.`,
 source:"Source: the book “Cyber Jaal”, chapter 10 (the September 2023 warning)",
 mission:"You are Major Anjali Rana. Spot the suspicious profiles, check the unit's online footprint, give the unit the right advice, guide a soldier and a family, report, and apply privacy settings.",
 npcs:[{id:"karan",name:"Sepoy Karan Singh",place:"army",look:"army",voice:"boy"},
  {id:"sunita",name:"Sunita (Havildar Yadav's wife)",place:"neighbor",look:"wife",voice:"f"},
  {id:"cyber",name:"Inspector Meera (Cyber Cell)",place:"cell",look:"police2",voice:"f"}],
 world:{
  hero:{look:{f:1,shirt:0x4b5320,pants:0x3f4a2a,skin:0xa36b45,hair:0x0d0a08},seat:"chair",cap1:"9:30 AM",sub1:"The unit's security office is close by",cap2:"Rana home",sub2:"Major Anjali Rana has received an urgent report from the IT team"},
  plates:{home:"Maj A. Rana",neighbor:"Hav. Yadav"},
  places:{home:"Major Rana's house",neighbor:"Havildar Yadav's house",army:"Unit (security office)",boss:"The profile network's den"},
  tod:{land:"sunset",list:"sunset",osint:"sunset",advise:"dusk",jawan:"dusk",family:"dusk",portal:"night",privacy:"night",cell:"night",boss:"night"},
  ch:{land:["An urgent report","The enemy is no longer at the border."],list:["325 requests","Two weeks, one unit, one method."],osint:["Our online footprint","What we show is what the enemy reads."],
   advise:["Advice to the unit","Not fear, the right steps."],jawan:["Talking to a soldier","Don't delete chats; go to the security office."],family:["Families on the front line too","A daughter's school, a husband's posting…"],
   portal:["Report","Complaint about the profiles."],privacy:["The profile's armour","Lock, posts, location, tags."],cell:["The links connect","One number, hundreds of profiles."],boss:["Final raid","The profile network's den."]},
  boss:{name:"Boss of the profile network",short:"Network boss",look:{shirt:0x111827,pants:0x0f172a,skin:0x8d5b3d,hair:0x0d0a08},cop:"cyber",join:["karan"],hq:"osint",
   raid:"The army intelligence team and the police surround the den",inCap:"Inside: hundreds of fake profiles",inSub:"A list of units on the wall; soldiers' posts and locations on the screens",
   shout:"Stop! I only… read public posts!",taunts:["Your own people post everything themselves!","One selfie, one location, and the unit's address!","325 requests… someone is bound to accept!"],
   arrestT:"The social media espionage network is broken!",arrestS:"Using Major Rana's report, the intelligence team and Inspector Meera caught the whole network.",arrestCap:"The unit's information is safe",
   copLine:"Gathering army information through fake profiles: the serious crime of spying. You are under arrest.",winSub:"The enemy in the friend list is caught",escaped:"Social Media Spying"}},
 phoneData(){return {
  homeTip:"Remember: no photos of postings, duty, travel, location or uniform online. Don't accept unknown requests.",
  missed:0,recents:[{name:"Unit IT team",num:"+91 9•••• ••211",col:"#0f766e",type:"in",t:"Morning"}],
  contacts:[{name:"Unit IT team",num:"+91 9•••• ••211",col:"#0f766e"}],
  threads:{
   it:{id:"it",name:"Unit IT team",num:"+91 9•••• ••211",col:"#0f766e",msgs:[],unread:0,last:0,replies:[]},
   unit:{id:"unit",name:"Unit family group",num:"Group · 212 members",col:"#4b5320",msgs:[{text:"Subedar Major: Greetings to all. Preparations for Family Day this evening.",time:"Yesterday"}],unread:0,last:1,replies:[]}},
  files:{
   list:{kind:"fir",style:"soc",name:"Suspicious profile report",lines:LIST,found:{},help:"Read every line of the report. Tap anything that is a sign of spying.",say:["The IT team's report is open.","Tap anything that is a sign of spying."]},
   osint:{kind:"fir",style:"soc",name:"Unit's online footprint",lines:OSINT,found:{},help:"These are public posts by people in the unit. Tap any post that would help the enemy.",say:["The list of public posts by the unit's people is open.","Tap any post that would help the enemy."]}},
  bank:{name:"Jan Seva Bank",acc:"XX4410",bal:91200,tx:[{n:"Salary credited",d:"On the 1st",a:86500}]},
  bankSettings:[],
  set:{lock:false,posts:false,geo:true,tagRev:false},
  settings:JSON.parse(JSON.stringify(SETTINGS)),
  dial(num){
   if(isSus(num))return {id:"susc",name:SUS,col:"#7f1d1d",voice:"fscam",script:K.say1(["Hello? Who is this? (the line cuts)"],"callsus")};
   return K.std(num)},
  web:{suggest:["What not to put on social media","Cyber crime complaint"],
   search(q){const R={adv:{title:"Social media rules for the security forces",show:"Government notice · Practice",url:"adv",desc:"Postings, travel, location, uniform and family: what not to put online."},portal:K.pages.portalInfo};
    return q.includes("complaint")||q.toLowerCase().includes("portal")?[R.portal,R.adv]:[R.adv,R.portal]},
   page(u){
    if(u==="adv")return {show:"Government notice · Practice",html:K.PRACT+`<div class="wp"><h3>What not to put online</h3><ul><li>Postings, the unit's name, exercises or duty</li><li>Travel dates, stations or routes</li><li>Photos of uniforms, vehicles, gates or camps</li><li>Children's schools, home address</li><li>Any photo with a location tag</li></ul><p>Don't accept unknown friend requests. If you have already talked to someone, don't delete the chat; tell the security office.</p></div>`};
    if(u==="portal")return K.portal({title:"Complaint about fake profiles",cats:["Online financial fraud","Social media / fake profile","Hacking / spyware / data theft"],ok:1,catHint:"Category: this is a case of fake profiles.",
     fields:[{id:"pNum",label:"Number given on the profiles",ph:"+44 …",check:v=>isSus(v)?"":"Copy the foreign number from the IT team's report and paste it."},
      {id:"pDesc",area:1,label:"Description",ph:"What happened?",check:v=>v.length<15?"Write at least one sentence in the description, or add the suggested description.":""}],descId:"pDesc",
     desc:"In two weeks, 41 people in the unit got friend requests from 325 fake profiles with female names. The same photo under many names, and the same foreign number on many profiles. The list of profiles is attached.",
     done:"Send information on army-related cases to your intelligence unit too."});
    return null}}}},

 steps:[
  {id:"land",obj:"Morning: Major Anjali Rana",hint:"Let the scene finish, or press the ‘Next’ button.",on:t=>t==="world:land"},
  {id:"list",obj:"The IT team's report is in: spot the signs of suspicious profiles",hint:"Phone (P) > Messages > ‘Unit IT team’ > open the report. Tap every sign.",
   progress:W=>{const f=W.phone.state.d.files.list;return `Signs found: ${Object.keys(f.found).filter(k=>f.lines[k][1]).length}/6`},
   enter:W=>W.after(1800,()=>W.phone.addMsg("it",{text:"Madam, urgent: in two weeks the unit's people have got hundreds of suspicious friend requests. Sending the report.",file:{id:"list",name:"Suspicious profile report",kind:"fir",icon:"!",size:"325 requests"}})),
   on:(t,d)=>t==="file:done"&&d.id==="list"},
  {id:"osint",obj:"Now look: what are our own people showing online?",hint:"Messages > ‘Unit IT team’ > open ‘Unit's online footprint’. Tap any post that would help the enemy.",
   progress:W=>{const f=W.phone.state.d.files.osint;return `Dangerous posts found: ${Object.keys(f.found).filter(k=>f.lines[k][1]).length}/6`},
   enter:W=>W.after(1600,()=>W.phone.addMsg("it",{text:"Madam, these are public posts by the unit's people that anyone can see. The profiles are picking their targets from these.",file:{id:"osint",name:"Unit's online footprint",kind:"fir",icon:"👁",size:"Public posts"}})),
   on:(t,d)=>t==="file:done"&&d.id==="osint"},
  {id:"advise",obj:"Send the right advice to the unit family group",hint:"Messages > ‘Unit family group’. The advice should also save the evidence.",
   enter:W=>{const t=W.phone.thread("unit");t.replies=[
     {t:"Attention all: don't accept unknown friend requests. Don't put photos of postings, duty, travel, location, uniforms or children's schools online. If you have already talked to someone, don't delete the chat; tell the security office.",ev:"advOk"},
     {t:"Everyone, delete all your chats and social media accounts right now!",ev:"delall"}];
    W.after(1200,()=>W.phone.notify("Unit family group","The unit is waiting for your advice",{a:"thread",id:"unit"}))},
   on:(t,d)=>t==="msg:reply"&&d.id==="unit"&&d.ev==="advOk"},
  {id:"jawan",obj:"Go to the unit: Sepoy Karan has accepted some requests",place:"army",hint:"The ‘unit’ with the green-yellow light on the map (auto: T). Press E near Karan.",on:t=>t==="karanOk"},
  {id:"family",obj:"Families on the front line too: talk to Sunita",place:"neighbor",hint:"‘Havildar Yadav's house’ on the map. Press E near Sunita.",on:t=>t==="sunitaOk"},
  {id:"portal",copy:[["Number given on the profiles",SUS]],form:{url:"portal",vals:{pCat:"1",pNum:SUS,pDesc:"@sug"}},obj:"File a complaint about the fake profiles on the portal",
   hint:"Browser > ‘cyber crime complaint’ > portal. Category ‘Social media / fake profile’. The number is in the IT team's report.",on:t=>t==="web:portal"},
  {id:"privacy",quick:{t:"Apply all privacy settings at once",fn:W=>W.applySet({lock:true,posts:true,geo:false,tagRev:true},"Profile locked, posts friends only, location in photos off, tag review on")},obj:"Your profile's shield: 4 settings",
   hint:"Phone > Settings > ‘MitraBook: Privacy’ and ‘Camera’.",
   progress:W=>{const s=W.phone.state.d.set;return NEED.map(n=>(n[2](s)?"✔ ":"○ ")+n[1]).join("<br>")},
   on:(t,d,W)=>(t==="set"||t==="step:enter")&&NEED.every(n=>n[2](W.phone.state.d.set))},
  {id:"cell",obj:"Go to the Cyber Cell and meet Inspector Meera",place:"cell",hint:"The ‘Cyber Cell’ with the blue light on the map. Press E there.",on:t=>t==="cellTalk"},
  {id:"boss",obj:"Final raid: catch the boss of the profile network",place:"boss",hint:"The den with the red light on the map. Press E near the leader and give the right answers.",on:t=>t==="boss:dead"}
 ],

 any(t,d,W){const M=(k,a,b,dmg)=>W.mistake(k,a,b,dmg);
  if(t==="msg:reply"&&d.id==="unit"){
   if(d.ev==="delall"){M("delall","Told everyone to delete chats and accounts","Deleting wipes the evidence of spying. The right advice: don't accept, say nothing, keep the evidence, tell the security office.",10);
    W.phone.thread("unit").replies=[{t:"Correction: don't delete chats! Don't accept unknown requests, don't put photos of postings, travel, location or uniforms online, and give the security office details of anyone you have talked to.",ev:"advOk"}]}
   if(d.ev==="advOk")W.good("Clear, correct advice that saves the evidence.",25)}
  if(t==="callsus")M("callsus","Called the suspicious number yourself","Don't contact a spy network yourself; it puts them on guard. Give the information to the intelligence unit and the police.",5)},

 talk(id,W){const st=W.step();
  if(id==="karan"){if(st==="jawan")W.dialog("Sepoy Karan Singh","Jai Hind, madam! I accepted three requests… ‘Neha’, ‘Payal’ and ‘Riya’. I talk to one every day. The group message scared me. Should I delete everything?",[
    {t:"Not delete, Karan. Save the chat as evidence, then unfriend and report all three. Write down for me honestly everything you told them. Don't be afraid; telling the truth is security.",fn:()=>{W.good("The evidence is saved, and so is the soldier's trust.",30);
     W.dialog("Sepoy Karan Singh","Yes, madam. I told them where I'm posted, and I posted a photo from the exercise too. I'll write it all down, and remove that photo as well.",[{t:"Well done. That's right.",fn:()=>{W.dialogClose();CJ.emit("karanOk",{})}}])}},
    {t:"Yes, delete everything and forget it.",fn:()=>{W.mistake("karandel","Told a soldier to delete the evidence","Deleting wipes the evidence for the investigation, and nobody knows what information got out.",10);
     W.dialog("Sepoy Karan Singh","But madam, then how will we know what I told them?",[{t:"You're right. Save the chat, unfriend and report, and write down for me what you told them.",fn:()=>{W.dialogClose();CJ.emit("karanOk",{})}}])}}]);
   else W.dialog("Sepoy Karan Singh",["land","list","osint","advise"].includes(st)?"Jai Hind, madam!":"Jai Hind, madam! No more unknown requests.",null)}
  if(id==="sunita"){if(st==="family")W.dialog("Sunita (Havildar Yadav's wife)","Namaste, madam! Look, yesterday was my daughter's first day at school, I posted a photo. And I wrote ‘he's away on exercise from tomorrow’ too. Everyone left such nice comments!",[
    {t:"The photo is lovely, Sunita ji. But the school's name is visible, and writing ‘he's away on exercise’ is useful to the enemy. Make posts friends only, remove the school's name and location, and never write about your husband's duty or travel.",fn:()=>{W.good("Explained it right, without scaring the family.",30);
     W.dialog("Sunita (Havildar Yadav's wife)","Oh, I never thought of that! I'll fix the post now, and tell the other families too.",[{t:"Thank you, Sunita ji.",fn:()=>{W.dialogClose();CJ.emit("sunitaOk",{})}}])}},
    {t:"Wow, what a lovely photo!",fn:()=>{W.mistake("sunita","Didn't tell the family about the danger","Children's schools and a husband's duty/travel: this is exactly what the enemy looks for. Explain kindly, but clearly.",10);
     W.dialog("Sunita (Havildar Yadav's wife)","Thank you, madam! …By the way, I read your advice in the group, is anything wrong with this post of mine?",[{t:"Yes, remove the school's name and ‘he's away on exercise’, and make the post friends only.",fn:()=>{W.dialogClose();CJ.emit("sunitaOk",{})}}])}}]);
   else W.dialog("Sunita (Havildar Yadav's wife)",st==="jawan"||["land","list","osint","advise"].includes(st)?"Namaste, madam! Have some tea before you go.":"I've told all the families, madam.",null)}
  if(id==="cyber"){if(st==="cell")W.dialog("Inspector Meera","Major Rana, your report gave us the link: behind the 325 requests are about 60 profiles and one foreign number. This network was piecing together unit, travel and family information from soldiers' public posts. Tonight its den will be surrounded.",[{t:"Let's go.",fn:()=>{W.dialogClose();CJ.emit("cellTalk",{});W.spawnBoss()}}]);
   else W.dialog("Inspector Meera","Hello, Major. First file the report on the portal, then come.",null)}},

 quiz:[
  ["Hundreds of requests to one unit in two weeks, from female names: what does it mean?",["Coincidence","A sign of planned spying","Popularity","An app glitch"],1,"The target was chosen deliberately."],
  ["Which of these posts helps the enemy?",["Diwali greetings","‘2 weeks of exercises from tomorrow, off to Rajasthan’","A cricket match photo, without location","Praise for a book"],1,"Exercises, travel and dates: exactly the information spies look for."],
  ["A soldier has talked to a suspicious profile. The right advice?",["Delete everything","Save evidence, unfriend and report, and tell the security office everything","Keep talking","Don't tell anyone"],1,"Deleting wipes evidence; telling shows what information got out."],
  ["Which family post is dangerous?",["Festival greetings","The child's school name and ‘husband is away on exercise’","A photo of food","A photo of a plant"],1,"The family's location and the husband's movements: a road to pressure and spying."],
  ["How do you stop the location hidden in photos?",["Add a filter","Turn off ‘location tags’ in the camera settings","Make the photo smaller","Don't write a caption"],1,"With location on, every photo hides the place in it."],
  ["How do you stop people tagging you in places or photos?",["Remove your profile photo","Turn on tag review (approval before tags)","Change the account name","Nothing can be done"],1,"With tag review, every tag is checked with you first."]],
 loot:[
  ["Clue 1","The numbers speak","One unit, two weeks, 325 requests: a plan, not a coincidence."],
  ["Clue 2","One face, many names","Stolen photos and the same foreign number."],
  ["Clue 3","Our online footprint","Unit name, location, exercises, vehicles, stations: all in public posts."],
  ["Clue 4","Save the evidence","Don't delete: save, unfriend, report, security office."],
  ["Clue 5","Families on the front line too","Children's schools and husbands' travel stay offline."],
  ["Clue 6","The profile's armour","Lock, posts friends only, location off, tag review."]],
 recap:["In social media espionage the enemy uses fake profiles to target hundreds of people at once.","Don't accept unknown friend requests, especially new profiles with pretty photos.","No photos of postings, duty, travel, location, uniforms or vehicles online.","Families should be careful too: don't write about children's schools or a husband's movements.","If you have already talked, don't delete the chat: save evidence, unfriend, report, security office.","Profile locked, posts friends only, location in photos off, tag review on."]
};
CJ.case10Flags={};
})();
