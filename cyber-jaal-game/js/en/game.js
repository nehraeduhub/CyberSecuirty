/* Cyber Jaal: realistic 3D colony (CC0 PBR assets), story cinematics, step machine, HUD, lobby. Uses CJ.makePhone and CJ.cases[n]. */
(function(){
const CJ=window.CJ,{SAMPLE,META,TEASE,STAGES,CRIME,SNAME,PART,SFIRST,SLAST,PCOL,PNAME,PLAYABLE,RANKS}=window.CJ_DATA;
const T=window.THREE,$=id=>document.getElementById(id),esc=CJ.esc;
const coarse=matchMedia("(pointer:coarse)").matches;
/* a short vibration on phones (a mistake, a ringing call), so the game feels like a real phone in the hand */
const buzz=p=>{try{coarse&&CJ.vib!==false&&navigator.vibrate&&navigator.vibrate(p)}catch(e){}};
let P={cleared:[],best:{},xp:0};
try{const s=JSON.parse(localStorage.getItem("cj101")||"null");if(s&&Array.isArray(s.cleared))P=Object.assign(P,s)}catch(e){}
const save=()=>{try{localStorage.setItem("cj101",JSON.stringify(P))}catch(e){}};
const rankOf=x=>RANKS.filter(r=>x>=r[0]).pop()[1];
let sel=1,mode="lobby",G=null,CASE=null,MID=0;
/* game pace: every story delay is multiplied by this (lower = faster) */
if(CJ.speed==null)CJ.speed=.5;
if(!T){$("selInfo").innerHTML="<b style='color:#ff5a1f'>The 3D engine did not load. Check the internet and open the page again.</b>";return}

/* ---------------- renderer: filmic tone mapping, sRGB, soft shadows, real HDR skies ---------------- */
const cv=$("c"),R=new T.WebGLRenderer({canvas:cv,antialias:!coarse,powerPreference:"high-performance"});
R.setPixelRatio(Math.min(devicePixelRatio,coarse?1.25:1.6));R.outputEncoding=T.sRGBEncoding;R.toneMapping=T.ACESFilmicToneMapping;
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
const scene=new T.Scene();scene.background=new T.Color(0x6b5a66);scene.fog=new T.FogExp2(0xb08a80,.004);
const cam=new T.PerspectiveCamera(62,1,.1,1500);
const hemi=new T.HemisphereLight(0xc8d4ff,0x5a4636,.35);scene.add(hemi);
const sun=new T.DirectionalLight(0xffa463,2.4);sun.castShadow=true;{const s=coarse?1024:2048;sun.shadow.mapSize.set(s,s)}
Object.assign(sun.shadow.camera,{left:-40,right:40,top:40,bottom:-40,near:1,far:320});sun.shadow.bias=-.0005;sun.shadow.normalBias=.04;scene.add(sun,sun.target);
const SUND=new T.Vector3(-.55,.32,-.75).normalize();
function resize(){R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()}
addEventListener("resize",resize);resize();

/* ---------------- town plan: a small Indian colony (x east, z south) ---------------- */
const BND=116;
/* place -> [x, z, facing]: where the person you meet stands, and which way the building faces */
const PLD={home:[-40,-55.2,0],neighbor:[-64,-54.6,0],police:[-40,59.4,Math.PI],cell:[40,57.6,Math.PI],boss:[62,-91.6,0],army:[88,59.8,Math.PI],bank:[-95,-7.9,0]};
const PLC={};for(const k in PLD)PLC[k]=[PLD[k][0],PLD[k][1]];
const PCOLR={police:0xffd166,cell:0x62d3ea,boss:0xff3b1f,home:0xff7ab6,neighbor:0x9be15d,army:0xb5d334,bank:0xc084fc};
const CRATES=[[-84,6.4],[22,-6.4],[92,6.4],[6.2,34],[-18,-48],[95,44.6]];
/* roads: [x0,z0,x1,z1,width] (all straight, axis aligned) */
const ROADS=[[-BND,0,BND,0,10],[0,-BND,0,BND,9],[-BND,-48,0,-48,7],[-BND,50,BND,50,8],[62,-4.9,62,-92,5.6]];
const PARK=[-74,-26,12,40];/* x0,x1,z0,z1 */
const PLAT=[];/* raised floors: [x0,x1,z0,z1,top] */
function H(x,z){let h=0;for(const p of PLAT)if(x>p[0]&&x<p[1]&&z>p[2]&&z<p[3]&&p[4]>h)h=p[4];return h}
let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
const cols=[],solids=[],treeCols=[];
const lin=h=>new T.Color(h).convertSRGBToLinear();
const SMC={};function sm(c,r=.8,m=0,e,ei=1){const k=[c,r,m,e,ei].join();return SMC[k]||(SMC[k]=new T.MeshStandardMaterial({color:lin(c),roughness:r,metalness:m,emissive:e!=null?lin(e):0,emissiveIntensity:ei}))}
const GLOWM={},glowMat=c=>GLOWM[c]||(GLOWM[c]=new T.MeshBasicMaterial({color:c,toneMapped:false}));

/* ---------------- assets (all CC0: Poly Haven textures/models/skies, Quaternius character) ---------------- */
const TL=new T.TextureLoader(),GLL=T.GLTFLoader?new T.GLTFLoader():null;if(GLL&&window.MeshoptDecoder)GLL.setMeshoptDecoder(window.MeshoptDecoder);
const ANI=Math.min(8,R.capabilities.getMaxAnisotropy());
const LD={n:0,d:0,ok:false};const track=p=>{LD.n++;return p.then(v=>{LD.d++;loadDraw();return v})};
const TEXN=["road_damaged_clean","concrete_pavement","sparse_grass","park_dirt","painted_plaster_wall","peeling_painted_wall","plaster_brick_01","white_stucco","brushed_concrete","rusted_shutter","dirty_concrete","floor_tiles_06","concrete_floor","rusty_corrugated_iron","painted_brick"];
const MODN=["plastic_monobloc_chair_01","brass_diya_lantern","ceiling_fan","wall_clock","street_lamp_02","metal_trash_can","utility_box_01","concrete_road_barrier","security_light","metal_office_desk","classic_laptop","modern_arm_chair_01","mounted_fluorescent_lights","security_camera_01","Rockingchair_01","planter_box_01","barrel_stove","old_tyre","covered_car","exterior_aircon_unit","CoffeeTable_01"];
const SKYN={sunset:"belfast_sunset_puresky",dusk:"qwantani_dusk_2_puresky",night:"qwantani_night_puresky"};
const TX={},GLB={},SKY={};let CHR=null;
function ltex(u,srgb){return new Promise(r=>TL.load(u,t=>{t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=ANI;if(srgb)t.encoding=T.sRGBEncoding;r(t)},undefined,()=>r(null)))}
function lglb(u){return new Promise(r=>{if(!GLL)return r(null);GLL.load(u,g=>r(g),undefined,()=>r(null))})}
const PM=new T.PMREMGenerator(R);
function lsky(k){if(SKY[k])return Promise.resolve(SKY[k]);const n=SKYN[k];
 /* the photographed sky is both the background and the image-based light */
 return ltex(`assets/sky/${n}.jpg`,1).then(bg=>{let env=null;if(bg){bg.mapping=T.EquirectangularReflectionMapping;env=PM.fromEquirectangular(bg).texture}return SKY[k]={bg,env}})}
function loadAll(){const ps=[];
 TEXN.forEach(n=>ps.push(track(Promise.all(["diff","nor","arm"].map((s,i)=>ltex(`assets/t/${n}_${s}.jpg`,i===0))).then(([d,nn,a])=>{TX[n]={d,n:nn,a}}))));
 MODN.forEach(n=>ps.push(track(lglb(`assets/m/${n}.json`).then(g=>{if(!g)return;g.scene.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;if(o.geometry.attributes.uv&&!o.geometry.attributes.uv2)o.geometry.setAttribute("uv2",o.geometry.attributes.uv)}});GLB[n]=g.scene}))));
 ps.push(track(lglb("assets/ch/worker.json").then(g=>{if(g)prepChar(g)})));
 ps.push(track(lsky("sunset")));
 return Promise.all(ps)}
function loadDraw(){const b=$("play");if(!b||LD.ok)return;const p=LD.n?Math.round(LD.d/LD.n*100):0;b.disabled=true;b.textContent=`Building the town… ${p}%`}

/* PBR material from a Poly Haven texture set; c = tint, s = metres per texture tile is set on the geometry */
const PBC={};function pm(name,o={}){const k=name+JSON.stringify(o);if(PBC[k])return PBC[k];const t=TX[name]||{};
 const m=new T.MeshStandardMaterial({map:t.d||null,normalMap:t.n||null,roughnessMap:t.a||null,aoMap:t.a||null,color:o.c!=null?lin(o.c):new T.Color(1,1,1),roughness:o.r!=null?o.r:1,metalness:o.m||0,metalnessMap:o.mm?t.a:null});
 if(!t.d&&o.fb!=null)m.color=lin(o.fb);if(t.n&&o.ns!=null)m.normalScale.set(o.ns,o.ns);return PBC[k]=m}
/* geometry with UVs in world units so one texture set tiles correctly on every size */
function boxG(w,h,d,s=2){const g=new T.BoxGeometry(w,h,d),uv=g.attributes.uv,D=[[d,h],[d,h],[w,d],[w,d],[w,h],[w,h]];
 for(let f=0;f<6;f++)for(let k=0;k<4;k++){const i=f*4+k;uv.setXY(i,uv.getX(i)*D[f][0]/s,uv.getY(i)*D[f][1]/s)}return g}
function planeG(w,h,s=2){const g=new T.PlaneGeometry(w,h),uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*w/s,uv.getY(i)*h/s);return g}
const _q=new T.Quaternion(),_e=new T.Euler(),_v=new T.Vector3(),_s=new T.Vector3();
function MX(x,y,z,ry=0,rx=0,rz=0,sx=1,sy=sx,sz=sx){_e.set(rx,ry,rz,"YXZ");_q.setFromEuler(_e);return new T.Matrix4().compose(_v.set(x,y,z),_q,_s.set(sx,sy,sz))}
/* static geometry is merged per material: a whole town in a few dozen draw calls */
const BAT=new Map();
function bput(mt,g,M){g.applyMatrix4(M);if(!g.attributes.uv){const n=g.attributes.position.count;g.setAttribute("uv",new T.Float32BufferAttribute(new Float32Array(n*2),2))}
 const k=mt.uuid+(g.index?"i":"n");let b=BAT.get(k);if(!b)BAT.set(k,b={mt,gs:[]});b.gs.push(g)}
function bflush(parent=scene){const U=T.BufferGeometryUtils;for(const b of BAT.values()){const g=U?U.mergeBufferGeometries(b.gs):null;
  const meshes=g?[new T.Mesh(g,b.mt)]:b.gs.map(x=>new T.Mesh(x,b.mt));
  meshes.forEach(m=>{m.geometry.setAttribute("uv2",m.geometry.attributes.uv);m.castShadow=!b.mt.transparent&&!b.mt.userData.noShadow;m.receiveShadow=true;parent.add(m)})}BAT.clear()}
function colRect(x,z,w,d,ry,top){const q=Math.abs(Math.sin(ry))>.5,hw=(q?d:w)/2,hd=(q?w:d)/2;cols.push({x0:x-hw,x1:x+hw,z0:z-hd,z1:z+hd,top})}
function wbox(mt,w,h,d,x,y,z,ry=0,s=2,solid=false){bput(mt,boxG(w,h,d,s),MX(x,y+h/2,z,ry));if(solid)colRect(x,z,w,d,ry,y+h)}
/* a GLB prop (shared geometry and materials) */
function prop(n,x,y,z,ry=0,s=1,par=scene){const src=GLB[n];const o=src?src.clone():new T.Group();o.position.set(x,y,z);o.rotation.y=ry;o.scale.setScalar(s);par.add(o);return o}

/* ---------------- shared materials (made after textures load) ---------------- */
let M={};
function mkMats(){M={
 road:pm("road_damaged_clean",{fb:0x55504a}),walk:pm("concrete_pavement",{c:0xd9d2c4,fb:0xa8a29a}),dirt:pm("park_dirt",{c:0xd8c3a2,fb:0x9b8366}),grass:pm("sparse_grass",{fb:0x5c6b34}),
 conc:pm("brushed_concrete",{c:0xcfc8bb,fb:0xa9a39a}),roof:pm("concrete_floor",{c:0x9d958a,fb:0x7d776f}),plinth:pm("dirty_concrete",{c:0x8a8378,fb:0x6f6a62}),
 shut:pm("rusted_shutter",{c:0xc7c2b8,fb:0x7a746a,m:.6,mm:1}),tin:pm("rusty_corrugated_iron",{fb:0x7c6a58,m:.5,mm:1}),dirty:pm("dirty_concrete",{fb:0x8a8378}),tiles:pm("floor_tiles_06",{fb:0xb9b0a0}),
 brick:pm("painted_brick",{c:0xf2efe8,fb:0xd8d0c4}),stucco:pm("white_stucco",{fb:0xe6e1d8}),peel:pm("peeling_painted_wall",{fb:0xb7ae9c}),
 frame:sm(0xd8d3c8,.7),iron:sm(0x24262a,.45,.7),wood:sm(0x5a3a22,.6),paint:sm(0xece7da,.55),yel:sm(0xe8b923,.6),dark:sm(0x1b1c1f,.6),tank:sm(0x151617,.55),
 bark:sm(0x4a3a2c,.95),leaf1:sm(0x3d5a26,.85),leaf2:sm(0x56702c,.85),pole:pm("brushed_concrete",{c:0xb8b2a6,fb:0x9a958c}),wire:sm(0x111111,.6),
 winD:new T.MeshStandardMaterial({color:lin(0x1c2430),roughness:.15,metalness:.6,envMapIntensity:1.2}),
 winL:new T.MeshStandardMaterial({color:lin(0x2a2418),roughness:.3,emissive:lin(0xffc27a),emissiveIntensity:0}),
 shopL:new T.MeshStandardMaterial({color:lin(0x3a3026),roughness:.8,emissive:lin(0xffd9a0),emissiveIntensity:0}),
 glass:new T.MeshStandardMaterial({color:lin(0x0e2a3a),roughness:.05,metalness:.9,transparent:true,opacity:.55,envMapIntensity:1.5}),
 sign:new T.MeshStandardMaterial({map:SIGN.tex,emissiveMap:SIGN.tex,emissive:new T.Color(1,1,1),emissiveIntensity:0,roughness:.6})};
 M.glass.userData.noShadow=true;
 const wl=["painted_plaster_wall","painted_plaster_wall","painted_plaster_wall","painted_plaster_wall","painted_plaster_wall","white_stucco","plaster_brick_01","peeling_painted_wall","painted_plaster_wall"];
 const wc=[0xf3d9a4,0xf0bfc4,0xbfd6e6,0xcfe2bd,0xf5f0e6,0xe9b086,0xffffff,0xffffff,0xd9c6ef];
 M.walls=wl.map((n,i)=>pm(n,{c:wc[i],fb:wc[i]===0xffffff?0xc8b9a4:wc[i]}))}

/* ---------------- signboards: every Hindi sign shares one canvas atlas (one draw call) ---------------- */
const SIGN={c:document.createElement("canvas"),n:0,tex:null};SIGN.c.width=1024;SIGN.c.height=2048;SIGN.tex=new T.CanvasTexture(SIGN.c);SIGN.tex.encoding=T.sRGBEncoding;SIGN.tex.anisotropy=ANI;
const SSTY=[["#b91c1c","#fde047"],["#1e3a8a","#ffffff"],["#15803d","#ffffff"],["#facc15","#991b1b"],["#7c2d12","#fed7aa"],["#0f172a","#5eead4"],["#be185d","#fff"],["#f8fafc","#1e3a8a"]];
const SIGNC={};function signUV(text,sty,sub){const key=text+"|"+(sub||"");if(SIGNC[key])return SIGNC[key];const i=SIGN.n++;if(i>=32)return [0,0,.01,.01];const col=i%2,row=Math.floor(i/2),x=col*512,y=row*128,k=SIGN.c.getContext("2d"),[bg,fg]=sty||SSTY[i%SSTY.length];
 k.fillStyle=bg;k.fillRect(x,y,512,128);k.strokeStyle=fg;k.globalAlpha=.6;k.lineWidth=5;k.strokeRect(x+7,y+7,498,114);k.globalAlpha=1;k.fillStyle=fg;k.textAlign="center";k.textBaseline="middle";
 let fs=sub?58:72;k.font=`700 ${fs}px Hind, sans-serif`;while(k.measureText(text).width>470&&fs>20){fs-=4;k.font=`700 ${fs}px Hind, sans-serif`}k.fillText(text,x+256,y+(sub?50:68));
 if(sub){k.font="600 30px Hind, sans-serif";k.fillText(sub,x+256,y+100)}
 return SIGNC[key]=[x/1024,1-(y+128)/2048,(x+512)/1024,1-y/2048]}
