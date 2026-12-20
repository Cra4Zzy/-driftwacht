"""Driftwacht 0.9.18. Run blender -b -P build-foundry.py [-- artist ids]."""
from pathlib import Path
exec(Path('build-workshop.py').read_text().split('for group,fn,ids')[0])
from math import sin,cos,pi,tau
import json
liveries=json.loads(Path('assets/livery.json').read_text())
def box(x,y,z,X,Y,Z,a,w=.04):
 plate([(-X/2,-Y/2),(X/2,-Y/2),(X/2,Y/2),(-X/2,Y/2)],0,Z,a,w)
 b.context.object.location=(x,y,z)
def setup(tint,coat):
 global dark,steel,silver,black,paint,ice,lamp,brass,ivory
 op.wm.read_factory_settings(use_empty=True)
 dark=mat('Gunmetal',(.038,.046,.062),.68);steel=mat('Titanium',(.19,.235,.28),.75)
 silver=mat('Chamfer',(.55,.59,.63),.69);black=mat('Carbon',(.005,.009,.015),.35)
 brass=mat('Bronze',(.78,.32,.045),.6);ivory=mat('Ceramic',(.64,.65,.63),.38)
 paint=mat('Lacquer',coat,.56);ice=mat('Arc',(.66,.93,1),.16,4);lamp=mat('Diode',tint,.1,2.4)
def shot(name,pos=(9,7,6),width=540,ratio=1.5,samples=32,pad=1.07):
 if '--parts' not in sys.argv and '--' in sys.argv and name not in sys.argv[sys.argv.index('--')+1:]:return
 sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.use_denoising=False;sc.render.film_transparent=True
 sc.world=b.data.worlds.new('Studio');sc.world.color=(.095,.124,.17)
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast'
 sc.render.resolution_x=width;sc.render.resolution_y=round(width/ratio)
 op.object.camera_add();cam=b.context.object;look(pos);sc.camera=cam;cam.data.type='ORTHO'
 b.context.view_layer.update()
 verts=[cam.matrix_world.inverted() @ (o.matrix_world @ v.co) for o in sc.objects if o.type=='MESH' for v in o.data.vertices]
 low,high=[Vector([op(v[i] for v in verts) for i in range(3)]) for op in (min,max)]
 centre=(high+low)*.5;size=high-low
 cam.location+=cam.rotation_euler.to_matrix() @ Vector((centre.x,centre.y,0))
 cam.data.ortho_scale=max(size.x,size.y*ratio)*pad
 k=max(.32,cam.data.ortho_scale/8)
 for pos,col,energy,dim in [((5,-4,9),(1,.9,.8),1120,5),((-7,-3,4),(.38,.66,1),1640,5),((1,9,5),(.74,.87,1),620,6),((6,2,-4),(.38,.57,.81),380,5),((-2,2,11),(.65,.82,1),400,8)]:
  op.object.light_add(type='AREA');look(Vector(pos)*k);l=b.context.object.data;l.energy=energy*k*k;l.size=dim*k;l.shape='RECTANGLE';l.size_y=1.2*k;l.color=col
 sc.render.image_settings.file_format='WEBP';sc.render.image_settings.quality=96
 sc.render.filepath=os.path.abspath('assets/foundry/'+name+'.webp');op.render.render(write_still=True)
