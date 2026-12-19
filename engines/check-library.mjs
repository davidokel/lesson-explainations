import {checkChallenge} from './check-challenge.mjs';
// Offline smoke test of the published dashboard at phone width.
import assert from 'node:assert/strict';
import {chromium} from 'playwright-core';
import {chrome} from './chrome.mjs';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
const browser=await chromium.launch({executablePath:chrome()});
try {
  const page=await browser.newPage({viewport:{width:390,height:844}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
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
  await page.goto('https://local.test/');
  const fits=()=>page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth);
  assert(await fits(),'Home overflows');
  const links=await page.locator('.card a').evaluateAll(nodes=>nodes.map(n=>n.hash));
  assert(links.includes('#clues'));
  await page.getByRole('button',{name:'History',exact:true}).click();
  assert.equal(await page.locator('.card').count(),1);
  await page.locator('.card a').click();
  for(const link of links){
    await page.evaluate(hash=>{location.hash=hash},link+'/film');
    const video=page.locator('video[src="'+link.slice(1)+'.mp4"]');
    await video.waitFor();
    await page.waitForFunction(()=>document.querySelector('video')?.readyState>=1);
    assert(await fits(),link+' overflows');
    assert(await checkChallenge(page,link.slice(1)));
    assert(await page.isChecked('#wait'));
    const question=await page.evaluate(key=>catalog[key].steps.find(s=>s.stop!=null),link.slice(1));
    await video.evaluate((v,t)=>{v.currentTime=t;v.muted=true;return v.play()},question.stop+.08);
    await page.waitForFunction(()=>document.querySelector('video').paused&&!document.querySelector('#think').hidden);
    assert((await page.innerText('#prompt')).includes(question.prompt));
    for(const hint of [question.hint,question.followup]){
      await page.click('#hint');
      assert.equal(await page.innerText('#clue'),hint);
    }
    await page.click('#answer');
    await page.waitForFunction(end=>document.querySelector('video').currentTime>=end,question.end);
    await page.locator('.challenge .revisit').click();
    await page.waitForFunction(()=>!document.querySelector('video').paused);
    await video.evaluate(v=>v.pause());
    if(link==='#clues'){
      await video.evaluate(v=>{v.currentTime=113;v.muted=true;return v.play()});
      await page.waitForFunction(()=>document.querySelector('video').currentTime>113.1);
      await video.evaluate(v=>v.pause());
      assert(await page.locator('#practice').count());
      assert(await page.locator('a[href="clues.zip"]').count());
    }
  }
  assert.deepEqual(errors,[]);
  console.log(links.length,'lessons, History filter and seeking passed at 390px');
}finally{await browser.close()}
