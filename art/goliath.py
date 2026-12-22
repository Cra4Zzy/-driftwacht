"""Orthographic sprite renderer for the supplied merged K2. Blender 4.3."""
import bpy as b, sys, os, numpy as np
from math import pi, cos, sin, sqrt
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=int(os.getenv("SAMPLES",18))
S.render.use_persistent_data=True
S.cycles.max_bounces=1
S.cycles.diffuse_bounces=0
S.cycles.glossy_bounces=1
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=int(os.getenv("SIZE",864))
S.view_settings.view_transform='Standard'
S.view_settings.exposure=-.86
S.world=b.data.worlds.new('space')
S.world.color=(.175,.17,.18)
def link(o):
 S.collection.objects.link(o)
 return o
root=link(b.data.objects.new('ship',None))
def mat(name,rgb,metal=.72,rough=.32,light=0):
 m=b.data.materials.new(name);m.use_nodes=True
 nodes=m.node_tree.nodes
 p=nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*rgb,1)
 p['Metallic'].default_value=metal;p['Roughness'].default_value=rough
 if light:
  p['Emission Color'].default_value=(*rgb,1)
  p['Emission Strength'].default_value=light
 else:
  tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=11
  tex.inputs['Detail'].default_value=3
  coord=nodes.new('ShaderNodeTexCoord')
  L=m.node_tree.links.new
  L(coord.outputs['Object'],tex.inputs['Vector'])
  mix=nodes.new('ShaderNodeMixRGB')
  mix.inputs[1].default_value=(*[c*.36 for c in rgb],1)
  mix.inputs[2].default_value=(*[c*1.52 for c in rgb],1)
  L(tex.outputs['Fac'],mix.inputs[0])
  ao=nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.58;ao.samples=3
  L(mix.outputs[0],ao.inputs['Color']);L(ao.outputs['Color'],p['Base Color'])
  bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.011
  L(tex.outputs['Fac'],bump.inputs['Height']);L(bump.outputs['Normal'],p['Normal'])
 return m
iron=mat('Gunmetal',(.073,.071,.082),.63,.37)
coal=mat('Recess',(.021,.019,.023),.58,.46)
olive=mat('Field paint',(.156,.151,.105),.31,.59)
drab=mat('Dark olive',(.104,.098,.067),.45,.54)
steel=mat('Steel',(.169,.171,.19),.73,.34)
alu=mat('Alloy',(.51,.505,.556),.71,.265)
rim=mat('Polished edge',(.66,.66,.69),.83,.19)
gold=mat('Fittings',(.42,.33,.15),.62,.31)
glass=mat('Glass',(.029,.026,.025),.73,.19)
light=mat('Navigation light',(1,.955,.81),light=2)
# A fixed reflection card on the inner bevel reproduces the silver sweep
# across the far bow without baking it onto the near bow.
def reflection(name,col,strength,angle):
 m=mat(name,col,.74,.34)
 n=m.node_tree.nodes
 L=m.node_tree.links.new
 d=n.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT'
 d.inputs[1].default_value=Vector((0,-angle,1)).normalized()
 L(n.new('ShaderNodeNewGeometry').outputs['Normal'],d.inputs[0])
 power=n.new('ShaderNodeMath');power.operation='POWER'
 power.inputs[1].default_value=15
 L(d.outputs[1],power.inputs[0])
 p=n.get('Principled BSDF').inputs
 p['Emission Color'].default_value=(strength,strength,strength*1.04,1)
 L(power.outputs[0],p['Emission Strength'])
 return m
chrome=reflection('Reflector',(.32,.33,.365),1.54,.84)
bright=reflection('Burnished',(.5,.485,.52),1.89,.84)
state=os.getenv('K2_STATE','full')
assert state in ('bare','full','front','rear')
armed=state=='full'
b.ops.wm.stl_import(filepath=os.path.abspath(os.environ['GOLIATH_STL']))
ship=b.context.object
assert len(ship.data.polygons)==1468406
ship.parent=root
ship.rotation_euler.z=pi/2
ship.location=(0,.5314,-.4)
mesh=ship.data
# Retain the merged hull. Reprofile the swept tips, tail, outriggers and
# the underslung gun in the original coordinate system (+X forward).
v=np.empty(len(mesh.vertices)*3,dtype=np.float32)
mesh.vertices.foreach_get('co',v)
x,y,z=v.reshape(-1,3).T
a=np.abs(y)
def ramp(t):return np.clip(t,0,1)
aft=ramp((-x-1.6)*2)*ramp((a-1)*1.3)
y*=1+.24*aft
z[:]-=aft*(z-.82)*.53
z[:]-=ramp((-x-2)/2)*np.maximum(0,z-1.21)*.78
nose=ramp((x-3.23)/2.93)*ramp(a*1.8)
# Reduce the merged dorsal cap to fit between the open aft outriggers.
tail=ramp((-x-5.22)/.86)*ramp((1.3-a)*3)
y*=1-tail*.73
z[:]-=tail*.26
y*=1-.09*nose
# Narrow the extremities as the two blades converge.
t=ramp((x-4.37)/1.84)
y[:]=y*(1-t*.37)+np.sign(y)*t*.37*(2.5-1.78*t)
x[:]+=nose*.07
wing=ramp((a-3.12)*1.2)*ramp((x-.4)*2)
x[:]-=wing*1.27
y[:]+=np.sign(y)*wing*.64
# Fit the original ventral spike inside the new breech and narrow bore.
gun=(z<-.41)&(x>-.92)&(a<.74)
z[gun]=.071+(z[gun]+.946)*.42
y[gun]*=.63
# The high rear crest is enclosed by the transmission housing.
z[:]-=ramp((-x-4.1)*1.6)*ramp((1.2-a)*3)*np.maximum(0,z-1.11)*.87
if not armed:
 # Retract the ventral spike into the trunnion, preserving the joined mesh.
 spike=(x>-.12)&(x<2.8)&(np.abs(y)<.7)
 x[spike]=-.12+(x[spike]+.12)*.045
