"""Blender 4.3 / model in XY, bow toward +Y. Reuse the fleet material pipeline."""
from pathlib import Path
src=Path('build-orbital.py').read_text()
exec(src[:src.index('for k,id')])
def shell(sections,material,bevel=.04):
 # Octagonal cross sections form a tapered pressure hull.
 vertices=[];faces=[]
 for i,(y,w,z,h) in enumerate(sections):
  for u,v in [(-.62,1),(.62,1),(1,.42),(1,-.46),(.65,-1),(-.65,-1),(-1,-.46),(-1,.42)]:
   vertices.append((u*w,y,z+h*v))
  if i:
   for j in range(8):
    a=8*i+j;c=8*i+(j+1)%8
    faces.append([a-8,c-8,c,a])
 faces.extend([list(range(8)),list(range(len(vertices)-8,len(vertices)))])
 import bmesh
 mesh=b.data.meshes.new('Keel');mesh.from_pydata(vertices,[],faces)
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 o=b.data.objects.new('Keel',mesh);b.context.collection.objects.link(o);b.context.view_layer.objects.active=o;finish(material,bevel)
for k,id in enumerate(['kestrel','lastkahn','nadel']):
 op.wm.read_factory_settings(use_empty=True)
 dark=mat('Graphite',(.016,.023,.032),.35);steel=mat('Nickel',(.19,.21,.23),.64)
 ice=mat('Enamel',(.82,.78,.70),.19);paint=mat('Beacon',[(1,.22,.009),(.91,.18,.01),(.02,.36,.72)][k],.23)
 lamp=mat('Plasma',(.012,.71,1),.01,4);glass=mat('Canopy',(.016,.046,.10),.54)
 brass=mat('Gold',(.82,.43,.09));glass.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.14
 stern=[4.55,5.75,4.7][k];engine=[1.06,1.66,.78][k];span=[4.3,2.7,2.4][k]
 shell([(-3.48,1.84,0,.58),(-.6,1.7,.1,.76),(3.8,1,.05,.48),(5.2,.25,0,.22)],dark)
 shell([(-3.42,1.72,.27,.54),(-.6,1.75,.3,.64),(3.78,1,.26,.38),(5.33,.16,.12,.17)],ice)
 shell([(-1.04,1.84,.32,.67),(-.47,1.8,.31,.67)],paint)
 shell([(.18,1.23,.81,.21),(1.24,1.07,.89,.53),(3.43,.74,.72,.44),(4.27,.5,.5,.19)],dark)
 shell([(.31,1.13,.91,.15),(1.3,1,.97,.52),(3.39,.71,.79,.43),(4.14,.48,.6,.16)],glass)
 for y,w,z,h in [(1.26,1.035,.97,.53),(3.23,.78,.81,.46)]:
  shell([(y,w,z,h),(y+.075,w,z,h)],steel,.012)
 box(0,-2.16,.93,.91,2.21,.2,dark)
 for j in range(8):box(0,-3+j*.24,1.07,.77,.13,.09,steel,.016)
 for s in [-1,1]:
  x=s*engine
  pts=[(.82,1.65),(1.67,.88),(span,-1.7),(span-.07,-2.87),(1.2,-2.47)]
  for f,z,a in [(1,.04,dark),(.965,.21,ice)]:
   plate([(s*u*f,v*f) for u,v in pts],z,.23,a)
  plate([(s*u,v) for u,v in [(1.4,-.44),(min(2.84,span-.1),-.72),(min(3.38,span-.15),-1.19),(1.4,-1.02)]],.347,.045,paint,.012)
  box(s*(span-.24),-2.22,.36,.17,1.18,.13,steel)
  box(s*(span-.24),-1.59,.36,.14,.12,.09,lamp)
  pipe(x,-stern+1.6,.18,.71,3.15,dark)
  for n in range(10):
   pipe(x,-stern+.11+n*.136,.18,.74 if n%4 else .785,.083,steel if n!=3 else brass)
  pipe(x,-stern,.18,.59,.13,lamp)
  box(x,-2.28,.61,1.35,2.49,.77,ice,.13)
  box(x,-1.41,1.014,1.36,.42,.058,paint)
  for j in range(4):box(x,-2.39-j*.2,1.02,.68,.1,.065,dark,.02)
  pipe(s*1.52,1.04,.02,.155,2.31,steel)
  pipe(s*1.52,2.17,.02,.176,.12,lamp)
  if k==1:
   for j in range(3):
    y=-3.9+j*2.35
    box(s*1.24,y,.69,2.4,2.3,2.35,dark,.18)
    box(s*1.24,y,.81,2.46,2.05,2.33,paint,.16)
    for t in [-1,1]:
     box(s*1.24,y+t*.84,1.04,2.55,.18,2,steel,.045)
     box(s*2.53,y+t*.7,.9,.09,.16,.22,lamp)
    box(s*1.18,y,2,1.48,1.08,.12,steel,.05)
    for n in range(5):box(s*1.18,y-.4+n*.2,2.07,1.23,.12,.05,dark,.01)
 if k==2:
  shell([(-3.6,.32,1,.45),(-1.1,.37,1,.63),(.44,.21,1,.13)],paint)
  shell([(3.72,.61,.18,.33),(7.22,.04,.05,.06)],ice)
 # Apply transforms on the combined mesh so Babylon keeps the pivot at the origin.
 tail=src[src.index(' op.object.select_all(action'):src.index(' sc=b.context.scene;sc.render.engine')]
 import textwrap
 exec(textwrap.dedent(tail).replace('op.object.join()', 'op.object.join();op.object.transform_apply(location=True,rotation=True,scale=True)'))
 sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=False;sc.render.film_transparent=True
 sc.world=b.data.worlds.new('space');sc.world.color=(.29,.34,.45)
 for pos,col in [((4,3,9),(1,.93,.84)),((-6,-3,4),(.36,.64,1)),((0,-4,8),(1,.74,.46))]:
  op.object.light_add(type='AREA');look(pos);l=b.context.object.data;l.energy=940;l.size=5;l.color=col
 op.object.camera_add();look((9,-5,7));sc.camera=b.context.object;sc.camera.data.type='ORTHO';sc.camera.data.ortho_scale=[13,15,14][k]
 sc.render.resolution_x=960;sc.render.resolution_y=640;sc.render.filepath=os.path.abspath('assets/'+id+'.png');op.render.render(write_still=True)
