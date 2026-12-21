# blender -b -t 8 -P art/cargo.py
# montage frames/crate-*.png -background none -tile 12x10 -geometry +0+0 -quality 91 assets/loot/crate.webp
import bpy as b, math, os
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=36
s.cycles.max_bounces=2
s.cycles.use_denoising=False
s.render.use_persistent_data=True
s.render.film_transparent=True
s.render.resolution_x=s.render.resolution_y=160
s.render.resolution_percentage=100
s.render.filepath=os.path.abspath('frames/crate-')
s.world=b.data.worlds.new('Orbit')
s.world.color=(.24,.32,.5)
def finish(name,color,metal=.6,light=0):
 m=b.data.materials.new(name)
 m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*color,1)
 p['Metallic'].default_value=metal
 p['Roughness'].default_value=.32
 p['Emission Color'].default_value=(*color,1)
 p['Emission Strength'].default_value=light
 return m
steel=finish('titanium',(.48,.54,.59))
dark=finish('graphite',(.045,.054,.072))
# Four separate tumbling pods, lit from their common centre.
pods=[]
for i in range(4):
 b.ops.object.empty_add()
 pod=b.context.object
 pods.append(pod)
 def part(size,position,mat,bevel):
  b.ops.mesh.primitive_cube_add(size=1,location=position)
  o=b.context.object
  o.parent=pod
  o.dimensions=size
  b.ops.object.transform_apply(location=False,rotation=False,scale=True)
  o.data.materials.append(mat)
  edge=o.modifiers.new('chamfer','BEVEL')
  edge.width=bevel
  edge.segments=2
  o.modifiers.new('normals','WEIGHTED_NORMAL')
 part((.48,.48,.48),(0,0,0),steel,.105)
 for axis in range(3):
  for sign in (-1,1):
   for half,width,mat in [(.239,.24,dark),(.25,.19,steel),(.26,.12,dark)]:
    size=[width]*3
    size[axis]=.024
    pos=[0]*3
    pos[axis]=sign*half
    part(size,pos,mat,.011)
b.ops.object.light_add(type='POINT')
l=b.context.object.data
l.energy=96
l.color=(1,.38,.07)
l.shadow_soft_size=.42
for pos,power,tint in [((-3,-4,6),780,(1,.92,.82)),((1,4,3),470,(.78,.85,1))]:
 b.ops.object.light_add(type='AREA',location=pos)
 o=b.context.object
 o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=power
 o.data.size=4
 o.data.color=tint
b.ops.object.camera_add(location=(0,-7,4))
s.camera=b.context.object
s.camera.rotation_euler=(-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=3.5
s.frame_end=120
for f in range(1,122):
 t=math.tau*(f-1)/120
 for i,pod in enumerate(pods):
  a=t+i*math.pi/2
  pod.location=(math.cos(a),math.sin(a),.44*(-1)**i+.16*math.cos(2*t+i))
  pod.rotation_euler=(a,t*2+i,t-i)
  pod.keyframe_insert('location',frame=f)
  pod.keyframe_insert('rotation_euler',frame=f)
b.ops.render.render(animation=True)
