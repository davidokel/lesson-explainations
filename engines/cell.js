// Track the marked erythrocyte through a bend in a small blood vessel.
export function build(T, scene, camera) {
  const {sin, cos, PI} = Math
  camera.fov = 36
  camera.near = 0.1
  camera.far = 80
  camera.position.set(0, 0, 8)
  camera.lookAt(0, 0, 0)
  camera.updateProjectionMatrix()
  scene.background = new T.Color(0x53132c)
  scene.fog = new T.FogExp2(0x76132d, 0.043)
  function mesh(parent, geo, mat) {
    const obj = new T.Mesh(geo, mat)
    parent.add(obj)
    return obj
  }
  // Evans–Fung radial profile. Follow the lower surface out and the upper one back.
  const profile = Array.from({length: 65}, (_, i) => {
    const a = PI * i / 64, r = sin(a), q = r*r
    return new T.Vector2(1.65*r, -1.65*cos(a)*(.103 + 1.001*q - .561*q*q))
  })
  const shape = new T.LatheGeometry(profile, 96)
  const red = new T.MeshPhongMaterial({
    color: 0xf62b32, specular: 0xff8372, shininess: 29, emissive: 0x4b031c
  })
  const hero = new T.Group()
  scene.add(hero)
  mesh(hero, shape, red).rotation.x = PI/2
  mesh(hero, new T.TorusGeometry(1.86, .037, 12, 128),
       new T.MeshBasicMaterial({color:0xffd55e, fog:false}))
  const dot = new T.SphereGeometry(.157,32,24)
  const cyan = new T.MeshPhongMaterial({
    color:0x58ffff, emissive:0x29bfcf, specular:0xffffff, shininess:12, fog:false
  })
  const ink = new T.MeshBasicMaterial({color:0x162345, side:T.BackSide})
  for (const x of [-.46,0,.46]) {
    const oxygen = mesh(hero,dot,cyan)
    oxygen.position.set(x,0,.66)
    mesh(oxygen,dot,ink).scale.setScalar(1.17)
  }
  // Depth and streaming highlights along the folded endothelium.
  const path = new T.CatmullRomCurve3([
    [0,0,13],[0,0,1],[-1,0,-6],[-6,1,-13],[-8,3,-21],[-4,6,-37]
  ].map(p => new T.Vector3(...p)))
  const tube = new T.TubeGeometry(path,132,4.65,160)
  const {position, normal, uv} = tube.attributes
  const colors = []
  for (let i=0; i<position.count; i++) {
    const a=uv.getY(i)*2*PI, l=uv.getX(i)*50
    const f=a*19+1.55*sin(.54*l+3*a)+.76*sin(5*a-l*.4)
    const ridge=.12*cos(f)+.05*cos(2*f)+.15*cos(7*a+l*.55)
    const p=new T.Vector3().fromBufferAttribute(position,i)
    p.addScaledVector(new T.Vector3().fromBufferAttribute(normal,i),ridge)
    position.setXYZ(i,p.x,p.y,p.z)
    const c=new T.Color(0x791835).multiplyScalar(.74+ridge+.12*sin(l*2+a*8))
    colors.push(c.r,c.g,c.b)
  }
  tube.setAttribute('color',new T.Float32BufferAttribute(colors,3))
  tube.computeVertexNormals()
  mesh(scene,tube,new T.MeshPhongMaterial({
    vertexColors:true, side:T.BackSide, specular:0x391323, shininess:14, emissive:0x370721
  }))
  scene.add(new T.HemisphereLight(0xffd8be,0xd46791,1.1))
  for(const [x,y,z,c,power] of [
    [-3,4,4,0xffeee4,94],[4,-1,-2,0xff7464,75],[-3,0,-9,0xff7043,140],
    [0,-3,2,0xffadb2,18]
  ]) {
    const light=new T.PointLight(c,power)
    light.position.set(x,y,z)
    scene.add(light)
  }
  const others = [
    [-3.3,-1.95,1], [3.42,1.66,.2], [3.6,-1.9,-3.3], [-3,2.1,-4],
    [.2,-2.8,-6], [1.4,1.6,-9], [-5,-1,-10], [-4,2,-12],[-2,0,-15]
  ].map((xyz,i)=>{
    const cell=mesh(scene,shape,red)
    cell.scale.setScalar(.67+.12*sin(i*17))
    return {cell,xyz}
  })
  let seed = 91
  const random = () => (seed = seed*16807%2147483647)/2147483647
  const specks = new T.BufferGeometry().setFromPoints(Array.from({length:340},()=>{
    const a=random()*PI*2, r=2.3+random()*2
    return new T.Vector3(r*cos(a),r*sin(a),random()*21-21)
  }))
  const plasma = new T.Points(specks,new T.PointsMaterial({
    size:.027, color:0xffc3a3, transparent:true, opacity:.47, depthWrite:false
  }))
  scene.add(plasma)
  return (t,u) => {
    hero.position.set(0,.25,0)
    hero.rotation.x = -.87+.51*sin(u*PI*.76)
    plasma.position.z = 5*u
    others.forEach(({cell,xyz:[x,y,z]},i)=>{
      cell.position.set(x+.17*sin(i+3*u),y+.22*cos(i+3*u),z+2.6*u)
      cell.rotation.set(i+.4+1.1*u,i*.82+.7*u,i*2.3+.6*u)
    })
  }
}
