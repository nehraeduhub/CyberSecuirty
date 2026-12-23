/* Cyber Rakshak: the story player. Before a level that has a story (CJ.stories[n], made by tools/story/build.py),
   the whole story is told first: one narration track with a background bed and sound effects, a picture for every
   part of the story, and subtitles in step with the voice. Then the level starts.
   CJ.story.has(n)          -> does level n have a story?
   CJ.story.play(n, done)   -> tells the story, then calls done() (also on skip)
   Hindi only for now (the book's first 10 stories). */
(function(){
const CJ=window.CJ=window.CJ||{};
const LEVELS=()=>(window.CJ_DATA&&CJ_DATA.BOOK)||[21];   /* the book's first 10 stories */
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const WHO={scam:"‘पुलिस मुख्यालय’ · फोन पर",boss:"‘इंस्पेक्टर’ · वीडियो कॉल",old:"रमेश",wife:"पत्नी · बगल के कमरे से",f:"याद रखिए"};

/* the pictures: one per part of the story (SVG, 1600×900) */
const V=(inner,bg)=>`<svg viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs>
<radialGradient id="sv" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></radialGradient>
<linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050a1c"/><stop offset="1" stop-color="#1b2550"/></linearGradient></defs>
<rect width="1600" height="900" fill="${bg||"#07090f"}"/>${inner}<rect width="1600" height="900" fill="url(#sv)"/></svg>`;
const phone=(x,y,s,screen,col)=>`<g transform="translate(${x} ${y}) scale(${s})"><rect x="-120" y="-230" width="240" height="460" rx="34" fill="#0b0f19" stroke="${col||"#334155"}" stroke-width="6"/><rect x="-104" y="-200" width="208" height="400" rx="14" fill="#111827"/>${screen}<rect x="-30" y="-218" width="60" height="8" rx="4" fill="#1f2937"/></g>`;
const web=`<g stroke="#7f1d1d" stroke-width="2" fill="none" opacity=".55">${[0,30,60,90,120,150].map(a=>`<line x1="800" y1="450" x2="${800+1200*Math.cos(a*Math.PI/180)}" y2="${450+1200*Math.sin(a*Math.PI/180)}"/><line x1="800" y1="450" x2="${800-1200*Math.cos(a*Math.PI/180)}" y2="${450-1200*Math.sin(a*Math.PI/180)}"/>`).join("")}${[120,240,380,540,720].map(r=>`<circle cx="800" cy="450" r="${r}"/>`).join("")}</g>`;
const house=`<g fill="#05070d"><path d="M380 900V560l220-170 220 170v340z"/><rect x="820" y="600" width="420" height="300"/><path d="M800 600l220-150 240 150z"/><rect x="660" y="380" width="40" height="90"/></g>
<rect x="450" y="620" width="90" height="80" fill="#f5b544" opacity=".85" class="sp-flick"/><rect x="900" y="660" width="110" height="80" fill="#93c5fd" opacity=".55" class="sp-tv"/><rect x="1080" y="660" width="90" height="80" fill="#f5b544" opacity=".7"/>`;
const stars=Array.from({length:60},(_,i)=>`<circle cx="${(i*263)%1600}" cy="${(i*97)%420}" r="${1+(i%3)}" fill="#e2e8f0" opacity="${.3+(i%5)/8}"/>`).join("");
const cop=(x,y,s)=>`<g transform="translate(${x} ${y}) scale(${s})"><path d="M-150 260c0-130 60-190 150-190s150 60 150 190z" fill="#a1824a"/><rect x="-28" y="40" width="56" height="50" fill="#8a6b3a"/><circle cy="0" r="72" fill="#8d5a3b"/><path d="M-80-38h160l-14-46h-132z" fill="#1e293b"/><rect x="-86" y="-44" width="172" height="16" rx="6" fill="#0f172a"/><circle cy="-62" r="12" fill="#c9a54a"/><rect x="-46" y="-6" width="34" height="10" rx="5" fill="#111"/><rect x="12" y="-6" width="34" height="10" rx="5" fill="#111"/><path d="M-30 34q30 14 60 0" stroke="#3b1f14" stroke-width="6" fill="none"/><rect x="-110" y="130" width="40" height="12" fill="#c9a54a"/><rect x="70" y="120" width="44" height="28" rx="4" fill="#1e3a8a"/></g>`;
const flag=`<g opacity=".85"><rect x="0" y="0" width="150" height="40" fill="#ff9933"/><rect y="40" width="150" height="40" fill="#fff"/><rect y="80" width="150" height="40" fill="#138808"/><circle cx="75" cy="60" r="14" fill="none" stroke="#1e3a8a" stroke-width="3"/></g>`;
const man=(x,y,s,c)=>`<g transform="translate(${x} ${y}) scale(${s})" fill="${c||"#0b0f19"}"><circle cy="-120" r="70"/><path d="M-160 200c0-170 70-240 160-240s160 70 160 240z"/></g>`;
const SC={
 title:V(`${web}<circle cx="800" cy="450" r="260" fill="#7f1d1d" opacity=".25" class="sp-pulse"/>
  <text x="800" y="420" text-anchor="middle" font-size="150" font-weight="800" fill="#fef2f2" font-family="Teko,Hind,sans-serif" letter-spacing="4">डिजिटल अरेस्ट</text>
  <text x="800" y="510" text-anchor="middle" font-size="54" fill="#fca5a5" font-family="Hind,sans-serif">चार दिन की अदृश्य क़ैद</text>
  <text x="800" y="600" text-anchor="middle" font-size="30" fill="#94a3b8" font-family="Hind,sans-serif">सच्ची घटना पर आधारित · पुस्तक “साइबर जाल”, अध्याय 1</text>`,"#0a0306"),
 night:V(`<rect width="1600" height="900" fill="url(#sk)"/>${stars}<circle cx="1280" cy="170" r="70" fill="#f8fafc" opacity=".9"/><circle cx="1305" cy="155" r="70" fill="#0d1430"/>${house}<rect y="880" width="1600" height="20" fill="#020308"/>`),
 ring:V(`<rect width="1600" height="900" fill="#0b1020"/>${[0,1,2].map(i=>`<circle cx="800" cy="450" r="260" fill="none" stroke="#38bdf8" stroke-width="6" class="sp-wave" style="animation-delay:${i*.6}s"/>`).join("")}
  ${phone(800,450,1,`<text y="-110" text-anchor="middle" font-size="22" fill="#94a3b8" font-family="Hind,sans-serif">इनकमिंग कॉल</text><circle cy="-20" r="56" fill="#334155"/><text y="-2" text-anchor="middle" font-size="54" fill="#cbd5e1">?</text><text y="80" text-anchor="middle" font-size="26" fill="#f8fafc" font-family="Hind,sans-serif">अनजान नंबर</text><circle cx="-56" cy="160" r="28" fill="#dc2626"/><circle cx="56" cy="160" r="28" fill="#16a34a" class="sp-pulse"/>`,"#38bdf8")}`,"#060912"),
 call:V(`<rect width="1600" height="900" fill="#12060a"/>${Array.from({length:40},(_,i)=>`<rect x="${120+i*34}" y="${450-(20+((i*37)%120))}" width="18" height="${2*(20+((i*37)%120))}" rx="9" fill="#ef4444" opacity=".35" class="sp-bar" style="animation-delay:${(i%7)*.12}s"/>`).join("")}
  ${phone(800,450,1,`<text y="-120" text-anchor="middle" font-size="22" fill="#fca5a5" font-family="Hind,sans-serif">कॉल चालू · 00:47</text><circle cy="-30" r="56" fill="#7f1d1d"/><path d="M-22-50h44l-6-18h-32z M-26-44h52v8h-52z" fill="#fecaca"/><text y="70" text-anchor="middle" font-size="26" fill="#fff" font-family="Hind,sans-serif">पुलिस मुख्यालय?</text><circle cy="160" r="30" fill="#dc2626"/>`,"#ef4444")}`),
 shock:V(`<rect width="1600" height="900" fill="#14070a"/><g stroke="#f87171" stroke-width="5">${man(800,560,1.6,"#020203")}</g><g class="sp-shake"><path d="M600 330l-40-30M1000 330l40-30M560 420l-50 0M1040 420l50 0" stroke="#fca5a5" stroke-width="8" stroke-linecap="round"/></g><rect width="1600" height="900" fill="#7f1d1d" opacity=".18" class="sp-pulse"/>`),
 fir:V(`<rect width="1600" height="900" fill="#071410"/>${phone(800,450,1.05,`<rect x="-104" y="-200" width="208" height="46" fill="#075e54"/><text x="-80" y="-170" font-size="18" fill="#fff" font-family="Hind,sans-serif">पुलिस मुख्यालय</text>
  <rect x="-92" y="-140" width="184" height="300" rx="10" fill="#f8fafc"/><text y="-108" text-anchor="middle" font-size="24" font-weight="700" fill="#111" font-family="Hind,sans-serif">FIR</text>
  <g font-size="16" font-family="Hind,sans-serif" fill="#111"><text x="-78" y="-70">नाम: रमेश</text><text x="-78" y="-38">पता: आपका घर</text><text x="-78" y="-6">पहचान-पत्र: ••••4417</text><text x="-78" y="26">धारा: टेरर फंडिंग</text></g>
  <g fill="#16a34a" class="sp-tick"><text x="56" y="-70" font-size="20">✔</text><text x="56" y="-38" font-size="20">✔</text><text x="56" y="-6" font-size="20">✔</text></g>
  <circle cx="40" cy="100" r="40" fill="none" stroke="#b91c1c" stroke-width="5" opacity=".8"/><text x="40" y="107" text-anchor="middle" font-size="16" fill="#b91c1c" font-family="Hind,sans-serif">मुहर</text>`,"#16a34a")}`),
 q:V(`<rect width="1600" height="900" fill="#0f0a02"/><text x="800" y="600" text-anchor="middle" font-size="520" font-weight="800" fill="#f59e0b" opacity=".9" class="sp-pulse" font-family="Teko,sans-serif">?</text>
  <g font-size="90" class="sp-orbit"><text x="380" y="300">🪪</text><text x="1150" y="320">🏠</text><text x="420" y="720">👤</text><text x="1120" y="720">🔢</text></g>`),
 video:V(`<rect width="1600" height="900" fill="#0a0f1d"/><g transform="translate(470 60)"><rect width="660" height="780" rx="40" fill="#0b0f19" stroke="#475569" stroke-width="8"/><rect x="20" y="20" width="620" height="740" rx="24" fill="#1e3a5f"/>
  <rect x="20" y="520" width="620" height="240" fill="#5b4632"/><g transform="translate(60 80)">${flag}</g><circle cx="470" cy="200" r="70" fill="#284b77" stroke="#c9a54a" stroke-width="6"/><path d="m470 150 12 26 28 3-21 19 6 28-25-14-25 14 6-28-21-19 28-3z" fill="#c9a54a"/>
  ${cop(330,470,1.25)}<rect x="40" y="600" width="580" height="60" fill="#3f2e1f"/><rect x="80" y="580" width="140" height="30" fill="#e5e7eb"/><rect x="420" y="575" width="120" height="36" fill="#fef3c7"/>
  <circle cx="70" cy="70" r="14" fill="#ef4444" class="sp-blink"/><text x="94" y="80" font-size="30" fill="#fff" font-family="Teko,sans-serif">REC · LIVE</text></g>`),
 walls:V(`<rect width="1600" height="900" fill="#120a07"/><g class="sp-close"><g fill="#3a1f14" stroke="#1a0d08" stroke-width="6">${Array.from({length:12},(_,r)=>Array.from({length:4},(_,c)=>`<rect x="${(r%2?-60:0)+c*120}" y="${r*76}" width="120" height="76"/><rect x="${1600-((r%2?-60:0)+(c+1)*120)}" y="${r*76}" width="120" height="76"/>`).join("")).join("")}</g></g>
  ${man(800,640,.9,"#000")}<g transform="translate(800 240)"><ellipse rx="110" ry="60" fill="#f8fafc" opacity=".9"/><circle r="38" fill="#1e3a8a"/><circle r="16" fill="#000"/><circle cx="12" cy="-10" r="6" fill="#fff"/></g>`),
 days:V(`<rect width="1600" height="900" fill="#0b1324"/><path d="M200 700 Q800 80 1400 700" fill="none" stroke="#334155" stroke-width="4" stroke-dasharray="12 14"/><circle r="50" fill="#fbbf24" class="sp-sun"/>
  <g transform="translate(800 520)"><rect x="-200" y="-170" width="400" height="340" rx="22" fill="#f8fafc"/><rect x="-200" y="-170" width="400" height="90" rx="22" fill="#b91c1c"/><text y="-108" text-anchor="middle" font-size="44" fill="#fff" font-family="Hind,sans-serif">दिन</text>
  <g class="sp-days" font-size="190" font-weight="800" text-anchor="middle" fill="#111" font-family="Teko,sans-serif"><text y="120">1</text><text y="120">2</text><text y="120">3</text><text y="120">4</text></g></g>`),
 order:V(`<rect width="1600" height="900" fill="#14060a"/>${phone(800,450,1.05,`<text y="-150" text-anchor="middle" font-size="22" fill="#fca5a5" font-family="Hind,sans-serif">आदेश</text><rect x="-90" y="-120" width="180" height="230" rx="12" fill="#1f2937"/>
  <text y="-80" text-anchor="middle" font-size="20" fill="#e5e7eb" font-family="Hind,sans-serif">‘सुरक्षित सरकारी खाता’</text><text y="-40" text-anchor="middle" font-size="22" fill="#fbbf24" font-family="Teko,sans-serif">A/C 5020 •••• 9123</text>
  <text y="20" text-anchor="middle" font-size="18" fill="#94a3b8" font-family="Hind,sans-serif">पूरी बचत भेजें</text><text y="70" text-anchor="middle" font-size="22" fill="#fca5a5" font-family="Hind,sans-serif">जाँच के बाद वापस</text><rect x="-80" y="140" width="160" height="44" rx="22" fill="#dc2626" class="sp-pulse"/><text y="170" text-anchor="middle" font-size="20" fill="#fff" font-family="Hind,sans-serif">भेजें</text>`,"#ef4444")}`),
 money:V(`<rect width="1600" height="900" fill="#071009"/>${Array.from({length:14},(_,i)=>`<g class="sp-fly" style="animation-delay:${i*.35}s"><rect x="560" y="${300+(i*53)%300}" width="120" height="60" rx="6" fill="#16a34a" opacity=".85"/><text x="620" y="${340+(i*53)%300}" text-anchor="middle" font-size="34" fill="#dcfce7">₹</text></g>`).join("")}
  <text x="800" y="200" text-anchor="middle" font-size="110" font-weight="800" fill="#fef2f2" font-family="Teko,sans-serif">₹50,00,000</text><rect x="400" y="560" width="800" height="36" rx="18" fill="#1f2937"/><rect x="400" y="560" width="800" height="36" rx="18" fill="#dc2626" class="sp-fill"/><text x="800" y="640" text-anchor="middle" font-size="34" fill="#94a3b8" font-family="Hind,sans-serif">ज़िंदगी भर की कमाई भेजी जा रही है…</text>`),
 silent:V(`<rect width="1600" height="900" fill="#030405"/>${phone(800,450,1,`<rect x="-104" y="-200" width="208" height="400" rx="14" fill="#030712"/><text y="-10" text-anchor="middle" font-size="26" fill="#475569" font-family="Hind,sans-serif">कॉल समाप्त</text><text y="30" text-anchor="middle" font-size="20" fill="#334155" font-family="Hind,sans-serif">नंबर बंद है</text>`,"#1f2937")}`),
 truth:V(`<rect width="1600" height="900" fill="#0b0b0f"/>${[["पुलिस",380],["FIR",800],["गिरफ़्तारी",1220]].map(([t,x],i)=>`<g transform="translate(${x} 400)"><g class="sp-pop" style="animation-delay:${i*.9}s"><rect x="-170" y="-130" width="340" height="260" rx="24" fill="#1f2937" stroke="#475569" stroke-width="4"/><text y="20" text-anchor="middle" font-size="64" fill="#e5e7eb" font-family="Hind,sans-serif">${t}</text><path d="M-130-100L130 100M130-100L-130 100" stroke="#dc2626" stroke-width="18" stroke-linecap="round"/></g></g>`).join("")}`),
 mask:V(`<rect width="1600" height="900" fill="#060606"/><g transform="translate(800 470)"><ellipse rx="230" ry="290" fill="#111"/><path d="M-60 60q60 40 120 0" stroke="#dc2626" stroke-width="10" fill="none"/><circle cx="-80" cy="-40" r="22" fill="#dc2626"/><circle cx="80" cy="-40" r="22" fill="#dc2626"/>
  <g class="sp-crack"><path d="M-210-60C-210-250 210-250 210-60C210 120 120 260 0 270C-120 260-210 120-210-60z" fill="#e5e7eb"/><path d="M-130-60h90M40-60h90" stroke="#111" stroke-width="16" stroke-linecap="round"/><path d="M-20 -230l30 90-40 60 50 70-30 90" stroke="#111" stroke-width="7" fill="none"/></g>
  <path d="M-200-250h400l-30-110h-340z" fill="#1e293b"/><rect x="-220" y="-262" width="440" height="34" rx="12" fill="#0f172a"/><circle cy="-300" r="26" fill="#c9a54a"/></g>`),
 law:V(`<rect width="1600" height="900" fill="#03140c"/><g transform="translate(800 470) scale(.8)"><path d="M0-280l230 80v140c0 170-110 270-230 320C-120 210-230 110-230-60v-140z" fill="#065f46" stroke="#34d399" stroke-width="10"/>
  <text y="10" text-anchor="middle" font-size="170" font-weight="800" fill="#ecfdf5" font-family="Teko,sans-serif">1930</text><text y="90" text-anchor="middle" font-size="34" fill="#a7f3d0" font-family="Hind,sans-serif">साइबर हेल्पलाइन</text></g>
  <text x="800" y="130" text-anchor="middle" font-size="56" font-weight="700" fill="#fef3c7" font-family="Hind,sans-serif">‘डिजिटल अरेस्ट’ = ठगी</text>`),
 you:V(`<rect width="1600" height="900" fill="#05070f"/>${[0,1,2].map(i=>`<circle cx="800" cy="430" r="300" fill="none" stroke="#f59e0b" stroke-width="6" class="sp-wave" style="animation-delay:${i*.6}s"/>`).join("")}
  ${phone(800,430,1,`<text y="-110" text-anchor="middle" font-size="22" fill="#fbbf24" font-family="Hind,sans-serif">वीडियो कॉल आ रही है…</text><circle cy="-20" r="56" fill="#78350f"/><text y="0" text-anchor="middle" font-size="50">🎥</text><text y="80" text-anchor="middle" font-size="24" fill="#fff" font-family="Hind,sans-serif">अनजान नंबर</text><circle cx="-56" cy="160" r="28" fill="#dc2626"/><circle cx="56" cy="160" r="28" fill="#16a34a" class="sp-pulse"/>`,"#f59e0b")}
  <text x="800" y="120" text-anchor="middle" font-size="60" font-weight="700" fill="#fef3c7" font-family="Hind,sans-serif">अब आपकी बारी है</text>`)};

/* scenes that take words from the story: "name:arg" (args split by |) */
const T=(x,y,size,fill,txt,w)=>`<text x="${x}" y="${y}" text-anchor="middle" font-size="${size}" ${w?'font-weight="'+w+'"':""} fill="${fill}" font-family="Hind,sans-serif">${esc(txt)}</text>`;
const bubbles=(a,col)=>a.map((t,i)=>`<g class="sp-pop" style="animation-delay:${i*.8}s"><rect x="-96" y="${-150+i*92}" width="192" height="76" rx="14" fill="${col}"/><foreignObject x="-90" y="${-146+i*92}" width="180" height="70"><div xmlns="http://www.w3.org/1999/xhtml" style="font:17px Hind,sans-serif;color:#fff;line-height:1.15">${esc(t)}</div></foreignObject></g>`).join("");
const G={
 title:(a,d)=>V(`${web}<circle cx="800" cy="450" r="260" fill="#7f1d1d" opacity=".25" class="sp-pulse"/>${T(800,420,d.title.length>14?110:150,"#fef2f2",d.title,800)}${T(800,510,54,"#fca5a5",d.sub)}${T(800,600,30,"#94a3b8","सच्ची घटना पर आधारित · पुस्तक “साइबर जाल”"+(d.chapter?", अध्याय "+d.chapter:""))}`,"#0a0306"),
 big:a=>V(`<rect width="1600" height="900" fill="#0b0b12"/><circle cx="800" cy="430" r="330" fill="#7f1d1d" opacity=".2" class="sp-pulse"/>${T(800,470,a[0].length>10?130:200,"#fef2f2",a[0],800)}${a[1]?T(800,600,48,"#fca5a5",a[1]):""}`),
 law:a=>SC.law.replace(/<text x="800" y="130"[^]*?<\/text>/,a[0]?T(800,130,56,"#fef3c7",a[0],700):""),
 truth:a=>V(`<rect width="1600" height="900" fill="#0b0b0f"/>${a.slice(0,3).map((t,i,all)=>`<g transform="translate(${all.length===1?800:all.length===2?560+i*480:380+i*420} 400)"><g class="sp-pop" style="animation-delay:${i*.9}s"><rect x="-170" y="-130" width="340" height="260" rx="24" fill="#1f2937" stroke="#475569" stroke-width="4"/>${T(0,20,t.length>8?44:64,"#e5e7eb",t)}<path d="M-130-100L130 100M130-100L-130 100" stroke="#dc2626" stroke-width="18" stroke-linecap="round"/></g></g>`).join("")}`),
 money:a=>SC.money.replace("₹50,00,000",esc(a[0]||"₹")).replace("ज़िंदगी भर की कमाई भेजी जा रही है…",esc(a[1]||"पैसा भेजा जा रहा है…")),
 chat:a=>V(`<rect width="1600" height="900" fill="#071410"/>${phone(800,450,1.05,`<rect x="-104" y="-200" width="208" height="46" fill="#075e54"/>${T(0,-170,18,"#fff",a[0]||"चैट")}${bubbles(a.slice(1),"#1f2937")}`,"#16a34a")}`),
 profile:a=>V(`<rect width="1600" height="900" fill="#0b1020"/><g font-size="70" opacity=".5" class="sp-orbit"><text x="330" y="260">❤️</text><text x="1180" y="300">💬</text><text x="380" y="720">😊</text><text x="1150" y="700">❤️</text></g>${phone(800,450,1,`<rect x="-104" y="-200" width="208" height="46" fill="#1d4ed8"/>${T(0,-170,18,"#fff",a[2]||"फ्रेंड रिक्वेस्ट")}<circle cy="-70" r="62" fill="#db2777"/><text y="-48" text-anchor="middle" font-size="64">🙂</text>${T(0,30,24,"#f8fafc",a[0]||"नई प्रोफ़ाइल")}${T(0,62,17,"#94a3b8",a[1]||"")}<rect x="-90" y="100" width="84" height="40" rx="10" fill="#2563eb"/>${T(-48,127,17,"#fff","स्वीकारें")}<rect x="6" y="100" width="84" height="40" rx="10" fill="#334155"/>${T(48,127,17,"#fff","हटाएँ")}`,"#3b82f6")}`),
 voice:a=>SC.call.replace("पुलिस मुख्यालय?",esc(a[0]||"अनजान नंबर")).replace("कॉल चालू · 00:47",esc(a[1]||"कॉल चालू")),
 vcall:a=>V(`<rect width="1600" height="900" fill="#0a0f1d"/><g transform="translate(470 60)"><rect width="660" height="780" rx="40" fill="#0b0f19" stroke="#475569" stroke-width="8"/><rect x="20" y="20" width="620" height="740" rx="24" fill="#1f2937"/><rect x="60" y="120" width="540" height="520" rx="20" fill="#6b7280" opacity=".6" style="filter:blur(18px)"/>${T(330,700,30,"#fca5a5",a[0]||"अनजान वीडियो कॉल")}<circle cx="70" cy="70" r="14" fill="#ef4444" class="sp-blink"/><text x="94" y="80" font-size="30" fill="#fff" font-family="Teko,sans-serif">REC</text></g>`),
 otp:a=>V(`<rect width="1600" height="900" fill="#06121a"/>${phone(800,450,1.05,`${T(0,-150,22,"#7dd3fc",a[0]||"वेरिफ़िकेशन कोड")}${[0,1,2,3,4,5].map(i=>`<rect x="${-96+i*33}" y="-90" width="28" height="44" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="2"/><text x="${-82+i*33}" y="-58" text-anchor="middle" font-size="24" fill="#f8fafc" font-family="Teko,sans-serif">${"482913"[i]}</text>`).join("")}${T(0,10,17,"#fca5a5","यह कोड किसी को न बताएँ")}<g class="sp-pulse">${T(0,120,70,"#f59e0b","🔑")}</g>`,"#38bdf8")}`),
 apk:a=>V(`<rect width="1600" height="900" fill="#0d0a14"/>${phone(800,450,1.05,`<rect x="-80" y="-170" width="160" height="160" rx="30" fill="#4338ca"/><text y="-60" text-anchor="middle" font-size="80">🧮</text>${T(0,30,20,"#f8fafc",a[0]||"ऐप")}${T(0,60,16,"#94a3b8",a[1]||".apk")}<rect x="-80" y="100" width="160" height="44" rx="22" fill="#16a34a" class="sp-pulse"/>${T(0,130,18,"#fff","इंस्टॉल")}`,"#6366f1")}<g class="sp-orbit" font-size="80"><text x="360" y="300">🐞</text><text x="1150" y="680">🐞</text></g>`),
 spy:a=>V(`<rect width="1600" height="900" fill="#050508"/>${phone(800,450,1.05,`<rect x="-104" y="-200" width="208" height="400" rx="14" fill="#0b1220"/><g transform="translate(0 -20)"><ellipse rx="90" ry="50" fill="#f8fafc" opacity=".9"/><circle r="34" fill="#991b1b"/><circle r="14" fill="#000"/></g>${T(0,110,18,"#fca5a5",a[0]||"कोई देख रहा है")}`,"#7f1d1d")}<g font-size="44" fill="#475569" font-family="Hind,sans-serif" opacity=".7">${["संदेश","संपर्क","लोकेशन","कैमरा","माइक"].map((t,i)=>`<text x="${i%2?1180:300}" y="${200+i*130}" class="sp-pop" style="animation-delay:${i*.5}s">${t}</text>`).join("")}</g>`),
 army:a=>V(`<rect width="1600" height="900" fill="url(#sk)"/>${stars}<g transform="translate(1150 160)">${flag}</g><g fill="#0b120b"><circle cx="800" cy="430" r="80"/><path d="M700 380h200l-20-60h-160z"/><path d="M600 900c0-260 90-380 200-380s200 120 200 380z"/></g>${a[0]?T(800,860,40,"#e2e8f0",a[0]):""}`),
 deep:a=>V(`<rect width="1600" height="900" fill="#08070d"/><g transform="translate(800 450)"><clipPath id="hl"><rect x="-300" y="-320" width="300" height="640"/></clipPath><ellipse rx="230" ry="290" fill="#c08457"/><g clip-path="url(#hl)"><ellipse rx="230" ry="290" fill="#1e293b"/>${Array.from({length:12},(_,i)=>`<rect x="-230" y="${-290+i*50}" width="230" height="2" fill="#38bdf8" opacity=".6"/>`).join("")}</g><circle cx="-80" cy="-40" r="22" fill="#38bdf8"/><circle cx="80" cy="-40" r="22" fill="#111"/><path d="M-60 80q60 40 120 0" stroke="#111" stroke-width="10" fill="none"/></g>${T(800,840,40,"#fca5a5",a[0]||"असली चेहरा · नकली आवाज़")}`),
 you:a=>a[0]?SC.you.replace("वीडियो कॉल आ रही है…",esc(a[0])).replace(">🎥<",">"+esc(a[1]||"📱")+"<"):SC.you};
const art=k=>{k=k||"title";const i=k.indexOf(":"),n=i<0?k:k.slice(0,i),a=i<0?[]:k.slice(i+1).split("|");
 return G[n]&&(a.length||!SC[n]||n==="title")?G[n](a,D||{title:"",sub:""}):SC[n]||G.title([],D||{title:"",sub:""})};

const css=`
.stp{position:fixed;inset:0;z-index:90;background:#000;color:#f8fafc;font-family:Hind,system-ui,sans-serif;overflow:hidden;user-select:none}
.stp.hide{display:none}
.stp .art{position:absolute;inset:0}
.stp .sc{position:absolute;inset:0;opacity:0;transition:opacity 1.1s ease}
.stp .sc.on{opacity:1}.stp .sc svg{width:100%;height:100%;display:block}
.stp .sc.on svg{animation:spZoom 16s ease-out forwards}
@keyframes spZoom{from{transform:scale(1)}to{transform:scale(1.08)}}
.stp .top{position:absolute;left:0;right:0;top:0;padding:14px 18px 40px;background:linear-gradient(#000c,#0000);display:flex;align-items:center;gap:12px}
.stp .top .k{font-size:12px;letter-spacing:.12em;color:#fca5a5;border:1px solid #7f1d1d;border-radius:20px;padding:3px 10px;white-space:nowrap}
.stp .top b{font-family:Teko,Hind,sans-serif;font-size:26px;letter-spacing:.04em}.stp .top small{color:#94a3b8;font-size:13px}
.stp .sub{position:absolute;left:50%;transform:translateX(-50%);bottom:118px;width:min(940px,92vw);text-align:center;pointer-events:none}
.stp .who{display:inline-block;font-size:13px;color:#fde68a;background:#0009;border-radius:8px;padding:2px 10px;margin-bottom:6px;min-height:0}
.stp .who:empty{display:none}
.stp .ln{font-size:clamp(17px,2.6vw,27px);line-height:1.5;background:#000b;border-radius:12px;padding:10px 16px;text-shadow:0 2px 6px #000;transition:opacity .3s}
.stp .ln.q{color:#fecaca}.stp .ln.f{color:#bbf7d0}
.stp .ctl{position:absolute;left:0;right:0;bottom:0;padding:26px 14px 10px;background:linear-gradient(#0000,#000d 40%);display:flex;flex-direction:column;gap:6px}
.stp .r1{display:flex;align-items:center;gap:10px}.stp .r2{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.stp .tm{color:#cbd5e1;font-size:13px;font-variant-numeric:tabular-nums;min-width:38px;text-align:center}
.stp .seek{flex:1;-webkit-appearance:none;appearance:none;height:22px;background:transparent;cursor:pointer;margin:0}
.stp .seek::-webkit-slider-runnable-track{height:6px;border-radius:6px;background:linear-gradient(90deg,#f97316 var(--p,0%),#ffffff33 var(--p,0%))}
.stp .seek::-moz-range-track{height:6px;border-radius:6px;background:linear-gradient(90deg,#f97316 var(--p,0%),#ffffff33 var(--p,0%))}
.stp .seek::-webkit-slider-thumb{-webkit-appearance:none;width:18px;height:18px;border-radius:50%;background:#fff;margin-top:-6px;box-shadow:0 0 0 4px #f9731655}
.stp .seek::-moz-range-thumb{width:18px;height:18px;border-radius:50%;background:#fff;border:0}
.stp .ctl button{background:#0f172acc;color:#f8fafc;border:1px solid #334155;border-radius:22px;padding:6px 14px;font:inherit;font-size:15px;cursor:pointer;min-height:40px;min-width:44px}
.stp .ctl .pp{background:#f97316;border-color:#f97316;color:#fff;font-weight:700;min-width:64px}
.stp .ctl .spd{font-weight:700;color:#fde68a;border-color:#a16207}
.stp .ctl .sp{flex:1}.stp .ctl .hide{display:none}
.stp .ctl .src{color:#64748b;font-size:11px;max-width:34vw;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.stp .scp{position:absolute;top:56px;right:10px;bottom:118px;width:min(380px,86vw);background:#0b1020f2;border:1px solid #334155;border-radius:14px;overflow:auto;padding:6px;z-index:3}
.stp .scp.hide{display:none}.stp .scp button{display:flex;gap:8px;width:100%;text-align:left;background:none;border:0;border-radius:8px;color:#cbd5e1;font:inherit;font-size:14px;padding:6px 8px;cursor:pointer;line-height:1.4}
.stp .scp button:hover{background:#ffffff12}.stp .scp button.on{background:#7c2d1240;color:#fff}.stp .scp em{font-style:normal;color:#f97316;font-size:12px;min-width:34px;font-variant-numeric:tabular-nums}
.stp .scp i{font-style:normal;color:#fde68a;font-size:12px;display:block}
.stp .gate .bs{display:flex;gap:10px;flex-wrap:wrap;justify-content:center}.stp .gate .b3,.stp .gate .b4{background:#1f2937;box-shadow:none;font-size:17px;padding:12px 22px;border:1px solid #475569}
.stp .gate .hide{display:none}
.stp .gate{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;background:#000d;text-align:center;padding:20px}
.stp .gate.hide{display:none}.stp .gate h2{margin:0;font-family:Teko,Hind,sans-serif;font-size:clamp(30px,5vw,48px);letter-spacing:.03em}.stp .gate p{margin:0;color:#cbd5e1;max-width:620px}
.stp .gate button{background:linear-gradient(#f97316,#c2410c);color:#fff;border:0;border-radius:30px;padding:14px 30px;font:inherit;font-size:20px;font-weight:700;cursor:pointer;box-shadow:0 6px 24px #f9731666}
.stp .gate .hp{font-size:13px;color:#94a3b8}
@keyframes spPulse{0%,100%{opacity:.35}50%{opacity:1}}.stp .sp-pulse{animation:spPulse 1.4s ease-in-out infinite}
@keyframes spWave{from{transform:scale(.4);opacity:.9}to{transform:scale(1.3);opacity:0}}.stp .sp-wave{transform-origin:800px 450px;transform-box:view-box;animation:spWave 1.8s ease-out infinite}
@keyframes spBar{0%,100%{transform:scaleY(.4)}50%{transform:scaleY(1)}}.stp .sp-bar{transform-origin:center;transform-box:fill-box;animation:spBar .7s ease-in-out infinite}
@keyframes spShake{0%,100%{transform:translate(0)}25%{transform:translate(-6px,3px)}75%{transform:translate(6px,-3px)}}.stp .sp-shake{animation:spShake .25s linear infinite}
@keyframes spBlink{50%{opacity:0}}.stp .sp-blink{animation:spBlink 1s steps(1) infinite}
@keyframes spFlick{0%,100%{opacity:.85}50%{opacity:.6}}.stp .sp-flick{animation:spFlick 3s infinite}.stp .sp-tv{animation:spFlick .5s infinite}
@keyframes spTick{from{opacity:0}to{opacity:1}}.stp .sp-tick text{opacity:0;animation:spTick .3s forwards}.stp .sp-tick text:nth-child(1){animation-delay:2.5s}.stp .sp-tick text:nth-child(2){animation-delay:4s}.stp .sp-tick text:nth-child(3){animation-delay:5.5s}
@keyframes spOrbit{from{transform:rotate(0)}to{transform:rotate(360deg)}}.stp .sp-orbit{transform-origin:800px 450px;transform-box:view-box;animation:spOrbit 30s linear infinite}
@keyframes spClose{from{transform:scaleX(1.25)}to{transform:scaleX(1)}}.stp .sp-close{transform-origin:800px 450px;transform-box:view-box;animation:spClose 14s ease-in forwards}
@keyframes spSun{0%{transform:translate(200px,700px);fill:#fbbf24}25%{transform:translate(800px,90px)}50%{transform:translate(1400px,700px);fill:#fbbf24}51%{fill:#e2e8f0;transform:translate(200px,700px)}75%{transform:translate(800px,90px);fill:#e2e8f0}100%{transform:translate(1400px,700px);fill:#e2e8f0}}
.stp .sp-sun{animation:spSun 6s linear infinite}
@keyframes spDay{0%,24%{opacity:1}25%,100%{opacity:0}}.stp .sp-days text{opacity:0;animation:spDay 12s steps(1) infinite}
.stp .sp-days text:nth-child(2){animation-delay:3s}.stp .sp-days text:nth-child(3){animation-delay:6s}.stp .sp-days text:nth-child(4){animation:none;opacity:0}
.stp .sc.on .sp-days text:nth-child(4){animation:spLast 12s forwards}@keyframes spLast{0%,74%{opacity:0}75%,100%{opacity:1}}
@keyframes spFly{0%{transform:translate(0,0);opacity:0}10%{opacity:1}100%{transform:translate(900px,-200px);opacity:0}}.stp .sp-fly{animation:spFly 3s ease-in infinite}
@keyframes spFill{from{width:0}to{width:800px}}.stp .sp-fill{animation:spFill 7s ease-in-out forwards}
@keyframes spPop{from{transform:scale(.3);opacity:0}to{transform:scale(1);opacity:1}}.stp .sp-pop{transform-box:fill-box;transform-origin:center;opacity:0;animation:spPop .5s cubic-bezier(.2,1.6,.4,1) forwards}
@keyframes spCrack{0%,40%{transform:translate(0);opacity:1}100%{transform:translate(0,260px) rotate(14deg);opacity:0}}.stp .sp-crack{transform-box:fill-box;transform-origin:center;animation:spCrack 7s ease-in forwards}
@media (prefers-reduced-motion:reduce){.stp *{animation:none!important}.stp .sp-tick text,.stp .sp-pop,.stp .sp-days text:nth-child(4){opacity:1}}
@media (max-height:480px){.stp .sub{bottom:96px}.stp .ctl{padding:16px 10px 6px;gap:3px}.stp .ctl button{min-height:34px;padding:3px 10px;font-size:14px}.stp .scp{top:44px;bottom:96px}.stp .ln{font-size:16px;padding:6px 12px}.stp .top{padding:8px 12px 24px}.stp .top b{font-size:20px}.stp .ctl .src{display:none}}`;

let root,au,D,N=0,cur=-1,scene="",raf=0,opt={},heard={},pos={},spd=1,drag=false,lastSave=0;
const rd=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))||d}catch(e){return d}},wr=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
heard=rd("cjStoryHeard",{});pos=rd("cjAbPos",{});spd=+rd("cjAbSpd",1)||1;
const SPD=[.75,1,1.1,1.25,1.5,1.75,2];
const mm=s=>{s=Math.max(0,s||0);return Math.floor(s/60)+":"+String(Math.floor(s%60)).padStart(2,"0")};

