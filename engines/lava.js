import {mix,smooth,seed,noise,crags,grid,sunset,mist} from './landscape.js';
import {bloom} from './kit/lighting.js';
export function build(T,scene,camera,renderer){
 const rand=seed(),C=c=>new T.Color(c);
 const key=sunset(T,scene);
 if(renderer){
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 }
 // A low sun rakes across the crags; real shadows give the slopes their form.
 key.castShadow=true;key.shadow.mapSize.set(2048,2048);
 const sc=key.shadow.camera;sc.left=sc.bottom=-9;sc.right=sc.top=9;sc.near=.5;sc.far=40;
 key.shadow.bias=-.0005;key.shadow.normalBias=.03;
 const basin=new T.Mesh(new T.PlaneGeometry(100,100),new T.MeshBasicMaterial({color:0x202236}));basin.rotation.x=-Math.PI/2;basin.position.y=-.72;scene.add(basin);
 function river(z){return (.82*Math.sin(z*1.35)+.75*Math.sin(z*.61))*smooth(z*.6)}
 const rock=grid(T,23,22,206,200,(x,z)=>{
   const n=crags(x*1.3,z*1.3),r=Math.hypot(x,z);
   const valley=Math.abs(x-river(z));
   const stream=z>0?1-smooth((valley-.29-z*.045)*2):0;
   const cone=3.8*Math.exp(-.46*Math.max(0,r-.68))-Math.max(0,.68-r)*2;
   const rim=Math.max(0,1-Math.abs(r-.72)*2);
   const floor=cone+(.49*n+.09*Math.cos(Math.atan2(z,x)*19))*Math.min(1,r)*smooth((5-r)*.35);
   const y=floor+(1-stream)*(.62*n+.06*noise(x*8,z*8)+.3)-.28*stream+rim*.12;
   const col=C(0x161831).lerp(C(0x636176),smooth(n+.4));
   col.lerp(C(0xbd3924),Math.max(stream*.98,1-smooth(r-1)));
   return [y,col]
 });
 const mount=new T.Mesh(rock,new T.MeshStandardMaterial({vertexColors:true,flatShading:false,roughness:.88,metalness:0}));
 mount.castShadow=mount.receiveShadow=true;scene.add(mount);
 // Molten rock lights its own surroundings: warm light pools at the vent and down the flow.
 const vent=new T.PointLight(0xff6a2a,38,9,1.6);vent.position.set(0,4.5,0);scene.add(vent);
 for(const z of [1.6,3.2,4.8,6.4]){
  const glow=new T.PointLight(0xff5a1e,9,3.2,1.8);glow.position.set(river(z),.9,z);scene.add(glow);
 }
 // A ribbon draped over the actual vertices keeps melt on the surface.
 const p=rock.attributes.position;
 const coords=[],uv=[],tri=[];
 for(let j=0;j<=200;j++)for(let i=0;i<=206;i++){
   const q=j*207+i,x=p.getX(q),z=p.getZ(q),r=Math.hypot(x,z);
   const width=.31+.035*z+.28*crags(3*x,z*3);
   const dist=Math.min(r-.75,z<0?100:Math.abs(x-river(z))-width);
   coords.push(x,p.getY(q)+.024,z);uv.push(dist,z);
   if(i&&j&&dist<.8)tri.push(q-208,q-1,q,q-208,q,q-207);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(coords,3));
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(tri);
 const mat=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{tm:{value:0}},
 vertexShader:`varying vec2 st;varying vec3 pos;void main(){pos=position;st=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`uniform float tm;varying vec2 st;varying vec3 pos;
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float n(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+vec2(1)),b.x),b.y);}
 void main(){
 if(st.x>.08)discard;
 vec2 v=vec2(pos.x*4.,(pos.z-.42*tm)*3.);
 float h=n(v)*.55+n(v*2.8)*.28+n(v*8.)*.17;
 float k=1.-smoothstep(-.18,.055,st.x+.09*h);
 vec3 c=mix(vec3(.25,.012,.01),vec3(1.,.125,.005),smoothstep(.22,.43,h));
 c=mix(c,vec3(1.,.87,.23),smoothstep(.42,.7,h));
 c=mix(vec3(.55,.025,.008),c,k);
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`});
 scene.add(new T.Mesh(g,mat));
 const tex=mist(T),plume=[],sparks=[];
 for(let i=0;i<32;i++){
  const cloud=new T.Sprite(new T.SpriteMaterial({map:tex,color:i<9?0xff6d2b:0x514765,transparent:true,opacity:i<9?.45:.32,depthWrite:false,blending:i<9?T.AdditiveBlending:T.NormalBlending}));
  scene.add(cloud);plume.push(cloud);
 }
 const gem=new T.OctahedronGeometry(.033),amber=new T.MeshBasicMaterial({color:0xffbd48});
 for(let i=0;i<105;i++){
 const a=rand()*6.28,v=rand()*1.34,m=new T.Mesh(gem,amber);scene.add(m);
 sparks.push({m,x:v*Math.cos(a),z:v*Math.sin(a),speed:.56+rand()*.52,h:.54+rand()*1.24});
 }
 bloom(T,renderer,scene,camera,{strength:.75,radius:.55,threshold:.72});
 return (t,u)=>{
  mat.uniforms.tm.value=t;
  vent.intensity=38+6*Math.sin(t*5.1)+4*Math.sin(t*8.3);
  sparks.forEach(({m,x,z,h,speed},i)=>{const f=(t*speed+i*.618)%1;m.position.set(x*f,3.64+h*4*f*(1-f)-f*f*.5,z*f);m.scale.setScalar(.35+Math.sin(f*Math.PI)*.65)});
  plume.forEach((m,i)=>{let f=i<9?i/30:((i-9)/23+t*.09)%1;
  m.position.set(f*f*4+Math.sin(t*.84+i)*f,3.99+f*5,-.15+Math.sin(i)*f);
  m.scale.setScalar(1.5+3*f);m.material.opacity=i<9?.24:.4*(1-f)});
  const f=smooth(u);
  camera.position.set(mix(4.7,-3.3,f),mix(3.4,7.7,f),mix(10.8,7.8,f));
  camera.lookAt(0,mix(2.15,1.85,f),.8);
 };
}
