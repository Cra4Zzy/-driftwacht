// Draws the models of assets/modelle with WebGL 2. One hidden canvas serves every view.
// The hangar uses it live, art/bild.cjs uses it to print the flight sprites and pictures.
// Axes: x forward, y side, z up. The camera is orthographic, `proj` is the ground foreshortening.
const vertex = `#version 300 es
layout(location=0) in vec4 pos;layout(location=1) in vec4 nrm;layout(location=2) in vec2 info;
uniform mat4 view;uniform mat3 turn;uniform mat4 sun;uniform float unit;
out vec3 vP,vN,vW;out vec4 vS;out float vA;flat out int vM;
void main(){vP=pos.xyz*unit;vN=nrm.xyz;vW=turn*vP;vS=sun*vec4(vW,1.);vA=info.y/255.;vM=int(info.x);gl_Position=view*vec4(vW,1.);}`
const depthOnly = `#version 300 es
precision mediump float;void main(){}`
const fragment = `#version 300 es
precision highp float;precision highp sampler3D;precision highp sampler2DShadow;
in vec3 vP,vN,vW;in vec4 vS;in float vA;flat in int vM;out vec4 color;
uniform mat3 turn;uniform vec3 eye;uniform sampler3D noise;uniform sampler2DShadow shade;
uniform vec4 base[19];uniform vec4 kind[19];uniform float glowOnly,time,grain,expo;
const vec3 KEY=normalize(vec3(-.5,-.22,.84)),RIM=normalize(vec3(.62,.72,.3)),FILL=normalize(vec3(.75,-.6,.28));
float hash(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 p){return texture(noise,p).r;}
float ggx(vec3 n,vec3 v,vec3 l,float r){vec3 h=normalize(v+l);float a=r*r,a2=a*a,nh=max(dot(n,h),0.),nl=max(dot(n,l),0.),nv=max(dot(n,v),.05);
 float d=nh*nh*(a2-1.)+1.,k=(r+1.)*(r+1.)/8.;return min(a2/(3.1416*d*d)*nl/(4.*(nl*(1.-k)+k)*(nv*(1.-k)+k)),22.);}
float strip(float x,float at,float w,float r){float s=w+r*.55;float d=(x-at)/s;return exp(-d*d)*w/s;}
// A dark dock with long light tubes. Polished parts mirror them.
vec3 room(vec3 d,float r){
 float up=d.z,side=atan(d.x,d.y);
 vec3 c=vec3(.010,.011,.014)+vec3(.05,.054,.066)*smoothstep(-.35,.95,up);
 c+=vec3(2.3,2.25,2.15)*strip(up,.86,.05,r)+vec3(.8,.95,1.25)*strip(up,.26,.035,r)*(.35+.65*smoothstep(-.6,.8,sin(side*2.+.7)));
 c+=vec3(.75,.55,.36)*strip(up,-.42,.07,r)*.35;
 return c;}
void main(){
 vec4 b=base[vM],k=kind[vM]; // k: metal, roughness, plate size, wear
 vec3 n=normalize(vN);
 if(b.a>0.){ // light sources: white hot where they face the viewer
  float f=max(dot(normalize(turn*n),eye),0.);float key=max(dot(normalize(turn*n),KEY),0.);vec3 hot=mix(b.rgb,vec3(1),.42*pow(f,3.)+.16*key);
  vec3 e=hot*b.a*(.34+.34*f+.3*key);color=vec4(e/(1.+e*.42),1.);return;}
 if(glowOnly>.5){color=vec4(0,0,0,1);return;}
 vec3 q=vP*grain;float big=n3(q*.09+.13),mid=n3(q*.37+.4),fine=n3(q*1.7+.7),grit=n3(q*4.3+.2);
 vec3 a=abs(n);vec2 uv=a.z>a.x&&a.z>a.y?q.xy:a.y>a.x?q.xz:q.yz;
 vec3 rgb=b.rgb*(.74+.52*(big*.4+mid*.6));float rough=k.y+(mid-.5)*.18+(fine-.5)*.16,metal=k.x,seam=0.,tone=1.,lit=0.;
 if(k.z>0.){
  vec2 cell=uv/vec2(k.z*2.3,k.z);float row=floor(cell.y);cell.x+=hash(vec3(row,3.,7.))*3.;
  float col=floor(cell.x);float h=hash(vec3(col,row,float(vM)));
  vec2 f=fract(cell),sz=vec2(k.z*2.3,k.z);
  if(h>.52){f.x=fract(f.x*2.);sz.x*=.5;h=fract(h*7.+floor(cell.x*2.)*.37);} else if(h<.2){f.y=fract(f.y*2.);sz.y*=.5;h=fract(h*9.+floor(cell.y*2.)*.41);}
  vec2 e=min(f,1.-f)*sz;float d=min(min(e.x,e.y),h>.36?(e.x+e.y)*.7071-.045/grain:9.),w=max(fwidth(uv.x)+fwidth(uv.y),.004)*.6;
  float t=.0026/grain;seam=(1.-smoothstep(t,t+w*1.5,d));lit=smoothstep(t,t*1.6+w,d)*(1.-smoothstep(t*2.4+w,t*3.+w*2.,d))*step(f.y,.5)*.8;
  tone=.84+.3*h;
  vec2 rv=abs(e-.055);float dots=length(vec2(d-.032/grain,abs(fract(max(e.x,e.y)/.09*grain)-.5)*.09/grain));
  lit+=(1.-smoothstep(.004/grain,.007/grain+w,dots))*.5*step(.5,h);
 }
 vec3 spark=vec3(0);
 if(vM==16){float w=fwidth(uv.x+uv.y)*3.+.01,x=fract((uv.x+uv.y)*3.2*grain);rgb=mix(rgb,vec3(.012),smoothstep(.5-w,.5+w,x)*(1.-smoothstep(1.-w,1.,x)));}
 if(vM==17){ // printed lanes, some of them live
  vec2 g=uv*14.*grain,id=floor(g),f=fract(g)-.5;float h=hash(vec3(id,3.)),w=fwidth(g.x)+fwidth(g.y),bend=h<.35?abs(f.y):h<.62?abs(f.x):h<.82?abs(length(f-vec2(.5))-.5):abs(length(f+vec2(.5))-.5);
  float lane=1.-smoothstep(.06,.09+w,bend),pad=(1.-smoothstep(.15,.19+w,length(f)))*step(.74,hash(vec3(id,9.)));float on=max(lane,pad)*(1.-smoothstep(.35,1.2,w));
  rgb=mix(rgb,vec3(.20,.12,.05),on*.7);metal=mix(metal,.9,on);spark=base[11].rgb*on*(step(.4,hash(vec3(floor(id/3.),5.)))*1.5+.12);}
 if(vM==18){vec2 g=uv*15.*grain;g.x+=mod(floor(g.y),2.)*.5;float w=fwidth(g.x)+fwidth(g.y);float hole=1.-smoothstep(.27,.33+w,length(fract(g)-.5));rgb*=1.-.93*hole*(1.-smoothstep(.8,2.,w));}
 rgb*=tone;
 // Chips on ridges, scratches along the plates, soot in the corners.
 float worn=k.w*(.55+.9*smoothstep(.35,.75,big));
 float chip=smoothstep(.735-.09*worn,.765-.09*worn,fine*.5+grit*.5)*step(.01,k.w);
 float scr=smoothstep(.69,.74,n3(vec3(q.x*.16,q.y*3.7,q.z*3.7)+.31))*worn*.6;
 chip=clamp(chip+scr*.5,0.,1.);
 rgb=mix(rgb,vec3(.36,.355,.37),chip*.75);metal=mix(metal,.95,chip);rough=mix(rough,.3,chip*.7);
 float soot=smoothstep(.30,.78,vA+(mid-.5)*.35);rgb*=mix(.2,1.,soot);
 float rust=smoothstep(.60,.74,big*.4+fine*.35+grit*.25)*k.w*k.w*1.6*(1.-chip);rgb=mix(rgb,vec3(.13,.052,.022)*(.6+fine),min(.8,rust));rough=mix(rough,.8,rust);metal*=1.-rust*.8;
 float oil=smoothstep(.56,.72,n3(vec3(q.x*.9,q.y*.9,q.z*.16)+.55))*step(.01,k.w)*.62;rgb=mix(rgb,vec3(.016,.014,.012),oil*(1.-chip));rough=mix(rough,.34,oil*.6);
 rgb=mix(rgb,rgb*.22,seam*.8);rough=mix(rough,.8,seam);
 vec3 g=vec3(n3(q*1.7+vec3(.712,.7,.7)),n3(q*1.7+vec3(.7,.712,.7)),n3(q*1.7+vec3(.7,.7,.712)))-fine;
 vec3 N=normalize(turn*(n-g*(.25+.75*k.y)));
 rough=clamp(rough,.13,.95);
 vec3 s=vS.xyz*.5+.5;float lightIn=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)lightIn+=texture(shade,vec3(s.xy+vec2(i,j)*.0006,s.z-.0022));
 lightIn/=9.;
 vec3 f0=mix(vec3(.05),rgb*1.45,metal),dif=rgb*(1.-metal*.85);
 float ao=mix(.05,1.,vA*vA);
 vec3 R=reflect(-eye,N);float fres=pow(1.-max(dot(N,eye),0.),5.);
 vec3 c=dif*(vec3(2.7,2.62,2.5)*max(dot(N,KEY),0.)*lightIn+vec3(.34,.40,.50)*max(dot(N,RIM),0.)*ao+vec3(.3,.27,.25)*max(dot(N,FILL),0.)*ao+vec3(.07,.075,.095)*ao);
 c+=f0*(vec3(3.6,3.5,3.35)*ggx(N,eye,KEY,rough)*lightIn+vec3(1.4,1.55,1.85)*ggx(N,eye,RIM,rough)*ao+vec3(.9,.8,.7)*ggx(N,eye,FILL,rough)*ao);
 c+=(f0+(1.-rough)*fres*.6)*room(R,rough)*2.1*ao;
 c+=f0*lit*.55*(.3+lightIn);
 c+=spark*(.5+.5*vA);c*=expo*.92;c=mix(c,c*c*1.35,.28);c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 color=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.);
}`

