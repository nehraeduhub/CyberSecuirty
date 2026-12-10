// Text in index.html that is shown to the player: text nodes and a few attributes, in <body> only.
const fs=require("fs"),path=require("path");const {ROOT,DEV}=require("./extract.js");
function htmlUnits(){const s=fs.readFileSync(path.join(ROOT,"index.html"),"utf8");const body=s.slice(s.indexOf("<body"),s.indexOf("<script"));const out=new Set();
 for(const m of body.matchAll(/>([^<>]+)</g)){const t=m[1].replace(/\s+/g," ").trim();if(DEV.test(t))out.add(t)}
 for(const m of body.matchAll(/(?:aria-label|title|placeholder)="([^"]+)"/g))if(DEV.test(m[1]))out.add(m[1].trim());
 return [...out]}
module.exports={htmlUnits};
