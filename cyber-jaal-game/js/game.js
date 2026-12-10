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
/* game pace: every story delay is multiplied by this (lower = faster) */
if(CJ.speed==null)CJ.speed=.65;
if(!T){$("selInfo").innerHTML="<b style='color:#ff5a1f'>3D इंजन लोड नहीं हुआ। इंटरनेट जाँचकर पेज फिर से खोलें।</b>";return}

/* ---------------- renderer & world ---------------- */
const cv=$("c"),R=new T.WebGLRenderer({canvas:cv,antialias:!coarse});
R.setPixelRatio(Math.min(devicePixelRatio,coarse?1.25:1.75));R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
/* the story starts at dusk: a warm sunset sky, glowing windows and street lamps */
const scene=new T.Scene(),SKY=0xd99a78;scene.background=new T.Color(SKY);scene.fog=new T.Fog(SKY,110,420);
const cam=new T.PerspectiveCamera(70,1,.1,1500);
{const g=new T.SphereGeometry(900,32,16),c=[],p=g.attributes.position,a=new T.Color(0x1d2559),m=new T.Color(0x7d4b8a),h=new T.Color(0xffa36b),k=new T.Color();
 for(let i=0;i<p.count;i++){const y=p.getY(i)/900;if(y>.25)k.copy(m).lerp(a,Math.min(1,(y-.25)/.5));else k.copy(h).lerp(m,Math.max(0,y)/.25);c.push(k.r,k.g,k.b)}
 g.setAttribute("color",new T.Float32BufferAttribute(c,3));const sky=new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true,side:T.BackSide,fog:false,depthWrite:false}));sky.renderOrder=-1;scene.add(sky);
}
scene.add(new T.HemisphereLight(0xa9b4ff,0x5a4630,.72));
const sun=new T.DirectionalLight(0xffb47a,.95);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);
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
 const w=new T.Mesh(new T.PlaneGeometry(3000,3000),new T.MeshPhongMaterial({color:0x35607e,specular:0xffb37a,shininess:70,transparent:true,opacity:.94}));w.rotation.x=-Math.PI/2;w.position.y=-1.1;scene.add(w)}
let BUILD=null;const add=o=>(BUILD||scene).add(o);
const GLOWM={},glowMat=c=>GLOWM[c]||(GLOWM[c]=new T.MeshBasicMaterial({color:c}));
function box(w,h,d,c,x,y,z,solid=true){const m=new T.Mesh(new T.BoxGeometry(w,h,d),typeof c==="object"?c:mat(c));m.position.set(x,y+h/2,z);m.castShadow=m.receiveShadow=true;add(m);
 if(solid){cols.push({x0:x-w/2,x1:x+w/2,z0:z-d/2,z1:z+d/2,top:y+h});solids.push(m)}return m}
function label(txt,col="#fff",bg="rgba(15,12,9,.72)",sc=1){const c=document.createElement("canvas"),x=c.getContext("2d"),f="600 60px Teko, Hind, sans-serif";x.font=f;
 const w=Math.ceil(x.measureText(txt).width)+44;c.width=w;c.height=88;x.font=f;x.fillStyle=bg;x.fillRect(0,0,w,88);x.fillStyle=col;x.textBaseline="middle";x.fillText(txt,22,50);
 const t=new T.CanvasTexture(c);t.minFilter=T.LinearFilter;const s=new T.Sprite(new T.SpriteMaterial({map:t,transparent:true}));s.scale.set(w/88*1.6*sc,1.6*sc,1);return s}
/* soft additive glow sprite: lamps, sirens, screens */
const GT=(()=>{const c=document.createElement("canvas");c.width=c.height=64;const x=c.getContext("2d"),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,"rgba(255,255,255,1)");g.addColorStop(.25,"rgba(255,255,255,.55)");g.addColorStop(1,"rgba(255,255,255,0)");x.fillStyle=g;x.fillRect(0,0,64,64);return new T.CanvasTexture(c)})();
function glow(x,y,z,col,s=3,o=.9){const sp=new T.Sprite(new T.SpriteMaterial({map:GT,color:col,transparent:true,opacity:o,blending:T.AdditiveBlending,depthWrite:false}));sp.position.set(x,y,z);sp.scale.set(s,s,1);add(sp);return sp}
{const sd=new T.Sprite(new T.SpriteMaterial({map:GT,color:0xffc27a,fog:false,depthWrite:false,transparent:true,blending:T.AdditiveBlending}));sd.scale.set(300,300,1);sd.position.set(-620,60,-560);scene.add(sd)}
function beacon(x,z,col,h=70){const m=new T.Mesh(new T.CylinderGeometry(1,1,h,12,1,true),new T.MeshBasicMaterial({color:col,transparent:true,opacity:.3,depthWrite:false,side:T.DoubleSide}));m.position.set(x,H(x,z)+h/2,z);scene.add(m);return m}
function house(x,z,w,d,h,wall,roof,sign,signCol){const y=H(x,z);box(w+1.2,.3,d+1.2,0x8d8170,x,y-.25,z,false);box(w,h,d,wall,x,y,z);
 const r=new T.Mesh(new T.ConeGeometry(Math.SQRT1_2,1,4),mat(roof));r.rotation.y=Math.PI/4;r.scale.set(w*1.12,h*.55,d*1.12);r.position.set(x,y+h+h*.275,z);r.castShadow=true;add(r);
 box(1.5,2.5,.15,0x4a3524,x,y,z+d/2+.06,false);const lit=rnd()<.8;[-1,1].forEach(i=>box(1.3,1,.12,lit?glowMat(0xffc76b):0x34405a,x+i*w*.3,y+h*.45,z+d/2+.06,false));
 if(lit)glow(x,y+h*.45,z+d/2+.6,0xffa54a,w*.9,.35);
 if(sign){const s=label(sign,signCol||"#fff","rgba(15,12,9,.8)",1.4);s.position.set(x,y+h*1.75+1.4,z);add(s)}return y}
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
 const muzzle=new T.Object3D();muzzle.position.set(.2,1.5,-1.12);g.add(muzzle);return {g,legs,vest,helm,parts,muzzle,head}}
const LOOKS={police:{body:0xb49a6a,pants:0x8a7550,head:0xc68e5d,cap:0x8a7550},police2:{body:0x334155,pants:0x1f2937,head:0xb9825a,hair:0x111111},girl:{body:0xdb2777,pants:0x1f2937,head:0xd39b6f,hair:0x1b1310},old:{body:0xe5e7eb,pants:0xcbd5e1,head:0xb9825a,hair:0xbdbdbd}};
const INT=[],NPCS={},PB={};
/* roads from the town square to every place */
const ROADS=Object.keys(PLC).map(k=>[0,0,PLC[k][0],PLC[k][1]+(k==="boss"?4:9)]);
const roadDist=(x,z)=>Math.min(...ROADS.map(([a,b,c,d])=>{const vx=c-a,vz=d-b,l=vx*vx+vz*vz,t=Math.max(0,Math.min(1,((x-a)*vx+(z-b)*vz)/l));return Math.hypot(x-a-vx*t,z-b-vz*t)}));
function road(a,b,c,d,wd=4.2){const L=Math.hypot(c-a,d-b),n=Math.ceil(L/3),ux=(c-a)/L,uz=(d-b)/L,px=-uz*wd/2,pz=ux*wd/2,v=[],ix=[];
 for(let i=0;i<=n;i++){const x=a+(c-a)*i/n,z=b+(d-b)*i/n;v.push(x+px,H(x+px,z+pz)+.07,z+pz,x-px,H(x-px,z-pz)+.07,z-pz);if(i<n){const o=i*2;ix.push(o,o+2,o+1,o+1,o+2,o+3)}}
 const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(v,3));g.setIndex(ix);g.computeVertexNormals();
 const m=new T.Mesh(g,new T.MeshLambertMaterial({color:0x4a4440,side:T.DoubleSide}));m.receiveShadow=true;scene.add(m);
 for(let t=10;t<L-6;t+=6){const x=a+ux*t,z=b+uz*t,dm=new T.Mesh(new T.PlaneGeometry(.25,2.2),glowMat(0xd8c9a0));dm.rotation.x=-Math.PI/2;dm.rotation.z=-Math.atan2(ux,uz);dm.position.set(x,H(x,z)+.12,z);scene.add(dm)}
 for(let t=14,s=1;t<L-8;t+=24,s=-s){const x=a+ux*t+px*1.4*s,z=b+uz*t+pz*1.4*s,y=H(x,z);const pole=new T.Mesh(new T.CylinderGeometry(.09,.13,5.2,6),mat(0x2a2a2e));pole.position.set(x,y+2.6,z);scene.add(pole);
  const hd=new T.Mesh(new T.SphereGeometry(.32,10,8),glowMat(0xffe0a0));hd.position.set(x,y+5.3,z);scene.add(hd);glow(x,y+5.3,z,0xffb35a,5,.8);glow(x,y+.2,z,0xff9a40,6,.25);
  cols.push({x0:x-.2,x1:x+.2,z0:z-.2,z1:z+.2,top:y+5})}}
