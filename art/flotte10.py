"""The ten ships, from the weakest to the strongest. Every hull is an own design built from the modules in art/bau.py."""
from bau import *
here=os.path.dirname(os.path.abspath(__file__))
ROST,STAHLBLAU,OCKER,WEINROT=(.20,.055,.012),(.030,.060,.095),(.22,.115,.016),(.12,.014,.012)
def phoenix():
 """No 1. Patched up scout: glass nose, one big drive, two thin booms, nothing matches."""
 T=ROST
 # drive block and spine
 b=Block([(-1.75,0,.05,.52,.46),(-1.45,0,.05,.66,.56),(-.35,0,.05,.66,.54),(.35,0,.02,.56,.46)],octo(.32,.42),GRAU,11);b.paint(DUNKEL,(5,6,7,0)).seams(.4,1.1,.1);b.plate(-1.30,-.55,2,.08,.92,.05,WHITE).plate(-.45,.10,2,.14,.86,.04,GRAU,accent=.95).tech(-1.35,-.5,1,.15,.85).tech(-1.35,-.5,3,.15,.85).vent(-1.15,-.70,2,.25,.75,7).tech(-1.2,-.2,0,.2,.8).tech(-1.2,-.2,4,.2,.8).marks(16).lamp(.2,1,.5).lamp(.2,3,.5);b.build(tint=T)
 # neck
 n=Block([(.25,0,.02,.44,.36),(.75,0,.0,.44,.36)],octo(.3,.4),SCHWARZ,12);n.tech(.3,.7,2,.1,.9,.06).tech(.3,.7,1,.1,.9,.06).tech(.3,.7,3,.1,.9,.06);n.build()
 # cockpit
 c=Block([(.68,0,.02,.56,.46),(1.35,0,.0,.60,.48),(2.05,0,-.10,.46,.32),(2.55,0,-.20,.26,.13)],trap(.60,.72,-.2),WHITE,13);c.paint(GRAU,(4,5,3,2+3)).seams(.35,.9,.06);c.glass(1.42,2.02,1,.06,.94).glass(1.42,2.00,0,.18,.92).glass(1.42,2.00,2,.08,.82).glass(2.08,2.42,1,.10,.90,.03).plate(.78,1.28,1,.12,.88,.035,WHITE,accent=.95).vent(.80,1.22,0,.45,.8,5).vent(.80,1.22,2,.2,.55,5).marks(10,(0,2,1)).lamp(2.46,1,.25,.05,.04,LICHT,2.4).lamp(2.46,1,.75,.05,.04,LICHT,2.4);c.build(tint=T)
 # booms with their struts
 for x in (-.95,-.05):Block([(x-.17,0,.02,1.62,.07),(x+.17,0,.02,1.62,.07)],QUADER,DUNKEL,14,60).tech(x-.1,x+.1,2,.05,.95,.03,.6).build()
 tube([(-.95,.55,.15),(-.5,1.1,.16),(-.05,1.55,.13)],.035,KUPFER,10,(1,-1))
 for e,sd in ((1,15),(-1,16)):
  p=Block([(-1.55,1.62*e,.02,.17,.15),(-1.35,1.62*e,.02,.25,.22),(.55,1.62*e,.02,.24,.21),(1.15,1.62*e,-.04,.13,.10)],octo(.34,.42),GRAU if e>0 else WHITE,sd);p.paint(DUNKEL,(5,6,7)).seams(.3,.9,.12);p.plate(-1.2,-.55,2,.1,.9,.03,WHITE if e>0 else GRAU).plate(.0,.46,2,.1,.9,.03,accent=.95 if e>0 else 0).tech(-1.1,-.3,0 if e>0 else 4,.15,.85,.05).marks(8,(1,2,3)).lamp(1.10,2,.5,.04,.05,LICHT,2.);p.build(tint=T);sockel(.28,1.62*e,.235,.62,sides=(1,))
 drive(-1.95,1.62,.02,.17,.40,(1,-1))
 # tank on one side, box and mast on the other
 tank(-.72,.42,1.02,.10,.17,WHITE,(1,),2);q=Block([(-.62,-1.02,.10,.20,.16),(.10,-1.02,.10,.20,.16)],QUADER,(.20,.115,.018,.2,.5,1.),17);q.seams(.2,.5,.2).vent(-.5,-.2,2,.2,.8,4);q.build();mast(-.55,-.30,.55,.85);mast(-.70,-.22,.55,.55)
 fin(-1.72,-.95,.42,.45,.78,.55,.18,.035,GRAU,(1,-1),T,.30)
 drive(-2.85,0,.05,.60,1.15);[tube([(-1.75,y,z),(-2.05,y*1.1,z*1.1+.0),(-2.3,y*.9,z*.9)],.030,BLANK if k%2 else KUPFER,8) for k,(y,z) in enumerate(((.42,.38),(-.42,.38),(.50,-.10),(-.50,-.10)))]
 sockel(.0,0,.63,.70,sides=(1,))