mesh.vertices.foreach_set('co',v)
mesh.update()
for m in [iron,coal,olive,drab,steel,alu,rim,gold,glass]:mesh.materials.append(m)
centres=np.empty(len(mesh.polygons)*3,dtype=np.float32)
mesh.polygons.foreach_get('center',centres)
X,Y,Z=centres.reshape(-1,3).T
Y=np.abs(Y)
mats=np.zeros(len(X),dtype=np.int32)
def paint(where,idx):mats[where]=idx
paint((X<-1.65)&(Y>1.17),2)
paint((X<-1.65)&(Y>3.1),3)
paint((X<-1.55)&(Y<1.17)&(Z>.5),4)
paint((X<-1.9)&(Y<.66)&(Z>1.14),1)
paint((X<-5.12)&(Y<.76),1)
paint((X>-1.9)&(X<-.45)&(Y<.92),3)
paint((X>-.36)&(Y<.66),3)
paint((X>.1)&(Y>3.06),2)
paint((X>1.5)&(X<3.6)&(Y>2.42)&(Z>.34),3)
paint((X>-.35)&(Y>.7)&(Y<3.12)&(Z<-.14),1)
mesh.polygons.foreach_set('material_index',mats)
b.ops.object.shade_smooth_by_angle(angle=.47)

# Fabricate the missing separate pieces in model space. Joining by material
# makes the turntable inexpensive to update even with hundreds of ribs.
parts={}
def solid(rows,material,caps=True):
 verts,faces=parts.setdefault(material,([],[]))
 n=len(rows[0]);k=len(verts)
 for row in rows:verts.extend(row)
 if caps:faces.append(tuple(range(k+n-1,k-1,-1)))
 for row in rows[1:]:
  for j in range(n):
   a=k+j;c=k+(j+1)%n
   faces.append((a,c,c+n,a+n))
  k+=n
 if caps:faces.append(tuple(range(k,k+n)))
def pipe(p,q,r,m,n=10,r2=None):
 d=(Vector(q)-Vector(p)).normalized()
 u=d.orthogonal().normalized();w=d.cross(u)
 ring=[cos(2*pi*j/n)*u+sin(2*pi*j/n)*w for j in range(n)]
 solid([[Vector(pt)+t*rad for t in ring] for pt,rad in [(p,r),(q,r if r2 is None else r2)]],m)
def rod(x0,x1,y,z,r,m,r2=None,n=10):
 pipe((x0,y,z),(x1,y,z),r,m,n,r2)
def plate(points,z,h,m,bevel=.024):
 # Raised chamfered lip on both wings.
 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))<0:points=points[::-1]
 cx,cy=np.mean(points,axis=0)
 solid([[(cx+(x-cx)*s,cy+(y-cy)*s,H) for x,y in points] for s,H in [(1,z),(1,z+h-bevel),(.91,z+h)]],m)
def block(x,y,z,l,w,h,m):
 plate([(x-l/2,y-w/2),(x+l/2,y-w/2),(x+l/2,y+w/2),(x-l/2,y+w/2)],z-h/2,h,m,min(.025,h*.33))

def fairing(profile,axis,height,m):
 # Longitudinal armour sections with flat top, sloping sides and lower lip.
 facets=[(-.65,-1),(.65,-1),(1,-.48),(1,.39),(.65,.94),(.32,1),(-.32,1),(-.65,.94),(-1,.39),(-1,-.48)]
 solid([[(x,axis+dy*w,height+dz*h) for dy,dz in facets] for x,w,h in profile],m)
engineMetal=mat('Aft armour',(.105,.103,.124),.68,.42)
metalEdge=mat('Worn edges',(.255,.249,.211),.53,.39)
silverPanel=reflection('Upper exhaust jacket',(.55,.557,.621),.76,.49)
lowerPanel=reflection('Lower exhaust jacket',(.29,.284,.326),1.06,1.08)

