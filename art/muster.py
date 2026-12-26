"""First five goods in the cast look. Own designs. python3 art/muster.py blatt out.png size id ..."""
import ware
from guss import *
AMBER,TUERK,BLAU,ROT=(1.,.24,.012),(.02,.60,.80),(.03,.24,1.),(1.,.030,.012)
def profilring(x0,x1,R,h,n,mat,o=(0,0,0),ax=(1,0,0)):
 """Cooling fins turned from one piece."""
 P=[(x0,R)];s=(x1-x0)/n
 for i in range(n):a=x0+s*i;P+=[(a+s*.15,R),(a+s*.22,R+h),(a+s*.62,R+h),(a+s*.70,R)]
 dreh(P+[(x1,R)],mat,o,ax,s*.10)
def motor(farbe,ringe=1,kasten=True,pumpe=True):
 """One engine: smooth cowling, fan, thin burning slots, folding nozzle, hoses."""
 X=(1,0,0);L=licht(farbe,2.2)
 # core and cowling
 dreh([(-.98,.05),(-.98,.40),(-.55,.52),(.60,.50),(.64,.30),(.64,.02)],'dunkel');dreh([(1.00,.47),(1.07,.50),(1.08,.56),(1.00,.645),(.66,.690),(.46,.690),(.44,.60),(.44,.47)],'stahl',r=.035,zu=False);dreh([(.66,.47),(1.0,.47),(1.0,.455),(.66,.455)],'matt',r=.004,zu=False)
 dreh([(.42,.5),(.42,.665),(.40,.685),(-.02,.700),(-.05,.68),(-.05,.5)],'schwarz',r=.02,zu=False);dreh([(-.05,.605),(-.13,.605)],L,zu=False);dreh([(-.13,.5),(-.13,.68),(-.16,.700),(-.50,.665),(-.52,.64),(-.52,.5)],'schwarz',r=.02,zu=False)
 for x in (.36,.06):dreh([(x-.012,.60),(x-.012,.705),(x+.012,.705),(x+.012,.60)],'stahl',r=.008)
 # fan: hollow curved blades around a polished hub
 for k in range(22):
  a=k*2*pi/22;P=lambda r,x,t:(x,cos(a+t)*r,sin(a+t)*r);V=[];m=9
  for q in np.linspace(0,1,m):r=.13+.325*q;w=.30-.20*q;V+=[P(r,.80,-w*.5),P(r,.83,-w*.1),P(r,.90,w*.5),P(r,.885,w*.5),P(r,.815,-.1*w),P(r,.787,-w*.5)]
  netz(V,[(j*6+i,j*6+(i+1)%6,(j+1)*6+(i+1)%6,(j+1)*6+i) for j in range(m-1) for i in range(6)]+[tuple(range(6)),tuple(range(6*m-6,6*m))],'stahl' if k%2 else 'schwarz')
 dreh([(.74,.02),(.74,.15),(.90,.145),(1.00,.10),(1.05,.02)],'chrom',r=.05);dreh([(.93,.139),(.945,.139)],'lack',zu=False)
 # curved plates on the cowling, vents, screws
 for a0,a1,x0,x1 in ((.25,1.25,.08,.34),(1.9,2.9,.08,.34),(-1.35,-.35,.08,.34),(-2.9,-1.9,.08,.34)):
  schale([(x0,.700),(x1,.692)],a0,a1,.030,'matt',rund=.014)
  for t in (a0+.10,a1-.10):[schraube((x,cos(t)*.728,-sin(t)*.728) if 0 else np.array([x,*(lambda v:v)([0,0])])+rahmen(X)[1]*cos(t)*.725+rahmen(X)[2]*sin(t)*.725,rahmen(X)[1]*cos(t)+rahmen(X)[2]*sin(t),.014) for x in (x0+.05,x1-.05)]
  for j in range(5):t=a0+.26+j*(a1-a0-.52)/4;d,a,c=rahmen(X);u=a*cos(t)+c*sin(t);klotz(np.array([(x0+x1)/2,0,0])+u*.716,.15,.040,.022,'dunkel',.010,(X,np.cross(u,X),u),1.,3)
 schale([(-.47,.668),(-.20,.698)],.6,2.55,.034,'stahl',rund=.016);schale([(-.47,.668),(-.20,.698)],-2.4,-.7,.034,'stahl',rund=.016)
 if ringe>1:[(dreh([(x-.035,.60),(x-.035,.712),(x+.035,.712),(x+.035,.60)],'stahl',r=.010,zu=False),dreh([(x-.018,.7135),(x+.018,.7135)],L,r=0,zu=False)) for x in ((-.185,) if ringe==2 else (-.185,.40))]
 if kasten:
  klotz((.18,0,.66),.46,.34,.20,'schwarz',.07);klotz((.18,0,.84),.34,.22,.05,'stahl',.022);dreh([(0,.02),(0,.085),(.06,.085),(.075,.06),(.075,.01)],'chrom',(.26,0,.885),(0,0,1),.012);dreh([(.0,.045),(.03,.045)],L,(.09,0,.875),(0,0,1),r=.006);dreh([(-.02,.075),(.03,.075),(.03,.05),(-.02,.05)],'stahl',(.09,0,.875),(0,0,1),.008,zu=False)
 # nozzle
 dreh([(-.52,.46),(-.52,.60),(-.60,.60),(-.62,.56),(-.70,.54),(-.70,.44)],'stahl',r=.014)
 for k in range(16):a=k*2*pi/16;schale([(-1.16,.375),(-.90,.475),(-.68,.525)],a+.018,a+2*pi/16-.018,.026,'schwarz' if k%2 else 'matt',rund=.009)
 dreh([(-.70,.46),(-1.14,.355)],'dunkel',zu=False);dreh([(-.80,.02),(-.80,.40)],licht(farbe,1.3),r=0);dreh([(-.80,.18),(-.92,.17),(-1.02,.02)],'chrom',r=.03)
 # hoses and side pump
 for s in (1,-1):
  leitung([(.56,s*.50,.49),(.40,s*.62,.56),(.05,s*.66,.56),(-.28,s*.56,.50)],.030);leitung([(.40,s*.72,.10),(.18,s*.84,.06),(-.12,s*.84,.0),(-.34,s*.70,-.02)],.036,'gummi','kupfer');leitung([(.42,s*.69,-.16),(.20,s*.79,-.22),(-.10,s*.79,-.24),(-.32,s*.65,-.24)],.022,'kupfer','stahl')
 if pumpe:dreh([(-.34,.03),(-.34,.13),(-.28,.16),(.20,.16),(.26,.13),(.26,.03)],'stahl',(0,.0,-.80));[dreh([(x-.03,.14),(x-.03,.182),(x+.03,.182),(x+.03,.14)],'schwarz',(0,0,-.80),r=.012) for x in (-.18,.10)]
def an(o,s,f,dreh_=0.):
 """Builds f() and moves everything it made to o, scaled by s, rolled around x."""
 from mathutils import Matrix
 S=werft.S;old=set(S.objects);f();M=Matrix.Translation((o[0],-o[1],o[2]))@Matrix.Rotation(dreh_,4,'X')@Matrix.Scale(s,4);[q.data.transform(M) for q in S.objects if q not in old and q.type=='MESH']
