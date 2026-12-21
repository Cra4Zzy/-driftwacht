"""A-01 orbital anchorage. Blender 4.3, orthographic, transparent film."""
import bpy as b, os, random, sys
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=int(os.getenv('SAMPLES','24'))
S.cycles.max_bounces=2
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=int(os.getenv('SIZE','2560'))
S.world=b.data.worlds.new('Orbital fill')
S.world.color=(.115,.141,.184)
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-.44
random.seed(1909)
def link(obj):
 S.collection.objects.link(obj)
 return obj
def metal(name,color,met=.67,rough=.32,emit=0):
 m=b.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes;L=m.node_tree.links.new
 p=n['Principled BSDF'].inputs
 p['Base Color'].default_value=(*color,1)
 p['Metallic'].default_value=met;p['Roughness'].default_value=rough
 if emit:
  m.cycles.emission_sampling='NONE'
  p['Emission Color'].default_value=(*color,1);p['Emission Strength'].default_value=emit
 else:
  co=n.new('ShaderNodeTexCoord');tex=n.new('ShaderNodeTexNoise')
  L(co.outputs['Object'],tex.inputs['Vector']);tex.inputs['Scale'].default_value=13
  tex.inputs['Detail'].default_value=3
  mix=n.new('ShaderNodeMixRGB')
  for i,k in [(1,.51),(2,1.39)]:mix.inputs[i].default_value=(*[x*k for x in color],1)
  L(tex.outputs['Fac'],mix.inputs[0]);L(mix.outputs[0],p['Base Color'])
  bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.008;bump.inputs['Strength'].default_value=.14
  L(tex.outputs['Fac'],bump.inputs['Height']);L(bump.outputs[0],p['Normal'])
 return m
ivory=metal('Porcelain thermal tiles',(.74,.719,.65),.37)
white=metal('Cool ceramic',(.62,.67,.72),.42)
grey=metal('Pearl silver',(.39,.425,.465))
steel=metal('Brushed alloy',(.26,.288,.32),.81,.26)
rim=metal('Polished edges',(.76,.79,.84),.84,.22)
dark=metal('Gunmetal',(.08,.091,.109))
black=metal('Undercroft',(.017,.023,.032),.44)
rust=metal('Dock red',(.49,.047,.012),.49)
gold=metal('Copper',(.55,.28,.082))
ice=metal('Arc lamps',(.27,.75,1),0,.4,6)
lamp=metal('Habitat windows',(1,.64,.27),0,.5,4)
red=metal('Obstruction beacon',(1,.032,.006),0,.3,12)
parts={}
def mesh(rows,m):
 v,f=parts.setdefault(m,([],[]));k=len(v);n=len(rows[0])
 f.append(tuple(range(k+n-1,k-1,-1)))
 for row in rows:v.extend(row)
 for row in rows[1:]:
  for j in range(n):
   a=k+j;c=k+(j+1)%n
   f.append((a,c,c+n,a+n))
  k+=n
 f.append(tuple(range(k,k+n)))