const JEEPS=[];
function jeep(x,z,ry){const g=new T.Group(),y=H(x,z),b=(w,h,d,c,px,py,pz)=>{const m=new T.Mesh(new T.BoxGeometry(w,h,d),typeof c==="object"?c:mat(c));m.position.set(px,py,pz);m.castShadow=true;g.add(m);return m};
 b(2.2,1,4.2,0xf1f5f9,0,.9,0);b(2,1,2.2,0x1e3a8a,0,1.8,.4);b(2.24,.25,4.24,0x1d4ed8,0,1.1,0);b(1.8,.6,.1,glowMat(0x1e293b),0,1.8,-.72);
 [[-1,-1.3],[1,-1.3],[-1,1.3],[1,1.3]].forEach(([a,c])=>{const w=new T.Mesh(new T.CylinderGeometry(.45,.45,.4,12),mat(0x111111));w.rotation.z=Math.PI/2;w.position.set(a*1.1,.45,c);g.add(w)});
 const r=b(.5,.25,.4,glowMat(0xff2222),-.35,2.45,.4),bl=b(.5,.25,.4,glowMat(0x2255ff),.35,2.45,.4);b(.6,.35,.05,glowMat(0xfff3c4),-.6,.95,-2.11);b(.6,.35,.05,glowMat(0xfff3c4),.6,.95,-2.11);
 const lbl=label("पुलिस","#fff","rgba(29,78,216,.9)",.45);lbl.position.set(0,1.1,2.2);g.add(lbl);
 g.position.set(x,y,z);g.rotation.y=ry;add(g);const gr=glow(0,0,0,0xff2a2a,6,.0),gb=glow(0,0,0,0x2a5bff,6,.0);g.add(gr,gb);gr.position.set(-.35,2.6,.4);gb.position.set(.35,2.6,.4);
 cols.push({x0:x-2.3,x1:x+2.3,z0:z-2.3,z1:z+2.3,top:y+2.4});const o={g,r,bl,gr,gb};JEEPS.push(o);return o}
function board(x,z,ry,lines,col){const c=document.createElement("canvas");c.width=512;c.height=256;const k=c.getContext("2d");const gr=k.createLinearGradient(0,0,0,256);gr.addColorStop(0,"#06202a");gr.addColorStop(1,"#0b3b4a");k.fillStyle=gr;k.fillRect(0,0,512,256);
 k.strokeStyle=col;k.lineWidth=8;k.strokeRect(8,8,496,240);k.fillStyle=col;k.textAlign="center";k.textBaseline="middle";k.font="700 120px Teko, sans-serif";k.fillText(lines[0],256,104);k.font="600 40px Hind, sans-serif";k.fillStyle="#e0f7ff";k.fillText(lines[1],256,196);
 const t=new T.CanvasTexture(c);const y=H(x,z),g=new T.Group();const sc=new T.Mesh(new T.PlaneGeometry(7,3.5),new T.MeshBasicMaterial({map:t}));sc.position.y=5;g.add(sc);
 const bk=new T.Mesh(new T.BoxGeometry(7.4,3.9,.3),mat(0x1f2937));bk.position.set(0,5,-.2);g.add(bk);[-3,3].forEach(px=>{const p=new T.Mesh(new T.CylinderGeometry(.14,.14,3.3,6),mat(0x374151));p.position.set(px,1.6,-.2);g.add(p)});
 g.position.set(x,y,z);g.rotation.y=ry;add(g);const gl=glow(0,5,.6,0x37c9ff,11,.35);g.add(gl);return g}
let HQ=null,MYST=null,FF=null;
function buildWorld(){
 house(PLC.police[0],PLC.police[1],14,10,6,0xece6d6,0x2f4f8f,"पुलिस चौकी","#ffd166");
 house(PLC.cell[0],PLC.cell[1],12,10,6.5,0xd5d9de,0x4b5563,"साइबर सेल 1930","#62d3ea");
 /* the scam call center stays hidden behind a dark cloud until the final raid */
 HQ=new T.Group();scene.add(HQ);BUILD=HQ;
 house(PLC.boss[0],PLC.boss[1]-6,16,9,5,0x6b6157,0x3a302a,"ठगों का कॉल सेंटर","#ff8a5c");BUILD=null;
 house(PLC.home[0],PLC.home[1],11,9,5,0xf1e3c8,0x9b3d2e,"आपका घर","#ff9ccc");
 house(PLC.neighbor[0],PLC.neighbor[1],10,8,4.6,0xe3d7b8,0x55603d,"शर्मा जी का घर","#b8f07a");
 {const x=-20,z=-75,y=H(x,z);for(const [a,b] of [[-1,-1],[1,-1],[-1,1],[1,1]]){const l=new T.Mesh(new T.CylinderGeometry(.15,.25,26,6),mat(0x9a9a9a));l.position.set(x+a*1.6,y+13,z+b*1.6);l.rotation.set(b*.06,0,-a*.06);l.castShadow=true;scene.add(l)}
  for(let k=1;k<6;k++)box(3.6-k*.35,.18,3.6-k*.35,0x8a8a8a,x,y+k*4.6,z,false);box(1,1,1,glowMat(0xff3b1f),x,y+26,z,false);glow(x,y+26.5,z,0xff3b1f,6,.8);cols.push({x0:x-2,x1:x+2,z0:z-2,z1:z+2,top:30})}
 BUILD=HQ;{const [x,z]=PLC.boss,y=H(x,z);/* fake "CBI" set: flag colours and a seal, painted to scare people on video calls */
  box(9,4.4,.3,0x1e3a5f,x,y,z-1.2,false);box(2,4.4,.32,0xff9933,x-3.5,y,z-1.18,false);box(2,4.4,.32,0x138808,x+3.5,y,z-1.18,false);const s=label("नकली ‘CBI’ सेट","#ffd166","rgba(127,29,29,.85)",.7);s.position.set(x,y+5.2,z-1);add(s);
  [-6.5,-3.3,3.3,6.5].forEach(dx=>{box(2.6,.9,1.2,0x5b4632,x+dx,y,z+2.2,false);box(1.1,.75,.08,glowMat(0x60a5fa),x+dx,y+.95,z+1.9,false);glow(x+dx,y+1.4,z+1.6,0x3b82f6,3,.6);box(.7,.8,.7,0x1f2937,x+dx,y,z+3.3,false)});
  jeep(x-9,z+9,.6);jeep(x+9,z+10,-.5)}
 BUILD=null;HQ.visible=false;
 {const [x,z]=PLC.boss,y=H(x,z);MYST=new T.Group();scene.add(MYST);
  for(let i=0;i<9;i++){const a=i/9*6.283,r=i%3*3+4,sp=new T.Mesh(new T.SphereGeometry(6+i%3*2,14,10),new T.MeshLambertMaterial({color:0x2a1b3d,transparent:true,opacity:.55,depthWrite:false}));sp.position.set(x+Math.cos(a)*r,y+4+i%2*3,z-3+Math.sin(a)*r);MYST.add(sp)}
  const q=label("??? अनजान इलाका","#ff8a5c","rgba(20,8,30,.85)",1.1);q.position.set(x,y+16,z-3);MYST.add(q);const gl=new T.Sprite(new T.SpriteMaterial({map:GT,color:0xff3b6b,transparent:true,opacity:.5,blending:T.AdditiveBlending,depthWrite:false}));gl.scale.set(30,30,1);gl.position.set(x,y+8,z-3);MYST.add(gl)}
 ROADS.forEach(r=>road(...r));
 {const p=PLC.police;jeep(p[0]+11,p[1]+9,-.4);const c=PLC.cell;board(c[0]-11,c[1]+8,.35,["1930","साइबर हेल्पलाइन · 24x7"],"#62d3ea")}
 {const n=160,g=new T.BufferGeometry(),v=[];for(let i=0;i<n;i++){const a=rnd()*6.283,d=15+rnd()*150,x=Math.cos(a)*d,z=Math.sin(a)*d;v.push(x,H(x,z)+1+rnd()*4,z)}
  g.setAttribute("position",new T.Float32BufferAttribute(v,3));FF=new T.Points(g,new T.PointsMaterial({map:GT,color:0xffd27a,size:.9,transparent:true,opacity:.9,blending:T.AdditiveBlending,depthWrite:false}));FF.userData.base=v.slice();scene.add(FF)}
 for(const k in PLC){if(k==="boss")continue;const p=PLC[k],d=k==="police"?10:k==="cell"?10:k==="home"?9:8;PB[k]=beacon(p[0],p[1]+d/2+3,PCOLR[k],90);PB[k].visible=false}
 PB.boss=beacon(PLC.boss[0],PLC.boss[1],PCOLR.boss,120);PB.boss.visible=false;
 CRATES.forEach((c,i)=>{const y=H(c[0],c[1])+1.4,g=new T.Group();
  const card=new T.Mesh(new T.BoxGeometry(1.3,1.7,.12),new T.MeshBasicMaterial({color:0xffd166}));const ic=new T.Mesh(new T.BoxGeometry(.7,.7,.14),new T.MeshBasicMaterial({color:0x0f766e}));ic.position.y=.2;
  const ln=new T.Mesh(new T.BoxGeometry(.9,.1,.14),new T.MeshBasicMaterial({color:0x7a5a1a}));ln.position.y=-.45;g.add(card,ic,ln);g.position.set(c[0],y,c[1]);scene.add(g);
  const lb=label("सुराग "+(i+1),"#ffd166","rgba(15,12,9,.72)",.55);lb.position.set(c[0],y+1.6,c[1]);scene.add(lb);
  const bc=beacon(c[0],c[1],0xffc14e,30);INT.push({k:"crate",i,x:c[0],z:c[1],r:2.6,auto:1,t:"सुराग कार्ड उठाएँ",act:()=>crateModal(i),meshes:[g,lb],spin:g,beacon:bc})});
 const pal=[0xd9c7a3,0xc9b28a,0xe0d6c0,0xbfa98a],rp=[0x8b3a2b,0x6b4a2b,0x55603d,0x7a4b3a];let n=0,tries=0;
 while(n<14&&tries<600){tries++;const a=rnd()*6.283,d=25+rnd()*130,x=Math.cos(a)*d,z=Math.sin(a)*d;
  if(roadDist(x,z)<10||Object.values(PLC).some(s=>Math.hypot(x-s[0],z-s[1])<28)||CRATES.some(s=>Math.hypot(x-s[0],z-s[1])<12)||cols.some(c=>x>c.x0-14&&x<c.x1+14&&z>c.z0-14&&z<c.z1+14))continue;
  house(x,z,7+rnd()*5,6+rnd()*4,3.5+rnd()*2.5,pal[n%4],rp[n%4]);n++}
 const tr=new T.InstancedMesh(new T.CylinderGeometry(.22,.34,2.4,6),mat(0x5b4026),300),lf=new T.InstancedMesh(new T.ConeGeometry(1.9,5,7),mat(0x3f6b2e),300),M=new T.Object3D();
 tr.castShadow=lf.castShadow=true;let t=0;tries=0;
 while(t<300&&tries<3000){tries++;const a=rnd()*6.283,d=10+rnd()*170,x=Math.cos(a)*d,z=Math.sin(a)*d;
  if(H(x,z)<1.3||roadDist(x,z)<4||Object.values(PLC).some(s=>Math.hypot(x-s[0],z-s[1])<22)||CRATES.some(s=>Math.hypot(x-s[0],z-s[1])<5)||cols.some(c=>x>c.x0-3&&x<c.x1+3&&z>c.z0-3&&z<c.z1+3))continue;
  const s=.8+rnd()*.7,y=H(x,z);M.position.set(x,y+1.2*s,z);M.scale.set(s,s,s);M.rotation.y=rnd()*6;M.updateMatrix();tr.setMatrixAt(t,M.matrix);
  M.position.y=y+(2.4+2.2)*s;M.updateMatrix();lf.setMatrixAt(t,M.matrix);treeCols.push([x,z,.5*s]);t++}
 tr.count=lf.count=t;scene.add(tr,lf);
 const rk=new T.InstancedMesh(new T.DodecahedronGeometry(1),mat(0x8b8b83),40);for(let i=0;i<40;i++){const a=rnd()*6.283,d=20+rnd()*160,x=Math.cos(a)*d,z=Math.sin(a)*d,s=.5+rnd()*1.3;M.position.set(x,H(x,z),z);M.scale.set(s,s*.7,s);M.updateMatrix();rk.setMatrixAt(i,M.matrix)}
 rk.castShadow=true;scene.add(rk)}
