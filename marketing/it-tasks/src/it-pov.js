// POV editing for Daily IT Task reels: the work happens on a real-looking Windows 11 desktop (wallpaper, taskbar),
// a camera zooms in where the action is (pointer / caret), and new screens: start (search → Run as administrator → UAC),
// browser2 (page loading: fail / ok), notepad (type + Save As), desk (right-click file → Run as administrator → it runs).
// Timing anchors use the scene's sentence spans (s.sents) and are mirrored in marks.py.
const POV=new Set(['run','regedit','term','explorer','window','start','browser2','notepad','desk']);
const SS=s=>(s.sents||[]).map(z=>[z[0]-s.start,z[1]-s.start]);
const WIN11=`<span style="display:inline-grid;grid-template-columns:1fr 1fr;gap:3px;width:34px;height:34px">${'<i style="background:linear-gradient(135deg,#3ec1ff,#0067c0)"></i>'.repeat(4)}</span>`;
function deskHTML(s){if(T.os=='ubuntu')return `<div class="abs" style="left:24px;top:400px;width:1032px;height:850px;background:radial-gradient(ellipse 70% 60% at 70% 80%,#e95420 0%,transparent 60%),radial-gradient(ellipse 60% 60% at 20% 20%,#77216f 0%,transparent 65%),linear-gradient(160deg,#2c001e,#5e2750 60%,#e95420)"></div>
 <div class="abs" style="left:24px;top:400px;width:1032px;height:40px;z-index:7;background:#1d1d1d;color:#eee;display:flex;align-items:center;justify-content:space-between;padding:0 20px;font:600 20px Mukta"><span>Activities</span><span>Mon 30 Nov  10:24</span><span>📶 🔊 🔋</span></div>
 <div class="abs" style="left:24px;top:440px;width:70px;height:810px;z-index:1;background:rgba(20,20,20,.75);display:flex;flex-direction:column;align-items:center;gap:22px;padding-top:20px;font-size:38px">${['🦊','📁','🖥️','⚙️','🗑️'].map(x=>`<span>${x}</span>`).join('')}</div>`;
 return `<div class="abs" style="left:24px;top:400px;width:1032px;height:850px;background:radial-gradient(ellipse 60% 50% at 30% 75%,#7ab8ff 0%,transparent 60%),radial-gradient(ellipse 55% 60% at 75% 35%,#2f6cf0 0%,transparent 65%),radial-gradient(ellipse 40% 35% at 55% 60%,#bcd9ff 0%,transparent 70%),linear-gradient(160deg,#071a52,#0f3bb0 55%,#5c9cff)"></div>
 ${s.icons!==false?`<div class="abs" style="left:44px;top:420px;display:flex;flex-direction:column;gap:26px;font:600 20px Mukta;color:#fff;text-align:center;text-shadow:0 2px 6px #000">${[['🗑️','Recycle Bin'],['💻','This PC']].map(([a,b])=>`<div style="width:110px"><div style="font-size:52px">${a}</div>${b}</div>`).join('')}</div>`:''}
 <div class="abs tbk" style="left:24px;top:1188px;width:1032px;height:62px;z-index:7;background:rgba(238,242,248,.92);border-top:1px solid #fff;display:flex;align-items:center;justify-content:center;gap:22px">
  <span class="stb" style="display:grid;place-items:center;width:52px;height:52px;border-radius:8px">${WIN11}</span>
  <span style="display:flex;align-items:center;gap:8px;width:190px;height:44px;border-radius:22px;background:#fff;border:1px solid #d5dbe5;padding:0 16px;font:600 20px Mukta;color:#556">🔍 Search</span>
  ${['📁','🌐','🛍️','⬛'].map(x=>`<span style="font-size:34px">${x}</span>`).join('')}
  <span style="position:absolute;right:20px;font:600 18px/1.2 Mukta;color:#222;text-align:right">📶 🔊 🔋&nbsp;&nbsp;<span style="display:inline-block;vertical-align:middle">10:24 AM<br>30-11-2026</span></span></div>`}
