/* Collects every line the game speaks, with its speaker profile, into lines.json.
   1. Static: walks the case data (calls, chats, NPC dialogs, steps, mistakes, quiz, clue cards).
   2. Dynamic: plays the main story in a headless browser with the voice engine in "dry" mode
      (it logs each line instead of speaking), which catches the game's own HUD/narration lines.
   Usage: node collect.js [out.json]      (needs: npm i playwright, or a preinstalled Playwright)
   Env:   THREE_JS=/path/to/three.min.js   serve Three.js r128 locally if the CDN is unreachable. */
const {chromium,devices}=require("playwright");
const fs=require("fs"),path=require("path");
const GAME=path.resolve(__dirname,"../.."),OUT=process.argv[2]||path.join(__dirname,"lines.json");
const SRC={case1:fs.readFileSync(GAME+"/js/case1.js","utf8"),game:fs.readFileSync(GAME+"/js/game.js","utf8")};

async function page(ctx){const p=await ctx.newPage();
 if(process.env.THREE_JS)await p.route("**/three.min.js",r=>r.fulfill({body:fs.readFileSync(process.env.THREE_JS),contentType:"application/javascript"}));
 await p.route("https://fonts.googleapis.com/**",r=>r.fulfill({body:"",contentType:"text/css"}));
 p.on("pageerror",e=>console.error("page error:",e.message));
 await p.goto("file://"+GAME+"/index.html");await p.waitForTimeout(2500);
 await p.evaluate(()=>{CJ.speed=.08;CJ.voice.dry=true});return p}

