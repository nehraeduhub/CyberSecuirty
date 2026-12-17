// Lists every string literal (or template literal) in the game's JS that contains Hindi (Devanagari) text.
// Output: { file: [rawSource, ...] } on stdout, or with --count a summary.
const fs=require("fs"),path=require("path"),acorn=require("acorn");
const ROOT=path.resolve(__dirname,"../..");
const FILES=["js/data.js","js/kit.js","js/phone.js","js/game.js",...Array.from({length:10},(_,i)=>`js/case${i+1}.js`),"js/lessons.js","js/reels.js","js/reel.js","js/guide.js"];
const DEV=/[ऀ-ॿ]/;
function walk(n,f){if(!n||typeof n.type!=="string")return;f(n);for(const k in n){const v=n[k];if(Array.isArray(v))v.forEach(c=>c&&typeof c.type==="string"&&walk(c,f));else if(v&&typeof v.type==="string"&&k!=="parent")walk(v,f)}}
function units(src){const ast=acorn.parse(src,{ecmaVersion:2022,ranges:true});const out=[];
 walk(ast,n=>{if(n.type==="Literal"&&typeof n.value==="string"&&DEV.test(src.slice(n.start,n.end)))out.push({s:n.start+1,e:n.end-1,q:src[n.start]});
  else if(n.type==="TemplateLiteral"){n.quasis.forEach(q=>{const raw=src.slice(q.start,q.end);if(DEV.test(raw))out.push({s:q.start,e:q.end,q:"`"})})}});
 return out.sort((a,b)=>a.s-b.s)}
module.exports={ROOT,FILES,units,DEV};
if(require.main===module){const all=new Set();let n=0;const by={};
 for(const f of FILES){const src=fs.readFileSync(path.join(ROOT,f),"utf8");const u=units(src);by[f]=u.length;u.forEach(x=>{all.add(src.slice(x.s,x.e));n++})}
 let ch=0;all.forEach(s=>ch+=s.length);console.error(by,"unique",all.size,"chars",ch);
 if(!process.argv.includes("--count"))console.log(JSON.stringify([...all],null,0))}