let gl, surface, main, dark, tile, shadow, target
const loaded = new Map(),
  SHADOW = 2048
function program(vs, fs) {
  const p = gl.createProgram()
  for (const [type, src] of [
    [gl.VERTEX_SHADER, vs],
    [gl.FRAGMENT_SHADER, fs],
  ]) {
    const s = gl.createShader(type)
    gl.shaderSource(s, src)
    gl.compileShader(s)
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s))
    gl.attachShader(p, s)
  }
  gl.linkProgram(p)
  const at = {}
  for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
    const n = gl.getActiveUniform(p, i).name
    at[n.replace('[0]', '')] = gl.getUniformLocation(p, n)
  }
  return { p, at }
}
function setup() {
  if (gl !== undefined) return gl
  surface = document.createElement('canvas')
  surface.addEventListener('webglcontextlost', () => {
    gl = undefined
    for (const m of loaded.values()) m.array = null
  })
  gl = surface.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true, preserveDrawingBuffer: true })
  if (!gl || typeof DecompressionStream === 'undefined') return (gl = null)
  main = program(vertex, fragment)
  dark = program(vertex, depthOnly)
  // Tileable value noise, four octaves, always the same.
  const N = 64,
    data = new Uint8Array(N ** 3),
    sum = new Float32Array(N ** 3)
  let seed = 7
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
  for (let o = 0, cells = 8, amp = 1; o < 4; o++, cells *= 2, amp *= 0.55) {
    const grid = Float32Array.from({ length: cells ** 3 }, rnd),
      step = cells / N
    const axis = Array.from({ length: N }, (_, i) => {
      const t = i * step,
        a = Math.floor(t),
        f = t - a
      return [a, (a + 1) % cells, f * f * (3 - 2 * f)]
    })
    let k = 0
    for (const [z0, z1, fz] of axis)
      for (const [y0, y1, fy] of axis)
        for (const [x0, x1, fx] of axis) {
          const g = (x, y, z) => grid[(z * cells + y) * cells + x]
          const e = (y, z) => g(x0, y, z) + (g(x1, y, z) - g(x0, y, z)) * fx
          const a = e(y0, z0) + (e(y1, z0) - e(y0, z0)) * fy,
            b = e(y0, z1) + (e(y1, z1) - e(y0, z1)) * fy
          sum[k++] += (a + (b - a) * fz - 0.5) * amp
        }
  }
  for (let i = 0; i < data.length; i++) data[i] = Math.max(0, Math.min(255, (sum[i] * 0.62 + 0.5) * 255))
  tile = gl.createTexture()
  gl.bindTexture(gl.TEXTURE_3D, tile)
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1)
  gl.texImage3D(gl.TEXTURE_3D, 0, gl.R8, N, N, N, 0, gl.RED, gl.UNSIGNED_BYTE, data)
  gl.generateMipmap(gl.TEXTURE_3D)
  gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
  shadow = gl.createTexture()
  gl.bindTexture(gl.TEXTURE_2D, shadow)
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SHADOW, SHADOW)
  for (const [k, v] of [
    [gl.TEXTURE_MIN_FILTER, gl.LINEAR],
    [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
    [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE],
    [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],
    [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
  ])
    gl.texParameteri(gl.TEXTURE_2D, k, v)
  target = gl.createFramebuffer()
  gl.bindFramebuffer(gl.FRAMEBUFFER, target)
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shadow, 0)
  gl.bindFramebuffer(gl.FRAMEBUFFER, null)
  return gl
}
// File: gzip of [uint32 header length][header JSON][vertices, 16 bytes each][indices].
async function read(url) {
  const r = await fetch(url)
  if (!r.ok) throw Error(url)
  const raw = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
  const n = new DataView(raw).getUint32(0, true),
    head = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 4, n)))
  const at = 4 + n,
    split = at + head.vertices * 16
  return { ...head, vertexData: raw.slice(at, split), indexData: raw.slice(split) }
}
export function model(id, ready) {
  let m = loaded.get(id)
  if (!m) {
    if (!setup()) return null
    m = { waiting: new Set() }
    loaded.set(id, m)
    read('assets/modelle/' + id + '.bin?v=3').then(
      (d) => {
        Object.assign(m, d)
        for (const f of m.waiting) f()
        m.waiting.clear()
      },
      () => {
        m.failed = true
        for (const f of m.waiting) f()
      },
    )
  }
  if (!m.vertexData && !m.failed && ready) m.waiting.add(ready)
  return m
}
function upload(m) {
  if (m.array) return
  m.array = gl.createVertexArray()
  gl.bindVertexArray(m.array)
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
  gl.bufferData(gl.ARRAY_BUFFER, m.vertexData, gl.STATIC_DRAW)
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer())
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.indexData, gl.STATIC_DRAW)
  gl.enableVertexAttribArray(0)
  gl.vertexAttribPointer(0, 4, gl.SHORT, true, 16, 0)
  gl.enableVertexAttribArray(1)
  gl.vertexAttribPointer(1, 4, gl.BYTE, true, 16, 8)
  gl.enableVertexAttribArray(2)
  gl.vertexAttribPointer(2, 2, gl.UNSIGNED_BYTE, false, 16, 12)
}
const norm = (v) => {
  const l = Math.hypot(...v)
  return v.map((x) => x / l)
}
// angle: heading in turns, 0 points away from the viewer and grows clockwise.
// show: names of the weapon groups to draw with the bare hull, all when left out.
// only: draw just these groups, hidden where the hull stands in front of them.
export function render(m, { angle = 0, proj = 0.5, size = 512, span, glow = false, expo = 1, show, only }) {
  if (!m?.vertexData || !setup()) return null
  upload(m)
  if (surface.width !== size || surface.height !== size) surface.width = surface.height = size
  const a = Math.PI / 2 - angle * 2 * Math.PI,
    c = Math.cos(a),
    s = Math.sin(a),
    up = Math.sqrt(1 - proj * proj),
    R = m.radius * 1.75,
    mid = (m.high + m.low) / 2,
    // Without a span the model fills the frame from every side.
    half = span ? span / 2 : 1.04 * Math.max(m.flat, m.flat * proj + (m.high - mid) * up)
  // Column major. World: x right, y away, z up.
  const turn = [c, s, 0, -s, c, 0, 0, 0, 1],
    cz = span ? 0 : mid
  const view = [1 / half, 0, 0, 0, 0, proj / half, up / R / 2, 0, 0, up / half, -proj / R / 2, 0, 0, (-cz * up) / half, 0, 1]
  const L = norm([-0.5, -0.22, 0.84]),
    U = norm([L[1], -L[0], 0]),
    V = [L[1] * U[2] - L[2] * U[1], L[2] * U[0] - L[0] * U[2], L[0] * U[1] - L[1] * U[0]]
  const sun = [U[0] / R, V[0] / R, -L[0] / R, 0, U[1] / R, V[1] / R, -L[1] / R, 0, U[2] / R, V[2] / R, -L[2] / R, 0, 0, 0, 0, 1]
  gl.bindVertexArray(m.array)
  gl.enable(gl.DEPTH_TEST)
  const type = m.wide ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT
  const bytes = m.wide ? 4 : 2,
    groups = m.groups || { '': [0, m.indices] },
    ranges = (names) => (names ? names.map((n) => groups[n]).filter(Boolean) : [[0, m.indices]]),
    draw = (list) => list.forEach(([start, count]) => gl.drawElements(gl.TRIANGLES, count, type, start * bytes)),
    seen = ranges(only || (show && ['', ...show]))
  const common = ({ p, at }) => {
    gl.useProgram(p)
    gl.uniformMatrix3fv(at.turn, false, turn)
    gl.uniform1f(at.unit, m.unit)
  }
  if (!glow) {
    gl.bindFramebuffer(gl.FRAMEBUFFER, target)
    gl.viewport(0, 0, SHADOW, SHADOW)
    gl.clear(gl.DEPTH_BUFFER_BIT)
    common(dark)
    gl.uniformMatrix4fv(dark.at.view, false, sun)
    draw(only ? ranges(['', ...only]) : seen)
    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
  }
  gl.viewport(0, 0, size, size)
  gl.clearColor(0, 0, 0, 0)
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
  common(main)
  const { at } = main
  gl.uniformMatrix4fv(at.view, false, view)
  gl.uniformMatrix4fv(at.sun, false, sun)
  gl.uniform3f(at.eye, 0, -up, proj)
  gl.uniform4fv(at.base, m.base)
  gl.uniform4fv(at.kind, m.kind)
  gl.uniform1f(at.glowOnly, glow ? 1 : 0)
  gl.uniform1f(at.grain, m.grain)
  gl.uniform1f(at.expo, expo)
  gl.activeTexture(gl.TEXTURE0)
  gl.bindTexture(gl.TEXTURE_3D, tile)
  gl.uniform1i(at.noise, 0)
  gl.activeTexture(gl.TEXTURE1)
  gl.bindTexture(gl.TEXTURE_2D, shadow)
  gl.uniform1i(at.shade, 1)
  if (only) {
    gl.colorMask(false, false, false, false)
    draw(ranges(['']))
    gl.colorMask(true, true, true, true)
  }
  draw(seen)
  return surface
}
// Paints a model with soft light around its lamps onto a 2D canvas.
let soft
export function paint(ctx, m, size, options) {
  const over = options.over || 1,
    big = Math.min(4096, Math.round(size * over))
  const image = render(m, { ...options, size: big })
  if (!image) return false
  ctx.imageSmoothingEnabled = true
  ctx.imageSmoothingQuality = 'high'
  ctx.drawImage(image, 0, 0, size, size)
  if (m.glows) {
    soft ||= [document.createElement('canvas'), document.createElement('canvas')]
    const image2 = render(m, { ...options, size: Math.min(512, size), glow: true })
    let from = image2
    ctx.save()
    ctx.globalCompositeOperation = 'lighter'
    for (const [i, part] of [5, 14].entries()) {
      const c = soft[i],
        w = Math.max(8, Math.round(size / part / 1.6))
      c.width = c.height = w
      const g = c.getContext('2d', { willReadFrequently: true })
      g.imageSmoothingQuality = 'high'
      g.drawImage(from, 0, 0, w, w)
      from = c
      // Black pixels would still add coverage. Turn brightness into opacity.
      const px = g.getImageData(0, 0, w, w)
      for (let k = 0; k < px.data.length; k += 4) {
        const v = Math.max(px.data[k], px.data[k + 1], px.data[k + 2]),
          al = px.data[k + 3] / 255
        for (let j = 0; j < 3 && v; j++) px.data[k + j] = (px.data[k + j] * 255) / v
        px.data[k + 3] = v * al
      }
      g.putImageData(px, 0, 0)
      ctx.globalAlpha = i ? 0.34 : 0.3
      ctx.drawImage(c, 0, 0, size, size)
    }
    ctx.restore()
  }
  return true
}
