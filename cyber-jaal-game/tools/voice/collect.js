/* Collects every line the game speaks, with its speaker profile, into lines.json.
   Walks the data of every case (phone calls, NPC dialogs at every chapter, the final raid, quiz)
   inside a headless browser with the voice engine in "dry" mode, so the real keys are used.
   Only spoken lines matter: calls, people you meet, and the quiz (plain narration stays silent).
   Usage: node collect.js [out.json]      (needs: npm i playwright, or a preinstalled Playwright)
   Env:   THREE_JS=/path/to/three.min.js   serve Three.js r128 locally if the CDN is unreachable. */
const {chromium,devices}=require("playwright");
const fs=require("fs"),path=require("path");
const GAME=path.resolve(__dirname,"../.."),OUT=process.argv[2]||path.join(__dirname,"lines.json");
const SRC={};

async function page(ctx,lang){const p=await ctx.newPage();
 await p.addInitScript(l=>{try{localStorage.setItem("cjLang",l)}catch(e){}},lang);
 if(process.env.THREE_JS)await p.route("**/three.min.js",r=>r.fulfill({body:fs.readFileSync(process.env.THREE_JS),contentType:"application/javascript"}));
 await p.route("https://fonts.googleapis.com/**",r=>r.fulfill({body:"",contentType:"text/css"}));
 p.on("pageerror",e=>console.error("page error:",e.message));
 await p.goto("file://"+GAME+"/index.html");await p.waitForTimeout(2500);
 /* case files load on demand in the game; here all of them are needed */
 await p.evaluate(()=>Promise.all(Object.keys(CJ_DATA.META).map(n=>CJ.loadCase(+n))));
 await p.evaluate(()=>{CJ.speed=.08;CJ.voice.dry=true});return p}