def antrieb(i):
 """Family of drives: more thrust, more engines."""
 X=(1,0,0);c=AMBER if i<5 else BLAU;L=licht(c,2.2);M=lambda **k:(lambda:motor(c,**k))
 if i==0:motor(c)
 if i==1: # single engine with two boosters
  motor(c,2)
  for s in (1,-1):
   o=(-.06,s*.98,-.10);dreh([(-.52,.04),(-.52,.13),(-.46,.19),(.30,.19),(.42,.15),(.52,.05),(.54,.01)],'schwarz',o,r=.03,n=72);dreh([(-.50,.12),(-.62,.10),(-.72,.135),(-.72,.115),(-.62,.08)],'stahl',o,r=.012,n=64,zu=False);dreh([(-.60,.01),(-.60,.09)],L,o,r=0,n=48);dreh([(.06,.194),(.11,.194)],L,o,r=0,n=72,zu=False);[dreh([(x-.025,.17),(x-.025,.212),(x+.025,.212),(x+.025,.17)],'stahl',o,r=.010,n=72) for x in (-.36,.0,.20)];[klotz((x,s*.80,-.13),.12,.26,.10,'matt',.03) for x in (-.24,.16)];schale([(-.32,.192),(-.06,.192)],.4,1.6,.020,'matt',o,rund=.008);leitung([(.34,s*.90,.06),(.22,s*.86,.26),(.0,s*.74,.34),(-.2,s*.58,.42)],.024,'kupfer','stahl')
 if i in(2,3): # twins
  y=.70 if i==2 else .78
  for s in (1,-1):an((0,s*y,0),.86,M(ringe=1 if i==2 else 2,kasten=False,pumpe=False))
  klotz((.06,0,-.16),1.05,.44,.34,'schwarz',.09,seg=7);klotz((.06,0,.16),.80,.36,.12,'matt',.045);klotz((.06,0,.265),.52,.22,.05,'stahl',.022);klotz((.06,0,.305),.34,.045,.022,L,.006,None,1.,2);[schraube((.06+x,s*.13,.27),(0,0,1),.020) for x in (-.33,.33) for s in (1,-1)]
  for x in (.40,-.22):zug([(x,-y*.72,.52),(x,-y*.3,.40),(x,y*.3,.40),(x,y*.72,.52)],.045 if i==2 else .055,'schwarz',20,form=(1.5,.8))
  for s in (1,-1):leitung([(.30,s*.12,.30),(.34,s*.26,.50),(.24,s*.42,.66),(.10,s*.60,.61)],.032,'gummi','kupfer')
  if i==3:
   dreh([(-.46,.02),(-.46,.11),(-.38,.155),(.44,.155),(.52,.11),(.52,.02)],'schwarz',(.0,0,.50),r=.03,n=72);dreh([(-.10,.159),(.16,.159)],L,(0,0,.50),r=0,n=72,zu=False);[dreh([(x-.02,.14),(x-.02,.176),(x+.02,.176),(x+.02,.14)],'stahl',(0,0,.50),r=.008,n=72) for x in (-.24,-.12,-.03,.09,.18,.30)]
 if i>=4: # three around, or four around a burning core
  P=[(-.66,-.40),(.66,-.40),(0,.72)] if i==4 else [(-.66,-.60),(.66,-.60),(-.66,.66),(.66,.66)];s=.78 if i==4 else .75;m=np.array([0,-.02 if i==4 else .03])
  for k,(y,z) in enumerate(P):an((0,y,z),s,M(ringe=2 if i==4 else 3,kasten=False,pumpe=False))
  C=(0,0,m[1]+(.0));R=.20 if i==4 else .27
  dreh([(-.66,.02),(-.66,R*.7),(-.56,R),(.56,R),(.70,R*.72),(.70,.02)],'stahl',C,r=.04,n=80);dreh([(-.34,R*1.02),(.36,R*1.02)],licht(c,1.3),C,r=0,n=80,zu=False);[dreh([(x-.035,R*.9),(x-.035,R*1.16),(x+.035,R*1.16),(x+.035,R*.9)],'schwarz',C,r=.014,n=80) for x in (-.36,-.19,-.02,.15,.36)];dreh([(.69,.02),(.69,R*.42),(.78,R*.36),(.82,.02)],'chrom',C,r=.02,n=48);dreh([(-.66,.01),(-.66,R*.55)],licht(c,2.),(C[0]-.012,0,C[2]),r=0,n=48)
  for y,z in P:
   d=np.array([y,z])-m;d=d/np.linalg.norm(d);e=np.array([y,z])-d*.68*s
   for x in (.42,-.24):zug([(x,m[0]+d[0]*R*.9,m[1]+d[1]*R*.9),(x,e[0],e[1])],[.095,.075],'schwarz',22,form=(1.3,.9));schraube((x,*(m+d*(R+.05))),(1,0,0),.03) if 0 else None
  n=len(P);Q=[P[0],P[1],P[2]] if i==4 else [P[0],P[1],P[3],P[2]]
  for k in range(n): # shells tie neighbours together
   a_,b_=np.array(Q[k]),np.array(Q[(k+1)%n]);o=(a_+b_)/2;u=U(o-m);o=o+u*.17
   A=((1,0,0),(0,*U(b_-a_)),(0,*u));klotz((.10,*o),.60,.42,.13,'matt',.050,A,.86);klotz((.10,*(o+u*.128)),.38,.050,.020,L,.005,A,1.,2);[klotz((x,*(o+u*.115)),.055,.26,.04,'stahl',.014,A,1.,3) for x in (-.13,.33)]
def schild(i):
 """Shield cell: a turned foot, glass bell with a captive field, three sweeping arms."""
 Z=(0,0,1);c=licht(TUERK,2.4)
 dreh([(-.62,.10),(-.62,.72),(-.56,.80),(-.44,.84),(-.36,.84),(-.34,.80),(-.34,.10)],'schwarz',ax=Z,r=.035);dreh([(-.34,.775),(-.29,.775)],c,ax=Z,zu=False);dreh([(-.29,.10),(-.29,.83),(-.26,.86),(-.10,.80),(-.04,.66),(-.02,.56),(-.02,.10)],'schwarz',ax=Z,r=.045)
 for k in range(36):a=k*2*pi/36;u=np.array([cos(a),sin(a),0]);klotz(u*.835+(0,0,-.54),.05,.030,.15,'stahl' if k%3 else 'schwarz',.010,(u,np.cross(Z,u),Z),1.,3)
 dreh([(-.02,.40),(-.02,.555),(.05,.555),(.07,.53),(.07,.40)],'stahl',ax=Z,r=.014);kranz_schrauben((0,0,.045),Z,.505,12,.014)
 for k in range(6):
  a=k*pi/3+.5+pi/6;schale([(-.245,.845),(-.115,.795),(-.070,.715)],a-.30,a+.30,.022,'matt',ax=Z,rund=.010,r=.02)
  for j in range(4):q=a-.17+j*.113;d,x_,y_=rahmen(Z);u=x_*cos(q)+y_*sin(q);n=U(u*.42+np.array([0,0,1.]));klotz(u*.795+(0,0,-.105),.075,.030,.020,'dunkel',.008,(np.cross(np.cross(Z,u),n),np.cross(Z,u),n),1.,3)
 # glass bell and what burns in it
 t=np.linspace(0,pi/2,14);dreh([(.03,.46)]+[(.16+sin(q)*.40,max(.004,cos(q)*.46)) for q in t],'glas',ax=Z,r=0,zu=False)
 dreh([(-.02,.02),(-.02,.30),(.06,.28),(.10,.14),(.10,.02)],'matt',ax=Z,r=.02);t=np.linspace(-pi/2,pi/2,20);dreh([(.27+sin(q)*.155,max(.003,cos(q)*.155)) for q in t],licht(TUERK,1.6),ax=Z,r=0);wendel((0,0,.09),Z,.235,.36,4.2,.016,'kupfer');dreh([(.44,.02),(.44,.10),(.50,.08),(.50,.02)],'chrom',ax=Z,r=.015)
 # arms
 for k in range(3):
  a=k*2*pi/3+.5;u=np.array([cos(a),sin(a),0]);v=np.cross(Z,u);P=[u*.80+(0,0,-.30),u*.97+(0,0,-.04),u*.86+(0,0,.34),u*.50+(0,0,.66),u*.16+(0,0,.735)];zug(P,[.115,.120,.100,.080,.055],'schwarz',28,form=(1.,.72));zug([p*1.0+U(p-np.array([0,0,.12]))*.066 for p in P[1:4]],[.030,.032,.024],'stahl',16)
  dreh([(-.13,.03),(-.13,.10),(-.10,.125),(.10,.125),(.13,.10),(.13,.03)],'stahl',u*.86+(0,0,-.20),v,.02);dreh([(-.145,.02),(-.145,.055),(.145,.055),(.145,.02)],'chrom',u*.86+(0,0,-.20),v,.012)
  q=u*.70+(0,0,.505);d=U(np.array([0,0,.30])-q);dreh([(-.02,.05),(.10,.045),(.13,.02),(.13,.004)],'chrom',q,d,.012);dreh([(.125,.018),(.15,.006)],c,q,d,r=0)
  w=np.array([cos(a+.62),sin(a+.62),0]);leitung([w*.62+(0,0,-.03),w*.78+(0,0,.04),w*.95+(0,0,-.12),w*.86+(0,0,-.40)],.028,'gummi','kupfer' if k%2 else 'stahl')
 dreh([(.68,.02),(.68,.14),(.72,.17),(.80,.16),(.85,.09),(.86,.02)],'schwarz',ax=Z,r=.03);dreh([(.735,.176),(.765,.176)],c,ax=Z,zu=False);dreh([(.85,.03),(.90,.03),(.92,.01)],'chrom',ax=Z,r=.01)
