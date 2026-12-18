// Analytic projectile with equally timed marks. Set gravity=0 for uniform motion.
import {tools,shadow,orbit} from './set.js';
export function flight(T,scene,camera,{object,duration,velocity,start,gravity=9.81,spin=0,radius=.11,marks=10,view,colour=0xffd04c}){
 const [x,y,z]=start,[dx,dy,dz]=velocity;
 const position=t=>[x+t*dx,y+t*dy-.5*gravity*t*t,z+t*dz];
 const {mesh}=tools(T),shade=shadow(T,scene,3.5*radius,2.4*radius);
 const dots=Array.from({length:marks},(_,i)=>{
  const point=position(duration*i/marks);
  const dot=mesh(scene,new T.SphereGeometry(radius*.185,16,12),new T.MeshBasicMaterial({color:colour}),...point);
  mesh(dot,new T.SphereGeometry(radius*.259,16,12),new T.MeshBasicMaterial({side:T.BackSide,color:0x10203d}));
  return dot
 });
 return (_,u)=>{
  const t=u*duration,[x,y,z]=position(t);
  object.position.set(x,y,z);
  object.rotation.z=spin*t;
  shade(x,y-radius,z);
  dots.forEach((p,i)=>p.visible=i/marks<u-.045);
  orbit(camera,...(typeof view==='function'?view(u):view));
 };
}
