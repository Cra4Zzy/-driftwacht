import { credits, hullOf, setShip } from './equipment.js?v=103'
import { ships, modules, ammunition, drones } from './daten.js?v=103'
const n = (value) => value.toLocaleString('de-DE')
const many = (count, word) => count + ' ' + word + (count === 1 ? '' : 's')
const blurb = (m) =>
  m.damage
    ? 'Laser cannon · ' + m.damage + ' damage per round'
    : m.speed
      ? 'Speed +' + m.speed
      : m.shield
        ? n(m.shield) + ' shield · ' + m.absorb * 100 + '% absorption'
        : 'Repairs ' + n(m.repair) + ' hull points per minute while stationary.'
const group = (test) =>
  Object.entries(modules)
    .filter(([, m]) => test(m))
    .map(([id, m]) => ({ id, name: m.name, price: m.price, unit: m.unit, description: blurb(m) }))
export function catalogue(e) {
  const g = e.gear,
    bays = g.sets[0].drones
  const drone = (id) => {
    const d = drones[id],
      owned = bays.filter((row) => row?.length === d.slots).length
    return {
      id,
      name: d.name,
      price: d.prices[owned] || 0,
      unit: d.unit,
      description: d.slots + ' equipment slot' + (d.slots > 1 ? 's' : ''),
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
        n(s.hull) + ' hull · speed ' + s.speed + ' · ' + many(s.lasers, 'laser') + ' · ' + many(s.generators, 'generator') +
        ' · ' + many(s.extras, 'extra') + ' · cargo ' + n(s.cargo),
    })),
    Drones: [drone('flax'), drone('iris')],
    Weapons: group((m) => m.damage),
    Ammunition: [
      { id: 'ammo', ...ammunition.ammo, description: 'Low capacity battery · Standard laser ammunition' },
      {
        id: 'sab',
        ...ammunition.sab,
        description: 'Shield leech battery · Transfers enemy shield energy to your ship.',
      },
    ],
    Engines: group((m) => m.speed || m.shield),
    Extras: group((m) => m.repair),
    Booster: [],
  }
}
export const isAmmo = (id) => ['ammo', 'sab'].includes(id)
export function maximum(e, item) {
  const p = e.gear.profile
  if (item.preview || item.owned || (!item.price && !item.ship)) return 0
  const wallet = item.unit === 'Credits' ? credits(e) : p.uri
  if (item.ship) return Number(wallet >= item.price)
  const space = isAmmo(item.id)
    ? hullOf(e.gear).ammo - e.ammo - p.sab
    : ['iris', 'flax'].includes(item.id)
      ? Number(e.gear.sets[0].drones.includes(null))
      : Number(e.gear.inventory.length < 256)
  return Math.max(0, Math.min(space, Math.floor(wallet / item.price)))
}
export function purchase(e, id, n) {
  const item = Object.values(catalogue(e))
    .flat()
    .find((i) => i.id === id)
  if (!item || !Number.isSafeInteger(n) || n < 1 || n > maximum(e, item)) return false
  const g = e.gear,
    p = g.profile
  if (item.unit === 'Credits') e.spent += item.price * n
  else p.uri -= item.price * n
  if (item.ship) return setShip(e, id)
  if (id === 'ammo') e.ammo += n
  else if (id === 'sab') p.sab += n
  else if (['iris', 'flax'].includes(id)) {
    const bay = g.sets[0].drones.indexOf(null)
    for (const set of g.sets) set.drones[bay] = Array(id === 'iris' ? 2 : 1).fill(null)
  } else g.inventory.push({ ...modules[id], type: id, id: g.inventory.length })
  return true
}
