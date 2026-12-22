"""A-01 orbital anchorage. Blender 4.3, orthographic, transparent film."""
import bpy as b, os, random, sys
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=int(os.getenv('SAMPLES','36'))
S.cycles.max_bounces=0
S.cycles.use_light_tree=True
S.cycles.sample_clamp_indirect=1.5
S.cycles.adaptive_threshold=.035
S.cycles.adaptive_min_samples=6
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=int(os.getenv('SIZE','4608'))
S.world=b.data.worlds.new('Orbital fill')
S.world.color=(.087,.09,.11)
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
  for i,k in [(1,.19),(2,1.68)]:mix.inputs[i].default_value=(*[x*k for x in color],1)
  L(tex.outputs['Fac'],mix.inputs[0]);patina=n.new('ShaderNodeTexNoise');patina.inputs['Scale'].default_value=2.7
  patina.inputs['Detail'].default_value=6
  L(co.outputs['Object'],patina.inputs['Vector'])
  stain=n.new('ShaderNodeValToRGB')
  ramp=stain.color_ramp
  ramp.elements[0].position=.305;ramp.elements[0].color=(.19,.155,.133,1)
  ramp.elements[1].position=.53;ramp.elements[1].color=(1,1,1,1)
  L(patina.outputs['Fac'],stain.inputs[0])
  age=n.new('ShaderNodeMixRGB');age.blend_type='MULTIPLY';age.inputs[0].default_value=.82
  L(mix.outputs[0],age.inputs[1]);L(stain.outputs[0],age.inputs[2]);L(age.outputs[0],p['Base Color'])
  wear=n.new('ShaderNodeMapRange');wear.inputs[3].default_value=rough+.22;wear.inputs[4].default_value=rough-.16
  L(patina.outputs['Fac'],wear.inputs[0]);L(wear.outputs[0],p['Roughness'])
  bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.008;bump.inputs['Strength'].default_value=.082
  L(tex.outputs['Fac'],bump.inputs['Height']);L(bump.outputs[0],p['Normal'])
 return m
ivory=metal('Porcelain thermal tiles',(.395,.348,.256),.58,.44)
white=metal('Cool ceramic',(.336,.319,.313),.54,.41)
grey=metal('Pearl silver',(.285,.261,.248))
steel=metal('Brushed alloy',(.153,.176,.198),.74,.34)
rim=metal('Polished edges',(.76,.79,.84),.84,.22)
dark=metal('Gunmetal',(.08,.091,.109))
black=metal('Undercroft',(.017,.023,.032),.44)
rust=metal('Dock red',(.61,.122,.016),.49)
gold=metal('Copper',(.55,.28,.082))
ice=metal('Arc lamps',(.12,.72,1),0,.4,4.2)
lamp=metal('Habitat windows',(1,.32,.062),0,.5,1.14)
red=metal('Obstruction beacon',(1,.032,.006),0,.3,12)
paint=metal('Dock enamel',(.8,.71,.61),.22,.55,.44)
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
 mesh([[(rad*cos(u),rad*sin(u),z+off+k) for rad,off in [(r,h),(R,dz+h),(R,dz),(r,0)]] for k in [0] for u in [t-a+2*a*i/n for i in range(n+1)]],m)
# Meridian
snow=metal('Titanium frost',(.44,.404,.37),.48,.46)
navy=metal('Basalt',(.054,.078,.107),.72,.35)
azure=metal('Ion glass',(.024,.44,.89),0,.3,3.8)
amber=metal('Safety amber',(.66,.153,.022),.41,.45)
group=None
def begin(name):
 global group
 group=b.data.collections.new(name)
 S.collection.children.link(group)
def finish():
 for m,(v,f) in parts.items():
  data=b.data.meshes.new(m.name);data.from_pydata(v,[],f);data.update()
  obj=b.data.objects.new(group.name+' | '+m.name,data);group.objects.link(obj)
  data.materials.append(m)
  m.diffuse_color=tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)
  if m not in (lamp,red,ice,azure,paint):
   mod=obj.modifiers.new('Fasen','BEVEL');mod.width=.015;mod.segments=4;mod.limit_method='ANGLE';mod.angle_limit=.53
   mod.harden_normals=True
   mod.use_clamp_overlap=False
   mod.width=.007 if group.name[:2] in ('09','14','15','16','17','18','19') else .011
 parts.clear()
def sign(t,x,y,z,body,sz,turn=0):
 label=b.data.curves.new(body,'FONT');label.body=body
 label.align_x='CENTER';label.align_y='CENTER';label.size=sz
 label.space_character=1.09;label.offset=.012;label.extrude=.004;label.materials.append(paint)
 o=b.data.objects.new(body,label);group.objects.link(o)
 o.location=pt(t,x,y,z);o.rotation_euler=(pi/2,0,t+turn)
def band(z,r,h,n,m=lamp):
 disk(z,r,h*1.6,black,160)
 for i in range(n):
  t=i*tau/n
  fan(t,r-.014,r+.012,z-h/2,h*.69,pi/n*.48,m if i%7 and random.random()>.43 else steel,0,2)
 for k in (-1,1):disk(z+k*h*.87,r+.014,.032,grey,160)
def arch(t,path,w,h,m):
 mesh([[pt(t,x,y+j*w,z+k*h) for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]] for x,y,z in path],m)
