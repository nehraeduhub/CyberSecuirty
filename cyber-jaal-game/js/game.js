/* Cyber Jaal — 3D island world, story-step machine, HUD, lobby. Uses CJ.makePhone and CJ.cases[n]. */
(function(){
const CJ=window.CJ,{STAGES,PART,PCOL,PNAME,PLAYABLE,RANKS}=window.CJ_DATA;
const T=window.THREE,$=id=>document.getElementById(id),esc=CJ.esc;
const coarse=matchMedia("(pointer:coarse)").matches;
let P={cleared:[],best:{},xp:0};
try{const s=JSON.parse(localStorage.getItem("cj101")||"null");if(s&&Array.isArray(s.cleared))P=Object.assign(P,s)}catch(e){}
const save=()=>{try{localStorage.setItem("cj101",JSON.stringify(P))}catch(e){}};
const rankOf=x=>RANKS.filter(r=>x>=r[0]).pop()[1];
let sel=1,mode="lobby",G=null,CASE=null,MID=0;
if(!T){$("selInfo").innerHTML="<b style='color:#ff5a1f'>3D इंजन लोड नहीं हुआ। इंटरनेट जाँचकर पेज फिर से खोलें।</b>";return}

/* ---------------- renderer & world ---------------- */
const cv=$("c"),R=new T.WebGLRenderer({canvas:cv,antialias:!coarse});
R.setPixelRatio(Math.min(devicePixelRatio,coarse?1.25:1.75));R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
const scene=new T.Scene(),SKY=0xa7cde0;scene.background=new T.Color(SKY);scene.fog=new T.Fog(SKY,90,360);
const cam=new T.PerspectiveCamera(70,1,.1,1500);
scene.add(new T.HemisphereLight(0xe4f2ff,0x5d6b3a,.78));
const sun=new T.DirectionalLight(0xfff0d0,.85);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);
Object.assign(sun.shadow.camera,{left:-50,right:50,top:50,bottom:-50,near:1,far:300});scene.add(sun,sun.target);
function resize(){R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()}
addEventListener("resize",resize);resize();

const ISL=195,PLC={police:[-50,70],cell:[85,45],boss:[40,-85],home:[-70,-40],neighbor:[-108,-72]};
const PCOLR={police:0xffd166,cell:0x62d3ea,boss:0xff3b1f,home:0xff7ab6,neighbor:0x9be15d};
const CRATES=[[-120,10],[-10,-120],[120,-30],[20,130],[-30,-40],[125,95]];
const FLAT=Object.values(PLC).map(s=>[s[0],s[1],16]);
function H(x,z){const d=Math.hypot(x,z);let h=1.3*Math.sin(x*.031)*Math.cos(z*.027)+.8*Math.sin((x+z)*.052)+.4*Math.cos(x*.11-z*.07)+2.7;
 for(const f of FLAT){const q=Math.hypot(x-f[0],z-f[1]);if(q<f[2]+10){const k=Math.max(0,(q-f[2])/10);h=h*k+2.7*(1-k)}}
 if(d>ISL-30)h-=(d-(ISL-30))*.2;return h}
let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
const MC={},mat=c=>MC[c]||(MC[c]=new T.MeshLambertMaterial({color:c}));
const cols=[],solids=[],treeCols=[];
{const g=new T.PlaneGeometry(460,460,150,150);g.rotateX(-Math.PI/2);const p=g.attributes.position,cl=[],c=new T.Color();
 for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),h=H(x,z);p.setY(i,h);const n=Math.sin(x*.3)*Math.cos(z*.27)*.5+.5;
  if(h<1.1)c.setHex(0xd9c690);else if(FLAT.some(f=>Math.hypot(x-f[0],z-f[1])<f[2]))c.setHex(0xa8916a);else c.setRGB(.36+n*.12,.52+n*.1,.22+n*.04);cl.push(c.r,c.g,c.b)}
 g.setAttribute("color",new T.Float32BufferAttribute(cl,3));g.computeVertexNormals();
 const m=new T.Mesh(g,new T.MeshLambertMaterial({vertexColors:true}));m.receiveShadow=true;scene.add(m);solids.push(m);
 const w=new T.Mesh(new T.PlaneGeometry(3000,3000),new T.MeshPhongMaterial({color:0x2f8aa0,shininess:90,transparent:true,opacity:.93}));w.rotation.x=-Math.PI/2;w.position.y=-1.1;scene.add(w)}
function box(w,h,d,c,x,y,z,solid=true){const m=new T.Mesh(new T.BoxGeometry(w,h,d),mat(c));m.position.set(x,y+h/2,z);m.castShadow=m.receiveShadow=true;scene.add(m);
 if(solid){cols.push({x0:x-w/2,x1:x+w/2,z0:z-d/2,z1:z+d/2,top:y+h});solids.push(m)}return m}
function label(txt,col="#fff",bg="rgba(15,12,9,.72)",sc=1){const c=document.createElement("canvas"),x=c.getContext("2d"),f="600 60px Teko, Hind, sans-serif";x.font=f;
 const w=Math.ceil(x.measureText(txt).width)+44;c.width=w;c.height=88;x.font=f;x.fillStyle=bg;x.fillRect(0,0,w,88);x.fillStyle=col;x.textBaseline="middle";x.fillText(txt,22,50);
 const t=new T.CanvasTexture(c);t.minFilter=T.LinearFilter;const s=new T.Sprite(new T.SpriteMaterial({map:t,transparent:true}));s.scale.set(w/88*1.6*sc,1.6*sc,1);return s}
function beacon(x,z,col,h=70){const m=new T.Mesh(new T.CylinderGeometry(1,1,h,12,1,true),new T.MeshBasicMaterial({color:col,transparent:true,opacity:.3,depthWrite:false,side:T.DoubleSide}));m.position.set(x,H(x,z)+h/2,z);scene.add(m);return m}
function house(x,z,w,d,h,wall,roof,sign,signCol){const y=H(x,z);box(w+1.2,.3,d+1.2,0x8d8170,x,y-.25,z,false);box(w,h,d,wall,x,y,z);
 const r=new T.Mesh(new T.ConeGeometry(Math.SQRT1_2,1,4),mat(roof));r.rotation.y=Math.PI/4;r.scale.set(w*1.12,h*.55,d*1.12);r.position.set(x,y+h+h*.275,z);r.castShadow=true;scene.add(r);
 box(1.5,2.5,.15,0x4a3524,x,y,z+d/2+.06,false);[-1,1].forEach(i=>box(1.3,1,.12,0x9fd3e6,x+i*w*.3,y+h*.45,z+d/2+.06,false));
 if(sign){const s=label(sign,signCol||"#fff","rgba(15,12,9,.8)",1.4);s.position.set(x,y+h*1.75+1.4,z);scene.add(s)}return y}
/* characters */
function person(o){const g=new T.Group(),parts=[];
 const add=(geo,c,x,y,z,par=g)=>{const m=new T.Mesh(geo,mat(c));m.position.set(x,y,z);m.castShadow=true;par.add(m);parts.push(m);return m};
 const legs=[-.19,.19].map(x=>{const l=new T.Group();l.position.set(x,.95,0);add(new T.BoxGeometry(.28,.8,.3),o.pants,0,-.4,0,l);add(new T.BoxGeometry(.3,.18,.4),0x2a2118,0,-.86,-.04,l);g.add(l);return l});
 add(new T.BoxGeometry(.68,.8,.38),o.body,0,1.35,0);
 const head=add(new T.SphereGeometry(.24,14,10),o.head,0,1.98,0);head.userData.head=1;
 if(o.hair)add(new T.SphereGeometry(.26,14,8,0,Math.PI*2,0,Math.PI/2),o.hair,0,2.02,.02);
 const vest=add(new T.BoxGeometry(.74,.56,.46),0x3e4a2c,0,1.38,0);vest.visible=!!o.vest;
 const helm=add(new T.SphereGeometry(.28,14,8,0,Math.PI*2,0,Math.PI/2),0x4d5a33,0,2.02,0);helm.visible=!!o.helm;
 if(o.npc){add(new T.BoxGeometry(.2,.7,.22),o.body,.45,1.35,0);add(new T.BoxGeometry(.2,.7,.22),o.body,-.45,1.35,0)}
 else{const aR=add(new T.BoxGeometry(.2,.62,.22),o.body,.38,1.42,-.25);aR.rotation.x=-1.25;const aL=add(new T.BoxGeometry(.2,.62,.22),o.body,-.22,1.42,-.34);aL.rotation.set(-1.35,0,.55);
  add(new T.BoxGeometry(.12,.17,.95),0x1d1d1d,.2,1.5,-.62);add(new T.BoxGeometry(.1,.25,.12),0x1d1d1d,.2,1.33,-.5)}
 if(o.pack)add(new T.BoxGeometry(.5,.56,.24),o.pack,0,1.4,.3);
 if(o.visor)add(new T.BoxGeometry(.32,.08,.06),0xff2a00,0,2.02,-.22).material=new T.MeshBasicMaterial({color:0xff2a00});
 if(o.cap){add(new T.CylinderGeometry(.27,.27,.12,14),o.cap,0,2.2,0);add(new T.BoxGeometry(.3,.04,.2),0x111111,0,2.16,-.22)}
 if(o.phone)add(new T.BoxGeometry(.1,.2,.03),0x111111,-.36,1.55,-.62).material=new T.MeshBasicMaterial({color:0x66ffcc});
 const muzzle=new T.Object3D();muzzle.position.set(.2,1.5,-1.12);g.add(muzzle);return {g,legs,vest,helm,parts,muzzle}}
