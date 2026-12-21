"""A-01 orbital anchorage. Blender 4.3, orthographic, transparent film."""
import bpy as b, os, random, sys
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=int(os.getenv('SAMPLES','32'))
S.cycles.max_bounces=1
S.cycles.use_light_tree=True
S.cycles.sample_clamp_indirect=1.5
S.cycles.adaptive_threshold=.035
S.cycles.adaptive_min_samples=6
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=int(os.getenv('SIZE','4608'))
S.world=b.data.worlds.new('Orbital fill')
S.world.color=(.095,.12,.166)
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-.32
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
  p['Emission Color'].default_value=(*color,1);# Suppress isolated bright indirect samples in the shadowed hangars.
  ray=n.new('ShaderNodeLightPath');gain=n.new('ShaderNodeMath');gain.operation='MULTIPLY_ADD'
  gain.inputs[1].default_value=emit*.94;gain.inputs[2].default_value=emit*.06
  L(ray.outputs['Is Camera Ray'],gain.inputs[0]);L(gain.outputs[0],p['Emission Strength'])
 else:
  co=n.new('ShaderNodeTexCoord');tex=n.new('ShaderNodeTexNoise')
  L(co.outputs['Object'],tex.inputs['Vector']);tex.inputs['Scale'].default_value=13
  tex.inputs['Detail'].default_value=3
  mix=n.new('ShaderNodeMixRGB')
  for i,k in [(1,.31),(2,1.52)]:mix.inputs[i].default_value=(*[x*k for x in color],1)
  L(tex.outputs['Fac'],mix.inputs[0]);L(mix.outputs[0],p['Base Color'])
  bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.008;bump.inputs['Strength'].default_value=.082
  L(tex.outputs['Fac'],bump.inputs['Height']);L(bump.outputs[0],p['Normal'])
 return m