# Ammunition: colour of the shot, amount of cells
SORTE=(((1.,.030,.012),3),((.03,.24,1.),4),((.02,.75,.08),5),((.34,.78,1.),4))
def patrone(o,ax,r,H,c,ring=False):
 """Laser cartridge: turned steel case, copper seat, glass tip with a burning core."""
 k=r/.15;dreh([(0,.02),(0,r*.96),(.035*k,r*1.06),(.075*k,r*1.06),(.09*k,r*.86),(.125*k,r*.86),(.14*k,r),(H*.52,r),(H*.60,r*.90),(H*.62,r*.90),(H*.62,.02)],'schwarz',o,ax,.012*k,64);dreh([(H*.30,r*.9),(H*.30,r*1.035),(H*.36,r*1.035),(H*.36,r*.9)],'stahl',o,ax,.006,64);dreh([(H*.415,r*1.006),(H*.435,r*1.006)],licht(c,1.5),o,ax,r=0,n=64,zu=False)
 dreh([(H*.60,r*.6),(H*.60,r*.98),(H*.665,r*.98),(H*.675,r*.86),(H*.675,r*.6)],'kupfer',o,ax,.010*k,64)
 if ring: # drains shields: open rings instead of a pointed tip
  dreh([(H*.66,.02),(H*.66,r*.34),(H*.97,r*.26),(H*1.0,.02)],'stahl',o,ax,.02,40);[dreh([(H*q-.020,r*w*.70),(H*q-.020,r*w),(H*q+.020,r*w),(H*q+.020,r*w*.70),(H*q-.020,r*w*.70)],licht(c,.62),o,ax,.012,64,zu=False) for q,w in ((.725,.92),(.81,.80),(.89,.64))]
 else:
  t=np.linspace(0,1,14);dreh([(H*(.665+.335*q),max(.004,r*.84*(1-q**2.2)**.75)) for q in t],'glas',o,ax,0,56,zu=False);dreh([(H*(.67+.24*q),max(.004,r*.50*(1-q**2.)**.7)) for q in t],licht(c,1.25),o,ax,0,40);wendel(np.array(o,float)+U(ax)*H*.675,ax,r*.60,H*.13,2.2,r*.05,'kupfer',8)
def clip(i):
 """Idea A: heavy charger clip, two rows of laser cartridges standing in a cast block."""
 Z=(0,0,1);c,n=SORTE[i];s=.335;W=n*s+.16;D=.86
 klotz((0,0,-.62),W+.10,D+.06,.16,'matt',.05);klotz((0,0,-.50),W,D,.40,'schwarz',.085,seg=8);klotz((0,0,-.135),W-.06,D-.06,.075,'stahl',.030)
 for y in (.185,-.185):
  for k in range(n):x=(k-(n-1)/2)*s+(.0 if y>0 else 0);dreh([(-.07,.10),(-.07,.188),(-.035,.188),(-.035,.160)],'matt',(x,y,0),Z,.008,64,zu=False);patrone((x,y,-.36),Z,.142,1.02,c,i==3)
 for q in (1,-1): # long sides: ribbed cast plate, burning slot, screws
  A=((1,0,0),(0,0,1),(0,q,0));klotz((0,q*(D/2-.004),-.30),W-.20,.24,.040,'matt',.020,A);klotz((0,q*(D/2+.028),-.245),W-.34,.050,.012,'dunkel',.006,A,1.,3);klotz((0,q*(D/2+.030),-.245),W-.38,.022,.014,licht(c,1.5),.0,A,1.,1)
  m=int((W-.36)/.085);[klotz(((k-(m-1)/2)*.085,q*(D/2+.024),-.355),.036,.075,.022,'stahl',.010,A,1.,3) for k in range(m)];[schraube((x,q*(D/2+.03),z),(0,q,0),.016) for x in (W/2-.145,-W/2+.145) for z in (-.235,-.365)]
  for x in (W/2-.02,-W/2+.02):zug([(x,q*(D/2-.10),-.60),(x+np.sign(x)*.035,q*(D/2+.0),-.40),(x,q*(D/2-.08),-.12)],[.060,.075,.055],'stahl',22,form=(1.,1.3))
 for e in (1,-1): # ends: latch and grip
  A=((0,1,0),(0,0,1),(e,0,0));klotz((e*(W/2-.004),0,-.30),.46,.26,.050,'stahl',.026,A);dreh([(-.17,.02),(-.17,.048),(.17,.048),(.17,.02)],'chrom',(e*(W/2+.075),0,-.225),(0,1,0),.012);klotz((e*(W/2+.040),0,-.36),.24,.090,.030,'lack',.014,A)
  leitung([(e*(W/2-.10),.40,-.12),(e*(W/2+.06),.36,.0),(e*(W/2+.09),.18,-.10),(e*(W/2+.05),.12,-.20)],.018,'kupfer','stahl')
def trommel(i):
 """Idea B: drum magazine. Cells lie around the hub like in a revolver, seen through glass."""
 X=(1,0,0);Z=np.array([0,0,1.]);c,n=SORTE[i];n=n+3;R=.80;d,a_,q_=rahmen(X)
 dreh([(-.30,.10),(-.30,R*.90),(-.24,R),(.24,R),(.30,R*.90),(.30,.10)],'schwarz',r=.05,n=144);[dreh([(x-.035,R*.95),(x-.035,R*1.035),(x+.035,R*1.035),(x+.035,R*.95)],'stahl',r=.014,n=144) for x in (-.17,.17)];dreh([(-.035,R*1.003),(.035,R*1.003)],licht(c,1.4),r=0,n=144,zu=False)
 for k in range(12):t=k*pi/6+.13;schale([(-.115,R*1.0),(.115,R*1.0)],t,t+pi/6-.26,.040,'matt',rund=.014);u=a_*cos(t+pi/12-.13+.0)+q_*sin(t+pi/12-.13);schraube(u*(R+.036),u,.018)
 for e in (1,-1):
  o=(e*.29,0,0);A=(e,0,0);dreh([(0,R*.80),(.0,R*.90),(.035,R*.88),(.045,R*.82),(.045,R*.80)],'stahl',o,A,.012,144,zu=False);dreh([(.0,.02),(.0,.27),(.06,.27),(.09,.235),(.09,.16),(.12,.15),(.13,.11),(.13,.02)],'stahl',o,A,.016,96);dreh([(.12,.02),(.12,.075),(.155,.065),(.165,.02)],'chrom',o,A,.014,64);dreh([(.066,.250),(.080,.242)],licht(c,1.3),o,A,0,96,zu=False)
  for k in range(n): # cell under glass in a turned seat
   t=k*2*pi/n;u=a_*cos(t)+q_*sin(t);p=np.array(o)+u*R*.585;w=min(.165,R*.585*sin(pi/n)*.86);dreh([(-.01,w*.80),(-.01,w*1.06),(.035,w*1.06),(.050,w*.96),(.050,w*.80)],'matt',p,A,.010,64,zu=False);dreh([(-.02,.01),(-.02,w*.85),(.004,w*.85)],'dunkel',p,A,0,48);v=np.linspace(0,pi/2,8);dreh([(.030+sin(q)*w*.42,max(.003,cos(q)*w*.84)) for q in v],'glas',p,A,0,56,zu=False)
   if i==3:[dreh([(.012,w*g*.72),(.012,w*g),(.030,w*g),(.030,w*g*.72),(.012,w*g*.72)],licht(c,1.),p,A,.004,48,zu=False) for g in (.74,.40)]
   else:dreh([(.010+sin(q)*w*.30,max(.003,cos(q)*w*.52)) for q in v],licht(c,1.15),p,A,0,40);wendel(p+np.array(A)*.006,A,w*.66,.045,2.2,.009,'kupfer',8)
   t2=t+pi/n;u2=a_*cos(t2)+q_*sin(t2);schraube(np.array(o)+u2*R*.70+np.array(A)*.004,A,.018);klotz(np.array(o)+u2*R*.50,.15,.035,.022,'dunkel',.010,(u2,np.cross(A,u2),A),1.,3)
 # feed neck with the next cartridge, foot, grip
 klotz((0,0,R*.93),.46,.42,.20,'schwarz',.055);klotz((0,0,R*.93+.185),.50,.46,.055,'stahl',.022);patrone((0,0,R*.93+.14),Z,.105,.46,c,i==3);[klotz((x,0,R*.93+.22),.05,.30,.12,'matt',.020) for x in (.17,-.17)]
 for s in (1,-1):klotz((0,s*.44,-R*.98),.66,.20,.20,'matt',.055);klotz((0,s*.44,-R*.98-.03),.72,.24,.06,'gummi',.024);leitung([(.18,s*.23,R*.98),(.24,s*.44,R*.98),(.22,s*.70,R*.66),(.20,s*.80,R*.30)],.028,'gummi','kupfer')
