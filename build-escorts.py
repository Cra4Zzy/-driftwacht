"""blender -b -P build-escorts.py. Shared studio, separate flight view."""
from pathlib import Path
exec(Path('build-workshop.py').read_text().split('for group,fn,ids')[0])
exec(src[src.index('def render'):src.index('for id in (sys.argv')].replace('samples=16','samples=48').replace('else 520','else (192 if id.startswith("flight") else 540)').replace('(10,7,6)','((0,-.8,12) if id.startswith("flight") else (7,10,7))').replace('1.035','1.055').replace('1250,4','930,4').replace('1580,4','1200,4'))
def ring(z,r,w,a,x=0):
 op.mesh.primitive_torus_add(major_radius=r,minor_radius=w,major_segments=56,minor_segments=10,location=(x,0,z));finish(a);op.object.shade_smooth()
def rotate(a):b.context.object.rotation_euler.z=a
def radial(r,z,k,w,l,h,a,offset=0):
 for j in range(k):
  q=j*m.tau/k+offset
  box(r*m.cos(q),r*m.sin(q),z,w,l,h,a,.06);rotate(q)
def core(x,z,r):
 for j,(d,a) in enumerate([(1,steel),(.95,dark),(.9,lamp),(.84,brass),(.7,black)]):
  disk(x,0,z+j*.08*r,r*d,.1*r,a,32)
 ball(x,0,z+.32*r,r*.55,black,(1,1,.43))
 ring(z+r*.53,.29*r,r*.036,lamp,x)
 disk(x,0,z+r*.57,r*.115,.045,lamp)
 for j in range(10):
  a=j*m.tau/10
  disk(x+.83*r*m.sin(a),.83*r*m.cos(a),z+.36*r,.039*r,.055,dark,6)
 ring(z+r*.4,.66*r,r*.04,silver,x)
def turret(x,y,z,r):
 array(x,y,z,r,[(-2,1.08,3.8,paint),(-.8,1.17,.23,silver),(-.46,1.2,.3,dark),(1,.57,2.4,steel),(1.6,.68,.25,brass),(2,.72,.56,dark),(2.3,.5,.1,lamp)])
def escort(n):
 r=[1,.72,.8,1.18,.7,.95,.8,1.26,.66,1,.95,1.13][n]
 if n in [0,3,7,10]:
  disk(0,0,0,r,.96,dark,8);radial(r*.94,0,8,.4,r*.65,.72,paint)
  radial(r*.95,.41,8,.17,.18,.07,silver);core(0,.5,r*.84)
 else:
  pair([(0,-1.7),(.75,-.8),(r,.5),(.32,1.27),(0,1.58)],0,.81,dark)
  pair([(.13,-1.47),(.75,-.62),(.41,.6),(.07,1.32)],.39,.33,paint)
  ball(0,.26,.56,.45,black,(.72,1.61,.64));eye(0,1.09,.02,.51)
  for j in range(4):box(0,-1.18+.16*j,.61,.52,.085,.09,silver)
 if n in [1,4,6,8,9,11]:
  x=[0,2.9,0,0,2,0,3.44,0,2.3,3.21,0,3.91][n]
  y={1:-1.64,4:2.17,6:-2.09,8:2.6,9:1.75,11:-1.42}[n]
  for side in [1,-1] if n in [9,11] else [1]:
   pair([(.35,-.73),(x*.72,y*side-.64),(x,y*side),(.63,.75)],0,.29,steel)
   pair([(.57,-.41),(x*.72,y*side-.48),(x*.94,y*side-.12),(.72,.6)],.2,.18,paint)
   pair([(.91,.18),(x*.81,y*side-.21),(x*.64,y*side-.24)],.31,.04,lamp)
   for s in [-1,1]:rod((s*.78,.5,.11),(s*x,y*side,.11),.056,silver)
 for s in [-1,1]:
  x=s*(r+.42)
  nozzle(x,-.3,0,.38)
  if n in [0,3,5,7,10]:
   box(x*1.12,0,0,1.48,.57,.53,steel)
   X=s*(r+1.15)
   if n==0:
    for side in [-1,1]:
     rod((X,0,0),(X+side*.4,1.23,.3),.15,paint);rod((X+side*.4,1.23,.3),(X+side*.17,1.77,.27),.09,silver)
   if n in [3,7]:
    pairPts=[(r+.6,-1.2),(r+1.6,-1.6),(r+2,.2),(r+1,1.65),(r+.54,.47)]
    plate([(s*u,v) for u,v in pairPts],0,.95,paint,.14)
    box(X,-.31,.48,.73,1.3,.09,black)
    for j in range(5):box(X,-.82+.22*j,.55,.59,.095,.07,steel)
    for v in [-.88,.84]:
     disk(X+.26*s,v,.55,.073,.06,silver,8)
    if n==7:
     rod((X,-.69,.55),(X+s*.24,-1.7,.98),.06,silver);ball(X+s*.24,-1.7,.98,.12,lamp)
     core(X,.56,.45)
   if n==5:
    hoop(0,1.08,.16,silver,X);hoop(0,.88,.065,lamp,X);eye(X,0,0,.56)
   if n==10:
    ring(0,1,.15,silver,X);ring(.08,.84,.069,lamp,X);core(X,0,.72)
  if n==2:
   ring(0,2.04,.13,steel);ring(.05,1.87,.054,lamp)
   rod((x,0,0),(s*2.7,0,0),.09,silver);ball(s*2.7,0,0,.27,paint);eye(x,.43,0,.34)
  if n in [4,6,8,9,11]:
   for k in range({4:1,6:2,8:1,9:2,11:3}[n]):
    turret(x+s*k*.58,1.23-k*.39,.13,.31 if n!=8 else .49)
  if n in [1,7,8,11]:
   rod((x,-.4,.1),(x*1.26,-2.16,.85),.08,silver);ball(x*1.26,-2.16,.85,.14,lamp)
  for j in range(3):
   box(x,-.45-j*.26,.39,.39,.13,.074,silver if j!=2 else dark)
  if n in [4,6,8,9,11]:
   for i in [-1,1]:
    box(x+i*.17,.62,.48,.11,.84,.13,silver)
   for j in range(4):box(x,.35+j*.13,.47,.23,.062,.1,dark)
