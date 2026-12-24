"""Backdrop of sector A-02: a rust-coloured giant with rings in front of a violet dust lane.
python3 art/himmel.py out.png   (planet centre and radius match `scene` in daten.js)"""
import bpy as b, sys, os, numpy as np
from math import pi
W,H=2508,1411;K=W/1672;CX,CY,R=1210*K,400*K,205*K
rng=np.random.default_rng(71)
def noise(scale,octaves=6,gain=.52):
 out=np.zeros((H,W));amp=1;total=0
 for o in range(octaves):
  n=int(scale*2**o);g=rng.random((n*H//W+3,n+3))
  y=np.linspace(0,n*H/W,H);x=np.linspace(0,n,W);i=y.astype(int);j=x.astype(int)
  u=(y-i);v=(x-j);u=(u*u*(3-2*u))[:,None];v=(v*v*(3-2*v))[None]
  g0,g1=g[i],g[i+1]
  out+=amp*((g0[:,j]*(1-v)+g0[:,j+1]*v)*(1-u)+(g1[:,j]*(1-v)+g1[:,j+1]*v)*u)
  total+=amp;amp*=gain
 return out/total
yy,xx=np.mgrid[0:H,0:W]/W
warp=noise(3,5)-.5
lane=np.exp(-((yy-.16-.30*xx+.42*warp)/.105)**2)
a=np.clip(noise(5,8)*1.7-.55,0,1);d=np.clip(noise(9,7)*2-.8,0,1)
fog=lane*a
img=np.zeros((H,W,3))+np.array([3,4,8])/255
for amount,col in [(fog*.62,(.36,.11,.30)),(fog**2*.9,(.75,.27,.22)),(np.clip(lane-.35,0,1)*a**2*.8,(.95,.62,.42)),((1-lane)*np.clip(noise(4,6)-.45,0,1)*.22,(.10,.22,.42))]:
 img+=amount[...,None]*np.array(col)
img*=(1-.62*(lane*d))[...,None]
star=rng.random((H,W))>.99965
for y,x in zip(*np.nonzero(star)):
 p=rng.random()**4;img[y,x]+=.25+.75*p
 if p>.5 and 0<y<H-1 and 0<x<W-1:img[y-1:y+2,x-1:x+2]+=.16*p
# Planet and rings
b.ops.wm.read_factory_settings(use_empty=True);S=b.context.scene
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=48;S.cycles.use_denoising=False
S.render.film_transparent=True;S.render.resolution_x=W;S.render.resolution_y=H;S.view_settings.view_transform='Standard'
S.world=b.data.worlds.new('w');S.world.color=(.004,.005,.01)
def add(o):S.collection.objects.link(o);return o
span=10;u=span/W;pos=((CX-W/2)*u,(H/2-CY)*u)
b.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=R*u,location=(*pos,0));ball=b.context.object
b.ops.object.shade_smooth();ball.rotation_euler=(1.1,.42,0)
m=b.data.materials.new('p');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links.new
P=N['Principled BSDF'];P.inputs['Roughness'].default_value=.85
tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.5,.5,5.5);L(tc.outputs['Object'],mp.inputs[0])
ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.5;ns.inputs['Detail'].default_value=12;ns.inputs['Distortion'].default_value=.9;L(mp.outputs[0],ns.inputs['Vector'])
cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements
for i,(at,col) in enumerate([(.28,(.05,.012,.008)),(.42,(.27,.07,.028)),(.5,(.52,.2,.08)),(.58,(.72,.42,.22)),(.7,(.3,.09,.05))]):
 q=e[i] if i<2 else e.new(at);q.position=at;q.color=(*col,1)
L(ns.outputs[0],cr.inputs[0]);L(cr.outputs[0],P.inputs['Base Color']);ball.data.materials.append(m)
for r0,r1,al in [(1.42,1.62,.5),(1.66,1.95,.72),(1.98,2.06,.3),(2.1,2.22,.42)]:
 n=256;v=[(r*R*u*np.cos(2*pi*i/n),r*R*u*np.sin(2*pi*i/n),0) for r in (r0,r1) for i in range(n)]
 d_=b.data.meshes.new('r');d_.from_pydata(v,[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);o=add(b.data.objects.new('r',d_))
 o.location=(*pos,0);o.rotation_euler=(1.22,.3,.1)
 q=b.data.materials.new('r');q.use_nodes=True;p=q.node_tree.nodes['Principled BSDF'].inputs
 p['Base Color'].default_value=(.8,.55,.38,1);p['Emission Color'].default_value=(.8,.5,.33,1);p['Emission Strength'].default_value=.2;p['Alpha'].default_value=al;p['Roughness'].default_value=1;d_.materials.append(q)
sun=add(b.data.objects.new('s',b.data.lights.new('s','SUN')));sun.data.energy=4.6;sun.data.angle=.01;sun.rotation_euler=(-.55,-1.02,0);sun.data.color=(1,.93,.85)
cam=add(b.data.objects.new('c',b.data.cameras.new('c')));cam.location=(0,0,20);cam.data.type='ORTHO';cam.data.ortho_scale=span;S.camera=cam
tmp=sys.argv[1]+'.planet.png';S.render.filepath=os.path.abspath(tmp);b.ops.render.render(write_still=True)
from PIL import Image
pl=np.asarray(Image.open(tmp).convert('RGBA'))/255.;al=pl[...,3:]
rr=np.hypot(xx*W-CX,yy*W-CY)/R
side=np.clip(.5-(xx*W-CX)/R*.6-(yy*W-CY)/R*.35,0,1)
img=img*(1-al)+pl[...,:3]*al+(np.exp(-np.clip(rr-1,0,9)*22)*(rr>=.995)*side*.42)[...,None]*np.array([1,.55,.35])*(1-al*.6)
Image.fromarray((np.clip(img,0,1)*255).astype('uint8')).save(sys.argv[1]);os.remove(tmp)