def pole(t,r,y,z,h):
 disk(z,.12,.19,dark,20,t,r,y)
 for j in range(3):disk(z+h*(j+.5)/3,.045-.011*j,h/3,rim,12,t,r,y)
 disk(z+h,.032,.066,red,12,t,r,y)
begin('01 | Brücke')
lathe([(-1.3,1),(-.58,2.25),(-.23,2.78),(.53,2.76),(1.4,1.83),(2,1.7),(2.35,.96),(3.25,.78)],navy,12)
for z,r,h in [(-.44,2.52,.083),(.29,2.84,.124),(1.67,1.88,.085),(2.6,.99,.1),(3.22,.84,.065)]:
 band(z,r,h,84 if r>2 else 44)
for i in range(12):
 t=tau*i/12
 for r,R,z,dz,m in [(1.74,2.94,1.44,-.89,grey),(1.11,1.88,2.21,-.37,white),(.56,1,3.16,-.37,white)]:
  fan(t,r,R,z,.16,.247,m,dz,8)
  fan(t,R-.09,R+.022,z+dz-.027,.091,.249,steel,0,8)
  fan(t+.237,r,R,z+.156,.031,.009,rim,dz,8)
  if R>2:
   for j in range(3):
    fan(t-.1+j*.077,2.26,2.91,1.225,.02,.036,amber if i%3==0 else grey,-.48,1)
   box(t,2.73,0,-.071,.19,1.19,.25,steel)
   box(t,2.84,0,-.071,.05,1,.145,black)
   for j in range(6):box(t,2.87,.15*j-.375,-.06,.02,.07,.07,lamp if j%3 else dark)
   tube(pt(t,2.53,0,-.17),pt(t,1.04,0,-1.47),.1,grey)
 disk(2.4,.15,.4,dark,12,t,1.12)
disk(3.38,.79,.19,white)
for i,(x,y,z,h,w) in enumerate([(0,.4,3.43,4.23,.37),(.84,.9,2,2.68,.22),(-.93,.36,2,2.38,.23),(.22,-.41,3.4,1.78,.16),(-1.49,.47,1.6,1.87,.18)]):
 for k in range(5):
  disk(z+h*(.07+k*.135),w*(1.1-.14*k),h*.14,steel if k%2 else grey,12,0,x,y)
  disk(z+h*(.14+k*.135),w*(1.28-.14*k),.042,lamp if k==2 else dark,12,0,x,y)
 pole(0,x,y,z+h*.69,h*.31)
 for j in (-1,1):
  tube((x+w*j,y,z),(x+w*j,y,z+h*.88),.026,gold)
  if i<2:disk(z+h*.49,.105,.19,grey,16,0,x+w*j,y)
finish()
begin('02 | Reaktorkiel')
lathe([(-5.65,.42),(-5.34,.88),(-4.86,1.11),(-4.54,1.16),(-3.85,.89),(-1.35,1.04),(-.57,1.58)],navy,24)
for z,r in [(-5.34,.88),(-4.72,1.16),(-3.95,.96),(-1.41,1.16)]:
 band(z,r,.055,40,ice if z==-3.95 else lamp)
for i in range(16):
 t=tau*i/16+.07
 for z,r,h in [(-5.1,1,.27),(-4.47,1.14,.28),(-4.15,1.06,.15)]:
  fan(t,r-.12,r+.06,z,h,.174,grey if i%4 else ivory,0,1)
 box(t,.998,0,-2.62,.213,.31,2.25,steel if i%4 else grey)
 box(t,1.11,0,-2.46,.08,.19,1.66,amber if i%4==0 else black)
 tube(pt(t,1.15,.095,-3.76),pt(t,1.15,.095,-1.53),.026,rim)
 for k in range(6):box(t,1.159,0,-3.65+.37*k,.035,.15,.052,lamp if k==4 and i%3 else dark)
finish()
begin('03 | Verbindungsbrücken')
for t in [.37,pi-.37,pi/2]:
 for z in [.72,-.74]:
  box(t,5.48,0,z,6.7,.58,.36,black)
  for side in (-1,1):
   box(t,5.48,0,z+side*.24,6.72,.88,.12,grey)
   for j in range(15):
    u=2.49+.42*j
    tube(pt(t,u,side*.37,z-.21),pt(t,u+.4,side*.37,z+.21),.034,steel)
    box(t,u,side*.302,z,.058,.035,.06,lamp)
    box(t,u,0,z+.31,.39,.61,.039,white if j%5 else amber)
  for u in (2.9,5.1,7.8):box(t,u,0,z,.17,1,.78,steel)
