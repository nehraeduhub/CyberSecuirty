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
function loadDraw(){const b=$("play");if(!b||LD.ok)return;const p=LD.n?Math.round(LD.d/LD.n*100):0;b.disabled=true;b.textContent=`शहर बन रहा है… ${p}%`}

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
const SHOPS=["आदर्श किराना स्टोर","गुप्ता मेडिकल","श्री गणेश मोबाइल","अग्रवाल स्वीट्स","न्यू फैशन टेलर्स","जय माँ हार्डवेयर","सोनी फोटो स्टूडियो","राजू टी स्टॉल","बाबा ढाबा","किसान बीज भंडार","शिव इलेक्ट्रिकल्स","मॉडर्न सैलून","कृष्णा डेयरी","महावीर स्टेशनरी","सिटी ज्वेलर्स","राहुल साइबर कैफ़े"];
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
 const lbl=label(army?"सेना":"पुलिस","#fff",army?"rgba(59,67,34,.92)":"rgba(29,78,216,.9)",.2);lbl.position.set(0,1.25,2.32);g.add(lbl);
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
  prop("barrel_stove",x+.8,.95,z-.4,0,.55);prop("plastic_monobloc_chair_01",x-1.2,0,z+1.6,2.6);prop("plastic_monobloc_chair_01",x+1.3,0,z+1.7,3.6);sign("राजू टी स्टॉल",2.6,.6,x,2.35,z-1.42,0,SSTY[3]);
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
  const lb=label("सुराग "+(i+1),"#ffd166","rgba(15,12,9,.72)",.5);lb.position.set(c[0],y+1.4,c[1]);scene.add(lb);
  const ring=new T.Mesh(new T.RingGeometry(.9,1.05,32),new T.MeshBasicMaterial({color:0xffc14e,transparent:true,opacity:.8,side:T.DoubleSide,toneMapped:false}));ring.rotation.x=-Math.PI/2;ring.position.set(c[0],H(c[0],c[1])+.05,c[1]);scene.add(ring);
  INT.push({k:"crate",i,x:c[0],z:c[1],r:2.6,auto:1,t:"सुराग फाइल उठाएँ",act:()=>crateModal(i),meshes:[g,lb,ring],spin:g,beacon:ring})});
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
 wbox(sm(0x9b1c1c,.7),14.06,.9,9.06,x,0,fz+4.5,0,2);sign("पुलिस चौकी",6,1.1,x,3.6,fz-.12,Math.PI,["#1e3a8a","#ffffff"],"थाना कोतवाली · Dial 112");
 wbox(M.tin,8,.06,4,x,2.7,fz-2,0,2);[-3.8,3.8].forEach(dx=>[-3.8,-.2].forEach(dz=>wbox(M.iron,.09,2.7,.09,x+dx,0,fz+dz,0,1)));
 prop("metal_office_desk",x,0,fz-2.1,Math.PI,1);prop("plastic_monobloc_chair_01",x+.7,0,fz-.5,Math.PI);prop("plastic_monobloc_chair_01",x-1.5,0,fz-3.5,.3);colRect(x,fz-2.1,2,1,0,.8);
 prop("security_light",x+5,2.6,fz-.05,Math.PI,1.4);
 [-9,-6.5].forEach(dx=>{prop("concrete_road_barrier",x+dx,0,fz-3.4,0,1.3);colRect(x+dx,fz-3.4,2,.6,0,1)});
 jeep(x+11,fz-6.4,Math.PI/2);
 const ps=panel((k,w,h)=>{k.fillStyle="#fef9c3";k.fillRect(0,0,w,h);k.fillStyle="#991b1b";k.font="700 52px Hind";k.textAlign="center";k.fillText("सावधान!",w/2,62);k.fillStyle="#111";k.font="600 34px Hind";
  ["पुलिस कभी वीडियो कॉल पर","‘डिजिटल अरेस्ट’ नहीं करती।","पैसे माँगे तो: 1930"].forEach((l,i)=>k.fillText(l,w/2,120+i*46))},1.3,1.3,512,512,.05);ps.position.set(x-3.5,1.7,fz-.07);ps.rotation.y=Math.PI;scene.add(ps);EMIS.push(ps.material)}