const LOOKS={police:{body:0xb49a6a,pants:0x8a7550,head:0xc68e5d,cap:0x8a7550},police2:{body:0x334155,pants:0x1f2937,head:0xb9825a,hair:0x111111},girl:{body:0xdb2777,pants:0x1f2937,head:0xd39b6f,hair:0x1b1310},old:{body:0xe5e7eb,pants:0xcbd5e1,head:0xb9825a,hair:0xbdbdbd}};
const INT=[],NPCS={},PB={};
function buildWorld(){
 house(PLC.police[0],PLC.police[1],14,10,6,0xece6d6,0x2f4f8f,"पुलिस चौकी","#ffd166");
 house(PLC.cell[0],PLC.cell[1],12,10,6.5,0xd5d9de,0x4b5563,"साइबर सेल 1930","#62d3ea");
 house(PLC.boss[0],PLC.boss[1]-6,16,9,5,0x6b6157,0x3a302a,"ठगों का कॉल सेंटर","#ff8a5c");
 house(PLC.home[0],PLC.home[1],11,9,5,0xf1e3c8,0x9b3d2e,"आपका घर","#ff9ccc");
 house(PLC.neighbor[0],PLC.neighbor[1],10,8,4.6,0xe3d7b8,0x55603d,"शर्मा जी का घर","#b8f07a");
 {const x=-20,z=-75,y=H(x,z);for(const [a,b] of [[-1,-1],[1,-1],[-1,1],[1,1]]){const l=new T.Mesh(new T.CylinderGeometry(.15,.25,26,6),mat(0x9a9a9a));l.position.set(x+a*1.6,y+13,z+b*1.6);l.rotation.set(b*.06,0,-a*.06);l.castShadow=true;scene.add(l)}
  for(let k=1;k<6;k++)box(3.6-k*.35,.18,3.6-k*.35,0x8a8a8a,x,y+k*4.6,z,false);box(1,1,1,0xff3b1f,x,y+26,z,false);cols.push({x0:x-2,x1:x+2,z0:z-2,z1:z+2,top:30})}
 for(const k in PLC){if(k==="boss")continue;const p=PLC[k],d=k==="police"?10:k==="cell"?10:k==="home"?9:8;PB[k]=beacon(p[0],p[1]+d/2+3,PCOLR[k],90);PB[k].visible=false}
 PB.boss=beacon(PLC.boss[0],PLC.boss[1],PCOLR.boss,120);PB.boss.visible=false;
 CRATES.forEach((c,i)=>{const y=H(c[0],c[1]);const b=box(1.6,1.1,1.1,0x6b5430,c[0],y,c[1],false),st=box(1.65,.22,1.15,0xff9f1c,c[0],y+.45,c[1],false);
  const bc=beacon(c[0],c[1],0xffc14e,30);INT.push({k:"crate",i,x:c[0],z:c[1],r:3.6,t:"सप्लाई क्रेट खोलें (बोनस गियर)",act:()=>crateModal(i),meshes:[b,st],beacon:bc})});
 const pal=[0xd9c7a3,0xc9b28a,0xe0d6c0,0xbfa98a],rp=[0x8b3a2b,0x6b4a2b,0x55603d,0x7a4b3a];let n=0,tries=0;
 while(n<14&&tries<600){tries++;const a=rnd()*6.283,d=25+rnd()*130,x=Math.cos(a)*d,z=Math.sin(a)*d;
  if(Object.values(PLC).some(s=>Math.hypot(x-s[0],z-s[1])<28)||CRATES.some(s=>Math.hypot(x-s[0],z-s[1])<12)||cols.some(c=>x>c.x0-14&&x<c.x1+14&&z>c.z0-14&&z<c.z1+14))continue;
  house(x,z,7+rnd()*5,6+rnd()*4,3.5+rnd()*2.5,pal[n%4],rp[n%4]);n++}
 const tr=new T.InstancedMesh(new T.CylinderGeometry(.22,.34,2.4,6),mat(0x5b4026),300),lf=new T.InstancedMesh(new T.ConeGeometry(1.9,5,7),mat(0x3f6b2e),300),M=new T.Object3D();
 tr.castShadow=lf.castShadow=true;let t=0;tries=0;
 while(t<300&&tries<3000){tries++;const a=rnd()*6.283,d=10+rnd()*170,x=Math.cos(a)*d,z=Math.sin(a)*d;
  if(H(x,z)<1.3||Object.values(PLC).some(s=>Math.hypot(x-s[0],z-s[1])<22)||CRATES.some(s=>Math.hypot(x-s[0],z-s[1])<5)||cols.some(c=>x>c.x0-3&&x<c.x1+3&&z>c.z0-3&&z<c.z1+3))continue;
  const s=.8+rnd()*.7,y=H(x,z);M.position.set(x,y+1.2*s,z);M.scale.set(s,s,s);M.rotation.y=rnd()*6;M.updateMatrix();tr.setMatrixAt(t,M.matrix);
  M.position.y=y+(2.4+2.2)*s;M.updateMatrix();lf.setMatrixAt(t,M.matrix);treeCols.push([x,z,.5*s]);t++}
 tr.count=lf.count=t;scene.add(tr,lf);
 const rk=new T.InstancedMesh(new T.DodecahedronGeometry(1),mat(0x8b8b83),40);for(let i=0;i<40;i++){const a=rnd()*6.283,d=20+rnd()*160,x=Math.cos(a)*d,z=Math.sin(a)*d,s=.5+rnd()*1.3;M.position.set(x,H(x,z),z);M.scale.set(s,s*.7,s);M.updateMatrix();rk.setMatrixAt(i,M.matrix)}
 rk.castShadow=true;scene.add(rk)}
function placeNPCs(){for(const k in NPCS){scene.remove(NPCS[k].g)}for(const k in NPCS)delete NPCS[k];for(let i=INT.length-1;i>=0;i--)if(INT[i].k==="npc")INT.splice(i,1);
 for(const n of CASE.npcs){const p=PLC[n.place],d=n.place==="police"||n.place==="cell"?10:n.place==="home"?9:8,x=p[0]+2.2,z=p[1]+d/2+2.2;
  const m=person(Object.assign({npc:1},LOOKS[n.look]));m.g.position.set(x,H(x,z),z);m.g.rotation.y=Math.PI;const lb=label(n.name,"#fff","rgba(15,12,9,.72)",.5);lb.position.y=2.7;m.g.add(lb);scene.add(m.g);
  NPCS[n.id]=Object.assign(m,{x,z});INT.push({k:"npc",id:n.id,x,z,r:3.8,t:"बात करें: "+n.name,act:()=>CASE.talk(n.id,W)})}}
const PL=person({body:0x6b6f3a,pants:0x4a4a32,head:0xc68e5d,pack:0x5b4a2e});scene.add(PL.g);
const chute=new T.Group();{const c=new T.Mesh(new T.SphereGeometry(3.4,16,8,0,Math.PI*2,0,Math.PI/2.4),new T.MeshLambertMaterial({color:0xff7a2a,side:T.DoubleSide}));c.position.y=5.2;c.scale.y=.55;chute.add(c);
 for(const [a,b] of [[-1,-1],[1,-1],[-1,1],[1,1]]){const l=new T.Mesh(new T.CylinderGeometry(.02,.02,4.2),mat(0xffffff));l.position.set(a*1.2,3.3,b*1.2);l.rotation.set(-b*.5,0,a*.5);chute.add(l)}}