finish()
# Split, twin-pronged annular armour
for side in [-1,1]:
 begin('04 | Backbord' if side<0 else '05 | Steuerbord')
 for i in range(17):
  a=.065
  t=pi/2+side*(i+.5)*a*2
  taper=max(0,(i-16)/4)
  R=10.82-taper*.48
  r=8.36+taper*.92
  for k in [-1,1]:
   z=k*.97
   fan(t,r,R,z-.29,.58,a-.001,steel,0,6)
   fan(t,r+.24,R-.18,z-.34,.68,a-.002,navy)
   for j in range(3):
    u=t+(j-1)*.042
    m=random.choice([white,white,snow,ivory,grey]) if k>0 else grey
    fan(u,r,r+.41,z+k*.13,.081,.0204,m,k*.38)
    fan(u,r+.4,R-.67,z+k*.49,.113,.0204,m,-k*.071)
    fan(u,R-.68,R,z+k*.42,.105,.0204,m,-k*.48)
    if i%5==1 or (j==1 and i%6==4):
     fan(u,R-.69,R,z+k*.42+.114,.021,.0206,amber,-k*.48)
    if k==1 and i%4==0:
     for l in range(2):
      box(u,r+.6+l*.35,0,z+.61,.3,.31,.025,steel if i%4==0 else m)
   fan(t,r-.04,R+.036,z-.27,.064,.064,grey)
   for u in [t+a-.003,t-a+.003]:
    tube(pt(u,r+.386,0,z+.59),pt(u,R-.635,0,z+.54),.018,steel)
   for j in range(-5,6):
    u=t+.011*j
    fan(u,r-.031,r+.03,z-.095,.081,.004,lamp if random.random()>.3 else dark)
   if i%4==1:
    for j in range(8):
     box(t,R-.35,j*.093-.316,z+.32,.42,.046,.16,steel)
    box(t,r+.59,0,z+.704,.62,.56,.22,navy)
    disk(z+.85,.19,.16,grey,18,t,r+.59)
  if i<17:
   fan(t,r+.44,R-.29,-.71,1.42,a,black)
   for j in range(4):
    u=t+j*.03-.045
    for radius in (r+.411,R-.29):
     box(u,radius,0,.025,.11,.203,1.21,steel)
     box(u,radius-.07,0,.12,.038,.105,.43,dark)
     for v in [-1,1]:box(u,radius-.08,v*.049,.39,.06,.065,.07,lamp if j else black)
   for h in [-.48,-.33,.54]:
    fan(t,r+.236,r+.318,h,.069,a,gold if h==-.33 else grey)
    fan(t,R-.16,R-.078,h,.069,a,steel)
   if i%3==1:
    box(t,r+.144,0,0,.43,.32,1.74,grey)
    box(t,R-.072,0,0,.27,.54,1.78,white)
  if i in (1,5,9,14):pole(t,r+.83,0,1.56,1.27 if i==1 else .79)
  
 finish()
for side in [-1,1]:
 begin('06 | Hangar West' if side<0 else '07 | Hangar Ost')
 t=-side*.55
 x=side*5.86;y=2.81
 def B(a,u,z,l,w,h,m):box(t,x+a*1.14,y+u*1.22,z,l*1.14,w*1.22,h,m)
 def P(a,u,z):return pt(t,x+a*1.14,y+u*1.22,z)
 B(0,.12,-1.17,3.98,5.55,.29,steel)
 B(0,0,-.99,3.65,5.26,.089,grey)
 B(0,.09,-.93,2.81,5.16,.038,navy)
 B(0,2.48,.21,3.94,.25,2.53,black)
 B(0,1.31,1.36,4.14,2.66,.25,steel)
 for j in range(10):
  B(0,.16+j*.242,1.541,3.97,.23,.162,white if j%4 else grey)
 for k in (-1,1):
  B(1.84*k,1.23,.13,.35,2.68,2.58,dark)
  B(1.86*k,-.079,.07,.45,.37,2.37,grey)
  B(1.61*k,-.11,.03,.045,.09,1.83,steel)
  B(1.35*k,1.21,.899,.1,2.54,.12,amber)
  tube(P(1.6*k,-.1,.94),P(1.22*k,-.1,1.23),.053,ice)
  for j in range(8):
   B(1.568*k,-2.433+j*.32,-.883,.048,.069,.029,lamp if j==0 else ice)
   B(k*.89,-2.25+j*.52,-.902,.022,.46,.012,ivory)
  for j in range(4):
   B(1.597*k,.34+j*.62,0,.148,.094,1.86,steel)
   B(1.5*k,.34+j*.62,.3,.04,.055,.73,azure)
  for j in range(5):B(k*1.35,1.73-.36*j,-.74,.34,.31,.38,grey if j%2 else rust)
  B(k*1.82,-1.32,-1.039,.176,2.61,.192,dark)
  for j in range(3):tube(P(k*.051,-2.32+.25*j,-.898),P(k*.36,-2.5+.25*j,-.898),.043,amber)
 for j in range(5):B(.54*j-1.08,-.32,1.21,.31,.086,.039,ice)
 B(0,-.35,.66,2.89,.216,.135,amber)
 for j in range(12):B(-1.32+j*.24,-.47,.66,.038,.05,.12,gold)
 for j in (-1,1):tube(P(.53+j*.133,-.35,.68),P(.53+j*.133,-.35,-.31),.012,rim)
 B(.53,-.35,-.44,.39,.33,.31,ivory)
 B(0,2.32,.19,2.85,.13,1.98,steel)
 for j in range(10):B(0,2.24,-.58+j*.147,2.6,.02,.116,navy)
 for j in range(9):B(-1.64+.41*j,-2.67,-1.13,.14,.054,.062,lamp)
 for j in (-1,1):
  o=link(b.data.objects.new('Docklight',b.data.lights.new('Bucht','POINT')))
  o.location=P(.96*j,-.23,.54);o.data.energy=64;o.data.color=(.26,.76,1);o.data.shadow_soft_size=.41
 for k in (-1,1):
  for j in range(3):
   B(1.879*k,.36+.824*j,.11,.128,.735,2,grey)
   for n in range(5):B(1.963*k,.36+.824*j,.29*n-.42,.059,.55,.18,navy)
   B(2.01*k,.36+.824*j,.85,.034,.28,.05,lamp)
  for j in range(5):
   B(k*1.133,.37+j*.412,1.67,.66,.28,.087,steel)
   B(k*1.133,.37+j*.412,1.72,.42,.18,.04,dark)
  B(k*1.84,-.27,.03,.18,.23,1.86,steel)
  B(k*1.84,-.393,.03,.087,.015,1.5,amber)
  for j in range(8):B(k*1.85,-.421,.2*j-.66,.119,.052,.09,navy)
  tube(P(1.54*k,-.295,-.78),P(1.54*k,-.295,.873),.022,ice)
  tube(P(1.54*k,-.295,.873),P(1.267*k,-.295,1.15),.026,ice)
  for j in range(4):B(k*1.22,-1.69+j*.31,-.795,.233,.245,.26,steel if j%2 else grey)
 B(0,-.18,1.42,3.47,.413,.264,navy)
 for j in range(10):B(-1.48+j*.329,-.398,1.42,.21,.03,.08,steel if j%3 else black)
 B(0,.93,1.66,1.25,1.42,.15,grey)
 for j in range(9):B(0,.64+j*.117,1.78,1.04,.063,.149,dark)
 finish()