function uacHTML(app){return `<div class="abs uac" style="left:24px;top:400px;width:1032px;height:850px;z-index:8;background:rgba(0,0,0,.55);opacity:0">
 <div class="abs uacb" style="left:150px;right:150px;top:160px;background:#fff;color:#1b1f2a;border-radius:12px;overflow:hidden;box-shadow:0 30px 90px #000a">
  <div style="padding:22px 30px;background:#f3f3f3;font:600 24px Mukta">User Account Control</div>
  <div style="padding:24px 30px;font:800 32px/1.3 Mukta">Do you want to allow this app to make changes to your device?</div>
  <div style="padding:0 30px;display:flex;gap:18px;align-items:center;font:600 26px Mukta"><span style="font-size:52px">🛡️</span><div>${app||'Windows Command Processor'}<div style="font:600 20px Mukta;color:#556">Verified publisher: Microsoft Windows</div></div></div>
  <div style="display:flex;gap:18px;padding:26px 30px"><span class="uy" style="flex:1;text-align:center;padding:12px;border-radius:6px;background:#0067c0;color:#fff;font:800 28px Mukta">Yes</span><span style="flex:1;text-align:center;padding:12px;border-radius:6px;background:#e6e6e6;font:800 28px Mukta">No</span></div></div></div>`}
function uacAnim(e,t,t0,t1){const u=$('.uac',e);if(!u)return;const a=io(P(t,t0,t0+.3)),b=1-io(P(t,t1+.15,t1+.4));u.style.opacity=Math.min(a,b);$('.uacb',u).style.transform=`scale(${.9+.1*a})`;$('.uy',u).style.filter=t>=t1&&t<t1+.2?'brightness(.75)':'none'}