/* ---------- static walk, inside the page so the real clean() and keys are used ---------- */
async function staticLines(p,lang){const dir=GAME+(lang==="en"?"/js/en/":"/js/");
 /* the levels made in this language (a sample level can be Hindi only) */
 const CASES=Array.from({length:101},(_,i)=>i+1).filter(n=>fs.existsSync(dir+`case${n}.js`));
 SRC.game=fs.readFileSync(dir+"game.js","utf8");SRC.cases=CASES.map(n=>fs.readFileSync(dir+`case${n}.js`,"utf8")).join("\n");
 const mist=[...SRC.cases.matchAll(/(?:\bM|W\.mistake)\((?:"[^"]+"|d\.ev),(?:"([^"]+)"|d\.ev===?"\w+"\?"([^"]+)":"([^"]+)"),"([^"]+)"/g)].flatMap(m=>[m[1],m[2],m[3]].filter(Boolean).map(t=>[t,m[4]]));
 const goods=[...SRC.cases.matchAll(/W\.good\("([^"]+)"(?:,(\d+))?/g)].map(m=>[m[1],m[2]||"20"]);
 const folk=[...SRC.game.matchAll(/\["([^"]+)","(\w+)",\{[^}]*\},"([^"]+)"/g)].map(m=>[m[1],m[2],m[3]]);
 return p.evaluate(({mist,goods,folk,CASES})=>{const EN=CJ.lang==="en",V=CJ.voice,S=(t,pf,o)=>V.speak(t,pf,null,o);
  const ALL=new Proxy({},{get:(o,k)=>k in o?o[k]:1,set:(o,k,v)=>{o[k]=v;return true}});
  for(const cn of CASES){const C=CJ.cases[cn];const HL=C.world&&C.world.hero&&C.world.hero.look;CJ.meF=!!(HL&&HL.f);C.reset&&C.reset();const D=C.phoneData();const FK="case"+cn+"Flags";
  /* calls: every line may be text or {t,v} (a line in another voice) */
  const seen=new Set();
  const call=o=>{if(!o||!o.script||seen.has(o.script))return;seen.add(o.script);const v=o.voice||(o.script.voice)||"m";
   for(const id in o.script.nodes){const n=o.script.nodes[id];let L=n.say;try{if(typeof L==="function")L=L()}catch(e){L=[]}
    (L||[]).forEach(t=>t&&typeof t==="object"?S(t.t,t.v||v):S(t,v));(n.opts||[]).forEach(x=>S(x.t,"me"))}};
  const nums=["112","100","1930"].concat((D.contacts||[]).map(c=>c.num),(D.recents||[]).map(r=>r.num),Object.values(D.threads||{}).map(t=>t.num),
   cn===1?["+91 50461 84721","+44 7700 900471","+44 7700 900472","+91 50461 99001"]:[],["98765"]);
  const dialAll=()=>nums.forEach(n=>{try{call(D.dial(n))}catch(e){}});
  dialAll();CJ[FK]=ALL;dialAll();if(cn===1){CJ[FK]={neighbor:1};dialAll()}CJ[FK]={};
  /* a stub world that records instead of acting */
  let cur="";const dlg=[];const nop=()=>{},none=()=>[];
  const W={step:()=>cur,after:(ms,f)=>{try{f()}catch(e){}},dialogClose:nop,timer:nop,stopTimer:nop,spawnBoss:nop,feed:nop,
   cine:nop,shot:none,npcShot:none,npc:()=>null,put:nop,show:nop,anim:nop,face:nop,hq:nop,plate:nop,boom:nop,get flags(){return {}},
   msg:(b,s)=>S([b,s],"nar"),mistake:(k,t,f)=>{S(["गलती: "+t,f],"nar")},good:(t,xp=20)=>{S(["सही! +"+xp+" XP",t],"nar");S(["सही फैसला!",t],"nar")},
   dialog:(n,t,o,v)=>dlg.push([n,t,o,v]),
   phone:{ring:o=>call(o),typeMsg:nop,addMsg:nop,addPost:nop,addReq:nop,thread:id=>D.threads[id]||{replies:[],msgs:[]},state:{d:D},toast:nop,
    say:(x,pf)=>S(x,pf||"nar"),open:nop,close:nop,notify:nop,inCall:()=>false,setData:nop,social:()=>D.social}};
  const npcV=n=>{const x=C.npcs.find(c=>c.name===n||c.name.startsWith(n+" ")||c.name.startsWith(n));return x&&x.voice||"m"};
  const walk=(d,depth)=>{const [n,t,o,v]=d;S(t,v||npcV(n));if(depth>6)return;(o||[]).forEach(x=>{S(x.t,"me");const before=dlg.length;try{x.fn()}catch(e){}dlg.splice(before).forEach(z=>walk(z,depth+1))})};
  const ev=["call:decline","call:missed","call:end","step:enter","file:done","set","web:portal","web:chakshu","world:land","learn:ok","msg:reply","msg:block","ack","cellTalk","sharmaTalk","boss:dead"];
  for(const st of C.steps){cur=st.id;S(["अगला काम:",st.obj],"nar");
   dlg.length=0;try{st.enter&&st.enter(W)}catch(e){}dlg.splice(0).forEach(z=>walk(z,0));try{st.done&&st.done(W)}catch(e){}
   for(const t of ev)for(const by of ["me","them"])try{st.on&&st.on(t,{id:"scam1",by},W);st.on&&st.on(t,{id:"vid",by},W)}catch(e){}}
  /* NPC dialogs: every NPC, at every step, every branch, with story flags off and on */
  for(const fl of [{},ALL]){CJ[FK]=fl;for(const st of C.steps){cur=st.id;for(const n of C.npcs){dlg.length=0;try{C.talk(n.id,W)}catch(e){}dlg.splice(0).forEach(z=>walk(z,0))}}}
  CJ[FK]={};
  /* the final raid: the boss shouts and taunts, the officer makes the arrest */
  const B=(C.world&&C.world.boss)||{};const bv=B.voice||"boss";if(B.shout)S(B.shout,bv);(B.taunts||[]).forEach(t=>S(t,bv));
  if(B.copLine){const cop=C.npcs.find(n=>n.id===B.cop);S(B.copLine,cop?cop.voice||"m":"m");S(EN?"Complete the case":"केस पूरा करें","me")}
  /* quiz: narration is spoken only in the question-answer scene of the final raid */
  const qa={qa:1};C.quiz.forEach(q=>{S([q[0]].concat(q[1].map((o,j)=>(EN?"Option ":"विकल्प ")+(j+1)+": "+o)),"nar",qa);S([EN?"Right answer!":"सही जवाब!",q[3]],"nar",qa);S([EN?"Wrong answer.":"गलत जवाब।",q[3]],"nar",qa)})
  /* the cyber cell class: Meera's talk, the warning-signs prompt and the praise */
  const LS=C.lesson||(CJ.LESSON||{})[cn];if(LS){S(LS.text,"f");if(CJ.lessonAsk)S(CJ.lessonAsk(LS.items.filter(x=>x[1]).length),"f");if(CJ.lessonOk)S(CJ.lessonOk,"f")}
  /* the case reel, played after the case is solved: every slide is narrated */
  if(CJ.reel&&CJ.reel.slides)CJ.reel.slides(cn).forEach(sl=>S(sl.say,"nar",qa))}
  /* villagers */
  folk.forEach(([n,v,tip])=>S(tip,v));
  return V.log.size},{mist,goods,folk,CASES})}

(async()=>{const b=await chromium.launch({args:["--use-gl=swiftshader","--ignore-gpu-blocklist"]});const out=[];
 for(const lang of ["hi","en"]){
 const all=new Map();const take=async p=>{for(const x of await p.evaluate(()=>[...CJ.voice.log.values()]))all.set(x.prof+"|"+x.text,x)};
 const desk=await b.newContext({viewport:{width:1280,height:800}});const p=await page(desk,lang);
 console.error(lang,"static lines:",await staticLines(p,lang));await take(p);
 /* touch device: different control hints */
 const mob=await b.newContext({...devices["Pixel 7 landscape"]});const p3=await page(mob,lang);
 try{await p3.tap("#start");await p3.waitForTimeout(600);await p3.tap("#play");await p3.waitForTimeout(1500)}catch(e){}await take(p3);
 out.push(...await p.evaluate(([L,lang])=>L.map(x=>Object.assign(x,{lang,say:CJ.sayable(x.text)})),[[...all.values()],lang]));
 await desk.close();await mob.close()}
 fs.writeFileSync(OUT,JSON.stringify(out,null,0));console.error("lines:",out.length,"→",OUT);await b.close()})();
