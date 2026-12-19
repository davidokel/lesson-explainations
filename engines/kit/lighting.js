// Shared cinematic lighting for modelled scenes (Sculta GLBs and other hard surfaces).
// Filmic tone mapping, soft real shadows, image-based reflections, a low key light
// and a cool rim so silhouettes read against the sky. Build functions receive the
// renderer as their fourth argument; without it the lights still work.
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

export const MOODS={
 golden:{key:0xffc583,keyI:4.4,sky:0xb9d4f2,ground:0x4a5530,hemiI:.42,rim:0x8fbfff,rimI:1.4,env:.16,exposure:.95},
 studio:{key:0xffe6c8,keyI:3.4,sky:0xc9dcf5,ground:0x1a2230,hemiI:.32,rim:0x8fdcff,rimI:2.6,env:.38,exposure:.92},
 overcast:{key:0xf2f4f7,keyI:1.6,sky:0xe7eef5,ground:0x6b7466,hemiI:1.5,rim:0xffffff,rimI:.6,env:.45,exposure:1.0},
};

export function lighting(T,scene,renderer,{mood='golden',target=[0,0,0],span=4,sun=[-5,4,-3],size=2048}={}){
 const m=MOODS[mood];
 if(renderer){
  renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.toneMappingExposure=m.exposure;
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFSoftShadowMap;
  const pmrem=new T.PMREMGenerator(renderer);
  scene.environment=pmrem.fromScene(new RoomEnvironment(),.04).texture;
  scene.environmentIntensity=m.env;
 }
 scene.add(new T.HemisphereLight(m.sky,m.ground,m.hemiI));
 const key=new T.DirectionalLight(m.key,m.keyI);
 key.position.set(target[0]+sun[0],target[1]+sun[1],target[2]+sun[2]);
 key.target.position.set(...target);
 key.castShadow=true;
 const cam=key.shadow.camera;
 cam.left=cam.bottom=-span;cam.right=cam.top=span;cam.near=.1;cam.far=40;
 key.shadow.mapSize.set(size,size);
 key.shadow.bias=-.0004;key.shadow.normalBias=.02;key.shadow.radius=4;
 const rim=new T.DirectionalLight(m.rim,m.rimI);
 rim.position.set(target[0]-sun[0]*.8,target[1]+sun[1]*.6,target[2]-sun[2]*.8);
 scene.add(key,key.target,rim);
 return key;
}

// Every mesh casts and receives; materials keep their names for later styling.
export function shadows(root){
 root.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true}});
 return root;
}

// Soft bloom so emissive things (lava, sparks, glowing cells) breathe light.
// film.mjs calls renderer.render(scene,camera); this routes that call through a
// composer, and the composer's own inner render calls go straight through.
export function bloom(T,renderer,scene,camera,{strength=.55,radius=.5,threshold=.82}={}){
 if(!renderer)return;
 const size=renderer.getSize(new T.Vector2());
 const composer=new EffectComposer(renderer);
 composer.addPass(new RenderPass(scene,camera));
 composer.addPass(new UnrealBloomPass(size,strength,radius,threshold));
 composer.addPass(new OutputPass());
 const raw=renderer.render.bind(renderer);let inside=false;
 renderer.render=(s,c)=>{
  if(inside)return raw(s,c);
  inside=true;try{composer.render()}finally{inside=false}
 };
}
