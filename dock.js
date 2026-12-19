import {rank,minerals} from './progression.js';
import {fleet} from './factions.js';
import {values} from './salvage.js';
import {stock,valid} from './hangar.js';
import {items,formations,roles,velocity,repairBots,dps,engineFor} from './equipment.js';
import {picture,icon,moduleArt,shipArt,robot,rock} from './art.js';
import {offers,product,purchase,offerId} from './market.js';

const $=id=>document.getElementById(id);
const fmt=n=>Math.ceil(n).toLocaleString('de-DE');
const cr=n=>fmt(n)+' CR';
const sum=a=>a.reduce((x,y)=>x+y,0);
const areas={overview:'Übersicht',fitting:'Ausrüstung',fleet:'Schiffe',drones:'Drohnen',outlet:'Shop',trade:'Handel',chart:'Karte'};
const row=(k,v)=>`<div class="line"><span>${k}</span><b>${v}</b></div>`;
const rack=(title,body,cls='')=>`<section class="rack ${cls}"><h3>${title}</h3>${body}</section>`;
const grid=(...parts)=>parts.join('');
const meter=(v,max)=>`<div class="meter"><i style="width:${100*v/max}%"></i></div>`;
let lastSummary;
export function gauges(p){
 const state=[p.credits,p.xp,Math.ceil(p.hp),p.maxHP,Math.ceil(p.shield),p.maxShield].join('/');
 if(lastSummary===state)return;
 lastSummary=state;
 const {level,next,progress}=rank(p.xp);
 $('pilotRank').textContent='Stufe '+String(level).padStart(2,'0');
 $('pilotXP').textContent=fmt(p.xp)+' EP'+(next?' / '+fmt(next):' · Max');
 $('xpbar').style.width=(100*progress)+'%';
 $('wallet').textContent=cr(p.credits);
 $('bridgeHp').textContent=fmt(p.hp)+' / '+fmt(p.maxHP);
 $('bridgeShield').textContent=fmt(p.shield)+' / '+fmt(p.maxShield);
 $('hullFill').style.width=p.hp/p.maxHP*100+'%';
 $('shieldFill').style.width=p.shield/p.maxShield*100+'%';
}
export function terminal({player:p,refinery:r,catalog,save,fit,select,route,current,close,repair:service}){
 const host=$('workspace'),cargo=r.cargo,bank=p.bank;
 const ships=catalog.ships,active=()=>ships.find(s=>s.id===p.ship);
 let tab='fitting',hull=ships.findIndex(s=>s.id===p.ship),role=Math.max(0,p.role),item=0,ore=2,qty=1,sector=current(),pick=['laser',0],slot=1,shieldSlot=0;
 let actions=[];
 function btn(label,fn,cls='',off=false,pressed=false,attr=''){
  return `<button type="button" class="${cls}" data-run="${actions.push(fn)-1}" ${off?'disabled':''} aria-pressed="${pressed}" ${attr}>${label}</button>`;
 }
 function go(k,mineral){if(k==="trade"&&minerals[mineral])ore=mineral;tab=k==='berth'?'fitting':k;if(tab==='chart')sector=current();if(tab==='trade')qty=1;if(tab==='fleet')hull=ships.indexOf(active());render()}
 function done(msg){save();render(msg)}
 const store=()=>{
  if(sum(bank)+sum(cargo)>180)return render('Zu wenig Platz im Lager');
  cargo.forEach((v,i)=>{bank[i]+=v;cargo[i]=0});done('Fracht eingelagert');
 };
 const deposit=()=>btn(icon('trade')+' Fracht einlagern',store,'ice',!sum(cargo)||sum(bank)+sum(cargo)>180);
 function overview(){
  const h=active(),l=p.loadout,level=rank(p.xp).level;
  const next=ships.filter(x=>!p.owned.includes(x.id)).sort((a,b)=>a.level-b.level)[0];
  return '<div class="berthView"><h2>'+h.name.split(' //')[0]+'<small>'+h.role+'</small></h2>'+
   '<div class="bayLight"></div>'+shipArt(h.id)+
   '<div class="manifest">'+row('Laser',l.lasers.filter(x=>x>=0).length+' / 2')+row('Zellen',fmt(p.ammo))+row('Raketen',fmt(p.rockets))+row('Drohnen',l.drones)+'</div>'+
   '<div class="spec">'+row('Hülle',fmt(p.hp)+' / '+fmt(p.maxHP))+row('Schild',fmt(p.shield)+' / '+fmt(p.maxShield))+row('Tempo',velocity(h,p.drives,fleet)+' u/s')+row('Antriebe',p.drives+' / 10')+row('Fracht',r.total()+' / '+h.cargo)+'</div>'+
   '<div class="bayControls">'+btn('Ausrüsten',()=>go('fitting'),'ice')+btn('Schiffe',()=>go('fleet'),'ice')+'</div></div>'+
   '<div class="nextHull">'+(next?(level>=next.level?'Kaufbereit ab Stufe ':'Nächste Freigabe · Stufe ')+next.level+'　'+next.name.split(' ')[0]+'　'+cr(next.price):'Flotte vollständig')+'</div>';
 }
 function shipyard(){
  const h=ships[hull],a=active(),owned=p.owned.includes(h.id),enough=p.credits>=h.price,locked=!owned&&rank(p.xp).level<h.level;
  const compare=(key,x,y)=>row(key,(h===a?'':fmt(x)+'　→　')+'<em class="'+(y>x?'gain':y<x?'loss':'')+'">'+fmt(y)+'</em>');
  return grid(
   '<section class="fleet-grid"><div class="fleet-heading"><strong>Schiffshalle</strong><span>'+p.owned.length+' / '+ships.length+' im Besitz</span></div><div class="chooserList">'+ships.map((s,i)=>{
    const mine=p.owned.includes(s.id);
    const status=s===a?'Aktiv':mine?'Im Besitz':'Lv. '+s.level+' · '+cr(s.price);
    return btn('<span>'+s.name.split(' ')[0]+'</span>'+shipArt(s.id)+'<small>'+(mine?'✓ ':'')+status+'</small>',()=>{hull=i;render()},'tile'+(mine?' owned':'')+(s===a?' flying':''),false,hull===i);
   }).join('')+'</div><div class="fleet-caption">'+shipArt(a.id)+'<span>Im Flug<strong>'+a.name.split(' //')[0]+'</strong></span>'+btn('Ausrüstung',()=>go('fitting'),'ice')+'</div></section>',
   rack(h.name.split(' //')[0],
    '<div class="preview">'+shipArt(h.id)+'<small>'+h.role+'</small></div>'+
    row('Freigabe',owned?'Im Hangar':'Stufe '+h.level)+compare('Hülle',a.hp,h.hp)+compare('Laderaum',a.cargo,h.cargo)+compare('Tempo',velocity(a,p.drives,fleet),velocity(h,p.drives,fleet))+
    compare('Laser / Sek.',dps(p.loadout.lasers,a.power),dps(p.loadout.lasers,h.power))+row('Preis',owned?'Im Besitz':cr(h.price))+
    btn(h===a?'Aktiv':owned?'Auswählen':locked?'Ab Stufe '+h.level:enough?'Kaufen & wählen':cr(h.price-p.credits)+' fehlen',()=>{
     if(!owned&&(rank(p.xp).level<h.level||p.credits<h.price))return;
     if(r.total()>h.cargo)return render('Zuerst Fracht einlagern');
     if(!owned){p.credits-=h.price;p.owned.push(h.id)}
     select(h);done(h.name+' aktiviert');
    },'ice',a===h||locked||(!owned&&!enough)))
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
  const l=p.loadout,[type,n]=pick,a=items[type][n],s=active();
  const bot=repairBots[p.repairTier];
  const target=type==='shield'?shieldSlot:slot;
  const equipped=l[type+'s'][target]===n;
  const slotButton=(t,i,j)=>{
   const label=items[t][i]?.name||'Freier Laserplatz';
   return btn((i<0?'<i>+</i>':moduleArt(t,i))+'<span><small>'+ (t==='laser'?'Laser 0':'Schild 0')+(j+1)+'</small>'+label+'</span>',()=>{
    if(t==='laser')slot=j;else shieldSlot=j;
    mark(t,i<0?0:i);
   },'mount',false,t===type&&j===target,`data-slot="${t}:${j}" title="${label}"`);
  };
  const group=t=>l[t+'s'].map((i,j)=>t==='shield'&&i<0?'':slotButton(t,i,j)).join('');
  const tiles=t=>items[t].map((item,i)=>{
   if(!stock[t][i])return '';
   const free=stock[t][i]-l[t+'s'].filter(v=>v===i).length;
   const caption=item.damage?item.damage+' DMG':fmt(item.capacity)+' SP';
   return btn(moduleArt(t,i)+'<b>'+free+'</b><small>'+caption+'</small>',()=>{
    const j=t==='laser'?slot:shieldSlot;
    if(free&&l[t+'s'][j]!==i){pick=[t,i];install(t,i,j)}
    else if(!free){
     const used=l[t+'s'].indexOf(i);
     if(t==='laser')slot=used;else shieldSlot=used;
     mark(t,i);
    }else mark(t,i);
   },'part'+(!free?' assigned':''),false,type===t&&n===i,`draggable="${!!free}" data-part="${t}:${i}" title="${item.name} · ${free} frei"`);
  }).join('');
  const repair=btn('Reparieren · '+Math.ceil((1-p.hp/p.maxHP)*bot.seconds)+' s',service,'ice',p.hp>=p.maxHP);
  const charge=btn('Roboter',()=>{item=offerId('repair',p.repairTier);go('outlet')},'ice');
  const ship=rack(s.name.split(' ')[0],'<div class="preview">'+shipArt(s.id)+'<small>'+s.role+'</small></div>'+
   row('Hülle',fmt(p.hp)+' / '+fmt(p.maxHP))+meter(p.hp,p.maxHP)+
   row('Schild',fmt(p.shield)+' / '+fmt(p.maxShield))+meter(p.shield,p.maxShield)+
   row('Laser / Sek.',fmt(dps(p.loadout.lasers,s.power)))+row('Tempo',fmt(velocity(s,p.drives,fleet))+' u/s')+
   row('Frachtraum',r.total()+' / '+p.cargoLimit)+'<div class="service">'+repair+charge+'</div>','craft');
  const fitted=rack('Ausrüstung',group('laser')+group('shield')+
   btn(moduleArt('drive',p.drives)+'<span><small>Antriebe · '+p.drives+' / 10</small>'+engineFor(p.drives).name+' · '+velocity(s,p.drives,fleet)+' u/s</span>',()=>{item=offerId('drive',Math.min(10,p.drives+1));go('outlet')},'mount')+
   btn(moduleArt('repair',p.repairTier)+'<span><small>Reparatur · '+bot.seconds+' s</small>'+bot.name+'</span>',()=>{item=offerId('repair',p.repairTier);go('outlet')},'mount')+
   btn((l.drones?robot(Math.max(0,p.role)):'<i>+</i>')+'<span><small>Drohne 01</small>'+(l.drones?roles[p.role]?.[0]||'Verband':'Zur Werkstatt')+'</span>',()=>go('drones'),'mount'),'slots');
  const inventory=rack('Inventar · frei','<h4>Laser</h4><div class="parts">'+tiles('laser')+'</div><h4>Schilde</h4><div class="parts">'+tiles('shield')+
   '</div><h4>Munition</h4><div class="stock">'+[['ammo','Zellen',p.ammo,offerId('ammo')],['rockets','Raketen',p.rockets,offerId('rockets')]].map(([t,name,v,index])=>
    btn(moduleArt(t)+name+'<b>'+fmt(v)+'</b>',()=>{item=index;go('outlet')})).join('')+'</div>','inventory');
  const action=equipped&&type==='laser'&&l.lasers[1]>=0?btn('Entfernen',()=>install(type,-1,target),'ice'):btn(equipped?'Eingebaut':'Ausrüsten',()=>install(type,n,target),'ice',equipped);
  return grid(ship,fitted,inventory,`<div class="detail">${moduleArt(type,n)}<strong>${a.name}</strong>${a.damage?a.damage+' DMG · '+a.range+' u':fmt(a.capacity)+' Schild'}<span>Platz ${target+1}</span>${action}</div>`);
 }

 function workshop(){
  const built=p.bots.includes(role),l=p.loadout;
  const need=[[3,6],[2,3]],ready=need.every(([i,n])=>cargo[i]>=n);
  const enabled=p.role===role&&l.drones>0;
  return grid(
   '<div class="showcase well">'+robot(role)+'<div class="caption"><small>'+roles[role][0]+'</small>'+roles[role][2]+'</div></div>',
   '<div class="robots">'+roles.map(([name,job,bonus],i)=>btn('<span>'+name+'<b>'+(p.role===i&&l.drones?'Aktiv':p.bots.includes(i)?'Lager':'Bauplan')+'</b></span>'+robot(i)+'<div><strong>'+job+'</strong><small>'+bonus+'</small></div>',()=>{role=i;render()},'robot-row',false,i===role)).join('')+'</div>',
   rack(built?'Drohnensteuerung':'Bauplan · '+roles[role][0],
    (built?row('Status',enabled?'Aktiv':'Im Lager'):need.map(([i,n])=>row(rock(i)+minerals[i],cargo[i]+' / '+n)).join(''))+
    btn(enabled?'Einlagern':built?'Aktivieren':'Fertigen',()=>{
     if(!built){if(!ready)return;need.forEach(([i,n])=>cargo[i]-=n);p.bots.push(role)}
     p.role=enabled?-1:role;
     fit({...l,drones:enabled?0:p.wing});done(enabled?'Drohne eingelagert':'Drohne aktiv');
    },'ice',!built&&!ready)+btn('Im Shop ansehen',()=>{item=offerId('drone',role);go('outlet')},'ice')+btn('Zum Handel',()=>go('trade'),'ice')+
    row('Verband',l.drones+' / '+p.wing)+row('Schaden',fmt(p.stats.droneDamage))),
   '<div class="detail well"><strong>Formation</strong>'+formations.map((name,i)=>btn(name,()=>{fit({...l,formation:i});done('Formation geändert')},'ice',false,l.formation===i)).join('')+'</div>'
  );
 }
 function weapons(){
  const {type,name,n,item:a,cost,conditions,count,category}=product(item,p,cargo);
  const tabs=[['Laser',0],['Schilde',offerId('shield')],['Munition',offerId('ammo')],['Drohnen',offerId('drone')],['Roboter',offerId('repair')],['Antriebe',offerId('drive',Math.min(10,p.drives+1))]];
  const art=(t,j)=>t==='wing'?robot(Math.max(0,p.role)):moduleArt(t,j);
  const secs=x=>String(x).replace('.',',')+' s';
  const swap=(old,val,unit)=>old===val?val+unit:old+' → '+val+unit;
  const h=active(),power=h.power;
  const gunSlot=p.loadout.lasers[1]<0?1:slot;
  const next=p.loadout.lasers.slice();next[gunSlot]=n;
  const info={
   laser:()=>row('Schaden · Takt',a.damage+' · '+secs(a.period))+row('Reichweite',a.range+' u')+
    row('Laser / Sek. · Platz '+(gunSlot+1),swap(dps(p.loadout.lasers,power),dps(next,power),''))+
    row('Treffer',a.bonus==='shield'?'+35 % gegen Schild':a.bonus==='hull'?'+35 % ohne Schild':a.range>=59?'Distanzfeuer':a.period<.5?'Schnellfeuer':'Standard'),
   shield:()=>row('Schild',fmt(a.capacity)),
   repair:()=>row('Volle Reparatur',swap(repairBots[p.repairTier].seconds,repairBots[n].seconds,' s'))+
    row('Nach Treffer',secs(repairBots[n].delay))+row('Einsatz','Im Stand · Taste 3'),
   drive:()=>row('Antrieb',n+' / 10')+row('Tempo · '+h.name.split(' ')[0],swap(velocity(h,p.drives,fleet),velocity(h,n,fleet),' u/s'))+
    row('Beschleunigung',engineFor(n).accel+' u/s²')+row('Schub [Shift]',engineFor(n).boost?Math.round(velocity(h,n,fleet)*1.55)+' u/s · '+secs(engineFor(n).boost):'Ab Antrieb 4'),
   drone:()=>row('Typ',roles[n][1])+row('Bonus',roles[n][2])+row('Beim Kauf','Sofort aktiv'),
   wing:()=>row('Verband',n+' Drohnen')+row('Grundschaden',n*6)
  };
  return grid(
   '<div class="subnav">'+tabs.map(([k,j])=>btn(k,()=>{item=j;render()},'ice',false,product(j,p,cargo).category===category)).join('')+'</div>',
   '<div class="weapons cat-'+category+'">'+offers.map(([t,index],i)=>{
    const o=product(i,p,cargo);
    if(o.category!==category)return '';
    const equipped=t==='drive'?p.drives===index:t==='repair'?p.repairTier===index:t==='laser'?p.loadout.lasers.includes(index):false;
    const badge=equipped?'Aktiv':o.conditions.includes('Im Besitz')?'Inklusive':o.level>1?'Lv. '+o.level:'';
    const metric=t==='drive'?velocity(h,index,fleet)+' u/s':t==='repair'?secs(repairBots[index].seconds):t==='laser'?dps([index],power)+'/s':'';
    return btn('<span>'+o.name+'</span>'+art(t,index)+'<small>'+cr(o.cost)+'</small><em>'+badge+'</em><i>'+metric+'</i>',()=>{item=i;render()},'tile'+(equipped?' installed':''),false,i===item,'title="'+o.name+' · Stufe '+o.level+'"');
   }).join('')+'</div>',
   rack(name,'<div class="preview">'+art(type,n)+'</div>'+(info[type]?.()??row('Menge',n))+row('Preis',cr(cost))+(a?.units?row(minerals[a.ore],a.units):'')+
    (['repair','drive'].includes(type)?'':row('Bestand',fmt(count)))+'<p>'+conditions.join(' · ')+'</p>'+
    '<div class="purchase">'+btn('Kaufen',()=>done(purchase(item,p,cargo,fit)),'ice',!!conditions.length)+
    (type==='laser'&&count>p.loadout.lasers.filter(x=>x===n).length?
     [0,1].map(j=>btn('Platz '+(j+1),()=>{slot=j;install('laser',n,j)},'ice',p.loadout.lasers[j]===n)).join(''):'')+'</div>')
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
   '<section class="market-grid">'+minerals.map((name,i)=>{
    const unit=Math.floor(values[i]*fleet.sale);
    return btn('<span>'+name+'</span>'+rock(i)+'<b>'+cargo[i]+' + '+bank[i]+'</b><small>'+cr(unit)+'</small>',()=>{ore=i;qty=1;render()},'tile',false,i===ore,'title="'+name+' · Verkaufspreis pro Stück"');
   }).join('')+'</section>',
   rack('Laderaum',row('Schiff',r.total()+' / '+p.cargoLimit)+meter(r.total(),p.cargoLimit)+row('Lager',sum(bank)+' / 180')+meter(sum(bank),180)+deposit()+
    btn('Auslagern × '+qty,()=>{bank[ore]-=qty;cargo[ore]+=qty;done('Fracht in den Laderaum geladen')},'ice',qty>bank[ore]||space<qty)),
   rack('Handel · '+minerals[ore],row('Verfügbar',available+' Stück')+
    '<div class="amount">'+btn('−',()=>{qty--;render()},'ice',qty<=1)+'<strong>'+qty+'</strong>'+btn('+',()=>{qty++;render()},'ice',qty>=260)+btn('Alle',()=>{qty=available||1;render()},'ice')+'</div>'+
    btn('Kaufen · '+cr(qty*price),()=>{p.credits-=qty*price;cargo[ore]+=qty;done('Ware im Laderaum')},'ice',p.credits<qty*price||space<qty)+
    btn('Verkaufen · '+cr(qty*sale),()=>{const v=Math.min(qty,cargo[ore]);cargo[ore]-=v;bank[ore]-=qty-v;p.credits+=qty*sale;qty=1;done('Ware verkauft')},'ice',available<qty)),
   rack('Veredelung',recipe(rock(2)+'2 Platin + 2 Gold → Iridium',[[0,2],[1,2]],2,60)+recipe(rock(6)+'1 Iridium + 2 Dunkelglas → Legierung',[[2,1],[5,2]],6,140)+recipe(rock(3)+'4 Schrott + 2 Glazion → 1.100 CR',[[3,4],[4,2]],null,320),'recipes')

  );
 }
 function chart(){
  const previews=i=>picture('backgrounds/'+['orion','crimson','viridian'][i]+'.webp');
  const s=catalog.sectors[sector];
  return grid(
   '<div class="starmap well"><svg viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M25 50H50V23H75V77H50V50" stroke="#90d5ea" fill="none" stroke-width=".34"/></svg>'+
   catalog.sectors.map(({name},i)=>btn('<b>'+['A-01','V-01','N-01'][i]+' · '+name+'</b>'+previews(i)+(i===current()?'<small>Standort</small>':''),()=>{sector=i;render()},'node n'+i,false,i===sector)).join('')+'</div>',
   rack(s.name,previews(sector)+row('Sektor',s.width+' × '+s.height)+row('Kontakte',s.npcCount)+'<p>'+['Platin · Schrott · Glazion','Gold · Schrott · Dunkelglas','Platin · Glazion · Dunkelglas'][sector]+'</p>'+
    btn(sector===current()?'Zum Dock fliegen':'Kurs zum Portal',()=>{close();route(sector)},'ice'))
  );
 }
 const views={overview,fleet:shipyard,fitting,trade,drones:workshop,outlet:weapons,chart};
 const nav=$('dockNav');
 const quick=$('dockTools');
 const links=[['Übersicht','overview'],['Hangar','fitting'],['Handel','trade'],['Drohnen','drones'],['Shop','outlet'],['Karte','chart']];
 quick.innerHTML=links.map(([name,k])=>'<button data-tab="'+k+'">'+icon(k==='overview'?'berth':k)+name+'</button>').join('');
 const sections=[['Schiffe','fleet'],['Ausrüstung','fitting'],['Drohnen','drones'],['Laser','laser',0],['Munition','supply',offerId('ammo')],['Schilde','shield',offerId('shield')],['Antriebe','drive',offerId('drive',3)],['Roboter','repair',offerId('repair')],['Veredelung','trade']];
 nav.innerHTML=sections.map(([name,k,j])=>'<button class="tab" data-tab="'+k+'" '+(j!=null?'data-offer="'+j+'"':'')+'>'+name+'</button>').join('');
 quick.onclick=nav.onclick=e=>{
  const b=e.target.closest('[data-tab]');if(!b)return;
  if(b.dataset.offer!=null){item=b.dataset.tab==='drive'?offerId('drive',Math.min(10,p.drives+1)):+b.dataset.offer;go('outlet')}else go(b.dataset.tab);
 };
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
  $('sectionName').textContent=areas[tab];
  $('eqMessage').textContent=msg||({overview:'Aktives Schiff · '+repairBots[p.repairTier].name+' an Bord',fitting:'Platz wählen und freies Modul anklicken oder hineinziehen.',fleet:'Vergleich mit deinem aktiven Schiff',trade:'Schiff + Lager · Verkaufspreis pro Stück · Veredelung nutzt die Fracht im Schiff',chart:'Sektor auswählen und Kurs setzen',outlet:'Laser und Schilde im Hangar einbauen. Drohnen, Antriebe und Roboter werden automatisch aktiviert.',drones:'Bau benötigt Material im Schiff'}[tab]);
  for(const b of quick.children)b.setAttribute('aria-pressed',String(b.dataset.tab===tab));
  const area=tab==='outlet'?product(item,p,cargo).category:tab;
  for(const b of nav.children)b.setAttribute('aria-pressed',String(b.dataset.tab===area));
  host.className=tab;host.innerHTML=views[tab]();
 }
 return go;
}