PL.g.add(chute);
const plane=new T.Group();{const f=new T.Mesh(new T.CylinderGeometry(1.8,1.2,22,12),mat(0xe6e6e2));f.rotation.x=Math.PI/2;plane.add(f);
 const w=new T.Mesh(new T.BoxGeometry(28,.4,4),mat(0xcfd3d6));plane.add(w);const t=new T.Mesh(new T.BoxGeometry(9,.3,2.4),mat(0xcfd3d6));t.position.z=9.5;plane.add(t);
 const fin=new T.Mesh(new T.BoxGeometry(.3,4,3),mat(0xff5a1f));fin.position.set(0,2,9.5);plane.add(fin);[-7,7].forEach(x=>{const e=new T.Mesh(new T.CylinderGeometry(.8,.8,3,10),mat(0x555a60));e.rotation.x=Math.PI/2;e.position.set(x,-.6,-1);plane.add(e)})}
plane.visible=false;scene.add(plane);
const zoneM=new T.Mesh(new T.CylinderGeometry(1,1,160,64,1,true),new T.MeshBasicMaterial({color:0x2b7bff,transparent:true,opacity:.18,side:T.DoubleSide,depthWrite:false}));zoneM.position.y=60;zoneM.visible=false;scene.add(zoneM);

/* ---------------- phone + story machine ---------------- */
const PHN=CJ.makePhone($("phone"),{emit:(t,d)=>ev(t,d),
 onOpen:b=>{if(!G)return;G.phone=b;firing=false;for(const k in K)K[k]=false;$("phone").classList.toggle("hide",!b);
  if(b){try{document.exitPointerLock&&document.exitPointerLock()}catch(e){}$("prompt").classList.add("hide")}else if(!coarse&&lockOK&&!G.dlg&&G.mode==="ground")tryLock()},
 onBadge:n=>{const b=$("phBadge");b.textContent=n;b.classList.toggle("hide",!n)},
 onNotify:(t,x)=>{if(G&&!G.phone)feed(`<b>${t}</b>: ${esc(String(x).slice(0,60))}`)}});
CJ.emit=(t,d)=>ev(t,d);
const W={phone:PHN,
 after:(ms,fn)=>{const id=MID;setTimeout(()=>{if(G&&MID===id&&G.mode!=="dead"&&G.mode!=="win")fn()},ms*(CJ.speed||1))},
 dialog,dialogClose,mistake,good,spawnBoss:()=>spawnBoss(),msg,feed,
 step:()=>G&&CASE.steps[G.si]?CASE.steps[G.si].id:"",
 timer:(label,secs,onEnd)=>{G.tmr={label,left:secs,onEnd}},stopTimer:()=>{G.tmr=null;$("tmr").classList.add("hide")}};
function ev(t,d={}){if(!G||G.mode==="dead"||G.mode==="win")return;G.hist.push({t,d});try{CASE.any&&CASE.any(t,d,W)}catch(e){console.error(e)}
 const st=CASE.steps[G.si];if(st&&st.on&&st.on(t,d,W))advance();else objDraw()}
function advance(){const st=CASE.steps[G.si];G.si++;G.xp+=100;if(st.done)st.done(W);if(st.id!=="land")feed(`चरण पूरा: <b>${esc(st.obj)}</b>`);enterStep()}
function enterStep(){const st=CASE.steps[G.si];for(const k in PB)PB[k].visible=false;
 if(!st){win();return}if(st.place&&PB[st.place])PB[st.place].visible=true;objDraw();
 if(G.si>1){if(G.phone)PHN.toast("<b>अगला काम:</b> "+st.obj,4200);else msg("अगला काम",st.obj)}
 if(st.enter)st.enter(W);const si=G.si,id=MID;
 setTimeout(()=>{if(!G||MID!==id||G.si!==si)return;if(st.on&&(st.on("step:enter",{},W)||G.hist.some(h=>st.on(h.t,h.d,W))))advance()},400)}
function objDraw(){if(!G)return;const st=CASE.steps[G.si];if(!st)return;const n=CASE.steps.length;
 $("objL").innerHTML=`<div class="stp">चरण ${G.si+1}/${n}</div><div class="cur">${esc(st.obj)}</div>${st.progress?`<div class="prg">${st.progress(W)}</div>`:""}<div class="bon">बोनस: क्रेट ${G.crates}/6 · ठग पकड़े ${G.kills}</div>`}
function mistake(k,title,fix,dmg=5){if(!G||G.mist[k])return;G.mist[k]={title,fix};feed(`गलती: <b>${esc(title)}</b>`);
 if(G.phone)PHN.toast(`<b style="color:#fca5a5">गलती: ${title}</b><br>${fix}`,6500);else msg("गलती: "+title,fix);if(dmg)hurt(dmg,false)}
function good(text,xp=20){if(!G)return;G.xp+=xp;G.goods++;if(G.phone)PHN.toast(`<b style="color:#86efac">सही! +${xp} XP</b><br>${text}`,4500);else msg("सही फैसला!",text)}
/* NPC dialog */
function dialog(name,text,opts){if(!G)return;G.dlg=true;firing=false;for(const k in K)K[k]=false;try{document.exitPointerLock&&document.exitPointerLock()}catch(e){}
 const o=opts||[{t:"ठीक है",fn:()=>dialogClose()}];$("dlg").innerHTML=`<b>${esc(name)}</b><p>${text}</p><div>${o.map((x,i)=>`<button data-i="${i}">${esc(x.t)}</button>`).join("")}</div>`;$("dlg").classList.remove("hide");CJ.voice.speak(text);
 $("dlg").querySelectorAll("button").forEach(b=>b.onclick=()=>o[+b.dataset.i].fn());$("dlg").querySelector("button").focus()}
function dialogClose(){$("dlg").classList.add("hide");CJ.voice.stop();if(G){G.dlg=false;if(!coarse&&lockOK&&!G.phone&&G.mode==="ground")tryLock()}}

/* ---------------- match state ---------------- */
const THUGS=[["फर्जी पुलिस","पुलिस वीडियो कॉल पर गिरफ्तारी नहीं करती"],["फर्जी CBI","CBI जाँच के लिए पैसे नहीं माँगती"],["फर्जी कूरियर","‘पार्सल में ड्रग्स’ वाली कॉल ठगी है"],["फर्जी RBI","RBI का कोई ‘सुरक्षित खाता’ नहीं होता"],["फर्जी जज","अदालत वीडियो कॉल पर सज़ा नहीं सुनाती"],["फर्जी कस्टम्स","कस्टम्स फोन पर जुर्माना नहीं वसूलता"],["फर्जी TRAI","‘आपका सिम बंद होगा’ वाली कॉल ठगी है"]];
let enemies=[],projs=[],fx=[],pickups=[];
const pos=new T.Vector3(),K={};let yaw=0,pitch=-.15,vy=0,onGround=false,firing=false,aiming=false,joy={x:0,y:0};
function clearMatch(){enemies.forEach(e=>scene.remove(e.g));projs.forEach(p=>scene.remove(p.m));fx.forEach(f=>scene.remove(f.m));pickups.forEach(p=>scene.remove(p.m));enemies=[];projs=[];fx=[];pickups=[]}
function spawnEnemy(x,z,o={}){const t=THUGS[enemies.length%THUGS.length];
 const p=person(o.boss?{body:0x26364f,pants:0x1f2a3d,head:0xb9825a,cap:0x1f2a3d,phone:1}:{body:0x2b2b2e,pants:0x3b2f2f,head:0x111111,visor:1,phone:1});
 const e={...p,x,z,hp:o.boss?420:75,boss:!!o.boss,name:o.boss?"फर्जी IPS अधिकारी":t[0],tip:o.boss?"":t[1],cd:2+Math.random()*2,home:[x,z],tx:x,tz:z,wt:0,side:1,dying:0,shield:!!o.boss,shT:0,qcd:0,guard:!!o.guard};
 if(e.boss){p.g.scale.setScalar(1.3);const sh=new T.Mesh(new T.SphereGeometry(1.9,20,14),new T.MeshBasicMaterial({color:0xff8a3c,transparent:true,opacity:.28,depthWrite:false}));sh.position.y=1.3;p.g.add(sh);e.sh=sh}
 const lb=label(e.name,e.boss?"#ffd166":"#ff8a6b","rgba(15,12,9,.72)",e.boss?.75:.55);lb.position.y=2.75;p.g.add(lb);
 p.parts.forEach(m=>{m.userData.e=e});p.g.position.set(x,H(x,z),z);scene.add(p.g);enemies.push(e);return e}
