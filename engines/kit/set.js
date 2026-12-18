// World space is metres, Y up. Seeded details stay put during camera moves.
export function random(seed=45){return ()=> (seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296}
export const ease=u=>{u=Math.min(1,Math.max(0,u));return u*u*(3-2*u)}
export function tools(T){
 const add=(p,o,x=0,y=0,z=0)=>{p.add(o);o.position.set(x,y,z);return o};
 const material=(color,roughness=.59)=>new T.MeshStandardMaterial({color,roughness});
 const mesh=(p,g,c,...xyz)=>add(p,new T.Mesh(g,c.isMaterial?c:material(c)),...xyz);
 const oval=(p,c,x,y,z,w,h,d)=>{const obj=mesh(p,new T.SphereGeometry(1,32,20),c,x,y,z);obj.scale.set(w,h,d);return obj};
 const line=(p,c,r,...points)=>mesh(p,new T.TubeGeometry(new T.CatmullRomCurve3(points.map(v=>new T.Vector3(...v))),24,r,8),c);
 return {add,mesh,material,oval,line};
}
export function light(T,scene,{sun=0xffe3ac,sky=0xe5f4ff,ground=0x817091}={}){
 const {add}=tools(T);
 add(scene,new T.HemisphereLight(sky,ground,1.65));
 add(scene,new T.DirectionalLight(sun,2.5),-3,5,3);
 add(scene,new T.DirectionalLight(0xffdf90,3.1),3,2,-4);
}
export function shadow(T,scene,w,h){
 const canvas=document.createElement('canvas');canvas.width=canvas.height=128;
 const ctx=canvas.getContext('2d'),g=ctx.createRadialGradient(64,64,0,64,64,64);
 g.addColorStop(0,'#031524ed');g.addColorStop(.53,'#02163099');g.addColorStop(1,'#06153000');
 ctx.fillStyle=g;ctx.fillRect(0,0,128,128);
 const m=new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas),transparent:true,depthWrite:false});
 const obj=tools(T).mesh(scene,new T.PlaneGeometry(w,h),m);
 obj.rotation.x=-Math.PI/2;
 return (x,y,z)=>{obj.position.set(x,.004,z);obj.material.opacity=.94/(1+4*y);obj.scale.setScalar(1+y)};
}
export function orbit(camera,target,radius,angle,elevation){
 const [x,y,z]=target;
 camera.position.set(x+radius*Math.sin(angle)*Math.cos(elevation),y+radius*Math.sin(elevation),z+radius*Math.cos(angle)*Math.cos(elevation));
 camera.lookAt(x,y,z);
}
export function pitch(T,scene){
 const {mesh,add,oval}=tools(T),rng=random();
 light(T,scene,{ground:0x849985});
 scene.background=new T.Color(0xffdfac);scene.fog=new T.FogExp2(0xffe3c2,.245);
 const floor=mesh(scene,new T.PlaneGeometry(30,30),0x328653);floor.rotation.x=-Math.PI/2;
 const stripe=mesh(scene,new T.PlaneGeometry(20,.05),0xfff7e0,0,.001,-.43);stripe.rotation.x=-Math.PI/2;
 const points=[],colors=[],col=new T.Color();
 for(let i=0;i<31000;i++){
  const x=rng()*3-1,z=rng()*2-1.5,h=.006+.012*rng();
  points.push(x-.002,0,z,x+.002,0,z,x+.008*rng(),h,z-.003);
  col.setHex([0x135946,0x358e45,0x71b748,0xbeda4f,0x47a95b][i%5]);
  if(Math.abs(z+.43)<.025)col.setHex(0xfff9cf);
  for(let j=0;j<3;j++)colors.push(...col.clone().multiplyScalar(j<2?.32:1.3).toArray());
 }
 const grass=new T.BufferGeometry();
 grass.setAttribute('position',new T.Float32BufferAttribute(points,3));grass.setAttribute('color',new T.Float32BufferAttribute(colors,3));
 mesh(scene,grass,new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true}));
 for(let i=0;i<32;i++)oval(scene,i%2?0x104658:0x236457,rng()*14-7,.24,-3.6-rng(),.76,.6+rng()*.44,.6);
 for(let k=0;k<3;k++){
  const stand=mesh(scene,new T.CylinderGeometry(2.45,2.18,.215,64,1,true),new T.MeshBasicMaterial({color:[0x174d61,0x225465,0x164257][k],side:T.DoubleSide}),0,.11+.215*k,0);
  stand.scale.x=1.4;
 }
 const seats=new T.BufferGeometry(),crowd=[];
 for(let i=0;i<2700;i++){
   const a=rng()*Math.PI*2;crowd.push(Math.sin(a)*2.94,.08+rng()*.55,Math.cos(a)*2.06);
 }
 seats.setAttribute('position',new T.Float32BufferAttribute(crowd,3));
 add(scene,new T.Points(seats,new T.PointsMaterial({color:0xffead6,size:.024,transparent:true,opacity:.54})));
 for(const x of [-1.3,1.15]){
  mesh(scene,new T.CylinderGeometry(.012,.02,1.1),0x3e4d68,x,.55,-1.67);
  for(let j=0;j<10;j++)oval(scene,new T.MeshBasicMaterial({color:0xfff8dc}),x+(j%5-2)*.067,1.1+Math.floor(j/5)*.058,-1.65,.029,.025,.025)
 }
}