begin('08 | Kennung')
t=-.766
box(t,0,-10.65,.03,3.28,.61,1.27,grey)
for k in [-1,1]:box(t,0,-10.98,.03+k*.61,3.32,.089,.059,rim)
sign(t,0,-10.993,.03,'A-01',.98)
finish()
begin('09 | Versorgungsleitungen')
for side in [-1,1]:
 for i in range(17):
  t=pi/2+side*(i+.5)*.13
  R=10.82-max(0,(i-16)/4)*.48
  r=8.36+max(0,(i-16)/4)*.92
  for k in (-1,1):
   if i<17:
    fan(t,R-.24,R+.06,k*.68,.079,.063,grey)
    for j in range(6):
     box(t,R-.1,j*.193-.48,.45*k,.22,.102,.107,grey if j else lamp)
    if i%4 in [1,2]:
     fan(t,R-.1,R+.019,k*.38,.073,.056,amber)
  if i%4==0 or i in [3,15]:
   for k in (-1,1):
    for j in range(3):box(t,r+.43+k*.13,j*.165-.17,1.73,.19,.107,.18,steel)
   box(t,r+.63,0,1.68,.47,.71,.12,dark)
   for j in range(5):box(t,r+.446+j*.092,0,1.76,.039,.49,.058,rim)
  if i<16:
   a=t+.064
   for z in (-1,1):
    box(a,R-.103,0,z,.32,.112,.44,steel)
    box(a,R+.058,0,z,.061,.092,.13,amber)
   if i%3==2:
    box(a,R-.056,0,0,.37,.31,2.38,grey)
    box(a,R+.143,0,0,.059,.21,1.52,navy)
    for j in range(9):box(a,R+.18,0,-.58+j*.15,.039,.173,.055,steel)
  if i<12:
   fan(t,9.52,9.63,1.52,.087,.065,gold)
   fan(t,9.72,9.89,1.47,.112,.065,steel)
   if i%5 in [2,3]:
    fan(t,8.48,9.12,1.593,.034,.064,amber)
  if i in (0,3,7,10):
   tube(pt(t,9.82,-.63,1.73),pt(t,9.82,.63,1.73),.22,grey,24)
   for k in [-.58,-.38,.38,.58]:
    tube(pt(t,9.82,k-.041,1.73),pt(t,9.82,k+.041,1.73),.239,steel,24)
  if i>=15:
   for j in range(4):
    box(t,r+.143,j*.24-.36,1.42,.25,.13,.134,steel)
    box(t,r+.143,j*.24-.36,1.51,.12,.09,.04,gold)
   for z in (-1,1):
    fan(t,r-.046,r+.018,z+.211,.041,.065,rim)
    box(t,r-.03,0,z+.19,.12,.15,.077,ice)
 for t in (side*.18+pi/2,side*.95+pi/2):
  box(t,9.42,0,1.81,.99,.74,.58,steel)
  box(t,9.42,0,2.15,1.13,.91,.23,navy)
  box(t,9.42,0,2.29,1.21,.96,.08,grey)
  for j in range(5):box(t,8.842,.16*j-.32,2.18,.026,.097,.072,lamp)
  pole(t,9.42,0,2.34,1.09)
finish()
begin('10 | Antennen und Wartung')
for i in range(12):
 t=i*tau/12
 for side in (-1,1):
  a=t+side*.193
  tube(pt(a,1.81,0,1.61),pt(a,2.83,0,.84),.038,steel)
  box(a,2.8,0,.67,.193,.112,.31,dark)
 if i%3!=0:
  for j in range(5):fan(t,2.1+j*.117,2.15+j*.117,1.354-j*.088,.046,.078,navy,-.034,1)
 if i%3==0:
  disk(1.63,.193,.68,navy,16,t,1.8)
  disk(1.92,.224,.117,grey,16,t,1.8)
  pole(t,1.8,0,1.96,.79)