def shield(n):
 k=[6,3,8,4,5,6,3,8,5,12][n]
 r=1.28 if n not in [3,6] else .95
 for j,a in enumerate([dark,silver,steel,lamp,dark,lamp,steel,silver]):
  disk(0,0,(j-3.5)*.24,r*(1.15 if j in [1,7] else 1),.23,a,32)
 core(0,.97,r)
 if n in [1,4,7,9]:
  radial(1.7,0,k,.71,1 if k<6 else .7,2.57,dark)
  radial(1.78,.14,k,.73,.85 if k<6 else .53,2.22,paint)
  radial(1.8,1.28,k,.55,.57 if k<6 else .4,.12,silver)
  radial(1.8,1.37,k,.33,.32,.068,lamp)
  radial(2.15,0,k,.07,.45,1.73,dark)
  for j in range(5):radial(2.2,-.54+j*.26,k,.08,.37,.11,silver if j!=3 else lamp)
  if n==7:ring(.92,2.38,.092,silver);ring(.67,2.38,.08,lamp)
  if n in [4,9]:ring(0,2.4,.15,brass);ring(.28,2.4,.074,lamp)
 elif n in [3,6]:
  for s in [-1,1]:
   x=1.52*s
   for j in range(9):disk(x,0,(j-4)*.26,.68 if j%2 else .8,.24,[steel,lamp,paint,black][j%4],8)
   core(x,1.15,.75)
   if n==6:hoop(0,1.57,.14,paint,x);hoop(0,1.39,.08,lamp,x)
 else:
  radial(1.42,0,k,.35,.47,1.54,paint)
  radial(1.42,.84,k,.26,.34,.15,brass)
  if n in [2,8]:
   for i in [-1,1]:hoop(i*.49,1.99,.16,silver);hoop(i*.49,1.78,.074,lamp)
  if n in [5,8]:
   for i in [-1,1]:
    ring(i*.59,2,.19,paint);ring(i*.35,2,.07,lamp)
   radial(1.77,0,k,.86,.27,.25,steel)
for group,fn,count in [('bot',escort,12),('shield',shield,10)]:
 for n in range(count):
  op.wm.read_factory_settings(use_empty=True)
  exec('if True:\n'+src[src.index(" dark=mat('Gunmetal'"):src.index(' tint=[')])
  paint=mat('Enamel',colors[(n+2)%12] if group=='bot' else colors[(n+5)%12],.55)
  ice=mat('Arc',(.66,.93,1),.16,4);lamp=mat('Plasma',colors[(n+7)%12] if group=='bot' else colors[(n+1)%12],.14,3.6)
  for material in [paint,steel,dark,silver]:
   nodes=material.node_tree.nodes;links=material.node_tree.links
   noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=64
   bump=nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.009;bump.inputs['Strength'].default_value=.23
   links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],nodes.get('Principled BSDF').inputs['Normal'])
  paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=tuple(.61*v+.024 for v in colors[(n+2 if group=='bot' else n+5)%12])+(1,)
  lamp.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=1.65
  fn(n);render(group+str(n))
  if group=='bot':
   for obj in list(b.context.scene.objects):
    if obj.type!='MESH':b.data.objects.remove(obj,do_unlink=True)
   render('flight'+str(n))