# Both the full ship and the transparent turntables use the same barrels.
def rear(y):
  for u,v,r,m in [(-5.64,-4.26,.084,steel),(-4.26,-1.92,.048,alu),(-1.92,-.76,.08,iron),(-1.86,-1.69,.097,steel),(-.95,-.81,.092,steel),(-.81,-.72,.094,coal)]:
   rod(u,v,y,1.09,r,m)
def front(y):
  rod(.25,3.25,y,.28,.041,steel)
  rod(3.2,4.75,y,.28,.058,iron)
  rod(4.5,4.78,y,.28,.069,steel)

for s in [-1,1]:
 def panel(shape,z,h,m):plate([(x,s*y) for x,y in shape],z,h,m)
 # Twin swept rear planes and long, stepped wingtip barrels.
 panel([(-5.46,3.2),(-5.03,3.45),(-4.14,3.42),(-3.51,2.77),(-2.26,1.14),(-3.93,1.16),(-4.52,2.23)],.79,.24,olive)
 panel([(-5.1,3.18),(-4.07,3.21),(-3.64,2.81),(-4.59,2.81)],1.017,.055,drab)
 panel([(-4.19,1.94),(-3.76,1.96),(-2.81,1.8),(-2.15,1.09),(-3.84,1.1)],.85,.32,olive)
 if armed:
  rear(s*3.25)
 for x0 in [-4.94,-4.41]:
  block(x0,s*3.23,1.036,.15,.25,.16,iron)
 # Forward fins with a darker inset and separate guide rods.
 panel([(.28,4.52),(.93,4.87),(1.72,4.77),(3.39,3.23),(2.67,2.81),(.96,3.37)],.035,.162,olive)
 panel([(.38,4.51),(.98,4.73),(1.62,4.63),(2.24,4.08),(1.71,4.18),(.76,4.21)],.189,.068,drab)
 panel([(1.48,3.85),(2.64,3.41),(3.27,3.02),(2.28,3.21)],.19,.084,iron)
 if armed:
  front(s*4.53)
 for x0 in [.92,1.35]:
  block(x0,s*4.52,.252,.14,.17,.162,iron)
 # Aft keel. The lower vanes run out behind the motor, below the nozzle
 # centrelines, with a folded metal edge visible in broadside.
 panel([(-6.87,1.14),(-6.16,1.42),(-5.12,1.44),(-4.33,1.05),(-4.08,.42),(-5.78,.41)],-.485,.19,iron)
 panel([(-6.76,1.16),(-5.68,1.34),(-4.88,1.21),(-4.48,.93),(-5.52,.83)],-.304,.072,steel)
 pipe((-6.88,s*1.14,-.348),(-5.68,s*1.36,-.297),.035,alu)
 pipe((-6.7,s*1.09,-.255),(-5.56,s*.57,.04),.048,steel)
 for xx in [-5.64,-5.43,-5.22]:
  pipe((xx,s*1.18,-.226),(xx+.27,s*.89,-.184),.027,coal)
 pipe((-6.836,s*1.151,-.327),(-5.817,s*1.276,-.268),.042,metalEdge)
 pipe((-6.77,s*1.159,-.328),(-5.624,s*1.094,-.018),.03,alu)
 # Recessed bells and the thin, stepped rails of the open tail cage.
 rod(-5.98,-4.74,s*.34,.93,.32,iron)
 for u,v,r,R,m in [(-6.58,-6.47,.312,.306,steel),(-6.47,-6.07,.306,.214,coal),
                     (-6.07,-5.92,.226,.312,steel),(-5.92,-5.64,.32,.39,coal)]:
  rod(u,v,s*.34,.93,r,coal if u < -6 else m,R,14)
 for xx,r in [(-6.55,.314),(-6.38,.29),(-6.28,.27),(-6.04,.268),(-5.93,.327)]:
  rod(xx,xx+.033,s*.34,.93,r,steel,n=14)
 rod(-6.59,-6.581,s*.34,.93,.267,coal,n=14)
 rod(-6.596,-6.59,s*.34,.93,.141,iron,n=14)
 for yy,zz in [(1.04,.57),(.72,.924),(.87,.358)]:
  rod(-7.175,-5.38,s*yy,zz,.029,steel)
  rod(-7.04,-6.89,s*yy,zz,.044,alu)
  rod(-6.88,-6.32,s*yy,zz,.043,iron)
  rod(-6.32,-5.56,s*yy,zz,.052,steel)
  pipe((-5.58,s*yy,zz),(-5.04,s*.75,.58),.068,iron)
  for xx in [-6.91,-6.53,-6.05]:
   rod(xx,xx+.068,s*yy,zz,.067,rim)
   block(xx,s*yy,zz+.04,.063,.071,.04,light)
 for xx in [-6.52,-6.09,-5.85]:
  pipe((xx,s*1.04,.57),(xx+.08,s*.72,.924),.023,steel)
  pipe((xx,s*.72,.924),(xx+.16,s*.51,1.15),.026,steel)
  pipe((xx,s*.87,.358),(xx+.02,s*1.04,.57),.028,iron)
 # Lateral cross members and short hoses bridge the space above the nozzles.
 for xx in [-6.951,-6.274,-5.921]:
  pipe((xx,s*1.029,.559),(xx+.263,s*.661,.356),.029,steel)
  pipe((xx+.217,s*.714,.379),(xx+.302,s*.271,.544),.036,alu)
  block(xx+.134,s*.702,.422,.096,.073,.06,rim)
 for j in range(3):
  pipe((-6.841+j*.35,s*.723,.882),(-6.511+j*.35,s*.954,.326),.023,steel)
  block(-6.694+j*.36,s*.94,.544,.079,.067,.059,rim)
 # Fine bundled fuel feeds inside each of the open frames.
 pipe((-6.92,s*.789,.827),(-6.48,s*.818,.614),.023,alu)
 pipe((-6.48,s*.818,.614),(-5.759,s*.713,.669),.032,engineMetal)
 pipe((-6.46,s*.96,.435),(-5.893,s*.926,.48),.032,metalEdge)
 for xx in [-6.936,-6.787,-6.138,-5.966]:
  block(xx,s*.816,.748,.064,.071,.061,light)
  pipe((xx,s*.661,.821),(xx+.092,s*.91,.547),.028,steel)
 # Stepped armoured gearbox and broad side cheeks.
 fairing([(-5.84,.55,.31),(-5.66,.83,.57),(-5.23,.91,.69),(-4.66,.94,.71),(-4.33,.79,.55)],s*.20,.52,iron)
 fairing([(-5.86,.24,.31),(-5.47,.36,.53),(-4.83,.39,.61),(-4.49,.31,.52)],s*.855,.29,engineMetal)
 fairing([(-5.69,.105,.17),(-5.27,.14,.21),(-4.92,.14,.23),(-4.58,.08,.17)],s*1.186,.27,steel)
 for xx in [-5.39,-5.21,-5.03]:
  pipe((xx,s*1.279,.13),(xx+.093,s*1.279,.397),.036,coal)
 pipe((-5.82,s*.905,.62),(-5.19,s*1.106,.905),.035,alu)
 pipe((-5.19,s*1.106,.905),(-4.45,s*1.084,.974),.042,steel)
 # Finned transition collar at the break between the block and the shrouds.
 for xx,mm in [(-4.89,iron),(-4.75,steel),(-4.61,coal),(-4.46,steel)]:
  fairing([(xx,.365,.54),(xx+.069,.368,.54)],s*.764,.617,mm)
 # Upper and lower bright surfaces are separate from the spine. The two
 # facets give a broad reflection even when the ship points diagonally.
 fairing([(-4.56,.168,.34),(-4.16,.272,.535),(-3.64,.283,.58),(-2.31,.262,.61),(-1.97,.196,.48)],s*.922,.59,iron)
 fairing([(-4.35,.124,.161),(-4.1,.234,.237),(-3.65,.258,.245),(-2.46,.257,.293),(-2.18,.24,.264),(-1.99,.143,.169)],s*.834,.879,silverPanel)
 fairing([(-4.32,.128,.097),(-4.04,.215,.163),(-3.47,.252,.183),(-2.46,.24,.19),(-2.02,.198,.145)],s*1.016,.402,lowerPanel)
 for xx in [-3.88,-3.04,-2.36]:
  pipe((xx,s*.805,1.134),(xx+.036,s*1.071,.961),.018,steel)
  pipe((xx,s*1.071,.961),(xx+.036,s*1.088,.798),.017,iron)
  block(xx,s*.81,1.139,.043,.048,.036,rim)
 pipe((-4.03,s*1.095,.744),(-2.19,s*1.107,.688),.056,coal)
 pipe((-4.09,s*1.134,.675),(-2.11,s*1.123,.615),.023,alu)
 # Outer jacket: its top ridge is clear of the swept wing root.
 fairing([(-4.313,.094,.116),(-4.108,.158,.215),(-3.23,.167,.218),(-2.41,.207,.255),(-2.017,.122,.16)],s*1.611,1.076,lowerPanel)
 for xx in [-3.627,-2.671]:
  pipe((xx,s*1.519,1.292),(xx+.051,s*1.778,1.17),.016,steel)
 for i in range(5):
  block(-3.789+.196*i,s*1.735,1.03,.092,.032,.066,iron)
 pipe((-4.103,s*1.522,1.328),(-2.164,s*1.562,1.331),.043,iron)
 # High louvres sit inboard so they do not occlude the silver cowling.
 fairing([(-4.42,.133,.102),(-4.09,.254,.258),(-3.48,.268,.273),(-2.31,.284,.293),(-1.97,.168,.188)],s*.898,1.278,steel)
 fairing([(-4.42,.118,.128),(-4.09,.212,.242),(-3.32,.236,.253),(-2.49,.252,.248),(-1.988,.143,.117)],s*1.288,.857,iron)
 # The top is olive. A bevel facing the camera catches the white light.
 fairing([(-4.152,.107,.099),(-3.861,.211,.157),(-2.765,.219,.182),(-2.449,.191,.144)],s*.404,1.886,drab)
 for xx in [-3.839,-3.235,-2.758]:
  rod(xx,xx+.055,s*.407,1.884,.232,iron,n=9)
  block(xx,s*.409,2.096,.057,.086,.084,steel)
 pipe((-4.016,s*.48,2.021),(-2.597,s*.48,2.043),.043,olive)
 for u,v,mm in [(-4.179,-3.763,steel),(-3.724,-3.432,silverPanel),(-3.401,-3.12,steel),(-3.091,-2.883,silverPanel),(-2.844,-2.61,steel),(-2.58,-2.137,silverPanel)]:
  fairing([(u,.078,.099),(u+.048,.124,.144),(v,.123,.144)],s*1.174,1.458,mm)
  block(u+.059,s*1.303,1.498,.047,.038,.053,alu)
 for xx in [-3.883,-3.024,-2.36]:
  pipe((xx,s*.81,1.555),(xx+.03,s*1.141,1.422),.019,iron)
  pipe((xx+.03,s*1.141,1.422),(xx+.093,s*1.158,1.21),.019,steel)
  block(xx,s*.875,1.56,.061,.061,.036,alu)
 pipe((-4.08,s*1.213,1.1),(-2.081,s*1.186,1.076),.058,iron)
 rod(-3.87,-2.14,s*1.235,1.116,.028,steel)
 for xx in [-3.66,-3.46,-3.25,-3.04]:
  block(xx,s*1.411,.984,.127,.072,.062,steel)
 fairing([(-4.31,.12,.099),(-3.93,.164,.142),(-2.79,.179,.157),(-2.25,.182,.171)],s*.435,1.538,iron)
 for xx in [-3.99,-3.74,-3.24,-2.78]:
  rod(xx,xx+.044,s*.45,1.556,.174,iron,n=9)
 rod(-3.966,-2.73,s*.478,1.626,.052,olive)
 for xx in [-3.81,-3.14]:
  block(xx,s*.446,1.696,.094,.118,.182,iron)
  block(xx,s*.446,1.788,.082,.095,.032,steel)
 # Splayed spar, elbow, and elevated intake lip on either side of the spine.
 pipe((-5.31,s*.659,1.004),(-4.87,s*.815,1.528),.129,iron)
 pipe((-4.87,s*.815,1.528),(-4.44,s*.741,1.554),.136,steel)
 pipe((-4.44,s*.741,1.554),(-4.04,s*.647,1.19),.115,iron)
 pipe((-5.44,s*.76,.969),(-4.95,s*.87,1.659),.036,alu)
 pipe((-4.95,s*.87,1.659),(-4.56,s*.823,1.67),.028,rim)
 pipe((-5.058,s*1.159,.702),(-4.115,s*.993,1.39),.104,silverPanel)
 pipe((-4.31,s*1.024,1.327),(-3.883,s*.699,1.539),.09,alu)
 rod(-4.63,-3.97,s*.46,1.285,.138,iron)
 rod(-4.34,-4.14,s*.465,1.29,.168,alu)
 block(-4.32,s*.497,1.473,.094,.084,.089,light)
 # Dark inset deck with olive conduits and staggered maintenance covers.
 rod(-4.48,-2.28,s*.296,1.405,.112,drab)
 pipe((-4.19,s*.511,1.18),(-2.06,s*.493,1.32),.041,rim)
 for i,(xx,ll) in enumerate([(-4.03,.22),(-3.59,.48),(-3.04,.359),(-2.61,.39),(-2.22,.21)]):
  block(xx,s*.207,1.51,ll,.348,.198,drab if i%2 else iron)
  block(xx,s*.23,1.616,ll*.77,.127,.05,olive if i in (0,1,3) else steel)
  block(xx-.06,s*.331,1.617,.065,.056,.025,alu)
 for xx in [-3.88,-3.31,-2.85]:
  pipe((xx,s*.114,1.564),(xx,s*.483,1.477),.043,iron)
  pipe((xx,s*.483,1.477),(xx+.09,s*.591,1.13),.041,steel)
 # Split bright service panels set into the darker shroud.
 fairing([(-4.275,.111,.154),(-4.031,.137,.19),(-3.863,.136,.174)],s*1.117,1.529,silverPanel)
 fairing([(-2.976,.078,.134),(-2.687,.126,.184),(-2.198,.161,.191),(-2.069,.107,.163)],s*1.169,1.527,silverPanel)
 pipe((-4.764,s*1.301,1.285),(-4.182,s*1.137,1.649),.089,silverPanel)
 pipe((-5.135,s*1.298,.981),(-4.732,s*1.301,1.285),.079,silverPanel)
 for xx in [-3.627,-3.172]:
  block(xx,s*1.217,1.596,.084,.093,.069,alu)
 pipe((-3.83,s*1.213,1.549),(-2.864,s*1.218,1.558),.028,alu)
 pipe((-4.273,s*1.003,1.533),(-3.919,s*.685,1.922),.068,steel)
 pipe((-3.993,s*.642,1.942),(-3.627,s*.737,1.989),.038,metalEdge)
 for xx in [-3.67,-3.23,-2.753]:
  pipe((xx,s*.547,1.753),(xx-.068,s*.776,1.469),.068,drab)
 # The leading panel folds across the two cheeks of the block.
 pipe((-2.587,s*.53,1.708),(-2.141,s*.994,1.52),.085,alu)
 pipe((-2.142,s*.994,1.52),(-2.131,s*1.351,1.207),.07,steel)
 pipe((-2.287,s*.664,1.749),(-2.052,s*1.022,1.572),.047,rim)
 for i in range(3):
  pipe((-3.83+i*.324,s*.566,1.782),(-3.724+i*.324,s*1.02,1.602),.032,metalEdge)
  block(-3.741+i*.324,s*.771,1.726,.082,.135,.048,steel)
 pipe((-4.109,s*1.479,1.309),(-3.785,s*1.632,1.277),.045,alu)
 pipe((-2.78,s*1.609,1.3),(-2.143,s*1.646,1.213),.046,steel)
 pipe((-6.869,s*1.147,-.328),(-5.814,s*.998,-.035),.044,steel)
 pipe((-5.806,s*.998,-.035),(-4.609,s*.964,.072),.05,steel)
 fairing([(-5.478,.139,.078),(-5.127,.167,.249),(-4.727,.168,.192)],s*.884,1.108,engineMetal)
 pipe((-5.466,s*.831,1.218),(-5.166,s*.803,1.377),.041,rim)
 pipe((-5.166,s*.803,1.377),(-4.844,s*.818,1.343),.04,alu)
 # Piston and linkage above the lower lip.
 pipe((-5.107,s*1.172,.751),(-4.74,s*1.242,1.129),.092,engineMetal)
 pipe((-4.74,s*1.242,1.129),(-4.173,s*1.207,1.374),.074,alu)
 pipe((-4.953,s*1.248,.839),(-4.678,s*1.298,1.132),.037,rim)
 pipe((-4.633,s*1.067,.996),(-4.452,s*1.169,1.397),.044,rim)
 pipe((-5.602,s*1.14,.531),(-5.143,s*1.144,.608),.05,steel)
 for i in range(4):
  block(-5.482+i*.166,s*1.16,.435,.084,.093,.076,steel)
 # Bright continuous manifold across the leading end of the engine jacket.
 panel([(-2.65,.21),(-2.43,.68),(-2.08,.94),(-1.89,.71),(-1.99,.22)],1.048,.227,silverPanel)
 pipe((-2.64,s*.42,1.267),(-2.12,s*.976,1.052),.061,alu)
 panel([(-2.02,.92),(-1.87,1.56),(-1.45,1.42),(-.7,.78),(-.91,.54)],.56,.42,drab)
 rod(-1.86,-.61,s*.78,.92,.17,olive,.10,n=7)
 block(-1.76,s*.91,1.03,.095,.102,.079,light)
 rod(-1.91,-1.19,s*.76,1.12,.154,drab,.072)
 pipe((-1.86,s*.83,1.12),(-2.29,s*.56,1.28),.059,rim)
 # Forward knuckles.
 panel([(-1.12,1.84),(-.57,2.55),(-.22,2.32),(-.06,1.69),(-.77,1.32)],.18,.245,iron)
 panel([(-.96,1.88),(-.55,2.36),(-.33,2.21),(-.19,1.78),(-.71,1.53)],.411,.092,drab)
 rod(-.79,-.56,s*1.96,.513,.046,rim)
 # Segmented steel arch, with a bright inner strip and transverse ribs.
 def arch(x):
  t=(x-2.67)/3.96
  return 2.67*sqrt(max(.02,1-t*t))*(1-.1*max(0,x-3.4)/2.8)
 def band(a,b,profile,m):
  rows=[]
  for x0 in (a,(a+b)*.5,b):
   f=min(1,(6.36-x0)*1.56)
   row=[(x0,s*(arch(x0)+dy*f),z0*f) for dy,z0 in profile]
   rows.append(row if s>0 else row[::-1])
  solid(rows,m)
 for i in range(23):
  a=-.37+i*.286;end=a+.28
  band(a,end,[(-.54,-.174),(.49,-.16),(.5,.128),(.346,.286),(-.183,.344),(-.49,.18)],iron if i%4 else steel)
  band(a+.006,end-.003,[(-.56,-.11),(-.471,.115),(-.16,.332),(-.19,.36),(-.54,.195)],(bright if i%4==0 else chrome) if 5<=i<=14 else steel)
  band(a,a+.025,[(-.562,-.16),(.51,-.14),(.517,.165),(.35,.312),(-.21,.377),(-.55,.215)],coal)
  band(a+.025,a+.041,[(-.55,-.16),(.51,-.14),(.51,.16),(.35,.309),(-.21,.37),(-.54,.21)],rim if i%3==0 else steel)
  if 5<=i<=14:
   band(a+.006,end-.003,[(-.493,.19),(-.425,.209),(-.418,.256),(-.484,.224)],steel)
   band(a+.076,a+.098,[(-.563,-.05),(-.17,.348),(-.193,.38),(-.563,.218)],iron)
  if 8<=i<=20:
   band(a+.095,a+.136,[(.41,.2),(.498,-.102),(.531,-.081),(.46,.22)],alu if i%2 else steel)
  if i>13:
   band(a+.026,end-.053,[(-.07,.338),(.067,.321),(.075,.35),(-.072,.365)],rim if i in (15,19,21) else steel)
   band(a+.06,end-.015,[(.25,.303),(.45,.22),(.445,.247),(.238,.322)],steel)
  if i in (0,1,3,7,9,10,12,15,17,19):
   block(a+.15,s*(arch(a+.15)-.05),.35,.122,.083,.045,steel)
 # A forked cradle with a rounded breech. Keep the two long forward
 # slides separate so the dark opening survives at native game scale.
 if armed:
  fairing([(-.85,.144,.186),(-.58,.246,.235),(-.16,.225,.245),(.28,.183,.195)],s*.222,.103,drab)
  pipe((-.81,s*.341,.174),(-.18,s*.49,.29),.076,olive)
  pipe((-.18,s*.49,.29),(.34,s*.439,.212),.063,steel)
  fairing([(.16,.06,.133),(.386,.147,.289),(.73,.163,.38),(.998,.11,.26),(1.23,.081,.15)],s*.346,-.03,coal)
  pipe((.328,s*.455,.275),(.568,s*.587,-.236),.066,drab)
  pipe((.568,s*.587,-.236),(1.14,s*.541,-.351),.071,olive)
  pipe((.961,s*.565,-.291),(1.547,s*.416,-.048),.064,drab)
  pipe((.643,s*.332,.674),(.799,s*.592,.011),.057,olive)
  pipe((.915,s*.361,.627),(1.123,s*.534,.005),.052,drab)
  for xx in [.464,.76,1.075]:
   pipe((xx,s*.544,.067),(xx,s*.641,.067),.079,coal)
   pipe((xx,s*.642,.067),(xx,s*.659,.067),.048,gold)
  pipe((.407,s*.449,.373),(.458,s*.617,-.349),.099,drab)
  pipe((.706,s*.466,.408),(.684,s*.645,-.335),.066,metalEdge)
  pipe((.393,s*.605,-.353),(.917,s*.556,-.456),.057,steel)
  pipe((.165,s*.451,.469),(.285,s*.538,-.184),.073,metalEdge)
  pipe((-.368,s*.39,.223),(.15,s*.5,.087),.128,olive)
  fairing([(1.015,.082,.14),(1.352,.166,.162),(2.14,.135,.147),(2.501,.037,.053)],s*.288,.112,drab)
  fairing([(1.06,.08,.065),(1.67,.126,.118),(2.143,.114,.109),(2.471,.031,.035)],s*.284,-.085,drab)
  pipe((1.302,s*.382,.286),(2.403,s*.277,.174),.028,olive)
  pipe((1.46,s*.443,-.022),(2.306,s*.278,-.002),.021,metalEdge)
  for xx in [1.73,2.104]:
   block(xx,s*.362,.292,.039,.127,.042,iron)
