"""Weapons that the hulls carry when they are fitted: mounts, side guns, centre gun, rocket racks. Own designs.
Groups: a1 b1 first pair, a2 b2 second pair, m centre gun, w rockets. The mounts belong to the bare hull."""
from form import *
RED=(.23,.012,.009,0,.25,.38,0,.5)
def saddle(f,x,y,z,k=1,m=PAINT):
 """Empty side mount: bolted shoe, two open jaws, power socket with a waiting light."""
 f.box(x,y,z-.17*k,.86*k,.36*k,.12*k,m,.03*k,ALU);f.box(x+.02*k,y,z-.10*k,.40*k,.20*k,.04*k,HAZARD,.01*k)
 for d in (-.27,.29):
  for e in (-1,1):f.blade([(x+d*k,y+e*.15*k,z-.12*k),(x+d*k,y+e*.20*k,z+.0*k),(x+d*k,y+e*.13*k,z+.13*k)],.11*k,.07*k,STEEL,up=V(1,0,0),edge=ALU);f.box(x+d*k,y+e*.20*k,z-.09*k,.06*k,.06*k,.05*k,RIM,.012*k,RIM)
 f.box(x-.46*k,y,z-.04*k,.10*k,.18*k,.20*k,IRON,.02*k,ALU);f.lamp(x-.40*k,y,z+.0*k,.035*k,GLOW)
def gun(f,name,x,y,z,L,k=1,m=PAINT,out=1):
 """Long side gun: breech, cooling fins, coil sleeve, slotted muzzle. Muzzle at x+L."""
 with f.group(name):
  f.turn([(x-.40*k,.05*k),(x-.36*k,.12*k),(x+.24*k,.12*k),(x+.32*k,.085*k)],IRON,y,z,18);f.box(x-.06*k,y,z+.12*k,.50*k,.17*k,.10*k,m,.03*k,ALU);f.box(x-.08*k,y,z+.18*k,.26*k,.09*k,.03*k,CIRCUIT,.008*k,STEEL)
  for i in range(7):q=x+(.36+i*.065)*k;f.hoop(q,q+.03*k,.05*k,(.125-.006*i)*k,STEEL if i%2 else ALU,y,z,18)
  a,b=x+.80*k,x+L;f.rod(x+.3*k,b-.1*k,y,z,.05*k,ALU,.043*k,14);f.rod(a,a+(b-a)*.42,y,z,.072*k,IRON,.062*k,14)
  for i in range(4):q=a+(b-a)*(.04+.115*i);f.hoop(q,q+.045*k,.06*k,.088*k,BRASS,y,z,16)
  f.hoop(a+(b-a)*.46,a+(b-a)*.49,.045*k,.075*k,GLOW,y,z,16)
  q=b-.30*k;f.rod(q,b,y,z,.066*k,IRON,.066*k,14)
  for i in range(4):f.hoop(q+(.02+i*.075)*k,q+(.055+i*.075)*k,.05*k,.092*k,STEEL,y,z,16)
  f.rod(b-.004,b+.012*k,y,z,.040*k,GLOW);f.rod(x+.1*k,x+.1*k+L*.36,y+out*.105*k,z+.03*k,.030*k,BRASS,n=9);f.rod(x+.1*k+L*.3,x+.1*k+L*.42,y+out*.105*k,z+.03*k,.018*k,RIM,n=8)
  f.hose([(x-.36*k,y,z+.05*k),(x-.52*k,y+out*.05*k,z+.16*k),(x-.20*k,y+out*.14*k,z+.12*k)],.032*k,COAL)
 f.tip(name,b,y,z)
def cradle(f,x,z,k=1,m=PAINT):
 """Empty cradle for the centre gun: fork, trunnions, traverse drive."""
 f.box(x-.30*k,0,z-.26*k,.80*k,.62*k,.14*k,IRON,.04*k,ALU)
 for s in f.pair():
  f.blade([(x-.62*k,.36*k,z-.16*k),(x-.10*k,.40*k,z-.02*k),(x+.46*k,.36*k,z-.02*k)],[.10*k,.12*k,.08*k],[.20*k,.34*k,.16*k],m,edge=ALU);f.box(x+.02*k,.40*k,z+.04*k,.20*k,.16*k,.20*k,STEEL,.04*k,ALU);f.box(x+.02*k,.40*k,z+.15*k,.10*k,.08*k,.03*k,RIM,.01*k,RIM)
  f.rod(x-.55*k,x-.05*k,.26*k,z-.14*k,.05*k,STEEL);f.box(x+.28*k,.37*k,z+.09*k,.20*k,.10*k,.02*k,HAZARD,.006*k)
 f.box(x-.58*k,0,z-.10*k,.12*k,.30*k,.14*k,STEEL,.02*k,ALU);f.lamp(x-.52*k,0,z-.03*k,.04*k,GLOW)
