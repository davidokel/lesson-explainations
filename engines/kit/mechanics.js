// Bench instruments. Metres, seconds, radians. The camera faces the XY plane.
import {tools,light,orbit,ease} from './set.js';

const tau=2*Math.PI;
const steel=0xc1d1df, ink=0x102337, chalk=0xfff5d8;
function bench(T,scene){
 const {mesh,add}=tools(T);
 light(T,scene,{ground:0x7783a2});
 const alloy=color=>new T.MeshStandardMaterial({color,metalness:.32,roughness:.29});
 function disk(parent,color,r,h,x,y,z){
  const part=mesh(parent,new T.CylinderGeometry(r,r,h,64),alloy(color),x,y,z);
  part.rotation.x=Math.PI/2;
  return part;
 }
 function bearing(parent,r,z){
  disk(parent,ink,r,.09,0,0,z);
  disk(parent,steel,r*.79,.052,0,0,z+.055);
  disk(parent,ink,r*.44,.028,0,0,z+.09);
  mesh(parent,new T.BoxGeometry(r*.59,r*.12,.01),steel,0,0,z+.105);
 }
 mesh(scene,new T.PlaneGeometry(15,10),0x152c43,0,0,-.38);
 const grid=new T.GridHelper(16,64,0x213e54,0x213e54);
 add(scene,grid,0,0,-.375).rotation.x=Math.PI/2;
 // Soft contact shadows, also available in headless geometry checks.
 function shade(parent,x,y,r){
  const geometry=new T.CircleGeometry(r,80);
  const alpha=Array(geometry.attributes.position.count*4).fill(0);
  alpha[3]=.93;
  geometry.setAttribute('color',new T.Float32BufferAttribute(alpha,4));
  mesh(parent,geometry,new T.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false}),x+.04,y-.06,-.36);
 }
 return {mesh,add,alloy,disk,bearing,shade};
}

// Standard full-depth 20° involute. Half a tooth at the pitch circle.
// Extend the flanks radially from the base circle down to the root.
export function toothProfile(T,teeth,module){
 const pitch=module*teeth/2, pressure=Math.PI/9;
 const base=pitch*Math.cos(pressure),root=pitch-1.25*module,tip=pitch+module;
 const involute=a=>Math.tan(a)-a;
 const half=Math.PI/(2*teeth)+involute(pressure);
 const shape=new T.Shape();
 for(let i=0;i<teeth;i++){
  function vertex(radius,side){
   const roll=Math.acos(Math.min(1,base/radius));
   const a=i*tau/teeth+side*(half-involute(roll));
   const point=[radius*Math.cos(a),radius*Math.sin(a)];
   if(!i&&side<0&&radius===root)shape.moveTo(...point);
   else shape.lineTo(...point);
  }
  vertex(root,-1);
  const start=Math.max(root,base);
  for(let j=0;j<=8;j++)vertex(start+(tip-start)*j/8,-1);
  for(let j=8;j>=0;j--)vertex(start+(tip-start)*j/8,1);
  vertex(root,1);
 }
 shape.closePath();
 return shape;
}

export function gears(T,scene,camera,{
 driver=36,follower=18,module=.08,period=4,colors=[0x20beb6,0xff933b]
}={}){
 const {mesh,add,disk,bearing,shade,alloy}=bench(T,scene);
 const a=driver*module/2,b=follower*module/2;
 function wheel(teeth,r,x,color){
  const group=add(scene,new T.Group(),x);
  shade(scene,x,0,r*1.27);
  disk(scene,ink,.14,.36,x,0,-.20);
  const shape=toothProfile(T,teeth,module);
  for(let i=0;i<6;i++){
   const hole=new T.Path(),angle=tau*i/6;
   hole.absarc(r*.55*Math.cos(angle),r*.55*Math.sin(angle),r*.193,0,tau,true);
   shape.holes.push(hole);
  }
  const plate=new T.ExtrudeGeometry(shape,{depth:.16,bevelSize:0,bevelThickness:.008,bevelSegments:1});
  add(group,new T.Mesh(plate,[alloy(color),alloy(new T.Color(color).multiplyScalar(.53))]),0,0,-.08);
  mesh(group,new T.TorusGeometry(.799*r,.012,8,128),alloy(steel),0,0,.089);
  disk(group,color,r*.305,.075,0,0,.12);
  bearing(group,r*.225,.17);
  // One painted spoke makes full revolutions countable.
  mesh(group,new T.BoxGeometry(.124*r,.46*r,.012),chalk,0,.55*r,.095);
  disk(group,chalk,.062*r,.018,0,.767*r,.095);
  return group;
 }
 const large=wheel(driver,a,-b,colors[0]),small=wheel(follower,b,a,colors[1]);
 // Centre a gap opposite the driver's first tooth at time zero.
 const phase=Math.PI-(2*Math.floor(follower/2)+1)*Math.PI/follower;
 return (t,u)=>{
  large.rotation.z=-tau*t/period;
  small.rotation.z=phase-large.rotation.z*driver/follower;
  orbit(camera,[0,-a*.09,0],Math.max(a,b)*3.66,.39*(1-ease(u*2)),.16*(1-ease(u*2)));
 };
}

// Solve the nonlinear pendulum equation from rest using velocity Verlet.
// Integrate from zero for every sample so seeks reproduce the same pose.
export function swing(t,length,release,gravity=9.81){
 const n=Math.ceil(t*480),h=t/Math.max(n,1);
 let theta=release,v=0;
 for(let i=0;i<n;i++){
  v-=h*gravity*Math.sin(theta)/(2*length);
  theta+=v*h;
  v-=h*gravity*Math.sin(theta)/(2*length);
 }
 return theta;
}

export function pendulum(T,scene,camera,{
 length=1.5,release=-55*Math.PI/180,gravity=9.81,color=0xff9833
}={}){
 const {mesh,add,alloy,disk,bearing,shade}=bench(T,scene);
 const pivot=add(scene,new T.Group(),0,length*.5);
 const amplitude=Math.abs(release);
 disk(pivot,ink,.155,.5,0,0,-.125);
 bearing(pivot,.132,.118);
 const guide=new T.MeshBasicMaterial({color:0x65cfcb});
 const arc=new T.RingGeometry(length-.009,length+.009,128,1,-Math.PI/2-amplitude,2*amplitude);
 mesh(pivot,arc,guide,0,0,-.005);
 for(let i=-1;i<=1;i++){
  const angle=i*amplitude;
  for(let j=2;j<=9;j++){
   const d=length*j/11;
   const dash=mesh(pivot,new T.BoxGeometry(.012,length*.045,.01),i?0x577889:chalk,d*Math.sin(angle),-d*Math.cos(angle),-.01);
   dash.rotation.z=angle;
  }
  mesh(pivot,new T.TorusGeometry(.16,.012,8,64),i?guide:chalk,length*Math.sin(angle),-length*Math.cos(angle),-.005);
 }
 const arm=add(pivot,new T.Group());
 mesh(arm,new T.CylinderGeometry(.017,.017,length,24),alloy(steel),0,-length/2,0);
 mesh(arm,new T.CylinderGeometry(.045,.055,.093,32),alloy(ink),0,.17-length,0);
 mesh(arm,new T.SphereGeometry(.16,64,40),alloy(color),0,-length,0);
 mesh(arm,new T.TorusGeometry(.157,.009,12,64),alloy(chalk),0,-length,0).rotation.x=Math.PI/2;
 shade(arm,0,-length,.33);
 orbit(camera,[0,-length*.04,0],length*2.08,0,0);
 return t=>{arm.rotation.z=swing(t,length,release,gravity)};
}
