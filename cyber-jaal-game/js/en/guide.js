/* Cyber Jaal: the phone-settings guide shown after a case. It tells the player, step by step, which settings to turn on
   in their own (real) phone for the crime they just saw, on Android and on iPhone, with a checklist they can tick.
   CJ.guide.open(caseNumber, {onClose})   CJ.guide.has(caseNumber)   CJ.guide.done(caseNumber) -> [ticked, total]
   Menu names change a little between phone makers and app versions, so the guide says so. */
(function(){
const CJ=window.CJ=window.CJ||{};const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
/* every setting: t title, w why it helps, a Android steps, i iPhone steps (steps are separated by ›) */
const S={
smsf:{t:"Turn on SMS spam protection",w:"The phone warns you in advance about fake SMS and the dangerous links in them.",
 a:"Messages app › Profile photo › Messages settings › Protection & safety › Spam protection: On",i:"Settings › Apps › Messages › Unknown & Spam › Filter Unknown Senders: On"},
dnd:{t:"Turn on DND: block promotional calls and SMS",w:"Fewer unwanted calls and messages means fewer scam ones reach you too. If spam comes, you can report it from there as well.",
 a:"Send an SMS to 1909: FULLY BLOCK (or use the TRAI DND app)",i:"Send an SMS to 1909: FULLY BLOCK (or use the TRAI DND app)"},
safeb:{t:"Turn on safe browsing in the browser",w:"The browser shows a red warning before a fake bank or email page opens.",
 a:"Chrome › ⋮ › Settings › Privacy and security › Safe Browsing › Enhanced protection",i:"Settings › Apps › Safari › Fraudulent Website Warning: On"},
silent:{t:"Silence unknown callers",w:"Calls from unknown numbers come in without ringing, so a scammer's video call is never picked up by surprise.",
 a:"WhatsApp › ⋮ › Settings › Privacy › Calls › Silence unknown callers: On",i:"WhatsApp › Settings › Privacy › Calls › Silence Unknown Callers: On"},
spam:{t:"Turn on caller ID and spam protection",w:"The phone warns you before you pick up a call from a fraud number.",
 a:"Phone app › ⋮ › Settings › Caller ID & spam › Filter spam calls: On",i:"Settings › Apps › Phone › Silence Unknown Callers: On (older iOS: Settings › Phone)"},
dp:{t:"Profile photo for contacts only",w:"Strangers can't take your photo to make a fake video or profile.",
 a:"WhatsApp › ⋮ › Settings › Privacy › Profile photo › My contacts",i:"WhatsApp › Settings › Privacy › Profile Photo › My Contacts"},
about:{t:"‘About’ for contacts only",w:"Your personal details won't show to unknown numbers.",
 a:"WhatsApp › ⋮ › Settings › Privacy › About › My contacts",i:"WhatsApp › Settings › Privacy › About › My Contacts"},
seen:{t:"Last seen for contacts only",w:"A scammer can't tell when you are online.",
 a:"WhatsApp › ⋮ › Settings › Privacy › Last seen and online › My contacts",i:"WhatsApp › Settings › Privacy › Last Seen & Online › My Contacts"},
tsv:{t:"Turn on two-step verification (6-digit PIN)",w:"Even if an OTP leaks, nobody can take your WhatsApp without the PIN.",
 a:"WhatsApp › ⋮ › Settings › Account › Two-step verification › Turn on › 6-digit PIN",i:"WhatsApp › Settings › Account › Two-Step Verification › Turn On › 6-digit PIN"},
linked:{t:"Check linked devices",w:"If you see a computer or phone you don't know, tap it and Log out.",
 a:"WhatsApp › ⋮ › Linked devices",i:"WhatsApp › Settings › Linked Devices"},
email:{t:"Add a recovery email",w:"If you forget the PIN or lose the account, the email helps you get it back.",
 a:"WhatsApp › ⋮ › Settings › Account › Email address › Add email",i:"WhatsApp › Settings › Account › Email Address › Add Email"},
secnot:{t:"Turn on security notifications",w:"You'll know when a friend's security code changes.",
 a:"WhatsApp › ⋮ › Settings › Account › Security notifications: On",i:"WhatsApp › Settings › Account › Security Notifications: On"},
applock:{t:"Lock the app with fingerprint or face",w:"Even if someone gets hold of your phone, your chats won't open.",
 a:"WhatsApp › ⋮ › Settings › Privacy › App lock › Unlock with biometric: On",i:"WhatsApp › Settings › Privacy › Screen Lock › Require Face ID / Touch ID"},
apk:{t:"Keep app installs from unknown sources off",w:"An APK file sent by a scammer can't sneak into your phone.",
 a:"Settings › Apps › Special app access › Install unknown apps › every app: Not allowed",i:"iPhones don't install apps from outside the App Store. If someone asks you to install a ‘profile’, say no."},
bank:{t:"Limits and alerts in your bank/UPI app",w:"Even if money is sent by mistake the loss stays small, and you get a message for every transaction at once.",
 a:"Your bank or UPI app › Settings / Manage › Lower the transaction limit › SMS and email alerts: On",i:"Your bank or UPI app › Settings / Manage › Lower the transaction limit › SMS and email alerts: On"},
chakshu:{t:"Report suspicious calls: Sanchar Saathi (Chakshu)",w:"The government blocks such numbers, so others don't get trapped.",
 a:"sancharsaathi.gov.in or the ‘Sanchar Saathi’ app › Chakshu › Report a suspicious call/message",i:"sancharsaathi.gov.in or the ‘Sanchar Saathi’ app › Chakshu › Report a suspicious call/message"},
fblock:{t:"Lock your Facebook profile",w:"Strangers can't see your photos, posts or friends list.",
 a:"Facebook › your profile › ⋯ › Lock profile › Lock your profile",i:"Facebook › your profile › ⋯ › Lock Profile › Lock Your Profile"},
friends:{t:"Hide your friend list",w:"A scammer can't reach your friends and relatives.",
 a:"Facebook › ☰ › Settings & privacy › Settings › How people find and contact you › Who can see your friends list › Only me",i:"Facebook › ☰ › Settings & Privacy › Settings › How People Find and Contact You › Who can see your friends list › Only me"},
phone:{t:"Stop people finding you by phone number",w:"Knowing your number, nobody can find your profile.",
 a:"Facebook › Settings › How people find and contact you › Who can look you up using the phone number › Only me",i:"Facebook › Settings › How People Find and Contact You › Who can look you up using the phone number › Only me"},
reqs:{t:"Limit friend requests",w:"Unknown, fake profiles can't send you requests directly.",
 a:"Facebook › Settings › How people find and contact you › Who can send you friend requests › Friends of friends",i:"Facebook › Settings › How People Find and Contact You › Who can send you friend requests › Friends of friends"},
loc:{t:"Turn off location tags in photos",w:"Your photos won't reveal where you are, your home or your duty location.",
 a:"Camera app › Settings › Location tags / Save location: Off",i:"Settings › Privacy & Security › Location Services › Camera › Never"},
posts:{t:"Posts for friends only",w:"Your photos and videos won't reach strangers.",
 a:"Facebook › Settings › Audience and visibility › Posts › Who can see your future posts? › Friends",i:"Facebook › Settings › Audience and Visibility › Posts › Who can see your future posts? › Friends"},
priv:{t:"Make your Instagram account private",w:"Only people you know can see your reels and hear your voice.",
 a:"Instagram › profile › ☰ › Account privacy › Private account: On",i:"Instagram › profile › ☰ › Account Privacy › Private Account: On"},
dl:{t:"Turn off reel downloads",w:"Nobody can download your reels to copy your face or voice.",
 a:"Instagram › ☰ › Sharing and reuse › Allow people to download your reels: Off",i:"Instagram › ☰ › Sharing and Reuse › Allow people to download your reels: Off"},
tags:{t:"Turn on approval before tags",w:"Nobody can add you to a photo or video without your consent.",
 a:"Facebook › Settings › Profile and tagging › Review tags people add to your posts: On",i:"Facebook › Settings › Profile and Tagging › Review tags people add to your posts: On"},
code:{t:"Set a family secret code word",w:"A voice can be faked, a code word can't. On a ‘trouble’ call, ask for it first.",
 a:"Not a phone setting: agree on a word in the family that is nowhere on social media, and not a birthday or a pet's name.",i:"Not a phone setting: agree on a word in the family that is nowhere on social media, and not a birthday or a pet's name."},
scan:{t:"Keep app scanning with Play Protect on",w:"If a dangerous app gets into the phone, the phone will warn you and stop it.",
 a:"Play Store › profile photo › Play Protect › ⚙ › Scan apps with Play Protect: on",i:"On iPhone, apps come only from the App Store; keep iOS updated."},
upd:{t:"Turn on auto-update for the phone and apps",w:"Every security patch will apply on its own; spy apps can't get in through old holes.",
 a:"Settings › System › Software update › Auto download; Play Store › Settings › Network › Auto-update apps",i:"Settings › General › Software Update › Automatic Updates: all on"},
perm:{t:"Check app permissions (SMS, mic, Accessibility)",w:"Take SMS, mic or Accessibility away from any app that doesn't need them. Apps like that read OTPs and spy.",
 a:"Settings › Security & privacy › Privacy › Permission manager; Settings › Accessibility › Installed apps",i:"Settings › Privacy & Security › Microphone / Camera / Location: check every app"},
adv:{t:"Advanced Protection / Lockdown Mode (for people at high risk)",w:"Strict blocks on unknown links, attachments and apps on the phones of journalists, officials or soldiers.",
 a:"Settings › Security & privacy › Advanced Protection (Android 16+)",i:"Settings › Privacy & Security › Lockdown Mode › Turn On"},
work:{t:"Remove your workplace and posting from your profile",w:"Fraudsters pick targets by searching for profiles that say ‘army’, ‘depot’ or ‘unit’.",
 a:"Facebook › Profile › Edit › Work: remove or Only me; Instagram › Edit profile › Bio",i:"Same: Facebook/Instagram app › Edit profile"},
msgreq:{t:"Messages from strangers into the requests folder",w:"Unknown profiles can't land straight in your inbox.",
 a:"Messenger › Settings › Privacy & safety › Message delivery; Instagram › Settings › Messages and story replies",i:"Same: Messenger/Instagram app settings"},
groups:{t:"Who can add me to groups: my contacts",w:"Strangers won't be able to add you to ‘recruitment’, ‘investment’ or ‘earning’ groups.",
 a:"WhatsApp › ⋮ › Settings › Privacy › Groups › My contacts",i:"WhatsApp › Settings › Privacy › Groups › My Contacts"},
simlock:{t:"Turn on SIM card lock (SIM PIN)",w:"Even if the phone is stolen, nobody can use your SIM in another phone. If the network suddenly goes, call the operator at once.",
 a:"Settings › Security & privacy › More security settings › SIM card lock › Lock SIM card",i:"Settings › Mobile Service (or Cellular) › SIM PIN: on"},
remote:{t:"Remove screen-share / remote apps",w:"A remote app installed because a stranger asked shows the scammer your screen and your UPI app.",
 a:"Settings › Apps › the remote/screen-share app › Uninstall; in Settings › Accessibility turn off unknown apps",i:"Settings › General › VPN & Device Management: remove unknown profiles"},
card:{t:"Debit card: control online, international and contactless transactions",w:"Keep them off when not needed and keep the ATM limit low; even if skimming happens, the loss will be smaller.",
 a:"Your bank app › Cards › Manage card › Online / International / Contactless: off; lower the Limits",i:"Your bank app › Cards › Manage card › Online / International / Contactless: off; lower the Limits"},
mail2fa:{t:"Turn on 2-step verification for email",w:"Even if your password is stolen, nobody can send fake orders from your email.",
 a:"Google Account › Security › 2-Step Verification › Turn on",i:"Google Account (Gmail app) › Security › 2-Step Verification › Turn on"},
extwarn:{t:"Verify orders and payments separately",w:"Don't trust an email or PDF with a government name; call the issuing office on its official number.",
 a:"This is not a phone setting: don't ignore warnings like ‘Unverified sender’ in email, and confirm by phone before a big payment.",i:"Same"},
sec:{t:"If in doubt, tell the security officer at once",w:"The unit, depot or office security officer can stop the whole network. No shame; safety first.",
 a:"Save the chat as evidence, then block and report; complain on cybercrime.gov.in",i:"Same"}};
const CASES={1:["smsf","spam","dnd","chakshu"],2:["mail2fa","safeb","upd"],3:["silent","groups","spam","chakshu"],4:["groups","bank","chakshu"],
 5:["bank","apk","spam"],6:["bank","spam","chakshu"],7:["safeb","smsf","bank"],8:["remote","bank","card"],9:["safeb","perm","apk","scan"],10:["silent","smsf","safeb","bank","tsv"]};

const css=`
#guide{position:fixed;inset:0;z-index:95;display:flex;align-items:center;justify-content:center;background:#05070cd9;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);font-family:Hind,system-ui,sans-serif;color:#e5e7eb}
#guide.hide{display:none}
#guide .gbox{width:min(640px,96vw);max-height:94vh;display:flex;flex-direction:column;background:#0f1420;border:1px solid #ffffff22;border-radius:18px;box-shadow:0 20px 60px #000c;overflow:hidden}
#guide .ghd{display:flex;align-items:flex-start;gap:10px;padding:14px 16px 10px;background:linear-gradient(135deg,#0e7490,#4338ca)}
#guide .ghd h3{margin:0;font:600 24px/1.1 Teko,Hind,sans-serif;color:#fff}
#guide .ghd p{margin:2px 0 0;font-size:13px;color:#e0f2fe}
#guide .gx{margin-left:auto;flex:none;width:42px;height:42px;border-radius:50%;border:0;background:#0004;color:#fff;font-size:22px;cursor:pointer}
#guide .gos{display:flex;gap:6px;padding:10px 16px 6px;align-items:center;flex-wrap:wrap}
#guide .gos button{min-height:36px;padding:0 14px;border-radius:20px;border:1px solid #ffffff33;background:#ffffff0d;color:#e5e7eb;font:600 14px Hind,sans-serif;cursor:pointer}
#guide .gos button.on{background:#22d3ee;border-color:#22d3ee;color:#062a33}
#guide .gpr{margin-left:auto;font-size:13px;color:#a5f3fc}
#guide .gls{overflow:auto;padding:4px 16px 14px;-webkit-overflow-scrolling:touch}
#guide .gi{display:flex;gap:10px;align-items:flex-start;background:#ffffff08;border:1px solid #ffffff14;border-radius:12px;padding:10px;margin:8px 0;cursor:pointer}
#guide .gi.ok{border-color:#22c55e66;background:#22c55e12}
#guide .gck{flex:none;width:26px;height:26px;border-radius:8px;border:2px solid #94a3b8;display:grid;place-items:center;font-size:16px;color:#052e16;margin-top:2px}
#guide .gi.ok .gck{background:#22c55e;border-color:#22c55e}
#guide .gi b{display:block;font-size:16px;color:#fff}
#guide .gi small{display:block;font-size:13px;color:#cbd5e1;margin:2px 0 6px}
#guide .gp{display:flex;flex-wrap:wrap;gap:4px;align-items:center}
#guide .gp span{font-size:12.5px;background:#1e293b;border:1px solid #334155;border-radius:6px;padding:2px 7px;color:#e2e8f0}
#guide .gp i{font-style:normal;color:#64748b;font-size:12px}
#guide .gnote{font-size:12px;color:#94a3b8;padding:4px 2px 0}
#guide .gft{display:flex;gap:8px;justify-content:flex-end;padding:10px 16px;border-top:1px solid #ffffff14}
#guide .gft button{min-height:42px;padding:0 18px;border-radius:24px;border:0;font:600 15px Hind,sans-serif;cursor:pointer;background:#ff5a1f;color:#1a0d05}
@media (max-height:520px){#guide .gbox{max-height:98vh}#guide .ghd{padding:8px 12px 6px}#guide .ghd h3{font-size:20px}#guide .gft{padding:6px 12px}}
`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
const root=document.createElement("div");root.id="guide";root.className="hide";root.setAttribute("role","dialog");root.setAttribute("aria-label","Phone settings guide");
const mount=()=>{if(!root.parentNode)document.body.appendChild(root)};
let N=0,os="a",opt={};
try{os=/iPhone|iPad|iPod/.test(navigator.userAgent)?"i":"a"}catch(e){}
const load=()=>{try{return JSON.parse(localStorage.getItem("cjSet")||"{}")}catch(e){return {}}};
const save=v=>{try{localStorage.setItem("cjSet",JSON.stringify(v))}catch(e){}};
const done=n=>{const L=CASES[n]||[],d=load()[n]||[];return [L.filter(k=>d.includes(k)).length,L.length]};
const path=p=>p.split("›").map(s=>`<span>${esc(s.trim())}</span>`).join("<i>›</i>");
function draw(){const L=CASES[N]||[],d=load()[N]||[],[a,b]=done(N);
 root.innerHTML=`<div class="gbox"><div class="ghd"><div><h3>📱 Make these settings on your phone</h3><p>Level ${N}: these ${b} settings protect you from this very scam. Do them one by one and tick them off.</p></div><button class="gx" data-g="x" aria-label="Close">✕</button></div>
 <div class="gos" role="tablist"><button data-os="a" class="${os==="a"?"on":""}">🤖 Android</button><button data-os="i" class="${os==="i"?"on":""}">📱 iPhone</button><span class="gpr">${a}/${b} done</span></div>
 <div class="gls">${L.map(k=>{const s=S[k];return `<div class="gi ${d.includes(k)?"ok":""}" data-k="${k}" role="checkbox" aria-checked="${d.includes(k)}" tabindex="0"><span class="gck">${d.includes(k)?"✓":""}</span><div><b>${esc(s.t)}</b><small>${esc(s.w)}</small><div class="gp">${path(os==="i"?s.i:s.a)}</div></div></div>`}).join("")}
 <div class="gnote">Menu names can differ a little by phone maker and app version. You can also type the name in the search box at the top of the app's settings.</div></div>
 <div class="gft"><button data-g="x">${a===b?"Well done! All set ✓":"I'll do it later"}</button></div></div>`}
root.addEventListener("click",e=>{const t=e.target;if(t===root){close();return}const x=t.closest("[data-g=x]");if(x){close();return}
 const o=t.closest("[data-os]");if(o){os=o.dataset.os;draw();return}
 const g=t.closest(".gi");if(g){const v=load(),L=v[N]||[],k=g.dataset.k;v[N]=L.includes(k)?L.filter(z=>z!==k):L.concat(k);save(v);draw()}});
root.addEventListener("keydown",e=>{if(e.key==="Escape"){e.stopPropagation();close()}if((e.key==="Enter"||e.key===" ")&&e.target.classList.contains("gi")){e.preventDefault();e.target.click()}});
function close(){root.classList.add("hide");const f=opt.onClose;opt={};f&&f()}
CJ.guide={has:n=>!!CASES[n],done,open(n,o){if(!CASES[n])return false;mount();N=n;opt=o||{};draw();root.classList.remove("hide");const b=root.querySelector(".gx");b&&b.focus();return true},close,items:S,cases:CASES};
})();