/* the book's first 10 chapters: what the audiobook tab and the level board's book stage show */
const BOOK=[
 {t:"डिजिटल अरेस्ट",tag:"चार दिन की अदृश्य क़ैद",th:"ring",src:"नवभारत टाइम्स",hero:"विनोद गुप्ता",
  sum:"रमेश जी को ‘पुलिस मुख्यालय’ से कॉल आता है। वीडियो कॉल पर नकली अफ़सर उन्हें चार दिन घर में ‘डिजिटल अरेस्ट’ रखते हैं और ज़िंदगी भर की बचत ले जाते हैं।"},
 {t:"हनी ट्रैप",tag:"एक फ्रेंड रिक्वेस्ट की कीमत",th:"profile",src:"The Indian Express",hero:"हवलदार अमित",
  sum:"सेना के हवलदार अमित को फ़ेसबुक पर एक महिला का संदेश आता है। दोस्ती धीरे-धीरे जासूसी के जाल में बदलती है, और नतीजा: कोर्ट मार्शल।"},
 {t:"सेक्सटॉर्शन",tag:"पंद्रह सेकंड की भूल",th:"vcall",src:"India Today",hero:"विनोद शर्मा",
  sum:"एक अनजान वीडियो कॉल, पंद्रह सेकंड, और फिर ब्लैकमेल: ‘पैसे भेजो, वरना वीडियो सबको भेज देंगे।’ विनोद शर्मा की वो रात।"},
 {t:"डीपफेक स्कैम",tag:"जब चेहरा आपका हो, सच आपका न हो",th:"deep",src:"Times of India",hero:"अंजलि",
  sum:"एक बड़ी पुलिस अधिकारी का वीडियो, घर बैठे कमाई का वादा। चेहरा असली, आवाज़ असली जैसी, पर पूरा वीडियो नकली (डीपफेक)।"},
 {t:"AI वॉइस क्लोन",tag:"पापा… मैं मुसीबत में हूँ",th:"voice",src:"Times of India",hero:"महेश गुप्ता",
  sum:"‘पापा… मुझे पकड़ लिया है।’ बेटे की हूबहू आवाज़ और तीन लाख की माँग। AI से बनाई गई नकली आवाज़ का फ्रॉड।"},
 {t:"व्हाट्सऐप हाईजैकिंग",tag:"OTP जिसने भरोसा चुरा लिया",th:"otp",src:"The Indian Express",hero:"लक्ष्मी पुरी",
  sum:"परिचित के नंबर से संदेश: ‘ग़लती से आपके नंबर पर OTP आया है।’ छह अंक बताते ही लक्ष्मी पुरी का WhatsApp किसी और के हाथ में।"},
 {t:"APK मालवेयर",tag:"वेतन बढ़ोतरी का झूठ",th:"apk",src:"I4C चेतावनी",hero:"सुरेश यादव",
  sum:"‘आठवें वेतन आयोग का कैलकुलेटर’ नाम की APK फ़ाइल। एक क्लिक, कुछ अनुमतियाँ, और फोन ठगों के क़ब्ज़े में।"},
 {t:"स्पाइवेयर",tag:"जेब में बैठा जासूस",th:"spy",src:"सुप्रीम कोर्ट का आदेश",hero:"नेहा वर्मा",
  sum:"पेगासस प्रकरण: जेब में रखा फोन चुपचाप सब देखता, सब सुनता हुआ। स्पाइवेयर कैसे घुसता है और उससे कैसे बचें।"},
 {t:"फर्जी महिला प्रोफ़ाइल",tag:"मुस्कान के पीछे का मिशन",th:"chat",src:"India Today",hero:"दीपक चौहान",
  sum:"‘हरलीन गिल’ नाम की फ़ेसबुक प्रोफ़ाइल। मुस्कान, वीडियो कॉल, और फिर सवाल: ‘आपकी नियुक्ति कहाँ है?’ एक जासूसी मिशन।"},
 {t:"सोशल मीडिया जासूसी",tag:"दुश्मन अब सीमा पर नहीं था",th:"army",src:"India Today",hero:"मेजर अंजलि राणा",
  sum:"दो हफ़्तों में 325 से ज़्यादा संपर्क। महिलाओं के नाम वाली फर्जी प्रोफ़ाइलें और सेना के अधिकारियों से जानकारी निकालने की साज़िश।"}];