function placeNPCs(){for(const k in NPCS){scene.remove(NPCS[k].g)}for(const k in NPCS)delete NPCS[k];for(let i=INT.length-1;i>=0;i--)if(INT[i].k==="npc")INT.splice(i,1);
 for(const n of CASE.npcs){const p=PLC[n.place],d=n.place==="police"||n.place==="cell"?10:n.place==="home"?9:8,x=p[0]+2.2,z=p[1]+d/2+2.2;
  const m=person(Object.assign({npc:1},LOOKS[n.look]));m.g.position.set(x,H(x,z),z);m.g.rotation.y=Math.PI;const lb=label(n.name,"#fff","rgba(15,12,9,.72)",.5);lb.position.y=2.7;m.g.add(lb);scene.add(m.g);
  NPCS[n.id]=Object.assign(m,{x,z});INT.push({k:"npc",id:n.id,x,z,r:3.8,t:"बात करें: "+n.name,act:()=>CASE.talk(n.id,W)})}}
const PL=person({npc:1,body:0x2f6f8f,pants:0x3b3b4a,head:0xc68e5d,hair:0x1b1310,pack:0x5b4a2e});scene.add(PL.g);
const chute=new T.Group();{const c=new T.Mesh(new T.SphereGeometry(3.4,16,8,0,Math.PI*2,0,Math.PI/2.4),new T.MeshLambertMaterial({color:0xff7a2a,side:T.DoubleSide}));c.position.y=5.2;c.scale.y=.55;chute.add(c);
 for(const [a,b] of [[-1,-1],[1,-1],[-1,1],[1,1]]){const l=new T.Mesh(new T.CylinderGeometry(.02,.02,4.2),mat(0xffffff));l.position.set(a*1.2,3.3,b*1.2);l.rotation.set(-b*.5,0,a*.5);chute.add(l)}}
PL.g.add(chute);
const plane=new T.Group();{const f=new T.Mesh(new T.CylinderGeometry(1.8,1.2,22,12),mat(0xe6e6e2));f.rotation.x=Math.PI/2;plane.add(f);
 const w=new T.Mesh(new T.BoxGeometry(28,.4,4),mat(0xcfd3d6));plane.add(w);const t=new T.Mesh(new T.BoxGeometry(9,.3,2.4),mat(0xcfd3d6));t.position.z=9.5;plane.add(t);
 const fin=new T.Mesh(new T.BoxGeometry(.3,4,3),mat(0xff5a1f));fin.position.set(0,2,9.5);plane.add(fin);[-7,7].forEach(x=>{const e=new T.Mesh(new T.CylinderGeometry(.8,.8,3,10),mat(0x555a60));e.rotation.x=Math.PI/2;e.position.set(x,-.6,-1);plane.add(e)})}
plane.visible=false;scene.add(plane);

/* ---------------- chapters: each story step is a chapter that unlocks in order ---------------- */
const CH={land:["उड़ान","नीचे एक शांत शहर है… पर कोई फोन बजने वाला है।"],call1:["अनजान कॉल","एक भारी आवाज़: ‘आप पर केस दर्ज है!’"],fir:["नकली FIR","कागज़ असली दिखता है… झूठ कहाँ छिपा है?"],
 block:["जाल काटो","ठग का रास्ता बंद करने का समय।"],verify:["सच की जाँच","असली पुलिस इस बारे में क्या कहती है?"],video:["वर्दी वाला वीडियो","कैमरे के उस पार बैठा ‘अफ़सर’ कौन है?"],
 family:["परिवार की ताकत","डर अकेले में बढ़ता है, साथ में टूटता है।"],chakshu:["चक्षु रिपोर्ट","एक रिपोर्ट से हज़ारों लोग बच सकते हैं।"],neighbor:["पड़ोसी की पुकार","शर्मा जी की आवाज़ काँप रही है…"],
 c1930:["गोल्डन ऑवर","घड़ी चल रही है! हर मिनट कीमती है।"],portal:["शिकायत दर्ज","सबूत ही पुलिस को ठग तक पहुँचाएँगे।"],settings:["फोन का कवच","छह सेटिंग्स, एक मज़बूत दीवार।"],
 cell:["साइबर सेल","इंस्पेक्टर मीरा के पास एक बड़ी खबर है।"],boss:["फाइनल रेड","धुंध के पीछे छिपा कॉल सेंटर अब सामने आएगा!"]};
const chOf=st=>CH[st.id]||[st.obj,""];
function chapCard(i){const st=CASE.steps[i];if(!st)return;const [t,tz]=chOf(st),n=CASE.steps.length,c=$("chcard");
 c.innerHTML=`<small>अध्याय ${i+1} / ${n}</small><b>${esc(t)}</b><span>${esc(tz)}</span>`;c.classList.remove("on");void c.offsetWidth;c.classList.add("on");
 clearTimeout(chapCard.t);chapCard.t=setTimeout(()=>c.classList.remove("on"),2700);CJ.tone&&CJ.tone(523,.25,.05);setTimeout(()=>CJ.tone&&CJ.tone(784,.35,.05),160)}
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
 dialog,dialogClose,mistake,good,spawnBoss:()=>spawnBoss(),msg,feed,
 step:()=>G&&CASE.steps[G.si]?CASE.steps[G.si].id:"",
 timer:(label,secs,onEnd)=>{G.tmr={label,left:secs,onEnd}},stopTimer:()=>{G.tmr=null;$("tmr").classList.add("hide")}};
function ev(t,d={}){if(!G||G.mode==="win")return;G.hist.push({t,d});try{CASE.any&&CASE.any(t,d,W)}catch(e){console.error(e)}
 const st=CASE.steps[G.si];if(st&&st.on&&st.on(t,d,W))advance();else objDraw()}
