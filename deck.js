import {drawRadarSky} from './sky.js?v=116';
import {uridium,ores,home as start} from './daten.js?v=116';
// The HUD is drawn on its own surface. All measurements here are CSS pixels.
// A hit region and its visual are laid out together, independently of flight zoom.
export function layout(w,h) {
 const narrow=w<730, compact=w<1080||h<560;
 // Cap the HUD independently of the flight zoom. Keep legibility on short displays.
 const s=compact?Math.min(.88,Math.max(.76,w/1150)):Math.min(w/1720,Math.max(.68,h/1240),1.12);
 const top=narrow?(h<510?65:108):compact?67:Math.round(107*s);
 const dock=compact?Math.min(w-8,465,Math.max(365,h*1.04)):525*s;
 const keys=dock/525;
 const tray=compact?Math.max(38,Math.round(keys*49)):74*s;
 const side=compact?0:430*s;
 const radar=compact?0:292*s;
 const x=(w-dock)/2;
 return {w,h,s,narrow,compact,top,dock,keys,tray,side,radar,x};
}
export function initialState(home,compact) {
 return {home,sector:start,channel:0,config:1,chat:!compact,map:!compact,mission:!compact,
  resources:false,help:false,message:'',dim:false,lines:[],jobs:[],hold:[],slots:[],tray:'laser',
  target:null,gate:'',docked:false,attacking:false,status:'',ship:'',
  values:{experience:0,level:0,honor:0,credits:0,uridium:0,cargo:0,maxCargo:0,speed:0,reload:0,
   shield:0,maxShield:0,hull:0,maxHull:0,laser:0,maxLaser:0,rockets:0,maxRockets:0}};
}
const ink='#eef4f7',hint='#aebec9',gold='#ffd46c',blue='#9aeaff';
const oreTint=['#ff9d86','#8fd2ff','#ffd36c','#ff7a62','#6fb0ff','#ffe9a0','#b6ff8f'];
const channels={erde:'Erde',mars:'Mars',venus:'Venus'};
const info=['Erfahrung','Level','Ehre','Schiff'],money=['Credits',uridium,'Laderaum','Tempo'];
export const number=n=>Math.round(n||0).toLocaleString('de-DE');
const gauges=[['Schild','shield','maxShield','#27d7ff'],['Hülle','hull','maxHull','#79f337'],['Laser','laser','maxLaser','#ff3832'],['Raketen','rockets','maxRockets','#ff9a32']];
const weapons=['Laserangriff','Raketenangriff','Laserwahl','Raketenwahl','Torsprung','Extras'];
const stops=[0,123,204,286,367,447,525];

