import {record} from './contracts.js';
import {cue} from './audio.js';
import {oreField} from './space.js';
import {salvageReward} from './equipment.js';
import {minerals as names} from './progression.js';
import {surface} from './surfaces.js';
export const values=[16,22,72,14,30,57,180];
export const buyPrices=[130,180,840,240,330,430,1680];

export function salvage(scene,ship,player,stored,persist,initialSector=0,notify=()=>{},sectors){
 const B=globalThis.BABYLON,V=B.Vector3;
 const cargo=names.map((_,i)=>Number.isInteger(stored.cargo?.[i])&&stored.cargo[i]>=0?stored.cargo[i]:0);
 const total=()=>cargo.reduce((a,b)=>a+b,0);

 const drops=[],mats=['#47dfff','#ff982e','#ad61ef','#df755a','#85ffcc','#b76ef0'].map(c=>{
  const m=new B.StandardMaterial('crystal',scene);m.diffuseColor=B.Color3.FromHexString(c);
  m.emissiveColor=m.diffuseColor.scale(.5);return m
 });
 const matrix=new B.StandardMaterial('iron matrix',scene);
 matrix.diffuseColor=new B.Color3(.16,.18,.21);
 matrix.specularColor=new B.Color3(.48,.44,.38);
 const deposits=mats.map((mat,index)=>{
  const pieces=[];
  const base=B.MeshBuilder.CreateIcoSphere('mineral matrix',{radius:1.55,subdivisions:1,flat:true},scene);
  base.scaling.set(1.2,.60,.82);base.material=matrix;pieces.push(base);
  const count=[6,9,7,5,8,4][index];
  for(let n=0;n<count;n++){
   const angle=n*2.39996, radius=n===0?0:1.18, h=(n===0?3.7:1.9+(n%3)*.42)*[1,.74,.9,.51,1.22,1.05][index];
   const options={height:h,diameterTop:index===0?.66:.96,diameterBottom:.48,tessellation:index===0?5:6};
   const body=B.MeshBuilder.CreateCylinder('prism',options,scene);
   const tip=B.MeshBuilder.CreateCylinder('cleavage',{...options,height:h*.35,diameterTop:0,diameterBottom:options.diameterTop},scene);
   tip.parent=body;tip.position.y=h*.675;
   body.position.set(Math.cos(angle)*radius,h*.42,Math.sin(angle)*radius);
   body.rotation.set(Math.sin(angle)*.48,angle,-Math.cos(angle)*.48);
   body.material=tip.material=mat;pieces.push(body,tip);
  }
  const mesh=B.Mesh.MergeMeshes(pieces,true,true,undefined,false,true);
  mesh.setEnabled(false);mesh.isPickable=false;
  return mesh;
 });
 // Only instantiate nearby objects. Distant fields keep their positions and
 // respawn timers while the camera crosses a sector.
 let sector=initialSector,active=null,elapsed=0,time=0;
 const veins=[];
 const range=()=>player.role===1?10:5;
 function loot(position){drop(position,3)}
 const reserve=new Map();
 function restore(d){
  d.root.scaling.setAll(1);d.root.position.copyFrom(d.origin);d.root.rotation.y=0;
 }
 const cancel=()=>{if(active)restore(active);active=null;elapsed=0};
 const shine=new B.StandardMaterial('ore glint',scene);
 shine.disableLighting=true;shine.emissiveColor=new B.Color3(.93,.98,1);
 shine.alphaMode=B.Engine.ALPHA_ADD;
 const texture=new B.DynamicTexture('specular',64,scene,false);
 const ctx=texture.getContext(),pixels=ctx.getImageData(0,0,64,64);
 for(let j=0;j<4096;j++){
  const x=Math.abs(j%64-32)/32,y=Math.abs((j>>6)-32)/32;
  const a=Math.exp(-9*Math.hypot(x,y))+.65*Math.exp(-32*Math.min(x,y)-2.8*Math.max(x,y));
  pixels.data.set([255,255,255,Math.min(255,255*a)],j*4);
 }
 ctx.putImageData(pixels,0,0);texture.hasAlpha=true;texture.update();
 shine.opacityTexture=texture;
 function remove(d){
  d.root.dispose();drops.splice(drops.indexOf(d),1);
  if(d.vein)d.vein.live=false;
 }
 function drop(pos,i,vein=null){
  if(i===3&&vein)return;
  if(!vein&&drops.filter(d=>!d.vein).length>=12)remove(drops.find(d=>!d.vein&&d!==active));
  const root=new B.TransformNode('ore',scene);
  root.position.set(pos.x,0,pos.z);
  const mineral=deposits[i].createInstance('mineral deposit');
  mineral.parent=root;mineral.setEnabled(true);mineral.isPickable=false;
  const phase=pos.x*.37+pos.z*.16;
  const sprite=!vein&&[0,1,2,4].includes(i)?'gem':'ore';
  const face=surface(scene,i===3?'salvage':sprite+i,i===3?5.1:(vein?6.35:5.7)+.55*Math.cos(phase),root,mineral);
  face.rotation.y=i===3?-.32:.35*Math.sin(phase);
  const glint=B.MeshBuilder.CreatePlane('ore reflection',{size:3.1},scene);
  glint.material=shine;glint.parent=root;glint.rotation.x=Math.PI/2;
  glint.position.set(-.65,.48,.65);glint.alphaIndex=2;glint.isPickable=false;
  if(vein)vein.live=true;
  drops.push({root,i,vein,face,mineral,glint,phase,origin:root.position.clone()});
 }
 function stream(){
  const view=scene.activeCamera;
  const x=ship.position.x,z=ship.position.z;
  const width=Math.max(125,(view?.orthoRight||0)+20);
  const height=Math.max(105,(view?.orthoTop||0)*1.12+20);
  for(let n=drops.length-1;n>=0;n--){
   const d=drops[n],p=d.root.position;
   if(d!==active&&d.vein&&(Math.abs(x-p.x)>width+30||Math.abs(z-p.z)>height+30))remove(d);
  }
  for(const v of veins){
   if(!v.live&&v.ready<=time&&Math.abs(v.pos.x-x)<width&&Math.abs(v.pos.z-z)<height)drop(v.pos,v.i,v);
  }
 }
 function reset(nextSector=sector){
  cancel();sector=nextSector;veins.length=0;
  for(const d of drops)d.root.dispose();drops.length=0;
  const field=sectors[sector].ores;
  function add(x,z,i){
   const key=sector+'/'+veins.length;
   veins.push({key,pos:new V(x,0,z),i,ready:reserve.get(key)||0,live:false})
  }
  for(const [x,z,i] of oreField(sector,sectors[sector],field))add(x,z,i);
  stream();
 }
 function pick(p,tolerance=2.6){
  let nearest=null,best=tolerance*tolerance;
  for(const d of drops){
   const q=d.root.position,dist=(q.x-p.x)**2+(.905*(q.z-p.z))**2;
   if(dist<best){nearest=d;best=dist}
  }
  return nearest;
 }
 function request(d){
  if(!drops.includes(d)||player.dead)return null;
  if(total()>=player.cargoLimit){cancel();notify('Frachtraum voll · Handel [F]');return null}
  if(d!==active){cancel();active=d}
  const p=d.root.position,delta=ship.position.subtract(p);
  // Stop just inside tractor range, so the rock stays visible beside the hull.
  return p.add(delta.scale(Math.min(1,(range()-.25)/Math.max(.001,delta.length()))));
 }
 function tick(dt){
  time+=dt;stream();
  for(const d of drops){
   d.mineral.rotation.y+=dt*.48;
   if(d.i===3)d.face.rotation.y=-.32+.15*Math.sin(time+d.phase);
   d.face.position.y=.32*Math.sin(d.phase+time*1.7);
   const flash=Math.max(0,Math.sin(d.phase+time*1.24))**30;
   d.glint.isVisible=flash>.05;d.glint.scaling.setAll(flash);
  }
  if(!active)return;
  const cap=player.cargoLimit;
  if(player.dead||total()>=cap){cancel();return}
  if(V.Distance(ship.position,active.origin)>range()){elapsed=0;restore(active);return}
  elapsed+=dt;
  if(elapsed<1.45){
   // Arc below the ship toward the ventral hatch before rising into it.
   const t=Math.max(0,(elapsed-.24)/1.21),u=t*t*(3-2*t),d=active;
   const arc=Math.sin(t*Math.PI);
   V.LerpToRef(d.origin,ship.position,u,d.root.position);
   d.root.position.z-=arc*5.8;d.root.position.y=-arc*2.7-.55*u;
   d.root.scaling.setAll(1-.94*u*u);
   d.root.rotation.y=t*3.4;
   return;
  }
  const d=active,i=d.i,{amount,xp}=i===3?{amount:1,xp:0}:salvageReward(player,cap-total());
  cargo[i]+=amount;player.xp+=xp;cue('ore');
  if(d.vein)record(player,'mine',sector,i,amount);
  if(d.vein)reserve.set(d.vein.key,d.vein.ready=time+90);
  cancel();remove(d);persist();
  notify('+'+amount+' '+names[i]+(xp?'  ·  +'+xp+' EP':'')+'  ·  '+total()+'/'+cap);
 }
 reset();return {tick,reset,drop,cargo,total,loot,pick,request,cancel,
  get depositCount(){return veins.length},get active(){return active},get progress(){return elapsed/1.45}};
}
