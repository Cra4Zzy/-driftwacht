import assert from 'node:assert/strict'
import { sectors, portals, mapArt } from '../star-chart.js'
import { loadGear, saveGear, move, credits, switchSet, stats, setShip } from '../equipment.js'
import { catalogue, maximum, purchase } from '../hangar-catalog.js'
import {
  mission,
  advanceJobs,
  capacity,
  refine,
  upgrade,
  shotPower,
  missionHUD,
} from '../hangar/profile.js'
import { chassis, side, tabs } from '../hangar/views.js'
import { encounter, step, selectTarget, toggleAttack } from '../encounter.js'
const store = new Map()
globalThis.localStorage = { getItem: (k) => store.get(k), setItem: (k, v) => store.set(k, v) }
const e = encounter()
loadGear(e, 'erde')
setShip(e, 'k2')
const g = e.gear,
  p = g.profile
assert.equal(g.inventory.length, 0)
for (const page of tabs)
  for (const section of page === 'Hangar' ? side : page === 'Lab' ? ['Update', 'Refining'] : ['']) {
    const html = chassis(e, { page, section, index: 0, mode: 'Spaceship', job: 0 }, 'erde')
    assert.doesNotMatch(html, /undefined|NaN|Galaxy Gates/)
    assert.match(html, /data-start/)
  }
assert.equal(maximum(e, catalogue(e).Ammunition[0]), 2000)
for (const n of [0, 1.2, -1, 2001, Infinity]) assert.equal(purchase(e, 'ammo', n), false)
assert.ok(purchase(e, 'ammo', 500))
assert.ok(purchase(e, 'lf1', 1))
assert.equal(credits(e), 5000)
assert.equal(stats(g).damage, 0)
assert.ok(move(e, 'store:0', 'lasers:0'))
for (let i = 0; i < 3; i++) assert.ok(mission(p, i))
advanceJobs(e, 'kill', 5)
assert.equal(missionHUD(p).progress, 0)
advanceJobs(e, 0, 8)
advanceJobs(e, 'kill', 6)
advanceJobs(e, 1, 30)
assert.equal(mission(p, 0), false)
assert.equal(e.ammo, 1900)
assert.equal(credits(e), 17000)
assert.equal(p.uri, 30)
assert.ok(purchase(e, 'sab', 20))
p.useSab = true
const mob = e.mobs[0],
  pilot = { x: 14800, y: 5600 }
e.mobs = [mob]
Object.assign(mob, { x: 15060, y: 5600, shield: 400 })
selectTarget(e, mob)
toggleAttack(e, pilot)
step(e, pilot, 0.01, () => 0.1)
assert.equal(p.sab, 19)
step(e, pilot, 0.18, () => 0.1)
assert.equal(mob.shield, 320)
assert.equal(mob.hp, 800)
p.useSab = false
p.hold = [233, 352, 304, 0, 0, 0, 1]
assert.equal(capacity(p, 3), 11)
assert.equal(refine(p, 3, 12), false)
assert.ok(refine(p, 3, 11) && refine(p, 4, 10) && refine(p, 5, 1))
assert.deepEqual(p.hold, [13, 142, 104, 1, 0, 1, 0])
assert.ok(upgrade(p, 3, 'laser', 1))
for (let i = 0; i < 10; i++) assert.equal(shotPower(e, stats(g)), 46)
assert.equal(shotPower(e, stats(g)), 40)
assert.ok(upgrade(p, 5, 'speed', 1))
assert.equal(stats(g).speed, 360)
p.credits += 12000000
p.uri += 30000
assert.ok(purchase(e, 'flax', 1) && purchase(e, 'iris', 1))
assert.ok(move(e, 'lasers:0', 'bay1:1'))
assert.ok(switchSet(e, 1))
assert.ok(move(e, 'store:0', 'bay0:0'))
assert.ok(saveGear(e, 'erde'))
const other = {}
assert.ok(loadGear(other, 'erde'))
assert.equal(stats(other.gear).damage, 40)
assert.deepEqual(other.gear.profile, p)
assert.deepEqual(other.gear.sets[1].drones[1], [null, null])
assert.equal(credits(other), credits(e))
console.log('Hangar, purchases, drones, refining, boosts, SAB and jobs OK')
assert.equal(Object.keys(sectors).length, 12)
assert.equal(portals.length, 16)
const ends = []
for (const [a, b, path, ...pins] of portals) {
  assert.ok(sectors[a] && (!b || sectors[b]))
  assert.match(path, /^M/)
  assert.equal(pins.length, b ? 2 : 1)
  ends.push(...pins.map(([id]) => id))
}
assert.deepEqual(
  ends.sort((a, b) => a - b),
  Array.from({ length: 30 }, (_, i) => i + 1),
)
const svg = mapArt()
assert.equal(svg.match(/data-sector=/g).length, 12)
assert.equal(svg.match(/>J\d+<\/text>/g).length, 30)
store.set('driftwacht.v4.mars', '{')
const broken = {}
assert.equal(loadGear(broken, 'mars'), false)
assert.equal(saveGear(broken, 'mars'), false)
assert.equal(store.get('driftwacht.v4.mars'), '{')
