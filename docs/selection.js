// Field study. All movement is derived from local scene time so seeking is lossless.
(() => {
  const tau = Math.PI * 2, {sin,cos,abs} = Math;
  const ease = (x,a=0,b=1) => {
    const f=Math.min(1,Math.max(0,(x-a)/(b-a)));
    return f*f*(3-2*f);
  };
  function random(seed) {
    return () => (seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296;
  }
  function layer(w,h,paint) {
    const canvas=document.createElement("canvas");
    canvas.width=w; canvas.height=h;
    paint(canvas.getContext("2d"));
    return canvas;
  }
  function shape(c,d,fill,line,width=1) {
    const p=new Path2D(d);
    if(fill){c.fillStyle=fill;c.fill(p)}
    if(line){c.lineWidth=width;c.strokeStyle=line;c.stroke(p)}
    return p;
  }
  function oval(c,x,y,w,h,col,r=0) {
    c.fillStyle=col;c.beginPath();c.ellipse(x,y,w,h,r,0,tau);c.fill();
  }
  function wash(c,x,y,u,v,...colors){
    const g=c.createLinearGradient(x,y,u,v);
    colors.forEach((col,i)=>g.addColorStop(i/(colors.length-1),col));
    return g;
  }

  // The same fissures and lichen remain in register as the surface darkens.
  let wood;
  function forest() {
    const rand=random(373);
    const field=Float32Array.from({length:65536},rand);
    function noise(x,y) {
      let i=Math.floor(x),j=Math.floor(y);
      x=ease(x-i);y=ease(y-j);
      const k=i+j*256;
      return (field[k&65535]*(1-x)+field[(k+1)&65535]*x)*(1-y)
        +(field[(k+256)&65535]*(1-x)+field[(k+257)&65535]*x)*y;
    }
    const woods=layer(1200,720,c=>{
      c.fillStyle=wash(c,0,0,350,720,'#ffd591','#70b799','#183f40','#0e2935');
      c.fillRect(0,0,1200,720);
      for(let i=0;i<95;i++){
        const x=rand()*1200;
        oval(c,x,350,rand()*39,665,'#122d3433',rand()*.45-.2);
      }
      for(let i=0;i<520;i++){
        const x=rand()*1200,y=rand()*720,r=rand()*50;
        oval(c,x,y,r,r,rand()<.5?'#ffeb962e':'#8be6cc25');
      }
    });
    const layers=[0,1].map(()=>layer(1200,720,c=>{
      c.filter='blur(9px)';c.drawImage(woods,-24,-24,1248,768);
    }));
    const surfaces=layers.map(el=>el.getContext('2d').getImageData(0,0,1200,720));
    for(let y=0;y<720;y++){
      const edge=88+17*sin(y*.007)+10*noise(4,y*.024)+6*rand();
      let last=0;
      for(let x=0;x<1200;x++){
        if(x<edge||x>1208-edge)continue;
        const u=x+78*noise(x/210,y/210)+21*noise(x/72,y/92)+6*noise(x/9,y/15)+2*rand();
        const a=noise(u/41,y/122),b=noise(u/11,y/57),d=noise(u/5,y/16);
        const fissure=ease(a*.45+b*.4+d*.15,.35,.24);
        const lichen=ease(noise(x/36,y/38)+noise(x/7,y/7)*.34+rand()*.12,.77,.88);
        const relief=(a-.5)*50+(b-.5)*33+(d-.5)*25-fissure*65+lichen*22;
        const value=relief+(relief-last)*.5+(rand()-.5)*30;
        last=relief;
        const light=1.02-.46*((x-530)/550)**4-.16*y/720;
        const k=(x+y*1200)*4;
        const p=surfaces[0].data,q=surfaces[1].data;
        p[k]=(195+value)*light;p[k+1]=(186+value+lichen*6)*light;p[k+2]=(164+value+lichen*11)*light;
        q[k]=(61+value*.54)*light;q[k+1]=(60+value*.6)*light;q[k+2]=(57+value*.62)*light+6;
      }
    }
    layers.forEach((l,i)=>l.getContext('2d').putImageData(surfaces[i],0,0));
    return layers;
  }

  function wing(dark) {
    return layer(360,390,c=>{
      c.scale(3,3);c.translate(2,54);
      const rand=random(87);
      const ink=dark?'#17191d':'#564533',cream=dark?'#968570':'#fff8da';
      const base=wash(c,6,68,60,-30,...(dark?['#15191e','#48403d','#29292d','#605652']:['#817466','#fff5d4','#d8caae','#fffde3']));
      for(const d of ['M2 -8L67 29Q49 78 11 58L2 49Z','M1 -24C39 -25 88 4 108 25Q103 38 96 39Q91 47 83 46Q78 53 67 51Q59 56 52 53Q40 56 5 18Z']){
        c.save();
        c.clip(shape(c,d,base,ink,2));
        for(let j=0;j<11;j++){
          const x=108-j*10;
          shape(c,'M4 -20 Q42 -3 '+x+' '+(33+j*4),null,'#37271c63',1);
        }
        for(let j=0;j<6;j++){
          let p='';
          for(let k=0;k<=32;k++){
            const x=12+12*j+sin(k*.5)*4+rand()*5-k*.55;
            p+=(k?'L':'M')+x+' '+(k*3-30);
          }
          shape(c,p,null,j%2?ink:cream,1+rand()*2.8);
        }
        for(let i=0;i<2000;i++){
          const x=rand()*110,y=rand()*96-30;
          const size=.22+rand()**5*1.7;
          oval(c,x,y,size,size*.72,rand()<.62?ink:cream,rand()*2);
        }
        for(let i=0;i<7;i++)oval(c,100-i*8,31+sin(i*.28)*16,2,3,ink,.65);
        oval(c,40,2,3.8,2.6,ink);oval(c,40,2,1.6,1,cream);
        c.restore();
      }
    });
  }
  const wings=[];
  function moth(c,x,y,angle,dark,size,spread=1){
    const i=+dark;
    wings[i] ||= wing(dark);
    c.save();c.translate(x,y);c.rotate(angle);c.scale(size,size);
    const ink=dark?'#131419':'#443329',fur=dark?'#625852':'#efe1bd';
    for(const side of [-1,1]){
      c.save();c.scale(side,1);
      shape(c,'M3 -24 Q11 -47 28 -51 M6 -19 L24 -27 L35 -22 M4 -12 L32 -7 L47 5',null,ink,1.7);
      c.scale(spread,1);
      c.shadowColor='#0d0b09ac';c.shadowBlur=6*size;c.shadowOffsetY=5*size;
      c.drawImage(wings[i],-2,-54,120,130);
      c.restore();
    }
    oval(c,0,13,8,39,ink);
    for(let j=0;j<9;j++) oval(c,0,43-j*5,5+j*.35,4,fur);
    oval(c,0,-10,11,18,ink);oval(c,-1,-12,9,16,fur);
    oval(c,0,-27,8,7,ink);
    for(let j=0;j<42;j++)oval(c,sin(j*3)*8,-24+j*.58,1,3,j%3?fur:ink,sin(j));
    c.restore();
  }
  // Great tit, with the local origin at the tip of the beak.
  function bird(c,x,y,side,f){
    c.save();c.translate(x,y);c.scale(side,1);c.rotate(-.18);
    const ink='#101c29',slate='#426581';
    shape(c,'M209 27L367 75L342 90L181 62Z',ink);
    shape(c,'M213 35L364 75L239 57Z',slate);
    shape(c,'M62 8 Q110 -65 251 35 Q174 110 62 43Z',wash(c,150,-33,155,77,'#80914a','#acb953','#ffdd52','#d78e29'));
    shape(c,'M72 24 Q110 67 203 62Q128 84 76 50Z',ink);
    oval(c,75,-2,50,53,ink);
    shape(c,'M43 1Q89 -20 104 10Q96 46 52 22Z','#fff9dc');
    shape(c,'M0 0L33 -16L45 4Z',ink);
    shape(c,'M0 0L33 -15L36 -7Z','#82959d');
    oval(c,55,-15,10,10,'#576974');oval(c,55,-15,9,9,'#050913');oval(c,52,-18,3,3,'white');
    c.translate(139,0);c.rotate(-.38+.75*sin(f*12));
    for(let i=0;i<9;i++){
      c.rotate(.117);
      oval(c,78-i*5,-68,102-i*5,14,ink,-.43);
      oval(c,83-i*5,-72,97-i*5,10,slate,-.43);
      oval(c,70-i*5,-68,5,12,'#f4f4dc',-.43);
    }
    shape(c,'M-27 3Q-11 -83 96 -73Q109 -14 80 22Q9 53 -27 3',wash(c,0,-70,0,35,'#94b8bf','#426581','#193149'));
    for(let i=0;i<6;i++)oval(c,40+i*5,-38+i*10,26,5,'#bedde156',-.35);
    c.restore();
  }

  function label(c,x,y,text,alpha){
    if(alpha<=0)return;
    c.save();c.globalAlpha*=alpha;c.font='bold 43px sans-serif';
    c.textAlign='center';c.textBaseline='middle';
    const width=c.measureText(text).width+56;
    c.fillStyle='#101f26ee';c.beginPath();c.roundRect(x-width/2,y-36,width,72,36);c.fill();
    c.fillStyle='#fff4cf';c.fillText(text,x,y+2);c.restore();
  }
  function ring(c,x,y,r,t) {
    if(!t)return;
    c.save();c.lineCap='round';c.beginPath();c.arc(x,y,r,-2,-2+t*tau);
    c.strokeStyle='#132327ba';c.lineWidth=10;c.stroke();
    c.strokeStyle='#ffce57';c.lineWidth=6;c.stroke();c.restore();
  }
  const group=[
    [251,176,-.42],[485,140,.14],[706,185,-.33],[942,148,.36],
    [241,406,.28],[467,373,-.38],[722,414,.36],[949,373,-.23]
  ];
  const prey=[3,0,6,5];
  const darkAt=(i,later)=>i===1||i===7||(later&&(i===0||i===6));
  // Each quadrant is one family. Change generations between the two poses.
  function offspring(c,t){
    [1,2,4,7].forEach((parent,j)=>{
      const [x,y,a]=group[parent],dark=darkAt(parent,false);
      const first=2*j;
      const mx=(group[first][0]+group[first+1][0])/2;
      const my=(group[first][1]+group[first+1][1])/2;
      const travel=ease(t,.02,.24);
      c.save();
      c.globalAlpha=1-ease(t,.28,.42);
      moth(c,x+(mx-x)*travel,y+(my-y)*travel,a,dark,.92,1-.4*sin(travel*tau*2)**2);
      c.restore();
      const f=ease(t,.39,.73);
      if(!f)return;
      for(let i=first;i<=first+1;i++){
        const [u,v,r]=group[i];
        c.save();
        c.globalAlpha=ease(t,.39,.48);
        moth(c,mx+(u-mx)*(.4+.6*f),my+(v-my)*f,r,dark,.32+.6*f,1-.62*sin(f*tau*3)**2);
        c.restore();
      }
    });
    label(c,600,576,'4 pale   ·   4 dark',ease(t,.73,.85));
  }
  function compare(c,t){
    c.fillStyle='#192e31';c.fillRect(0,0,1200,720);
    for(let j=0;j<2;j++){
      c.save();const x=303+j*594;
      c.globalAlpha=j?ease(t,.26,.5):1;
      c.beginPath();c.roundRect(x-272,32,544,600,30);c.clip();
      c.drawImage(wood[1],250,0,670,720,x-272,32,544,600);
      label(c,x,98,'Generation '+(j+1),1);
      for(let i=0;i<8;i++){
        const u=x+[ -166,0,166,-83,83,-166,0,166 ][i],v=i<3?211:i<5?333:455;
        const dark=i<(j+1)*2;
        moth(c,u,v,group[i][2],dark,.625);
        if(dark)ring(c,u,v,71,ease(t,.52+j*.19,.69+j*.19));
      }
      label(c,x,567,(j?4:2)+' of 8 dark',1);
      c.restore();
    }
  }
  window.scenes ||= {};
  window.scenes.selection=(c,s,t)=>{
    wood ||= forest();
    c.save();
    if(s===5){compare(c,t);c.restore();return}
    if(s===0){
      c.translate(600,320);c.scale(1+t*.07,1+t*.07);c.translate(-600,-320);
    }
    const darkness=s===1?0:s===2?ease(t,.15,.7):s===6?1-ease(t,.1,.5):1;
    c.drawImage(wood[0],0,0);
    c.globalAlpha=darkness;c.drawImage(wood[1],0,0);c.globalAlpha=1;
    if(s===0){
      moth(c,363,252,-.32,false,1.87,1-.12*sin(9*t)**8);
      moth(c,808,369,.3,true,1.82,1-.25*ease(t,.65,.75)*sin((t-.65)*14)**2);
      ring(c,808,369,215,ease(t,.61,.8));
    } else if(s===4){
      offspring(c,t);
    } else {
      let hunter;
      group.forEach(([x,y,a],i)=>{
        const k=prey.indexOf(i),dark=darkAt(i,s>=4);
        let spread=1-.055*sin(i+6*t)**16;
        if(k>=0&&s===3){
          const u=(t-.17-.2*k)/.092,side=x<600?-1:1;
          if(abs(u)<1){
            const bx=x+side*u*u*865,by=y+u*146;
            hunter=()=>bird(c,bx,by,side,u);
            if(u>=0){x=bx;y=by;a+=u*3;spread=1-.6*ease(u,0,.38)}
          }else if(u>0)return;
        }
        moth(c,x,y,a,dark,.92,spread);
      });
      if(hunter)hunter();
      if(s===6)ring(c,706,185,108,ease(t,.76,.92));
      const alpha=s===1?ease(t,.3,.5):s===2?1:s===3?ease(t,.84,.93):0;
      label(c,600,576,s<=2?'6 pale   ·   2 dark':'2 pale   ·   2 dark',alpha);
    }
    c.restore();
  };
  window.scenes.selection.art={forest:()=>wood ||= forest(),moth};
})();