function signG(w,h,uv){const g=new T.PlaneGeometry(w,h),a=g.attributes.uv;for(let i=0;i<a.count;i++)a.setXY(i,uv[0]+a.getX(i)*(uv[2]-uv[0]),uv[1]+a.getY(i)*(uv[3]-uv[1]));return g}
function sign(text,w,h,x,y,z,ry,sty,sub){bput(M.sign,signG(w,h,signUV(text,sty,sub)),MX(x,y,z,ry))}
/* canvas painted panels (fake CBI backdrop, 1930 screen, poster) */
function panel(draw,w,h,cw=512,ch=256,emis=.0){const c=document.createElement("canvas");c.width=cw;c.height=ch;draw(c.getContext("2d"),cw,ch);const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;
 return new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshStandardMaterial({map:t,emissiveMap:t,emissive:new T.Color(1,1,1),emissiveIntensity:emis,roughness:.7}))}

/* ---------------- buildings: plastered Indian houses, shops, roof tanks, balconies ---------------- */
const SHOPS=["Adarsh Kirana Store","Gupta Medical","Shri Ganesh Mobile","Agarwal Sweets","New Fashion Tailors","Jai Maa Hardware","Soni Photo Studio","Raju Tea Stall","Baba Dhaba","Kisan Seed Store","Shiv Electricals","Modern Salon","Krishna Dairy","Mahavir Stationery","City Jewellers","Rahul Cyber Cafe"];
let shopI=0;
function bld(cx,cz,ry,w,d,fl,o={}){const BM=MX(cx,0,cz,ry),P=(mt,g,x,y,z,r=0,rx=0)=>bput(mt,g,BM.clone().multiply(MX(x,y,z,r,rx)));
 const wm=o.wall||M.walls[Math.floor(rnd()*M.walls.length)],Hh=fl*3.2+.4,f=d/2;
 if(!o.hollow)P(wm,boxG(w,Hh,d,3),0,Hh/2,0);if(!o.far)colRect(cx,cz,w,d,ry,Hh);
 P(M.plinth,boxG(w+.08,.55,d+.08,2),0,.275,0);
 const pt=.22,ph=.95;[[w,pt,0,f-pt/2],[w,pt,0,-f+pt/2],[pt,d,w/2-pt/2,0],[pt,d,-w/2+pt/2,0]].forEach(([a,b,x,z])=>P(wm,boxG(a,ph,b,3),x,Hh+ph/2,z));
 P(M.roof,boxG(w-.44,.08,d-.44,3),0,Hh+.04,0);
 for(let k=1;k<fl;k++)P(M.conc,boxG(w+.3,.16,.6,2),0,k*3.2+.1,f+.3);
 const n=Math.max(1,Math.floor((w-.6)/3));
 for(let k=o.shop||o.k0?1:0;k<fl;k++)for(let i=0;i<n;i++){const x=(i-(n-1)/2)*(w/n),y=k*3.2+1.75;if(k===0&&i===Math.floor(n/2)&&!o.noDoor)continue;
  P(M.frame,boxG(1.5,1.65,.12,1),x,y,f+.03);P(rnd()<(o.lit!=null?o.lit:.55)?M.winL:M.winD,new T.PlaneGeometry(1.24,1.38),x,y,f+.1);
  if(!o.far){P(M.conc,boxG(1.8,.08,.55,1),x,y+.98,f+.27);for(let b=-1;b<=1;b++)P(M.iron,boxG(.035,1.38,.035,1),x+b*.38,y,f+.15)}}
 /* side windows so corners never look blank */
 if(d>7&&!o.far)for(let k=o.k0||0;k<fl;k++)[-1,1].forEach(sd=>{const y=k*3.2+1.75;P(M.frame,boxG(.12,1.5,1.3,1),sd*(w/2+.03),y,f*.2);P(rnd()<.5?M.winL:M.winD,new T.PlaneGeometry(1.1,1.25),sd*(w/2+.1),y,f*.2,sd*Math.PI/2)});
 if(o.shop){const bays=Math.max(1,Math.floor(w/3.6));for(let i=0;i<bays;i++){const x=(i-(bays-1)/2)*(w/bays),bw=w/bays-.5;
   if(rnd()<.55){P(M.shopL,new T.PlaneGeometry(bw,2.5),x,1.3,f+.02);P(M.wood,boxG(bw*.9,.9,.5,1),x,.45,f+.3)}else P(M.shut,planeG(bw,2.6,2.6),x,1.35,f+.04)}
  const t=o.sign||SHOPS[shopI++%SHOPS.length];bput(M.sign,signG(w-.6,.78,signUV(t)),BM.clone().multiply(MX(0,2.98,f+.2)))}
 else if(!o.noDoor){P(M.frame,boxG(1.5,2.55,.14,1),0,1.27,f+.03);P(M.wood,boxG(1.2,2.3,.1,1),0,1.15,f+.09)}
 if(o.tank!==false&&rnd()<.78){const tx=(rnd()-.5)*(w-2.6),tz=(rnd()-.5)*(d-2.6);P(M.tank,new T.CylinderGeometry(.62,.62,1.3,18),tx,Hh+.71,tz);P(M.tank,new T.CylinderGeometry(.26,.3,.16,12),tx,Hh+1.44,tz)}
 if(o.rebar||wm===M.walls[6])for(const [a,b] of [[-1,-1],[1,-1],[-1,1],[1,1]])for(let r=0;r<3;r++)P(M.iron,new T.CylinderGeometry(.018,.018,1.4,4),a*(w/2-.35)+r*.12*-a,Hh+.95+.7,b*(f-.35));
 if(fl>=2&&(o.bal!=null?o.bal:rnd()<.45)){const bw=Math.min(w-1.2,4.6);P(M.conc,boxG(bw,.18,1.3,2),0,3.29,f+.65);P(M.iron,boxG(bw,.06,.06,1),0,4.3,f+1.27);
  for(let b=0;b<=Math.floor(bw/.32);b++)P(M.iron,boxG(.03,1,.03,1),-bw/2+b*.32,3.8,f+1.27)}
 if(!o.far&&rnd()<.18&&GLB.exterior_aircon_unit){const v=new T.Vector3(w/2+.3,fl>1?4.5:2.6,0).applyMatrix4(BM);prop("exterior_aircon_unit",v.x,v.y,v.z,ry+Math.PI/2,.7)}
 return {BM,P,Hh,wm}}

/* ---------------- street furniture ---------------- */
const LAMPS=[];/* lamp heads, for the night point-light pool */
function poleLine(pts,lampSide){for(let i=0;i<pts.length;i++){const [x,z,ax,az]=pts[i];
  wbox(M.pole,.26,8.6,.26,x,0,z,0,2);cols.push({x0:x-.25,x1:x+.25,z0:z-.25,z1:z+.25,top:8});
  bput(M.iron,boxG(1.9,.12,.12,1),MX(x,8.1,z,Math.atan2(az,ax)));
  if(i%2===0){const ry=Math.atan2(ax,az);prop("street_lamp_02",x+ax*.15,6.4,z+az*.15,ry,1.4);const hx=x+ax*1.25,hz=z+az*1.25;
   bput(glowMat(0xfff1c8),new T.SphereGeometry(.16,8,6),MX(hx,6.1,hz));LAMPS.push({x:hx,y:5.9,z:hz,g:glow(hx,6.05,hz,0xffc879,4.2,.0)})}
  if(i%5===2&&GLB.utility_box_01)prop("utility_box_01",x-ax*.4,4.2,z-az*.4,Math.atan2(ax,az),1);
  if(i>0){const [px,pz]=pts[i-1],ll=Math.hypot(x-px,z-pz),nx=-(z-pz)/ll,nz=(x-px)/ll;for(const off of [-.8,0,.8]){const curve=[];/* three sagging wires */
    const a=new T.Vector3(px+nx*off,8.15,pz+nz*off),b=new T.Vector3(x+nx*off,8.15,z+nz*off);
    for(let t=0;t<=8;t++){const p=a.clone().lerp(b,t/8);p.y-=Math.sin(t/8*Math.PI)*.75;curve.push(p)}
    bput(M.wire,new T.TubeGeometry(new T.CatmullRomCurve3(curve),12,.022,3,false),new T.Matrix4())}}}}
function tree(x,z,s=1){bput(M.bark,new T.CylinderGeometry(.16*s,.3*s,3.4*s,7),MX(x,1.7*s,z));
 for(let i=0;i<2;i++)bput(M.bark,new T.CylinderGeometry(.06*s,.12*s,2*s,5),MX(x,3.2*s,z,rnd()*6,.7,0));
 const n=5+Math.floor(rnd()*3);for(let i=0;i<n;i++){const a=i/n*6.283+rnd(),r=(i?1.2:0)*s,g=new T.IcosahedronGeometry(1.35*s,1),p=g.attributes.position;
  for(let j=0;j<p.count;j++){const X=p.getX(j),Y=p.getY(j),Z=p.getZ(j),h=Math.sin(X*12.9+Y*78.2+Z*37.7)*43758.5,k=1+((h-Math.floor(h))-.5)*.45;p.setXYZ(j,X*k,Y*k*.78,Z*k)}g.computeVertexNormals();
  bput(rnd()<.5?M.leaf1:M.leaf2,g,MX(x+Math.cos(a)*r,(3.9+rnd()*1.1)*s,z+Math.sin(a)*r,rnd()*6))}
 treeCols.push([x,z,.35*s])}
/* soft additive glow sprite: lamps, sirens, screens */
const GT=(()=>{const c=document.createElement("canvas");c.width=c.height=64;const x=c.getContext("2d"),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,"rgba(255,255,255,1)");g.addColorStop(.25,"rgba(255,255,255,.5)");g.addColorStop(1,"rgba(255,255,255,0)");x.fillStyle=g;x.fillRect(0,0,64,64);return new T.CanvasTexture(c)})();
function glow(x,y,z,col,s=3,o=.9,par=scene){const sp=new T.Sprite(new T.SpriteMaterial({map:GT,color:col,transparent:true,opacity:o,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false}));sp.position.set(x,y,z);sp.scale.set(s,s,1);par.add(sp);return sp}
function label(txt,col="#fff",bg="rgba(15,12,9,.72)",sc=1){const c=document.createElement("canvas"),x=c.getContext("2d"),f="600 60px Teko, Hind, sans-serif";x.font=f;
 const w=Math.ceil(x.measureText(txt).width)+44;c.width=w;c.height=88;x.font=f;x.fillStyle=bg;x.fillRect(0,0,w,88);x.fillStyle=col;x.textBaseline="middle";x.fillText(txt,22,50);
 const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.minFilter=T.LinearFilter;const s=new T.Sprite(new T.SpriteMaterial({map:t,transparent:true,toneMapped:false,fog:false}));s.scale.set(w/88*1.6*sc,1.6*sc,1);return s}
/* police jeep: white body, blue stripe, red-blue light bar that flashes */
const JEEPS=[];
function jeep(x,z,ry,par=scene,army){const g=new T.Group(),b=(w,h,d,m,px,py,pz)=>{const o=new T.Mesh(new T.BoxGeometry(w,h,d),m);o.position.set(px,py,pz);o.castShadow=o.receiveShadow=true;g.add(o);return o};
 const wh=sm(army?0x4f5a2e:0xf1f1ee,army?.75:.35,army?0:.3),bl=sm(army?0x3b4322:0x1d4ed8,.5,.2),gl=new T.MeshStandardMaterial({color:lin(0x0b1218),roughness:.05,metalness:.9});
 b(2,.9,4.4,wh,0,.95,0);b(1.92,.95,2.6,wh,0,1.85,.35);b(2.02,.22,4.42,bl,0,1.05,0);b(1.8,.62,.06,gl,0,1.95,-.96);[-1,1].forEach(s=>b(.06,.55,2.2,gl,s*.97,1.95,.4));
 b(2.04,.18,.25,sm(0x222222,.6),0,.62,-2.2);b(2.04,.18,.25,sm(0x222222,.6),0,.62,2.2);
 [[-1,-1.4],[1,-1.4],[-1,1.4],[1,1.4]].forEach(([a,c])=>{const w=new T.Mesh(new T.CylinderGeometry(.44,.44,.36,16),sm(0x111111,.9));w.rotation.z=Math.PI/2;w.position.set(a*.98,.44,c);w.castShadow=true;g.add(w)});
 const r=b(.6,.18,.34,glowMat(0xff2222),-.34,2.42,.4),blu=b(.6,.18,.34,glowMat(0x2255ff),.34,2.42,.4);b(.5,.3,.05,glowMat(0xfff3c4),-.62,1.05,-2.23);b(.5,.3,.05,glowMat(0xfff3c4),.62,1.05,-2.23);
 const lbl=label(army?"Army":"Police","#fff",army?"rgba(59,67,34,.92)":"rgba(29,78,216,.9)",.2);lbl.position.set(0,1.25,2.32);g.add(lbl);
 g.position.set(x,0,z);g.rotation.y=ry;par.add(g);const gr=glow(-.34,2.5,.4,0xff2a2a,7,0,g),gb=glow(.34,2.5,.4,0x2a5bff,7,0,g);
 const o={g,r,bl:blu,gr,gb,army,col:{x0:x-2.3,x1:x+2.3,z0:z-2.3,z1:z+2.3,top:2.4}};if(army){gr.visible=gb.visible=false;r.material=blu.material=sm(0x2b2f1c,.6)}cols.push(o.col);JEEPS.push(o);return o}
/* auto-rickshaw (parked, decorative) */
function auto(x,z,ry){const g=new T.Group(),Y=sm(0xd9b310,.45,.2),Gn=sm(0x1f6b3a,.45,.2),K=sm(0x111111,.7),b=(w,h,d,m,px,py,pz)=>{const o=new T.Mesh(new T.BoxGeometry(w,h,d),m);o.position.set(px,py,pz);o.castShadow=true;g.add(o)};
 b(1.3,.5,2.4,Gn,0,.6,0);b(1.36,.08,2.3,K,0,1.75,.1);b(.08,.95,.08,K,-.62,1.25,1.15);b(.08,.95,.08,K,.62,1.25,1.15);b(1.1,.9,.6,Y,0,1.25,-.95);b(1,.5,.05,sm(0x0b1218,.1,.8),0,1.45,-1.26);b(1.2,.55,.6,K,0,1.05,.85);
 [[0,-1.15],[-.6,.8],[.6,.8]].forEach(([a,c])=>{const w=new T.Mesh(new T.CylinderGeometry(.28,.28,.18,14),K);w.rotation.z=Math.PI/2;w.position.set(a,.28,c);g.add(w)});
 g.position.set(x,0,z);g.rotation.y=ry;scene.add(g);colRect(x,z,1.5,2.6,ry,1.9)}
function board(x,z,ry,lines,col){const p=panel((k,w,h)=>{const gr=k.createLinearGradient(0,0,0,h);gr.addColorStop(0,"#06202a");gr.addColorStop(1,"#0b3b4a");k.fillStyle=gr;k.fillRect(0,0,w,h);
  k.strokeStyle=col;k.lineWidth=8;k.strokeRect(8,8,w-16,h-16);k.fillStyle=col;k.textAlign="center";k.textBaseline="middle";k.font="700 120px Teko, sans-serif";k.fillText(lines[0],w/2,104);k.font="600 40px Hind, sans-serif";k.fillStyle="#e0f7ff";k.fillText(lines[1],w/2,196)},7,3.5,512,256,.15);
 const g=new T.Group();p.position.y=5;g.add(p);EMIS.push(p.material);
 const bk=new T.Mesh(boxG(7.4,3.9,.3,2),M.iron);bk.position.set(0,5,-.2);g.add(bk);[-3,3].forEach(px=>{const q=new T.Mesh(new T.CylinderGeometry(.14,.14,3.3,8),M.iron);q.position.set(px,1.6,-.2);q.castShadow=true;g.add(q)});
 g.position.set(x,0,z);g.rotation.y=ry;scene.add(g);return g}
const EMIS=[];/* panels whose glow follows the time of day */

