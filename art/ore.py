# From the repository root: blender -b -P art/ore.py
import bpy as b, os, random, math
from mathutils import Vector, Quaternion
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=int(os.getenv('SAMPLES','24'))
s.cycles.use_denoising=False
s.cycles.max_bounces=2
s.render.film_transparent=True
s.render.resolution_percentage=100
s.render.image_settings.file_format='WEBP'
s.render.image_settings.quality=93
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - High Contrast'
s.world=b.data.worlds.new('space')
s.world.color=(.045,.055,.08)
b.ops.object.camera_add(location=(0,0,10))
s.camera=b.context.object
s.camera.data.type='ORTHO'
def lamp(direction,color,power,angle):
 b.ops.object.light_add(type='SUN')
 obj=b.context.object
 obj.rotation_euler=Vector(direction).to_track_quat('Z','Y').to_euler()
 obj.data.energy=power
 obj.data.color=color
 obj.data.angle=angle
lamp((.7,1,.25),(1,.99,.96),9,.46)
lamp((-1,.55,-.25),(.7,.84,1),12,.29)
lamp((.3,.42,1),(1,.97,.95),1.4,.15)
def mineral(name,base,edge,hot):
 mat=b.data.materials.new(name)
 mat.use_nodes=True
 nodes=mat.node_tree.nodes
 def node(kind):
  return nodes.new('ShaderNode'+kind)
 def link(a,out,c,inp):mat.node_tree.links.new(a.outputs[out],c.inputs[inp])
 p=nodes.get('Principled BSDF')
 p.inputs['Metallic'].default_value=.84
 p.inputs['Roughness'].default_value=.22
 p.inputs['Coat Weight'].default_value=.45
 p.inputs['Coat Roughness'].default_value=.12
 noise=node('TexNoise')
 noise.inputs['Scale'].default_value=3.7
 noise.inputs['Detail'].default_value=5
 r=node('ValToRGB')
 ramp=r.color_ramp
 ramp.elements[0].color=(*base,1)
 ramp.elements[1].position=.66
 ramp.elements[1].color=(*hot,1)
 for pos,f in [(.42,.12),(.5,.32),(.57,1)]:
  ramp.elements.new(pos).color=(*(x*f for x in edge),1)
 link(noise,0,r,0);link(r,0,p,'Base Color')
 fine=node('TexNoise')
 fine.inputs['Scale'].default_value=26
 bump=node('Bump')
 bump.inputs['Strength'].default_value=.28
 bump.inputs['Distance'].default_value=.016
 link(fine,0,bump,'Height');link(bump,0,p,'Normal')
 geo=node('NewGeometry')
 dot=node('VectorMath');dot.operation='DOT_PRODUCT'
 dot.inputs[1].default_value=(-.26,-.92,.28)
 link(geo,'Normal',dot,0)
 lower=node('MapRange')
 lower.inputs[1].default_value=.67;lower.inputs[2].default_value=.95
 lower.inputs[4].default_value=3.1
 link(dot,'Value',lower,0)
 fleck=node('MapRange')
 fleck.inputs[1].default_value=.56;fleck.inputs[2].default_value=.71
 fleck.inputs[4].default_value=1.6
 link(noise,0,fleck,0)
 glow=node('Math');glow.operation='ADD'
 link(lower,0,glow,0);link(fleck,0,glow,1)
 link(glow,0,p,'Emission Strength')
 p.inputs['Emission Color'].default_value=(*hot,1)
 return mat
materials=[mineral('Prometium',(.035,.008,.003),(.48,.068,.018),(1,.065,.003)),
 mineral('Endurium',(.012,.017,.024),(.13,.21,.28),(.018,.32,1))]
preview=os.getenv('PREVIEW')
cols,steps,variants=(6,6,2) if preview else (12,48,3)
rows=steps//cols*2*variants
s.render.resolution_x=cols*128
s.render.resolution_y=rows*128
s.camera.data.ortho_scale=max(cols,rows)*3
for kind,mat in enumerate(materials):
 for variant in range(variants):
  rng=random.Random(27+variant+kind*20)
  b.ops.mesh.primitive_ico_sphere_add(subdivisions=3)
  rock=b.context.object
  rock.visible_glossy=False;rock.visible_diffuse=False;rock.visible_shadow=False
  rock.data.materials.append(mat)
  planes=[(Vector([rng.uniform(-1,1) for _ in range(3)]).normalized(),rng.uniform(.55,.96)) for _ in range(22)]
  for v in rock.data.vertices:
   for normal,h in planes:
    v.co-=normal*max(0,v.co.dot(normal)-h)
   v.co*=rng.uniform(.971,1.027)
   v.co.x*=1.23
   v.co.y*=.89
  rock.data.update()
  mod=rock.modifiers.new('fractures','BEVEL');mod.width=.021;mod.segments=2
  rock.rotation_mode='QUATERNION'
  axis=Vector((.37-variant*.31,1,.48)).normalized()
  for i in range(steps):
   frame=rock if i==0 else rock.copy()
   if i:b.context.collection.objects.link(frame)
   row=(kind*variants+variant)*(steps//cols)+i//cols
   frame.location=((i%cols-(cols-1)/2)*3,((rows-1)/2-row)*3,0)
   frame.rotation_quaternion=Quaternion(axis,i*math.tau/steps)@Quaternion((0,0,1),variant*.8)
s.render.filepath='/tmp/preview.webp' if preview else os.path.abspath('assets/ore/veins.webp')
b.ops.render.render(write_still=True)
