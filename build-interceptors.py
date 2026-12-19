"""Blender 4.3: blender -b -P build-interceptors.py [-- ragnar ...].
The X/Y plane is the flight deck. All dimensions include the fixed engine sockets.
"""
from pathlib import Path
import math,sys,os,textwrap
import bpy as b,bmesh
op=b.ops
src=Path('build-orbital.py').read_text()
exec(src[:src.index('for k,id')].replace('v.segments=3','v.segments=1').replace('vertices=24','vertices=16'))
# nose, waist, nozzle offset, stern, canopy length, wing cross sections
# Each station gives longitudinal position, lateral centre, half beam and half depth.
fleet={
'kestrel':(4.85,1.56,1.06,4.55,3.55,[(-3.1,2.4,.15,.13),(-1.6,2.25,1.97,.41),(-.7,2.15,1.8,.4),(1.6,2.26,.89,.28),(3.75,2.68,.11,.08)]),
'lastkahn':(5.15,1.86,1.66,5.75,1.56,[(-4.2,2.78,1.48,.63),(-2.2,2.9,1.76,.7),(.4,2.87,1.53,.61),(2.6,3.9,.56,.45)]),
'nadel':(6.6,1.24,.78,4.7,2.75,[(-2.2,1.8,.61,.24),(-1.3,2.52,1.85,.56),(.15,3.01,1.91,.54),(1.45,3.88,1.04,.45),(4,4.16,.65,.3),(6.7,3.99,.09,.07)]),
'vanguard':(4.3,1.58,2.35,4.38,3.25,[(-3.4,4.68,.11,.09),(-1.65,3,2.69,.36),(-.6,2.92,2.28,.51),(.46,3.58,1.5,.57),(2.18,3.92,.98,.37),(5.87,3.76,.14,.08)]),
'spectre':(4.9,1.46,2.94,3.4,3.82,[(-3.75,5.41,.4,.22),(-2.47,3.25,2.75,.41),(-1.15,2.73,2.32,.37),(.3,1.87,1.4,.32),(1.32,1.6,.37,.09)]),
'leviathan':(6.2,2.02,3.525,5.6,1.72,[(-1.25,7.93,.19,.09),(-.55,4.4,3.91,.38),(.65,3.56,3.17,.46),(2.18,2.6,2.18,.34),(4.5,1.52,.46,.17)]),
'manta':(4.44,1.66,1.55,4.37,2.95,[(-4.68,6.53,.08,.07),(-2.51,5.25,1.23,.29),(-1.6,3.54,2.61,.39),(-.12,3,2.34,.56),(1.6,2.21,1.59,.41),(3.1,1.44,.36,.19),(3.72,1.22,.04,.05)]),
'ragnar':(3.55,1.42,2.17,5.27,2.4,[(-1.3,1.48,.41,.26),(-.28,2.32,1.28,.45),(1.2,3.98,1.1,.48),(2.86,5.12,.96,.53),(4.5,5.53,.91,.46),(6.85,5.36,.82,.39),(9.05,4.59,.78,.34),(10.56,3.39,.69,.27),(11.96,1.72,.099,.085)])}
def loft(rows,material,s=1,bevel=.045):
 verts=[];faces=[]
 for i,(y,x,w,z,h) in enumerate(rows):
  for u,v in [(-.61,1),(.61,1),(1,.42),(1,-.38),(.68,-1),(-.68,-1),(-1,-.38),(-1,.42)]:
   verts.append((s*(x+w*u),y,z+h*v))
  if i:
   for j in range(8):
    a=8*i+j;c=8*i+(j+1)%8
    faces.append([a-8,c-8,c,a])
 faces.extend([list(range(8)),list(range(len(verts)-8,len(verts)))])
 mesh=b.data.meshes.new('Chine');mesh.from_pydata(verts,[],faces)
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 o=b.data.objects.new('Hull',mesh);b.context.collection.objects.link(o);b.context.view_layer.objects.active=o;finish(material,bevel)

