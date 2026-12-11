/* Cyber Jaal offline support. Pages and scripts: network first, so an update shows at once, with the saved copy when offline.
   Voice packs, 3D models, textures, fonts and icons: from the saved copy first (their names change when their content does).
   Everything but the voice packs is saved at install (about 7 MB); a voice pack is saved the first time it plays. */
const CACHE="cj-/*HASH*/";
/* everything the game needs except the voice packs (made by tools/app/build-sw.js) */
const CORE=/*FILES*/;
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>Promise.all(CORE.map(u=>c.add(u).catch(()=>{})))).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const keep=(req,res)=>{if(res&&res.ok&&res.status===200){const c=res.clone();caches.open(CACHE).then(x=>x.put(req,c))}return res};
self.addEventListener("fetch",e=>{const r=e.request,u=new URL(r.url);if(r.method!=="GET"||u.origin!==location.origin||r.headers.has("range"))return;
 if(/\/(audio|assets)\//.test(u.pathname)){e.respondWith(caches.match(r).then(h=>h||fetch(r).then(res=>keep(r,res))));return}
 e.respondWith(fetch(r).then(res=>keep(r,res)).catch(()=>caches.match(r,{ignoreSearch:true}).then(h=>h||caches.match("index.html"))))});