def weather():
 for a in b.data.materials:
  if not a.use_nodes:continue
  t=a.node_tree;p=t.nodes.get('Principled BSDF')
  if not p or p.inputs['Emission Strength'].default_value>1:continue
  grain=t.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=92
  bump=t.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.009;bump.inputs['Strength'].default_value=.24
  t.links.new(grain.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal'])
  remap=t.nodes.new('ShaderNodeMapRange');remap.inputs[3].default_value=.13;remap.inputs[4].default_value=.53
  t.links.new(grain.outputs[0],remap.inputs[0]);t.links.new(remap.outputs[0],p.inputs['Roughness'])
if __name__=='__main__' and '--parts' not in sys.argv:
 for id in ships:
  if '--' in sys.argv and id not in sys.argv:continue
  setup(colors[0],colors[1]);op.import_scene.gltf(filepath=os.path.abspath('assets/'+id+'.glb'))
  a=b.data.materials['Alloy'];t=a.node_tree;base=t.nodes.get('Principled BSDF').inputs['Base Color']
  mix=t.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
  mix.inputs[2].default_value=(*liveries[id],1)
  t.links.new(base.links[0].from_socket,mix.inputs[1]);t.links.new(mix.outputs[0],base)
  weather();shot(id,(12,10,9) if id!='leviathan' else (12,-10,8),768,1.5,32)
def hoopZ(z,r,w,a,x=0,y=0):
 op.mesh.primitive_torus_add(major_radius=r,minor_radius=w,major_segments=80,minor_segments=10,location=(x,y,z));finish(a);op.object.shade_smooth()
def rad(t,r,z,w,d,h,a,bevel=.04):
 box(r*cos(t),r*sin(t),z,w,d,h,a,bevel);b.context.object.rotation_euler.z=t
def port(k):
 setup([(.12,.6,1),(1,.088,.024),(.01,.92,.72)][k],[(.048,.13,.29),(.34,.032,.018),(.021,.18,.21)][k])
 for z,r,w,a in [(-.49,3.8,.63,dark),(-.08,3.57,.14,lamp),(.09,3.71,.15,silver),(.18,4.27,.41,steel),(.53,4.34,.08,black),(.54,4.15,.095,brass),(.39,4.87,.17,paint),(.22,5.08,.12,silver)]:hoopZ(z,r,w,a)
 count=[20,24,18][k]
 for i in range(count):
  t=tau*i/count;w=24/count
  rad(t,4.39,.38,1.08,w*.97,.53,dark)
  rad(t,4.52,.68,.79,w*.89,.15,steel if i%2 else paint)
  rad(t,3.82,.38,.42,w*.86,.64,silver)
  rad(t,3.82,.72,.24,w*.62,.07,lamp if i%3==0 else black)
  for j in range(3):rad(t,4.25+.21*j,.77,.1,w*.62,.11,silver if j!=1 else black,.014)
  rad(t,5.1,.19,.53,w*1.14,.91,paint,.115)
  rad(t,5.12,.66,.3,w*.81,.066,black)
  rad(t,5.12,.7,.14,w*.57,.04,lamp)
  if k==1:
   rad(t,5.9,0,1.43,1.11,1.51,dark,.14)
   for j in range(4):rad(t,5.47+j*.26,.83,.14,.83,.17,steel,.02)
   if i%3==0:
    rad(t,6.98,.32,1.75,.081,.1,silver);ball(7.85*cos(t),7.85*sin(t),.32,.103,lamp)
 if k!=1:
  m=4 if k==0 else 3
  for i in range(m):
   t=tau*i/m+pi/2
   rad(t,5.65,0,3.41,2.38,1.57,paint,.25)
   for s in [-1,1]:
    rad(t+s*.145,5.87,.71,2.7,.32,.6,steel)
    rad(t+s*.14,5.96,1.02,1.94,.13,.073,lamp)
    for j in range(4):rad(t+s*.075,6.53+j*.21,.92,.081,.53,.2,silver)
   x,y=5.56*cos(t),5.56*sin(t)
   for z,r,h,a in [(.96,.96,.35,dark),(1.17,.82,.16,silver),(1.29,.75,.11,black),(1.38,.36,.15,paint),(1.52,.18,.07,lamp)]:disk(x,y,z,r,h,a,12)
   hoopZ(1.39,.58,.046,lamp,x,y)
   for j in range(-4,5):
    q=t+pi/m;x0=5.46 if k==0 else 4.12
    x=x0*cos(q)-j*.67*sin(q);y=x0*sin(q)+j*.67*cos(q)
    box(x,y,.13,.99 if k==0 else 1.48,.57,1.05,paint,.11);b.context.object.rotation_euler.z=q
    box(x,y,.72,.62,.34,.15,steel);b.context.object.rotation_euler.z=q
    box(x,y,.83,.42,.09,.08,lamp);b.context.object.rotation_euler.z=q
 weather();shot('gate'+str(k),(2,-5,24),640,1,24)
if '--parts' in sys.argv and 'gates' in sys.argv:
 for k in range(3):port(k)
def salvage():
 setup((.15,.88,1),(.85,.26,.025))
 for z,r,h,a in [(0,1.14,3.54,dark),(0,1.24,1.14,steel),(0,1.26,.79,ivory),(0,1.28,.19,paint)]:
  disk(0,0,z,r,h,a,12)
 for s in [-1,1]:
  for z,r,h,a in [(.65,1.29,.19,black),(.91,1.27,.28,paint),(1.2,1.24,.23,silver),(1.44,1.3,.24,dark),(1.63,1.23,.12,lamp),(1.83,1.29,.24,steel),(1.99,1.17,.11,ivory),(2.05,.96,.08,black),(2.13,.77,.13,steel),(2.22,.47,.1,brass)]:
   disk(0,0,s*z,r,h,a,12)
 for j in range(6):
  t=j*tau/6
  rad(t,1.27,0,.26,.36,3.65,black)
  rad(t,1.41,0,.07,.17,3.43,steel)
  for s in [-1,1]:rad(t,1.46,s*1.36,.1,.24,.28,silver)
  rad(t,1.425,0,.11,.33,.41,lamp)
 hoopZ(2.28,.63,.057,lamp)
 weather();shot('salvage',(7,10,7),384,1,32,1.14)
def missile(k):
 setup([(1,.14,.012),(1,.57,.03),(.05,.91,1)][k],[(.63,.036,.014),(.14,.16,.17),(.024,.21,.33)][k])
 r=[.42,.61,.53][k]
 pipe(0,-.14,0,r,4.52,paint)
 for y,scale,d,a in [(-2.44,1.04,.21,silver),(-2.21,1.12,.14,dark),(-1.88,1.02,.08,lamp),(-1.72,1.06,.22,steel),(1.24,1.03,.22,brass),(1.47,1.13,.18,silver),(1.76,1.08,.4,dark),(2.08,.97,.18,lamp)]:
  pipe(0,y,0,r*scale,d,a)
 if k==1:
  ball(0,2.1,0,r,silver,(1,1.36,1))
  for j in range(13):
   for t in range(9):radial=t*tau/9+j*pi/9;ball(sin(radial)*r,-1.47+j*.21,cos(radial)*r,.101,black)
 else:
  op.mesh.primitive_cone_add(vertices=32,radius1=r,radius2=.035,depth=1.48,location=(0,2.87,0),rotation=(-pi/2,0,0));finish(paint if not k else silver,.03)
  if k:
   pipe(0,-.15,0,r*1.02,2.57,lamp)
   for j in range(6):
    x,z=r*sin(j*tau/6),r*cos(j*tau/6);rod((x,-1.8,z),(x,1.32,z),.086,dark)
  else:
   pipe(0,-.65,0,r*1.02,1.92,ivory)
   for i in range(7):pipe(0,.1-i*.11,0,r*1.04,.041,steel)
 for a in range(4):
  fin=[(.23,-.68),(.24,-2.36),(1.19,-3.23),(1.07,-2.58)]
  plate(fin,0,.11,silver if k==1 else paint);b.context.object.rotation_euler.y=a*pi/2
  plate([(.46,-1.38),(.54,-2.39),(.96,-2.81)],.068,.022,dark);b.context.object.rotation_euler.y=a*pi/2
 weather();shot(['rockets','heavy','torpedo'][k],(10,1.4,3.5),576,2.4,36)
def technician(k):
 setup([(.65,1,.04),(.08,.83,1),(1,.31,.023),(.13,1,.47)][k%4],[(.54,.59,.63),(.57,.21,.03),(.07,.17,.32),(.39,.061,.018)][k//3])
 arms=2+k%3;h=1.04+.125*(k%3)
 pipe(0,0,0,.2,.29,dark)
 for j in range(11):disk(0,0,-.8+j*.16,.33 if j%2 else .41,.14,steel if j%2 else black)
 for s in [-1,1]:
  for z,r,d,a in [(h-.26,.78,.23,black),(h-.15,1.31,.1,lamp),(h,1.43,.22,steel),(h+.14,1.28,.12,dark)]:disk(0,0,z*s,r,d,a,24)
  ball(0,0,(h+.16)*s,1.21,paint,(1,1,.63))
  hoopZ(s*(h+.2),1.19,.058,silver)
  disk(0,0,s*(h+.87),.48,.13,black);hoopZ(s*(h+.938),.37,.043,lamp)
  for j in range(10):rad(j*tau/10,1.34,s*h,.32,.195,.29,dark)
 eye(0,1.17,h+.21,.33)
 for j in range(arms):
  t=j*tau/arms+.24;end=2.06+.24*(k//3)
  def pt(r,a,z):return (r*cos(t+a),r*sin(t+a),z)
  for side in [-1,1]:
   u=pt(.65,0,-h+.37);v=pt(1.75,.71,.13);w=pt(end,1.45,.35)
   rod(u,v,.17,paint);rod(v,w,.12,silver)
   for p in (u,v,w):disk(*p,.29,.26,steel);disk(*p[:2],p[2]+.16,.169,.1,brass)
   rod(w,pt(end-.12,1.65+side*.12,.3),.074,ivory);rod(pt(end-.12,1.65+side*.12,.3),pt(end-.28,1.82+side*.084,.31),.047,lamp)
 if k>=3:
  for j in range(arms):
   t=j*tau/arms+.26
   rad(t,1.36,h,.74,.53,.51,paint)
   rad(t,1.65,h+.27,.16,.35,.08,lamp)
 if k>=6:
  hoopZ(-.32,1.93,.105,dark);hoopZ(-.28,1.95,.052,lamp)
 if k>=9:
  for j in range(arms):
   t=j*tau/arms
   x,y=1.58*cos(t),1.58*sin(t)
   disk(x,y,-h,.41,1.19,paint);disk(x,y,-h+.51,.45,.16,lamp);disk(x,y,-h+.74,.34,.27,steel)
 weather();shot('repair'+str(k),(9,9,4),480,1.25,28)
if '--parts' in sys.argv and 'supply' in sys.argv:
 salvage()
 for i in range(3):missile(i)
 for i in range(12):technician(i)
def hunter(k):
 setup([(.08,1,.49),(1,.27,.026),(.88,.16,1)][k],[(.016,.36,.19),(.52,.018,.018),(.25,.07,.29)][k])
 hull=[(0,4.19),(1.54,1.04),(1.26,-2.36),(.75,-3.4),(0,-3.2)]
 pair(hull,0,.68,dark)
 pair([(.05,3.98),(1.32,.68),(.84,-1.7),(.07,-2.35)],.42,.24,paint)
 ball(0,1.02,.58,1,steel,(.74,1.56,.54));ball(0,1.06,.74,.92,black,(.7,1.48,.5))
 pair([(.13,2.29),(.52,1.21),(.28,.92)],1.14,.051,lamp)
 for j in range(6):box(0,-.8-j*.3,.67,1.03-j*.08,.18,.16,steel)
 outline=[
 [(1,1.6),(2.6,.64),(3.34,-.03),(4.5,-4.3),(2.2,-2.05),(.83,-2.3)],
 [(.86,.06),(3.49,2.98),(4.4,3.46),(3.8,-1.8),(2.41,-3.27),(.86,-1.39)],
 [(1,1.82),(3.13,3.01),(4.23,1.61),(4.9,-1.41),(3.61,-3.63),(1.1,-1.9)]][k]
 pair(outline,-.13,.53,steel)
 pair([(x*.955,y*.93) for x,y in outline],.19,.25,paint)
 if k==0:
  pair([(2.56,.38),(3.17,-.04),(4.2,-3.92),(3.45,-2.04)],.35,.07,lamp)
  pair([(.66,1.14),(2.91,2.46),(2.7,.76),(.73,-.3)],-.32,.38,silver)
 if k==1:
  pair([(2.48,-1.67),(3.95,2.75),(3.26,1.96),(2.03,-1.28)],.36,.1,brass)
  pair([(1.2,-1.1),(3.6,-.47),(3.11,-3.94),(1,-2.4)],-.49,.27,paint)
 if k==2:
  for i in range(6):pair([(2,-2+i*.64),(4.01,-1.8+i*.58),(4.23,-1.35+i*.57),(2,-1.56+i*.64)],.46,.3,steel if i%2 else dark)
 for s in [-1,1]:
  x=s*1.52
  pipe(x,-1.21,.38,.65,3.42,dark)
  for j in range(7):pipe(x,-2.84+j*.31,.38,.69,.14,[silver,steel,paint,dark][j%4])
  hoop(-3,.5,.13,lamp,x,.38)
  ball(x,-3,.38,.43,ice,(1,.82,1))
  box(x,.24,.31,1.04,2.07,1.02,paint,.21)
  for j in range(4):box(x,.11+j*.19,.84,.68,.11,.08,black)
  rod((x-.17*s,-.69,.99),(x-.17*s,.01,1.04),.084,lamp)
  if k:
   x=s*2.92;pipe(x,1.05,.64,.26,4.02,black)
   for y in [0,.28,.59,2.49,2.76,3.02]:pipe(x,y,.64,.31,.16,silver)
   pipe(x,3.15,.64,.19,.28,lamp)
  if k==2:
   box(s*3.23,-1.44,.81,1.9,2.4,1.1,paint,.26)
   for j in range(3):eye(s*(2.61+.62*j),-.25,.84,.29)
   for j in range(4):box(s*3.24,-2.08+j*.33,1.4,1.25,.18,.12,black)
 weather();shot('patrol'+str(k),(0,-3,20),416,1,32)
 for obj in list(b.context.scene.objects):
  if obj.type!='MESH':b.data.objects.remove(obj,do_unlink=True)
 shot('hunter'+str(k),(10,9,8),576,1.5,32)
if '--parts' in sys.argv and 'hunter' in sys.argv:
 for k in range(3):hunter(k)
def drydock():
 setup((.13,.53,1),(.083,.123,.16))
 sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.use_denoising=False
 sc.world=b.data.worlds.new('Dock');sc.world.color=(.013,.018,.025)
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast'
 sc.render.resolution_x=960;sc.render.resolution_y=640
 op.object.camera_add(location=(0,-13,1.3));cam=b.context.object;cam.rotation_euler=Vector((0,13,-1.28)).to_track_quat('-Z','Y').to_euler();sc.camera=cam;cam.data.lens=36
 box(0,6,0,24,1,16,paint);box(0,0,-3.9,24,18,.5,dark);box(0,0,4.2,24,18,.5,steel)
 for j in range(3):
  disk(0,-.7,-3.68+.17*j,4.6-.42*j,.22,[steel,black,paint][j],48)
 hoopZ(-3.23,3.54,.05,steel,0,-.7);hoopZ(-3.23,3.4,.022,lamp,0,-.7)
 for i in range(32):
  t=tau*i/32
  box(3.9*cos(t),3.9*sin(t)-.7,-3.33,.58,.52,.24,steel,.06);b.context.object.rotation_euler.z=t
 for s in [-1,1]:
  for j in range(4):
   y=4.2-j*2.35;x=s*(6.35-.42*j)
   box(x,y,.1,.76,1.91,8,dark,.16)
   box(x-s*.32,y,0,.35,1.74,4.28,steel,.12)
   for h in [-1,1]:
    box(x-s*.83,y,h*2.54,.67,1.93,2.95,paint,.11);b.context.object.rotation_euler.y=-h*s*.68
    box(x-s*1.1,y-.87,h*2.52,.19,.28,2.62,steel);b.context.object.rotation_euler.y=-h*s*.68
    box(x-s*.61,y,h*1.12,.28,2.08,.38,black)
    box(x-s*.67,y-1.08,h*1.12,.42,.061,.17,silver)
   for k in range(4):box(x-s*.61,y,-.55+.33*k,.29,1.64,.17,dark)
   for k in range(3):rod((x+s*(k*.22-.2),y-.84,-3.8),(x+s*(k*.22-.2),y-.84,3.81),.099,steel)
  for j in range(12):
   box(s*(2.94+.34*j),2.1,3.6,.19,7,.54,black)
 for y in [2,-2.62]:
  box(0,y,3.49,10,.79,.64,dark)
  box(0,y-.44,3.42,5.6,.16,.13,ice)
  for s in [-1,1]:box(s*3.25,y-.44,3.42,.51,.17,.13,lamp)
 for pos,target,w,c,energy in [((0,1,1),(0,6,0),6,(.51,.74,1),1050),((0,-2,2),(0,0,-4),4,(.39,.66,1),360),((0,-6,1),(0,0,1),7,(.61,.72,.83),245)]:
  op.object.light_add(type='AREA',location=pos);o=b.context.object;o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
  o.data.size=w;o.data.energy=energy;o.data.color=c
 sc.render.image_settings.file_format='WEBP';sc.render.image_settings.quality=93;sc.render.filepath=os.path.abspath('assets/foundry/dock.webp');op.render.render(write_still=True)
if '--parts' in sys.argv and 'dock' in sys.argv:drydock()
def frontier(k):
 tints=[(1,.51,.025),(.04,1,.76),(1,.19,.018),(.54,.19,1),(1,.036,.059),(1,.53,.063)]
 tint=tints[k-3]
 setup(tint,tuple(v*.42 for v in tint))
 blade=[
 [(.6,2.4),(4.13,-1.69),(4.57,-3.39),(1.4,-1.82)],
 [(.48,-.64),(2.81,-.22),(5.4,3.98),(4.43,-1),(2.36,-2.16),(.57,-1.99)],
 [(.48,1.3),(2.52,2.95),(4.72,1.6),(4.41,-2.7),(1.36,-3.51)],
 [(.37,2.45),(3.34,.66),(5.63,-3.94),(2.26,-1.04),(.13,-2.26)],
 [(.41,1.05),(2.71,4.14),(4.52,3.34),(3.66,-2.74),(.63,-3.76)],
 [(.33,-1.69),(1.79,-3.71),(3.59,-4.22),(6.1,-.38),(5.32,2.47),(4.8,.35),(2.35,.04),(1.03,1.14)]][k-3]
 pair(blade,0,.49,dark)
 pair([(x*.961,y*.92) for x,y in blade],.32,.27,paint)
 pair([(x*.86,y*.84-.11) for x,y in blade],.49,.14,steel)
 if k in [3,6,7]:
  pair([(0,4.46),(1.55,-.37),(1.05,-2.98),(0,-1.58)],.6,.64,paint)
  ball(0,.72,.92,.78,black,(1,1.95,.72))
  for j in range(5):box(0,-1.05-j*.25,.99,1.16,.11,.11,silver)
 else:
  r=1.84 if k==8 else 1.46
  for i,a in enumerate([dark,steel,paint,black,brass,dark]):disk(0,0,.22+i*.2,r*(1.15-.05*i),.24,a,12)
  ball(0,0,1.46,r*.71,black,(1,1,.53))
  hoopZ(1.48,r*.76,.06,lamp);hoopZ(1.76,r*.47,.041,paint)
  for j in range(8):rad(j*pi/4,r,.97,.45,.28,.18,silver)
 for s in [-1,1]:
  x=[1.55,2.19,3.46,2.81,2.84,3.75][k-3]*s
  y=[-1.42,-.97,-.24,-.69,.13,-1.45][k-3]
  r=[.43,.46,.86,.37,.67,.73][k-3]
  pipe(x,y,.54,r,3.4,paint)
  for j in range(7):pipe(x,y-1.57+j*.22,.54,r*1.11,.115,[steel,black,silver,dark][j%4])
  hoop(y-1.73,r*.79,.09,lamp,x,.54)
  ball(x,y-1.78,.54,r*.57,ice,(1,1.1,1))
  eye(x,y+1.6,.53,r*.85)
  for l in [-1,1]:
   rod((x+l*r*.59,y-.4,.52+r*.85),(x+l*r*.59,y+1.19,.52+r*.85),.075,silver)
  if k in [5,7,8]:
   for i in range(4):
    box(x,y+.12+i*.31,.63+r,r*.91,.15,.15,dark)
   x2=x-s*1.03
   pipe(x2,1.81,.61,.22,4.83,steel)
   for i in range(6):pipe(x2,3.02+i*.22,.61,.31,.12,paint if i%2 else dark)
   pipe(x2,4.23,.61,.19,.22,lamp)
  if k==6:
   pair([(.54,-1.6),(1.4,-1.4),(3.17,-4.51),(.46,-2.61)],.06,.2,paint)
  if k==8:
   for j in range(4):box(s*(4.42+j*.34),-.38-j*.25,.46,.21,2.31,.3,brass)
   rod((2*s,0,.4),(1.51*s,4.46,.51),.31,paint)
   ball(1.51*s,4.46,.51,.28,lamp)
 if k==8:
  for radius,a in [(3.5,brass),(3.74,steel),(3.95,lamp)]:hoopZ(-.39,radius,.14 if a!=lamp else .038,a)
  for i in range(18):rad(i*tau/18,3.69,-.39,.83,.43,.48,dark)
 weather();shot('patrol'+str(k),(0,-3,20),416,1,32)
 for obj in list(b.context.scene.objects):
  if obj.type!='MESH':b.data.objects.remove(obj,do_unlink=True)
 shot('hunter'+str(k),(10,9,8),576,1.5,32)
if '--parts' in sys.argv and 'frontier' in sys.argv:
 for k in range(3,9):frontier(k)
