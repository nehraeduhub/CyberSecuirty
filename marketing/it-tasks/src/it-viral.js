// Viral-format scenes for Daily IT Task reels: laptop (pattern-interrupt hook / result), engage (save-share-comment-follow)
// and the IT thumbnail (thumb.layout = "it"). Loaded after it-scenes.js; adds to ITSC.
const LAP=(inner,w)=>`<div class="lp" style="position:relative;width:${w}px">
 <div style="height:${Math.round(w*.62)}px;border-radius:26px 26px 0 0;background:#0f1522;padding:18px;border:4px solid #2b3446;box-shadow:0 40px 90px #0007">
  <div class="lin" style="width:100%;height:100%;border-radius:8px;overflow:hidden;position:relative;background:linear-gradient(135deg,#1d4fb8,#0b3a8c)">${inner}</div></div>
 <div style="height:36px;margin:0 -60px;background:linear-gradient(#e3e8ef,#9aa3b2);border-radius:0 0 34px 34px;position:relative"><div style="position:absolute;left:50%;top:0;width:170px;height:12px;margin-left:-85px;background:#8b94a4;border-radius:0 0 10px 10px"></div></div></div>`;
const STICK=`<div class="usb abs" style="width:150px;height:66px;z-index:3"><div style="position:absolute;left:0;top:13px;width:42px;height:40px;background:linear-gradient(#e5e7eb,#9ca3af);border-radius:4px 0 0 4px"></div>
 <div style="position:absolute;left:40px;top:0;width:110px;height:66px;border-radius:12px;background:linear-gradient(#ef4444,#991b1b);box-shadow:0 10px 30px #0006;display:grid;place-items:center;font:800 24px Mukta;color:#fff">USB</div></div>`;
