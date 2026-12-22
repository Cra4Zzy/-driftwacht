export const ores = ['Prometium', 'Endurium', 'Terbium', 'Prometid', 'Duranium', 'Promerium', 'Xenomit']
export const jobs = [
  {
    name: 'First assignment',
    steps: [
      [0, 8],
      ['kill', 6],
    ],
    reward: { xp: 4000, honor: 400, credits: 4000, uri: 10, ammo: 400 },
  },
  { name: 'Streuner patrol', steps: [['kill', 5]], reward: { credits: 4000, uri: 10, xp: 2000 } },
  { name: 'Ore wanted now!', steps: [[1, 30]], reward: { credits: 4000, uri: 10, xp: 4000 } },
]
export function fresh() {
  return {
    ship: 'k2',
    hold: ores.map(() => 0),
    active: {},
    done: [],
    xp: 0,
    credits: 0,
    honor: 0,
    uri: 0,
    sab: 0,
    boost: {},
    useSab: false,
  }
}
export function restore(p) {
  if (!p) return fresh()
  if (p.ship !== undefined && p.ship !== 'k2') throw Error('Unknown hull')
  p.ship ??= 'k2'
  const natural = (n) => Number.isSafeInteger(n) && n >= 0
  if (
    !['credits', 'xp', 'honor', 'sab'].every((k) => natural(p[k])) ||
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
  if (!jobs[id] || p.done.includes(id)) return false
  if (p.active[id]) delete p.active[id]
  else if (Object.keys(p.active).length < 3) p.active[id] = { stage: 0, count: 0 }
  else return false
  return true
}
export function advanceJobs(e, event, n = 1) {
  const p = e.gear.profile
  for (const [id, q] of Object.entries(p.active)) {
    const job = jobs[id],
      [kind, limit] = job.steps[q.stage]
    if (kind !== event) continue
    q.count += n
    if (q.count < limit) continue
    q.count = 0
    if (++q.stage < job.steps.length) continue
    delete p.active[id]
    p.done.push(+id)
    for (const [key, value] of Object.entries(job.reward)) {
      if (key === 'ammo') e.ammo += value
      else p[key] += value
    }
  }
}
export function missionHUD(p) {
  const id = Object.keys(p.active)[0],
    q = p.active[id]
  if (!q) return { job: '', progress: 0, total: 0 }
  const [kind, total] = jobs[id].steps[q.stage]
  return { job: ores[kind] || 'Streuner', progress: q.count, total }
}
export const recipes = { 3: { 0: 20, 1: 10 }, 4: { 1: 10, 2: 20 }, 5: { 3: 10, 4: 10, 6: 1 } }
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
    (!timed && key !== 'laser') ||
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
    laser = key === 'laser'
  if (!b || b.left <= (laser ? 0 : Date.now())) return 1
  return laser ? (b.ore === 3 ? 1.15 : 1.3) : b.ore === 4 ? 1.1 : 1.2
}
export function shotPower(e, load) {
  const p = e.gear.profile,
    b = p?.boost.laser,
    n = Math.min(load.cost, b?.left || 0)
  const damage = load.damage * (1 + (n / load.cost) * (factor(p, 'laser') - 1))
  if (n) b.left -= n
  return Math.round(damage * (p?.useSab ? 2 : 1))
}
export const level = (xp) => Math.max(1, 2 + Math.floor(Math.log2(xp / 10000)))