/* ---------- static walk, inside the page so the real clean() and keys are used ---------- */
async function staticLines(p){
 const lit=(re,n)=>[...SRC.case1.matchAll(re)].map(m=>m.slice(1,n+1));
 const mist=lit(/(?:\bM|W\.mistake)\("[^"]+","([^"]+)","([^"]+)"/g,2);
 const goods=[...SRC.case1.matchAll(/W\.good\("([^"]+)"(?:,(\d+))?/g)].map(m=>[m[1],m[2]||"20"]);
 const folk=[...SRC.game.matchAll(/\["([^"]+)","(\w+)",\{[^}]*\},"([^"]+)"\]/g)].map(m=>[m[1],m[2],m[3]]);
 return p.evaluate(({mist,goods,folk})=>{const V=CJ.voice,S=(t,pf)=>V.speak(t,pf);const C=CJ.cases[1];C.reset&&C.reset();const D=C.phoneData();
  /* calls */
  const calls=[];const seen=new Set();
  const call=o=>{if(!o||!o.script||seen.has(o.script))return;seen.add(o.script);const v=o.voice||(o.script.voice)||"m";
   for(const id in o.script.nodes){const n=o.script.nodes[id];let L=n.say;try{if(typeof L==="function")L=L()}catch(e){L=[]}(L||[]).forEach(t=>S(t,v));(n.opts||[]).forEach(x=>S(x.t,"me"))}};
  const nums=["112","100","1930",D.contacts?D.contacts.map(c=>c.num):[]].flat();
  CJ.case1Flags.neighbor=0;nums.forEach(n=>{try{call(D.dial(n))}catch(e){}});CJ.case1Flags.neighbor=1;try{call(D.dial("1930"))}catch(e){}
  [/* scam numbers and the fake ad helpline, plus an unknown number */"+91 50461 84721","+44 7700 900471","+44 7700 900472","+91 50461 99001","98765"].forEach(n=>{try{call(D.dial(n))}catch(e){}});
  /* a stub world that records instead of acting */
  let cur="";const dlg=[];const W={step:()=>cur,after:(ms,f)=>{try{f()}catch(e){}},dialogClose(){},timer(){},stopTimer(){},spawnBoss(){},feed(){},
   msg:(b,s)=>S([b,s],"nar"),mistake:(k,t,f)=>{S(["गलती: "+t,f],"nar")},good:(t,xp=20)=>{S(["सही! +"+xp+" XP",t],"nar");S(["सही फैसला!",t],"nar")},
   dialog:(n,t,o)=>dlg.push([n,t,o]),
   phone:{ring:o=>call(o),typeMsg:(id,m)=>tm(id,m),addMsg:(id,m)=>tm(id,m),thread:id=>D.threads[id]||{replies:[]},state:{d:D},toast:t=>S(String(t).split(/<br\s*\/?>/i),"nar"),
    say:(x,pf)=>S(x,pf||"nar"),open(){},close(){},notify(){},inCall:()=>false,setData(){}}};
  const msgSay=m=>m.file?"फ़ाइल आई है: "+m.file.name:(m.text||"")+(m.link?". लिंक: "+m.link.text:"");
  function tm(id,m){const t=D.threads[id];if(!t)return;S(msgSay(m),t.voice||"m")}
  for(const id in D.threads){const t=D.threads[id];S(t.name+" का संदेश","nar");S(t.name+" का नया मैसेज","nar");t.msgs.forEach(m=>S(msgSay(m),t.voice||"m"))}
  const ev=["call:decline","call:missed","call:end","step:enter","file:done","set","web:portal","web:chakshu","cellTalk","sharmaTalk","boss:dead"];
  for(const st of C.steps){cur=st.id;S(["अगला काम:",st.obj],"nar");S(["अगला काम",st.obj],"nar");S(["संकेत",st.hint],"nar");
   try{st.enter&&st.enter(W)}catch(e){}try{st.done&&st.done(W)}catch(e){}
   for(const t of ev)for(const by of ["me","them"])try{st.on&&st.on(t,{id:"scam1",by},W);st.on&&st.on(t,{id:"vid",by},W)}catch(e){}}
  for(const id in D.threads)(D.threads[id].replies||[]).forEach(r=>S(r.t,"me"));
  /* NPC dialogs: every NPC, at every step, every branch */
  const npcV=n=>{const x=C.npcs.find(c=>c.name===n||c.name.startsWith(n));return x&&x.voice||"m"};
  const walk=(d,depth)=>{const [n,t,o]=d;S(t,npcV(n));if(depth>5)return;(o||[]).forEach(x=>{S(x.t,"me");const before=dlg.length;try{x.fn()}catch(e){}dlg.splice(before).forEach(z=>walk(z,depth+1))})};
  for(const st of C.steps){cur=st.id;for(const n of C.npcs){dlg.length=0;try{C.talk(n.id,W)}catch(e){}dlg.splice(0).forEach(z=>walk(z,0))}}
  C.npcs.forEach(n=>{S(["बात करें: "+n.name,"ई दबाएँ"],"nar");S(["बात करें: "+n.name,"बात करें बटन दबाएँ"],"nar")});
  /* mistakes and praise written as literals in the case */
  mist.forEach(([t,f])=>{S(["गलती: "+t,f],"nar")});goods.forEach(([t,xp])=>{S(["सही! +"+xp+" XP",t],"nar");S(["सही फैसला!",t],"nar")});
  /* quiz, clue cards, recap, briefing */
  C.quiz.forEach(q=>{S([q[0]].concat(q[1].map((o,j)=>"विकल्प "+(j+1)+": "+o)),"nar");S(["सही जवाब!",q[3]],"nar");S(["गलत जवाब।",q[3]],"nar")});
  C.loot.forEach(l=>S(["सुराग कार्ड",l[1],l[2]],"nar"));S(["इस केस की सीख"].concat(C.recap),"nar");S([C.brief,"आपका मिशन",C.mission],"nar");
  ["गोल्ड","सिल्वर","ब्रॉन्ज़"].forEach(m=>S(["केस सॉल्व्ड!","आपको "+m+" मेडल मिला है।","आप डिजिटल अरेस्ट के जाल से बच निकले।"],"nar"));
  /* villagers */
  folk.forEach(([n,v,tip])=>{S(tip,v);S(["बात करें: "+n,"ई दबाएँ"],"nar");S(["बात करें: "+n,"बात करें बटन दबाएँ"],"nar")});
  /* auto-rickshaw */
  const PN=["पुलिस चौकी","साइबर सेल","ठगों का कॉल सेंटर","आपका घर","शर्मा जी का घर"];
  PN.forEach(n=>{S(n+" चलो भैया!","m");S(["दूर जाना है? ऑटो से जाएँ: "+n,"T दबाएँ।"],"nar");S(["दूर जाना है? ऑटो से जाएँ: "+n,"नीचे वाला ऑटो बटन दबाएँ।"],"nar")});
  return V.log.size},{mist,goods,folk})}

/* ---------- the main story, played with real clicks (dry voice) ---------- */
async function play(p){
 const step=()=>p.evaluate(()=>{const s=document.querySelector("#objL .cur");return s?s.textContent:""});
 const c=async(sel,w=250)=>{await p.click(sel,{timeout:8000,force:true});await p.waitForTimeout(w)};
 const ph=s=>c("#phone "+s),wf=(s,ms=15000)=>p.waitForSelector(s,{timeout:ms});
 await c(".sb[data-n='1']");await c("#play",600);await c("#board",800);await p.keyboard.press("Space");
 await wf("#phone [data-a=answer]",40000);await ph("[data-a=answer]");await wf("#phone .copt button");await ph(".copt button >> nth=0");await p.waitForTimeout(2500);await ph("[data-a=end]",800);
 await ph("[data-a=home]");await ph("[data-a=app][data-v=msgs]");await ph("[data-a=thread][data-v=scam]");await wf("#phone [data-a=file]");await ph("[data-a=file]");
 for(const i of [1,0,2,3,4,5])await ph(`[data-a=fir][data-v="${i}"]`,150);
 await ph("[data-a=back]");await ph("[data-a=menu]");await ph(".shb [data-a=blockrep]");await ph("[data-a=close]",500);
 await p.waitForTimeout(400);await p.keyboard.press("KeyT");await p.waitForTimeout(800);await p.keyboard.press("KeyE");await p.waitForTimeout(400);
 while(await p.$("#dlg:not(.hide) button"))await c("#dlg button >> nth=0");
 await wf("#phone [data-a=answer]");await ph("[data-a=answer]");await wf("#phone .copt button");await ph("[data-a=end]",900);await p.waitForTimeout(1200);
 await ph("[data-a=home]");await ph("[data-a=app][data-v=web]");await ph(".sug button >> nth=0");await ph("[data-a=home]");
 await ph("[data-a=app][data-v=phone]");await ph("[data-a=tab][data-v=contacts]");await ph("[data-a=ccall][data-v='0']");await wf("#phone .copt button");await ph(".copt button >> nth=0");
 await p.waitForTimeout(2500);await ph("[data-a=home]");await ph("[data-a=app][data-v=phone]");await ph("[data-a=tab][data-v=recents]");
 const idx=await p.evaluate(()=>[...document.querySelectorAll("#phone [data-a=recent]")].findIndex(b=>b.textContent.includes("50461 84721")));
 await ph(`[data-a=recent][data-v="${idx}"]`);await ph("[data-a=copy]");await ph("[data-a=home]");await ph("[data-a=app][data-v=web]");await ph(".sug button >> nth=2");await ph("[data-a=open][data-v=chk]");
 await ph("#chkF .pbtn",300);/* empty form: error lines */
 await p.selectOption("#cMed","0");await p.selectOption("#cCat","2");await ph("[data-a=paste][data-v=cNum]");await ph("#cSug");await ph("#chkF .pbtn",500);
 await wf("#phone [data-a=answer]");await ph("[data-a=answer]");await p.waitForTimeout(1500);await ph("[data-a=close]",400);
 await p.keyboard.press("KeyT");await p.waitForTimeout(1200);await p.keyboard.press("KeyE");await p.waitForTimeout(300);await c("#dlg button >> nth=0");await c("#dlg button >> nth=0");
 await p.waitForTimeout(6000);if(await p.$("#phone.hide"))await p.keyboard.press("KeyP");await p.waitForTimeout(300);
 await ph("[data-a=home]");await ph("[data-a=app][data-v=phone]");await ph("[data-a=tab][data-v=keypad]");for(const k of "1930")await ph(`[data-a=key][data-v="${k}"]`,60);await ph("[data-a=dialcall]");
 await wf("#phone [data-a=ckey]");await ph("[data-a=ckey][data-v='1']");await wf("#phone .copt button");await ph(".copt button >> nth=0");
 await wf("#phone [data-a=ckey]");for(const k of "412369875012#")await ph(`[data-a=ckey][data-v="${k}"]`,40);await p.waitForTimeout(4000);
 await ph("[data-a=home]");await ph("[data-a=app][data-v=msgs]");await ph("[data-a=thread][data-v=sms1930]");await ph(".cpy");
 await ph("[data-a=home]");await ph("[data-a=app][data-v=web]");await ph(".sug button >> nth=3");await ph("[data-a=open][data-v=portal]");await ph("#porF .pbtn",300);
 await p.selectOption("#pCat","1");await ph("[data-a=paste][data-v=pAck]");await p.fill("#pName","विनोद शर्मा");await p.fill("#pAmt","200000");await p.fill("#pUtr","412369875012");await p.fill("#pAcc","XXXXXXXXXX9123");await ph("#porF .pbtn",500);
 await p.waitForTimeout(6000);
 await ph("[data-a=home]");await ph("[data-a=app][data-v=set]");await ph("[data-a=setgo][data-v=chat]");await ph("[data-a=setgo][data-v=chatPriv]");await ph("[data-a=radio][data-v=dp]");await ph("[data-a=radioset][data-v='dp|1']");await ph("[data-a=back]");
 await ph("[data-a=setgo][data-v=chatCalls]");await ph("[data-a=tog][data-v=silence]");await ph("[data-a=back]");await ph("[data-a=back]");
 await ph("[data-a=setgo][data-v=chatAcc]");await ph("[data-a=pinset]");for(let r=0;r<2;r++)for(const k of "483920✓")await ph(`[data-a=pk][data-v="${k}"]`,40);await ph("[data-a=back]");await ph("[data-a=back]");await ph("[data-a=back]");
 await ph("[data-a=setgo][data-v=calls]");await ph("[data-a=tog][data-v=spam]");await ph("[data-a=back]");await ph("[data-a=setgo][data-v=sec]");await ph("[data-a=tog][data-v=unknownApps]");await ph("[data-a=tog][data-v=scan]");
 await ph("[data-a=close]",300);await p.keyboard.press("KeyT");await p.waitForTimeout(1200);await p.keyboard.press("KeyE");await p.waitForTimeout(300);await c("#dlg button >> nth=0");
 await p.keyboard.press("KeyT");await p.waitForTimeout(1500);await p.keyboard.press("KeyE");await p.waitForTimeout(400);
 for(let k=0;k<8;k++){if(!await p.$("#modal:not(.hide) .choices"))break;const ok=await p.evaluate(()=>{const q=document.querySelector("#mc .q").textContent;return CJ.cases[1].quiz.find(x=>x[0]===q)[2]});
  await c(`.choices button[data-j="${k===0?(ok+1)%4:ok}"]`);await c("#nx",300)}
 await p.waitForTimeout(3000);console.error("story ended on:",await step()||"(win screen)")}

(async()=>{const b=await chromium.launch({args:["--use-gl=swiftshader","--ignore-gpu-blocklist"]});
 const all=new Map();const take=async p=>{for(const x of await p.evaluate(()=>[...CJ.voice.log.values()]))all.set(x.prof+"|"+x.text,x)};
 const desk=await b.newContext({viewport:{width:1280,height:800}});const p=await page(desk);
 console.error("static lines:",await staticLines(p));await take(p);
 const p2=await page(desk);try{await play(p2)}catch(e){console.error("story run stopped early:",e.message.split("\n")[0])}await take(p2);
 /* touch device: different control hints */
 const mob=await b.newContext({...devices["Pixel 7 landscape"]});const p3=await page(mob);
 try{await p3.tap("#play");await p3.waitForTimeout(600);await p3.tap("#board");await p3.waitForTimeout(1500)}catch(e){}await take(p3);
 const out=await p.evaluate(L=>L.map(x=>Object.assign(x,{say:CJ.sayable(x.text)})),[...all.values()]);
 fs.writeFileSync(OUT,JSON.stringify(out,null,0));console.error("lines:",out.length,"→",OUT);await b.close()})();
