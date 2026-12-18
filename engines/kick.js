import {tools,pitch,shadow,ease,orbit,random} from './kit/set.js';
import {football,boot} from './kit/sport.js';
export function build(T,scene,camera){
 pitch(T,scene);
 const {mesh,add}=tools(T),rng=random(),ball=football(T,scene),shade=shadow(T,scene,.39,.24);
 function leg(x,z){
  const pivot=add(scene,new T.Group(),x,.51,z),foot=boot(T,pivot);
  foot.position.y=-.51;
  const sock=new T.LatheGeometry([[.038,.11],[.041,.145],[.032,.18],[.039,.245],[.054,.345],[.055,.399],[.052,.433],[.041,.455],[.046,.54],[.079,.82]].map(p=>new T.Vector2(...p)),48);
  mesh(pivot,sock,0xf1f4fc,0,-.51,0);
  for(const y of [.362,.39,.415])mesh(pivot,new T.CylinderGeometry(.056,.056,.015,48),y===.39?0xff5324:0x16234c,0,y-.51,0);
  const dark=shadow(T,scene,.56,.24);
  return a=>{pivot.rotation.z=a;foot.rotation.z=-a*.83;dark(x+.08+.44*Math.sin(a),.44*(1-Math.cos(a)),z)}
 }
 const swing=leg(0,0);leg(-.165,-.21)(.025);
 const flecks=Array.from({length:40},()=>[mesh(scene,new T.BoxGeometry(.003,.014,.003),rng()>.4?0x81c843:0xdcab49),rng(),rng(),rng()]);
 return(t,u)=>{
  const f=u-.38;
  const a=f<0?-.52+.52*(u/.38)**2:.62*Math.sin(Math.min(1,f/.62)*Math.PI*.71);
  swing(a);
  const d=Math.max(0,f);
  ball.position.set(.311+1.53*d,.116+.84*d-.76*d*d,.028+.14*d);
  ball.rotation.set(.5,-.42,-.2-5*d);
  shade(ball.position.x,ball.position.y-.116,ball.position.z);
  flecks.forEach(([m,i,j,k])=>{
   m.visible=f>0;m.position.set(.18+d*(.6+i),.02+d*(1+j)-4*d*d,(k-.5)*d);
   m.rotation.z=22*d+i*7;
  });
  orbit(camera,[.11+d*.77,.228+d*.23,0],.95+.50*d,.14-.4*ease(u),.085);
 }
}
