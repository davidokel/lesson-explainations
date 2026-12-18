// Local, self-contained binary glTF. Centre the model and orbit at a fixed distance.
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {tools,light,shadow,orbit,ease} from './set.js';
export async function model(T,scene,camera,data) {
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
 scene.add(root);
 scene.background=new T.Color(0x0d2438);
 light(T,scene);
 const rim=new T.DirectionalLight(0xb0f9ff,3);rim.position.set(3,5,1);scene.add(rim);
 const {mesh}=tools(T);
 const base=mesh(scene,new T.CylinderGeometry(1.6,1.65,.1,96),0x122839,0,-size.y*k*.5-.06,0);
 shadow(T,scene,3,2.5)(0,0,0);
 scene.children.at(-1).position.y=base.position.y+.052;
 return (t,u)=>orbit(camera,[0,0,0],3.65,-.85+1.6*ease(u),.45+.44*Math.sin(Math.PI*u));
}
