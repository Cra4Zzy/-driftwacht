"""Render inventory sprites using the flight meshes and one studio rig.
Run with blender -b -P build-catalog.py from this directory.
"""
from pathlib import Path
import random,sys
exec(Path('build-orbital.py').read_text().split('for k,id in enumerate')[0])
ships=['kestrel','lastkahn','nadel','vanguard','spectre','leviathan','manta','ragnar']
parts=['laser'+str(i) for i in range(6)]+['shield'+str(i) for i in range(3)]+['drive','ammo','rockets']+['bot'+str(i) for i in range(3)]+['repair'+str(i) for i in range(4)]
def disk(x,y,z,r,h,a,facets=24):
 op.mesh.primitive_cylinder_add(vertices=facets,radius=r,depth=h,location=(x,y,z));finish(a,.025)
def render(id):
 sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False;sc.render.film_transparent=True
 sc.world=b.data.worlds.new('Studio');sc.world.color=(.055,.067,.095)
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast'
 sc.render.resolution_x=720 if id in ships else 520;sc.render.resolution_y=sc.render.resolution_x*2//3
 op.object.camera_add();cam=b.context.object;look((8,9,10) if id in ships else (10,7,6))
 sc.camera=cam;cam.data.type='ORTHO'
 b.context.view_layer.update()
 verts=[cam.matrix_world.inverted() @ (o.matrix_world @ v.co) for o in sc.objects if o.type=='MESH' for v in o.data.vertices]
 low,high=[Vector([op(v[i] for v in verts) for i in range(3)]) for op in (min,max)]
 centre=(high+low)*.5;size=high-low
 cam.location+=cam.rotation_euler.to_matrix() @ Vector((centre.x,centre.y,0))
 cam.data.ortho_scale=max(size.x,size.y*1.50)*1.035
 for pos,col,energy,dim in [((5,-4,9),(1,.89,.73),1250,4),((-8,-2,5),(.48,.74,1),1580,4),((1,9,3),(.57,.72,1),440,5),((6,2,-4),(.38,.57,.81),260,5)]:
  op.object.light_add(type='AREA');look(pos);l=b.context.object.data;l.energy=energy;l.size=dim;l.shape='RECTANGLE';l.size_y=1.5;l.color=col
 sc.render.image_settings.color_depth='8';sc.render.filepath=os.path.abspath('assets/'+id+'.png');op.render.render(write_still=True)
