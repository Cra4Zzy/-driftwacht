# blender -b -t 4 -P art/ore.py
import bpy as b, random, math
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=48
s.cycles.use_denoising=False
s.render.film_transparent=True
s.render.resolution_x=1152
s.render.resolution_y=384
s.render.resolution_percentage=100
s.render.image_settings.file_format='WEBP'
s.render.image_settings.quality=94
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('space')
s.world.color=(.09,.12,.17)
b.ops.object.camera_add(location=(0,0,10))
s.camera=b.context.object
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=18
def lamp(direction,color,power,angle):
 b.ops.object.light_add(type='SUN')
 obj=b.context.object
 obj.rotation_euler=Vector(direction).to_track_quat('Z','Y').to_euler()
 obj.data.energy=power
 obj.data.color=color
 obj.data.angle=angle
lamp((-.6,.9,.8),(1,.93,.84),6,.28)
lamp((.8,.4,-.4),(.56,.82,1),12,.45)
lamp((-.4,-.9,.05),(.58,.68,1),2,.35)
def ore(name,base,bright):
 m=b.data.materials.new(name)
 m.use_nodes=True
 n=m.node_tree.nodes
 def node(kind,a,y):
  o=n.new('ShaderNode'+kind);o.location=(a,y);return o
 def link(a,out,c,inp):m.node_tree.links.new(a.outputs[out],c.inputs[inp])
 p=n.get('Principled BSDF')
 p.inputs['Metallic'].default_value=.73
 p.inputs['Roughness'].default_value=.27
 v=node('TexVoronoi',-940,250);v.feature='DISTANCE_TO_EDGE'
 v.inputs['Scale'].default_value=2.7
 noise=node('TexNoise',-940,-140)
 noise.inputs['Scale'].default_value=17
 noise.inputs['Detail'].default_value=5
 r=node('ValToRGB',-510,280)
 ramp=r.color_ramp
 ramp.elements[0].color=(*bright,1)
 ramp.elements[1].position=.16
 ramp.elements[1].color=(*base,1)
 for pos,f in [(.015,.65),(.036,.12),(.058,.02)]:
  ramp.elements.new(pos).color=(*(x*f for x in bright),1)
 warp=node('VectorMath',-1140,240);warp.operation='MULTIPLY_ADD'
 coords=node('TexCoord',-1680,400);rough=node('TexNoise',-1480,100);rough.inputs['Scale'].default_value=4
 warp.inputs[1].default_value=(.24,.24,.24)
 link(rough,1,warp,0);link(coords,'Generated',warp,2);link(warp,0,v,0)
 link(v,0,r,0);link(r,0,p,'Base Color')
 e=node('MapRange',-510,570)
 e.inputs[2].default_value=.031;e.inputs[3].default_value=2.7;e.inputs[4].default_value=0
 mask=node('Math',-270,520);mask.operation='MULTIPLY'
 link(noise,0,mask,0);link(e,0,mask,1);link(mask,0,p,'Emission Strength')
 p.inputs['Emission Color'].default_value=(*bright,1)
 bump=node('Bump',-330,-180)
 bump.inputs['Strength'].default_value=.41;bump.inputs['Distance'].default_value=.055
 link(noise,0,bump,'Height');link(bump,0,p,'Normal')
 return m
for row,(name,base,bright) in enumerate([('Prometium',(.32,.065,.016),(1,.105,.006)),('Endurium',(.055,.14,.21),(.11,.68,1))]):
 m=ore(name,base,bright)
 for i in range(6):
  rng=random.Random(i+10*row)
  b.ops.mesh.primitive_ico_sphere_add(subdivisions=3,location=(-7.5+i*3,1.5-row*3,0))
  obj=b.context.object
  obj.data.materials.append(m)
  planes=[(Vector([rng.uniform(-1,1) for _ in range(3)]).normalized(),rng.uniform(.52,1.02)) for _ in range(17)]
  for v in obj.data.vertices:
   for normal,h in planes:
    v.co-=normal*max(0,v.co.dot(normal)-h)
   v.co*=rng.uniform(.95,1.05)
  obj.scale=(1.15,1,1)
  obj.rotation_euler.z=rng.random()*6
  mod=obj.modifiers.new('fractures','BEVEL');mod.width=.013;mod.segments=2
import os
s.render.filepath=os.path.abspath('assets/ore/veins.webp')
b.ops.render.render(write_still=True)
