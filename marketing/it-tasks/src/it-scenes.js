// IT scene types for Daily IT Task reels: keys, run, regedit, term, explorer, window, recap.
// Inserted into task.html's SC table. Timing rules here are mirrored in marks.py (typing ticks + clicks for the sfx).
// t = seconds since the scene started, d = length of the scene's narration.
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const TY=(len,cap)=>Math.min(.055,(cap||2)/Math.max(1,len));                 // seconds per typed character
const typed=(str,t,t0,cap)=>{const r=TY(str.length,cap),n=Math.max(0,Math.min(str.length,Math.floor((t-t0)/r)));return [str.slice(0,n),n>=str.length,t0+str.length*r]};
const caret=t=>`<i style="font-style:normal;opacity:${(t*2|0)%2?1:0}">▌</i>`;
const PTR=`<svg class="ptr abs" width="60" height="78" viewBox="0 0 18 24" style="z-index:9;opacity:0"><path d="M1 1 L1 19 L6 14.5 L9.5 22 L12.5 20.7 L9 13.5 L15.5 13.5Z" fill="#fff" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/></svg><div class="rip abs" style="z-index:8;width:30px;height:30px;border-radius:50%;border:5px solid #1f6fd1;opacity:0"></div>`;
function rel(n,sc){let x=0,y=0;while(n&&n!==sc){x+=n.offsetLeft;y+=n.offsetTop;n=n.offsetParent}return [x,y]}
function center(q,e){const n=typeof q=='string'?$(q,e):q;if(!n)return [540,900];const [x,y]=rel(n,e);return [x+n.offsetWidth/2,y+n.offsetHeight/2]}
// pointer: wp = [[time,[x,y]],...], clicks = [time,...]
function pointer(e,t,wp,clicks){const p=$('.ptr',e),r=$('.rip',e);if(!p||!wp.length)return;
 let x=wp[0][1][0],y=wp[0][1][1];for(let i=1;i<wp.length;i++){const [t0,a]=wp[i-1],[t1,b]=wp[i];if(t>=t0){const k=io(P(t,t0,t1));x=a[0]+(b[0]-a[0])*k;y=a[1]+(b[1]-a[1])*k}}
 const c=clicks.find(c=>t>=c-.05&&t<c+.5),dn=c!=null&&t<c+.12;p.style.opacity=cl((t-wp[0][0]+.3)*3);p.style.left=(x-6)+'px';p.style.top=(y-4)+'px';p.style.transform=`scale(${dn?.85:1})`;
 if(c!=null){const k=(t-c+.05)/.55;r.style.opacity=1-k;r.style.left=(x-15)+'px';r.style.top=(y-15)+'px';r.style.transform=`scale(${1+k*3})`}else r.style.opacity=0}
const tbar=(ic,title,dark)=>`<div class="tbar${dark?' dk':''}"><span style="font-size:32px">${ic}</span><span>${esc(title)}</span><span class="ctl"><b>—</b><b>☐</b><b>✕</b></span></div>`;
const pop=(e,q,t,a0)=>{const n=$(q,e);if(!n)return;const a=ob(P(t,a0,a0+.45));n.style.transform=`scale(${.7+.3*a})`;n.style.opacity=cl(a*2)};
const dword=v=>'0x'+Number(v).toString(16).padStart(8,'0')+` (${v})`;

