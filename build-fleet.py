"""Driftwacht 0.9.2 • blender -b -P build-fleet.py [-- kestrel ...]
Model space is XY, bow +Y. Catalogue and flight use the same fitted hulls.
"""
import json,sys,os,textwrap
from pathlib import Path
src=Path('build-orbital.py').read_text()
exec(src[:src.index('for k,id')].replace('v.segments=3','v.segments=1').replace('vertices=24','vertices=12'))
exec('def shell'+Path('build-drift.py').read_text().split('def shell')[1].split('for k,id')[0])
# Keep the original Manta, delegate the seven updated hulls to the new yard.
exec(Path('build-interceptors.py').read_text(),{'__name__':'__main__'})
catalog=json.loads(Path('assets/catalog.json').read_text())
colors=[(.95,.205,.013),(.95,.38,.015),(.018,.32,.94),(.86,.018,.022),(.43,.079,.77),(.92,.56,.035),(.028,.73,.20),(.85,.055,.025)]
lights=[(.02,.78,1),(1,.42,.015),(.02,.86,1),(.98,.04,.01),(.17,.95,1),(1,.57,.04),(.13,1,.43),(1,.06,.02)]
# spar centres, port side. Each line is a separate structural profile.
profiles=[
 [(1.2,-3.22,.55),(3.48,-2.36,.98),(3.85,-.44,.63),(3.21,1.96,.14)],
 [(2.32,-4.75,.69),(3.19,-3.23,.89),(3.36,.66,1.01),(2.65,2.38,.54)],
 [(1.1,-3.4,.51),(2.37,-2.34,.53),(3.5,-3.31,.33),(4.33,-5.15,.06)],
 [(1.88,-3.44,.57),(4.3,-1.2,.98),(5.16,1.11,.82),(4.65,3.8,.53),(3.73,5.1,.07)],
 [(1.09,2.32,.37),(3.54,.12,1.22),(5.28,-2.4,.81),(6.14,-4.8,.48),(5.86,-6.14,.07)],
 [(3.43,-4.68,.78),(4.89,-3.39,1.28),(5.04,1.67,1.28),(4.64,4.76,.81),(4.02,5.87,.12)],
 [(1.65,-2.37,.52),(4.71,-3.21,1.12),(5.71,-1.1,.58),(5.46,2,.48),(4.06,5.52,.083)],
 [(1.57,1.9,.55),(3.98,2.57,.96),(5.35,.20,1.21),(5.07,-2.72,.59),(3.55,-4.67,.09)]]
# New gunmetal series. Manta remains the original green interceptor.
for i in [0,1,2,3,4,5,7]:
 colors[i]=(.052,.073,.11)
 lights[i]=(.008,.48 if i==1 else .27,1)
profiles[0]=[(.88,-3.3,.55),(2.28,-1.7,1.08),(3.75,-1.76,.83),(3.22,2.4,.09)]
profiles[2]=[(.8,-1.5,.4),(3.23,-.81,.68),(4.33,1.45,.52),(3.69,6.6,.06)]
profiles[4]=[(1.12,-2.62,.39),(4.87,-3.54,.79),(5.4,.31,.89),(4.3,5.81,.05)]
profiles[5]=[(1.28,2.3,.8),(4.2,1.71,1.21),(6.1,-.28,1.06),(8.2,-2.2,.11)]
profiles[7]=[(1.75,-2.7,.76),(4.63,-1.24,1.04),(5.34,2.63,1.07),(4.82,6.6,.64),(3.95,10.48,.065)]
def spar(points,hand,base,thick,painted):
 # cross sections perpendicular to the local path allow backwards swept tips
 def xy(i,t,u):
  a,c=points[i:i+2]
  x,y,w=[p+(q-p)*t for p,q in zip(a,c)]
  dx,dy=c[0]-a[0],c[1]-a[1]
  L=m.hypot(dx,dy)
  return hand*(x+dy/L*w*u),y-dx/L*w*u
 for i in range(len(points)-1):
  def quad(t,T,l,r,z,h,metal):
   plate([xy(i,t,l),xy(i,t,r),xy(i,T,r),xy(i,T,l)],z,h,metal,min(.045,h*.26))
  quad(-.04,1.05,-1,1,base,thick,dark)
  z=base+thick*.5
  quad(.01,.985,-.94,.94,z,.28,steel)
  quad(.034,.952,-.79,.65,z+.17,.20,painted if i!=1 else ice)
  quad(.041,.95,.68,.91,z+.16,.092,rim)
  quad(.08,.81,-.68,-.46,z+.28,.048,dark)
  quad(.11,.38,-.64,-.51,z+.308,.027,lamp)
  for j in range(3):quad(.66+j*.09,.71+j*.09,-.23,.52,z+.28,.045,dark)