def foil(s,profile,z):
 curved=name in ['ragnar','nadel','manta'] and len(profile)>=5
 def sample(i,t):
  a,c=profile[i:i+2]
  if not curved:return [p+t*(q-p) for p,q in zip(a,c)]
  start=profile[max(0,i-1)]
  end=profile[min(len(profile)-1,i+2)]
  return [p+.5*t*(q-u+t*(2*u-5*p+4*q-v+t*(3*(p-q)+v-u)))
          for u,p,q,v in zip(start,a,c,end)]
 times=(.013,.25,.5,.75,.987) if curved else (.013,.987)
 rows=[sample(i,t) for i in range(len(profile)-1) for t in ((0,.25,.5,.75) if curved else (0,))]
 loft([(y,x,w,z,h) for y,x,w,h in rows+[profile[-1]]],dark,s)
 for i,(a,c) in enumerate(zip(profile,profile[1:])):
  def skin(t,u,width,height,depth):
   y,x,w,h=sample(i,t)
   return y,x+u*w,w*width,z+h+height,depth
  # Separate plates preserve narrow black panel gaps even at oblique angles.
  for u,w,h,d,m in [(0,.948,-.035,.112,steel),(-.075,.73,.079,.063,(paint if name=="ragnar" and curved else ice if i%3!=1 else paint)),(.81,.057,.086,.019,rim)]:
   loft([skin(t,u,w,h,d) for t in times],m,s,.017)
  if max(a[2],c[2])>.63 and c[0]-a[0]>.89 and i%2==0:
   def detail(t,u,width,level,h):
    return skin(t,u,width,level,h)
   # Inset access hatch, reinforcement edge and paired ceramic identifiers.
   for u,width,m,h in [(.02,.425,dark,.155),(.02,.364,steel,.17),(.33,.036,rim,.192)]:
    loft([detail(t,u,width,h,.014) for t in (.19,.48,.79)],m,s,0)
   for t in (.25,.32,.39,.46):
    loft([detail(t+j,-.04,.215,.189,.013) for j in (0,.034)],dark,s,.005)
   for t in (.68,.75):
    loft([detail(t+j,.032,.24,.193,.011) for j in (0,.025)],rim,s,.004)
  if i>=1:
   loft([skin(t,-.61,.079,.161,.019) for t in ((.11,.36,.65,.91) if curved else (.11,.91))],lamp,s,.008)
  if i==1 or (i==3 and name=="ragnar"):
   for t in [.24,.34,.44,.54,.64]:
    loft([skin(t+j,.19,.27,.15,.017) for j in (0,.05)],dark,s,.006)

def engine(x,r,length):
 for dist,radius,width,color in [(length*.5,.94,length,dark),(length*.54,1,length*.78,steel),(.14,1.02,.29,paint),(.34,.99,.065,rim),(.56,1.014,.18,dark),(.73,1.015,.072,lamp),(length*.6,1.014,.13,paint),(.005,.78,.06,dark),(-.04,.64,.04,lamp),(-.08,.41,.04,core)]:
  pipe(x,-back+dist,.18,r*radius,width,color)

def fin(s,x,y,h):
 loft([(y-1.6,x,.065,h,.075),(y-.38,x,.14,h*.61,h*.46),(y+1.36,x,.105,.65,.22)],paint,s)
 loft([(y-1.38,x,.041,h+.06,.02),(y-.4,x,.047,h*1.07,.02)],rim,s,.01)

