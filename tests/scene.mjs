import assert from 'node:assert/strict';
const noop=()=>{},texts=new Set();
let frame,canvas;
const ctx=new Proxy({createPattern:()=>({setTransform:noop}),createLinearGradient:()=>({addColorStop:noop}),createRadialGradient:()=>({addColorStop:noop}),fillText:t=>texts.add(String(t)),measureText:()=>({width:20})},{get:(t,k)=>t[k]??noop});
const el=()=>({dataset:{},style:{},clientWidth:1920,clientHeight:650,append(c){if(!canvas)canvas=c},setAttribute:noop,remove:noop,getContext(){ctx.canvas=this;return ctx},focus:noop,setPointerCapture:noop});
const sector=el();sector.hidden=true;
globalThis.Image=class{naturalWidth=1152;complete=true;addEventListener(){} async decode(){}};
globalThis.document={createElement:el,getElementById:()=>sector};
globalThis.window={addEventListener:noop};
globalThis.ResizeObserver=class{observe(){}};
globalThis.DOMMatrix=class{};
globalThis.devicePixelRatio=1;
globalThis.requestAnimationFrame=f=>{frame=f;return 1};
globalThis.cancelAnimationFrame=noop;
const {openOrion,closeOrion}=await import('../orion.js');
openOrion('erde',noop);
let t=performance.now();
for(const [x,y] of [[560,325],[150,281],[800,553]]){
 canvas.onpointerdown({pointerId:1,isPrimary:true,button:0,clientX:x,clientY:y});
 canvas.onpointerup({pointerId:1});
 for(let i=0;i<80;i++)frame(t+=50);
}
console.log([...texts].filter(t=>/1500|ENDURIUM|PROMETIUM/.test(t)));
assert.ok(texts.has('2 / 1500'));
closeOrion();