Object.assign(ITSC,{
laptop:{html:s=>{const w=680,steal=s.mode=='steal'||!s.mode;const inner=s.mode=='screen'?s.screen:steal?`
   <div class="abs al" style="left:0;right:0;top:0;padding:10px;text-align:center;background:#e11d2e;color:#fff;font:800 30px Mukta">⚠ ${s.alert||'DATA COPYING → USB (E:)'}</div>
   <div class="abs" style="left:40px;right:40px;top:90px;background:#fff;border-radius:12px;padding:24px 28px;color:#1b1f2a;box-shadow:0 20px 50px #0006">
    <div style="font:800 32px Mukta">Copying <span class="fc"></span> items</div><div style="font:600 24px Mukta;color:#556;margin-top:4px">from Documents to USB Drive (E:)</div>
    <div style="height:30px;border-radius:6px;background:#e5e7eb;margin-top:22px;overflow:hidden"><div class="pg" style="height:100%;width:0;background:linear-gradient(90deg,#16a34a,#22c55e)"></div></div>
    <div class="row" style="justify-content:space-between;margin-top:12px;font:800 30px Mukta"><span class="pc" style="color:#e11d2e"></span><span style="font:600 24px Mukta;color:#556">${s.files||'Salary.xlsx · Clients.pdf · Photos'}</span></div></div>
   ${[0,1,2,3,4].map(i=>`<div class="fly fly${i} abs" style="font-size:54px;opacity:0">📄</div>`).join('')}`:`
   <div class="abs" style="left:0;right:0;top:30px;text-align:center;font-size:110px">🛡️</div>
   <div class="abs stp" style="left:0;right:0;top:175px;text-align:center"><span style="display:inline-block;padding:10px 30px;border:7px solid #e11d2e;border-radius:16px;background:#fff;color:#e11d2e;font:400 72px/1 Bebas;letter-spacing:4px;transform:rotate(-6deg)">${s.stamp||'🚫 USB BLOCKED'}</span></div>
   <div class="abs nt" style="left:20px;right:20px;top:295px;text-align:center;font:800 27px/1.3 Mukta;color:#fff">${s.note||'ड्राइव दिखेगी ही नहीं · Data Safe ✅'}</div>`;
  return `<div class="abs big" style="left:40px;right:40px;top:${s.top||270}px;text-align:center;font:800 ${s.size||96}px/1.1 Mukta;color:var(--ink)">${s.head}</div>
  <div class="abs lw" style="left:${(1080-w)/2}px;top:560px">${LAP(inner,w)}</div>${s.mode=="screen"?"":STICK}
  <div class="abs flashr" style="inset:0;pointer-events:none;box-shadow:inset 0 0 0 0 #e11d2e"></div>`},
 anim(e,t,d){const s=T.cur,steal=s.mode=='steal'||!s.mode,k=oc(P(t,.3,.9)),u=$('.usb',e),bx=(1080-680)/2+680+60;if(s.mode=='screen'){const h=$('.big',e),a=ob(P(t,0,.4));h.style.transform=`scale(${.6+.4*a}) rotate(${(1-a)*-4}deg)`;h.style.opacity=cl(a*2);$$('.rv',e).forEach((r,i)=>{const b=ob(P(t,d*(s.revealAt||.55)+i*.4,d*(s.revealAt||.55)+i*.4+.4));r.style.opacity=cl(b*2);r.style.transform=`scale(${.6+.4*b})`});$('.flashr',e).style.boxShadow=`inset 0 0 ${60+40*Math.sin(t*6)}px ${8+6*Math.sin(t*6)}px ${s.glow||'#2563eb'}55`;return}
  u.style.top=(560+Math.round(680*.62)-15)+'px';u.style.left=(bx-40+(1-k)*300+(steal?0:(t>1.1&&t<1.6?Math.sin(t*60)*6:0)))+'px';
  const h=$('.big',e),a=ob(P(t,0,.4));h.style.transform=`scale(${.6+.4*a}) rotate(${(1-a)*-4}deg)`;h.style.opacity=cl(a*2);
  if(steal){const p=P(t,1,d*.85),n=s.count||1248;$('.pg',e).style.width=(p*92)+'%';$('.pc',e).textContent=Math.round(p*92)+'%';$('.fc',e).textContent=Math.round(n*Math.min(1,p*1.1)).toLocaleString('en-IN');
   $('.al',e).style.opacity=(t*3|0)%2?1:.55;$('.flashr',e).style.boxShadow=`inset 0 0 ${60+40*Math.sin(t*8)}px ${10+8*Math.sin(t*8)}px #e11d2e66`;
   for(let i=0;i<5;i++){const f=$('.fly'+i,e),q=((t-1+i*.3)%1.5)/1.5,on=t>1;f.style.opacity=on?Math.sin(q*Math.PI):0;f.style.left=(250+q*330)+'px';f.style.top=(290+Math.sin(q*Math.PI)*-110+q*110)+'px'}}
  else{const b=ob(P(t,1.1,1.5));$('.stp',e).style.transform=`scale(${b})`;$('.stp',e).style.opacity=cl(b*2);$('.nt',e).style.opacity=oc(P(t,1.8,2.3))}}},
engage:{html:s=>`<div class="head">${s.head||'इसे मिस मत करना 👇'}</div>
  ${(s.items||[['🔖','SAVE','बाद में काम आएगा'],['📤','SHARE','IT वाले दोस्त को भेजें'],['💬','COMMENT',`लिखिए "${s.word||'USB'}"`],['➕','FOLLOW','रोज़ 1 नया टास्क']]).map(([ic,a,b],i)=>`<div class="card abs eg eg${i}" style="left:${i%2?560:80}px;top:${450+(i>>1)*385}px;width:440px;height:360px;text-align:center;padding:26px 22px 0;overflow:hidden;border:4px solid ${['#0b3a8c','#e11d2e','#0b3a8c','#e11d2e'][i]}">
   <div style="font-size:96px;line-height:1.15">${ic}</div><div style="font:400 70px/1 Bebas;letter-spacing:3px;color:${['#0b3a8c','#e11d2e','#0b3a8c','#e11d2e'][i]}">${a}</div><div style="font:800 ${b.length>18?28:32}px/1.25 Mukta;margin-top:10px">${b}</div></div>`).join('')}`,
 anim(e,t,d){for(let i=0;i<4;i++){const c=$('.eg'+i,e);if(!c)continue;const a0=.2+i*d*.18,a=ob(P(t,a0,a0+.45)),on=t>a0+.45&&t<a0+1.4;c.style.opacity=cl(a*2);c.style.transform=`scale(${(.5+.5*a)*(on?1+.05*Math.sin(t*10):1)})`}}},
});
function coverIT(){const th=T.thumb,R='#e11d2e',B='#0b3a8c';
 const dots=[...Array(18)].map((_,r)=>[...Array(12)].map((_,c)=>`<i style="position:absolute;left:${c*92+(r%2?46:0)}px;top:${r*92}px;width:10px;height:10px;border-radius:50%;background:#ffffff1f"></i>`).join('')).join('');
 const inner=`<div class="abs" style="left:0;right:0;top:40px;text-align:center;font-size:120px">${th.icon||"🛡️"}</div><div class="abs" style="left:0;right:0;top:200px;text-align:center"><span style="display:inline-block;padding:10px 30px;border:7px solid ${R};border-radius:16px;background:#fff;color:${R};font:400 88px/1 Bebas;letter-spacing:3px;transform:rotate(-6deg)">${th.screen||'🚫 BLOCKED'}</span></div>`;
 const h=`<div class="tb" style="inset:0;background:radial-gradient(circle at 50% 42%,#2563eb,${B} 55%,#061a42)"></div><div class="tb" style="inset:0">${dots}</div>
  <div class="tb" style="left:-120px;right:-120px;top:1270px;height:330px;background:${R};transform:rotate(-5deg);box-shadow:0 20px 60px #0006"></div>
  <div class="tb" style="left:60px;top:70px"><span style="display:inline-block;padding:10px 28px;background:${R};color:#fff;border-radius:12px;font:800 46px Mukta;box-shadow:0 8px 0 #7f1019">${T.label||'TASK'} ${T.ep}</span></div>
  <div class="tb" style="right:60px;top:60px;font-size:120px;transform:rotate(12deg)">${th.emoji||'😱'}</div>
  <div class="tb" style="left:40px;right:40px;top:170px;text-align:center;font:400 ${th.words[0].length>7?230:290}px/0.95 Bebas;color:#fff;letter-spacing:6px;text-shadow:0 10px 0 ${R},0 24px 60px #0008;transform:rotate(-3deg)">${th.words[0]}</div>
  <div class="tb" style="left:200px;top:560px">${LAP(inner,680)}</div>
  ${th.usb===false?'':`<div class="tb" style="left:900px;top:${560+422-15}px">${STICK.replace('class="usb abs"','style="position:relative"')}</div>`}
  <div class="tb" style="left:60px;right:60px;top:1320px;text-align:center;transform:rotate(-5deg)"><div style="font:800 ${th.words[1].length>18?82:96}px/1.15 Mukta;color:#fff;text-shadow:0 6px 0 #7f1019">${th.words[1]}</div>
   <div style="display:inline-block;margin-top:18px;padding:10px 34px;border-radius:999px;background:#fff;color:${B};font:800 50px Mukta">${th.sub||''}</div></div>
  <div class="tb" style="left:0;right:0;bottom:0;height:120px;background:#061a42;display:flex;align-items:center;justify-content:center;white-space:nowrap;font:400 64px Bebas;letter-spacing:6px;color:#fff">${T.series.replace('|',`<span style="color:${R};margin:0 14px">|</span>`)}</div>`;
 document.getElementById('top').style.display='none';document.getElementById('bot').style.display='none';document.getElementById('sub').innerHTML='';document.getElementById('prog').style.width='0';
 document.getElementById('scenes').innerHTML=`<div class="sc" style="display:block">${h}</div>`;g.clearRect(0,0,W,H)}