ivory=metal('Porcelain thermal tiles',(.395,.348,.256),.58,.44)
white=metal('Cool ceramic',(.34,.355,.343),.61,.39)
grey=metal('Pearl silver',(.206,.224,.24))
steel=metal('Brushed alloy',(.153,.176,.198),.74,.34)
rim=metal('Polished edges',(.76,.79,.84),.84,.22)
dark=metal('Gunmetal',(.08,.091,.109))
black=metal('Undercroft',(.017,.023,.032),.44)
rust=metal('Dock red',(.61,.122,.016),.49)
gold=metal('Copper',(.55,.28,.082))
ice=metal('Arc lamps',(.27,.71,1),0,.4,9)
lamp=metal('Habitat windows',(1,.49,.136),0,.5,8)
red=metal('Obstruction beacon',(1,.032,.006),0,.3,12)
paint=metal('Dock enamel',(.81,.914,1),.1,.4,1.24)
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
 # Rounded footprints on the large panels and bay sills.
 if min(l,w)>.24 and max(l,w)>.49:
  radius=min(l,w)*.29
  path=[]
  for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
   for j in range(7):
    a=pi*.5*(i+j/6)
    path.append((u*(l/2-radius)+radius*cos(a),v*(w/2-radius)+radius*sin(a)))
  mesh([[pt(t,x+u,y+v,z+k*h/2) for u,v in path] for k in (-1,1)],m)
  return
 mesh([[pt(t,x+i*l/2,y+j*w/2,z+k*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in (-1,1)],m)
def tube(p,q,r,m,n=10):
 u=(Vector(q)-Vector(p)).normalized();v=u.orthogonal().normalized();w=u.cross(v)
 mesh([[Vector(c)+r*(cos(i*tau/n)*v+sin(i*tau/n)*w) for i in range(n)] for c in (p,q)],m)
def lathe(profile,m,n=96,t=0,x=0,y=0):
 if n==96:n=224
 mesh([[pt(t,x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for z,r in profile],m)
def disk(z,r,h,m,n=96,t=0,x=0,y=0):
 lathe([(z-h/2,r),(z+h/2,r)],m,n,t,x,y)
def fan(t,r,R,z,h,a,m,dz=0,n=5):
 n=max(n,int(a*R*17))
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
    fan(t+(k-1)*.095,r,r+.619,z+.187-j*.042,.060,.0464,random.choice(([white,grey,grey,steel,ivory],[steel,dark,steel,grey,dark],[white,ivory,white,grey,white])[tier]),-.04,3)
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
# Recessed docking galleries along both edges. Each bay has a separate
# pressure door, lintel and guide lamps. Carry the plumbing past the piers.
 if i<2:
  for s in (-1,1):
   for j in range(10):
    x=4.37+j*.575
    y=.624-.038*(x-4)
    h=.26-.009*(x-4)
    box(t,x,s*(y+.017),z,.557,.115,h*2,steel)
    box(t,x,s*(y+.079),z,.498,.054,h*1.7,black)
    box(t,x,s*(y+.126),z+h*.83,.557,.124,.044,rim)
    box(t,x,s*(y+.124),z-h*.85,.552,.11,.056,grey)
    box(t,x-.247,s*(y+.12),z,.041,.087,h*1.77,grey)
    if j%3!=1:
     for k in (-1,1):
      box(t,x+k*.101,s*(y+.11),z-.036,.18,.034,.169,dark)
      box(t,x+k*.101,s*(y+.131),z-.043,.134,.023,.101,steel)
      box(t,x+k*.176,s*(y+.164),z+.025,.018,.036,.14,lamp)
     box(t,x,s*(y+.139),z+.139,.289,.034,.027,ice)
    else:
     for k in range(-4,5):
      box(t,x+k*.045,s*(y+.114),z-.012,.019,.073,.24,steel)
     box(t,x,s*(y+.147),z+.133,.393,.05,.04,rust)
    for k in (-1,1):
     box(t,x+k*.122,s*(y+.039),z+h+.015,.188,.161,.048,white if j%3 else grey)
    box(t,x,s*(y+.08),z-h-.042,.211,.144,.075,dark)
   for k in [0,1]:
    tube(pt(t,3.98,s*(.684+.06*k),z-.32),pt(t,9.91,s*(.462+.06*k),z-.262),.028,gold if k else steel)
   for j in range(4):
    x=6.17+j*.98
    y=2.53+.5*(x-5.75)/(R-6.25)
    tube(pt(t,x,s*y,z-.1),pt(t,x+.79,s*(y+.075),z-.1),.061,dark)
    tube(pt(t,x,s*y,z-.036),pt(t,x+.79,s*(y+.075),z-.036),.014,gold)
    box(t,x+.02,s*y,z-.101,.131,.162,.148,white)
    box(t,x+.02,s*y,z-.018,.073,.103,.03,ice if j%2 else lamp)
   for j,x in enumerate((4.38,6.54,8.22)):
    # Guide rails with sliding clamps and red end stops.
    for k in (-1,1):
     tube(pt(t,x+k*.126,s*.54,z-.197),pt(t,x+k*.126,s*1.39,z-.197),.029,rim)
     box(t,x+k*.18,s*1.392,z-.069,.074,.265,.089,rust)
    box(t,x,s*1.392,z-.268,.406,.20,.064,dark)
    box(t,x,s*1.505,z-.19,.304,.032,.069,black)
    for k in (-1,0,1):
     box(t,x+k*.09,s*1.533,z-.19,.06,.025,.04,lamp)
   tube(pt(t,9.78,s*.30,z-.12),pt(t,R-.16,s*.135,z-.022),.041,rim)
   for k in range(6):
    x=9.95+k*.21
    box(t,x,s*(.33-.026*k),z,.107,.079,.253-.019*k,white if k%3 else rust)
  for j in range(4,16):
   x=2.44+(R-2.44)*j/16
   level=z+.38-.063*j/16
   box(t,x,0,level,.31,.26-.075*j/16,.039,black)
   for k in range(-2,3):
    box(t,x+k*.054,0,level+.026,.026,.172-.053*j/16,.038,steel)
   for s in (-1,1):
    box(t,x,s*(.405-.25*j/16),level-.039,.467,.055,.032,rust if j%4==0 else grey)
    if j%2==0:
     box(t,x-.179,s*(.404-.25*j/16),level-.015,.067,.042,.024,lamp)
  # Long, readable station markings on the camera-facing side.
  s=1 if i==0 else -1
  x=7.21
  box(t,x,s*.692,z,1.58,.116,.53,dark)
  box(t,x,s*.756,z,1.48,.027,.421,black)
  for k in (-1,1):
   box(t,x,s*.756,z+.242*k,1.604,.075,.04,rim)
   box(t,x+k*.749,s*.773,z,.086,.041,.422,rust)
   box(t,x+k*.637,s*.786,z,.028,.034,.288,lamp)
  label=b.data.curves.new('Port marking','FONT')
  label.body='A-01';label.align_x='CENTER';label.align_y='CENTER'
  label.size=.448;label.space_character=1.09;label.extrude=.004
  label.materials.append(paint)
  sign=link(b.data.objects.new('A-01',label))
  sign.location=pt(t,x,s*.775,z)
  sign.rotation_euler=(pi/2,0,t+(pi if s==1 else 0))
# Repeated airlocks, heat exchangers and maintenance access on the three rings.
for tier in range(3):
 z=3.12+1.33*tier
 R=5.13-.046*tier
 for i in range(20):
  t=(i+.5)*tau/20+.085
  fan(t,R-.023,R+.029,z-.189,.191,.147,black)
  for j in range(-5,6):
   ang=t+j*.0246
   window(ang,R+.033,z-.102,.084,.057,ice if (i+tier)%5==0 else lamp if random.random()>.33 else dark)
  fan(t,R-.08,R+.043,z-.174,.018,.146,grey)
  # Outboard locking mechanisms at radial seams.
  a=t+.151
  box(a,R,0,z-.04,.227,.162,.368,steel)
  box(a,R+.093,0,z-.037,.086,.113,.276,grey)
  box(a,R+.143,0,z-.04,.024,.102,.136,black)
  box(a,R+.158,0,z-.02,.02,.061,.045,lamp if i%5 else ice)
  for k in (-1,1):
   box(a,R-.053,k*.111,z+.109,.241,.043,.041,rim)
  for side in (-1,1):
   a=t+side*.119
   for j in range(3):
    box(a,4.708+j*.077,0,z+.171-j*.006,.041,.109,.033,steel)
   disk(z+.174,.036,.041,grey,10,a,4.527)
   box(a,3.723,0,z+.243,.271,.075,.052,grey)
   tube(pt(a,3.626,0,z+.274),pt(a,4.378,0,z+.219),.021,steel)
  if i%5!=1:
   a=t+.019*(1 if i%2 else -1)
   if i%2:
    fan(a,3.812,4.271,z+.208,.032,.058,dark,-.031)
    for k in range(7):
     fan(a,3.834+k*.062,3.861+k*.062,z+.24-.004*k,.026,.051,grey if k%2 else steel)
    box(a,4.349,0,z+.192,.058,.318,.026,rust)
   else:
    disk(z+.207,.196,.059,steel,28,a,4.044)
    disk(z+.239,.15,.024,black,28,a,4.044)
    disk(z+.252,.116,.022,grey,16,a,4.044)
    box(a,4.044,0,z+.267,.142,.046,.023,dark)
   fan(t,4.628,4.676,z+.158,.021,.081,grey)
  # A ladder of light underneath each of the shadowed inner galleries.
  for side in (-1,1):
   box(t,3.296,side*.332,z+.463,.074,.041,.422,rim)
   box(t,3.29,side*.169,z+.344,.033,.224,.031,steel)
   box(t,3.305,side*.169,z+.28,.02,.148,.019,gold)
   for k in range(3):
    box(t,3.15,side*(.587+k*.083),z+.414,.093,.041,.486,grey)
  if i%5==1:
   for j in range(3):
    box(t,3.976+j*.143,0,z+.243-j*.011,.076,.141,.032,ivory)
# Shielded power trunk, umbilicals and collars down the spindle.
for i in range(8):
 t=tau*i/8
 for side in (-1,1):
  tube(pt(t,.814,.182*side,-3.36),pt(t,.814,.182*side,1.365),.034,gold if side==1 else grey)
 for j in range(6):
  z=1.12-.747*j
  box(t,.862,0,z,.132,.529,.105,dark)
  box(t,.934,0,z,.031,.424,.057,grey)
  box(t,.962,0,z,.026,.165,.029,ice if i%2 else lamp)
 for j in range(4):
  z=-6.22+j*.616
  r=.732+j*.11
  for k in range(4):
   box(t,r+.09,-.126+k*.081,z+.46,.056,.046,.133,steel)
  for side in (-1,1):
   box(t,r+.089,side*.186,z+.228,.06,.023,.306,rust if j==2 else steel)
for i in range(4):
 t=i*pi/2+.24
 for j in range(9):
  z=.864-j*.24
  x=1.935-.034*j
  box(t,x,0,z,.094,.36,.19,grey)
  box(t,x+.049,0,z,.024,.292,.118,black)
  box(t,x+.064,0,z+.019,.015,.218,.029,lamp if j%4==0 else steel)
 for s in (-1,1):
  for j in range(5):
   z=.93-j*.718
   box(t,1.79-.026*j,s*.264,z,.24,.13,.106,grey)
  tube(pt(t,1.79,s*.277,1.23),pt(t,1.63,s*.277,-2.564),.031,gold)
 for j in range(4):
  box(t,1.745,0,-1.45-j*.194,.086,.382,.103,rust if j%2 else grey)
# Small navigation dishes between the command-deck buttresses.
for i in range(4):
 t=i*pi/2+.319
 x=1.89
 disk(7.451,.154,.302,dark,24,t,x)
 disk(7.596,.229,.08,rim,28,t,x)
 lathe([(7.615,.09),(7.758,.28),(7.812,.314),(7.825,.298),(7.699,.063)],white,32,t,x)
 for j in range(3):
  a=j*tau/3
  tube(pt(t,x+.276*cos(a),.276*sin(a),7.8),pt(t,x,0,8.016),.012,steel)
 disk(8.019,.044,.086,gold,12,t,x)
# Nose cap and lock collars on the lower service pylons.
for i in range(4):
 t=i*pi/2+.24
 for j in range(5):
  z=-2.83-j*.415
  x=1.547 if j==0 else 1.601-(j-.5)*.136
  box(t,x,0,z,.215,.408,.207,dark)
  box(t,x+.112,0,z+.04,.063,.366,.123,steel if j!=1 else rust)
  box(t,x+.144,0,z+.056,.027,.257,.027,ivory if j else lamp)
for i in range(16):
 t=tau*i/16
 box(t,.693,0,8.162,.166,.024,.094,steel)
 box(t,.429,0,8.29,.109,.13,.087,grey)
 if i%2==0:
  disk(8.42,.043,.125,grey,12,t,.57)
  disk(8.486+.22*((i//2)%3),.021,.038,lamp,10,t,.57)
for i in range(12):
 t=tau*i/12
 box(t,2.314,0,-9.25,.07,.29,.12,dark)
 box(t,2.358,0,-9.226,.04,.172,.051,lamp if i%2 else grey)
# Weathered decks, recessed bays, and pressure-lit control towers.
slate=metal('Titanium-blue',(.09,.125,.159),.66,.47)
ochre=metal('Service ochre',(.72,.283,.048),.3,.46)
glass=metal('Docking slit',(.065,.32,.56),0,.3,4)
def tower(t,r,y,z,h,w):
 # Bell-shaped pressure shell and a continuous glazed observation gallery.
 def turn(profile,m):
  lathe([(z+dz*h,rad*w) for dz,rad in profile],m,72,t,r,y)
 turn([(0,.88),(.035,.89),(.09,.81),(.17,.655),(.26,.556),(.37,.49),(.59,.412),(.68,.417),(.735,.48),(.80,.68),(.84,.72)],steel)
 for dz,rad in [(.075,.86),(.235,.607),(.28,.569),(.651,.456),(.7,.47),(.815,.72)]:
  disk(z+h*dz,w*rad,.035,grey,72,t,r,y)
 turn([(.819,.68),(.86,.76),(.94,.76),(.954,.722)],black)
 for j in range(32):
  a=j*tau/32
  tube(pt(t,r+w*.759*cos(a),y+w*.759*sin(a),z+h*.871),pt(t,r+w*.759*cos(a),y+w*.759*sin(a),z+h*.926),w*.047,glass if j%8==0 else lamp if j%4 else steel)
  if j%4==0:
   for lo,hi,rl,rh in [(.12,.32,.78,.54),(.32,.68,.54,.442),(.68,.798,.442,.68)]:
    tube(pt(t,r+w*rl*cos(a),y+w*rl*sin(a),z+h*lo),pt(t,r+w*rh*cos(a),y+w*rh*sin(a),z+h*hi),w*.056,grey)
 turn([(.939,.76),(.95,.83),(.97,.836),(.99,.78),(1.024,.57),(1.04,.36),(1.05,.14)],white)
 for dz,rad,mat in [(.844,.768,rim),(.848,.782,gold),(1.034,.456,steel),(1.062,.236,grey),(1.091,.139,black)]:
  disk(z+h*dz,w*rad,.039,mat,72,t,r,y)
 tube(pt(t,r,y,z+h),pt(t,r,y,z+h*1.28),.018,rim)
 tube(pt(t,r,y,z+h*1.055),pt(t,r+w*.26,y,z+h*1.295),.012,steel)
 disk(z+h*1.315,.034,.057,red,16,t,r+w*.26,y)
for t,r,z,h,w in [(2.8,3.98,5.95,2.88,.63),(2.54,4,5.94,1.59,.48),(.34,4.14,5.95,1.84,.57),(1.54,3.47,6,2.36,.42),(-2.885,5.67,1.85,.94,.46),(-.61,8.48,1.82,.85,.39)]:
 tower(t,r,0,z,h,w)
# Two projecting cargo aprons. Recessed doors, warning bars and landing strips.
for t in [-1.34,-2.36,.05]:
 z=4.46
 box(t,4.99,0,z-.17,2.34,1.96,.29,dark)
 box(t,5.31,0,z,1.86,1.83,.07,steel)
 box(t,5.34,0,z+.045,1.78,1.35,.04,black)
 box(t,4.53,0,z+.46,.41,1.96,.92,slate)
 box(t,4.76,0,z+.426,.093,1.52,.72,black)
 box(t,4.83,0,z+.4,.04,1.27,.51,glass)
 for j in range(-4,5):
  box(t,4.866,j*.14,z+.38,.03,.116,.44,dark if j%3 else steel)
  box(t,4.893,j*.14,z+.59,.04,.108,.038,ice)
 for sign in [-1,1]:
  box(t,4.91,sign*.865,z+.42,.73,.265,.88,grey)
  box(t,5.29,sign*.865,z+.42,.068,.207,.64,ochre)
  for j in range(4):
   box(t,5.34,sign*.865,z+.22+.13*j,.046,.226,.069,black)
  box(t,5.5,sign*.834,z+.1,1.48,.152,.19,slate)
  tube(pt(t,4.47,sign*.861,z-1.11),pt(t,6.11,sign*.861,z-.26),.091,steel)
  for j in range(6):
   box(t,5.03+j*.21,sign*.59,z+.077,.118,.043,.018,ice if j%3 else lamp)
  for j in range(3):
   box(t,6.18,sign*(.17+.24*j),z-.139,.05,.164,.063,lamp)
 box(t,5.034,0,z+.863,.61,1.59,.135,steel)
 box(t,5.35,0,z+.819,.024,1.36,.061,ice)
for i in range(20):
 t=(i+.5)*tau/20+.085
 # Ribbed external radiators, pipes and asymmetric heavy plating
 if i%5 in [2,3]:
  fan(t,3.3,4.97,6.053,.066,.136,slate,-.098)
  for k in range(9):
   fan(t+(k-4)*.027,3.39,4.93,6.13,.027,.0052,steel,-.101)
  for j in (-1,1):
   tube(pt(t,3.45,j*.444,6.11),pt(t,4.94,j*.669,6.07),.038,gold)
 if i%5==1:
  fan(t,4.51,4.94,6.016,.043,.135,ochre,-.024)
  for k in [-1,0,1]:
   fan(t+k*.062,4.56,4.89,6.061,.014,.016,black,-.019)
 for z in (3.15,4.48):
  for j in range(7):
   window(t+.035*(j-3),3.49,z+.69,.087,.089,lamp if random.random()>.33 else black)
  if i%5 in (0,4):
   for j in (-1,1):
    tube(pt(t,4.94,.39*j,z+.04),pt(t,4.56,.39*j,z+1.06),.094,grey)
    tube(pt(t,4.96,.38*j,z+.07),pt(t,4.55,-.38*j,z+1.05),.042,steel)
# Service collars and cryogenic conduits around the central power core
for z,r in [(-2.7,1.32),(-.48,1.27),(-6.48,.74)]:
 disk(z,r,.24,dark)
 disk(z+.121,r+.028,.056,steel)
 for i in range(24):
  t=i*tau/24
  fan(t,r-.025,r+.03,z-.052,.088,.101,glass if i%4 else lamp)
for i in range(10):
 t=i*tau/10
 tube(pt(t,.985,0,-2.62),pt(t,.985,0,1.23),.059,glass if i%2 else gold)
 for z in (-2.23,-1.98,-1.49,-1.24,-.93):
  box(t,1.041,0,z,.091,.178,.081,steel)

# Rolled deck edges with recessed brass seams.
def hoop(radius,z,thick,m):
 rows=[]
 for j in range(321):
  a=tau*j/320
  rows.append([pt(a,radius+thick*cos(i*tau/16),0,z-thick*sin(i*tau/16)) for i in range(16)])
 mesh(rows,m)
for tier in range(3):
 z=3.12+1.33*tier
 r=5.13-.046*tier
 hoop(r+.042,z+.045,.082,grey)
 hoop(r+.104,z+.062,.024,rim)
 hoop(r+.041,z-.214,.058,steel)
 hoop(r+.081,z-.19,.015,gold)
hoop(3.21,6.78,.086,steel)
hoop(3.26,6.8,.026,rim)
lathe([(8.1,.795),(8.16,.781),(8.23,.73),(8.313,.61),(8.38,.46),(8.417,.28),(8.43,.075)],grey)
hoop(.775,8.125,.029,rim)
lathe([(-9.57,1.79),(-9.53,2.18),(-9.46,2.357),(-9.38,2.426),(-9.345,2.426)],steel)
hoop(2.414,-9.327,.067,grey)
hoop(2.408,-9.413,.033,gold)
for a in (-2.885,-.61):
 for side in (-1,1):
  for z0,z1,r,m in [(1.31,1.39,.043,grey),(1.862,1.79,.037,rim)]:
   tube(pt(a,3.98,.735*side,z0),pt(a,9.87,.51*side,z1),r,m,20)
# Keep materials separate for editing.
for m,(v,f) in parts.items():
 data=b.data.meshes.new(m.name);data.from_pydata(v,[],f);data.update()
 o=link(b.data.objects.new(m.name,data));data.materials.append(m)
 if m not in (lamp,red,ice,black):
  mod=o.modifiers.new('Machined edges','BEVEL');mod.width=.022;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.62
  mod.harden_normals=True
cam=link(b.data.objects.new('Orbital camera',b.data.cameras.new('Ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=24
cam.location=(0,-26,15);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((10,-4,12),4450,6,(1,.94,.82)),((-7,5,6),3280,6,(.49,.72,1)),((-6,-10,2),1060,8,(.62,.76,1)),((5,-3,-9),621,4,(1,.67,.38))]:
 o=link(b.data.objects.new('Softbox',b.data.lights.new('Sunlight','AREA')))
 o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=power;o.data.size=size;o.data.color=col
if os.getenv('BLEND_OUT'):
 S.render.filepath='//A-01.png'
 b.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'],compress=True)
S.render.filepath=sys.argv[-1]
b.ops.render.render(write_still=True)
