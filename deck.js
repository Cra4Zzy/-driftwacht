import {drawRadarSky} from './sky.js?v=104';
import {uridium,home as start} from './daten.js?v=104';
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
  resources:false,help:false,message:'',dim:false,
  values:{experience:0,level:0,honor:0,credits:0,iridium:0,cargo:0,
   shield:0,hull:0,laser:0,rockets:0,progress:0,total:0}};
}
const ink='#eef4f7',hint='#aebec9',gold='#ffd46c',blue='#9aeaff';
const channels={erde:'Erde',mars:'Mars',venus:'Venus'};
const info=['Erfahrung','Level','Ehre','Pilot'],money=['Credits',uridium,'Laderaum'];
const gauges=[['Schild','shield','#27d7ff'],['Hülle','hull','#79f337'],['Laser','laser','#ff3832'],['Raketen','rockets','#ff3832']];
const weapons=['Laserangriff','Raketenangriff','Laserwahl','Raketenwahl','Torsprung','Extras'];
const equipment=['AIM-1','RAK-1','CLOAK','REP','MIN-1','JP-1'];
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
 function fields(labels,values,left,y,width,height,fs){
  const step=width/labels.length;
  labels.forEach((label,i)=>{
   const mid=left+step*(i+.5);
   if(i)divider(mid-step*.5,y+height*.14,height*.72);
   titleText(label.toUpperCase(),mid,y+height*.245,fs,'center',step-7);
   titleText(values[i],mid,y+height*.736,fs*1.18,'center',step-5,'#fff',0);
  });
 }
 function meter(i,left,y,width,height,font){
  const [name,key,color]=gauges[i],level=Math.min(100,Math.max(0,v[key]));
  const label=Math.min(width*.41,font*4.65);
  titleText(name.toUpperCase(),left+label-6,y+height*.5,font,'right',label-8,'#d7e3eb',.035);
  const a=left+label, span=width-label;
  fill(a,y+1,span,height-2,'#030609');
  gradient(a+1,y+2,span-2,height-4,['#06090c','#121c22','#05080b']);
  const n=Math.max(12,Math.round(span/Math.max(4,font*.32))),unit= (span-4)/n;
  for(let k=0;k<n;k++){
   const lit=(k+1)/n<=level/100;
   fill(a+2+unit*k,y+2,unit*.68,height-4,lit?color:color+'38');
   fill(a+2+unit*k,y+2,unit*.68,1,lit?'#fff':color+'7a');
  }
  fill(a+span/2-font*.74,y+1,font*1.48,height-2,'#080e13c9');
  titleText(level,a+span/2,y+height/2,font*.96,'center',span,color,0);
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
 const creds=[v.credits,v.iridium,v.limit?v.cargo+" / "+v.limit:v.cargo],stats=[v.experience,v.level,v.honor,'–'];
 if(!compact){
  // Stretch the two flat steel inlays only, preserving the logo and cables.
  const gap=Math.max(0,w-1406*s),a=gap*.42,b=gap-a;
  let m=0;
  for(const [from,to,extra] of [[0,515,0],[515,635,a],[635,888,0],[888,1041,b],[1041,1406,0]]){
   const next=m+(to-from)*s+extra;
   slice(from,0,to-from,107,Math.round(m),0,Math.round(next)-Math.round(m),top);m=next;
  }
  const fs=Math.max(12,17*s),cell=(302*s+a)/2,origin=423*s;
  divider(origin+cell,top*.235,top*.51);
  info.forEach((name,i)=>{
   const y=top*(i<2 ? .357 : .655),start=origin+cell*(i%2),pad=Math.min(cell*.065,18*s);
   titleText(name.toUpperCase(),start+pad,y,fs,'left',cell*.65);
   titleText(stats[i],start+cell-pad,y,fs*1.24,'right',cell*.27,'#f8fcff',0);
  });
  fields(money,creds,818*s+a,12*s,337*s+b,39*s,fs);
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
   metal(brand,0,half,bh);
   info.forEach((name,i)=>{
    const l=brand+(i%2)*half*.5,cy=i<2?12:32;
    titleText(name.toUpperCase(),l+7,cy,12,'left',half*.5-25);
    titleText(stats[i],l+half*.5-7,cy,14,'right',24,ink,0);
   });
   metal(brand+half,0,right-brand-half,bh);
   fields(money,creds,brand+half,5,right-brand-half,bh-10,12);
  }else if(!small){
   metal(0,bh,w,34);
   fields(['Erfahrung','Level','Ehre',...money],[...stats.slice(0,3),...creds],0,bh+2,w,30,11);
  }
  const gy=narrow?small?31:70:44;
  for(let i=0;i<4;i++){
   const j=[0,2,1,3][i];
   const columns=narrow?2:4,hh=(top-gy)/(narrow?2:1);
   meter(j,(i%columns)*w/columns+1,gy+Math.floor(i/columns)*hh+1,w/columns-4,hh-2,narrow?11:12);
  }
 }
 // The objective tray starts empty. No scene objects or scripted objectives.
 const mw=compact?Math.min(w*.56,250):406*s,mh=compact?27:34*s;
 const mx=w-mw,rows=state.mission?3:1;
 slice(0,110,406,34*rows,mx,top,mw,mh*rows);
 box(mx,top,mw,mh*rows);
 const title=state.resources?'Rohstoffe':'Aufträge',fs=compact?12:Math.max(12,16.5*s);
 titleText(title.toUpperCase()+'   ›',mx+12,top+mh/2,fs*1.05,'left',mw-76,ink);
 type('●',w-mh*1.98,top+mh/2,fs,ink,'center');
 type(state.mission?'»':'«',w-mh*.65,top+mh/2,fs*1.39,ink,'center');
 hit('mode',title+' wechseln',mx,top,mw-mh*1.45,mh);
 hit('mission',title+' ein- oder ausklappen',w-mh*1.45,top,mh*1.45,mh,state.mission);
 if(state.mission){
  if(state.resources){
   [['Prometium',v.prometium,'#ffb38b'],['Endurium',v.endurium,'#9bdeff']].forEach(([name,n,tint],i)=>{
    const y=top+mh*(1.5+i);
    type(name,mx+12,y,fs,tint,'left',mw-68);
    type(n||0,w-15,y,fs,ink,'right');
   });
  }else{
  type(v.job||'Keine aktiven Aufträge',mx+12,top+mh*1.5,fs,ink,'left',mw-20,400);
  type('Fortschritt',mx+12,top+mh*2.5,fs,hint,'left',mw-70,400);
  type(v.progress+' / '+v.total,w-15,top+mh*2.5,fs,ink,'right');
  }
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
 slice(432,210,525,86,x,baseY-86*keys,dock,86*keys);
 weapons.forEach((name,i)=>{
  const left=x+stops[i]*keys,dy=i===4?86:52;
  hit('weapon'+i,name,left,baseY-dy*keys,(stops[i+1]-stops[i])*keys,dy*keys);
 });
 const tx=compact?0:x+59*s,tw=compact?w:429*s;
 equipment.forEach((name,i)=>{
  const span=tw/6,left=tx+i*span;
  if(i===3){
   const rw=Math.min(span-4,tray*.82);
   slice(960,210,60,52,left+(span-rw)/2,baseY+tray*.13,rw,tray*.7);
  }else {
   type(i===0&&v.roundName?v.roundName:name,left+span/2,baseY+tray*.401,compact?12:Math.max(11,13.6*s),ink,'center',span-4,500);
   type(i===0?String(v.ammo??0):'0',left+span/2,baseY+tray*.682,compact?11:Math.max(10,12.5*s),hint,'center',span-4);
  }
  hit('slot'+i,name,left,baseY+tray*.09,span,tray*.82);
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
  const tabs=['Global',channels[state.home],'Clan'];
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
  type('Chat offline',14,cy+ch-foot/2,Math.max(12,14*s),'#92a1ab','left',cw-28,400);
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
 if(state.safe&&!state.message&&!state.help){
  const bw=Math.min(314,compact?w-mw-4:w*.31),bh=compact?27:33;
  const left=Math.round(Math.min(w/2-bw/2,mx-bw-2));
  if(bw>90){
   slice(408,110,596,79,left,top,bw,bh);
   hit('hangar','Hangar öffnen',left,top,bw,bh);
   titleText(bw<214?'HANGAR [H]':'SCHUTZZONE    /    HANGAR [H]',left+bw/2,top+bh*.5,compact?11:13,'center',bw-13,'#ffbf74',.045);
  }
 }
 if(state.message){
  const scale=Math.min(s,w/610),nw=596*scale,ny=top+((w-nw)/2<mw?mh*rows:0);
  slice(408,110,596,79,(w-nw)/2,ny,nw,79*scale);
  box((w-nw*.8)/2,ny,nw*.8,79*scale);
  type(state.message.toUpperCase(),w/2,ny+23*scale,18*scale,gold,'center',nw*.72);
  type(state.combatNotice?state.sector+'   /   '+state.combatNotice:'Nicht verfügbar',w/2,ny+48*scale,17*scale,ink,'center',nw*.72);
 }
 if(state.help){
  const dw=Math.min(w-16,472),dh=Math.min(h-8,260),dx=(w-dw)/2,dy=(h-dh)/2;
  regions.length=0;
  fill(0,0,w,h,'#0008');box(0,0,w,h);metal(dx,dy,dw,dh,true);
  type('FLUGSTEUERUNG',dx+19,dy+26,17,blue);
  tab('dismiss','×',dx+dw-42,dy+6,36,35,undefined,ink,23);
  const lines=[['Klick / Tippen','Flugziel setzen / Erz sammeln'],['Halten','Richtung ändern'],['Minimap','Ziel automatisch anfliegen'],['Mausrad / 0','Zoom / zurücksetzen'],['K','Position und Zoom'],['Esc','Fenster schließen / zurück']];
  lines.forEach(([a,b],i)=>{
   const y=dy+dh*(.238+i*.109);
   type(a,dx+18,y,15,ink,'left',dw*.35);
   type(b,dx+dw-18,y,15,ink,'right',dw*.55,400);
  });
  type('T Ziel  ·  Strg Laser  ·  H Hangar  ·  C Konfiguration  ·  J Sprungtor',w/2,dy+dh*.92,14,hint,'center',dw-24,400);
 }
 return regions;
}