def zelle(i):
 """Idea C: one massive power cell in a cradle, thick glass band, coil and heavy caps."""
 X=(1,0,0);c,n=SORTE[i];d,a_,q_=rahmen(X)
 for e in (1,-1):
  A=(e,0,0);dreh([(.36,.10),(.36,.50),(.40,.56),(.50,.60),(.80,.60),(.90,.54),(.95,.42),(.95,.10)],'schwarz',ax=A,r=.045,n=128);dreh([(.33,.30),(.33,.545),(.42,.565),(.42,.30)],'stahl',ax=A,r=.018,n=128);dreh([(.94,.02),(.94,.33),(1.0,.31),(1.03,.22),(1.03,.02)],'stahl',ax=A,r=.02,n=96);dreh([(1.02,.02),(1.02,.13),(1.10,.12),(1.13,.07),(1.13,.02)],'kupfer',ax=A,r=.018,n=64);dreh([(.965,.348),(.985,.338)],licht(c,1.4),ax=A,r=0,zu=False)
  for k in range(8):t=k*pi/4+.10;schale([(.52,.603),(.78,.603)],t,t+pi/4-.20,.030,'matt',rund=.012);u=a_*cos(t+pi/8-.10)+q_*sin(t+pi/8-.10);klotz(np.array(A)*.65+u*.625,.17,.045,.018,'dunkel',.010,(X,np.cross(u,X),u),1.,3)
  kranz_schrauben(np.array(A)*.945,A,.42,8,.018);dreh([(.455,.585),(.475,.592)],'lack',ax=A,r=0,zu=False)
 dreh([(-.35,.475),(.35,.475)],'glas',r=0,n=128,zu=False);dreh([(-.38,.12),(.38,.12)],licht(c,1.15),r=0);wendel((-.34,0,0),X,.25,.68,n+1.5,.030,'kupfer',14)
 if i==3:[dreh([(x-.03,.30),(x-.03,.40),(x+.03,.40),(x+.03,.30),(x-.03,.30)],licht(c,1.),r=.012,zu=False) for x in (-.2,0,.2)]
 [zug([(-.40,cos(t)*.525,sin(t)*.525),(0,cos(t)*.535,sin(t)*.535),(.40,cos(t)*.525,sin(t)*.525)],[.040,.030,.040],'stahl',18) for t in np.arange(6)*pi/3+.26]
 for x in (-.62,.62):
  zug([(x,cos(t)*.68,sin(t)*.68) for t in np.linspace(pi+.18,2*pi-.18,9)],[.012,.075,.075,.075,.075,.075,.012],'matt',22,form=(1.35,.62));klotz((x,0,-.84),.30,.86,.16,'schwarz',.05);[schraube((x,s*.33,-.70),(0,0,1),.024) for s in (1,-1)]
 klotz((0,0,-.90),1.72,.62,.10,'matt',.040)
 for s in (1,-1):leitung([(.70,s*.36,.50),(.40,s*.56,.44),(-.30,s*.58,.42),(-.66,s*.36,.50)],.034,'gummi','kupfer');leitung([(.88,s*.42,-.28),(.60,s*.70,-.42),(-.40,s*.70,-.44),(-.86,s*.42,-.30)],.022,'kupfer','stahl')
 zug([(-.62,0,.60),(-.50,0,.80),(.50,0,.80),(.62,0,.60)],.045,'gummi',20);[dreh([(-.05,.05),(-.05,.075),(.05,.075),(.05,.05)],'stahl',(x,0,.665),(np.sign(-x)*.5,0,.85),.012) for x in (-.585,.585)]
def glut(o,ax,x0,x1,R,c,ring=False,n=5,hell=1.,cu=True):
 """What burns behind the glass: a bright column with a glowing coil around it, or floating rings."""
 L=x1-x0;o=np.array(o,float);A=U(ax)
 dreh([(x0,R*.30),(x1,R*.30)],licht(c,1.3*hell),o,A,0,48)
 if ring:m=max(2,int(L/(R*.42)));[dreh([(x-R*.07,R*.56),(x-R*.07,R*.80),(x+R*.07,R*.80),(x+R*.07,R*.56),(x-R*.07,R*.56)],licht(c,.75*hell),o,A,R*.03,72,zu=False) for x in x0+L*(np.arange(m)+.5)/m]
 else:wendel(o+A*(x0+.01),A,R*.64,L-.02,n,R*.060,licht(c,1.0*hell),10);cu and wendel(o+A*(x0+.01),A,R*.80,L-.02,n*.5,R*.028,'kupfer',8)
 for x in (x0,x1):s=1 if x==x0 else -1;dreh([(x,.02),(x,R*.92),(x+s*R*.05,R*.90),(x+s*R*.09,R*.46),(x+s*R*.09,.02)],'chrom',o,A,R*.03,72)
def fass(i):
 """C1: upright drum. One, two or three burning windows show how strong the charge is."""
 Z=(0,0,1);c,_=SORTE[i];w=(1,2,3,2)[i];R=.60;d,a_,q_=rahmen(Z);H=(.52,.30,.215,.30)[i];g=.12;z=-.36
 dreh([(-.86,.10),(-.86,R*1.02),(-.80,R*1.10),(-.72,R*1.10),(-.70,R*1.02),(-.70,.10)],'gummi',ax=Z,r=.03);dreh([(-.70,.1),(-.70,R*1.05),(-.42,R*1.05),(-.36,R*.98),(-.36,.1)],'schwarz',ax=Z,r=.04)
 for k in range(28):a=k*2*pi/28;u=a_*cos(a)+q_*sin(a);klotz(u*(R*1.05)+(0,0,-.555),.055,.040,.0+.20 if 0 else .20,'stahl' if k%7==0 else 'schwarz',.014,(np.array(Z),np.cross(Z,u),u) if 0 else (u,np.cross(Z,u),np.array(Z)),1.,3) if 0 else klotz(u*(R*1.045)+(0,0,-.66),.050,.036,.20,'schwarz' if k%7 else 'stahl',.012,(u,np.cross(Z,u),Z),1.,3)
 for j in range(w):
  z0=z+j*(H+g);z1=z0+H;dreh([(z0-.01,R*.86),(z1+.01,R*.86)],'glas',ax=Z,r=0,n=128,zu=False);glut((0,0,0),Z,z0,z1,R*.86,c,i==3,H/.10,1.1,False)
  dreh([(z1,.1),(z1,R*.96),(z1+.025,R*1.03),(z1+g-.025,R*1.03),(z1+g,R*.96),(z1+g,.1)],'schwarz' if j<w-1 else 'stahl',ax=Z,r=.022);dreh([(z0-.012,R*.985),(z0+.012,R*.985),(z0+.012,R*.88)],'stahl',ax=Z,r=.006,zu=False)
 top=z+w*(H+g)
 for k in range(8): # cage: curved steel ribs over the windows
  a=k*pi/4+.2;u=a_*cos(a)+q_*sin(a);zug([u*R*1.05+(0,0,-.40),u*R*1.06+(0,0,(top-.4)/2),u*R*1.03+(0,0,top-.03)],[.046,.036,.046],'schwarz',20,form=(1.25,.75));schraube(u*R*1.10+(0,0,-.30),u,.018);schraube(u*R*1.075+(0,0,top-.07),u,.016)
 dreh([(top,.1),(top,R*1.05),(top+.06,R*1.05),(top+.16,R*.92),(top+.24,R*.62),(top+.26,R*.40),(top+.26,.1)],'schwarz',ax=Z,r=.05);dreh([(top+.075,R*1.035),(top+.095,R*1.01)],licht(c,1.5),ax=Z,r=0,zu=False)
 for k in range(6):a=k*pi/3+.5;schale([(top+.095,R*1.0),(top+.165,R*.90),(top+.225,R*.68)],a,a+pi/3-.28,.024,'matt',ax=Z,rund=.010,r=.02)
 dreh([(top+.25,.02),(top+.25,.235),(top+.31,.235),(top+.33,.20),(top+.33,.15),(top+.40,.145),(top+.43,.10),(top+.43,.02)],'stahl',ax=Z,r=.018,n=72);dreh([(top+.42,.02),(top+.42,.07),(top+.47,.065),(top+.49,.03),(top+.49,.01)],'kupfer',ax=Z,r=.014,n=48)
 for k,(a,m) in enumerate(((.75,'kupfer'),(2.4,'stahl'),(4.1,'kupfer'))): # short hoses, tight to the cap
  u=a_*cos(a)+q_*sin(a);leitung([u*.17+(0,0,top+.31),u*.36+(0,0,top+.40),u*.60+(0,0,top+.26),u*.665+(0,0,top+.02)],.034,'gummi',m)
 for a in (2.0,2.0+pi): # terminal with light bar
  u=a_*cos(a)+q_*sin(a);A=(np.cross(Z,u),np.array(Z,float),u);klotz(u*R*1.04+(0,0,-.54),.40,.24,.085,'matt',.030,A);klotz(u*(R*1.04+.080)+(0,0,-.50),.27,.045,.016,licht(c,1.4),.004,A,1.,2);[klotz(u*(R*1.04+.080)+a_*0+np.cross(Z,u)*x+(0,0,-.585),.06,.05,.018,'lack' if x==0 else 'stahl',.010,A,1.,3) for x in (-.10,0,.10)]
