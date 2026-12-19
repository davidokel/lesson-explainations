// Oblique height fields, section faces and time-parametrised melt paths.
(() => {
  const {sin,cos,abs,floor,exp,PI} = Math;
  const clamp = v => Math.max(0, Math.min(1,v));
  function ramp(t,a,b) { const u=clamp((t-a)/(b-a)); return u*u*(3-2*u); }
  function rand(i) { const v=sin(i*17.913+4.32)*42891; return v-floor(v); }
  const lattice=Float32Array.from({length:8192},(_,i)=>rand(i));
  function noise(x,y) {
    const i=floor(x), j=floor(y), k=i+j*721;
    const u=ramp(x-i,0,1), v=ramp(y-j,0,1);
    return (1-v)*(lattice[k&8191]*(1-u)+lattice[(k+1)&8191]*u)+v*(lattice[(k+721)&8191]*(1-u)+lattice[(k+722)&8191]*u);
  }
  function rough(x,y) {
    return noise(x,y)+.5*noise(x*2,y*2)+.25*noise(x*4,y*4)+.13*noise(x*9,y*9)+.08*noise(x*19,y*19)-1;
  }
  let g;
  const ink='#0c2034', gold='#ffda76', ice='#98f6ff';
  function grad(a,b,...colors) {
    const f=g.createLinearGradient(0,a,0,b);
    colors.forEach((c,i)=>f.addColorStop(i/(colors.length-1),c));
    return f;
  }
  function rect(x,y,w,h,color) {g.fillStyle=color;g.fillRect(x,y,w,h);}
  function oval(x,y,w,h,c) {
    g.beginPath();g.ellipse(x,y,w,h,0,0,2*PI);g.fillStyle=c;g.fill();
  }
  function line(p,c,w) {
    g.beginPath();p.forEach(([x,y])=>g.lineTo(x,y));g.strokeStyle=c;g.lineWidth=w;g.stroke();
  }
  function glow(x,y,r,c='#ff5a00') {
    const f=g.createRadialGradient(x,y,0,x,y,r);
    f.addColorStop(0,c+'aa');f.addColorStop(1,c+'00');
    g.save();g.globalCompositeOperation='lighter';oval(x,y,r,r,f);g.restore();
  }
  function label(s,x,y,px,py,c=gold) {
    if(g.poster)return;
    g.font='bold 42px Arial, sans-serif';g.textAlign='center';g.textBaseline='middle';
    const w=g.measureText(s).width+40;
    if(px!==undefined) {
      line([[x,y],[px,py]],ink,8);line([[x,y],[px,py]],c,4);
      oval(px,py,10,10,ink);oval(px,py,6,6,c);
    }
    g.beginPath();g.roundRect(x-w/2,y-34,w,68,12);
    g.fillStyle=grad(y-35,y+35,'#203951','#09182a');g.fill();
    g.strokeStyle=c;g.lineWidth=2;g.stroke();
    g.fillStyle='white';g.fillText(s,x,y+2);
  }
  function arrow(x,y,X,Y,c=ice,w=12) {
    const a=Math.atan2(Y-y,X-x), dx=cos(a)*w,dy=sin(a)*w;
    const head=[[X-dx*1.7-dy*1.3,Y-dy*1.7+dx*1.3],[X,Y],[X-dx*1.7+dy*1.3,Y-dy*1.7-dx*1.3]];
    for(const b of [5,0]) {
      line([[x,y],[X,Y]],b?ink:c,w+b);line(head,b?ink:c,w+b);
    }
  }
  // Static shading is cached. Depth rows are drawn back to front, so nearer
  // ridges occlude the valleys behind them.
  const cache=new Map();
  function layer(key,paint) {
    if(!cache.has(key)) {
      const canvas=document.createElement('canvas');canvas.width=1200;canvas.height=720;
      const prev=g;g=canvas.getContext('2d',{willReadFrequently:true});
      paint();g=prev;cache.set(key,canvas);
    }
    g.drawImage(cache.get(key),0,0);
  }
  function sky(sea) {
    rect(0,0,1200,720,grad(0,sea,'#193456','#6588a0','#ffc599'));
    glow(870,sea-55,210,'#ff9142');oval(870,sea-55,31,31,'#fffac6');
    for(let i=0;i<3;i++) for(let x=0;x<1200;x++) {
      const h=(.6+rough(x/150,i*4+4))*sea*.35*(1-i*.23);
      rect(x,sea-h,1,sea,['#a4969d','#646e81','#445568'][i]);
    }
    rect(0,sea,1200,720,grad(sea,720,'#82b5bd','#1e6782','#093756','#092034'));
    for(let i=0;i<2400;i++) {
      const u=rand(i),x=rand(i+3000)*1200;
      rect(x,sea+(720-sea)*u*u,2+rand(i+800)*(10+u*50),1+u*1.5,
        abs(x-870)<40+100*rand(i+500)?'#ffdb9f66':i%2?'#b2ffff30':'#06182b30');
    }
  }
  function height(x,z,mode) {
    const d=x-600, n=rough(x/93,z/67);
    if(mode==='island') {
      const bank=1-(d/493)**2-((z-235)/229)**2;
      const cone=exp(-abs(d)/128-abs(z-194)/91);
      return bank*78+cone*164+58*n;
    }
    if(mode==='arc') return -20+60*ramp(x,303,480)+130*exp(-abs(x-785)/106-abs(z-84)/55)+n*34;
    return 25+65*exp(-abs(d)/170)-27*exp(-abs(d)/20)+n*35;
  }
  function terrain(mode) {
    const island=mode==='island', base=island?235:110, depth=island?481:149;
    sky(base-15);
    const field=g.getImageData(0,0,1200,720), data=field.data;
    let last=new Float32Array(1200);
    for(let z=0;z<=depth;z++) {
      let left=0;
      for(let x=0;x<1200;x++) {
        const h=height(x,z,mode), sx=h-left, sz=h-last[x];
        last[x]=h;left=h;
        if(h<0)continue;
        const light=clamp((1+sx*.77-sz*.5)/Math.sqrt(2+sx*sx+sz*sz));
        const moss=clamp(.8+sin(x*.02+z*.03)*.3-h*.007-abs(sx)*.22);
        const f=light*(.75+rand(x+z*1200)*.35);
        const rim=h<2?70:0;
        const y=floor(base+z-h);
        for(let j=y;j<Math.min(y+12,base+z+1);j++) {
          const k=(1200*j+x)*4;
          data[k]=25+f*(90+74*moss)+rim;
          data[k+1]=32+f*(78+97*moss)+rim;
          data[k+2]=48+f*(70+12*moss)+rim;
        }
      }
    }
    g.putImageData(field,0,0);
    if(!island) section(mode);
  }
  function slab(x) {return 255+Math.pow(Math.max(0,x-285),1.48)*.026;}
  function section(mode) {
    const arc=mode==='arc';
    rect(0,260,1200,470,grad(260,720,'#804035','#c7693d','#743333'));
    const cut=g.getImageData(0,0,1200,720), data=cut.data;
    for(let x=0;x<1200;x++) {
      const down=slab(x);
      const top=259-Math.max(0,height(x,149,mode));
      const bottom=arc?Math.min(slab(x)+124,357+15*sin(x/151)):top+110+15*sin(x*.014);
      for(let y=floor(top);y<720;y+=2) {
        const sub=arc&&y>=down&&y<=down+110;
        const stone=sub||y<bottom;
        const d=sub?y-down:y-top;
        const n=noise(x/29,y/12)-.5;
        if(!stone&&abs(n)<.22)continue;
        const v=37+18*sin(d*.38+n*2)+13*rand(x+y*1200)+30*n;
        for(let k=(y*1200+x)*4;k<((y+2)*1200+x)*4;k+=4800) {
          if(!stone) {
            data[k]+=28*n;data[k+1]+=20*n;data[k+2]+=12*n;
          } else if(sub&&d<12) {
            data[k]=98;data[k+1]=170;data[k+2]=188;
          } else if(d<5) {
            data[k]=172;data[k+1]=146;data[k+2]=112;
          } else {
            data[k]=v;data[k+1]=v+14;data[k+2]=v+31;
          }
        }
      }
    }
    g.putImageData(cut,0,0);
  }
  function fire(p,w,t) {
    g.save();g.shadowColor='#ff4c06';g.shadowBlur=18;
    line(p,'#e73609',w*1.4);g.shadowBlur=0;
    line(p,'#ff8113',w);line(p,'#ffef79',w*.46);
    g.setLineDash([5,14,23,9]);g.lineDashOffset=-t*480;
    line(p,'#fffed1',w*.22);g.restore();
  }
  function fountain(x,y,k,t,h) {
    if(k<=0)return;
    glow(x,y,Math.min(h,145)*k);glow(x,y-20*k,Math.min(h*.6,62)*k);
    for(let i=0;i<230;i++) {
      const u=(rand(i)+t*(4+rand(i+25)*3))%1;
      const dx=(rand(i+600)-.5)*h*1.7*k;
      const dy=h*k*(.15+.85*rand(i+210));
      const size=(1+rand(i+55)*4)*k;
      const X=x+dx*u, Y=y-dy*4*u*(1-u);
      if(Y>y-u*16)continue;
      line([[X,Y],[X-dx*.018,Y+dy*.072*(1-2*u)]],['#ff5910','#ff9625','#fff0a1'][i%3],size);
    }
    oval(x,y,20*k,7*k,'#fffcb2');
  }
  function iceland(t) {
    const k=ramp(t,.29,.5);
    g.save();g.translate(600,320);g.scale(1+t*.08,1+t*.08);g.translate(-600,-320);
    layer('island',()=>terrain('island'));
    const vent=235+194-height(600,194,'island');
    let trail=[[600,vent]];
    for(let i=0;i<160;i++) {
      const u=i/160;
      trail.push([600+u*(60+55*sin(14*u)+14*cos(31*u))+rand(i)*5,vent+u*307]);
    }
    const n=floor(160*ramp(t,.35,.88));
    if(n>1) {
      for(let j=0;j<n;j+=16) {
        const part=trail.slice(j,Math.min(j+17,n+1));
        fire(part,9+j/10,t);
        glow(...trail[j],26+j*.22);
      }
    }
    for(let i=0;i<75;i++) {
      const u=(rand(i)+t*.8)%1;
      const size=(15+45*u)*k;
      oval(600+u*185+sin(i)*size*.7,vent-u*245,size,size*.87,'rgba(42,36,49,'+(.14*(1-u))+')');
    }
    fountain(600,vent,k,t,129);
    g.restore();
    if(t>.19&&t<.56) {
      spreading(ramp(t,.19,.56),354);
      label('North American plate',275,515,333,409,ice);
      label('Eurasian plate',966,515,880,409,ice);
    } else {
      label('Iceland',178,116,375,336);
      label('Atlantic Ocean',941,615,1149,365,ice);
      if(t<.19)label('Mid-Atlantic Ridge',944,90,609,vent);
    }
  }
  function movingMantle(t) {
    for(let i=0;i<180;i++) {
      const u=(rand(i)+t*.86)%1, x=600+(rand(i+304)-.5)*(340+u*u*500);
      const y=703-u*298;
      const width=5+rand(i+62)*13;
      g.save();g.translate(x,y);g.rotate((x-600)*.004*u);
      oval(0,0,width*.52,width,i%3?'#ffce8266':'#6e2a2c77');
      g.restore();
    }
  }
  function pullApart(t) {
    // Widen just the central 120 pixels. The rest of each plate translates
    // rigidly and the camera stays centred on the same vent.
    const shift=32*ramp(t,0,1);
    const ridge=cache.get('ridge');
    g.drawImage(ridge,0,0,540,720,-shift,0,540,720);
    g.drawImage(ridge,540,0,120,720,540-shift,0,120+shift*2,720);
    g.drawImage(ridge,660,0,540,720,660+shift,0,540,720);
  }
  function spreading(t,y) {
    for(const s of [-1,1]) {
      const x=600+s*(175+87*t);
      arrow(x,y,x+165*s,y);
    }
  }
  function parcel(t) {
    const rise=ramp(t,.22,.63), melt=ramp(t,.66,.87);
    const y=551-184*rise;
    g.save();g.translate(600,y);
    const radius=68;
    g.beginPath();g.arc(0,0,radius,0,PI*2);g.clip();
    rect(-70,-70,140,140,grad(-70,70,'#efac73','#b35531','#76292a'));
    for(let i=0;i<55;i++) {
      const x=rand(i+34)*154-77,Y=rand(i+190)*150-75;
      g.beginPath();
      for(let j=0;j<6;j++)g.lineTo(x+cos(j*PI/3)*(10+rand(i+j)*9),Y+sin(j*PI/3)*12);
      g.fillStyle=['#a64e38','#883b30','#d68148','#b8663d'][i%4];
      g.fill();g.strokeStyle='#f2b27366';g.lineWidth=1.5;g.stroke();
    }
    if(melt>0) {
      for(let i=0;i<12;i++) {
        const x=cos(i*2.4)*Math.sqrt(i)*17,Y=sin(i*2.4)*Math.sqrt(i)*17;
        glow(x,Y,26*melt);oval(x,Y,9*melt,13*melt,'#ff8714');oval(x,Y-2,6*melt,9*melt,'#fff892');
      }
    }
    g.restore();g.beginPath();g.arc(600,y,radius,0,2*PI);g.strokeStyle='#ffefa4';g.lineWidth=5;g.stroke();
    for(let i=0;i<8;i++) {
      const a=i*PI/4;
      if(i%2&&rise>.36)continue;
      const d=140-34*rise;
      arrow(600+d*cos(a),y+d*sin(a),600+83*cos(a),y+83*sin(a),ice,12-rise*5);
    }
    label(rise<.3?'High pressure':'Pressure falls',238,425,600-107,y,ice);
    if(melt>.15)label('Partial melting',954,510,610,y+9);
    else label('Hot solid rock',950,y+42,627,y+18);
  }
  function conduit(t) {
    const vent=259-height(600,149,'ridge');
    const path=[[600,536],[576,489],[611,428],[589,378],[619,321],[592,275],[600,vent]];
    line(path,ink,14);
    line([[619,321],[674,291],[696,249]],'#050f20',8);
    line([[592,275],[544,247],[555,227]],ink,5);
    for(let i=0;i<21;i++) {
      const u=(rand(i)+t*1.45)%1;
      const x=600+(rand(i+80)-.5)*280*(1-u);
      const y=661-144*u;
      glow(x,y,29);oval(x,y,7,12,'#ffdf50');
    }
    const start=ramp(t,0,.22), f=ramp(t,.16,.61)*6;
    glow(600,533,95);oval(600,533,50+start*12,24,'#ff7d12');oval(600,529,38,14,'#fff485');
    const path2=path.slice(0,floor(f)+1);
    if(f<6) {
      const end=path2[path2.length-1];
      path2.push(end.map((v,i)=>v+(path[floor(f)+1][i]-v)*(f-floor(f))));
    }
    fire(path2,17,t);glow(...path2[path2.length-1],47);
    const branch=ramp(t,.44,.49), cold=ramp(t,.48,.57);
    if(branch>0) {
      const p=[[619,321],[619+55*branch,321-30*branch],[619+77*branch,321-72*branch]];
      line(p,'#809098',9);
      g.save();g.globalAlpha=1-cold;fire(p,7,t);g.restore();
    }
    const k=ramp(t,.61,.7);
    if(k>0) {
      // Successive flows cool over one another. The vent stays connected to
      // the earlier conduit as thin layers accumulate around its mouth.
      let tip=vent;
      for(let layer=0;layer<3;layer++) {
        const start=.61+layer*.112, flow=ramp(t,start,start+.125);
        if(flow<=0)break;
        const lift=layer*12+flow*9;
        tip=vent-lift;
        for(const s of [-1,1]) {
          const p=[[600,tip]];
          for(let i=1;i<=flow*(225-44*layer);i++) {
            const x=600+s*i;
            p.push([x,259-height(x,149,'ridge')-lift*(1-i/260)]);
          }
          if(p.length>1) {
            line(p,'#3a2832',15);
            line(p,'#865449',9);
            g.save();g.globalAlpha=1-ramp(t,start+.132,start+.19);fire(p,10,t);g.restore();
          }
        }
      }
      fire([[600,vent],[600,tip]],13,t);
      fountain(600,tip,k,t,124);
    }
    label('Magma',304,530,555,536);
    if(k>.14)label('Lava',920,105,608,vent-32*ramp(t,.61,.94));
    else label(cold>.15?'Cooling magma':'Fractures',919,408,676,289,ice);
  }
  function arc(t) {
    layer('arc',()=>terrain('arc'));
    for(let i=0;i<18;i++) {
      const a=i*62+t*150-150;
      line([[a,slab(a)+6],[a+19,slab(a+19)+6]],'#b3f2fa',5);
    }
    const x=78+t*180;
    arrow(x,294,x+143,slab(x+143)+39);
    const start=545+110*t;
    arrow(start,slab(start)+48,start+116,slab(start+116)+48);
    const water=ramp(t,.415,.59), melt=ramp(t,.81,.94);
    if(water>0) {
      for(let i=0;i<22;i++) {
        const u=(rand(i)+t*1.33)%1;
        const X=666+rand(i+55)*182,Y=slab(X)-6-u*water*(slab(X)-401);
        glow(X,Y,20,'#058cff');oval(X,Y,6*water,10*water,ice);
      }
    }
    if(melt>0) {
      glow(780,407,98*melt);
      for(let i=0;i<18;i++) {
        const X=692+rand(i+35)*163, Y=381+rand(i+5)*57;
        oval(X,Y,9*melt,15*melt,'#ff6b00');oval(X,Y,6*melt,10*melt,'#ffea65');
      }
    }
    label('Oceanic plate',226,124,270,268,ice);
    if(water>.12)label('Water',463,563,713,slab(713)-28,ice);
    if(melt>.14)label('Partial melting',970,297,786,403);
    else if(water>.4)label('Lower melting point',925,285,807,406);
    else label('Mantle',973,440,815,396);
  }
  // Aerial views of the two boundaries. A pale marker bed starts aligned
  // across each seam and records the direction of relative displacement.
  function plate(side,coast) {
    const pixels=g.createImageData(1200,720), data=pixels.data;
    for(let y=0;y<720;y++) for(let x=side===1?0:248;x<(side===1?292:540);x++) {
      const d=side===1?x:540-x;
      const h=rough(x/92,y/134), grain=rand(x+1200*y);
      const slope=rough((x+1)/92,(y+1)/134)-h;
      const value=clamp(.53+3.5*slope+h*.47+grain*.16);
      const shade=.45+.55*ramp(d,3,37+15*sin(y*.039));
      const bed=abs(y-347-19*sin(d*.028)-h*22)<13;
      const k=(1200*y+x)*4;
      data[k]=(bed?230:58+107*value)*shade;
      data[k+1]=(bed?201:80+110*value)*shade;
      data[k+2]=(bed?153:86+63*value)*shade;
      if(coast) {
        const edge=y-(416+48*sin(d/65)+h*76);
        if(edge>0) {
          const surf=clamp(1-edge/63);
          const foam=edge<5?112:0;
          data[k]=14+44*surf+foam+grain*11;
          data[k+1]=74+90*surf+foam+grain*20;
          data[k+2]=112+73*surf+foam+grain*20;
        }
      }
      data[k+3]=255;
    }
    g.putImageData(pixels,0,0);
  }
  function comparison(t,answer) {
    rect(0,0,1200,720,grad(0,720,'#264662','#081729'));
    const drift=ramp(t,.02,.9), gap=ramp(t,.3,.95)*38;
    for(let i=0;i<2;i++) {
      const x=i*600+300;
      g.save();g.beginPath();g.roundRect(x-282,112,564,434,24);g.clip();
      rect(x-282,112,564,434,grad(112,546,'#112135','#394659','#142337'));
      for(const s of [-1,1]) {
        g.save();g.translate(x+(i?s*(gap+2):s*3),i?0:s*99*drift);
        if(s<0)g.translate(-540,0);
        layer((answer?'coast':'rock')+s,()=>plate(s,answer));
        g.restore();
        if(i)arrow(x+s*(78+gap),337,x+s*(186+gap),337);
        else arrow(x+s*96,326-s*66+s*60*drift,x+s*96,326+s*65+s*60*drift);
      }
      if(i&&answer&&t>.55) {
        const k=ramp(t,.55,.7);
        fire([[900,296-133*k],[900,296+111*k]],k*26,t);
        for(let j=0;j<5;j++)fountain(900,200+j*48,k,t+j*.017,53);
      }
      g.restore();
      label(i?'Pulling apart':'Sliding past',x,66);
      if(answer&&t>.59)label(i?'More likely':'Less likely',x,599,undefined,undefined,ice);
    }
  }
  window.scenes=window.scenes||{};
  window.scenes.volcanism=(ctx,scene,t)=>{
    g=ctx;g.save();g.lineJoin='round';g.lineCap='round';
    if(scene===0||scene===6)comparison(t,scene===6);
    else if(scene===1)iceland(t);
    else if(scene===5)arc(t);
    else {
      layer('ridge',()=>terrain('ridge'));
      if(scene===2) {
        pullApart(t);movingMantle(ramp(t,.18,1));spreading(t,264);
        for(const s of [-1,1]) {
          const y=605-ramp(t,.22,.94)*105;
          arrow(600+s*80,y,600+s*85,y-126,gold);
        }
        label('Plates',209,95,314-32*ramp(t,0,1),231,ice);
        label('Solid mantle',952,529,761,445);
      }
      if(scene===3)parcel(t);
      if(scene===4)conduit(t);
    }
    g.restore();
  };
})();
