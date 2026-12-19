// Each class shares one set of faceted, flat-shaded meshes across the sector.
export function buildRaiders(scene,types){
 const B=globalThis.BABYLON;
 return types.map((type,k)=>{
  const groups=new Map();
  function surface(name,color,emission=0){
   const mat=new B.StandardMaterial(name,scene);
   mat.diffuseColor=color.scale(.63);
   mat.emissiveColor=color.scale(emission||.19);
   mat.specularColor=new B.Color3(.19,.21,.23);
   mat.backFaceCulling=false;
   groups.set(mat,[]);
   return mat;
  }
  const dark=surface('Reactor',B.Color3.FromHexString('#293649'));
  const silver=surface('Edge armour',B.Color3.FromHexString('#92a6ba'));
  const paint=surface('Hull',type.color.scale(.64));
  const lamp=surface('Radiator',type.color,.74);
  function mount(part,material,x,y,z){
   part.position.set(x,y,z);
   part.material=material;
   groups.get(material).push(part);
   return part;
  }
  function block(mat,x,y,z,width,height,depth){
   return mount(B.MeshBuilder.CreateBox('module',{width,height,depth},scene),mat,x,y,z);
  }
  // Loft four-sided ribs across the length of the fuselage and wing pods.
  function shell(mat,hand,sections){
   const data=new B.VertexData(),vertices=[],triangles=[];
   for(const [x,z,width,depth] of sections){
    const base=vertices.length/3;
    vertices.push(hand*x,depth,z,hand*(x-width),.04,z,hand*x,-depth*.55,z,hand*(x+width),.04,z);
    if(!base)continue;
    for(let i=0;i<4;i++){
     const a=base+i,b=base+(i+1)%4;
     triangles.push(a-4,b-4,a,b-4,b,a);
    }
   }
   data.positions=vertices;data.indices=triangles;data.normals=[];
   data.uvs=new Array(vertices.length/3*2).fill(0);
   B.VertexData.ComputeNormals(vertices,triangles,data.normals);
   const part=new B.Mesh('Carapace',scene);data.applyToMesh(part);
   part.convertToFlatShadedMesh();
   // Correct mirrored and swept sections independently so both wings
   // receive the same key light, including the rear-facing scout fins.
   const positions=part.getVerticesData(B.VertexBuffer.PositionKind);
   const normals=part.getVerticesData(B.VertexBuffer.NormalKind);
   for(let j=0;j<positions.length;j+=9){
    const top=positions[j+1]+positions[j+4]+positions[j+7]>.12;
    if((normals[j+1]>0)!==top)for(let v=0;v<9;v++)normals[j+v]*=-1;
   }
   part.setVerticesData(B.VertexBuffer.NormalKind,normals);
   mount(part,mat,0,0,0);
  }
  const profiles=[
   [[1,-2,.35,.4],[3,-2.8,1,.6],[4.5,-4,.04,.12]],
   [[1,-2.5,.4,.7],[3.3,.5,1.2,.9],[3.5,2,.75,.66],[2.9,5,.06,.12]],
   [[2,-4,.62,.48],[3,-2,1.5,1.2],[3,1,1.65,1.4],[2.5,3.8,.14,.4]]
  ];
  shell(dark,1,[[0,-4,.14,.3],[0,-1,2.4,1.2],[0,2,1.3,1],[0,5,.04,.1]]);
  shell(paint,1,[[0,-3.6,.24,.64],[0,-1,1.44,1.55],[0,1.5,1,1.21],[0,4,.08,.51]]);
  for(const s of [-1,1]){
   shell(silver,s,profiles[k]);
   block(dark,s*1.95,0,-1.15,2.8,.55,2.1).rotation.y=s*.18;
   block(silver,s*1.7,.45,-1.74,1.12,.62,3.1);
   block(paint,s*1.7,.83,-1.74,.81,.19,2.7);
   for(let j=0;j<4;j++)block(dark,s*1.7,.97,-2.7+j*.39,.56,.11,.21);
   block(lamp,s*1.7,.48,-3.35,.86,.49,.32);
   block(dark,s*1.55,.5,1.29,.43,.43,3.69);
   block(lamp,s*1.55,.56,3.15,.31,.3,.2);
   for(const z of [.2,.58,2.38,2.74])block(silver,s*1.55,.52,z,.51,.49,.14);
   block(silver,s*.78,1.07,-.82,.15,.13,2.57).rotation.y=-s*.12;
   block(paint,s*2.52,.41,-1.34,.4,.18,1.59).rotation.y=s*.23;
   block(lamp,s*2.62,.49,-.58,.11,.08,.37);
   for(let j=0;j<3;j++)block(silver,s*.43,1.26,-1.72+j*.33,.39,.19,.11);
   if(k===2)for(let j=0;j<4;j++)block(silver,s*3,1.2,-1.9+j*.79,1.07,.26,.54);
  }
  block(silver,0,1.32,.22,.93,.21,1.78);
  block(dark,0,1.48,.21,.76,.22,1.51);
  block(lamp,0,1.6,.64,.59,.08,.31);
  const parts=Array.from(groups.values(),meshes=>{
   const master=B.Mesh.MergeMeshes(meshes,true,true);
   master.isPickable=false;master.setEnabled(false);
   return master;
  });
  return root=>{
   for(const master of parts){
    const instance=master.createInstance(type.name);
    instance.parent=root;instance.setEnabled(true);
   }
  };
 });
}