function advance(){const st=CASE.steps[G.si];G.si++;G.xp+=100;if(st.done)st.done(W);if(st.id!=="land")feed(`चरण पूरा: <b>${esc(st.obj)}</b>`);enterStep()}
function enterStep(){const st=CASE.steps[G.si];for(const k in PB)PB[k].visible=false;chapBar();
 if(!st){win();return}if(st.place&&PB[st.place])PB[st.place].visible=true;objDraw();taxiDraw();
 P.ch=P.ch||{};if((P.ch[1]||0)<G.si+1){P.ch[1]=G.si+1;save()}chapCard(G.si);
 if(G.si>1){if(G.phone)PHN.toast("<b>अगला काम:</b><br>"+st.obj,4200);else setTimeout(()=>{if(G&&CASE.steps[G.si]===st)msg("अगला काम",st.obj)},1500)}
 if(st.enter)st.enter(W);const si=G.si,id=MID;
 setTimeout(()=>{if(!G||MID!==id||G.si!==si)return;if(st.on&&(st.on("step:enter",{},W)||G.hist.some(h=>st.on(h.t,h.d,W))))advance()},400)}
function objDraw(){if(!G)return;const st=CASE.steps[G.si];if(!st)return;const n=CASE.steps.length;
 $("objL").innerHTML=`<div class="stp">अध्याय ${G.si+1}/${n} · ${esc(chOf(st)[0])}</div><div class="cur">${esc(st.obj)}</div>${st.progress?`<div class="prg">${st.progress(W)}</div>`:""}<div class="bon">सुराग कार्ड: ${G.crates}/6</div>`}
function mistake(k,title,fix,dmg=5){if(!G||G.mist[k])return;G.mist[k]={title,fix};feed(`गलती: <b>${esc(title)}</b>`);
 if(G.phone)PHN.toast(`<b style="color:#fca5a5">गलती: ${title}</b><br>${fix}`,6500);else msg("गलती: "+title,fix);if(dmg)hurt(dmg)}
function good(text,xp=20){if(!G)return;G.xp+=xp;G.goods++;if(G.phone)PHN.toast(`<b style="color:#86efac">सही! +${xp} XP</b><br>${text}`,4500);else msg("सही फैसला!",text)}
/* NPC dialog: the NPC's own voice reads the line */
/* The text lights up word by word with the voice; the answer buttons appear when the speaker has finished (tap the text to skip). */
let dlgQ=false,dlgTok=0,talker=null;
const VCOL={f:"#db2777",girl:"#c026d3",old:"#65a30d",cop:"#b45309",m:"#2563eb",ivr:"#0f766e",scam:"#7f1d1d",boss:"#991b1b",me:"#1d4ed8"};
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

/* ---------------- match state ---------------- */
/* villagers walk around town; talking to them gives a short safety tip in their own voice */
const FOLK=[["गुप्ता आंटी","f",{body:0xb45309,pants:0x7c2d12,head:0xc68e5d,hair:0x1b1310},"बेटा, OTP, PIN या पासवर्ड कोई भी माँगे, बैंक वाला हो या पुलिस वाला, कभी मत बताना।"],
 ["राजू (चायवाला)","m",{body:0xe5e7eb,pants:0x334155,head:0xb9825a,hair:0x111111},"भैया, कल मेरे फोन पर लिंक आया, ‘KYC अपडेट करो’। मैंने नहीं खोला। अनजान लिंक मत खोलो!"],
 ["प्रिया (कॉलेज छात्रा)","girl",{body:0x7c3aed,pants:0x1f2937,head:0xd39b6f,hair:0x1b1310},"मैंने अपनी प्रोफ़ाइल फोटो सिर्फ़ कॉन्टैक्ट्स के लिए कर दी है। अनजान लोग फोटो का गलत इस्तेमाल कर सकते हैं।"],
 ["मास्टर जी","old",{body:0x92400e,pants:0x44403c,head:0xb9825a,hair:0xbdbdbd},"याद रखो बच्चों, कोई सरकारी अधिकारी वीडियो कॉल पर न गिरफ्तार करता है, न पैसे माँगता है।"],
 ["सलमा दीदी","f",{body:0x0f766e,pants:0x134e4a,head:0xc68e5d,hair:0x1b1310},"पैसा कट जाए तो घबराना नहीं। तुरंत 1930 पर फोन करो, जितनी जल्दी उतना अच्छा।"]];
let folk=[];
const pos=new T.Vector3(),K={};let yaw=0,pitch=-.15,vy=0,onGround=false,joy={x:0,y:0},drag=null;
function clearMatch(){folk.forEach(f=>scene.remove(f.g));folk=[];if(G&&G.boss){scene.remove(G.boss.g)}for(let i=INT.length-1;i>=0;i--)if(INT[i].k==="folk"||INT[i].k==="boss")INT.splice(i,1)}
function spawnFolk(){FOLK.forEach((f,i)=>{const a=i/FOLK.length*6.283+.4,x=Math.cos(a)*45,z=Math.sin(a)*45,m=person(Object.assign({npc:1},f[2]));
 const lb=label(f[0],"#fff","rgba(15,12,9,.72)",.45);lb.position.y=2.6;m.g.add(lb);m.g.position.set(x,H(x,z),z);scene.add(m.g);
 const o=Object.assign(m,{x,z,home:[x,z],tx:x,tz:z,wait:0,talk:0});folk.push(o);
 INT.push({k:"folk",o,get x(){return o.x},get z(){return o.z},r:3.4,t:"बात करें: "+f[0],act:()=>{o.talk=6;dialog(f[0],f[3],null,f[1])}})})}
function newMatch(){clearMatch();seed=99;MID++;CASE=CJ.cases[1];CASE.reset&&CASE.reset();
 G={mode:"plane",t:0,hp:100,crates:0,xp:0,goods:0,hints:0,taxis:0,mist:{},si:0,hist:[],boss:null,bqi:0,bok:0,bknow:{},paused:false,phone:false,dlg:false,chute:false,tmr:null,start:Date.now()};
 INT.forEach(o=>{o.done=false;if(o.beacon)o.beacon.visible=true;if(o.meshes)o.meshes.forEach(m=>m.visible=true)});
 placeNPCs();spawnFolk();PHN.setData(CASE.phoneData());$("phone").classList.add("hide");
 chute.visible=false;PL.g.visible=false;PL.g.rotation.x=0;
 const a=Math.random()*6.283;G.pa=new T.Vector3(-Math.cos(a)*200,110,-Math.sin(a)*200);G.pb=new T.Vector3(Math.cos(a)*200,110,Math.sin(a)*200);G.pt=0;
 plane.visible=true;yaw=-a+Math.PI/2;pitch=-.25;
 ["hud","phBtn"].forEach(i=>$(i).classList.remove("hide"));$("jump").classList.remove("hide");$("touch").classList.toggle("hide",!coarse);$("tmr").classList.add("hide");$("dlg").classList.add("hide");
 HQ.visible=false;MYST.visible=true;talker=null;
 enterStep();setTimeout(()=>{if(G&&G.mode==="plane")msg("विमान से कूदें!",coarse?"नीचे वाला ‘विमान से कूदें’ बटन दबाएँ।":"<kbd>Space</kbd> दबाएँ या ‘विमान से कूदें’ बटन।")},1900)}
/* HUD helpers */
/* written instruction card (instructions are shown, not spoken) */
let msgT=0;function msg(b,s="",long){const m=$("msg");m.innerHTML=`<b>${esc(b)}</b><span>${s}</span>`;m.classList.remove("pop");void m.offsetWidth;m.classList.add("pop");m.style.opacity=1;msgT=long===true?9:6}
function feed(h){const d=document.createElement("div");d.innerHTML=h;const f=$("feed");f.prepend(d);while(f.children.length>5)f.lastChild.remove();setTimeout(()=>d.remove(),6500)}
/* awareness meter: mistakes lower it; it never ends the game, it only decides the medal */
function hurt(d){if(!G||G.mode==="win")return;G.hp=Math.max(10,G.hp-d);$("vig").style.opacity=.6;setTimeout(()=>$("vig").style.opacity=0,220)}
function hint(){if(!G||!CASE.steps[G.si])return;G.hints++;const h=CASE.steps[G.si].hint;if(G.phone)PHN.toast("<b>संकेत:</b> "+h,8000,true);else msg("संकेत",h,true)}
/* modals */
function modal(h){G.paused=true;$("mc").innerHTML=h;$("modal").classList.remove("hide");$("mc").scrollTop=0}
function closeModal(){$("modal").classList.add("hide");CJ.voice.stop();talker=null;if(G&&G.mode!=="win")G.paused=false}
function closeModal2(){$("modal").classList.add("hide");CJ.voice.stop()}
function crateModal(i){const l=CASE.loot[i];
 modal(`<span class="tag hot">सुराग कार्ड ${i+1}/6</span><h2 style="margin:10px 0 4px">${l[1]}</h2><div class="help" style="background:#0f2a30;border-color:#2f6f7c;font-size:18px"><b>असली ज़िंदगी का बचाव:</b> ${l[2]}</div><p style="color:var(--cy);font-weight:600">+20 XP · सतर्कता +5 · ${G.crates+1}/6 सुराग मिले</p><div style="margin-top:14px"><button class="go" id="nx">समझ गया, आगे बढ़ें</button></div>`);
 const o=INT.find(o=>o.k==="crate"&&o.i===i);o.done=true;o.beacon.visible=false;o.meshes.forEach(m=>m.visible=false);G.crates++;G.xp+=20;G.hp=Math.min(100,G.hp+5);objDraw();
 $("nx").onclick=()=>{feed(`सुराग मिला: <b>${l[1]}</b>`);closeModal()};$("nx").focus()}

