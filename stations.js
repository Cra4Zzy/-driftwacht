export const docks=['Nexus • Helix','Kryon • Hochofen','Void • Umbra'];
export const colors=['#40eaff','#ff5366','#bf89ff'];
export function station(scene,i){
 const B=globalThis.BABYLON,M=B.MeshBuilder,parts=[];
 const count=[6,4,3][i];
 function metal(hex,lit=false){
  const m=new B.StandardMaterial('dock',scene);
  m.diffuseColor=B.Color3.FromHexString(hex).scale(lit?1:.32);
  if(lit)m.emissiveColor=m.diffuseColor.scale(1.6);
  m.specularColor=new B.Color3(.12,.17,.22);return m;
 }
 const armor=metal('#566579'),dark=metal('#172236'),white=metal('#adbed0'),neon=metal(colors[i],true),gold=metal('#ffbb55',true);
 function place(mesh,m,r,y,a=0){
  mesh.material=m;mesh.position.set(r*Math.sin(a),y,r*Math.cos(a));mesh.rotation.y=a;
  parts.push(mesh);
 }
 function ring(d,h,y,m){place(M.CreateTorus('rail',{diameter:d,thickness:h,tessellation:96},scene),m,0,y)}
 function deck(d,h,y,m){place(M.CreateCylinder('dock',{diameter:d,height:h,tessellation:count*4},scene),m,0,y)}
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
 const mesh=B.Mesh.MergeMeshes(parts,true,true,undefined,false,true);
 mesh.position.set(-19,-3,10);mesh.isPickable=false;
 return mesh;
}
