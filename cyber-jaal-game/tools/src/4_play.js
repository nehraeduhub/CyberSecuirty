/* ---------------- match state ---------------- */
/* townspeople walk their street; talking to them gives a short safety tip in their own voice */
const FOLK=[["गुप्ता आंटी","f",{f:1,shirt:0xb45309,pants:0x7c2d12,skin:SKIN[0],dupatta:0xfde68a},"बेटा, OTP, PIN या पासवर्ड कोई भी माँगे, बैंक वाला हो या पुलिस वाला, कभी मत बताना।",[20,-6.4],"x"],
 ["राजू (चायवाला)","m",{shirt:0xe5e7eb,pants:0x334155,skin:SKIN[2],hair:0x111111},"भैया, कल मेरे फोन पर लिंक आया, ‘KYC अपडेट करो’। मैंने नहीं खोला। अनजान लिंक मत खोलो!",[-29.6,12.4],""],
 ["प्रिया (कॉलेज छात्रा)","girl",{f:1,shirt:0x7c3aed,pants:0x1f2937,skin:SKIN[3],dupatta:0xf9a8d4},"मैंने अपनी प्रोफ़ाइल फोटो सिर्फ़ कॉन्टैक्ट्स के लिए कर दी है। अनजान लोग फोटो का गलत इस्तेमाल कर सकते हैं।",[-48,26],"x"],
 ["मास्टर जी","old",{shirt:0xd6c7a1,pants:0x44403c,skin:SKIN[0],hair:0xbdbdbd},"याद रखो बच्चों, कोई सरकारी अधिकारी वीडियो कॉल पर न गिरफ्तार करता है, न पैसे माँगता है।",[6,20],"z"],
 ["सलमा दीदी","f",{f:1,shirt:0x0f766e,pants:0x134e4a,skin:SKIN[1],dupatta:0x99f6e4},"पैसा कट जाए तो घबराना नहीं। तुरंत 1930 पर फोन करो, जितनी जल्दी उतना अच्छा।",[-20,-47],"x"]];
let folk=[];
const pos=new T.Vector3(),K={};let yaw=0,pitch=-.12,vy=0,onGround=false,joy={x:0,y:0},drag=null;
function clearMatch(){folk.forEach(f=>scene.remove(f.g));folk=[];if(G&&G.boss){scene.remove(G.boss.g)}for(let i=INT.length-1;i>=0;i--)if(INT[i].k==="folk"||INT[i].k==="boss")INT.splice(i,1);endCine()}
function spawnFolk(){FOLK.forEach(f=>{const [x,z]=f[4],m=mkChar(f[2]);
 const lb=label(f[0],"#fff","rgba(15,12,9,.72)",.24);lb.position.y=2.02;m.g.add(lb);m.g.position.set(x,H(x,z),z);scene.add(m.g);
 const o=Object.assign(m,{x,z,home:[x,z],ax:f[5],tx:x,tz:z,wait:Math.random()*3,talk:0});folk.push(o);
 INT.push({k:"folk",o,get x(){return o.x},get z(){return o.z},r:3.2,t:"बात करें: "+f[0],act:()=>{o.talk=6;dialog(f[0],f[3],null,f[1])}})})}
/* scene reset for a new match: shutter down, alley barricaded, raid jeeps gone */
function resetSets(){if(SHUT)SHUT.scale.y=1;HQ.visible=false;HQ.userData.open=0;
 if(BARR.length){BARR[0].position.x=60.2;BARR[1].position.x=63.8;BARR.col.top=2;BARR.sign.visible=true}
 RAIDJ.forEach(j=>{scene.remove(j.g);j.col.top=-1;JEEPS.splice(JEEPS.indexOf(j),1)});RAIDJ=[];
 SCAM.forEach(s=>{s.play("Sitting",0)});if(BOOM){BOOM.rotation.z=0;BOOM.userData.up=0}}
/* where the hero sits when the story opens: the veranda chair at home, or the rocking chair next door */
function seatOf(k){if(k==="rock"){const p=ROCK.position;return {x:p.x,z:p.z,y:p.y,rock:1,stand:[p.x+1,p.z+2.4]}}
 if(k==="chair"||!k){const [x,z]=INTRO.chair;return {x,z,y:.25,ry:.15,stand:INTRO.stand}}return null}
function introShots(s,h){const {x,z}=s;return [{d:5,p:[x-74,58,z+98],p2:[x-38,26,z+42],l:[x-6,2,z-1.6],l2:[x-2.2,2,z-.6],cap:h.cap1||"शाम",sub:h.sub1||"शहर की एक शांत कॉलोनी"},
 {d:4,p:[x+3.3,4.6,z+14.9],p2:[x+2,2.4,z+6.4],l:[x-.2,1.3,z-.4],l2:[x,1.1,z],cap:h.cap2||"",sub:h.sub2||""},
 {d:2.2,p:[x+2.2,1.5,z+3.2],p2:[x+1.8,1.7,z+3.8],l:[x,1.05,z],l2:[x-.8,1.5,z+1.4],fn:()=>PL.play("Standing",.4,true)}]}
function newMatch(){clearMatch();seed=99;MID++;CASE=CJ.cases[sel]||CJ.cases[1];CASE.reset&&CASE.reset();$("objH").textContent="लेवल "+CASE.id+": "+(STAGES[CASE.id-1]||CASE.title);const Wd=WD(),h=Wd.hero||{};CJ.meF=!!(h.look&&h.look.f);
 G={mode:"ground",t:0,hp:100,crates:0,xp:0,goods:0,hints:0,taxis:0,mist:{},si:0,hist:[],boss:null,bqi:0,bok:0,bknow:{},paused:false,phone:false,dlg:false,cine:false,cq:[],sit:true,tmr:null,start:Date.now(),flags:{},snaps:[]};
 INT.forEach(o=>{o.done=false;if(o.beacon)o.beacon.visible=true;if(o.meshes)o.meshes.forEach(m=>m.visible=true)});
 mkPlayer(h.look);for(const k in PLATES)setPlate(k,(Wd.plates||{})[k]||"");hqArt((Wd.boss||{}).hq||"cbi");
 resetSets();placeNPCs();spawnFolk();PHN.setData(CASE.phoneData());$("phone").classList.add("hide");
 /* opening: the hero is sitting at home when the story begins */
 const s=seatOf(h.seat);PL.g.visible=true;PL.face=Math.PI;
 if(s){if(s.rock){ROCK.add(PL.g);PL.g.position.set(0,.02,-.06);PL.g.rotation.y=0}else{PL.g.position.set(s.x,s.y,s.z);PL.g.rotation.y=s.ry}PL.play("Sitting",0);pos.set(s.stand[0],H(s.stand[0],s.stand[1]),s.stand[1])}
 else{const [x,z,ry]=h.start;pos.set(x,H(x,z),z);PL.g.position.copy(pos);PL.g.rotation.y=PL.face=ry;PL.play("Idle",0)}
 yaw=s?Math.PI:h.start[2]+Math.PI;pitch=-.12;
 ["hud","phBtn","gearB"].forEach(i=>$(i).classList.remove("hide"));$("jump").classList.add("hide");$("touch").classList.toggle("hide",!coarse);$("tmr").classList.add("hide");$("dlg").classList.add("hide");
 talker=null;enterStep();
 const id=MID,shots=h.intro?h.intro():introShots(s||{x:h.start[0],z:h.start[1]},h);
 cine(shots,()=>{if(MID!==id||!G)return;if(s&&s.rock){ROCK.remove(PL.g);scene.add(PL.g)}G.sit=false;PL.play("Idle",.3);ev("world:land");taxiDraw()})}
/* HUD helpers */
/* written instruction card (instructions are shown, not spoken) */
let msgT=0;function msg(b,s="",long){const m=$("msg");m.innerHTML=`<b>${esc(b)}</b><span>${s}</span>`;m.classList.remove("pop");void m.offsetWidth;m.classList.add("pop");m.style.opacity=1;msgT=long===true?9:6}
function feed(h){const d=document.createElement("div");d.innerHTML=h;const f=$("feed");f.prepend(d);while(f.children.length>5)f.lastChild.remove();setTimeout(()=>d.remove(),6500)}
/* awareness meter: mistakes lower it; it never ends the game, it only decides the medal */
function hurt(d){if(!G||G.mode==="win")return;G.hp=Math.max(10,G.hp-d);$("vig").style.opacity=.6;setTimeout(()=>$("vig").style.opacity=0,220)}
/* hint panel: the hint, plus ready-to-use material for the current chapter
   step.copy  [[label,value],…] or W=>[…]   values to copy, then paste in the phone ("चिपकाएँ")
   step.form  {url, vals:{fieldId:value|"@sug"}}  opens the practice form in the phone browser and fills it
   step.quick {t, fn(W)}                     one tap that does the routine part (e.g. all safety settings) */
const rdy=st=>{if(!st)return {};const f=x=>typeof x==="function"?x(W):x;return {copy:f(st.copy)||[],form:f(st.form),quick:f(st.quick)}};
function hintRefresh(){const b=$("hintB"),st=G&&CASE.steps[G.si],r=rdy(st),extra=r.copy.length||r.form||r.quick;
 b.innerHTML=extra?"संकेत + तैयार सामग्री ⚡ (G)":"संकेत (G)";b.classList.toggle("glow",!!extra);$("hintP").classList.add("hide");
 /* chapters with ready material open the panel by themselves, so the player sees what is ready */
 if(extra){const si=G.si,id=MID;setTimeout(()=>{if(G&&MID===id&&G.si===si&&G.mode!=="win")hint(true)},1800)}}
