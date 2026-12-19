import {checkChallenge} from './check-challenge.mjs';
// Smoke-test an exported, trusted offline player locally, without a listening server.
import {chromium} from 'playwright-core';
import {chrome} from './chrome.mjs';
import {readFile} from 'node:fs/promises';
import {basename,resolve} from 'node:path';
import assert from 'node:assert/strict';
const movie=resolve(process.argv[2]);
assert(movie.endsWith('.mp4'));
const browser=await chromium.launch({executablePath:chrome()});
try{
 const page=await browser.newPage({viewport:{width:390,height:844}});
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.setDefaultTimeout(10000);
 const bytes=await readFile(movie);
 const html=await readFile(movie.slice(0,-4)+'.html','utf8');
 await page.route('**/*',async route=>{
   const url=route.request().url();
   if(url==='https://local.test/')return route.fulfill({body:html,contentType:'text/html'});
   if(url!=='https://local.test/'+basename(movie))return route.abort();
   const range=route.request().headers().range;
   if(!range)return route.fulfill({body:bytes,contentType:'video/mp4'});
   const start=Number(range.match(/bytes=(\d+)/)[1]);
   await route.fulfill({status:206,contentType:'video/mp4',body:bytes.subarray(start),
      headers:{'content-range':`bytes ${start}-${bytes.length-1}/${bytes.length}`,'accept-ranges':'bytes'}});
 });
 await page.goto('https://local.test/');
 await page.waitForFunction(()=>document.querySelector('video').readyState>=1);
 assert(await page.evaluate(()=>document.body.scrollWidth<=innerWidth));
 await page.check('#auto');
 const questions=await page.evaluate(()=>steps.filter(s=>s.stop!==null));
 for(const q of questions){
    await page.evaluate(t=>{movie.currentTime=t;return movie.play()},q.stop+.08);
    await page.waitForFunction(()=>movie.paused&&!el('hint').hidden);
    if(q.prompt)assert.equal(await page.innerText('#prompt'),q.prompt);
    await page.click('#hint');
    assert.equal(await page.innerText('#clue'),q.hint);
    if(q.followup){
      await page.click('#hint');
      assert.equal(await page.innerText('#clue'),q.followup);
    }
    await page.click('#answer');
    await page.waitForFunction(t=>!movie.paused&&movie.currentTime>=t,q.end);
 }
 await checkChallenge(page,basename(movie));
 for(const btn of await page.locator('[data-revisit]').all()){
    await btn.evaluate(b=>{const d=b.closest('details');if(d)d.open=true});
    await btn.click();
    await page.waitForFunction(i=>Math.abs(movie.currentTime-steps[i].start)<1,Number(await btn.getAttribute('data-revisit')));
 }
 if(await page.locator('.challenge').count()){
    const replay=page.locator('.challenge .revisit');
    const index=Number(await replay.getAttribute('data-revisit'));
    await replay.click();
    await page.waitForFunction(i=>!movie.paused&&!movie.seeking&&Math.abs(movie.currentTime-steps[i].start)<1,index);
    await page.evaluate(i=>movie.currentTime=steps[i].end-.3,index);
    await page.waitForFunction(()=>movie.paused&&document.activeElement.classList.contains('revisit'));
 }
 assert.deepEqual(errors,[]);
 console.log(basename(movie),questions.length,'questions and replay links passed at 390px');
}finally{await browser.close()}
