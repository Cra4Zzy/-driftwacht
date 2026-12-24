import { loadShip, drawShip } from '../ship.js?v=109'
import { fittings } from '../fittings.js?v=109'
import { ships, modules, ammunition, rockets, drones, boosters } from '../daten.js?v=109'
// Add a rendered turntable per catalogue id: {url, columns, frames, seconds}.
// Sheets contain equally sized transparent square frames in row-major order.
export const sheets = new Map(
  [...Object.keys(modules), ...Object.keys(ammunition), ...Object.keys(rockets), ...Object.keys(drones), ...Object.keys(boosters)].map((id) => [
    id,
    { url: 'assets/module/' + id + '.webp?v=2', columns: 6, frames: 24, seconds: 10 },
  ]),
)
const hulls = (id) => !!ships[id]?.sprite
for (const id of Object.keys(ships))
  if (ships[id].sprite && id !== 'k2') sheets.set(id, { url: 'assets/ships/buehne-' + id + '.webp?v=2', columns: 6, frames: 24, seconds: 16 })
export function previews(root, gear) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
  let frame,
    last = -Infinity
  const views = Array.from(root.querySelectorAll('canvas[data-model]'), (canvas) => {
    const id = canvas.dataset.model,
      sheet = canvas.closest('button') && ships[id] ? null : sheets.get(id) // cards use the small flight views
    if (!sheet && !hulls(id)) return
    const ctx = canvas.getContext('2d')
    const image = new Image()
    if (sheet) image.src = sheet.url
    const v = {
      id,
      ctx,
      canvas,
      sheet,
      image,
      angle: 0.41,
      spin: !canvas.closest('button') && !reduced,
    }
    canvas.onpointermove = (e) => {
      if (e.buttons && !canvas.closest('button')) {
        v.spin = false
        v.angle = (v.angle + e.movementX / 200 + 10) % 1
        paint(v)
      }
    }
    return v
  }).filter(Boolean)
  function paint({ id, ctx, canvas, sheet, image, angle }) {
    const size = canvas.width
    ctx.clearRect(0, 0, size, size)
    if (sheet) {
      if (!image.naturalWidth) return
      const cell = image.naturalWidth / sheet.columns,
        i = Math.floor(angle * sheet.frames)
      ctx.drawImage(
        image,
        (i % sheet.columns) * cell,
        Math.floor(i / sheet.columns) * cell,
        cell,
        cell,
        0,
        0,
        size,
        size,
      )
    } else {
      const heading = angle * 2 * Math.PI
      const atlas = atlasOf(id)
      // Fill the frame with every hull, whatever its size in space.
      drawShip(ctx, atlas, { heading }, (size * 16) / ships[id].sprite.span, 0)
      if (id === 'k2') fittings(ctx, gear, heading, size, atlas.barrels)
    }
  }
  function rotate(t) {
    if (t - last > 48) {
      for (const v of views)
        if (v.spin) {
          v.angle = (v.angle + 0.05 / (v.sheet?.seconds || 13)) % 1
          paint(v)
        }
      last = t
    }
    frame = requestAnimationFrame(rotate)
  }
  const refresh = () => views.forEach(paint)
  redraw = refresh
  for (const v of views) v.image.onload = refresh
  refresh()
  if (views.some((v) => v.spin)) frame = requestAnimationFrame(rotate)
  return () => {
    cancelAnimationFrame(frame)
    redraw = null
    for (const v of views) v.image.onload = null
  }
}
const cache = new Map()
function atlasOf(id) {
  if (!cache.has(id)) cache.set(id, loadShip(() => redraw?.(), id))
  return cache.get(id)
}
let redraw