function phoneUp(){if(!G.phone&&!G.dlg&&!G.cine)PHN.open();return PHN.isOpen()}
function fillForm(fm){if(!phoneUp())return msg("थोड़ा रुकें","यह दृश्य खत्म होने दें, फिर दोबारा दबाएँ।");PHN.act("open",fm.url);
 setTimeout(()=>{const r=PHN.el;let n=0;for(const [id,v] of Object.entries(fm.vals||{})){const e=r.querySelector("#"+id);if(!e)continue;
   if(v==="@sug"){const b=r.querySelector("#cSug,#pSug");if(b){b.click();n++}continue}e.value=v;e.dispatchEvent(new Event("input",{bubbles:true}));n++}
  const sb=r.querySelector("form .pbtn");if(sb){sb.classList.add("glow");sb.scrollIntoView({block:"center"})}
  PHN.toast(n?"फॉर्म भर दिया गया। एक बार पढ़ लें, फिर <b>सबमिट</b> दबाएँ।":"फॉर्म खुल गया।",4200,true)},250)}
function hint(auto){if(!G||!CASE.steps[G.si])return;if(auto!==true)G.hints++;const st=CASE.steps[G.si],r=rdy(st),P2=$("hintP");
 let h=`<button class="hx" aria-label="बंद करें">×</button><b class="ht">संकेत</b><p>${st.hint}</p>`;
 if(r.copy.length)h+=`<b class="ht">तैयार सामग्री</b><small>कॉपी करें, फिर फोन में ‘चिपकाएँ’ दबाएँ</small>`+r.copy.map((c,i)=>`<div class="hc"><span><i>${esc(c[0])}</i>${esc(c[1])}</span><button data-c="${i}">कॉपी</button></div>`).join("");
 if(r.form)h+=`<button class="hq" data-q="form">⚡ फॉर्म खोलें और अपने-आप भरें</button>`;
 if(r.quick)h+=`<button class="hq" data-q="quick">⚡ ${esc(r.quick.t)}</button>`;
 P2.innerHTML=h;P2.classList.remove("hide");
 P2.onclick=e=>{const b=e.target.closest("button");if(!b)return;
  if(b.classList.contains("hx")){P2.classList.add("hide");return}
  if(b.dataset.c!=null){const v=r.copy[+b.dataset.c][1];PHN.clip=v;try{navigator.clipboard&&navigator.clipboard.writeText(v).catch(()=>{})}catch(x){}b.textContent="✔ कॉपी";setTimeout(()=>b.textContent="कॉपी",1500);if(G.phone)PHN.toast("कॉपी किया गया: "+esc(v),2200);return}
  if(b.dataset.q==="form")fillForm(r.form);
  if(b.dataset.q==="quick"){r.quick.fn(W);P2.classList.add("hide")}}}
/* modals */
function modal(h){G.paused=true;$("mc").innerHTML=h;$("modal").classList.remove("hide");$("mc").scrollTop=0}
function closeModal(){$("modal").classList.add("hide");CJ.voice.stop();talker=null;if(G&&G.mode!=="win")G.paused=false}
function closeModal2(){$("modal").classList.add("hide");CJ.voice.stop()}
function crateModal(i){const l=CASE.loot[i];
 modal(`<span class="tag hot">सुराग फाइल ${i+1}/6</span><h2 style="margin:10px 0 4px">${l[1]}</h2><div class="help" style="background:#0f2a30;border-color:#2f6f7c;font-size:18px"><b>असली ज़िंदगी का बचाव:</b> ${l[2]}</div><p style="color:var(--cy);font-weight:600">+20 XP · सतर्कता +5 · ${G.crates+1}/6 सुराग मिले</p><div style="margin-top:14px"><button class="go" id="nx">समझ गया, आगे बढ़ें</button></div>`);
 const o=INT.find(o=>o.k==="crate"&&o.i===i);o.done=true;o.beacon.visible=false;o.meshes.forEach(m=>m.visible=false);G.crates++;G.xp+=20;G.hp=Math.min(100,G.hp+5);objDraw();
 $("nx").onclick=()=>{feed(`सुराग मिला: <b>${l[1]}</b>`);closeModal()};$("nx").focus()}

/* ---------------- cinematics: letterbox camera shots with captions (skippable) ---------------- */
let CINE=null;const v3=a=>new T.Vector3(a[0],a[1],a[2]);const ease=t=>t*t*(3-2*t);
const cScale=()=>Math.min(1,(CJ.speed==null?.65:CJ.speed)/.65);
function cine(shots,done){if(!G){done&&done();return}if(CINE)endCine(true);G.cine=true;for(const k in K)K[k]=false;drag=null;CINE={shots,i:-1,t:0,done};
 document.body.classList.add("cin");$("cine").classList.remove("hide");$("prompt").classList.add("hide");nextShot()}
function nextShot(){const c=CINE;if(!c)return;c.i++;c.t=0;const s=c.shots[c.i];if(!s){endCine();return}if(s.fn){s.fn();s.fn=null}
 const cp=$("cineCap");cp.innerHTML=s.cap?`<b>${esc(s.cap)}</b>${s.sub?`<span>${esc(s.sub)}</span>`:""}`:"";cp.classList.remove("on");if(s.cap){void cp.offsetWidth;cp.classList.add("on")}}
function endCine(skip){const c=CINE;if(!c)return;CINE=null;if(skip)c.shots.forEach(s=>{if(s.fn){s.fn();s.fn=null}});if(G)G.cine=false;
 document.body.classList.remove("cin");$("cine").classList.add("hide");$("cineCap").classList.remove("on");c.done&&c.done()}
function cineCam(dt){const c=CINE,s=c.shots[c.i];if(!s)return;c.t+=dt;const d=s.d*cScale(),k=ease(Math.min(1,c.t/Math.max(.01,d)));
 cam.position.copy(v3(s.p).lerp(v3(s.p2||s.p),k));const l=v3(s.l).lerp(v3(s.l2||s.l),k);cam.lookAt(l);const f=s.fov||52;if(cam.fov!==f){cam.fov=f;cam.updateProjectionMatrix()}
 sunAt(l);if(c.t>=d)nextShot()}
/* shots wait until the phone, a dialog or a card is closed */
function cineQ(shots,done,si){if(!G)return;if(G.phone||G.dlg||G.paused||G.cine)G.cq.push([shots,done,si]);else cine(shots,done)}
$("cineSkip").onclick=()=>endCine(true);
/* establishing shot when a chapter sends you somewhere new */
function placeShot(k,cap,sub,o={}){const [x,z,ry]=PLD[k],nx=Math.sin(ry),nz=Math.cos(ry),sx=nz,sz=-nx,st=CASE.steps[G.si];
 return [{d:o.d||3.4,p:[x+nx*30+sx*12,15,z+nz*30+sz*12],p2:[x+nx*13+sx*4,4.2,z+nz*13+sz*4],l:[x,2.5,z],l2:[x,1.6,z],cap:cap||pname(k),sub:sub!=null?sub:st?chOf(st)[0]+": "+chOf(st)[1]:"",fn:o.fn}]}
/* a close shot on one person (NPC id, or "me") */
function npcShot(id,cap,sub,o={}){const n=id==="me"?{x:pos.x,z:pos.z,g:PL.g}:NPCS[id];if(!n)return [];const g=n.g,v=new T.Vector3();g.getWorldPosition(v);const r=g.rotation.y+(o.side||0),d=o.dist||3.2,hy=o.y||1.55;
 return [{d:o.d||3,p:[v.x+Math.sin(r)*d+Math.cos(r)*1.2,hy+.15,v.z+Math.cos(r)*d-Math.sin(r)*1.2],p2:[v.x+Math.sin(r)*(d-.9)+Math.cos(r)*.5,hy,v.z+Math.cos(r)*(d-.9)-Math.sin(r)*.5],l:[v.x,hy-.1,v.z],cap,sub,fn:o.fn}]}

/* ---------------- auto-rickshaw: one tap takes you to the current task's place ---------------- */
const PNAMES={police:"पुलिस चौकी",cell:"साइबर सेल",boss:"ठगों का अड्डा",home:"आपका घर",neighbor:"पड़ोसी का घर",army:"सैन्य इकाई",bank:"जन सेवा बैंक"};
const pname=k=>(WD().places||{})[k]||PNAMES[k];
const ARRD={home:3.2,neighbor:3,police:3.2,cell:3,boss:4.4,army:3.2,bank:3};
function taxiTarget(){if(!G||G.mode!=="ground"||G.sit)return null;const st=CASE.steps[G.si];if(!st||!st.place)return null;const p=PLC[st.place];if(Math.hypot(pos.x-p[0],pos.z-p[1])<20)return null;return st.place}
function taxiDraw(){const t=taxiTarget();const b=$("taxi");b.classList.toggle("hide",!t);if(t){b.innerHTML=`ऑटो से जाएँ: <b>${pname(t)}</b> <kbd class="dk">T</kbd>`;}}
function taxi(){const t=taxiTarget();if(!t||frozen()||G.riding)return;G.riding=1;G.taxis++;beep(520,.18);setTimeout(()=>beep(420,.22),220);
 $("fade").innerHTML=`<div><b>ऑटो-रिक्शा</b><span>${pname(t)} जा रहे हैं…</span></div>`;$("fade").classList.add("on");
 const id=MID;setTimeout(()=>{if(!G||MID!==id)return;let [x,z,ry]=PLD[t];if(t==="boss"&&G.boss){x=G.boss.x;z=G.boss.z}const d=ARRD[t];x+=Math.sin(ry)*d;z+=Math.cos(ry)*d;
  pos.set(x,H(x,z),z);yaw=ry;pitch=-.12;vy=0;PL.face=ry+Math.PI;
  $("fade").classList.remove("on");G.riding=0;taxiDraw()},1300*(CJ.speed||1))}