def service_bay(side):
 # Turbine cowlings, heat shields and exposed feed pipes on the aft deck.
 s=side
 x=max(w*.82,nozzle*.82)
 deck=1.38 if x<w else 1.09
 start=-back+.24
 loft([(start,x,.41,deck-.28,.29),(start+.68,x,.52,deck-.23,.48),(-1.48,x,.45,deck-.13,.46),(-.58,w*.88,.28,1.08,.24)],paint,s,.065)
 pipe(s*x,start+.82,deck+.08,.319,1.65,dark)
 for j in range(7):
  pipe(s*x,start+.12+j*.209,deck+.08,.332,.105,[rim,steel,steel,lamp,steel,ice,steel][j])
 for j in (-1,1):
  pipe(s*(x+j*.352),start+.94,deck+.065,.056,1.68,rim)
 loft([(start+1.53,x,.38,deck+.06,.31),(-1.17,x,.42,deck+.14,.28),(-.48,w*.91,.19,1.21,.12)],ice,s,.043)
 for j in range(4):
  box(s*x,-1.53-.15*j,deck+.412-.01*j,.48,.088,.052,dark,.009)
 # Centreline spine and slim canopy rails.
 loft([(-back+.44,.47,.09,1.32,.08),(-1.38,.63,.115,1.55,.09),(-.32,.57,.07,1.52,.045)],steel,s,.018)
 loft([(-.22,w*.52,.056,1.62,.06),(.17,w*.58,.07,1.76,.054),(canopy*.61,w*.405,.046,1.49,.044),(canopy,.21,.019,1.49-canopy*.16,.028)],rim,s,.012)
 if name in ['nadel','ragnar','vanguard','spectre']:
  # Projecting heat vanes, with inset contrasting spars.
  X=2.02 if name=='nadel' else nozzle+.21
  loft([(-back+.14,X,.18,1.36,.22),(-back+1.25,X*.85,.57,1.01,.54),(-.58,w*.88,.32,.94,.33)],paint,s,.055)
  loft([(-back-1.08,X+.92,.045,2.38,.06),(-back+.16,X+.43,.14,1.79,.67),(-back+1.98,X,.24,.89,.34)],steel,s,.044)
  loft([(-back-.95,X+.89,.039,2.42,.022),(-back+.14,X+.43,.071,2.457,.028),(-back+1.75,X,.043,1.36,.024)],rim,s,.011)
 if name=='nadel':
  loft([(2.69,.55,.18,.82,.22),(4.1,.405,.21,.755,.197),(6.1,.26,.085,.455,.12),(7.16,.32,.034,.22,.036)],ice,s,.03)
  loft([(2.82,.36,.069,.957,.043),(4.05,.29,.05,.95,.023),(5.76,.205,.034,.637,.018)],lamp,s,.008)