def liegend(o,ax,R,L,c,ring,w=.42):
 """Slim lying cell for the bundle."""
 A=U(ax);o=np.array(o,float);g=L*w/2;dreh([(-g-.01,R*.84),(g+.01,R*.84)],'glas',o,A,0,96,zu=False);glut(o,A,-g,g,R*.84,c,ring,5)
 d,a_,q_=rahmen(A)
 for e in (1,-1):
  B=A*e;dreh([(g,R*.5),(g,R*.93),(g+.035,R),(L*.47,R),(L*.50,R*.90),(L*.50,.02)],'schwarz',o,B,R*.09,96);dreh([(g-.012,R*.90),(g-.012,R*.985),(g+.030,R*1.01),(g+.030,R*.90)],'kupfer',o,B,R*.03,96,zu=False);dreh([(L*.5-.01,.02),(L*.5-.01,R*.66),(L*.5+.035,R*.60),(L*.5+.05,R*.34),(L*.5+.05,.02)],'stahl',o,B,R*.05,72);dreh([(L*.5+.008,R*.735),(L*.5+.008,R*.80)],licht(c,1.4),o,B,0,72,zu=False);dreh([(L*.5+.04,.02),(L*.5+.04,R*.22),(L*.5+.10,R*.20),(L*.5+.12,R*.10),(L*.5+.12,.01)],'kupfer',o,B,R*.04,48)
  [dreh([(x-.016,R*.95),(x-.016,R*1.045),(x+.016,R*1.045),(x+.016,R*.95)],'stahl',o,B,.008,96) for x in (g+.10,L*.5-.09)];kranz_schrauben(o+B*(L*.5-.004),B,R*.865,6,.013)
 [zug([o-A*g*1.05+(a_*cos(t)+q_*sin(t))*R*.95,o+(a_*cos(t)+q_*sin(t))*R*.95,o+A*g*1.05+(a_*cos(t)+q_*sin(t))*R*.95],R*.055,'stahl',14) for t in np.arange(6)*pi/3+.3]
def buendel(i):
 """C2: cells strapped into a bundle. The number of cells is the strength."""
 X=(1,0,0);c,_=SORTE[i];R=.36;s=R*1.06;h=s*3**.5;P=[[(-s,0),(s,0)],[(-s,0),(s,0),(0,h)],[(-2*s,0),(0,0),(2*s,0),(-s,h),(s,h)],[(-s,0),(s,0),(0,h)]][i];z0=-h/2 if len(P)>2 else 0
 for y,z in P:liegend((0,y,z+z0),X,R,1.80,c,i==3)
 Y=max(abs(p[0]) for p in P)
 # straps: a steel band around the outer outline
 Q=np.array(P)+(0,z0);T=np.linspace(0,2*pi,73)[:-1];K=[]
 for a in T:n=np.array([cos(a),sin(a)]);j=np.argmax(Q@n);K.append(Q[j]+n*(R+.030))
 for x in (-.60,.60):
  zug([(x,p[0],p[1]) for p in K]+[(x,K[0][0],K[0][1])],.034,'matt',18,form=(.75,2.0) if 0 else (.8,1.9),step=.015);q=K[int(np.argmax([p[1] for p in K]))];klotz((x,0 if len(P)!=2 else 0,max(p[1] for p in K)-.02),.17,.20,.075,'stahl',.024);schraube((x,0,max(p[1] for p in K)+.05),(0,0,1),.026)
  for e in (1,-1):klotz((x,e*(Y+.02),z0-R-.13),.24,.34,.16,'schwarz',.045)
 klotz((0,0,z0-R-.17),1.56,(Y+R)*1.75,.09,'schwarz',.036)
 for e in (1,-1):klotz((0,e*(Y+R)*.875,z0-R-.155),1.0,.03,.05,licht(c,1.2),.004,None,1.,2)
 zt=max(p[1] for p in K);zug([(-.46,0,zt+.02),(-.36,0,zt+.17),(.36,0,zt+.17),(.46,0,zt+.02)],.042,'gummi',20)
def kern(i):
 """C3: short, fat charge on a heavy stand, tilted. Claws hold a large window, everything burns behind it."""
 c,_=SORTE[i];A=U((1,0,.42));o=np.array([0,0,.08]);R=.62;d,a_,q_=rahmen(A);g=.36
 dreh([(-g-.02,R*.90),(-.22,R*.98),(.22,R*.98),(g+.02,R*.90)],'glas',o,A,.2,128,zu=False);glut(o,A,-g,g,R*.90,c,i==3,(3,4,6,4)[i])
 for e in (1,-1):
  B=A*e;dreh([(g,.1),(g,R*.98),(g+.03,R*1.06),(g+.20,R*1.06),(g+.32,R*.92),(g+.36,R*.70),(g+.36,.1)],'schwarz',o,B,.05,128);dreh([(g-.02,R*.93),(g-.02,R*1.02),(g+.04,R*1.07),(g+.04,R*.93)],'kupfer',o,B,.014,128,zu=False);dreh([(g+.345,.02),(g+.345,R*.60),(g+.40,R*.56),(g+.42,R*.34),(g+.47,R*.30),(g+.47,.02)],'stahl',o,B,.024,96);dreh([(g+.362,R*.645),(g+.362,R*.69)],licht(c,1.5),o,B,0,96,zu=False);dreh([(g+.46,.02),(g+.46,.10),(g+.53,.09),(g+.55,.04),(g+.55,.01)],'kupfer',o,B,.018,48);kranz_schrauben(o+B*(g+.352),B,R*.80,10,.017)
  for k in range(10):t=k*pi/5;u=a_*cos(t)+q_*sin(t);klotz(o+B*(g+.125)+u*R*1.055,.13,.085,.026,'matt',.012,(B,np.cross(u,B),u),1.,3)
 for k in range(5): # claws across the window
  t=k*2*pi/5+pi/2;u=a_*cos(t)+q_*sin(t);zug([o-A*(g+.10)+u*R*1.05,o-A*.18+u*R*1.13,o+A*.18+u*R*1.13,o+A*(g+.10)+u*R*1.05],[.070,.050,.050,.070],'schwarz',22,form=(1.35,.8));schraube(o+A*(g+.07)+u*R*1.11,u,.022);schraube(o-A*(g+.07)+u*R*1.11,u,.022)
 klotz((0,0,-1.02),1.30,.98,.14,'schwarz',.055);klotz((0,0,-.90),1.10,.80,.06,'stahl',.024)
 for x,zz in ((-.44,-.50),(.44,-.12)):
  for s in (1,-1):zug([(x*1.05,s*.42,-.90),(x,s*.52,zz-.10),(x*.98,s*.50,zz+.16)],[.095,.080,.055],'matt',24,form=(1.5,.8))
  m=o+A*(x*1.0);zug([m+(a_*cos(t)+q_*sin(t))*R*1.13 for t in np.linspace(0,2*pi,41)],.030,'stahl',14,form=(1.7,.7),step=.02) if 0 else None
 for s in (1,-1):klotz((0,s*.485,-.955),.74,.05,.028,licht(c,1.3),.004,((1,0,0),(0,0,1),(0,s,0)),1.,2);leitung([(.52,s*.30,-.86),(.70,s*.34,-.62),(.80,s*.28,-.10),(.72,s*.24,.10)],.036,'gummi','kupfer')
def rakete(i):
 """Short range rocket: dark body, polished rings, burnt orange band, swept fins."""
 L=licht(AMBER,2.)
 dreh([(-.96,.06),(-.96,.165),(-.90,.185),(.42,.185),(.46,.17),(.46,.05)],'schwarz',r=.02);t=np.linspace(0,1,24);dreh([(.46+.66*k,max(.004,.182*(1-k**2.1)**.80)) for k in t],'stahl',r=0);dreh([(1.10,.02),(1.17,.012),(1.22,.003)],'chrom',r=.004)
 for x in (.45,-.10,-.62):dreh([(x-.022,.15),(x-.022,.198),(x+.022,.198),(x+.022,.15)],'chrom' if x>.4 else 'stahl',r=.010)
 dreh([(.16,.1885),(.34,.1885)],'lack',r=0,zu=False);dreh([(.115,.1875),(.130,.1875)],L,zu=False)
 d,a,q=rahmen((1,0,0));[schale([(-.54,.185),(-.18,.185)],k*pi/2+.16,k*pi/2+pi/2-.16,.012,'matt',rund=.006) for k in range(4)]
 dreh([(-.94,.10),(-1.00,.09),(-1.06,.115),(-1.16,.150),(-1.16,.132),(-1.05,.09)],'kupfer',r=.012,zu=False);dreh([(-1.05,.01),(-1.05,.09)],L,r=0);profilring(-.90,-.68,.180,.018,5,'stahl')
 for k in range(4):
  t=k*pi/2+pi/4;u=np.array([0,cos(t),sin(t)]);v=np.array([0,-sin(t),cos(t)]);P=[(-.62,.17),(-.88,.17),(-1.14,.47),(-1.02,.485),(-.90,.44)];w=.017;netz([np.array([x,0,0])+u*r+v*w*s*(1. if r<.3 else .55) for s in (1,-1) for x,r in P],[tuple(range(5)),tuple(range(5,10))[::-1]]+[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)],'schwarz',.010,3)
  P=[(.02,.17),(-.10,.17),(-.16,.31),(-.10,.315)];netz([np.array([x,0,0])+u*r+v*.011*s*(1. if r<.25 else .5) for s in (1,-1) for x,r in P],[(0,1,2,3),(7,6,5,4)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)],'stahl',.006,3);schraube(np.array([-.70,0,0])+u*.19+v*.05,u,.010)
