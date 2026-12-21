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
amber=finish('enamel',(.87,.21,.019),.33)
lamp=finish('beacon',(1,.29,.025),0,7)
b.ops.object.empty_add()
root=b.context.object
def panel(x,y,z,a,d,h,m,r=.025):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
 o=b.context.object
 o.parent=root
 o.dimensions=(a,d,h)
 b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 bevel=o.modifiers.new('edge','BEVEL')
 bevel.width=r
 bevel.segments=3
 o.modifiers.new('normals','WEIGHTED_NORMAL')
panel(0,0,0,2.1,1.52,1.42,dark,.19)
for i in [-1,1]:
 panel(0,0,.68*i,1.45,1.32,.16,amber,.07)
 panel(0,0,.765*i,.67,.87,.04,dark)
 for k in range(-2,3):panel(0,k*.15,.795*i,.52,.064,.03,steel)
 panel(0,.745*i,0,1.48,.13,.92,amber,.065)
 panel(0,.81*i,0,1.23,.06,.42,dark)
 panel(0,.849*i,0,.65,.025,.095,lamp)
 panel(1.038*i,0,0,.12,1.23,1.07,steel,.06)
 panel(1.1*i,0,0,.06,1.03,.86,dark)
 for k in range(-2,3):panel(1.14*i,0,k*.138,.035,.76,.063,amber if k else lamp)
 for j in [-1,1]:
  panel(.79*i,.753*j,0,.25,.23,1.32,steel,.06)
  panel(.79*i,.87*j,0,.13,.02,.65,dark)
  panel(.79*i,0,.735*j,.25,1.54,.18,steel,.035)
  for k in [-1,1]:
   panel(.857*i,.65*j,.614*k,.44,.47,.42,dark,.085)
   panel(.87*i,.697*j,.663*k,.45,.4,.36,steel,.065)
   panel(.87*i,.907*j,.663*k,.24,.025,.089,lamp)
def look(pos):
 o=b.context.object
 o.location=pos
 o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,tint in [((-3,-4,6),680,(1,.91,.75)),((1,4,3),950,(.54,.77,1)),((4,-3,1),170,(.84,.92,1))]:
 b.ops.object.light_add(type='AREA')
 look(pos)
 l=b.context.object.data
 l.energy=power
 l.size=3
 l.color=tint
b.ops.object.camera_add()
look((4,-7,4))
s.camera=b.context.object
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=3.5
s.frame_end=120
for f in range(1,122):
 t=math.tau*(f-1)/120
 root.rotation_euler=(.29*math.sin(t),.19*math.cos(2*t),t)
 root.keyframe_insert('rotation_euler',frame=f)
b.ops.render.render(animation=True)
