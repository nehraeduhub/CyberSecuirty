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
if(!T){$("selInfo").innerHTML="<b style='color:#ff5a1f'>3D इंजन लोड नहीं हुआ। इंटरनेट जाँचकर पेज फिर से खोलें।</b>";return}

