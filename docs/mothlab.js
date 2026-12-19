// Two matched hunts. A catch always removes the chosen individual, even
// when the learner spots the best hidden moths first.
(() => {
  const css = `
.mothlab {color:#153e39;background:#fff9e9;border-radius:20px;overflow:hidden;font:16px/1.45 system-ui,sans-serif;text-align:left;max-width:800px;margin:auto;container-type:inline-size}
.mothlab * {box-sizing:border-box}
.mothlab .ml-head {background:#104a43;color:#fffae9;padding:14px 5%;display:flex;justify-content:space-between;align-items:center;gap:10px;font-weight:700}
.mothlab .ml-head span {color:#aaf4d1;font-size:13px;letter-spacing:.05em;text-transform:uppercase}
.mothlab section {padding:4% 5% 5%}
.mothlab h3 {color:inherit;font:750 clamp(20px,4cqw,26px)/1.2 system-ui;margin:0}
.mothlab h3:focus {outline:none}
.mothlab p {color:inherit;font:inherit;margin:10px 0 15px}
.mothlab button {width:auto;min-height:44px;border-radius:12px;border:1px solid #93b3a1;padding:10px 14px;background:#fffef8;color:#14453d;cursor:pointer;font:650 15px/1.35 system-ui;margin:0;box-shadow:none;text-align:left;letter-spacing:normal;text-transform:none}
.mothlab button:hover {background:#d8f4df}
.mothlab button:focus-visible {outline:3px solid #ce560f;outline-offset:2px;box-shadow:0 0 0 6px white;z-index:2}
.mothlab .ml-go {background:#086452;color:white;border:0;text-align:center;width:100%}
.mothlab .ml-go:hover {background:#0c5045}
.mothlab .ml-choices {display:grid;gap:8px;margin-top:12px}
.mothlab .ml-choices button {width:100%}
.mothlab .ml-field {position:relative;aspect-ratio:5/3;overflow:hidden;background:#504239}
.mothlab canvas {width:100%;height:100%;display:block}
.mothlab .ml-field .ml-prey {position:absolute;width:19%;height:36%;padding:0;min-height:0;border:none;background:transparent;transform:translate(-50%,-50%);border-radius:50%;cursor:crosshair}
.mothlab .ml-prey canvas {animation:ml-land .5s ease-out both}
.mothlab .ml-prey:disabled {pointer-events:none;animation:ml-lift .32s both}
.mothlab .ml-strip {display:flex;align-items:center;justify-content:space-between;gap:8px;font-weight:700}
.mothlab .ml-strip button {font-size:14px}
.mothlab .ml-count {display:grid;grid-template-columns:repeat(4,1fr);gap:6px;padding:12px 4%;background:#d7ebd9}
.mothlab .ml-count button {padding:8px 2px;text-align:center;font-size:14px}
.mothlab .ml-count button:disabled {opacity:.6;background:transparent}
.mothlab .ml-ledger {background:#f0ebd6;padding:14px;border-radius:12px;margin:14px 0}
.mothlab .ml-row {display:grid;grid-template-columns:minmax(72px,1fr) 2fr minmax(40px,.7fr);align-items:center;gap:8px;font-weight:650}
.mothlab .ml-row+.ml-row {margin-top:6px}
.mothlab .ml-row div {display:flex;gap:3px;height:24px;align-items:stretch}
.mothlab .ml-row i {flex:1;border-radius:6px;background:#273038;animation:ml-land .4s both}
.mothlab .ml-row i:first-child,.mothlab .ml-row i:nth-child(2) {margin-right:1px}
.mothlab .ml-row i.ml-pale {background:#fffef4;border:1px solid #867758}
.mothlab .ml-note {background:#d6efdd;border-radius:12px;padding:12px;margin:12px 0}
.mothlab .ml-note:empty {display:none}
@keyframes ml-land {from {opacity:0;transform:translateY(-10px) scale(.6)} to {opacity:1;transform:none}}
@keyframes ml-lift {to {opacity:0;transform:translate(-50%,-130%) scale(.4)}}
@media(prefers-reduced-motion:reduce){.mothlab * {animation:none!important}.mothlab .ml-prey:disabled {visibility:hidden}}
`;

  window.mothLab = function(root, onFinish) {
    const names = ['pale','dark'];
    const results = [];
    let numbers = false, assisted = false;
    root.innerHTML = '<style>'+css+'</style><div class="mothlab"></div>';
    const lab = root.querySelector('.mothlab');
    const find = selector => lab.querySelector(selector);
    const button = (label, type='') => `<button type="button" class="${type}">${label}</button>`;
    function page(stage, title, text, content, focus=true) {
      lab.innerHTML = `<div class="ml-head">Bird’s breakfast <span>${stage}</span></div>
        <section><h3 tabindex="-1">${title}</h3><p>${text}</p>${content}</section>`;
      if (focus) find('h3').focus();
    }
    function choices(labels, action) {
      const box = find('.ml-choices');
      box.innerHTML = labels.map(label => button(label)).join('');
      Array.from(box.children).forEach((el,i) => el.onclick = () => action(i));
    }
    const field = '<div class="ml-field"><canvas width="1200" height="720" aria-hidden="true"></canvas></div>';
    const options = '<div class="ml-choices"></div>';
    const note = '<div class="ml-note" role="status"></div>';
    const layout = [[.18,.22,-.65],[.405,.27,.32],[.63,.18,-.19],[.82,.35,.64],
                    [.2,.68,.2],[.39,.8,-.31],[.58,.61,.68],[.78,.78,-.5]];

    function predict(dark) {
      const bark = names[+dark];
      page('Tree '+(dark?1:2)+' of 2', 'Which colour will leave more young?',
        `On ${bark} bark, four pale and four dark moths rest before breeding. You’re a bird. You’ll catch three. Make a prediction first.`,
        field + options, dark ? false : true);
      const prey = dark ? [0,1,1,0,1,0,0,1] : [1,1,0,1,0,1,0,0];
      draw(dark,prey,false);
      choices(['Pale moths','Dark moths'], guess => hunt(dark,prey,guess));
    }

    function draw(dark,prey,catchOne) {
      const {forest,moth} = window.scenes.selection.art;
      const box=find('.ml-field');
      box.querySelector('canvas').getContext('2d').drawImage(forest()[+dark],0,0);
      layout.forEach(([x,y,a],i) => {
        const target=document.createElement(catchOne?'button':'div');
        target.className='ml-prey';
        target.style.left=x*100+'%';
        target.style.top=y*100+'%';
        target.innerHTML='<canvas width="228" height="259" aria-hidden="true"></canvas>';
        moth(target.firstChild.getContext('2d'),114,128,a,!!prey[i],.81);
        if (catchOne) {
          target.type='button';
          target.setAttribute('aria-label', 'Catch moth '+(i+1)+', '+names[prey[i]]+', '+(prey[i]===+dark?'low':'high')+' contrast');
          target.onclick=()=>catchOne(i);
        }
        box.append(target);
      });
    }

    function hunt(dark,prey,guess) {
      const alive=[4,4];
      page('Tree '+(dark?1:2)+' of 2','Hunt on '+names[+dark]+' bark',
        'Pick the three moths that stand out most. Take your time. You can also hunt by contrast score.',
        '<div class="ml-strip"><span role="status">0 of 3 caught</span>'+button('Use scores')+'</div><p></p>'+field+'<div class="ml-count"></div>');
      const scores=find('.ml-count'), toggle=find('.ml-strip button');
      function mode(){
        scores.style.display=numbers?'grid':'none';
        find('.ml-field').style.display=numbers?'none':'block';
        toggle.textContent=numbers?'Use picture':'Use scores';
        find('.ml-strip+p').textContent=numbers?'Higher scores mean the moth is easier to spot. Press 1–8 or tap a score.':'';
      }
      toggle.onclick=()=>{numbers=!numbers;mode()};
      mode();
      scores.innerHTML=prey.map((colour,i)=>button('#'+(i+1)+'<br>Score '+(colour===+dark?[2,1,3,1][i%4]:[8,9,7,8][i%4]))).join('');
      Array.from(scores.children).forEach((el,i)=>el.onclick=()=>take(i));
      draw(dark,prey,take);
      const targets=find('.ml-field').querySelectorAll('button');
      function take(i) {
        if(targets[i].disabled)return;
        targets[i].disabled=scores.children[i].disabled=true;
        alive[prey[i]]--;
        const n=8-alive[0]-alive[1];
        if(n===3) return report(dark,alive,guess);
        find('.ml-strip span').textContent=n+' of 3 caught · '+names[prey[i]];
        if(numbers || targets[i].matches(':focus-visible') || !lab.contains(document.activeElement)){
          const next=Array.from(numbers?scores.children:targets);
          next.slice(i+1).concat(next).find(el=>!el.disabled).focus({preventScroll:true});
        }
      }
      find("section").onkeydown=e=>{
        if(numbers && !e.repeat && /^[1-8]$/.test(e.key))take(+e.key-1);
      };
    }

    function row(label,light,total) {
      return `<div class="ml-row"><span>${label}</span><div aria-hidden="true">${Array.from({length:total},(_,i)=>
        `<i class="${i<light?'ml-pale':''}" style="animation-delay:${i*.04}s"></i>`).join('')}</div>
        <span aria-label="${light} pale, ${total-light} dark">${light} / ${total-light}</span></div>`;
    }
    function report(dark,alive,guess) {
      const winner=+(alive[1]>alive[0]);
      const young=alive.map(n=>2*n);
      results.push(young);
      page(names[+dark]+' bark', names[winner]==='dark'?'More dark young':'More pale young',
        `You caught ${4-alive[0]} pale and ${4-alive[1]} dark. In our model, each survivor leaves two young that inherit its colour.`,
        `<b>Pale / dark</b><div class="ml-ledger">${row('Start',4,8)}${row('Survive',alive[0],5)}${row('Young',young[0],10)}</div>
        <p>You predicted ${names[guess]}. This time, ${alive[winner]} ${names[winner]} survivors left ${young[winner]} of the 10 young.
        ${winner===+dark?'The better hidden colour gained ground.':'You spotted more of the hidden moths. Camouflage can improve the odds, but a single hunt can go either way.'}</p>`+
        button(dark?'Try pale bark →':'Compare the hunts →','ml-go'));
      find('.ml-go').onclick=()=>dark?predict(false):compare();
    }

    function compare(){
      const typical=results[0][1]>5 && results[1][0]>5;
      page('Field notes','What changed?', 'Both groups started half pale and half dark. Compare their young.',
        `<b>Pale / dark</b><div class="ml-ledger">${row('Dark tree',results[0][0],10)}${row('Pale tree',results[1][0],10)}</div>
        <p>${typical?'On each tree, the better hidden colour became more common.':'Your hunts didn’t both favour camouflage. We’d need many hunts to test the pattern.'}</p>
        <p>No moth changed colour. When a heritable feature helps its carriers survive and leave more young, it can spread through the population. That’s natural selection.</p>`+
        button('Try a new habitat →','ml-go'));
      find('.ml-go').onclick=transfer;
    }

    function transfer(){
      page('Rock pool','What happens to the snails?',
        'Some snails inherit thick shells, others thin ones. Crabs crush thin shells more easily. Which explanation fits natural selection?',
        options+note);
      choices(['Each snail grows a thicker shell because it needs protection.',
        'More thick-shelled snails survive to breed and pass on thick shells.',
        'Thick shells spread even if those snails leave no young.'],i=>{
        if(i!==1){
          assisted=true;
          find('.ml-note').textContent=i===0?'Thick shells were already present before the crabs arrived. Which snails are more likely to reproduce?':'How could young inherit a feature if the snails with it never reproduce? Try again.';
          return;
        }
        page('Field notes','You traced natural selection',
          'Shell thickness already varied in the group. By surviving crab attacks, thick-shelled snails can leave more young that inherit the feature. Over generations, thick shells may become more common.',
          button('Finish field study','ml-go'));
        find('.ml-go').onclick=event=>{
          event.currentTarget.disabled=true;
          onFinish({assisted});
        };
      });
    }
    predict(true);
  };
})();
