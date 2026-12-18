function startChallenge(parent,video){
  const box=parent.querySelector('.challenge');
  if(!box)return;
  const result=box.querySelector('.result'), status=result.querySelector('[role=status]');
  const choices=box.querySelectorAll('.pick'), reasoning=result.querySelector('details');
  function select(pick){
    video.pause();
    reasoning.open=false;
    for(const button of choices)button.setAttribute('aria-pressed',String(button===pick));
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
