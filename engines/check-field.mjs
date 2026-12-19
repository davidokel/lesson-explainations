import assert from 'node:assert/strict';
import {chromium} from 'playwright-core';
import {chrome} from './chrome.mjs';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {execFileSync} from 'node:child_process';
const browser=await chromium.launch({executablePath:chrome()});
try{
 const p=await browser.newPage({viewport:{width:390,height:844}});
 const errors=[];
 p.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});
 p.setDefaultTimeout(9000);
 await p.route('**/*',async route=>{
   const url=new URL(route.request().url()),name=url.pathname.slice(1)||'index.html';
   if(url.origin!=='https://local.test'||!/^[a-zA-Z0-9._-]+$/.test(name))return route.abort();
   if(name.startsWith('offline-')){
     const slug=name.slice(8);
     return route.fulfill({contentType:'text/html',body:execFileSync('unzip',['-p','docs/'+slug+'.zip',slug+'.html'])})
   }
   if(name.endsWith('.m4a')){
     const data=await readFile(resolve('docs',name)),start=Number(route.request().headers().range?.match(/bytes=(\d+)/)?.[1]||0);
     return route.fulfill({status:206,contentType:'audio/mp4',body:data.subarray(start),headers:{'content-range':`bytes ${start}-${data.length-1}/${data.length}`,'accept-ranges':'bytes'}})
   }
   return route.fulfill({path:resolve('docs',name)})
 });
 const fits=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 const shot=async name=>{await fits();await p.screenshot({path:'out/'+name+'.png'})};
 await p.goto('https://local.test/');
 await shot('portal');
 const ids=await p.evaluate(()=>Object.keys(fieldData));
 for(const id of ids){
   await p.goto('https://local.test/#'+id);
   await p.waitForSelector('audio[src="'+id+'.m4a"]',{state:'attached'});
   await p.click('.f-play');
   await p.waitForFunction(()=>document.querySelector('audio').currentTime>.2);
   await p.click('.f-cc');
   await shot(id+'start');
   const spec=await p.evaluate(id=>fieldData[id],id);
   for(const [i,s] of spec.steps.entries()){
     await p.waitForFunction(i=>document.querySelector('.f-content small')?.textContent.startsWith('Scene '+(i+1)+' '),i);
     await p.waitForFunction(()=>!document.querySelector('audio').paused);
     await p.evaluate(t=>document.querySelector('audio').currentTime=t-.18,s.end);
     const q=spec.checks.find(q=>q.after===i);
     if(!q)continue;
     await p.waitForSelector('.f-choice');
     if(q===spec.checks[0]){
       await p.reload();await p.waitForSelector('.f-choice');
       await p.locator('.f-scrub').fill('520');
       await shot(id+'ask');
       await p.getByText('Hint',{exact:true}).click();
       await p.locator('.f-choice').nth((q.correct+1)%q.choices.length).click();
       await p.waitForSelector('.f-content h3');
       await p.locator('.f-choice').nth(q.retry[3]).click();
     }else if(q===spec.checks[1]){
       await p.getByText('Show me how').click();
       await p.locator('.f-choice').first().click();
     }else await p.locator('.f-choice').nth(q.correct).click();
     await fits();await p.click('.f-primary');
   }
   await p.getByText('Try a new case').waitFor();
   await fits();
   if(id==='selection'){
     await p.click('.f-primary');await p.waitForSelector('.mothlab');await shot('experiment');
     for(const dark of [true,false]){
       await p.locator('.ml-choices button').nth(+dark).click();
       if(dark)await p.getByText('Use scores').click();
       for(const i of (dark?[0,3,5]:[0,1,3]))await p.locator('.ml-count button').nth(i).click();
       await p.click('.ml-go');
     }
     await p.click('.ml-go');
     await p.locator('.ml-choices button').nth(0).click();
     await p.locator('.ml-choices button').nth(1).click();
     await p.click('.ml-go');
     assert(await p.evaluate(()=>learning.records['field-selection'].puzzle.assisted));
   }
   if(id==='earthquake'){
     await p.click('.f-primary');await p.waitForURL('**/#volcanism');
   }
   console.log(id,'complete')
 }
 await p.goto('https://local.test/#notebook');
 await p.waitForSelector('.note');assert.equal(await p.locator('.note').count(),3);
 await shot('fieldbook');
 for(const id of ids){
   await p.goto('https://local.test/offline-'+id);
   await p.click('.f-reset');await p.click('.f-play');
   await p.waitForFunction(()=>document.querySelector('audio').currentTime>.1);
   await fits();
 }
 assert.deepEqual(errors,[]);
 console.log('Offline, notebook, refresh and controls passed');
}finally{await browser.close()}