/* ---------------- auto-rickshaw: one tap takes you to the current task's place ---------------- */
const PNAMES={police:"पुलिस चौकी",cell:"साइबर सेल",boss:"ठगों का कॉल सेंटर",home:"आपका घर",neighbor:"शर्मा जी का घर"};
function taxiTarget(){if(!G||G.mode!=="ground")return null;const st=CASE.steps[G.si];if(!st||!st.place)return null;const p=PLC[st.place];if(Math.hypot(pos.x-p[0],pos.z-p[1])<22)return null;return st.place}
function taxiDraw(){const t=taxiTarget();const b=$("taxi");b.classList.toggle("hide",!t);if(t){b.innerHTML=`ऑटो से जाएँ: <b>${PNAMES[t]}</b> <kbd class="dk">T</kbd>`;}}
function taxi(){const t=taxiTarget();if(!t||frozen()||G.riding)return;G.riding=1;G.taxis++;beep(520,.18);setTimeout(()=>beep(420,.22),220);
 $("fade").innerHTML=`<div><b>ऑटो-रिक्शा</b><span>${PNAMES[t]} जा रहे हैं…</span></div>`;$("fade").classList.add("on");
 const id=MID;setTimeout(()=>{if(!G||MID!==id)return;const c=CASE.npcs.find(c=>c.place===t),n=c&&NPCS[c.id];
  let x,z;if(t==="boss"&&G.boss){x=G.boss.x;z=G.boss.z+5.5}else if(n){x=n.x;z=n.z+3}else{x=PLC[t][0];z=PLC[t][1]+14}
  pos.set(x,H(x,z),z);yaw=0;pitch=-.12;vy=0;
  $("fade").classList.remove("on");G.riding=0;taxiDraw()},1300*(CJ.speed||1))}

/* ---------------- final raid: the fake IPS is beaten with knowledge, not bullets ---------------- */
function spawnBoss(){if(G.boss)return;const [x,z]=PLC.boss;const p=person({npc:1,body:0x26364f,pants:0x1f2a3d,head:0xb9825a,cap:0x1f2a3d});p.g.scale.setScalar(1.25);
 const sh=new T.Mesh(new T.SphereGeometry(1.9,20,14),new T.MeshBasicMaterial({color:0xff8a3c,transparent:true,opacity:.32,depthWrite:false}));sh.position.y=1.3;p.g.add(sh);
 const lb=label("फर्जी IPS अधिकारी","#ffd166","rgba(15,12,9,.72)",.6);lb.position.y=2.7;p.g.add(lb);
 const bz=z+3;p.g.position.set(x,H(x,bz),bz);scene.add(p.g);G.boss=Object.assign(p,{x,z:bz,sh,lb,taunt:0,done:false});
 INT.push({k:"boss",x,z:bz,r:7,t:"‘फर्जी IPS’ का सामना करें: सवालों के सही जवाब दें",act:bossModal});
 /* Inspector Meera joins the raid */
 const m=NPCS.cyber;if(m){m.x=x-4;m.z=bz+6;m.g.position.set(m.x,H(m.x,m.z),m.z);const o=INT.find(o=>o.k==="npc"&&o.id==="cyber");if(o){o.x=m.x;o.z=m.z}}
 HQ.visible=true;MYST.visible=false;PB.boss.visible=true;msg("फाइनल रेड!","ठगों के कॉल सेंटर चलें। ऑटो भी ले सकते हैं। ‘फर्जी IPS’ का डर-कवच 3 सही जवाबों से टूटेगा।");taxiDraw()}
const NEED=3;
function bossModal(){const b=G.boss;if(!b||b.done)return;const qi=G.bqi%CASE.quiz.length,q=CASE.quiz[qi];
 const taunt=G.bqi===0?"तुम मुझे नहीं पकड़ सकते! मैं CBI का अधिकारी हूँ!":"डरो मुझसे! यह सब सच है!";
 modal(`<div class="qtop"><span class="tag hot">डर-कवच तोड़ें · सवाल ${G.bqi+1} · सही जवाब ${G.bok}/${NEED}</span><div class="shield">${[0,1,2].map(k=>`<i class="${k<G.bok?"br":""}"></i>`).join("")}</div></div>
  <div class="taunt"><span class="dav" style="background:#991b1b">फ</span><p><b>फर्जी IPS:</b> <span id="tnt">${taunt}</span></p></div>
  <p class="q" id="qq" style="font-size:22px">${q[0]}</p><div class="choices wait">${q[1].map((o,j)=>`<button data-j="${j}"><b>${"ABCD"[j]}</b>${o}</button>`).join("")}</div><button class="mini skipq" id="skq">सारे विकल्प अभी दिखाएँ</button><div class="fb" id="fb"></div>`);
 const ch=$("mc").querySelector(".choices"),bs=[...ch.querySelectorAll("button")],qq=$("qq"),tn=$("tnt"),showAll=()=>{ch.classList.remove("wait");bs.forEach(b=>b.classList.add("in"));bs.forEach(b=>b.classList.remove("rd"));const k=$("skq");if(k)k.remove()};
 CJ.karaoke(tn,0);CJ.karaoke(qq,0);$("skq").onclick=()=>{CJ.voice.stop();CJ.karaoke(qq,.01);CJ.karaoke(tn,.01);showAll()};
 const readQ=()=>{const fb=$("fb");if(!(G&&G.paused&&fb&&!fb.innerHTML))return;
  const ok=CJ.voice.speak([q[0]].concat(q[1].map((o,j)=>"विकल्प "+(j+1)+": "+o)),"nar",showAll,{qa:1,onPart:(i,d)=>{if(i===0)CJ.karaoke(qq,d);else{bs.forEach(b=>b.classList.remove("rd"));const b=bs[i-1];if(b)b.classList.add("in","rd")}}});
  if(!ok){CJ.karaoke(qq,.6);showAll()}};
 if(!CJ.voice.speak(taunt,"boss",readQ,{onPart:(i,d)=>CJ.karaoke(tn,d)})){CJ.karaoke(tn,.4);readQ()}
 bs.forEach(bt=>bt.onclick=()=>{if(!bt.classList.contains("in"))return;const j=+bt.dataset.j,ok=j===q[2];if(G.bknow[qi]==null)G.bknow[qi]=ok;
  $("mc").querySelectorAll(".choices button").forEach((x,k)=>{x.disabled=true;if(k===q[2])x.style.borderColor="var(--cy)"});if(!ok)bt.style.borderColor="var(--or)";
  if(ok)G.bok++;const last=G.bok>=NEED;
  const fb=$("fb");fb.className="fb "+(ok?"good":"bad");fb.innerHTML=`<h3>${ok?(last?"कवच पूरी तरह टूटा!":"सही! कवच में दरार"):"गलत जवाब · सतर्कता −5"}</h3><p>${q[3]}</p><button class="go" id="nx">${last?"गिरफ्तारी देखें":"अगला सवाल"}</button>`;
  showAll();CJ.voice.speak([ok?"सही जवाब!":"गलत जवाब।",q[3]],"nar",null,{qa:1});if(ok){const sh=$("mc").querySelectorAll(".shield i")[G.bok-1];if(sh)sh.classList.add("br","crack")}
  if(!ok)hurt(5);b.sh.material.opacity=.32*(1-G.bok/NEED);
  $("nx").onclick=()=>{G.bqi++;if(last){closeModal();arrest()}else bossModal()};$("nx").focus()})}
function arrest(){const b=G.boss;b.done=true;b.sh.visible=false;const o=INT.find(o=>o.k==="boss");if(o)o.done=true;
 const m=NPCS.cyber;if(m){m.x=b.x-1.6;m.z=b.z+1.6;m.g.position.set(m.x,H(m.x,m.z),m.z)}
 b.g.position.y-=.45;b.g.children.forEach(c=>{if(c.geometry&&c.geometry.type==="BoxGeometry"&&Math.abs(c.position.x)>.4){c.rotation.z=c.position.x>0?2.8:-2.8;c.position.y=2.1}});
 b.lb.visible=false;const l2=label("गिरफ्तार","#86efac","rgba(15,12,9,.8)",.7);l2.position.y=2.9;b.g.add(l2);
 msg("डिजिटल अरेस्ट का जाल टूटा!","इंस्पेक्टर मीरा ने ठगों के सरगना को गिरफ्तार कर लिया।",true);feed("<b>फर्जी IPS अधिकारी</b> गिरफ्तार");
 const id=MID;talker=NPCS.cyber||null;dialog("इंस्पेक्टर मीरा","तुम्हारा खेल खत्म! तुम असली कानून के तहत गिरफ्तार हो। लोगों को डराकर ठगना अपराध है।",[{t:"केस पूरा करें",fn:()=>{dialogClose();if(MID===id&&G&&G.mode!=="win")setTimeout(()=>ev("boss:dead",{}),600)}}],"f");
 setTimeout(()=>{if(MID===id&&G&&G.si<CASE.steps.length&&CASE.steps[G.si].id==="boss")ev("boss:dead",{})},CJ.speed&&CJ.speed<.3?1500:25000)}

