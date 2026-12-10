// Writes the Hindi text still to translate in chunks: src/NN.json (array). Translations go in en/NN.json (same order).
const fs=require("fs"),path=require("path");const {ROOT,FILES,units}=require("./extract.js");const {htmlUnits}=require("./html.js");const {load}=require("./map.js");
const M=load(),seen=new Set(),todo=[];const add=t=>{if(!M.has(t)&&!seen.has(t)){seen.add(t);todo.push(t)}};
htmlUnits().forEach(add);
for(const f of FILES){const src=fs.readFileSync(path.join(ROOT,f),"utf8");units(src).forEach(u=>add(src.slice(u.s,u.e)))}
fs.mkdirSync(path.join(__dirname,"src"),{recursive:true});const ex=fs.readdirSync(path.join(__dirname,"src")).map(f=>+f.slice(0,2)).filter(n=>n>=0);let k=ex.length?Math.max(...ex)+1:0;
const SIZE=+process.argv[2]||9000;let cur=[],len=0;const flush=()=>{if(!cur.length)return;fs.writeFileSync(path.join(__dirname,"src",String(k++).padStart(2,"0")+".json"),JSON.stringify(cur,null,1));cur=[];len=0};
for(const t of todo){cur.push(t);len+=t.length;if(len>SIZE)flush()}flush();console.log("to translate:",todo.length,"strings; chunks up to",k-1);