def disk(x,y,z,r,h,a):
 op.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=h,location=(x,y,z));finish(a,.012)
def drive(x,y,z,r):
 pipe(x,y+r*2,z,r,4*r,dark)
 for j,(f,t) in enumerate([(1,steel),(.98,rim),(.92,dark),(1,steel),(.94,lamp),(1.05,steel),(.99,dark),(1,paint)]):
  pipe(x,y+(.13+.22*j)*r,z,r*f,r*.17,t)
 pipe(x,y,z,r*.73,.11,lamp)
 for s in [-1,1]:
  box(x+s*r*.69,y+2.86*r,z+r*.67,.28*r,2.71*r,.78*r,steel)
  box(x+s*r*.69,y+2.4*r,z+r*1.1,.16*r,1.23*r,.1*r,rim)
 box(x,y+2.97*r,z+.83*r,1.08*r,2.21*r,.68*r,paint,.12)
 for j in range(4):box(x,y+(2.2+.34*j)*r,z+1.184*r,.86*r,.17*r,.07*r,dark,.015)
def cannon(x,y,z,r):
 pipe(x,y-1.6,z,r,3.27,steel)
 for j,(a,w) in enumerate([(rim,1.18),(dark,1.24),(lamp,1.16),(dark,1.19),(steel,1.36),(paint,1.45),(dark,1.46)]):
  pipe(x,y-j*.32,z,r*w,.18 if j!=5 else .41,a)
 pipe(x,y+.11,z,r*.79,.09,dark)
 pipe(x,y+.165,z,r*.49,.04,lamp)