/* ---------------- final raid: the fake IPS is beaten with knowledge, not bullets ---------------- */
const BS=()=>WD().boss||{};
function spawnBoss(){if(G.boss)return;const B=BS(),[x,z]=PLC.boss;const p=mkChar(Object.assign({sc:1.06},B.look||{shirt:0x8f7a4a,pants:0x7d6a40,skin:SKIN[2],cap:0x6d5a34,belt:1}));
 const sh=new T.Mesh(new T.SphereGeometry(1.25,24,16),new T.MeshBasicMaterial({color:0xff8a3c,transparent:true,opacity:.3,depthWrite:false,toneMapped:false}));sh.position.y=1;p.g.add(sh);
 const lb=label(B.name||"ठगों का सरगना","#ffd166","rgba(15,12,9,.72)",.3);lb.position.y=2.2;p.g.add(lb);
 const bz=z+2;p.g.position.set(x,0,bz);scene.add(p.g);G.boss=Object.assign(p,{x,z:bz,sh,lb,taunt:0,done:false});
 INT.push({k:"boss",x,z:bz,r:7,t:"‘"+(B.short||"सरगना")+"’ का सामना करें: सवालों के सही जवाब दें",act:bossModal});
 /* Inspector Meera joins the raid */
 if(NPCS[B.cop||"cyber"])putNPC(B.cop||"cyber",[x-3.6,bz+6,Math.PI]);(B.join||[]).forEach((j,i)=>{if(NPCS[j])putNPC(j,[x+3.4-i*1.6,bz+6.6,Math.PI])});
 /* police block the alley: barricade moves aside, jeeps with flashing lights */
 const open=()=>{if(!G)return;HQ.visible=true;BARR[0].position.x=57.4;BARR[1].position.x=66.6;BARR.col.top=-1;BARR.sign.visible=false;
  if(!RAIDJ.length)RAIDJ=[jeep(55.5,-2.6,.35),jeep(60.6,-80,.05)]};open();
 PB.boss.visible=true;msg("फाइनल रेड!","ठगों के अड्डे पर चलें (ऑटो भी ले सकते हैं)। ‘"+(B.short||"सरगना")+"’ का डर-कवच 3 सही जवाबों से टूटेगा।");taxiDraw();
 cineQ([{d:3.8,p:[52,9,8],p2:[59.5,4.6,-5],l:[62,1.6,-36],l2:[62,1.4,-60],cap:"फाइनल रेड",sub:B.raid||"पुलिस ने ठगों की गली घेर ली"}])}
/* the shutter rolls up when you reach the call centre */
function shutterScene(Bo){const id=MID,B=BS();
 cine([{d:2.8,p:[66.5,2.3,-81],p2:[64.6,2,-85.5],l:[62,1.7,-94],l2:[62,1.5,-94],cap:"शटर उठ रहा है…",fn:()=>{HQ.userData.open=1;beep(180,.5)}},
  {d:3.2,p:[66,1.8,-88.6],p2:[64.8,1.75,-91.2],l:[61,1.5,-101],l2:[60.5,1.4,-102],cap:B.inCap||"अंदर: ठगों का अड्डा",sub:B.inSub||""},
  {d:2,p:[Bo.x+2.2,1.7,Bo.z+3.4],p2:[Bo.x+1.4,1.65,Bo.z+2.6],l:[Bo.x,1.55,Bo.z],fn:()=>{SHUT.scale.y=.06;talker=Bo;CJ.voice.speak(B.shout||"रुको! मेरे पास मत आना!",B.voice||"boss")}}],
  ()=>{if(MID===id&&G)msg("डर-कवच तोड़ें","‘"+(B.short||"सरगना")+"’ के पास जाएँ और "+(coarse?"‘बात करें’ बटन":"<kbd>E</kbd>")+" दबाएँ। 3 सही जवाब उसका झूठ तोड़ देंगे।")})}
/* ---------------- the cyber cell class ----------------
   Inspector Meera explains how the crime works (CASE.lesson or CJ.LESSON[case id]: {text, items:[[line, isWarningSign, why]]}),
   then the player taps the warning signs among a few lines. Wrong taps only explain; nothing is lost. */
CJ.lessonAsk=need=>`इनमें से ${need} बातें ठगी के संकेत हैं। उन्हें पहचानकर टैप करें।`;CJ.lessonOk="शाबाश! आपने ठगी के सारे संकेत पहचान लिए।";
function lesson(then){const L=CASE.lesson||(CJ.LESSON||{})[CASE.id];if(!L||!G){then();return}
 dialogClose();CJ.voice.stop();const id=MID;
 const signs=()=>{if(!G||MID!==id)return;const it=L.items.map((x,i)=>({t:x[0],f:!!x[1],w:x[2],i})).sort(()=>Math.random()-.5),need=it.filter(x=>x.f).length;let got=0;
  const ask=CJ.lessonAsk(need);
  modal(`<div class="qtop"><span class="tag hot">🚩 ठगी के संकेत पकड़ें</span><span class="tag" id="rfc">🚩 0/${need}</span></div>
   <p class="q" style="font-size:20px">${ask}</p><div class="rfg">${it.map(x=>`<button class="rf" data-i="${x.i}">${x.t}</button>`).join("")}</div><div class="fb" id="fb"></div>`);
  CJ.voice.speak(ask,"f");
  $("mc").querySelectorAll(".rf").forEach(b=>b.onclick=()=>{if(b.dataset.on||got>=need)return;const x=it.find(y=>y.i===+b.dataset.i);b.dataset.on=1;
   b.classList.add(x.f?"red":"ok");b.innerHTML=`${x.f?"🚩":"👍"} ${x.t}<small>${x.w}</small>`;
   if(x.f){got++;$("rfc").textContent=`🚩 ${got}/${need}`;beep(660,.08)}else beep(300,.1);
   if(got>=need){good("आपने ठगी के सारे संकेत पहचान लिए!",30);const fb=$("fb");fb.className="fb good";
    fb.innerHTML=`<h3>शाबाश, साइबर योद्धा! 🏅</h3><p>ये संकेत याद रखिए: अगली बार ठग दूर से ही पहचान में आ जाएगा।</p><button class="go" id="nx">रेड पर चलें ▶</button>`;
    CJ.voice.speak(CJ.lessonOk,"f");$("nx").onclick=()=>{closeModal();then()};$("nx").focus()}})};
 modal(`<div class="qtop"><span class="tag hot">🎓 इंस्पेक्टर मीरा की क्लास</span><span class="tag">${CASE.title}</span></div>
  <div class="taunt" style="background:#0f2a3099;border-color:#22d3ee55"><span class="dav" style="background:#0e7490">मी</span><p id="lsn" style="font-size:18px;line-height:1.55">${L.text}</p></div>
  <button class="go" id="nx">समझ गया, अब संकेत पकड़ें ▶</button>`);
 const el=$("lsn");CJ.karaoke(el,0);if(!CJ.voice.speak(L.text,"f",null,{onPart:(i,d)=>CJ.karaoke(el,d)}))CJ.karaoke(el,.5);
 $("nx").onclick=()=>{CJ.voice.stop();signs()}}
const NEED=3;
function bossModal(){const b=G.boss;if(!b||b.done)return;const B=BS(),qi=G.bqi%CASE.quiz.length,q=CASE.quiz[qi],tt=B.taunts||["तुम मुझे नहीं पकड़ सकते!","डरो मुझसे!"];
 const taunt=G.bqi===0?tt[0]:tt[1+(G.bqi-1)%(tt.length-1||1)]||tt[0];
 modal(`<div class="qtop"><span class="tag hot">डर-कवच तोड़ें · सवाल ${G.bqi+1} · सही जवाब ${G.bok}/${NEED}</span><div class="shield">${[0,1,2].map(k=>`<i class="${k<G.bok?"br":""}"></i>`).join("")}</div></div>
  <div class="taunt"><span class="dav" style="background:#991b1b">${esc((B.short||"स").charAt(0))}</span><p><b>${esc(B.short||"सरगना")}:</b> <span id="tnt">${taunt}</span></p></div>
  <p class="q" id="qq" style="font-size:22px">${q[0]}</p><div class="choices wait">${q[1].map((o,j)=>`<button data-j="${j}"><b>${"ABCD"[j]}</b>${o}</button>`).join("")}</div><button class="mini skipq" id="skq">सारे विकल्प अभी दिखाएँ</button><div class="fb" id="fb"></div>`);
 const ch=$("mc").querySelector(".choices"),bs=[...ch.querySelectorAll("button")],qq=$("qq"),tn=$("tnt"),showAll=()=>{ch.classList.remove("wait");bs.forEach(b=>b.classList.add("in"));bs.forEach(b=>b.classList.remove("rd"));const k=$("skq");if(k)k.remove()};
 CJ.karaoke(tn,0);CJ.karaoke(qq,0);$("skq").onclick=()=>{CJ.voice.stop();CJ.karaoke(qq,.01);CJ.karaoke(tn,.01);showAll()};
 const readQ=()=>{const fb=$("fb");if(!(G&&G.paused&&fb&&!fb.innerHTML))return;
  const ok=CJ.voice.speak([q[0]].concat(q[1].map((o,j)=>"विकल्प "+(j+1)+": "+o)),"nar",showAll,{qa:1,onPart:(i,d)=>{if(i===0)CJ.karaoke(qq,d);else{bs.forEach(b=>b.classList.remove("rd"));const b=bs[i-1];if(b)b.classList.add("in","rd")}}});
  if(!ok){CJ.karaoke(qq,.6);showAll()}};
 if(!CJ.voice.speak(taunt,B.voice||"boss",readQ,{onPart:(i,d)=>CJ.karaoke(tn,d)})){CJ.karaoke(tn,.4);readQ()}
 bs.forEach(bt=>bt.onclick=()=>{if(!bt.classList.contains("in"))return;const j=+bt.dataset.j,ok=j===q[2];if(G.bknow[qi]==null)G.bknow[qi]=ok;
  $("mc").querySelectorAll(".choices button").forEach((x,k)=>{x.disabled=true;if(k===q[2])x.style.borderColor="var(--cy)"});if(!ok)bt.style.borderColor="var(--or)";
  if(ok)G.bok++;const last=G.bok>=NEED;
  const fb=$("fb");fb.className="fb "+(ok?"good":"bad");fb.innerHTML=`<h3>${ok?(last?"कवच पूरी तरह टूटा!":"सही! कवच में दरार"):"गलत जवाब · सतर्कता −5"}</h3><p>${q[3]}</p><button class="go" id="nx">${last?"गिरफ्तारी देखें":"अगला सवाल"}</button>`;
  showAll();CJ.voice.speak([ok?"सही जवाब!":"गलत जवाब।",q[3]],"nar",null,{qa:1});if(ok){const sh=$("mc").querySelectorAll(".shield i")[G.bok-1];if(sh)sh.classList.add("br","crack")}
  if(!ok)hurt(5);b.sh.material.opacity=.3*(1-G.bok/NEED);
  $("nx").onclick=()=>{G.bqi++;if(last){closeModal();arrest()}else bossModal()};$("nx").focus()})}
