/* ---------------- chapters: each story step is a chapter that unlocks in order ---------------- */
/* chapter titles and the light of each step come from the case (CASE.world.ch / CASE.world.tod) */
const WD=()=>(CASE&&CASE.world)||{};
const chOf=st=>(WD().ch||{})[st.id]||[st.obj,""];
function chapCard(i){const st=CASE.steps[i];if(!st)return;const [t,tz]=chOf(st),n=CASE.steps.length,c=$("chcard");
 c.innerHTML=`<small>अध्याय ${i+1} / ${n}</small><b>${esc(t)}</b><span>${esc(tz)}</span>`;c.classList.remove("on");void c.offsetWidth;c.classList.add("on");
 clearTimeout(chapCard.t);chapCard.t=setTimeout(()=>c.classList.remove("on"),2000);CJ.tone&&CJ.tone(523,.25,.05);setTimeout(()=>CJ.tone&&CJ.tone(784,.35,.05),160)}
function chapBar(){const n=CASE.steps.length;$("chap").innerHTML=CASE.steps.map((st,i)=>`<i class="${i<G.si?"ok":i===G.si?"cur":""}" title="${i<=G.si?esc(chOf(st)[0]):"???"}"></i>`).join("")+`<b>${Math.min(G.si+1,n)}/${n}</b>`}

/* ---------------- voice-over helpers ---------------- */
const VO={
 /* narrator: skipped while a phone call is talking, so it never talks over the caller */
 nar(t,force){if(force)CJ.voice.speak(t,"nar");else PHN.say(Array.isArray(t)?t:[t])},
 npc(name){const n=CASE&&CASE.npcs.find(n=>n.name===name||n.name.startsWith(name+" ")||n.name.startsWith(name));return n&&n.voice||"m"}};

/* ---------------- phone + story machine ---------------- */
const PHN=CJ.makePhone($("phone"),{emit:(t,d)=>ev(t,d),
 onOpen:b=>{if(!G)return;G.phone=b;for(const k in K)K[k]=false;drag=null;$("phone").classList.toggle("hide",!b);if(b)$("prompt").classList.add("hide")},
 onBadge:n=>{const b=$("phBadge");b.textContent=n;b.classList.toggle("hide",!n)},
 onNotify:(t,x)=>{if(!G)return;if(!G.phone)feed(`<b>${t}</b>: ${esc(String(x).slice(0,60))}`);if(!G.phone)PHN.say([t+" का नया मैसेज"])}});
CJ.emit=(t,d)=>ev(t,d);
const W={phone:PHN,
 after:(ms,fn)=>{const id=MID;setTimeout(()=>{if(G&&MID===id&&G.mode!=="win")fn()},ms*(CJ.speed||1))},
 dialog,dialogClose,mistake,good,spawnBoss:()=>spawnBoss(),msg,feed,lesson:fn=>lesson(fn),
 step:()=>G&&CASE.steps[G.si]?CASE.steps[G.si].id:"",
 timer:(label,secs,onEnd)=>{G.tmr={label,left:secs,onEnd}},stopTimer:()=>{G.tmr=null;$("tmr").classList.add("hide")},
 /* story staging: camera shots, moving and animating people */
 cine:(shots,done)=>cineQ(shots,done,G.si),shot:(k,cap,sub,o)=>placeShot(k,cap,sub,o),npcShot:(id,cap,sub,o)=>npcShot(id,cap,sub,o),
 /* apply safety settings in one go (the hint panel's quick button); the toast says where each one is on a real phone */
 applySet:(o,names)=>{const st=PHN.state.d.set;for(const k in o){st[k]=o[k];CJ.emit("set",{k,v:o[k]})}PHN.open();PHN.go({a:"set"});
  PHN.toast("सेटिंग्स लग गईं"+(names?": "+names:"")+"<br>असली फोन में हर सेटिंग का रास्ता सेटिंग्स में उसके नीचे लिखा है।",5200,true)},
 npc:id=>NPCS[id],put:(id,k,dx,dz,ry)=>putNPC(id,k,dx,dz,ry),show:(id,v)=>showNPC(id,v),
 anim:(id,a,once)=>{const n=id==="me"?PL:NPCS[id];if(n)n.play(a,.35,once)},face:(id,tid)=>{const n=NPCS[id],t=tid==="me"?{x:pos.x,z:pos.z}:NPCS[tid];if(n&&t)n.g.rotation.y=Math.atan2(t.x-n.x,t.z-n.z)},
 hq:k=>hqArt(k),plate:(k,t)=>setPlate(k,t),boom:up=>{if(BOOM)BOOM.userData.up=up?1:0},flag:k=>{G.flags=G.flags||{};return G.flags},
 get flags(){G.flags=G.flags||{};return G.flags}};