/* ---------------- characters: one rigged CC0 human, dressed per role ---------------- */
const SKIN=[0x8d5b3d,0x9c6849,0x7b4b30,0xa77452,0x86553a];
const CS=.37;/* metres per model unit */
function prepChar(g){const an={};g.animations.forEach(a=>{an[a.name.replace(/^.*\|/,"").replace(/^Man_/,"")]=a});CHR={src:g.scene,an}}
function mkChar(o){const g=new T.Group(),ch={g,o,mx:null,act:null,cur:"",B:{},head:null};
 if(!CHR){const b=new T.Mesh(new T.CylinderGeometry(.24,.22,1.3,10),sm(o.shirt||0x888888));b.position.y=1;b.castShadow=true;g.add(b);
  const h=new T.Mesh(new T.SphereGeometry(.15,12,10),sm(o.skin||SKIN[0]));h.position.y=1.8;g.add(h);ch.head=h;ch.play=()=>{};ch.tick=()=>{};return ch}
 const m=T.SkeletonUtils.clone(CHR.src),s=CS*(o.f?.95:1)*(o.sc||1);m.scale.setScalar(s);g.add(m);
 const cm={Shirt:o.shirt||0x6b7c8f,Skin:o.skin||SKIN[0],Pants:o.pants||0x2f3440,Hair:o.hair||0x15110e,Socks:o.shoes||0x1a1410};
 m.traverse(x=>{if(x.isMesh){x.frustumCulled=false;x.castShadow=true;x.receiveShadow=true;const mt=x.material.clone();if(cm[mt.name]!=null){mt.color=lin(cm[mt.name])}mt.roughness=mt.name==="Skin"?.62:.85;mt.metalness=0;mt.flatShading=false;x.material=mt}if(x.isBone)ch.B[x.name]=x});
 ch.head=ch.B.Head;m.updateMatrixWorld(true);
 const at=(bn,mesh,x=0,y=0,z=0)=>{const b=ch.B[bn];if(!b)return;const ws=new T.Vector3();b.getWorldScale(ws);const k=1/ws.x;mesh.scale.multiplyScalar(k);mesh.position.set(x*k,y*k,z*k);mesh.castShadow=true;b.add(mesh);return mesh};
 /* full-length trousers over the model's shorts */
 const pm2=sm(cm.Pants,.9);[["UpperLegL",.32,.088,.07],["LowerLegL",.49,.07,.052],["UpperLegR",.32,.088,.07],["LowerLegR",.49,.07,.052]].forEach(([b,L,r0,r1])=>{const c=new T.Mesh(new T.CylinderGeometry(r0,r1,L,10),pm2);at(b,c,0,L/2,0)});
 if(o.f){const hr=sm(o.hair||0x120d0b,.7);at("Head",new T.Mesh(new T.SphereGeometry(.085,12,10),hr),0,.1,-.11);const br=new T.Mesh(new T.CylinderGeometry(.04,.025,.42,8),hr);at("Head",br,0,-.12,-.12);
  const kc=new T.Mesh(new T.CylinderGeometry(.17,.25,.62,16,1,true),new T.MeshStandardMaterial({color:lin(o.shirt||0xcc3366),roughness:.85,side:T.DoubleSide}));at("Hips",kc,0,-.2,0);
  if(o.dupatta){const du=new T.Mesh(new T.BoxGeometry(.5,.06,.12),sm(o.dupatta,.85));du.rotation.z=.7;at("Torso",du,0,.18,.08)}}
 if(o.cap){const cp=new T.Mesh(new T.CylinderGeometry(.115,.12,.09,16),sm(o.cap,.7));at("Head",cp,0,.2,0);const pk=new T.Mesh(new T.BoxGeometry(.2,.015,.1),sm(0x111111,.4));at("Head",pk,0,.16,.12)}
 if(o.belt){const bt=new T.Mesh(new T.CylinderGeometry(.165,.165,.05,16),sm(0x3a2412,.5));at("Hips",bt,0,.05,0)}
 if(o.headset){const hs=new T.Mesh(new T.TorusGeometry(.11,.012,6,16,Math.PI),sm(0x111111,.5));at("Head",hs,0,.08,0)}
 if(o.phone){const ph=new T.Group();ph.add(new T.Mesh(new T.BoxGeometry(.075,.15,.012),sm(0x0d0d0f,.3,.5)));const sc=new T.Mesh(new T.PlaneGeometry(.066,.135),glowMat(0x9fe3ff));sc.position.z=.007;ph.add(sc);at("PalmR",ph,0,.07,.03);ph.visible=false;ch.phone=ph}
 ch.mx=new T.AnimationMixer(m);
 ch.play=(n,fade=.3,once)=>{if(ch.cur===n)return;const c=CHR.an[n];if(!c)return;const a=ch.mx.clipAction(c);a.reset();a.setLoop(once?T.LoopOnce:T.LoopRepeat);a.clampWhenFinished=!!once;a.fadeIn(fade).play();if(ch.act&&ch.act!==a)ch.act.fadeOut(fade);ch.act=a;ch.cur=n};
 ch.tick=dt=>ch.mx.update(dt);ch.play(o.anim||"Idle",0);ch.mx.update(Math.random());return ch}
const LOOKS={
 police:{shirt:0xb39a62,pants:0xa38b55,skin:SKIN[2],cap:0x8a7448,belt:1},
 police2:{f:1,shirt:0xb39a62,pants:0xa38b55,skin:SKIN[1],hair:0x0e0b09,belt:1},
 girl:{f:1,shirt:0xc7365f,pants:0xf0e2cc,skin:SKIN[3],dupatta:0xf2c14e},
 old:{shirt:0xefede6,pants:0xe8e4da,skin:SKIN[0],hair:0xb9b6b0,sc:.97,anim:"Sitting"},
 army:{shirt:0x5b6236,pants:0x4b5320,skin:SKIN[2],cap:0x3f4626,belt:1},
 wife:{f:1,shirt:0x9d174d,pants:0xfbcfe8,skin:SKIN[1],dupatta:0xfde68a},
 aunty:{f:1,shirt:0x0e7490,pants:0x164e63,skin:SKIN[0],dupatta:0xfef3c7},
 boy:{shirt:0x2563eb,pants:0x1e293b,skin:SKIN[3],hair:0x0d0a08},
 guard:{shirt:0x1e3a8a,pants:0x111827,skin:SKIN[4],cap:0x111827,belt:1}};
const INT=[],NPCS={},PB={};
let HQ=null,SHUT=null,BARR=[],FAN=null,ROCK=null,RAIDJ=[],FIRE=null,SCAM=[],INTRO=null;

/* ---------------- build the town ---------------- */
function nearRoadCross(x,z,skip){return ROADS.some((r,i)=>{if(i===skip)return false;const [x0,z0,x1,z1,w]=r,hz=z0===z1;
 return hz?(Math.abs(z-z0)<w/2+9&&x>Math.min(x0,x1)-1&&x<Math.max(x0,x1)+1):(Math.abs(x-x0)<w/2+9&&z>Math.min(z0,z1)-1&&z<Math.max(z0,z1)+1)})}
const RES=[[70,108,52,84],[-106,-82,-26,-6],[-56,-26,-74,-48],[-74,-52,-74,-48],[-52,-26,52,74],[26,56,52,76],[50,76,-112,-92],[-76,-24,10,42],[-10,10,-10,10]];/* reserved x0,x1,z0,z1 */
const inRes=(x,z,m=0)=>RES.some(r=>x>r[0]-m&&x<r[1]+m&&z>r[2]-m&&z<r[3]+m);
function buildWorld(){mkMats();
 /* ground, park, distant skyline */
 bput(M.dirt,planeG(900,900,5),MX(0,0,0,0,-Math.PI/2));
 bput(M.grass,planeG(PARK[1]-PARK[0],PARK[3]-PARK[2],4),MX((PARK[0]+PARK[1])/2,.03,(PARK[2]+PARK[3])/2,0,-Math.PI/2));
 /* the city goes on beyond the colony: rings of houses that fade into the haze */
 for(let i=0;i<120;i++){const a=rnd()*6.283,r=128+rnd()*110,x=Math.cos(a)*r,z=Math.sin(a)*r;if(Math.abs(x)<BND+6&&Math.abs(z)<BND+6)continue;bld(x,z,Math.round(rnd()*4)*Math.PI/2,8+rnd()*8,9+rnd()*5,1+Math.floor(rnd()*4),{lit:.5,far:1})}
 /* roads, centre lines, zebra crossing, raised footpaths with painted kerbs */
 const KERB=new T.MeshStandardMaterial({map:(()=>{const c=document.createElement("canvas");c.width=64;c.height=8;const k=c.getContext("2d");k.fillStyle="#e2b51c";k.fillRect(0,0,32,8);k.fillStyle="#1b1b1b";k.fillRect(32,0,32,8);const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.encoding=T.sRGBEncoding;return t})(),roughness:.7});
 const paint=sm(0xe9e4d6,.6);
 ROADS.forEach(([x0,z0,x1,z1,w],i)=>{const hz=z0===z1,L=hz?Math.abs(x1-x0):Math.abs(z1-z0),cx=(x0+x1)/2,cz=(z0+z1)/2;
  bput(M.road,planeG(hz?L:w,hz?w:L,7),MX(cx,.02+i*.004,cz,0,-Math.PI/2));
  if(w>=8)for(let t=-L/2+3;t<L/2-3;t+=6){const x=hz?cx+t:cx,z=hz?cz:cz+t;if(nearRoadCross(x,z,i))continue;bput(paint,new T.PlaneGeometry(hz?2.6:.16,hz?.16:2.6),MX(x,.045,z,0,-Math.PI/2))}
  if(i===0||i===1||i===3)[-1,1].forEach(sd=>{const off=w/2+1.25,segs=[];let a=-L/2,cut=[];
   ROADS.forEach((r,j)=>{if(j===i)return;const [a0,b0,a1,b1,ww]=r,rh=b0===b1;if(rh===hz)return;const c=hz?a0:b0,lo=Math.min(hz?b0:a0,hz?b1:a1),hi=Math.max(hz?b0:a0,hz?b1:a1),line=(hz?cz:cx)+sd*off;
    if(line>lo-1.3&&line<hi+1.3)cut.push([c-(hz?cx:cz)-ww/2-1.3,c-(hz?cx:cz)+ww/2+1.3])});
   cut.sort((p,q)=>p[0]-q[0]);for(const c of cut){if(c[0]>a)segs.push([a,c[0]]);a=Math.max(a,c[1])}if(a<L/2)segs.push([a,L/2]);
   segs.forEach(([s0,s1])=>{const l=s1-s0;if(l<1)return;const m=(s0+s1)/2,x=hz?cx+m:cx+sd*off,z=hz?cz+sd*off:cz+m;
    bput(M.walk,boxG(hz?l:2.5,.16,hz?2.5:l,2),MX(x,.08,z));const kx=hz?x:x-sd*1.18,kz=hz?z-sd*1.18:z;bput(KERB,boxG(hz?l:.16,.2,hz?.16:l,2),MX(kx,.1,kz));
    PLAT.push(hz?[x-l/2,x+l/2,z-1.25,z+1.25,.16]:[x-1.25,x+1.25,z-l/2,z+l/2,.16])})})});
 for(let k=-3;k<=3;k++){bput(paint,new T.PlaneGeometry(.55,3.2),MX(k*1.1,.05,8.4,0,-Math.PI/2));bput(paint,new T.PlaneGeometry(3.2,.55),MX(-7.8,.05,k*1.1,0,-Math.PI/2))}
 /* rows of houses and shops along every road */
 ROADS.forEach(([x0,z0,x1,z1,w],i)=>{const hz=z0===z1,lo=Math.min(hz?x0:z0,hz?x1:z1),hi=Math.max(hz?x0:z0,hz?x1:z1),alley=i===4,main=i===0||i===3;
  [-1,1].forEach(sd=>{let t=lo+(alley?6:8);while(t<hi-6){const bw=alley?7+rnd()*4:7+rnd()*6,bd=alley?9+rnd()*3:10+rnd()*5,set=w/2+(main||i===1?2.9:1.4)+bd/2;
   const m=t+bw/2,x=hz?m:(x0+sd*set),z=hz?(z0+sd*set):m,ry=hz?(sd>0?Math.PI:0):(sd>0?-Math.PI/2:Math.PI/2);
   const fw=hz?bw:bd,fd=hz?bd:bw;
   if(Math.abs(x)>BND-4||Math.abs(z)>BND-4||nearRoadCross(x,z,i)||inRes(x,z,1)||cols.some(c=>x+fw/2>c.x0-.6&&x-fw/2<c.x1+.6&&z+fd/2>c.z0-.6&&z-fd/2<c.z1+.6)||(x>PARK[0]-fw/2&&x<PARK[1]+fw/2&&z>PARK[2]-fd/2&&z<PARK[3]+fd/2)){t+=3;continue}
   const fl=alley?1+Math.floor(rnd()*2):1+Math.floor(rnd()*3.4);
   bld(x,z,ry,bw,bd,fl,{shop:main&&rnd()<.75,wall:alley?(rnd()<.5?M.dirty:M.peel):null,lit:alley?.25:.55});t+=bw+.4+rnd()*1.5}})});
 /* electricity poles with sagging wires and street lamps (street-side, facing the road) */
 const PL1=[],PL2=[],PL3=[];for(let x=-104;x<=104;x+=26){if(Math.abs(x)<8)continue;PL1.push([x,-6.3,0,1]);PL2.push([x+13,56.4,0,-1])}
 for(let x=-104;x<=-6;x+=24)PL3.push([x,-44.2,0,-1]);
 poleLine(PL1);poleLine(PL2);poleLine(PL3);poleLine([[-6.3,-100,1,0],[-6.3,-76,1,0],[-6.3,-52,1,0],[6.3,24,-1,0],[6.3,48,-1,0],[6.3,76,-1,0],[6.3,100,-1,0]]);
 poleLine([[65.4,-14,-1,0],[65.4,-38,-1,0],[65.4,-62,-1,0],[65.4,-84,-1,0]]);
 /* trees in the park, along roads and in yards */
 for(let i=0;i<26;i++){const x=PARK[0]+2+rnd()*(PARK[1]-PARK[0]-4),z=PARK[2]+2+rnd()*(PARK[3]-PARK[2]-4);if(Math.abs(z-26)<2)continue;tree(x,z,.85+rnd()*.5)}
 [[-78,-6.6],[-60,-6.6],[38,-6.6],[84,-6.6],[-96,44],[18,44],[74,44],[7.2,-30],[-7.2,70],[-7.2,92]].forEach(([x,z])=>{if(!cols.some(c=>x>c.x0-1&&x<c.x1+1&&z>c.z0-1&&z<c.z1+1))tree(x,z,.9+rnd()*.4)});
 /* park: path, benches, a tea stall by the road (Raju's) */
 bput(M.walk,boxG(PARK[1]-PARK[0]-2,.05,2.2,2),MX((PARK[0]+PARK[1])/2,.025,26));
 for(const bx of [-66,-50,-34])wbox(M.wood,2,.1,.5,bx,.45,24.4,0,1),wbox(M.iron,.08,.45,.45,bx-.9,0,24.4,0,1),wbox(M.iron,.08,.45,.45,bx+.9,0,24.4,0,1),wbox(M.wood,2,.5,.08,bx,.5,24.1,0,1);
 {const x=-30,z=9.5;for(const [a,b] of [[-1.6,-1],[1.6,-1],[-1.6,1],[1.6,1]])wbox(M.iron,.08,2.6,.08,x+a,0,z+b,0,1);bput(M.tin,boxG(3.8,.05,2.8,2),MX(x,2.65,z,0,.08));wbox(M.wood,2.4,.95,.7,x,0,z-.4,0,1,true);
  prop("barrel_stove",x+.8,.95,z-.4,0,.55);prop("plastic_monobloc_chair_01",x-1.2,0,z+1.6,2.6);prop("plastic_monobloc_chair_01",x+1.3,0,z+1.7,3.6);sign("Raju Tea Stall",2.6,.6,x,2.35,z-1.42,0,SSTY[3]);
  FIRE=[glow(x+.8,1.6,z-.4,0xff8a3a,1.4,.6)]}
 auto(-24,6.4,1.57);auto(30,-6.2,-1.57);prop("covered_car",-14,0,-6.4,Math.PI/2);prop("covered_car",50,0,6.5,-Math.PI/2);colRect(-14,-6.4,4.4,2,0,1.4);colRect(50,6.5,4.4,2,0,1.4);
 buildHome();buildNeighbor();buildPolice();buildCell();buildHQ();buildArmy();buildBank();
 bflush();SIGN.tex.needsUpdate=true;
 /* place markers: a tall light pillar in the hint colour, a ring and a floating arrow */
 for(const k in PLC){const [x,z]=PLC[k],c=PCOLR[k],g=new T.Group();
  const pil=new T.Mesh(new T.CylinderGeometry(.5,.5,60,12,1,true),new T.MeshBasicMaterial({color:c,transparent:true,opacity:.16,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,toneMapped:false}));pil.position.y=30;g.add(pil);
  const ring=new T.Mesh(new T.RingGeometry(1.2,1.45,40),new T.MeshBasicMaterial({color:c,transparent:true,opacity:.85,depthWrite:false,side:T.DoubleSide,toneMapped:false}));ring.rotation.x=-Math.PI/2;ring.position.y=.2;g.add(ring);
  const ar=new T.Mesh(new T.ConeGeometry(.35,.7,4),new T.MeshBasicMaterial({color:c,toneMapped:false}));ar.rotation.x=Math.PI;ar.position.y=3.3;g.add(ar);g.userData={ring,ar};
  g.position.set(x,H(x,z),z);scene.add(g);g.visible=false;PB[k]=g}
 /* clue files: a glowing folder with a ring */
 CRATES.forEach((c,i)=>{const g=new T.Group(),y=H(c[0],c[1])+1.3;
  const f=new T.Mesh(new T.BoxGeometry(.95,1.25,.08),new T.MeshStandardMaterial({color:lin(0xe8c27a),roughness:.7,emissive:lin(0x7a5414),emissiveIntensity:.6}));g.add(f);
  const st=new T.Mesh(new T.BoxGeometry(.6,.12,.1),glowMat(0xb91c1c));st.position.y=.25;g.add(st);const ln=new T.Mesh(new T.BoxGeometry(.6,.05,.1),glowMat(0x3a2a10));ln.position.y=-.1;g.add(ln);
  g.position.set(c[0],y,c[1]);scene.add(g);const gl=glow(0,0,0,0xffc14e,2.6,.55,g);
  const lb=label("Clue "+(i+1),"#ffd166","rgba(15,12,9,.72)",.5);lb.position.set(c[0],y+1.4,c[1]);scene.add(lb);
  const ring=new T.Mesh(new T.RingGeometry(.9,1.05,32),new T.MeshBasicMaterial({color:0xffc14e,transparent:true,opacity:.8,side:T.DoubleSide,toneMapped:false}));ring.rotation.x=-Math.PI/2;ring.position.set(c[0],H(c[0],c[1])+.05,c[1]);scene.add(ring);
  INT.push({k:"crate",i,x:c[0],z:c[1],r:2.6,auto:1,t:"Pick up the clue file",act:()=>crateModal(i),meshes:[g,lb,ring],spin:g,beacon:ring})});
 setTime("sunset",true)}