for q,f in (('a01',schild),('r310',rakete)):ware.WARE[q]=(f,0,dict(cell=384,glow=.55,studio=1))
for q,f in (('A',clip),('B',trommel),('C',zelle),('D',fass),('E',buendel),('F',kern)):
 for i in range(4):ware.WARE[q+str(i)]=(f,i,dict(cell=384,glow=.6,studio=1))
# ---- the rest of the shop
GRUEN,GOLD,LILA=(.02,.62,.07),(1.,.42,.02),(.30,.05,1.)
def schildzelle(i):
 """Shields: more arms, a second ring and a deeper colour the stronger the field is."""
 Z=(0,0,1);col=(TUERK,TUERK,(.02,.42,.95),BLAU,(.16,.10,1.))[i];c=licht(col,2.4);n=(3,4,5,6,6)[i];d,a_,q_=rahmen(Z)
 dreh([(-.62,.10),(-.62,.72),(-.56,.80),(-.44,.84),(-.36,.84),(-.34,.80),(-.34,.10)],'schwarz',ax=Z,r=.035);dreh([(-.34,.775),(-.29,.775)],c,ax=Z,zu=False);dreh([(-.29,.10),(-.29,.83),(-.26,.86),(-.10,.80),(-.04,.66),(-.02,.56),(-.02,.10)],'schwarz',ax=Z,r=.045)
 for k in range(36):a=k*2*pi/36;u=np.array([cos(a),sin(a),0]);klotz(u*.835+(0,0,-.54),.05,.030,.15,'stahl' if k%3 else 'schwarz',.010,(u,np.cross(Z,u),Z),1.,3)
 dreh([(-.02,.40),(-.02,.555),(.05,.555),(.07,.53),(.07,.40)],'stahl',ax=Z,r=.014);kranz_schrauben((0,0,.045),Z,.505,12,.014)
 for k in range(n):a=k*2*pi/n+.5+pi/n;w=pi/n*.52;schale([(-.245,.845),(-.115,.795),(-.070,.715)],a-w,a+w,.022,'matt',ax=Z,rund=.010,r=.02)
 if i>=2:dreh([(-.66,.70),(-.66,.92),(-.60,.96),(-.54,.92),(-.54,.70)],'stahl',ax=Z,r=.025);dreh([(-.612,.962),(-.588,.962)],c,ax=Z,r=0,zu=False)
 t=np.linspace(0,pi/2,14);dreh([(.03,.46)]+[(.16+sin(q)*.40,max(.004,cos(q)*.46)) for q in t],'glas',ax=Z,r=0,zu=False);dreh([(-.02,.02),(-.02,.30),(.06,.28),(.10,.14),(.10,.02)],'matt',ax=Z,r=.02);t=np.linspace(-pi/2,pi/2,20);r=.145+.012*i;dreh([(.27+sin(q)*r,max(.003,cos(q)*r)) for q in t],licht(col,1.5),ax=Z,r=0);wendel((0,0,.09),Z,.235,.36,3.2+i*.7,.016,'kupfer');dreh([(.44,.02),(.44,.10),(.50,.08),(.50,.02)],'chrom',ax=Z,r=.015)
 for k in range(n):
  a=k*2*pi/n+.5;u=np.array([cos(a),sin(a),0]);v=np.cross(Z,u);f=(1.,1.,.92,.84,.90)[i];P=[u*.80+(0,0,-.30),u*.97+(0,0,-.04),u*.86+(0,0,.34),u*.50+(0,0,.66),u*.16+(0,0,.735)];zug(P,[.115*f,.120*f,.100*f,.080*f,.055],'schwarz',28,form=(1.,.72));zug([p+U(p-np.array([0,0,.12]))*.066*f for p in P[1:4]],[.030,.032,.024],'stahl' if i<3 else c,16)
  dreh([(-.13*f,.03),(-.13*f,.10),(-.10*f,.125),(.10*f,.125),(.13*f,.10),(.13*f,.03)],'stahl',u*.86+(0,0,-.20),v,.02);dreh([(-.145*f,.02),(-.145*f,.055),(.145*f,.055),(.145*f,.02)],'chrom',u*.86+(0,0,-.20),v,.012);q=u*.70+(0,0,.505);e=U(np.array([0,0,.30])-q);dreh([(-.02,.05),(.10,.045),(.13,.02),(.13,.004)],'chrom',q,e,.012);dreh([(.125,.018),(.15,.006)],c,q,e,r=0)
  if k%2==0 or n<5:w=np.array([cos(a+pi/n),sin(a+pi/n),0]);leitung([w*.62+(0,0,-.03),w*.78+(0,0,.04),w*.95+(0,0,-.12),w*.86+(0,0,-.40)],.028,'gummi','kupfer' if k%4 else 'stahl')
 if i>=3:zug([(cos(t)*.93,sin(t)*.93,.20) for t in np.linspace(0,2*pi,61)],.040,'matt',16,step=.03);zug([(cos(t)*.93,sin(t)*.93,.245) for t in np.linspace(0,2*pi,61)],.016,c,10,step=.03)
 if i==4:[dreh([(-.10,.02),(-.10,.075),(.10,.075),(.14,.04),(.14,.01)],'kupfer',np.array([cos(a)*.93,sin(a)*.93,.24]),Z,.014,40) for a in np.arange(6)*pi/3+.5+pi/6]
 dreh([(.68,.02),(.68,.14),(.72,.17),(.80,.16),(.85,.09),(.86,.02)],'schwarz',ax=Z,r=.03);dreh([(.735,.176),(.765,.176)],c,ax=Z,zu=False);dreh([(.85,.03),(.90,.03),(.92,.01)],'chrom',ax=Z,r=.01)
def marke(i,o,A,s,c):
 """Burning sign on a round window: cross hairs, shield, chevrons, star."""
 u,v,n=[U(q) for q in A];o=np.array(o,float)
 def S(P,h=.022):m=len(P);netz([o+u*a*s+v*b_*s for a,b_ in P]+[o+u*a*s+v*b_*s+n*h for a,b_ in P],[tuple(range(m)),tuple(range(m,2*m))]+[(k,(k+1)%m,(k+1)%m+m,k+m) for k in range(m)],c)
 if i==0:
  for k in range(4):a=np.linspace(k*pi/2+.22,(k+1)*pi/2-.22,10);S([(cos(t)*.86,sin(t)*.86) for t in a]+[(cos(t)*.64,sin(t)*.64) for t in a[::-1]]);t=k*pi/2;p,q=np.array([cos(t),sin(t)]),np.array([-sin(t),cos(t)]);S([tuple(p*.42-q*.07),tuple(p*1.12-q*.07),tuple(p*1.12+q*.07),tuple(p*.42+q*.07)])
  S([(.14*cos(t),.14*sin(t)) for t in np.arange(20)*pi/10])
 if i==1:
  O=np.array([(-.78,.78),(-.40,.86),(0,1.0),(.40,.86),(.78,.78),(.76,.10),(.58,-.40),(.30,-.76),(0,-.98),(-.30,-.76),(-.58,-.40),(-.76,.10)]);I=O*.74;m=len(O);[S([tuple(O[k]),tuple(O[(k+1)%m]),tuple(I[(k+1)%m]),tuple(I[k])]) for k in range(m)];S([(x*.40,y*.40+.02) for x,y in O])
 if i==2:[S([(-.80,y-.36),(0,y+.22),(.80,y-.36),(.80,y),(0,y+.58),(-.80,y)]) for y in (-.52,.16)]
 if i==3:S([(cos(pi/2+k*pi/5)*(1.0 if k%2==0 else .42),sin(pi/2+k*pi/5)*(1.0 if k%2==0 else .42)) for k in range(10)])