function newMatch(){clearMatch();seed=99;MID++;CASE=CJ.cases[1];CASE.reset&&CASE.reset();
 G={mode:"plane",t:0,hp:100,ammo:30,res:90,meds:1,helm:false,vest:false,scope:false,radio:false,crates:0,kills:0,shots:0,hits:0,xp:0,goods:0,hints:0,mist:{},si:0,hist:[],
  boss:null,bqi:0,bknow:{},fire:0,reload:0,paused:false,phone:false,dlg:false,chute:false,zone:null,tmr:null,start:Date.now()};
 INT.forEach(o=>{o.done=false;if(o.beacon)o.beacon.visible=true;if(o.meshes)o.meshes.forEach(m=>m.visible=true)});
 placeNPCs();PHN.setData(CASE.phoneData());$("phone").classList.add("hide");
 PL.vest.visible=PL.helm.visible=false;chute.visible=false;PL.g.visible=false;PL.g.rotation.x=0;
 const a=Math.random()*6.283;G.pa=new T.Vector3(-Math.cos(a)*260,130,-Math.sin(a)*260);G.pb=new T.Vector3(Math.cos(a)*260,130,Math.sin(a)*260);G.pt=0;
 plane.visible=true;yaw=-a+Math.PI/2;pitch=-.25;zoneM.visible=false;
 [[-10,20],[60,0],[-120,30],[110,-60],[10,120],[-60,-110]].forEach(c=>spawnEnemy(c[0]+Math.random()*6,c[1]+Math.random()*6));
 ["hud","phBtn"].forEach(i=>$(i).classList.remove("hide"));$("jump").classList.remove("hide");$("touch").classList.toggle("hide",!coarse);$("tmr").classList.add("hide");$("dlg").classList.add("hide");
 enterStep();msg("विमान से कूदें!","नीचे आपका शहर है: घर, पुलिस चौकी, साइबर सेल और पड़ोस।")}
/* HUD helpers */
let msgT=0;function msg(b,s=""){$("msg").innerHTML=`<b>${esc(b)}</b><span>${s}</span>`;$("msg").style.opacity=1;msgT=5}
function feed(h){const d=document.createElement("div");d.innerHTML=h;const f=$("feed");f.prepend(d);while(f.children.length>5)f.lastChild.remove();setTimeout(()=>d.remove(),6500)}
function hurt(d,armor=true){if(!G||G.mode==="dead"||G.mode==="win")return;if(armor)d*=1-(G.helm?.2:0)-(G.vest?.3:0);G.hp-=d;$("vig").style.opacity=.75;setTimeout(()=>$("vig").style.opacity=0,180);if(G.hp<=0){G.hp=0;die()}}
function hint(){if(!G||!CASE.steps[G.si])return;G.hints++;const h=CASE.steps[G.si].hint;if(G.phone)PHN.toast("<b>संकेत:</b> "+h,7000);else msg("संकेत",h)}
/* modals */
function modal(h){G.paused=true;firing=false;try{document.exitPointerLock&&document.exitPointerLock()}catch(e){}$("mc").innerHTML=h;$("modal").classList.remove("hide");$("resume").classList.add("hide");$("mc").scrollTop=0}
function closeModal(){$("modal").classList.add("hide");if(G&&G.mode!=="dead"&&G.mode!=="win"){G.paused=false;if(!coarse&&lockOK)tryLock()}}
function closeModal2(){$("modal").classList.add("hide")}
const GEAR=[["हेलमेट","नुकसान 20% कम","helm"],["बुलेटप्रूफ वेस्ट","नुकसान 30% कम","vest"],["स्कोप","राइट-क्लिक पर ज़्यादा ज़ूम","scope"],["रेडियो","मिनीमैप पर ठग दिखेंगे","radio"],["मेडकिट","+2 मेडकिट","med"],["फ्लेयर गन","+60 गोलियाँ, पूरी हेल्थ","flare"]];
function crateModal(i){const l=CASE.loot[i],g=GEAR[i];
 modal(`<span class="tag hot">सप्लाई क्रेट</span><h2 style="margin:10px 0 4px">${g[0]}: ${l[1]}</h2><p style="color:var(--cy);font-weight:600">गेम में फायदा: ${g[1]} · +20 गोलियाँ</p><div class="help" style="background:#0f2a30;border-color:#2f6f7c"><b>असली ज़िंदगी का बचाव:</b> ${l[2]}</div><div style="margin-top:14px"><button class="go" id="nx">गियर पहनें</button></div>`);
 $("nx").onclick=()=>{const k=g[2];G.res+=20;if(k==="helm"){G.helm=true;PL.helm.visible=true}if(k==="vest"){G.vest=true;PL.vest.visible=true}if(k==="scope")G.scope=true;if(k==="radio")G.radio=true;if(k==="med")G.meds+=2;if(k==="flare"){G.res+=60;G.hp=100}
  G.crates++;G.xp+=20;const o=INT.find(o=>o.k==="crate"&&o.i===i);o.done=true;o.beacon.visible=false;o.meshes.forEach(m=>m.visible=false);feed(`गियर मिला: <b>${g[0]}</b>`);objDraw();closeModal()};$("nx").focus()}
function spawnBoss(){if(G.boss)return;const [x,z]=PLC.boss;G.boss=spawnEnemy(x,z+4,{boss:true});spawnEnemy(x-10,z+8,{guard:1});spawnEnemy(x+10,z+6,{guard:1});
 G.zone={cx:0,cz:0,r:230,shr:{fx:0,fz:0,fr:230,tx:x,tz:z,tr:45,k:0,dur:30}};zoneM.visible=true;
 msg("फाइनल रेड!","नीला घेरा ठगों के कॉल सेंटर तक सिकुड़ रहा है। ‘फर्जी IPS’ का डर-कवच सही जवाबों से तोड़ें।")}
function bossModal(){const q=CASE.quiz[G.bqi%CASE.quiz.length],qi=G.bqi%CASE.quiz.length,b=G.boss;
 modal(`<span class="tag hot">डर-कवच तोड़ें · सवाल ${qi+1}</span><p class="q" style="font-size:22px">${q[0]}</p><div class="choices">${q[1].map((o,j)=>`<button data-j="${j}"><b>${"ABCD"[j]}</b>${o}</button>`).join("")}</div><div class="fb" id="fb"></div>`);
 $("mc").querySelectorAll(".choices button").forEach(bt=>bt.onclick=()=>{const j=+bt.dataset.j,ok=j===q[2];if(G.bknow[qi]==null)G.bknow[qi]=ok;
  $("mc").querySelectorAll(".choices button").forEach((x,k)=>{x.disabled=true;if(k===q[2])x.style.borderColor="var(--cy)"});if(!ok)bt.style.borderColor="var(--or)";
  const fb=$("fb");fb.className="fb "+(ok?"good":"bad");fb.innerHTML=`<h3>${ok?"सही! कवच टूटा":"गलत जवाब! हेल्थ −12"}</h3><p>${q[3]}</p><button class="go" id="nx">लड़ाई पर लौटें</button>`;
  if(!ok){hurt(12,false);if(G.mode==="dead")return}
  $("nx").onclick=()=>{G.bqi++;if(ok){b.shield=false;b.shT=12;b.sh.visible=false;msg("डर-कवच टूटा!","12 सेकंड में फायर करें।")}else b.qcd=3;closeModal()};$("nx").focus()})}
/* end screens */
function forceClosePhone(){try{PHN.state.call=null;PHN.close()}catch(e){}$("phone").classList.add("hide");dialogClose()}
function die(){G.mode="dead";firing=false;forceClosePhone();const m=Object.values(G.mist);
 modal(`<div class="res"><div class="big" style="color:var(--or)">जाल में फँस गए</div><h2 style="margin:8px 0">आपकी हेल्थ खत्म हो गई</h2><p>डर, जल्दबाज़ी और अकेलापन, यही ठग के हथियार हैं। असली केस में रमेश जी ने इसी जाल में ₹50 लाख गँवाए।</p>
 ${m.length?`<div class="rev"><h3>आपकी गलतियाँ और सही तरीका</h3>${m.map(x=>`<p><b>${esc(x.title)}</b><br>${x.fix}</p>`).join("")}</div>`:""}
 <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:12px"><button class="go" id="re">फिर से खेलें</button><button id="lb">लॉबी</button></div></div>`);
 $("re").onclick=()=>{closeModal2();newMatch()};$("lb").onclick=()=>{closeModal2();toLobby()}}
