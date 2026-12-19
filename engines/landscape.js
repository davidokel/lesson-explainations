// Seeded continuous height fields and reusable cinematic lighting.
export const mix=(a,b,f)=>a+(b-a)*f;
export const smooth=x=>(x=Math.max(0,Math.min(1,x)),x*x*(3-2*x));
export function seed(n=17){return ()=>((n=Math.imul(1664525,n)+1013904223>>>0)/4294967296)}
export function noise(x,y){
 const i=Math.floor(x),j=Math.floor(y),f=smooth(x-i),g=smooth(y-j);
 const h=(u,v)=>{let a=Math.imul(u,374761393)+Math.imul(v,668265263); a=Math.imul(a^(a>>>13),1274126177);return ((a^(a>>>16))>>>0)/4294967296};
 return mix(mix(h(i,j),h(i+1,j),f),mix(h(i,j+1),h(i+1,j+1),f),g)
}
export function crags(x,z){
 let sum=0;
 for(let a=.6;a>.02;a*=.52,x=x*2.1+12,z=z*2.1-10)sum+=a*(noise(x,z)-.5);
 return sum;
}
export function grid(T,w,h,n,m,vertex){
 const geo=new T.PlaneGeometry(w,h,n,m);geo.rotateX(-Math.PI/2);
 const p=geo.attributes.position,c=[];
 for(let i=0;i<p.count;i++){
  const [y,col]=vertex(p.getX(i),p.getZ(i));
  p.setY(i,y);c.push(...col.toArray());
 }
 geo.setAttribute('color',new T.Float32BufferAttribute(c,3));geo.computeVertexNormals();
 return geo;
}
export function sunset(T,scene){
 scene.fog=new T.FogExp2(0xb98592,.028);
 const sky=new T.Mesh(new T.SphereGeometry(120,40,24),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 v;
 void main(){
 vec3 p=normalize(v);
 float d=distance(p,normalize(vec3(-.43,.09,-1.)));
 vec3 c=mix(vec3(.96,.42,.23),vec3(.16,.16,.34),smoothstep(-.04,.24,p.y));
 c=mix(c,vec3(.021,.046,.14),smoothstep(.19,.52,p.y));
 c+=vec3(1.,.51,.23)*(.23/(.09+4.*d)+.94*(1.-smoothstep(.037,.041,d)));
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`}));
 scene.add(sky);
 const key=new T.DirectionalLight(0xffbe80,2.7);key.position.set(-6,3,-4);
 scene.add(key,new T.HemisphereLight(0x9bcfff,0x72456a,1.25));
 for(let k=0;k<3;k++){
 const g=grid(T,80,9,160,10,(x,z)=>[.4+k*.65+crags(x*.37+31*k,z*.25)*4-Math.abs(z)*.46,new T.Color(0x383953)]);
 const hill=new T.Mesh(g,new T.MeshLambertMaterial({vertexColors:true,flatShading:true,side:T.DoubleSide}));hill.position.z=-10-6*k;scene.add(hill);
 }
 return key;
}
export function mist(T){
 const cv=document.createElement('canvas');cv.width=cv.height=128;
 const ctx=cv.getContext('2d'),g=ctx.createRadialGradient(64,64,0,64,64,64);
 g.addColorStop(0,'#fff');g.addColorStop(.42,'#ffffff70');g.addColorStop(1,'#ffffff00');
 ctx.fillStyle=g;ctx.fillRect(0,0,128,128);
 return new T.CanvasTexture(cv);
}