for t in [0,pi]:
 for j in range(6):
  z=-3.48+.38*j
  box(t,1.21,0,z,.356,.41,.29,steel)
  box(t,1.398,0,z,.04,.32,.13,black)
  box(t,1.426,0,z,.019,.17,.047,lamp if j%3 else azure)
for t in [pi/2-.2,pi/2+.2]:
 tube(pt(t,.54,0,2.93),pt(t,.54,0,5.76),.082,steel)
 for j in range(12):disk(3.43+j*.18,.123,.052,gold if j%4 else lamp,12,t,.54)
finish()
begin('11 | Gabelarme')
for side in [-1,1]:
 for k in (-1,1):
  def beam(a,b,low,high,m,lo=0,hi=1):
   rows=[]
   for j in range(13):
    f=lo+(hi-lo)*j/12
    t=pi/2+side*(2.21+(.548 if k<0 else .471)*f)
    r=8.36+1.69*f**1.5;R=10.82-.49*f**2
    z=k*(.97+.19*f);h=1-.62*f**3
    rows.append([pt(t,r+(R-r)*u,0,z+v*h) for u,v in [(a,low),(b,low),(b,high),(a,high)][::-side]])
   mesh(rows,m)
  beam(.02,.98,-.38,.38,navy)
  beam(.04,.96,.38,.435,steel)
  beam(.0,.08,-.24,.32,grey)
  for j in range(8):
   f=j/8
   beam(.1,.79,.43,.518,white if j%3 else ivory,f+.002,f+.123)
   beam(.84,1,-.31,.45,amber if j==3 else grey,f+.002,f+.123)
   beam(.015,.057,.27,.39,ice if k<0 else steel,f+.02,f+.047)
   beam(.79,.84,.398,.47,black,f,f+.124)
   beam(.86,.99,.45,.52,dark,f+.02,f+.04)
  beam(.15,.83,-.22,.19,black,.995,1.008)
  beam(.33,.64,-.115,.115,red,.999,1.012)
 for i in range(4):
  t=pi/2+side*(2.21+.047*i)
  fan(t,8.94,10.55,-.87,1.76,.024,navy)
  for j in range(3):box(t,10.57,0,-.39+j*.37,.12,.3,.28,grey)
  box(t,10.65,0,0,.19,.099,1.5,amber if i==1 else steel)
finish()
begin('12 | Kielspanten')
for side in [-1,1]:
 def rib(a,b,y,w,m,start=0,end=1):
  rows=[]
  for j in range(25):
   t=(start+(end-start)*j/24)*1.31
   rows.append([(side*(.42+r*cos(t)),y+dy,-.17-r*1.24*sin(t)) for r,dy in [(a,-w),(b,-w),(b,w),(a,w)][::-side]])
  mesh(rows,m)
 rib(2.07,2.52,0,.38,steel)
 rib(2.12,2.45,-.39,.025,black)
 for j in range(9):
  rib(2.08,2.49,-.43,.04,amber if j==3 else white,j/9+.002,(j+1)/9-.002)
  rib(2.49,2.57,0,.41,grey,j/9+.002,(j+1)/9-.002)
 for j in range(3):box(0,side*(2.56+j*.2),0,-.13,.19,1.15,.84,grey if j!=1 else navy)
finish()
begin('13 | Fracht und Verladung')
for side in [-1,1]:
 t=-side*.55;x=side*5.86;y=2.81
 for j,(a,u,h) in enumerate([(1.43,-2.14,.36),(1.05,-2.11,.29),(1.49,-1.47,.58),(1.52,-.93,.44),(-1.39,.76,.35),(-1.02,1.43,.46)]):
  a*=side
  B(a,u,-.89+h/2,.32,.35,h,steel if j%3 else gold)
  for k in (-1,1):
   B(a+.122*k,u,-.89+h/2,.021,.365,h+.014,dark)
   B(a,u+.13*k,-.887+h,.31,.017,.025,grey)
  B(a,u-.18,-.89+h*.65,.092,.012,.042,ivory)
 for j in range(3):
  B(.53+j*.14-.14,-.35,-.44,.023,.34,.335,dark)
 for j in range(16):
  a=-1.38+j*.176
  tube(P(a,-.502,.58),P(a+.136,-.502,.727),.014,gold)
 for j in [-1,1]:
  B(j*1.04,-1.38,-.897,.013,2.24,.006,white)
  for m in range(6):B(j*.68,-2.3+m*.37,-.899,.107,.015,.008,ivory)
  for m in range(3):
   B(j*1.56,.31+m*.7,-.47,.065,.37,.044,ice)
   B(j*1.63,.32+m*.7,.54,.093,.37,.039,lamp)
  B(j*1.28,-.35,.66,.064,.26,.23,steel)
  tube(P(j*1.877,-.31,.8),P(j*1.4,-.31,1.47),.119,steel)
  B(j*1.82,-.32,-.63,.47,.53,.49,navy)
  B(j*1.82,-.61,-.63,.27,.09,.19,amber)
  light=link(b.data.objects.new('Verladung',b.data.lights.new('Boden','POINT')))
  light.location=P(j*.94,.98,.18);light.data.energy=38;light.data.color=(.38,.75,1);light.data.shadow_soft_size=.43
