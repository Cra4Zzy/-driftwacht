# blender -b -t 8 -P art/modules.py
# montage assets/hangar/[0-5].png -tile 3x2 -background none -geometry +0+0 -quality 94 assets/hangar/modules.webp
import bpy as b, os, math
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=32
s.cycles.use_denoising=False
s.render.film_transparent=True
s.render.resolution_x=s.render.resolution_y=320
s.render.resolution_percentage=100
s.world=b.data.worlds.new('Dock')
s.world.color=(.2,.26,.4)
def mat(name,c,m=.7,e=0):
 a=b.data.materials.new(name)
 a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*c,1)
 p['Metallic'].default_value=m
 p['Roughness'].default_value=.32
 p['Emission Color'].default_value=(*c,1)
 p['Emission Strength'].default_value=e
 return a
t=mat('Alloy',(.42,.49,.56))
g=mat('Gunmetal',(.06,.085,.12))
d=mat('Carbon',(.012,.02,.026))
br=mat('Copper',(.66,.32,.08))
lights=[mat('Emitter',c,0,5) for c in [(1,.04,.01),(1,.35,.04),(.02,.58,1)]]
def part(x,y,z,a,h,w,m,r=.035,tube=False,angle=0):
 if tube:b.ops.mesh.primitive_cylinder_add(vertices=24,radius=.5,depth=1,rotation=(0,math.pi/2,0))
 else:b.ops.mesh.primitive_cube_add(size=1)
 o=b.context.object
 o.location=(x,y,z)
 b.ops.object.transform_apply(location=False,rotation=True,scale=False)
 o.dimensions=(a,h,w)
 b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.rotation_euler.z=angle
 o.data.materials.append(m)
 edge=o.modifiers.new(' bevel','BEVEL')
 edge.width=r
 edge.segments=3
 o.modifiers.new('Normals','WEIGHTED_NORMAL')
def point(pos):
 o=b.context.object
 o.location=pos
 o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,tint in [((2,-4,6),870,(1,.9,.76)),((-2,4,3),1200,(.59,.78,1)),((4,1,-1),390,(1,.7,.41))]:
 b.ops.object.light_add(type='AREA')
 point(pos)
 l=b.context.object.data
 l.energy=power;l.size=3;l.color=tint
b.ops.object.camera_add()
s.camera=b.context.object
s.camera.data.type='ORTHO'
for i in range(6):
 level=i%3
 light=lights[level]
 for o in list(s.objects):
  if o.type=='MESH':b.data.objects.remove(o,do_unlink=True)
 b.context.view_layer.objects.active=s.camera
 if i<3:
  point((5,-8,5))
  s.camera.data.ortho_scale=4.8
  part(-.9,0,0,2,1.08,.87,g,.16)
  part(-1.65,0,0,.42,1.19,.96,t,.13)
  for side in [-1,1]:
   part(-.76,.55*side,.02,1.2,.18,.61,t,.06)
   for j in range(5):part(-1.19+j*.19,.65*side,.03,.095,.03,.36,d)
   part(-.6,.33*side,.46,1.4,.15,.1,br)
  part(-.6,0,.47,1.37,.25,.07,light)
  for j in range(level+1):
   y=(j-level/2)*.38
   for x,l,r,m in [(.22,.74,.46,g),(.59,.17,.43,br),(1.2,1.2,.28,t),(1.66,.37,.38,g),(1.88,.15,.36,t),(1.97,.05,.27,d),(2.01,.04,.18,light)]:
    part(x,y,0,l,r,r,m,.016,True)
   for k in range(4):part(.75+.16*k,y,0,.065,.33,.33,d,.01,True)
 else:
  point((0,-4,8))
  s.camera.data.ortho_scale=4.6
  part(0,0,0,2.1,1.2,1,g,.28)
  part(.08,0,.39,1.45,.9,.38,t,.16)
  part(.36,0,.6,.77,.52,.11,d)
  part(.42,0,.67,.43,.34,.09,light)
  part(1,0,.03,.52,.59,.56,br,.08,True)
  part(1.28,0,.03,.1,.4,.4,light,.03,True)
  for sign in (-1,1):
   for j in range(level+1):
    y=sign*(.79+j*.48)
    part(-.12,y,0,1.2,.68,.38,d,.08,False,-sign*.3)
    part(.02,y,.2,1.74-j*.21,.46,.34,t,.09,False,-sign*.3)
    part(-.18,y,.38,.9,.14,.08,br,.02,False,-sign*.3)
    part(-.87,y+.2*sign,0,.45,.36,.36,g,.03,True)
    part(-1.1,y+.2*sign,0,.09,.26,.26,light,.02,True)
   part(-.89,sign*.36,.08,.54,.42,.42,g,.03,True)
   part(-1.18,sign*.36,.08,.1,.28,.28,lights[2],.02,True)
 s.render.filepath=os.path.abspath('assets/hangar/'+str(i)+'.png')
 b.ops.render.render(write_still=True)