rod(-2.02,-.88,0,1.15,.237,glass)
block(-1.856,0,1.208,.182,1.68,.22,olive)
for xx in [-1.66,-1.28,-.96]:
 pipe((xx,-.275,1.38),(xx,.275,1.38),.036,steel)
# Olive dorsal cover over the transmission.
fairing([(-4.171,.108,.073),(-3.898,.267,.153),(-3.184,.329,.186),(-2.779,.288,.171),(-2.47,.157,.066)],0,1.978,drab)
for xx in [-3.84,-3.236,-2.791]:
 pipe((xx,-.532,2.052),(xx,.532,2.052),.046,iron)
 pipe((xx,-.24,2.146),(xx,.24,2.146),.023,metalEdge)
# Transverse trunnion and underslung mass below the split rails.
rod(-.845,.231,0,.045,.244,drab,.387,n=8)
fairing([(-.797,.182,.13),(-.551,.334,.192),(-.21,.382,.246),(.253,.239,.159)],0,.254,olive)
for q in [-1,1]:
 pipe((-.614,q*.391,.351),(-.076,q*.468,.346),.091,metalEdge)
 pipe((-.542,q*.391,.233),(-.114,q*.479,.193),.133,drab)
 rod(-.392,-.346,q*.393,.246,.171,iron,n=8)
 rod(-.061,.014,q*.422,.244,.16,olive,n=8)