function win(){G.mode="win";firing=false;forceClosePhone();$("tmr").classList.add("hide");
 const m=Object.values(G.mist),qk=Object.values(G.bknow).filter(Boolean).length,mins=Math.max(1,Math.round((Date.now()-G.start)/60000));
 const medal=m.length<=1?["गोल्ड","#f2c14e"]:m.length<=4?["सिल्वर","#cfd6dc"]:["ब्रॉन्ज़","#c07a43"];
 const xp=Math.max(100,300+G.xp+G.kills*30+qk*40+Math.round(G.hp)*2-m.length*40),first=!P.cleared.includes(1);if(first)P.cleared.push(1);
 if(xp>(P.best[1]||0)){P.xp+=xp-(P.best[1]||0);P.best[1]=xp}save();
 modal(`<div class="res"><svg width="90" height="108" viewBox="0 0 110 130"><path d="M30 0h22l-8 40H22zM58 0h22l-8 40H50z" fill="#c0563a"/><circle cx="55" cy="82" r="42" fill="${medal[1]}" stroke="#000" stroke-width="3"/><circle cx="55" cy="82" r="31" fill="none" stroke="#0005" stroke-width="3"/><path d="M55 60l7 14 15 2-11 10 3 15-14-7-14 7 3-15-11-10 15-2z" fill="#0004"/></svg>
 <div class="big">केस सॉल्व्ड!</div><h2 style="margin:6px 0">${medal[0]} मेडल · आप Digital Arrest के जाल से बच निकले</h2>
 <div class="grid3"><div><b>${m.length}</b>गलतियाँ</div><div><b>${G.goods}</b>सही फैसले</div><div><b>${qk}/${CASE.quiz.length}</b>क्विज़ पहली बार में</div><div><b>${G.hints}</b>संकेत लिए</div><div><b>${mins} मि.</b>समय</div><div><b>${xp}</b>XP</div></div>
 <div class="rev"><h3>${m.length?"आपकी गलतियाँ और सही तरीका":"कोई गलती नहीं! शानदार।"}</h3>${m.map(x=>`<p><b>${esc(x.title)}</b><br>${x.fix}</p>`).join("")}</div>
 <div class="rev ok"><h3>इस केस की 6 सीख</h3><ol>${CASE.recap.map(r=>`<li>${r}</li>`).join("")}</ol></div>
 <div class="help"><b>असली ज़िंदगी:</b> पैसा गया हो तो तुरंत <b>1930</b> पर कॉल करें और <a href="https://www.cybercrime.gov.in" rel="noopener">www.cybercrime.gov.in</a> पर शिकायत करें। संदिग्ध कॉल/मैसेज की रिपोर्ट <a href="https://sancharsaathi.gov.in" rel="noopener">sancharsaathi.gov.in</a> (चक्षु) पर करें।</div>
 <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:16px"><button class="go" id="nxS">अगला स्टेज: Honey Trap</button><button id="re">फिर से खेलें</button><button id="lb">लॉबी</button></div>
 ${first?`<p style="color:var(--cy)">स्टेज 2 अनलॉक हो गया है (अगले अपडेट में खेलने योग्य)।</p>`:""}</div>`);
 $("re").onclick=()=>{closeModal2();newMatch()};$("lb").onclick=()=>{closeModal2();toLobby()};$("nxS").onclick=()=>{closeModal2();sel=2;toLobby()}}
function toLobby(){mode="lobby";MID++;if(G)G.paused=true;clearMatch();G=null;plane.visible=false;PL.g.visible=false;zoneM.visible=false;for(const k in PB)PB[k].visible=false;
 ["hud","touch","resume","phBtn","phone","dlg","tmr"].forEach(i=>$(i).classList.add("hide"));$("lobby").classList.remove("hide");drawLobby()}
/* lobby */
function drawLobby(){$("pXP").textContent=P.xp;$("pRank").textContent=rankOf(P.xp);$("pClr").textContent=P.cleared.length+"/101";
 let h="";PNAME.forEach((nm,k)=>{h+=`<div class="ph" style="color:${PCOL[k]}">${nm}</div>`;for(let n=[1,36,72][k];n<=[35,71,101][k];n++){const open=n===1||P.cleared.includes(n-1),d=P.cleared.includes(n),pl=open&&PLAYABLE.includes(n);
  h+=`<button class="sb ${n===sel?"on":""} ${d?"done":""} ${pl?"play":""}" data-n="${n}" aria-disabled="${!open}"><span>${n}</span>${STAGES[n-1]}<i>${d?"क्लियर":pl?"खेलें":open?"जल्द":"लॉक"}</i></button>`}});
 $("stages").innerHTML=h;const n=sel,open=n===1||P.cleared.includes(n-1);
 $("selInfo").innerHTML=n===1?`<b style="color:var(--ink)">केस 1: Digital Arrest स्कैम.</b> असली फोन जैसी कॉल, मैसेज, वीडियो कॉल, शिकायत और सेटिंग्स। 14 चरण, लगभग 15 मिनट।${P.best[1]?` बेस्ट: ${P.best[1]} XP`:""}`
  :open?`<b style="color:var(--ink)">${STAGES[n-1]}</b> अगले अपडेट में आ रहा है।`:`<b style="color:var(--ink)">${STAGES[n-1]}</b> लॉक है। पिछला स्टेज क्लियर करें।`;
 $("play").disabled=!PLAYABLE.includes(n)||!open}
$("stages").addEventListener("click",e=>{const b=e.target.closest(".sb");if(b){sel=+b.dataset.n;drawLobby()}});
$("play").onclick=()=>briefing();
function briefing(){const C=CJ.cases[1];$("lobby").classList.add("hide");mode="brief";
 $("mc").innerHTML=`<span class="tag hot">केस 1 · असली केस फाइल</span><h2 style="margin:8px 0">Digital Arrest: चार दिन की अदृश्य कैद</h2><p>${C.brief}</p><p style="font-size:13px;color:var(--dim)">${C.source}</p>
 <div class="help" style="background:#0f2a30;border-color:#2f6f7c"><b>आपका मिशन:</b> ${C.mission}</div>
 <div class="keys2"><span><kbd>P</kbd> फोन</span><span><kbd>E</kbd> बात करें / खोलें</span><span><kbd>G</kbd> संकेत</span><span><kbd>W A S D</kbd> चलना</span><span><kbd>Shift</kbd> दौड़ना</span><span>माउस: निशाना और फायर</span></div>
 ${coarse?`<p style="color:var(--sand);font-size:14px">टिप: फोन को आड़ा (landscape) करके खेलें। बाएँ अंगूठे से चलें, दाएँ से घुमाएँ।</p>`:""}
 <label class="vt"><input type="checkbox" id="vOn" ${CJ.voice.on?"checked":""}> कॉल और बातचीत की आवाज़ सुनें (हिंदी)</label>
 <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap"><button class="go" id="board">विमान में चढ़ें</button><button id="bk">वापस</button></div>`;
 $("modal").classList.remove("hide");$("board").focus();$("vOn").onchange=e=>{CJ.voice.on=e.target.checked};
 $("board").onclick=()=>{closeModal2();mode="game";newMatch()};$("bk").onclick=()=>{closeModal2();mode="lobby";$("lobby").classList.remove("hide")}}

