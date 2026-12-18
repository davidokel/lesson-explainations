// One fixed simulation drives the ball, time cursor and plot. No wall clock.
import {Application, Graphics} from 'pixi.js';
import {scaleLinear,select,line} from 'd3';
import Matter from 'matter-js';
import {easeOutSine} from '@motion-canvas/core/lib/tweening/timingFunctions';

const sim=Matter.Engine.create();
sim.gravity.y=.68;
const ball=Matter.Bodies.circle(148,95,32,{restitution:.84,frictionAir:0});
Matter.Composite.add(sim.world,[ball,Matter.Bodies.rectangle(148,414,218,32,{isStatic:true})]);
const samples=[];
for(let i=0;i<=480;i++){
  samples.push({t:i/120,h:Math.max(0,366-ball.position.y)});
  Matter.Engine.update(sim,1000/120);
}
const app=new Application();
await app.init({width:960,height:480,autoStart:false,antialias:true,backgroundAlpha:0,preserveDrawingBuffer:true});
document.body.appendChild(app.canvas);
const marker=new Graphics().circle(0,0,32).fill(0xff8664)
  .circle(-9,-12,9).fill(0xffdbc1);
app.stage.addChild(marker);
const svg=select('svg');
const x=scaleLinear([0,4],[335,912]), y=scaleLinear([0,271],[366,95]);
const path=line().x(p=>x(p.t)).y(p=>y(p.h));
const title=svg.append('text').attr('x',44).attr('y',49).text('Follow the height of the ball');
svg.append('path').attr('d','M39 400 H258 M335 76 V366 H912').attr('stroke','#9cc7d9').attr('stroke-width',5).attr('fill','none');
for(let t=0;t<=4;t++)svg.append('text').attr('x',x(t)-8).attr('y',405).text(t);
svg.append('text').attr('x',553).attr('y',452).text('Time (seconds)');
svg.append('text').attr('x',354).attr('y',82).text('Height above floor');
const trace=svg.append('path').attr('stroke','#82f3bf').attr('stroke-width',6).attr('fill','none');
const guide=svg.append('line').attr('stroke','#ffdc78').attr('stroke-dasharray','7 8').attr('stroke-width',3).attr('x1',148);
const current=svg.append('circle').attr('r',11).attr('fill','#ff8664');
window.draw=t=>{
  const i=Math.round(t*120), p=samples[i];
  marker.position.set(148,y(p.h));
  guide.attr('x2',x(t)).attr('y1',y(p.h)).attr('y2',y(p.h));
  trace.attr('d',path(samples.slice(0,i+1)));
  current.attr('cx',x(t)).attr('cy',y(p.h));
  title.attr('opacity',easeOutSine(Math.min(1,t*3),.4,1));
  app.render();
};
