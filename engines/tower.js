// A Sculta round tower in a golden-hour landscape. Build the model first:
//   python engines/sculta.py engines/sculta_tower.sculta out/sculta/tower.glb
// The camera starts at the raised doorway, then circles to look into the cutaway.
// Angles were measured from renders: doorway near -1.25 rad, cutaway near 0.35 rad.
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import data from '../out/sculta/tower.glb';
import {grid,crags,noise,smooth} from './landscape.js';
import {orbit,ease} from './kit/set.js';
import {lighting,shadows} from './kit/lighting.js';

// Stone courses drawn from world position, so the cut faces stay continuous.
function courses(material,round){
 material.onBeforeCompile=shader=>{
  shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;')
   .replace('#include <begin_vertex>','#include <begin_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
  shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vW;
float h1(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*45758.5);}`)
   .replace('#include <color_fragment>',`#include <color_fragment>
{
 float across=${round?'atan(vW.z,vW.x)*.33':'vW.x-vW.z'};
 float row=floor(vW.y/.055);
 vec2 cell=vec2(floor(across/.11+.5*mod(row,2.)),row);
 vec2 f=vec2(fract(across/.11+.5*mod(row,2.)),fract(vW.y/.055));
 float joint=smoothstep(.0,.07,f.y)*smoothstep(1.,.93,f.y)*smoothstep(.0,.04,f.x)*smoothstep(1.,.96,f.x);
 diffuseColor.rgb*=mix(.62,1.,joint)*(.84+.3*h1(cell));
 ${round?`
 // Cutaway convention: sliced wall in solid cream, inside faces darker and warmer.
 float zs=vW.y/.12, r=length(vW.xz)/.12;
 float inner=1.6-.4*(zs-.9)/28.2, outer=2.6-.45*zs/28.;
 bool sliced=(abs(vW.x)<.004||abs(vW.z)<.004||(abs(zs-4.6)<.04&&vW.x>0.&&vW.z>0.))&&r>inner+.04&&r<outer-.04;
 if(r<inner+.03)diffuseColor.rgb*=vec3(.62,.52,.44);
 if(sliced)diffuseColor.rgb=vec3(.93,.84,.68);`:''}
}`);
 };
}

export async function build(T,scene,camera,renderer){
 const {scene:root}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
 const k=0.12; // 28 m of masonry becomes 3.4 scene units
 root.scale.setScalar(k);
 let steps=null;
 root.traverse(o=>{
  if(/steps/.test(o.name)&&!steps)steps=o;
  if(!o.isMesh)return;
  if(o.material.name==='grass')o.visible=false;
  if(o.material.name==='stone'||o.material.name==='church')courses(o.material,o.material.name==='stone');
 });
 scene.add(shadows(root));

 // Sky graded from evening blue to a warm horizon, like the illustrated monastery.
 scene.add(new T.Mesh(new T.SphereGeometry(90,40,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,
  vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec3 v;void main(){vec3 p=normalize(v);
   vec3 c=mix(vec3(1.,.83,.55),vec3(.33,.55,.78),smoothstep(-.02,.42,p.y));
   float d=distance(p,normalize(vec3(-.55,.16,-1.)));
   c+=vec3(1.,.78,.45)*(.10/(.06+5.*d))+vec3(1.,.97,.8)*(1.-smoothstep(.045,.05,d));
   gl_FragColor=vec4(c,1.);
   #include <colorspace_fragment>
  }`})));
 scene.fog=new T.Fog(0xe9c39a,16,55);
 // Low evening sun from behind-left rakes across the stone courses and throws a
 // long shadow towards the viewer; a cool rim separates the tower from the sky.
 lighting(T,scene,renderer,{mood:'golden',target:[0,1.6,0],span:4.2,sun:[-5.5,3.2,-2.5]});
 // A dim lantern glow inside keeps the cutaway floors readable in shadow.
 const lamp=new T.PointLight(0xffb36b,1.6,2.2,1.6);lamp.position.set(.35,.75,.35);scene.add(lamp);

 // Rolling grass, a lake and layered hills, all seeded so any frame renders alike.
 const C=c=>new T.Color(c);
 const land=grid(T,60,60,180,180,(x,z)=>{
  const r=Math.hypot(x,z),n=crags(x*.22,z*.22);
  const y=smooth((r-2.4)/6)*(n*2.2+.35*noise(x*.6,z*.6))-.02-Math.max(0,1-Math.hypot(x+6,z-4)/3)*.6;
  const col=C(0x3f6b2c).lerp(C(0x7a9a3c),smooth(n+.45)).lerp(C(0x35592f),smooth((r-14)/10));
  return [y,col];
 });
 const ground=new T.Mesh(land,new T.MeshStandardMaterial({vertexColors:true,roughness:1}));
 ground.receiveShadow=true;scene.add(ground);
 const lake=new T.Mesh(new T.CircleGeometry(2.6,64),new T.MeshStandardMaterial({color:0x5f8fb4,roughness:.25,metalness:.1}));
 lake.rotation.x=-Math.PI/2;lake.position.set(-6,-.28,4);scene.add(lake);
 for(let i=0;i<3;i++){
  const hills=new T.Mesh(grid(T,140,12,180,8,(x,z)=>[1.2+i*1.1+crags(x*.08+9*i,z*.2)*7-Math.abs(z)*.35,C([0x6c87a0,0x7f97ab,0x93a9ba][i])]),
   new T.MeshLambertMaterial({vertexColors:true,flatShading:true}));
  hills.position.z=-22-9*i;scene.add(hills);
 }

 const home=steps&&steps.position.clone();

 // A monk for scale: he stands at the ladder's foot, the door far above his
 // reach, then climbs in just before the ladder is pulled up after him.
 const axis=new T.Vector3(.248,.937,-.248).normalize();
 const monk=new T.Group();
 if(steps){
  root.updateMatrixWorld(true);
  const box=new T.Box3().setFromObject(steps), c=box.getCenter(new T.Vector3());
  const half=(box.max.y-box.min.y)/2/axis.y;
  monk.userData.foot=c.clone().addScaledVector(axis,-half);
  monk.userData.top=c.clone().addScaledVector(axis,half);
  const out=new T.Vector3(c.x,0,c.z).normalize();
  monk.userData.side=new T.Vector3(-out.z,0,out.x).multiplyScalar(.1);
  monk.userData.out=out;
  const robe=new T.MeshStandardMaterial({color:0x6b4a32,roughness:.95});
  const skin=new T.MeshStandardMaterial({color:0xe0a988,roughness:.7});
  const body=new T.Mesh(new T.CylinderGeometry(.022,.05,.16,18),robe);body.position.y=.08;
  const hood=new T.Mesh(new T.SphereGeometry(.03,16,12),robe);hood.position.set(0,.172,0);
  const face=new T.Mesh(new T.SphereGeometry(.024,16,12),skin);face.position.copy(monk.userData.out).multiplyScalar(.012).setY(.172);
  for(const m of [body,hood,face]){m.castShadow=true;monk.add(m);}
  scene.add(monk);
 }
 return (t,u)=>{
  // Wide establishing view of the doorway side, then push into the cutaway (5 s).
  const f=ease(Math.min(1,t/4.96*1.1));
  orbit(camera,[0,2.05-1.2*f,0],9.2-6.2*f,-1.25+1.6*f,.10+.18*f);
  // Then the ladder is pulled in: lifted along its length, then drawn in through
  // the door: it rests inside, and the wall below is bare with nothing to climb. Model units, Y up.
  if(steps&&monk.userData.foot){
   const {foot,top,side,out}=monk.userData;
   const climb=ease((t-3.6)/1.4), enter=ease((t-5.0)/.35);
   monk.position.copy(foot).add(side.clone().multiplyScalar(1-climb)).lerp(top,climb)
    .addScaledVector(out,climb*.03-enter*.25);
   monk.rotation.y=Math.atan2(out.x,out.z);
   monk.visible=enter<1;
  }
  if(steps){
   const lift=ease((t-5.4)/1.2), draw=ease((t-6.6)/0.7);
   steps.position.copy(home)
    .add(new T.Vector3(.248,.937,-.248).multiplyScalar(3.8*lift))
    .add(new T.Vector3(.707,0,-.707).multiplyScalar(2.6*draw));
  }
 };
}