export function drawDeck(c,sheet,sky,L,state){
 const {w,h,top,s,compact,narrow,dock,keys,tray,side,radar,x}=L;
 const v=state.values, regions=[];
 const hit=(id,label,left,y,width,height,pressed)=>regions.push({id,label,left,y,width,height,pressed});
 const box=(left,y,width,height)=>hit('',null,left,y,width,height);
 const fill=(x,y,w,h,color)=>{c.fillStyle=color;c.fillRect(x,y,w,h)};
 function gradient(x,y,w,h,colors){
  const g=c.createLinearGradient(0,y,0,y+h);
  colors.forEach((col,i)=>g.addColorStop(i/(colors.length-1),col));
  fill(x,y,w,h,g);
 }
 function slice(a,b,sw,sh,x,y,dw,dh){
  if(dw<=0||dh<=0)return;
  if(sheet.naturalWidth)c.drawImage(sheet,a,b,sw,sh,x,y,dw,dh);
  else fill(x,y,dw,dh,'#18232b');
 }
 function type(str,x,y,size,color=ink,align='left',max=w,weight=600){
  c.font=weight+' '+size+'px Arial, "Liberation Sans", sans-serif';c.textAlign=align;c.textBaseline='middle';
  c.fillStyle='#000b';c.fillText(String(str),x,y+1,max);
  c.fillStyle=color;c.fillText(String(str),x,y,max);
 }
 // A little tracking on the engraved labels. Keep digits tight and brighter.
 function titleText(str,x,y,size,align='left',max=w,color='#cbdeea',spacing=.065){
  c.font='600 '+size+'px "Chakra Petch", "Arial Narrow", Arial, "Liberation Sans", sans-serif';
  c.textAlign=align;c.textBaseline='middle';
  c.letterSpacing=(size*spacing)+'px';
  const base=Math.round(y);
  c.fillStyle='#030810';c.fillText(String(str),x,base+1,max);
  c.fillStyle=color;c.fillText(String(str),x,base,max);
  c.letterSpacing='0px';
 }
 function divider(x,y,height){
  fill(Math.round(x),y,1,height,'#080e1699');
  fill(Math.round(x)+1,y,1,height,'#b4d8ec29');
 }
 function metal(x,y,w,h,on=false){
  fill(x,y,w,h,'#030508');
  gradient(x+1,y+1,w-2,h-2,['#9daeb9','#20303c','#070c11','#53626a']);
  gradient(x+2,y+2,w-4,h-4,on?['#475b6b','#2d4352','#1b2c38']:['#32414b','#212b34','#141b22']);
 }
 function tab(id,txt,x,y,width,height,on,color=ink,size=15){
  metal(x,y,width,height,on);
  type(txt,x+width/2,y+height/2+.5,size,on?gold:color,'center',width-7);
  hit(id,txt,x,y,width,height,on);
 }
 // Label on the left, value flush right. Two columns, as many rows as needed.
 function table(labels,values,left,y,width,height,fs,columns=2){
  const rows=Math.ceil(labels.length/columns),step=width/columns,line=height/rows;
  for(let i=1;i<columns;i++)divider(left+step*i,y+height*.1,height*.8);
  labels.forEach((label,i)=>{
   const a=left+step*(i%columns),cy=y+line*(Math.floor(i/columns)+.5),pad=Math.max(5,step*.05);
   titleText(label.toUpperCase(),a+pad,cy,fs,'left',step*.5-pad);
   titleText(values[i],a+step-pad,cy,fs*1.16,'right',step*.5-pad,'#f8fcff',0);
  });
 }
 function meter(i,left,y,width,height,font){
  const [name,key,limit,color]=gauges[i],level=v[limit]?Math.min(1,Math.max(0,v[key]/v[limit])):0;
  const label=Math.min(width*.34,font*4.65),count=Math.min(width*.28,font*4.3);
  titleText(name.toUpperCase(),left+label-6,y+height*.5,font,'right',label-8,'#d7e3eb',.035);
  const a=left+label, span=width-label-count;
  fill(a,y+1,span,height-2,'#030609');
  gradient(a+1,y+2,span-2,height-4,['#06090c','#121c22','#05080b']);
  const n=Math.max(8,Math.round(span/Math.max(4,font*.32))),unit= (span-4)/n;
  for(let k=0;k<n;k++){
   const lit=level>0&&k<Math.max(1,Math.round(n*level));
   fill(a+2+unit*k,y+2,unit*.68,height-4,lit?color:color+'2b');
   fill(a+2+unit*k,y+2,unit*.68,1,lit?'#fff':color+'60');
  }
  titleText(number(v[key]),left+width-3,y+height/2,font*1.02,'right',count-7,level<.25&&v[limit]?'#ff8a70':'#f2f8fc',0);
 }
 // Small line drawings for actions without a rendered module.
 function glyph(kind,x,y,r,on){
  c.save();c.translate(x,y);c.strokeStyle=on?gold:'#c4d4de';c.fillStyle=c.strokeStyle;c.lineWidth=Math.max(1.4,r*.13);c.beginPath();
  if(kind==='ziel'){c.arc(0,0,r*.58,0,7);for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){c.moveTo(a*r*.35,b*r*.35);c.lineTo(a*r*.95,b*r*.95)}c.stroke()}
  if(kind==='erz'){[[0,-.9],[.75,-.25],[.5,.8],[-.55,.8],[-.8,-.2]].forEach(([a,b],i)=>i?c.lineTo(a*r,b*r):c.moveTo(a*r,b*r));c.closePath();c.moveTo(0,-.9*r);c.lineTo(-.1*r,.1*r);c.lineTo(.5*r,.8*r);c.moveTo(-.1*r,.1*r);c.lineTo(-.8*r,-.2*r);c.stroke()}
  if(kind==='musik'){c.moveTo(-.3*r,.6*r);c.lineTo(-.3*r,-.7*r);c.lineTo(.6*r,-.85*r);c.lineTo(.6*r,.4*r);c.stroke();c.beginPath();c.arc(-.5*r,.6*r,.24*r,0,7);c.arc(.4*r,.42*r,.24*r,0,7);c.fill()}
  if(kind==='ton'){c.moveTo(-.8*r,-.28*r);c.lineTo(-.4*r,-.28*r);c.lineTo(.05*r,-.7*r);c.lineTo(.05*r,.7*r);c.lineTo(-.4*r,.28*r);c.lineTo(-.8*r,.28*r);c.closePath();c.stroke();c.beginPath();c.arc(.1*r,0,.45*r,-.8,.8);c.stroke();c.beginPath();c.arc(.1*r,0,.8*r,-.8,.8);c.stroke()}
  if((kind==='musik'||kind==='ton')&&!on){c.beginPath();c.moveTo(-.9*r,.9*r);c.lineTo(.9*r,-.9*r);c.strokeStyle='#ff6a4d';c.stroke()}
  c.restore();
 }
 function session(left,y,width,height,fs){
  titleText('?  HILFE',left+width*.24,y+height/2,fs,'center',width*.43,blue);
  const px=left+width*.525,py=y+height/2;
  c.beginPath();c.moveTo(px,py-fs*.38);c.lineTo(px+fs*.59,py);
  c.lineTo(px,py+fs*.38);c.closePath();c.strokeStyle=gold;c.lineWidth=1.2;c.stroke();
  titleText('LOGOUT',left+width*.79,py,fs,'center',width*.385,gold,.04);
  hit('help','Hilfe',left,y,width*.48,height,state.help);
  hit('logout','Logout',left+width*.48,y,width*.52,height);
 }
 c.clearRect(0,0,w,h);
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
 box(0,0,w,top);
 const creds=[number(v.credits),number(v.uridium),number(v.cargo)+'/'+number(v.maxCargo),number(v.speed)],stats=[number(v.experience),number(v.level),number(v.honor),state.ship||'–'];
 if(!compact){
  // Stretch the two flat steel inlays only, preserving the logo and cables.
  const gap=Math.max(0,w-1406*s),a=gap*.42,b=gap-a;
  let m=0;
  for(const [from,to,extra] of [[0,515,0],[515,635,a],[635,888,0],[888,1041,b],[1041,1406,0]]){
   const next=m+(to-from)*s+extra;
   slice(from,0,to-from,107,Math.round(m),0,Math.round(next)-Math.round(m),top);m=next;
  }
  const fs=Math.max(12,16*s);
  table(info,stats,423*s,top*.16,302*s+a,top*.68,fs);
  table(money,creds,818*s+a,9*s,337*s+b,44*s,Math.max(11,14.5*s));
  session(w-233*s,12*s,201*s,40*s,fs*1.04);
  const well=791*s+a,span=w-45*s-well;
  fill(well,top*.623,span,top*.342,'#171a1d');
  for(let i=0;i<4;i++)meter(i,well+(i>1?span*.5:0),top*(.623+(i%2)*.173),span*.495,top*.174,Math.max(11,15.8*s));
 }else{
  const small=narrow&&h<510;
  const brand=narrow?Math.min(w*.44,148):Math.min(174,w*.209);
  const bh=narrow?small?31:36:44;
  gradient(0,0,w,top,['#465765','#19242e','#090e14']);
  slice(0,0,410,107,0,0,brand,bh);
  const end=narrow?w-brand:Math.max(146,w*.194);
  const right=w-end;
  slice(1161,0,225,59,right,0,end,bh);
  session(right+6,0,end-10,bh,Math.min(14,Math.max(12,end/13)));
  if(!narrow){
   const half=(right-brand)*.50;
   metal(brand,0,half,bh);table(info,stats,brand,3,half,bh-6,11);
   metal(brand+half,0,right-brand-half,bh);table(money,creds,brand+half,3,right-brand-half,bh-6,11);
  }else if(!small){
   metal(0,bh,w,34);
   table(['EP','Level','Ehre','Credits',uridium,'Fracht'],[...stats.slice(0,3),...creds.slice(0,3)],0,bh+2,w,30,10,3);
  }
  const gy=narrow?small?31:70:44;
  for(let i=0;i<4;i++){
   const j=[0,2,1,3][i];
   const columns=narrow?2:4,hh=(top-gy)/(narrow?2:1);
   meter(j,(i%columns)*w/columns+1,gy+Math.floor(i/columns)*hh+1,w/columns-4,hh-2,narrow?11:12);
  }
 }
 // Objectives or the hold. The list grows with its content.
 const mw=compact?Math.min(w*.56,270):406*s,mh=compact?27:34*s;
 const list=state.resources?ores.map((name,i)=>[name,number(state.hold[i]),oreTint[i]])
  :state.jobs.length?state.jobs.flatMap(j=>[[j.name,'',gold],...j.steps.filter(t=>t.now).map(t=>[t.text,t.count+' / '+t.total,ink])])
  :[['Keine aktiven Aufträge','',ink],['Neue gibt es im Hangar unter Aufträge','',hint]];
 const most=Math.max(1,Math.min(list.length,Math.floor((h*(narrow?.24:.3))/mh)));
 const mx=w-mw,rows=state.mission?1+most:1;
 for(let i=0;i<rows;i++)slice(0,110+34*(i?1+(i%2):0),406,34,mx,top+mh*i,mw,mh+.5);
 box(mx,top,mw,mh*rows);
 const title=state.resources?'Rohstoffe':'Aufträge',fs=compact?12:Math.max(12,16.5*s);
 titleText(title.toUpperCase()+'   ›',mx+12,top+mh/2,fs*1.05,'left',mw-76,ink);
 type('●',w-mh*1.98,top+mh/2,fs,ink,'center');
 type(state.mission?'»':'«',w-mh*.65,top+mh/2,fs*1.39,ink,'center');
 hit('mode',title+' wechseln',mx,top,mw-mh*1.45,mh);
 hit('mission',title+' ein- oder ausklappen',w-mh*1.45,top,mh*1.45,mh,state.mission);
 if(state.mission)list.slice(0,most).forEach(([name,n,tint],i)=>{
  const y=top+mh*(1.5+i);
  type(name,mx+12,y,fs,tint,'left',mw-(n?96:24));
  if(n)type(n,w-15,y,fs,ink,'right',78);
 });
 // The chosen enemy hangs below the left end of the bar.
 const m=state.target;
 if(m){
  const pw=Math.min(compact?250:352*s,mx-6),ph=compact?58:82*s,k=pw/596,f=compact?11:Math.max(11,13.5*s);
  slice(408,110,596,79,2,top,pw,ph);box(2,top,pw,ph);
  const a=2+72*k,span=pw-150*k;
  titleText(m.name.toUpperCase(),a,top+ph*.21,f*1.08,'left',span*.72,'#ff9b86');
  titleText(m.distance,a+span,top+ph*.21,f,'right',span*.26,hint,0);
  [['shield','maxShield','#27d7ff'],['hull','maxHull','#79f337']].forEach(([key,max,color],i)=>{
   const y=top+ph*(.37+i*.26),bh=ph*.19,share=m[max]?m[key]/m[max]:0,bw=span*.64;
   fill(a,y,bw,bh,'#030609');fill(a+1,y+1,(bw-2)*share,bh-2,color);fill(a+1,y+1,(bw-2)*share,Math.max(1,bh*.25),'#ffffff66');
   titleText(number(m[key]),a+span,y+bh/2,f,'right',span*.33,ink,0);
  });
 }
 // Dock. Areas outside its outline pass pointer input to the flight surface.
 const baseY=h-tray,kY=baseY-52*keys;
 if(!compact){
  // A low rail connects the side panels without blocking the space above it.
  const rail=Math.round(12*s),cap=75*s;
  slice(639,298,180,11,side,h-rail,w-side-radar,rail);
  box(side,h-rail,w-side-radar,rail);
  slice(507,298,600,74,x-cap,baseY,600*s,tray);
  slice(507,373,74,43,x-cap,baseY-43*s,74*s,43*s);
  c.save();c.translate(x+dock,0);c.scale(-1,1);
  slice(507,298,75,74,-cap,baseY,cap,tray);
  slice(507,373,74,43,-cap,baseY-43*s,74*s,43*s);
  c.restore();
  box(x-cap,baseY,dock+2*cap,tray);
  for(let i=0;i<4;i++){
   const depth=(4-i)*10.75*s;
   box(x-cap+i*cap/4,baseY-depth,cap/4,depth);
   box(x+dock+(3-i)*cap/4,baseY-depth,cap/4,depth);
  }
 }else{
  slice(637,298,438,74,0,baseY,w,tray);
  box(0,baseY,w,tray);
 }
 const open=!!state.gate;
 slice(432,244,368,52,x,kY,368*keys,52*keys);
 slice(880,244,77,52,x+448*keys,kY,77*keys,52*keys);
 if(open)slice(800,210,80,86,x+368*keys,baseY-86*keys,80*keys,86*keys);
 else{
  // Folded: the plain lid of the neighbouring key above the engraved label.
  slice(884,244,70,13,x+368*keys,kY,80*keys,15.5*keys);
  slice(800,259,80,37,x+368*keys,kY+15*keys,80*keys,37*keys);
 }
 weapons.forEach((name,i)=>{
  const left=x+stops[i]*keys,dy=i===4&&open?86:52,width=(stops[i+1]-stops[i])*keys;
  const on=i===0?state.attacking:[,,'laser','rocket',,'extras'][i]===state.tray;
  if(i===0&&on){fill(left+2,kY+3*keys,width-4,48*keys,'#ff3a1f38');fill(left+4,baseY-5*keys,width-8,2.5*keys,'#ff5a34')}
  else if(on)fill(left+6*keys,baseY-5*keys,width-12*keys,2.5*keys,gold);
  if(i===1&&v.reload>0){fill(left+2,kY+3*keys,width-4,48*keys*v.reload,'#000a');fill(left+4,baseY-5*keys,(width-8)*(1-v.reload),2.5*keys,'#ff9a32')}
  if(i===4&&!open)fill(left+2,kY+3*keys,width-4,48*keys,'#0008');
  hit('weapon'+i,name,left,baseY-dy*keys,width,dy*keys,i===0?state.attacking:[2,3,5].includes(i)?on:undefined);
 });
 const tx=compact?0:x+59*s,tw=compact?w:429*s,cells=Math.max(4,state.slots.length);
 state.slots.forEach((it,i)=>{
  const span=tw/cells,left=tx+i*span,y=baseY+tray*.1,height=tray*.8;
  // Picture above, name below, amount in the corner. Wide phone cells put the text beside it.
  const wide=compact&&span>height*2.4,size=wide?height:Math.min(span-6,height*.7);
  if(it.on){fill(left+2,y,span-4,height,'#ffb84a26');fill(left+2,y,span-4,1.5,gold);fill(left+2,y+height-1.5,span-4,1.5,gold)}
  c.save();if(it.off)c.globalAlpha=.45;
  const cx=wide?left+size*.6:left+span/2-(it.glyph?0:span*.1),cy=wide?y+height/2:y+size*.52;
  if(it.glyph)glyph(it.glyph,cx,cy,size*.36,it.on);
  else if(it.image?.naturalWidth)c.drawImage(it.image,cx-size*.56,cy-size*.56,size*1.12,size*1.12)
  const f=compact?11:Math.max(10.5,13*s),tint=it.on?gold:ink;
  type(it.count,left+span-5,wide?y+height*.3:y+f*.62,f,tint,'right',wide?span-size*1.2:span*.62);
  type(it.label,wide?left+span-5:left+span/2,wide?y+height*.72:y+height-f*.52,compact?10.5:f*.95,it.on?gold:hint,wide?'right':'center',wide?span-size*1.2:span-4);
  c.restore();
  hit('slot'+i,it.title,left,y,span,height,it.toggle?!!it.on:undefined);
 });
 const mobileY=kY-(narrow?Math.max(35,34*keys):0),mwTab=narrow?Math.min(94,w*.25):Math.min(120,(w-dock)/2-2);
 const chatW=compact?Math.min(402,w):side;
 const chatH=compact?Math.min(h*.36,202,Math.max(90,mobileY-top-33)):Math.min(244*s,h*.225);
 const chatY=compact?mobileY-chatH:h-chatH;
 if(state.chat){
  const cw=chatW,ch=chatH,cy=chatY,th=Math.max(25,27*s),foot=Math.min(ch*.24,Math.max(34,45*s));
  box(0,cy,cw,ch);c.save();c.globalAlpha=state.dim ? .69 : 1;
  slice(0,216,430,264,0,cy,cw,ch);
  gradient(8,cy+th,cw-16,ch-th-foot,['#141b20','#202930','#11181e']);
  const f=Math.max(12,Math.min(16*s,cw*.04));
  const tabs=['Log',channels[state.home],'Clan'];
  let pos=4;
  for(const [id,title,ratio,index] of [['previous','‹',.077],['ch0',tabs[0],.21,0],['ch1',tabs[1],.18,1],['ch2',tabs[2],.176,2],['next','»',.09],['set','SET',.122],['hide','−',.069],['close','×',.069]]){
   const span=(cw-8)*ratio;
   tab(id,title,pos,cy+2,span,th-2,index===undefined?undefined:index===state.channel,ink,id==='set'?f*.84:f);
   pos+=span;
  }
  const right=cw-19*s;
  type('▲',right,cy+th+12,12*s,hint,'center');
  type('▼',right,cy+ch-foot-13,12*s,hint,'center');
  const barY=cy+th+24,barH=Math.max(8,(ch-th-foot-50)*.61);
  gradient(right-7*s,barY,14*s,barH,['#848d96','#505860','#283039']);
  for(let i=2;i<barH;i+=3)fill(right-6*s,barY+i,12*s,1,'#b4bec540');
  const small=Math.max(12,14*s);
  type(state.channel?'Chat offline':state.status,14,cy+ch-foot/2,small,'#92a1ab','left',cw-28,400);
  if(!state.channel){
   // Newest message at the bottom. Long ones wrap.
   const wide=cw-52*s,step=small*1.32,out=[];
   c.font='400 '+small+'px Arial, "Liberation Sans", sans-serif';
   for(const l of state.lines){
    let row='';
    for(const word of l.split(' ')){const t=row?row+' '+word:word;if(row&&(c.measureText(t)?.width||0)>wide){out.push(row);row=word}else row=t}
    out.push(row);
   }
   const fit=Math.max(1,Math.floor((ch-th-foot-8)/step)),show=out.slice(-fit);
   show.forEach((t,i)=>type(t,14,cy+ch-foot-4-step*(show.length-i-.5),small,/^\+/.test(t)?'#b9f58c':/erledigt|Willkommen/.test(t)?gold:'#d5e0e7','left',wide,400));
  }
  c.restore();
 }
 const mapBottom=Math.min(mobileY,baseY-86*keys);
 const rw=compact?Math.min(294,w*.92):radar,rs=rw/292;
 // Keep the configuration buttons at full size even in a short landscape view.
 const available=mapBottom-top-33;
 const mapRoom=narrow&&h>w?Math.max(132,mapBottom-h*.66):available;
 const rh=compact?Math.min(239*rs,Math.max(85,Math.min(mapRoom,available))):239*rs;
 const rx=w-rw,ry=compact?mapBottom-rh:h-rh;
 if(state.map){
  slice(1120,110,292,55,rx,ry,rw,55*rs);
  slice(1120,165,292,184,rx,ry+55*rs,rw,rh-55*rs);
  box(rx,ry+49*rs,rw,rh-49*rs);
  const ax=rx+11*rs,ay=ry+55*rs,aw=269*rs,ah=rh-64*rs;
  if(sky.naturalWidth){
   c.save();c.globalAlpha=.94;
   c.beginPath();c.rect(ax,ay,aw,ah);c.clip();
   drawRadarSky(c,sky,ax,ay,aw,ah,state.sector);c.restore();
  }
  let seed=127;
  const rand=()=>((seed=Math.imul(seed,16807)>>>0)/4294967296);
  for(let i=0;i<140;i++)fill(ax+aw*rand(),ay+ah*rand(),rs,rs,'#c7e9ff91');
  hit('navigate','Flugziel auf der Minimap wählen',ax,ay,aw,ah);
  type('KONFIGURATION',rx+159*rs,ry+14*rs,Math.max(11,15*rs),ink,'center',145*rs);
  for(let i=1;i<=2;i++)tab('config'+i,String(i),rx+(212+i*26)*rs,ry+1*rs,26*rs,23*rs,state.config===i,ink,Math.max(11,14*rs));
  box(rx+80*rs,ry,158*rs,24*rs);
  const tx=rx+10*rs,ty=ry+24*rs,tw=29*rs;
  tab('portals','↗',tx,ty,tw,25*rs,false,ink,18*rs);
  regions.at(-1).label='Sternensystem öffnen';
  hit('foldMap','Karte minimieren',tx+tw,ty,253*rs,25*rs);
 }
 if(compact||!state.chat)tab('chat','Chat',0,compact?mobileY:h-34,compact?mwTab:111,34,state.chat,ink,14);
 if(compact||!state.map)tab('map','Karte',narrow?mwTab:w-(compact?mwTab:114),compact?mobileY:h-34,compact?mwTab:114,34,state.map,ink,14);
 if(state.docked&&!state.help&&!(m&&compact)){
  const bw=Math.min(440,compact?mx-4:w*.33),bh=compact?27:33;
  const left=Math.max(2,Math.round(Math.min(w/2-bw/2,mx-bw-2)));
  if(bw>90){
   slice(408,110,596,79,left,top,bw,bh);
   const both=bw>260,part=both?bw*.45:bw,f=compact?11:13;
   hit('hangar','Hangar öffnen',left,top,part,bh);
   titleText('HANGAR [H]',left+(both?bw*.28:bw/2),top+bh*.5,f,'center',part-20,'#ffbf74',.045);
   if(both){
    hit('sell','Station öffnen',left+part,top,bw-part,bh);divider(left+part,top+4,bh-9);
    titleText('STATION [V]',left+bw*.665,top+bh*.5,f,'center',bw*.36,'#ffbf74',.045);
   }
  }
 }
 // Beside a gate the same plate names the zone and the destination.
 if(state.gate&&!state.docked&&!state.help&&!(m&&compact)){
  const bw=Math.min(340,compact?mx-4:w*.3),bh=compact?34:44,left=Math.max(2,Math.round(Math.min(w/2-bw/2,mx-bw-2))),f=compact?11:13;
  if(bw>90){
   slice(408,110,596,79,left,top,bw,bh);hit('jump','Nach '+state.gate+' springen (J)',left,top,bw,bh);
   titleText('SCHUTZZONE',left+bw/2,top+bh*.27,f*.95,'center',bw*.8,'#ff8a70',.05);
   titleText('SPRUNG NACH '+state.gate+' [J]',left+bw/2,top+bh*.64,f,'center',bw*.8,'#ffbf74',.045);
  }
 }
 // A short answer to the last order, right above the keys.
 if(state.message&&!state.help){
  const f=compact?12:Math.max(13,15*s),room=narrow?w-2*mwTab-12:dock;
  type(state.message,w/2,(narrow?mobileY+17:baseY-86*keys-f*.9),f,gold,'center',room);
 }
 if(state.help){
  const dw=Math.min(w-16,520),dh=Math.min(h-8,372),dx=(w-dw)/2,dy=(h-dh)/2;
  regions.length=0;
  fill(0,0,w,h,'#0008');box(0,0,w,h);metal(dx,dy,dw,dh,true);
  type('FLUGSTEUERUNG',dx+19,dy+24,17,blue);
  tab('dismiss','×',dx+dw-42,dy+6,36,35,undefined,ink,23);
  const lines=[['Klick, Halten','Fliegen, Erz und Kisten sammeln'],['Klick auf Gegner, T','Ziel wählen'],['Strg','Laserangriff an und aus'],['Leertaste','Rakete abfeuern'],['1 bis 4','Lasermunition wählen'],['5 bis 7','Raketentyp wählen'],['C','Konfiguration wechseln'],['J','Torsprung, sobald das Tor aufklappt'],['X','Tarnung (mit Tarnmodul)'],['H, V','An der Station: Hangar, Erz und Werft'],['M','Sternenkarte'],['Mausrad, 0','Zoom, zurücksetzen'],['Esc','Ziel abwählen, Flug beenden']];
  const step=(dh-54)/lines.length,f=Math.min(15,step*.72);
  lines.forEach(([a,b],i)=>{
   const y=dy+48+step*(i+.4);
   type(a,dx+18,y,f,gold,'left',dw*.35);type(b,dx+dw-18,y,f,ink,'right',dw*.56,400);
  });
 }
 return regions;
}