function arrest(){const b=G.boss,B=BS(),cid=B.cop||"cyber",cop=NPCS[cid];b.done=true;b.sh.visible=false;const o=INT.find(o=>o.k==="boss");if(o)o.done=true;
 if(cop){putNPC(cid,[b.x-1.3,b.z+1.2,Math.atan2(1.3,-1.2)])}
 b.g.rotation.y=Math.atan2(pos.x-b.x,pos.z-b.z);b.play("Idle");SCAM.forEach((s,i)=>setTimeout(()=>s.play("Idle",.5),i*250));
 b.lb.visible=false;const l2=label("गिरफ्तार","#86efac","rgba(15,12,9,.8)",.32);l2.position.y=2.2;b.g.add(l2);
 msg(B.arrestT||"जाल टूटा!",B.arrestS||"ठगों का सरगना गिरफ्तार।",true);feed("<b>"+esc(B.name||"सरगना")+"</b> गिरफ्तार");
 const id=MID;talker=cop||null;
 cine([{d:7,p:[b.x+4.2,2.4,b.z+4.6],p2:[b.x-3.6,1.9,b.z+4.4],l:[b.x-.5,1.3,b.z],cap:"गिरफ्तार!",sub:B.arrestCap||"असली पुलिस, असली कानून"}]);
 dialog(cop?cop.def.name:"पुलिस",B.copLine||"तुम्हारा खेल खत्म! तुम असली कानून के तहत गिरफ्तार हो।",[{t:"लेवल पूरा करें",fn:()=>{dialogClose();if(MID===id&&G&&G.mode!=="win")setTimeout(()=>ev("boss:dead",{}),600)}}],cop?cop.def.voice:"f");
 setTimeout(()=>{if(MID===id&&G&&G.si<CASE.steps.length&&CASE.steps[G.si].id==="boss")ev("boss:dead",{})},CJ.speed&&CJ.speed<.3?1500:25000)}

/* end screen: a short celebration shot, then the report card */
function forceClosePhone(){try{PHN.state.call=null;PHN.close()}catch(e){}$("phone").classList.add("hide");dialogClose()}
function win(){G.mode="win";forceClosePhone();$("tmr").classList.add("hide");$("taxi").classList.add("hide");endCine();
 const c=pos.clone();PL.g.rotation.y=PL.face=Math.atan2(G.boss?G.boss.x-c.x:0,G.boss?G.boss.z-c.z:1)+0;PL.play("Clapping",.3);const cp=NPCS[BS().cop||"cyber"];if(cp)cp.play("Clapping",.3);
 cine([{d:3.6,p:[c.x+3.4,2,c.z+3],p2:[c.x-2.6,1.8,c.z+3.4],l:[c.x,1.3,c.z],cap:"लेवल पूरा!",sub:BS().winSub||"ठगी का जाल टूट गया"}],winReel)}
/* the crime is named only now, in the case reel; the report card follows it */
function winReel(){if(!G)return;const n=CASE.id;if(!P.cleared.includes(n)){P.cleared.push(n);G.first=true;save()}
 if(!CJ.reel||!CJ.reel.play(n,{snaps:G.snaps,onClose:()=>winCard()}))winCard()}
