"""Streuner turntable with the K2 orthographic light rig (Blender 4.3)."""
import bpy as b, sys, os, numpy as np
from math import pi, cos, sin, sqrt
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=int(os.getenv("SAMPLES",18))
S.render.use_persistent_data=True
S.cycles.max_bounces=1
S.cycles.diffuse_bounces=0
S.cycles.glossy_bounces=1
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=int(os.getenv("SIZE",864))
S.view_settings.view_transform='Standard'
S.view_settings.exposure=-.54
S.world=b.data.worlds.new('space')
S.world.color=(.175,.17,.18)
def link(o):
 S.collection.objects.link(o)
 return o
root=link(b.data.objects.new('ship',None))
def mat(name,rgb,metal=.72,rough=.32,light=0):
 m=b.data.materials.new(name);m.use_nodes=True
 nodes=m.node_tree.nodes
 p=nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*rgb,1)
 p['Metallic'].default_value=metal;p['Roughness'].default_value=rough
 if light:
  p['Emission Color'].default_value=(*rgb,1)
  p['Emission Strength'].default_value=light
 else:
  tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=11
  tex.inputs['Detail'].default_value=3
  coord=nodes.new('ShaderNodeTexCoord')
  L=m.node_tree.links.new
  L(coord.outputs['Object'],tex.inputs['Vector'])
  mix=nodes.new('ShaderNodeMixRGB')
  mix.inputs[1].default_value=(*[c*.36 for c in rgb],1)
  mix.inputs[2].default_value=(*[c*1.52 for c in rgb],1)
  L(tex.outputs['Fac'],mix.inputs[0])
  ao=nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.58;ao.samples=3
  L(mix.outputs[0],ao.inputs['Color']);L(ao.outputs['Color'],p['Base Color'])
  bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.011
  L(tex.outputs['Fac'],bump.inputs['Height']);L(bump.outputs['Normal'],p['Normal'])
 return m
iron=mat('Gunmetal',(.073,.071,.082),.63,.37)
coal=mat('Recess',(.021,.019,.023),.58,.46)
olive=mat('Field paint',(.156,.151,.105),.31,.59)
drab=mat('Dark olive',(.104,.098,.067),.45,.54)
steel=mat('Steel',(.169,.171,.19),.73,.34)
alu=mat('Alloy',(.51,.505,.556),.71,.265)
rim=mat('Polished edge',(.66,.66,.69),.83,.19)
gold=mat('Fittings',(.42,.33,.15),.62,.31)
glass=mat('Glass',(.029,.026,.025),.73,.19)
light=mat('Navigation light',(1,.955,.81),light=2)
parts={}
def solid(rows,material,caps=True):
 verts,faces=parts.setdefault(material,([],[]))
 n=len(rows[0]);k=len(verts)
 for row in rows:verts.extend(row)
 if caps:faces.append(tuple(range(k+n-1,k-1,-1)))
 for row in rows[1:]:
  for j in range(n):
   a=k+j;c=k+(j+1)%n
   faces.append((a,c,c+n,a+n))
  k+=n
 if caps:faces.append(tuple(range(k,k+n)))
def pipe(p,q,r,m,n=10,r2=None):
 d=(Vector(q)-Vector(p)).normalized()
 u=d.orthogonal().normalized();w=d.cross(u)
 ring=[cos(2*pi*j/n)*u+sin(2*pi*j/n)*w for j in range(n)]
 solid([[Vector(pt)+t*rad for t in ring] for pt,rad in [(p,r),(q,r if r2 is None else r2)]],m)
def rod(x0,x1,y,z,r,m,r2=None,n=10):
 pipe((x0,y,z),(x1,y,z),r,m,n,r2)
def plate(points,z,h,m,bevel=.024):
 # Raised chamfered lip on both wings.
 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))<0:points=points[::-1]
 cx,cy=np.mean(points,axis=0)
 solid([[(cx+(x-cx)*s,cy+(y-cy)*s,H) for x,y in points] for s,H in [(1,z),(1,z+h-bevel),(.91,z+h)]],m)
def block(x,y,z,l,w,h,m):
 plate([(x-l/2,y-w/2),(x+l/2,y-w/2),(x+l/2,y+w/2),(x-l/2,y+w/2)],z-h/2,h,m,min(.025,h*.33))