/* cyber cell: white building with a glass front; desks, laptops and a 1930 screen visible inside */
function buildCell(){const x=40,fz=59.5,w=18,d=11,cz=fz+d/2;
 const up=bld(x,cz,Math.PI,w,d,2,{wall:M.stucco,hollow:true,noDoor:true,lit:.95,tank:true,k0:1});
 wbox(M.stucco,w,3.2,d,x,3.6,cz,0,3);wbox(M.stucco,w,3.6,.3,x,0,cz+d/2-.15,0,3);[-1,1].forEach(s=>wbox(M.stucco,.3,3.6,d,x+s*(w/2-.15),0,cz,0,3));
 wbox(M.tiles,w-.6,.06,d-.6,x,0,cz,0,1.2);wbox(M.paint,w-.6,.1,d-.6,x,3.5,cz,0,2);
 bput(M.glass,new T.PlaneGeometry(w-.6,3.4),MX(x,1.8,fz+.05,Math.PI));for(let k=-3;k<=3;k++)wbox(M.iron,.08,3.5,.08,x+k*2.85,0,fz+.05,0,1);
 sign("साइबर सेल",7,1.2,x,4.35,fz-.12,Math.PI,["#0f172a","#5eead4"],"Cyber Crime Helpline 1930");
 for(const [dx,dz] of [[-5,3],[0,3],[5,3],[-4,6.6],[4,6.6]]){prop("metal_office_desk",x+dx,0,fz+dz,Math.PI,.9);prop("classic_laptop",x+dx,.71,fz+dz-.05,Math.PI,.8);prop("modern_arm_chair_01",x+dx,0,fz+dz+1,Math.PI,.9)}
 for(const dx of [-5,0,5])prop("mounted_fluorescent_lights",x+dx,3.48,fz+4,0,1.2);
 const scr=panel((k,w,h)=>{k.fillStyle="#04131a";k.fillRect(0,0,w,h);k.fillStyle="#5eead4";k.font="700 150px Teko, sans-serif";k.textAlign="center";k.fillText("1930",w/2,160);k.fillStyle="#e0f7ff";k.font="600 40px Hind";k.fillText("साइबर ठगी? तुरंत कॉल करें",w/2,222)},3,1.5,512,256,1.1);
 scr.position.set(x,1.9,fz+d-.4);scr.rotation.y=Math.PI;scene.add(scr);EMIS.push(scr.material);
 const il=new T.PointLight(0xdff3ff,0,14,2);il.position.set(x,3,fz+4);scene.add(il);LAMPS.push({x,y:3,z:fz+4,fixed:il,cool:1});
 board(x-12,fz-4.8,Math.PI+.35,["1930","साइबर हेल्पलाइन · 24x7"],"#62d3ea");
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
 BARR.sign=label("प्रवेश निषेध · बंद गली","#fff","rgba(185,28,28,.92)",.6);BARR.sign.position.set(62,2.4,-7.4);scene.add(BARR.sign)}

/* house nameplates: each case has its own family */
const PLATES={};
function plate(k,w,h,x,y,z,ry,bg,fg){const p=panel(()=>{},w,h,384,96,.05);p.position.set(x,y,z);p.rotation.y=ry;scene.add(p);PLATES[k]={p,bg,fg};EMIS.push(p.material)}
function setPlate(k,txt){const P=PLATES[k];if(!P)return;const t=P.p.material.map,c=t.image,x=c.getContext("2d");x.fillStyle=P.bg;x.fillRect(0,0,c.width,c.height);x.strokeStyle=P.fg;x.lineWidth=5;x.strokeRect(6,6,c.width-12,c.height-12);
 x.fillStyle=P.fg;x.textAlign="center";x.textBaseline="middle";let s=58;do{x.font=`700 ${s}px Hind, sans-serif`;s-=4}while(x.measureText(txt).width>c.width-40&&s>20);x.fillText(txt,c.width/2,c.height/2+3);t.needsUpdate=true}