function winCard(){if(!G)return;
 const m=Object.values(G.mist),qk=Object.values(G.bknow).filter(Boolean).length,mins=Math.max(1,Math.round((Date.now()-G.start)/60000));
 const medal=m.length<=1?["गोल्ड","#f2c14e"]:m.length<=4?["सिल्वर","#cfd6dc"]:["ब्रॉन्ज़","#c07a43"];
 const xp=Math.max(100,300+G.xp+qk*40+Math.round(G.hp)*2-m.length*40),n=CASE.id,first=G.first||!P.cleared.includes(n);if(!P.cleared.includes(n))P.cleared.push(n);P.ch=P.ch||{};P.ch[n]=CASE.steps.length+1;chapBar();
 if(xp>(P.best[n]||0)){P.xp+=xp-(P.best[n]||0);P.best[n]=xp}save();const bkI=BKI(n),bkN=bkI>=0&&BKL()[bkI+1];const nx=bkI>=0?"":n<101?STAGES[n]||"??? रहस्यमय लेवल":"",nxp=PLAYABLE.includes(n+1);
 modal(`<div class="res"><svg width="90" height="108" viewBox="0 0 110 130"><path d="M30 0h22l-8 40H22zM58 0h22l-8 40H50z" fill="#c0563a"/><circle cx="55" cy="82" r="42" fill="${medal[1]}" stroke="#000" stroke-width="3"/><circle cx="55" cy="82" r="31" fill="none" stroke="#0005" stroke-width="3"/><path d="M55 60l7 14 15 2-11 10 3 15-14-7-14 7 3-15-11-10 15-2z" fill="#0004"/></svg>
 ${n===SLAST(PART(n))?`<div class="stdone" style="--sc:${PCOL[PART(n)]}">🏆 STAGE ${String(PART(n)+1).padStart(2,"0")} – ${esc(SNAME[PART(n)][0])} पूरा!</div>`:""}<div class="big">लेवल ${n} पूरा!</div><h2 style="margin:6px 0">${medal[0]} मेडल · आपने ‘${esc(CRIME[n-1]||CASE.title)}’ को मात दी</h2>
 <div class="grid3"><div><b>${m.length}</b>गलतियाँ</div><div><b>${G.goods}</b>सही फैसले</div><div><b>${Math.round(G.hp)}%</b>सतर्कता</div><div><b>${G.crates}/6</b>सुराग फाइलें</div><div><b>${mins} मि.</b>समय</div><div><b>${xp}</b>XP</div></div>
 ${CJ.guide&&CJ.guide.has(n)?`<button class="gdb" id="gd"><b>📱 अब अपने असली फोन में ${CJ.guide.cases[n].length} सेटिंग्स करें</b><span>Android और iPhone के आसान स्टेप, ताकि यह ठगी आपके साथ न हो · ${CJ.guide.done(n)[0]}/${CJ.guide.done(n)[1]} पूरी</span></button>`:""}
 <div class="rev"><h3>${m.length?"आपकी गलतियाँ और सही तरीका":"कोई गलती नहीं! शानदार।"}</h3>${m.map(x=>`<p><b>${esc(x.title)}</b><br>${x.fix}</p>`).join("")}</div>
 <div class="rev ok"><h3>इस लेवल की ${CASE.recap.length} सीख</h3><ol>${CASE.recap.map(r=>`<li>${r}</li>`).join("")}</ol></div>
 ${CASE.hook&&nx?`<div class="hook"><b>🔍 अगले लेवल का सुराग</b><p>${CASE.hook}</p><span>लेवल ${n+1}: ${esc(nx)}${TEASE[n+1]?` · “${esc(TEASE[n+1])}”`:""}</span></div>`:""}
 <div class="help"><b>असली ज़िंदगी:</b> पैसा गया हो तो तुरंत <b>1930</b> पर कॉल करें और <a href="https://www.cybercrime.gov.in" rel="noopener">www.cybercrime.gov.in</a> पर शिकायत करें। संदिग्ध कॉल/मैसेज की रिपोर्ट <a href="https://sancharsaathi.gov.in" rel="noopener">sancharsaathi.gov.in</a> (चक्षु) पर करें।</div>
 <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:16px">${bkN?`<button class="go" id="nxB">📖 अगला अध्याय ${bkI+2}: ${esc(bkN.t)} ▶</button>`:""}${nx?`<button class="go" id="nxS">अगला लेवल ${n+1}: ${esc(nx)} ▶</button>`:""}${CJ.reels&&CJ.reels[n]?`<button id="rl">🎬 लेवल रील फिर देखें</button>`:""}<button id="re">फिर से खेलें</button><button id="lb">लॉबी</button></div>
 ${first&&nx?`<div class="unl"><svg width="34" height="34" viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2" fill="#62d3ea"/><path d="M8 11V7a4 4 0 0 1 7.6-1.7" stroke="#62d3ea" stroke-width="2.2" fill="none"/></svg><div><b>नया लेवल अनलॉक!</b><span>लेवल ${n+1}: ${esc(nx||"")} · ${nxp?"अब खेलने के लिए तैयार!":"अगले अपडेट में खेलने योग्य"}</span></div></div>`:""}</div>`);
 $("re").onclick=()=>{closeModal2();newMatch()};if($("rl"))$("rl").onclick=()=>{$("modal").classList.add("hide");CJ.reel.play(n,{snaps:G&&G.snaps,onClose:()=>$("modal").classList.remove("hide")})};$("lb").onclick=()=>{closeModal2();toLobby()};
 if($("gd"))$("gd").onclick=()=>{$("modal").classList.add("hide");CJ.guide.open(n,{onClose:()=>{$("modal").classList.remove("hide");const d=CJ.guide.done(n),sp=$("gd").querySelector("span");if(sp)sp.innerHTML=sp.innerHTML.replace(/\d+\/\d+/,d[0]+"/"+d[1])}})};if($("nxB"))$("nxB").onclick=()=>{closeModal2();CJ.openBook(bkN.n)};if($("nxS"))$("nxS").onclick=()=>{closeModal2();sel=n+1;onBoard=true;tab=PART(sel);toLobby()}}
function toLobby(){mode="lobby";$("rot").classList.add("hide");MID++;CJ.voice.stop();if(G)G.paused=true;clearMatch();G=null;if(PL)PL.g.visible=false;for(const k in PB)PB[k].visible=false;resetSets();setTime("sunset");
 ["hud","touch","phBtn","phone","dlg","tmr","taxi","gearB","pm"].forEach(i=>$(i).classList.add("hide"));$("lobby").classList.remove("hide");drawLobby()}
/* lobby: a start screen (brand, language, play) and the case board. A case shows only a teaser title
   until it is solved; then it shows the crime's name and its reel. There is no story briefing: the player
   finds out what is happening by playing. */
const LOCK=`<svg width="14" height="16" viewBox="0 0 12 14" aria-label="लॉक"><rect x="1" y="6" width="10" height="8" rx="1.5" fill="currentColor"/><path d="M3.5 6V4a2.5 2.5 0 0 1 5 0v2" stroke="currentColor" stroke-width="1.6" fill="none"/></svg>`;
/* every case is named after its crime: the player learns how it happens and how to stay safe */
const caseName=n=>STAGES[n-1]||"??? रहस्यमय लेवल";
let tab=0,onBoard=false;
document.querySelectorAll(".lang button").forEach(b=>{b.classList.toggle("on",b.dataset.l===(CJ.lang||"hi"));b.onclick=()=>{if(b.dataset.l===(CJ.lang||"hi"))return;try{localStorage.setItem("cjLang",b.dataset.l)}catch(e){}location.reload()}});
$("vOn").checked=CJ.voice.on;$("vOn").onchange=e=>{CJ.voice.on=PREF.voice=e.target.checked;prefSave();if(!CJ.voice.on)CJ.voice.stop()};
$("start").onclick=()=>{onBoard=true;tab=BKI(sel)>=0&&BKL()?-1:PART(sel);if(tab===-1&&!BKL())tab=PART(sel);want(sel);drawLobby()};
/* the book's chapters (Hindi): story first, then the same crime as a level */
const BKL=()=>CJ.story&&CJ.story.book||null,BKI=n=>{const L=BKL();return L?L.findIndex(b=>b.n===n):-1};
let noStory=0;CJ.openBook=(n,heard)=>{const L=BKL();if(!L)return;noStory=heard?n:0;sel=n&&BKI(n)>=0?n:(L.find(b=>!P.cleared.includes(b.n))||L[0]).n;onBoard=true;tab=-1;want(sel);if(mode!=="lobby")toLobby();else drawLobby();
 setTimeout(()=>{const c=document.querySelector(`#stages .cc[data-n="${sel}"]`);c&&c.scrollIntoView({block:"nearest"})},40)};
if($("goBook"))$("goBook").onclick=()=>CJ.openBook();$("back").onclick=()=>{onBoard=false;drawLobby()};
const cmeta=n=>META[n]?{steps:{length:META[n][0]},mins:META[n][1]}:null;
function drawLobby(){$("splash").classList.toggle("hide",onBoard);$("cboard").classList.toggle("hide",!onBoard);
 $("pXP").textContent=P.xp;$("pRank").textContent=rankOf(P.xp);$("pClr").textContent=P.cleared.length+"/101";
 if(tab===-1&&!BKL())tab=PART(sel);
 $("tabs").innerHTML=(BKL()?`<button role="tab" data-t="-1" class="bkt ${tab===-1?"on":""}" aria-selected="${tab===-1}" style="--sc:#f97316"><small>📖 पुस्तक</small>साइबर जाल</button>`:"")+SNAME.map((nm,k)=>{const so=k===0||P.cleared.includes(SFIRST(k)-1)||SAMPLE.some(x=>PART(x)===k);return `<button role="tab" data-t="${k}" class="${k===tab?"on":""} ${so?"":"slk"}" aria-selected="${k===tab}" style="--sc:${PCOL[k]}"><small>STAGE ${String(k+1).padStart(2,"0")}</small>${esc(nm[0])}</button>`}).join("");
 let h;if(tab===-1){const L=BKL(),bd=L.filter(b=>P.cleared.includes(b.n)).length;
  h=`<div class="sthead bookh" style="--sc:#f97316"><div><small>पुस्तक “साइबर जाल” · RJ Nehra</small><b>कहानी सुनो, फिर खेलो</b><span>${L.length} सच्ची घटनाएँ · पहले कहानी, फिर वही अपराध खेल में</span></div><div class="stp"><i style="width:${Math.round(bd/L.length*100)}%"></i></div><em>${bd}/${L.length} अध्याय</em><div class="bka"><button type="button" id="abB">🎧 सिर्फ़ ऑडियोबुक</button></div></div>`;
  L.forEach((b,k)=>{const n=b.n,d=P.cleared.includes(n),C=cmeta(n),ch=C?Math.min(C.steps.length,(P.ch&&P.ch[n])||0):0,pr=d?100:C?Math.round(ch/C.steps.length*100):0;let th="";try{th=CJ.story.art(b.th)}catch(e){}
   h+=`<button class="cc bkc ${n===sel?"on":""} ${d?"done":"play"}" data-n="${n}" style="--sc:#f97316"><span class="bkth">${th}</span><span class="bkbd">${CJ.story.heard(n)?'<i class="ok">🎧 सुनी</i>':""}${d?'<i class="ok">🛡️ जीता</i>':""}</span><span class="wm">${k+1}</span><span class="cn">अध्याय ${k+1}</span><span class="ct">${esc(b.t)}</span><span class="cr">“${esc(b.tag)}”</span>
    <span class="cs">🎧 ${CJ.story.mm(b.dur)} कहानी · 🎮 ~${(C&&C.mins)||10} मिनट खेल</span><span class="cp"><i style="width:${pr}%"></i></span></button>`});
  $("stages").innerHTML=h;if($("abB"))$("abB").onclick=()=>CJ.audiobook&&CJ.audiobook.open()}
 else{const sDone=Array.from({length:SLAST(tab)-SFIRST(tab)+1},(_,i)=>SFIRST(tab)+i).filter(x=>P.cleared.includes(x)).length,sTot=SLAST(tab)-SFIRST(tab)+1;
 h=`<div class="sthead" style="--sc:${PCOL[tab]}"><div><small>STAGE ${String(tab+1).padStart(2,"0")}</small><b>${esc(SNAME[tab][0])}</b>${SNAME[tab][1].toLowerCase()===SNAME[tab][0].toLowerCase()?"":`<span>${esc(SNAME[tab][1])}</span>`}</div><div class="stp"><i style="width:${Math.round(sDone/sTot*100)}%"></i></div><em>${sDone}/${sTot} लेवल${sDone===sTot?" · 🏆 स्टेज पूरा":""}</em></div>`;
 for(let n=SFIRST(tab);n<=SLAST(tab);n++){const open=n===1||SAMPLE.includes(n)||P.cleared.includes(n-1),d=P.cleared.includes(n),pl=open&&PLAYABLE.includes(n),C=cmeta(n);
  const ch=C?Math.min(C.steps.length,(P.ch&&P.ch[n])||0):0,pr=d?100:C?Math.round(ch/C.steps.length*100):0;
  h+=`<button class="cc ${n===sel?"on":""} ${d?"done":pl?"play":open?"":"lk"}" data-n="${n}" aria-disabled="${!open}" style="--sc:${PCOL[tab]}"><span class="wm">${String(n).padStart(2,"0")}</span><span class="cn">${n%10===0||n===101?"⭐ फ़िनाले · ":""}लेवल ${String(n).padStart(2,"0")}</span><span class="ct">${esc(caseName(n))}</span><span class="cr">${esc(open?(TEASE[n]?"“"+TEASE[n]+"”":CRIME[n-1]):"🔒 पिछला लेवल पूरा करें")}</span>
   <span class="cs">${d?"✔ पूरा · 🎬 रील":pl?(ch?"जारी रखें ▸":"नया लेवल ▸"):open?"जल्द आ रहा है":LOCK}</span><span class="cp"><i style="width:${pr}%"></i></span></button>`}
 $("stages").innerHTML=h}const n=sel,open=n===1||SAMPLE.includes(n)||P.cleared.includes(n-1),C=cmeta(n),d=P.cleared.includes(n);
 $("selInfo").innerHTML=C&&open?`<b style="color:var(--ink);font-size:16px">लेवल ${n}: ${esc(caseName(n))}</b> <span style="color:#94a3b8">· ${esc(CRIME[n-1])}</span><br>${d?`आपने यह लेवल सुलझा लिया है। ${P.best[n]?`बेस्ट: ${P.best[n]} XP · `:""}रील में पूरे लेवल का रिवीज़न देखिए।`:`${TEASE[n]?`<span style="color:#fde68a">“${esc(TEASE[n])}”</span> · `:""}ठग की चाल पहचानिए, अपनों को बताइए, रिपोर्ट कीजिए, फोन को कवच पहनाइए और गिरोह तक पहुँचिए। ${C.steps.length} अध्याय · लगभग ${C.mins||10} मिनट।`}`
  :open?`<b style="color:var(--ink)">लेवल ${n}: ${esc(caseName(n))}</b> · ${esc(CRIME[n-1])}<br>अनलॉक हो गया! यह लेवल अगले अपडेट में आ रहा है।`:`<b style="color:var(--ink)">लेवल ${n}: ${esc(caseName(n))}</b> · ${esc(CRIME[n-1])}<br>पिछला लेवल पूरा कीजिए, तब यह खुलेगा।`;
 const bi=BKI(n);if(bi>=0&&tab===-1){const b=BKL()[bi];$("selInfo").innerHTML=`<b style="color:var(--ink);font-size:16px">अध्याय ${bi+1}: ${esc(b.t)}</b> <span style="color:#fca5a5">· “${esc(b.tag)}”</span><br>${esc(b.sum)} <span style="color:#fde68a">पहले ${CJ.story.mm(b.dur)} की कहानी, फिर यही अपराध खेल में (आप: ${esc(b.hero)})।</span>`}
 $("reelB").classList.toggle("hide",!(d&&CJ.reels&&CJ.reels[n]));$("guideB").classList.toggle("hide",!(d&&CJ.guide&&CJ.guide.has(n)));
 $("howp").innerHTML=coarse?"बायाँ अंगूठा: चलना · दायाँ अंगूठा: घुमाना · <b>बात करें</b> · <b>ऑटो</b>: सीधे मंज़िल पर · <b>फोन</b> · <b>संकेत</b> में तैयार सामग्री":"<kbd>W A S D</kbd> चलना · माउस खींचें: घुमाना · <kbd>E</kbd> बात करें · <kbd>T</kbd> ऑटो से जाएँ · <kbd>P</kbd> फोन · <kbd>G</kbd> संकेत और तैयार सामग्री · कोई लड़ाई नहीं, सही फैसले ही हथियार हैं";
 if(!LD.ok){loadDraw();return}$("play").textContent=bi>=0&&tab===-1&&noStory===n?"🎮 खेल शुरू करें ▸":bi>=0&&tab===-1?(d?"🎧 कहानी + 🎮 फिर से खेलें":"🎧 कहानी + 🎮 खेल शुरू ▸"):d?"फिर से खेलें":"लेवल "+n+" शुरू करें ▸";$("play").disabled=!PLAYABLE.includes(n)||!open}
$("tabs").addEventListener("click",e=>{const b=e.target.closest("[data-t]");if(b){tab=+b.dataset.t;drawLobby()}});
$("stages").addEventListener("click",e=>{const b=e.target.closest(".cc");if(b){sel=+b.dataset.n;want(sel);drawLobby()}});
$("reelB").onclick=()=>CJ.reel.play(sel,{});$("guideB").onclick=()=>CJ.guide.open(sel,{onClose:drawLobby});
/* a case's file is fetched when it is picked (and again, if needed, when it starts), so 101 cases never load all at once */
const want=n=>{if(PLAYABLE.includes(n)&&CJ.loadCase)CJ.loadCase(n).catch(()=>{})};
$("play").onclick=()=>{if(!LD.ok)return;goFull();const b=$("play"),t=b.textContent,n=sel;
 const go=()=>{if(mode!=="lobby"||sel!==n)return;b.textContent=t;
  /* a level with a story: the whole story is told first, then the game starts */
  if(CJ.story&&CJ.story.has(n)&&!b.dataset.st&&noStory!==n){b.dataset.st=1;CJ.voice.stop();CJ.story.play(n,()=>{delete b.dataset.st;if(mode!=="lobby"||sel!==n)return;$("lobby").classList.add("hide");mode="game";newMatch();rotChk()});return}
  $("lobby").classList.add("hide");mode="game";newMatch();rotChk()};
 if(CJ.cases[n]||!CJ.loadCase){go();return}b.textContent="लेवल लोड हो रहा है…";
 CJ.loadCase(n).then(go,()=>{b.textContent=t;$("selInfo").innerHTML="<b style='color:#ff5a1f'>लेवल लोड नहीं हुआ। इंटरनेट जाँचकर फिर से दबाएँ।</b>"})};

/* ---------------- input: no shooting; drag to look, keys or joystick to walk ---------------- */
const frozen=()=>!G||G.paused||G.phone||G.dlg||G.riding||G.cine||G.mode==="win";
const look=(dx,dy,s)=>{yaw-=dx*s;pitch=Math.max(-.6,Math.min(.5,pitch-dy*s))};
cv.addEventListener("pointerdown",e=>{if(coarse||mode!=="game"||frozen())return;drag={x:e.clientX,y:e.clientY};try{cv.setPointerCapture(e.pointerId)}catch(_){}});
cv.addEventListener("pointermove",e=>{if(!drag||frozen())return;look(e.clientX-drag.x,e.clientY-drag.y,.005*PREF.sens);drag.x=e.clientX;drag.y=e.clientY});
addEventListener("pointerup",()=>{drag=null});
cv.addEventListener("contextmenu",e=>e.preventDefault());
function togglePhone(){if(!G||G.mode==="win"||G.dlg||G.paused||G.cine)return;if(G.phone)PHN.close();else PHN.open()}
function hop(){if(G&&!frozen()&&!G.sit&&onGround){vy=6.5;onGround=false}}
addEventListener("keydown",e=>{if(mode!=="game"||!G)return;if(G.pm){if(e.code==="Escape"&&!$("pm").classList.contains("hide"))pmClose();return}const tg=e.target&&e.target.tagName;if(tg==="INPUT"||tg==="TEXTAREA"||tg==="SELECT")return;
 if(G.cine){if(e.code==="Escape"||e.code==="Enter"||e.code==="Space"){e.preventDefault();endCine(true)}return}
 if(G.phone){if(e.code==="Escape"||e.code==="KeyP")PHN.close();return}if(e.code==="Escape"&&!G.dlg&&!G.paused){pmOpen();return}if(G.dlg||G.paused)return;K[e.code]=true;
 if(e.code==="Space"){e.preventDefault();hop()}
 if(/^Arrow/.test(e.code))e.preventDefault();
 if(e.code==="KeyE"||e.code==="Enter")use();if(e.code==="KeyP")togglePhone();if(e.code==="KeyG")hint();if(e.code==="KeyT")taxi()});
addEventListener("keyup",e=>{K[e.code]=false});
addEventListener("blur",()=>{for(const k in K)K[k]=false;drag=null});
$("phBtn").onclick=()=>togglePhone();$("hintB").onclick=()=>hint();$("taxi").onclick=()=>taxi();
/* touch: a joystick that rests at the bottom left (a thumb that lands elsewhere on the left half moves it there),
   the right half turns the camera, and the action buttons sit on the right. 🎮 hides the buttons for a clear screen. */
const tl=$("tl"),tr=$("tr"),knob=$("knob");let jt=null,lt=null;
const KH=()=>{const r=knob.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2}};
const knobHome=()=>{knob.style.left=knob.style.top=knob.style.bottom="";knob.classList.remove("act");knob.firstChild.style.transform=""};
tl.addEventListener("touchstart",e=>{const t=e.changedTouches[0];if(jt){e.preventDefault();return}const h=KH();
 if(Math.hypot(t.clientX-h.x,t.clientY-h.y)>90){const z=PREF.tz;knob.style.left=(t.clientX-62*z)/z+"px";knob.style.top=(t.clientY-62*z)/z+"px";knob.style.bottom="auto"}
 const c=KH();jt={id:t.identifier,x:c.x,y:c.y};knob.classList.add("act");e.preventDefault()},{passive:false});
