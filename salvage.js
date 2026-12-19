import {minerals as names} from './progression.js';
const values=[65,90,420,120,165,215,840];
const $=id=>document.getElementById(id);
export function salvage(scene,ship,player,stored,persist,drawShop,initialSector=0){
 const B=globalThis.BABYLON,V=B.Vector3,cap=40;
 const cargo=names.map((_,i)=>Number.isInteger(stored.cargo?.[i])&&stored.cargo[i]>=0?stored.cargo[i]:0);
 const total=()=>cargo.reduce((a,b)=>a+b,0);
 if(total()>cap)cargo.fill(0);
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
 function draw(){
  $('hold').textContent='FRACHT　'+total()+' / '+cap;
  $('oreCards').replaceChildren();
  names.forEach((name,i)=>{
   const card=document.createElement('div');
   card.innerHTML='<strong>'+name+' × '+cargo[i]+'</strong><img alt="" src="assets/ore'+i+'.png"><small>'+values[i]+' CR pro Stück</small>';
   const sell=document.createElement('button');sell.textContent='Alle verkaufen · '+cargo[i]*values[i]+' CR';sell.disabled=!cargo[i];
   sell.onclick=()=>{player.credits+=cargo[i]*values[i];cargo[i]=0;commit(name+' verkauft.')};
   card.append(sell);$('oreCards').append(card)
  });
  $('alloy').disabled=cargo[2]<1||cargo[5]<2;
  $('delivery').disabled=cargo[3]<4||cargo[4]<2;
  $('refine').disabled=cargo[0]<2||cargo[1]<2;
 }
 function commit(msg){persist();draw();drawShop();$('eqMessage').textContent=msg}
 $('refine').onclick=()=>{
  if(cargo[0]<2||cargo[1]<2)return;
  cargo[0]-=2;cargo[1]-=2;cargo[2]++;player.xp+=60;commit('Prismat hergestellt.')
 };
 $('alloy').onclick=()=>{
  if(cargo[2]<1||cargo[5]<2)return;
  cargo[2]--;cargo[5]-=2;cargo[6]++;player.xp+=140;commit('Sternlegierung gegossen · +140 XP');
 };
 $('delivery').onclick=()=>{
  if(cargo[3]<4||cargo[4]<2)return;
  cargo[3]-=4;cargo[4]-=2;player.xp+=320;player.credits+=1100;commit('Versorgungsauftrag erfüllt · +1.100 CR · +320 XP');
 };
 let sector=initialSector;
 const veins=[],fields=[[0,3,4],[1,3,5],[0,4,5]];
 function loot(){const field=fields[sector];return field[Math.floor(Math.random()*field.length)]}
 function drop(pos,i,vein=null){
  if(!vein&&drops.filter(d=>!d.vein).length>=12){
   const index=drops.findIndex(d=>!d.vein);drops.splice(index,1)[0].root.dispose();
  }
  const root=new B.TransformNode('ore',scene);root.position.copyFrom(pos);
  const mineral=deposits[i].createInstance('mineral deposit');
  mineral.parent=root;mineral.setEnabled(true);mineral.isPickable=false;
  drops.push({root,i,vein})
 }
 function reset(nextSector=sector){
  sector=nextSector;veins.length=0;
  for(const d of drops)d.root.dispose();drops.length=0;
  const field=fields[sector];
  [[20,17],[-12,-28],[57,-31],[-49,34],[97,54],[-107,-65],[78,88],[-82,72],[49,-93]].forEach(([x,z],j)=>{
   const i=j===0?0:j===1?1:field[(j-2)%field.length];
   const vein={pos:new V(x,0,z),i,time:0};veins.push(vein);drop(vein.pos,i,vein);
  });
 }
 function tick(dt){
  for(const vein of veins){
   if(vein.time<=0)continue;
   vein.time-=dt;if(vein.time<=0)drop(vein.pos,vein.i,vein);
  }
  for(let j=drops.length-1;j>=0;j--){
   const {root,i,vein}=drops[j];root.rotation.y+=dt*.48;
   if(V.Distance(ship.position,root.position)>5||total()>=cap)continue;
   const amount=Math.min(2,cap-total());cargo[i]+=amount;player.xp+=amount*12;if(vein)vein.time=55;
   root.dispose();drops.splice(j,1);draw();persist();
   $('receipt').textContent='+'+amount+' '+names[i]+'　•　'+total()+'/'+cap;
   $('receipt').animate([{opacity:1},{opacity:1,offset:.7},{opacity:0}],2200)
  }
 }
 draw();reset();return {tick,reset,drop,cargo,draw,loot};
}
