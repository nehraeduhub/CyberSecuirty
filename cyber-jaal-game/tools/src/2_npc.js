function placeNPCs(){for(const k in NPCS){const g=NPCS[k].g;if(g.parent)g.parent.remove(g);delete NPCS[k]}for(let i=INT.length-1;i>=0;i--)if(INT[i].k==="npc")INT.splice(i,1);
 for(const n of CASE.npcs){const [px,pz,pry]=PLD[n.place],x=px+(n.at?n.at[0]:0),z=pz+(n.at?n.at[1]:0),ry=n.ry!=null?n.ry:pry,lk=typeof n.look==="string"?LOOKS[n.look]:n.look,m=mkChar(Object.assign({},lk||{}));
  const rock=n.seat==="rock"||(n.seat==null&&n.place==="neighbor"&&lk&&lk.anim==="Sitting");const lb=label(n.name,"#fff","rgba(15,12,9,.72)",.26);lb.position.y=rock?1.6:2.08;m.g.add(lb);
  if(rock&&ROCK){m.g.position.set(0,.02,-.06);ROCK.add(m.g);m.seat=1}else{m.g.position.set(x,H(x,z),z);m.g.rotation.y=ry;scene.add(m.g)}
  NPCS[n.id]=Object.assign(m,{x,z,ry0:ry,lb,def:n});INT.push({k:"npc",id:n.id,x,z,r:3.8,t:"बात करें: "+n.name,act:()=>CASE.talk(n.id,W)})}}
let PL=null,PLK="";const HERO0={shirt:0x7d9bb8,pants:0x34343f,skin:SKIN[1],hair:0x14100d};
function mkPlayer(look){const o=Object.assign({},look||HERO0,{phone:1}),k=JSON.stringify(o);if(PL&&PLK===k)return;if(PL&&PL.g.parent)PL.g.parent.remove(PL.g);PL=mkChar(o);PLK=k;PL.face=0;scene.add(PL.g);PL.g.visible=false}

