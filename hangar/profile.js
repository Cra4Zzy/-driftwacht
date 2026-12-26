import { ores, jobs, recipes, orePrices, level, ships, npcs, ammunition, rockets, boosters, boosterHours } from '../daten.js?v=116'
import { freshFleet } from '../drohnen.js?v=116'
import { droneLevels } from '../daten.js?v=116'
export { ores, jobs, recipes, level }
export function fresh(ship = 'k2') {
  return {
    ship,
    hold: ores.map(() => 0),
    active: {},
    done: [],
    xp: 0,
    credits: 0,
    honor: 0,
    uri: 0,
    mcb25: 0,
    mcb50: 0,
    sab: 0,
    round: 'ammo',
    rockets: { r310: 0, plt26: 0, plt21: 0 },
    rocket: 'r310',
    boost: {},
    booster: {},
    fleet: freshFleet(),
    parts: { apis: 0, zeus: 0 },
  }
}
export function restore(p) {
  if (!p) return fresh()
  p.ship ??= 'k2'
  if (!Object.hasOwn(ships, p.ship)) throw Error('Unknown hull')
  // Fields added after the first release.
  p.mcb25 ??= 0
  p.mcb50 ??= 0
  p.round ??= p.useSab ? 'sab' : 'ammo'
  p.rockets ??= { r310: 0, plt26: 0, plt21: 0 }
  p.rocket ??= 'r310'
  p.booster ??= {}
  p.fleet ??= freshFleet()
  p.parts ??= { apis: 0, zeus: 0 }
  delete p.useSab
  const natural = (n) => Number.isSafeInteger(n) && n >= 0
  if (
    !['credits', 'xp', 'honor', 'sab', 'mcb25', 'mcb50'].every((k) => natural(p[k])) ||
    !Array.isArray(p.fleet) || p.fleet.length !== 10 ||
    !p.fleet.every((d) => natural(d?.points) && d.points <= droneLevels.at(-1) && natural(d.wear) && d.wear < 100) ||
    !natural(p.parts.apis) || !natural(p.parts.zeus) ||
    !ammunition[p.round] ||
    !rockets[p.rocket] ||
    !Object.keys(rockets).every((k) => natural(p.rockets[k])) ||
    !Number.isSafeInteger(p.uri) ||
    !Array.isArray(p.hold) ||
    p.hold.length !== 7 ||
    !p.hold.every(natural) ||
    !Array.isArray(p.done) ||
    !p.done.every((i) => natural(i) && jobs[i]) ||
    !p.active ||
    !p.boost
  )
    throw Error('Profile')
  for (const [id, q] of Object.entries(p.active))
    if (!natural(+id) || !jobs[id]?.steps[q.stage] || !natural(q.count)) throw Error('Mission')
  for (const [key, until] of Object.entries(p.booster)) if (!boosters[key] || !natural(until)) throw Error('Booster')
  for (const [key, b] of Object.entries(p.boost))
    if (
      !['laser', 'rocket', 'speed', 'shield'].includes(key) ||
      ![3, 4, 5].includes(b.ore) ||
      !natural(b.left)
    )
      throw Error('Boost')
  return p
}
export function mission(p, id) {
  if (!jobs[id] || p.done.includes(id) || level(p.xp) < jobs[id].level) return false
  if (p.active[id]) delete p.active[id]
  else if (Object.keys(p.active).length < 3) p.active[id] = { stage: 0, count: 0 }
  else return false
  return true
}
export function advanceJobs(e, event, n = 1) {
  const p = e.gear.profile,
    finished = []
  for (const [id, q] of Object.entries(p.active)) {
    const job = jobs[id],
      [kind, limit] = job.steps[q.stage]
    if (kind !== event) continue
    q.count += n
    if (q.count < limit) continue
    q.count = 0
    if (++q.stage < job.steps.length) continue
    delete p.active[id]
    if (!job.repeat) p.done.push(+id)
    for (const [key, value] of Object.entries(job.reward)) {
      if (key === 'ammo') e.ammo += value
      else p[key] += value
    }
    finished.push(job.name)
  }
  return finished
}
// Waypoints of courier jobs, one after the other.
export function visit(e, pilot, unit) {
  const reached = []
  for (const [id, q] of Object.entries(e.gear.profile.active)) {
    const job = jobs[id]
    if (job.steps[q.stage][0] !== 'visit' || job.sector !== pilot.sector) continue
    const [x, y] = job.points[q.count]
    if (Math.hypot(pilot.x - x * unit, pilot.y - y * unit) < 350) reached.push(...advanceJobs(e, 'visit'), x + '/' + y)
  }
  return reached
}
export const waypoint = (p, sector) => {
  for (const [id, q] of Object.entries(p.active)) {
    const job = jobs[id]
    if (job.steps[q.stage][0] === 'visit' && job.sector === sector) return job.points[q.count]
  }
}
export const stepText = ([kind], job) =>
  kind === 'visit'
    ? 'Wegpunkte auf ' + job.sector
    : ores[kind]
      ? ores[kind] + ' sammeln'
      : npcs[kind === 'kill' ? 'streuner' : kind].name + ' zerstören'
