// Loads every translated chunk into one Map: Hindi source text -> English text.
const fs=require("fs"),path=require("path");
function load(){const M=new Map(),d=path.join(__dirname,"src"),e=path.join(__dirname,"en");if(!fs.existsSync(d))return M;
 for(const f of fs.readdirSync(d).sort()){const ef=path.join(e,f);if(!fs.existsSync(ef))continue;const a=JSON.parse(fs.readFileSync(path.join(d,f),"utf8")),b=JSON.parse(fs.readFileSync(ef,"utf8"));
  if(a.length!==b.length)throw new Error(f+": "+a.length+" Hindi vs "+b.length+" English");a.forEach((t,i)=>M.set(t,b[i]))}return M}
module.exports={load};
