import assert from 'node:assert/strict';
import {chromium} from 'playwright-core';
import {chrome} from './chrome.mjs';
import {resolve} from 'node:path';
import {readFile} from 'node:fs/promises';
const browser=await chromium.launch({executablePath:chrome()});
try {
 const page=await browser.newPage({viewport:{width:390,height:844}});
 page.setDefaultTimeout(4000);
 const errors=[];
 page.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});
  await page.route('**/*',async route=>{
    const url=new URL(route.request().url());
    const file=url.pathname.slice(1)||'index.html';
    if(url.origin!=='https://local.test'||!/^[a-zA-Z0-9._-]+$/.test(file))return route.abort();
    const path=resolve('docs',file);
    if(!file.endsWith('.mp4'))return route.fulfill({path});
    const bytes=await readFile(path);
    const start=Number(route.request().headers().range?.match(/bytes=(\d+)/)?.[1]||0);
    return route.fulfill({status:206,contentType:'video/mp4',body:bytes.subarray(start),
      headers:{'content-range':`bytes ${start}-${bytes.length-1}/${bytes.length}`,'accept-ranges':'bytes'}});
  });
 const file=name=>'https://local.test/'+name+'.html';
 await page.goto(file('index'));
 const fits=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await fits();
 await page.screenshot({path:'out/homepage.png'});
 const links=await page.locator('.card a').evaluateAll(nodes=>nodes.map(n=>n.hash.slice(1)));
 assert.equal(links.length,7);
 for(const id of links){
  await page.goto(file('index')+'#'+id);
  await page.waitForSelector('video[src="'+id+'.mp4"]');
  const video=page.locator('video');
  const checks=await page.evaluate(id=>catalog[id].guide.checks,id);
  await page.waitForFunction(()=>document.querySelector('video')?.readyState>=1);
  for(const [i,q] of checks.entries()){
   await video.evaluate((v,t)=>v.currentTime=t+.1,q.at);
   await page.waitForSelector('.g-option');
   await fits();
   if(!i){
    await page.reload();
    await page.waitForSelector('.g-option');
    await video.evaluate(v=>v.currentTime=v.duration-1);
    await page.waitForFunction(t=>Math.abs(document.querySelector('video').currentTime-t)<.15,q.at);
    if(id==='diffusion')await page.screenshot({path:'out/dyecheck.png'});
    await page.getByText('Hint',{exact:true}).click();
    await page.getByText('Replay scene',{exact:true}).click();
    await page.waitForSelector('.g-go');
    await video.evaluate((v,t)=>v.currentTime=t+.05,q.at);
    await page.waitForSelector('.g-option');
   }
   if(i===1)await page.getByText('Show me how').click();
   else await page.locator('.g-option').nth(i?q.correct:(q.correct+1)%3).click();
   await page.locator('.g-go').click();
   await page.waitForFunction(()=>!document.querySelector('video').paused);
  }
  await video.evaluate(v=>v.currentTime=v.duration-.15);
  await page.getByText('Investigation complete').waitFor();
  console.log(id,'passed');
 }
 await page.goto(file('index')+'#notebook');
 await page.waitForSelector('.note');
 assert.equal(await page.locator('.note').count(),7);
 await fits();
 await page.goto(file('index')+'#workshop');
 await page.waitForSelector('.glass');
 await fits();
 await page.screenshot({path:'out/puzzle.png'});
 const click=async op=>page.locator('[data-do="'+op+'"]:enabled').last().click();
 for(const op of ['gate0','skip','next','pick2','dir0','gate0','skip','next','pick0','dir1','why1','gate1','skip','next','shut','next'])await click(op);
 for(const [i,n] of [6,4,2].entries())for(let j=0;j<n;j++)await click('token'+i+'1');
 await click('check');
 assert.equal(await page.evaluate(()=>learning.records.diffusion.puzzle.assisted),false);
 await page.goto(file('diffusion')+'#guided');
 await page.waitForSelector('.guided video');
 assert.equal(await page.locator('.g-stage').evaluate(el=>getComputedStyle(el).display),'grid');
 await fits();
 assert.deepEqual(errors,[]);
} finally {await browser.close()}