/* Ramesh's home: tiled veranda with a ceiling fan, chairs, diya and a nameplate; compound wall with a gate */
function buildHome(){const x=-40,fz=-58;const b=bld(x,fz-5,0,12,10,2,{wall:M.walls[0],tank:true,bal:false,noDoor:false,lit:.9});
 wbox(M.tiles,12,.25,3.6,x,0,fz+1.8,0,1.2);PLAT.push([x-6,x+6,fz,fz+3.6,.25]);
 wbox(M.conc,12.4,.22,4,x,3.05,fz+1.9,0,2);[-5.8,5.8].forEach(dx=>wbox(M.paint,.32,2.8,.32,x+dx,.25,fz+3.4,0,1,true));
 FAN=prop("ceiling_fan",x+2,3.05,fz+1.8,0,1);const fl=new T.PointLight(0xffd9a0,0,9,2);fl.position.set(x+1,2.7,fz+1.6);scene.add(fl);LAMPS.push({x:x+1,y:2.7,z:fz+1.6,fixed:fl});
 prop("wall_clock",x+3.6,2.25,fz+.02,0,1.3);prop("planter_box_01",x-5,.25,fz+3,0,1);prop("planter_box_01",x+5,.25,fz+3,0,1);
 prop("plastic_monobloc_chair_01",x+2.2,.25,fz+1.6,.15);prop("plastic_monobloc_chair_01",x+3.6,.25,fz+1.4,-.4);prop("CoffeeTable_01",x+2.9,.25,fz+2.5,0,.7);prop("brass_diya_lantern",x-1.2,.25,fz+3.3,0,1.3);
 plate("home",1.4,.36,x-1.3,1.7,fz+.06,0,"#1c1917","#f5d08a");
 /* compound wall with a gate gap */
 const wz=fz+6.3;[[x-4.25,5.5],[x+4.25,5.5]].forEach(([cx,w])=>wbox(M.walls[0],w,1.25,.24,cx,0,wz,0,2,true));[-6.9,6.9].forEach(dx=>wbox(M.walls[0],.24,1.25,6.3,x+dx,0,fz+3.15,0,2,true));
 [-1.5,1.5].forEach(dx=>{wbox(M.paint,.45,1.7,.45,x+dx,0,wz,0,1,true)});for(let k=0;k<8;k++)wbox(M.iron,.03,1.2,.03,x-1.25+k*.18,.1,wz-.3+(k<4?0:0),0,1);
 wbox(M.iron,1.3,.05,.05,x-.6,1.25,wz-.3,0,1);
 INTRO={chair:[x+2.2,fz+1.6],stand:[x+1,fz+4.6]}}
/* Sharma ji's older house: peeling paint, a rocking chair on the porch */
function buildNeighbor(){const x=-64,fz=-57;bld(x,fz-4.5,0,10,9,1,{wall:M.peel,tank:true,lit:.8});
 wbox(M.conc,10,.22,3,x,0,fz+1.5,0,2);PLAT.push([x-5,x+5,fz,fz+3,.22]);wbox(M.tin,10.4,.08,3.4,x,2.85,fz+1.7,0,2);[-4.8,4.8].forEach(dx=>wbox(M.iron,.1,2.65,.1,x+dx,.2,fz+3.2,0,1,true));
 ROCK=new T.Group();ROCK.position.set(x,.22,fz+2.2);scene.add(ROCK);prop("Rockingchair_01",0,0,0,0,1,ROCK);plate("neighbor",1.6,.4,x+1.6,1.9,fz+.06,0,"#14532d","#fef3c7");
 prop("planter_box_01",x-3.5,.22,fz+2.6,0,.9);prop("old_tyre",x+4.3,.3,fz+3.6,1.2,1)}
/* police chowki: tin shed, desk, barricades, a jeep with a light bar */
function buildPolice(){const x=-40,fz=60.5;const b=bld(x,fz+4.5,Math.PI,14,9,1,{wall:M.walls[4],tank:true,noDoor:false,lit:.9});
 wbox(sm(0x9b1c1c,.7),14.06,.9,9.06,x,0,fz+4.5,0,2);sign("Police post",6,1.1,x,3.6,fz-.12,Math.PI,["#1e3a8a","#ffffff"],"Kotwali Police Station · Dial 112");
 wbox(M.tin,8,.06,4,x,2.7,fz-2,0,2);[-3.8,3.8].forEach(dx=>[-3.8,-.2].forEach(dz=>wbox(M.iron,.09,2.7,.09,x+dx,0,fz+dz,0,1)));
 prop("metal_office_desk",x,0,fz-2.1,Math.PI,1);prop("plastic_monobloc_chair_01",x+.7,0,fz-.5,Math.PI);prop("plastic_monobloc_chair_01",x-1.5,0,fz-3.5,.3);colRect(x,fz-2.1,2,1,0,.8);
 prop("security_light",x+5,2.6,fz-.05,Math.PI,1.4);
 [-9,-6.5].forEach(dx=>{prop("concrete_road_barrier",x+dx,0,fz-3.4,0,1.3);colRect(x+dx,fz-3.4,2,.6,0,1)});
 jeep(x+11,fz-6.4,Math.PI/2);
 const ps=panel((k,w,h)=>{k.fillStyle="#fef9c3";k.fillRect(0,0,w,h);k.fillStyle="#991b1b";k.font="700 52px Hind";k.textAlign="center";k.fillText("Beware!",w/2,62);k.fillStyle="#111";k.font="600 34px Hind";
  ["Police never do a","‘digital arrest’ on video call.","Asked for money? Call 1930"].forEach((l,i)=>k.fillText(l,w/2,120+i*46))},1.3,1.3,512,512,.05);ps.position.set(x-3.5,1.7,fz-.07);ps.rotation.y=Math.PI;scene.add(ps);EMIS.push(ps.material)}
/* cyber cell: white building with a glass front; desks, laptops and a 1930 screen visible inside */
function buildCell(){const x=40,fz=59.5,w=18,d=11,cz=fz+d/2;
 const up=bld(x,cz,Math.PI,w,d,2,{wall:M.stucco,hollow:true,noDoor:true,lit:.95,tank:true,k0:1});
 wbox(M.stucco,w,3.2,d,x,3.6,cz,0,3);wbox(M.stucco,w,3.6,.3,x,0,cz+d/2-.15,0,3);[-1,1].forEach(s=>wbox(M.stucco,.3,3.6,d,x+s*(w/2-.15),0,cz,0,3));
 wbox(M.tiles,w-.6,.06,d-.6,x,0,cz,0,1.2);wbox(M.paint,w-.6,.1,d-.6,x,3.5,cz,0,2);
 bput(M.glass,new T.PlaneGeometry(w-.6,3.4),MX(x,1.8,fz+.05,Math.PI));for(let k=-3;k<=3;k++)wbox(M.iron,.08,3.5,.08,x+k*2.85,0,fz+.05,0,1);
 sign("Cyber Cell",7,1.2,x,4.35,fz-.12,Math.PI,["#0f172a","#5eead4"],"Cyber Crime Helpline 1930");
 for(const [dx,dz] of [[-5,3],[0,3],[5,3],[-4,6.6],[4,6.6]]){prop("metal_office_desk",x+dx,0,fz+dz,Math.PI,.9);prop("classic_laptop",x+dx,.71,fz+dz-.05,Math.PI,.8);prop("modern_arm_chair_01",x+dx,0,fz+dz+1,Math.PI,.9)}
 for(const dx of [-5,0,5])prop("mounted_fluorescent_lights",x+dx,3.48,fz+4,0,1.2);
 const scr=panel((k,w,h)=>{k.fillStyle="#04131a";k.fillRect(0,0,w,h);k.fillStyle="#5eead4";k.font="700 150px Teko, sans-serif";k.textAlign="center";k.fillText("1930",w/2,160);k.fillStyle="#e0f7ff";k.font="600 40px Hind";k.fillText("Cyber fraud? Call now",w/2,222)},3,1.5,512,256,1.1);
 scr.position.set(x,1.9,fz+d-.4);scr.rotation.y=Math.PI;scene.add(scr);EMIS.push(scr.material);
 const il=new T.PointLight(0xdff3ff,0,14,2);il.position.set(x,3,fz+4);scene.add(il);LAMPS.push({x,y:3,z:fz+4,fixed:il,cool:1});
 board(x-12,fz-4.8,Math.PI+.35,["1930","Cyber helpline · 24x7"],"#62d3ea");
 prop("security_camera_01",x+w/2-.5,3.2,fz-.1,Math.PI,1.2)}
/* the scam call centre at the end of a dark alley: shutter down, entry barricaded until the raid */
function buildHQ(){const x=62,fz=-94,w=16,d=13,cz=fz-d/2;HQ=new T.Group();scene.add(HQ);
 bld(x,cz,0,w,d,2,{wall:M.dirty,hollow:true,noDoor:true,lit:.2,tank:true,bal:false,k0:1});
 wbox(M.dirty,w,3.5,d,x,3.3,cz,0,3);wbox(M.dirty,w,3.3,.3,x,0,cz-d/2+.15,0,3);[-1,1].forEach(s=>wbox(M.dirty,.3,3.3,d,x+s*(w/2-.15),0,cz,0,3));
 [-1,1].forEach(s=>wbox(M.dirty,(w-5.2)/2,3.3,.3,x+s*(w/4+1.3),0,fz-.15,0,3));wbox(M.dirty,5.2,.7,.3,x,2.6,fz-.15,0,2);wbox(M.dirty,w-.6,.06,d-.6,x,0,cz,0,2);
 cols.push({x0:x-w/2,x1:x+w/2,z0:fz-d,z1:fz-.5,top:7});
 SHUT=new T.Group();SHUT.position.set(x,2.6,fz+.06);scene.add(SHUT);{const sp=new T.Mesh(planeG(5.2,2.6,2.6),M.shut);sp.position.y=-1.3;sp.castShadow=sp.receiveShadow=true;SHUT.add(sp)}
 wbox(M.shut,5.3,.42,.42,x,2.6,fz+.12,0,1);
 /* inside: a fake 'CBI' studio built to scare people on video calls */
 const bd=panel((k,W,Hh)=>hqDraw(k,W,Hh,"cbi"),8,3,1024,384,.25);HQ.userData.art=bd;bd.position.set(x,1.65,fz-d+.35);HQ.add(bd);EMIS.push(bd.material);
 for(const dx of [-4.5,-1.5,1.5,4.5]){prop("metal_office_desk",x+dx,0,fz-6.5,0,.85,HQ);prop("classic_laptop",x+dx,.67,fz-6.4,0,.75,HQ);prop("plastic_monobloc_chair_01",x+dx,0,fz-7.55,0,1,HQ);const s=mkChar({shirt:[0x334155,0x7f1d1d,0x3f3f46,0x14532d][(dx+4.5)/3|0],pants:0x1f2937,skin:SKIN[((dx+6)|0)%5],headset:1,anim:"Sitting"});s.g.position.set(x+dx,0,fz-7.5);HQ.add(s.g);SCAM.push(s)}
 const tl=prop("mounted_fluorescent_lights",x,3.25,fz-5,0,1.2,HQ);const hl=new T.PointLight(0xc8e0ff,0,16,2);hl.position.set(x,2.9,fz-5);HQ.add(hl);HQ.userData.light=hl;
 prop("security_camera_01",x+3,3.1,fz+.1,0,1.2);prop("security_light",x-3.2,3.1,fz+.05,0,1.4);
 /* alley clutter */
 prop("barrel_stove",59.8,0,-70,0,1);FIRE.push(glow(59.8,1.1,-70,0xff7a2a,2.2,.8));colRect(59.8,-70,.7,.7,0,1);
 prop("old_tyre",64.3,.3,-58,1.4,1);prop("old_tyre",64.1,.3,-57.3,1.6,1);prop("metal_trash_can",60,0,-48,1.57,1);colRect(60,-48,.6,1.8,0,1);prop("covered_car",60.6,0,-30,0,.95);colRect(60.6,-30,2,4.6,0,1.4);
 for(const z of [-20,-45,-75])bput(M.wire,new T.TubeGeometry(new T.CatmullRomCurve3([new T.Vector3(58.5,6.2,z),new T.Vector3(62,5.4,z+1),new T.Vector3(65.5,6.4,z+2)]),8,.02,3,false),new T.Matrix4());
 /* barricade at the alley mouth */
 [[60.2,-7.4],[63.8,-7.4]].forEach(([bx,bz])=>BARR.push(prop("concrete_road_barrier",bx,0,bz,0,1.3)));BARR.col={x0:58.6,x1:65.4,z0:-8,z1:-6.8,top:2};cols.push(BARR.col);
 BARR.sign=label("No entry · Dead end","#fff","rgba(185,28,28,.92)",.6);BARR.sign.position.set(62,2.4,-7.4);scene.add(BARR.sign)}

/* house nameplates: each case has its own family */
const PLATES={};
function plate(k,w,h,x,y,z,ry,bg,fg){const p=panel(()=>{},w,h,384,96,.05);p.position.set(x,y,z);p.rotation.y=ry;scene.add(p);PLATES[k]={p,bg,fg};EMIS.push(p.material)}
function setPlate(k,txt){const P=PLATES[k];if(!P)return;const t=P.p.material.map,c=t.image,x=c.getContext("2d");x.fillStyle=P.bg;x.fillRect(0,0,c.width,c.height);x.strokeStyle=P.fg;x.lineWidth=5;x.strokeRect(6,6,c.width-12,c.height-12);
 x.fillStyle=P.fg;x.textAlign="center";x.textBaseline="middle";let s=58;do{x.font=`700 ${s}px Hind, sans-serif`;s-=4}while(x.measureText(txt).width>c.width-40&&s>20);x.fillText(txt,c.width/2,c.height/2+3);t.needsUpdate=true}
