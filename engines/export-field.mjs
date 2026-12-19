// Capture exactly the same model and clock as the interactive lesson.
import {chromium} from 'playwright-core';
import {chrome} from './chrome.mjs';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {readFileSync,writeFileSync} from 'node:fs';
const browser=await chromium.launch({executablePath:chrome(),args:['--disable-gpu']});
try {
 const root=process.argv.includes('--private')?'out/field/':'docs/';
 for (const name of process.argv.slice(2).filter(arg=>arg!=='--private')){
  if(!/^[a-z][a-z0-9_-]*$/.test(name))throw Error('Invalid lesson ID');
  const page=await browser.newPage();
  const timeline=JSON.parse(readFileSync(root+name+'.clock.json'));
  await page.evaluate(()=>{window.scenes={}});
  await page.addScriptTag({path:root+name+'.js'});
  await page.evaluate(({name,timeline})=>{
    const surface=document.createElement('canvas');
    surface.width=1200;surface.height=720;
    const c=surface.getContext('2d',{alpha:false,willReadFrequently:true});
    window.draw=(i,t,poster=false)=>{
      c.poster=poster;
      c.save();scenes[name](c,i,t);c.restore();
      return surface.toDataURL('image/jpeg',.93).split(',')[1];
    };
    window.frame=s=>{
      const i=timeline.findIndex(f=>s<f.end),f=timeline[i];
      return draw(i,(s-f.start)/(f.end-f.start));
    };
  },{name,timeline});
  for(const [i,f] of timeline.entries()){
    const sample=await page.evaluate(i=>draw(i,.85),i);
    writeFileSync('out/'+name+i+'.jpg',Buffer.from(sample,'base64'));
  }
  const poster={earthquake:[0,.31],volcanism:[1,.82],selection:[0,.52]}[name]||[0,.8];
  writeFileSync(root+name+'.jpg',Buffer.from(await page.evaluate(p=>draw(...p,true),poster),'base64'));
  if(process.env.SAMPLE){await page.close();continue}
  const fps=24;
  const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','-','-i',root+name+'.m4a','-i',root+name+'.vtt','-map','0:v','-map','1:a','-map','2:s','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=eng','-movflags','+faststart',root+name+'.mp4'],{stdio:['pipe','inherit','inherit']});
  const done=once(ff,'exit');
  const count=Math.round(timeline.at(-1).end*fps);
  for(let k=0;k<count;k+=6){
    const frames=await page.evaluate(([k,n,fps])=>Array.from({length:n},(_,i)=>frame((k+i)/fps)),[k,Math.min(count-k,6),fps]);
    for(const f of frames)if(!ff.stdin.write(Buffer.from(f,'base64')))await once(ff.stdin,'drain');
    if(k%480===0)console.log(name,k,count);
  }
  ff.stdin.end();if((await done)[0])throw Error('Film encoder failed');
  await page.close();
 }
} finally{await browser.close()}