Object.assign(ITSC,{
start:{html:s=>`<div class="head">${s.head}</div>
  <div class="win stm" style="left:130px;right:130px;top:460px;height:700px;opacity:0;background:rgba(246,248,252,.97)">
   <div style="margin:26px 30px;height:62px;border-radius:31px;border:2px solid #0067c0;display:flex;align-items:center;gap:14px;padding:0 24px;font:600 28px Mukta"><span>🔍</span><span class="q mono" style="font-size:28px"></span></div>
   <div class="res" style="display:flex;gap:16px;padding:0 24px;opacity:0">
    <div style="flex:1"><div style="font:800 22px Mukta;color:#556;margin:6px 8px">Best match</div>
     <div style="display:flex;gap:16px;align-items:center;padding:16px;border-radius:8px;background:#dde9f9"><span style="font-size:54px">⬛</span><div style="font:800 26px Mukta">${s.app||'Command Prompt'}<div style="font:600 20px Mukta;color:#556">App</div></div></div></div>
    <div style="flex:1;background:#fff;border-radius:10px;padding:20px;text-align:center"><div style="font-size:70px">⬛</div><div style="font:800 26px Mukta">${s.app||'Command Prompt'}</div><div style="font:600 20px Mukta;color:#556;margin-bottom:12px">App</div>
     ${['↗ Open','🛡️ Run as administrator','📂 Open file location','📌 Pin to Start'].map((x,i)=>`<div class="${i==1?'ra':''}" style="text-align:left;padding:12px 14px;border-radius:6px;font:600 23px Mukta">${x}</div>`).join('')}</div></div></div>
  ${uacHTML(s.uacApp)}${PTR}`,
 anim(e,t,d){const s=T.cur,S=SS(s),k=S.length>1,tClick=k?S[1][0]+(S[1][1]-S[1][0])*.45:d*.55,tYes=k?S[1][1]-.15:d*.85,[x,dn,te]=typed(s.query||'cmd',t,.9,.6);
  const m=$('.stm',e),a=oc(P(t,.35,.75));m.style.opacity=a;m.style.transform=`translateY(${(1-a)*300}px)`;$('.q',e).innerHTML=esc(x)+(dn?'':caret(t));$('.res',e).style.opacity=oc(P(t,te+.1,te+.4));
  const ra=$('.ra',e);ra.style.background=t>=tClick-.6?'#dde9f9':'none';ra.style.fontWeight=800;
  pointer(e,t,[[0,[300,1230]],[.25,center('.stb',e)],[tClick-.15,center(ra,e)],[tClick+.5,[620,900]],[tYes-.1,[480,880]]],[.3,tClick,tYes]);
  uacAnim(e,t,tClick+.2,tYes)}},

browser2:{html:s=>`<div class="head">${s.head}</div>
  <div class="win wn" style="left:40px;right:40px;top:440px;height:730px">
   <div style="height:54px;background:#e8ecf2;display:flex;align-items:flex-end;padding:0 14px;gap:8px"><span style="background:#fff;border-radius:10px 10px 0 0;padding:10px 22px;font:600 22px Mukta;width:320px;white-space:nowrap;overflow:hidden"><span class="fv">🌐</span> ${s.tab||'New tab'}</span><span style="font:600 26px Mukta;color:#556;padding-bottom:10px">＋</span><span style="margin-left:auto;font:600 22px Mukta;color:#556;padding-bottom:12px">—&nbsp;&nbsp;☐&nbsp;&nbsp;✕</span></div>
   <div style="display:flex;gap:14px;align-items:center;padding:10px 16px;background:#fff;border-bottom:1px solid #e3e7ee"><span style="font:600 26px Mukta;color:#556">← → <span class="rl">⟳</span></span><div class="url mono" style="flex:1;height:50px;border-radius:25px;background:#f1f3f6;padding:9px 20px;font-size:23px;white-space:nowrap;overflow:hidden"></div></div>
   <div class="pg0 abs" style="left:0;right:0;top:120px;bottom:0;display:grid;place-items:center"><div class="spin" style="width:110px;height:110px;border-radius:50%;border:12px solid #dbe3ee;border-top-color:#0067c0"></div></div>
   ${s.mode=='fail'?`<div class="pg1 abs" style="left:60px;right:60px;top:200px;opacity:0;color:#1b1f2a"><div style="font-size:110px">😕</div><div style="font:800 46px Mukta;margin-top:10px">Hmmm… can't reach this page</div>
     <div style="font:600 26px/1.5 Mukta;color:#556;margin-top:14px">${s.msg||`Check if there is a typo in ${esc(s.url||'www.example.com')}.`}</div><div class="mono" style="font-size:22px;color:#777;margin-top:26px">${s.code||'DNS_PROBE_FINISHED_NXDOMAIN'}</div>
     <div style="display:inline-block;margin-top:30px;padding:12px 32px;border-radius:8px;background:#0067c0;color:#fff;font:800 26px Mukta">Refresh</div></div>`
   :s.mode=='block'?`<div class="pg1 abs" style="left:0;right:0;top:120px;bottom:0;opacity:0;background:#fff;color:#1b1f2a"><div style="height:90px;background:#b91c1c;display:flex;align-items:center;padding:0 34px;color:#fff;font:800 36px Mukta">🛡️ Web Page Blocked!</div>
     <div style="padding:34px;font:600 27px/1.6 Mukta"><div>The page you have requested has been blocked by your organization's web filter.</div><div style="margin-top:18px"><b>URL:</b> ${esc(s.url||'')}</div><div><b>Category:</b> ${esc(s.category||'Social Networking')}</div><div style="margin-top:26px;display:inline-block;padding:10px 26px;border-radius:10px;background:#fee2e2;color:#b91c1c;font:800 30px Mukta">🚫 Access Denied</div></div></div>`
   :`<div class="pg1 abs" style="left:0;right:0;top:120px;bottom:0;opacity:0;background:#fff"><div style="height:90px;background:linear-gradient(90deg,#0b3a8c,#2563eb);display:flex;align-items:center;padding:0 34px;color:#fff;font:800 34px Mukta">🌐 ${esc(s.site||'Example News')}</div>
     <div style="padding:30px 34px"><div style="height:200px;border-radius:14px;background:linear-gradient(135deg,#c7d8f5,#eef3fb)"></div>${[90,75,82,60].map(w=>`<div style="height:22px;width:${w}%;margin-top:22px;border-radius:6px;background:#e5e9f0"></div>`).join('')}</div>
     <div class="okst abs" style="right:40px;top:130px;padding:12px 26px;border-radius:14px;background:#16a34a;color:#fff;font:800 36px Mukta;box-shadow:0 14px 40px #16a34a66">✅ ${s.okText||'Page Loaded!'}</div></div>`}</div>`,
 anim(e,t,d){const s=T.cur,[x,dn,te]=typed(s.url||'www.example.com',t,.4,1.1),fail=s.mode=='fail'||s.mode=='block',tl=fail?Math.max(te+1.2,d*.5):te+.7;pop(e,'.wn',t,0);
  $('.url',e).innerHTML=esc(x)+(dn?'':caret(t));const sp=$('.spin',e);sp.style.transform=`rotate(${t*400}deg)`;$('.pg0',e).style.opacity=t>te&&t<tl?1:0;
  const a=ob(P(t,tl,tl+.4)),p1=$('.pg1',e);p1.style.opacity=t>=tl?cl(a*2):0;p1.style.transform=`scale(${.96+.04*a})`;
  if(s.mode=='ok'||!s.mode){const o=$('.okst',e),b=ob(P(t,tl+.4,tl+.8));o.style.transform=`scale(${b}) rotate(-4deg)`;o.style.opacity=cl(b*2)}else if(fail){$('.rl',e).style.color=(t*2|0)%2?'#e11d2e':'#556'}}},

notepad:{html:s=>`<div class="head">${s.head}</div>
  <div class="win wn" style="left:40px;right:40px;top:440px;height:730px">${tbar('📝','Untitled - Notepad')}
   <div style="display:flex;gap:30px;padding:8px 22px;font:600 24px Mukta;color:#333;border-bottom:1px solid #e3e7ee">File Edit View</div>
   <div class="nt mono" style="padding:20px 26px;font-size:28px;line-height:1.5;white-space:pre-wrap;color:#111"></div></div>
  <div class="win sv" style="left:110px;right:110px;top:640px;z-index:5;opacity:0;box-shadow:0 30px 120px #000b">${tbar('💾','Save As')}
   <div style="padding:20px 28px;font:600 25px Mukta"><div style="color:#556">📁 This PC › Desktop</div>
    <div style="display:flex;gap:14px;align-items:center;margin-top:18px">File name: <div class="fn mono" style="flex:1;height:52px;border:3px solid #0067c0;border-radius:4px;padding:8px 12px;font-size:26px"></div></div>
    <div style="display:flex;gap:14px;align-items:center;margin-top:12px">Save as type: <div style="flex:1;height:52px;border:2px solid #c9d1dd;border-radius:4px;padding:8px 12px">All files (*.*) ▾</div></div>
    <div style="display:flex;justify-content:flex-end;gap:16px;margin-top:20px"><span class="svb" style="padding:10px 44px;border-radius:6px;background:#0067c0;color:#fff;font:800 26px Mukta">Save</span><span style="padding:10px 34px;border-radius:6px;background:#eee;font:800 26px Mukta">Cancel</span></div></div></div>${PTR}`,
 anim(e,t,d){const s=T.cur,S=SS(s),L=S.length>1?S[1]:[.3,d],dur=L[1]-L[0],t0=L[0],tS=t0+dur*.62,tF=tS+.4,tSave=L[1]-.1,[x,dn]=typed(s.text,t,t0,dur*.55);pop(e,'.wn',t,0);
  $('.nt',e).innerHTML=esc(x)+(dn?'':caret(t));const sv=$('.sv',e),a=ob(P(t,tS,tS+.35)),vis=t>=tS&&t<tSave+.3;sv.style.opacity=vis?cl(a*2):0;sv.style.transform=`scale(${.85+.15*a})`;
  const [f,fd]=typed(s.file||'NetFix.bat',t,tF,Math.max(.4,tSave-tF-.4));$('.fn',e).innerHTML=esc(f)+(fd?'':caret(t));$('.svb',e).style.filter=t>=tSave&&t<tSave+.2?'brightness(.75)':'none';
  $('.wn .tbar span:nth-child(2)',e).textContent=t>=tSave+.2?(s.file||'NetFix.bat')+' - Notepad':'Untitled - Notepad';pointer(e,t,[[tF,[700,1100]],[tSave-.15,center('.svb',e)]],[tSave])}},

desk:{html:s=>`<div class="head">${s.head}</div>
  <div class="abs fi" style="left:44px;top:700px;width:150px;text-align:center;font:600 22px Mukta;color:#fff;text-shadow:0 2px 6px #000;padding:8px;border-radius:8px"><div style="font-size:64px">⚙️</div>${esc(s.file||'NetFix.bat')}</div>
  <div class="win cm" style="left:180px;top:720px;width:470px;opacity:0;z-index:5;padding:10px 0;background:rgba(250,251,253,.98)">
   ${['📂 Open','✏️ Edit','🛡️ Run as administrator','📋 Copy as path','⋯ Show more options'].map((x,i)=>`<div class="${i==2?'cra':''}" style="padding:12px 24px;font:600 25px Mukta">${x}</div>`).join('')}</div>
  <div class="win mc" style="left:330px;right:60px;top:470px;height:560px;opacity:0;background:#0c0c0c;border-color:#3a3f4b;z-index:4">${tbar('⬛','Administrator: '+esc(s.file||'NetFix.bat'),1)}
   <div class="mtx mono" style="padding:14px 18px;color:#ccc;font-size:21px;line-height:1.45;white-space:pre-wrap"></div></div>
  <div class="abs dn" style="left:0;right:0;top:1060px;text-align:center;z-index:6;opacity:0"><span style="display:inline-block;padding:14px 40px;border-radius:18px;background:#16a34a;color:#fff;font:800 50px Mukta;box-shadow:0 20px 60px #16a34a77">✅ ${s.done||'Done! अब Restart करें'}</span></div>
  ${uacHTML(s.uacApp)}${PTR}`,
 anim(e,t,d){const s=T.cur,tR=d*.18,tC=d*.36,tY=d*.5,tE=d*.85,fi=$('.fi',e);fi.style.background=t>=tR-.4?'rgba(255,255,255,.28)':'none';fi.style.boxShadow=t<tR?`0 0 ${20+14*Math.sin(t*6)}px #ffd166`:'none';
  const cm=$('.cm',e);cm.style.opacity=t>=tR&&t<tC+.25?1:0;$('.cra',e).style.background=t>=tC-.5?'#dde9f9':'none';uacAnim(e,t,tC+.2,tY);
  const mc=$('.mc',e),a=ob(P(t,tY+.3,tY+.6));mc.style.opacity=t>tY+.3?cl(a*2):0;mc.style.transform=`scale(${.9+.1*a})`;
  const L=s.run||[],n=Math.floor(P(t,tY+.6,tE)*L.length+(t>=tE?1:0));$('.mtx',e).textContent=L.slice(0,n).join('\n');
  const b=ob(P(t,tE,tE+.4));$('.dn',e).style.opacity=cl(b*2);$('.dn',e).style.transform=`scale(${b})`;
  pointer(e,t,[[0,[700,1100]],[tR-.15,center(fi,e)],[tC-.15,center('.cra',e)],[tY-.1,[480,880]]],[tR,tC,tY])}},
});

