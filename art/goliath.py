"""Driftwacht Goliath. Run with Blender 4.3 in background mode, -- output_directory [frame ...]."""
import bpy as b, sys, os
from math import sin,cos,pi,radians
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=24
S.cycles.max_bounces=3
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=832
S.view_settings.look='AgX - Medium High Contrast'
S.world=b.data.worlds.new('sky')
S.world.color=(.16,.18,.23)
def link(o):
 S.collection.objects.link(o)
 return o
root=link(b.data.objects.new('ship',None))
def mat(name,rgb,metal=.72,rough=.32,light=0):
 m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*rgb,1)
 p['Metallic'].default_value=metal;p['Roughness'].default_value=rough
 if light:
  p['Emission Color'].default_value=(*rgb,1)
  p['Emission Strength'].default_value=light
 elif metal>.4:
  nodes=m.node_tree.nodes
  tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=19
  bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.012
  m.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height'])
  m.node_tree.links.new(bump.outputs['Normal'],p['Normal'])
 return m
iron=mat('Gunmetal',(.055,.051,.046))
shell=mat('Worn titanium',(.218,.194,.154))
rim=mat('Nickel',(.62,.6,.54),.83,.24)
black=mat('Carbon',(.022,.024,.029),.4)
bronze=mat('Brass',(.4,.22,.07))
glass=mat('Cockpit',(.006,.019,.028),.48,.13)
lamp=mat('Beacon',(1,.35,.045),.1,.23,4)
blue=mat('Ion',(.25,.68,1),.1,.28,5)
def mesh(points,faces,m,bevel=.03):
 d=b.data.meshes.new(m.name);d.from_pydata(points,[],faces);d.update()
 o=link(b.data.objects.new(m.name,d));o.parent=root;d.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Edges','BEVEL');mod.width=bevel;mod.segments=2
  mod.harden_normals=True
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def slab(poly,z,h,m,bv=.035):
 n=len(poly)
 if sum(x*poly[(i+1)%n][1]-y*poly[(i+1)%n][0] for i,(x,y) in enumerate(poly))<0:poly=poly[::-1]
 return mesh([(x,y,z+k*h/2) for k in (-1,1) for x,y in poly],
 [list(reversed(range(n))),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,bv)
def box(x,y,z,a,d,h,m,bv=.035):
 slab([(x+a*u/2,y+d*v/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],z,h,m,bv)
def pipe(x,y,z,r,length,m,end=None,vertical=False):
 n=16
 pts=[]
 for k,rad in [(-1,r),(1,r if end is None else end)]:
  for i in range(n):
   u,v=rad*cos(2*pi*i/n),rad*sin(2*pi*i/n)
   pts.append((x+u,y+v,z+k*length/2) if vertical else (x+u,y+k*length/2,z-v))
 mesh(pts,[list(reversed(range(n))),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,min(.021,length*.15,r*.15))
def hull(rows,m):
 pts=[]
 for y,w,z,h in rows:
  for a,c in [(-.68,1),(.68,1),(1,.42),(1,-.53),(.64,-1),(-.64,-1),(-1,-.53),(-1,.42)]:
   pts.append((a*w,y,z+h*c))
 j=len(pts)-8
 mesh(pts,[list(reversed(range(8))),list(range(j,j+8))]+[(k+i,k+(i+1)%8,k+(i+1)%8+8,k+i+8) for k in range(0,j,8) for i in range(8)],m,.043)
hull([(-3.92,.48,0,.4),(-3,.77,0,.58),(-1.5,.57,0,.51),(-.52,1,0,.4),(.45,.63,0,.48),(1.6,.43,.01,.35),(2.2,.32,.01,.22)],iron)
hull([(-3.59,.46,.39,.19),(-2.87,.52,.52,.4),(-2.1,.38,.48,.32),(-1.55,.29,.45,.17)],shell)
hull([(-2.25,.25,.68,.12),(-1.56,.39,.59,.35),(-.78,.31,.52,.23),(-.62,.16,.44,.1)],black)
hull([(-2.02,.16,.84,.08),(-1.53,.29,.79,.19),(-.89,.23,.69,.1)],glass)
hull([(-.73,.54,.31,.22),(.08,.51,.51,.26),(.5,.31,.38,.21),(1.69,.2,.3,.11)],shell)
for y in [-3.61,-3.38,-3.15,-2.92,-2.69]:
 box(0,y,.93-abs(y+2.92)*.46,.57,.11,.08,iron,.02)
for y in [.65,.88,1.11,1.34]:box(0,y,.6-(y-.65)*.22,.42,.12,.08,iron)
for y,r,l,m in [(-3.95,.49,.7,black),(-4.04,.53,.18,rim),(-4.29,.43,.29,iron),(-4.44,.36,.06,blue),(2.12,.29,.58,black),(2.37,.28,.14,rim),(2.8,.115,.9,iron),(3.25,.14,.12,rim),(3.49,.065,.46,black)]:
 pipe(0,y,0,r,l,m)
for s in (-1,1):
 def wing(poly,z,h,m,bv=.035):slab([(x*s,y) for x,y in poly],z,h,m,bv)
 # Horseshoe prow with separate forged segments, recessed mechanical rim.
 box(1.63*s,.05,.05,1.48,.33,.29,iron)
 box(1.32*s,.05,.23,.39,.45,.17,shell)
 for j in range(3):box(s*(1.56+j*.14),.05,.207,.059,.36,.078,rim,.012)
 def arc(a,c,inner,outer,z,h,m):
  def path(radius):
   return [(radius*sin(radians(t)),2.21-radius*cos(radians(t))) for t in (a+(c-a)*i/12 for i in range(13))]
  wing(path(outer)+path(inner)[::-1],z,h,m,.028)
 arc(0,149,1.74,2.38,0,.42,black)
 arc(3,146,1.7,1.83,.11,.39,rim)
 arc(12,135,2.26,2.43,.04,.45,iron)
 for a,c in [(4,35),(36,67),(68,101),(102,130),(131,149)]:
  arc(a,c,1.85,2.35,.2,.32,shell if a!=68 else iron)
  arc(a+1,c-1,2.31,2.39,.31,.12,rim)
  for t in [a+5,c-5]:
   pipe(s*2.08*sin(radians(t)),2.21-2.08*cos(radians(t)),.38,.074,.06,black,vertical=True)
 wing([(1.82,3.54),(1.67,3.94),(.83,4.29),(.34,4.33),(.96,3.88),(1.24,3.48)],.06,.36,iron)
 wing([(1.75,3.52),(1.5,3.95),(.5,4.29),(1.36,3.52)],.27,.12,shell)
 wing([(2.04,1.25),(1.87,1.68),(1.16,1.89),(1.64,1.22)],.02,.26,iron)
 # Wing spar and aft crescent.
 wing([(.39,-.08),(1.21,.04),(2.48,-1.69),(3.46,-2.49),(3.38,-3.31),(3.01,-3.62),(2.71,-2.93),(1.71,-2.18),(.37,-2.27)],-.19,.48,black)
 wing([(.45,-.29),(1.03,-.33),(2.44,-1.91),(1.56,-1.78),(.48,-1.37)],.08,.24,iron)
 wing([(.65,-1.31),(1.55,-1.43),(2.52,-1.84),(3.44,-2.47),(3.36,-3.24),(3.05,-3.86),(2.73,-2.91),(1.62,-2.27),(.51,-2.39)],.12,.43,shell,.087)
 wing([(2.47,-1.9),(3.38,-2.47),(3.31,-3.1),(2.85,-2.72)],.35,.12,rim)
 wing([(.89,-1.39),(1.53,-1.53),(2.38,-1.91),(2.15,-1.93),(1.29,-1.75)],.35,.08,iron)
 # Long outrigger barrels and segmented joints.
 for x,y,r,l,m in [(3.12,-.21,.061,4.74,black),(3.12,-1.65,.115,1.24,iron),(3.12,-.98,.11,.16,rim),(3.12,.3,.041,2.36,rim),(3.12,1.66,.111,.81,iron),(3.12,2.08,.09,.19,rim),(2.31,.11,.24,.93,iron),(2.31,.48,.2,.19,rim),(.64,-2.39,.24,2.13,black),(.64,-2.81,.26,.74,iron),(.64,-1.89,.22,.64,rim),(.64,-1.17,.145,.83,iron)]:
  pipe(s*x,y,.18 if x>1 else .36,r,l,m)
 wing([(1.45,.03),(2.37,.98),(3.19,.67),(3.19,.24),(1.82,-.42)],.02,.27,iron)
 wing([(2.36,.41),(2.62,.81),(3.11,.59),(3.08,.36)],.2,.12,shell)
 for x,y,z in [(2.33,.18,.43),(3.08,-2.49,.45),(.61,-2.56,.65),(.83,-.25,.42)]:
  pipe(s*x,y,z,.158,.09,black,vertical=True)
  pipe(s*x,y,z+.05,.106,.064,bronze,vertical=True)
  pipe(s*x,y,z+.086,.052,.025,lamp,vertical=True)
 for i in range(5):box(s*.84,-3.24+i*.16,.41,.13,.073,.28,shell,.014)
 for i in range(3):box(s*(1.12+.18*i),-.77-.15*i,.25,.125,.51,.11,rim,.018)
 box(s*.4,-.17,.74,.1,.54,.095,rim)
 pipe(s*.38,-3.55,.4,.083,.9,rim)
cam=link(b.data.objects.new('camera',b.data.cameras.new('ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=11.6
cam.location=(0,-6,9);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-6,3,7),1160,4,(1,.93,.8)),((6,-4,4),355,4,(.68,.78,1)),((2,6,2),820,3,(.86,.94,1)),((-4,-5,1),280,3,(1,.84,.69))]:
 l=link(b.data.objects.new('softbox',b.data.lights.new('key','AREA')))
 l.location=pos;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
 l.data.energy=power;l.data.size=size;l.data.color=col
for i in list(map(int,args[1:])) or range(64):
 root.rotation_euler.z=-2*pi*i/64
 S.render.filepath=os.path.join(os.path.abspath(args[0]),'%02d.png'%i)
 b.ops.render.render(write_still=True)