finish()
begin('14 | Funk und Hydraulik')
for side in (-1,1):
 x=side*.57
 tube((0,.48,4.76),(x,.48,5.75),.057,grey)
 u=Vector((.57*side,-.55,.59)).normalized()
 c=Vector((x,.48,5.75))
 tube(c,c+.089*u,.242,white,32)
 tube(c+.09*u,c+.29*u,.017,dark)
 tube(c+.22*u,c+.29*u,.04,gold)
 for i in [2,6,9,13,16]:
  t=pi/2+side*(i+.5)*.13
  box(t,9.12,0,1.73,1.58,.269,.41,steel)
  box(t,9.19,0,1.96,1.11,.228,.088,navy)
  for j in (-1,1):
   tube(pt(t,8.52,.185*j,1.81),pt(t,9.93,.185*j,1.81),.062,grey)
   for l in range(4):box(t,8.75+.29*l,.19*j,1.827,.061,.16,.19,dark)
  box(t,8.46,0,1.8,.29,.45,.68,dark)
  box(t,8.3,0,1.89,.051,.23,.076,lamp)
 for i in range(17):
  t=pi/2+side*(i+.5)*.13
  for j in range(5):
   u=t+.022*(j-2)
   box(u,8.32,0,-.927,.138,.17,.312,steel if i%2 else grey)
   if (j+i)%3:box(u,8.24,0,-.91,.039,.096,.041,lamp)
   box(u,10.804,0,-.92,.109,.209,.31,steel)
   box(u,10.872,0,-.97,.028,.12,.045,lamp if j%3 else black)
  if i%3==0:
   for j in range(6):
    box(t,9.66,.111*j-.26,1.577,.36,.065,.11,dark)
  for j in (-1,1):
   box(t,8.306,.416*j,.95,.15,.13,.48,grey)
   fan(t,8.24,8.41,.671,.09,.065,steel)
finish()

# SERVICE
begin('15 | Servicekanäle')
for side in (-1,1):
 for k in (-1,1):
  for j in range(10):
   f=(j+.5)/10
   t=pi/2+side*(2.21+(.548 if k<0 else .471)*f)
   r=8.36+1.69*f**1.5;R=10.82-.49*f**2
   z=k*(.97+.19*f);h=1-.62*f**3
   box(t,r+(R-r)*.79,0,z+.49*h,.11,.41 if k>0 else .52,.051,steel)
   box(t,r+(R-r)*.79,0,z+.531*h,.052,.23,.041,gold if j%4==0 else black)
   if j<7:
    box(t,r+(R-r)*.22,0,z+.551*h,.135,.29,.094,steel)
    box(t,r+(R-r)*.22,0,z+.607*h,.068,.168,.026,black)
   box(t,R,0,z-.2*h,.061,.32,.053,steel)
   if j%3==0:box(t,R+.031,0,z-.2*h,.021,.081,.037,lamp)
 for j in range(7):
  x=side*(3.25+j*.51)
  box(0,x,abs(x)*.39,.99,.43,.57,.07,white)
finish()
begin('16 | Panzerung und Revision')
random.seed(320)
def actuator(t,x,y,z,length,r):
 def rod(u,v,d,m):tube(pt(t,x,y+length*u,z),pt(t,x,y+length*v,z),r*d,m,20)
 rod(-.49,.49,.79,steel)
 rod(-.38,.38,1,white)
 for u in (-.43,-.23,.23,.43):rod(u-.022,u+.022,1.08,dark)
 rod(-.505,-.484,.49,black)
 rod(.484,.505,.49,black)
for side in [-1,1]:
 for i in range(17):
  t=pi/2+side*(i+.5)*.13
  for j in (-1,0,1):
   u=t+.042*j
   # Narrow expansion joints, individual lift lugs and access fasteners
   fan(u,9.17,9.187,1.566,.012,.02,dark,0,3)
   for a in (-.015,.015):
    for x in (8.89,9.98):
     disk(1.578-(x-8.89)*.052,.018,.02,dark,8,u+a,x)
   if random.random()<.42:
    box(u,9.44,0,1.562,.32,.282,.043,steel)
    box(u,9.44,0,1.587,.25,.212,.013,black)
    for k in range(4):box(u,9.349+.061*k,0,1.599,.028,.19,.021,grey)
   if i in (0,4,8,12,15):
    fan(u,9.91,10.15,1.541,.023,.019,amber if i!=0 else white,-.011,3)
   # Window recesses and side locks
   for x,sg in [(8.32,-1),(10.86,1)]:
    box(u,x,0,.92,.09,.312,.24,dark)
    box(u,x+.05*sg,0,.94,.037,.253,.139,black)
    for l in (-1,0,1):
     box(u,x+.075*sg,l*.074,.94,.018,.045,.045,lamp if random.random()<.34 else steel)
    box(u,x,0,1.083,.183,.327,.055,grey)
  for z in (-.57,.14):
   fan(t,10.51,10.69,z,.042,.064,steel)
  u=t+side*.059
  box(u,10.765,0,0,.236,.13,1.68,black)
  for j in (-1,1):
   tube(pt(u,10.896,.047*j,-.74),pt(u,10.896,.047*j,.74),.021,gold if i%4==0 else grey)
  for z in (-.57,-.2,.2,.57):box(u,10.91,0,z,.085,.173,.066,grey)
  if i in (0,8,14):
   for j in (-1,1):actuator(t,9.65+.195*j,0,1.776,1.15,.161)
  elif i%3==1:
   for j in (-1,1):
    box(t,9.61,.3*j,1.71,1.28,.181,.235,grey)
    box(t,9.67,.3*j,1.844,.69,.129,.054,navy)
   for j in range(7):
    box(t,9.17+j*.152,0,1.739,.065,.51,.084,steel)
  if i in (3,7,10,13,16):
   pole(t,10.035,0,1.67,.96)
