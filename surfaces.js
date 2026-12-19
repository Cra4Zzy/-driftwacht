import {sheet} from './art.js';
// Map selected illustrations to world-space sprites. Dark pixels on the
// outer edge feather away. The centre retains its original black plating.
const cache=new WeakMap();
const shapes={
 dock:[2,96,70,190,154,[[0,99],[30,94],[30,80],[0,76],[0,49],[42,50],[67,42],[68,24],[86,21],[88,0],[106,0],[106,24],[121,24],[121,45],[149,61],[154,73],[190,70],[190,104],[138,128],[99,154],[69,152],[68,126],[42,120],[0,149]]],
 debris:[3,562,254,36,47],violet:[3,7,259,87,91],gold:[3,747,52,81,76],ice:[3,775,190,61,72],
 rock:[2,772,74,47,44],fire:[3,571,202,97,61]
};
export function surface(scene,key,size,root,replace=null){
 const B=globalThis.BABYLON;
 if(!cache.has(scene))cache.set(scene,new Map());
 const map=cache.get(scene);
 const [i,x,y,w,h,outline]=shapes[key];
 if(!map.has(key)){
  const material=new B.StandardMaterial(key,scene);
  material.disableLighting=true;material.backFaceCulling=false;
  material.emissiveColor=B.Color3.White();material.useAlphaFromDiffuseTexture=true;
  const image=new Image();
  const ready=new Promise(resolve=>{
   image.onerror=()=>resolve(false);
   image.onload=()=>{
    try{
     const texture=new B.DynamicTexture(key,{width:w*2,height:h*2},scene,true);
     const ctx=texture.getContext();
     ctx.drawImage(image,2*x,2*y,2*w,2*h,0,0,w*2,h*2);
     const pixels=ctx.getImageData(0,0,2*w,2*h);
     const a=pixels.data;
     for(let j=0;j<a.length;j+=4){
      const u=j/4%(w*2)/w-1,v=Math.floor(j/(w*8))/h-1;
      const intensity=Math.max(a[j],a[j+1],a[j+2]);
      const edge=Math.min(1,(1-Math.max(Math.abs(u),Math.abs(v)))*16);
      const alpha=key==='fire'?intensity/115:(intensity-12)/28;
      a[j+3]=255*Math.max(0,Math.min(edge,Math.max(key==='fire'?0:(.52-u*u-v*v)*6,alpha)));
     }
     ctx.putImageData(pixels,0,0);
     if(outline){
      ctx.globalCompositeOperation='destination-in';ctx.beginPath();
      for(const [u,v] of outline)ctx.lineTo(u*2,v*2);
      ctx.closePath();ctx.fillStyle='#fff';ctx.fill();
     }
     texture.hasAlpha=true;texture.update(true);
     material.diffuseTexture=texture;
     if(key==='fire')material.alphaMode=B.Engine.ALPHA_ADD;
     resolve(true);
    }catch{resolve(false)}
   };
   image.src=sheet(i);
  });
  map.set(key,{material,ready});
 }
 const {material,ready}=map.get(key);
 const p=B.MeshBuilder.CreatePlane(key,{width:size,height:size*h/w},scene);
 p.parent=root;p.material=material;p.isPickable=false;
 p.rotation.x=Math.PI/2;p.isVisible=false;
 ready.then(ok=>{
  if(!ok||p.isDisposed())return;
  p.isVisible=true;if(replace)replace.isVisible=false;
 });
 return p;
}