def phoenix_waffen():
 paar(1,.28,1.62,.39,1.55,.62,ROST);hauptgeschuetz(1.35,0,-.62,1.95,.62,ROST);werfer(-.05,0,.68,.62,ROST,sides=(1,),cols=4,rows=2)
def yamato():
 """No 2. Light interceptor: flat arrow body, raised canopy, two square drives, clipped wings bent down."""
 T=STAHLBLAU
 b=Block([(-2.0,0,.0,.70,.30),(-1.2,0,.02,.92,.38),(.4,0,.0,.86,.36),(1.7,0,-.04,.52,.26),(2.9,0,-.14,.20,.10)],octo(.45,.35),GRAU,101);b.paint(DUNKEL,(5,6,7)).seams(.45,1.3,.08);b.plate(.7,1.5,2,.12,.88,.04,WHITE,accent=.95).plate(-1.9,-1.25,2,.08,.92,.05,WHITE).tech(-1.15,-.55,2,.12,.88,.10).plate(.55,1.45,1,.1,.9,.03,WHITE).plate(.55,1.45,3,.1,.9,.03,WHITE).vent(-.30,.25,1,.2,.8,8).vent(-.30,.25,3,.2,.8,8).marks(20,(1,2,3)).lamp(2.75,2,.5,.06,.05,LICHT,2.4).tech(-1.1,.3,0,.2,.8,.06).tech(-1.1,.3,4,.2,.8,.06);b.build(tint=T)
 # canopy and dorsal intake
 c=Block([(-.45,0,.50,.30,.20),(.25,0,.50,.34,.26),(.85,0,.42,.29,.20),(1.55,0,.24,.13,.05)],trap(.55,.95,-.55),WHITE,102);c.seams(.3,.8,.05).glass(.28,.84,1,.08,.92).glass(.30,.84,0,.12,.90).glass(.30,.84,2,.10,.88).glass(.92,1.42,1,.12,.88,.03).plate(-.35,.16,1,.15,.85,.03,accent=.95);c.build(tint=T)
 q=Block([(-1.95,0,.46,.34,.12),(-1.0,0,.52,.40,.22),(-.60,0,.50,.38,.22)],octo(.3,.4),GRAU,103);q.seams(.3,.8,.05).vent(-1.55,-1.05,2,.2,.8,7).marks(6);q.build(tint=T);Block([(-.62,0,.50,.30,.15),(-.58,0,.50,.30,.15)],octo(.3,.4),SCHWARZ,104).build()
 # drives in square housings
 for e,sd in ((1,105),(-1,106)):
  n=Block([(-2.35,1.32*e,.02,.36,.34),(-2.05,1.32*e,.02,.46,.44),(-.1,1.32*e,.02,.46,.43),(.75,1.32*e,-.02,.40,.34)],octo(.28,.30),GRAU,sd);n.paint(DUNKEL,(5,6,7)).seams(.4,1.1,.10);n.plate(-1.95,-1.05,2,.08,.92,.045,WHITE).plate(-.90,-.25,2,.08,.92,.045,WHITE,accent=.95).tech(-.18,.10,2,.05,.95,.09).plate(.18,.66,2,.1,.9,.03).tech(-1.7,-.4,0 if e>0 else 4,.15,.85,.07).vent(.15,.62,1 if e>0 else 3,.2,.8,6).marks(14,(1,2,3)).lamp(.6,1 if e>0 else 3,.5);n.build(tint=T);Block([(.74,1.32*e,-.02,.31,.25),(.79,1.32*e,-.02,.31,.25)],octo(.28,.30),SCHWARZ,107).build();sockel(-.55,1.32*e,.47,.70,sides=(1,))
 drive(-3.05,1.32,.02,.42,.85,(1,-1));drive(-2.55,0,.05,.26,.65)
 fluegel([(-2.5,1.6,2.55,.8),(-1.9,1.6,3.05),(-1.2,1.6,3.05),(.1,1.6,1.95,.8)],-.02,.075,WHITE,(1,-1),T,108,[(-1.9,-1.35,.72,1.)],tech=[(-1.75,-.9,2,.18,.40,.05)])
 for e in (1,-1):p=Block([(-2.6,3.08*e,-.06,.05,.20),(-2.2,3.08*e,-.06,.09,.36),(-1.1,3.08*e,-.06,.09,.32),(-.3,3.08*e,-.10,.04,.10)],octo(.3,.3),GRAU,109);p.seams(.3,.9,.05).color((0,1,2,3,4),-2.3,-1.9);p.lamp(-.45,2,.5,.05,.05,AMPEL if e>0 else (.1,1.,.3),2.);p.build(tint=T)
 fin(-2.35,-1.35,1.32,.42,1.0,.65,.16,.045,GRAU,(1,-1),T,.28);tube([(-1.9,.86,.32),(-1.2,.95,.40),(-.4,.92,.36)],.035,KUPFER,10,(1,-1));mast(-1.7,.12,.55,.55)
