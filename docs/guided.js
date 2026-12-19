// Shared by the static library and the portable player. Keep only local evidence.
const learning = (() => {
  const key = 'lesson-motion:progress:1';
  let records = {}, local = false;
  try {
    records = JSON.parse(localStorage.getItem(key) || '{}') || {};
    localStorage.setItem(key,JSON.stringify(records));
    local = true;
  } catch {}
  function save(id,patch) {
    records[id] = {...records[id], ...patch, updated:Date.now()};
    try {localStorage.setItem(key,JSON.stringify(records))} catch {local=false}
  }
  return {records,save, persistent:()=>local, reset(){
    for(const id of Object.keys(records)) delete records[id];
    try {localStorage.removeItem(key)} catch {}
  }};
})();
const safeText = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');

function guidedLesson(root,src,steps,spec,web) {
  const id=src.replace(/\.mp4$/,''), checks=spec.checks;
  const version=JSON.stringify(spec).split('').reduce((a,c)=>(a*31+c.charCodeAt(0))>>>0,0);
  const stored=learning.records[id];
  const state=stored?.version===version ? {...stored} : {version,index:0,time:0,phase:'watch',answers:[],puzzle:stored?.puzzle};
  const save=patch=>{Object.assign(state,patch);learning.save(id,state)};
  root.classList.add('guided');
  root.innerHTML=`<div class="g-strip"></div><div class="g-stage">
    <div class="g-screen"><div class="g-frame"><video playsinline controls preload="metadata"></video></div>
    <div class="g-dialogue" hidden></div></div><div class="g-panel"></div></div>
    <div class="g-tools"><button class="g-reset">Start over</button>
    <button class="g-film">Film &amp; practice sheets</button>
    <label><input type="checkbox"> Captions</label>
    <select aria-label="Playback speed"><option value=".75">0.75×</option><option value="1" selected>1×</option><option value="1.25">1.25×</option></select></div>`;
  const find=s=>root.querySelector(s), v=find('video'), panel=find('.g-panel');
  const current=()=>checks[state.index];
  const held=()=>['ask','feedback','done'].includes(state.phase);
  const button=(label,fn,kind='')=>{
    const b=document.createElement('button');b.textContent=label;b.className=kind;b.onclick=fn;panel.append(b);
  };
  function show(focus=true){
    const q=current(), ask=state.phase==='ask', finished=state.phase==='done';
    find('.g-strip').innerHTML=Array.from({length:checks.length+1},(_,i)=>
      '<i class="'+(i<state.index||finished?'complete':i===state.index?'now':'')+'"></i>').join('');
    if(held())v.pause();
    v.controls=!held();
    find('.g-frame').classList.toggle('g-unlimited',held()&&!!q&&steps.some(s=>s.stop!=null&&Math.abs(s.stop-q.at)<.2));
    panel.innerHTML='';
    if(finished){
      panel.innerHTML='<strong>Investigation complete</strong><h3>Can you explain it in your own words?</h3><p>'+safeText(spec.recall[0])+'</p><details><summary>Compare your explanation</summary>'+safeText(spec.recall[1])+'</details>';
      if(spec.activity==='glass')button('Try the stained-glass puzzle →',workshop,'g-go');
      if(web?.next)button('Next · '+web.next.title,()=>location.hash=web.next.id,'g-go');
      if(web)button('My notebook',()=>location.hash='notebook');
    }else if(ask){
      panel.innerHTML=`<strong>Check ${state.index+1} of ${checks.length}</strong><h3>${safeText(q.prompt)}</h3>`;
      q.choices.forEach(([label],i)=>button(label,()=>respond(i),'g-option'));
      if(state.hint)panel.insertAdjacentHTML('beforeend','<p>'+safeText(q.hint)+'</p>');
      else button('Hint',()=>{save({hint:true});show()},'g-link');
      button('Replay scene',replay,'g-link');
      button('Show me how',()=>respond(null),'g-link');
    }else if(state.phase==='feedback'){
      const answer=state.answers[state.index];
      const hit=answer.pick===q.correct;
      panel.innerHTML='<strong>'+(hit?'You spotted it':answer.pick===null?'Worked example':'Look again')+'</strong><h3>'+safeText(q.choices[q.correct][0])+'</h3><p>'+safeText(q.choices[answer.pick??q.correct][1])+'</p>';
      if(!hit&&answer.pick!==null)panel.insertAdjacentHTML('beforeend','<p>'+safeText(q.choices[q.correct][1])+'</p>');
      button('Continue →',()=>{
        save({index:state.index+1,phase:'watch',hint:false,time:after(q.at)});
        show(false);play(state.time);
      },'g-go');
      button('Replay scene',replay,'g-link');
    }else{
      panel.innerHTML='<strong>Part '+(state.index+1)+' of '+(checks.length+1)+'</strong><h3></h3>';
      button(v.paused?(state.time?'Resume':'Start lesson'):'Pause',()=>v.paused?play(state.time):v.pause(),'g-go');
      button('Replay scene',replay,'g-link');
    }
    updateTitle();
    if(focus){
      panel.tabIndex=-1;panel.focus({preventScroll:true});
      if(panel.getBoundingClientRect().bottom>innerHeight)panel.scrollIntoView({block:'nearest'});
    }
  }
  function respond(pick){
    const answers=state.answers.slice();
    answers[state.index]={pick,assisted:!!state.hint||pick===null,correct:pick===current().correct};
    save({answers,phase:'feedback'});show();
  }
  function after(t){
    const s=steps.find(s=>s.stop!=null&&Math.abs(s.stop-t)<1);
    return s?s.end+.01:t+.01;
  }
  function play(t){
    v.currentTime=t;
    v.play().catch(()=>{if(!held())show(false)});
  }
  function replay(){
    const t=state.time;
    const start=steps.find(s=>s.start<=t&&t<s.end)?.start||0;
    const floor=state.index?after(checks[state.index-1].at):0;
    save({phase:'watch',time:Math.max(floor,Math.min(start,t-10)),returnTo:held()?state.phase:state.returnTo});
    show(false);play(state.time);
  }
  function updateTitle(){
    const s=steps.find(s=>s.end>v.currentTime)||steps.at(-1);
    if(!held())find('h3').textContent=s.title;
    const phrase=s.phrases?.find(([a,b])=>a<=v.currentTime&&v.currentTime<b);
    const caption=find('.g-dialogue');
    caption.hidden=!find('input').checked||!phrase;
    caption.textContent=phrase?.[2]||'';
  }
  function sync(){
    if(!root.contains(v))return;
    const t=v.currentTime,q=current();
    if(held()){
      v.pause();
      if(q&&Math.abs(t-q.at)>.1)v.currentTime=q.at;
    }else if(q&&t>=q.at-.025){
      save({phase:state.returnTo||'ask',time:q.at,returnTo:null});
      v.pause();v.currentTime=q.at;show();
    }else if(!v.seeking){
      const step=steps.find(s=>s.stop!=null&&t>=s.stop&&t<s.end-.05);
      if(step&&(!q||q.at>step.end))v.currentTime=step.end;
      if(Math.abs(t-state.time)>1)save({time:t});
    }
    updateTitle();
  }
  function finish(){
    if(current())return sync();
    if(state.phase==='done')return;
    save({phase:'done',time:v.duration,returnTo:null,due:state.due||Date.now()+86400000});
    show();
  }
  function workshop(){
    v.pause();
    const slot=document.createElement('div');root.replaceChildren(slot);
    const back=document.createElement('button');back.textContent='← Back to lesson';
    back.onclick=()=>guidedLesson(root,src,steps,spec,web);
    root.prepend(back);
    glassWorkshop(slot,result=>save({puzzle:result}));
  }
  find('.g-reset').onclick=()=>{
    v.pause();save({index:0,time:0,phase:'watch',answers:[],hint:false,returnTo:null});
    v.currentTime=0;show();
  };
  find('.g-film').onclick=()=>{if(web)location.hash=id+'/film';else{location.hash='';location.reload()}};
  find('select').onchange=e=>v.playbackRate=+e.target.value;
  find('input').onchange=updateTitle;
  v.onloadedmetadata=()=>{v.currentTime=state.time;updateTitle()};
  v.onplay=()=>{if(held())v.pause();else find('.g-go').textContent='Pause'};
  v.onpause=()=>{if(root.contains(v)&&!held()){sync();if(!held())find('.g-go').textContent='Resume'}};
  // Watch the boundary on decoded frames too. timeupdate can trail the audio.
  function frame(){
    if(!root.contains(v)||v.paused)return;
    if(current()&&v.currentTime>=current().at-.025)sync();
    if(!v.paused)v.requestVideoFrameCallback(frame);
  }
  if(v.requestVideoFrameCallback)v.addEventListener('playing',()=>v.requestVideoFrameCallback(frame));
  v.ontimeupdate=v.onseeking=v.onseeked=sync;v.onended=finish;
  v.src=src;show(false);
}
