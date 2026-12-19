// Render a named Three.js module locally, with dependency-aware cache.
import {build} from 'esbuild';
import {chromium} from 'playwright-core';
import {chrome} from './chrome.mjs';
import {readFile,writeFile,mkdir,rename} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
const [name,n,index]=process.argv.slice(2), count=Number(n);
if(!/^[a-z][a-z0-9_]+$/.test(name)||!Number.isInteger(count)||count<2||count>1440)throw Error('Use a module name and 2–1440 frames');
const model=name.startsWith('model_')?name.slice(6):null;
const entry=model?`import {model} from './engines/kit/model.js';import data from './out/sculta/${model}.glb';`:`import {build} from './engines/${name}.js';`;
const dir='out/' +name+'-'+count;
await mkdir(dir,{recursive:true});
const {outputFiles:[bundle]}=await build({stdin:{contents:`import * as T from 'three';${entry}
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(1920,1080);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(40,16/9,.05,300);
const draw=${model?'model(T,scene,camera,data,renderer)':'build(T,scene,camera,renderer)'};
window.frame=async(i,n)=>{
 (await draw)(i/24,i/(n-1));renderer.render(scene,camera);
 return renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1];
};`,resolveDir:process.cwd()},loader:{".glb":"binary"},bundle:true,write:false});
const hash=createHash('sha256').update(bundle.contents).update(await readFile(import.meta.filename||new URL(import.meta.url))).digest('hex');
const file=i=>dir+'/'+String(i).padStart(4,'0')+'.jpg';
const manifest=dir+'/version';
const same=existsSync(manifest)&&(await readFile(manifest,'utf8'))===hash;
let indices=index===undefined?Array.from({length:count},(_,i)=>i):[Number(index)];
if(indices.some(i=>!Number.isInteger(i)||i<0||i>=count))throw Error('Frame out of range');
if(same&&index===undefined)indices=indices.filter(i=>!existsSync(file(i)));
if(indices.length){
 // An interrupted source change must never leave the previous version marked valid.
 if(index===undefined&&!same)await writeFile(manifest,'incomplete');
 const browser=await chromium.launch({executablePath:chrome(),args:['--enable-unsafe-swiftshader']});
 try{
 const page=await browser.newPage();
 await page.route('**/*',route=>route.abort());
 page.on('pageerror',e=>console.error(e.message));
 await page.addScriptTag({content:bundle.text});
 for(const i of indices){
 const jpg=await page.evaluate(([i,n])=>window.frame(i,n),[i,count]);
 const target=index===undefined?file(i):dir+'/preview.jpg';
 await writeFile(target+'.tmp',Buffer.from(jpg,'base64'));await rename(target+'.tmp',target);
 }
 if(index===undefined)await writeFile(manifest,hash);
 }finally{await browser.close()}
}
console.log(name,indices.length,'frames rendered',index===undefined?dir:dir+'/preview.jpg');
