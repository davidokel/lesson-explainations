(() => {
  const names = ['Left', 'Middle', 'Right']
  const rounds = [
    {title:'Meet the gates', water:[1,1,1], dye:[5,1,3], target:3},
    {title:'Repair the window', water:[2,1,4], dye:[6,0,8], target:2},
    {title:'Hidden colours', water:[1,4,1], dye:[2,6,4], target:2},
    {title:'Inspect the next window', water:[3,1,2], dye:[9,3,6], target:3},
    {title:'Build your own window', water:[3,2,1], dye:[0,0,0], target:2}
  ]
  const sum = a => a.reduce((x,y) => x+y,0)
  const number = x => Number(x.toFixed(2))
  const path = 'M10 292V112Q10 52 110 8Q210 52 210 112V292Z'

  const colourFor = shade => shade === null ? '#697c95' : `hsl(${180+15*shade} 86% ${86-10*shade}%)`

  function pane(i, shade, lit, finalShade) {
    const colour = colourFor(shade)
    const transition = finalShade == null ? '' : `class="gw-mix" style="--shade:${colourFor(finalShade)}"`
    const petals = Array.from({length:8}, (_,n) =>
      `<g transform="rotate(${n*45} 110 92)">
        <path d="M110 92 Q78 63 110 40 Q142 63 110 92" fill="${n%2?'#60eed5':'#598bf7'}"/>
        <path d="M110 92L101 67L110 50L119 67Z" fill="${n%2?'#fff1a6':'#c9fffa'}"/>
      </g>`).join('')
    return `<g transform="translate(${i*220} 4)">
      <path d="${path}" fill="${colour}" ${transition} stroke="#e6b974" stroke-width="5"/>
      <path d="${path}" fill="url(#gw-light)"/>
      <g stroke="#143456" stroke-width="3" fill="none">
        <path d="M10 180L110 8L210 180L110 292Z M10 292L110 144L210 292" fill="#fff" fill-opacity=".12" stroke-opacity=".3"/>
        <path d="M10 112L110 8L210 112L110 144Z" fill="#144488" fill-opacity=".45"/>
        <g opacity="${lit?1:.63}">${petals}
          <circle cx="110" cy="92" r="15" fill="#f9ad45"/>
          <circle cx="110" cy="91" r="8" fill="#fffaca" stroke="none"/>
        </g>
        <path d="M10 112L35 142V269L10 292M210 112L185 142V269L210 292" fill="#13295b" fill-opacity=".26"/>
        <path d="M10 292L35 269L110 292L185 269L210 292Z" fill="#36c3cd"/>
        <path d="M35 269L110 292L185 269L110 282Z" fill="#ffcc62"/>
      </g>
    </g>`
  }

  window.glassWorkshop = (root,onFinish) => {
    root.innerHTML = '<section class="glass" aria-label="Stained-glass workshop"></section>'
    const el = root.firstElementChild
    let stage=0, assisted=false, grid=false, paused=false
    let r, dye, phase, protect, direction, gate, feedback, timer
    function start() {
      clearTimeout(timer)
      r=rounds[stage]
      dye=[...r.dye]
      phase=stage===0?'gate':stage===4?'build':stage===3?'inspect':'protect'
      gate=protect=direction=null
      feedback=''
      grid=false
      render()
    }
    const density = i => r.dye[i]/r.water[i]
    const correctPanel = () => names.findIndex((_,i) => density(i)===r.target)
    const btn = (action,label,cls='',extra='') =>
      `<button type="button" class="${cls}" data-do="${action}" ${extra}>${label}</button>`
    function windowArt(hidden) {
      const shared = phase==='mix' ? (dye[gate]+dye[gate+1])/(r.water[gate]+r.water[gate+1]) : null
      const lit=phase==='won'
      const balanced=names.map((_,i) => dye[i]/r.water[i]===r.target)
      let dots=''
      // A tracker samples individual paths. The labels give the average amounts.
      if(!hidden) dye.forEach((units,i)=>{
        for(let n=0;n<Math.round(units);n++){
          const x=i*220+53+(n*41%112), y=161+(n*33%94)
          dots+=`<circle class="gw-dot" style="animation-delay:-${n*0.39}s" cx="${x}" cy="${y}" r="7" fill="url(#gw-bead)" stroke="#1c3969" stroke-width="2"/>`
        }
      })
      if(gate!==null && phase==='mix') {
        for(const sign of [-1,1]){
          dots+=`<circle class="gw-cross" style="--travel:${sign*138}px" cx="${220*(gate+1)-sign*69}" cy="${sign>0?195:226}" r="9" fill="#fff4a7" stroke="#293554" stroke-width="2"/>`
        }
      }
      return `<svg aria-hidden="true" viewBox="0 0 660 302">
        <defs>
          <linearGradient id="gw-light" x2=".7" y2="1">
            <stop stop-color="#fff" stop-opacity=".05"/><stop offset=".45" stop-color="#fff" stop-opacity=".38"/>
            <stop offset=".51" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#321885" stop-opacity=".28"/>
          </linearGradient>
          <radialGradient id="gw-bead" cx=".35" cy=".25" r=".7"><stop stop-color="white"/><stop offset=".5" stop-color="#ffe786"/><stop offset="1" stop-color="#ff9243"/></radialGradient>
        </defs>
        ${names.map((_,i)=>pane(i,hidden?null:dye[i]/r.water[i],lit || (!hidden&&balanced[i]),i===gate||i===gate+1?shared:null)).join('')}
        ${gate!==null?`<rect x="${220*(gate+1)-20}" y="176" width="40" height="68" rx="7" fill="#5ebde2" stroke="#fee69d" stroke-width="4"/>`:''}
        ${dots}
      </svg>`
    }
    function render(focus) {
      const hidden=stage>=2 && !['mix','won','retry'].includes(phase)
      const spare=r.target*sum(r.water)-sum(dye)
      let prompt='', actions=''
      switch(phase) {
        case 'protect':
          prompt='Which panel already has the target shade? Protect it.'
          actions=names.map((name,i)=>btn('pick'+i,name)).join('')
          break
        case 'direction':
          prompt='Which way will dye spread overall between the other two panels?'
          actions=[0,1].map(i=>btn('dir'+i,i?'← To the left':'To the right →')).join('')
          break
        case 'why':
          prompt='Use the grid. How much dye is there per volume in the middle and right panels?'
          actions=['6 and 4','1.5 and 4','4 and 1.5'].map((x,i)=>btn('why'+i,x)).join('')
          break
        case 'inspect':
          prompt='How can you match the shades with the fewest gate openings?'
          actions=btn('shut','Leave both shut')
          break
        case 'gate':
          prompt=stage?'Open one gate to match the shades.':'Open the left gate. Dye can cross both ways while water volumes stay fixed.'
          break
        case 'mix':
          prompt='Dye crosses both ways. Watch the average shade settle.'
          feedback=names[gate]+' gate open. The numbers show the starting amounts.'
          actions=btn('skip','Speed up')
          break
        case 'retry':
          prompt='Try the window again.'
          actions=btn('reset','Rewind','gw-primary')
          break
        case 'build':
          prompt=`Share 12 dye tokens to match the target. ${spare} left.`
          actions=btn('check','Check my window','gw-primary')
          break
        case 'won':
          prompt=stage===4?'Window complete!':'The shades match!'
          actions=stage===4?btn('again','Play again'):btn('next','Next window →','gw-primary')
      }
      const canOpen=phase==='gate'||phase==='inspect'
      const panel=(name,i)=>`<div class="gw-panel">
        <strong>${protect===i?'★ ':''}${name}</strong>
        <div>${number(dye[i])} dye</div><div>${r.water[i]} volume${r.water[i]===1?'':'s'}</div>
        ${grid?`<div class="gw-grid" aria-label="Dye per volume">${Array(r.water[i]).fill(`<span>${number(dye[i]/r.water[i])}</span>`).join('')}</div>`:''}
        ${phase==='build'?[0,1].map(k=>btn('token'+i+k,k?'+':'−','',`aria-label="${k?'Add dye to':'Remove dye from'} ${name}" aria-disabled="${!(k?spare:dye[i])}"`)).join(''):''}
      </div>`
      el.classList.toggle('gw-still',paused)
      el.classList.toggle('gw-lit',phase==='won')
      el.innerHTML=`<div class="gw-head"><span>Stained-glass workshop</span><span>${stage+1} / 5</span></div>
        <h2>${r.title}</h2>
        <div class="gw-target">Target · ${r.target} dye units per volume</div>
        <div class="gw-art">${windowArt(hidden)}
          ${[0,1].filter(i=>i!==gate).map(i=>btn('gate'+i,'▥','gw-gate',`style="left:${(i+1)*100/3}%" aria-label="${i?'Right':'Left'} gate, ${gate===i?'open':'closed'}" ${canOpen&&(stage||!i)?'':'disabled'}`)).join('')}
        </div>
        <div class="gw-panels">${names.map(panel).join('')}</div>
        <div class="gw-task" tabindex="-1" role="status">
          <strong>${prompt}</strong>
          ${feedback?`<div>${feedback}</div>`:''}
        </div>
        <div class="gw-actions">
          ${canOpen?[0,1].filter(i=>stage||!i).map(i=>btn('gate'+i,'Open '+(i?'right':'left')+' gate')).join(''):''}
          ${actions}
        </div>
        <div class="gw-tools">
          ${btn('grid',grid?'Hide grid':'Show grid','',`aria-pressed="${grid}"`)}
          ${phase==='won'?'':btn('reset','Reset')}
          ${stage && !['mix','won','retry'].includes(phase)?btn('help','Hint'):''}
          ${hidden?'':btn('pause',paused?'Resume motion':'Pause motion')}
        </div>
        <div class="gw-note">Panel sizes are symbolic. Numbers show average amounts. ${hidden?'Colours are hidden.':'Dots illustrate motion.'} ${grid?'Each grid cell shows dye in one volume.':''}</div>`
      if(focus) (el.querySelector(`[data-do="${focus}"]`)||el.querySelector('.gw-task')).focus({preventScroll:true})
    }
    function settle(){
      clearTimeout(timer)
      const a=gate,b=a+1
      const total=dye[a]+dye[b], volume=r.water[a]+r.water[b]
      dye[a]=total*r.water[a]/volume
      dye[b]=total*r.water[b]/volume
      const spread=density(a)>density(b)?'right':'left'
      if(stage===3 || (stage && (protect===gate || protect===gate+1))){
        assisted=true
        phase='retry'
        feedback=stage===3?'All three already match. The open gate lets particles cross both ways with no sustained net movement.':`The protected panel changed shade. These panels share ${total} units across ${volume} volumes. That gives about ${number(total/volume)} per volume.`
      } else if(stage && direction!==Number(spread==='left')){
        assisted=true
        phase='retry'
        feedback=`Compare the starting concentrations, ${density(a)} and ${density(b)}. Dye spread to the ${spread} overall, towards the lower concentration. Particles still move both ways.`
      } else {
        phase='won'
        feedback=`Dye spread to the ${spread} overall. ${total} units across ${volume} volumes gives ${total/volume} per volume. Particles keep moving.`
      }
      render('status')
    }
    el.onclick=e=>{
      const button=e.target.closest('button')
      if(!button||button.getAttribute('aria-disabled')==='true') return
      const op=button.dataset.do, i=Number(op.slice(-1))
      if(op==='next'||op==='again'||op==='reset'){
        if(op==='next') stage++
        if(op==='again'){stage=0; assisted=false}
        start()
        el.querySelector('.gw-task').focus()
        return
      }
      if(op==='grid'||op==='pause'){
        if(op==='grid') grid=!grid
        else paused=!paused
        render(op)
        return
      }
      feedback=''
      if(op==='help'){
        assisted=grid=true
        feedback=stage===4?'Give each volume two tokens. Multiply the volume count by two for each panel.':stage===3?'Divide each dye amount by its volume. Do any shades need to change?':'Divide dye by volume. Protect the panel with 2 per volume and connect the other two. Net movement goes from higher to lower concentration.'
      } else if(op.startsWith('pick')){
        if(i===correctPanel()){
          protect=i
          phase='direction'
        } else {
          feedback=`${r.dye[i]} ÷ ${r.water[i]} gives ${density(i)} per volume. Find the panel with ${r.target}.`
          assisted=grid=true
        }
      } else if(op.startsWith('dir')){
        direction=i
        phase=stage===2?'why':'gate'
        if(stage===2) grid=true
      } else if(op.startsWith('why')){
        if(i===1) phase='gate'
        else {assisted=true; feedback='Share the 6 middle units across 4 volumes. The right panel has just one volume.'}
      } else if(op.startsWith('gate')){
        gate=i
        phase='mix'
        timer=setTimeout(settle,4200)
      } else if(op==='skip'){
        settle()
        return
      } else if(op==='shut'){
        phase='won'
        feedback='All three have 3 dye units per volume. The shades already match.'
      } else if(op.startsWith('token')){
        dye[Number(op.at(-2))]+=i?1:-1
        render(op)
        return
      } else if(op==='check'){
        if(dye.every((x,j)=>x===r.water[j]*r.target)){
          phase='won'
          feedback='6, 4 and 2 dye units make the same shade. Every volume gets 2.'
          render('status')
          onFinish({assisted})
          return
        }
        assisted=true
        feedback='Compare each amount with twice its volume. Use − to take tokens back.'
      }
      render('status')
    }
    start()
  }
})()