/* the gang's den looks different in every case: a painted backdrop on the back wall */
function hqDraw(k,W,Hh,kind){k.save();k.textAlign="center";k.textBaseline="middle";const cap=(t,y,c="#fff",s=.08)=>{k.font=`600 ${Hh*s|0}px Hind`;k.fillStyle=c;k.fillText(t,W/2,y)};
 if(kind==="honey"){k.fillStyle="#2a1622";k.fillRect(0,0,W,Hh);const nm=["Riya","Pooja","Neha","Simran","Kavya","Anu","Preeti","Sonam"];
  for(let i=0;i<8;i++){const x=60+i*(W-120)/7.6,y=Hh*.18+(i%2)*Hh*.26;k.fillStyle="#f9d6e4";k.fillRect(x,y,96,112);k.fillStyle=["#e0a0b8","#d6b48a","#c98f72","#e6c3a3"][i%4];k.beginPath();k.arc(x+48,y+46,26,0,7);k.fill();k.fillRect(x+18,y+76,60,36);
   k.fillStyle="#831843";k.font=`600 22px Hind`;k.fillText(nm[i],x+48,y+128);k.strokeStyle="#ef4444";k.lineWidth=5;k.beginPath();k.moveTo(x,y);k.lineTo(x+96,y+112);k.stroke()}
  cap("One man · eight ‘girls’ · all fake profiles",Hh*.84,"#fda4af")}
 else if(kind==="sext"){k.fillStyle="#140d1f";k.fillRect(0,0,W,Hh);k.strokeStyle="#f5f3ff";k.lineWidth=16;k.beginPath();k.arc(W*.22,Hh*.42,Hh*.24,0,7);k.stroke();
  for(let i=0;i<6;i++){const x=W*.42+(i%3)*W*.18,y=Hh*.12+Math.floor(i/3)*Hh*.33;k.fillStyle="#1f2937";k.fillRect(x,y,W*.16,Hh*.27);k.fillStyle="#6b21a8";k.filter="blur(6px)";k.fillRect(x+12,y+12,W*.16-24,Hh*.27-24);k.filter="none";k.fillStyle="#ef4444";k.font="700 26px Teko, sans-serif";k.fillText("● REC",x+44,y+26)}
  cap("Recorded video calls · blackmail files",Hh*.86,"#e9d5ff")}
 else if(kind==="deep"){k.fillStyle="#16a34a";k.fillRect(0,0,W*.42,Hh);k.fillStyle="#0b1220";k.fillRect(W*.42,0,W*.58,Hh);
  for(let i=0;i<2;i++){const x=W*.47+i*W*.26,y=Hh*.14;k.fillStyle="#111827";k.fillRect(x,y,W*.22,Hh*.5);k.strokeStyle="#22d3ee";k.lineWidth=2;const cx=x+W*.11,cy=y+Hh*.25;
   for(let a=0;a<12;a++){k.beginPath();k.ellipse(cx,cy,40+a*3,56,0,0,7);k.stroke()}for(let r=-3;r<=3;r++){k.beginPath();k.moveTo(cx-60,cy+r*14);k.lineTo(cx+60,cy+r*14);k.stroke()}}
  k.fillStyle="#fff";k.font=`700 ${Hh*.1|0}px Teko, sans-serif`;k.fillText("GREEN SCREEN",W*.21,Hh*.5);cap("AI face + fake voice = deepfake",Hh*.82,"#a5f3fc")}
 else if(kind==="voice"){k.fillStyle="#0c1a2b";k.fillRect(0,0,W,Hh);k.strokeStyle="#38bdf8";k.lineWidth=4;k.beginPath();for(let x=0;x<W;x+=4){const y=Hh*.4+Math.sin(x*.05)*Math.sin(x*.011)*Hh*.22;x?k.lineTo(x,y):k.moveTo(x,y)}k.stroke();
  k.fillStyle="#fbbf24";k.font=`700 ${Hh*.09|0}px Teko, sans-serif`;["“Papa… help me” · clone 1","Voice sample: a 30-second reel"].forEach((t,i)=>k.fillText(t,W/2,Hh*(.66+i*.1)));cap("AI voice clone lab",Hh*.14,"#7dd3fc",.1)}
 else if(kind==="otp"){k.fillStyle="#111827";k.fillRect(0,0,W,Hh);for(let i=0;i<24;i++){const x=40+(i%12)*(W-80)/12,y=Hh*.12+Math.floor(i/12)*Hh*.32;k.fillStyle="#0f172a";k.fillRect(x,y,60,104);k.fillStyle="#22c55e";k.fillRect(x+6,y+8,48,80);k.fillStyle="#052e16";k.font="700 18px Teko, sans-serif";k.fillText(String(100000+i*37717%899999).slice(0,6),x+30,y+48)}
  cap("Stolen WhatsApp accounts · OTP gang",Hh*.86,"#bbf7d0")}
 else if(kind==="apk"){k.fillStyle="#0b1f14";k.fillRect(0,0,W,Hh);for(let i=0;i<10;i++){const x=50+(i%5)*(W-100)/5,y=Hh*.1+Math.floor(i/5)*Hh*.34;k.fillStyle="#14532d";k.fillRect(x,y,W*.15,Hh*.26);k.fillStyle="#4ade80";k.beginPath();k.arc(x+W*.075,y+Hh*.1,22,Math.PI,0);k.fill();k.fillRect(x+W*.075-22,y+Hh*.1,44,30);k.fillStyle="#bbf7d0";k.font="700 20px Teko, sans-serif";k.fillText(".APK",x+W*.075,y+Hh*.21)}
  cap("Fake ‘salary calculator’ apps · stolen OTPs",Hh*.86,"#bbf7d0")}
 else if(kind==="spy"){k.fillStyle="#0a0f1c";k.fillRect(0,0,W,Hh);for(let i=0;i<6;i++){const x=W*.06+i*W*.15,y=Hh*.14;k.fillStyle="#1e293b";k.fillRect(x,y,W*.12,Hh*.5);k.fillStyle="#22c55e";k.beginPath();k.arc(x+W*.1,y+18,7,0,7);k.fill();k.strokeStyle="#38bdf8";k.lineWidth=3;k.beginPath();for(let j=0;j<W*.1;j+=3){const yy=y+Hh*.28+Math.sin((j+i*20)*.2)*Hh*.06;j?k.lineTo(x+8+j,yy):k.moveTo(x+8+j,yy)}k.stroke()}
  cap("Phones being listened to · mic, location, camera",Hh*.82,"#7dd3fc")}
 else if(kind==="fprof"){k.fillStyle="#2a1622";k.fillRect(0,0,W,Hh);const nm=["Simran","Jasleen","Priya","Simran","Jasleen","Priya"];for(let i=0;i<6;i++){const x=70+i*(W-140)/5.6,y=Hh*.18;k.fillStyle="#fce7f3";k.fillRect(x,y,110,130);k.fillStyle="#d9a07a";k.beginPath();k.arc(x+55,y+52,28,0,7);k.fill();k.fillStyle="#1c1210";k.fillRect(x+25,y+20,60,18);k.fillStyle="#be185d";k.fillRect(x+22,y+86,66,44);k.fillStyle="#831843";k.font="600 22px Hind";k.fillText(nm[i],x+55,y+150)}
  k.fillStyle="#fbbf24";k.font="700 30px Teko, sans-serif";k.fillText("▶ LOOP 0:06",W/2,Hh*.72);cap("One face, many names · a recorded video call",Hh*.86,"#fda4af")}
 else if(kind==="osint"){k.fillStyle="#101826";k.fillRect(0,0,W,Hh);const pts=[[.15,.3],[.3,.55],[.45,.25],[.6,.5],[.75,.3],[.88,.6],[.22,.7],[.68,.72]];k.strokeStyle="#ef4444";k.lineWidth=3;k.beginPath();pts.forEach((p,i)=>{i?k.lineTo(W*p[0],Hh*p[1]):k.moveTo(W*p[0],Hh*p[1])});k.stroke();
  pts.forEach(p=>{k.fillStyle="#fef3c7";k.fillRect(W*p[0]-34,Hh*p[1]-26,68,52);k.fillStyle="#ef4444";k.beginPath();k.arc(W*p[0],Hh*p[1]-26,7,0,7);k.fill()});cap("A map built from soldiers' public posts · 325 requests",Hh*.9,"#fde68a")}
 /* any other hideout: {bg, col, icon, title, lines:[…]} from the case, a wall of the gang's fake material */
 else if(kind&&typeof kind==="object"){k.fillStyle=kind.bg||"#1a1020";k.fillRect(0,0,W,Hh);const ln=kind.lines||[];
  for(let i=0;i<6;i++){const x=W*.05+(i%3)*W*.31,y=Hh*.08+Math.floor(i/3)*Hh*.3;k.fillStyle="#f8fafc14";k.fillRect(x,y,W*.28,Hh*.25);k.fillStyle=kind.col||"#fca5a5";
   k.font=`700 ${Hh*.1|0}px Hind, sans-serif`;k.fillText(kind.icon||"⚠",x+W*.14,y+Hh*.09);k.font=`600 ${Hh*.045|0}px Hind`;k.fillStyle="#f1f5f9";k.fillText(ln[i%Math.max(1,ln.length)]||"",x+W*.14,y+Hh*.19)}
  cap(kind.title||"",Hh*.85,kind.col||"#fca5a5")}
 else{k.fillStyle="#13284a";k.fillRect(0,0,W,Hh);k.fillStyle="#ff9933";k.fillRect(0,0,W*.18,Hh);k.fillStyle="#138808";k.fillRect(W*.82,0,W*.18,Hh);
  k.strokeStyle="#e8c35a";k.lineWidth=10;k.beginPath();k.arc(W/2,Hh*.42,Hh*.25,0,7);k.stroke();k.fillStyle="#e8c35a";k.font=`700 ${Hh*.16|0}px Teko, sans-serif`;k.fillText("C B I",W/2,Hh*.47);
  cap("‘Central Investigation’ (fake set)",Hh*.85)}
 k.restore()}
function hqArt(kind){const p=HQ&&HQ.userData.art;if(!p)return;const t=p.material.map,c=t.image;hqDraw(c.getContext("2d"),c.width,c.height,kind);t.needsUpdate=true}
/* army unit (Honey Trap): compound wall, boom gate, sentry post, flag, barracks */
let BOOM=null,FLAG=null;
function buildArmy(){const x=88,fz=58.6,ol=sm(0x4b5320,.8),wh=sm(0xf1efe6,.7);
 [[78.25,13.5],[97.75,13.5]].forEach(([cx,w])=>{wbox(M.stucco,w,1.9,.32,cx,0,fz,0,2,true);wbox(ol,w,.18,.36,cx,1.9,fz,0,1)});
 [-1,1].forEach(s=>{wbox(M.stucco,.32,1.9,24,x+s*16,0,fz+12,0,2,true);wbox(ol,.36,.18,24,x+s*16,1.9,fz+12,0,1)});wbox(M.stucco,32,1.9,.32,x,0,fz+24,0,2,true);
 [-3.2,3.2].forEach(dx=>{wbox(wh,.7,2.8,.7,x+dx,0,fz,0,1,true);wbox(ol,.8,.2,.8,x+dx,2.8,fz,0,1)});
 sign("Military area · No entry",6.4,.7,x,3.4,fz-.4,Math.PI,["#3b4322","#fef3c7"]);wbox(M.iron,6.8,.12,.12,x,3.02,fz-.3,0,1);
 BOOM=new T.Group();BOOM.position.set(x-2.9,1,fz-.5);scene.add(BOOM);for(let i=0;i<6;i++){const b=new T.Mesh(new T.BoxGeometry(.98,.12,.12),i%2?wh:sm(0xb91c1c,.5));b.position.x=.5+i;b.castShadow=true;BOOM.add(b)}
 /* sentry post with sandbags */
 const sb=sm(0xa89a6a,.95);for(let r=0;r<3;r++)for(let i=0;i<7;i++){const a=-1.3+i*.43+(r%2)*.2,bx=x-6.2+Math.cos(a)*1.3,bz=fz-1.6+Math.sin(a)*1.3;bput(sb,boxG(.62,.26,.36,1),MX(bx,.13+r*.26,bz,-a+Math.PI/2))}
 colRect(x-6.2,fz-1.2,2.6,1.6,0,.8);wbox(ol,1.6,2.5,1.6,x+6.4,0,fz+1.4,0,1,true);bput(M.tin,boxG(2.1,.06,2.1,2),MX(x+6.4,2.55,fz+1.4,0,.08));
 /* parade ground path lined with whitewashed stones, flag pole, barracks */
 for(let z=fz+1.5;z<fz+8.6;z+=1.1)[-1.5,1.5].forEach(dx=>bput(wh,boxG(.32,.22,.22,1),MX(x+dx,.11,z)));
 bput(wh,new T.CylinderGeometry(.06,.09,9,10),MX(x-7,4.5,fz+6));bput(ol,boxG(1.6,.5,1.6,1),MX(x-7,.25,fz+6));
 const fc=document.createElement("canvas");fc.width=192;fc.height=128;{const k=fc.getContext("2d");["#ff9933","#ffffff","#138808"].forEach((c,i)=>{k.fillStyle=c;k.fillRect(0,i*43,192,43)});k.strokeStyle="#000080";k.lineWidth=3;k.beginPath();k.arc(96,64,17,0,7);k.stroke();for(let i=0;i<24;i++){const a=i/24*6.283;k.beginPath();k.moveTo(96,64);k.lineTo(96+Math.cos(a)*17,64+Math.sin(a)*17);k.stroke()}}
 const ft=new T.CanvasTexture(fc);ft.encoding=T.sRGBEncoding;FLAG=new T.Mesh(new T.PlaneGeometry(2.1,1.4,16,4),new T.MeshStandardMaterial({map:ft,side:T.DoubleSide,roughness:.8}));FLAG.position.set(x-5.9,8.1,fz+6);FLAG.castShadow=true;scene.add(FLAG);FLAG.userData.p0=FLAG.geometry.attributes.position.array.slice();
 bld(x,fz+19,Math.PI,26,9,1,{wall:M.stucco,tank:false,lit:.9,noDoor:false});wbox(ol,26.1,.5,9.1,x,0,fz+19,0,2);
 sign("Army unit · Security office",8,.9,x,3.1,fz+14.38,Math.PI,["#3b4322","#ffffff"]);
 jeep(x+10,fz+7,Math.PI*.9,scene,1);prop("security_light",x+3.2,2.6,fz-.36,Math.PI,1.2);prop("plastic_monobloc_chair_01",x+5.6,0,fz+3,Math.PI*.8)}
/* bank branch with an ATM (Voice Clone): blue band, glass doors, a guard's chair, a warning poster */
function buildBank(){const x=-95,fz=-8.6;bld(x,fz-5.5,0,14,11,2,{wall:M.stucco,noDoor:true,lit:.9,tank:true,k0:1,bal:false});
 wbox(sm(0x1e3a8a,.5),14.1,3.2,11.1,x,0,fz-5.5,0,2);wbox(M.tiles,11,.28,1.5,x,0,fz+.75,0,1.2);PLAT.push([x-5.5,x+5.5,fz,fz+1.5,.28]);
 bput(M.glass,new T.PlaneGeometry(3.4,2.5),MX(x-1.5,1.55,fz+.07));wbox(M.iron,.08,2.6,.08,x-1.5,.28,fz+.08,0,1);bput(M.shopL,new T.PlaneGeometry(3.3,2.4),MX(x-1.5,1.55,fz+.04));
 sign("Jan Seva Bank",9,1.1,x,3.6,fz+.12,0,["#1e3a8a","#ffffff"],"Branch: Colony Road · ATM 24x7");
 const atm=panel((k,w,h)=>{k.fillStyle="#0f172a";k.fillRect(0,0,w,h);k.fillStyle="#fbbf24";k.font="700 110px Teko, sans-serif";k.textAlign="center";k.fillText("ATM",w/2,120);k.fillStyle="#e0f2fe";k.font="600 30px Hind";k.fillText("Deposit / Withdrawal",w/2,190)},1.6,1.6,256,256,.8);
 atm.position.set(x+4,1.5,fz+.08);scene.add(atm);EMIS.push(atm.material);wbox(sm(0x94a3b8,.4,.6),1.9,2.6,.3,x+4,.28,fz-.1,0,1);
 const ps=panel((k,w,h)=>{k.fillStyle="#fff7ed";k.fillRect(0,0,w,h);k.fillStyle="#b91c1c";k.font="700 46px Hind";k.textAlign="center";k.fillText("Beware!",w/2,58);k.fillStyle="#111";k.font="600 30px Hind";
  ["A bank never asks for your OTP, PIN","or password.","Don't send money in a panic."].forEach((l,i)=>k.fillText(l,w/2,112+i*42))},1.1,1.1,384,384,.05);ps.position.set(x+1.4,1.6,fz+.06);scene.add(ps);EMIS.push(ps.material);
 prop("plastic_monobloc_chair_01",x-4.4,.28,fz+.8,.4);prop("planter_box_01",x-5.8,.28,fz+.7,0,.9);prop("security_camera_01",x+6.4,3.1,fz+.1,0,1.1)}

/* ---------------- time of day: real HDR skies; lamps and windows glow as it gets dark ---------------- */
const TOD={
 sunset:{sky:"sunset",envI:1,exp:1,sun:0xffa060,si:2.6,dir:[-.55,.3,-.75],hemi:.35,fog:0xc8a08a,fd:.006,lamp:.0,win:.5,sign:.05,env:1},
 dusk:{sky:"dusk",envI:.6,exp:.82,sun:0xff8a5a,si:.9,dir:[-.7,.14,-.6],hemi:.22,fog:0x7d6478,fd:.0075,lamp:.7,win:1.4,sign:.45,env:.8},
 night:{sky:"night",envI:.3,exp:.62,sun:0x9fb4ff,si:.3,dir:[.4,.6,.3],hemi:.1,fog:0x0f1420,fd:.01,lamp:1.4,win:3,sign:1.3,env:.7}};
