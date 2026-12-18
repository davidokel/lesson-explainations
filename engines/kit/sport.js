import {tools} from './set.js';
// A truncated icosahedron, subdivided onto a sphere for curved panels.
export function football(T,parent,r=.11){
 const {mesh,add}=tools(T),ball=add(parent,new T.Group()),v=new T.IcosahedronGeometry(1).attributes.position;
 const pts=[],links=new Map(),faces=[];
 function point(i){
  const p=new T.Vector3().fromBufferAttribute(v,i);
  let a=pts.find(x=>x.distanceTo(p)<1e-4);
  if(!a){pts.push(p);links.set(p,new Set());a=p}return a
 }
 const cut=(a,b)=>a.clone().lerp(b,1/3).normalize();
 for(let i=0;i<v.count;i+=3){
  const [a,b,c]=[point(i),point(i+1),point(i+2)];
  links.get(a).add(b);links.get(b).add(c);links.get(c).add(a);
  faces.push([cut(a,b),cut(b,a),cut(b,c),cut(c,b),cut(c,a),cut(a,c)]);
 }
 for(const a of pts){
  const o=[...links.get(a)].map(b=>cut(a,b)),axis=o[0].clone().projectOnPlane(a).normalize(),up=a.clone().cross(axis);
  const angle=p=>Math.atan2(p.dot(up),p.dot(axis));
  faces.push(o.sort((p,q)=>angle(p)-angle(q)));
 }
 mesh(ball,new T.SphereGeometry(.993*r,64,48),0x39475a);
 for(const face of faces){
  const center=face.reduce((s,v)=>s.add(v),new T.Vector3()).normalize(),data=[];
  const put=(a,b,c,n)=>{if(n){const d=a.clone().lerp(b,.5),e=b.clone().lerp(c,.5),f=c.clone().lerp(a,.5);
    put(a,d,f,n-1);put(d,b,e,n-1);put(f,e,c,n-1);put(d,e,f,n-1)
   }else for(const p of [a,b,c])data.push(...p.clone().normalize().toArray())};
  const ps=face.map(p=>p.clone().lerp(center,.025));
  ps.forEach((p,i)=>put(center,p,ps[(i+1)%ps.length],3));
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(data,3));g.setAttribute('normal',g.attributes.position);
  mesh(ball,g,face.length===5?0x112346:0xf2f6ff).scale.setScalar(r);
 }
 return ball;
}
export function boot(T,parent){
 const {mesh,add,oval,line,material}=tools(T),shoe=add(parent,new T.Group()),blue=0x122441,cream=0xfff8e9;
 const red=material(0xff431e,.34);
 oval(shoe,blue,.078,.039,0,.149,.021,.061);
 oval(shoe,red,.074,.065,0,.15,.043,.062);
 oval(shoe,red,.015,.091,0,.09,.058,.057);
 oval(shoe,blue,-.005,.119,0,.067,.031,.059);
 for(const x of [-.038,.003,.104,.151,.18])for(const z of [-.034,.034])mesh(shoe,new T.CylinderGeometry(.009,.007,.022,9),0x283046,x,.018,z);
 for(let j=0;j<5;j++){
  const x=.046+j*.015,y=.148-j*.008;
  line(shoe,cream,.0035,[x,y-.017,-.033],[x,y,.002],[x+.006,y-.013,.035]);
 }
 for(let j=0;j<3;j++){
  const x=.023+j*.026;
  line(shoe,blue,.007,[x-.036,.052,.053],[x,.073,.062],[x+.021,.098,.05]);
 }
 for(let k=0;k<7;k++)line(shoe,0xff9961,.0014,[.129+k*.009,.07,.054-k*.003],[.143+k*.009,.082,.04-k*.003],[.14+k*.009,.1-k*.003,0]);
 return shoe
}
