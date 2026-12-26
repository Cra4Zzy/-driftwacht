"""First five goods in the cast look. Own designs. python3 art/muster.py blatt out.png size id ..."""
import ware
from guss import *
AMBER,TUERK,BLAU,ROT=(1.,.24,.012),(.02,.60,.80),(.03,.24,1.),(1.,.030,.012)
def profilring(x0,x1,R,h,n,mat,o=(0,0,0),ax=(1,0,0)):
 """Cooling fins turned from one piece."""
 P=[(x0,R)];s=(x1-x0)/n
 for i in range(n):a=x0+s*i;P+=[(a+s*.15,R),(a+s*.22,R+h),(a+s*.62,R+h),(a+s*.70,R)]
 dreh(P+[(x1,R)],mat,o,ax,s*.10)
def antrieb(i):
 """Drive: smooth cowling, fan, one thin burning slot, folding nozzle, hoses."""
 X=(1,0,0);L=licht(AMBER,2.2)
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
 # gearbox on top with a cap and gauge
 klotz((.18,0,.66),.46,.34,.20,'schwarz',.07);klotz((.18,0,.84),.34,.22,.05,'stahl',.022);dreh([(0,.02),(0,.085),(.06,.085),(.075,.06),(.075,.01)],'chrom',(.26,0,.885),(0,0,1),.012);dreh([(.0,.045),(.03,.045)],L,(.09,0,.875),(0,0,1),r=.006);dreh([(-.02,.075),(.03,.075),(.03,.05),(-.02,.05)],'stahl',(.09,0,.875),(0,0,1),.008,zu=False)
 # nozzle
 dreh([(-.52,.46),(-.52,.60),(-.60,.60),(-.62,.56),(-.70,.54),(-.70,.44)],'stahl',r=.014)
 for k in range(16):a=k*2*pi/16;schale([(-1.16,.375),(-.90,.475),(-.68,.525)],a+.018,a+2*pi/16-.018,.026,'schwarz' if k%2 else 'matt',rund=.009)
 dreh([(-.70,.46),(-1.14,.355)],'dunkel',zu=False);dreh([(-.80,.02),(-.80,.40)],licht(AMBER,1.3),r=0);dreh([(-.80,.18),(-.92,.17),(-1.02,.02)],'chrom',r=.03)
 # hoses and side pump
 for s in (1,-1):
  leitung([(.56,s*.50,.49),(.40,s*.62,.56),(.05,s*.66,.56),(-.28,s*.56,.50)],.030);leitung([(.40,s*.72,.10),(.18,s*.84,.06),(-.12,s*.84,.0),(-.34,s*.70,-.02)],.036,'gummi','kupfer');leitung([(.42,s*.69,-.16),(.20,s*.79,-.22),(-.10,s*.79,-.24),(-.32,s*.65,-.24)],.022,'kupfer','stahl')
 dreh([(-.34,.03),(-.34,.13),(-.28,.16),(.20,.16),(.26,.13),(.26,.03)],'stahl',(0,.0,-.80));[dreh([(x-.03,.14),(x-.03,.182),(x+.03,.182),(x+.03,.14)],'schwarz',(0,0,-.80),r=.012) for x in (-.18,.10)]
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
for q,f in (('g1010',antrieb),('a01',schild),('r310',rakete)):ware.WARE[q]=(f,0,dict(cell=384,glow=.55,studio=1))
for q,f in (('A',clip),('B',trommel),('C',zelle)):
 for i in range(4):ware.WARE[q+str(i)]=(f,i,dict(cell=384,glow=.6,studio=1))
if __name__=='__main__':ware.main()
