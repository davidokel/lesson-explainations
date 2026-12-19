const main=document.querySelector('main'),search=document.querySelector('input[type=search]'),savedBtn=document.querySelector('.navsave');
const icons={
History:'M3 9L12 3L21 9ZM5 10V18M12 10V18M19 10V18M3 21H21',
bookmark:'M6 21V5Q6 3 8 3H16Q18 3 18 5V21L12 17Z',
Science:'M9 3H15M10 3V10L4 19Q3 21 6 21H18Q21 21 20 19L14 10V3M8 14H16',
Maths:'M3 7H11M7 3V11M15 7H22M4 15L10 21M4 21L10 15M15 16H22M15 20H22',
Geography:'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12M2 12H22M12 2C6 6 6 18 12 22C18 18 18 6 12 2',
'All subjects':'M3 3H10V10H3ZM14 3H21V10H14ZM3 14H10V21H3ZM14 14H21V21H14Z',
play:'M6 3L21 12L6 21Z',down:'M12 3V16M6 10L12 16L18 10M3 16V21H21V16',back:'M21 12H3M10 5L3 12L10 19'
};
const icon=(name,size=20,fill=false)=>`<svg width="${size}" height="${size}" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="${fill?'currentColor':'none'}" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${icons[name]}"/></svg>`;
const subjects={Science:'#b7efda',History:'#ffdc9d',Geography:'#bcdefa',Maths:'#ffcbd4'};
const library=[
 ['lesson','Science','The particle theory','Second year','Explore solids, liquids and gases with a cold can and a syringe.'],
 ['diffusion','Science','Diffusion','Second year','Follow a drop of dye as it spreads through still water.'],
 ['sunlight','Science','Photosynthesis','First year','Find out how a tomato plant uses light to make sugar.'],
 ['heart','Science','How the heart pumps blood','Fifth class','Trace a drop of blood from the heart to the lungs, body and back.'],
 ['ridge','Geography','Volcanoes','Second year','Why does Iceland still have eruptions while Ireland has ancient lava flows?',[['volcanoes','Original lesson · 3:14']]],
 ['clues','History','Why is the door so high?','Fourth class','Inside an Irish round tower: monks, treasures, raiders and the bell.'],
 ['fractions','Maths','Equivalent fractions','Fourth class','Discover why two quarters equal one half with a birthday cake.']
].map(([id,subject,title,year,desc,old=[]])=>{
 const duration=catalog[id]?.duration||280;
 const time=Math.floor(duration/60)+':'+String(duration%60).padStart(2,'0');
 return {id,subject,title,year,desc,time,old}
});
let filter='All subjects',onlySaved=false,bookmarks=new Set(),scrollYBefore=0;
try{bookmarks=new Set(JSON.parse(localStorage.getItem('lesson-favourites')||'[]'))}catch{}
const plane=`<svg class="flight" viewBox="0 0 260 105" fill="none" aria-hidden="true"><path d="M5 74C60 98 120 48 95 35C69 21 64 116 176 47" stroke="#79738c" stroke-width="2.3" stroke-dasharray="5 7" stroke-linecap="round"/><path d="M169 30L248 8L208 71L194 47Z" fill="#b5a5fc" stroke="#252644" stroke-width="3" stroke-linejoin="round"/><path d="M194 47L190 63L202 56M169 30L248 8L194 47Z" fill="#fff" stroke="#252644" stroke-width="3" stroke-linejoin="round"/><path d="M190 63L187 41L248 8L194 47Z" fill="#8067f6" stroke="#252644" stroke-width="2.5" stroke-linejoin="round"/><path d="M154 52L141 62M156 37L138 39M151 24L142 20" stroke="#ff9b41" stroke-width="4" stroke-linecap="round"/>${glint(54,36,.9,gold)}${glint(231,82,.9,'#67cea7')}</svg>`;
const home=()=>{if(location.hash!=='#home')location.hash='home';else browse()};
function savedState(){
 savedBtn.innerHTML=icon('bookmark',21,onlySaved)+'Saved'+(bookmarks.size?' ('+bookmarks.size+')':'');
 savedBtn.setAttribute('aria-pressed',String(onlySaved));savedBtn.classList.toggle('active',onlySaved)
}
function mark(l){
 const yes=bookmarks.has(l.id);
 return `<button class="mark" data-id="${l.id}" aria-pressed="${yes}" aria-label="${yes?'Unsave':'Save'} ${l.title}">${icon('bookmark',19,yes)}</button>`
}
function card(l){
 return `<div class="card"><a href="#${l.id}"><div class="thumb">${pictures[l.id]}<span class="play">${icon('play',17,true)}</span><span class="time">${l.time}</span></div><div class="info"><div class="year">${l.year} · ${l.year.endsWith('class')?'Primary':'Junior Cycle'}</div><h3>${l.title}</h3><p>${l.desc}</p></div></a>${mark(l)}</div>`
}
const investigations=Object.entries(fieldData).map(([slug,s])=>({...s,id:'field-'+slug,slug}));
function fieldCards(items){
 if(!items.length)return '';
 return `<div class="expeditions"><h2>Interactive investigations</h2><div class="f-cards">${items.map(s=>{
   const r=learning.records[s.id];
   return `<div class="f-tile"><a href="#${s.slug}" class="f-card"><img src="${s.slug}.jpg" alt=""><div>
    <span class="f-eyebrow">${s.unit}</span><h3>${s.title}</h3><p>${s.hook}</p>
    <b>${r?.phase==='done'?'Revisit':r?'Resume · scene '+(r.at+1):'Begin'}<span>→</span></b></div></a>${mark(s)}</div>`
 }).join('')}</div></div>`
}
function recent(){
 return [...library,...investigations].filter(l=>(catalog[l.id]?.guide||l.slug)&&learning.records[l.id]).sort((a,b)=>learning.records[b.id].updated-learning.records[a.id].updated)
}
function pathway(){
 const resume=recent().find(l=>courseMap.path.some(x=>x.id===l.id)&&learning.records[l.id].phase&&learning.records[l.id].phase!=='done');
 const due=recent().filter(l=>learning.records[l.id].due<=Date.now()).length;
 const target=resume||courseMap.path.find(x=>learning.records[x.id]?.phase!=='done');
 return `<div class="pathway">
 <div><small>${courseMap.stage}</small><h2>${courseMap.title}</h2>
 <p>From a cold can to a drop of dye. Follow the particles, predict what happens and repair a stained-glass window.</p>
 ${target?`<a class="go" href="#${target.id}">${resume?'Resume · '+resume.title:'Start · '+target.title} →</a>`:''}
 <a href="#notebook">My notebook${due?' · '+due+' to revisit':''}</a></div>
 <div>${courseMap.path.map((s,i)=>`<a class="stop" href="#${s.id}">${pictures[s.id]}<span>${i+1}. ${s.title}<em>${learning.records[s.id]?.phase==='done'?'✓ Completed':s.question}</em></span>→</a>`).join('')}</div></div>`;
}
function notebook(){
 document.title='My notebook · Lesson Motion';
 const rows=recent();
 main.innerHTML=`<div class="journal"><a class="back" href="#home">← All lessons</a><h1>My notebook</h1>
 <p>${learning.persistent()?'Progress stays in this browser. Clearing site data removes it.':'Storage unavailable. Progress lasts for this visit.'}</p>
 ${rows.length?'':'<div class="note"><h3>Your first investigation</h3><p>Finish a check to see your ideas here.</p><a href="#lesson">Explore particles →</a></div>'}
 ${rows.map(l=>{
 const r=learning.records[l.id],guide=catalog[l.id]?.guide||{checks:l.checks,recall:l.later};
 const due=r.due<=Date.now();
 return `<div class="note"><div class="thumb">${l.slug?`<img src="${l.slug}.jpg" alt="" style="width:100%">`:pictures[l.id]}</div><small>${l.subject} · ${r.phase==='done'?'Completed':'In progress'}</small><h3>${l.title}</h3>
 <ul>${r.answers.map((a,i)=>`<li>${safeText(guide.checks[i]?.concept||'Previous check')} · ${a.assisted?'With help':a.correct?'Answered independently':'Review this idea'}</li>`).join('')}</ul>
 ${r.puzzle?`<p>${l.slug?"Moth experiment · completed":"Stained glass · solved"} ${r.puzzle.assisted?'with support':'independently'}</p>`:''}
 ${r.due?`<p>${due?'Time to revisit':('Revisit on '+new Date(r.due).toLocaleDateString('en-IE'))}${r.reflection?' · Last self-check: '+r.reflection:''}</p>
 <details><summary>Try from memory</summary><p>${safeText(guide.recall[0])}</p><details><summary>Compare your answer</summary>
 <p>${safeText(guide.recall[1])}</p>${due?`<button data-recall="${l.id}">I remembered</button><button data-recall="${l.id}" data-help>Practise again</button>`:''}</details></details>`:''}
 <a href="#${l.slug||l.id}">${r.phase==='done'?'Revisit':'Resume'} →</a></div>`
 }).join('')}
 ${rows.length?'<button id="forget">Clear learning progress</button>':''}</div>`;
 for(const b of main.querySelectorAll('[data-recall]'))b.onclick=()=>{
   const help=b.hasAttribute('data-help');
   learning.save(b.dataset.recall,{due:Date.now()+(help?1:7)*86400000,reflection:help?'Needed help':'Remembered'});
   notebook()
 };
 const forget=main.querySelector('#forget');
 if(forget)forget.onclick=()=>{if(confirm('Clear lesson progress and notebook entries on this device?')){learning.reset();notebook()}};
}
function investigate(l){
 const data=catalog[l.id],path=courseMap.path,i=path.findIndex(s=>s.id===l.id),step=path[i];
 document.title=l.title+' · Lesson Motion';
 main.innerHTML=`<div class="viewer ${l.year.endsWith('class')?'primary-view':'secondary-view'}">
 <div class="row"><a href="#home" class="back">← All lessons</a><a href="#notebook" class="back">My notebook</a></div>
 <div class="year">${step?courseMap.title+' · '+(i+1)+' of '+path.length:l.subject+' · '+l.year}</div>
 <h1>${l.title}</h1>${step?.handover?`<p>${step.handover} <a class="link" href="#${path[i-1].id}">Recap →</a></p>`:''}
 <div id="guided"></div>
 <div class="tools"><a class="button" href="${l.id}.mp4?save" download>Download MP4</a><a class="button" href="${l.id}.zip" download>Offline pack</a>
 ${data.guide.activity?'<a class="button primary" href="#workshop">Stained-glass puzzle →</a>':''}</div></div>`;
 guidedLesson(main.querySelector('#guided'),l.id+'.mp4',data.steps,data.guide,{next:i>=0?path[i+1]:null});
}
function workshopPage(){
 document.title='Stained glass · Lesson Motion';
 main.innerHTML='<div class="viewer"><a class="back" href="#diffusion">← Diffusion</a><div id="workshop"></div></div>';
 glassWorkshop(main.querySelector('#workshop'),puzzle=>{
 const r=learning.records.diffusion;
 learning.save('diffusion',{answers:[],...r,puzzle});
 });
}