/* end screen */
function forceClosePhone(){try{PHN.state.call=null;PHN.close()}catch(e){}$("phone").classList.add("hide");dialogClose()}
function win(){G.mode="win";forceClosePhone();$("tmr").classList.add("hide");$("taxi").classList.add("hide");
 const m=Object.values(G.mist),qk=Object.values(G.bknow).filter(Boolean).length,mins=Math.max(1,Math.round((Date.now()-G.start)/60000));
 const medal=m.length<=1?["गोल्ड","#f2c14e"]:m.length<=4?["सिल्वर","#cfd6dc"]:["ब्रॉन्ज़","#c07a43"];
 const xp=Math.max(100,300+G.xp+qk*40+Math.round(G.hp)*2-m.length*40),first=!P.cleared.includes(1);if(first)P.cleared.push(1);P.ch=P.ch||{};P.ch[1]=CASE.steps.length+1;chapBar();
 if(xp>(P.best[1]||0)){P.xp+=xp-(P.best[1]||0);P.best[1]=xp}save();
 modal(`<div class="res"><svg width="90" height="108" viewBox="0 0 110 130"><path d="M30 0h22l-8 40H22zM58 0h22l-8 40H50z" fill="#c0563a"/><circle cx="55" cy="82" r="42" fill="${medal[1]}" stroke="#000" stroke-width="3"/><circle cx="55" cy="82" r="31" fill="none" stroke="#0005" stroke-width="3"/><path d="M55 60l7 14 15 2-11 10 3 15-14-7-14 7 3-15-11-10 15-2z" fill="#0004"/></svg>
 <div class="big">केस सॉल्व्ड!</div><h2 style="margin:6px 0">${medal[0]} मेडल · आप Digital Arrest के जाल से बच निकले</h2>
 <div class="grid3"><div><b>${m.length}</b>गलतियाँ</div><div><b>${G.goods}</b>सही फैसले</div><div><b>${Math.round(G.hp)}%</b>सतर्कता</div><div><b>${G.crates}/6</b>सुराग कार्ड</div><div><b>${mins} मि.</b>समय</div><div><b>${xp}</b>XP</div></div>
 <div class="rev"><h3>${m.length?"आपकी गलतियाँ और सही तरीका":"कोई गलती नहीं! शानदार।"}</h3>${m.map(x=>`<p><b>${esc(x.title)}</b><br>${x.fix}</p>`).join("")}</div>
 <div class="rev ok"><h3>इस केस की 6 सीख</h3><ol>${CASE.recap.map(r=>`<li>${r}</li>`).join("")}</ol></div>
 <div class="help"><b>असली ज़िंदगी:</b> पैसा गया हो तो तुरंत <b>1930</b> पर कॉल करें और <a href="https://www.cybercrime.gov.in" rel="noopener">www.cybercrime.gov.in</a> पर शिकायत करें। संदिग्ध कॉल/मैसेज की रिपोर्ट <a href="https://sancharsaathi.gov.in" rel="noopener">sancharsaathi.gov.in</a> (चक्षु) पर करें।</div>
 <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:16px"><button class="go" id="nxS">अगला स्टेज: Honey Trap</button><button id="re">फिर से खेलें</button><button id="lb">लॉबी</button></div>
 ${first?`<div class="unl"><svg width="34" height="34" viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2" fill="#62d3ea"/><path d="M8 11V7a4 4 0 0 1 7.6-1.7" stroke="#62d3ea" stroke-width="2.2" fill="none"/></svg><div><b>नई कहानी अनलॉक!</b><span>केस 2: Honey Trap · अगले अपडेट में खेलने योग्य</span></div></div>`:""}</div>`);
 $("re").onclick=()=>{closeModal2();newMatch()};$("lb").onclick=()=>{closeModal2();toLobby()};$("nxS").onclick=()=>{closeModal2();sel=2;toLobby()}}
function toLobby(){mode="lobby";MID++;CJ.voice.stop();if(G)G.paused=true;clearMatch();G=null;plane.visible=false;PL.g.visible=false;for(const k in PB)PB[k].visible=false;
 ["hud","touch","phBtn","phone","dlg","tmr","taxi"].forEach(i=>$(i).classList.add("hide"));$("lobby").classList.remove("hide");drawLobby()}
/* lobby */
const LOCK=`<svg width="14" height="16" viewBox="0 0 12 14" aria-label="लॉक"><rect x="1" y="6" width="10" height="8" rx="1.5" fill="currentColor"/><path d="M3.5 6V4a2.5 2.5 0 0 1 5 0v2" stroke="currentColor" stroke-width="1.6" fill="none"/></svg>`;
function drawLobby(){$("pXP").textContent=P.xp;$("pRank").textContent=rankOf(P.xp);$("pClr").textContent=P.cleared.length+"/101";
 let h="";PNAME.forEach((nm,k)=>{h+=`<div class="ph" style="color:${PCOL[k]}">${nm}</div>`;for(let n=[1,36,72][k];n<=[35,71,101][k];n++){const open=n===1||P.cleared.includes(n-1),d=P.cleared.includes(n),pl=open&&PLAYABLE.includes(n);
  h+=`<button class="sb ${n===sel?"on":""} ${d?"done":""} ${pl?"play":""} ${open?"":"lk"}" data-n="${n}" aria-disabled="${!open}"><span>${n}</span>${open?STAGES[n-1]:"??? रहस्यमय केस"}<i>${d?"क्लियर":pl?"खेलें":open?"जल्द":LOCK}</i></button>`}});
 $("stages").innerHTML=h;const n=sel,open=n===1||P.cleared.includes(n-1);
 $("selInfo").innerHTML=n===1?`<b style="color:var(--ink)">केस 1: Digital Arrest स्कैम.</b> असली फोन जैसी कॉल, मैसेज, वीडियो कॉल, शिकायत और सेटिंग्स। 14 अध्याय, जो एक-एक करके खुलते हैं (लगभग 10 मिनट)। अध्याय खुले: ${Math.min(14,(P.ch&&P.ch[1])||0)}/14${P.best[1]?` · बेस्ट: ${P.best[1]} XP`:""}`
  :open?`<b style="color:var(--ink)">${STAGES[n-1]}</b> अनलॉक हो गया! यह कहानी अगले अपडेट में आ रही है।`:`<b style="color:var(--ink)">??? रहस्यमय केस</b> यह कहानी लॉक है। पिछली कहानी पूरी करें, तब इसका नाम और रहस्य खुलेगा।`;
 $("play").disabled=!PLAYABLE.includes(n)||!open}
$("stages").addEventListener("click",e=>{const b=e.target.closest(".sb");if(b){sel=+b.dataset.n;drawLobby()}});
$("play").onclick=()=>briefing();
function briefing(){const C=CJ.cases[1];$("lobby").classList.add("hide");mode="brief";
 $("mc").innerHTML=`<span class="tag hot">केस 1 · असली केस फाइल</span><h2 style="margin:8px 0">Digital Arrest: चार दिन की अदृश्य कैद</h2><p>${C.brief}</p><p style="font-size:13px;color:var(--dim)">${C.source}</p>
 <div class="help" style="background:#0f2a30;border-color:#2f6f7c"><b>आपका मिशन:</b> ${C.mission}</div>
 <div class="keys2">${coarse?`<span>बायाँ अंगूठा: चलना</span><span>दायाँ अंगूठा: घुमाना</span><span><b>बात करें</b> बटन</span><span><b>ऑटो</b> बटन: सीधे मंज़िल पर</span><span><b>फोन</b> बटन</span>`
  :`<span><kbd>W A S D</kbd> / तीर: चलना</span><span>माउस खींचें: घुमाना</span><span><kbd>E</kbd> बात करें</span><span><kbd>T</kbd> ऑटो से जाएँ</span><span><kbd>P</kbd> फोन</span><span><kbd>G</kbd> संकेत</span>`}</div>
 <p style="color:var(--sand);font-size:14px">कोई लड़ाई नहीं, कोई गोली नहीं। बस सही फैसले लीजिए। हर गलती पर सही तरीका बताया जाएगा।${coarse?" टिप: फोन को आड़ा (landscape) करके खेलें।":""}</p>
 <h3 class="cmh">अध्याय (हर अध्याय पिछले के बाद खुलता है)</h3><div class="cmap">${C.steps.map((st,i)=>{const r=(P.ch&&P.ch[1])||0,seen=i<r,nx=i===r;return `<div class="${seen?"ok":nx?"nx":"lk"}"><small>${i+1}</small>${seen?esc(chOf(st)[0]):nx?"??? अगला रहस्य":LOCK}</div>`}).join("")}</div>
 <label class="vt"><input type="checkbox" id="vOn" ${CJ.voice.on?"checked":""}> आवाज़ चालू (कॉल, बातचीत और सवाल-जवाब में हर किरदार की अपनी आवाज़)</label>
 <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap"><button class="go" id="board">मिशन शुरू करें</button><button id="bk">वापस</button></div>`;
 $("modal").classList.remove("hide");$("board").focus();$("vOn").onchange=e=>{CJ.voice.on=e.target.checked;if(!CJ.voice.on)CJ.voice.stop()};
 $("board").onclick=()=>{closeModal2();mode="game";newMatch()};$("bk").onclick=()=>{closeModal2();mode="lobby";$("lobby").classList.remove("hide")}}

/* ---------------- input: no shooting; drag to look, keys or joystick to walk ---------------- */
const frozen=()=>!G||G.paused||G.phone||G.dlg||G.riding||G.mode==="win";
const look=(dx,dy,s)=>{yaw-=dx*s;pitch=Math.max(-.6,Math.min(.6,pitch-dy*s))};
cv.addEventListener("pointerdown",e=>{if(coarse||mode!=="game"||frozen())return;drag={x:e.clientX,y:e.clientY};try{cv.setPointerCapture(e.pointerId)}catch(_){}});
cv.addEventListener("pointermove",e=>{if(!drag||frozen())return;look(e.clientX-drag.x,e.clientY-drag.y,.005);drag.x=e.clientX;drag.y=e.clientY});
addEventListener("pointerup",()=>{drag=null});
cv.addEventListener("contextmenu",e=>e.preventDefault());
function togglePhone(){if(!G||G.mode==="plane"||G.mode==="win"||G.dlg||G.paused)return;if(G.phone)PHN.close();else PHN.open()}
addEventListener("keydown",e=>{if(mode!=="game"||!G)return;const tg=e.target&&e.target.tagName;if(tg==="INPUT"||tg==="TEXTAREA"||tg==="SELECT")return;
 if(G.phone){if(e.code==="Escape"||e.code==="KeyP")PHN.close();return}if(G.dlg||G.paused)return;K[e.code]=true;
 if(e.code==="Space"){e.preventDefault();if(G.mode==="plane")jump();else if(onGround&&G.mode==="ground"){vy=8;onGround=false}}
 if(/^Arrow/.test(e.code))e.preventDefault();
 if(e.code==="KeyE"||e.code==="Enter")use();if(e.code==="KeyP")togglePhone();if(e.code==="KeyG")hint();if(e.code==="KeyT")taxi()});
addEventListener("keyup",e=>{K[e.code]=false});
addEventListener("blur",()=>{for(const k in K)K[k]=false;drag=null});
$("jump").onclick=()=>jump();$("phBtn").onclick=()=>togglePhone();$("hintB").onclick=()=>hint();$("taxi").onclick=()=>taxi();
const tl=$("tl"),tr=$("tr"),knob=$("knob");let jt=null,lt=null;
tl.addEventListener("touchstart",e=>{const t=e.changedTouches[0];jt={id:t.identifier,x:t.clientX,y:t.clientY};knob.style.display="block";knob.style.left=t.clientX-55+"px";knob.style.top=t.clientY-55+"px";e.preventDefault()},{passive:false});
tl.addEventListener("touchmove",e=>{for(const t of e.changedTouches)if(jt&&t.identifier===jt.id){let dx=(t.clientX-jt.x)/50,dy=(t.clientY-jt.y)/50;const l=Math.hypot(dx,dy);if(l>1){dx/=l;dy/=l}joy={x:dx,y:-dy};knob.firstChild.style.transform=`translate(${dx*35}px,${dy*35}px)`}e.preventDefault()},{passive:false});
const jend=e=>{for(const t of e.changedTouches)if(jt&&t.identifier===jt.id){jt=null;joy={x:0,y:0};knob.style.display="none";knob.firstChild.style.transform=""}};tl.addEventListener("touchend",jend);tl.addEventListener("touchcancel",jend);
tr.addEventListener("touchstart",e=>{const t=e.changedTouches[0];lt={id:t.identifier,x:t.clientX,y:t.clientY};e.preventDefault()},{passive:false});
tr.addEventListener("touchmove",e=>{for(const t of e.changedTouches)if(lt&&t.identifier===lt.id){if(!frozen())look(t.clientX-lt.x,t.clientY-lt.y,.006);lt.x=t.clientX;lt.y=t.clientY}e.preventDefault()},{passive:false});
tr.addEventListener("touchend",()=>{lt=null});
const tb=(id,fn)=>{const b=$(id);b.addEventListener("touchstart",e=>{e.preventDefault();fn()},{passive:false});b.addEventListener("click",fn)};
tb("bJump",()=>{if(!G)return;if(G.mode==="plane")jump();else if(onGround){vy=8;onGround=false}});tb("bUse",()=>use());

/* ---------------- actions ---------------- */
function jump(){if(!G||G.mode!=="plane")return;G.mode="fall";pos.copy(plane.position);pos.y-=3;vy=0;pitch=-.55;PL.g.visible=true;G.chute=false;$("jump").classList.add("hide");
 msg("शानदार छलाँग!","पैराशूट अपने आप खुलेगा। चाहें तो W A S D से दिशा बदलें।")}
function use(){if(frozen()||G.mode!=="ground")return;if(G.near){const n=G.near;talker=n.o||(n.id&&NPCS[n.id])||(n.k==="boss"&&G.boss)||null;n.act()}}
let AC=null;function beep(f=600,d=.15){try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();const o=AC.createOscillator(),g=AC.createGain();o.type="square";o.frequency.value=f;g.gain.value=.05;o.connect(g).connect(AC.destination);o.start();o.stop(AC.currentTime+d)}catch(e){}}
function collide(p,r){for(const c of cols){if(p.y>c.top)continue;if(p.x>c.x0-r&&p.x<c.x1+r&&p.z>c.z0-r&&p.z<c.z1+r){const a=p.x-(c.x0-r),b=(c.x1+r)-p.x,d=p.z-(c.z0-r),f=(c.z1+r)-p.z,m=Math.min(a,b,d,f);if(m===a)p.x=c.x0-r;else if(m===b)p.x=c.x1+r;else if(m===d)p.z=c.z0-r;else p.z=c.z1+r}}
 for(const t of treeCols){const dx=p.x-t[0],dz=p.z-t[1],d=Math.hypot(dx,dz),m=r+t[2];if(d<m&&d>0){p.x=t[0]+dx/d*m;p.z=t[1]+dz/d*m}}
 const d=Math.hypot(p.x,p.z);if(d>ISL-14){p.x*=(ISL-14)/d;p.z*=(ISL-14)/d}}