/* NPCs that appear only from (or until) a certain step */
function npcVis(){if(!G)return;for(const k in NPCS){const n=NPCS[k],d=n.def||{};if(d.from==null&&d.until==null)continue;const idx=s=>CASE.steps.findIndex(x=>x.id===s);
 const v=(d.from==null||G.si>=idx(d.from))&&(d.until==null||G.si<idx(d.until));showNPC(k,v)}}
function showNPC(id,v){const n=NPCS[id];if(!n)return;n.g.visible=v;const o=INT.find(o=>o.k==="npc"&&o.id===id);if(o)o.done=!v}
function putNPC(id,k,dx=0,dz=0,ry){const n=NPCS[id];if(!n)return;const p=typeof k==="string"?PLD[k]:k;n.x=p[0]+dx;n.z=p[1]+dz;if(n.g.parent!==scene){if(n.g.parent)n.g.parent.remove(n.g);scene.add(n.g);n.seat=0;n.lb.position.y=2.08}
 n.g.position.set(n.x,H(n.x,n.z),n.z);n.g.rotation.y=n.ry0=ry!=null?ry:p[2];showNPC(id,true);const o=INT.find(o=>o.k==="npc"&&o.id===id);if(o){o.x=n.x;o.z=n.z}}
function ev(t,d={}){if(!G||G.mode==="win")return;G.hist.push({t,d});try{CASE.any&&CASE.any(t,d,W)}catch(e){console.error(e)}
 if(t==="set")shieldCheck();
 const st=CASE.steps[G.si];if(st&&st.on&&st.on(t,d,W))advance();else objDraw()}
function advance(){const st=CASE.steps[G.si];G.si++;G.xp+=100;if(st.done)st.done(W);shieldAfter(st.id);if(st.id!=="land")feed(`चरण पूरा: <b>${esc(st.obj)}</b>`);enterStep()}
function enterStep(){const st=CASE.steps[G.si];for(const k in PB)PB[k].visible=false;chapBar();
 if(!st){win();return}if(st.place&&PB[st.place])PB[st.place].visible=true;objDraw();taxiDraw();hintRefresh();
 const tk=(WD().tod||{})[st.id];if(tk&&tk!==TODK)setTime(tk);npcVis();
 if(st.place&&st.place!=="boss"&&G.si>0){const p=PLC[st.place];if(Math.hypot(pos.x-p[0],pos.z-p[1])>30)cineQ(placeShot(st.place),null,G.si)}
 P.ch=P.ch||{};if((P.ch[CASE.id]||0)<G.si+1){P.ch[CASE.id]=G.si+1;save()}chapCard(G.si);
 if(G.si>1){if(G.phone)PHN.toast("<b>अगला काम:</b><br>"+st.obj,4200);else setTimeout(()=>{if(G&&CASE.steps[G.si]===st)msg("अगला काम",st.obj)},1500)}
 if(st.enter)st.enter(W);const si=G.si,id=MID;if(st.id!=="boss")G.snapAt=performance.now()+2600;
 setTimeout(()=>{if(!G||MID!==id||G.si!==si)return;if(st.on&&(st.on("step:enter",{},W)||G.hist.some(h=>st.on(h.t,h.d,W))))advance()},400)}
let objSi=-1;function objDraw(){if(!G)return;const st=CASE.steps[G.si];if(!st)return;const n=CASE.steps.length;if(objSi!==G.si){objSi=G.si;objPeek()}
 $("objL").innerHTML=`<div class="stp">अध्याय ${G.si+1}/${n} · ${esc(chOf(st)[0])}</div><div class="cur">${esc(st.obj)}</div>${st.progress?`<div class="prg">${st.progress(W)}</div>`:""}${shRow()}<div class="bon">सुराग कार्ड: ${G.crates}/6</div>`}
/* ---------------- shield moments: the right phone setting, right when the threat happens ----------------
   CASE.shield=[[afterStepId,[setting keys],why]] — when that chapter ends, the keys not yet set become a
   "सुरक्षा कवच" task: a phone notification, a glowing path in the phone's settings, +15 XP when done. */
const needOf=k=>(CASE.need||[]).find(n=>n[0]===k);
const shOk=(k,s)=>{const n=needOf(k);return n?!!n[2](s||PHN.state.d.set):true};
function shRow(){const N=CASE.need||[];if(!N.length||!CASE.shield)return "";const a=N.filter(n=>shOk(n[0])).length,c=G.shCur;
 return `<div class="shd">🛡️ कवच ${a}/${N.length}${c?`<span>${esc(c.why)}</span><button id="shGo">📱 रास्ता दिखाएँ</button>`:""}</div>`}
function shieldAfter(id){if(!CASE.shield)return;G.shq=G.shq||[];
 for(const [at,keys,why] of CASE.shield)if(at===id){const ks=keys.filter(k=>!shOk(k));if(ks.length)G.shq.push({ks,why})}
 if(G.shq.length&&!G.shCur)shieldNext()}