def pt(t,x,y,z):return (x*cos(t)-y*sin(t),x*sin(t)+y*cos(t),z)
def box(t,x,y,z,l,w,h,m):
 mesh([[pt(t,x+i*l/2,y+j*w/2,z+k*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in (-1,1)],m)
def tube(p,q,r,m,n=10):
 u=(Vector(q)-Vector(p)).normalized();v=u.orthogonal().normalized();w=u.cross(v)
 mesh([[Vector(c)+r*(cos(i*tau/n)*v+sin(i*tau/n)*w) for i in range(n)] for c in (p,q)],m)
def lathe(profile,m,n=96,t=0,x=0,y=0):
 mesh([[pt(t,x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for z,r in profile],m)
def disk(z,r,h,m,n=96,t=0,x=0,y=0):
 lathe([(z-h/2,r),(z+h/2,r)],m,n,t,x,y)
def fan(t,r,R,z,h,a,m,dz=0,n=5):
 mesh([[(rad*cos(u),rad*sin(u),z+off+k) for rad,off in [(r,0),(R,dz),(R,dz+h),(r,h)]] for k in [0] for u in [t-a+2*a*i/n for i in range(n+1)]],m)
def window(t,r,z,w,h,m):box(t,r,0,z,.025,w,h,m)
# Stepped observation rotunda and annular dry docks.
lathe([(1.5,1.06),(1.85,1.6),(2.18,2.4),(2.35,2.44),(3.1,2.64),(6.88,2.64),(7.63,1.19)],dark)
for tier in range(3):
 z=3.12+1.33*tier
 R=5.13-.046*tier
 disk(z-.2,4.21,.36,black)
 disk(z-.38,3.98,.082,steel)
 disk(z+.42,2.96,.89,black)
 for h,r,m in [(.01,3.43,grey),(.18,3.25,dark),(.21,3.26,rim),(.68,3.06,steel),(.95,3.22,grey)]:
  disk(z+h,r,.074,m)
 for i in range(20):
  t=(i+.5)*tau/20+.085
  a=pi/20-.008
  fan(t,2.65,R,z-.18,.20,a,dark,.015)
  fan(t,3.03,R+.036,z-.082,.089,a,grey,0)
  fan(t,3.16,R-.052,z+.004,.07,a-.003,steel,-.004)
  # Thermal armour panels with independent edge fillets and service seams.
  for j in range(3):
   for k in range(3):
    r=3.1+j*.634
    fan(t+(k-1)*.095,r,r+.619,z+.187-j*.042,.060,.0464,random.choice([white,ivory,white,grey,white]),-.04,3)
  for side in (-1,1):
   fan(t+side*.146,2.81,R+.012,z+.187,.083,.005,rim,-.156)
  fan(t,R-.09,R+.025,z+.012,.075,a,white)
  fan(t,R-.11,R+.018,z-.202,.043,a,rim)
  for j in range(-5,6):
   window(t+j*.0246,R+.006,z-.126,.09,.045,ice if (i+tier)%5==0 else lamp if random.random()>.39 else black)
  box(t,3.05,0,z+.49,.36,.78,.62,steel)
  box(t,3.245,0,z+.46,.059,.67,.41,black)
  for j in range(-2,3):
   box(t,3.285,j*.112,z+.562,.025,.073,.064,ice if i%2 else lamp)
  for j in (-1,1):
   tube(pt(t,3.41,j*.42,z+.05),pt(t,2.94,j*.42,z+1.06),.068,grey)
  if i%5==1:
   fan(t,3.29,4.87,z+.267,.018,.019,rust,-.119)
   for j in range(4):box(t,4.69,.2+j*.065,z+.185,.22,.038,.045,dark)
# Shipyards and tower facets
for z,r,h,m in [(2.1,2.46,.17,grey),(2.35,2.69,.11,rim),(2.55,2.74,.32,black),(2.78,2.86,.13,white),(6.16,2.98,.18,steel)]:
 disk(z,r,h,m)
for i in range(32):
 t=tau*i/32
 box(t,2.746,0,2.542,.112,.434,.295,steel)
 box(t,2.82,0,2.542,.061,.353,.176,black)
 box(t,2.86,0,2.574,.01,.314,.048,lamp if i%3 else ice)
for z,r in [(6.11,2.63),(7.25,1.84),(-9.43,2.13),(-8.66,1.57)]:
 lathe([(z-.14,r*.66),(z+.21,r*.79),(z+.49,r*.39)],steel)
 disk(z+.44,r*.56,.09,rim)
 for i in range(12):
  t=tau*i/12
  fan(t,.37*r,r,z+.46,.124,.198,ivory if i%3 else white,-.345)
  fan(t,.57*r,.91*r,z+.493,.065,.143,grey,-.176)
  box(t,.86*r,0,z+.081,.48*r,.30,.253,white)
  box(t,1.103*r,0,z+.064,.082,.249,.197,dark)
  window(t,1.15*r,z+.065,.152,.073,ice if i%3==0 else lamp)
  tube(pt(t,.43*r,0,z+.627),pt(t,1.051*r,0,z+.263),.05,steel)
for i in range(16):
 t=tau*i/16+.12
 fan(t,1.33,2.38,7.355,.121,.182,white if i%2 else grey,-.499)
 fan(t,1.63,2.21,7.372,.064,.125,steel,-.274)
 tube(pt(t,1.53,0,7.46),pt(t,2.46,0,6.949),.083,grey)
 box(t,2.42,0,6.91,.37,.242,.224,ivory)
 window(t,2.615,6.91,.176,.088,ice)
for z in [3.12,4.45,5.78]:
 for i in range(20):
  t=(i+.5)*tau/20+.085
  for side in (-1,1):
   box(t,4.989,side*.54,z+.129,.18,.062,.059,rim)
   box(t,5.12,side*.525,z-.099,.075,.187,.055,ice if i%4==0 else lamp)
  if i%5==1:
   for j in range(5):box(t,3.8+j*.14,-.27,z+.236-j*.01,.063,.20,.044,dark)
lathe([(7.44,1),(7.92,.75),(8.11,.75),(8.28,.45),(8.38,.14)],white)
disk(8.049,.77,.134,black)
for i in range(20):window(i*tau/20,.774,8.05,.159,.059,ice)
for i in range(8):
 t=i*tau/8
 tube(pt(t,.57,0,8.14),pt(t,.57,0,8.48+.22*(i%3)),.026,steel)
disk(8.58,.08,.51,rim,20);disk(8.87,.063,.078,red,16)
# Suspension frame around a long spindle.
lathe([(-8.97,.2),(-7.33,.351),(-6.54,.34),(-6.16,.7),(-3.76,1.114),(-3.49,.78),(-.32,.624),(1.78,.892)],grey)
for j in range(27):
 z=-7.74+j*.35
 r=.382 if z<-6.37 else .76+(z+6.37)*.17 if z<-3.52 else .782 if z<.5 else .93
 disk(z,r,.048 if j%4 else .105,steel if j%4 else dark,56)
for i in range(8):
 t=tau*i/8
 fan(t,.89,1.68,1.41,.295,.25,white,.466)
 for j in range(4):
  z=-6.22+j*.616
  r=.732+j*.11
  box(t,r,0,z+.299,.154,.463+j*.045,.589,white if j%3 else ivory)
  box(t,r+.09,0,z+.23,.045,.276,.194,grey)
  box(t,r+.12,0,z+.23,.02,.189,.04,ice if j==3 else dark)
 tube(pt(t,.827,0,-3.39),pt(t,.827,0,1.34),.07,dark)
 tube(pt(t,.859,0,-3.35),pt(t,.859,0,1.31),.039,ice if i%2 else gold)
for i in range(4):
 t=i*pi/2+.24
 for side in (-1,1):
  tube(pt(t,1.69,side*.18,1.93),pt(t,1.54,side*.18,-2.61),.086,steel)
  tube(pt(t,1.54,side*.18,-2.61),pt(t,.84,side*.18,-5.27),.091,rim)
 mesh([[pt(t,r+u*w,v*.27,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,r,w in [(-5.4,.81,.053),(-3.25,1.48,.143),(-1.85,1.63,.163),(1.27,1.78,.115),(1.69,2.38,.16),(2.01,2.4,.18)]],white)
 for j in range(9):box(t,1.858,0,.864-j*.24,.08,.282,.112,dark)
lathe([(-10.46,.063),(-9.94,.34),(-9.51,.94),(-8.85,.88),(-7.96,.266)],dark)
disk(-10.38,.104,.133,ice)
# Two long docking arms and two foreshortened aft service gantries.
for i,(t,R) in enumerate([(-2.885,11.46),(-.61,11.37),(.84,8.65),(2.14,8.68)]):
 z=1.57
 mesh([[pt(t,x,u*w,z+v*h) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for x,w,h in [(1,.54,.32),(3.65,.71,.33),(4,.621,.27),(R-1.6,.404,.205),(R,.125,.065)]],dark)
 for side in (-1,1):
  if i>1:continue
  for j in range(2):
   tube(pt(t,2,.52*side,z+.224-j*.426),pt(t,R-.08,.11*side,z+.052-j*.115),.067,rim)
  tube(pt(t,3.26,.548*side,z),pt(t,5.75,2.53*side,z-.123),.088,grey)
  tube(pt(t,5.75,2.53*side,z-.123),pt(t,R-.5,3.03*side,z-.09),.046,rim)
  for a in range(7 if R>10 else 4):
   box(t,5.85+a*.6,side*(2.53+.5*(.1+.6*a)/(R-6.25)),z-.112,.097,.083,.216,steel)
  box(t,R-.53,3.03*side,z-.09,.122,.122,.12,red)
 for j in range(16):
  x=2.44+(R-2.44)*j/16
  u=j/16
  box(t,x,0,z+.26-.063*u,(R-2.44)/16-.025,1.07-.69*u,.15,white if j%4 else grey)
  box(t,x,0,z+.347-.063*u,.263,.3-.13*u,.044,steel)
  for side in [-1,1]:
   box(t,x,side*(.56-.30*u),z+.025,.30,.07,.092,lamp if j%3 else ice)
   if j%4==0:
    box(t,x,side*(.53-.28*u),z+.036,.143,.144,.647,grey)
    box(t,x,side*(.53-.28*u),z+.342,.142,.144,.065,rust)
 for x in (4.38,6.54,8.22):
  if i>1:continue
  tube(pt(t,x,-1.47,z-.2),pt(t,x,1.47,z-.2),.083,steel)
  for s in (-1,1):
   box(t,x,s*1.41,z-.182,.45,.21,.157,white)
   box(t,x,s*1.44,z-.077,.23,.17,.047,ice)
 box(t,R-.07,0,z,.159,.198,.155,red)
 for side in (-1,1):
  tube(pt(t,1.7,0,.19),pt(t,4.41,side*.41,z-.27),.134,steel)
# Keep materials separate for editing.
for m,(v,f) in parts.items():
 data=b.data.meshes.new(m.name);data.from_pydata(v,[],f);data.update()
 o=link(b.data.objects.new(m.name,data));data.materials.append(m)
 if m not in (lamp,red,ice,black):
  mod=o.modifiers.new('Machined edges','BEVEL');mod.width=.017;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.62
  mod.harden_normals=True
cam=link(b.data.objects.new('Orbital camera',b.data.cameras.new('Ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=24
cam.location=(0,-26,15);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-8,-7,14),3970,5,(1,.933,.841)),((8,5,8),2800,4,(.63,.819,1)),((4,-9,-3),825,5,(.7,.795,1)),((-6,1,-9),570,4,(1,.865,.718))]:
 o=link(b.data.objects.new('Softbox',b.data.lights.new('Sunlight','AREA')))
 o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=power;o.data.size=size;o.data.color=col
if os.getenv('BLEND_OUT'):
 S.render.filepath='//A-01.png'
 b.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'],compress=True)
S.render.filepath=sys.argv[-1]
b.ops.render.render(write_still=True)