/* the gang's den looks different in every case: a painted backdrop on the back wall */
function hqDraw(k,W,Hh,kind){k.save();k.textAlign="center";k.textBaseline="middle";const cap=(t,y,c="#fff",s=.08)=>{k.font=`600 ${Hh*s|0}px Hind`;k.fillStyle=c;k.fillText(t,W/2,y)};
 if(kind==="honey"){k.fillStyle="#2a1622";k.fillRect(0,0,W,Hh);const nm=["रिया","पूजा","नेहा","सिमरन","काव्या","अनु","प्रीति","सोनम"];
  for(let i=0;i<8;i++){const x=60+i*(W-120)/7.6,y=Hh*.18+(i%2)*Hh*.26;k.fillStyle="#f9d6e4";k.fillRect(x,y,96,112);k.fillStyle=["#e0a0b8","#d6b48a","#c98f72","#e6c3a3"][i%4];k.beginPath();k.arc(x+48,y+46,26,0,7);k.fill();k.fillRect(x+18,y+76,60,36);
   k.fillStyle="#831843";k.font=`600 22px Hind`;k.fillText(nm[i],x+48,y+128);k.strokeStyle="#ef4444";k.lineWidth=5;k.beginPath();k.moveTo(x,y);k.lineTo(x+96,y+112);k.stroke()}
  cap("एक आदमी · आठ ‘लड़कियाँ’ · सब नकली प्रोफ़ाइल",Hh*.84,"#fda4af")}
 else if(kind==="sext"){k.fillStyle="#140d1f";k.fillRect(0,0,W,Hh);k.strokeStyle="#f5f3ff";k.lineWidth=16;k.beginPath();k.arc(W*.22,Hh*.42,Hh*.24,0,7);k.stroke();
  for(let i=0;i<6;i++){const x=W*.42+(i%3)*W*.18,y=Hh*.12+Math.floor(i/3)*Hh*.33;k.fillStyle="#1f2937";k.fillRect(x,y,W*.16,Hh*.27);k.fillStyle="#6b21a8";k.filter="blur(6px)";k.fillRect(x+12,y+12,W*.16-24,Hh*.27-24);k.filter="none";k.fillStyle="#ef4444";k.font="700 26px Teko, sans-serif";k.fillText("● REC",x+44,y+26)}
  cap("रिकॉर्ड की गई वीडियो कॉल · ब्लैकमेल की फाइलें",Hh*.86,"#e9d5ff")}
 else if(kind==="deep"){k.fillStyle="#16a34a";k.fillRect(0,0,W*.42,Hh);k.fillStyle="#0b1220";k.fillRect(W*.42,0,W*.58,Hh);
  for(let i=0;i<2;i++){const x=W*.47+i*W*.26,y=Hh*.14;k.fillStyle="#111827";k.fillRect(x,y,W*.22,Hh*.5);k.strokeStyle="#22d3ee";k.lineWidth=2;const cx=x+W*.11,cy=y+Hh*.25;
   for(let a=0;a<12;a++){k.beginPath();k.ellipse(cx,cy,40+a*3,56,0,0,7);k.stroke()}for(let r=-3;r<=3;r++){k.beginPath();k.moveTo(cx-60,cy+r*14);k.lineTo(cx+60,cy+r*14);k.stroke()}}
  k.fillStyle="#fff";k.font=`700 ${Hh*.1|0}px Teko, sans-serif`;k.fillText("GREEN SCREEN",W*.21,Hh*.5);cap("AI चेहरा + नकली आवाज़ = डीपफेक",Hh*.82,"#a5f3fc")}
 else if(kind==="voice"){k.fillStyle="#0c1a2b";k.fillRect(0,0,W,Hh);k.strokeStyle="#38bdf8";k.lineWidth=4;k.beginPath();for(let x=0;x<W;x+=4){const y=Hh*.4+Math.sin(x*.05)*Math.sin(x*.011)*Hh*.22;x?k.lineTo(x,y):k.moveTo(x,y)}k.stroke();
  k.fillStyle="#fbbf24";k.font=`700 ${Hh*.09|0}px Teko, sans-serif`;["“पापा… बचाओ” · क्लोन 1","आवाज़ का नमूना: 30 सेकंड की रील"].forEach((t,i)=>k.fillText(t,W/2,Hh*(.66+i*.1)));cap("AI वॉइस क्लोन लैब",Hh*.14,"#7dd3fc",.1)}
 else if(kind==="otp"){k.fillStyle="#111827";k.fillRect(0,0,W,Hh);for(let i=0;i<24;i++){const x=40+(i%12)*(W-80)/12,y=Hh*.12+Math.floor(i/12)*Hh*.32;k.fillStyle="#0f172a";k.fillRect(x,y,60,104);k.fillStyle="#22c55e";k.fillRect(x+6,y+8,48,80);k.fillStyle="#052e16";k.font="700 18px Teko, sans-serif";k.fillText(String(100000+i*37717%899999).slice(0,6),x+30,y+48)}
  cap("चोरी के व्हाट्सऐप खाते · OTP गिरोह",Hh*.86,"#bbf7d0")}
 else if(kind==="apk"){k.fillStyle="#0b1f14";k.fillRect(0,0,W,Hh);for(let i=0;i<10;i++){const x=50+(i%5)*(W-100)/5,y=Hh*.1+Math.floor(i/5)*Hh*.34;k.fillStyle="#14532d";k.fillRect(x,y,W*.15,Hh*.26);k.fillStyle="#4ade80";k.beginPath();k.arc(x+W*.075,y+Hh*.1,22,Math.PI,0);k.fill();k.fillRect(x+W*.075-22,y+Hh*.1,44,30);k.fillStyle="#bbf7d0";k.font="700 20px Teko, sans-serif";k.fillText(".APK",x+W*.075,y+Hh*.21)}
  cap("नकली ‘सैलरी कैलकुलेटर’ ऐप · चोरी के OTP",Hh*.86,"#bbf7d0")}
 else if(kind==="spy"){k.fillStyle="#0a0f1c";k.fillRect(0,0,W,Hh);for(let i=0;i<6;i++){const x=W*.06+i*W*.15,y=Hh*.14;k.fillStyle="#1e293b";k.fillRect(x,y,W*.12,Hh*.5);k.fillStyle="#22c55e";k.beginPath();k.arc(x+W*.1,y+18,7,0,7);k.fill();k.strokeStyle="#38bdf8";k.lineWidth=3;k.beginPath();for(let j=0;j<W*.1;j+=3){const yy=y+Hh*.28+Math.sin((j+i*20)*.2)*Hh*.06;j?k.lineTo(x+8+j,yy):k.moveTo(x+8+j,yy)}k.stroke()}
  cap("सुने जा रहे फोन · माइक, लोकेशन, कैमरा",Hh*.82,"#7dd3fc")}
 else if(kind==="fprof"){k.fillStyle="#2a1622";k.fillRect(0,0,W,Hh);const nm=["सिमरन","जसलीन","प्रिया","सिमरन","जसलीन","प्रिया"];for(let i=0;i<6;i++){const x=70+i*(W-140)/5.6,y=Hh*.18;k.fillStyle="#fce7f3";k.fillRect(x,y,110,130);k.fillStyle="#d9a07a";k.beginPath();k.arc(x+55,y+52,28,0,7);k.fill();k.fillStyle="#1c1210";k.fillRect(x+25,y+20,60,18);k.fillStyle="#be185d";k.fillRect(x+22,y+86,66,44);k.fillStyle="#831843";k.font="600 22px Hind";k.fillText(nm[i],x+55,y+150)}
  k.fillStyle="#fbbf24";k.font="700 30px Teko, sans-serif";k.fillText("▶ LOOP 0:06",W/2,Hh*.72);cap("एक चेहरा, कई नाम · वीडियो कॉल की रिकॉर्डिंग",Hh*.86,"#fda4af")}
 else if(kind==="osint"){k.fillStyle="#101826";k.fillRect(0,0,W,Hh);const pts=[[.15,.3],[.3,.55],[.45,.25],[.6,.5],[.75,.3],[.88,.6],[.22,.7],[.68,.72]];k.strokeStyle="#ef4444";k.lineWidth=3;k.beginPath();pts.forEach((p,i)=>{i?k.lineTo(W*p[0],Hh*p[1]):k.moveTo(W*p[0],Hh*p[1])});k.stroke();
  pts.forEach(p=>{k.fillStyle="#fef3c7";k.fillRect(W*p[0]-34,Hh*p[1]-26,68,52);k.fillStyle="#ef4444";k.beginPath();k.arc(W*p[0],Hh*p[1]-26,7,0,7);k.fill()});cap("जवानों की खुली पोस्ट से बना नक्शा · 325 रिक्वेस्ट",Hh*.9,"#fde68a")}
 /* any other hideout: {bg, col, icon, title, lines:[…]} from the case, a wall of the gang's fake material */
 else if(kind&&typeof kind==="object"){k.fillStyle=kind.bg||"#1a1020";k.fillRect(0,0,W,Hh);const ln=kind.lines||[];
  for(let i=0;i<6;i++){const x=W*.05+(i%3)*W*.31,y=Hh*.08+Math.floor(i/3)*Hh*.3;k.fillStyle="#f8fafc14";k.fillRect(x,y,W*.28,Hh*.25);k.fillStyle=kind.col||"#fca5a5";
   k.font=`700 ${Hh*.1|0}px Hind, sans-serif`;k.fillText(kind.icon||"⚠",x+W*.14,y+Hh*.09);k.font=`600 ${Hh*.045|0}px Hind`;k.fillStyle="#f1f5f9";k.fillText(ln[i%Math.max(1,ln.length)]||"",x+W*.14,y+Hh*.19)}
  cap(kind.title||"",Hh*.85,kind.col||"#fca5a5")}
 else{k.fillStyle="#13284a";k.fillRect(0,0,W,Hh);k.fillStyle="#ff9933";k.fillRect(0,0,W*.18,Hh);k.fillStyle="#138808";k.fillRect(W*.82,0,W*.18,Hh);
  k.strokeStyle="#e8c35a";k.lineWidth=10;k.beginPath();k.arc(W/2,Hh*.42,Hh*.25,0,7);k.stroke();k.fillStyle="#e8c35a";k.font=`700 ${Hh*.16|0}px Teko, sans-serif`;k.fillText("C B I",W/2,Hh*.47);
  cap("‘केंद्रीय जाँच’ (नकली सेट)",Hh*.85)}
 k.restore()}