let TODK="",LP=[];
function setTime(k,now){const t=TOD[k];if(!t)return;TODK=k;const S=SKY[t.sky]||SKY.sunset||{};
 if(!SKY[t.sky])lsky(t.sky).then(()=>{if(TODK===k)setTime(k,true)});
 if(S.bg)scene.background=S.bg;scene.environment=S.env||null;scene.traverse(o=>{const m=o.material;if(m&&m.isMeshStandardMaterial)m.envMapIntensity=t.envI*(m.userData.envK||1)});R.toneMappingExposure=t.exp;sun.color.set(t.sun);sun.intensity=t.si;SUND.set(...t.dir).normalize();hemi.intensity=t.hemi;
 scene.fog.color.set(t.fog);scene.fog.density=t.fd;
 if(M.winL){M.winL.emissiveIntensity=t.win;M.shopL.emissiveIntensity=t.win*.8;M.sign.emissiveIntensity=t.sign}EMIS.forEach(m=>m.emissiveIntensity=Math.max(m.userData.e0||(m.userData.e0=m.emissiveIntensity),t.sign));
 LAMPS.forEach(l=>{if(l.g)l.g.material.opacity=t.lamp*.9;if(l.fixed)l.fixed.intensity=t.lamp*(l.cool?2:1.6)});
 if(HQ&&HQ.userData.light)HQ.userData.light.intensity=t.lamp*1.5;
 const pc=coarse?2:4;while(LP.length<pc){const p=new T.PointLight(0xffc27a,0,24,2);scene.add(p);LP.push(p)}LP.forEach(p=>p.userData.on=t.lamp);
 /* skies near/after dark make the shadow-casting light the moon */}
/* the nearest street lamps carry real point lights */
function lampPool(c){if(!LP.length)return;const on=LP[0].userData.on||0;const ls=LAMPS.filter(l=>!l.fixed).map(l=>[l,(l.x-c.x)**2+(l.z-c.z)**2]).sort((a,b)=>a[1]-b[1]);
 LP.forEach((p,i)=>{const l=ls[i]&&ls[i][0];if(!l||!on){p.intensity=0;return}p.position.set(l.x,l.y,l.z);p.intensity=on*1.5})}

function placeNPCs(){for(const k in NPCS){const g=NPCS[k].g;if(g.parent)g.parent.remove(g);delete NPCS[k]}for(let i=INT.length-1;i>=0;i--)if(INT[i].k==="npc")INT.splice(i,1);
 for(const n of CASE.npcs){const [px,pz,pry]=PLD[n.place],x=px+(n.at?n.at[0]:0),z=pz+(n.at?n.at[1]:0),ry=n.ry!=null?n.ry:pry,lk=typeof n.look==="string"?LOOKS[n.look]:n.look,m=mkChar(Object.assign({},lk||{}));
  const rock=n.seat==="rock"||(n.seat==null&&n.place==="neighbor"&&lk&&lk.anim==="Sitting");const lb=label(n.name,"#fff","rgba(15,12,9,.72)",.26);lb.position.y=rock?1.6:2.08;m.g.add(lb);
  if(rock&&ROCK){m.g.position.set(0,.02,-.06);ROCK.add(m.g);m.seat=1}else{m.g.position.set(x,H(x,z),z);m.g.rotation.y=ry;scene.add(m.g)}
  NPCS[n.id]=Object.assign(m,{x,z,ry0:ry,lb,def:n});INT.push({k:"npc",id:n.id,x,z,r:3.8,t:"Talk: "+n.name,act:()=>CASE.talk(n.id,W)})}}
let PL=null,PLK="";const HERO0={shirt:0x7d9bb8,pants:0x34343f,skin:SKIN[1],hair:0x14100d};
function mkPlayer(look){const o=Object.assign({},look||HERO0,{phone:1}),k=JSON.stringify(o);if(PL&&PLK===k)return;if(PL&&PL.g.parent)PL.g.parent.remove(PL.g);PL=mkChar(o);PLK=k;PL.face=0;scene.add(PL.g);PL.g.visible=false}

/* ---------------- chapters: each story step is a chapter that unlocks in order ---------------- */
/* chapter titles and the light of each step come from the case (CASE.world.ch / CASE.world.tod) */
const WD=()=>(CASE&&CASE.world)||{};
const chOf=st=>(WD().ch||{})[st.id]||[st.obj,""];
function chapCard(i){const st=CASE.steps[i];if(!st)return;const [t,tz]=chOf(st),n=CASE.steps.length,c=$("chcard");
 c.innerHTML=`<small>Chapter ${i+1} / ${n}</small><b>${esc(t)}</b><span>${esc(tz)}</span>`;c.classList.remove("on");void c.offsetWidth;c.classList.add("on");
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
 onNotify:(t,x)=>{if(!G)return;if(!G.phone)feed(`<b>${t}</b>: ${esc(String(x).slice(0,60))}`);if(!G.phone)PHN.say([t+": new message"])}});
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
  PHN.toast("Settings applied"+(names?": "+names:"")+"<br>On a real phone, the path to each setting is written under it in Settings.",5200,true)},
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
function advance(){const st=CASE.steps[G.si];G.si++;G.xp+=100;if(st.done)st.done(W);shieldAfter(st.id);if(st.id!=="land")feed(`Step done: <b>${esc(st.obj)}</b>`);enterStep()}
function enterStep(){const st=CASE.steps[G.si];for(const k in PB)PB[k].visible=false;chapBar();
 if(!st){win();return}if(st.place&&PB[st.place])PB[st.place].visible=true;objDraw();taxiDraw();hintRefresh();
 const tk=(WD().tod||{})[st.id];if(tk&&tk!==TODK)setTime(tk);npcVis();
 if(st.place&&st.place!=="boss"&&G.si>0){const p=PLC[st.place];if(Math.hypot(pos.x-p[0],pos.z-p[1])>30)cineQ(placeShot(st.place),null,G.si)}
 P.ch=P.ch||{};if((P.ch[CASE.id]||0)<G.si+1){P.ch[CASE.id]=G.si+1;save()}chapCard(G.si);
 if(G.si>1){if(G.phone)PHN.toast("<b>Next task:</b><br>"+st.obj,4200);else setTimeout(()=>{if(G&&CASE.steps[G.si]===st)msg("Next task",st.obj)},1500)}
 if(st.enter)st.enter(W);const si=G.si,id=MID;if(st.id!=="boss")G.snapAt=performance.now()+2600;
 setTimeout(()=>{if(!G||MID!==id||G.si!==si)return;if(st.on&&(st.on("step:enter",{},W)||G.hist.some(h=>st.on(h.t,h.d,W))))advance()},400)}
let objSi=-1;function objDraw(){if(!G)return;const st=CASE.steps[G.si];if(!st)return;const n=CASE.steps.length;if(objSi!==G.si){objSi=G.si;objPeek()}
 $("objL").innerHTML=`<div class="stp">Chapter ${G.si+1}/${n} · ${esc(chOf(st)[0])}</div><div class="cur">${esc(st.obj)}</div>${st.progress?`<div class="prg">${st.progress(W)}</div>`:""}${shRow()}<div class="bon">Clue cards: ${G.crates}/6</div>`}
/* ---------------- shield moments: the right phone setting, right when the threat happens ----------------
   CASE.shield=[[afterStepId,[setting keys],why]] — when that chapter ends, the keys not yet set become a
   "सुरक्षा कवच" task: a phone notification, a glowing path in the phone's settings, +15 XP when done. */
const needOf=k=>(CASE.need||[]).find(n=>n[0]===k);
const shOk=(k,s)=>{const n=needOf(k);return n?!!n[2](s||PHN.state.d.set):true};
function shRow(){const N=CASE.need||[];if(!N.length||!CASE.shield)return "";const a=N.filter(n=>shOk(n[0])).length,c=G.shCur;
 return `<div class="shd">🛡️ Shield ${a}/${N.length}${c?`<span>${esc(c.why)}</span><button id="shGo">📱 Show me the way</button>`:""}</div>`}
function shieldAfter(id){if(!CASE.shield)return;G.shq=G.shq||[];
 for(const [at,keys,why] of CASE.shield)if(at===id){const ks=keys.filter(k=>!shOk(k));if(ks.length)G.shq.push({ks,why})}
 if(G.shq.length&&!G.shCur)shieldNext()}
function shieldNext(){const it=G.shq&&G.shq.shift();G.shCur=it||null;if(!it){PHN.guide(null);return}
 it.ks=it.ks.filter(k=>!shOk(k));if(!it.ks.length)return shieldNext();
 PHN.guide(it.ks,shOk);const id=MID;
 /* told on the objective card (it glows), not as a phone banner, so it never hides a scammer's message */
 setTimeout(()=>{if(!G||MID!==id||G.shCur!==it)return;buzz([60,80,60]);CJ.tone&&CJ.tone(660,.12,.05);setTimeout(()=>CJ.tone&&CJ.tone(990,.18,.05),130);
  feed(`🛡️ <b>Safety Shield:</b> ${esc(it.why)}`);objDraw();objPeek();const o=$("obj");o.classList.remove("shn");void o.offsetWidth;o.classList.add("shn")},2400)}
function shieldCheck(){const it=G&&G.shCur;if(!it||!it.ks.every(k=>shOk(k)))return;G.shCur=null;
 good("🛡️ Shield stronger: "+it.ks.map(k=>needOf(k)[1]).join(", "),15);shieldNext()}
$("objL").addEventListener("click",e=>{if(e.target.id!=="shGo")return;e.stopPropagation();
 if(G&&G.shCur&&!G.dlg&&!G.cine&&G.mode!=="win")PHN.guideGo();else if(G)msg("Wait a moment","Let this scene finish, then press again.")});
function mistake(k,title,fix,dmg=5){if(!G||G.mist[k])return;buzz(180);G.mist[k]={title,fix};feed(`Mistake: <b>${esc(title)}</b>`);
 if(G.phone)PHN.toast(`<b style="color:#fca5a5">Mistake: ${title}</b><br>${fix}`,6500);else msg("Mistake: "+title,fix);if(dmg)hurt(dmg)}