const DUR=[382,240,220,203,193,193,205,201,202,216];
const BK=()=>LEVELS().slice(0,BOOK.length).map((n,i)=>Object.assign({n,ch:i+1,dur:DUR[i]},BOOK[i]));

function mount(){if(root)return;const st=document.createElement("style");st.textContent=css+abCss;document.head.appendChild(st);
 root=document.createElement("div");root.className="stp hide";root.id="storyP";root.setAttribute("role","dialog");root.setAttribute("aria-label","कहानी");
 root.innerHTML=`<div class="art"></div><div class="top"><span class="k">📖 कहानी</span><b class="ti"></b><small class="st"></small></div>
 <div class="sub" aria-live="polite"><div class="who"></div><div class="ln"></div></div>
 <div class="scp hide" aria-label="पूरी स्क्रिप्ट"></div>
 <div class="ctl"><div class="r1"><span class="tm t0">0:00</span><input class="seek" type="range" min="0" max="1000" step="1" value="0" aria-label="कहानी में आगे-पीछे जाएँ"><span class="tm t1">0:00</span></div>
  <div class="r2"><button class="bk" aria-label="10 सेकंड पीछे">⏪ 10</button><button class="pp" aria-label="रोकें">❚❚</button><button class="fw" aria-label="10 सेकंड आगे">10 ⏩</button>
  <button class="spd" aria-label="स्पीड बदलें">1x</button><button class="scr" aria-label="स्क्रिप्ट दिखाएँ">📜 स्क्रिप्ट</button><span class="sp"></span><span class="src"></span>
  <button class="pv hide" aria-label="पिछला अध्याय">⏮</button><button class="nx hide" aria-label="अगला अध्याय">⏭</button><button class="sk">छोड़ें ⏭</button></div></div>
 <div class="gate g1 hide"><h2></h2><p class="gs"></p><button class="b1">🎧 कहानी सुनिए</button><span class="hp">लगभग <b class="dm"></b> मिनट · हेडफ़ोन लगाकर सुनें तो और मज़ा आएगा</span></div>
 <div class="gate g2 hide"><h2 class="gh">अब आपकी बारी</h2><p class="gp"></p><div class="bs"><button class="b2">🛡️ मिशन शुरू करें</button><button class="b3 hide">▶ अगला अध्याय</button><button class="b4 hide">📚 सूची</button></div><span class="hp gh2"></span></div>`;
 document.body.appendChild(root);
 q(".pp").onclick=toggle;q(".bk").onclick=()=>jump(-10);q(".fw").onclick=()=>jump(10);
 q(".spd").onclick=()=>{spd=SPD[(SPD.indexOf(spd)+1)%SPD.length]||1;wr("cjAbSpd",spd);rate()};
 q(".scr").onclick=()=>{const p=q(".scp");p.classList.toggle("hide");if(!p.classList.contains("hide")){const b=p.querySelector("button.on");b&&b.scrollIntoView({block:"center"})}};
 q(".scp").onclick=e=>{const b=e.target.closest("button[data-i]");if(!b||!au||!D)return;au.currentTime=D.lines[+b.dataset.i].s;tick1();if(au.paused)au.play().catch(()=>{})};
 const sk=q(".seek");sk.oninput=()=>{drag=true;const t=sk.value/1000*dur();q(".t0").textContent=mm(t);sk.style.setProperty("--p",sk.value/10+"%")};
 sk.onchange=()=>{drag=false;if(!au)return;au.currentTime=sk.value/1000*dur();tick1()};
 sk.onpointerup=sk.ontouchend=()=>{if(drag)sk.onchange()};
 q(".sk").onclick=()=>{if(opt.book){close("x")}else finish()};
 q(".pv").onclick=()=>step(-1);q(".nx").onclick=()=>step(1);
 q(".b1").onclick=()=>{q(".g1").classList.add("hide");au.play().catch(()=>{})};
 q(".b2").onclick=()=>close(opt.book?"game":"done");q(".b3").onclick=()=>step(1);q(".b4").onclick=()=>close("x");
 root.addEventListener("keydown",e=>{if(e.target.tagName==="INPUT"&&e.key!==" ")return;if(e.key===" "){e.preventDefault();toggle()}else if(e.key==="ArrowLeft")jump(-10);else if(e.key==="ArrowRight")jump(10);else if(e.key==="Escape")q(".sk").click()});
 root.tabIndex=-1}