const ITSC={
keys:{html:s=>`<div class="head">${s.head}</div>
  <div class="abs" style="left:0;right:0;top:620px;display:flex;justify-content:center;align-items:center;gap:40px">${s.keys.map((k,i)=>`${i?'<span style="font:800 90px Mukta;color:var(--mut)">+</span>':''}<span class="key key${i}" style="min-width:${k.length>3?330:220}px;height:220px;padding:0 40px;border-radius:34px;background:linear-gradient(#fdfdfd,#d9dee7);color:#1b1f2a;display:grid;place-items:center;font:800 ${k.length>5?64:86}px Mukta;box-shadow:0 18px 0 #9aa3b2,0 30px 60px #0007">${esc(k)}</span>`).join('')}</div>
  ${s.label?`<div class="abs kl" style="left:0;right:0;top:960px;text-align:center"><span style="display:inline-block;padding:16px 44px;border-radius:999px;background:var(--acc);color:#fff;font:800 54px Mukta">${s.label}</span></div>`:''}`,
 anim(e,t,d){const n=T.cur.keys.length,rel=.5+n*.35+.35;T.cur.keys.forEach((_,i)=>{const k=$('.key'+i,e),dn=t>=.5+i*.35&&t<rel;k.style.transform=`translateY(${dn?16:0}px)`;k.style.boxShadow=dn?'0 2px 0 #9aa3b2,0 10px 30px #0007':'0 18px 0 #9aa3b2,0 30px 60px #0007';k.style.background=dn?'linear-gradient(#e6f0ff,#bcd3f5)':'linear-gradient(#fdfdfd,#d9dee7)'});
  const l=$('.kl',e);if(l){const a=ob(P(t,rel,rel+.4));l.style.transform=`scale(${a})`;l.style.opacity=cl(a*2)}}},

run:{html:s=>`<div class="head">${s.head}</div>
  <div class="win wn" style="left:70px;right:70px;top:500px">${tbar('🏃','Run')}
   <div style="padding:34px 40px 30px"><div class="row" style="gap:28px;align-items:flex-start"><span style="font-size:80px">🗔</span><div style="font:600 30px/1.4 Mukta;color:#333">Type the name of a program, folder, document, or Internet resource, and Windows will open it for you.</div></div>
    <div class="row" style="gap:24px;margin-top:34px"><span style="font:600 32px Mukta"><u>O</u>pen:</span><div class="inp mono" style="flex:1;height:76px;border:3px solid #1f6fd1;border-radius:6px;padding:14px 18px;font-size:36px;white-space:nowrap;overflow:hidden"></div></div>
    ${s.admin?`<div class="row" style="gap:16px;margin-top:22px;font:600 26px Mukta;color:#444">🛡️ This task will be created with administrative privileges.</div>`:''}
    <div class="row" style="justify-content:flex-end;gap:20px;margin-top:34px">${['OK','Cancel','Browse...'].map((b,i)=>`<span class="${i?'':'okb'}" style="width:190px;padding:12px 0;text-align:center;border-radius:6px;font:600 30px Mukta;${i?'background:#f0f2f5;border:2px solid #c9d1dd':'background:#1f6fd1;color:#fff;border:2px solid #1f6fd1'}">${b}</span>`).join('')}</div></div></div>${PTR}`,
 anim(e,t,d){pop(e,'.wn',t,0);const [x,done,te]=typed(T.cur.cmd,t,.7,1.6);$('.inp',e).innerHTML=esc(x)+(done?'':caret(t));const ck=Math.min(d-.2,Math.max(te+.8,d*.8)),ok=center('.okb',e);
  pointer(e,t,[[te,[ok[0]+160,ok[1]+260]],[ck-.15,ok]],[ck]);$('.okb',e).style.filter=t>=ck&&t<ck+.25?'brightness(.75)':'none'}},

regedit:{html:s=>{const seg=s.path.split('\\'),rows=(s.nodefault?[]:[['(Default)','REG_SZ','(value not set)']]).concat(s.values||[]);
  return `<div class="head">${s.head}</div>
  <div class="win wn" style="left:40px;right:40px;top:450px;height:780px">${tbar('🧩','Registry Editor')}
   <div class="row" style="gap:34px;padding:8px 22px;font:600 24px Mukta;color:#333;border-bottom:1px solid #e3e7ee">File Edit View Favorites Help</div>
   <div class="adr mono" style="margin:10px 16px;height:56px;border:2px solid #c9d1dd;border-radius:4px;padding:10px 14px;font-size:22px;white-space:nowrap;overflow:hidden"></div>
   <div class="row" style="align-items:stretch;height:590px;border-top:1px solid #e3e7ee">
    <div style="width:370px;border-right:2px solid #e3e7ee;padding:14px 6px;font:600 27px/1.75 Mukta;overflow:hidden;white-space:nowrap">
     <div>▾ 🖥️ Computer</div>${seg.map((g,i)=>`<div class="tn tn${i}" style="padding-left:${18+i*20}px;opacity:0">${i<seg.length-1?'▾':'▸'} 📁 <span>${esc(g)}</span></div>`).join('')}</div>
    <div style="flex:1;font:600 24px Mukta;overflow:hidden">
     <div class="row" style="padding:10px 14px;color:#555;border-bottom:1px solid #e3e7ee"><span style="width:215px">Name</span><span style="width:195px">Type</span><span>Data</span></div>
     ${rows.map(([n,ty,dt],i)=>`<div class="row vr vr${i}" data-n="${esc(n)}" style="padding:10px 14px;opacity:0;white-space:nowrap"><span style="width:215px;overflow:hidden"><b style="font:800 16px Mukta;color:${ty=='REG_SZ'||ty=='REG_EXPAND_SZ'?'#c0392b':'#1f6fd1'};margin-right:8px">${ty.includes('SZ')?'ab':'011'}</b>${esc(n)}</span><span style="width:195px">${ty}</span><span class="dt">${esc(dt)}</span></div>`).join('')}</div></div></div>
  <div class="abs zm mono" style="left:90px;right:90px;top:1110px;text-align:center;opacity:0;z-index:6"><span style="display:inline-block;padding:14px 34px;border-radius:18px;background:#0b1426;border:4px solid var(--acc);color:#fff;font-size:46px;box-shadow:0 20px 60px #000a"></span></div>
  ${s.edit?`<div class="win dlg" style="left:150px;right:150px;top:700px;opacity:0;z-index:5;box-shadow:0 30px 120px #000b">${tbar('✏️',s.edit.type=='SZ'?'Edit String':'Edit DWORD (32-bit) Value')}
   <div style="padding:26px 34px;font:600 28px Mukta"><div>Value name:</div><div class="mono" style="height:62px;border:2px solid #c9d1dd;padding:10px 14px;margin-top:8px;font-size:28px;background:#f6f7f9">${esc(s.edit.name)}</div>
    <div style="margin-top:20px">Value data:</div><div class="ev mono" style="height:62px;border:3px solid #1f6fd1;padding:10px 14px;margin-top:8px;font-size:30px"></div>
    ${s.edit.type=='SZ'?'':`<div style="margin-top:16px;color:#444">Base: ◉ Hexadecimal ○ Decimal</div>`}
    <div class="row" style="justify-content:flex-end;gap:20px;margin-top:22px"><span class="eok" style="width:170px;padding:10px 0;text-align:center;border-radius:6px;background:#1f6fd1;color:#fff;font:600 30px Mukta">OK</span><span style="width:170px;padding:10px 0;text-align:center;border-radius:6px;background:#f0f2f5;border:2px solid #c9d1dd;font:600 30px Mukta">Cancel</span></div></div></div>`:''}${PTR}`},
 anim(e,t,d){const s=T.cur,seg=s.path.split('\\'),adr='Computer\\'+s.path,S=(s.sents||[]).map(z=>[z[0]-s.start,z[1]-s.start]),nav=!s.ready&&S.length>=3,[x,done,te]=typed(adr,t,s.ready?-9:nav?S[1][0]:.5,nav?Math.max(1,(S[1][1]-S[1][0])*.9):2);pop(e,'.wn',t,0);$('.adr',e).innerHTML=esc(x)+(done?'':caret(t));
  let L=9;seg.forEach((g,i)=>{L+=g.length+(i?1:0);const v=x.length>=L||done,n=$('.tn'+i,e);n.style.opacity=v?1:0;n.style.background=done&&i==seg.length-1?'#cce4ff':'none'});
  $$('.vr',e).forEach((r,i)=>{r.style.opacity=s.ready?1:oc(P(t,te+.2+i*.15,te+.5+i*.15))});
  const hl=s.hl||(s.edit&&s.edit.name),th=s.ready?.4:nav?S[S.length-1][0]+.4:Math.max(te+.8,d*.45),row=hl&&$$('.vr',e).find(r=>r.dataset.n==hl);
  if(row)row.style.background=t>=th?'#cce4ff':'none';
  const wp=[[te,[900,1150]]],ck=[];if(row){const c=center(row,e);c[0]-=120;wp.push([th-.1,c]);ck.push(th-.1,th+.15)}
  if(s.edit){const two=S.length>=2,t1=two?S[0][1]:Math.max(th+.8,d*.6),t2=two?(S[1][0]+S[1][1])/2:Math.max(t1+.7,d*.75),t3=two?S[1][1]-.2:Math.min(d-.1,Math.max(t2+.8,d*.9));s._t3=t3;s._t1=t1;const dl=$('.dlg',e),vis=t>=t1&&t<t3+.3;
   const a=ob(P(t,t1,t1+.35));dl.style.opacity=vis?cl(a*2):0;dl.style.transform=`scale(${.85+.15*a})`;
   const ev=$('.ev',e);ev.innerHTML=t<t2-.6?esc(s.edit.from):t<t2?`<span style="background:#1f6fd1;color:#fff">${esc(s.edit.from)}</span>`:esc(s.edit.to)+caret(t);
   const ok=center('.eok',e);wp.push([t2+.1,ok]);ck.push(t3);if(t>=t3&&row)$('.dt',row).textContent=s.edit.type=='SZ'?s.edit.to:dword(s.edit.to);
   if(row&&t>=t3)row.style.background=`rgba(34,197,94,${.35+.15*Math.sin(t*6)})`}
  if(row){const z=$('.zm',e),a=ob(P(t,th+.2,th+.6)),cur=$('.dt',row).textContent.replace(/^0x0*([0-9a-f]+) \((\d+)\)$/,'$2'),ok=s.edit&&t>=(s._t3||1e9);$('span',z).innerHTML=esc(hl)+' = <b style="color:'+(ok?'#4ade80':'#ffd166')+'">'+esc(cur)+'</b>';z.style.opacity=(s.edit&&t>=(s._t1||1e9)&&t<(s._t3||1e9)+.2)?0:cl(a*2);z.style.transform='scale('+(.8+.2*a)+')'}
  pointer(e,t,wp,ck)}},

term:{html:s=>{const K={cmd:['#0c0c0c','#cccccc','⬛','Administrator: Command Prompt'],ps:['#012456','#eeedf0','🟦','Administrator: Windows PowerShell'],bash:['#300a24','#eeeeec','🐧',s.title||'user@ubuntu: ~'],
   cisco:['#000000','#e8e8e8','🖧',s.title||'Switch — Console (PuTTY)'],forti:['#101418','#d7e3ee','🛡️',s.title||'FortiGate — CLI Console'],ssh:['#0d1117','#e6edf3','🔐',s.title||'SSH']}[s.shell||'cmd'];
  return `<div class="head">${s.head}</div>
  <div class="win wn" style="left:36px;right:36px;top:${s.h&&s.h<700?520:440}px;height:${s.h||790}px;background:${K[0]};border-color:#3a3f4b">${tbar(K[2],s.title||K[3],1)}
   <div class="tx mono" style="height:${(s.h||790)-64}px;overflow:hidden;padding:18px 22px;color:${K[1]};font-size:${s.fs||27}px;line-height:1.42;white-space:pre-wrap;word-break:break-all"></div></div>${s.zoom?`<div class="abs zm" style="left:60px;right:60px;top:${s.zoomTop||1110}px;text-align:center;opacity:0;z-index:6"><span class="mono" style="display:inline-block;padding:14px 34px;border-radius:18px;background:#0b1426;border:4px solid var(--acc);color:#fff;font-size:44px;box-shadow:0 20px 60px #000a">${s.zoom}</span></div>`:''}`},
 anim(e,t,d){const s=T.cur,P0={cmd:'C:\\Windows\\system32>',ps:'PS C:\\Windows\\system32> ',bash:'ravi@ubuntu:~$ ',cisco:'Switch#',forti:'FortiGate # ',ssh:'$ '}[s.shell||'cmd'],n=s.lines.length;pop(e,'.wn',t,0);
  let h=s.banner?`<span style="opacity:.75">${esc(s.banner)}</span>\n`:'';
  for(let i=0;i<n;i++){const [c,o,pr]=s.lines[i],a=.4+i*(d*.8)/n;if(t<a&&i)break;const [x,done,te]=typed(c,t,a,1.8),pp=pr!=null?pr:P0;
   h+=`<span style="color:${s.shell=='bash'?'#8ae234':s.shell=='ps'?'#eeedf0':'inherit'}">${esc(pp)}</span><b style="color:#fff">${esc(x)}</b>`+(done?'':caret(t))+'\n';
   if(done&&o&&t>=te+.25){let oo=esc(o);if(s.hl&&i==n-1&&t>=te+.9)oo=oo.split(esc(s.hl)).join(`<b style="background:#ffd166;color:#111;padding:0 6px">${esc(s.hl)}</b>`);h+=`<span class="o">${oo}</span>\n`}if(!done)break}
  if(t>.4)h+=done_prompt(s,t,d,P0);const tx=$('.tx',e);tx.innerHTML=h;tx.scrollTop=tx.scrollHeight;
  const z=$('.zm',e);if(z){const l=s.lines[n-1],te=.4+(n-1)*(d*.8)/n+l[0].length*TY(l[0].length,1.8),a=ob(P(t,te+1,te+1.4));z.style.opacity=cl(a*2);z.style.transform=`scale(${.7+.3*a})`}
  function done_prompt(s,t,d,P0){const l=s.lines[n-1],a=.4+(n-1)*(d*.8)/n,te=a+l[0].length*TY(l[0].length,1.8);return t>=te+.6?esc(s.endp!=null?s.endp:P0)+caret(t):''}}},

explorer:{html:s=>`<div class="head">${s.head}</div>
  <div class="win wn" style="left:40px;right:40px;top:450px;height:780px">${tbar('📁',s.title||'File Explorer')}
   <div class="row" style="gap:14px;padding:10px 16px;border-bottom:1px solid #e3e7ee"><span style="font:600 30px Mukta;color:#777">← → ↑</span><div class="adr" style="flex:1;height:56px;border:2px solid #c9d1dd;border-radius:6px;padding:10px 14px;font:600 26px Mukta;white-space:nowrap;overflow:hidden"></div></div>
   <div class="row" style="align-items:stretch;height:640px">
    <div style="width:250px;border-right:2px solid #e3e7ee;padding:16px;font:600 26px/2 Mukta;color:#333">${(s.side||['🏠 Home','🖥️ Desktop','⬇️ Downloads','📄 Documents','💻 This PC','🌐 Network']).map(x=>`<div>${x}</div>`).join('')}</div>
    <div style="flex:1;padding:12px 10px;font:600 27px Mukta">${s.items.map(([ic,nm,mt],i)=>`<div class="row it it${i}" style="gap:18px;padding:12px 14px;border-radius:6px;opacity:0"><span style="font-size:38px">${ic}</span><span style="flex:1;white-space:nowrap;overflow:hidden">${esc(nm)}</span><span style="font-size:22px;color:#777">${esc(mt||'')}</span></div>`).join('')}</div></div></div>${PTR}`,
 anim(e,t,d){const s=T.cur,[x,done,te]=typed(s.path,t,.5,2);pop(e,'.wn',t,0);$('.adr',e).innerHTML=esc(x)+(done?'':caret(t));
  s.items.forEach((_,i)=>{$('.it'+i,e).style.opacity=oc(P(t,te+.2+i*.12,te+.5+i*.12))});const th=Math.max(te+1,d*.6),it=s.hl!=null&&$('.it'+s.hl,e);
  if(it){it.style.background=t>=th?'#cce4ff':'none';const c=center(it,e);c[0]-=150;pointer(e,t,[[te,[900,1180]],[th-.1,c]],[th])}}},

window:{html:s=>`<div class="head">${s.head}</div>
  <div class="win wn" style="left:40px;right:40px;top:450px;${s.h?`height:${s.h}px`:''}">${tbar(s.icon||'⚙️',s.title)}
   ${s.url?`<div class="row" style="gap:14px;padding:10px 16px;background:#eef1f6;border-bottom:1px solid #dde3ec"><span style="font-size:26px">🔒</span><div class="mono" style="flex:1;background:#fff;border-radius:24px;padding:8px 20px;font-size:24px;white-space:nowrap;overflow:hidden">${esc(s.url)}</div></div>`:''}
   <div class="row" style="align-items:stretch">${s.side?`<div style="width:250px;background:${s.sideBg||'#f3f5f9'};${s.sideBg?'color:#fff;':''}padding:14px 0;font:600 25px/1.2 Mukta">${s.side.map((x,i)=>`<div style="padding:14px 20px;${i==s.sideSel?'background:#1f6fd1;color:#fff;':''}">${esc(x)}</div>`).join('')}</div>`:''}
   <div style="flex:1;padding:22px 30px 30px">${s.rows.map((r,i)=>{const k=r.k||'text',v=r.v;let c='';
    if(k=='toggle')c=`<span class="ctl tg" style="width:96px;height:50px;border-radius:25px;position:relative;flex:none"><i style="position:absolute;top:5px;width:40px;height:40px;border-radius:50%;background:#fff;box-shadow:0 2px 6px #0004"></i></span>`;
    if(k=='check')c=`<span class="ctl ck" style="width:46px;height:46px;border-radius:8px;border:3px solid #556;display:grid;place-items:center;font:800 34px Mukta;color:#fff;flex:none"></span>`;
    if(k=='radio')c=`<div class="ctl" style="display:flex;flex-direction:column;gap:10px">${r.opts.map((o,j)=>`<div class="row rb rb${j}" style="gap:14px;font:600 26px Mukta"><span style="width:36px;height:36px;border-radius:50%;border:3px solid #556;display:grid;place-items:center"><i style="width:18px;height:18px;border-radius:50%;background:#1f6fd1"></i></span>${esc(o)}</div>`).join('')}</div>`;
    if(k=='field'||k=='select')c=`<div class="ctl fv mono" style="min-width:330px;max-width:520px;height:58px;border:2px solid #c9d1dd;border-radius:6px;padding:9px 14px;font-size:25px;white-space:nowrap;overflow:hidden;flex:none"></div>`;
    if(k=='btn')return `<div class="rw rw${i}" style="margin-top:22px;text-align:${r.align||'right'}"><span class="ctl bt" style="display:inline-block;padding:14px 40px;border-radius:8px;background:${r.color||'#1f6fd1'};color:#fff;font:800 30px Mukta">${esc(r.t)}</span></div>`;
    if(k=='h')return `<div class="rw rw${i}" style="font:800 34px Mukta;margin:4px 0 14px">${esc(r.t)}</div>`;
    if(k=='text')return `<div class="rw rw${i}" style="font:600 26px/1.4 Mukta;color:#444;margin:10px 0">${esc(r.t)}</div>`;
    return `<div class="rw rw${i} row" style="gap:24px;justify-content:space-between;padding:16px 12px;border-bottom:1px solid #eef1f5;border-radius:8px"><span style="font:600 28px/1.3 Mukta">${esc(r.t)}${r.sub?`<div style="font:600 22px Mukta;color:#777">${esc(r.sub)}</div>`:''}</span>${c}</div>`}).join('')}</div></div></div>${PTR}`,
 anim(e,t,d){const s=T.cur,acts=s.rows.map((r,i)=>[r,i]).filter(([r])=>r.to!=null||r.k=='btn'),m=acts.length;pop(e,'.wn',t,0);const wp=[[.6,[900,1250]]],ck=[];
  s.rows.forEach((r,i)=>{const w=$('.rw'+i,e),j=acts.findIndex(a=>a[1]==i),A=j<0?1e9:.6+(j+.5)*(d*.85-.6)/m,on=t>=A,val=on&&r.to!=null?r.to:r.v;
   if(j>=0){const c=center($('.ctl',w)||w,e);wp.push([A-.15,c]);ck.push(A);w.style.background=t>=A&&t<A+1.6?'#e6f0ff':'none'}
   if(r.k=='toggle'){const g=$('.tg',w),k=r.to!=null?oc(P(t,A,A+.25)):1,x=(r.v?1:0)+((r.to?1:0)-(r.v?1:0))*(r.to!=null?k:0);g.style.background=x>.5?'#1f6fd1':'#9aa3b2';$('i',g).style.left=(5+46*x)+'px'}
   if(r.k=='check'){const c=$('.ck',w);c.textContent=val?'✓':'';c.style.background=val?'#1f6fd1':'#fff';c.style.borderColor=val?'#1f6fd1':'#556'}
   if(r.k=='radio')r.opts.forEach((_,q)=>{$('.rb'+q+' i',w).style.opacity=q==val?1:0});
   if(r.k=='select'){$('.fv',w).textContent=(val!=null?val:'')+'  ▾'}
   if(r.k=='field'){const f=$('.fv',w);if(r.to!=null&&on){const [x,dn]=typed(String(r.to),t,A+.1,1.2);f.innerHTML=esc(x)+(dn?'':caret(t));f.style.borderColor='#1f6fd1'}else f.textContent=r.v!=null?r.v:''}
   if(r.k=='btn')$('.bt',w).style.filter=t>=A&&t<A+.25?'brightness(.75)':'none'});
  pointer(e,t,wp,ck)}},

recap:{html:s=>`<div class="head">${s.head}</div>
  ${s.steps.map(([a,b],i)=>`<div class="card abs rc rc${i}" style="left:70px;right:70px;top:${450+i*(s.steps.length>4?150:180)}px;min-height:${s.steps.length>4?130:155}px;display:flex;align-items:center;gap:26px;padding:16px 32px">
   <span style="flex:none;width:72px;height:72px;border-radius:50%;background:var(--acc);color:#fff;display:grid;place-items:center;font:400 52px Bebas">${i+1}</span>
   <div><div style="font:800 ${s.steps.length>4?38:42}px/1.2 Mukta">${a}</div>${b?`<div class="mono" style="display:inline-block;margin-top:8px;padding:4px 14px;border-radius:8px;background:#0b1426;color:#7cf0a8;font-size:26px">${esc(b)}</div>`:''}</div></div>`).join('')}`,
 anim(e,t,d){const n=T.cur.steps.length;T.cur.steps.forEach((_,i)=>{const a=ob(P(t,.2+i*d*.8/n,.55+i*d*.8/n)),c=$('.rc'+i,e);c.style.opacity=cl(a*2);c.style.transform=`translateX(${(1-a)*-300}px)`})}},
};