def cannon(f,x,z,L,k=1,m=PAINT):
 """Heavy centre gun: capacitor drum, burning channel between four rails, claw muzzle. Muzzle at x+L."""
 with f.group('m'):
  f.turn([(x-.62*k,.08*k),(x-.58*k,.22*k),(x-.46*k,.30*k),(x+.10*k,.30*k),(x+.22*k,.22*k)],IRON,0,z,28);f.crust(x-.44*k,x+.06*k,.28*k,14,3,.07*k,5,k=k,glow=.08) if k>.7 else f.crust(x-.44*k,x+.06*k,.28*k,10,2,.06*k,5,k=.7)
  f.box(x-.20*k,0,z+.34*k,.50*k,.24*k,.10*k,m,.03*k,ALU);f.box(x-.20*k,0,z+.40*k,.28*k,.12*k,.03*k,CIRCUIT,.008*k,STEEL);f.hoop(x+.20*k,x+.28*k,.12*k,.25*k,HAZARD,0,z,26)
  a,b=x+.26*k,x+L;f.rod(a,b-.05*k,0,z,.075*k,GLOW,.060*k,18)
  for i in f.ring(4,start=pi/4):
   with f.at(0,0,z):pass
  for i in range(4):
   c,d=cos(pi/4+i*pi/2),sin(pi/4+i*pi/2);R=.155*k;f.blade([(a-.02*k,c*R,z+d*R),(a+(b-a)*.6,c*R*.92,z+d*R*.92),(b-.16*k,c*R*.8,z+d*R*.8),(b+.02*k,c*R*.62,z+d*R*.62)],[.085*k,.08*k,.075*k,.03*k],[.11*k,.10*k,.09*k,.03*k],m if d>0 else IRON,edge=ALU)
  for i in range(5):q=a+(b-a)*(.08+.165*i);f.hoop(q,q+.075*k,.085*k,(.225-.012*i)*k,BRASS if i%2==0 else STEEL,0,z,22);f.hoop(q+.085*k,q+.11*k,.085*k,(.20-.012*i)*k,COAL,0,z,22)
  f.rod(b-.08*k,b-.02*k,0,z,.05*k,CORE)
  for s in f.pair():f.hose([(x-.56*k,.12*k,z+.12*k),(x-.66*k,.30*k,z+.16*k),(x-.10*k,.38*k,z+.20*k),(x+.18*k,.22*k,z+.12*k)],.045*k,COAL);f.pipe([(x+.10*k,.26*k,z+.10*k),(a+(b-a)*.35,.20*k,z+.12*k)],.022*k,BRASS,7)
 f.tip('m',b,0,z)
def turntable(f,x,y,z,r,m=IRON):
 """Empty rocket station: slewing ring with warning band, teeth and four locks."""
 with f.at(x,y,z,ry=-pi/2):f.turn([(-.16,r*1.02),(-.02,r*1.02),(.02,r*.96)],m,n=36);f.hoop(.0,.05,r*.70,r*.88,STEEL,n=36);f.hoop(.02,.035,r*.88,r*.97,HAZARD,n=36);f.turn([(.0,r*.70),(.012,r*.66)],MESH,n=30)
 with f.at(x,y,z):
  for i in f.ring(4,axis='z',start=pi/4):f.box(r*.78,0,.07,r*.18,r*.20,.06,STEEL,.015,ALU)
  for i in f.ring(12,axis='z'):f.box(r*1.0,0,-.05,.04,r*.16,.07,STEEL,.008,ALU)
  f.lamp(0,0,.03,r*.12,GLOW)
def rocket(f,x,y,z,L,r):
 """Rocket lying in its rail, nose at x+L."""
 f.turn([(x,r*.6),(x+.02*L,r*.95),(x+.10*L,r),(x+.70*L,r)],ALU,y,z,14);f.turn([(x+.70*L,r),(x+.86*L,r*.78),(x+.97*L,r*.30),(x+L,.004)],SKIN,y,z,14);f.hoop(x+.62*L,x+.67*L,r*.9,r*1.05,COAL,y,z,14);f.hoop(x+.20*L,x+.24*L,r*.9,r*1.05,SKIN,y,z,14);f.rod(x-.03*L,x+.01*L,y,z,r*.5,COAL)
 for i in range(4):
  c,d=cos(pi/4+i*pi/2),sin(pi/4+i*pi/2);f.blade([(x+.17*L,y+c*r*1.1,z+d*r*1.1),(x+.02*L,y+c*r*1.5,z+d*r*1.5)],r*.28,r*1.0,STEEL,up=V(0,-d,c))
def rack(f,x,y,z,n,L=1.0,r=.085,rows=1,m=PAINT,lift=.10,mirror=1):
 """Open launcher: n rockets side by side on rails between two yoke arms, clamps over them, blast plate behind."""
 f.look[SKIN]=RED;w=r*2.7;W=n*w
 with f.group('w'):
  with f.at(x,y,z,ry=-lift):
   f.box(0,0,.06,L*.62,W*.9,.10,IRON,.025,ALU)
   for e in (-1,1):f.blade([(-L*.42,e*(W/2+.05),.06),(0,e*(W/2+.07),.13+.5*rows*w),(L*.34,e*(W/2+.05),.10)],.07,[.18,.26+rows*w*.5,.14],m,edge=ALU);f.box(0,e*(W/2+.12),.14,.20,.07,.16,STEEL,.02,ALU)
   for j in range(rows):
    h=.17+r+j*w*1.02
    for i in range(n):
     q=(i-(n-1)/2)*w;f.box(-.02,q,h-r*1.25,L*.94,r*.9,.045,STEEL,.01,ALU);rocket(f,-L*.52,q,h,L*(1.06-.05*((i+j)%2)),r)
    for d in (-.20,.16):f.box(L*d,0,h+r*.95,L*.075,W+.10,.05,m if d<0 else HAZARD,.014,ALU)
   H=.17+rows*w*1.02;f.box(-L*.60,0,H*.55,.07,W+.12,H*1.05,IRON,.02,ALU)
   for i in range(n):f.hoop(-L*.66,-L*.60,r*.5,r*.95,COAL,(i-(n-1)/2)*w,.17+r,14)
   f.box(-L*.40,0,H+.03,L*.16,W*.55,.05,CIRCUIT,.012,ALU);f.lamp(-L*.40,W*.42,H+.06,.035,LAMP)
  f.hose([(x-L*.5,y-.1,z+.10),(x-L*.85,y-.16,z+.06),(x-L*.80,y+.1,z-.08)],.045,COAL)