// wrap a POV scene: desktop + camera; called from ready() for every scene
function povWrap(d,s){if(!(T.pov&&POV.has(s.type)&&s.pov!==false))return;
 const keep=[...d.children].filter(c=>c.classList.contains('head')||c.classList.contains('big')),scr=document.createElement('div'),cam=document.createElement('div');
 scr.className='screen';cam.className='cam';cam.innerHTML=deskHTML(s);[...d.children].forEach(c=>{if(!keep.includes(c))cam.appendChild(c)});scr.appendChild(cam);d.appendChild(scr)}
// camera: smooth zoom towards the pointer (when it is on screen) or the caret, out again at the end of the scene
const CAMS={};
function camera(el,s,t,i){const cam=$('.cam',el);if(!cam)return;const d=s.end-s.start,z0=s.camZ!=null?s.camZ:.1;
 let f=null;const p=$('.ptr',el);if(p&&parseFloat(p.style.opacity)>.6)f=[parseFloat(p.style.left)+10,parseFloat(p.style.top)+10];
 if(!f){const c=$$('i',cam).filter(x=>x.textContent=='▌').pop();if(c)f=center(c,el)}
 if(!f)f=center($('.win',cam)||cam,el);f[0]=Math.max(24,Math.min(200,f[0]));f[1]=Math.max(560,Math.min(1120,f[1]));
 const st=CAMS[i]&&Math.abs(CAMS[i].t-t)<.2?CAMS[i]:{x:f[0],y:f[1]};st.x+=(f[0]-st.x)*.08;st.y+=(f[1]-st.y)*.08;st.t=t;CAMS[i]=st;
 const env=io(P(t,.7,1.5))*(1-io(P(t,d-.3,d+.25))),z=1+z0*env;cam.style.transformOrigin=`${st.x}px ${st.y}px`;cam.style.transform=`scale(${z})`}
