import { loadShip, drawShip } from '../ship.js?v=7'
import { fittings } from '../fittings.js?v=4'
// Add a rendered turntable per catalogue id: {url, columns, frames, seconds}.
// Sheets contain equally sized transparent square frames in row-major order.
export const sheets = new Map()
export function previews(root, gear) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
  let frame,
    last = -Infinity
  const views = Array.from(root.querySelectorAll('canvas[data-model]'), (canvas) => {
    const id = canvas.dataset.model,
      sheet = sheets.get(id)
    if (!sheet && id !== 'k2') return
    const ctx = canvas.getContext('2d')
    const image = new Image()
    if (sheet) image.src = sheet.url
    const v = {
      ctx,
      canvas,
      sheet,
      image,
      angle: 0.41,
      spin: !canvas.closest('[data-start]') && !reduced,
    }
    canvas.onpointermove = (e) => {
      if (e.buttons && !canvas.closest('[data-start]')) {
        v.spin = false
        v.angle = (v.angle + e.movementX / 200 + 10) % 1
        paint(v)
      }
    }
    return v
  }).filter(Boolean)
  function paint({ ctx, canvas, sheet, image, angle }) {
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
      drawShip(ctx, atlas, { heading }, size, 0)
      fittings(ctx, gear, heading, size, atlas.barrels)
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
  const atlas = (cache ??= loadShip(() => redraw?.()))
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
let cache, redraw