function hqArt(kind){const p=HQ&&HQ.userData.art;if(!p)return;const t=p.material.map,c=t.image;hqDraw(c.getContext("2d"),c.width,c.height,kind);t.needsUpdate=true}
/* army unit (Honey Trap): compound wall, boom gate, sentry post, flag, barracks */
let BOOM=null,FLAG=null;
function buildArmy(){const x=88,fz=58.6,ol=sm(0x4b5320,.8),wh=sm(0xf1efe6,.7);
 [[78.25,13.5],[97.75,13.5]].forEach(([cx,w])=>{wbox(M.stucco,w,1.9,.32,cx,0,fz,0,2,true);wbox(ol,w,.18,.36,cx,1.9,fz,0,1)});
 [-1,1].forEach(s=>{wbox(M.stucco,.32,1.9,24,x+s*16,0,fz+12,0,2,true);wbox(ol,.36,.18,24,x+s*16,1.9,fz+12,0,1)});wbox(M.stucco,32,1.9,.32,x,0,fz+24,0,2,true);
 [-3.2,3.2].forEach(dx=>{wbox(wh,.7,2.8,.7,x+dx,0,fz,0,1,true);wbox(ol,.8,.2,.8,x+dx,2.8,fz,0,1)});
 sign("सैन्य क्षेत्र · प्रवेश निषेध",6.4,.7,x,3.4,fz-.4,Math.PI,["#3b4322","#fef3c7"]);wbox(M.iron,6.8,.12,.12,x,3.02,fz-.3,0,1);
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
 sign("सैन्य इकाई · सुरक्षा कार्यालय",8,.9,x,3.1,fz+14.38,Math.PI,["#3b4322","#ffffff"]);
 jeep(x+10,fz+7,Math.PI*.9,scene,1);prop("security_light",x+3.2,2.6,fz-.36,Math.PI,1.2);prop("plastic_monobloc_chair_01",x+5.6,0,fz+3,Math.PI*.8)}