ship=link(b.data.objects.new('Streuner',None))
ship.parent=root
ship.rotation_euler.z=pi/2
ship.location.y=-.32
red=mat('Oxide red',(.5,.041,.067),.64,.26)
wine=mat('Lacquered piping',(.285,.028,.04),.73,.27)
sand=mat('Titanium olive',(.356,.347,.261),.62,.38)
edge=mat('Buffed lips',(.52,.49,.39),.72,.24)
void=mat('Intake',(.006,.006,.008),.32,.56)
hot=mat('Throat',(.96,.18,.035),light=3)
def section(x,w,h,z,n=32,p=.73):
 def power(v):return np.sign(v)*abs(v)**p
 return [(x,w*power(cos(j*2*pi/n)),z+h*power(sin(j*2*pi/n))) for j in range(n)]
def body(rows,m,p=.73):
 solid([section(*row,p=p) for row in rows],m)
def skin(rows,a,c,m):
 solid([section(*row)[a:c+1] for row in rows],m,False)
def ring(a,c,y,z,r,m,end=None):
 rod(a,c,y,z,r,m,r if end is None else end,n=32)
# Upper shell and lower keel. White metal bands wrap around the nose.
body([(-3.78,.74,.36,.33),(-3.5,.87,.49,.28),(-1.3,1,.69,.14),(1.54,1.02,.68,.08),(3.86,.81,.65,-.23),(4.5,.76,.53,-.42)],iron)
body([(-3.64,.46,.23,.69),(-3.13,.91,.36,.72),(-1.5,1.17,.54,.87),(.28,1.26,.7,.88),(1.64,1.19,.74,.81),(2.6,1.03,.62,.7),(3.22,.73,.47,.56),(3.42,.45,.28,.47)],sand)
top=[(-3.63,.47,.24,.698),(-3.13,.92,.37,.73),(-1.5,1.18,.55,.88),(.28,1.27,.71,.89),(1.64,1.20,.75,.82),(2.6,1.04,.63,.71),(3.22,.74,.48,.57),(3.42,.46,.29,.48)]
skin(top,6,10,coal)
for a in [5,10]:skin(top,a,a+1,iron)
for x,w,h,z in [top[2],top[4]]:
 skin([(x-.025,w+.014,h+.017,z),(x+.025,w+.014,h+.017,z)],1,15,steel)