function good(text,xp=20){if(!G)return;G.xp+=xp;G.goods++;if(G.phone)PHN.toast(`<b style="color:#86efac">Right! +${xp} XP</b><br>${text}`,4500);else msg("Right decision!",text)}
/* NPC dialog: the NPC's own voice reads the line */
/* The text lights up word by word with the voice; the answer buttons appear when the speaker has finished (tap the text to skip). */
let dlgQ=false,dlgTok=0,talker=null;
const VCOL={f:"#db2777",girl:"#c026d3",old:"#65a30d",cop:"#b45309",m:"#2563eb",ivr:"#0f766e",scam:"#7f1d1d",boss:"#991b1b",me:"#1d4ed8",boy:"#0284c7",fscam:"#be185d"};
function dialog(name,text,opts,voice){if(!G)return;G.dlg=true;for(const k in K)K[k]=false;drag=null;const tok=++dlgTok,vc=voice||VO.npc(name),d=$("dlg");
 const o=opts||[{t:"Continue",fn:()=>dialogClose()}];
 d.innerHTML=`<div class="dh"><span class="dav" style="background:${VCOL[vc]||"#475569"}">${esc(String(name).charAt(0))}</span><b>${esc(name)}</b><span class="wave" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span></div><p class="dt">${text}</p><div class="dop">${o.map((x,i)=>`<button data-i="${i}">${esc(x.t)}</button>`).join("")}</div><small class="skip">Tap to continue</small>`;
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
/* townspeople walk their street; talking to them gives a short safety tip in their own voice */
const FOLK=[["Gupta Aunty","f",{f:1,shirt:0xb45309,pants:0x7c2d12,skin:SKIN[0],dupatta:0xfde68a},"Child, whoever asks for your OTP, PIN or password, bank or police, never tell them.",[20,-6.4],"x"],
 ["Raju (tea seller)","m",{shirt:0xe5e7eb,pants:0x334155,skin:SKIN[2],hair:0x111111},"Brother, yesterday I got a link: ‘Update your KYC’. I didn't open it. Never open unknown links!",[-29.6,12.4],""],
 ["Priya (college student)","girl",{f:1,shirt:0x7c3aed,pants:0x1f2937,skin:SKIN[3],dupatta:0xf9a8d4},"I've set my profile photo to contacts only. Strangers can misuse photos.",[-48,26],"x"],
 ["Master ji","old",{shirt:0xd6c7a1,pants:0x44403c,skin:SKIN[0],hair:0xbdbdbd},"Remember, children: no government officer arrests anyone on a video call, or asks for money.",[6,20],"z"],
 ["Salma Didi","f",{f:1,shirt:0x0f766e,pants:0x134e4a,skin:SKIN[1],dupatta:0x99f6e4},"If money is taken, don't panic. Call 1930 at once; the sooner the better.",[-20,-47],"x"]];
let folk=[];
const pos=new T.Vector3(),K={};let yaw=0,pitch=-.12,vy=0,onGround=false,joy={x:0,y:0},drag=null;
function clearMatch(){folk.forEach(f=>scene.remove(f.g));folk=[];if(G&&G.boss){scene.remove(G.boss.g)}for(let i=INT.length-1;i>=0;i--)if(INT[i].k==="folk"||INT[i].k==="boss")INT.splice(i,1);endCine()}
function spawnFolk(){FOLK.forEach(f=>{const [x,z]=f[4],m=mkChar(f[2]);
 const lb=label(f[0],"#fff","rgba(15,12,9,.72)",.24);lb.position.y=2.02;m.g.add(lb);m.g.position.set(x,H(x,z),z);scene.add(m.g);
 const o=Object.assign(m,{x,z,home:[x,z],ax:f[5],tx:x,tz:z,wait:Math.random()*3,talk:0});folk.push(o);
 INT.push({k:"folk",o,get x(){return o.x},get z(){return o.z},r:3.2,t:"Talk: "+f[0],act:()=>{o.talk=6;dialog(f[0],f[3],null,f[1])}})})}
/* scene reset for a new match: shutter down, alley barricaded, raid jeeps gone */
function resetSets(){if(SHUT)SHUT.scale.y=1;HQ.visible=false;HQ.userData.open=0;
 if(BARR.length){BARR[0].position.x=60.2;BARR[1].position.x=63.8;BARR.col.top=2;BARR.sign.visible=true}
 RAIDJ.forEach(j=>{scene.remove(j.g);j.col.top=-1;JEEPS.splice(JEEPS.indexOf(j),1)});RAIDJ=[];
 SCAM.forEach(s=>{s.play("Sitting",0)});if(BOOM){BOOM.rotation.z=0;BOOM.userData.up=0}}
/* where the hero sits when the story opens: the veranda chair at home, or the rocking chair next door */
function seatOf(k){if(k==="rock"){const p=ROCK.position;return {x:p.x,z:p.z,y:p.y,rock:1,stand:[p.x+1,p.z+2.4]}}
 if(k==="chair"||!k){const [x,z]=INTRO.chair;return {x,z,y:.25,ry:.15,stand:INTRO.stand}}return null}
function introShots(s,h){const {x,z}=s;return [{d:5,p:[x-74,58,z+98],p2:[x-38,26,z+42],l:[x-6,2,z-1.6],l2:[x-2.2,2,z-.6],cap:h.cap1||"Evening",sub:h.sub1||"A quiet colony in the town"},
 {d:4,p:[x+3.3,4.6,z+14.9],p2:[x+2,2.4,z+6.4],l:[x-.2,1.3,z-.4],l2:[x,1.1,z],cap:h.cap2||"",sub:h.sub2||""},
 {d:2.2,p:[x+2.2,1.5,z+3.2],p2:[x+1.8,1.7,z+3.8],l:[x,1.05,z],l2:[x-.8,1.5,z+1.4],fn:()=>PL.play("Standing",.4,true)}]}
function newMatch(){clearMatch();seed=99;MID++;CASE=CJ.cases[sel]||CJ.cases[1];CASE.reset&&CASE.reset();$("objH").textContent="Level "+CASE.id+": "+(STAGES[CASE.id-1]||CASE.title);const Wd=WD(),h=Wd.hero||{};CJ.meF=!!(h.look&&h.look.f);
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
 b.innerHTML=extra?"Hint + ready material ⚡ (G)":"Hint (G)";b.classList.toggle("glow",!!extra);$("hintP").classList.add("hide");
 /* chapters with ready material open the panel by themselves, so the player sees what is ready */
 if(extra){const si=G.si,id=MID;setTimeout(()=>{if(G&&MID===id&&G.si===si&&G.mode!=="win")hint(true)},1800)}}
function phoneUp(){if(!G.phone&&!G.dlg&&!G.cine)PHN.open();return PHN.isOpen()}
function fillForm(fm){if(!phoneUp())return msg("Wait a moment","Let this scene finish, then press again.");PHN.act("open",fm.url);
 setTimeout(()=>{const r=PHN.el;let n=0;for(const [id,v] of Object.entries(fm.vals||{})){const e=r.querySelector("#"+id);if(!e)continue;
   if(v==="@sug"){const b=r.querySelector("#cSug,#pSug");if(b){b.click();n++}continue}e.value=v;e.dispatchEvent(new Event("input",{bubbles:true}));n++}
  const sb=r.querySelector("form .pbtn");if(sb){sb.classList.add("glow");sb.scrollIntoView({block:"center"})}
  PHN.toast(n?"The form is filled. Read it once, then press <b>Submit</b>.":"The form is open.",4200,true)},250)}
function hint(auto){if(!G||!CASE.steps[G.si])return;if(auto!==true)G.hints++;const st=CASE.steps[G.si],r=rdy(st),P2=$("hintP");
 let h=`<button class="hx" aria-label="Close">×</button><b class="ht">Hint</b><p>${st.hint}</p>`;
 if(r.copy.length)h+=`<b class="ht">Ready material</b><small>Copy, then press ‘Paste’ on the phone</small>`+r.copy.map((c,i)=>`<div class="hc"><span><i>${esc(c[0])}</i>${esc(c[1])}</span><button data-c="${i}">Copy</button></div>`).join("");
 if(r.form)h+=`<button class="hq" data-q="form">⚡ Open the form and fill it in</button>`;
 if(r.quick)h+=`<button class="hq" data-q="quick">⚡ ${esc(r.quick.t)}</button>`;
 P2.innerHTML=h;P2.classList.remove("hide");
 P2.onclick=e=>{const b=e.target.closest("button");if(!b)return;
  if(b.classList.contains("hx")){P2.classList.add("hide");return}
  if(b.dataset.c!=null){const v=r.copy[+b.dataset.c][1];PHN.clip=v;try{navigator.clipboard&&navigator.clipboard.writeText(v).catch(()=>{})}catch(x){}b.textContent="✔ Copied";setTimeout(()=>b.textContent="Copy",1500);if(G.phone)PHN.toast("Copied: "+esc(v),2200);return}
  if(b.dataset.q==="form")fillForm(r.form);
  if(b.dataset.q==="quick"){r.quick.fn(W);P2.classList.add("hide")}}}
/* modals */
function modal(h){G.paused=true;$("mc").innerHTML=h;$("modal").classList.remove("hide");$("mc").scrollTop=0}
function closeModal(){$("modal").classList.add("hide");CJ.voice.stop();talker=null;if(G&&G.mode!=="win")G.paused=false}
function closeModal2(){$("modal").classList.add("hide");CJ.voice.stop()}
function crateModal(i){const l=CASE.loot[i];
 modal(`<span class="tag hot">Clue file ${i+1}/6</span><h2 style="margin:10px 0 4px">${l[1]}</h2><div class="help" style="background:#0f2a30;border-color:#2f6f7c;font-size:18px"><b>Real-life protection:</b> ${l[2]}</div><p style="color:var(--cy);font-weight:600">+20 XP · Alertness +5 · ${G.crates+1}/6 clues found</p><div style="margin-top:14px"><button class="go" id="nx">Got it, continue</button></div>`);
 const o=INT.find(o=>o.k==="crate"&&o.i===i);o.done=true;o.beacon.visible=false;o.meshes.forEach(m=>m.visible=false);G.crates++;G.xp+=20;G.hp=Math.min(100,G.hp+5);objDraw();
 $("nx").onclick=()=>{feed(`Clue found: <b>${l[1]}</b>`);closeModal()};$("nx").focus()}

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
const PNAMES={police:"Police post",cell:"Cyber Cell",boss:"Scammers' den",home:"Your home",neighbor:"Neighbour's house",army:"Army unit",bank:"Jan Seva Bank"};
const pname=k=>(WD().places||{})[k]||PNAMES[k];
const ARRD={home:3.2,neighbor:3,police:3.2,cell:3,boss:4.4,army:3.2,bank:3};
function taxiTarget(){if(!G||G.mode!=="ground"||G.sit)return null;const st=CASE.steps[G.si];if(!st||!st.place)return null;const p=PLC[st.place];if(Math.hypot(pos.x-p[0],pos.z-p[1])<20)return null;return st.place}
function taxiDraw(){const t=taxiTarget();const b=$("taxi");b.classList.toggle("hide",!t);if(t){b.innerHTML=`Go by auto: <b>${pname(t)}</b> <kbd class="dk">T</kbd>`;}}
function taxi(){const t=taxiTarget();if(!t||frozen()||G.riding)return;G.riding=1;G.taxis++;beep(520,.18);setTimeout(()=>beep(420,.22),220);
 $("fade").innerHTML=`<div><b>Auto-rickshaw</b><span>Going to ${pname(t)}…</span></div>`;$("fade").classList.add("on");
 const id=MID;setTimeout(()=>{if(!G||MID!==id)return;let [x,z,ry]=PLD[t];if(t==="boss"&&G.boss){x=G.boss.x;z=G.boss.z}const d=ARRD[t];x+=Math.sin(ry)*d;z+=Math.cos(ry)*d;
  pos.set(x,H(x,z),z);yaw=ry;pitch=-.12;vy=0;PL.face=ry+Math.PI;
  $("fade").classList.remove("on");G.riding=0;taxiDraw()},1300*(CJ.speed||1))}

/* ---------------- final raid: the fake IPS is beaten with knowledge, not bullets ---------------- */
const BS=()=>WD().boss||{};
function spawnBoss(){if(G.boss)return;const B=BS(),[x,z]=PLC.boss;const p=mkChar(Object.assign({sc:1.06},B.look||{shirt:0x8f7a4a,pants:0x7d6a40,skin:SKIN[2],cap:0x6d5a34,belt:1}));
 const sh=new T.Mesh(new T.SphereGeometry(1.25,24,16),new T.MeshBasicMaterial({color:0xff8a3c,transparent:true,opacity:.3,depthWrite:false,toneMapped:false}));sh.position.y=1;p.g.add(sh);
 const lb=label(B.name||"Scam gang leader","#ffd166","rgba(15,12,9,.72)",.3);lb.position.y=2.2;p.g.add(lb);
 const bz=z+2;p.g.position.set(x,0,bz);scene.add(p.g);G.boss=Object.assign(p,{x,z:bz,sh,lb,taunt:0,done:false});
 INT.push({k:"boss",x,z:bz,r:7,t:"‘"+(B.short||"Leader")+"’: answer the questions correctly",act:bossModal});
 /* Inspector Meera joins the raid */
 if(NPCS[B.cop||"cyber"])putNPC(B.cop||"cyber",[x-3.6,bz+6,Math.PI]);(B.join||[]).forEach((j,i)=>{if(NPCS[j])putNPC(j,[x+3.4-i*1.6,bz+6.6,Math.PI])});
 /* police block the alley: barricade moves aside, jeeps with flashing lights */
 const open=()=>{if(!G)return;HQ.visible=true;BARR[0].position.x=57.4;BARR[1].position.x=66.6;BARR.col.top=-1;BARR.sign.visible=false;
  if(!RAIDJ.length)RAIDJ=[jeep(55.5,-2.6,.35),jeep(60.6,-80,.05)]};open();
 PB.boss.visible=true;msg("Final raid!","Head to the scammers' den (you can take an auto). ‘"+(B.short||"Leader")+"’: 3 right answers will break the fear shield.");taxiDraw();
 cineQ([{d:3.8,p:[52,9,8],p2:[59.5,4.6,-5],l:[62,1.6,-36],l2:[62,1.4,-60],cap:"Final raid",sub:B.raid||"The police have surrounded the scammers' lane"}])}
/* the shutter rolls up when you reach the call centre */
function shutterScene(Bo){const id=MID,B=BS();
 cine([{d:2.8,p:[66.5,2.3,-81],p2:[64.6,2,-85.5],l:[62,1.7,-94],l2:[62,1.5,-94],cap:"The shutter is going up…",fn:()=>{HQ.userData.open=1;beep(180,.5)}},
  {d:3.2,p:[66,1.8,-88.6],p2:[64.8,1.75,-91.2],l:[61,1.5,-101],l2:[60.5,1.4,-102],cap:B.inCap||"Inside: the scammers' den",sub:B.inSub||""},
  {d:2,p:[Bo.x+2.2,1.7,Bo.z+3.4],p2:[Bo.x+1.4,1.65,Bo.z+2.6],l:[Bo.x,1.55,Bo.z],fn:()=>{SHUT.scale.y=.06;talker=Bo;CJ.voice.speak(B.shout||"Stop! Don't come near me!",B.voice||"boss")}}],
  ()=>{if(MID===id&&G)msg("Break the fear shield","‘"+(B.short||"Leader")+"’: go up close and press "+(coarse?"the ‘Talk’ button":"<kbd>E</kbd>")+". 3 right answers will break the lies.")})}
/* ---------------- the cyber cell class ----------------
   Inspector Meera explains how the crime works (CASE.lesson or CJ.LESSON[case id]: {text, items:[[line, isWarningSign, why]]}),
   then the player taps the warning signs among a few lines. Wrong taps only explain; nothing is lost. */
CJ.lessonAsk=need=>`Of these, ${need} are signs of fraud. Spot them and tap them.`;CJ.lessonOk="Well done! You spotted all the signs of fraud.";
function lesson(then){const L=CASE.lesson||(CJ.LESSON||{})[CASE.id];if(!L||!G){then();return}
 dialogClose();CJ.voice.stop();const id=MID;
 const signs=()=>{if(!G||MID!==id)return;const it=L.items.map((x,i)=>({t:x[0],f:!!x[1],w:x[2],i})).sort(()=>Math.random()-.5),need=it.filter(x=>x.f).length;let got=0;
  const ask=CJ.lessonAsk(need);
  modal(`<div class="qtop"><span class="tag hot">🚩 Catch the signs of fraud</span><span class="tag" id="rfc">🚩 0/${need}</span></div>
   <p class="q" style="font-size:20px">${ask}</p><div class="rfg">${it.map(x=>`<button class="rf" data-i="${x.i}">${x.t}</button>`).join("")}</div><div class="fb" id="fb"></div>`);
  CJ.voice.speak(ask,"f");
  $("mc").querySelectorAll(".rf").forEach(b=>b.onclick=()=>{if(b.dataset.on||got>=need)return;const x=it.find(y=>y.i===+b.dataset.i);b.dataset.on=1;
   b.classList.add(x.f?"red":"ok");b.innerHTML=`${x.f?"🚩":"👍"} ${x.t}<small>${x.w}</small>`;
   if(x.f){got++;$("rfc").textContent=`🚩 ${got}/${need}`;beep(660,.08)}else beep(300,.1);
   if(got>=need){good("You spotted all the signs of fraud!",30);const fb=$("fb");fb.className="fb good";
    fb.innerHTML=`<h3>Well done, cyber warrior! 🏅</h3><p>Remember these signs: next time you will spot the scammer from far away.</p><button class="go" id="nx">On to the raid ▶</button>`;
    CJ.voice.speak(CJ.lessonOk,"f");$("nx").onclick=()=>{closeModal();then()};$("nx").focus()}})};
 modal(`<div class="qtop"><span class="tag hot">🎓 Inspector Meera's class</span><span class="tag">${CASE.title}</span></div>
  <div class="taunt" style="background:#0f2a3099;border-color:#22d3ee55"><span class="dav" style="background:#0e7490">M</span><p id="lsn" style="font-size:18px;line-height:1.55">${L.text}</p></div>
  <button class="go" id="nx">Got it, now catch the signs ▶</button>`);
 const el=$("lsn");CJ.karaoke(el,0);if(!CJ.voice.speak(L.text,"f",null,{onPart:(i,d)=>CJ.karaoke(el,d)}))CJ.karaoke(el,.5);
 $("nx").onclick=()=>{CJ.voice.stop();signs()}}
const NEED=3;
function bossModal(){const b=G.boss;if(!b||b.done)return;const B=BS(),qi=G.bqi%CASE.quiz.length,q=CASE.quiz[qi],tt=B.taunts||["You can't catch me!","Fear me!"];
 const taunt=G.bqi===0?tt[0]:tt[1+(G.bqi-1)%(tt.length-1||1)]||tt[0];
 modal(`<div class="qtop"><span class="tag hot">Break the fear shield · Question ${G.bqi+1} · Right answers ${G.bok}/${NEED}</span><div class="shield">${[0,1,2].map(k=>`<i class="${k<G.bok?"br":""}"></i>`).join("")}</div></div>
  <div class="taunt"><span class="dav" style="background:#991b1b">${esc((B.short||"B").charAt(0))}</span><p><b>${esc(B.short||"Leader")}:</b> <span id="tnt">${taunt}</span></p></div>
  <p class="q" id="qq" style="font-size:22px">${q[0]}</p><div class="choices wait">${q[1].map((o,j)=>`<button data-j="${j}"><b>${"ABCD"[j]}</b>${o}</button>`).join("")}</div><button class="mini skipq" id="skq">Show all options now</button><div class="fb" id="fb"></div>`);
 const ch=$("mc").querySelector(".choices"),bs=[...ch.querySelectorAll("button")],qq=$("qq"),tn=$("tnt"),showAll=()=>{ch.classList.remove("wait");bs.forEach(b=>b.classList.add("in"));bs.forEach(b=>b.classList.remove("rd"));const k=$("skq");if(k)k.remove()};
 CJ.karaoke(tn,0);CJ.karaoke(qq,0);$("skq").onclick=()=>{CJ.voice.stop();CJ.karaoke(qq,.01);CJ.karaoke(tn,.01);showAll()};
 const readQ=()=>{const fb=$("fb");if(!(G&&G.paused&&fb&&!fb.innerHTML))return;
  const ok=CJ.voice.speak([q[0]].concat(q[1].map((o,j)=>"Option "+(j+1)+": "+o)),"nar",showAll,{qa:1,onPart:(i,d)=>{if(i===0)CJ.karaoke(qq,d);else{bs.forEach(b=>b.classList.remove("rd"));const b=bs[i-1];if(b)b.classList.add("in","rd")}}});
  if(!ok){CJ.karaoke(qq,.6);showAll()}};
 if(!CJ.voice.speak(taunt,B.voice||"boss",readQ,{onPart:(i,d)=>CJ.karaoke(tn,d)})){CJ.karaoke(tn,.4);readQ()}
 bs.forEach(bt=>bt.onclick=()=>{if(!bt.classList.contains("in"))return;const j=+bt.dataset.j,ok=j===q[2];if(G.bknow[qi]==null)G.bknow[qi]=ok;
  $("mc").querySelectorAll(".choices button").forEach((x,k)=>{x.disabled=true;if(k===q[2])x.style.borderColor="var(--cy)"});if(!ok)bt.style.borderColor="var(--or)";
  if(ok)G.bok++;const last=G.bok>=NEED;
  const fb=$("fb");fb.className="fb "+(ok?"good":"bad");fb.innerHTML=`<h3>${ok?(last?"Shield fully broken!":"Right! The shield cracks"):"Wrong answer · Alertness −5"}</h3><p>${q[3]}</p><button class="go" id="nx">${last?"Watch the arrest":"Next question"}</button>`;
  showAll();CJ.voice.speak([ok?"Right answer!":"Wrong answer.",q[3]],"nar",null,{qa:1});if(ok){const sh=$("mc").querySelectorAll(".shield i")[G.bok-1];if(sh)sh.classList.add("br","crack")}
  if(!ok)hurt(5);b.sh.material.opacity=.3*(1-G.bok/NEED);
  $("nx").onclick=()=>{G.bqi++;if(last){closeModal();arrest()}else bossModal()};$("nx").focus()})}
function arrest(){const b=G.boss,B=BS(),cid=B.cop||"cyber",cop=NPCS[cid];b.done=true;b.sh.visible=false;const o=INT.find(o=>o.k==="boss");if(o)o.done=true;
 if(cop){putNPC(cid,[b.x-1.3,b.z+1.2,Math.atan2(1.3,-1.2)])}
 b.g.rotation.y=Math.atan2(pos.x-b.x,pos.z-b.z);b.play("Idle");SCAM.forEach((s,i)=>setTimeout(()=>s.play("Idle",.5),i*250));
 b.lb.visible=false;const l2=label("Arrested","#86efac","rgba(15,12,9,.8)",.32);l2.position.y=2.2;b.g.add(l2);
 msg(B.arrestT||"The net is broken!",B.arrestS||"Scam gang leader arrested.",true);feed("<b>"+esc(B.name||"Leader")+"</b> arrested");
 const id=MID;talker=cop||null;
 cine([{d:7,p:[b.x+4.2,2.4,b.z+4.6],p2:[b.x-3.6,1.9,b.z+4.4],l:[b.x-.5,1.3,b.z],cap:"Arrested!",sub:B.arrestCap||"Real police, real law"}]);
 dialog(cop?cop.def.name:"Police",B.copLine||"Your game is over! You are under arrest under the real law.",[{t:"Complete the level",fn:()=>{dialogClose();if(MID===id&&G&&G.mode!=="win")setTimeout(()=>ev("boss:dead",{}),600)}}],cop?cop.def.voice:"f");
 setTimeout(()=>{if(MID===id&&G&&G.si<CASE.steps.length&&CASE.steps[G.si].id==="boss")ev("boss:dead",{})},CJ.speed&&CJ.speed<.3?1500:25000)}

/* end screen: a short celebration shot, then the report card */
function forceClosePhone(){try{PHN.state.call=null;PHN.close()}catch(e){}$("phone").classList.add("hide");dialogClose()}
function win(){G.mode="win";forceClosePhone();$("tmr").classList.add("hide");$("taxi").classList.add("hide");endCine();
 const c=pos.clone();PL.g.rotation.y=PL.face=Math.atan2(G.boss?G.boss.x-c.x:0,G.boss?G.boss.z-c.z:1)+0;PL.play("Clapping",.3);const cp=NPCS[BS().cop||"cyber"];if(cp)cp.play("Clapping",.3);
 cine([{d:3.6,p:[c.x+3.4,2,c.z+3],p2:[c.x-2.6,1.8,c.z+3.4],l:[c.x,1.3,c.z],cap:"Level complete!",sub:BS().winSub||"The scam net is broken"}],winReel)}
/* the crime is named only now, in the case reel; the report card follows it */
function winReel(){if(!G)return;const n=CASE.id;if(!P.cleared.includes(n)){P.cleared.push(n);G.first=true;save()}
 if(!CJ.reel||!CJ.reel.play(n,{snaps:G.snaps,onClose:()=>winCard()}))winCard()}
function winCard(){if(!G)return;
 const m=Object.values(G.mist),qk=Object.values(G.bknow).filter(Boolean).length,mins=Math.max(1,Math.round((Date.now()-G.start)/60000));
 const medal=m.length<=1?["Gold","#f2c14e"]:m.length<=4?["Silver","#cfd6dc"]:["Bronze","#c07a43"];
 const xp=Math.max(100,300+G.xp+qk*40+Math.round(G.hp)*2-m.length*40),n=CASE.id,first=G.first||!P.cleared.includes(n);if(!P.cleared.includes(n))P.cleared.push(n);P.ch=P.ch||{};P.ch[n]=CASE.steps.length+1;chapBar();
 if(xp>(P.best[n]||0)){P.xp+=xp-(P.best[n]||0);P.best[n]=xp}save();const bkI=BKI(n),bkN=bkI>=0&&BKL()[bkI+1];const nx=bkI>=0?"":n<101?STAGES[n]||"??? Mystery level":"",nxp=PLAYABLE.includes(n+1);
 modal(`<div class="res"><svg width="90" height="108" viewBox="0 0 110 130"><path d="M30 0h22l-8 40H22zM58 0h22l-8 40H50z" fill="#c0563a"/><circle cx="55" cy="82" r="42" fill="${medal[1]}" stroke="#000" stroke-width="3"/><circle cx="55" cy="82" r="31" fill="none" stroke="#0005" stroke-width="3"/><path d="M55 60l7 14 15 2-11 10 3 15-14-7-14 7 3-15-11-10 15-2z" fill="#0004"/></svg>
 ${n===SLAST(PART(n))?`<div class="stdone" style="--sc:${PCOL[PART(n)]}">🏆 STAGE ${String(PART(n)+1).padStart(2,"0")} – ${esc(SNAME[PART(n)][0])} complete!</div>`:""}<div class="big">Level ${n} complete!</div><h2 style="margin:6px 0">${medal[0]} medal · You beat ‘${esc(CRIME[n-1]||CASE.title)}’</h2>
 <div class="grid3"><div><b>${m.length}</b>Mistakes</div><div><b>${G.goods}</b>Right decisions</div><div><b>${Math.round(G.hp)}%</b>Alertness</div><div><b>${G.crates}/6</b>Clue files</div><div><b>${mins} min</b>Time</div><div><b>${xp}</b>XP</div></div>
 ${CJ.guide&&CJ.guide.has(n)?`<button class="gdb" id="gd"><b>📱 Now set up ${CJ.guide.cases[n].length} settings on your real phone</b><span>Easy steps for Android and iPhone, so this scam never happens to you · ${CJ.guide.done(n)[0]}/${CJ.guide.done(n)[1]} done</span></button>`:""}
 <div class="rev"><h3>${m.length?"Your mistakes and the right way":"No mistakes! Brilliant."}</h3>${m.map(x=>`<p><b>${esc(x.title)}</b><br>${x.fix}</p>`).join("")}</div>
 <div class="rev ok"><h3>This level's ${CASE.recap.length} lessons of this case</h3><ol>${CASE.recap.map(r=>`<li>${r}</li>`).join("")}</ol></div>
 ${CASE.hook&&nx?`<div class="hook"><b>🔍 A clue to the next level</b><p>${CASE.hook}</p><span>Level ${n+1}: ${esc(nx)}${TEASE[n+1]?` · “${esc(TEASE[n+1])}”`:""}</span></div>`:""}
 
 <div class="help"><b>Real life:</b> if money is lost, call <b>1930</b> at once and file a complaint at <a href="https://www.cybercrime.gov.in" rel="noopener">www.cybercrime.gov.in</a>. Report suspicious calls/messages at <a href="https://sancharsaathi.gov.in" rel="noopener">sancharsaathi.gov.in</a> (Chakshu).</div>
 <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:16px">${bkN?`<button class="go" id="nxB">📖 Next chapter ${bkI+2}: ${esc(bkN.t)} ▶</button>`:""}${nx?`<button class="go" id="nxS">Next level ${n+1}: ${esc(nx)} ▶</button>`:""}${CJ.reels&&CJ.reels[n]?`<button id="rl">🎬 Watch the level reel again</button>`:""}<button id="re">Play again</button><button id="lb">Lobby</button></div>
 ${first&&nx?`<div class="unl"><svg width="34" height="34" viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2" fill="#62d3ea"/><path d="M8 11V7a4 4 0 0 1 7.6-1.7" stroke="#62d3ea" stroke-width="2.2" fill="none"/></svg><div><b>New level unlocked!</b><span>Level ${n+1}: ${esc(nx||"")} · ${nxp?"Ready to play now!":"Playable in the next update"}</span></div></div>`:""}</div>`);
 $("re").onclick=()=>{closeModal2();newMatch()};if($("rl"))$("rl").onclick=()=>{$("modal").classList.add("hide");CJ.reel.play(n,{snaps:G&&G.snaps,onClose:()=>$("modal").classList.remove("hide")})};$("lb").onclick=()=>{closeModal2();toLobby()};
 if($("gd"))$("gd").onclick=()=>{$("modal").classList.add("hide");CJ.guide.open(n,{onClose:()=>{$("modal").classList.remove("hide");const d=CJ.guide.done(n),sp=$("gd").querySelector("span");if(sp)sp.innerHTML=sp.innerHTML.replace(/\d+\/\d+/,d[0]+"/"+d[1])}})};if($("nxB"))$("nxB").onclick=()=>{closeModal2();CJ.openBook(bkN.n)};if($("nxS"))$("nxS").onclick=()=>{closeModal2();sel=n+1;onBoard=true;tab=PART(sel);toLobby()}}
function toLobby(){mode="lobby";$("rot").classList.add("hide");MID++;CJ.voice.stop();if(G)G.paused=true;clearMatch();G=null;if(PL)PL.g.visible=false;for(const k in PB)PB[k].visible=false;resetSets();setTime("sunset");
 ["hud","touch","phBtn","phone","dlg","tmr","taxi","gearB","pm"].forEach(i=>$(i).classList.add("hide"));$("lobby").classList.remove("hide");drawLobby()}
/* lobby: a start screen (brand, language, play) and the case board. A case shows only a teaser title
   until it is solved; then it shows the crime's name and its reel. There is no story briefing: the player
   finds out what is happening by playing. */
const LOCK=`<svg width="14" height="16" viewBox="0 0 12 14" aria-label="Locked"><rect x="1" y="6" width="10" height="8" rx="1.5" fill="currentColor"/><path d="M3.5 6V4a2.5 2.5 0 0 1 5 0v2" stroke="currentColor" stroke-width="1.6" fill="none"/></svg>`;
/* every case is named after its crime: the player learns how it happens and how to stay safe */
const caseName=n=>STAGES[n-1]||"??? Mystery level";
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
 $("tabs").innerHTML=(BKL()?`<button role="tab" data-t="-1" class="bkt ${tab===-1?"on":""}" aria-selected="${tab===-1}" style="--sc:#f97316"><small>📖 Book</small>Cyber Jaal</button>`:"")+SNAME.map((nm,k)=>{const so=k===0||P.cleared.includes(SFIRST(k)-1)||SAMPLE.some(x=>PART(x)===k);return `<button role="tab" data-t="${k}" class="${k===tab?"on":""} ${so?"":"slk"}" aria-selected="${k===tab}" style="--sc:${PCOL[k]}"><small>STAGE ${String(k+1).padStart(2,"0")}</small>${esc(nm[0])}</button>`}).join("");
 let h;if(tab===-1){const L=BKL(),bd=L.filter(b=>P.cleared.includes(b.n)).length;
  h=`<div class="sthead bookh" style="--sc:#f97316"><div><small>The book “Cyber Jaal” · RJ Nehra</small><b>Hear the story, then play</b><span>${L.length} true incidents · first the story, then the same crime in the game</span></div><div class="stp"><i style="width:${Math.round(bd/L.length*100)}%"></i></div><em>${bd}/${L.length} chapters</em><div class="bka"><button type="button" id="abB">🎧 Audiobook only</button></div></div>`;
  L.forEach((b,k)=>{const n=b.n,d=P.cleared.includes(n),C=cmeta(n),ch=C?Math.min(C.steps.length,(P.ch&&P.ch[n])||0):0,pr=d?100:C?Math.round(ch/C.steps.length*100):0;let th="";try{th=CJ.story.art(b.th)}catch(e){}
   h+=`<button class="cc bkc ${n===sel?"on":""} ${d?"done":"play"}" data-n="${n}" style="--sc:#f97316"><span class="bkth">${th}</span><span class="bkbd">${CJ.story.heard(n)?'<i class="ok">🎧 Heard</i>':""}${d?'<i class="ok">🛡️ Won</i>':""}</span><span class="wm">${k+1}</span><span class="cn">Chapter ${k+1}</span><span class="ct">${esc(b.t)}</span><span class="cr">“${esc(b.tag)}”</span>
    <span class="cs">🎧 ${CJ.story.mm(b.dur)} story · 🎮 ~${(C&&C.mins)||10} min game</span><span class="cp"><i style="width:${pr}%"></i></span></button>`});
  $("stages").innerHTML=h;if($("abB"))$("abB").onclick=()=>CJ.audiobook&&CJ.audiobook.open()}
 else{const sDone=Array.from({length:SLAST(tab)-SFIRST(tab)+1},(_,i)=>SFIRST(tab)+i).filter(x=>P.cleared.includes(x)).length,sTot=SLAST(tab)-SFIRST(tab)+1;
 h=`<div class="sthead" style="--sc:${PCOL[tab]}"><div><small>STAGE ${String(tab+1).padStart(2,"0")}</small><b>${esc(SNAME[tab][0])}</b>${SNAME[tab][1].toLowerCase()===SNAME[tab][0].toLowerCase()?"":`<span>${esc(SNAME[tab][1])}</span>`}</div><div class="stp"><i style="width:${Math.round(sDone/sTot*100)}%"></i></div><em>${sDone}/${sTot} levels${sDone===sTot?" · 🏆 Stage complete":""}</em></div>`;
 for(let n=SFIRST(tab);n<=SLAST(tab);n++){const open=n===1||SAMPLE.includes(n)||P.cleared.includes(n-1),d=P.cleared.includes(n),pl=open&&PLAYABLE.includes(n),C=cmeta(n);
  const ch=C?Math.min(C.steps.length,(P.ch&&P.ch[n])||0):0,pr=d?100:C?Math.round(ch/C.steps.length*100):0;
  h+=`<button class="cc ${n===sel?"on":""} ${d?"done":pl?"play":open?"":"lk"}" data-n="${n}" aria-disabled="${!open}" style="--sc:${PCOL[tab]}"><span class="wm">${String(n).padStart(2,"0")}</span><span class="cn">${n%10===0||n===101?"⭐ Finale · ":""}Level ${String(n).padStart(2,"0")}</span><span class="ct">${esc(caseName(n))}</span><span class="cr">${esc(open?(TEASE[n]?"“"+TEASE[n]+"”":CRIME[n-1]):"🔒 Finish the previous level")}</span>
   <span class="cs">${d?"✔ Done · 🎬 Reel":pl?(ch?"Continue ▸":"New level ▸"):open?"Coming soon":LOCK}</span><span class="cp"><i style="width:${pr}%"></i></span></button>`}
 $("stages").innerHTML=h}const n=sel,open=n===1||SAMPLE.includes(n)||P.cleared.includes(n-1),C=cmeta(n),d=P.cleared.includes(n);
 $("selInfo").innerHTML=C&&open?`<b style="color:var(--ink);font-size:16px">Level ${n}: ${esc(caseName(n))}</b> <span style="color:#94a3b8">· ${esc(CRIME[n-1])}</span><br>${d?`You have solved this level. ${P.best[n]?`Best: ${P.best[n]} XP · `:""}Watch the whole level's revision in the reel.`:`${TEASE[n]?`<span style="color:#fde68a">“${esc(TEASE[n])}”</span> · `:""}Spot the scammer's trick, tell your family, report it, armour your phone and reach the gang. ${C.steps.length} chapters · about ${C.mins||10} minutes.`}`
  :open?`<b style="color:var(--ink)">Level ${n}: ${esc(caseName(n))}</b> · ${esc(CRIME[n-1])}<br>Unlocked! This level is coming in the next update.`:`<b style="color:var(--ink)">Level ${n}: ${esc(caseName(n))}</b> · ${esc(CRIME[n-1])}<br>Finish the previous level to open this one.`;
 const bi=BKI(n);if(bi>=0&&tab===-1){const b=BKL()[bi];$("selInfo").innerHTML=`<b style="color:var(--ink);font-size:16px">Chapter ${bi+1}: ${esc(b.t)}</b> <span style="color:#fca5a5">· “${esc(b.tag)}”</span><br>${esc(b.sum)} <span style="color:#fde68a">First a ${CJ.story.mm(b.dur)} story, then the same crime in the game (you play: ${esc(b.hero)}).</span>`}
 $("reelB").classList.toggle("hide",!(d&&CJ.reels&&CJ.reels[n]));$("guideB").classList.toggle("hide",!(d&&CJ.guide&&CJ.guide.has(n)));
 $("howp").innerHTML=coarse?"Left thumb: walk · Right thumb: look around · <b>Talk</b> · <b>Auto</b>: straight to the destination · <b>Phone</b> · ready material in <b>Hint</b>":"<kbd>W A S D</kbd> walk · Drag the mouse: look around · <kbd>E</kbd> talk · <kbd>T</kbd> go by auto · <kbd>P</kbd> phone · <kbd>G</kbd> hint and ready material · No fighting: right decisions are your weapons";
 if(!LD.ok){loadDraw();return}$("play").textContent=bi>=0&&tab===-1&&noStory===n?"🎮 Start the game ▸":bi>=0&&tab===-1?(d?"🎧 Story + 🎮 play again":"🎧 Story + 🎮 start game ▸"):d?"Play again":"Level "+n+" ▸ Start";$("play").disabled=!PLAYABLE.includes(n)||!open}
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
 if(CJ.cases[n]||!CJ.loadCase){go();return}b.textContent="Loading the level…";
 CJ.loadCase(n).then(go,()=>{b.textContent=t;$("selInfo").innerHTML="<b style='color:#ff5a1f'>The level did not load. Check the internet and press again.</b>"})};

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
const objSet=v=>{objMin=v;$("obj").classList.toggle("min",v);$("objX").textContent=v?"▾":"✕";$("objX").setAttribute("aria-label",v?"Make bigger":"Make smaller");try{localStorage.setItem("cjObj",v?"min":"open")}catch(e){}};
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
  const pr=$("prompt"),bu=$("bUse");if(bu.classList.contains("near")!==!!G.near)bu.classList.toggle("near",!!G.near);if(G.near){pr.innerHTML=(coarse?"‘Talk’ button: ":"<kbd>E</kbd> ")+esc(G.near.t);pr.classList.remove("hide");}else pr.classList.add("hide")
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
const boot=()=>{drawLobby();requestAnimationFrame(loop);
 loadAll().then(()=>{try{buildWorld();mkPlayer()}catch(e){console.error(e)}LD.ok=true;drawLobby();setTimeout(()=>{lsky("dusk");lsky("night")},400)})};
const fontsReady=Promise.race([Promise.all([document.fonts.load("600 60px Teko","कट"),document.fonts.load("700 16px Hind","क")]),new Promise(r=>setTimeout(r,2500))]).catch(()=>{});
window.claude?.hot?.snapshot?.(()=>({P}));
const start=d=>{if(d&&d.P&&Array.isArray(d.P.cleared))P=d.P;fontsReady.then(boot)};
window.claude?.hot?.ready?window.claude.hot.ready(start):start(window.claude?.hot?.data??{});
})();
