import {sheet,url,hulls} from './art.js';
// Baked metal and ore have their own lighting. Sample the source alpha
// directly, without additive blending or emissive white in the glow pass.
const cache=new WeakMap();
const shapes={
 salvage:['foundry/salvage',0,0,384,384],
 dock:['d09',0,0,960,640],
 debris:[3,1124,508,72,94],rock:[2,1544,148,94,88],fire:[3,1142,404,194,122]
};
for(let i=0;i<7;i++)shapes['ore'+i]=['ore'+i,0,0,520,346];
for(let i=0;i<12;i++)shapes['flight'+i]=['flight'+i,0,0,192,128];
for(const i of [0,1,2,4])shapes['gem'+i]=['studio/ore'+i,0,0,488,548];
for(const id of Object.keys(hulls))shapes[id]=['studio/'+id,0,0,1024,1024];
for(const [prefix,count,side] of [['gate',3,640],['patrol',9,416]]){
 for(let i=0;i<count;i++)shapes[prefix+i]=['foundry/'+prefix+i,0,0,side,side];
}
// The flight view and the shipyard share the same high-detail hull portraits.
for(const id of [...Object.keys(hulls),'manta'])shapes['pilot-'+id]=['foundry/'+id,0,0,768,512];
shapes.aperture=['classic/gear',842,1072,280,280];
export function surface(scene,key,size,root,replace=null,onReady=null){
 const B=globalThis.BABYLON;
 if(!cache.has(scene))cache.set(scene,new Map());
 const map=cache.get(scene);
 const [source,x,y,w,h]=shapes[key],sprite=typeof source==='string';
 if(!map.has(key)){
  const material=new B.PBRMaterial(key,scene);
  material.unlit=true;material.backFaceCulling=false;
  material.albedoColor=(sprite&&source.startsWith('foundry/'))||hulls[key]||key.startsWith('ore')?new B.Color3(1,1,1):new B.Color3(.86,.86,.86);
  material.useAlphaFromAlbedoTexture=true;
  material.transparencyMode=B.Material.MATERIAL_ALPHABLEND;
  material.metallic=0;material.roughness=1;
  const image=new Image();
  const ready=new Promise(resolve=>{
   image.onerror=()=>resolve(false);
   image.onload=()=>{
    try{
     const texture=new B.DynamicTexture(key,{width:w,height:h},scene,true);
     const ctx=texture.getContext();
     ctx.drawImage(image,x,y,w,h,0,0,w,h);
     if(key==='aperture'){
      const pixels=ctx.getImageData(0,0,w,h),a=pixels.data;
      for(let j=0;j<a.length;j+=4){
       const l=Math.max(a[j],a[j+1],a[j+2]);
       a[j+3]=255*Math.min(1,Math.max(0,(l-5)/16));
      }
      ctx.putImageData(pixels,0,0);
     }
     if(key.startsWith('gem')){
      // Fade the dark studio background while retaining the faceted centre.
      const pixels=ctx.getImageData(0,0,w,h),a=pixels.data;
      for(let j=0;j<a.length;j+=4){
       const u=(j/4%w)/w-.5,v=Math.floor(j/(w*4))/h-.48;
       const edge=Math.max(Math.abs(u),Math.abs(v));
       const light=Math.max(a[j],a[j+1],a[j+2]);
       a[j+3]=255*Math.max(0,Math.min(1,(.47-edge)*18,Math.max((light-54)/45,(.24-Math.hypot(u,v))*20)));
      }
      ctx.putImageData(pixels,0,0);
     }
     if(!sprite){
      const pixels=ctx.getImageData(0,0,w,h),a=pixels.data;
      for(let j=0;j<a.length;j+=4){
       const u=(j/4%w)*2/w-1,v=Math.floor(j/(w*4))*2/h-1;
       const intensity=Math.max(a[j],a[j+1],a[j+2]);
       const edge=Math.min(1,(1-Math.max(Math.abs(u),Math.abs(v)))*16);
       const alpha=key==='fire'?intensity/115:(intensity-12)/28;
       a[j+3]=255*Math.max(0,Math.min(edge,Math.max(key==='fire'?0:(.52-u*u-v*v)*6,alpha)));
      }
      ctx.putImageData(pixels,0,0);
     }
     texture.hasAlpha=true;texture.update(true);
     material.albedoTexture=texture;
     if(key.startsWith('pilot-')||key==='aperture')material.transparencyMode=B.Material.MATERIAL_ALPHATESTANDBLEND;
     if(key==='fire')material.alphaMode=B.Engine.ALPHA_ADD;
     resolve(true);
    }catch{resolve(false)}
   };
   image.src=sprite?url(source+(source.startsWith('foundry/')||hulls[key]||key.startsWith('gem')?'.webp':'.png')):sheet(source);
  });
  map.set(key,{material,ready});
 }
 const {material,ready}=map.get(key);
 const p=B.MeshBuilder.CreatePlane(key,{width:size,height:size*h/w},scene);
 p.parent=root;p.material=material;p.isPickable=false;
 p.rotation.x=Math.PI/2;p.isVisible=false;
 ready.then(ok=>{
  if(!ok||p.isDisposed())return;
  p.isVisible=true;onReady?.();if(replace)replace.isVisible=false;
 });
 return p;
}