def yamato_waffen():
 paar(1,-.55,1.32,.64,2.15,.74,STAHLBLAU);hauptgeschuetz(1.1,0,-.52,2.6,.72,STAHLBLAU);werfer(-1.55,0,.70,.66,STAHLBLAU,sides=(1,),cols=4,rows=2)
def defcom():
 """No 3. Siege bomber: thick glacis bow, slit bridge, broad shoulders on struts, four drives, coolers on top."""
 T=OCKER
 b=Block([(-2.5,0,.05,1.05,.52),(-2.1,0,.05,1.25,.62),(-.2,0,.05,1.25,.62),(.6,0,.0,1.05,.52)],octo(.30,.35),GRAU,201);b.paint(DUNKEL,(5,6,7,0,4)).seams(.45,1.3,.10);b.plate(-2.0,-1.15,2,.05,.30,.05,WHITE).plate(-2.0,-1.15,2,.70,.95,.05,WHITE).tech(-2.0,-1.1,2,.34,.66,.14).plate(-.95,-.15,2,.05,.95,.05,WHITE,accent=.0).tech(-1.9,-.3,1,.12,.88,.09).tech(-1.9,-.3,3,.12,.88,.09).tech(-1.8,-.3,0,.15,.85,.08).tech(-1.8,-.3,4,.15,.85,.08).marks(24,(1,2,3));b.build(tint=T)
 # glacis bow
 g=Block([(.45,0,.02,1.25,.60),(1.35,0,-.02,1.32,.58),(2.25,0,-.16,.98,.34),(2.6,0,-.24,.72,.17)],octo(.34,.45,.52),WHITE,202);g.paint(GRAU,(5,6,7)).seams(.5,1.3,.06);g.plate(.55,1.25,2,.08,.92,.05,WHITE,accent=.95).plate(1.42,2.15,2,.06,.46,.05,GRAU).plate(1.42,2.15,2,.54,.94,.05,GRAU).plate(.55,1.28,1,.1,.9,.04,WHITE).plate(.55,1.28,3,.1,.9,.04,WHITE).plate(1.45,2.1,1,.12,.88,.04,GRAU,accent=.95).plate(1.45,2.1,3,.12,.88,.04,GRAU,accent=.95).tech(.6,1.9,0,.2,.8,.07).tech(.6,1.9,4,.2,.8,.07).marks(18,(1,2,3))
 for f in (.12,.88):g.lamp(2.45,2,f,.06,.06,LICHT,2.4)
 g.build(tint=T)
 # bridge
 c=Block([(-.55,0,.78,.44,.18),(.15,0,.80,.56,.26),(.62,0,.76,.54,.22),(.86,0,.68,.46,.10)],trap(.70,.95,-.3),GRAU,203);c.seams(.3,.8,.05).glass(.64,.80,1,.05,.95,.02).glass(.22,.60,0,.40,.88,.03).glass(.22,.60,2,.12,.60,.03).plate(-.40,.10,1,.1,.9,.04,WHITE,accent=.95).marks(8,(1,));c.build(tint=T);mast(-.45,.30,.95,.65,(1,-1))
 # shoulders
 for x in (-1.75,-.55):Block([(x-.22,0,.05,2.1,.12),(x+.22,0,.05,2.1,.12)],QUADER,DUNKEL,204,60).tech(x-.14,x+.14,2,.04,.96,.05,.7).build()
 for e,sd in ((1,205),(-1,206)):
  n=Block([(-2.45,2.25*e,.04,.42,.44),(-2.1,2.25*e,.04,.58,.58),(.35,2.25*e,.04,.58,.56),(1.05,2.25*e,-.04,.42,.36),(1.35,2.25*e,-.10,.26,.20)],octo(.32,.32),GRAU,sd);n.paint(DUNKEL,(5,6,7)).seams(.45,1.2,.10);n.plate(-2.0,-1.0,2,.08,.92,.05,WHITE).plate(-.85,-.15,2,.08,.92,.05,WHITE,accent=.95).tech(-.08,.14,2,.05,.95,.10).plate(.2,.9,2,.12,.88,.04,GRAU).tech(-1.8,-.1,0 if e>0 else 4,.12,.88,.08).vent(.35,.9,1 if e>0 else 3,.2,.8,6).marks(18,(1,2,3)).lamp(1.22,2,.5,.06,.06,LICHT,2.2);n.build(tint=T);sockel(.45,2.25*e,.60,.86,sides=(1,));sockel(-1.55,2.25*e,.66,.86,sides=(1,))
 cooler(-2.0,-1.15,1.02,.74,.22,.17,9,KUPFER,(1,-1));tank(-1.55,-.35,1.52,.30,.19,WHITE,(1,-1),2)
 drive(-3.2,2.25,.04,.50,.95,(1,-1));drive(-3.25,.56,.08,.50,.95,(1,-1));fin(-2.35,-1.45,2.62,.45,.85,.55,.22,.05,GRAU,(1,-1),T,.30)
 for y in (.98,1.10):tube([(-1.0,y,.60),(-.2,y,.68),(.5,y,.58)],.035,KUPFER if y<1 else BLANK,10,(1,-1))
