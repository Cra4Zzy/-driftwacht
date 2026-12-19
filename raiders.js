// Each class shares one set of smooth, instanced meshes across the sector.
export function buildRaiders(scene,types){
 const B=globalThis.BABYLON;
 return types.map((type,k)=>{
  const groups=new Map();
  function surface(name,color,emission=0){
   const mat=new B.StandardMaterial(name,scene);
   mat.diffuseColor=color.scale(.63);
   mat.emissiveColor=color.scale(emission||.085);
   mat.specularColor=new B.Color3(.58,.65,.76);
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
  // Rounded cross sections swept along a cubic spline, sharing normals at the seams.
  function shell(mat,hand,sections){
   const data=new B.VertexData(),vertices=[],triangles=[],sides=16;
   const steps=(sections.length-1)*5;
   for(let j=0;j<=steps;j++){
    const i=Math.min(sections.length-2,Math.floor(j/5)),t=j/5-i;
    const [x,z,width,depth]=sections[i].map((p,k)=>{
     const q=sections[i+1][k],a=sections[Math.max(0,i-1)][k],b=sections[Math.min(i+2,sections.length-1)][k];
     return p+.5*t*(q-a+t*(2*a-5*p+4*q-b+t*(3*(p-q)+b-a)));
    });
    for(let n=0;n<sides;n++){
     const a=2*Math.PI*n/sides,h=Math.sin(a);
     vertices.push(hand*(x+Math.cos(a)*width),h*depth*(h<0 ? .58 : 1),z);
     if(!j)continue;
     const l=j*sides+n,r=j*sides+(n+1)%sides;
     triangles.push(l-sides,l,r,r,r-sides,l-sides);
    }
   }
   for(let i=1;i<sides-1;i++){
    const end=steps*sides;
    triangles.push(0,i,i+1,end,end+i+1,end+i);
   }
   if(hand*(sections[sections.length-1][1]-sections[0][1])<0)triangles.reverse();
   data.positions=vertices;data.indices=triangles;data.normals=[];
   data.uvs=new Array(vertices.length/3*2).fill(0);
   B.VertexData.ComputeNormals(vertices,triangles,data.normals);
   const part=new B.Mesh('Carapace',scene);data.applyToMesh(part);
   mount(part,mat,0,0,0);
  }
  const profiles=[
   [[.88,-1,.29,.26],[2.65,-1.8,1.2,.63],[4,-3,.74,.34],[4.75,-4.58,.04,.08]],
   [[1,-2.5,.4,.7],[3.25,-1.25,1.17,.77],[4.16,.65,.95,.6],[4,2.94,.69,.36],[3.22,5.3,.04,.08]],
   [[2,-4,.62,.48],[3,-2,1.5,1.2],[3,1,1.65,1.4],[2.5,3.8,.14,.4]],
   [[1,-1,.3,.2],[3,-2,.7,.42],[5,-5,.09,.08]],
   [[1,-2,.6,.4],[4,-1,1,.6],[5,2,.56,.45],[3,6,.05,.1]],
   [[2,-4,.8,.6],[3,-2,1.9,1.3],[3,2,1.6,1],[3,3,1,.8]],
   [[1,-1,.4,.7],[3,-2,.91,.39],[4,-4,.63,.3],[4.4,-7,.06,.12]],
   [[2,-3,.5,.5],[3,-1,1.32,.93],[3.6,3,.91,.6],[4.6,6,.18,.16]],
   [[1,-3,.7,.4],[4,-1,2.4,1.2],[5,2,1.2,.9],[3,5,.24,.21]]
  ];
  shell(dark,1,[[0,-4,.14,.3],[0,-1,2.4,1.2],[0,2,1.3,1],[0,5,.04,.1]]);
  shell(paint,1,[[0,-3.6,.24,.64],[0,-1,1.44,1.55],[0,1.5,1,1.21],[0,4,.08,.51]]);
  for(const s of [-1,1]){
   shell(silver,s,profiles[k]);
   block(dark,s*1.95,0,-1.15,2.8,.55,2.1).rotation.y=s*.18;
   function tube(material,x,y,z,d,h){
    const part=B.MeshBuilder.CreateCylinder('turbine',{diameter:d,height:h,tessellation:18},scene);
    mount(part,material,s*x,y,z).rotation.x=Math.PI/2;
   }
   tube(silver,1.7,.43,-1.74,1.17,3.06);
   tube(dark,1.7,.43,-3.22,1.27,.4);
   tube(lamp,1.7,.43,-3.46,.86,.12);
   tube(dark,1.7,.43,-2.78,1.2,.1);
   block(paint,s*1.7,.83,-1.74,.81,.19,2.7);
   for(let j=0;j<4;j++)block(dark,s*1.7,.97,-2.7+j*.39,.56,.11,.21);

   tube(dark,1.55,.5,1.29,.45,3.69);
   block(lamp,s*1.55,.56,3.15,.31,.3,.2);
   for(const z of [.2,.58,2.38,2.74])tube(silver,1.55,.52,z,.54,.14);
   block(silver,s*.78,1.07,-.82,.15,.13,2.57).rotation.y=-s*.12;
   block(paint,s*2.52,.41,-1.34,.4,.18,1.59).rotation.y=s*.23;
   block(lamp,s*2.62,.49,-.58,.11,.08,.37);
   for(let j=0;j<3;j++)block(silver,s*.43,1.26,-1.72+j*.33,.39,.19,.11);
   if(k===6||k===8)shell(paint,s,[[1,-1,.41,.38],[3,1,.96,.54],[2.5,5,.09,.07]]);
   if(k===7||k===8){tube(dark,3.47,.56,2,1,4);tube(lamp,3.47,.56,4,.74,.16)}
   if(k===2||k===5||k===8)for(let j=0;j<4;j++)block(silver,s*3,1.2,-1.9+j*.79,1.07,.26,.54);
  }
  mount(B.MeshBuilder.CreateSphere('visor',{diameterX:1.32,diameterY:.88,diameterZ:2.61,segments:12},scene),dark,0,1.36,.41);
  mount(B.MeshBuilder.CreateSphere('sensor',{diameterX:.81,diameterY:.28,diameterZ:1.09,segments:10},scene),lamp,0,1.61,.91);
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
