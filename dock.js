import {rank,minerals} from './progression.js';
import {fleet} from './factions.js';
import {values} from './salvage.js';
import {stock,valid} from './hangar.js';
import {items,formations} from './equipment.js';
import {art,icon,moduleArt,shipArt,robot,rock} from './art.js';
import {offers,product,purchase} from './market.js';

const $=id=>document.getElementById(id);
const fmt=n=>Math.ceil(n).toLocaleString('de-DE');
const cr=n=>fmt(n)+' CR';
const sum=a=>a.reduce((x,y)=>x+y,0);
const areas={berth:'Heimatdock',fleet:'Schiffshandel',fitting:'Hangar',drones:'Drohnenwerkstatt',outlet:'Waffen & Munition',trade:'Lager & Handel',chart:'Sternenkarte'};
const navArt={berth:[6,66,407,39,23],fleet:[6,160,406,53,22],
 fitting:[6,272,403,34,27],outlet:[8,279,91,32,21],
 trade:[6,367,404,35,25],chart:[6,658,403,37,27]};
const tabs=['Dock','Schiffe','Ausrüstung','Drohnen','Waffen','Fracht','Karte'];
const row=(k,v)=>`<div class="line"><span>${k}</span><b>${v}</b></div>`;
const rack=(title,body,cls='')=>`<section class="rack ${cls}"><h3>${title}</h3>${body}</section>`;
const grid=(...parts)=>parts.join('');
const meter=(v,max)=>`<div class="meter"><i style="width:${100*v/max}%"></i></div>`;
let lastSummary;
export function gauges(p){
 const state=[p.credits,p.xp,Math.ceil(p.hp),p.maxHP,Math.ceil(p.shield),p.maxShield].join('/');
 if(lastSummary===state)return;
 lastSummary=state;
 const {level,next}=rank(p.xp);
 $('pilotRank').textContent='Stufe '+String(level).padStart(2,'0');
 $('pilotXP').textContent=fmt(p.xp)+' EP'+(next?' / '+fmt(next):' · Max');
 $('xpbar').style.width=(next?p.xp/next*100:100)+'%';
 $('wallet').textContent=cr(p.credits);
 $('bridgeHp').textContent=fmt(p.hp)+' / '+fmt(p.maxHP);
 $('bridgeShield').textContent=fmt(p.shield)+' / '+fmt(p.maxShield);
 $('hullFill').style.width=p.hp/p.maxHP*100+'%';
 $('shieldFill').style.width=p.shield/p.maxShield*100+'%';
}
const roles=[['Meißel','Bergbau','3 statt 2 Einheiten je Fund'],['Sieb','Sammlung','Doppelte Sammelreichweite'],['Spektral','Aufklärung','+50 % EP für Bergung']];
export function terminal({player:p,refinery:r,catalog,save,fit,select,route,current,close}){
 const host=$('workspace'),cargo=r.cargo,bank=p.bank;
 const ships=catalog.ships,active=()=>ships.find(s=>s.id===p.ship);
 let tab='berth',hull=ships.findIndex(s=>s.id===p.ship),role=Math.max(0,p.role),item=0,ore=2,qty=1,sector=current(),pick=['laser',0],slot=1,shieldSlot=0;
 let actions=[];
 function btn(label,fn,cls='',off=false,pressed=false,attr=''){
  return `<button type="button" class="${cls}" data-run="${actions.push(fn)-1}" ${off?'disabled':''} aria-pressed="${pressed}" ${attr}>${label}</button>`;
 }
 function go(k){tab=k;if(tab==='chart')sector=current();if(tab==='trade')qty=1;render()}
 function done(msg){save();render(msg)}
 const store=()=>{
  if(sum(bank)+sum(cargo)>180)return render('Zu wenig Platz im Lager');
  cargo.forEach((v,i)=>{bank[i]+=v;cargo[i]=0});done('Fracht eingelagert');
 };
 const deposit=()=>btn(icon('trade')+' Fracht einlagern',store,'ice',!sum(cargo)||sum(bank)+sum(cargo)>180);
 function home(){
  const price=Math.ceil((p.maxHP-p.hp)/25);
  const stack=cargo.map((v,i)=>v?row(rock(i)+minerals[i],v):'').join('');
  return grid(
   `<div class="showcase well">${shipArt(p.ship,true)}<div class="caption"><small>Angedockt · ${fleet.name}</small>${active().name}</div></div>`,
   `<div class="services">${rack('Stationsservice',
    row('Hülle',fmt(p.hp)+' / '+fmt(p.maxHP))+meter(p.hp,p.maxHP)+
    btn(icon('fitting')+' Reparieren <b>'+cr(price)+'</b>',()=>{p.hp=p.maxHP;done('Hülle repariert')},'ice',!price||p.credits<price)+
    btn(icon('shield')+' Schild laden <b>Gratis</b>',()=>{p.shield=p.maxShield;done('Schild aufgeladen')},'ice',p.shield>=p.maxShield)+
    deposit()+btn(icon('fleet')+' Hangar öffnen',()=>go('fitting'),'ice'))}
    ${rack('Fracht · '+r.total()+' / '+p.cargoLimit,stack||'<p>Laderaum leer</p>','manifest')}</div>`
  );
 }
 function shipyard(){
  const h=ships[hull],a=active(),owned=p.owned.includes(h.id),enough=p.credits>=h.price;
  const compare=(key,x,y)=>row(key,fmt(x)+'　→　'+fmt(y));
  return grid(
   `<section class="chooserList">${ships.map((s,i)=>btn(shipArt(s.id)+'<span>'+s.name.split(' ')[0]+'<small>'+(s===a?'Aktiv':p.owned.includes(s.id)?'Im Besitz':cr(s.price))+'</small></span>',()=>{hull=i;render()},'tile',false,hull===i)).join('')}</section>`,
   `<div class="showcase well">${shipArt(h.id,true)}<div class="caption"><small>${h.role}</small>${h.name}</div></div>`,
   rack('Schiffsvergleich',
    '<div class="pair">'+shipArt(a.id)+shipArt(h.id)+'</div>'+
    row(a.name.split(' ')[0],h.name.split(' ')[0])+compare('Hülle',a.hp,h.hp)+compare('Laderaum',a.cargo,h.cargo)+compare('Tempo',a.tempo*fleet.speed,h.tempo*fleet.speed)+
    row('Laserplätze','2　→　2')+row('Guthaben',cr(p.credits))+row('Preis',owned?'Im Besitz':cr(h.price))+
    btn(h===a?'Aktiv':owned?'Auswählen':enough?'Kaufen & wählen':cr(h.price-p.credits)+' fehlen',()=>{
     if(r.total()>h.cargo)return render('Zuerst Fracht einlagern');
     if(!owned){p.credits-=h.price;p.owned.push(h.id)}
     select(h);done(h.name+' aktiviert');
    },'ice',a===h||(!owned&&!enough)))
  );
 }
 function install(type,n,j){
  const next=structuredClone(p.loadout);
  next[type+'s'][j]=n;
  if(next.lasers[0]<0)next.lasers.reverse();
  if(!valid(next))return render('Kein weiteres Exemplar verfügbar');
  fit(next);if(type==='laser')slot=next.lasers[1]===-1?1:j;else shieldSlot=j;done('Ausrüstung übernommen');
 }
 const mark=(t,i)=>{pick=[t,i];render()};
 function fitting(){
  const l=p.loadout,[type,n]=pick,selected=items[type]?.[n];
  const target=type==='shield'?shieldSlot:slot;
  const slotButton=(t,i,j)=>btn(i===-1?'+':moduleArt(t,i),()=>{
   if(t==='laser')slot=j;else shieldSlot=j;
   mark(t,i<0?0:i);
  },'slot',false,t===type&&j===target,`data-slot="${t}:${j}" title="${items[t][i]?.name||'Freier Platz'}"`);
  const line=(t,label)=>row(icon(t)+label+' '+l[t+'s'].filter(i=>i>=0).length+'/'+(t==='laser'||l.shields[1]>=0?2:1),
   l[t+'s'].map((i,j)=>t==='shield'&&j===1&&i===-1?'':slotButton(t,i,j)).join(''));
  const tiles=[];
  for(const t of ['laser','shield'])items[t].forEach((a,i)=>{
   if(!stock[t][i])return;
   const count=stock[t][i]-l[t+'s'].filter(v=>v===i).length;
   tiles.push(btn(moduleArt(t,i)+'<small>×'+count+'</small>',()=>mark(t,i),'slot',false,type===t&&n===i,`draggable="true" data-part="${t}:${i}" title="${a.name} · ${count} frei"`));
  });
  const resource=(pic,amount,area,title)=>tiles.push(btn(pic+'<small>'+amount+'</small>',()=>go(area),'slot',false,false,'title="'+title+'"'));
  resource(moduleArt('ammo'),p.ammo,'outlet','Laserzellen');resource(moduleArt('rockets'),p.rockets,'outlet','Raketen');
  resource(robot(Math.max(0,p.role)),l.drones,'drones','Drohnen');
  minerals.forEach((m,i)=>resource(rock(i),cargo[i],'trade',m));
  const equipped=l[type+'s'][target]===n;
  return grid(
   `<section class="craft well">${shipArt(p.ship)}<div>${row('Hülle',fmt(p.hp))}${row('Tempo',fmt(fleet.speed*active().tempo))}${row('Fracht',r.total()+'/'+p.cargoLimit)}</div></section>`,
   rack('Module',line('laser','Laser')+line('shield','Schild')+row(icon('exit')+'Antrieb 1/1','<span class="slot">'+moduleArt('drive')+'</span>')+
    row(icon('drones')+'Drohne '+(l.drones?1:0)+'/1',btn(l.drones?robot(Math.max(0,p.role)):'+',()=>go('drones'),'slot'))+
    row('Salve',p.stats.damage)+row('Schild',fmt(p.maxShield)),'slots'),
   rack('Inventar','<div class="parts">'+tiles.join('')+'</div>'),
   `<div class="detail well">${moduleArt(type,n)}<strong>${selected.name}</strong>${icon(type)} ${selected.damage?selected.damage+' Schaden':fmt(selected.capacity)+' Schild'}<span>Platz ${target+1}</span>${equipped&&type==='laser'&&l.lasers[1]>=0?btn('Entfernen',()=>install(type,-1,target),'ice'):btn(equipped?'Aktiv':'Ausrüsten',()=>install(type,n,target),'ice',equipped)}</div>`
  );
 }
 function workshop(){
  const built=p.bots.includes(role),l=p.loadout;
  const need=[[3,6],[2,3]],ready=need.every(([i,n])=>cargo[i]>=n);
  const enabled=p.role===role&&l.drones>0;
  return grid(
   rack('Drohnenrolle',roles.map(([name,job],i)=>btn(robot(i)+'<span>'+name+'<small>'+job+'</small></span>',()=>{role=i;render()},'tile',false,i===role)).join('')),
   `<div class="showcase well">${role===0?art(7,188,91,399,202):robot(role)}<div class="caption"><small>${roles[role][0]}</small>${roles[role][2]}</div></div>`,
   rack(built?'Drohnensteuerung':'Bauplan · '+roles[role][0],
    (built?row('Status',enabled?'Aktiv':'Im Lager'):need.map(([i,n])=>row(rock(i)+minerals[i],cargo[i]+' / '+n)).join(''))+
    btn(enabled?'Einlagern':built?'Aktivieren':'Fertigen',()=>{
     if(!built){if(!ready)return;need.forEach(([i,n])=>cargo[i]-=n);p.bots.push(role)}
     p.role=enabled?-1:role;
     fit({...l,drones:enabled?0:p.wing});done(enabled?'Drohne eingelagert':'Drohne aktiv');
    },'ice',!built&&!ready)+btn('Zum Handel',()=>go('trade'),'ice')+
    row('Verband',l.drones+' / '+p.wing)+row('Schaden',fmt(p.stats.droneDamage))),
   '<div class="detail well"><strong>Formation</strong>'+formations.map((name,i)=>btn(name,()=>{fit({...l,formation:i});done('Formation geändert')},'ice',false,l.formation===i)).join('')+'</div>'
  );
 }
 function weapons(){
  const offer=product(item,p,cargo),{type,name,n,item:a,cost,conditions}=offer;
  const category=a?type:'supply';
  const power=a?.damage?row('Schaden',a.damage)+row('Reichweite','52 u')+row('Takt','0,65 s'):a?row('Schild',fmt(a.capacity)):row('Menge',n);
  return grid(
   '<div class="subnav">'+[['Laser',0],['Schilde',6],['Munition',8]].map(([k,j])=>btn(k,()=>{item=j;render()},'ice',false,(j===0?'laser':j===6?'shield':'supply')===category)).join('')+'</div>',
   '<div class="weapons">'+offers.map(([t,index],i)=>{
    const o=product(i,p,cargo);
    if((o.item?t:'supply')!==category)return '';
    return btn(moduleArt(t,index)+'<small>'+o.name+'</small>',()=>{item=i;render()},'tile',false,i===item);
   }).join('')+'</div>',
   '<section class="showcase well">'+moduleArt(type,n,true)+'</section>',
   rack(name,power+row('Preis',cr(cost))+(a?.units?row(minerals[a.ore],a.units):'')+row('Guthaben',cr(p.credits))+
    '<p>'+conditions.join(' · ')+'</p>'+btn('Kaufen',()=>done(purchase(item,p,cargo)),'ice',!!conditions.length)),
   '<div class="detail well">'+art(8,242,324,331,41)+btn('Zellen · '+fmt(p.ammo),()=>{item=8;render()},'ice')+btn('Raketen · '+p.rockets,()=>{item=9;render()},'ice')+'</div>'
  );
 }
 function trade(){
  const sale=Math.floor(values[ore]*fleet.sale),price=values[ore]*2;
  const available=cargo[ore]+bank[ore],space=p.cargoLimit-r.total();
  const recipe=(label,need,output,xp)=>btn(label,()=>{
   need.forEach(([i,v])=>cargo[i]-=v);
   if(output!==null)cargo[output]++;else p.credits+=1100;
   p.xp+=xp;done('Auftrag erfüllt · +'+xp+' EP');
  },'ice',need.some(([i,v])=>cargo[i]<v));
  return grid(
   rack('Material · Schiff + Lager','<div class="materials">'+minerals.map((name,i)=>btn('<span>'+name+'</span>'+rock(i)+'<small>'+cargo[i]+' + '+bank[i]+'</small>',()=>{ore=i;qty=1;render()},'tile',false,i===ore)).join('')+'</div>'),
   rack(minerals[ore],'<div class="mineral">'+rock(ore)+'</div>'+row('Schiff',r.total()+' / '+p.cargoLimit)+row('Lager',sum(bank)+' / 180')+deposit()+
    btn('Auslagern × '+qty,()=>{bank[ore]-=qty;cargo[ore]+=qty;done('Fracht in den Laderaum geladen')},'ice',qty>bank[ore]||space<qty)),
   rack('Handel · '+minerals[ore],row('Verkauf',cr(sale))+row('Kauf',cr(price))+
    '<div class="amount">'+btn('−',()=>{qty--;render()},'ice',qty<=1)+'<strong>'+qty+'</strong>'+btn('+',()=>{qty++;render()},'ice',qty>=260)+btn('Alle',()=>{qty=available||1;render()},'ice')+'</div>'+
    btn('Kaufen · '+cr(qty*price),()=>{p.credits-=qty*price;cargo[ore]+=qty;done('Ware im Laderaum')},'ice',p.credits<qty*price||space<qty)+
    btn('Verkaufen · '+cr(qty*sale),()=>{const v=Math.min(qty,cargo[ore]);cargo[ore]-=v;bank[ore]-=qty-v;p.credits+=qty*sale;qty=1;done('Ware verkauft')},'ice',available<qty)+row('Guthaben',cr(p.credits))),
   '<div class="detail well"><strong>Raffinerie</strong>'+recipe('2 Platin + 2 Gold → Iridium',[[0,2],[1,2]],2,60)+recipe('Iridium + 2 Dunkelglas → Legierung',[[2,1],[5,2]],6,140)+recipe('4 Schrott + 2 Glazion → 1.100 CR',[[3,4],[4,2]],null,320)+'</div>'
  );
 }
 function chart(){
  const cards=[[365,128,88,34],[87,122,107,36],[365,279,88,34]];
  const previews=i=>art(9,...cards[i]);
  const s=catalog.sectors[sector];
  return grid(
   '<div class="starmap well"><svg viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M25 50H50V23H75V77H50V50" stroke="#90d5ea" fill="none" stroke-width=".34"/></svg>'+
   catalog.sectors.map(({name},i)=>btn('<b>'+['A-01','V-01','N-01'][i]+' · '+name+'</b>'+previews(i)+(i===current()?'<small>Standort</small>':''),()=>{sector=i;render()},'node n'+i,false,i===sector)).join('')+'</div>',
   rack(s.name,previews(sector)+row('Sektor',s.width+' × '+s.height)+row('Kontakte',s.npcCount)+'<p>'+['Platin · Schrott · Glazion','Gold · Schrott · Dunkelglas','Platin · Glazion · Dunkelglas'][sector]+'</p>'+
    btn(sector===current()?'Zum Dock fliegen':'Kurs zum Portal',()=>{close();route(sector)},'ice'))
  );
 }
 const views={berth:home,fleet:shipyard,fitting,trade,drones:workshop,outlet:weapons,chart};
 const nav=$('dockNav');
 nav.innerHTML=Object.keys(areas).map((k,i)=>`<button class="ice" data-tab="${k}"><span class="navSymbol">${navArt[k]?art(...navArt[k]):icon(k)}</span>${tabs[i]}</button>`).join('');
 nav.onclick=e=>{const b=e.target.closest('[data-tab]');if(b)go(b.dataset.tab)};
 host.onclick=e=>{const b=e.target.closest('[data-run]');if(b&&!b.disabled)actions[+b.dataset.run]?.()};
 host.ondragstart=e=>{const b=e.target.closest('[data-part]');if(b)e.dataTransfer.setData('text/plain',b.dataset.part)};
 host.ondragover=e=>{if(e.target.closest('[data-slot]'))e.preventDefault()};
 host.ondrop=e=>{
  e.preventDefault();const dest=e.target.closest('[data-slot]');if(!dest)return;
  const [type,j]=dest.dataset.slot.split(':'),[t,i]=e.dataTransfer.getData('text/plain').split(':');
  if(type===t&&items[t]?.[+i]){pick=[t,+i];install(t,+i,+j)}
 };
 function render(msg=''){
  gauges(p);actions=[];
  $('sectionName').textContent=tab==='fitting'?'Hangar / '+active().name.split(' ')[0]:areas[tab];
  $('eqMessage').textContent=msg;
  for(const b of nav.children)b.setAttribute('aria-pressed',String(b.dataset.tab===tab));
  host.className=tab;host.innerHTML=views[tab]();
 }
 return go;
}
