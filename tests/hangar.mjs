import assert from 'node:assert/strict'
import { routes, mapArt } from '../star-chart.js'
import { sectors, jobs } from '../daten.js'
import { loadGear, saveGear, move, credits, switchSet, stats, setShip } from '../equipment.js'
import { catalogue, maximum, purchase } from '../hangar-catalog.js'
import {
  mission,
  advanceJobs,
  capacity,
  refine,
  upgrade,
  shotPower,
  journal,
} from '../hangar/profile.js'
import { chassis, tabs as pages, side as sections } from '../hangar/views.js'
import { encounter, step, selectTarget, toggleAttack } from '../encounter.js'
const store = new Map()
globalThis.localStorage = { getItem: (k) => store.get(k), setItem: (k, v) => store.set(k, v) }
const e = encounter()
loadGear(e, 'erde')
setShip(e, 'k2')
e.gear.inventory = []
for (const set of e.gear.sets) for (const k of ['lasers', 'generators', 'extras']) set[k].fill(null)
e.pilotShield = 0
const g = e.gear,
  p = g.profile
p.uri = 0
assert.equal(g.inventory.length, 0)
for (const page of Object.keys(pages))
  for (const section of page === 'Hangar' ? Object.keys(sections) : [''])
    for (const mode of ['Ship', 'Spaceship', 'Drones']) {
      const html = chassis(e, { page, section, index: 0, mode, job: 0, amount: 100 }, 'erde')
      assert.doesNotMatch(html, /undefined|NaN|\[object/)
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
assert.equal(journal(p)[0].steps[0].count, 0)
advanceJobs(e, 0, 8)
advanceJobs(e, 'kill', 6)
advanceJobs(e, 1, 30)
assert.equal(mission(p, 0), false)
assert.equal(e.ammo, 1900)
assert.equal(credits(e), 17000)
assert.equal(p.uri, 30)
assert.ok(purchase(e, 'sab', 20))
p.round = 'sab'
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
p.round = 'ammo'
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
// Boosters add up in time and raise shield, damage and rewards.
const before = stats(g).shield
p.uri += 50000
assert.equal(maximum(e, catalogue(e).Booster[0]), 1)
const plain = shotPower(e, { cost: 1, damage: 100 })
for (const id of ['b-schaden', 'b-schaden', 'b-schild', 'b-ep']) assert.ok(purchase(e, id, 1))
assert.ok(p.booster['b-schaden'] - Date.now() > 19 * 3600000)
assert.equal(shotPower(e, { cost: 1, damage: 100 }), Math.round(plain * 1.1))
assert.equal(stats(g).shield, Math.round(before * 1.25))
console.log('Hangar, purchases, drones, refining, boosts, SAB and jobs OK')
assert.deepEqual(routes(), [['A-01', 'A-02']])
for (const id of Object.keys(sectors)) assert.match(mapArt(id), new RegExp('class="here"[^]*' + id))
store.set('driftwacht.v4.mars', '{')
const broken = {}
assert.equal(loadGear(broken, 'mars'), false)
assert.equal(saveGear(broken, 'mars'), false)
assert.equal(store.get('driftwacht.v4.mars'), '{')