for k,entry in enumerate(catalog['ships']):
 id=entry['id']
 if id!='manta':continue
 if '--' in sys.argv and id not in sys.argv[sys.argv.index('--')+1:]:continue
 op.wm.read_factory_settings(use_empty=True)
 dark=mat('Basalt',(.012,.017,.026),.27);steel=mat('Blasted steel',(.134,.164,.208),.46)
 rim=mat('Milled aluminium',(.76,.87,.96),.55)
 ice=mat('Armour',[(.58,.63,.66),(.23,.27,.29),(.54,.65,.76),(.095,.12,.17),(.57,.63,.72),(.37,.39,.45),(.16,.18,.23),(.052,.059,.071)][k],.38)
 if k!=6:
  ice.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.235,.29,.36,1)
 paint=mat('Enamel',colors[k],.26);lamp=mat('Flux',lights[k],.1,2.4)
 glass=mat('Canopy',(.005,.084,.144),.52,.30)
 glass.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.11
 x=entry.get('nozzle',2.35*entry['width']);stern=entry.get('stern',entry['length']*4 if k!=3 else 4.38)
 tip=[5.33,4.3,7.23,5.42,5.34,6.27,3.9,4.41][k];w=[1.28,1.68,.9,1.46,1.31,1.85,1.12,1.92][k]
 shell([(-stern+.91,w*.78,0,.51),(-1.32,w*1.21,.08,.91),(1.98,w*.88,.06,.69),(tip,.17,.13,.17)],dark)
 shell([(-2.87,w*.66,.63,.44),(-.28,w,.71,.44),(2.3,w*.73,.49,.42),(tip+.12,.19,.15,.13)],ice)
 shell([(2.17,w*.38,.86,.27),(tip-.32,.11,.38,.08)],paint,.02)
 # Reinforced cockpits have shorter glazing than the scout models.
 glassW=w*[.84,.77,.85,.77,.84,.64,.97,.62][k]
 shell([(-.52,glassW*.51,1.09,.095),(.57,glassW*.61,1.18,.49),(2.37,glassW*.45,1.04,.32),(3.21,glassW*.17,.77,.13)],glass,.035)
 shell([(.19,glassW*.60,1.18,.41),(.31,glassW*.61,1.18,.456)],rim,.018)
 for s in [-1,1]:
  if k in [1,5,7]:
   plate([(s*.10,2.4),(s*w*.84,1.76),(s*w*.78,tip-.21),(s*.24,tip+.04)],.49,.73,steel,.14)
   for j in range(3):box(s*.71,tip-.62-j*.25,.87,.51,.12,.08,paint if j==0 else dark,.018)
  if k in [2,3,4,6]:
   pipe(s*.38,tip-1.11,.57,.115,2.20,rim)
   for j in range(5):pipe(s*.38,tip-1.40+j*.21,.57,.14,.12,steel)
  if k in [3,5,7]:
   for i in range(3):box(s*(.29+i*.26),-2.95,1.14,.20,1.12,.28,steel if i!=1 else paint)
  for j in range(4):box(s*1.1,-.33-j*.32,1.26,.39,.17,.1,dark if j%2 else rim,.021)
  for j in range(2):pipe(s*(x+.48+.18*j),-stern+1.86,1.06,.074,2.19,steel if j else rim)
 for s in [-1,1]:
  drive(s*x,-stern,.17,.68 if k<3 else .82)
  # twin blade rails and stabiliser roots
  plate([(s*.55,1.57),(s*(x+.48),.85),(s*(x+.61),-stern+1.74),(s*.55,-2.55)],.02,.67,steel)
  plate([(s*.86,1.15),(s*(x+.33),.6),(s*(x+.46),-1.32),(s*.74,-1.85)],.52,.45,paint,.065)
  spar(profiles[k],s,.31,.52 if k in [0,2,4,6] else .93,paint)
  if k==5:
   plate([(s*.55,3.8),(s*4.3,1.9),(s*8.15,-2.2),(s*2.6,-1.38)],.06,.49,ice,.13)
  if k in [2,4,7]:
   X=s*(x+.47)
   shellPoints=[(X-.19,-2),(X+.19,-2),(X+.09,-stern-1.6),(X-.09,-stern-1.6)]
   plate(shellPoints,1.02,1.09,paint,.12)
   box(X,-3.43,1.57,.097,1.54,.04,lamp,.01)
  if k==1:
   for j in range(3):
    y=-3.17+j*1.62
    box(s*(x+.21),y,1.02,1.84,1.58,1.55,dark,.23)
    box(s*(x+.21),y,1.17,1.92,1.43,1.47,paint if j!=1 else ice,.19)
    for t in [-.53,.53]:box(s*(x+.21),y+t,1.88,1.59,.094,.11,rim)
    box(s*(x+.21),y,1.94,.8,.56,.058,steel)
    for l in range(3):box(s*(x+.21),y-.18+.18*l,1.98,.61,.09,.04,dark)
  if k in [2,6]:
   for a in [-1,1]:plate([(s*.46,1.52),(s*1.52,1.25),(s*2.83,-2.93),(s*2.14,-2.55)],a*.47,.25,paint)
  if k in [0,3,7]:
   for j in range(2):
    plate([(s*.84,.6-j*.68),(s*1.88,.21-j*.68),(s*2.23,-.76-j*.68),(s*.89,-.3-j*.68)],1.03,.41,ice if j else paint,.09)
  for j in range(6):
   y=2.01-.44*j
   box(s*w*(.64+.044*j),y,1.12,.18,.32,.18,[steel,lamp,steel,rim,dark,steel][j],.033)
  cannon(s*[1.93,2.44,1.33,2.5,2.51,2.93,3.76,3.79][k],[2.65,3.6,3.47,4.09,1.8,4.94,1.67,3.84][k],.69,.195 if k<3 else .258)
  if k in [3,5,7]:cannon(s*(x+.89),2.72,1.28,.205)
 if k==5:
  drive(0,-stern,.17,.82)
  for X in [-x,0,x]:
   pipe(X,-stern+1.97,.17,.94,3.6,steel)
   for Y in [.53,.84,2.55,3.29]:pipe(X,-stern+Y,.17,.974,.14,paint if Y!=.84 else lamp)
 for j,(r,a) in enumerate([(.79,dark),(.67,steel),(.53,rim),(.44,dark),(.31,lamp),(.24,glass)]):
  disk(0,-1.57,1.21+j*.07,r,.105,a)
 for j in range(4):box(0,-2.58-j*.22,1.05-j*.056,.85-j*.071,.14,.12,rim if j==0 else steel,.015)
 op.object.select_all(action='SELECT');op.object.convert(target='MESH');op.object.join()
 op.object.transform_apply(location=True,rotation=True,scale=True)
 hull=b.context.object;hull.name=id
 for layer in list(hull.data.uv_layers):hull.data.uv_layers.remove(layer)
 # Reuse the engraved panel map from the original yard at half size.
 plating=src[src.index(' import numpy as np'):src.index(' op.export_scene.gltf(')]
 plating=plating.replace('N=384','N=192').replace('/3.2','/1.65').replace('0,.026','0,.065').replace('level[seam]=.33','level[seam]=.13')
 exec(textwrap.dedent(plating))
 op.export_scene.gltf(filepath=os.path.abspath('assets/'+id+'.glb'),export_format='GLB',export_yup=True)
