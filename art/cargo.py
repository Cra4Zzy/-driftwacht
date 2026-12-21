# blender -b -t 8 -P art/cargo.py
# montage frames/crate-*.png -background none -tile 12x10 -geometry +0+0 -quality 91 assets/loot/crate.webp
import bpy as b, math, os
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=48
s.cycles.max_bounces=6
s.cycles.use_denoising=False
s.render.use_persistent_data=True
s.render.film_transparent=True
s.render.resolution_x=s.render.resolution_y=224
s.render.resolution_percentage=100
s.render.filepath=os.path.abspath('frames/crate-')
s.world=b.data.worlds.new('Orbit')
s.world.color=(.055,.08,.14)
def finish(name,color,metal=.6,light=0):
 m=b.data.materials.new(name)
 m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*color,1)
 p['Metallic'].default_value=metal
 p['Roughness'].default_value=.16
 p['Emission Color'].default_value=(*color,1)
 p['Emission Strength'].default_value=light
 return m
from mathutils import Vector
import random
rng=random.Random(632)
steel=finish('Platinum',(.66,.77,.94),.94)
bronze=finish('Copper',(.66,.24,.055),.8)
amber=finish('Sunstone',(1,.18,.007),.27,.035)
quartz=finish('Quartz',(.37,.68,1),.1)
spark=finish('Filament',(1,.41,.035),0,4)
for m,alpha in [(amber,.87),(quartz,.74)]:
 p=m.node_tree.nodes.get('Principled BSDF').inputs
 p['Transmission Weight'].default_value=.72
 p['Roughness'].default_value=.064
 p['Alpha'].default_value=alpha
 p['IOR'].default_value=1.48

def pivot():
 b.ops.object.empty_add()
 return b.context.object

def gem(parent,r,mat,loc=(0,0,0)):
 b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=loc)
 o=b.context.object
 o.parent=parent
 for v in o.data.vertices:
  v.co*=rng.uniform(.83,1.1)
 o.data.materials.append(mat)
 return o

def rail(parent,a,z,r,mat):
 v=Vector(z)-Vector(a)
 b.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=v.length,location=Vector(a)+v/2)
 o=b.context.object
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 o.parent=parent
 o.data.materials.append(mat)

core=pivot()
gem(core,.425,amber).scale=(1,.81,1.13)
gem(core,.086,spark)
for i in range(14):
 a=math.tau*i/14
 r=rng.uniform(.49,.69)
 shard=gem(core,rng.uniform(.022,.067),bronze if i%3 else spark,
           (r*math.cos(a),r*math.sin(a),rng.uniform(-.31,.31)))
 shard.scale.z=1.7
pods=[]
for i in range(4):
 pod=pivot()
 pods.append(pod)
 # Hollow chamfered frames leave windows onto the inner mineral.
 gem(pod,.239,quartz)
 gem(pod,.091,spark if i%2 else amber)
 for sign in (-1,1):
  ring=[]
  for j in range(8):
   a=math.tau*(j+.5)/8
   ring.append((.29*math.cos(a),.29*math.sin(a),sign*.193))
  for j,v in enumerate(ring):
   rail(pod,ring[j-1],v,.028 if j%2 else .037,steel if j%2 else bronze)
   if j%2 and sign==1:
    rail(pod,v,(v[0],v[1],-.193),.026,steel)
    gem(pod,.048,steel,v)
b.ops.object.light_add(type='POINT')
l=b.context.object.data
l.energy=3
b.context.object.location=(0,.7,.25)
l.color=(1,.33,.06)
l.shadow_soft_size=.22
for pos,power,tint,size in [((-3,-4,6),920,(1,.92,.82),3),((1,4,3),1300,(.72,.87,1),2),((4,-2,-1),620,(1,.58,.21),1)]:
 b.ops.object.light_add(type='AREA',location=pos)
 o=b.context.object
 o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=power
 o.data.size=size
 o.data.color=tint
b.ops.object.camera_add(location=(0,-5,6))
s.camera=b.context.object
s.camera.rotation_euler=(-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=3.5
s.frame_end=120
for f in range(1,122):
 t=math.tau*(f-1)/120
 core.rotation_euler=(.32*math.sin(t),t,-t)
 core.keyframe_insert('rotation_euler',frame=f)
 for i,pod in enumerate(pods):
  a=t+i*math.pi/2
  r=1.09+.063*math.sin(t*2+i)
  pod.location=(r*math.cos(a),r*math.sin(a),.13*math.cos(2*t+i))
  pod.rotation_euler=(a,t*2+i,t-i)
  pod.keyframe_insert('location',frame=f)
  pod.keyframe_insert('rotation_euler',frame=f)
b.ops.render.render(animation=True)
