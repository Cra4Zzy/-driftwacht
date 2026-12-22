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
S.use_nodes=True
nodes=S.node_tree.nodes
glow=nodes.new('CompositorNodeGlare')
glow.glare_type='FOG_GLOW';glow.quality='HIGH';glow.threshold=1.42;glow.size=7
S.node_tree.links.new(nodes['Render Layers'].outputs['Image'],glow.inputs['Image'])
S.node_tree.links.new(glow.outputs[0],nodes['Composite'].inputs['Image'])
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=int(os.getenv('SIZE','4608'))
S.world=b.data.worlds.new('Orbital fill')
S.world.color=(.062,.072,.098)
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
  age=n.new('ShaderNodeMixRGB');age.blend_type='MULTIPLY';age.inputs[0].default_value=.62
  L(mix.outputs[0],age.inputs[1]);L(stain.outputs[0],age.inputs[2]);L(age.outputs[0],p['Base Color'])
  wear=n.new('ShaderNodeMapRange');wear.inputs[3].default_value=rough+.22;wear.inputs[4].default_value=rough-.16
  L(patina.outputs['Fac'],wear.inputs[0]);L(wear.outputs[0],p['Roughness'])
  bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.008;bump.inputs['Strength'].default_value=.082
  L(tex.outputs['Fac'],bump.inputs['Height']);L(bump.outputs[0],p['Normal'])
 return m
ivory=metal('Porcelain thermal tiles',(.395,.348,.256),.58,.44)
white=metal('Cool ceramic',(.328,.302,.288),.52,.46)
grey=metal('Pearl silver',(.287,.261,.243))
steel=metal('Brushed alloy',(.153,.176,.198),.74,.34)
rim=metal('Polished edges',(.76,.79,.84),.84,.22)
dark=metal('Gunmetal',(.08,.091,.109))
black=metal('Undercroft',(.017,.023,.032),.44)
rust=metal('Dock red',(.61,.122,.016),.49)
gold=metal('Copper',(.55,.28,.082))
ice=metal('Arc lamps',(.12,.77,1),0,.4,3.8)
lamp=metal('Habitat windows',(1,.33,.045),0,.5,1.72)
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
snow=metal('Titanium frost',(.365,.335,.315),.49,.47)
navy=metal('Basalt',(.054,.078,.107),.72,.35)
azure=metal('Ion glass',(.024,.44,.89),0,.3,3.8)
amber=metal('Safety amber',(.51,.113,.013),.44,.47)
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
finish()
begin('33 | Funkaufbau')
for i,(x,y,z,h,w) in enumerate([(0,.4,3.43,4.23,.23),(.84,.9,2,2.68,.14),(-.93,.36,2,2.38,.15),(.22,-.41,3.4,1.78,.106),(-1.49,.47,1.6,1.87,.12)]):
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
    if k==1 and i in (3,13):
     for l in range(2):
      box(u,r+.6+l*.35,0,z+.61,.3,.31,.025,steel if i%4==0 else m)
   fan(t,r-.04,R+.036,z-.27,.064,.064,grey)
   for u in [t+a-.003,t-a+.003]:
    tube(pt(u,r+.386,0,z+.59),pt(u,R-.635,0,z+.54),.018,steel)
   for j in range(-5,6):
    u=t+.011*j
    fan(u,r-.031,r+.03,z-.095,.081,.004,lamp if random.random()>.3 else dark)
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
 t=-side*.532
 x=side*6.52;y=2.88
 def B(a,u,z,l,w,h,m):box(t,x+a*1.25,y+u*1.29,z,l*1.25,w*1.29,h,m)
 def P(a,u,z):return pt(t,x+a*1.25,y+u*1.29,z)
 B(0,.12,-1.104,3.98,5.55,.157,steel)
 B(0,0,-.99,3.65,5.26,.089,grey)
 B(0,.09,-.93,2.81,5.16,.038,navy)
 B(0,2.48,.21,3.94,.25,2.53,black)
 B(0,1.31,1.36,4.14,2.66,.25,steel)
 for k in (-1,1):
  B(1.84*k,1.23,.13,.35,2.68,2.58,dark)
  B(1.86*k,-.079,.07,.45,.37,2.37,grey)
  B(1.61*k,-.11,.03,.045,.09,1.83,steel)
  B(1.35*k,1.21,.899,.1,2.54,.12,amber)
  tube(P(1.6*k,-.1,.94),P(1.22*k,-.1,1.23),.053,ice)
  for j in range(8):
   B(1.568*k,-2.433+j*.32,-.883,.04,.063,.029,lamp if j==0 else ice)
   B(k*.89,-2.25+j*.52,-.902,.022,.46,.012,ivory)
  for j in range(4):
   B(1.597*k,.34+j*.62,0,.148,.094,1.86,steel)
   B(1.5*k,.34+j*.62,.3,.04,.055,.73,azure)
  for j in range(5):B(k*1.35,1.73-.36*j,-.74,.34,.31,.38,grey if j%2 else rust)
  B(k*1.82,-1.32,-1.039,.176,2.61,.192,dark)
  for j in range(3):tube(P(k*.051,-2.32+.25*j,-.898),P(k*.36,-2.5+.25*j,-.898),.043,amber)
 for j in range(5):B(.54*j-1.08,-.56,1.188,.388,.069,.032,ice)
 B(0,-.35,.66,2.89,.216,.121,gold)
 for j in range(12):B(-1.32+j*.24,-.47,.66,.038,.05,.12,gold)
 for j in (-1,1):tube(P(.53+j*.133,-.35,.68),P(.53+j*.133,-.35,-.31),.012,rim)
 B(.53,-.35,-.44,.39,.33,.31,ivory)
 B(0,2.32,.19,2.85,.13,1.98,steel)
 for j in range(10):B(0,2.24,-.58+j*.147,2.6,.02,.116,navy)
 for j in range(9):B(-1.64+.41*j,-2.67,-1.097,.094,.054,.032,steel)
 for j in (-1,1):
  o=link(b.data.objects.new('Docklight',b.data.lights.new('Bucht','POINT')))
  o.location=P(.96*j,-.23,.54);o.data.energy=44;o.data.color=(.26,.76,1);o.data.shadow_soft_size=.41
 for k in (-1,1):
  for j in range(3):
   B(1.879*k,.36+.824*j,.11,.128,.735,2,grey)
   for n in range(5):B(1.963*k,.36+.824*j,.29*n-.42,.059,.55,.18,navy)
   B(2.01*k,.36+.824*j,.85,.034,.28,.05,lamp)
  B(k*1.84,-.27,.03,.18,.23,1.86,steel)
  B(k*1.84,-.393,.03,.087,.015,1.5,amber)
  for j in range(8):B(k*1.85,-.421,.2*j-.66,.119,.052,.09,navy)
  tube(P(1.54*k,-.295,-.78),P(1.54*k,-.295,.873),.022,ice)
  tube(P(1.54*k,-.295,.873),P(1.267*k,-.295,1.15),.026,ice)
  
 B(0,-.18,1.42,3.47,.413,.264,navy)
 for j in range(10):B(-1.48+j*.329,-.398,1.42,.21,.03,.08,steel if j%3 else black)
 finish()