const q=s=>root.querySelector(s);
const dur=()=>au&&isFinite(au.duration)&&au.duration||D&&D.dur||1;
const ppl=()=>{const p=q(".pp");p.textContent=au&&au.paused?"▶":"❚❚";p.setAttribute("aria-label",au&&au.paused?"सुनें":"रोकें")};
const rate=()=>{q(".spd").textContent=(spd===1?"1":spd)+"x";if(au){au.defaultPlaybackRate=spd;au.playbackRate=spd}};
function toggle(){if(!au)return;if(au.paused)au.play().catch(()=>{});else au.pause();ppl()}
function jump(s){if(!au)return;au.currentTime=Math.max(0,Math.min(dur()-.3,au.currentTime+s));tick1()}
function show(i){if(i===cur)return;cur=i;const L=D.lines[i];if(!L)return;
 if(L.scene!==scene){scene=L.scene;const old=q(".art .sc.on");const el=document.createElement("div");el.className="sc";el.innerHTML=art(L.scene);q(".art").appendChild(el);
  requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add("on")));if(old){old.classList.remove("on");setTimeout(()=>old.remove(),1300)}}
 q(".who").textContent=L.lab||WHO[L.who]||"";const ln=q(".ln");ln.textContent=L.t;ln.className="ln"+(L.who==="scam"||L.who==="boss"||L.who==="x"?" q":L.who==="f"?" f":"");
 const sc=q(".scp"),o=sc.querySelector("button.on"),b=sc.querySelector(`button[data-i="${i}"]`);if(o)o.classList.remove("on");if(b){b.classList.add("on");if(!sc.classList.contains("hide"))b.scrollIntoView({block:"nearest"})}}