// Every active job with all of its steps, for the flight display.
export const journal = (p) =>
  Object.entries(p.active).map(([id, q]) => ({
    name: jobs[id].name,
    steps: jobs[id].steps.map((s, i) => ({
      text: stepText(s, jobs[id]),
      count: i < q.stage ? s[1] : i === q.stage ? q.count : 0,
      total: s[1],
      now: i === q.stage,
    })),
  }))
export function sell(p, id, n) {
  if (!orePrices[id] || !Number.isSafeInteger(n) || n < 1 || n > p.hold[id]) return false
  p.hold[id] -= n
  p.credits += n * orePrices[id]
  return true
}
export function capacity(p, id) {
  return Math.min(...Object.entries(recipes[id]).map(([i, n]) => Math.floor(p.hold[i] / n)))
}
export function refine(p, id, n) {
  if (!Number.isSafeInteger(n) || n < 1 || !recipes[id] || n > capacity(p, id)) return false
  for (const [i, count] of Object.entries(recipes[id])) p.hold[i] -= n * count
  p.hold[id] += n
  return true
}
export function upgrade(p, id, key, n, now = Date.now()) {
  const timed = ['speed', 'shield'].includes(key)
  if (
    !(timed ? [4, 5] : [3, 5]).includes(id) ||
    (!timed && !['laser', 'rocket'].includes(key)) ||
    !Number.isSafeInteger(n) ||
    n <= 0 ||
    n > p.hold[id]
  )
    return false
  const old = p.boost[key],
    base = timed ? now : 0
  const left = Math.max(base, old?.left || 0)
  if ((left > base && old.ore !== id) || (!timed && left + 10 * n > 1000)) return false
  p.hold[id] -= n
  p.boost[key] = { ore: id, left: left + n * (timed ? 600000 : 10) }
  return true
}
export function factor(p, key) {
  const b = p?.boost[key],
    laser = key === 'laser' || key === 'rocket'
  if (!b || b.left <= (laser ? 0 : Date.now())) return 1
  return laser ? (b.ore === 3 ? 1.15 : 1.3) : b.ore === 4 ? 1.1 : 1.2
}
export const boosterLeft = (p, id, now = Date.now()) => Math.max(0, (p?.booster?.[id] || 0) - now)
export const boosted = (p, id) => (boosterLeft(p, id) ? boosters[id].factor : 1)
export function boostFor(p, id, n = 1, now = Date.now()) {
  p.booster[id] = Math.max(now, p.booster[id] || 0) + n * boosterHours * 3600000
}
export function shotPower(e, load) {
  const p = e.gear.profile,
    b = p?.boost.laser,
    n = Math.min(load.cost, b?.left || 0)
  const damage = load.damage * (1 + (n / load.cost) * (factor(p, 'laser') - 1))
  if (n) b.left -= n
  return Math.round(damage * ammunition[p?.round || 'ammo'].factor * boosted(p, 'b-schaden'))
}
