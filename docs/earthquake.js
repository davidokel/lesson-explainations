// A single surveyed landscape is re-sampled during loading and rebound.
(() => {
  const ink='#132a39', cream='#fff8dd', sun='#ffce54', ice='#70f2e1';
  const {sin,cos,PI}=Math;
  const ramp=(t,a,b)=>{const v=Math.max(0,Math.min(1,(t-a)/(b-a)));return v*v*(3-2*v)};
  let c, seed, field;
  const rand=()=> (seed=seed*16807%2147483647)/2147483647;
  const rect=(x,y,w,h,color)=>{c.fillStyle=color;c.fillRect(x,y,w,h)};
  function oval(x,y,r,h,color){
    c.beginPath();c.ellipse(x,y,r,h,0,0,PI*2);c.fillStyle=color;c.fill();
  }
  function path(p,color,w=0){
    c.beginPath();c.moveTo(...p[0]);for(let i=1;i<p.length;i++)c.lineTo(...p[i]);
    if(w){c.strokeStyle=color;c.lineWidth=w;c.stroke()}
    else {c.fillStyle=color;c.fill()}
  }
  function grad(y,h,...colors){
    const g=c.createLinearGradient(0,y,0,h);
    colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));return g
  }
  function layer(alpha,draw){c.save();c.globalAlpha*=alpha;draw();c.restore()}
  function tag(s,x,y,color=cream){
    c.font='bold 44px Fredoka, sans-serif';c.textAlign='center';c.textBaseline='middle';
    const w=c.measureText(s).width+42;
    c.beginPath();c.roundRect(x-w/2,y-33,w,66,17);c.fillStyle='#102537f5';c.fill();
    c.fillStyle=color;c.fillText(s,x,y+2)
  }
  function call(s,x,y,u,v,color=cream){
    const p=[[x,y],[u,v]];path(p,ink,10);path(p,color,4);
    oval(u,v,10,10,ink);oval(u,v,6,6,color);tag(s,x,y,color)
  }
  function arrow(x,y,angle,len,color){
    c.save();c.translate(x,y);c.rotate(angle);
    const p=[[-len/2,-14],[len/2-46,-14],[len/2-46,-38],[len/2,0],[len/2-46,38],[len/2-46,14],[-len/2,14],[-len/2,-14]];
    path(p,ink,12);path(p,color);c.restore()
  }
  function tree(x,y,r){
    oval(x+r*.75,y+r*.7,r*1.1,r*.8,'#10292c50');
    oval(x,y,r,r,'#134244');
    const crown=rand()>.22?['#186050','#348355','#74ac57','#b3cd68']:['#547b39','#90a840','#ccba4a','#f6d467'];
    for(let i=0;i<8;i++){
      const a=i*PI/4,u=x+r*.56*cos(a),v=y+r*.56*sin(a);
      oval(u,v,r*.52,r*.52,crown[0]);oval(u-r*.1,v-r*.14,r*.43,r*.39,crown[1])
    }
    oval(x-r*.13,y-r*.18,r*.68,r*.63,crown[2]);
    for(let i=0;i<7;i++)oval(x-r*rand()*.65,y-r*rand()*.67,r*.17,r*.13,crown[3])
  }
  function landscape(){
    const back=c;field=document.createElement('canvas');field.width=1600;field.height=1200;
    c=field.getContext('2d');c.translate(200,240);seed=6221;
    rect(-200,-240,1600,1200,grad(-100,820,'#457d4d','#b6c862','#97b963','#357b59'));
    path([[-200,225],[400,232],[523,-240],[-200,-240]],'#cba853');
    path([[818,960],[735,540],[1400,492],[1400,960]],'#cdae55');
    for(let i=-15;i<49;i++){
      path([[i*18,217],[i*18+101,-240]],'#fbdf884d',7);
      path([[i*18+756,536],[i*18+840,960]],'#ffdc8148',8)
    }
    for(let i=0;i<15000;i++){
      const x=rand()*1600-200,y=rand()*1200-240;
      oval(x,y,rand()*5+1,rand()*2+1,rand()>.48?'#fff59839':'#193d2923')
    }
    // Lane, gravel shoulders and dashed road markings.
    rect(-200,264,1600,129,'#698341');rect(-200,272,1600,113,'#dcc28a');
    rect(-200,284,1600,89,grad(284,373,'#354251','#55616a','#454f5a'));
    for(const y of [290,364])rect(-200,y,1600,3,cream);
    for(let x=-130;x<1400;x+=64)rect(x,326,33,5,cream);
    for(let i=0;i<500;i++)oval(rand()*1600-200,295+rand()*64,rand()*4,1,'#ffffff16');
    for(let i=0;i<150;i++){
      const x=rand()*1600-200,y=rand()*1200-240;
      if(Math.abs(x-600)<135||(y>195&&y<530)||(x>780&&x<1100&&y<250))continue;
      tree(x,y,9+rand()*30)
    }
    for(let i=0;i<31;i++){
      tree(i*20-190,228+rand()*14,10+rand()*14);
      tree(847+i*20,501+rand()*17,12+rand()*19)
    }
    // Farmyard.
    rect(841,86,199,123,'#e8cc91');rect(990,184,32,100,'#e8cc91');
    rect(869,108,118,91,'#28382f70');rect(849,89,118,90,cream);
    rect(843,81,130,42,'#f28954');rect(843,123,130,42,'#b74436');
    for(let i=0;i<13;i++)rect(844+i*10,82,3,83,'#9435293a');
    rect(843,119,130,5,'#ffb66f');rect(935,91,16,21,'#76413b');rect(932,88,17,11,cream);
    for(let i=0;i<6;i++)tree(788+i*47,44+rand()*14,25);
    for(let x=-173;x<1400;x+=48){
      rect(x,471,48,8,'#34472777');rect(x,439,48,12,'#71482e');
      rect(x,439,48,5,'#f3d18c');rect(x,457,48,9,'#935c38');rect(x,457,48,4,'#ffdfa4');
      path([[x,461],[x+21,488],[x+31,488],[x+10,461]],'#2a302661');
      rect(x-7,428,14,43,'#663927');rect(x-5,428,8,41,'#bc7b43');rect(x-7,428,14,9,'#ffdf9c')
    }
    c=back
  }
  function waves(x,y,t,r){
    for(let i=0;i<4;i++){
      const v=t-i*.135;
      if(v<=0||v>=1)continue;
      layer(.95*(1-v*v),()=>{
        c.beginPath();c.arc(x,y,v*r,0,2*PI);
        c.strokeStyle='#ffb43144';c.lineWidth=21;c.stroke();c.strokeStyle=cream;c.lineWidth=5;c.stroke()
      })
    }
  }
  function aerial(n,t){
    if(!field)landscape();
    const load=n===2?ramp(t,.18,.95):1;
    const slip=n===3?ramp(t,.3,.36):n===2?0:1;
    const dist=n===1?64*ramp(t,.3,.95):86*load;
    const shift=x=>n===1?0:Math.sign(x-600)*dist*(slip+(1-slip)*ramp(Math.abs(x-600),0,348));
    const shake=n===3?ramp(t,.3,.33)*(1-ramp(t,.36,.67)):0;
    c.save();c.translate(600+shake*10*sin(t*247),360+shake*7*cos(t*313));
    if(n===0){
      const z=1-ramp(t,0,.78);c.rotate(-.18*z);c.scale(1+z*.76,1+z*.76)
    }
    c.translate(-600,-360);
    for(const x of [-200,600]){
      if(slip===1||dist===0)c.drawImage(field,x+200,0,800,1200,x,shift(x+400)-240,800,1200);
      else for(let u=x;u<x+800;u+=2)c.drawImage(field,u+200,0,2,1200,u,shift(u+1)-240,2,1200)
    }
    if(n>=2)layer((n===2?ramp(t,.04,.18):1-ramp(t,.4,.75))*.77,()=>{
      for(let y=-80;y<=800;y+=80){
        const p=[];for(let x=0;x<=1200;x+=8)p.push([x,y+shift(x)]);
        for(const h of [p.slice(0,75),p.slice(76)]){path(h,ink,5);path(h,cream,2)}
      }
      for(let x=40;x<1200;x+=80)path([[x,0],[x,720]],cream,2)
    });
    seed=319;const seam=[];
    for(let y=-40;y<770;y+=10)seam.push([594+rand()*12,y]);
    path(seam,'#50362760',32);path(seam,ink,15);path(seam,n>=2&&!slip?'#ff8356':sun,5);
    if(n===3)waves(600,355,(t-.31)*1.86,760);
    c.restore();
    if(n===0||n===3)layer(ramp(t,n===0?.4:.62,n===0?.65:.8),()=>{
      const p=[[553,242],[600,242],[600,414],[647,414]];
      path(p,ink,18);path(p,sun,9);
      call('Offset',815,185,600,328,sun)
    });
    if(n===1||n===2)layer(ramp(t,.08,.24),()=>{
      arrow(249,374-dist,-PI/2,187,ice);arrow(951,315+dist,PI/2,187,sun);
      call(n===1?'Fault':'Locked',420,101,600,170,sun)
    })
  }
  function rock(y){
    rect(-20,y,1240,750,grad(y,720,'#b36945','#674052','#25263b'));
    seed=8193;
    const colors=['#e4af6a','#ae5f44','#f4bd74','#703e39','#914757','#b35e51','#6a4251','#3c3248'];
    let depth=y;
    for(let i=0;i<8;i++){
      let h=[19,34,12,51,72,16,78,95][i];
      const p=[];
      for(let x=-20;x<=1220;x+=10)p.push([x,depth+h+(sin(x/89+i*.3)*13+cos(x/181)*17)*(i+1)/8+rand()*4]);
      path([...p,[1220,780],[-20,780]],colors[i]);path(p,'#21192d66',4);depth+=h
    }
    for(let i=0;i<1900;i++)oval(rand()*1200,y+rand()*610,rand()*10,rand()*3,rand()>.5?'#ffc78027':'#1d17252d')
  }
  function sky(){
    rect(0,0,1200,720,grad(0,250,'#54b8d3','#fff0be'));
    oval(928,102,55,55,'#fff5c4');
    for(let i=0;i<3;i++){
      const p=[];
      for(let x=0;x<=1200;x+=15)p.push([x,128+37*i+28*sin(x/79+i)+17*cos(x/39+i)+rand()*11]);
      path([...p,[1200,310],[0,310]],['#78acac','#477f81','#23565b'][i])
    }
  }
  function section(t){
    seed=54;sky();
    for(let i=0;i<76;i++){
      const x=rand()*1200,h=25+rand()*73;
      if(Math.abs(x-600)<90)continue;
      path([[x-21,240],[x,240-h],[x+21,240]],'#16494a');
      path([[x-21,240],[x,240-h],[x,240]],'#33775b')
    }
    rock(240);rect(0,232,1200,11,'#a6ca66');
    const fault=[[600,239],[584,313],[619,386],[600,465],[634,526],[615,638],[653,720]];
    path(fault,ink,21);path(fault,'#e18458',6);
    layer(ramp(t,.08,.17),()=>{
      c.save();c.beginPath();c.rect(0,233,1200,500);c.clip();
      waves(600,465,(t-.48)*1.91,810);c.restore();
      const g=c.createRadialGradient(600,465,5,600,465,116);
      g.addColorStop(0,'#ffdb6c');g.addColorStop(1,'#ff683300');
      rect(480,345,240,240,g);oval(600,465,25,25,sun);oval(600,465,14,14,cream);
      call('Focus',339,523,600,465,sun)
    });
    c.save();c.setLineDash([12,11]);path([[600,465],[600,465-230*ramp(t,.24,.36)]],ice,5);c.restore();
    layer(ramp(t,.36,.42),()=>{
      oval(600,235,21,21,ink);oval(600,235,15,15,ice);
      call('Epicentre',407,99,600,235,ice)
    });
    layer(ramp(t,.57,.69),()=>tag('Seismic waves',930,422))
  }
  function ocean(t){
    rect(0,0,1200,720,grad(0,140,'#71cdda','#ffe5a4'));
    oval(867,81,50,50,cream);
    rect(0,120,1200,600,grad(120,440,'#30cdc9','#11668a','#0d3459'));
    seed=343;
    for(let i=0;i<18;i++){
      const x=rand()*1400;
      path([[x,122],[x+rand()*115,122],[x-100,425],[x-305,425]],'#d6ffff0e')
    }
    for(let i=0;i<120;i++)rect(rand()*1200+8*sin(t*9+i),120+rand()*32,rand()*80,3,'#d1ffff75');
    for(let i=0;i<14;i++){
      const x=112+rand()*202+t*80,y=214+rand()*83+7*sin(t*20+i);
      oval(x,y,16,6,'#13516a');path([[x-13,y],[x-23,y-8],[x-23,y+8]],'#13516a')
    }
    rock(548);
    const v=ramp(t,.25,.65);
    for(let i of [-1,1]){
      c.save();c.beginPath();c.rect(0,428,1200,120*i);c.clip();
      rect(0,308,1200,240,grad(308,548,'#307488','#80b7a5'));
      for(let j=-6;j<=6;j++){
        let x=600+j*137+i*v*92;
        path([[x-j*28,308],[x,428],[x+j*28,548]],'#234f64',26);
        path([[x-j*28-5,308],[x-5,428],[x+j*28-5,548]],'#b2d7bf',10)
      }
      for(let j=0;j<260;j++)oval(rand()*1450-125+i*v*92,308+rand()*240,rand()*7,2,'#0a385c66');
      c.restore();
      layer(ramp(t,.12,.25),()=>arrow(600+i*v*192,428+i*62,i===1?0:PI,230,i===1?sun:ice))
    }
    const seam=[];
    for(let x=0;x<=1200;x+=15)seam.push([x,423+rand()*10]);
    path(seam,ink,17);path(seam,sun,4);
    call('Sea floor',241,602,346,489);call('Water surface',851,215,755,124,ice)
  }
  function compare(t){
    const left=ramp(t,.05,.5),right=ramp(t,.4,.95),rise=ramp(t,.65,1);
    c.save();c.beginPath();c.rect(0,0,600,720);c.clip();
    for(const i of [-1,1]){
      const x=i<0?0:300;
      c.drawImage(field,500+x,240-82*i*left,300,720,x,0,300,720);
      arrow(300+i*128,320+70*i*left,i*PI/2,162,i===1?sun:ice)
    }
    rect(294,0,12,720,ink);rect(298,0,4,720,sun);
    tag('Sliding past',300,85);c.restore();
    c.save();c.beginPath();c.rect(600,0,600,720);c.clip();
    sky();
    for(const i of [-1,1]){
      c.save();c.beginPath();c.rect(900,310,300*i,410);c.clip();
      c.translate(i*right*54,0);rock(323);rect(510,310,700,13,'#a5ce65');
      c.restore()
    }
    for(const i of [-1,1])arrow(900+i*(103+right*74),241,i===1?0:PI,145,i===1?sun:ice);
    const w=4+right*54;
    const p=[[900-w,310],[900-w*.47,401],[900-w*.85,517],[900-2*w,645],[676,720],[1150,720],[900+2*w,645],[900+w*.85,517],[900+w*.47,401],[900+w,310]];
    path(p,'#633b39');c.beginPath();p.forEach(([x,y])=>c.lineTo(x,y));c.clip();
    rect(600,710-390*rise,600,450,grad(320,690,'#ba795a','#a34f43','#c57c54'));
    for(let i=0;i<260;i++)oval(750+rand()*300,710-390*rise+rand()*400,3+rand()*12,4,'#efbe8777');
    c.restore();
    layer(ramp(rise,.36,.75),()=>arrow(900,670-210*rise,-PI/2,124,sun));
    layer(ramp(t,.7,.9),()=>tag('Rising hot rock',900,592));tag('Pulling apart',900,85);rect(595,0,10,720,ink)
  }
  window.scenes??={};
  window.scenes.earthquake=(ctx,scene,t)=>{
    c=ctx;c.save();c.lineCap='round';c.lineJoin='round';seed=23;
    if(scene<=3)aerial(scene,t);
    else if(scene===4)section(t);
    else if(scene===5)ocean(t);
    else {if(!field)landscape();compare(t)}
    c.restore()
  }
})();