function shieldNext(){const it=G.shq&&G.shq.shift();G.shCur=it||null;if(!it){PHN.guide(null);return}
 it.ks=it.ks.filter(k=>!shOk(k));if(!it.ks.length)return shieldNext();
 PHN.guide(it.ks,shOk);const id=MID;
 /* told on the objective card (it glows), not as a phone banner, so it never hides a scammer's message */
 setTimeout(()=>{if(!G||MID!==id||G.shCur!==it)return;buzz([60,80,60]);CJ.tone&&CJ.tone(660,.12,.05);setTimeout(()=>CJ.tone&&CJ.tone(990,.18,.05),130);
  feed(`🛡️ <b>सुरक्षा कवच:</b> ${esc(it.why)}`);objDraw();objPeek();const o=$("obj");o.classList.remove("shn");void o.offsetWidth;o.classList.add("shn")},2400)}
function shieldCheck(){const it=G&&G.shCur;if(!it||!it.ks.every(k=>shOk(k)))return;G.shCur=null;
 good("🛡️ कवच मज़बूत: "+it.ks.map(k=>needOf(k)[1]).join(", "),15);shieldNext()}
$("objL").addEventListener("click",e=>{if(e.target.id!=="shGo")return;e.stopPropagation();
 if(G&&G.shCur&&!G.dlg&&!G.cine&&G.mode!=="win")PHN.guideGo();else if(G)msg("थोड़ा रुकें","यह दृश्य खत्म होने दें, फिर दोबारा दबाएँ।")});
function mistake(k,title,fix,dmg=5){if(!G||G.mist[k])return;buzz(180);G.mist[k]={title,fix};feed(`गलती: <b>${esc(title)}</b>`);
 if(G.phone)PHN.toast(`<b style="color:#fca5a5">गलती: ${title}</b><br>${fix}`,6500);else msg("गलती: "+title,fix);if(dmg)hurt(dmg)}
function good(text,xp=20){if(!G)return;G.xp+=xp;G.goods++;if(G.phone)PHN.toast(`<b style="color:#86efac">सही! +${xp} XP</b><br>${text}`,4500);else msg("सही फैसला!",text)}
/* NPC dialog: the NPC's own voice reads the line */
/* The text lights up word by word with the voice; the answer buttons appear when the speaker has finished (tap the text to skip). */
let dlgQ=false,dlgTok=0,talker=null;
const VCOL={f:"#db2777",girl:"#c026d3",old:"#65a30d",cop:"#b45309",m:"#2563eb",ivr:"#0f766e",scam:"#7f1d1d",boss:"#991b1b",me:"#1d4ed8",boy:"#0284c7",fscam:"#be185d"};
function dialog(name,text,opts,voice){if(!G)return;G.dlg=true;for(const k in K)K[k]=false;drag=null;const tok=++dlgTok,vc=voice||VO.npc(name),d=$("dlg");
 const o=opts||[{t:"आगे बढ़ें",fn:()=>dialogClose()}];
 d.innerHTML=`<div class="dh"><span class="dav" style="background:${VCOL[vc]||"#475569"}">${esc(String(name).charAt(0))}</span><b>${esc(name)}</b><span class="wave" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span></div><p class="dt">${text}</p><div class="dop">${o.map((x,i)=>`<button data-i="${i}">${esc(x.t)}</button>`).join("")}</div><small class="skip">आगे बढ़ने के लिए टैप करें</small>`;
 $("prompt").classList.add("hide");d.classList.remove("hide");d.classList.add("wait","talk");const pEl=d.querySelector(".dt");let started=false;CJ.karaoke(pEl,0);
 const reveal=()=>{if(tok!==dlgTok)return;d.classList.remove("wait","talk");pEl.classList.add("kall");const b=d.querySelector(".dop button");if(b)b.focus()};
 const spoke=CJ.voice.speak(text,vc,reveal,{queue:dlgQ,onPart:(i,s)=>{started=true;CJ.karaoke(pEl,s)}});dlgQ=false;
 setTimeout(()=>{if(!started&&tok===dlgTok)CJ.karaoke(pEl)},spoke&&CJ.voice.on?1600:0);
 if(!spoke)setTimeout(reveal,Math.min(1500,CJ.voice.est(pEl.textContent)*500));
 setTimeout(reveal,CJ.voice.est(pEl.textContent)*1000+7000);
 pEl.onclick=d.querySelector(".skip").onclick=()=>{if(!d.classList.contains("wait"))return;CJ.voice.stop();reveal()};
 d.querySelectorAll(".dop button").forEach(b=>b.onclick=()=>{if(d.classList.contains("wait"))return;const x=o[+b.dataset.i];if(opts){CJ.voice.speak(x.t,"me");dlgQ=true}x.fn();dlgQ=false})}
function dialogClose(){dlgTok++;if(!dlgQ)talker=null;$("dlg").classList.add("hide");$("dlg").classList.remove("wait","talk");if(!dlgQ)CJ.voice.stop();if(G)G.dlg=false}

