/* Cyber Jaal: the revision reel player. A short vertical reel (like a social-media reel) that a player
   unlocks by solving a case: what the crime was, how it is done, what the player did, warning signs,
   the safe phone settings and where to get help. Every slide is read out by the narrator.
   CJ.reel.play(caseNumber, {snaps, onClose})   snaps: [{u: image URL, t: caption}] taken during play */
(function(){
const CJ=window.CJ=window.CJ||{};const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const BRAND="RJ Nehra",SHOW="Cyber Rakshak";
const css=`
#reel{position:fixed;inset:0;z-index:60;background:radial-gradient(circle at 50% 30%,#1b2233,#05070b 75%);display:grid;place-items:center;font-family:Hind,system-ui,sans-serif;color:#fff}
#reel.hide{display:none}
#reel .rf{position:relative;height:min(94vh,860px);aspect-ratio:9/16;max-width:96vw;border-radius:22px;overflow:hidden;box-shadow:0 30px 90px #000c,0 0 0 1px #ffffff1f;background:#000;user-select:none;-webkit-user-select:none}
#reel .rs{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;padding:84px 26px 96px;opacity:0;transition:opacity .3s,visibility .3s;visibility:hidden;pointer-events:none}
#reel .rs.on{opacity:1;visibility:visible}
#reel .bg{position:absolute;inset:0;z-index:-1;overflow:hidden}
#reel .bg:before{content:"";position:absolute;inset:-40%;background:repeating-linear-gradient(60deg,#ffffff0c 0 1px,transparent 1px 46px),repeating-linear-gradient(-60deg,#ffffff0c 0 1px,transparent 1px 46px);animation:rnet 18s linear infinite}
#reel .bg i{position:absolute;width:70%;aspect-ratio:1;border-radius:50%;filter:blur(50px);opacity:.55;animation:rorb 9s ease-in-out infinite alternate}
#reel .bg img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity 1s;animation:rkb 9s ease-out both}
#reel .bg img.on{opacity:.55}
#reel .bg:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,#000a,#0000 30%,#0000 55%,#000d)}
@keyframes rnet{to{transform:translate(46px,80px)}}
@keyframes rorb{to{transform:translate(18%,22%) scale(1.25)}}
@keyframes rkb{from{transform:scale(1.18)}to{transform:scale(1)}}
#reel .top{position:absolute;left:12px;right:12px;top:10px;z-index:3}
#reel .bars{display:flex;gap:4px}
#reel .bars b{flex:1;height:3px;border-radius:2px;background:#ffffff40;overflow:hidden}
#reel .bars b i{display:block;height:100%;width:0;background:#fff}
#reel .who{display:flex;align-items:center;gap:9px;margin-top:10px}
#reel .av{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;font:700 16px Teko,sans-serif;letter-spacing:.5px;background:conic-gradient(#ff5a1f,#f2c14e,#62d3ea,#ff5a1f);padding:2px}
#reel .av span{width:100%;height:100%;border-radius:50%;display:grid;place-items:center;background:#111;font-size:17px}
#reel .who b{display:block;font-size:15px;line-height:1.1}
#reel .who small{font-size:12px;color:#ffffffb3}
#reel .ctl{position:absolute;right:10px;top:54px;z-index:4;display:flex;gap:6px}
#reel .ctl button{width:40px;height:40px;min-height:0;padding:0;border-radius:50%;background:#0008;border:1px solid #ffffff40;color:#fff;font-size:17px;display:grid;place-items:center;cursor:pointer}
#reel .tap{position:absolute;inset:100px 0 80px;z-index:2;display:grid;grid-template-columns:30% 70%}
#reel .tap div{cursor:pointer}
#reel .foot{position:absolute;left:0;right:0;bottom:0;z-index:3;padding:14px 16px 16px;background:linear-gradient(0deg,#000c,#0000);font-size:13px;color:#ffffffd0}
#reel .foot b{color:#fff}
#reel .foot .rtg{color:#62d3ea;margin-top:3px;display:block}
#reel .ic{font-size:76px;line-height:1;margin-bottom:12px;filter:drop-shadow(0 8px 20px #0009)}
#reel .on .ic{animation:rpop .7s cubic-bezier(.2,1.6,.4,1) both}
@keyframes rpop{from{transform:scale(.2) rotate(-25deg);opacity:0}}
#reel .k{display:inline-block;align-self:flex-start;font:600 15px Hind,sans-serif;letter-spacing:.5px;padding:3px 10px;border-radius:30px;background:#ffffff26;margin-bottom:10px}
#reel h2{font:700 clamp(30px,5.4vh,48px)/1.08 Teko,Hind,sans-serif;margin:0 0 10px;text-shadow:0 4px 18px #000a}
#reel p{font-size:clamp(16px,2.4vh,21px);line-height:1.45;margin:0;text-shadow:0 2px 10px #000}
#reel .on h2,#reel .on p,#reel .on .k{animation:rup .6s ease-out both}
#reel .on p{animation-delay:.25s}
@keyframes rup{from{transform:translateY(26px);opacity:0}}
#reel ul{list-style:none;padding:0;margin:6px 0 0;display:grid;gap:9px}
#reel li{font-size:clamp(15px,2.2vh,19px);line-height:1.35;padding:9px 12px 9px 40px;border-radius:12px;background:#000000a0;border:1px solid #ffffff26;position:relative;opacity:0;transform:translateX(30px);transition:opacity .4s,transform .4s}
#reel li.in{opacity:1;transform:none}
#reel li:before{position:absolute;left:11px;top:8px;font-size:18px}
#reel .you li:before{content:"✅"}
#reel .flags li:before{content:"🚩"}
#reel .safe li:before{content:"🔒"}
#reel .story li{padding-left:14px}
#reel .story li:before{content:""}
#reel .stamp{font:700 clamp(40px,8vh,70px)/.95 Teko,Hind,sans-serif;color:#ff4d4d;border:5px solid #ff4d4d;border-radius:12px;padding:10px 14px 4px;transform:rotate(-6deg);display:inline-block;text-transform:uppercase;text-shadow:0 0 30px #ff000080;margin:8px 0 18px;align-self:flex-start;background:#0006}
#reel .on .stamp{animation:rstamp .55s cubic-bezier(.3,1.5,.5,1) .35s both}
@keyframes rstamp{from{transform:rotate(-6deg) scale(2.6);opacity:0}}
#reel .num{font:700 clamp(84px,17vh,150px)/.9 Teko,sans-serif;color:#f2c14e;text-shadow:0 0 40px #f2c14e80}
#reel .url{font:600 22px Teko,Hind,sans-serif;color:#62d3ea;margin-top:8px}
#reel .end{align-items:center;text-align:center}
#reel .end .av{width:110px;height:110px;margin-bottom:14px}
#reel .end .av span{font-size:44px}
#reel .end .btns{display:flex;gap:10px;margin-top:20px;pointer-events:auto;flex-wrap:wrap;justify-content:center}
#reel .end .btns button{font:600 18px Hind,sans-serif;padding:8px 18px;border-radius:30px;cursor:pointer;background:#ffffff1f;border:1px solid #ffffff60;color:#fff}
#reel .end .btns .go{background:#ff5a1f;border-color:#ff5a1f;color:#1a0d05}
@media (prefers-reduced-motion:reduce){#reel *{animation:none!important;transition:none!important}}
`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
const root=document.createElement("div");root.id="reel";root.className="hide";root.setAttribute("role","dialog");root.setAttribute("aria-label","Level reel");document.body.appendChild(root);
const COL={intro:["#ff5a1f","#62d3ea"],crime:["#d11a2a","#3b0a45"],story:["#8b5cf6","#0f766e"],how:["#ff7a1f","#6b2fd6"],you:["#14a36b","#0f5fa8"],flags:["#e0263a","#ff9d1f"],safe:["#1593c7","#18b08a"],help:["#c99410","#d13b1f"],end:["#ff5a1f","#7b2ff7"]};
const av=`<div class="av"><span>RJ</span></div>`;

function slides(n){const R=CJ.reels[n],C=CJ.cases&&CJ.cases[n]||{};if(!R)return [];const S=[];
 S.push({k:"intro",h:`<span class="k">${BRAND} · ${SHOW}</span><h2>Level ${n} complete!</h2><p>Watch the whole level again in 60 seconds: what happened, how it happened, and how you saved the day.</p>`,
  say:[`${BRAND}'s Cyber Rakshak reel welcomes you.`,`Level ${n} complete! Let's watch the whole level again.`]});
 S.push({k:"crime",h:`<span class="k">It was actually…</span><div class="stamp">${esc(R.crime)}</div><p>${esc(R.line)}</p>`,say:[`It was actually: ${R.crime}.`,R.line]});
 /* a true story from the book, or (R.real not set) the level's own story: names are made up, the method is real */
 if(R.story)S.push({k:"story",list:1,h:R.real?`<div class="ic">📖</div><span class="k">A true story · the book “Cyber Jaal”</span><h2>This really happened</h2><ul class="story">${R.story.map(t=>`<li>${esc(t)}</li>`).join("")}</ul>`
  :`<div class="ic">🗂️</div><span class="k">Case file · this level's story</span><h2>This is how the fraud works</h2><ul class="story">${R.story.map(t=>`<li>${esc(t)}</li>`).join("")}</ul>`,
  say:[R.real?"This story really happened.":"The names are fictional, but the method of fraud is absolutely real."].concat(R.story)});
 R.how.forEach((x,i)=>S.push({k:"how",h:`<div class="ic">${x[0]}</div><span class="k">How the scam works · ${i+1}/${R.how.length}</span><h2>${esc(x[1])}</h2><p>${esc(x[2])}</p>`,say:[`Step ${i+1}: ${x[1]}.`,x[2]]}));
 S.push({k:"you",list:"you",h:`<span class="k">How you solved the level</span><h2>Your right moves</h2><ul class="you">${R.you.map(t=>`<li>${esc(t)}</li>`).join("")}</ul>`,say:["This is how you solved the level."].concat(R.you),snaps:1});
 S.push({k:"flags",list:1,h:`<span class="k">Remember</span><h2>Warning signs</h2><ul class="flags">${R.flags.map(t=>`<li>${esc(t)}</li>`).join("")}</ul>`,say:["Remember these warning signs."].concat(R.flags)});
 S.push({k:"safe",list:1,h:`<span class="k">Do it on your phone now</span><h2>Safety settings</h2><ul class="safe">${R.safe.map(t=>`<li>${esc(t)}</li>`).join("")}</ul>`,say:["Set these on your phone right now."].concat(R.safe)});
 S.push({k:"help",h:`<div class="ic">🆘</div><span class="k">Where to get help</span><div class="num">1930</div><p>${esc(R.help)}</p><div class="url">cybercrime.gov.in</div>`,say:[R.help,"Cyber helpline 1930, and the website cybercrime.gov.in."]});
 S.push({k:"end",cls:"end",h:`${av}<h2>${BRAND}</h2><p>${SHOW} · Tech Guardians<br>Stay alert, stay safe.<br>Show this reel to your family too.</p><div class="btns"><button class="go" data-a="again">⟲ Watch again</button><button data-a="close">Continue ▸</button></div>`,
  say:[`Stay alert, stay safe. With ${BRAND} is with you, Cyber Rakshak.`],hold:1});
 return S}
/* every line the reel speaks, for the voice-clip builder */
CJ.reelLines=n=>slides(n).flatMap(s=>s.say);

let S=[],cur=-1,tok=0,timer=0,raf=0,opt={},muted=false,paused=false,N=0;
const V=()=>CJ.voice;
function build(){const R=CJ.reels[N]||{};
 root.innerHTML=`<div class="rf"><div class="top"><div class="bars">${S.map(()=>"<b><i></i></b>").join("")}</div><div class="who">${av}<div><b>${BRAND}</b><small>${SHOW} · Level ${N} revision</small></div></div></div>
 <div class="ctl"><button data-a="pause" aria-label="Pause">⏸</button><button data-a="mute" aria-label="Sound">🔊</button><button data-a="close" aria-label="Close">✕</button></div>
 ${S.map((s,i)=>{const c=COL[s.k]||COL.intro;return `<div class="rs ${s.cls||""}" data-i="${i}"><div class="bg">${s.snaps?(opt.snaps||[]).map(x=>`<img alt="" src="${x.u}">`).join(""):""}<i style="background:${c[0]};left:-20%;top:-10%"></i><i style="background:${c[1]};right:-25%;bottom:-5%;animation-delay:-4s"></i></div>${s.h}</div>`}).join("")}
 <div class="tap"><div data-a="prev"></div><div data-a="next"></div></div>
 <div class="foot"><b>${BRAND}</b> · Tech Guardians · Level ${N}<span class="rtg">${esc(R.tags||"#CyberJaal")}</span></div></div>`;
 root.querySelectorAll("[data-a]").forEach(b=>b.onclick=e=>{e.stopPropagation();act(b.dataset.a)})}
function act(a){if(a==="next")go(cur+1);else if(a==="prev")go(Math.max(0,cur-1));else if(a==="close")close();else if(a==="again")go(0);
 else if(a==="mute"){muted=!muted;root.querySelector('[data-a="mute"]').textContent=muted?"🔇":"🔊";if(muted&&V())V().stop();else go(cur)}
 else if(a==="pause"){paused=!paused;root.querySelector('[data-a="pause"]').textContent=paused?"▶":"⏸";if(paused){clearTimeout(timer);cancelAnimationFrame(raf);V()&&V().stop()}else go(cur)}}
function bar(i,f){const b=root.querySelectorAll(".bars i");b.forEach((x,j)=>x.style.width=(j<i?100:j>i?0:Math.min(100,f*100))+"%")}
function go(i){if(i>=S.length){close();return}cur=i;const t=++tok;clearTimeout(timer);cancelAnimationFrame(raf);if(V())V().stop();
 const s=S[i],els=root.querySelectorAll(".rs");els.forEach((e,j)=>e.classList.toggle("on",j===i));
 const el=els[i],lis=[...el.querySelectorAll("li")],imgs=[...el.querySelectorAll(".bg img")];lis.forEach(l=>l.classList.remove("in"));imgs.forEach(m=>m.classList.remove("on"));
 const show=k=>{if(s.list&&k>0&&lis[k-1])lis[k-1].classList.add("in");if(imgs.length){const m=imgs[Math.min(imgs.length-1,Math.floor(Math.max(0,k-1)*imgs.length/Math.max(1,lis.length)))];imgs.forEach(x=>x.classList.toggle("on",x===m))}};
 show(0);bar(i,0);if(paused)return;
 const est=s.say.reduce((a,x)=>a+(V()?V().est(x):x.length*.07),0)+.6;const t0=performance.now();
 const tick=()=>{if(t!==tok)return;bar(i,(performance.now()-t0)/1000/est);raf=requestAnimationFrame(tick)};tick();
 const end=()=>{if(t!==tok)return;cancelAnimationFrame(raf);bar(i,1);lis.forEach(l=>l.classList.add("in"));if(s.hold)return;timer=setTimeout(()=>{if(t===tok)go(i+1)},900)};
 /* lines appear as they are spoken; without a voice they appear on a timer */
 const spoke=!muted&&V()&&V().on&&V().speak(s.say,"nar",end,{qa:1,onPart:k=>{if(t===tok)show(k)}});
 if(!spoke){s.say.forEach((x,k)=>{if(k)setTimeout(()=>{if(t===tok)show(k)},k*1600)});timer=setTimeout(end,Math.max(est*1000,s.say.length*1600+600))}}
function close(){tok++;clearTimeout(timer);cancelAnimationFrame(raf);if(V())V().stop();root.classList.add("hide");document.removeEventListener("keydown",key,true);const f=opt.onClose;opt={};f&&f()}
function key(e){if(root.classList.contains("hide"))return;const k=e.key;if(k==="Escape"){close()}else if(k==="ArrowRight"||k===" "){act("next")}else if(k==="ArrowLeft"){act("prev")}else return;e.preventDefault();e.stopPropagation()}
CJ.reel={play(n,o){if(!CJ.reels||!CJ.reels[n])return false;N=n;opt=o||{};S=slides(n);paused=false;build();root.classList.remove("hide");document.addEventListener("keydown",key,true);go(0);return true},
 close,open:()=>!root.classList.contains("hide"),slides};
})();