function tick1(){if(!au||!D)return;const t=au.currentTime;let i=0;for(let k=0;k<D.lines.length;k++)if(D.lines[k].s<=t+.15)i=k;show(i);
 if(!drag){const sk=q(".seek"),v=Math.round(t/dur()*1000);sk.value=v;sk.style.setProperty("--p",v/10+"%");q(".t0").textContent=mm(t)}q(".t1").textContent=mm(dur());
 if(opt.book&&performance.now()-lastSave>3000){lastSave=performance.now();pos[N]=t;wr("cjAbPos",pos)}}
function tick(){tick1();raf=requestAnimationFrame(tick)}
function finish(){if(!au)return;au.pause();cancelAnimationFrame(raf);q(".g1").classList.add("hide");const g=q(".g2"),bi=BK().findIndex(b=>b.n===N),nb=BK()[bi+1];
 if(opt.book){q(".gh").textContent="अध्याय "+(bi+1)+" पूरा ✔";q(".gp").textContent="अब वही अपराध खेल में पहचानिए और रोकिए: ठग की चाल पकड़िए, परिवार को बताइए, रिपोर्ट कीजिए और फोन को कवच पहनाइए।";
  q(".b2").textContent="🎮 यही अपराध खेलें";q(".b3").classList.toggle("hide",!nb);if(nb)q(".b3").textContent="▶ अगला अध्याय: "+nb.t;q(".b4").classList.remove("hide");q(".gh2").textContent="खेल: लगभग 10 मिनट"}
 else{q(".gh").textContent="अब आपकी बारी";q(".gp").textContent="वही गिरोह… वही चाल… अब आपके फोन पर। ठग को पहचानिए, परिवार को बताइए, रिपोर्ट कीजिए और फोन को कवच पहनाइए।";
  q(".b2").textContent="🛡️ मिशन शुरू करें";q(".b3").classList.add("hide");q(".b4").classList.add("hide");q(".gh2").textContent="खेल: लगभग 10 मिनट"}
 g.classList.remove("hide");q(".b2").focus()}