begin('08 | Kennung')
t=-.811
box(t,0,-10.65,.03,3.28,.939,1.41,grey)
for k in [-1,1]:box(t,0,-11.115,.03+k*.69,3.34,.079,.059,steel)
sign(t,0,-11.134,.03,'A-01',1.06)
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
  if i<16:
   a=t+.064
   for z in (-1,1):
    box(a,R-.103,0,z,.32,.112,.44,steel)
    box(a,R+.058,0,z,.061,.092,.13,amber)
   if i%3==2:
    box(a,R-.056,0,0,.37,.31,2.38,grey)
    box(a,R+.143,0,0,.059,.21,1.52,navy)
    for j in range(9):box(a,R+.18,0,-.58+j*.15,.039,.173,.055,steel)
  if i>=15:
   for j in range(4):
    box(t,r+.143,j*.24-.36,1.42,.25,.13,.134,steel)
    box(t,r+.143,j*.24-.36,1.51,.12,.09,.04,gold)
   for z in (-1,1):
    fan(t,r-.046,r+.018,z+.211,.041,.065,rim)
    box(t,r-.03,0,z+.19,.12,.15,.077,ice)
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
finish()
begin('34 | Antennenfuß')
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
    t=pi/2+side*(2.21+(.534 if k<0 else .382)*f)
    r=8.36+1.525*f**1.26;R=10.82-.435*f**2
    z=k*(.94+.068*f);h=1-.388*f**3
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
 t=-side*.532;x=side*6.52;y=2.88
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
  light.location=P(j*.94,.98,.18);light.data.energy=52;light.data.color=(.38,.75,1);light.data.shadow_soft_size=.43
finish()
begin('35 | Parabolspiegel')
for side in (-1,1):
 x=side*.65
 tube((0,.48,4.76),(x,.48,5.75),.057,grey)
 u=Vector((.57*side,-.55,.59)).normalized()
 c=Vector((x,.48,5.75))
 tube(c,c+.089*u,.242,white,32)
 tube(c+.09*u,c+.29*u,.017,dark)
 tube(c+.22*u,c+.29*u,.04,gold)
finish()
begin("14 | Hydraulik")
for side in (-1,1):
 for i in [2,9,16]:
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
   t=pi/2+side*(2.21+(.534 if k<0 else .382)*f)
   r=8.36+1.525*f**1.26;R=10.82-.435*f**2
   z=k*(.94+.068*f);h=1-.388*f**3
   box(t,r+(R-r)*.79,0,z+.49*h,.11,.41 if k>0 else .52,.051,steel)
   box(t,r+(R-r)*.79,0,z+.531*h,.052,.23,.041,gold if j%4==0 else black)
   if j<7:
    box(t,r+(R-r)*.22,0,z+.551*h,.135,.29,.094,steel)
    box(t,r+(R-r)*.22,0,z+.607*h,.068,.168,.026,black)
   box(t,R,0,z-.2*h,.061,.32,.053,steel)
   if j%3==0:box(t,R+.031,0,z-.2*h,.021,.081,.037,lamp)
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
  if i in (3,7,10,13,16):
   pole(t,10.035,0,1.67,.96)
finish()
begin('17 | Dockschleusen')
for side in (-1,1):
 t=-side*.532;x=side*6.52;y=2.88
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
  for a in (-.12,.12):
   tube(P(k*1.757+a,-.608,-.72),P(k*1.757+a,-.608,.821),.027,gold)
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
   t=pi/2+side*(2.21+(.534 if k<0 else .382)*f)
   r=8.36+1.525*f**1.26;R=10.82-.435*f**2
   return pt(t,r+(R-r)*l,0,k*(.94+.068*f)+h*(1-.388*f**3))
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
   t=pi/2+side*(2.21+(.534 if k<0 else .382)*f)
   actuator(t,10.826-.49*f*f,0,k*(.94+.068*f),.32,.081)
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
  r=.288-.046*j
  tube((r*cos(t),.4+r*sin(t),z),((r-.048)*cos(t),.4+(r-.048)*sin(t),z+.469),.033,steel if i%2 else grey)
  disk(z+.067,.047,.061,gold if i%4==0 else black,12,0,r*cos(t),.4+r*sin(t))
finish()
begin("36 | Kieldüsen")
for i in range(12):
 t=i*pi/6
 for j in range(4):
  box(t,1.112,0,-4.65+j*.139,.21,.177,.083,grey if j else dark)
  box(t,1.229,0,-4.65+j*.139,.029,.12,.052,black)
