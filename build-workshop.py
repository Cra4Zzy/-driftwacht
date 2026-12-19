"""Driftwacht equipment studio, orthographic cut-outs for the shop and HUD."""
from pathlib import Path
src=Path('build-catalog.py').read_text()
exec(src.split('for id in (sys.argv')[0].replace('else 520','else 420').replace('1.035','1.08'))
def ball(x,y,z,r,a,stretch=(1,1,1)):
 op.mesh.primitive_uv_sphere_add(segments=28,ring_count=14,radius=r,location=(x,y,z))
 o=finish(a);o.scale=stretch;op.object.shade_smooth()
def hoop(y,r,w,a,x=0,z=0):
 op.mesh.primitive_torus_add(major_radius=r,minor_radius=w,major_segments=40,minor_segments=10,location=(x,y,z),rotation=(m.pi/2,0,0));finish(a);op.object.shade_smooth()
def rod(p,q,r,a):
 u,v=Vector(p),Vector(q)
 op.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=(v-u).length,location=(u+v)/2)
 finish(a,.014).rotation_euler=(v-u).to_track_quat('Z','Y').to_euler()
def pair(points,z,h,a):
 for s in [-1,1]:plate([(x*s,y) for x,y in points],z,h,a,.06)
def array(x,y,z,r,profile):
 for dy,width,depth,material in profile:pipe(x,y+dy*r,z,width*r,depth*r,material)
def eye(x,y,z,r):
 array(x,y,z,r,[(0,1,.32,dark),(.18,.93,.14,silver),(.30,.81,.19,black),(.41,.69,.1,paint),(.49,.54,.11,lamp)])
 ball(x,y+r*.53,z,r*.42,ice,(1,.32,1))
def fins(y,r,count,length,blade):
 for j in range(count):
  a=j*2*m.pi/count
  box(r*m.sin(a),y,r*m.cos(a),.18,length,.43,blade if j%2==0 else steel,.04)
  b.context.object.rotation_euler.y=a
def nozzle(x,y,z,r):
 array(x,y,z,r,[(-1,.74,1.9,steel),(-1.54,.95,.72,paint),(-1.14,.91,.2,silver),(-.97,.94,.13,lamp),(-.79,.88,.18,dark),(-.55,1,.31,steel),(-.27,1.04,.21,silver),(0,1.1,.3,dark),(.15,.98,.08,black),(.22,.75,.1,lamp),(.28,.61,.09,steel),(.35,.52,.1,ice)])
 hoop(y+.16*r,r*.87,.048*r,silver,x,z)
def arm(angle,base,length,style):
 c,s=m.cos(angle),m.sin(angle)
 def pt(t,z):return (c*t,s*t,z)
 a=pt(base,.1);j=pt(base+length*.6,.72 if style!=2 else .2);tip=pt(base+length,-.42)
 rod(a,j,.22,paint);rod(j,tip,.11,silver)
 for p,r in [(a,.27),(j,.31),(tip,.17)]:ball(*p,r,dark)
 disk(*j[:2],j[2]+.22,.19,.12,brass)
 if style==1:
  for side in [-1,1]:
   q=(tip[0]-s*side*.17,tip[1]+c*side*.17,-.76)
   rod(tip,q,.08,silver);rod(q,pt(base+length+.12,-1),.05,steel)
 else:rod(tip,pt(base+length+.32,-.69),.087,lamp)
