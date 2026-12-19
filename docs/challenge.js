function startChallenge(parent,video){
  const box=parent.querySelector('.challenge');
  if(!box)return;
  const result=box.querySelector('.result'), status=result.querySelector('[role=status]');
  const choices=[...box.querySelectorAll('.pick')], reasoning=result.querySelector('details');
  // The right choice is marked, or its feedback opens with agreement ("Yes.", "Exactly.").
  const agrees=b=>b.dataset.right!==undefined||/^(yes|exactly|right|correct)\b/i.test(b.nextElementSibling.textContent.trim());
  const right=choices.filter(agrees).length===1?choices.find(agrees):null;
  let retry=box.querySelector('.retry');
  if(!retry){retry=document.createElement('p');retry.className='retry';retry.setAttribute('role','status');retry.hidden=true;box.querySelector('.options').after(retry);}
  function select(pick){
    video.pause();
    reasoning.open=false;
    for(const button of choices)button.setAttribute('aria-pressed',String(button===pick));
    // A wrong first idea gets its own feedback and a second try, not the worked answer.
    if(pick&&right&&pick!==right){
      result.hidden=true;
      retry.hidden=false;
      retry.textContent=pick.nextElementSibling.textContent+' Think again, then try the other choice.';
      pick.disabled=true;
      return;
    }
    retry.hidden=true;
    if(!pick)for(const button of choices)button.disabled=false;
    result.hidden=!pick;
    status.textContent=pick?pick.nextElementSibling.textContent:'';
    if(!pick)choices[0].focus();
  }
  for(const button of choices)button.onclick=()=>select(button);
  box.querySelector('.restart').onclick=()=>select(null);
}

// A coaching replay stops after its example. Scrubbing elsewhere cancels the return.
function bindReplays(parent,video,steps,playFrom){
  let active=null;
  for(const button of parent.querySelectorAll('[data-revisit]')){
    button.onclick=()=>{
      const step=steps[Number(button.dataset.revisit)];
      active={button,step};
      video.scrollIntoView({block:'center'});
      playFrom(step.start+.01);
    };
  }
  video.addEventListener('seeking',()=>{
    if(active&&(video.currentTime<active.step.start-.05||video.currentTime>=active.step.end))active=null;
  });
  video.addEventListener('timeupdate',()=>{
    if(!active||!video.isConnected||video.seeking||video.currentTime<active.step.end-.04)return;
    const {button}=active;
    active=null;
    video.pause();
    button.focus({preventScroll:true});
    button.scrollIntoView({block:'center'});
  });
}
