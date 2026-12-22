import { credits, k2, modules } from './equipment.js?v=5'
export function catalogue(e) {
  const bays = e.gear.sets[0].drones
  const count = (n) => bays.filter((row) => row?.length === n).length
  const item = (id, name, price, description, unit = 'Credits') => ({
    id,
    name,
    price,
    description,
    unit,
  })
  return {
    Ships: [{ id: 'k2', name: k2.name, description: 'Battlecruiser' }],
    Drones: [
      item('flax', 'Flax', 100000 * 2 ** count(1), '1 equipment slot'),
      item(
        'iris',
        'Iris',
        [15, 24, 42, 60, 84, 96, 126, 200][count(2)] * 1000 || 0,
        '2 equipment slots',
        'Uridium',
      ),
    ],
    Weapons: [item('lf1', 'LF-1', modules.lf1.price, 'Laser cannon · 40 damage per round')],
    Ammunition: [
      item('ammo', 'LCB-10', 10, 'Low capacity battery · Standard laser ammunition'),
      item(
        'sab',
        'SAB-50',
        1,
        'Shield leech battery · Transfers enemy shield energy to your ship.',
        'Uridium',
      ),
    ],
    Engines: [
      item('engine', 'G3N-7900', 2000, 'Speed +10', 'Uridium'),
      item('shield', 'SG3N-B02', 10000, '10,000 shield · 80% absorption', 'Uridium'),
    ],
    Extras: [item('repair', 'REP-1', 10000, 'Repairs 5,000 hull points per minute while stationary.')],
    Booster: [],
  }
}
export const isAmmo = (id) => ['ammo', 'sab'].includes(id)
export function maximum(e, item) {
  const p = e.gear.profile
  if (!item.price) return 0
  const wallet = item.unit === 'Credits' ? credits(e) : e.kills + p.uri
  const space = isAmmo(item.id)
    ? k2.ammo - e.ammo - p.sab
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
  if (id === 'ammo') e.ammo += n
  else if (id === 'sab') p.sab += n
  else if (['iris', 'flax'].includes(id)) {
    const bay = g.sets[0].drones.indexOf(null)
    for (const set of g.sets) set.drones[bay] = Array(id === 'iris' ? 2 : 1).fill(null)
  } else g.inventory.push({ ...modules[id], type: id, id: g.inventory.length })
  return true
}