tl.addEventListener("touchmove",e=>{for(const t of e.changedTouches)if(jt&&t.identifier===jt.id){let dx=(t.clientX-jt.x)/50,dy=(t.clientY-jt.y)/50;const l=Math.hypot(dx,dy);if(l>1){dx/=l;dy/=l}joy={x:dx,y:-dy};knob.firstChild.style.transform=`translate(${dx*38}px,${dy*38}px)`}e.preventDefault()},{passive:false});
const jend=e=>{for(const t of e.changedTouches)if(jt&&t.identifier===jt.id){jt=null;joy={x:0,y:0};knobHome()}};tl.addEventListener("touchend",jend);tl.addEventListener("touchcancel",jend);
tr.addEventListener("touchstart",e=>{const t=e.changedTouches[0];lt={id:t.identifier,x:t.clientX,y:t.clientY};e.preventDefault()},{passive:false});
tr.addEventListener("touchmove",e=>{for(const t of e.changedTouches)if(lt&&t.identifier===lt.id){if(!frozen())look(t.clientX-lt.x,t.clientY-lt.y,.006*PREF.sens);lt.x=t.clientX;lt.y=t.clientY}e.preventDefault()},{passive:false});
tr.addEventListener("touchend",()=>{lt=null});
const tb=(id,fn)=>{const b=$(id);b.addEventListener("touchstart",e=>{e.preventDefault();fn()},{passive:false});b.addEventListener("click",fn)};
tb("bJump",()=>hop());tb("bUse",()=>use());tb("bHint",()=>hint());
let ctlOn=true;try{ctlOn=localStorage.getItem("cjCtl")!=="0"}catch(e){}
const ctlSet=v=>{ctlOn=v;document.body.classList.toggle("ctloff",!v);$("ctlT").setAttribute("aria-pressed",String(v));try{localStorage.setItem("cjCtl",v?"1":"0")}catch(e){}};
ctlSet(ctlOn);tb("ctlT",()=>ctlSet(!ctlOn));
if(coarse)document.body.classList.add("touch");
/* ⚙️ settings + pause menu (Esc on a keyboard): joystick / buttons can be hidden (they still work), size, left hand,
   camera speed, graphics, voice, vibration. Everything is kept in localStorage.cjPref. */
const PREF=Object.assign({joy:true,btn:true,size:1,left:false,sens:1,gfx:1,voice:true,vib:true},(()=>{try{return JSON.parse(localStorage.getItem("cjPref"))||{}}catch(e){return {}}})());
const DPR0=R.getPixelRatio();
function prefApply(gfxToo){const b=document.body.classList;b.toggle("nojoy",!PREF.joy);b.toggle("nobtn",!PREF.btn);b.toggle("lefty",PREF.left);
 PREF.tz=[.82,1,1.2][PREF.size]||1;document.documentElement.style.setProperty("--tz",PREF.tz);
 CJ.voice.on=PREF.voice;$("vOn").checked=PREF.voice;CJ.vib=PREF.vib;
 if(gfxToo){const sh=PREF.gfx>0;R.setPixelRatio(PREF.gfx===0?Math.max(.6,DPR0*.65):PREF.gfx===2?Math.min(devicePixelRatio,2):DPR0);
  if(R.shadowMap.enabled!==sh){R.shadowMap.enabled=sh;scene.traverse(o=>{const m=o.material;if(m)(Array.isArray(m)?m:[m]).forEach(x=>x.needsUpdate=true)})}dispatchEvent(new Event("resize"))}}
function prefSave(){try{const o=Object.assign({},PREF);delete o.tz;localStorage.setItem("cjPref",JSON.stringify(o))}catch(e){}}
prefApply(PREF.gfx!==1);
function pmDraw(){$("pJoy").checked=PREF.joy;$("pBtn").checked=PREF.btn;$("pLeft").checked=PREF.left;$("pSens").value=PREF.sens;$("pSensO").textContent=(+PREF.sens).toFixed(1)+"×";
 $("pVoice").checked=PREF.voice;$("pVib").checked=PREF.vib;
 [["pSize","size"],["pGfx","gfx"]].forEach(([id,k])=>$(id).querySelectorAll("button").forEach(b=>b.classList.toggle("on",+b.dataset.v===PREF[k])))}