finish()
begin('17 | Dockschleusen')
for side in (-1,1):
 t=-side*.55;x=side*5.86;y=2.81
 for k in (-1,1):
  for m in range(5):
   u=-2.32+.46*m
   B(k*.692,u,-.903,.012,.41,.009,steel)
   B(k*.782,u,-.908,.17,.011,.01,ivory)
   B(k*1.685,u,-.881,.105,.398,.078,steel)
   B(k*1.685,u,-.832,.069,.327,.023,black)
   for j in range(4):B(k*1.685,u-.117+j*.078,-.812,.082,.021,.022,grey)
  for j in range(4):
   B(k*1.51,-.296,-.51+j*.38,.166,.11,.075,navy)
   B(k*1.775,-.523,.3*j-.35,.145,.116,.174,grey)
   B(k*1.775,-.592,.3*j-.35,.081,.034,.058,black)
  tube(P(k*1.404,-.374,.89),P(k*1.157,-.374,1.12),.085,steel)
  for j in range(6):
   B(k*1.205,.327+j*.367,1.769,.718,.061,.084,grey)
  for j in range(4):
   B(k*1.79,-.67+j*.414,1.596,.247,.351,.198,dark)
   B(k*1.79,-.67+j*.414,1.725,.191,.321,.083,grey)
  for a in (-.12,.12):
   tube(P(k*1.757+a,-.608,-.72),P(k*1.757+a,-.608,.821),.027,gold)
  for j in range(2):
   a=k*(.76+j*.36)
   tube(P(a,-.087,1.547),P(a,2.25,1.645),.046,steel)
  B(k*.69,-2.61,-.94,1.21,.056,.055,steel)
  for j in range(5):B(k*(.35+.214*j),-2.64,-.94,.09,.036,.034,ice)
 for j in range(9):
  B(.325*j-1.3,-.56,.674,.154,.021,.046,black)
 for j in range(3):
  B(.53,-.534,-.53+j*.095,.387,.019,.019,gold)
 for j in range(5):
  B(0,-1.7+j*.357,-.907,1.37,.012,.007,steel)
finish()
begin('18 | Leitstand und Maschinenring')
for i in range(12):
 t=i*tau/12
 for j in (-1,1):
  a=t+j*.182
  box(a,2.852,0,.15,.197,.12,.559,steel)
  tube(pt(a,2.962,0,-.078),pt(a,2.962,0,.367),.033,gold)
  for z in (.034,.318):box(a,2.965,0,z,.067,.137,.05,grey)
  box(a,1.935,0,1.676,.21,.157,.427,steel)
  box(a,1.952,0,1.911,.239,.174,.059,white)
  tube(pt(a,1.793,0,1.627),pt(a,2.914,0,.806),.053,grey)
  for f in (.1,.83):
   box(a,1.793+f*1.121,0,1.639-.821*f,.135,.19,.152,steel)
 for r in (2.028,2.627):
  fan(t,r,r+.021,1.613-(r-1.74)*.742,.011,.237,black,-.016,6)
 for j in range(3):
  a=t+j*.099-.099
  box(a,2.763,0,-.27,.261,.227,.137,navy)
  box(a,2.899,0,-.27,.058,.186,.07,steel)
  box(a,1.693,0,1.529,.139,.158,.147,dark)
 if i in [0,2,4,6,8,10]:
  box(t,2.08,0,1.48,.78,.62,.477,grey)
  box(t,2.08,0,1.748,.65,.56,.091,white)
  for j in range(4):box(t,2.02+.113*j,0,1.824,.048,.43,.068,navy)
  box(t,2.48,0,1.498,.061,.451,.19,dark)
  for j in (-1,0,1):box(t,2.521,j*.116,1.498,.025,.069,.036,lamp)
 for j in (-1,1):
  tube(pt(t,1.127,j*.131,-3.74),pt(t,1.127,j*.131,-1.324),.044,steel)
 for j in range(4):
  box(t,1.164,0,-3.49+j*.539,.117,.386,.088,grey)
  box(t,1.231,0,-3.49+j*.539,.045,.205,.048,black)