function stop(){if(au){if(opt.book&&!au.ended){pos[N]=au.currentTime;wr("cjAbPos",pos)}au.pause();au.src="";au=null}cancelAnimationFrame(raf)}
function close(why){stop();root.classList.add("hide");q(".art").innerHTML="";q(".scp").classList.add("hide");const o=opt;opt={};
 if(o.book){if(why==="game"&&o.onGame)o.onGame(N);else if(o.onClose)o.onClose(N)}else if(o.done)o.done()}
function step(d){const L=BK(),i=L.findIndex(b=>b.n===N)+d;if(!L[i])return;const o=opt;stop();opt={};start(L[i].n,o)}
const load=n=>CJ.stories&&CJ.stories[n]?Promise.resolve(CJ.stories[n]):new Promise((ok,no)=>{const s=document.createElement("script");s.src="js/story"+n+".js";s.onload=()=>CJ.stories&&CJ.stories[n]?ok(CJ.stories[n]):no();s.onerror=no;document.head.appendChild(s)});
function start(n,o){mount();opt=o||{};N=n;
 load(n).then(d=>{if(opt!==o&&o)return;D=d;cur=-1;scene="";q(".art").innerHTML="";q(".ti").textContent=d.title;q(".st").textContent=d.sub;q(".src").textContent=d.source;
  q(".g1").classList.add("hide");q(".g2").classList.add("hide");q(".who").textContent="";q(".ln").textContent="";
  q(".scp").innerHTML=d.lines.map((L,i)=>`<button type="button" data-i="${i}"><em>${mm(L.s)}</em><span>${L.lab?`<i>${esc(L.lab)}</i>`:""}${esc(L.t)}</span></button>`).join("");
  const bi=BK().findIndex(b=>b.n===n);q(".k").textContent=opt.book?"🎧 ऑडियोबुक · अध्याय "+(bi+1):"📖 कहानी";
  q(".pv").classList.toggle("hide",!opt.book||bi<=0);q(".nx").classList.toggle("hide",!opt.book||bi>=BK().length-1);
  q(".sk").textContent=opt.book?"✕ बंद करें":heard[n]?"कहानी छोड़ें ⏭":"छोड़ें ⏭";
  au=new Audio(d.audio);au.preload="auto";rate();
  const from=opt.book&&pos[n]>5&&pos[n]<d.dur-8?pos[n]-2:0;if(from)au.addEventListener("loadedmetadata",()=>{au.currentTime=from;tick1()},{once:true});
  au.onended=()=>{heard[n]=1;wr("cjStoryHeard",heard);delete pos[n];wr("cjAbPos",pos);finish()};
  au.onplay=au.onpause=ppl;au.onratechange=()=>{if(au&&au.playbackRate!==spd)au.playbackRate=spd};
  show(0);tick1();root.classList.remove("hide");root.focus({preventScroll:true});raf=requestAnimationFrame(tick);
  /* the story starts by itself (the button was a tap); if the browser blocks sound, a button starts it */
  au.play().then(ppl).catch(()=>{const g=q(".g1");q(".g1 h2").textContent=d.title;q(".gs").textContent=d.sub+" · "+d.source;q(".dm").textContent=Math.round(d.dur/60);g.classList.remove("hide");ppl()})},
 ()=>{const f=opt;opt={};if(f.book){alert("कहानी लोड नहीं हुई। इंटरनेट जाँचकर फिर से कोशिश करें।");f.onClose&&f.onClose(n)}else f.done&&f.done()})}