function pmOpen(){if(mode!=="game"||!G||G.mode==="win"||G.pm)return;G.pm={was:G.paused};G.paused=true;for(const k in K)K[k]=false;joy={x:0,y:0};CJ.voice.stop();pmDraw();$("pm").classList.remove("hide");$("pmGo").focus()}
function pmClose(){if(!G||!G.pm)return;G.paused=G.pm.was;G.pm=null;$("pm").classList.add("hide")}
[["pJoy","joy"],["pBtn","btn"],["pLeft","left"],["pVoice","voice"],["pVib","vib"]].forEach(([id,k])=>$(id).onchange=e=>{PREF[k]=e.target.checked;if(k==="joy"||k==="btn")ctlSet(true);prefApply();prefSave()});
$("pSens").oninput=e=>{PREF.sens=+e.target.value;$("pSensO").textContent=PREF.sens.toFixed(1)+"×";prefSave()};
$("pSize").onclick=e=>{const b=e.target.closest("button");if(!b)return;PREF.size=+b.dataset.v;prefApply();prefSave();pmDraw()};
$("pGfx").onclick=e=>{const b=e.target.closest("button");if(!b)return;PREF.gfx=+b.dataset.v;prefApply(true);prefSave();pmDraw()};
$("gearB").onclick=()=>pmOpen();$("pmGo").onclick=()=>pmClose();
$("pmGuide").onclick=()=>{const n=CASE&&CASE.id;$("pm").classList.add("hide");CJ.guide.open(n,{onClose:()=>$("pm").classList.remove("hide")})};
$("pmExit").onclick=()=>{pmClose();toLobby()};
$("pm").addEventListener("click",e=>{if(e.target.id==="pm")pmClose()});
/* the objective card folds into a small title with ✕, and opens again with a tap; a new chapter peeks for a few seconds */
/* small screens start with it folded; the player's own choice is remembered */
let objMin=coarse&&innerHeight<420;try{const v=localStorage.getItem("cjObj");if(v!=null)objMin=v==="min"}catch(e){}
const objSet=v=>{objMin=v;$("obj").classList.toggle("min",v);$("objX").textContent=v?"▾":"✕";$("objX").setAttribute("aria-label",v?"बड़ा करें":"छोटा करें");try{localStorage.setItem("cjObj",v?"min":"open")}catch(e){}};
$("obj").classList.toggle("min",objMin);$("objX").textContent=objMin?"▾":"✕";$("objX").onclick=e=>{e.stopPropagation();objSet(!objMin)};$("obj").addEventListener("click",e=>{if(objMin&&!e.target.closest("button"))objSet(false)});
let peekT=0;function objPeek(){if(!objMin)return;const o=$("obj");o.classList.add("peek");clearTimeout(peekT);peekT=setTimeout(()=>o.classList.remove("peek"),5000)}
/* hold the phone sideways: on a touch phone in portrait, a note asks to turn it (or play as it is) */
let rotSkip=false;$("rotOk").onclick=()=>{rotSkip=true;$("rot").classList.add("hide")};
const rotChk=()=>{$("rot").classList.toggle("hide",!(coarse&&mode==="game"&&!rotSkip&&innerHeight>innerWidth*1.1))};addEventListener("resize",rotChk);
/* full screen and landscape when a case starts on a phone (needs the tap that started it) */
function goFull(){if(!coarse)return;const d=document.documentElement;try{const p=d.requestFullscreen&&!document.fullscreenElement?d.requestFullscreen({navigationUI:"hide"}):null;
 Promise.resolve(p).then(()=>screen.orientation&&screen.orientation.lock&&screen.orientation.lock("landscape")).catch(()=>{})}catch(e){}setTimeout(rotChk,600)}

/* ---------------- actions ---------------- */
function use(){if(frozen()||G.mode!=="ground"||G.sit)return;if(G.near){const n=G.near;talker=n.o||(n.id&&NPCS[n.id])||(n.k==="boss"&&G.boss)||null;n.act()}}
let AC=null;function beep(f=600,d=.15){try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();const o=AC.createOscillator(),g=AC.createGain();o.type="square";o.frequency.value=f;g.gain.value=.05;o.connect(g).connect(AC.destination);o.start();o.stop(AC.currentTime+d)}catch(e){}}
function collide(p,r){for(const c of cols){if(p.y>c.top)continue;if(p.x>c.x0-r&&p.x<c.x1+r&&p.z>c.z0-r&&p.z<c.z1+r){const a=p.x-(c.x0-r),b=(c.x1+r)-p.x,d=p.z-(c.z0-r),f=(c.z1+r)-p.z,m=Math.min(a,b,d,f);if(m===a)p.x=c.x0-r;else if(m===b)p.x=c.x1+r;else if(m===d)p.z=c.z0-r;else p.z=c.z1+r}}
 for(const t of treeCols){const dx=p.x-t[0],dz=p.z-t[1],d=Math.hypot(dx,dz),m=r+t[2];if(d<m&&d>0){p.x=t[0]+dx/d*m;p.z=t[1]+dz/d*m}}
 const L=BND-3;p.x=Math.max(-L,Math.min(L,p.x));p.z=Math.max(-L,Math.min(L,p.z))}
