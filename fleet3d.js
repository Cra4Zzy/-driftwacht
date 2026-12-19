import {items} from './equipment.js';
const B=globalThis.BABYLON;
const positions={
 kestrel:[1.46,1.37,.32],lastkahn:[4.11,1.79,-.48],nadel:[1.22,1.41,.4],
 vanguard:[4.13,1.45,-.04],spectre:[1.53,1.24,-.14],leviathan:[2.78,.99,.43],
 manta:[1.52,1.12,.72],ragnar:[3.47,1.12,.22]
};
export const modelFile=id=>id+'.glb?v=0911';
// Both scenes use the same local sockets. Each muzzle is a real transform.
export function guns(parent,hull,lasers){
 const scene=parent.getScene(),[x,y,z]=positions[hull];
 function material(name,color,lit=false){
  const key='rail:'+name;
  let m=scene.getMaterialByName(key);
  if(!m){
   m=new B.StandardMaterial(key,scene);
   m.diffuseColor=B.Color3.FromHexString(color);
   m.specularColor=new B.Color3(.6,.72,.91);
   if(lit)m.emissiveColor=m.diffuseColor.scale(1.7);
  }
  return m;
 }
 const armor=material('armor','#576477'),dark=material('carbon','#151e2f'),rim=material('silver','#cad5de');
 return lasers.map((id,i)=>{
  const gun=items.laser[id];
  if(!gun)return null;
  const lamp=material(id,gun.tint,true);
  const root=new B.TransformNode('hardpoint-'+i,scene);
  root.scaling.setAll(hull==='kestrel'?.82:.94);
  root.parent=parent;root.position.set(i?x:-x,y,z);
  const pair=[2,3,6,10].includes(id),length=1.55+Math.min(.95,gun.level*.025)+gun.period*.42;
  function fit(mesh,m,x,y,z){
   mesh.parent=root;mesh.position.set(x,y,z);mesh.material=m;mesh.isPickable=false;
  }
  fit(B.MeshBuilder.CreateCylinder('turret collar',{diameter:1.04,height:.52,tessellation:16},scene),armor,0,-.45,0);
  fit(B.MeshBuilder.CreateBox('breech',{width:pair?1.26:.91,height:.83,depth:1.75},scene),dark,0,0,0);
  fit(B.MeshBuilder.CreateBox('shroud',{width:pair?1.1:.82,height:.24,depth:1.48},scene),armor,0,.4,0);
  for(let j=0;j<3;j++)fit(B.MeshBuilder.CreateBox('charge',{width:.51,height:.04,depth:.103},scene),lamp,0,.53,j*.28-.3);
  root.tips=[];
  for(const dx of pair?[-.315,.315]:[0]){
   for(const [offset,h,d,m] of [[.5+length/2,length,.4,armor],[.92,.3,.58,rim],[length+.19,.46,.54,dark],[length+.46,.11,.5,lamp]]){
    const barrel=B.MeshBuilder.CreateCylinder('laser-'+id,{height:h,diameter:d,tessellation:16},scene);
    fit(barrel,m,dx,.07,offset);barrel.rotation.x=Math.PI/2;
   }
   const tip=new B.TransformNode('muzzle',scene);
   tip.parent=root;tip.position.set(dx,.07,length+.52);root.tips.push(tip);
  }
  return root;
 });
}

let engine,canvas,display,key,ready=false,drag=null,spin=true;
export function showroom(host,id,lasers,Engine=B.Engine){
 if(!id||!host?.isConnected)return;
 if(!canvas){
  canvas=document.createElement('canvas');
  canvas.className='turntable';canvas.title='Ziehen zum Drehen · Doppelklick für Automatik';
  try{engine=new Engine(canvas,true,{alpha:true,stencil:true},true)}
  catch{canvas=null;return}
  canvas.onpointerdown=e=>{
   canvas.setPointerCapture(e.pointerId);spin=false;drag=[e.clientX,e.clientY];
  };
  canvas.onlostpointercapture=()=>drag=null;
  canvas.ondblclick=()=>spin=true;
  canvas.onpointermove=e=>{
   if(!drag||!display)return;
   const cam=display.activeCamera;
   cam.alpha-=(e.clientX-drag[0])*.012;
   cam.beta=B.Scalar.Clamp(cam.beta-(e.clientY-drag[1])*.012,.15,1.75);
   drag=[e.clientX,e.clientY];
  };
 }
 host.append(canvas);
 const next=[id,...lasers].join('/');
 if(next!==key){
  display?.dispose();ready=false;key=next;spin=true;drag=null;
  const scene=display=new B.Scene(engine);
  scene.clearColor=new B.Color4(0,0,0,0);
  const cam=new B.ArcRotateCamera('inspection',id==='leviathan'?-1.03:.91,.87,30,B.Vector3.Zero(),scene);
  cam.mode=B.Camera.ORTHOGRAPHIC_CAMERA;
  new B.HemisphericLight('fill',new B.Vector3(0,1,0),scene).intensity=.83;
  const keyLight=new B.DirectionalLight('key',new B.Vector3(-.6,-1,.35),scene);
  keyLight.intensity=2.35;
  const strip=new B.DirectionalLight('strip',new B.Vector3(.26,-1,-.38),scene);
  strip.diffuse=new B.Color3(.16,.18,.21);
  strip.specular=new B.Color3(.76,.87,1);
  strip.intensity=1.6;
  const edge=new B.DirectionalLight('rim',new B.Vector3(1,-.28,-1),scene);
  edge.diffuse=new B.Color3(.38,.66,1);edge.intensity=2.4;
  B.SceneLoader.ImportMeshAsync('','./assets/',modelFile(id),scene,undefined,'.glb').then(({meshes})=>{
   if(display!==scene)return;
   const root=meshes[0];
   root.rotationQuaternion=null;
   guns(new B.TransformNode('loadout',scene),id,lasers);
   const {min,max}=root.getHierarchyBoundingVectors(true);
   cam.setTarget(min.add(max).scale(.5));
   // Fit the actual turning silhouette, including the long forward blades.
   const centre=cam.target;
   let radius=0;
   for(const mesh of root.getChildMeshes()){
    const points=mesh.getVerticesData(B.VertexBuffer.PositionKind);
    if(!points)continue;
    const matrix=mesh.computeWorldMatrix(true);
    for(let i=0;i<points.length;i+=3){
     const point=B.Vector3.TransformCoordinates(B.Vector3.FromArray(points,i),matrix);
     radius=Math.max(radius,B.Vector3.DistanceSquared(point,centre));
    }
   }
   cam.span=Math.sqrt(radius)*1.06;
   ready=true;
  }).catch(()=>{if(display===scene)key=null});
 }
 canvas.style.visibility=ready?'visible':'hidden';
 host.classList.toggle('loaded',ready);
}
export function renderShowroom(dt){
 if(!ready||!canvas.isConnected||!canvas.clientHeight)return;
 engine.resize();
 const cam=display.activeCamera,ratio=engine.getRenderWidth()/engine.getRenderHeight();
 const half=cam.span/Math.min(1,ratio);
 cam.orthoTop=half;cam.orthoBottom=-half;cam.orthoRight=half*ratio;cam.orthoLeft=-half*ratio;
 if(spin)cam.alpha+=dt*.24;
 display.render();
 canvas.style.visibility='visible';
 canvas.parentElement.classList.add('loaded');
}