/* ---------------- input ---------------- */
let lockOK=!coarse&&!!cv.requestPointerLock,locked=false,hinted=0;
const frozen=()=>!G||G.paused||G.phone||G.dlg||G.mode==="dead"||G.mode==="win";
const look=(dx,dy,s)=>{yaw-=dx*s;pitch=Math.max(-.75,Math.min(.85,pitch-dy*s))};
document.addEventListener("pointerlockchange",()=>{locked=document.pointerLockElement===cv;if(locked)$("resume").classList.add("hide");else if(G&&mode==="game"&&!frozen()&&lockOK){G.paused=true;$("resume").classList.remove("hide")}});
const noLock=()=>{lockOK=false;if(!hinted&&G){hinted=1;msg("माउस दबाकर घुमाएँ","इस विंडो में माउस-लॉक उपलब्ध नहीं। बायाँ बटन दबाकर खींचें: निशाना और फायर।")}};
function tryLock(){try{const p=cv.requestPointerLock();if(p&&p.catch)p.catch(noLock)}catch(e){noLock()}setTimeout(()=>{if(!locked&&lockOK)noLock()},700)}
$("resume").onclick=()=>{$("resume").classList.add("hide");if(G&&G.mode!=="dead")G.paused=false;if(lockOK)tryLock()};
cv.addEventListener("mousedown",e=>{if(coarse||mode!=="game"||frozen())return;if(!locked&&lockOK){tryLock();return}if(e.button===0)firing=true;if(e.button===2)aiming=true});
addEventListener("mouseup",e=>{if(e.button===0)firing=false;if(e.button===2)aiming=false});
cv.addEventListener("contextmenu",e=>e.preventDefault());
addEventListener("mousemove",e=>{if(mode!=="game"||frozen()||coarse)return;if(locked||(!lockOK&&e.buttons))look(e.movementX,e.movementY,aiming?.0011:.0022)});
function togglePhone(){if(!G||G.mode==="plane"||G.mode==="dead"||G.mode==="win"||G.dlg||G.paused)return;if(G.phone)PHN.close();else PHN.open()}
addEventListener("keydown",e=>{if(mode!=="game"||!G)return;const tg=e.target&&e.target.tagName;if(tg==="INPUT"||tg==="TEXTAREA"||tg==="SELECT")return;
 if(G.phone){if(e.code==="Escape"||e.code==="KeyP")PHN.close();return}if(G.dlg||G.paused)return;K[e.code]=true;
 if(e.code==="Space"){e.preventDefault();if(G.mode==="plane")jump();else if(onGround&&G.mode==="ground"){vy=8;onGround=false}}
 if(e.code==="KeyE")use();if(e.code==="KeyR")reload();if(e.code==="KeyH")heal();if(e.code==="KeyP")togglePhone();if(e.code==="KeyG")hint()});
addEventListener("keyup",e=>{K[e.code]=false});
addEventListener("blur",()=>{for(const k in K)K[k]=false;firing=false});
$("jump").onclick=()=>jump();$("phBtn").onclick=()=>togglePhone();$("hintB").onclick=()=>hint();
const tl=$("tl"),tr=$("tr"),knob=$("knob");let jt=null,lt=null;
tl.addEventListener("touchstart",e=>{const t=e.changedTouches[0];jt={id:t.identifier,x:t.clientX,y:t.clientY};knob.style.display="block";knob.style.left=t.clientX-55+"px";knob.style.top=t.clientY-55+"px";e.preventDefault()},{passive:false});
tl.addEventListener("touchmove",e=>{for(const t of e.changedTouches)if(jt&&t.identifier===jt.id){let dx=(t.clientX-jt.x)/50,dy=(t.clientY-jt.y)/50;const l=Math.hypot(dx,dy);if(l>1){dx/=l;dy/=l}joy={x:dx,y:-dy};knob.firstChild.style.transform=`translate(${dx*35}px,${dy*35}px)`}e.preventDefault()},{passive:false});
const jend=e=>{for(const t of e.changedTouches)if(jt&&t.identifier===jt.id){jt=null;joy={x:0,y:0};knob.style.display="none";knob.firstChild.style.transform=""}};tl.addEventListener("touchend",jend);tl.addEventListener("touchcancel",jend);
tr.addEventListener("touchstart",e=>{const t=e.changedTouches[0];lt={id:t.identifier,x:t.clientX,y:t.clientY};e.preventDefault()},{passive:false});
tr.addEventListener("touchmove",e=>{for(const t of e.changedTouches)if(lt&&t.identifier===lt.id){if(!frozen())look(t.clientX-lt.x,t.clientY-lt.y,aiming?.0025:.005);lt.x=t.clientX;lt.y=t.clientY}e.preventDefault()},{passive:false});
tr.addEventListener("touchend",()=>{lt=null});
const tb=(id,down,up)=>{const b=$(id);b.addEventListener("touchstart",e=>{e.preventDefault();down()},{passive:false});b.addEventListener("touchend",e=>{e.preventDefault();up&&up()},{passive:false});b.addEventListener("click",()=>{down();up&&setTimeout(up,120)})};
tb("bFire",()=>{firing=true},()=>{firing=false});tb("bJump",()=>{if(!G)return;if(G.mode==="plane")jump();else if(onGround){vy=8;onGround=false}});tb("bUse",()=>use());tb("bRel",()=>reload());tb("bMed",()=>heal());tb("bAim",()=>{aiming=!aiming});

/* ---------------- actions ---------------- */
function jump(){if(!G||G.mode!=="plane")return;G.mode="fall";pos.copy(plane.position);pos.y-=3;vy=0;pitch=-.55;PL.g.visible=true;G.chute=false;$("jump").classList.add("hide");msg("फ्री-फॉल!","W/A/S/D से दिशा बदलें। पैराशूट अपने आप खुलेगा।")}
function reload(){if(!G||G.reload>0||G.ammo>=30||G.res<=0)return;G.reload=1.5}
function heal(){if(!G||G.meds<=0||G.hp>=100)return;G.meds--;G.hp=Math.min(100,G.hp+50);feed("मेडकिट: <b>+50 हेल्थ</b>")}
function use(){if(frozen()||G.mode!=="ground")return;if(G.near)G.near.act()}
let AC=null,NB=null;function snd(f=1800,v=.22){try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();if(!NB){NB=AC.createBuffer(1,AC.sampleRate*.14,AC.sampleRate);const d=NB.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/d.length,3)}
 const s=AC.createBufferSource(),g=AC.createGain(),q=AC.createBiquadFilter();s.buffer=NB;q.type="lowpass";q.frequency.value=f;g.gain.value=v;s.connect(q).connect(g).connect(AC.destination);s.start()}catch(e){}}
const ray=new T.Raycaster(),C0=new T.Vector2(0,0),tmp=new T.Vector3(),tmp2=new T.Vector3();
function shoot(){G.fire=.12;G.ammo--;G.shots++;snd();pitch=Math.min(.85,pitch+.006);
 ray.setFromCamera(C0,cam);ray.far=260;const tg=solids.slice();enemies.forEach(e=>{if(!e.dying)tg.push(...e.parts)});
 const h=ray.intersectObjects(tg,false).find(h=>h.distance>3);const end=h?h.point:ray.ray.at(200,tmp2.clone());
 PL.muzzle.getWorldPosition(tmp);const g=new T.BufferGeometry().setFromPoints([tmp.clone(),end]);const l=new T.Line(g,new T.LineBasicMaterial({color:0xfff3a0,transparent:true}));scene.add(l);fx.push({m:l,t:.06});
 const fl=new T.Mesh(new T.SphereGeometry(.16,6,4),new T.MeshBasicMaterial({color:0xffd27a}));fl.position.copy(tmp);scene.add(fl);fx.push({m:fl,t:.05});
 if(h&&h.object.userData.e){const e=h.object.userData.e;e.alert=1;if(e.shield){msg("डर-कवच!","गोलियाँ असर नहीं कर रहीं। पास जाकर E दबाएँ और सही जवाब दें।");snd(600,.15);return}
  e.hp-=h.object.userData.head?50:25;G.hits++;$("cross").classList.add("hit");setTimeout(()=>$("cross").classList.remove("hit"),120);snd(900,.12);if(e.hp<=0)kill(e)}}
function kill(e){e.dying=.01;
 if(e.boss){feed(`<b>फर्जी IPS अधिकारी</b> गिरफ्तार`);msg("डिजिटल अरेस्ट का जाल टूटा!","ठगों का सरगना पकड़ा गया।");const id=MID;setTimeout(()=>{if(MID===id)ev("boss:dead",{})},1500);return}
 G.kills++;G.xp+=30;feed(`<b>${e.name}</b> पकड़ा · ${e.tip}`);objDraw();
 const med=Math.random()<.5,pm=new T.Mesh(new T.BoxGeometry(.6,.4,.4),mat(med?0xc0392b:0x6b8e23));pm.position.set(e.x,H(e.x,e.z)+.3,e.z);scene.add(pm);pickups.push({m:pm,x:e.x,z:e.z,ty:med?"med":"ammo"})}