def defcom_waffen():
 paar(1,.45,2.25,.80,2.2,.92,OCKER);paar(2,-1.55,2.25,.86,2.2,.92,OCKER);hauptgeschuetz(1.5,0,-.66,2.7,.86,OCKER);werfer(-1.55,0,.68,.80,OCKER,sides=(1,),cols=5,rows=2)
def schiff(span,hull,arms):return dict(span=span,hull=hull,arms=arms)
FLOTTE=dict(phoenix=schiff(7.3,phoenix,phoenix_waffen),yamato=schiff(8.6,yamato,yamato_waffen),defcom=schiff(9.6,defcom,defcom_waffen))
def druck(id,cell=512,n=64):
 """All 64 views in one go: hull sheet, weapon parts trimmed into a second sheet, plan, card picture, points."""
 import json,time
 from PIL import Image
 from mathutils import Euler
 root=here+'/../';b=werft.b;t0=time.time();rig=scene(int(os.getenv('SAMPLES',10)));werft.POINTS.clear();spec=FLOTTE[id];spec['hull']();spec['arms']();S=werft.S;S.view_settings.exposure=.42;cam=S.camera;w=spec['span'];turn(rig,0);groups={}
 for o in S.objects:
  if o.type=='MESH':groups.setdefault(o.get('part',''),[]).append(o)
 body={}
 for k,q in groups.items():
  b.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in q];b.context.view_layer.objects.active=q[0]
  if len(q)>1:b.ops.object.join()
  body[k]=b.context.view_layer.objects.active
 for o in [o for o in S.objects if o.type=='LIGHT']:
  d=o.location.length;L=b.data.lights.new(o.name,'SUN');L.energy=o.data.energy/(pi*d*d);L.angle=o.data.size/d;L.color=o.data.color;o2=b.data.objects.new(o.name,L);o2.rotation_euler=o.rotation_euler;S.collection.objects.link(o2);b.data.objects.remove(o)
 M=Euler(cam.rotation_euler).to_matrix();right,up,back=M.col[0],M.col[1],M.col[2];copies={k:[] for k in body}
 for k,o in body.items():
  for i in range(n):
   q=o if i==0 else b.data.objects.new('v',o.data)
   if i:S.collection.objects.link(q)
   q.rotation_euler=(0,0,-i*2*pi/n);q.location=right*((i%8-3.5)*w)+up*((3.5-i//8)*w)-back*(140*((i*7)%64));copies[k].append(q)
 cam.data.ortho_scale=w*8;cam.data.clip_end=20000;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
 def shot(part):
  for k,q in copies.items():
   for o in q:o.hide_render=k not in ('',part);o.is_holdout=bool(part) and k==''
  S.render.resolution_x,S.render.resolution_y=cell*8,cell*2;o=Image.new('RGBA',(cell*8,cell*8))
  for h in range(4): # strips keep the memory low
   cam.data.shift_y=.375-.25*h;f='/tmp/%s-%s.png'%(id,part or 'rumpf');S.render.filepath=f;b.ops.render.render(write_still=True);o.paste(Image.open(f).convert('RGBA'),(0,h*cell*2))
  cam.data.shift_y=0;print(id,part or 'rumpf','fertig',round(time.time()-t0),'s',flush=True);return o
 shot('').save(root+'assets/ships/%s.webp'%id,quality=88,alpha_quality=85,method=5);cuts=[]
 for k in sorted(q for q in body if q):
  im=shot(k);a=np.array(im)[...,3]
  for i in range(n):
   x0,y0=i%8*cell,i//8*cell;m=a[y0:y0+cell,x0:x0+cell]>6;ys,xs=np.flatnonzero(m.any(1)),np.flatnonzero(m.any(0));l,t,r,u=(xs[0],ys[0],xs[-1]+1,ys[-1]+1) if len(xs) else (0,0,1,1)
   if len(xs) and (l<1 or t<1 or r>cell-1 or u>cell-1):print('RAND',id,k,i,flush=True)
   cuts.append((k,i,int(l),int(t),int(r-l),int(u-t),im.crop((x0+l,y0+t,x0+r,y0+u))))
 W,x,y,high,plan,pos=2048,0,0,0,{},{}
 for q in sorted(cuts,key=lambda q:-q[5]):
  if x+q[4]>W:x,y,high=0,y+high+2,0
  pos[q[0],q[1]]=(x,y);x+=q[4]+2;high=max(high,q[5])
 o=Image.new('RGBA',(W,y+high))
 for k,i,l,t,ww,h,im in cuts:X,Y=pos[k,i];o.paste(im,(X,Y));plan.setdefault(k,[]).extend([X,Y,ww,h,l,t])
 o.save(root+'assets/ships/%s-waffen.webp'%id,quality=86,alpha_quality=80,method=5);f=root+'waffenplan.js';text=open(f).read();head,rest=text.split('export const plan=');plans=json.loads(rest.rstrip().rstrip(';'));plans[id]=dict(cell=cell,parts=plan);open(f,'w').write(head+'export const plan='+json.dumps(plans,separators=(',',':'))+';\n')
 for k,q in copies.items():
  for o in q:o.hide_render=o!=body[k];o.is_holdout=False
 for o in body.values():o.location=(0,0,0);o.rotation_euler=(0,0,-.39*2*pi)
 cam.data.ortho_scale=w*.98;shoot(384,'/tmp/b.png');Image.open('/tmp/b.png').convert('RGBA').save(root+'assets/module/%s.webp'%id,quality=90,method=6);json.dump(dict(span=w,**werft.POINTS),open('/tmp/%s.json'%id,'w'));print(id,json.dumps(werft.POINTS),round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
 import flotte10
 if sys.argv[1]=='druck':[flotte10.druck(q) for q in sys.argv[2:]];sys.exit()
 from PIL import Image
 out,size,ims,last=sys.argv[1],int(sys.argv[2]),[],None
 for q in sys.argv[3:]:
  id,v,parts=(q.split('@')+['x'])[:3]
  if id!=last:rig=scene(40);spec=flotte10.FLOTTE[id];spec['hull']();spec['arms']();last=id;print(id,sum(len(o.data.polygons) for o in werft.S.objects if o.type=='MESH'),werft.POINTS,flush=True)
  werft.S.view_settings.exposure=.42;werft.S.camera.data.ortho_scale=spec['span'];turn(rig,float(v));show(None if parts=='alle' else parts.split('+'));shoot(size,'/tmp/f.png');ims.append(Image.open('/tmp/f.png').convert('RGBA'))
 c=int(os.getenv('COLS',2));o=Image.new('RGBA',(size*c,size*((len(ims)+c-1)//c)),(17,24,33,255))
 for i,im in enumerate(ims):o.alpha_composite(im,(i%c*size,i//c*size))
 o.convert('RGB').save(out)
