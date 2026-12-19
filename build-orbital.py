import bpy as b, math as m, os
from mathutils import Vector
op=b.ops
def mat(name,c,metal=.6,glow=0):
 a=b.data.materials.new(name);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*c,1);p['Metallic'].default_value=metal;p['Roughness'].default_value=.31
 if glow:p['Emission Color'].default_value=(*c,1);p['Emission Strength'].default_value=glow
 return a
def finish(a,w=0):
 o=b.context.object;o.data.materials.append(a)
 if w:
  v=o.modifiers.new('Rim','BEVEL');v.width=w;v.segments=3
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def plate(points,z,h,a,w=.05):
 n=len(points);v=[(x,y,Z) for Z in [z-h/2,z+h/2] for x,y in points]
 mesh=b.data.meshes.new('Panel');mesh.from_pydata(v,[],[list(reversed(range(n))),list(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
 import bmesh
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 o=b.data.objects.new('Panel',mesh);b.context.collection.objects.link(o);b.context.view_layer.objects.active=o;finish(a,w)
def box(x,y,z,X,Y,Z,a,w=.04):
 plate([(x-X/2,y-Y/2),(x+X/2,y-Y/2),(x+X/2,y+Y/2),(x-X/2,y+Y/2)],z,Z,a,w)
def pipe(x,y,z,r,h,a):
 op.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=h,location=(x,y,z),rotation=(m.pi/2,0,0));finish(a,.025)
def look(pos):
 o=b.context.object;o.location=pos;o.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
for k,id in enumerate(['vanguard','spectre','leviathan']):
 op.wm.read_factory_settings(use_empty=True)
 dark=mat('Carbon',(.025,.038,.06));steel=mat('Titan',(.13,.17,.22));ice=mat('Ceramic',(.51,.52,.47),.39);paint=mat('Livery',[(.72,.18,.045),(.10,.29,.36),(.66,.36,.065)][k],.32);lamp=mat('Arc',[(.04,.7,1),(.64,.15,1),(1,.42,.04)][k],.1,3);glass=mat('Glass',(.013,.18,.24),.32,.24)
 X=[1,1.25,1.5][k];Y=[1,.85,1.4][k];e=2.35*X;rear=[4.38,3.4,5.6][k]
 def hull(w,l,z,h,a):
  plate([(w*x,l*y) for x,y in [(-.6,-1),(-1,-.38),(-.78,.44),(-.18,1),(.18,1),(.78,.44),(1,-.38),(.6,-1)]],z,h,a,.14)
 hull(1.48*X,4*Y,0,1.27,dark);hull(1.25*X,3.85*Y,.58,.55,ice);hull(.88,2.95,.9,.35,steel)
 op.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=(0,1.05,1.04));o=finish(glass);o.scale=(.63,1.51,.52);op.object.shade_smooth()
 for s in [-1,1]:
  wing=[[(.62,1.5),(2,2.9),(3,2.4),(4.9,-1.7),(4.3,-2.2),(1,-1.6)],[(.65,1.3),(2,1.9),(5.4,-1.6),(5.9,-4),(2,-2.1),(.8,-1)],[(.7,1.6),(2.2,3.1),(3.4,2.7),(4,1),(4,-2.4),(2.6,-3.3),(.8,-2)]][k]
  for size,z,h,a in [(1,0,.54,dark),(.94,.31,.26,steel),(.82,.51,.19,paint)]:
   plate([(s*X*(2+(x-2)*size),Y*y*size) for x,y in wing],z,h,a)
  x=s*e
  pipe(x,-rear+1.79,.15,.78,3.49,dark)
  for j in range(6):pipe(x,-rear+.13+j*.22,.15,.81,.13,steel if j!=2 else lamp)
  pipe(x,-rear,.15,.61,.09,lamp)
  box(x,-rear+2.6,.64,1.44,2.64,.72,ice,.19)
  box(x,-rear+2.7,1,.62,2.3,.12,paint)
  for j in range(5):box(x,-rear+1.8+j*.21,1.09,.53,.105,.07,dark,.01)
  y=4.09 if k==0 else 1.8
  pipe(s*2.5,y-1.6,.68,.29,3.2,dark)
  for j in range(4):pipe(s*2.5,y-.18-j*.37,.68,.34,.19,steel)
  pipe(s*2.5,y,.68,.19,.08,lamp)
  box(s*.81,-1.42,1,.13,1.75,.12,lamp)
  if k==2:
   for j in range(4):box(s*4.68,-2+j*1.25,.78,1.16,1.12,.62,ice if j%2 else steel,.14)
  # Segmented swept spars, collector fins and inset running lights
  rim=mat('Machined',(.51,.58,.64),.68)
  def span(t,w):
   x=[3.05+2.35*m.sin(2.45*t),3+4.4*t,4.35+1.6*m.sin(2.7*t)][k]
   return (s*(x+w*(1-.82*t)),[-2.25+7.25*t,1.3-5.8*t,-3.6+7.7*t][k])
  def arc(a,b,w,z,h,metal):
   plate([span(a,-w),span(a,w),span(b,w),span(b,-w)],z,h,metal,.035)
  for j in range(9):
   t=j/9
   arc(t,t+.112,.83,.31,.59,dark)
   arc(t+.004,t+.108,.74,.66,.21,[rim,steel,ice,steel][j%4])
   arc(t+.014,t+.097,.41,.8,.115,paint if j in [1,2,7] else dark)
   if j%3==0:arc(t+.024,t+.085,.14,.87,.045,lamp)
  for off in [-.48,.48]:
   pipe(x+off,-rear+2.8,1.05,.096,2.38,rim)
   for j in range(4):box(x+off,-rear+2.5+.32*j,1.13,.24,.1,.12,dark,.02)
  for j in range(4):
   box(s*(.75+j*.06),.22+j*.48,1.07,.23,.4,.18,ice if j%2 else rim)
  box(s*1.35,-1.34,.9,.42,2.3,.28,dark)
  for j in range(7):box(s*1.35,-2.14+j*.28,1.07,.34,.11,.08,steel if j%3 else lamp,.015)
  for j in range(3):pipe(s*2.5,y-.56-j*.37,.68,.306,.05,lamp)

 # Raised shoulder armour, recessed copper heat exchangers and canopy ribs.
 brass=mat('Heat-treated copper',(.46,.19,.065),.62)
 for s in [-1,1]:
  for j in range(3):
   y=(-1.5+j*.92)*Y
   plate([(s*1.04*X,y-.35),(s*1.85*X,y-.22),(s*1.72*X,y+.43),(s*1.18*X,y+.62)],.89,.25,ice if j!=1 else paint,.06)
  for j in range(5):
   box(s*1.85*X,-1.62*Y+j*.30,.9,.42,.12,.17,brass,.025)
  for j in range(2):
   y=-1.85*Y+j*.93
   plate([(s*2.83*X,y-.24),(s*3.48*X,y-.45),(s*3.37*X,y+.19),(s*2.83*X,y+.41)],.93,.36,ice,.07)
  plate([(s*.30,2.1),(s*.62,1.52),(s*.72,.24),(s*.58,.35)],1.35,.13,rim,.025)
  box(s*2.34*X,-rear+2.35,1.17,.25,.68,.08,lamp,.025)
 for j in range(3):
  box(0,-1.18-j*.60,1.27,.85-j*.12,.34,.21,ice,.07)
 for j in range(6):box(0,-1-j*.33,1.1,1,.18,.13,dark)
 # Faceted load-bearing shells. Cross sections set the chine and dorsal ridge.
 def fairing(sections, shoulder, crown):
  verts=[]; faces=[]; materials=[]
  for x,y,z,w,h in sections:
   verts.extend([(x-w,y,z),(x-w*.77,y,z+h*.72),(x,y,z+h),(x+w*.77,y,z+h*.72),(x+w,y,z)])
  for row in range(len(sections)-1):
   for j in range(5):
    q=row*5+j;r=row*5+(j+1)%5
    faces.append((q,r,r+5,q+5));materials.append(0 if j in (0,3,4) else 1)
  faces.extend([(4,3,2,1,0),tuple(range(len(verts)-5,len(verts)))]);materials.extend([0,0])
  mesh=b.data.meshes.new('Chined shell');mesh.from_pydata(verts,[],faces);mesh.update()
  obj=b.data.objects.new('Formed skin',mesh);b.context.collection.objects.link(obj)
  mesh.materials.append(shoulder);mesh.materials.append(crown)
  for face,index in zip(mesh.polygons,materials):face.material_index=index
  import bmesh
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 for hand in (-1,1):
  # Forward-cut shoulders, swept outriggers, and a deep freighter broadside.
  profile=[
   [(3.3,-3.3,.55,.44,.28),(3.8,-1.7,.45,.91,1.04),(4.1,.35,.40,1.04,.91),(3.62,2.4,.48,.69,.66),(3.3,4.7,.43,.10,.16)],
   [(6.85,-5.7,.25,.10,.27),(5.5,-3.5,.4,.66,.55),(3.7,-1.1,.48,.88,.68),(2.6,.8,.55,.63,.53),(1.6,3,.54,.12,.19)],
   [(4.3,-5.4,.5,.75,.41),(4.6,-4.1,.40,1.22,1.24),(4.8,-1.4,.45,1.39,1.47),(4.85,1.8,.50,1.17,1.19),(4.4,4.45,.46,.88,.63),(4.0,5.4,.48,.46,.26)]
  ][k]
  for j,(a,c) in enumerate(zip(profile,profile[1:])):
   ends=[]
   for t in (.018,.98):
    x,y,z,w,h=[v+(u-v)*t for v,u in zip(a,c)]
    ends.append((hand*x,y,z,w,h))
   fairing(ends,steel,paint if j==1 else ice)
  # Black intake wells and offset navigation lamps.
  box(hand*2.35*X,-rear+1.9,1.19,.86,.54,.16,dark)
  for j in range(3):box(hand*(2.35*X-.25+j*.25),-rear+1.9,1.31,.09,.43,.08,brass,.012)
 fairing([(0,2.1,1.0,.62,.32),(0,3.55*Y,.81,.82,.59),(0,[5.8,6.1,6.4][k],.38,.19,.28)],steel,ice)
 op.object.select_all(action='SELECT');op.object.convert(target='MESH');op.object.join()
 # Bake a reusable planar service-panel pattern into the matching PBR base colours.
 import numpy as np
 ship_obj=b.context.object
 uv=ship_obj.data.uv_layers.new(name='Plating')
 ship_obj.data.uv_layers.active=uv
 for loop in ship_obj.data.loops:
  v=ship_obj.matrix_world @ ship_obj.data.vertices[loop.vertex_index].co
  uv.data[loop.index].uv=((v.x+.18*v.z)/3.2,(v.y+.34*v.z)/3.2)
 N=384
 yy,xx=np.mgrid[0:N,0:N]
 noise=np.random.default_rng(411)
 grain=noise.normal(0,.026,(N,N))
 row=yy//128
 u=(xx+row*57)%192;v=yy%128
 level=1+grain+.035*np.sin(row*5+(xx+row*57)//192)
 seam=(v<2)|(u<2)
 level[seam]=.33
 level[(v==3)|(u==3)]=1.20
 for cx,cy in [(9,10),(181,10),(9,117),(181,117)]:
  r=(u-cx)**2+(v-cy)**2;level[r<11]=.40;level[r<3]=1.18
 hatch=(u>108)&(u<163)&(v>26)&(v<57)
 level[hatch]*=.76
 level[hatch&((v%7)<2)]*=.42
 stripe=(u>23)&(u<57)&(v>92)&(v<100)&(((u+v)//6)%2==0)
 for _ in range(135):
  x0,y0=noise.integers(0,N,size=2);length=noise.integers(3,19);steps=np.arange(length)
  level[(y0+steps//5)%N,(x0+steps)%N]+=noise.uniform(.09,.26)
 for material in [ice,paint,steel]:
  shader=material.node_tree.nodes.get('Principled BSDF')
  color=shader.inputs['Base Color']
  rgb=np.clip(np.array(color.default_value[:3])*level[:,:,None],0,1)
  rgb[stripe]=(.67,.47,.18)
  pixels=np.ones((N,N,4),dtype=np.float32)
  # The PNG's sRGB samples decode to the authored linear base colours.
  pixels[:,:,:3]=np.where(rgb<=.0031308,12.92*rgb,1.055*np.power(rgb,1/2.4)-.055)
  img=b.data.images.new(material.name+' service skin',width=N,height=N,alpha=False)
  img.pixels.foreach_set(pixels.ravel());img.pack()
  node=material.node_tree.nodes.new('ShaderNodeTexImage');node.image=img
  coords=material.node_tree.nodes.new('ShaderNodeUVMap');coords.uv_map=uv.name
  material.node_tree.links.new(coords.outputs['UV'],node.inputs['Vector'])
  material.node_tree.links.new(node.outputs['Color'],color)
 op.export_scene.gltf(filepath=os.path.abspath('assets/'+id+'.glb'),export_format='GLB',export_yup=True)
 sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=False;sc.render.film_transparent=True
 sc.world=b.data.worlds.new('space');sc.world.color=(.38,.42,.52)
 for pos,col in [((4,3,9),(1,.92,.84)),((-6,-3,4),(.36,.64,1))]:
  op.object.light_add(type='AREA');look(pos);l=b.context.object.data;l.energy=1550;l.size=6;l.color=col
 op.object.camera_add();look((8,10,10));sc.camera=b.context.object;sc.camera.data.type='ORTHO';sc.camera.data.ortho_scale=[16,19,21][k]
 sc.render.resolution_x=1104;sc.render.resolution_y=736;sc.render.filepath=os.path.abspath('assets/'+id+'.png');op.render.render(write_still=True)

for id in ['laser0','laser1','laser2','shield0','shield1','shield2','ammo','rockets','ore0','ore1','ore2','ore3','ore4','ore5','ore6','laser3','laser4','laser5']:
 op.wm.read_factory_settings(use_empty=True)
 n=int(id[-1]) if id[-1].isdigit() else 0
 metal=mat('Steel',(.29,.36,.45));dark=mat('Gunmetal',(.043,.061,.095));light=mat('Coolant',[(.06,.73,1),(.12,1,.46),(.85,.18,1),(1,.31,.06),(.08,.89,.73),(.49,.12,1),(.85,.68,.33)][n],.2,2)
 red=mat('Red',(.86,.06,.019))
 if id.startswith('laser'):
  pipe(0,0,0,.49,5,dark)
  for j in range(7):pipe(0,-2.2+j*.45,0,1.05-j*.056,.36,metal if j%2 else dark)
  for j in range(n+1):
   x=(j-n/2)*.62
   pipe(x,1.47,.15,.27,3,metal);pipe(x,2.78,.15,.33,.32,dark);pipe(x,2.96,.15,.22,.07,light)
  for x in [-.54,.54]:box(x,-1,.86,.18,1.94,.09,light)
 elif id.startswith('shield'):
  for j in range(8):
   op.mesh.primitive_cylinder_add(vertices=32,radius=1.55 if j%2 else 1.37,depth=.34,location=(0,0,j*.32-1.12));finish(light if j in [2,6] else dark if j%2 else metal,.06)
  for j in range(8):
   t=j*m.pi/4;box(1.43*m.cos(t),1.43*m.sin(t),0,.41,.41,2.32,metal,.1)
  op.mesh.primitive_torus_add(major_radius=.85,minor_radius=.09,location=(0,0,1.32));finish(light)
 elif id in ['ammo','rockets']:
  for j in [-1,0,1]:
   pipe(j,-.5,0,.41,3,metal);pipe(j,-1.52,0,.44,.55,red if id=='rockets' else light)
   op.mesh.primitive_cone_add(radius1=.42,depth=1.8,location=(j,1.9,0),rotation=(-m.pi/2,0,0));finish(red if id=='rockets' else dark)
 else:
  import random
  random.seed(n)
  gem=mat('Crystal',[(.018,.42,.74),(.98,.32,.021),(.54,.054,.92),(.53,.15,.06),(.05,.81,.45),(.32,.08,.54),(.82,.56,.16)][n],.32)
  for j in range(12):
   op.mesh.primitive_ico_sphere_add(subdivisions=1,location=(random.uniform(-1,1),random.uniform(-1,1),0))
   o=finish(gem if j%4 else metal);o.scale=(.7,.69,random.uniform(1,2.5));o.rotation_euler=(random.random(),random.random(),j)
 sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=9;sc.cycles.use_denoising=False;sc.render.film_transparent=True
 sc.world=b.data.worlds.new('space');sc.world.color=(.38,.42,.52)
 for pos,col in [((4,3,9),(1,.92,.84)),((-6,-3,4),(.36,.64,1))]:
  op.object.light_add(type='AREA');look(pos);l=b.context.object.data;l.energy=1550;l.size=6;l.color=col
 op.object.camera_add();look((8,10,10));sc.camera=b.context.object;sc.camera.data.type='ORTHO';sc.camera.data.ortho_scale=7.25
 sc.render.resolution_x=300;sc.render.resolution_y=200;sc.render.filepath=os.path.abspath('assets/'+id+'.png');op.render.render(write_still=True)

