"""Blender 4.3. Single fractured nuggets with exposed veins, in catalogue order."""
from pathlib import Path
import random,sys
from mathutils import noise
exec(Path('build-catalog.py').read_text().split('for id in (sys.argv')[0].replace('samples=16','samples=28').replace('1.035','1.055').replace('High Contrast','Medium High Contrast').replace('(.055,.067,.095)','(.095,.116,.16)'))
colors=[(.045,.55,1),(1,.54,.008),(.52,.018,1),(.98,.058,.018),(.012,.98,.44),(.96,.035,.28),(1,.25,.016)]
for n,col in enumerate(colors):
 op.wm.read_factory_settings(use_empty=True)
 rng=random.Random(301+n)
 # Build a fractured convex core, then displace the surface on several scales.
 op.mesh.primitive_ico_sphere_add(subdivisions=2)
 o=b.context.object
 for v in o.data.vertices:
  v.co*=rng.uniform(.83,1.21)
  v.co.z=min(v.co.z,.80)
  v.co.y=max(v.co.y,-.92)
  v.co.x=min(v.co.x,.87)
 o.scale=[(1,1.23,.84),(.93,1,.97),(1,1.22,1.04),(1.2,.96,.9),(.9,.95,1.16),(1,1,.9),(1,1.18,1)][n]
 o.rotation_euler=(.16*n,-.56,.74*n)
 op.object.mode_set(mode='EDIT');op.mesh.select_all(action='SELECT')
 op.mesh.subdivide(number_cuts=19);op.object.mode_set(mode='OBJECT')
 for v in o.data.vertices:
  p=v.co*6+Vector((n,3,7))
  v.co*=1+.056*noise.noise(p)+.019*noise.noise(p*2.7)+.008*noise.noise(p*6)
 a=mat('Faults',col,.47)
 o.data.materials.append(a)
 nodes=a.node_tree.nodes;connect=a.node_tree.links.new
 core=nodes.get('Principled BSDF')
 def field(freq,detail,distortion):
  f=nodes.new('ShaderNodeTexNoise')
  for key,val in zip(['Scale','Detail','Roughness','Distortion'],[freq,detail,.63,distortion]):f.inputs[key].default_value=val
  return f.outputs[0]
 fault=field(2.4+n*.1,6,.83);micro=field(46,4,.27)
 def gradient(points):
  r=nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e.remove(e[1])
  for i,(pos,c) in enumerate(points):
   q=e.new(pos) if i else e[0];q.position=pos;q.color=(*c,1)
  connect(fault,r.inputs[0]);return r.outputs[0]
 def tint(x,w=0):return tuple(z*x+w for z in col)
 basalt=(.006,.007,.012)
 connect(gradient([(.26,basalt),(.38,(.016,.025,.048)),(.418,basalt),(.431,tint(.4)),(.45,basalt),(.477,tint(.13)),(.525,tint(.9)),(.554,tint(1,.34)),(.566,tint(.6)),(.61,tint(.18)),(.647,tint(.96,.24)),(.69,basalt)]),core.inputs['Base Color'])
 connect(gradient([(.44,(0,0,0)),(.526,tint(.28)),(.552,tint(.76,.11)),(.566,tint(.25)),(.608,(0,0,0)),(.645,tint(.86)),(.663,basalt)]),core.inputs['Emission Color'])
 core.inputs['Emission Strength'].default_value=.82
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.64;bump.inputs['Distance'].default_value=.045
 connect(micro,bump.inputs['Height']);connect(bump.outputs[0],core.inputs['Normal'])
 core.inputs['Coat Weight'].default_value=.45;core.inputs['Coat Roughness'].default_value=.17
 render('ore'+str(n))