def booster(i):
 """Booster: a round capsule with a large window on both sides, the sign burns behind glass."""
 X=(1,0,0);col=(ROT,TUERK,GRUEN,GOLD)[i];c=licht(col,2.3);R=.72;d,a_,q_=rahmen(X);Z=np.array([0,0,1.])
 dreh([(-.26,.10),(-.26,R*.90),(-.18,R),(.18,R),(.26,R*.90),(.26,.10)],'schwarz',r=.06,n=144);dreh([(-.045,R*.98),(-.045,R*1.03),(.045,R*1.03),(.045,R*.98)],'stahl',r=.014,n=144);dreh([(-.014,R*1.034),(.014,R*1.034)],c,r=0,n=144,zu=False)
 for k in range(8):t=k*pi/4+.39;u=a_*cos(t)+q_*sin(t);klotz(u*R*.985,.40,.17,.075,'matt',.030,(X,np.cross(u,X),u),.9);[schraube(u*(R*.985+.07)+np.array(X)*x,u,.018) for x in (-.13,.13)]
 for e in (1,-1):
  o=np.array([e*.25,0,0]);A=(e,0,0);dreh([(0,R*.62),(0,R*.84),(.03,R*.82),(.055,R*.74),(.055,R*.66),(.02,R*.62)],'stahl',o,A,.014,128,zu=False);dreh([(.004,.01),(.004,R*.66)],'dunkel',o,A,0,96);dreh([(.030,R*.655),(.045,R*.665)],c,o,A,0,128,zu=False);kranz_schrauben(o+np.array(A)*.018,A,R*.785,12,.014)
  marke(i,o+np.array(A)*.012,((0,-e,0) if 0 else (0,e,0),Z,A),R*.44,licht(col,1.5));t=np.linspace(0,pi/2,10);dreh([(.050+sin(q)*.075,max(.004,cos(q)*R*.66)) for q in t],'glas',o,A,0,96,zu=False)
 # crown with a glass bulb, foot, hoses
 klotz((0,0,R*.95),.36,.40,.13,'schwarz',.05);dreh([(0,.10),(0,.15),(.05,.15),(.06,.12),(.06,.10)],'stahl',(0,0,R*.95+.12),Z,.012,64);t=np.linspace(0,pi/2,10);dreh([(.05+sin(q)*.12,max(.004,cos(q)*.105)) for q in t],'glas',(0,0,R*.95+.12),Z,0,64,zu=False);dreh([(.05+sin(q)*.09,max(.004,cos(q)*.060)) for q in t],licht(col,1.6),(0,0,R*.95+.12),Z,0,48)
 for s in (1,-1):klotz((0,s*.34,-R*1.08),.62,.30,.20,'schwarz',.06);klotz((0,s*.34,-R*1.08-.04),.70,.36,.07,'gummi',.028);leitung([(.08,s*.21,R*1.03),(.12,s*.42,R*1.06),(.14,s*.70,R*.72),(.12,s*.80,R*.34)],.030,'gummi','kupfer')
def roboter(i):
 """Repair robot: glossy dome body, one eye, jointed legs, welding tools."""
 Z=(0,0,1);col=GRUEN;c=licht(col,2.2);n=(2,3,3)[i]
 t=np.linspace(0,pi/2,16);dreh([(-.10,.10),(-.10,.42),(-.04,.47),(.02,.47)]+[(.02+sin(q)*.33,max(.004,cos(q)*.45)) for q in t],'schwarz',(0,0,.08),Z,0,128);dreh([(-.045,.478),(-.015,.480)],c,(0,0,.08),Z,0,128,zu=False);dreh([(-.24,.05),(-.24,.22),(-.16,.32),(-.10,.36),(-.10,.05)],'matt',(0,0,.08),Z,.03)
 for k in range(5):a=k*2*pi/5+pi/5;schale([(.06,.452),(.18,.395),(.28,.27)],a-.42,a+.42,.022,'matt',(0,0,.08),Z,rund=.010,r=.02)
 dreh([(.33,.02),(.33,.12),(.37,.11),(.40,.06),(.40,.02)],'stahl',(0,0,.08),Z,.014,64);dreh([(.372,.112),(.388,.090)],c,(0,0,.08),Z,0,64,zu=False)
 o=(.44,0,.15);A=U((1,0,-.12));dreh([(-.10,.05),(-.10,.17),(.05,.17),(.08,.15),(.08,.115)],'stahl',o,A,.016,72,zu=False);dreh([(.02,.01),(.02,.12)],'dunkel',o,A,0,64);q=np.linspace(0,pi/2,10);dreh([(.03+sin(v)*.045,max(.003,cos(v)*.065)) for v in q],licht(col,1.6),o,A,0,48);dreh([(.06+sin(v)*.055,max(.003,cos(v)*.118)) for v in q],'glas',o,A,0,72,zu=False)
 for s in (1,-1):
  for k in range(n):
   a=(.75,2.35)[k] if n==2 else (.62,1.57,2.52)[k];u=np.array([cos(a),s*sin(a),0]);P0,P1,P2,P3=u*.40+(0,0,.02),u*.74+(0,0,.34),u*1.02+(0,0,-.10),u*1.08+(0,0,-.62);v=np.cross(Z,u)
   zug([P0,(P0+P1)/2+(0,0,.04),P1],[.070,.060,.055],'schwarz',20,form=(1.,1.15));zug([P1,(P1+P2)/2+u*.03,P2],[.058,.062,.042],'schwarz',20,form=(.9,1.25));zug([P2,(P2+P3)/2+u*.015,P3],[.040,.028,.006],'stahl',16);[dreh([(-.075,.02),(-.075,r),(-.055,r*1.18),(.055,r*1.18),(.075,r),(.075,.02)],'stahl',p,v,.012,56) for p,r in ((P0,.075),(P1,.070),(P2,.052))];dreh([(.076,.034),(.080,.030)],c,P1,v,0,32,zu=False);dreh([(-.080,.030),(-.076,.034)],c,P1,v,0,32,zu=False);leitung([P0+(0,0,.06)+v*.05,(P0+P1)/2+(0,0,.14)+v*.05,P1+(0,0,.05)-u*.05+v*.04],.013,'kupfer','stahl')
  if i>=1:P=[np.array(q,float) for q in ((.34,s*.20,.0),(.60,s*.30,.10),(.86,s*.22,-.08))];zug(P,[.040,.034,.026],'stahl',16);dreh([(-.05,.02),(-.05,.055),(.05,.055),(.05,.02)],'schwarz',P[1],(0,1,0),.01,40);e=U(P[2]-P[1]);dreh([(-.04,.03),(.04,.038),(.10,.014),(.11,.003)],'kupfer',P[2],e,.008,40);dreh([(.10,.012),(.135,.002)],licht(col,3.),P[2],e,0,24)
  if i>=2:o2=(-.16,s*.30,.36);A2=U((-.35,0,1));dreh([(-.12,.02),(-.12,.085),(-.09,.10),(-.02,.10),(-.02,.07)],'stahl',o2,A2,.012,56,zu=False);dreh([(-.02,.080),(.15,.080)],'glas',o2,A2,0,56,zu=False);dreh([(-.02,.040),(.15,.040)],licht(col,1.5),o2,A2,0,40);dreh([(.15,.02),(.15,.10),(.20,.10),(.24,.05),(.24,.01)],'schwarz',o2,A2,.014,56)