CJ.story={art:k=>art(k),has:n=>CJ.lang!=="en"&&LEVELS().includes(n),load,audio:()=>au,get book(){return CJ.lang==="en"?null:BK()},
 heard:n=>!!heard[n],mm,
 play(n,cb){if(!CJ.story.has(n)){cb&&cb();return}start(n,{done:cb})},
 listen(n,o){start(n,Object.assign({book:true},o||{}))}};

/* ---------------- the audiobook tab: the book's chapters to listen to, with details ---------------- */
const abCss=`
.abk{position:fixed;inset:0;z-index:85;background:radial-gradient(ellipse at 20% 0%,#3b0d0d 0,#0b0f1a 55%,#05070b);color:#f8fafc;font-family:Hind,system-ui,sans-serif;overflow:auto;-webkit-user-select:none;user-select:none}
.abk.hide{display:none}.abk .in{max-width:980px;margin:0 auto;padding:14px 16px 30px}
.abk .hd{display:flex;align-items:center;gap:12px;position:sticky;top:0;z-index:2;padding:8px 0;background:linear-gradient(#0b0f1af2 70%,#0b0f1a00)}
.abk .hd button{background:#1f2937;border:1px solid #334155;color:#fff;border-radius:12px;min-width:44px;min-height:44px;font-size:20px;cursor:pointer}
.abk .hd b{font-family:Teko,Hind,sans-serif;font-size:30px;line-height:1;letter-spacing:.03em}.abk .hd small{display:block;color:#94a3b8;font-size:13px}
.abk .hero{display:grid;grid-template-columns:150px 1fr;gap:18px;align-items:center;background:linear-gradient(120deg,#7c2d12cc,#1e1b4bcc);border:1px solid #f9731688;border-radius:20px;padding:16px;margin:6px 0 14px;box-shadow:0 10px 40px #f9731622}
.abk .cov{width:150px;height:200px;border-radius:10px 14px 14px 10px;background:linear-gradient(160deg,#111827,#450a0a);border-left:8px solid #7f1d1d;box-shadow:6px 8px 24px #000a;display:flex;flex-direction:column;justify-content:space-between;padding:14px 12px;position:relative;overflow:hidden}
.abk .cov:before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(60deg,#f9731618 0 1px,transparent 1px 22px),repeating-linear-gradient(-60deg,#f9731618 0 1px,transparent 1px 22px)}
.abk .cov b{font-size:30px;line-height:1.05;color:#fecaca;position:relative}.abk .cov small{color:#fdba74;font-size:12px;position:relative}.abk .cov span{font-size:34px;position:relative}
.abk .hero h2{margin:0;font-size:clamp(22px,3.4vw,32px);line-height:1.2}.abk .hero p{margin:6px 0;color:#e2e8f0;font-size:15px}
.abk .meta{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.abk .meta span{background:#0007;border:1px solid #ffffff22;border-radius:20px;padding:2px 10px;font-size:13px;color:#fde68a}
.abk .cta{display:flex;gap:10px;flex-wrap:wrap;margin-top:8px}
.abk .cta button,.abk .abr .acts button{border-radius:26px;border:0;font:inherit;font-weight:700;cursor:pointer;min-height:44px;padding:8px 20px;font-size:16px}
.abk .pl{background:linear-gradient(#f97316,#c2410c);color:#fff;box-shadow:0 6px 20px #f9731655}.abk .gm{background:#0f766e;color:#fff}
.abk .vo{font-size:12.5px;color:#94a3b8;margin:4px 0 0}
.abk h3{margin:16px 2px 8px;font-size:18px;color:#fdba74}
.abk .abr{display:grid;grid-template-columns:96px 1fr auto;gap:14px;align-items:center;background:#111827d9;border:1px solid #ffffff1a;border-radius:16px;padding:10px;margin-bottom:10px;transition:transform .15s,border-color .15s}
.abk .abr:hover{transform:translateY(-2px);border-color:#f9731688}
.abk .abth{width:96px;height:96px;border-radius:12px;overflow:hidden;position:relative;background:#000}.abk .abth svg{width:100%;height:100%;display:block}
.abk .abth em{position:absolute;left:6px;top:6px;background:#000b;border-radius:8px;padding:0 7px;font-style:normal;font-weight:700;font-size:13px}
.abk .abr h4{margin:0;font-size:18px}.abk .abr .abt{color:#fca5a5;font-size:14px}.abk .abr p{margin:4px 0;color:#cbd5e1;font-size:13.5px;line-height:1.45}
.abk .abr .mt{font-size:12.5px;color:#94a3b8}.abk .abr .mt b{color:#86efac;font-weight:600}
.abk .pr{height:4px;border-radius:4px;background:#ffffff1a;overflow:hidden;margin-top:6px}.abk .pr i{display:block;height:100%;background:#f97316}
.abk .abr .acts{display:flex;flex-direction:column;gap:8px}.abk .abr .acts button{font-size:14px;padding:6px 14px;min-height:40px;white-space:nowrap}
.abk .ft{color:#64748b;font-size:12px;margin-top:14px;line-height:1.6}
@media (max-width:700px){.abk .hero{grid-template-columns:1fr}.abk .cov{display:none}.abk .abr{grid-template-columns:64px 1fr}.abk .abth{width:64px;height:64px}.abk .abr .acts{grid-column:1/-1;flex-direction:row}.abk .abr .acts button{flex:1}}
@media (max-height:480px){.abk .hero{grid-template-columns:1fr}.abk .cov{display:none}.abk .abr p{display:none}}`;
let ab;
function abOpen(){mount();if(!ab){ab=document.createElement("div");ab.className="abk hide";ab.id="abook";ab.setAttribute("role","dialog");ab.setAttribute("aria-label","ऑडियोबुक");document.body.appendChild(ab);
  ab.onclick=e=>{const b=e.target.closest("button[data-a]");if(!b)return;const a=b.dataset.a,n=+b.dataset.n;
   if(a==="x"){ab.classList.add("hide");return}
   if(a==="play")CJ.story.listen(n,{onClose:abDraw,onGame:g=>{ab.classList.add("hide");CJ.openBook&&CJ.openBook(g,true)}});
   if(a==="game"){ab.classList.add("hide");CJ.openBook&&CJ.openBook(n)}}}
 abDraw();ab.classList.remove("hide");ab.scrollTop=0;const f=ab.querySelector(".pl");f&&f.focus({preventScroll:true})}