finish()
begin('19 | Führungsschienen und Schleppwinden')
for side in (-1,1):
 for k in (-1,1):
  def rail(f,l,h):
   t=pi/2+side*(2.21+(.548 if k<0 else .471)*f)
   r=8.36+1.69*f**1.5;R=10.82-.49*f**2
   return pt(t,r+(R-r)*l,0,k*(.97+.19*f)+h*(1-.62*f**3))
  for j in range(16):
   f=j/16
   for l,h,r,m in [(.15,.55,.026,rim),(.79,.526,.025,steel),(.98,-.19,.025,grey)]:
    tube(rail(f,l,h),rail(f+.0625,l,h),r,m,12)
   if j<13:
    tube(rail(f,.98,-.13),rail(f+.05,.98,-.13),.019,black)
    tube(rail(f,.09,.55),rail(f+.011,.09,.55),.024,ice if k<0 and j%2==0 else grey)
   if j%2==1:
    tube(rail(f-.004,.18,.52),rail(f-.004,.82,.52),.013,steel)
    tube(rail(f-.012,.78,.549),rail(f+.012,.78,.549),.05,dark)
   if 2<j<11:
    tube(rail(f,.25,.535),rail(f+.041,.25,.535),.015,gold)
  for j in range(4):
   f=.09+j*.081
   t=pi/2+side*(2.21+(.548 if k<0 else .471)*f)
   actuator(t,10.826-.49*f*f,0,k*(.97+.19*f),.32,.081)
   for l in (-1,1):
    tube(rail(f-.024,.975,.292*l),rail(f+.024,.975,.292*l),.033,grey)
  for f in [.29,.66,.92]:
   p=rail(f,.51,.51)
   tube(p,(p[0],p[1],p[2]+.08),.049,steel,16)
   disk(p[2]+.091,.028,.021,red if k>0 else ice,12,0,p[0],p[1])
 for j in range(5):
  t=pi/2+side*(2.191+.045*j)
  for v in (-1,1):
   box(t,10.762,.147*v,0,.161,.097,1.31,grey)
   tube(pt(t,10.856,.147*v,-.55),pt(t,10.856,.147*v,.56),.028,steel)
  for n in range(6):
   box(t,10.762,0,-.476+.19*n,.161,.215,.097,black)
   box(t,10.85,0,-.476+.19*n,.031,.134,.05,lamp if n==j else grey)
finish()
begin('20 | Brückenträger und Querstreben')
for t in (.37,pi-.37,pi/2):
 for j in range(14):
  x=2.86+j*.37
  box(t,x,0,1.068,.357,.666,.085,white if j%3 else ivory)
  for k in (-1,1):
   box(t,x,.37*k,1.076,.356,.052,.095,grey)
   box(t,x,.37*k,1.155,.044,.058,.096,steel)
   tube(pt(t,x-.19,.373*k,1.19),pt(t,x+.19,.373*k,1.19),.019,grey)
   tube(pt(t,x,.421*k,.538),pt(t,x+.31,.421*k,.928),.022,white)
   if j%3==0:box(t,x,.438*k,.669,.068,.018,.062,lamp)
finish()
begin('21 | Kommunikation')
for i in range(12):
 t=i*pi/6
 for j in range(4):
  z=3.63+.565*j
  r=.421-.053*j
  tube((r*cos(t),.4+r*sin(t),z),((r-.048)*cos(t),.4+(r-.048)*sin(t),z+.469),.033,steel if i%2 else grey)
  disk(z+.067,.047,.061,gold if i%4==0 else black,12,0,r*cos(t),.4+r*sin(t))
 for j in range(4):
  box(t,1.112,0,-4.65+j*.139,.21,.177,.083,grey if j else dark)
  box(t,1.229,0,-4.65+j*.139,.029,.12,.052,black)
for side in (-1,1):
 t=-side*.55;x=side*5.86;y=2.81
 o=link(b.data.objects.new('Kranfluter',b.data.lights.new('Bucht','AREA')))
 o.location=P(0,-.93,.89);o.rotation_euler=(Vector(P(0,.17,-.87))-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=58;o.data.color=(.55,.87,1);o.data.shape='RECTANGLE';o.data.size=2.37;o.data.size_y=.19
 for j in range(4):
  B(.53+(j-1.5)*.084,-.536,-.43,.047,.031,.17,grey)
 for j in (-1,1):
  B(.53+.165*j,-.543,-.44,.027,.02,.247,amber)
  tube(P(.53+.153*j,-.41,.63),P(.53+.153*j,-.41,-.285),.009,gold)
  B(j*1.013,-.67,-.893,.037,.764,.009,ivory)
  for l in range(8):
   B(j*.979,-1.23+l*.119,-.897,.061,.039,.006,gold)
finish()

cam=link(b.data.objects.new('Orbital camera',b.data.cameras.new('Ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=24
cam.location=(-1.61,-25.9501,11.7);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-13,-3,13),8800,1.9,(1,.733,.535)),((9,8,7),1630,5,(.63,.76,1)),((4,-14,5),1250,8,(.94,.85,.82)),((-6,-3,-9),470,4,(1,.67,.38)),((-8,11,4),2760,3,(1,.73,.52))]:
 o=link(b.data.objects.new('Softbox',b.data.lights.new('Sunlight','AREA')))
 o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=power;o.data.size=size;o.data.color=col
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   view=area.spaces.active
   view.region_3d.view_distance=21
   view.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
   view.region_3d.view_perspective='ORTHO'
   view.overlay.show_overlays=False
   view.shading.color_type='MATERIAL'
   view.shading.show_cavity=True
if os.getenv('BLEND_OUT'):
 S.render.filepath='//A-01.png'
 b.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'],compress=True)
S.render.filepath=sys.argv[-1]
b.ops.render.render(write_still=True)
