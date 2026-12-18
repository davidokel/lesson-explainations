// Local, self-contained binary glTF. Centre the model and orbit at a fixed distance.
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {tools,orbit,ease} from './set.js';
import {lighting,shadows} from './lighting.js';
export async function model(T,scene,camera,data,renderer) {
 const manager=new T.LoadingManager();
 manager.setURLModifier(url=>{
  if (!url.startsWith('blob:')&&!url.startsWith('data:'))throw Error('Embed all model resources');
  return url;
 });
 const {scene:root}=await new GLTFLoader(manager).parseAsync(data.buffer,'');
 const bounds=new T.Box3().setFromObject(root);
 if(bounds.isEmpty())throw Error('No geometry in GLB');
 const center=bounds.getCenter(new T.Vector3()),size=bounds.getSize(new T.Vector3());
 const k=2.3/size.length();
 root.position.sub(center).multiplyScalar(k);
 root.scale.multiplyScalar(k);
 scene.add(shadows(root));
 scene.background=new T.Color(0x0d2438);
 // Studio light: warm key high to one side, cool rim behind, soft real shadows.
 lighting(T,scene,renderer,{mood:'studio',span:2.2,sun:[3.2,2.6,1.6]});
 const {mesh}=tools(T);
 const base=mesh(scene,new T.CylinderGeometry(1.6,1.65,.1,96),new T.MeshStandardMaterial({color:0x10263a,roughness:.85}),0,-size.y*k*.5-.06,0);
 base.receiveShadow=true;
 return (t,u)=>orbit(camera,[0,0,0],3.65,-.85+1.6*ease(u),.45+.44*Math.sin(Math.PI*u));
}