function browse(){
 document.title="Lesson library · Lesson Motion";
 savedState();
 const q=search.value.trim().toLowerCase();
 const list=library.filter(l=>(!onlySaved||bookmarks.has(l.id))&&(filter==='All subjects'||l.subject===filter)&&[l.title,l.year,l.desc,l.subject,l.year.endsWith('class')?'primary':'junior cycle'].join(' ').toLowerCase().includes(q));
 const picks=investigations.filter(l=>(!onlySaved||bookmarks.has(l.id))&&(filter==='All subjects'||filter===l.subject)&&[l.subject,l.title,l.unit,l.hook,'second year junior cycle'].join(' ').toLowerCase().includes(q));
 const amount=picks.length+list.length;
 const groups=Object.keys(subjects).filter(subject=>list.some(l=>l.subject===subject));
 const sections=groups.map(s=>{
  const set=list.filter(l=>l.subject===s);
  return `<section><h2><span class="subject" style="background:${subjects[s]}">${icon(s,22)}</span>${s}<small>${set.length}</small></h2><div class="grid count${set.length}">${set.map(card).join('')}</div></section>`
 });
 if(groups.includes('Maths')&&groups.includes('Geography'))sections.push('<div class="pair">'+sections.splice(-2).join('')+'</div>');
 main.innerHTML=`<div class="heading"><h1>${onlySaved?'Saved lessons':'Lesson library'}</h1><p aria-live="polite">${amount} lesson${amount===1?'':'s'}${groups.length?' across '+groups.length+' subject'+(groups.length===1?'':'s'):''}</p><a class="booklink" href="#notebook">My notebook →</a></div><div class="filters" role="group" aria-label="Filter by subject">${['All subjects',...Object.keys(subjects)].map(s=>`<button data-filter="${s}" aria-pressed="${filter===s}" class="chip ${filter===s?'active':''}">${icon(s,17)}${s}</button>`).join('')}</div>`+fieldCards(picks)+(!q&&!onlySaved&&['All subjects','Science'].includes(filter)?pathway():'')+(sections.length||picks.length?sections.join(''):`<div class="empty"><h2>${onlySaved&&!bookmarks.size?'Save a lesson using the bookmark':'No matching lessons'}</h2><button class="button primary" id="reset">Show all lessons</button></div>`);
}
function reset(){filter='All subjects';search.value='';onlySaved=false;home()}
savedBtn.onclick=()=>{onlySaved=!onlySaved;filter='All subjects';search.value='';home()};
search.oninput=()=>{if(!location.hash||location.hash==='#home')browse();else{onlySaved=false;filter='All subjects';home()}};
document.querySelector('.brand').onclick=e=>{e.preventDefault();reset()};
main.onclick=e=>{
 const b=e.target.closest('button');
 if(b?.dataset.filter){filter=b.dataset.filter;browse();main.querySelector('.active').focus({preventScroll:true})}
 if(b?.dataset.id){
 const id=b.dataset.id;
 if(!bookmarks.delete(id))bookmarks.add(id);
 try{localStorage.setItem('lesson-favourites',JSON.stringify([...bookmarks]))}catch{}
 if(onlySaved)browse();else{savedState();b.outerHTML=mark([...library,...investigations].find(l=>l.id===id))}
 }
 if(b?.id==='reset')reset();
 if(e.target.closest('.card a'))scrollYBefore=window.scrollY
};
function watch(l,version){
 const file=l.old.find(([id])=>id===version)?.[0]||l.id;
 const i=library.indexOf(l),prev=library[(i+library.length-1)%library.length],next=library[(i+1)%library.length];
 const data=catalog[file]||{},steps=data.steps|| (file==='lesson'?['Cold can','Three states','Diffusion','Quick quiz'].map((title,j)=>({title,start:[0,49,149.6,249][j],end:[49,149.6,249,280][j],stop:null})):[]);
 document.title=l.title+' · Lesson Motion';
 main.innerHTML=`<div class="viewer ${l.year.endsWith('class')?'primary-view':'secondary-view'}"><a class="back" href="#home">${icon('back')}Lesson library</a>
 ${data.guide?`<a class="link" href="#${l.id}">Return to guided lesson →</a>`:''}<div class="year">${l.subject} · ${l.year}</div><h1>${l.title}</h1>
 <video ${['heart','ridge','clues'].includes(file)?`poster="${file}.jpg"`:''} controls playsinline preload="metadata" src="${file}.mp4">${file==='lesson'?'<track kind="captions" label="English" srclang="en" src="lesson.vtt">':data.captions?`<track kind="captions" label="English" srclang="en" src="${file}.vtt">`:''}</video>
 <div id="caption" hidden></div><div id="clue" hidden></div>
 <div class="tools" id="think" hidden><strong id="prompt" role="status"></strong><button class="button primary" id="answer">Show explanation</button><button class="button" id="hint">Give me a hint</button></div>
 <div class="tools" ${steps.length?'':'hidden'}><select id="steps" aria-label="Jump to a step">${steps.map((s,j)=>`<option value="${j}">${j+1}. ${s.title}</option>`).join('')}</select>
 <button class="link" id="replay">Replay step</button></div>
 <div class="tools"><select aria-label="Playback speed" id="rate"><option value=".75">0.75× speed</option><option selected value="1">1× speed</option><option value="1.25">1.25× speed</option></select>
 ${steps.some(s=>s.stop!=null)?'<label><input type="checkbox" id="wait" checked>Wait at questions</label>':''}
 ${steps.some(s=>s.phrases?.length)?'<label><input type="checkbox" id="dialogue">Show dialogue</label>':''}</div>
 <div class="tools"><a class="button primary" download href="${file}.mp4?save">${icon('down')}Download MP4</a><button class="button" id="share" hidden>Save to Photos</button>
 ${catalog[file]?`<a class="button" download href="${file}.zip">Offline pack</a>`:''}
 ${l.id==='lesson'?'<a class="button" href="particle-review.pdf">Worksheet &amp; answers</a>':''}</div>
 ${l.old.length?`<details ${file!==l.id?'open':''}><summary>Lesson versions</summary><select aria-label="Choose lesson version" id="version">${[[l.id,'Latest lesson · '+l.time],...l.old].map(([id,name])=>`<option value="${id}" ${id===file?'selected':''}>${name}</option>`).join('')}</select></details>`:''}
 <nav class="more"><a class="link" href="#${prev.id}">← ${prev.title}</a><a class="link" href="#${next.id}">${next.title} →</a></nav>
 ${data.challenge||''}${data.support||''}${data.transcript||''}${data.practice||''}${l.id==='lesson'?'<div class="worksheet"><h2>Try the six questions</h2><img src="review-1.png" alt="Particle theory worksheet"><details><summary>Check answers</summary><img src="review-2.png" alt="Answers"></details></div>':''}
 </div>`;
 const el=id=>document.getElementById(id),v=main.querySelector('video');
 startChallenge(main,v);
 let index=0,held=false;
 function jump(t){held=false;el('clue').hidden=true;v.currentTime=t;v.play().catch(()=>{})}
 function sync(){
 if(v.seeking||!steps.length)return;
 const t=v.currentTime;
 let current=steps.findIndex(s=>t<s.end);if(current<0)current=steps.length-1;
 if(current!==index){el('hint').hidden=false;el('hint').textContent='Give me a hint';held=false;el('clue').hidden=true;index=current}
 const s=steps[index];
 if(document.activeElement!==el('steps'))el('steps').value=index;
 const thinking=s.stop!=null&&t>=s.stop;
 el('think').hidden=!thinking;
 if(!thinking){held=false;el('clue').hidden=true;el('hint').hidden=false;el('hint').textContent='Give me a hint'}
 if(thinking&&el('wait')?.checked&&!held){v.pause();held=true}
 const prompt=held?'Paused. '+(s.prompt||'Explain your thinking aloud.'):'';
 if(el('prompt').textContent!==prompt)el('prompt').textContent=prompt;
 const line=el('dialogue')?.checked&&s.phrases?.find(([a,b])=>t>=a&&t<b);
 el('caption').hidden=!line;
 if(line)el('caption').textContent=s.speaker+' · '+line[2]
 }
 bindReplays(main,v,steps,jump);
 v.ontimeupdate=v.onseeked=sync;
 v.onplay=()=>{if(held&&!v.seeking)jump(steps[index].end+.01)};
 el('hint').onclick=()=>{v.pause();held=true;const next=!el('clue').hidden&&steps[index].followup;el('clue').hidden=false;el('clue').textContent=next||steps[index].hint;el('hint').hidden=!!next||!steps[index].followup;el('hint').textContent='Another hint';sync()};
 el('answer').onclick=()=>jump(steps[index].end+.01);
 el('steps').onchange=e=>{jump(steps[+e.target.value].start+.01);e.target.blur()};
 el('replay').onclick=()=>jump(steps[index].start+.01);
 el('rate').onchange=e=>v.playbackRate=+e.target.value;
 if(el('wait'))el('wait').onchange=()=>held&&!el('wait').checked?jump(steps[index].end+.01):sync();
 if(el('dialogue'))el('dialogue').onchange=sync;
 if(el('version'))el('version').onchange=e=>location.hash=l.id+'/'+e.target.value;
 const share=el('share');
 if(navigator.canShare&&navigator.share){
 share.hidden=false;let videoFile;
 share.onclick=async()=>{
 try{
 if(videoFile){await navigator.share({files:[videoFile]});return}
 share.disabled=true;share.textContent='Preparing…';
 const r=await fetch(file+'.mp4');if(!r.ok)throw Error();
 const f=new File([await r.blob()],l.title+'.mp4',{type:'video/mp4'});
 if(!navigator.canShare({files:[f]}))throw Error();
 videoFile=f;share.textContent='Open share menu';
 }catch(err){if(err.name!=='AbortError')share.textContent='Use Download MP4 instead'}finally{share.disabled=false}
 }
 }
}
let before=[];
window.onbeforeprint=()=>{before=[...document.querySelectorAll('article details:not([open])')];before.forEach(d=>d.open=true)};
window.onafterprint=()=>before.forEach(d=>d.open=false);
function render(){
 main.querySelector('audio')?.pause();
 const video=main.querySelector('video');if(video){video.pause();video.ontimeupdate=video.onseeked=null}
 const [key,version]=location.hash.slice(1).split('/');
 const item=library.find(l=>l.id===({volcanoes:'ridge',cake:'fractions',dye:'diffusion'}[key]||key));
 if(Object.hasOwn(fieldData,key))fieldLesson(main,key);
 else if(key==='moths')fieldLesson(main,'selection');
 else if(key==='notebook')notebook();
 else if(key==='workshop')workshopPage();
 else if(item&&catalog[item.id]?.guide&&!version)investigate(item);
 else if(item)watch(item,version);else browse();
 window.scrollTo(0,item||Object.hasOwn(fieldData,key)||key==='moths'||key==='notebook'||key==='workshop'||search.value?0:scrollYBefore);
}
history.scrollRestoration='manual';window.onhashchange=render;savedState();render();