function collide(p,r){for(const c of cols){if(p.y>c.top)continue;if(p.x>c.x0-r&&p.x<c.x1+r&&p.z>c.z0-r&&p.z<c.z1+r){const a=p.x-(c.x0-r),b=(c.x1+r)-p.x,d=p.z-(c.z0-r),f=(c.z1+r)-p.z,m=Math.min(a,b,d,f);if(m===a)p.x=c.x0-r;else if(m===b)p.x=c.x1+r;else if(m===d)p.z=c.z0-r;else p.z=c.z1+r}}
 for(const t of treeCols){const dx=p.x-t[0],dz=p.z-t[1],d=Math.hypot(dx,dz),m=r+t[2];if(d<m&&d>0){p.x=t[0]+dx/d*m;p.z=t[1]+dz/d*m}}
 const d=Math.hypot(p.x,p.z);if(d>ISL-14){p.x*=(ISL-14)/d;p.z*=(ISL-14)/d}}
const inBuild=(x,y,z)=>cols.some(c=>y<c.top&&x>c.x0&&x<c.x1&&z>c.z0&&z<c.z1);
/* ---------------- update ---------------- */
const fwd=new T.Vector3(),rgt=new T.Vector3();
function update(dt){G.t+=dt;fwd.set(-Math.sin(yaw),0,-Math.cos(yaw));rgt.set(Math.cos(yaw),0,-Math.sin(yaw));
 let ix=(K.KeyD?1:0)-(K.KeyA?1:0)+joy.x,iz=(K.KeyW?1:0)-(K.KeyS?1:0)+joy.y;const il=Math.hypot(ix,iz);if(il>1){ix/=il;iz/=il}
 if(G.mode==="plane"){G.pt+=dt/22;plane.position.lerpVectors(G.pa,G.pb,G.pt);plane.lookAt(G.pb);plane.rotateY(Math.PI);if(G.pt>.93)jump()}
 else if(G.mode==="fall"){if(G.pt<1){G.pt+=dt/22;plane.position.lerpVectors(G.pa,G.pb,G.pt)}else plane.visible=false;
  const gh=H(pos.x,pos.z);if(!G.chute&&pos.y-gh<75){G.chute=true;chute.visible=true;feed("पैराशूट खुला")}
  const vs=G.chute?8:40,hs=G.chute?14:24;pos.addScaledVector(fwd,iz*hs*dt).addScaledVector(rgt,ix*hs*dt);pos.y-=vs*dt;PL.g.rotation.x=G.chute?0:-1.1;
  if(pos.y<=gh){collide(pos,.5);pos.y=H(pos.x,pos.z);G.mode="ground";pitch=-.1;chute.visible=false;PL.g.rotation.x=0;plane.visible=false;msg("लैंडिंग सफल","ऊपर बाएँ अपना अगला काम देखें। फोन: P दबाएँ।");ev("world:land")}}
 else if(G.mode==="ground"){const sp=(K.ShiftLeft||K.ShiftRight||il>.97&&coarse)&&!aiming?10.5:aiming?3.5:6.5;
  pos.addScaledVector(fwd,iz*sp*dt).addScaledVector(rgt,ix*sp*dt);collide(pos,.5);
  vy-=24*dt;pos.y+=vy*dt;const gh=H(pos.x,pos.z);if(pos.y<=gh){pos.y=gh;vy=0;onGround=true}
  const mv=il>.1;PL.legs[0].rotation.x=mv?Math.sin(G.t*11)*.6:0;PL.legs[1].rotation.x=-PL.legs[0].rotation.x;
  G.fire-=dt;if(G.reload>0){G.reload-=dt;if(G.reload<=0){const n=Math.min(30-G.ammo,G.res);G.ammo+=n;G.res-=n}}
  if(firing&&G.fire<=0&&G.reload<=0){if(G.ammo>0)shoot();else{reload();if(!coarse)firing=false}}
  const Z=G.zone;if(Z){if(Z.shr){Z.shr.k+=dt/Z.shr.dur;const k=Math.min(1,Z.shr.k);Z.cx=Z.shr.fx+(Z.shr.tx-Z.shr.fx)*k;Z.cz=Z.shr.fz+(Z.shr.tz-Z.shr.fz)*k;Z.r=Z.shr.fr+(Z.shr.tr-Z.shr.fr)*k;if(k>=1)Z.shr=null}
   const out=Math.hypot(pos.x-Z.cx,pos.z-Z.cz)>Z.r;$("zoneVig").style.opacity=out?.8:0;if(out)hurt(3*dt,false);zoneM.scale.set(Z.r,1,Z.r);zoneM.position.x=Z.cx;zoneM.position.z=Z.cz}
  G.near=null;let best=1e9;for(const o of INT){if(o.done)continue;const d=Math.hypot(pos.x-o.x,pos.z-o.z);if(d<o.r&&d<best){best=d;G.near=o}}
  const B=G.boss;if(B&&!B.dying){if(B.shT>0){B.shT-=dt;if(B.shT<=0){B.shield=true;B.sh.visible=true;msg("डर-कवच वापस!","फिर से सही जवाब देकर तोड़ें।")}}B.qcd-=dt;
   if(B.shield&&B.qcd<=0&&Math.hypot(pos.x-B.x,pos.z-B.z)<24)G.near={t:"डर-कवच तोड़ें: सवाल का जवाब दें",act:bossModal}}
  const pr=$("prompt");if(G.near){pr.innerHTML=(coarse?"E बटन: ":"<kbd>E</kbd> ")+esc(G.near.t);pr.classList.remove("hide")}else pr.classList.add("hide")}
 for(const k in NPCS){const n=NPCS[k],dx=pos.x-n.x,dz=pos.z-n.z;if(Math.hypot(dx,dz)<12)n.g.rotation.y=Math.atan2(-dx,-dz)}
 for(const e of enemies){if(e.dying){e.dying+=dt;e.g.rotation.x=Math.min(1.5,e.dying*3);if(e.dying>2.5&&!e.gone){e.gone=1;scene.remove(e.g)}continue}
  const dx=pos.x-e.x,dz=pos.z-e.z,d=Math.hypot(dx,dz),act=G.mode==="ground"&&d<(e.boss?70:e.guard?50:e.alert?55:32);let mx=0,mz=0,sp=0;
  if(act){e.g.rotation.y=Math.atan2(-dx,-dz);if(d>(e.boss?12:15)){mx=dx/d;mz=dz/d;sp=e.boss?3:4}else{e.wt-=dt;if(e.wt<=0){e.side*=-1;e.wt=1+Math.random()*2}mx=-dz/d*e.side;mz=dx/d*e.side;sp=2.4}
   e.cd-=dt;if(e.cd<=0){e.cd=e.boss?.8:1.5+Math.random()*1.5;const o=new T.Vector3(e.x,H(e.x,e.z)+1.6*(e.boss?1.3:1),e.z),tgt=new T.Vector3(pos.x,pos.y+1.3,pos.z),spr=.035*d;tgt.x+=(Math.random()-.5)*spr;tgt.z+=(Math.random()-.5)*spr;tgt.y+=(Math.random()-.5)*spr*.5;
    const v=tgt.sub(o).normalize().multiplyScalar(e.boss?34:26);const m=new T.Mesh(new T.SphereGeometry(e.boss?.26:.18,8,6),new T.MeshBasicMaterial({color:e.boss?0xffb020:0xff3b1f}));m.position.copy(o);scene.add(m);projs.push({m,v,t:3,dmg:e.boss?10:5})}}
  else{const tx=e.tx-e.x,tz=e.tz-e.z,td=Math.hypot(tx,tz);if(td<1.5){const a=Math.random()*6.283,r=Math.random()*20;e.tx=e.home[0]+Math.cos(a)*r;e.tz=e.home[1]+Math.sin(a)*r}else{mx=tx/td;mz=tz/td;sp=2;e.g.rotation.y=Math.atan2(-mx,-mz)}}
  if(sp){const p={x:e.x+mx*sp*dt,z:e.z+mz*sp*dt,y:0};collide(p,.5);e.x=p.x;e.z=p.z;e.legs[0].rotation.x=Math.sin(G.t*10+e.home[0])*.55;e.legs[1].rotation.x=-e.legs[0].rotation.x}
  e.g.position.set(e.x,H(e.x,e.z),e.z)}
 for(let i=projs.length-1;i>=0;i--){const p=projs[i];p.t-=dt;p.m.position.addScaledVector(p.v,dt);const q=p.m.position;
  let rm=p.t<=0||inBuild(q.x,q.y,q.z)||q.y<H(q.x,q.z);if(!rm&&G.mode==="ground"&&Math.hypot(q.x-pos.x,q.z-pos.z)<.7&&q.y>pos.y&&q.y<pos.y+2.1){hurt(p.dmg);rm=true}
  if(rm){scene.remove(p.m);projs.splice(i,1)}}
 for(let i=fx.length-1;i>=0;i--){fx[i].t-=dt;if(fx[i].t<=0){scene.remove(fx[i].m);fx.splice(i,1)}}
 for(let i=pickups.length-1;i>=0;i--){const p=pickups[i];p.m.rotation.y+=dt*2;if(G.mode==="ground"&&Math.hypot(p.x-pos.x,p.z-pos.z)<2.2){if(p.ty==="med"){G.hp=Math.min(100,G.hp+20);feed("पट्टी: <b>+20 हेल्थ</b>")}else{G.res+=30;feed("गोलियाँ: <b>+30</b>")}scene.remove(p.m);pickups.splice(i,1)}}
 PL.g.position.copy(pos);PL.g.rotation.y=yaw}