finish()
begin('42 | Torfluter')
for side in (-1,1):
 t=-side*.532;x=side*6.52;y=2.88
 o=link(b.data.objects.new('Kranfluter',b.data.lights.new('Bucht','AREA')))
 o.location=P(0,-.93,.89);o.rotation_euler=(Vector(P(0,.17,-.87))-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=47;o.data.color=(.55,.87,1);o.data.shape='RECTANGLE';o.data.size=2.37;o.data.size_y=.19
 for j in range(4):
  B(.53+(j-1.5)*.084,-.536,-.43,.047,.031,.17,grey)
 for j in (-1,1):
  B(.53+.165*j,-.543,-.44,.027,.02,.247,amber)
  tube(P(.53+.153*j,-.41,.63),P(.53+.153*j,-.41,-.285),.009,gold)
  B(j*1.013,-.67,-.893,.037,.764,.009,ivory)
  for l in range(8):
   B(j*.979,-1.23+l*.119,-.897,.061,.039,.006,gold)
finish()

# Factory-built ring bays, repeated as linked Blender collections.
def module(name,placements,segments):
 global group
 finish()
 for o in group.objects:
  for mod in o.modifiers:
   mod.width=.0035;mod.segments=segments
 S.collection.children.unlink(group)
 source=group
 begin(name)
 for t,x,y,z in placements:
  ob=b.data.objects.new(name,None);group.objects.link(ob)
  ob.instance_type='COLLECTION';ob.instance_collection=source
  ob.location=pt(t,x,y,z);ob.rotation_euler.z=t
  ob.empty_display_size=.065
def lock(t,x,y,z,r):
 disk(z,r,.019,steel,16,t,x,y)
 disk(z+.013,r*.71,.018,dark,6,t,x,y)
 box(t,x,y,z+.024,r*.87,r*.18,.004,grey)
sectors=[(pi/2+s*(i+.5)*.13,0,0,0) for s in [-1,1] for i in range(17)]
begin('22 | Wartungskassette')
for x,sg in [(8.39,-1),(10.864,1)]:
 for j in [-1,1]:
  y=j*.268
  box(0,x,y,-.035,.175,.479,.992,black)
  for z in (-.43,.414):
   box(0,x+sg*.105,y,z,.139,.487,.068,grey)
   for k in (-1,1):
    box(0,x+sg*.174,y+k*.192,z,.025,.052,.044,steel)
  for k in range(6):
   u=y-.175+k*.069
   tube((x+.108*sg,u,-.33),(x+.108*sg,u,.285),.024,gold if k==1 else steel,16)
   for z in (-.264,.206):
    tube((x+.108*sg,u,z),(x+.108*sg,u,z+.052),.029,dark,16)
  for z in (-.135,.071):
   box(0,x+.152*sg,y,z,.061,.434,.119,steel)
   box(0,x+.19*sg,y,z,.024,.389,.072,black)
   for k in range(5):
    box(0,x+.206*sg,y-.15+k*.073,z,.015,.039,.037,lamp if (k==3 or k==1 and j>0) and z>0 else grey)
 for y in (-.54,0,.54):
  box(0,x+sg*.121,y,0,.217,.078,1.109,steel)
  box(0,x+sg*.247,y,0,.059,.046,.74,navy)
  for z in (-.4,.4):box(0,x+sg*.237,y,z,.119,.105,.118,grey)
 for z in [-.657,.647]:
  for j in range(3):
   u=(j-1)*.39
   box(0,x+.07*sg,u,z,.231,.377,.154,grey)
   box(0,x+.193*sg,u,z,.044,.276,.091,dark)
   for k in range(4):box(0,x+.221*sg,u-.09+.06*k,z,.028,.021,.081,steel)
for j in (-1,1):
 for k in range(5):
  x=8.664+k*.394
  box(0,x,j*.606,1.57,.344,.074,.071,dark)
  box(0,x,j*.606,1.603,.283,.06,.025,grey)
  for a in (-1,1):lock(0,x+a*.104,j*.606,1.621,.022)
module('22 | Ringsegmente',sectors,10)
begin('23 | Gekantete Deckschalen')
for t,_,_,_ in sectors:
 for r,R,z,dz in [(8.11,8.86,1.173,.546),(8.86,9.43,1.719,-.018),(9.704,10.168,1.71,-.076),(10.17,11.021,1.624,-.634)]:
  m=random.choice([grey,white,white,snow])
  fan(t,r,R,z-.082,.121,.0638,m,dz,10)
  for a in [-1,1]:
   u=t+.0318*a
   fan(u,r+.016,R-.015,z+.039,.026,.0312,m,dz,8)
   for v in [-.024,.024]:
    disk(z+.071+dz*.17,.018,.009,steel,8,u+v,r+.17*(R-r))
  if R>11 or r<8.15:
   fan(t,r,R,z-.09,.073,.064,steel,dz,12)
   fan(t,r+(R-r)*.79,r+(R-r)*.81,z+.066+dz*.79,.01,.063,steel,dz*.02,10)
 if any(abs(t-pi/2-a)<.101 for a in [-.39,.39,-1.16,1.16,2.01,-2.01]):
  for r,R,z,dz in [(8.27,8.584,1.36,.228),(10.32,10.68,1.585,-.268)]:
   fan(t,r,R,z,.019,.062,amber,dz,12)
 fan(t,9.42,9.736,1.595,.083,.065,black)
 for r in (9.489,9.67):fan(t,r,r+.046,1.673,.044,.065,steel)
 for a in [-.046,.043]:box(t+a,9.571,0,1.735,.283,.095,.063,grey)
finish()
begin('24 | Hangarkrone')
for side in [-1,1]:
 t=-side*.532;x=side*6.52;y=2.88
 # Chamfered portal frame, with recessed cross rails.
 for k in [-1,1]:
  for j in range(3):
   tube(P(k*(1.46+j*.106),-.42,.776),P(k*(1.068+j*.106),-.42,1.306),.066,steel if j!=1 else dark,16)
  for j in range(6):
   B(k*1.63,-.541,.69-j*.277,.147,.165,.247,grey if j!=2 else dark)
   B(k*1.63,-.631,.70-j*.277,.081,.037,.136,steel)
  for j in range(5):
   B(k*(.49+.262*j),-.41,1.496,.254,.374,.207,grey)
   B(k*(.49+.262*j),-.613,1.498,.159,.05,.093,black)
  for j in range(3):
   a=k*(.43+.447*j)
   B(a,.91,1.513,.438,2.236,.071,white)
   B(a,.59,1.561,.37,1.37,.057,grey)
   B(a,.52,1.606,.33,.911,.067,steel)
   if j==1:
    for n in range(8):B(a,.132+n*.113,1.658,.341,.052,.068,dark)
  for j in range(8):
   B(k*1.822,-.423,.51-j*.166,.209,.198,.071,navy)
  for j in range(2):
   a=k*(1.52+j*.132)
   tube(P(a,-.42,1.671),P(a,2.05,1.671),.047,steel,24)
   for n in range(5):tube(P(a,.432*n,1.671),P(a,.432*n+.055,1.671),.064,grey)
 B(0,.68,1.513,.54,2.219,.106,grey)
 B(0,-.496,1.597,3.83,.19,.093,steel)
 B(0,-.618,1.596,3.81,.062,.047,grey)
finish()
begin('25 | Leitstand, vorgelagerte Panzerung')
# Faceted conning deck with a gap between the pressure hull and the glacis.
for i in range(12):
 t=i*pi/6
 for r,R,z,dz in [(2.186,3.187,1.369,-.795),(1.39,2.035,2.355,-.455),(.698,1.227,3.148,-.327)]:
  fan(t,r,R,z-.087,.266,.257,steel,dz,1)
  fan(t,r-.044,r+.173,z+.188,.053,.256,grey,-.109,1)
  for j in (-1,1):
   a=t+.123*j
   fan(a,r+.141,R+.028,z+.048,.124,.119,white if (i+j)%3 else grey,dz+.13,1)
   if i in (0,5,8,10) and R>3:
    fan(a,r+.33,R-.153,z+.038,.028,.113,amber,-.397,1)
   box(t,R*.966,j*R*.123,z+dz+.066,.102,R*.218,.096,grey)
  box(t,R*.959,0,z+dz-.083,.147,.48*R,.118,black)
  for j in range(9):
   box(t,R*.962+.077,(j-4)*.045*R,z+dz-.081,.024,.021*R,.043,lamp if random.random()>.43 else dark)
  for j in (-1,1):
   a=t+j*.227
   tube(pt(a,r+.069,0,z+.199),pt(a,R+.038,0,z+dz+.142),.031,steel,16)
for j in (-1,1):
 box(0,j*2.35,.248,.875,1.225,1.53,.954,steel)
 box(0,j*2.35,.248,1.401,1.072,1.356,.143,grey)
 for m in range(6):
  box(0,j*2.41,.138*m-.164,1.531,.59,.109,.115,dark)
 disk(1.718,.208,.709,steel,16,0,2.481*j,.853)
 pole(0,2.481*j,.853,2.081,.628)
for j in range(4):
 box(0,0,-1.27,-3.11+j*.322,.438,.073,.301,amber if j<3 else grey)
 for k in (-1,1):
  box(0,k*.34,-1.27,-2.62,.052,.082,1.65,steel)
  box(0,k*.416,-1.24,-3.1+j*.31,.038,.071,.085,lamp)
finish()
begin('26 | Druckschotts')
for k in [-1,1]:
 for j in range(4):
  z=-.6+j*.353
  box(0,8.225,.037*k,z,.074,.022,.319,gold)
  box(0,8.17,.037*k,z-.143,.095,.038,.038,steel)
 for n in range(4):
  y=k*(.157+n*.111)
  box(0,8.183,y,-.432,.223,.099,.311,grey)
  box(0,8.052,y,-.432,.046,.078,.199,steel)
  for j in range(4):box(0,8.023,y,-.492+j*.041,.016,.063,.015,navy)
  tube((8.112,y,.149),(8.112,y,.627),.036,steel,18)
  for h in (.18,.31,.52):tube((8.112,y,h),(8.112,y,h+.034),.043,gold if h==.31 else dark,18)
  for z in (-.697,.677):
   box(0,8.014,y,z,.218,.088,.145,white)
   box(0,7.897,y,z,.032,.072,.089,dark)
   for l in [-1,1]:box(0,7.871,y+l*.019,z,.021,.012,.048,steel)
 for u in (-.5,.51):
  box(0,8.008,k*.585,u,.224,.117,.336,dark)
  for q in range(4):box(0,7.865,k*.585,u-.108+.073*q,.11,.092,.03,grey)
# asymmetric shutters across the inner ring
box(0,8.041,0,-.106,.227,1.208,.389,grey)
box(0,7.91,0,-.106,.049,1.069,.237,steel)
for j in range(7):
 box(0,7.883,.142*j-.426,-.095,.019,.122,.16,grey)
module('26 | Habitat', [p for i,p in enumerate(sectors) if i%17 in (0,1,3,4,5,7,8,10,12,16)],10)
begin('27 | Antrieb der Kranschienen')
for side in [-1,1]:
 t=-side*.532;x=side*6.52;y=2.88
 for j in [-1,1]:
  B(j*1.41,-.571,.713,.25,.276,.238,dark)
  B(j*1.42,-.726,.711,.189,.062,.141,amber)
  for i in range(4):
   B(j*1.42,-.762,.662+.033*i,.125,.014,.017,black)
  B(j*.865,-.295,.581,.075,.29,.135,gold)
  B(j*1.59,-.583,-.637,.254,.292,.477,grey)
  for l in [-1,1]:
   B(j*1.59+.082*l,-.746,-.592,.019,.056,.205,amber)
  for q in range(3):
   a=j*(1.138+.125*q)
   B(a,-.799,-.65,.117,.249,.495,steel)
   B(a,-.938,-.64,.072,.025,.351,grey)
  for m in range(5):
   u=-1.85+m*.228
   B(j*1.398,u,-.897,.043,.19,.021,gold)
  for l in range(4):
   B(j*1.715,-.82-.292*l,-1.047,.209,.257,.244,steel)
   B(j*1.813,-.82-.292*l,-1.047,.034,.165,.111,ice)
 for a,u,h in [(-side*1.17,-1.59,.48),(-side*1.258,-2,.358),(-side*.91,-1.72,.268),(side*1.053,-.99,.244)]:
  B(a,u,-.895+h/2,.247,.322,h,grey)
  for l in (-1,1):
   B(a+l*.093,u,-.895+h/2,.019,.344,h+.028,steel)
   B(a,u+.13*l,-.882+h,.21,.019,.027,black)
  B(a,u-.176,-.895+h*.59,.164,.023,.139,navy)
  for i in range(3):B(a-.051+i*.052,u-.192,-.895+h*.584,.02,.014,.088,gold if i==0 else grey)
 B(0,-.582,.706,2.715,.041,.045,amber)
 B(0,-.582,.597,2.715,.041,.034,gold)
 for j in range(19):B(-1.26+.14*j,-.58,.65,.023,.041,.109,gold)
 for j in range(2):
  a=-.645+.231*j
  tube(P(a,-.469,.61),P(a,-.469,.079),.008,rim,12)
 B(-.53,-.469,.076,.287,.203,.058,amber)
 B(-.53,-.469,-.048,.232,.167,.174,grey)
 for l in [-1,1]:B(-.53+l*.071,-.469,-.048,.022,.195,.214,steel)
finish()
begin('28 | Kiel und Ringanschlüsse')
for i in range(16):
 t=i*pi/8
 for j in (-1,1):
  a=t+j*.114
  tube(pt(a,1.121,0,-4.88),pt(a,1.199,0,-4.389),.03,steel,16)
  tube(pt(a,1.21,0,-4.437),pt(a,.96,0,-3.906),.026,grey,16)
 fan(t,.924,1.222,-4.02,.08,.173,grey,-.379,3)
 box(t,1.19,0,-4.595,.124,.217,.279,white)
 box(t,1.26,0,-4.595,.028,.169,.207,steel)
 box(t,1.261,0,-4.773,.05,.15,.035,amber)
 box(t,1.081,0,-5.026,.082,.155,.258,dark)
 box(t,1.145,0,-5.026,.056,.116,.169,steel)
finish()
begin('43 | Ringstationen')
for s in [-1,1]:
 for i in (5,9,16):
  t=pi/2+s*(i+.48)*.13
  box(t,9.43,0,1.931,1.703,.371,.449,steel)
  box(t,9.42,0,2.159,1.426,.301,.091,grey)
  for j in (-1,1):
   tube(pt(t,8.685,.205*j,2.043),pt(t,10.156,.205*j,2.043),.047,white,24)
   box(t,9.31,.187*j,1.901,.636,.102,.164,navy)
  box(t,8.491,0,1.853,.38,.523,.711,grey)
  box(t,8.277,0,1.834,.068,.386,.522,steel)
  for j in range(5):box(t,8.228,0,1.709+j*.068,.043,.312,.031,black)
 for i in ([4,9] if s<0 else [12]):
  t=pi/2+s*(i+.5)*.13
  for j in [-1,1]:
   actuator(t,9.598+.218*j,0,1.96,1.574,.203)
   box(t,9.598+.221*j,0,1.755,.437,1.586,.189,dark)
finish()
begin('29 | Verriegelungsmechanik und Querfugen')
# A structural joint spans the split crown and the outer pressure hull.
for x,z,delta in [(8.46,1.51,.73),(10.607,1.356,-.742)]:
 for j in [-1,1]:
  y=j*.048
  tube((x-.378,y,z-.378*delta),(x+.378,y,z+.378*delta),.023,steel,20)
  for n in range(5):
   u=-.298+n*.149
   tube((x+u,y,z+u*delta),(x+u+.038,y,z+(u+.038)*delta),.032,grey,16)
for r,z in [(8.853,1.795),(10.154,1.72)]:
 box(0,r,0,z,.202,.193,.079,steel)
 box(0,r,0,z+.049,.157,.148,.029,black)
 for j in (-1,1):
  for k in (-1,1):lock(0,r+.056*j,.048*k,z+.073,.021)
for x,z in [(9.129,1.793),(9.928,1.74)]:
 for y in [-.171,.184]:
  box(0,x,y,z,.249,.14,.026,steel)
  box(0,x,y,z+.016,.208,.109,.014,navy)
  for k in [-1,1]:lock(0,x+.074*k,y,z+.034,.023)
  for l in range(3):box(0,x-.031+l*.031,y,z+.026,.011,.078,.013,grey)
for j in [-1,1]:
 for l in range(5):
  x=8.91+l*.269
  box(0,x,j*.062,1.793-.055*l/4,.215,.037,.039,steel)
  for k in (-1,1):disk(1.82-.055*l/4,.013,.019,black,8,0,x+.065*k,j*.062)
 for m in range(3):
  z=-.437+m*.399
  box(0,11.012,j*.104,z,.093,.162,.302,dark)
  for k in (-1,1):
   box(0,11.067,j*.104+.056*k,z,.046,.039,.249,grey)
  for k in range(4):box(0,11.068,j*.104,z-.079+.054*k,.038,.108,.029,steel)
for z in (-.87,.88):
 for l in range(6):
  u=(l-2.5)*.069
  tube((10.982,u,z-.153),(10.982,u,z+.146),.025,steel,16)
  for a in [-.109,.091]:tube((10.982,u,z+a),(10.982,u,z+a+.032),.033,grey,16)
 box(0,11.013,0,z,.121,.437,.098,grey)
module('29 | Ringfugen',[(pi/2+i*.13,0,0,0) for i in range(-16,17)],10)
begin('30 | Frontschürze')
t=-.811
for k in [-1,1]:
 for j in range(5):
  a=-1.34+.67*j
  # Each flared skirt connects the nameplate and the curved jaws.
  mesh([[pt(t,a+u*.323,y,z) for u,y in [(-1,y1),(1,y1),(1,-10.04),(-1,-10.04)]] for z,y1 in sorted([(.03+.645*k,-11.112),(.03+1.092*k,-10.669)])],amber if j==1 else grey)
  for m in (-1,1):
   box(t,a+.24*m,-11.131,.03+.588*k,.044,.03,.044,steel)
 box(t,k*1.602,-11.114,.03,.081,.063,1.318,dark)
 for j in range(7):
  box(t,k*1.601,-11.156,-.52+j*.18,.066,.037,.091,grey)
 for a in range(3):
  box(t,k*(1.71+.082*a),-10.749,.03,.077,.409,1.33-.137*a,steel)
  tube(pt(t,k*(1.71+.082*a),-10.968,-.49+.091*a),pt(t,k*(1.71+.082*a),-10.968,.54-.091*a),.031,gold if a==1 else grey,16)
for side in [-1,1]:
 for k in [-1,1]:
  for j in range(7):
   f=(j+.5)/8
   t=pi/2+side*(2.21+(.534 if k<0 else .382)*f)
   R=10.82-.435*f*f
   z=k*(.94+.068*f);h=1-.388*f**3
   box(t,R+.022,0,z,.079,.55,.57*h,white if j!=3 else amber)
   box(t,R+.06,0,z+.199*h,.022,.51,.017,steel)
   for a in [-1,1]:
    box(t,R+.066,a*.211,z-.186*h,.022,.033,.036,dark)
    box(t,R+.077,a*.211,z-.186*h,.015,.013,.014,grey)
   tube(pt(t,R+.016,-.307,z-.309*h),pt(t,R+.016,.307,z-.309*h),.021,dark)
finish()
begin('31 | Druckdeckbeschläge')
for i in range(12):
 t=pi*i/6
 for r,R,z,dz in [(2.186,3.187,1.369,-.795),(1.39,2.035,2.355,-.455),(.698,1.227,3.148,-.327)]:
  for j in (-1,1):
   a=t+j*.182
   for f in (.342,.859):
    x=r+(R-r)*f
    zz=z+.178+dz*f
    tube(pt(a,x-.036,0,zz+.027),pt(a,x+.036,0,zz-.025),.017,steel,16)
   a=t+j*.242
   tube(pt(a,r+.103,0,z+.201),pt(a,R+.038,0,z+dz+.166),.022,steel,16)
  if i%2==0:
   a=t+.042
   box(a,r+.093,0,z+.21,.23,.293,.156,steel)
   box(a,r+.093,0,z+.296,.19,.254,.049,grey)
   for l in range(5):box(a,r+.093,.043*l-.086,z+.328,.111,.023,.025,dark)
 for j in (-1,1):
  a=t+j*.116
  box(a,3.116,0,.311,.065,.295,.185,steel)
  box(a,3.161,0,.327,.055,.231,.093,black)
  for l in range(3):box(a,3.197,.064*l-.064,.326,.018,.039,.034,lamp if l==1 else grey)
finish()
begin('32 | Andockkupplungen')
for k in [-1,1]:
 for j in range(3):
  y=k*(.094+.112*j)
  tube((-.13,y,.248),(.13,y,.248),.044,steel,24)
  for a in [-.112,.066]:
   tube((a,y,.248),(a+.043,y,.248),.05,grey,24)
  box(0,0,y,.167,.196,.1,.086,navy)
  lock(0,.098,y,.303,.021)
 for j in range(4):
  z=-.207+j*.112
  box(0,0,.443*k,z,.181,.067,.088,steel)
  box(0,0,.482*k,z,.141,.02,.055,black)
  for l in [-1,1]:box(0,l*.036,.499*k,z,.029,.019,.032,gold if j==2 else grey)
module('32 | Brückenkupplungen',[(t,x,0,.924) for t in (.37,pi-.37,pi/2) for x in (3.347,4.615,5.86,7.131)],10)

# Offset the communications array to free the observation dome.

begin('37 | Funkbrücke')
for z,r,h,m in [(3.49,.73,.081,steel),(3.568,.609,.117,grey),(3.651,.481,.071,dark),(3.7,.404,.051,white)]:
 disk(z,r,h,m,24)
for i in range(16):
 t=tau*i/16
 box(t,.595,0,3.636,.174,.091,.088,steel)
 disk(3.69,.019,.015,gold,12,t,.61)
for z,r,h,m in [(2.444,.628,1.465,navy),(3.03,.685,.199,steel),(3.24,.767,.181,grey),(3.4,.777,.136,steel),(3.53,.61,.144,dark)]:
 disk(z,r,h,m,32,0,.59,2.07)
for j in range(16):
 t=j*tau/16
 a=.59*cos(t)+2.07*sin(t);v=2.07*cos(t)-.59*sin(t)
 box(t,a+.696,v,3.118,.066,.148,.053,lamp if j%3 else dark)
 tube(pt(t,a+.69,v,2.026),pt(t,a+.69,v,3.229),.045,grey)
for side in [-1,1]:
 for j in range(4):
  x=.59+side*(.21+j*.056)
  tube((x,2.37,3.27),(x,4.876,1.158),.038,steel)
for i in range(12):
 y=2.422+i*.209
 box(0,.59,y,3.34-.177*i,.556,.217,.151,grey if i%4 else steel)
finish()
begin('38 | Dockschürzen')
for side in (-1,1):
 t=-side*.532;x=side*6.52;y=2.88
 for j in (-1,1):
  for m in range(5):
   a=j*(1.231+.092*m)
   tube(P(a,-.632,1.11),P(a+j*.234,-.632,.793),.042,grey if m%2 else steel,16)
  B(j*1.526,-.66,.018,.137,.101,1.582,steel)
  B(j*1.512,-.721,.018,.061,.041,1.453,black)
  for m in range(4):B(j*1.51,-.749,-.51+.351*m,.026,.032,.24,ice)
  tube(P(j*1.512,-.743,.718),P(j*1.212,-.743,1.126),.023,ice)
  for m in range(3):
   u=-1.884+m*.418
   B(j*.684,u,-.897,.013,.342,.006,white)
   B(j*.616,u-.171,-.897,.15,.014,.006,white)
  for m in range(6):
   B(j*(.115+.219*m),-2.67,-1.009,.187,.142,.08,grey)
   B(j*(.115+.219*m),-2.748,-1.015,.057,.024,.036,ice)
  B(j*1.847,-.39,1.483,.33,.655,.439,steel)
  for m in range(6):
   B(j*1.847,-.728,1.354+.053*m,.243,.042,.024,dark)
  for m in range(5):
   B(j*1.732,-.856-.34*m,-.88,.111,.303,.112,grey)
   B(j*1.736,-.856-.34*m,-.812,.066,.146,.039,black)
  o=link(b.data.objects.new('Schleuse',b.data.lights.new('Bucht','AREA')))
  o.location=P(1.335*j,-.606,.35)
  o.rotation_euler=(Vector(P(.84*j,-1.761,-.91))-o.location).to_track_quat('-Z','Y').to_euler()
  o.data.shape='RECTANGLE';o.data.size=.162;o.data.size_y=.93;o.data.energy=31;o.data.color=(.32,.82,1)
 B(0,-.674,1.294,2.65,.167,.155,steel)
 for m in range(6):
  B(.414*m-1.035,-.746,1.211,.395,.101,.088,dark)
  B(.414*m-1.035,-.813,1.211,.302,.044,.031,ice)
finish()
begin('39 | Leitungsgraben')
for k in [-1,1]:
 y=k*.277
 for n in range(4):
  x=9.455+n*.066
  tube((x,y-.224,1.734),(x,y+.224,1.734),.024,gold if n==0 else steel,16)
  for u in (-.166,.149):
   tube((x,y+u,1.734),(x,y+u+.032,1.734),.034,dark,16)
 for n in range(3):
  box(0,9.558,y-.113+.112*n,1.778,.328,.04,.043,grey)
 for j in range(3):
  x=8.563+.806*j
  box(0,x,y,1.736,.185,.163,.048,steel)
  for m in [-1,1]:lock(0,x+.054*m,y,1.771,.029)
module('39 | Kabeltrassen',sectors,8)
begin('40 | Werftfront')
for side in [-1,1]:
 for k in (-1,1):
  for j in range(8):
   f=(j+.5)/8
   t=pi/2+side*(2.21+(.534 if k<0 else .382)*f)
   R=10.82-.435*f*f
   r=8.36+1.525*f**1.26
   h=1-.388*f**3
   z=k*(.94+.068*f)
   box(t,R-.051,0,z+.456*h,.087,.552,.119,steel)
   for u in (-.206,.206):
    disk(z+.529*h,.024,.021,grey,16,t,R-.052,u)
   if j in [1,2,5]:
    box(t,r+(R-r)*.541,0,z+.54*h,(R-r)*.342,.351,.031,steel)
    for n in range(5):box(t,r+(R-r)*.54,-.124+n*.062,z+.576*h,(R-r)*.261,.028,.029,dark)
   if j==7:
    for m in (-1,1):box(t,R-.218,m*.14,z+.546*h,.265,.022,.035,amber)
finish()
begin('44 | Auslegerbeschläge')
for side in [-1,1]:
 for i in [5,9,16]:
  t=pi/2+side*(i+.48)*.13
  for j in range(4):
   box(t,8.36+.5*j,0,2.218,.191,.44,.066,steel)
   for m in (-1,1):lock(t,8.36+.5*j,m*.117,2.259,.031)
  for m in (-1,1):
   box(t,8.604,.29*m,1.951,.535,.123,.305,dark)
   box(t,8.604,.364*m,1.965,.412,.027,.169,steel)
   for n in range(4):box(t,8.464+n*.092,.387*m,1.968,.043,.018,.062,lamp if n==1 else black)
  box(t,8.202,0,1.967,.044,.194,.04,lamp)
finish()
begin('45 | Hangarblenden')
for side in [-1,1]:
 t=-side*.532;x=side*6.52;y=2.88
 for a in [-1,1]:
  for j in range(3):
   u=.231+.476*j
   B(a*.429,u,1.667,.6,.425,.094,grey if j!=1 else white)
   B(a*.429,u,1.721,.414,.328,.041,steel)
   B(a*.429,u,1.75,.373,.296,.024,grey)
   for k in [-1,1]:B(a*.429+.141*k,u,1.768,.021,.206,.011,navy)
  tube(P(a*.091,-.471,1.717),P(a*.091,1.846,1.717),.036,steel,20)
  for j in range(6):tube(P(a*.091,-.433+j*.379,1.717),P(a*.091,-.39+j*.379,1.717),.045,grey,20)
 for n in range(10):
  B(n*.306-1.397,-.784,1.421,.218,.088,.106,steel)
  B(n*.306-1.397,-.838,1.414,.171,.028,.051,black)
  if n in [1,4,8]:B(n*.306-1.397,-.857,1.41,.039,.017,.026,lamp)
finish()
begin('41 | Kuppelbeschläge')
for i in range(12):
 t=i*pi/6
 for j in (-1,1):
  a=t+j*.121
  for r,z in [(2.86,1.05),(1.843,2.117)]:
   tube(pt(a,r-.137,0,z+.114),pt(a,r+.071,0,z-.045),.012,steel)
   for k in (-1,1):disk(z+.089,.018,.02,steel,8,a,r-.071,.104*k)
  if i%3==0:
   a=t+j*.23
   box(a,2.133,0,1.691,.417,.218,.242,steel)
   box(a,2.133,0,1.839,.387,.199,.069,grey)
   for k in range(5):box(a,2.011+k*.064,0,1.889,.024,.151,.034,dark)
 if i%3==2:
  disk(2.414,.113,.746,steel,16,t,1.67)
  disk(2.801,.123,.04,grey,16,t,1.67)
  disk(3.017,.026,.419,steel,12,t,1.67)
finish()

# Set the pressure hull back from the mouth of the drydock.
for obj in list(S.objects):
 key=obj.name[:2]
 if key in ['01','02','10','12','18','25','28','31','36','41']:
  obj.scale=(.92,.92,.89)
  obj.location=(0,1.06,.471)
 elif key in ['33','34','35','21']:
  obj.scale=(.91,.91,.89)
  obj.location=(.832,2.894,.28)
 elif key=='37':
  obj.scale=(.92,.92,.89)
  obj.location=(0,1.06,.471)
 elif key in ['03','20','32']:
  obj.location.z+=.684
  obj.location.y+=.825
 elif key in ['04','05','09','14','16','22','23','26','29','39','43','44']:
  obj.location.z-=.207
# Lower the starboard arm slightly in the orthographic view.
pivot=link(b.data.objects.new('A-01',None))
for obj in list(S.objects):
 if obj!=pivot:obj.parent=pivot
pivot.rotation_euler.y=.037
# Keep the rear of each rectangular flight deck inside the cylindrical hull.
for obj in list(S.objects):
 if obj.type!='MESH':continue
 key=obj.name[:2]
 if key in ['06','07','13','17','24','27','38','40','42']:
  for v in obj.data.vertices:
   p=v.co
   if key=='40' and p.y<0:continue
   radius=sqrt(p.x*p.x+p.y*p.y)
   if radius>10.72:
    p.x*=10.72/radius;p.y*=10.72/radius
# Recess the lower transport deck and extend the reactor suspension.
for obj in list(S.objects):
 key=obj.name[:2]
 if obj.type!='MESH':continue
 if key=='03':
  for vertex in obj.data.vertices:
   if vertex.co.z<0:vertex.co.z-=.73
 if key in ['02','12','18','25','28','36']:
  for vertex in obj.data.vertices:
   p=vertex.co
   if p.z<-.47:p.z+=.124*(p.z+.47)
 if key in ['01','25','31','41','10']:
  for vertex in obj.data.vertices:
   p=vertex.co
   if p.z<2.35 and p.z>-.47:p.z+=.156*(2.35-p.z)/2.82
# A gantry over each entrance follows the curve of the habitat.
begin('46 | Schottpanzer')
for side in [-1,1]:
 t=-side*.532;x=side*6.52;y=2.88
 for i in range(12):
  u=(i-5.5)*.298
  for a,v,z,dz in [(-.765,.407,1.522,.286),(-.356,.65,1.808,-.042)]:
   mesh([[P(u+j*.145,a+q*v,z+h+q*dz) for j,q in [(-1,0),(1,0),(1,1),(-1,1)]] for h in [-.096,.04]],grey if i%5 else white)
  B(u,-.782,1.477,.293,.051,.056,dark)
  for j in [-1,1]:
   B(u+.085*j,-.805,1.485,.031,.023,.024,gold if i%3==0 else grey)
 for k in [-1,1]:
  for j in range(3):
   a=k*(1.654+.103*j)
   tube(P(a,-.736,.731),P(a,-.119,1.719),.064,steel,16)
   tube(P(a,-.119,1.719),P(a,.639,1.677),.064,white,16)
  B(k*1.654,-.826,.056,.091,.132,1.332,steel)
  for j in range(7):
   B(k*1.654,-.903,-.44+j*.161,.123,.051,.061,grey)
  for j in range(3):
   B(k*.951,-1.873+.36*j,-.898,.034,.319,.016,ivory)
  for j in range(6):
   B(k*1.01,-2.36+.056*j,-.889,.115,.029,.012,gold)
  for j in range(3):
   B(k*.756,-.984+.083*j,-.887,.091,.036,.011,white)
 # Recessed load markings on crane
 for j in range(14):
  B(.173*j-1.128,-.61,.709,.109,.024,.021,amber)
  B(.173*j-1.128,-.61,.573,.109,.024,.021,amber)
finish()
begin('47 | Avionik')
for i in range(12):
 t=pi*i/6
 for j in [-1,1]:
  a=t+j*.227
  tube(pt(a,2.18,0,1.64),pt(a,3.151,0,.91),.038,grey,16)
  for m in range(4):
   u=m*.252
   tube(pt(a,2.22+u,0,1.611-u*.75),pt(a,2.29+u,0,1.558-u*.75),.057,steel,16)
  box(t,3.066,j*.32,.689,.096,.44,.121,black)
  for n in range(5):box(t,3.126,j*.32+.076*n-.151,.688,.039,.037,.039,lamp if random.random()>.43 else grey)
 if i in (0,5,7,11):
  box(t,2.113,0,1.875,.613,.535,.428,steel)
  box(t,2.113,0,2.113,.551,.492,.059,grey)
  for j in range(5):box(t,2.254-j*.07,0,2.154,.042,.372,.036,navy)
finish()
for o in group.objects:
 o.scale=(.92,.92,.89);o.location=(0,1.06,.471)
for key in ('46','47'):
 for o in S.objects:
  if o.name.startswith(key):o.parent=pivot

cam=link(b.data.objects.new('Orbital camera',b.data.cameras.new('Ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=24
cam.location=(1.06,-25.978,11.46);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-15,-4,12),8440,4.1,(1,.70,.47)),((9,8,7),1160,6,(.69,.75,.98)),((3,-14,7),1200,9,(.98,.872,.818)),((-6,-3,-9),470,4,(1,.67,.38)),((-8,11,4),3600,3,(1,.73,.52))]:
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
if not os.getenv('MODEL_ONLY'):b.ops.render.render(write_still=True)
