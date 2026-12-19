"""Render each flight model on the orbital service cradle in Blender."""
import bpy as b, math as m, os
from mathutils import Vector
from math import sin,cos,pi
op=b.ops
def finish(obj,metal,edge=0):
 obj.data.materials.append(metal)
 if edge:
  bevel=obj.modifiers.new('machined edge','BEVEL')
  bevel.width=edge
  bevel.segments=2
  obj.modifiers.new('normals','WEIGHTED_NORMAL')
def metal(name,color,glow=0):
 a=b.data.materials.new(name);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*color,1)
 p['Metallic'].default_value=.66;p['Roughness'].default_value=.39
 if glow:
  p['Emission Color'].default_value=(*color,1);p['Emission Strength'].default_value=glow
 return a
def rail(a,r,z,w,d,h,mat,offset=0):
 op.mesh.primitive_cube_add(size=1,location=(cos(a)*r-sin(a)*offset,sin(a)*r+cos(a)*offset,z))
 part=b.context.object;part.dimensions=(d,w,h)
 op.object.transform_apply(location=False,rotation=False,scale=True)
 part.rotation_euler.z=a
 finish(part,mat,min(.045,d*.17,h*.21,w*.17))
def disc(r,z,h,mat):
 op.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=h,location=(0,0,z))
 finish(b.context.object,mat,.035)
def aim(o):
 o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
def illuminate(pos,color,power,size):
 op.object.light_add(type='AREA',location=pos)
 o=b.context.object;aim(o);o.data.energy=power;o.data.size=size;o.data.color=color
for k,name in enumerate(['vanguard','spectre','leviathan']):
 op.wm.read_factory_settings(use_empty=True)
 op.import_scene.gltf(filepath=os.path.abspath('assets/'+name+'.glb'))
 op.object.select_all(action='SELECT')
 op.transform.resize(value=([1.13,.97,1.02][k],)*3,center_override=(0,0,0))
 steel=metal('Mo steel',(.155,.19,.22))
 alloy=metal('Alloy',(.33,.38,.43))
 dark=metal('Steel',(.034,.048,.066))
 black=metal('Vent',(.008,.014,.026))
 copper=metal('Pipes',(.37,.14,.044))
 cyan=metal('Work lamps',(.2,.72,1),6)
 amber=metal('Beacon',(1,.23,.015),6)
 yellow=metal('Safeguard',(.74,.37,.025))
 disc(26,-3.3,.5,black)
 for r,z,h,mat in [(9,-2.62,.65,steel),(8.4,-2.20,.36,dark),(7.7,-2.005,.09,alloy),(7.58,-1.94,.09,black),(6.86,-1.85,.1,steel),(6.75,-1.77,.1,dark),(5.5,-1.69,.06,steel),(5.35,-1.62,.1,dark),(3.8,-1.54,.1,black),(3.64,-1.46,.1,steel),(3.45,-1.38,.1,dark)]:
  disc(r,z,h,mat)
 for j in range(48):
  a=j*pi/24
  rail(a,7.23,-1.84,.85,.53,.1,cyan if j%6 in (0,1) else steel)
  rail(a,6.11,-1.68,.74,1.03,.095,steel if j%3==0 else dark)
  rail(a,6.35,-1.615,.3,.06,.05,yellow if j%2==0 else alloy)
  rail(a,8.35,-1.95,1.02,.85,.25,steel)
  rail(a,8.42,-1.77,.71,.47,.14,black)
  rail(a,8.45,-1.68,.48,.12,.06,amber if j%3==0 else copper)
  if j%2==0:
   rail(a,10.5,-2,2.52,2.8,1.6,dark)
   rail(a,10.4,-1.17,2.16,2.3,.22,steel)
   for t in range(6):rail(a,10.1+t*.23,-1.02,1.6,.12,.15,black)
  if j%6==0:
   rail(a,10.5,-.35,1.88,3.8,2.5,dark)
   rail(a,10.45,.95,1.66,3.72,.24,steel)
   rail(a,9.12,1.11,1.46,.6,.23,alloy)
   for t in [-1,1]:
    rail(a,10.55,1.22,.19,2.05,.14,copper,t*.52)
    rail(a,8.49,.12,.24,.18,1.41,cyan,t*.58)
   for t in range(4):rail(a,9.58+t*.33,1.15,.42,.18,.18,black)
   rail(a,9.07,1.25,1.12,.16,.08,amber)
 sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False
 sc.world=b.data.worlds.new('Dock');sc.world.color=(.055,.083,.125)
 illuminate((3.5,6,9),(1,.9,.77),1250,4)
 illuminate((-7,-4,4),(.23,.62,1),1650,4)
 illuminate((6,-6,3),(.95,.33,.13),770,2.5)
 illuminate((-4,7,3),(.57,.74,1),520,3)
 op.object.camera_add(location=(8.8,12,12.4));cam=b.context.object;aim(cam);sc.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=18.9
 sc.render.resolution_x=1440;sc.render.resolution_y=1080
 sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
 sc.render.filepath=os.path.abspath('assets/bay-'+name+'.jpg')
 sc.use_nodes=True;tree=sc.node_tree;tree.nodes.clear()
 src=tree.nodes.new('CompositorNodeRLayers');glare=tree.nodes.new('CompositorNodeGlare')
 glare.glare_type='FOG_GLOW';glare.quality='HIGH';glare.threshold=1.6;glare.size=7
 dest=tree.nodes.new('CompositorNodeComposite')
 tree.links.new(src.outputs['Image'],glare.inputs['Image']);tree.links.new(glare.outputs['Image'],dest.inputs['Image'])
 op.render.render(write_still=True)