def robot(n):
 if n in [1,5,8,11]:
  ball(0,0,0,1.17,paint,(1,1,1.12));eye(0,.94,0,.79)
  for y in [-.45,-.58,-.71]:hoop(y,1.11+y*.23,.085,silver if y==-.58 else dark)
  if n==1:
   for s in [-1,1]:nozzle(s*1.14,.12,-.11,.34);arm(m.pi/2+s*.8,1,1.26,1)
  if n==5:
   for j in range(6):arm(m.pi*j/3,1,1.73,2)
  if n>=8:
   for i in [-1,1]:
    hoop(i*.23,1.83,.16,steel);hoop(i*.23,1.99,.052,lamp)
   fins(0,1.77,8 if n==8 else 14,.72,paint)
   for j in range(4 if n==8 else 8):arm(j*m.pi/(2 if n==8 else 4)+.4,1.02,1.21 if n==8 else 2.14,1)
 else:
  r=1.19 if n in [2,6,9] else .9
  if n in [3,6,10]:
   box(0,-.17,0,1.91,2.1,1.42,dark,.24)
   box(0,-.37,.56,1.79,1.57,.72,paint,.19)
   for j in range(4):box(0,-.87+j*.31,.94,1.22,.12,.08,black)
   for s in [-1,1]:eye(s*.42,.86,0,.38)
  else:
   for j,a in enumerate([dark,steel,paint,silver,dark,paint]):
    disk(0,0,-.52+j*.23,r*(1.12 if j in [1,4] else 1),.25,a,10)
   ball(0,0,.71,r*.69,steel,(1,1,.61));eye(0,r,0,.48)
   for a in [0,m.pi/2]:
    box(0,0,.98,r*.93,r*.24,.15,ice);b.context.object.rotation_euler.z=a
  if n in [2,6]:
   for s in [-1,1]:
    for j in range(2 if n==2 else 3):
     y=(j-1)*1.03
     rod((s*.78,y,-.35),(s*1.84,y,-.35),.54,dark)
     rod((s*1.8,y,-.35),(s*1.94,y,-.35),.39,silver)
     rod((s*1.92,y,-.35),(s*2,y,-.35),.26,paint)
    box(s*1.42,-.45,.31,1,2.45 if n==2 else 3.45,.33,paint,.14)
  if n in [4,7,10]:
   pair([(.65,-.7),(1.6,-1.62),(3.36,-1.89),(2.28,-.38),(.7,.47)],.14,.34,paint)
   pair([(1.1,-.8),(2.91,-1.61),(2.03,-.57)],.37,.17,silver)
   for s in [-1,1]:nozzle(s*1.54,-.22,.12,.46)
   if n!=4:
    pair([(.75,-.16),(3.1,.2),(1.9,.95),(.64,.62)],-.3,.36,steel)
    for s in [-1,1]:eye(s*1.83,.81,-.27,.41)
  k={2:2,3:4,4:2,6:2,7:4,9:8,10:6}[n]
  for j in range(k):
   angle=(m.pi/2+(-1)**j*.51) if k==2 else (j+.5)*2*m.pi/k
   arm(angle,r,1.73 if n!=10 else 2.45,n%2)
  if n in [6,9,10]:
   for s in [-1,1]:
    rod((s*.59,-.76,.69),(s*.9,-1.19,1.76),.05,silver);ball(s*.9,-1.19,1.76,.135,lamp)
def drive(n):
 if n in [3,5,7,10]:
  r={3:1.04,5:1.28,7:1.16,10:1.56}[n]
  nozzle(0,1.18,0,r);fins(.03,r,14,1.45,paint)
  for i in range(5):pipe(0,-1.02-i*.29,0,r*(.99-.08*i),.24,[dark,silver,paint,lamp,steel][i])
  if n==5:
   for s in [-1,1]:nozzle(1.48*s,1.23,0,.55)
  if n>=7:
   for j in range(4 if n==7 else 8):
    a=j*2*m.pi/(4 if n==7 else 8)
    nozzle(1.52*r*m.sin(a),.97,1.52*r*m.cos(a),r*.39)
   if n==10:
    hoop(.26,3.04,.12,silver);hoop(.04,3.04,.09,lamp)
 else:
  box(0,-.75,0,3.1,2.12,1,steel,.17)
  for s in [-1,1]:
   nozzle(s*1.01,1.13,0,.85 if n!=9 else 1)
   box(s*1.02,-.24,.81,1.17,2.74,.44,paint,.15)
   for j in range(5):box(s*1.01,-1.1+j*.35,1.06,.83,.14,.08,silver if j%2 else dark)
  if n in [6,9]:
   nozzle(0,1.25,1.29,.75)
   pair([(1.42,1.25),(2.55,1.97),(2.1,-1.23),(1.64,-1.79)],.05,.31,silver)
  if n in [8,9]:
   for s in [-1,1]:
    nozzle(2.35*s,.43,0,.56);nozzle(s*.87,1.46,-1.23,.57)
   hoop(-.44,2.41,.11,paint)