body([(-2.2,.62,.46,-.56),(-1.68,.78,.62,-.52),(1.6,.88,.57,-.6),(3.44,.77,.48,-.64)],drab)
nose=[(2.89,.83,.68,-.34),(3.45,.89,.86,-.29),(4.54,.88,.86,-.29),(4.88,.8,.82,-.31),(5.16,.65,.68,-.35),(5.34,.4,.49,-.41),(5.38,.2,.26,-.43)]
body(nose,red,.73)
skin([(x,w+.018,h+.018,z) for x,w,h,z in nose],7,9,sand)
for a in [0,14,16,30]:skin([(x,w+.02,h+.02,z) for x,w,h,z in nose],a,a+2,sand)
body([(4.28,.906,.883,-.29),(4.44,.905,.883,-.29)],sand)
body([(3.1,.934,.88,-.29),(3.48,.93,.89,-.29)],sand)
for s in [-1,1]:
 # Paired red pressure cells, transfer hoses and flange collars.
 for z in [-.74,.35]:
  y=s*.89
  for a,c,r,t,m in [(.15,.55,.16,.28,iron),(.55,.92,.28,.355,wine),(.92,1.42,.355,.37,red),(1.42,1.76,.37,.32,wine),(1.76,1.97,.32,.28,iron),(1.97,2.52,.28,.4,wine),(2.52,2.97,.4,.4,red),(2.97,3.3,.4,.3,wine)]:
   ring(a,c,y,z,r,m,t)
  for a,r in [(.88,.365),(1.42,.38),(1.86,.32),(2.59,.43),(3.04,.41)]:
   ring(a,a+.078,y,z,r,iron)
   ring(a+.015,a+.036,y,z,r+.016,edge)
  ring(3.3,3.36,y,z,.29,iron);ring(3.36,3.4,y,z,.18,coal)
  for i in range(6):
   t=2*pi*i/6
   ring(3.36,3.39,y+.234*cos(t),z+.234*sin(t),.029,edge)
 pipe((.58,s*.93,.25),(-.22,s*1.14,.28),.135,coal)
 pipe((-.22,s*1.14,.28),(-1.7,s*1.14,.78),.14,iron)
 pipe((-1.7,s*1.14,.78),(-2.82,s*1.87,1.03),.17,coal)
 # Arch over the aft pair.
 pipe((-2.64,.58*s,1.94),(-2.64,1.4*s,1.14),.20,coal)
 pipe((-2.64,.42*s,1.95),(-2.64,1.97*s,1.72),.13,wine)
 plate([(-3.57,0),(-2.13,0),(-2.46,2.33*s),(-3.32,2.18*s)],1.74,.18,wine)
 for j in range(4):block(-2.94+.16*j,s*.77,1.94,.09,.61,.038,steel)
 for back in [False,True]:
  x,y,z=(-3.07,2.77*s,1.04) if back else (2.24,2.67*s,-.62)
  pipe((x,0,z),(x,y,z),.33,iron)
  pipe((x-.48,0,z),(x-.48,y,z),.20,wine)
  # Four barrel housings with ribbed jackets and a recessed grille.
  ring(x-1.42,x-1.25,y,z,.92,iron,1.08)
  ring(x-1.25,x+1.12,y,z,1.08,sand,1.13)
  for a,r,m in [(-1.24,1.104,edge),(-1.15,1.12,steel),(-.79,1.11,olive),(.58,1.136,olive),(.9,1.15,iron),(1,1.152,edge)]:
   ring(x+a,x+a+.068,y,z,r,m)
  for j in range(24):
   t=2*pi*j/24
   def band(start,end,r,m,arc=.235):
    solid([[(x+i,y+v*cos(t+d),z+v*sin(t+d)) for d,v in [(0,r-.04),(0,r),(arc,r),(arc,r-.04)]] for i in [start,end]],m)
   band(1.066,1.18,1.158,rim if j%3 else sand)
   band(-1.34,-1.23,1.068,steel)
   if j%4==0:band(-.7,.54,1.134,olive,.034)
  ring(x+1.12,x+1.187,y,z,1.053,iron)
  ring(x+1.187,x+1.19,y,z,.98,void)
  for i in range(-4,5):
   u=i*.203
   h=sqrt(.94**2-u*u)
   block(x+1.21,y+u,z,.09,.055,h*2,steel)
   if i<=0:block(x+1.244,y,z+u,.09,h*2,.036,steel)
  ring(x-1.51,x-1.4,y,z,.85,steel)
  ring(x-1.56,x-1.51,y,z,.76,coal)
  ring(x-1.6,x-1.55,y,z,.63,wine)
  ring(x-1.62,x-1.6,y,z,.53,iron)
  ring(x-1.64,x-1.62,y,z,.31,hot)
  ring(x-1.65,x-1.64,y,z,.234,coal)
  plate([(x-1.08,y+.86*s),(x-.6,y+1.62*s),(x+.16,y+1.65*s),(x+.99,y+.92*s)],z-.1,.22,sand)
  block(x-.38,y+1.49*s,z+.12,.42,.122,.046,wine)
  block(x-.18,y+1.49*s,z+.142,.106,.08,.048,light)
  for i in range(4):block(x-.36+i*.145,y,z+1.113,.079,.53,.06,iron)
  block(x+.15,y,z+1.15,.077,.47,.052,rim)
block(-2.88,0,1.95,1.28,.64,.14,iron)
block(-2.81,0,2.03,1.16,.37,.082,red)
for m,(verts,faces) in parts.items():
 data=b.data.meshes.new(m.name)
 data.from_pydata(verts,[],faces)
 data.update()
 obj=link(b.data.objects.new(m.name,data))
 obj.parent=ship;data.materials.append(m)
cam=link(b.data.objects.new('camera',b.data.cameras.new('ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=14
cam.location=(0,-sqrt(51),7);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-5,3,8),465,3,(1,.968,.905)),((1,-7,4),440,3,(.88,.89,1)),((3,7,2),340,2,(1,.97,.925)),((0,-2,8),180,2,(1,1,1))]:
 l=link(b.data.objects.new('softbox',b.data.lights.new('key','AREA')))
 l.location=pos;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
 l.data.energy=power;l.data.size=size;l.data.color=col
if os.getenv('BLEND_OUT'):
 root.rotation_euler.z=-2*pi*39/64
 S.render.filepath='//Streuner.png'
 b.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'],compress=True)
for i in list(map(int,args[1:])) or range(64):
 root.rotation_euler.z=-2*pi*i/64
 S.render.filepath=os.path.join(os.path.abspath(args[0]),'%02d.png'%i)
 b.ops.render.render(write_still=True)
