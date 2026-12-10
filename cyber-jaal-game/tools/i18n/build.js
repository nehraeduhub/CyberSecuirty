// Makes the English game: js/en/*.js with every Hindi string replaced by its translation, and js/en/html.js,
// which swaps the Hindi text of index.html for English when the English language is chosen.
// Usage: node build.js   (after a change to any Hindi text: node chunks.js, translate the new chunk in en/, then this)
const fs=require("fs"),path=require("path");const {ROOT,FILES,units,DEV}=require("./extract.js");const {htmlUnits}=require("./html.js");const {load}=require("./map.js");
const M=load(),miss=new Set(),OUT=path.join(ROOT,"js/en");fs.mkdirSync(OUT,{recursive:true});
/* checks that a translation keeps what code depends on: ${…} parts, HTML tags, numbers */
const sig=s=>[(s.match(/\$\{/g)||[]).length,(s.match(/<[a-z][^>]*>/gi)||[]).map(t=>t.match(/^<\w+/)[0]).sort().join()];
const bad=[];
const tr=(t,q)=>{const e=M.get(t);if(e==null){miss.add(t);return t}const a=sig(t),b=sig(e);if(a[0]!==b[0]||a[1]!==b[1])bad.push([t,e]);
 /* the English text must not end the string early */
 return q==="`"?e.replace(/\\?`/g,"\\`"):e.replace(new RegExp("(^|[^\\\\])"+q,"g"),"$1\\"+q).replace(new RegExp("(^|[^\\\\])"+q,"g"),"$1\\"+q)};
for(const f of FILES){let src=fs.readFileSync(path.join(ROOT,f),"utf8");const u=units(src);for(let i=u.length-1;i>=0;i--){const x=u[i];src=src.slice(0,x.s)+tr(src.slice(x.s,x.e),x.q)+src.slice(x.e)}
 fs.writeFileSync(path.join(OUT,path.basename(f)),src)}
const H={};htmlUnits().forEach(t=>{const e=M.get(t);if(e==null)miss.add(t);else H[t]=e});
fs.writeFileSync(path.join(OUT,"html.js"),"/* English text for index.html (made by tools/i18n/build.js) */\n(function(){const H="+JSON.stringify(H)+";\n"+
`const tr=s=>{const k=s.replace(/\\s+/g," ").trim();return H[k]!=null?s.replace(k.length===s.length?s:s.trim(),H[k]):s};
const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);const ns=[];while(w.nextNode())ns.push(w.currentNode);
ns.forEach(n=>{const k=n.nodeValue.replace(/\\s+/g," ").trim();if(H[k]!=null)n.nodeValue=n.nodeValue.replace(/\\S[\\s\\S]*\\S|\\S/,H[k])});
document.querySelectorAll("[aria-label],[title],[placeholder]").forEach(e=>["aria-label","title","placeholder"].forEach(a=>{const v=e.getAttribute(a);if(v&&H[v.trim()]!=null)e.setAttribute(a,H[v.trim()])}))})();\n`);
console.log("js/en: done.",miss.size?miss.size+" strings not translated yet (left in Hindi)":"all strings translated.");
if(bad.length){console.log("translations that change ${} or HTML tags:");bad.slice(0,20).forEach(b=>console.log(" ",JSON.stringify(b)))}
if(miss.size&&process.argv.includes("-v"))[...miss].slice(0,30).forEach(t=>console.log("  missing:",t));
