import { credits, hullOf, setShip } from './equipment.js?v=116'
import { allRounds } from './encounter.js?v=116'
import { boostFor, boosterLeft } from './hangar/profile.js?v=116'
import { kitPrice, kitReady, normalBays } from './drohnen.js?v=116'
import { droneKit, npcs } from './daten.js?v=116'
import { ships, modules, ammunition, rockets, drones, boosters, boosterHours } from './daten.js?v=116'
const n = (value) => value.toLocaleString('de-DE')
const blurb = (m) =>
  m.damage
    ? 'Laserkanone. Macht ' + m.damage + ' Schaden pro Schuss.'
    : m.speed
      ? 'Antrieb. Erhöht das Tempo um ' + m.speed + '.'
      : m.shield
        ? 'Schildgenerator. ' + n(m.shield) + ' Schildstärke, fängt ' + m.absorb * 100 + ' % des Schadens ab.'
        : m.reload
        ? 'Ladeautomat. Raketen laden in der halben Zeit nach.'
        : m.cloak
        ? 'Gegner verlieren dich aus den Augen, bis du schießt. Im Flug mit X schalten.'
        : 'Repariert ' + n(m.repair) + ' Hülle pro Minute, solange das Schiff stillsteht und nicht kämpft.'
const group = (test) =>
  Object.entries(modules)
    .filter(([, m]) => test(m))
    .map(([id, m]) => ({ id, name: m.name, price: m.price, unit: m.unit, description: blurb(m) }))
export function catalogue(e) {
  const g = e.gear,
    bays = g.sets[0].drones
  const drone = (id) => {
    const d = drones[id],
      owned = bays.slice(0, normalBays).filter((row) => row?.length === d.slots).length
    return {
      id,
      name: d.name,
      price: d.prices[owned] || 0,
      unit: d.unit,
      description: 'Begleitdrohne mit ' + d.slots + (d.slots > 1 ? ' Plätzen' : ' Platz') + ' für Laser oder Schilde. Sammelt mit jedem Abschuss Punkte und wächst in sechs Stufen.',
    }
  }
  // Ninth and tenth drone: a building plan that gets cheaper with every part found.
  const kit = (id, bay) => {
    const d = drones[id], ready = kitReady(g)
    return {
      id,
      kit: bay,
      ready,
      name: d.name,
      price: kitPrice(g.profile, id),
      unit: d.unit,
      owned: !!bays[bay],
      description:
        (bay + 1) + '. Drohne mit 2 Plätzen. Bauteile ' + Math.min(droneKit, g.profile.parts[id]) + ' / ' + droneKit + ', zu finden bei ' + npcs[d.from].name +
        '. Jedes Teil senkt den Preis.' + (ready ? '' : ' Zuerst brauchst du acht Drohnen.'),
    }
  }
  return {
    Ships: Object.entries(ships).map(([id, s]) => ({
      id,
      ship: true,
      name: s.name,
      price: s.price,
      unit: s.unit,
      owned: g.profile.ship === id,
      // Without a finished model a ship is listed but cannot be bought yet.
      preview: !s.sprite,
      description:
        'Hülle ' + n(s.hull) + ' · Tempo ' + s.speed + ' · Laser ' + s.lasers + ' · Generatoren ' + s.generators +
        ' · Extras ' + s.extras + ' · Laderaum ' + n(s.cargo),
    })),
    Drones: [drone('flax'), drone('iris'), kit('apis', 8), kit('zeus', 9)],
    Weapons: group((m) => m.damage),
    Ammunition: [
      ...Object.entries(ammunition).map(([id, a]) => ({
        id,
        ...a,
        description: a.leech
          ? 'Lasermunition. Zieht dem Gegner Schild ab und lädt deinen eigenen.'
          : 'Lasermunition. ' + (a.factor > 1 ? a.factor + '-facher Schaden.' : 'Einfacher Schaden.') + ' Schießt rot, mit LF-3 auf allen Laserplätzen des Schiffs ' + { blue: 'blau', green: 'grün' }[a.full] + '.',
      })),
      ...Object.entries(rockets).map(([id, r]) => ({
        id,
        ...r,
        rocket: true,
        description: 'Rakete. Bis ' + n(r.damage[1]) + ' Schaden, Reichweite ' + r.range + '.',
      })),
    ],
    Engines: group((m) => m.speed || m.shield),
    Extras: group((m) => m.group === 'extras'),
    Booster: Object.entries(boosters).map(([id, b]) => {
      const left = boosterLeft(g.profile, id)
      return {
        id,
        ...b,
        booster: true,
        description: b.text + ' Läuft ' + boosterHours + ' Stunden.' + (left ? ' Noch ' + Math.ceil(left / 3600000) + ' h aktiv.' : ''),
      }
    }),
  }
}
export const isAmmo = (id) => !!ammunition[id] || !!rockets[id]
export function maximum(e, item) {
  const p = e.gear.profile
  if (item.kit && !item.owned) return Number(item.ready && e.gear.profile.uri >= item.price)
  if (item.preview || item.owned || (!item.price && !item.ship)) return 0
  const wallet = item.unit === 'Credits' ? credits(e) : p.uri
  if (item.ship || item.booster) return Number(wallet >= item.price)
  const space = item.rocket
    ? hullOf(e.gear).rockets - Object.values(p.rockets).reduce((a, b) => a + b, 0)
    : isAmmo(item.id)
    ? hullOf(e.gear).ammo - allRounds(e)
    : ['iris', 'flax'].includes(item.id)
      ? Number(e.gear.sets[0].drones.slice(0, normalBays).includes(null))
      : Number(e.gear.inventory.length < 256)
  const most = Math.max(0, Math.min(space, Math.floor(wallet / item.price)))
  return item.price % 1 ? most - (most % 2) : most
}
export function purchase(e, id, n) {
  const item = Object.values(catalogue(e))
    .flat()
    .find((i) => i.id === id)
  if (!item || !Number.isSafeInteger(n) || n < 1 || n > maximum(e, item) || !Number.isInteger(item.price * n)) return false
  const g = e.gear,
    p = g.profile
  if (item.unit === 'Credits') e.spent += item.price * n
  else p.uri -= item.price * n
  if (item.kit) {
    p.parts[id] = Math.max(0, p.parts[id] - droneKit)
    p.fleet[item.kit] = { points: 0, wear: 0 }
    for (const set of g.sets) set.drones[item.kit] = [null, null]
    return true
  }
  if (item.ship) return setShip(e, id)
  if (item.booster) boostFor(p, id, n)
  else if (id === 'ammo') e.ammo += n
  else if (item.rocket) p.rockets[id] += n
  else if (ammunition[id]) p[id] += n
  else if (['iris', 'flax'].includes(id)) {
    const bay = g.sets[0].drones.indexOf(null)
    p.fleet[bay] = { points: 0, wear: 0 }
    for (const set of g.sets) set.drones[bay] = Array(id === 'iris' ? 2 : 1).fill(null)
  } else g.inventory.push({ ...modules[id], type: id, id: g.inventory.length })
  return true
}