const inBuild=(x,y,z)=>cols.some(c=>y<c.top&&x>c.x0&&x<c.x1&&z>c.z0&&z<c.z1);
/* ---------------- update ---------------- */
const fwd=new T.Vector3(),rgt=new T.Vector3();let taxiT=0;
function update(dt){G.t+=dt;
 if(K.ArrowLeft||K.KeyQ)yaw+=1.8*dt;if(K.ArrowRight)yaw-=1.8*dt;
 fwd.set(-Math.sin(yaw),0,-Math.cos(yaw));rgt.set(Math.cos(yaw),0,-Math.sin(yaw));
 let ix=(K.KeyD?1:0)-(K.KeyA?1:0)+joy.x,iz=(K.KeyW||K.ArrowUp?1:0)-(K.KeyS||K.ArrowDown?1:0)+joy.y;const il=Math.hypot(ix,iz);if(il>1){ix/=il;iz/=il}
 if(G.mode==="plane"){G.pt+=dt/14;plane.position.lerpVectors(G.pa,G.pb,G.pt);plane.lookAt(G.pb);plane.rotateY(Math.PI);if(G.pt>.42)jump()}
 else if(G.mode==="fall"){if(G.pt<1){G.pt+=dt/14;plane.position.lerpVectors(G.pa,G.pb,G.pt)}else plane.visible=false;
  const gh=H(pos.x,pos.z);if(!G.chute&&pos.y-gh<45){G.chute=true;chute.visible=true;feed("पैराशूट खुला")}
  const vs=G.chute?15:58,hs=G.chute?16:26;pos.addScaledVector(fwd,iz*hs*dt).addScaledVector(rgt,ix*hs*dt);pos.y-=vs*dt;PL.g.rotation.x=G.chute?0:-1.1;
  if(pos.y<=gh){collide(pos,.5);pos.y=H(pos.x,pos.z);G.mode="ground";pitch=-.1;chute.visible=false;PL.g.rotation.x=0;plane.visible=false;
   msg("लैंडिंग सफल","ऊपर बाएँ अपना अगला काम देखें। रोशनी वाला खंभा और नक्शे पर बड़ा बिंदु मंज़िल दिखाते हैं।");ev("world:land");taxiDraw()}}
 else if(G.mode==="ground"){const sp=(K.ShiftLeft||K.ShiftRight||(il>.97&&coarse))?14:9.5;
  pos.addScaledVector(fwd,iz*sp*dt).addScaledVector(rgt,ix*sp*dt);collide(pos,.5);
  vy-=24*dt;pos.y+=vy*dt;const gh=H(pos.x,pos.z);if(pos.y<=gh){pos.y=gh;vy=0;onGround=true}
  const mv=il>.1;PL.legs[0].rotation.x=mv?Math.sin(G.t*11)*.6:0;PL.legs[1].rotation.x=-PL.legs[0].rotation.x;
  G.near=null;let best=1e9;for(const o of INT){if(o.done)continue;const d=Math.hypot(pos.x-o.x,pos.z-o.z);if(d<o.r&&d<best){best=d;G.near=o}}
  if(G.near&&G.near.auto){const o=G.near;G.near=null;o.act()}
  const B=G.boss;if(B&&!B.done){const d=Math.hypot(pos.x-B.x,pos.z-B.z);B.g.rotation.y=Math.atan2(-(pos.x-B.x),-(pos.z-B.z));
   if(d<20&&!B.taunt){B.taunt=1;talker=B;CJ.voice.speak("रुको! मैं CBI का बड़ा अधिकारी हूँ। मेरे पास मत आना!","boss")}B.sh.rotation.y+=dt}
  const pr=$("prompt");if(G.near){pr.innerHTML=(coarse?"‘बात करें’ बटन: ":"<kbd>E</kbd> ")+esc(G.near.t);pr.classList.remove("hide");}else pr.classList.add("hide")
  taxiT-=dt;if(taxiT<=0){taxiT=.5;taxiDraw()}}
 for(const k in NPCS){const n=NPCS[k],dx=pos.x-n.x,dz=pos.z-n.z;if(Math.hypot(dx,dz)<12)n.g.rotation.y=Math.atan2(-dx,-dz)}
 for(const o of INT)if(o.spin&&!o.done){o.spin.rotation.y+=dt*1.6;o.spin.position.y=H(o.x,o.z)+1.4+Math.sin(G.t*2+o.i)*.15}
 for(const f of folk){const dx=pos.x-f.x,dz=pos.z-f.z,d=Math.hypot(dx,dz);
  if(d<5||f.talk>0){f.talk-=dt;f.g.rotation.y=Math.atan2(-dx,-dz);f.legs[0].rotation.x=f.legs[1].rotation.x=0}
  else{const tx=f.tx-f.x,tz=f.tz-f.z,td=Math.hypot(tx,tz);if(td<1.2){f.wait-=dt;f.legs[0].rotation.x=f.legs[1].rotation.x=0;if(f.wait<=0){const a=Math.random()*6.283,r=Math.random()*16;f.tx=f.home[0]+Math.cos(a)*r;f.tz=f.home[1]+Math.sin(a)*r;f.wait=1+Math.random()*3}}
   else{const p={x:f.x+tx/td*1.6*dt,z:f.z+tz/td*1.6*dt,y:0};collide(p,.5);f.x=p.x;f.z=p.z;f.g.rotation.y=Math.atan2(-tx,-tz);f.legs[0].rotation.x=Math.sin(G.t*8+f.home[0])*.5;f.legs[1].rotation.x=-f.legs[0].rotation.x}}
  f.g.position.set(f.x,H(f.x,f.z),f.z)}
 PL.g.position.copy(pos);PL.g.rotation.y=yaw}