const inBuild=(x,y,z)=>cols.some(c=>y<c.top&&x>c.x0&&x<c.x1&&z>c.z0&&z<c.z1);
const angTo=(a,b,k)=>{let d=((b-a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;return a+d*Math.min(1,k)};
/* ---------------- update ---------------- */
const fwd=new T.Vector3(),rgt=new T.Vector3();let taxiT=0;
function update(dt){G.t+=dt;
 if(K.ArrowLeft||K.KeyQ)yaw+=1.8*dt;if(K.ArrowRight)yaw-=1.8*dt;
 fwd.set(-Math.sin(yaw),0,-Math.cos(yaw));rgt.set(Math.cos(yaw),0,-Math.sin(yaw));
 let ix=(K.KeyD?1:0)-(K.KeyA?1:0)+joy.x,iz=(K.KeyW||K.ArrowUp?1:0)-(K.KeyS||K.ArrowDown?1:0)+joy.y;const il=Math.hypot(ix,iz);if(il>1){ix/=il;iz/=il}
 if(G.mode==="ground"&&!G.sit){const run=K.ShiftLeft||K.ShiftRight||(il>.97&&coarse),sp=run?10.5:6.5;
  const mx=fwd.x*iz+rgt.x*ix,mz=fwd.z*iz+rgt.z*ix;pos.x+=mx*sp*dt;pos.z+=mz*sp*dt;collide(pos,.4);
  vy-=22*dt;pos.y+=vy*dt;const gh=H(pos.x,pos.z);if(pos.y<=gh){pos.y=gh;vy=0;onGround=true}
  const mv=il>.1;if(mv)PL.face=angTo(PL.face,Math.atan2(mx,mz),dt*12);PL.play(mv?(run||il>.75?"Run":"Walk"):"Idle",.2);if(PL.act)PL.act.timeScale=mv?(run?1.15:.95):1;
  G.near=null;let best=1e9;for(const o of INT){if(o.done)continue;const d=Math.hypot(pos.x-o.x,pos.z-o.z);if(d<o.r&&d-(o.k==="boss"?5:0)<best){best=d-(o.k==="boss"?5:0);G.near=o}}
  if(G.near&&G.near.auto){const o=G.near;G.near=null;o.act()}
  const B=G.boss;if(B&&!B.done){const d=Math.hypot(pos.x-B.x,pos.z-B.z);B.g.rotation.y=Math.atan2(pos.x-B.x,pos.z-B.z);
   if(d<24&&!B.taunt){B.taunt=1;shutterScene(B)}B.sh.rotation.y+=dt}
  const pr=$("prompt"),bu=$("bUse");if(bu.classList.contains("near")!==!!G.near)bu.classList.toggle("near",!!G.near);if(G.near){pr.innerHTML=(coarse?"‘बात करें’ बटन: ":"<kbd>E</kbd> ")+esc(G.near.t);pr.classList.remove("hide");}else pr.classList.add("hide")
  taxiT-=dt;if(taxiT<=0){taxiT=.5;taxiDraw()}
  PL.g.position.copy(pos);PL.g.rotation.y=PL.face}
 for(const k in NPCS){const n=NPCS[k];if(n.seat)continue;const dx=pos.x-n.x,dz=pos.z-n.z;n.g.rotation.y=angTo(n.g.rotation.y,Math.hypot(dx,dz)<10?Math.atan2(dx,dz):n.ry0,dt*4)}
 for(const f of folk){const dx=pos.x-f.x,dz=pos.z-f.z,d=Math.hypot(dx,dz);
  if(d<4.5||f.talk>0){f.talk-=dt;f.g.rotation.y=angTo(f.g.rotation.y,Math.atan2(dx,dz),dt*6);f.play("Idle",.3)}
  else{const tx=f.tx-f.x,tz=f.tz-f.z,td=Math.hypot(tx,tz);if(td<.8||!f.ax){f.wait-=dt;f.play("Idle",.4);if(f.wait<=0&&f.ax){const r=(Math.random()*2-1)*13,q=(Math.random()*2-1)*1.2;f.tx=f.home[0]+(f.ax==="x"?r:q);f.tz=f.home[1]+(f.ax==="x"?q:r);f.wait=2+Math.random()*4}}
   else{const p={x:f.x+tx/td*1.35*dt,z:f.z+tz/td*1.35*dt,y:0};collide(p,.4);if(Math.hypot(p.x-f.x,p.z-f.z)<.2*1.35*dt){f.tx=f.x;f.tz=f.z}f.x=p.x;f.z=p.z;f.g.rotation.y=angTo(f.g.rotation.y,Math.atan2(tx,tz),dt*5);f.play("Walk",.3)}}
  f.g.position.set(f.x,H(f.x,f.z),f.z)}}
function sunAt(c){sun.position.set(c.x+SUND.x*130,c.y+SUND.y*130+20,c.z+SUND.z*130);sun.target.position.copy(c);sun.target.updateMatrixWorld()}
const _tg=new T.Vector3(),_dir=new T.Vector3();
function camUpdate(){_tg.set(pos.x,pos.y+1.55,pos.z);const dist=4.4;
 if(cam.fov!==62){cam.fov=62;cam.updateProjectionMatrix()}
 _dir.set(-Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch));
 let dd=dist;do{cam.position.copy(_tg).addScaledVector(_dir,-dd);cam.position.y+=.55;dd-=.3}while(dd>.7&&inBuild(cam.position.x,cam.position.y,cam.position.z));
 const gh=H(cam.position.x,cam.position.z)+.35;if(cam.position.y<gh)cam.position.y=gh;cam.lookAt(_tg.clone().addScaledVector(_dir,20));sunAt(pos)}
const mini=$("mini").getContext("2d"),comp=$("comp").getContext("2d");
function hud(){$("hpI").style.width=Math.max(0,G.hp)+"%";$("hpI").className=G.hp<50?"low":"";$("hpV").textContent=Math.round(G.hp)+"%";
 const W2=340,s=W2/240,mx=x=>(x+120)*s,my=z=>(z+120)*s;mini.fillStyle="#6b5d49";mini.fillRect(0,0,W2,W2);
 mini.fillStyle="#4f6b35";mini.fillRect(mx(PARK[0]),my(PARK[2]),(PARK[1]-PARK[0])*s,(PARK[3]-PARK[2])*s);
 mini.fillStyle="#3a3836";for(const [x0,z0,x1,z1,w] of ROADS){if(z0===z1)mini.fillRect(mx(Math.min(x0,x1)),my(z0-w/2),Math.abs(x1-x0)*s,w*s);else mini.fillRect(mx(x0-w/2),my(Math.min(z0,z1)),w*s,Math.abs(z1-z0)*s)}
 mini.fillStyle="#d8ccb0";for(const c of cols){if(c.top<2.5)continue;mini.fillRect(mx(c.x0),my(c.z0),(c.x1-c.x0)*s,(c.z1-c.z0)*s)}
 for(const o of INT){if(o.done||o.k!=="crate")continue;mini.fillStyle="#ffc14e";mini.beginPath();mini.arc(mx(o.x),my(o.z),5,0,7);mini.fill()}
 const st=CASE.steps[G.si];for(const k in PLC){const p=PLC[k],on=st&&st.place===k;if(k==="boss"&&!G.boss)continue;mini.fillStyle="#"+PCOLR[k].toString(16).padStart(6,"0");mini.beginPath();mini.arc(mx(p[0]),my(p[1]),on?12:6,0,7);mini.fill();if(on){mini.strokeStyle="#fff";mini.lineWidth=3;mini.stroke()}}
 mini.save();mini.translate(mx(pos.x),my(pos.z));mini.rotate(-yaw);mini.fillStyle="#fff";mini.beginPath();mini.moveTo(0,-13);mini.lineTo(9,10);mini.lineTo(0,5);mini.lineTo(-9,10);mini.closePath();mini.fill();mini.restore();
 const hd=((-yaw*180/Math.PI)%360+360)%360;comp.clearRect(0,0,360,30);comp.fillStyle="#0008";comp.fillRect(0,0,360,30);comp.font="600 18px Teko, sans-serif";comp.textAlign="center";
 const N={0:"N",45:"NE",90:"E",135:"SE",180:"S",225:"SW",270:"W",315:"NW"};
 for(let a=Math.floor((hd-60)/15)*15;a<=hd+60;a+=15){const x=180+(a-hd)*3,aa=((a%360)+360)%360;if(N[aa]!=null){comp.fillStyle=aa===0?"#ff5a1f":"#fff";comp.fillText(N[aa],x,21)}else{comp.fillStyle="#fff9";comp.fillRect(x-1,16,2,10)}}
 if(st&&st.place&&G.mode==="ground"){const p=PLC[st.place],b=((Math.atan2(p[0]-pos.x,-(p[1]-pos.z))*180/Math.PI)+360)%360;let rel=((b-hd+540)%360)-180;const x=180+Math.max(-58,Math.min(58,rel))*3;comp.fillStyle="#"+PCOLR[st.place].toString(16).padStart(6,"0");comp.beginPath();comp.moveTo(x,4);comp.lineTo(x+7,14);comp.lineTo(x-7,14);comp.fill()}
 comp.fillStyle="#e3cc94";comp.fillRect(179,0,2,8);
 if(G.tmr){const t=Math.max(0,Math.ceil(G.tmr.left));$("tmr").textContent=`${G.tmr.label} ${Math.floor(t/60)}:${String(t%60).padStart(2,"0")}`;$("tmr").classList.remove("hide")}}
/* ---------------- loop ---------------- */
let last=performance.now(),ang=0,objT=0,lampT=0;
/* living world: fan, rocking chair, fires, siren lights, markers, the speaker's head nods with the voice */
function fx(t,dt){JEEPS.forEach((j,i)=>{if(j.army)return;const a=Math.sin(t*9+i)>0;j.gr.material.opacity=a?.95:.05;j.gb.material.opacity=a?.05:.95});
 if(FAN)FAN.rotation.y+=dt*9;
 if(FLAG){const a=FLAG.geometry.attributes.position,p0=FLAG.userData.p0;for(let i=0;i<a.count;i++){const x=p0[i*3]+1.05;a.setZ(i,Math.sin(x*2.6-t*5)*.13*x)}a.needsUpdate=true}
 if(BOOM){const u=BOOM.userData.up?1.35:0;BOOM.rotation.z+=(u-BOOM.rotation.z)*Math.min(1,dt*2.5)}if(ROCK)ROCK.rotation.x=Math.sin(t*1.5)*.05;
 (Array.isArray(FIRE)?FIRE:[FIRE]).forEach((f,i)=>{if(f){const k=.75+Math.sin(t*17+i)*.12+Math.sin(t*7.3+i*2)*.1;f.scale.set(1.8*k,2.2*k,1);f.material.opacity=.55+k*.25}});
 for(const k in PB){const g=PB[k];if(!g.visible)continue;const u=g.userData,s=1+((t*.8)%1)*.6;u.ring.scale.set(s,s,s);u.ring.material.opacity=.9*(1-((t*.8)%1));u.ar.position.y=3.2+Math.sin(t*3)*.25;u.ar.rotation.y=t*2}
 if(SHUT&&HQ.userData.open&&SHUT.scale.y>.06)SHUT.scale.y=Math.max(.06,SHUT.scale.y-dt*.45);
 const sp=CJ.voice.speaking();const all=[PL,G&&G.boss,...Object.values(NPCS),...folk,...(HQ&&HQ.visible?SCAM:[])];
 for(const c of all)if(c){c.talk=sp&&talker===c;c.tick&&tickChar(c,dt)}}
function tickChar(c,dt){if(c.nod&&c.head){c.head.rotateX(-c.nod);c.nod=0}c.tick(dt);if(c.talk&&c.head){c.nod=Math.sin(performance.now()/1000*9)*.08;c.head.rotateX(c.nod)}}
function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-last)/1000);last=now;fx(now/1000,dt);
 if(mode!=="game"||!G){ang+=dt*.04;cam.position.set(Math.cos(ang)*92-10,34,Math.sin(ang)*92-10);if(cam.fov!==55){cam.fov=55;cam.updateProjectionMatrix()}cam.lookAt(-10,2,-10);sunAt(_tg.set(-10,0,-10))}
 else{if(CINE)cineCam(dt);else if(G.cq.length&&!G.phone&&!G.dlg&&!G.paused&&G.mode!=="win"){const [s,d,si]=G.cq.shift();if(si==null||si===G.si)cine(s,d)}
  if(!frozen())update(dt);if(G.tmr&&G.mode!=="win"&&!G.pm){G.tmr.left-=dt;if(G.tmr.left<=0){const f=G.tmr.onEnd;G.tmr=null;$("tmr").classList.add("hide");f&&f()}}
  if(PL&&PL.phone)PL.phone.visible=!!G.phone;
  if(msgT>0){msgT-=dt;if(msgT<=0)$("msg").style.opacity=0}objT-=dt;if(objT<=0){objT=.5;objDraw()}if(!CINE)camUpdate();hud()}
 lampT-=dt;if(lampT<=0){lampT=.5;lampPool(cam.position)}
 R.render(scene,cam);if(G&&G.snapAt&&performance.now()>=G.snapAt){G.snapAt=0;snap()}}
/* a vertical frame of the scene for the case reel, taken a moment after each chapter starts */
const SNC=document.createElement("canvas");SNC.width=270;SNC.height=480;
function snap(){try{const w=cv.width,h=cv.height,sw=Math.min(w,h*9/16),x=(w-sw)/2,g=SNC.getContext("2d");g.drawImage(cv,x,0,sw,h,0,0,270,480);
 const st=CASE.steps[G.si];G.snaps.push({u:SNC.toDataURL("image/jpeg",.72),t:st?chOf(st)[0]:""});if(G.snaps.length>16)G.snaps.splice(1,1)}catch(e){}}
CJ._dbg={R,scene,get G(){return G},pos,NPCS,PHN,cam,setTime,cine,get CINE(){return CINE},endCine,get PL(){return PL},get yaw(){return yaw},set yaw(v){yaw=v},set pitch(v){pitch=v},spawnBoss:()=>spawnBoss(),get folk(){return folk},forceShield:id=>shieldAfter(id)};/*DBG*/
const boot=()=>{drawLobby();requestAnimationFrame(loop);
 loadAll().then(()=>{try{buildWorld();mkPlayer()}catch(e){console.error(e)}LD.ok=true;drawLobby();setTimeout(()=>{lsky("dusk");lsky("night")},400)})};
const fontsReady=Promise.race([Promise.all([document.fonts.load("600 60px Teko","कट"),document.fonts.load("700 16px Hind","क")]),new Promise(r=>setTimeout(r,2500))]).catch(()=>{});
window.claude?.hot?.snapshot?.(()=>({P}));
const start=d=>{if(d&&d.P&&Array.isArray(d.P.cleared))P=d.P;fontsReady.then(boot)};
window.claude?.hot?.ready?window.claude.hot.ready(start):start(window.claude?.hot?.data??{});
})();
