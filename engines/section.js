import {crags,noise,grid,mix,smooth} from './landscape.js';
import {lighting,shadows,bloom} from './kit/lighting.js';
export function build(T,scene,camera,renderer){
 const C=c=>new T.Color(c),w=12,depth=7,steps=120;
 // Same height function on the top surface and every exposed edge.
 function ridge(x,z){
  const r=Math.hypot(x-.4*Math.sin(z*1.3),z*.8);
  const f=Math.exp(-.38*Math.max(0,r-.55));
  return .16+1.72*f-.5*Math.max(0,1-r/.5)+.47*crags(x*2,z*2)-.07*Math.abs(x);
 }
 function tint(x,z,y){
  const n=crags(x*1.4,z*1.4)+.24*noise(x*15,z*15);
  let c=C(0x283a4b).lerp(C(0x93a075),smooth(.32+n*1.6));
  if(y<.12)c.lerp(C(0x11668a),smooth((.14-y)*5));
  if(y+n*.4>1.52)c.lerp(C(0xff6538),.72);
  return c;
 }
 const geo=grid(T,w,depth,steps,66,(x,z)=>{
   const y=ridge(x,z);return [y,tint(x,z,y)];
 });
 const land=new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,flatShading:true,roughness:.85,side:T.DoubleSide}));
 scene.add(land);
 const water=new T.Mesh(new T.PlaneGeometry(w,depth),new T.MeshStandardMaterial({color:0x2aa6d0,transparent:true,opacity:.78,roughness:.12,metalness:.05}));
 water.rotation.x=-Math.PI/2;water.position.y=.08;scene.add(water);
 const slices=48;
 function edge(side){
  const g=new T.PlaneGeometry(w,4,steps,slices);
  const positions=g.attributes.position;
  const colour=new T.BufferAttribute(new Float32Array(positions.count*3),3);g.setAttribute('color',colour);
  const obj=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:.9,side:T.DoubleSide}));scene.add(obj);
  for(let j=0;j<=slices;j++)for(let i=0;i<=steps;i++){
    const k=j*(steps+1)+i,f=j/slices;
    const a=i/steps,x=side?side*6:(a-.5)*w,z=side?(a-.5)*depth:0;
    const y=mix(Math.max(.08,ridge(x,z)),-4.5,f);
    positions.setXYZ(k,x,y,z);
    const n=crags((side?z:x)*1.2,y*2),band=y+Math.sin(x*1.5)*.06+.035*n;
    let c=C(0x2b3550).lerp(C(0x8b8fa6),.38+.32*Math.cos(band*26)+n*.2);
    c.lerp(C(0xb08a64),.22*smooth(Math.sin(band*9.)+.3));
    if(y< -1.1+.75*Math.exp(-x*x*.38)){
     c=C(0x773537).lerp(C(0xdd6844),smooth((-y-1)*.23+.55*n));
     c.lerp(C(0xffac62),Math.exp(-x*x*.49)*.24);
    }
    if(j===0)c=C(0xa6bcad);
    colour.setXYZ(k,c.r,c.g,c.b);
  }
  g.computeVertexNormals();return obj;
 }
 // Front edge ends at the ridge axis. Camera moves down to a section.
 const front=edge(0);const pos=front.geometry.attributes.position;
 for(let i=0;i<=steps;i++){
  const x=(i/steps-.5)*w;
  for(let j=0;j<=slices;j++)pos.setXYZ(j*(steps+1)+i,x,mix(Math.max(.08,ridge(x,0)),-4.5,j/slices),0);
 }
 front.geometry.computeVertexNormals();
 const side=edge(1);side.position.z=-depth/4;side.scale.z=.5;
 land.geometry.setDrawRange(0,steps*6*33);
 water.scale.y=.5;water.position.z=-depth/4;
 // Retract a second terrain surface along the line of section.
 const frontTop=land.clone();frontTop.geometry=geo.clone();
 frontTop.geometry.setDrawRange(steps*6*33,steps*6*33);scene.add(frontTop);
 const frontWater=water.clone();frontWater.position.z=depth/4;scene.add(frontWater);
 // A studio backdrop: deep blue at the edges, a soft pool of light behind the block.
 const sky=new T.Mesh(new T.SphereGeometry(90,28,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 v;void main(){vec3 p=normalize(v);
 float glow=exp(-6.*pow(abs(p.y+.12),2.))*(.6+.4*smoothstep(-1.,.2,-p.z));
 gl_FragColor=vec4(mix(vec3(.018,.035,.075),vec3(.13,.25,.33),glow),1.);
 #include <colorspace_fragment>
 }`}));
 scene.add(sky);
 lighting(T,scene,renderer,{mood:'studio',target:[0,-1.5,0],span:10,sun:[-6,10,7]});
 shadows(scene);sky.castShadow=sky.receiveShadow=false;
 // The block rests on an unseen floor that only catches its shadow.
 const floor=new T.Mesh(new T.PlaneGeometry(60,60),new T.ShadowMaterial({opacity:.38}));
 floor.rotation.x=-Math.PI/2;floor.position.y=-4.52;floor.receiveShadow=true;scene.add(floor);
 bloom(T,renderer,scene,camera,{strength:.35,radius:.6,threshold:.85});
 return(t,u)=>{
  const f=smooth(u),a=smooth((u-.09)/.55);
  frontTop.position.z=8*a;frontWater.position.z=depth/4+8*a;
  frontTop.position.y=frontWater.position.y=-7*a*a;frontWater.position.y+=.08;
  frontTop.visible=frontWater.visible=a<.88;
  camera.position.set(5*(1-f),mix(11,1.35,f),mix(7.8,12.65,f));
  camera.lookAt(0,mix(.2,-1.25,f),-.7);
 };
}
