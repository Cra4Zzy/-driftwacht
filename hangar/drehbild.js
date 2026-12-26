// Turns a ship that exists only as printed views without ghosting. Every point travels
// from one view to the next (ways from art/goliath-drehung.py) instead of cross-fading.
const vs = `#version 300 es
in vec2 p;out vec2 at;void main(){at=p;gl_Position=vec4(p,0.,1.);}`
const fs = `#version 300 es
precision highp float;in vec2 at;out vec4 color;uniform sampler2D from,to,ways;uniform float t,view,STEP,proj;
vec2 turn(vec2 q,float a){q.y/=proj;q=mat2(cos(a),-sin(a),sin(a),cos(a))*q;q.y*=proj;return q;}
vec2 rest(vec2 q){vec2 c=clamp(q*.5+.5,.006,.994);return (texture(ways,(vec2(mod(view,8.),floor(view/8.))+c)/8.).rg*255.-128.)/6./384.;}
void main(){ // x right, y down, -1 to 1; the ways are kept half way between two views
 vec2 q=vec2(at.x,-at.y),mid=turn(q,(t-.5)*STEP),f=rest(mid);
 vec4 a=texture(from,turn(mid-f*t,.5*STEP)*.5+.5),b=texture(to,turn(mid+f*(1.-t),-.5*STEP)*.5+.5);
 color=mix(a,b,smoothstep(.32,.68,t));}`
let gl, at, surface, tex, holder
function setup() {
  if (gl !== undefined) return gl
  surface = document.createElement('canvas')
  gl = surface.getContext('webgl2', { alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true })
  if (!gl) return (gl = null)
  surface.addEventListener('webglcontextlost', () => (gl = undefined))
  const p = gl.createProgram()
  for (const [kind, text] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const s = gl.createShader(kind)
    gl.shaderSource(s, text)
    gl.compileShader(s)
    gl.attachShader(p, s)
  }
  gl.linkProgram(p)
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return (gl = null)
  gl.useProgram(p)
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
  const place = gl.getAttribLocation(p, 'p')
  gl.enableVertexAttribArray(place)
  gl.vertexAttribPointer(place, 2, gl.FLOAT, false, 0, 0)
  at = Object.fromEntries(['from', 'to', 'ways', 't', 'view', 'STEP', 'proj'].map((n) => [n, gl.getUniformLocation(p, n)]))
  tex = [0, 1, 2].map(() => gl.createTexture())
  return gl
}
function load(slot, image, smooth) {
  gl.activeTexture(gl.TEXTURE0 + slot)
  gl.bindTexture(gl.TEXTURE_2D, tex[slot])
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, smooth)
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE)
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image)
  if (smooth) gl.generateMipmap(gl.TEXTURE_2D)
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, smooth ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR)
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
}
// print(i) returns a canvas with view i, stamp changes when the prints do.
// count: views per round, proj: foreshortening of the ground in the prints.
export function turntable(print, ways, count = 64, proj = 0.7) {
  let shown = '', fresh
  const me = {}
  return (ctx, angle, size, stamp) => {
    const pos = (((angle % 1) + 1) % 1) * count,
      i = Math.floor(pos) % count
    if (!ways.naturalWidth || !setup()) return void ctx.drawImage(print(Math.round(pos) % count), 0, 0, size, size)
    const key = i + ' ' + stamp
    // The textures are shared by all turntables of the page.
    if (shown !== key || fresh !== gl || holder !== me) {
      load(0, print(i), true)
      load(1, print((i + 1) % count), true)
      if (fresh !== gl || holder !== me) load(2, ways, false)
      holder = me
      shown = key
      fresh = gl
    }
    if (surface.width !== size) surface.width = surface.height = size
    gl.viewport(0, 0, size, size)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    ;['from', 'to', 'ways'].forEach((n, k) => {
      gl.activeTexture(gl.TEXTURE0 + k)
      gl.bindTexture(gl.TEXTURE_2D, tex[k])
      gl.uniform1i(at[n], k)
    })
    gl.uniform1f(at.t, pos - Math.floor(pos))
    gl.uniform1f(at.view, i)
    gl.uniform1f(at.STEP, (2 * Math.PI) / count)
    gl.uniform1f(at.proj, proj)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
    ctx.drawImage(surface, 0, 0)
  }
}
