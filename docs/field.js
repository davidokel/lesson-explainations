// One clock drives narration, illustration, replay and the learner's inspection tool.
function fieldLesson(root,id,offline=false){
 const spec=fieldData[id], steps=spec.steps;
 const key='field-'+id;
 const saved=learning.records[key];
 const state=saved?.revision===spec.revision?{...saved}:{revision:spec.revision,at:0,phase:'watch',time:0,answers:[]};
 const save=patch=>{Object.assign(state,patch);learning.save(key,state)};
 const next=fieldData[spec.next], prev=fieldData[spec.previous];
 document.title=spec.title+' · Lesson Motion';
 root.innerHTML=`<div class="field">
 <div class="f-nav">${offline?'Lesson Motion':'<a href="#home">← All lessons</a><a href="#notebook">My notebook →</a>'}</div>
 <div class="f-label">${spec.subject} &nbsp; / &nbsp; ${spec.unit}</div>
 <h1>${spec.title}</h1>
 <div class="f-layout">
 <div class="f-view"><div class="f-stage"><canvas width="1200" height="720" role="img"></canvas><button class="f-play" aria-label="Play scene">▶</button></div>
 <div class="f-caption" hidden></div>
 <div class="f-deck">
 <div class="f-head"><button class="f-toggle"></button><button class="f-rewind">↺ Replay</button><button class="f-cc" aria-pressed="false">CC</button><select aria-label="Voice speed"><option value=".8">0.8×</option><option value="1" selected>1×</option><option value="1.2">1.2×</option></select></div>
 <label><span class="f-control"></span><input class="f-scrub" type="range" min="0" max="1000" value="0"></label></div></div>
 <div class="f-side"><div class="f-track"></div><div class="f-content" tabindex="-1"></div></div></div>
 <div class="f-foot">${offline?'':`<a href="${id}.mp4" download>↓ MP4</a><a href="${id}.zip" download>↓ Offline lesson</a>`}
 <button class="f-reset">Start over</button>${prev&&!offline?`<a href="#${spec.previous}">Recap · ${prev.title}</a>`:''}</div>
 <details class="f-notes"><summary>Transcript and teaching notes</summary><p>${spec.outcome} · ${spec.stage}</p>
 ${steps.map(s=>`<h3>${s.title}</h3><p>${s.phrases.map(p=>safeText(p[2])).join(' ')}</p>`).join('')}
 <p>${spec.note}</p><a href="${spec.source}">Curriculum reference ↗</a></details>
 <audio preload="metadata" src="${id}.m4a"></audio></div>`;
 const el=selector=>root.querySelector(selector), stage=el('canvas'), ctx=stage.getContext('2d'), audio=el('audio'), scrub=el('.f-scrub'), panel=el('.f-content');
 const step=()=>steps[state.at], question=()=>spec.checks.find(q=>q.after===state.at);
 let frame=0, captions=false, exploring=false, running=false, replay=false, generation=0;
 function draw(t){
   t=Math.max(0,Math.min(1,t));
   scrub.value=Math.round(t*1000);
   scrub.setAttribute('aria-valuetext',Math.round(t*100)+'% through '+step().title);
   ctx.save();scenes[id](ctx,state.at,t);ctx.restore();
   const s=step(),now=s.start+t*(s.end-s.start);
   const text=s.phrases.find(p=>p[0]<=now&&p[1]>=now)?.[2]||'';
   const caption=el('.f-caption');
   if(caption.textContent!==text)caption.textContent=text;
   caption.hidden=!captions;
 }
 function controls(){
   el('.f-play').hidden=running||exploring||state.time>0||state.phase!=='watch';
   el('.f-toggle').textContent=running?'Pause':state.phase==='watch'?'Play':'Listen again';
   el('.f-control').textContent=(state.phase==='ask'?'Explore the evidence':spec.controls[state.at])+' · drag to explore';
   el('.f-rewind').hidden=state.phase!=='watch';
 }
 function stop(){
   generation++;cancelAnimationFrame(frame);running=false;audio.pause();controls();
 }
 function end(){
   stop();draw(1);
   if(replay){replay=false;return}
   if(question()){save({phase:'ask',time:1});present(true)}
   else if(state.at===steps.length-1){
     save({phase:'done',time:1,due:state.due||Date.now()+86400000});present(true)
   } else advance();
 }
 function tick(){
   if(!root.contains(stage)||!running)return;
   const s=step(), t=(audio.currentTime-s.start)/(s.end-s.start);
   if(t>=.998||audio.ended){end();return}
   if(!replay&&Math.abs(state.time-t)>.05)save({time:Math.max(0,t)});
   draw(t);frame=requestAnimationFrame(tick)
 }
 function play(from=state.time){
   stop();exploring=false;replay=state.phase!=='watch';
   const session=generation;
   audio.currentTime=step().start+(step().end-step().start)*(from>=.995?0:from);
   running=true;controls();
   audio.play().then(()=>{if(session===generation)tick()}).catch(()=>{if(session===generation)stop()});
 }
 function toggle(){
   if(running){if(!replay)save({time:scrub.value/1000});exploring=true;stop();return}
   play(state.phase==='watch'?state.time:0)
 }
 function advance(){
   stop();save({at:state.at+1,phase:'watch',time:0,hint:false,retry:null});
   present();
   if(el('.f-view').getBoundingClientRect().top<0)el('.f-view').scrollIntoView({block:'start'});
   play(0)
 }
 function add(text,action,cls=''){
   const b=document.createElement('button');b.textContent=text;b.className=cls;b.onclick=action;panel.append(b)
 }
 function choose(pick){
   stop();
   const q=question(), answers=state.answers.slice();
   answers[spec.checks.indexOf(q)]={pick,correct:pick===q.correct,assisted:state.hint||pick===null};
   save({phase:'explain',answers});present(true);
   if(pick!==q.correct)demonstrate()
 }
 // Revisit the causal change silently, leaving the feedback and slider available.
 function demonstrate(){
   stop();
   if(matchMedia('(prefers-reduced-motion: reduce)').matches){draw(.5);return}
   const start=performance.now();
   function run(now){
     if(!root.contains(stage))return;
     const t=Math.min(1,(now-start)/4800);draw(t);
     if(t<1)frame=requestAnimationFrame(run)
   }
   frame=requestAnimationFrame(run)
 }
 function present(focus=false){
   const q=question(), n=state.at, done=state.phase==='done';
   el('.f-track').innerHTML=steps.map((_,i)=>'<i class="'+(i<n||done?'past':i===n?'here':'')+'"></i>').join('');
   stage.setAttribute('aria-label',step().title+'. '+step().phrases.map(x=>x[2]).join(' '));
   controls();draw(state.time);
   panel.innerHTML=`<small>Scene ${n+1} of ${steps.length}</small>`;
   if(state.phase==='watch'){
     panel.innerHTML+=`<h2>${step().title}</h2><p>${n?spec.look[n]:spec.hook}</p><p class="f-tip">Slide across the picture to explore. Press Play to listen.</p>`;
   }else if(state.phase==='ask'){
     panel.innerHTML+=`<h2>${q.prompt}</h2>`;
     q.choices.forEach(([a],i)=>add(a,()=>choose(i),'f-choice'));
     if(state.hint)panel.insertAdjacentHTML('beforeend','<p>'+q.hint+'</p>');
     else add('Hint',()=>{save({hint:true});present(true)},'f-link');
     add('Show me how',()=>choose(null),'f-link')
   }else if(state.phase==='explain'){
     const a=state.answers[spec.checks.indexOf(q)];
     panel.innerHTML+=`<h2>${a.correct?'That’s it':'Look again'}</h2><p>${q.choices[a.pick??q.correct][1]}</p>`;
     if(a.correct)add('Continue →',advance,'f-primary');
     else{
       if(a.pick!==null)panel.insertAdjacentHTML('beforeend','<p>'+q.choices[q.correct][1]+'</p>');
       panel.insertAdjacentHTML('beforeend','<h3>'+q.retry[0]+'</h3>');
       if(state.retry==null){
         for(let i=0;i<2;i++)add(q.retry[i+1],()=>{save({retry:i});present(true)},'f-choice');
       }else{
         panel.insertAdjacentHTML('beforeend','<p>'+(state.retry===q.retry[3]?'Yes. ':'Remember · ')+q.retry[q.retry[3]+1]+'</p>');
         add('Continue →',advance,'f-primary')
       }
     }
   }else if(done){
     panel.innerHTML+='<h2>Try a new case</h2><p>'+spec.recall[0]+'</p><details><summary>Compare your reasoning</summary><p>'+spec.recall[1]+'</p></details>';
     if(spec.lab)add('Try the moth experiment →',lab,'f-primary');
     if(next&&!offline)add('Next · '+next.title+' →',()=>location.hash=spec.next,'f-primary');
     if(!offline)add('My notebook',()=>location.hash='notebook','f-link')
   }
   if(focus){panel.focus({preventScroll:true});panel.scrollIntoView({block:'nearest'})}
 }
 function lab(){
   stop();el('.f-layout').hidden=true;el('.f-foot').hidden=true;
   const box=document.createElement('div');box.className='field-experiment';
   el('.f-layout').after(box);
   const back=document.createElement('button');back.textContent='← Back to the lesson';back.className='f-link';
   back.onclick=()=>{box.remove();el('.f-layout').hidden=false;el('.f-foot').hidden=false};
   mothLab(box,result=>{
     save({puzzle:result});
     box.querySelector('.ml-go').textContent='✓ Field study complete';
     if(!offline)box.insertAdjacentHTML('beforeend','<p><a href="#notebook">View notebook →</a></p>');
   });box.prepend(back);box.scrollIntoView({block:'start'})
 }
 el('.f-rewind').onclick=()=>play(0);
 el('.f-toggle').onclick=el('.f-play').onclick=toggle;
 if(spec.lab){
   const launch=document.createElement('button');launch.textContent='Moth experiment ↗';
   launch.className='f-link';launch.onclick=lab;el('.f-foot').append(launch)
 }
 el('.f-cc').onclick=e=>{captions=!captions;e.target.setAttribute('aria-pressed',captions);draw(scrub.value/1000)};
 el('select').onchange=e=>audio.playbackRate=+e.target.value;
 scrub.oninput=()=>{
   exploring=true;stop();const t=scrub.value/1000;draw(t);
   if(state.phase==='watch')state.time=t;
 };
 scrub.onchange=()=>save({});
 // Leave vertical scrolling to the browser. A horizontal drag controls the same
 // model as the keyboard-accessible slider, without dismissing a question.
 let pointer=null;
 stage.onpointerdown=e=>{
   if(!e.isPrimary)return;
   pointer={id:e.pointerId,x:e.clientX,y:e.clientY};
   stage.setPointerCapture(e.pointerId);
 };
 stage.onpointermove=e=>{
   if(!pointer||pointer.id!==e.pointerId||Math.abs(e.clientX-pointer.x)<5)return;
   const box=stage.getBoundingClientRect();
   scrub.value=1000*(e.clientX-box.left)/box.width;
   scrub.oninput()
 };
 stage.onpointerup=stage.onpointercancel=()=>{pointer=null;save({})};
 el('.f-reset').onclick=()=>{stop();exploring=false;save({phase:'watch',at:0,time:0,hint:false,answers:[],retry:null});present()};
 audio.ontimeupdate=()=>{if(running&&!audio.seeking&&audio.currentTime>=step().end-.01)end()};
 audio.onerror=()=>{stop();panel.insertAdjacentHTML('beforeend','<p role="alert">Audio unavailable. Check that the sound file is beside this lesson, or use the transcript below.</p>')};
 audio.onended=()=>{if(running)end()};
 audio.onpause=()=>{if(running&&!audio.ended&&audio.paused)stop()};
 present();
 if(spec.lab&&location.hash==='#moths')lab()
}