for id in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ships+parts):
 op.wm.read_factory_settings(use_empty=True)
 if id in ships:
  op.import_scene.gltf(filepath=os.path.abspath('assets/'+id+'.glb'))
  render(id);continue
 n=int(id[-1]) if id[-1].isdigit() else 0
 dark=mat('Gunmetal',(.022,.031,.047),.57);steel=mat('Steel',(.185,.222,.263),.72)
 silver=mat('Polished edge',(.66,.69,.66),.75);ceramic=mat('Ceramic',(.54,.56,.52),.31)
 brass=mat('Brass',(.88,.34,.044),.57);black=mat('Rubber',(.003,.005,.009),.08)
 tint=[(.01,.63,1),(.1,.96,.46),(.57,.13,1),(1,.15,.025),(.04,.75,.66),(.45,.05,.97),(.8,.38,.07)][n]
 lamp=mat('Lamp',tint,.1,3)
 if id.startswith('laser') or id=='drive':
  drive=id=='drive'
  pipe(0,-1.23,0,.81,3.54,dark)
  for j in range(11):
   pipe(0,-2.91+j*.29,0,.96 if j in [1,2,8,9] else .87,.135,[steel,silver,brass,dark][j%4])
  for s in [-1,1]:
   box(s*.77,-1.28,0,.32,2.1,1.08,steel,.14)
   box(s*.94,-1.3,0,.08,1.74,.65,dark)
   for j in range(5):box(s*.996,-1.97+j*.32,0,.04,.16,.39,lamp if j==4 else steel,.015)
   box(s*.51,-1.26,.68,.44,2.15,.42,ceramic,.10)
   box(s*.51,-1.83,.90,.41,.38,.04,brass)
  for j in range(8):box(0,-2.2+j*.25,.9,.51,.125,.22,steel,.02)
  pipe(0,.15,0,.94,.33,silver);pipe(0,.36,0,.79,.18,black)
  barrels=1 if drive else [1,1,2,3,2,4][n]
  for j in range(barrels):
   x,z=[(0,0),(.39,0),(.43,.14),(.42,.42)][barrels-1]
   if barrels==2:x*=(-1)**j
   elif barrels==3:x,z=.47*m.sin(j*2.094),.47*m.cos(j*2.094)
   elif barrels==4:x*=(-1)**j;z*=(-1)**(j//2)
   r=.76 if drive else [.42,.33,.23,.21,.32,.245][n]
   end=2 if drive else [3.25,4,3.42,3.14,3.72,3.28][n]
   pipe(x,(end+.28)*.5,z,r,end-.28,steel)
   for pos,a,k,w in [(.6,dark,1.26,.4),(.83,brass,1.3,.09),(1,silver,1.22,.16),(end-.56,dark,1.14,.6),(end-.4,lamp,1.17,.07),(end-.18,silver,1.22,.22),(end,dark,1.14,.16),(end+.095,black,.91,.05),(end+.13,lamp,.62,.03)]:pipe(x,pos,z,r*k,w,a)
   if drive:
    for i in range(12):box(.92*m.sin(i*m.pi/6),1,.92*m.cos(i*m.pi/6),.21,1.52,.23,steel)
  if n in [1,4,5]:
   for s in [-1,1]:box(s*.85,1.32,.42,.18,2.31,.28,ceramic,.07)
 elif id.startswith('shield'):
  for j in range(9):disk(0,0,(j-4)*.26,1.6 if j%2 else 1.73,.24,[steel,dark,lamp,dark][j%4],12)
  for j in range(8):
   a=m.pi*j/4
   box(m.cos(a)*1.65,m.sin(a)*1.65,0,.49,.59,2.46,ceramic if j%2 else steel,.13)
   b.context.object.rotation_euler.z=a
  for i in range(5):disk(0,0,1.19+i*.078,1.41-.245*i,.13,[dark,silver,lamp,black,lamp][i])
 elif id=='rockets':
  for x in [-.94,0,.94]:
   pipe(x,-.62,0,.41,3.9,ceramic);pipe(x,-1.59,0,.435,.3,brass);pipe(x,-2.52,0,.48,.42,dark)
   for s in [-1,1]:box(x,-2.06,s*.52,.085,1.32,.51,steel)
   op.mesh.primitive_cone_add(radius1=.42,depth=1.6,location=(x,2.14,0),rotation=(-m.pi/2,0,0));finish(mat('Flare',(.78,.06,.02)),.02)
 elif id.startswith('repair'):
  paint=mat('Enamel',[(.95,.28,.018),(.036,.58,.9),(.055,.77,.33),(.92,.56,.05)][n],.25)
  lens=mat('Weld arc',(.06,1,.62),.1,4)
  box(0,0,.1,2.52,2.41,1.58,steel,.35)
  box(0,-.1,.78,2.23,1.93,.77,paint,.22)
  for angle in [0,m.pi/2]:
   box(0,-.09,1.2,1.28,.39,.09,ceramic,.03);b.context.object.rotation_euler.z=angle
  for j in range(5):pipe(0,1.1+j*.112,.12,[.74,.64,.56,.41,.29][j],.15,[dark,silver,black,steel,lens][j])
  for s in [-1,1]:
   box(s*1.22,-.13,.14,.67,2.78,1.24,dark,.19)
   for j in range(n+1):box(s*1.2,-.92+j*.36,.8,.39,.17,.12,lens)
   for j in range(5):pipe(s*1.87,-1.26+j*.32,0,.54,.32,[silver,steel,dark,paint,ceramic][j])
   for j in range(3):pipe(s*1.87,.32+j*.29,0,.38-j*.08,.32,[dark,silver,paint][j])
   pipe(s*1.87,1.44,.0,.13,.61,steel);pipe(s*1.87,1.8,.0,.11,.14,lens)
   if n>0:
    box(s*1.82,-.51,.53,.81,1.54,.34,paint,.11)
    for j in range(4):box(s*1.82,-1+j*.29,.73,.56,.15,.08,steel)
   if n>=2:
    plate([(s*x,y) for x,y in [(2.1,-.82),(2.87,-1.75),(2.69,.2),(2.17,1.06)]],.12,.41,ceramic)
   if n==3:
    pipe(s*2.52,-.62,.35,.29,2.07,paint)
    pipe(s*2.52,.59,.35,.15,.57,silver)
    pipe(s*2.52,.91,.35,.11,.13,lens)
 elif id=='ammo':
  box(0,0,0,2.1,4.4,2.26,dark,.24)
  for i in range(6):box(1.06,-1.25+i*.5,0,.04,.3,1.3,lamp,.015)
  for s in [-1,1]:
   box(0,s*1.9,0,2.3,.64,2.39,steel,.18)
   box(0,s*1.8,1.22,1.8,.22,.07,brass)
  box(0,0,1.12,1.76,2.91,.22,ceramic)
 elif id.startswith('bot'):
  paint=mat('Armour',[(.98,.25,.014),(.055,.54,.27),(.17,.18,.79)][n],.31)
  box(0,-.17,0,2.1,2.43,1.26,dark,.31)
  for j in range(7):pipe(0,.84+j*.12,.02,[.89,.91,.85,.77,.62,.49,.33][j],.15,[steel,dark,silver,steel,black,paint,lamp][j])
  for j in range(5):disk(0,-.25,.68+j*.08,.76-.116*j,.14,[steel,paint,dark,silver,lamp][j],12)
  for s in [-1,1]:
   box(s*1.55,-.26,0,1.66,.86,.61,steel,.14)
   for j in range(3):box(s*(1.16+j*.22),-.23,.38,.115,.86,.12,silver)
   pts=[(.13,-1.68),(.84,-1.8),(1.17,-1),(.98,.96),(.69,1.16),(.57,-.72)]
   plate([(x*s,y) for x,y in pts],.7,.32,ceramic)
   for j in range(4):box(s*.82,-.81+j*.27,.9,.29,.12,.08,dark)
   pipe(s*2.03,-.21,0,.54,2.31,steel)
   for j in range(7):pipe(s*2.03,-1.43+j*.28,0,.62,.19,[lamp,dark,silver,paint,steel,dark,silver][j])
   if n==0:
    for i in range(8):pipe(s*2.03,.82+i*.19,0,.51-.061*i,.175,silver if i%2 else steel)
    box(s*2.03,-.44,.63,.74,1.7,.4,paint,.105)
    for j in range(3):box(s*2.03,-.92+j*.28,.84,.59,.12,.07,black)
   if n==1:
    for side in [-1,1]:
     pts=[(1.81,.68),(2.57,.37),(2.37,1.78),(1.27,2.82),(1.91,1.48)]
     plate([(s*x,y) for x,y in pts],side*.32,.23,silver)
     plate([(s*x,y) for x,y in [(2.12,.69),(2.51,.49),(2.32,1.68),(1.56,2.48)]],side*.47,.11,paint)
    pipe(s*2.03,.96,0,.21,.26,lamp)
   if n==2:
    for j in range(4):pipe(s*2.03,.71+j*.116,0,.59-.11*j,.126,[paint,dark,silver,lamp][j])
    for j in range(3):
     pts=[(2.03,.43-j*.46),(3.16-j*.21,-.35-j*.46),(3.55-j*.21,-1.44-j*.46),(2.24,-.45-j*.46)]
     plate([(s*x,y) for x,y in pts],.58,.21,paint if j!=1 else silver)
 else:raise ValueError('Use build-minerals.py for ores')
 render(id)