for name,(tip,w,nozzle,back,canopy,profile) in fleet.items():
 if '--' in sys.argv and name not in sys.argv[sys.argv.index('--')+1:]:continue
 op.wm.read_factory_settings(use_empty=True)
 dark=mat('Carbon',(.012,.017,.029),.34)
 paint=mat('Graphite',(.048,.062,.092),.57)
 steel=mat('Brushed titanium',(.077,.098,.139),.62)
 ice=mat('Alloy',(.205,.238,.295),.56)
 rim=mat('Milled edges',(.43,.5,.57),.65)
 glass=mat('Canopy',(.004,.012,.026),.27)
 glass.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.095
 lamp=mat('Ion',(.005,.5 if name=='lastkahn' else .215,1),.01,5)
 core=mat('Core',(.22,.85,1),.01,3)
 if name=='lastkahn':
  loft([(1.2,0,1.51,.59,.79),(4.9,0,.98,.44,.67),(5.27,0,.91,.38,.63)],steel)
  box(0,5.25,.4,1.41,.14,.94,dark,.06)
  box(0,5.34,.4,.59,.07,.29,lamp,.025)
 if name=='ragnar':
  for j in range(3):
   box(0,-2.36-j*.77,1.55,.91,.69,.19,steel,.045)
   box(0,-2.36-j*.77,1.65,.45,.105,.028,lamp,.009)
 if name=='leviathan':
  for x in [-1.76,1.76]:
   box(x,-1.74,.06,2.48,3.54,.82,paint,.15)
  loft([(-1.3,0,1.08,1.53,.17),(.5,0,.93,1.72,.44),(2.57,0,.66,1.34,.32)],steel)
  for j in range(3):box(0,.61+j*.29,2.14-.068*j,.78,.13,.06,dark,.02)
 for side in (-1,1):
  foil(side,profile,.04)
  engine(nozzle*side,min(.93,nozzle*.88),5.65 if name=='leviathan' else 3.7)
  if name=='spectre':
   foil(side,[(-3.61,5.04,.62,.32),(-2,5.14,.79,.43),(.3,5.32,.61,.27),(5.69,4.73,.045,.06)],.1)
   fin(side,5.15,-2.36,2.81)
  if name=='lastkahn':
   loft([(-5,3.85,.89,.57,.76),(-3.6,4.14,1.08,.58,.93),(1.84,4.19,.94,.46,.82),(2.96,4.08,.72,.44,.67)],steel,side,.14)
   for j in range(3):
    box(side*4.12,-3.36+j*2.08,1.36,1.57,1.97,.35,ice if j!=1 else paint,.13)
    box(side*4.12,-2.76+j*2.08,1.54,.68,.069,.032,lamp,.01)
  if name in ['nadel','ragnar']:
   fin(side,nozzle,-back+1.04,2.1)
   foil(side,[(-back-1.8,nozzle+.54,.11,.08),(-back+.49,nozzle+.46,.67,.42),(-1.13,nozzle+.12,.52,.33),(.68,nozzle,.11,.1)],.74)
  if name=='vanguard':
   loft([(-2.18,4,.46,.46,.29),(-1,4.27,.69,.52,.62),(.72,4.22,.61,.52,.52),(1.47,4.08,.45,.44,.41)],steel,side,.12)
  if name!='ragnar':
   # Wing-mounted coolant pods with slatted radiator covers.
   x,y,z,r={
    'manta':(4.35,-1.34,.43,.48),'kestrel':(2.69,-.38,.38,.32),
    'spectre':(5.24,-.26,.42,.36),'nadel':(4.09,2.57,.48,.42),
    'lastkahn':(2.7,-1.7,.76,.44),'leviathan':(5.14,.12,.43,.48),
    'vanguard':(3.83,2.82,.38,.39)}[name]
   loft([(y-1.25,x,.15,z,.14),(y-.69,x,r,z,.31),(y+.54,x,r*.93,z,.31),(y+1.35,x,.09,z-.15,.08)],steel,side)
   box(side*x,y,z+.31,r*1.25,1.15,.095,paint,.03)
   for j in range(5):box(side*x,y-.43+j*.21,z+.37,r,.097,.06,lamp if j==0 else rim,.016)
   for dx in [-1,1]:pipe(side*(x+dx*r*.83),y,z+.13,.066,1.6,rim)
  if name in ['manta','leviathan','kestrel']:
   fin(side,nozzle,-back+1.26,1.58 if name=='kestrel' else 2.43)
  if name=='manta':
   loft([(-4.6,6.52,.04,.15,.06),(-2.49,5.83,.29,.26,.22),(-1.3,5.33,.32,.4,.19),(.95,3.79,.11,.43,.09)],ice,side)
  if name=='ragnar':
   # Swept stabilisers at the stern and recessed outboard weapon decks.
   foil(side,[(-4.42,3.46,.42,.13),(-3.54,2.79,1.61,.21),(-2.01,2.31,1.43,.28),(-.13,1.64,.52,.21)],.25)
   plate([(side*x,y) for x,y in [(5.47,2.51),(7.94,3.35),(7.36,5.57),(5.85,6.52)]],.05,.43,steel,.12)
   plate([(side*x,y) for x,y in [(5.65,2.76),(7.82,3.45),(7.23,5.44),(5.93,6.22)]],.29,.17,ice,.07)
   loft([(2.95,6.55,.14,.31,.05),(3.85,6.58,.53,.42,.22),(5.32,6.49,.46,.39,.2),(6.23,6,.12,.29,.12)],paint,side)
   for j in range(3):box(side*7.29,3.82+j*.22,.39,.33,.083,.045,dark,.009)
   loft([(7.2,4.42,.09,.06,.12),(8.49,4.15,.82,.12,.24),(10.31,3.48,.61,.08,.23),(11.95,1.74,.06,.04,.05)],steel,side)
   loft([(1.32,3.93,.36,.46,.12),(1.86,4.47,1.19,.47,.29),(2.31,4.88,.77,.45,.26)],ice,side)
   for j in range(3):box(side*3.59,-3.44+j*.21,.65,.41,.096,.096,paint,.012)
 if name=='leviathan':engine(0,1.09,5.96)
 # Pressure shell, raised dorsal spine, paired longitudinal running lights.
 loft([(-back+.25,0,w*.71,.17,.53),(-1,0,w*1.24,.22,.92),(1,0,w,.29,.8),(tip,0,.32,.06,.22)],dark)
 loft([(-back+.4,0,w*.63,.79,.46),(-1,0,w*1.05,.72,.72),(1.1,0,w*.91,.72,.59),(tip+.05,0,.23,.26,.18)],steel)
 for side in (-1,1):
  loft([(-back+.52,w*.64,.22,.68,.34),(-1,w*.92,.42,.77,.53),(1.25,w*.82,.28,.84,.38),(tip-.1,.28,.097,.3,.095)],ice,side)
  loft([(-.9,w*.95,.052,1.306,.021),(1.25,w*.82,.047,1.23,.024),(tip-.54,.41,.026,.55,.013)],lamp,side,.009)
  for j in range(6):box(side*w*.42,-1.34-j*.212,1.431-.014*j,.5,.113,.054,dark,.018)
 loft([(-back+.41,0,.51,1.19,.176),(-1.2,0,.73,1.39,.133),(-.34,0,.54,1.41,.115)],paint)
 for j in range(3):box(0,-back+.84+j*.32,1.41+j*.023,.52,.065,.037,lamp if j==0 else rim,.01)
 for d,material in [(.057,steel),(0,glass)]:
  loft([(-.63,0,.56+d,1.31,.154),(.12,0,w*.62+d,1.48,.45-d),(canopy*.61,0,w*.43+d,1.22,.46-d),(canopy,0,.23+d,1.47-canopy*.16,.091)],material,1,.065)
 if name=='ragnar':
  for y,r,length,metal in [(3.93,.32,1.33,steel),(4.34,.34,.21,paint),(4.58,.245,.35,rim),(5.15,.128,.91,dark),(5.63,.081,.32,lamp)]:
   pipe(0,y,.27,r,length,metal)
  loft([(.42,0,.21,1.93,.036),(1.41,0,.17,1.754,.054),(2.35,0,.08,1.21,.02)],lamp)
 if name in ['kestrel','spectre']:
  loft([(.68,0,w*.593,1.39,.46),(.76,0,w*.583,1.37,.47)],steel,1,.015)
 if name=='nadel':
  for side in (-1,1):loft([(3,.42,.48,.54,.42),(6,.32,.28,.25,.24),(7.68,.35,.035,.11,.06)],steel,side)
 for side in (-1,1):service_bay(side)
 op.object.select_all(action='SELECT');op.object.convert(target='MESH');op.object.join()
 op.object.transform_apply(location=True,rotation=True,scale=True)
 hull=b.context.object;hull.name=name
 for layer in list(hull.data.uv_layers):hull.data.uv_layers.remove(layer)
 plating=src[src.index(' import numpy as np'):src.index(' op.export_scene.gltf(')]
 exec(textwrap.dedent(plating).replace('N=384','N=192').replace('rgb[stripe]=(.67,.47,.18)','rgb[stripe]*=.52').replace('/3.2','/1.82').replace('level[seam]=.33','level[seam]=.12').replace('0,.026','0,.04'))
 op.export_scene.gltf(filepath=os.path.abspath('assets/'+name+'.glb'),export_format='GLB',export_yup=True)