function camUpdate(){const tgt=new T.Vector3();
 if(G&&G.mode==="plane")tgt.copy(plane.position);else tgt.set(pos.x,pos.y+1.7,pos.z);
 const dist=G&&G.mode==="plane"?30:G&&G.mode==="fall"?9:aiming?2.6:5.2,fov=aiming&&G&&G.mode==="ground"?(G.scope?30:48):70;
 if(cam.fov!==fov){cam.fov+=(fov-cam.fov)*.3;if(Math.abs(cam.fov-fov)<.5)cam.fov=fov;cam.updateProjectionMatrix()}
 if(G&&G.mode==="ground")tgt.addScaledVector(rgt,aiming?.7:.9);
 const dir=new T.Vector3(-Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch));
 let dd=dist;do{cam.position.copy(tgt).addScaledVector(dir,-dd);dd-=.4}while(dd>.8&&inBuild(cam.position.x,cam.position.y,cam.position.z));
 const gh=H(cam.position.x,cam.position.z)+.4;if(cam.position.y<gh)cam.position.y=gh;cam.lookAt(tgt.clone().addScaledVector(dir,20));
 const c=G&&G.mode==="plane"?plane.position:pos;sun.position.set(c.x+40,c.y+90,c.z+30);sun.target.position.copy(c)}
const mini=$("mini").getContext("2d"),comp=$("comp").getContext("2d");
function hud(){$("hpI").style.width=Math.max(0,G.hp)+"%";$("hpI").className=G.hp<35?"low":"";$("ammo").textContent=G.reload>0?"रीलोड":G.ammo;$("res").textContent="/ "+G.res;$("meds").textContent=G.meds;$("bMed").textContent="मेड "+G.meds;
 $("gH").classList.toggle("on",G.helm);$("gV").classList.toggle("on",G.vest);$("gS").classList.toggle("on",G.scope);$("gR").classList.toggle("on",G.radio);
 const W2=340,s=W2/420,mx=x=>(x+210)*s,my=z=>(z+210)*s;mini.clearRect(0,0,W2,W2);mini.fillStyle="#1f5f70";mini.fillRect(0,0,W2,W2);
 mini.fillStyle="#6f8f45";mini.beginPath();mini.arc(mx(0),my(0),(ISL-14)*s,0,7);mini.fill();
 const Z=G.zone;if(Z){mini.strokeStyle="#5aa9ff";mini.lineWidth=4;mini.beginPath();mini.arc(mx(Z.cx),my(Z.cz),Z.r*s,0,7);mini.stroke()}
 for(const c of cols){mini.fillStyle="#d8ccb0";mini.fillRect(mx(c.x0),my(c.z0),(c.x1-c.x0)*s,(c.z1-c.z0)*s)}
 for(const o of INT){if(o.done||o.k!=="crate")continue;mini.fillStyle="#ffc14e";mini.beginPath();mini.arc(mx(o.x),my(o.z),5,0,7);mini.fill()}
 const st=CASE.steps[G.si];for(const k in PLC){const p=PLC[k],on=st&&st.place===k;if(k==="boss"&&!G.boss)continue;mini.fillStyle="#"+PCOLR[k].toString(16).padStart(6,"0");mini.beginPath();mini.arc(mx(p[0]),my(p[1]),on?13:7,0,7);mini.fill();if(on){mini.strokeStyle="#fff";mini.lineWidth=3;mini.stroke()}}
 if(G.radio)for(const e of enemies)if(!e.dying&&!e.boss){mini.fillStyle="#ff3b1f";mini.beginPath();mini.arc(mx(e.x),my(e.z),5,0,7);mini.fill()}
 const pp=G.mode==="plane"?plane.position:pos;mini.save();mini.translate(mx(pp.x),my(pp.z));mini.rotate(-yaw);mini.fillStyle="#fff";mini.beginPath();mini.moveTo(0,-13);mini.lineTo(9,10);mini.lineTo(0,5);mini.lineTo(-9,10);mini.closePath();mini.fill();mini.restore();
 const hd=((-yaw*180/Math.PI)%360+360)%360;comp.clearRect(0,0,360,30);comp.fillStyle="#0008";comp.fillRect(0,0,360,30);comp.font="600 18px Teko, sans-serif";comp.textAlign="center";
 const N={0:"N",45:"NE",90:"E",135:"SE",180:"S",225:"SW",270:"W",315:"NW"};
 for(let a=Math.floor((hd-60)/15)*15;a<=hd+60;a+=15){const x=180+(a-hd)*3,aa=((a%360)+360)%360;if(N[aa]!=null){comp.fillStyle=aa===0?"#ff5a1f":"#fff";comp.fillText(N[aa],x,21)}else{comp.fillStyle="#fff9";comp.fillRect(x-1,16,2,10)}}
 if(st&&st.place&&G.mode==="ground"){const p=PLC[st.place],b=((Math.atan2(p[0]-pos.x,-(p[1]-pos.z))*180/Math.PI)+360)%360;let rel=((b-hd+540)%360)-180;const x=180+Math.max(-58,Math.min(58,rel))*3;comp.fillStyle="#"+PCOLR[st.place].toString(16).padStart(6,"0");comp.beginPath();comp.moveTo(x,4);comp.lineTo(x+7,14);comp.lineTo(x-7,14);comp.fill()}
 comp.fillStyle="#e3cc94";comp.fillRect(179,0,2,8);
 if(G.tmr){const t=Math.max(0,Math.ceil(G.tmr.left));$("tmr").textContent=`${G.tmr.label} ${Math.floor(t/60)}:${String(t%60).padStart(2,"0")}`;$("tmr").classList.remove("hide")}}
/* ---------------- loop ---------------- */
let last=performance.now(),ang=0,objT=0;
function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-last)/1000);last=now;
 if(mode!=="game"||!G){ang+=dt*.05;cam.position.set(Math.cos(ang)*250,120,Math.sin(ang)*250);if(cam.fov!==60){cam.fov=60;cam.updateProjectionMatrix()}cam.lookAt(0,0,0);sun.position.set(60,140,40);sun.target.position.set(0,0,0)}
 else{if(!frozen())update(dt);if(G.tmr&&G.mode!=="dead"&&G.mode!=="win"){G.tmr.left-=dt;if(G.tmr.left<=0){const f=G.tmr.onEnd;G.tmr=null;$("tmr").classList.add("hide");f&&f()}}
  if(msgT>0){msgT-=dt;if(msgT<=0)$("msg").style.opacity=0}objT-=dt;if(objT<=0){objT=.5;objDraw()}camUpdate();hud()}
 R.render(scene,cam)}
const boot=()=>{buildWorld();drawLobby();requestAnimationFrame(loop)};
const fontsReady=Promise.race([Promise.all([document.fonts.load("600 60px Teko","कट"),document.fonts.load("16px Hind","क")]),new Promise(r=>setTimeout(r,2500))]).catch(()=>{});
window.claude?.hot?.snapshot?.(()=>({P}));
const start=d=>{if(d&&d.P&&Array.isArray(d.P.cleared))P=d.P;fontsReady.then(boot)};
window.claude?.hot?.ready?window.claude.hot.ready(start):start(window.claude?.hot?.data??{});
})();
