// Writes sw.js (offline support) from sw.template.js: the list of files to save at install, and a cache name that changes
// whenever any of them changes, so players get the new version and old copies are dropped.
// Usage: node tools/app/build-sw.js   (run it after every change, before publishing)
const fs=require("fs"),path=require("path"),crypto=require("crypto");const ROOT=path.resolve(__dirname,"../..");
const walk=d=>fs.readdirSync(path.join(ROOT,d),{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(d+"/"+e.name):[d+"/"+e.name]);
const files=["index.html","manifest.webmanifest",...walk("js"),...walk("assets")].filter(f=>!/\.(md|txt|svg)$/.test(f)).sort();
const h=crypto.createHash("sha1");for(const f of files.concat(walk("audio")))h.update(f).update(fs.readFileSync(path.join(ROOT,f)));
const out=fs.readFileSync(path.join(__dirname,"sw.template.js"),"utf8").replace("/*HASH*/",h.digest("hex").slice(0,10)).replace("/*FILES*/",JSON.stringify(["./"].concat(files)));
fs.writeFileSync(path.join(ROOT,"sw.js"),out);console.log("sw.js:",files.length,"files to save at install");