/* bank branch with an ATM (Voice Clone): blue band, glass doors, a guard's chair, a warning poster */
function buildBank(){const x=-95,fz=-8.6;bld(x,fz-5.5,0,14,11,2,{wall:M.stucco,noDoor:true,lit:.9,tank:true,k0:1,bal:false});
 wbox(sm(0x1e3a8a,.5),14.1,3.2,11.1,x,0,fz-5.5,0,2);wbox(M.tiles,11,.28,1.5,x,0,fz+.75,0,1.2);PLAT.push([x-5.5,x+5.5,fz,fz+1.5,.28]);
 bput(M.glass,new T.PlaneGeometry(3.4,2.5),MX(x-1.5,1.55,fz+.07));wbox(M.iron,.08,2.6,.08,x-1.5,.28,fz+.08,0,1);bput(M.shopL,new T.PlaneGeometry(3.3,2.4),MX(x-1.5,1.55,fz+.04));
 sign("जन सेवा बैंक",9,1.1,x,3.6,fz+.12,0,["#1e3a8a","#ffffff"],"शाखा: कॉलोनी रोड · ATM 24x7");
 const atm=panel((k,w,h)=>{k.fillStyle="#0f172a";k.fillRect(0,0,w,h);k.fillStyle="#fbbf24";k.font="700 110px Teko, sans-serif";k.textAlign="center";k.fillText("ATM",w/2,120);k.fillStyle="#e0f2fe";k.font="600 30px Hind";k.fillText("पैसे जमा / निकासी",w/2,190)},1.6,1.6,256,256,.8);
 atm.position.set(x+4,1.5,fz+.08);scene.add(atm);EMIS.push(atm.material);wbox(sm(0x94a3b8,.4,.6),1.9,2.6,.3,x+4,.28,fz-.1,0,1);
 const ps=panel((k,w,h)=>{k.fillStyle="#fff7ed";k.fillRect(0,0,w,h);k.fillStyle="#b91c1c";k.font="700 46px Hind";k.textAlign="center";k.fillText("सावधान!",w/2,58);k.fillStyle="#111";k.font="600 30px Hind";
  ["बैंक कभी OTP, PIN","या पासवर्ड नहीं माँगता।","घबराहट में पैसे न भेजें।"].forEach((l,i)=>k.fillText(l,w/2,112+i*42))},1.1,1.1,384,384,.05);ps.position.set(x+1.4,1.6,fz+.06);scene.add(ps);EMIS.push(ps.material);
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

