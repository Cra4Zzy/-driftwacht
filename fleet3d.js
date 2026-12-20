import {items} from './equipment.js';
const B=globalThis.BABYLON;
const finishes={"kestrel":[1,0.25,0.05],"lastkahn":[1,0.52,0.08],"nadel":[0.18,0.47,1],"vanguard":[0.89,0.072,0.035],"spectre":[0.48,0.18,0.84],"leviathan":[0.28,0.67,0.74],"manta":[0.045,0.74,0.53],"ragnar":[0.85,0.4,0.08]};
export function paintHull(root,id){
 const rgb=finishes[id];
 if(!rgb)return;
 for(const part of root.getChildMeshes()){
  const m=part.material;
  if(m?.name==='Alloy')m.albedoColor=new B.Color3(...rgb);
 }
}
const positions={
 kestrel:[1.46,1.37,.32],lastkahn:[4.11,1.79,-.48],nadel:[2.24,.99,-.75],
 vanguard:[4.13,1.45,-.04],spectre:[1.53,1.24,-.14],leviathan:[2.78,.99,.43],
 manta:[2.38,.94,.38],ragnar:[6.54,.91,4.35]
};
export const modelFile=id=>id+'.glb?v=0913';
// Both scenes use the same local sockets. Each muzzle is a real transform.
export function guns(parent,hull,lasers){
 const scene=parent.getScene(),[x,y,z]=positions[hull];
 function material(name,color,lit=false){
  const key='rail:'+name;
  let m=scene.getMaterialByName(key);
  if(!m){
   m=new B.StandardMaterial(key,scene);
   m.diffuseColor=B.Color3.FromHexString(color).toLinearSpace();
   m.specularColor=new B.Color3(.13,.16,.2);
   if(lit)m.emissiveColor=m.diffuseColor.scale(1.15);
  }
  return m;
 }
 const armor=material('armor','#556274'),dark=material('carbon','#283141'),rim=material('silver','#8c9aab');
 return lasers.map((id,i)=>{
  const gun=items.laser[id];
  if(!gun)return null;
  const lamp=material(id,gun.tint,true);
  const root=new B.TransformNode('hardpoint-'+i,scene);
  root.scaling.setAll(hull==='kestrel'||hull==='nadel' ? .72 : .85);
  root.parent=parent;root.position.set(i?x:-x,y,z);
  const pair=[2,3,6,10].includes(id),length=2.03+Math.min(.95,gun.level*.025)+gun.period*.42;
  function fit(mesh,m,x,y,z){
   mesh.parent=root;mesh.position.set(x,y,z);mesh.material=m;mesh.isPickable=false;
  }
  const width=pair?1.18:.86;
  fit(B.MeshBuilder.CreateCylinder('turret collar',{diameter:width,height:.42,tessellation:16},scene),dark,0,-.36,0);
  // Tapered, octagonal receiver with a stepped breech and recessed cooling slots.
  function sleeve(name,back,front,diameter,exit,mat){
   const section=B.MeshBuilder.CreateCylinder(name,{diameterBottom:diameter,diameterTop:exit,height:front-back,tessellation:10},scene);
   fit(section,mat,0,0,(back+front)/2);
   section.rotation.x=Math.PI/2;
   section.scaling.z=.77;
  }
  sleeve('rear cap',-1.22,-.86,width*.53,width,armor);
  sleeve('feed',-.86,.68,width,width,dark);
  sleeve('mantlet',.68,1.14,width,width*.74,armor);
  for(let j=0;j<5;j++)sleeve('cooling fin',-.81+j*.24,-.66+j*.24,width*1.04,width*1.04,j===0?rim:armor);
  sleeve('capacitor',.44,.55,width*1.02,width*1.02,lamp);
  for(const sign of [-1,1]){
   const rail=B.MeshBuilder.CreateCylinder('recoil rail',{diameter:.135,height:1.55,tessellation:8},scene);
   fit(rail,rim,sign*.41*width,.12,-.06);
   rail.rotation.x=Math.PI/2;
  }
  const alloy=material('bronze','#b78b5c');
  const cap=gun.level>=25?alloy:rim;
  for(const sign of [-1,1]){
   const guard=B.MeshBuilder.CreateBox('breech shield',{width:.17,height:.38,depth:pair?1.64:1.04},scene);
   fit(guard,armor,sign*width*.47,.04,.16);
   const slit=B.MeshBuilder.CreateBox('power bus',{width:.075,height:.04,depth:pair?1.15:.66},scene);
   fit(slit,lamp,sign*width*.47,.24,.16);
  }
  if(!pair&&gun.level>=12){
   const coils=gun.level>=32?5:3;
   for(let j=0;j<coils;j++){
    const ring=B.MeshBuilder.CreateTorus('accelerator',{diameter:.55+.14*Math.sin(Math.PI*j/coils),thickness:.105,tessellation:16},scene);
    fit(ring,j%2?lamp:cap,0,.07,1.33+j*(length-1.6)/coils);
    ring.rotation.x=Math.PI/2;
   }
  }
  root.tips=[];
  for(const dx of pair?[-.228,.228]:[0]){
   for(const [offset,h,d,m] of [[.5+length/2,length,.245,dark],[1.32,.68,.366,rim],[length+.19,.46,.338,armor],[length+.46,.11,.24,lamp]]){
    const barrel=B.MeshBuilder.CreateCylinder('laser-'+id,{height:h,diameter:d,tessellation:16},scene);
    fit(barrel,m,dx,.07,offset);barrel.rotation.x=Math.PI/2;
   }
   const brake=B.MeshBuilder.CreateCylinder('muzzle crown',{diameterTop:.34,diameterBottom:.46,height:.24,tessellation:12},scene);
   fit(brake,cap,dx,.07,length+.26);brake.rotation.x=Math.PI/2;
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
  const cam=new B.ArcRotateCamera('inspection',id==='leviathan'?-1.03:.91,.78,30,B.Vector3.Zero(),scene);
  cam.mode=B.Camera.ORTHOGRAPHIC_CAMERA;
  new B.HemisphericLight('fill',new B.Vector3(0,1,0),scene).intensity=.83;
  const keyLight=new B.DirectionalLight('key',new B.Vector3(-.6,-1,.35),scene);
  keyLight.intensity=1.85;
  const strip=new B.DirectionalLight('strip',new B.Vector3(.26,-1,-.38),scene);
  strip.diffuse=new B.Color3(.16,.18,.21);
  strip.specular=new B.Color3(.76,.87,1);
  strip.intensity=1.6;
  const edge=new B.DirectionalLight('rim',new B.Vector3(1,-.28,-1),scene);
  edge.diffuse=new B.Color3(.38,.66,1);edge.intensity=1.45;
  B.SceneLoader.ImportMeshAsync('','./assets/',modelFile(id),scene,undefined,'.glb').then(({meshes})=>{
   if(display!==scene)return;
   const root=meshes[0];
   root.rotationQuaternion=null;paintHull(root,id);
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