function abDraw(){if(!ab)return;pos=rd("cjAbPos",{});heard=rd("cjStoryHeard",{});const L=BK(),tot=L.reduce((a,b)=>a+b.dur,0);
 const cont=L.find(b=>pos[b.n]>5)||L.find(b=>!heard[b.n])||L[0],ci=L.indexOf(cont),hn=L.filter(b=>heard[b.n]).length;
 const thumbs=L.map(b=>{let s="";try{s=art(b.th)}catch(e){}return s});
 ab.innerHTML=`<div class="in"><div class="hd"><button data-a="x" aria-label="वापस">◂</button><div><b>🎧 ऑडियोबुक</b><small>साइबर जाल · RJ Nehra · Tech Guardians</small></div></div>
 <div class="hero"><div class="cov"><span>🕸️</span><b>साइबर<br>जाल</b><small>RJ NEHRA<br>101 सच्ची कहानियाँ</small></div><div>
  <h2>पुस्तक “साइबर जाल” की सच्ची कहानियाँ, अब सुनिए</h2>
  <p>हर अध्याय एक असली साइबर अपराध की कहानी है: ठग ने कैसे फँसाया, क्या गलती हुई, और आप कैसे बच सकते हैं। आख़िर में बचाव के आसान उपाय और हेल्पलाइन 1930।</p>
  <div class="meta"><span>📚 ${L.length} अध्याय</span><span>⏱️ कुल ${Math.round(tot/60)} मिनट</span><span>🗣️ हिंदी · नाटकीय आवाज़ें</span><span>✔ सुने: ${hn}/${L.length}</span></div>
  <div class="cta"><button class="pl" data-a="play" data-n="${cont.n}">▶ ${pos[cont.n]>5?"जारी रखें":"सुनें"}: अध्याय ${ci+1} · ${esc(cont.t)}</button><button class="gm" data-a="game" data-n="${cont.n}">🎮 इसका गेम खेलें</button></div>
  <p class="vo">प्लेयर में: ⏪ 10 सेकंड पीछे · ⏩ 10 सेकंड आगे · पट्टी खींचकर कहीं भी जाएँ · स्पीड 0.75x से 2x · 📜 पूरी स्क्रिप्ट, किसी भी लाइन पर टैप करें</p></div></div>
 <h3>सभी अध्याय</h3>
 ${L.map((b,i)=>{const p=heard[b.n]?100:Math.round((pos[b.n]||0)/b.dur*100);return `<div class="abr"><div class="abth">${thumbs[i]}<em>${i+1}</em></div>
  <div><h4>अध्याय ${i+1}: ${esc(b.t)}</h4><div class="abt">“${esc(b.tag)}”</div><p>${esc(b.sum)}</p>
  <div class="mt">⏱️ ${mm(b.dur)} · सच्ची घटना · संदर्भ: ${esc(b.src)} · गेम में आप: ${esc(b.hero)}${heard[b.n]?" · <b>✔ सुना</b>":pos[b.n]>5?` · <b>${mm(pos[b.n])} तक सुना</b>`:""}</div><div class="pr"><i style="width:${p}%"></i></div></div>
  <div class="acts"><button class="pl" data-a="play" data-n="${b.n}">${pos[b.n]>5?"▶ जारी रखें":heard[b.n]?"↻ फिर सुनें":"▶ सुनें"}</button><button class="gm" data-a="game" data-n="${b.n}">🎮 गेम खेलें</button></div></div>`}).join("")}
 <p class="ft">आवाज़ें: अध्याय 1 पूरा RJ Nehra की अपनी आवाज़ में (Chatterbox, MIT लाइसेंस से क्लोन) · बाकी अध्याय: कथावाचक Piper (Pratham), महिला पात्र Piper (Priyamvada), ठग की आवाज़ Meta MMS · सभी आवाज़ें कंप्यूटर से बनी हैं (TTS)।<br>कहानियाँ पुस्तक “साइबर जाल” (RJ Nehra) से, सच्ची घटनाओं पर आधारित; पीड़ितों की निजता के लिए कुछ नाम बदले गए हैं और कुछ दृश्य नाटकीय रूप में हैं। गेम के सभी नाम और नंबर काल्पनिक हैं।<br>ठगी हो जाए तो तुरंत 1930 पर कॉल करें और cybercrime.gov.in पर शिकायत करें।</p></div>`}
CJ.audiobook={open:abOpen};
function wire(){const a=$("goAudio");if(a)a.onclick=abOpen}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",wire);else wire();
})();