def lader(i):
 """Autoloader: revolver with six rockets, front plate, drive housing behind."""
 X=(1,0,0);c=licht(AMBER,2.2);d,a_,q_=rahmen(X);R=.62
 for x in (-.46,.22):dreh([(x-.05,.10),(x-.05,R*1.02),(x+.05,R*1.02),(x+.05,.10)],'schwarz' if x<0 else 'stahl',r=.022,n=144)
 dreh([(-1.02,.05),(-1.02,.40),(-.94,.54),(-.60,.60),(-.50,.60),(-.50,.05)],'schwarz',r=.05,n=128);dreh([(-.565,.603),(-.535,.603)],c,r=0,zu=False);dreh([(-1.06,.02),(-1.06,.24),(-1.0,.27),(-1.0,.02)],'stahl',r=.02,n=96);kranz_schrauben((-1.012,0,0),(-1,0,0),.34,8,.018);dreh([(-.5,.14),(.30,.14),(.36,.10),(.36,.02)],'stahl',r=.03,n=72);dreh([(.35,.09),(.40,.06),(.42,.01)],'chrom',r=.016,n=48)
 for k in range(6):
  t=k*pi/3+pi/6;u=a_*cos(t)+q_*sin(t);o=u*.385;dreh([(-.50,.150),(.30,.150),(.30,.128),(-.50,.128)],'matt',o,X,.008,72,zu=False);dreh([(-.9,.02),(-.9,.112),(.40,.112),(.42,.10),(.42,.02)],'schwarz',o,X,.012,64);dreh([(.33,.1145),(.38,.1145)],'lack',o,X,0,64,zu=False);q=np.linspace(0,1,14);dreh([(.42+.34*w,max(.003,.110*(1-w**2.1)**.8)) for w in q],'stahl',o,X,0,64);dreh([(.75,.012),(.80,.002)],'chrom',o,X,0,20)
  a=t+pi/6;w=a_*cos(a)+q_*sin(a);klotz(np.array([-.12,0,0])+w*.60,.56,.12,.045,'matt',.018,(X,np.cross(w,X),w),.95);klotz(np.array([-.12,0,0])+w*.642,.34,.022,.012,c,.003,(X,np.cross(w,X),w),1.,2);schraube(np.array([.272,0,0])+w*.53,X,.022)
 for s in (1,-1):zug([(-.55,s*.50,-.38),(-.30,s*.62,-.62),(.10,s*.58,-.74)],[.09,.08,.07],'schwarz',22,form=(1.5,.8));leitung([(-.80,s*.44,.36),(-.62,s*.60,.42),(-.40,s*.62,.32)],.032,'gummi','kupfer')
 klotz((-.10,0,-.84),1.10,1.24,.12,'schwarz',.05);klotz((-.10,0,-.735),.90,.90,.04,'stahl',.016);klotz((-.66,0,.55),.40,.30,.12,'matt',.04);klotz((-.66,0,.665),.22,.05,.018,c,.004,None,1.,2)
def tarnung(i):
 """Cloak: violet spindle floating between two horn rings."""
 Z=(0,0,1);c=licht(LILA,2.4);d,a_,q_=rahmen(Z);dreh([(-.78,.10),(-.78,.50),(-.72,.57),(-.62,.57),(-.56,.48),(-.52,.30),(-.52,.05)],'schwarz',ax=Z,r=.045);dreh([(-.675,.575),(-.655,.575)],c,ax=Z,r=0,zu=False);kranz_schrauben((0,0,-.565),Z,.43,10,.016)
 q=np.linspace(-1,1,30);dreh([(.06+.52*w,max(.003,.17*(1-abs(w)**1.6)**.9)) for w in q],licht(LILA,1.4),ax=Z,r=0);wendel((0,0,-.40),Z,.235,.92,5.,.018,'kupfer');[dreh([(z-.02,.20),(z-.02,.262),(z+.02,.262),(z+.02,.20)],'stahl',ax=Z,r=.01,zu=False) for z in (-.38,.50)];dreh([(-.52,.03),(-.52,.24),(-.44,.21),(-.40,.08),(-.40,.02)],'stahl',ax=Z,r=.02)
 for k in range(4):
  a=k*pi/2+pi/4;u=a_*cos(a)+q_*sin(a);P=[u*.46+(0,0,-.64),u*.62+(0,0,-.30),u*.60+(0,0,.12),u*.42+(0,0,.52),u*.12+(0,0,.82)];zug(P,[.100,.105,.085,.062,.022],'schwarz',26,form=(.72,1.35));zug([p+u*.070*(1-.35*j) for j,p in enumerate(P[1:4])],[.016,.022,.012],c,12);dreh([(-.10,.02),(-.10,.085),(.10,.085),(.10,.02)],'stahl',u*.55+(0,0,-.50),np.cross(Z,u),.018,48);leitung([u*.30+np.cross(Z,u)*.16+(0,0,-.55),u*.40+np.cross(Z,u)*.22+(0,0,-.30),u*.30+np.cross(Z,u)*.12+(0,0,-.36+.02)],.018,'kupfer','stahl') if 0 else None
 dreh([(.50,.02),(.50,.20),(.56,.18),(.66,.08),(.70,.02)],'stahl',ax=Z,r=.02)
def rakete2(i):
 """Rockets: the same family as the R-310, bigger and with boosters."""
 if i==0:return rakete(0)
 X=(1,0,0);col=GOLD if i==1 else BLAU;L=licht(col,2.);R=.205 if i==1 else .235;d,a_,q_=rahmen(X)
 dreh([(-1.0,.06),(-1.0,R*.9),(-.93,R),(.36,R),(.40,R*.93),(.40,.05)],'schwarz',r=.02);t=np.linspace(0,1,24)
 if i==1:dreh([(.40+.72*k,max(.004,R*.98*(1-k**1.7)**.72)) for k in t],'stahl',r=0);dreh([(1.08,.03),(1.16,.018),(1.24,.003)],'chrom',r=.004)
 else:
  dreh([(.40,R*.72),(.98,R*.40)],L,r=0,n=64);wendel((.42,0,0),X,R*.80,.40,3.4,.014,'kupfer');dreh([(.40+.58*k,max(.03,R*.98*(1-(k*.86)**2.)**.7)) for k in t],'glas',r=0,zu=False);dreh([(.92,.03),(.92,R*.56),(1.04,R*.36),(1.14,.03),(1.22,.003)],'stahl',r=.014,n=72);[zug([(.38,*(a_*cos(q)+q_*sin(q))[1:]*R*1.0),(.66,*(a_*cos(q)+q_*sin(q))[1:]*R*.92),(.96,*(a_*cos(q)+q_*sin(q))[1:]*R*.50)],[.026,.022,.016],'schwarz',14) for q in np.arange(6)*pi/3+.2]
 for x in (.39,-.12,-.66):dreh([(x-.024,R*.8),(x-.024,R*1.07),(x+.024,R*1.07),(x+.024,R*.8)],'chrom' if x>.3 else 'stahl',r=.010)
 dreh([(.12,R*1.012),(.30,R*1.012)],'lack' if i==1 else 'matt',r=0,zu=False);dreh([(.070,R*1.008),(.088,R*1.008)],L,r=0,zu=False);[schale([(-.58,R),(-.20,R)],k*pi/2+.16,k*pi/2+pi/2-.16,.012,'matt',rund=.006) for k in range(4)]
 dreh([(-.98,.10),(-1.04,.09),(-1.10,.12),(-1.20,.165),(-1.20,.145),(-1.09,.09)],'kupfer',r=.012,zu=False);dreh([(-1.09,.01),(-1.09,.09)],L,r=0);profilring(-.94,-.70,R*.97,.018,5,'stahl')
 n=2 if i==1 else 4
 for k in range(n):
  q=k*2*pi/n+(0 if n==2 else 0);u=a_*cos(q)+q_*sin(q);o=u*(R+.115);dreh([(-.92,.03),(-.92,.080),(-.86,.100),(-.10,.100),(.04,.07),(.12,.02),(.13,.003)],'schwarz',o,X,.03,64);dreh([(-.52,.103),(-.46,.103)],L,o,X,0,64,zu=False);[dreh([(x-.018,.09),(x-.018,.114),(x+.018,.114),(x+.018,.09)],'stahl',o,X,.008,64) for x in (-.72,-.30)];dreh([(-.92,.05),(-.97,.05),(-1.04,.078),(-1.04,.062),(-.97,.04)],'stahl',o,X,.008,48,zu=False);dreh([(-.965,.005),(-.965,.042)],L,o,X,0,32);klotz(u*(R-.01)+np.array([-.40,0,0]),.34,.06,.05,'matt',.016,(X,np.cross(u,X),u),1.,3)
 for k in range(4):
  q=k*pi/2+pi/4;u=a_*cos(q)+q_*sin(q);v=np.cross(X,u);P=[(-.66,R*.92),(-.92,R*.92),(-1.20,R+.31),(-1.07,R+.325),(-.94,R+.27)];w=.018;netz([np.array([x,0,0])+u*r+v*w*s*(1. if r<R*1.1 else .55) for s in (1,-1) for x,r in P],[tuple(range(5)),tuple(range(5,10))[::-1]]+[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)],'schwarz',.010,3)
for ids,f in (('a01 a02 a03 b01 shield',schildzelle),('b-schaden b-schild b-ep b-ehre',booster),('repair rep2 rep3',roboter),('rok',lader),('tarn',tarnung),('r310 plt26 plt21',rakete2)):
 for i,q in enumerate(ids.split()):ware.WARE[q]=(f,i,dict(cell=384,glow=.55,studio=1))
for i,q in enumerate(('g1010','g2010','g3210','g3310','g6900','engine')):ware.WARE[q]=(antrieb,i,dict(cell=384,glow=.55,studio=1))
for i,q in enumerate(('ammo','mcb25','mcb50','sab')):ware.WARE[q]=(fass,i,dict(cell=384,glow=.6,studio=1)) # chosen: the drum
if __name__=='__main__':ware.main()
