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
def munition(i):
 """Charge pack: three glass cells with burning coils between rounded end pieces."""
 Z=(0,0,1);c=licht(BLAU,2.6)
 for z,h in ((-.56,.24),(.36,.20)):
  klotz((0,0,z),1.24,.52,h,'schwarz',.10,seg=7);klotz((0,0,z+h*.32),1.27,.55,h*.36,'matt',.036)
  for s in (1,-1):[schraube((x,s*.278,z+h*.5),(0,s,0),.018) for x in (-.52,-.18,.18,.52)]
 for x in (-.385,0,.385):
  dreh([(-.34,.10),(-.34,.178),(-.28,.178),(-.26,.158),(-.22,.158),(-.22,.10)],'stahl',(x,0,0),Z,.012);dreh([(.38,.10),(.38,.178),(.32,.178),(.30,.158),(.26,.158),(.26,.10)],'stahl',(x,0,0),Z,.012);dreh([(-.24,.150),(.28,.150)],'glas',(x,0,0),Z,r=0,zu=False)
  dreh([(-.24,.034),(.28,.034)],'matt',(x,0,0),Z,r=0);wendel((x,0,-.23),Z,.080,.50,5.,.013,licht(BLAU,1.5));[dreh([(z-.012,.10),(z-.012,.142),(z+.012,.142),(z+.012,.10)],'stahl',(x,0,0),Z,.006,zu=False) for z in (-.07,.11)];dreh([(-.24,.02),(-.24,.12),(-.20,.05),(.24,.05),(.28,.12),(.28,.02)],'chrom',(x,0,0),Z,.01) if 0 else None
  dreh([(.54,.05),(.54,.13),(.60,.13),(.62,.10),(.70,.095),(.72,.06),(.72,.01)],'stahl',(x,0,0),Z,.016);dreh([(.605,.112),(.625,.108)],c,(x,0,0),Z,zu=False);dreh([(.71,.05),(.755,.045),(.765,.01)],'kupfer',(x,0,0),Z,.012)
 for s in (1,-1):
  zug([(s*.60,0,-.40),(s*.69,0,-.20),(s*.70,0,.12),(s*.60,0,.42)],[.10,.085,.085,.10],'schwarz',26,form=(1.,1.7));zug([(s*.735,0,-.18),(s*.765,0,-.02),(s*.745,0,.14)],[.020,.030,.020],'lack',14,form=(1,2.4))
  for y in (.17,-.17):dreh([(-.40,.03),(.42,.03)],'chrom',(s*.565,y,0),Z,r=0)
 zug([(-.50,-.12,.54),(-.40,-.20,.66),(.40,-.20,.66),(.50,-.12,.54)],.026,'gummi',14);leitung([(-.56,.27,-.38),(-.40,.36,-.18),(-.30,.36,.18),(-.40,.27,.44)],.024,'kupfer','stahl')
def laser(i):
 """Light laser: turned body, glass chamber with a burning rod, long slender emitter."""
 c=licht(ROT,2.6)
 dreh([(-1.40,.04),(-1.40,.15),(-1.34,.20),(-1.26,.20),(-1.22,.25),(-1.10,.300),(-.62,.315),(-.44,.28),(-.38,.22),(-.38,.05)],'schwarz',r=.04);dreh([(-1.405,.03),(-1.405,.115)],licht(ROT,1.5),r=0);dreh([(-1.44,.112),(-1.44,.150),(-1.36,.160),(-1.36,.112)],'stahl',r=.01,zu=False)
 for x in (-1.16,-.58):dreh([(x-.018,.25),(x-.018,.325),(x+.018,.325),(x+.018,.25)],'stahl',r=.010)
 dreh([(-.885,.321),(-.862,.321)],c,zu=False)
 d,a,q=rahmen((1,0,0))
 for a0,a1 in ((.35,1.25),(1.9,2.8),(-1.25,-.35),(-2.8,-1.9)):
  schale([(-1.10,.300),(-.92,.312)],a0,a1,.026,'stahl',rund=.012);schale([(-.83,.316),(-.63,.316)],a0,a1,.026,'matt',rund=.012)
  for j in range(4):t=a0+.18+j*(a1-a0-.36)/3;u=a*cos(t)+q*sin(t);klotz(np.array([-.73,0,0])+u*.334,.12,.030,.018,'dunkel',.008,((1,0,0),np.cross(u,(1,0,0)),u),1.,3)
 # glass chamber
 dreh([(-.40,.10),(-.40,.235),(-.33,.235),(-.31,.20),(-.31,.10)],'stahl',r=.012);dreh([(-.32,.185),(.22,.185)],'glas',r=0,zu=False);dreh([(-.36,.045),(.26,.045)],c,r=0);wendel((-.32,0,0),(1,0,0),.105,.54,6,.014,'kupfer');[dreh([(-.36,.018),(.28,.018)],'chrom',(0,cos(t)*.212,sin(t)*.212),r=0) for t in np.arange(6)*pi/3]
 dreh([(.20,.10),(.20,.235),(.28,.250),(.40,.235),(.50,.15),(.54,.10),(.54,.05)],'schwarz',r=.03);dreh([(.30,.254),(.33,.252)],'lack',zu=False)
 # emitter
 dreh([(.50,.07),(1.52,.052)],'stahl',r=0);profilring(.56,.98,.066,.040,8,'schwarz');dreh([(1.00,.06),(1.00,.095),(1.10,.095),(1.12,.07)],'kupfer',r=.012);dreh([(1.36,.05),(1.38,.088),(1.50,.105),(1.68,.092),(1.72,.074),(1.72,.050),(1.60,.045)],'schwarz',r=.02,zu=False);dreh([(1.46,.110),(1.485,.110)],c,zu=False);dreh([(1.61,.048),(1.66,.03),(1.68,.004)],c,r=.01)
 # tank below, rail above, hoses
 dreh([(-.42,.02),(-.42,.09),(-.34,.125),(.18,.125),(.26,.09),(.26,.02)],'stahl',(-.62,0,-.44),r=.03);[dreh([(x-.022,.10),(x-.022,.145),(x+.022,.145),(x+.022,.10)],'schwarz',(-.62,0,-.44),r=.010) for x in (-.26,.10)];klotz((-.70,0,-.36),.30,.13,.12,'schwarz',.03)
 klotz((-.78,0,.30),.56,.10,.08,'schwarz',.030);dreh([(-.26,.02),(-.26,.055),(.22,.055),(.25,.065),(.28,.065),(.28,.045)],'schwarz',(-.74,0,.44),r=.012);dreh([(.275,.045),(.285,.045)],licht(ROT,1.2),(-.74,0,.44),r=0)
 for s in (1,-1):leitung([(-.36,s*.07,-.46),(-.14,s*.18,-.42),(.10,s*.26,-.26),(.30,s*.23,-.11)],.022,'gummi','kupfer');leitung([(-1.04,s*.27,.13),(-.72,s*.36,.10),(-.40,s*.30,.10),(-.32,s*.225,.08)],.016,'kupfer','stahl')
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
for q,f in (('g1010',antrieb),('a01',schild),('mcb25',munition),('lf1',laser),('r310',rakete)):ware.WARE[q]=(f,0,dict(cell=384,glow=.55,studio=1))
if __name__=='__main__':ware.main()
