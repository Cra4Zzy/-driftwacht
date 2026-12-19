import {dockPoint} from './space.js';
export const docks=['D-09 · Aegis','D-09 · Vantar','D-09 · Nexus'];
export const colors=['#77bbff','#ffae57','#43f4eb'];
export function station(scene,i){
 const B=globalThis.BABYLON,M=B.MeshBuilder,parts=[];
 const count=[6,4,3][i];
 function metal(hex,lit=false){
  const m=new B.StandardMaterial('dock',scene);
  m.diffuseColor=B.Color3.FromHexString(hex).scale(lit?1:.72);
  if(lit)m.emissiveColor=m.diffuseColor.scale(1.6);
  m.specularColor=new B.Color3(.44,.51,.63);return m;
 }
 const armor=metal('#566579'),dark=metal('#172236'),white=metal('#adbed0'),neon=metal(colors[i],true),gold=metal('#ffbb55',true);
 function place(mesh,m,r,y,a=0){
  mesh.material=m;mesh.position.set(r*Math.sin(a),y,r*Math.cos(a));mesh.rotation.y=a;
  parts.push(mesh);
 }
 function ring(d,h,y,m){place(M.CreateTorus('rail',{diameter:d,thickness:h,tessellation:48},scene),m,0,y)}
 function deck(d,h,y,m){place(M.CreateCylinder('dock',{diameter:d,height:h,tessellation:64},scene),m,0,y)}
 deck(12,2,0,dark);deck(11,.6,1,armor);deck(8,.4,1.4,dark);deck(4,1,1.7,white);
 ring(6,.25,1.7,neon);ring(11,.22,1.4,white);ring(19,1.5,0,dark);ring(19,.23,.8,neon);
 ring(26,.6,-.5,armor);ring(27,.14,-.4,neon);
 for(let j=0;j<count;j++){
  const a=j*Math.PI*2/count;
  const block=(w,h,d,r,y,m,t=0)=>place(M.CreateBox('bay',{width:w,height:h,depth:d},scene),m,r,y,a+t);
  block(3,1,9,8,0,armor);block(1,.3,7,8,.6,dark);block(.22,.2,6,8,.8,neon);
  block(5,2,4,12,0,dark);block(4.5,.9,3.8,12,1.25,white);
  block(2.4,.4,3.8,12,1.8,armor);block(1.7,.1,2.7,12,2.05,dark);
  for(let n=-2;n<=2;n++)block(1.3,.14,.12,12+n*.5,2.16,n===2?gold:neon);
  for(const sign of [-1,1]){
   block(.5,2.7,5,12,.25,armor,.2*sign);
   block(.36,.3,1,13.7,1.6,gold,.16*sign);
   for(let l=0;l<4;l++)block(.67,.4,.65,9.5,.85,white,sign*(.26+l*.09));
  }
 }
 // Underslung reactor and stepped, ribbed landing collar.
 deck(10,3,-2.36,armor);deck(8,2,-4.58,dark);
 ring(8.15,.28,-4.9,neon);ring(13,.88,-2.3,dark);
 ring(24,.81,-1.62,white);ring(25,.28,-1.3,gold);
 deck(5.2,.51,2.38,dark);deck(3.96,1.31,3.12,armor);
 ring(3.95,.18,3.55,neon);deck(3,.53,3.95,white);
 deck(2.4,.32,4.27,dark);ring(1.95,.13,4.48,neon);
 for(let j=0;j<48;j++){
  const a=j*Math.PI/24;
  place(M.CreateBox('rib',{width:1.04,height:.69,depth:2.08},scene),j%4?armor:white,9.43,.89,a);
  place(M.CreateBox('beacon',{width:.53,height:.15,depth:.19},scene),j%4?neon:gold,8.52,1.27,a);
  if(j%8===0){
   place(M.CreateCylinder('pylon',{diameter:.27,height:3.71,tessellation:12},scene),white,5.32,2.1,a);
   place(M.CreateSphere('lamp',{diameter:.41,segments:6},scene),gold,5.32,4.06,a);
  }
 }
 // Merge by material so the hardware does not cost a draw call per bolt.
 function assemble(list,parent){
  for(const m of new Set(list.map(p=>p.material))){
   const merged=B.Mesh.MergeMeshes(list.filter(p=>p.material===m),true,true);
   merged.parent=parent;merged.isPickable=false;
  }
 }
 const root=new B.TransformNode('D-09',scene);
 root.position.set(dockPoint.x,-5.2,dockPoint.z);
 assemble(parts,root);parts.length=0;
 const rotor=new B.TransformNode('traffic ring',scene);rotor.parent=root;
 for(let j=0;j<24;j++){
  const a=j*Math.PI/12;
  place(M.CreateBox('gantry',{width:1.49,height:.37,depth:.54},scene),dark,6.83,1.46,a);
  place(M.CreateBox('window',{width:1.05,height:.12,depth:.22},scene),j%6?neon:gold,6.83,1.69,a);
 }
 assemble(parts,rotor);
 root.rotor=rotor;
 const path=Array.from({length:97},(_,j)=>new B.Vector3(Math.cos(j*Math.PI/48)*16,-.6,Math.sin(j*Math.PI/48)*16));
 const zone=M.CreateDashedLines('Schutzzone',{points:path,dashSize:3,gapSize:2,dashNb:104},scene);
 zone.color=B.Color3.FromHexString('#50e8ff');zone.parent=root;zone.isPickable=false;
 return root;
}