function camUpdate(){const tgt=new T.Vector3();
 if(G&&G.mode==="plane")tgt.copy(plane.position);else tgt.set(pos.x,pos.y+1.7,pos.z);
 const dist=G&&G.mode==="plane"?30:G&&G.mode==="fall"?9:6;
 if(cam.fov!==70){cam.fov=70;cam.updateProjectionMatrix()}
 const dir=new T.Vector3(-Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch));
 let dd=dist;do{cam.position.copy(tgt).addScaledVector(dir,-dd);cam.position.y+=1;dd-=.4}while(dd>.8&&inBuild(cam.position.x,cam.position.y,cam.position.z));
 const gh=H(cam.position.x,cam.position.z)+.4;if(cam.position.y<gh)cam.position.y=gh;cam.lookAt(tgt.clone().addScaledVector(dir,20));
 const c=G&&G.mode==="plane"?plane.position:pos;sun.position.set(c.x+40,c.y+90,c.z+30);sun.target.position.copy(c)}
const mini=$("mini").getContext("2d"),comp=$("comp").getContext("2d");
function hud(){$("hpI").style.width=Math.max(0,G.hp)+"%";$("hpI").className=G.hp<50?"low":"";$("hpV").textContent=Math.round(G.hp)+"%";
 const W2=340,s=W2/420,mx=x=>(x+210)*s,my=z=>(z+210)*s;mini.clearRect(0,0,W2,W2);mini.fillStyle="#1f5f70";mini.fillRect(0,0,W2,W2);
 mini.fillStyle="#6f8f45";mini.beginPath();mini.arc(mx(0),my(0),(ISL-14)*s,0,7);mini.fill();
 for(const c of cols){mini.fillStyle="#d8ccb0";mini.fillRect(mx(c.x0),my(c.z0),(c.x1-c.x0)*s,(c.z1-c.z0)*s)}
 for(const o of INT){if(o.done||o.k!=="crate")continue;mini.fillStyle="#ffc14e";mini.beginPath();mini.arc(mx(o.x),my(o.z),5,0,7);mini.fill()}
 const st=CASE.steps[G.si];for(const k in PLC){const p=PLC[k],on=st&&st.place===k;if(k==="boss"&&!G.boss)continue;mini.fillStyle="#"+PCOLR[k].toString(16).padStart(6,"0");mini.beginPath();mini.arc(mx(p[0]),my(p[1]),on?13:7,0,7);mini.fill();if(on){mini.strokeStyle="#fff";mini.lineWidth=3;mini.stroke()}}
 const pp=G.mode==="plane"?plane.position:pos;mini.save();mini.translate(mx(pp.x),my(pp.z));mini.rotate(-yaw);mini.fillStyle="#fff";mini.beginPath();mini.moveTo(0,-13);mini.lineTo(9,10);mini.lineTo(0,5);mini.lineTo(-9,10);mini.closePath();mini.fill();mini.restore();
 const hd=((-yaw*180/Math.PI)%360+360)%360;comp.clearRect(0,0,360,30);comp.fillStyle="#0008";comp.fillRect(0,0,360,30);comp.font="600 18px Teko, sans-serif";comp.textAlign="center";
 const N={0:"N",45:"NE",90:"E",135:"SE",180:"S",225:"SW",270:"W",315:"NW"};
 for(let a=Math.floor((hd-60)/15)*15;a<=hd+60;a+=15){const x=180+(a-hd)*3,aa=((a%360)+360)%360;if(N[aa]!=null){comp.fillStyle=aa===0?"#ff5a1f":"#fff";comp.fillText(N[aa],x,21)}else{comp.fillStyle="#fff9";comp.fillRect(x-1,16,2,10)}}
 if(st&&st.place&&G.mode==="ground"){const p=PLC[st.place],b=((Math.atan2(p[0]-pos.x,-(p[1]-pos.z))*180/Math.PI)+360)%360;let rel=((b-hd+540)%360)-180;const x=180+Math.max(-58,Math.min(58,rel))*3;comp.fillStyle="#"+PCOLR[st.place].toString(16).padStart(6,"0");comp.beginPath();comp.moveTo(x,4);comp.lineTo(x+7,14);comp.lineTo(x-7,14);comp.fill()}
 comp.fillStyle="#e3cc94";comp.fillRect(179,0,2,8);
 if(G.tmr){const t=Math.max(0,Math.ceil(G.tmr.left));$("tmr").textContent=`${G.tmr.label} ${Math.floor(t/60)}:${String(t%60).padStart(2,"0")}`;$("tmr").classList.remove("hide")}}
/* ---------------- loop ---------------- */
let last=performance.now(),ang=0,objT=0;
function fx(t){/* police lights, fireflies, and the person speaking nods while the voice plays */
 JEEPS.forEach((j,i)=>{const a=Math.sin(t*9+i)>0;j.gr.material.opacity=a?.95:.05;j.gb.material.opacity=a?.05:.95});
 if(FF){const p=FF.geometry.attributes.position,b=FF.userData.base;for(let i=0;i<p.count;i++){p.setY(i,b[i*3+1]+Math.sin(t*1.3+i)*.6);p.setX(i,b[i*3]+Math.sin(t*.7+i*3)*.8)}p.needsUpdate=true}
 for(const k in NPCS){const h=NPCS[k].head;if(h)h.position.y=1.98}folk.forEach(f=>{if(f.head)f.head.position.y=1.98});
 if(talker&&talker.head&&CJ.voice.speaking()){talker.head.position.y=1.98+Math.abs(Math.sin(t*13))*.05;talker.head.rotation.z=Math.sin(t*5)*.06}}
function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-last)/1000);last=now;fx(now/1000);
 if(mode!=="game"||!G){ang+=dt*.05;cam.position.set(Math.cos(ang)*250,120,Math.sin(ang)*250);if(cam.fov!==60){cam.fov=60;cam.updateProjectionMatrix()}cam.lookAt(0,0,0);sun.position.set(60,140,40);sun.target.position.set(0,0,0)}
 else{if(!frozen())update(dt);if(G.tmr&&G.mode!=="win"){G.tmr.left-=dt;if(G.tmr.left<=0){const f=G.tmr.onEnd;G.tmr=null;$("tmr").classList.add("hide");f&&f()}}
  if(msgT>0){msgT-=dt;if(msgT<=0)$("msg").style.opacity=0}objT-=dt;if(objT<=0){objT=.5;objDraw()}camUpdate();hud()}
 R.render(scene,cam)}
const boot=()=>{buildWorld();drawLobby();requestAnimationFrame(loop)};
const fontsReady=Promise.race([Promise.all([document.fonts.load("600 60px Teko","कट"),document.fonts.load("16px Hind","क")]),new Promise(r=>setTimeout(r,2500))]).catch(()=>{});
window.claude?.hot?.snapshot?.(()=>({P}));
const start=d=>{if(d&&d.P&&Array.isArray(d.P.cleared))P=d.P;fontsReady.then(boot)};
window.claude?.hot?.ready?window.claude.hot.ready(start):start(window.claude?.hot?.data??{});
})();
