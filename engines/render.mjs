// Render a local, deterministic shot. No CDN or remote assets.
import {existsSync} from 'node:fs';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {chromium} from 'playwright-core';

const shot = process.argv[2];
const count = Number(process.argv[3] ?? 96);
if (!['bounce', 'svg', 'three', 'cake', 'chloroplast', 'remotion'].includes(shot) ||
    !Number.isSafeInteger(count) || count < 1 || count > 96) {
  throw Error('Usage: npm run preview -- bounce|svg|three|cake|chloroplast|remotion [frames 1-96]');
}
const chrome = [process.env.CHROME_PATH, '/usr/bin/chromium',
  '/usr/bin/google-chrome', chromium.executablePath()].find(p => p && existsSync(p));
if (!chrome) throw Error('Set CHROME_PATH to a Chromium executable.');
const dir = resolve('out',shot+'-'+count);
await mkdir(dir, {recursive:true});
if (shot === 'remotion') {
  const {bundle} = await import('@remotion/bundler');
  const {selectComposition, renderMedia} = await import('@remotion/renderer');
  const serveUrl = await bundle({entryPoint:resolve('engines/word.jsx')});
  const opts = {serveUrl, browserExecutable:chrome};
  const composition = await selectComposition({...opts, id:'Verb'});
  await renderMedia({...opts,composition,codec:'h264',concurrency:1,
    frameRange:[0,count-1],outputLocation:resolve(dir,'word.mp4')});
} else {
  const browser = await chromium.launch({executablePath:chrome,args:['--enable-unsafe-swiftshader']});
  try {
    const page = await browser.newPage({viewport:{width:960,height:480}});
    const assets = new Map([
      ['/shot', 'engines/'+shot+'.html'],
      ['/gsap.js','node_modules/gsap/dist/gsap.min.js'],
      ['/three.module.js','node_modules/three/build/three.module.js'],
      ['/three.core.js','node_modules/three/build/three.core.js'],
    ]);
    if(shot==='bounce'){
      const {build}=await import('esbuild');
      const output=resolve(dir,'bounce.js');
      await build({entryPoints:['engines/bounce.js'],bundle:true,format:'esm',outfile:output});
      assets.set('/bounce.js',output);
    }
    await page.route('**/*', async route=>{
      const url = new URL(route.request().url());
      if(url.origin!=='https://shot.test'||!assets.has(url.pathname))return route.abort();
      await route.fulfill({body:await readFile(assets.get(url.pathname)),
        contentType:url.pathname==='/shot'?'text/html':'text/javascript'});
    });
    page.on('pageerror', e=>console.error(e.message));
    await page.goto('https://shot.test/shot');
    await page.waitForFunction(()=>!!window.draw,null,{timeout:10000});
    for(let frame=0;frame<count;frame++){
      await page.evaluate(t=>{window.draw(t);},frame/24);
      const data = ['cake','chloroplast'].includes(shot) ? Buffer.from(await page.evaluate(() => document.querySelector('canvas').toDataURL().split(',')[1]),'base64') : await page.screenshot({omitBackground:true});
      await writeFile(resolve(dir,String(frame).padStart(4,'0')+'.png'),data);
    }
  } finally {await browser.close();}
}
console.log('Rendered',dir);