if armed:
 rod(.09,.358,0,-.071,.346,iron,.508,n=12)
 rod(.358,.939,0,-.071,.508,coal,.507,n=12)
 rod(.939,1.349,0,-.071,.507,iron,.269,n=12)
 fairing([(.239,.268,.073),(.589,.384,.162),(.955,.341,.135),(1.223,.235,.047)],0,-.492,iron)
 for xx,rr in [(.291,.485),(.531,.535),(.923,.529),(1.069,.454)]:
  rod(xx,xx+.06,0,-.061,rr,drab if xx==.531 else iron,n=12)
 # Raised, chamfered olive cover with a distinct narrow overhang.
 fairing([(.169,.192,.086),(.286,.436,.132),(.999,.473,.123),(1.39,.24,.062)],0,.42,coal)
 fairing([(.263,.171,.087),(.363,.345,.162),(.484,.383,.248),(.943,.349,.223),(1.149,.308,.162),(1.314,.163,.073)],0,.661,olive)
 fairing([(.344,.134,.026),(.536,.249,.109),(.88,.259,.107),(1.208,.13,.021)],0,.863,olive)
 for side in [-1,1]:
  pipe((.372,side*.341,.611),(.559,side*.303,.752),.026,metalEdge)
  pipe((.559,side*.303,.752),(.921,side*.282,.728),.021,olive)
  block(.677,side*.383,.59,.049,.043,.069,iron)
  pipe((1.019,side*.541,-.208),(1.835,side*.409,-.09),.118,drab,r2=.073)
  pipe((1.836,side*.409,-.09),(2.391,side*.242,.034),.076,iron,r2=.064)
  pipe((1.292,side*.351,.233),(2.092,side*.334,.201),.074,drab)
  rod(1.496,1.657,side*.364,.174,.112,iron,n=8)
  pipe((.342,side*.341,.641),(.485,side*.285,.862),.036,alu)
  pipe((.728,side*.38,.622),(.811,side*.348,.838),.021,metalEdge)
  pipe((1.078,side*.321,.656),(1.321,side*.218,.408),.058,drab)
  pipe((.487,side*.547,.382),(.569,side*.612,-.134),.041,metalEdge)
  pipe((.848,side*.582,.324),(.868,side*.638,-.14),.036,gold)
  pipe((-.614,side*.467,.306),(.132,side*.574,.2),.128,olive,r2=.161)
  pipe((-.342,side*.459,.173),(.103,side*.51,.164),.127,drab)
  pipe((-.614,side*.341,.424),(-.138,side*.421,.437),.117,olive)
  pipe((-.32,side*.398,.337),(.21,side*.575,.331),.094,metalEdge)
  pipe((.544,side*.366,.744),(.54,side*.28,.901),.026,metalEdge)
  pipe((.989,side*.327,.801),(1.267,side*.233,.577),.038,metalEdge)
  pipe((.158,side*.473,-.086),(.612,side*.579,-.296),.057,drab)
  pipe((1.057,side*.622,-.129),(1.748,side*.411,-.125),.042,metalEdge)
  # Thin crossbars on the dark throat between the slides.
  for xx in [1.51,1.85,2.238]:
   pipe((xx,side*.085,.119),(xx+.038,side*.252,.195),.022,steel)
 for s in [-1,1]:
  pipe((1.322,s*.375,.082),(1.967,s*.294,.086),.1,drab)
  pipe((1.969,s*.294,.086),(2.661,s*.097,.081),.093,iron,r2=.041)
  pipe((1.379,s*.367,-.112),(2.466,s*.141,.041),.043,olive)
 rod(1.225,2.481,0,.092,.176,coal,.128,n=12)
 rod(2.305,2.749,0,.104,.158,steel,.108,n=10)
 rod(2.686,2.83,0,.104,.119,iron,.088,n=10)
 rod(2.83,3.951,0,.104,.048,steel,.012,n=10)