def weapon(n):
 long=n in [1,4,8,10]
 core=.75 if long else 1.02
 if n in [2,5,6,9]:
  box(0,-1.21,0,3.05,2.74,1.17,dark,.17)
  for s in [-1,1]:
   box(s*1.18,-1.04,.23,.91,2.94,1.27,paint,.12)
   for i in range(6):box(s*1.18,-2.16+i*.38,.9,.72,.14,.08,steel)
 else:
  array(0,-1.44,0,core,[(-1.26,.78,.28,steel),(-1,1.03,.22,brass),(0,.95,2,dark),(.72,1.08,.24,silver),(.94,1.1,.14,lamp),(1.3,1,.41,paint)])
  fins(-1.51,core,10,1.56,paint)
 if n in [3,5,11]:
  k={3:3,5:4,11:6}[n]
  for j in range(k):
   x=.7*m.sin(j*2*m.pi/k);z=.7*m.cos(j*2*m.pi/k)
   pipe(x,1.09,z,.26,3.54,steel);eye(x,2.86,z,.31)
  for y in [.24,1.85,2.12]:hoop(y,1,.11,silver if y==.24 else paint)
  if n==11:
   for y in [-.71,0,.74]:hoop(y,1.58,.13,paint);hoop(y+.15,1.58,.05,lamp)
   fins(0,1.54,6,2.33,steel)
  if n==5:
   for s in [-1,1]:nozzle(s*1.5,.4,0,.52)
 elif n in [4,7,9]:
  ball(0,1,0,.68,lamp)
  for j in range(3 if n!=7 else 2):hoop(.32+j*.52,1.24,.105,steel);hoop(.39+j*.52,1.13,.061,lamp)
  pair([(.8,-.81),(1.59,-.42),(1.47,1.93),(.54,3.19),(.95,1.23)],0,.59,paint)
  if n==9:
   for s in [-1,1]:nozzle(s*1.82,.15,0,.67);pipe(s*1.8,1.36,0,.15,2.6,silver);eye(s*1.8,2.74,0,.24)
  if n==4:pipe(0,2.51,0,.16,2.95,silver);eye(0,4,0,.18)
 else:
  d=4.78 if long else 2.65
  for x in ([-.82,.82] if n in [2,6,10] else [0]):
   pipe(x,d/2-.21,0,.24 if long else .36,d+.9,steel)
   for j in range(6):pipe(x,.07+j*.28,0,.42,.13,paint if j%2 else silver)
   eye(x,d,0,.39 if n!=6 else .62)
   if n in [8,10]:
    for j in range(6):hoop(1.9+j*.42,.48,.081,silver if j%2 else lamp,x)
  if n in [1,6,10]:
   pair([(.51,-1.61),(1.25,-2.5),(.99,.4),(.42,1.82)],.24,.34,silver)
  if n in [2,8]:box(0,-1.21,.86,.54,1.84,.5,paint,.11);eye(0,-.27,.89,.24)
colors=[(.95,.12,.02),(.02,.36,.95),(.97,.57,.03),(.8,.035,.01),(.01,.74,.38),(.43,.025,.78),(.88,.16,.018),(.12,.72,.85),(.91,.31,.52),(.18,.29,.49),(.55,.08,.04),(.92,.56,.05)]
for group,fn,ids in [('repair',robot,range(1,12)),('drive',drive,range(3,11)),('laser',weapon,range(1,12))]:
 for n in ids:
  id=group+str(n)
  if '--' in sys.argv and id not in sys.argv[sys.argv.index('--')+1:]:continue
  op.wm.read_factory_settings(use_empty=True)
  exec('if True:\n'+src[src.index(" dark=mat(\'Gunmetal\'"):src.index(' tint=[')])
  paint=mat('Enamel',colors[n],.46);ice=mat('Arc',(.66,.93,1),.16,4)
  lamp=mat('LED',colors[(n+3)%12] if group=='repair' else colors[n],.18,3.5)
  fn(n);render(id)
