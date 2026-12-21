"""Driftwacht Goliath. Run with Blender 4.3 in background mode, -- output_directory [frame ...]."""
import bpy as b, sys, os
from math import pi

args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=20
S.cycles.max_bounces=3
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=832
S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-.72
S.world=b.data.worlds.new('sky')
S.world.color=(.115,.135,.17)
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
  tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=90
  bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.075;bump.inputs['Distance'].default_value=.012
  m.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height'])
  m.node_tree.links.new(bump.outputs['Normal'],p['Normal'])
 return m
# The STL is private. Coordinates in the coating masks use the original model space.
b.ops.wm.stl_import(filepath=os.path.abspath(os.environ['GOLIATH_STL']))
ship=b.context.object
assert len(ship.data.polygons)==1468406
ship.parent=root
ship.rotation_euler.z=pi/2
ship.location=(0,.5314,-.4)
b.ops.object.shade_smooth_by_angle(angle=.54)
hull=mat('K2 titanium',(.24,.25,.27),.79,.315)
ship.data.materials.append(hull)
tree=hull.node_tree
def node(t):return tree.nodes.new('ShaderNode'+t)
def put(value,dest):
 if isinstance(value,(int,float,tuple)):dest.default_value=value
 else:tree.links.new(value,dest)
def op(mode,a,b=0):
 n=node('Math');n.operation=mode
 put(a,n.inputs[0]);put(b,n.inputs[1])
 return n.outputs[0]
def inside(v,lo,hi):return op('MULTIPLY',op('GREATER_THAN',v,lo),op('LESS_THAN',v,hi))
def mix(a,c,mask):
 n=node('MixRGB')
 for i,val in enumerate((mask,a,c)):put(val,n.inputs[i])
 return n.outputs[0]
def both(*items):
 value=items[0]
 for it in items[1:]:value=op('MULTIPLY',value,it)
 return value
coord=node('SeparateXYZ');put(node('TexCoord').outputs['Object'],coord.inputs[0])
x,y,z=coord.outputs
y=op('ABSOLUTE',y)
dark=(.029,.034,.045,1);steel=(.19,.205,.226,1);silver=(.42,.432,.45,1)
color=steel
def coat(mask,c):
 global color
 color=mix(color,c,mask)
# Reinforced crescent and silver leading edge.
r=op('SQRT',op('ADD',op('POWER',op('ABSOLUTE',op('SUBTRACT',x,2.78)),2),op('POWER',y,2)))
bow=both(inside(x,-1,7),inside(y,.72,4.2))
coat(bow,(.088,.094,.1,1))
coat(both(bow,inside(r,2.68,3.3)),steel)
coat(both(bow,inside(r,2.83,3.13)),silver)
coat(both(bow,inside(r,2.94,2.97)),dark)
coat(both(bow,inside(r,3.28,5)),silver)
coat(both(bow,inside(r,2.37,2.44)),silver)
for station in [.42,1.49,3.52,4.86]:
 coat(both(bow,inside(x,station,station+.09)),dark)
 coat(both(bow,inside(x,station+.09,station+.115)),silver)
# Foregun, armoured backbone, aft planes and cockpit glazing.
coat(both(inside(z,-2,-.48),inside(y,0,.68)),dark)
coat(both(inside(z,-2,-.48),inside(x,.12,.92)),steel)
coat(both(inside(z,-2,-.48),inside(x,1.22,2.4)),silver)
coat(both(inside(x,-6,-2.1),inside(y,.66,1.23)),dark)
coat(both(inside(x,-6,-2.1),inside(y,1.5,2.72)),silver)
coat(both(inside(x,-6,-2.1),inside(y,2.24,2.36)),steel)
coat(both(inside(x,-6,-2.1),inside(y,.52,.62)),silver)
coat(both(inside(x,-5.6,-2.5),inside(y,.01,.115)),dark)
coat(both(inside(x,-8,-4),inside(z,1.68,3)),silver)
coat(both(inside(x,-5.9,-4.95),inside(z,0,1.34),inside(y,0,.69)),dark)
canopy=both(inside(x,-2.2,-.29),inside(z,1.01,2),inside(y,0,.302))
coat(canopy,(.005,.014,.026,1))
for pos in [-1.87,-1.23,-.68]:coat(both(canopy,inside(x,pos,pos+.065)),silver)
ao=node('AmbientOcclusion');ao.inputs['Distance'].default_value=.31;ao.samples=2
p=tree.nodes.get('Principled BSDF').inputs
put(mix((.005,.005,.006,1),color,ao.outputs['AO']),p['Base Color'])
put(op('SUBTRACT',.31,both(.16,canopy)),p['Roughness'])
cam=link(b.data.objects.new('camera',b.data.cameras.new('ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=16
cam.location=(0,-6,9);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-6,3,7),1300,5,(1,.96,.91)),((6,-4,4),490,4,(.68,.78,1)),((2,6,2),1130,3,(.86,.94,1)),((-4,-5,1),430,3,(1,.84,.69))]:
 l=link(b.data.objects.new('softbox',b.data.lights.new('key','AREA')))
 l.location=pos;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
 l.data.energy=power;l.data.size=size;l.data.color=col
for i in list(map(int,args[1:])) or range(64):
 root.rotation_euler.z=-2*pi*i/64
 S.render.filepath=os.path.join(os.path.abspath(args[0]),'%02d.png'%i)
 b.ops.render.render(write_still=True)