if state in ('front','rear'):
 parts.clear()
 ship.hide_render=True
 # Recenter the mesh within a 256px cell at the same 48px/unit as the hull.
 if state=='front':
  front(0)
  ship.location=(0,-2.515,-.28)
 else:
  rear(0)
  ship.location=(0,3.18,-1.09)
for m,(verts,faces) in parts.items():
 data=b.data.meshes.new(m.name)
 data.from_pydata(verts,[],faces)
 data.update()
 obj=link(b.data.objects.new(m.name,data))
 obj.parent=ship;data.materials.append(m)
cam=link(b.data.objects.new('camera',b.data.cameras.new('ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=16/3 if state in ("front","rear") else 16
cam.location=(0,-sqrt(51),7);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-5,3,8),465,3,(1,.968,.905)),((1,-7,4),440,3,(.88,.89,1)),((3,7,2),340,2,(1,.97,.925)),((0,-2,8),180,2,(1,1,1))]:
 l=link(b.data.objects.new('softbox',b.data.lights.new('key','AREA')))
 l.location=pos;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
 l.data.energy=power;l.data.size=size;l.data.color=col
if os.getenv('BLEND_OUT'):b.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'],compress=True)
for i in list(map(int,args[1:])) or range(64):
 root.rotation_euler.z=-2*pi*i/64
 S.render.filepath=os.path.join(os.path.abspath(args[0]),'%02d.png'%i)
 b.ops.render.render(write_still=True)
