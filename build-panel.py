"""Driftwacht port panel. Render with blender -b -P build-panel.py."""
from pathlib import Path
exec(Path('build-workshop.py').read_text().split('def eye')[0])
op.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=48
sc.cycles.use_denoising=False;sc.world=b.data.worlds.new('Shop');sc.world.color=(.067,.079,.1)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast'
sc.render.resolution_x=480;sc.render.resolution_y=1440
op.object.camera_add(location=(90,270,500));cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=540;cam.data.clip_end=900
metal=mat('Iron',(.236,.252,.283),.79)
rim=mat('Polished edge',(.66,.68,.72),.78);black=mat('Gasket',(.004,.006,.008),.08)
blue=mat('Arc',(.21,.85,1),.1,5);gold=mat('Tungsten',(1,.43,.037),.1,6)
brass=mat('Bronze',(.54,.24,.055),.73);dark=mat('Phosphate',(.045,.054,.068),.46)
def tube(coords,r,a):
 c=b.data.curves.new('Bent tube','CURVE');c.dimensions='3D';c.resolution_u=12;c.bevel_depth=r;c.bevel_resolution=5
 v=c.splines.new('BEZIER');v.bezier_points.add(len(coords)-1)
 for p,co in zip(v.bezier_points,coords):
  p.co=co;p.handle_left_type=p.handle_right_type='AUTO'
 o=b.data.objects.new('Pipe',c);b.context.collection.objects.link(o);o.data.materials.append(a)
def collar(x,y,z,r,vertical=True):
 for i,h,k,a in [(-8,3,1.08,dark),(-5,3,1.35,rim),(0,7,1.42,metal),(4,1,1.44,black),(6,3,1.36,rim),(9,2,1.04,brass)]:
  if vertical:rod((x,y+i-h/2,z),(x,y+i+h/2,z),r*k,a)
  else:rod((x+i-h/2,y,z),(x+i+h/2,y,z),r*k,a)
def bolt(x,y,z):
 disk(x,y,z,3.8,1,black);disk(x,y,z+.5,3,1.3,metal,6);box(x,y,z+1.3,4,.83,.3,black)
box(90,270,-9,189,554,14,dark,2)
box(76,270,0,133,527,10,metal,4)
box(78,265,6,123,378,9,black,4)
for x in [5,176]:
 rod((x,-8,2),(x,550,2),5,rim)
 for y in [28,129,407,518]:collar(x,y,3,5)
for y in [32,473]:
 box(91,y,8,157,63,12,dark,6)
 for j in range(24):box(22+j*5.8,y,15,2.4,52,4,metal,1)
 for i in [0,1]:
  Y=y-12+22*i
  tube([(6,Y+7,7),(26,Y,21),(102,Y,21),(137,Y-2,20),(164,Y+10,10)],6.6,rim if i else metal)
  for x in [36+i*12,114-i*16]:collar(x,Y,21,6.6,False)
for y in [66,443]:
 box(89,y,20,161,13,9,metal,3)
 box(68,y,25,76,6,3,black,1)
 box(68,y,27,56,2,2,blue,.8)
 for x in [19,154]:bolt(x,y,25)
for y in [158,359]:
 box(148,y,6,34,152,15,dark,4)
 for j in range(29):box(149,y-69+j*5,14,30,1.45,3,metal,.65)
 tube([(134,y-53,9),(153,y-48,27),(160,y-30,29),(160,y+30,29),(153,y+48,27),(134,y+53,9)],7,rim)
 for dy in [-28,28]:collar(160,y+dy,29,6.9)
 box(142,y,19,10,39,7,brass,2);box(142,y,23,5,26,3,gold,2)
box(150,259,16,36,59,16,metal,5);box(150,259,25,29,52,7,black,3)
for j in range(3):
 for x in [144,156]:box(x,243+j*16,29,5.3,12,4,blue,2)
plate([(10,540),(173,540),(159,506),(137,487),(43,487),(21,507)],30,11,metal,3)
plate([(14,537),(169,537),(156,507),(135,490),(45,490),(24,507)],36,5,dark,2)
for x in [24,157]:bolt(x,528,39)
for pos,energy,size,tint in [((-80,340,155),510000,75,(.85,.89,1)),((202,518,105),323000,54,(1,.96,.91)),((245,95,115),460000,40,(.83,.92,1))]:
 op.object.light_add(type='AREA',location=pos);o=b.context.object;o.rotation_euler=(Vector((90,pos[1],0))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 l=o.data;l.energy=energy;l.size=size;l.shape='RECTANGLE';l.size_y=370;l.color=tint
for x,y,tint in [(144,158,(1,.36,.025)),(144,359,(1,.36,.025)),(150,259,(.15,.84,1)),(62,60,(.47,.85,1))]:
 op.object.light_add(type='POINT',location=(x,y,34));l=b.context.object.data;l.color=tint;l.energy=4500;l.shadow_soft_size=6
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95;sc.render.filepath=os.path.abspath('assets/port-panel.jpg');op.render.render(write_still=True)
