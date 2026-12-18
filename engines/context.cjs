// Optional offline input-size comparison. This cannot measure billed usage.
const fs=require('node:fs');
const enc=require('js-tiktoken').getEncoding('o200k_base');
let total=0;
for(const path of process.argv.slice(2)){
 const n=enc.encode(fs.readFileSync(path,'utf8'),[],[]).length;
 total+=n;console.log(n,path);
}
console.log(total,'o200k_base content tokens');
