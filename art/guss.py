"""Cast and turned machinery: true curves, soft fillets, dark satin metal, glass, and studio light made of soft boxes.
Coordinates: x forward, y starboard, z up."""
import bpy as b,numpy as np,werft
from math import pi,cos,sin
U=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
# ---- light: one picture of the whole studio around the thing
def studio(rig,path='/tmp/studio.exr'):
 """Large soft boxes as environment. x points away from the camera, y to the left of the picture, z up."""
 S=werft.S;[b.data.objects.remove(o) for o in list(S.objects) if o.type=='LIGHT'];H,W=512,1024;v,u=np.mgrid[0:H,0:W];ph=-((u+.5)/W-.5)*2*pi;th=((v+.5)/H-.5)*pi;D=np.stack([np.cos(th)*np.cos(ph),np.cos(th)*np.sin(ph),np.sin(th)],-1)
 z=D[...,2:];I=np.array([.030,.033,.040])+np.clip(z,0,1)*np.array([.10,.11,.13])
 def box(d,w,h,p,c,soft=.10,roll=0):
  nonlocal I
  d=U(d);a=U(np.cross((0,0,1),d));q=np.cross(d,a);a,q=a*cos(roll)+q*sin(roll),q*cos(roll)-a*sin(roll);k=D@d;x,y=(D@a)/np.maximum(k,1e-3),(D@q)/np.maximum(k,1e-3);s=lambda t,m:np.clip((m-np.abs(t))/(soft*m)+.0,0,1);m=(s(x,w)*s(y,h)*(k>0))[...,None];m=m*m*(3-2*m);grad=(.75+.25*np.clip(y/h,-1,1))[...,None];I=I*(1-m)+np.array(c)*p*m*grad
 box((-.35,.80,1.0),.62,.42,11,(1,.95,.88),.25);box((.55,-1.0,.55),.20,.75,15,(.70,.86,1),.3);box((1.,.15,.62),.85,.13,13,(.92,.96,1),.4);box((.10,1.0,.02),.13,.70,7,(1,.90,.78),.4);box((-1.,-.55,.30),.30,.55,1.5,(.8,.9,1),.5);box((-.2,-.4,-1.),.9,.9,.22,(.6,.75,1),.6)
 im=b.data.images.new('studio',W,H,float_buffer=True,alpha=False);im.pixels.foreach_set(np.concatenate([I,np.ones((H,W,1))],-1).astype(np.float32).ravel());im.update();im.filepath_raw=path;im.file_format='OPEN_EXR';im.save();b.data.images.remove(im);im=b.data.images.load(path);T=S.world.node_tree;T.nodes.clear();N,L=T.nodes.new,T.links.new;co=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');mp.name='dreh';e=N('ShaderNodeTexEnvironment');e.image=im;bg=N('ShaderNodeBackground');bg.name='Background';o=N('ShaderNodeOutputWorld')
 L(co.outputs['Generated'],mp.inputs[0]);L(mp.outputs[0],e.inputs[0]);L(e.outputs[0],bg.inputs[0]);L(bg.outputs[0],o.inputs[0]);bg.inputs[1].default_value=1.;c=S.cycles;c.max_bounces=8;c.glossy_bounces=5;c.transmission_bounces=6;c.transparent_max_bounces=8;S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.55
# ---- materials
_m={}
def stoff(name):
 k=(werft.S.world.as_pointer(),name)
 if k in _m:return _m[k]
 #           colour              metal rough coat scratch edge
 M=dict(schwarz=((.050,.052,.057),1.,.30,.25,1.,1.),matt=((.030,.031,.034),1.,.46,.0,.6,.7),stahl=((.235,.242,.255),1.,.27,.0,1.3,.5),chrom=((.56,.57,.59),1.,.11,.0,.5,.0),gummi=((.012,.012,.013),0.,.52,.0,.2,.0),kupfer=((.50,.225,.090),1.,.24,.0,1.,.4),lack=((.50,.115,.010),0.,.30,.8,.8,.8),dunkel=((.006,.006,.007),.3,.55,.0,.0,.0))
 m=b.data.materials.new(name);m.use_nodes=True;T=m.node_tree;p=T.nodes['Principled BSDF'];L=T.links.new
 if name=='glas':
  p.inputs['Base Color'].default_value=(.92,.97,1,1);p.inputs['Roughness'].default_value=.02;p.inputs['Transmission Weight'].default_value=1.;p.inputs['IOR'].default_value=1.22;_m[k]=m;return m
 if name.startswith('licht'):
  c=[float(v) for v in name.split(':')[1].split(',')];T.nodes.clear();e=T.nodes.new('ShaderNodeEmission');o=T.nodes.new('ShaderNodeOutputMaterial');q=np.array(c)/max(c);w=T.nodes.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.5;r=T.nodes.new('ShaderNodeValToRGB');L(w.outputs[1],r.inputs[0]);E=r.color_ramp.elements;E[0].position=0.;E[0].color=(*(q*.80+.20*np.array([1.,1,1])),1);E[1].position=1.;E[1].color=(*(q*.16),1);E.new(.30).color=(*(q*.92+.04),1);E.new(.62).color=(*(q*.46),1) # hot in the middle, deep at the rim
  L(r.outputs[0],e.inputs[0]);e.inputs[1].default_value=max(c)*1.15;L(e.outputs[0],o.inputs[0]);_m[k]=m;return m
 c,me,ro,coat,scr,edge=M[name]
 def N(t,**q):
  n=T.nodes.new('ShaderNode'+t);[setattr(n,a,v) for a,v in q.items()];return n
 def math(op,x,y):
  q=N('Math',operation=op)
  for i,v in enumerate((x,y)):
   if isinstance(v,(int,float)):q.inputs[i].default_value=v
   else:L(v,q.inputs[i])
  return q.outputs[0]
 def ramp(x,lo,hi,a=0.,z=1.):q=N('MapRange');q.interpolation_type='SMOOTHSTEP';L(x,q.inputs[0]);[setattr(q.inputs[i+1],'default_value',v) for i,v in enumerate((lo,hi,a,z))];return q.outputs[0]
 co=N('TexCoord')
 def noise(s,sc,det=5):mp=N('Mapping');mp.inputs['Scale'].default_value=sc;L(co.outputs['Object'],mp.inputs[0]);n=N('TexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=det;L(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
 hair=noise(16,(.35,16,16),2);smear=noise(2.6,(1,1,1),4);g=N('NewGeometry');ed=ramp(g.outputs['Pointiness'],.515,.60)
 if name!='dunkel':
  rough=math('ADD',ro,math('ADD',math('MULTIPLY',ramp(hair,.3,.7,-.5,.5),.065*scr),math('MULTIPLY',ramp(smear,.35,.68,-.4,.6),.045*scr)));L(rough,p.inputs['Roughness'])
  mx=N('Mix',data_type='RGBA');ao=N('AmbientOcclusion');ao.samples=4;ao.inputs['Distance'].default_value=.10;L(math('MULTIPLY',ed,.75*edge),mx.inputs[0]);mx.inputs[6].default_value=(*c,1);mx.inputs[7].default_value=(.42,.42,.43,1);m2=N('Mix',data_type='RGBA',blend_type='MULTIPLY');m2.inputs[0].default_value=1;L(mx.outputs[2],m2.inputs[6]);cc=N('CombineColor');a=ramp(ao.outputs['AO'],.2,.9,.18,1.);[L(a,cc.inputs[i]) for i in range(3)];L(cc.outputs[0],m2.inputs[7]);L(m2.outputs[2],p.inputs['Base Color'])
  bp=N('Bump');bp.inputs['Strength'].default_value=.025*scr;bp.inputs['Distance'].default_value=.01;L(hair,bp.inputs['Height']);L(bp.outputs[0],p.inputs['Normal'])
 else:p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=ro
 p.inputs['Metallic'].default_value=me;p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.10;_m[k]=m;return m
licht=lambda c,p=1.:'licht:'+','.join('%.4f'%max(v*p,1e-3) for v in c)
# ---- shapes
def netz(V,Q,mat,rund=0.,seg=4,winkel=.62,sub=0):
 """Mesh with real rounded edges (rund) and smooth shading, hard only where the shape is."""
 V=np.asarray(V,float)*np.array([1,-1,1]);m=b.data.meshes.new('guss');m.from_pydata(V.tolist(),[],[tuple(int(i) for i in q) for q in Q]);import bmesh;h=bmesh.new();h.from_mesh(m);bmesh.ops.recalc_face_normals(h,faces=h.faces);h.to_mesh(m);h.free();m.materials.append(stoff(mat));o=b.data.objects.new('guss',m);werft.S.collection.objects.link(o);o['part']=''
 if rund:
  q=o.modifiers.new('r','BEVEL');q.width=rund;q.segments=seg;q.limit_method='ANGLE';q.angle_limit=.5;q.use_clamp_overlap=True;q.profile=.5;w=b.data.meshes.new_from_object(o.evaluated_get(b.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=w;m=w
 m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool));m.set_sharp_from_angle(angle=winkel);return o
def runde(P,r,seg=6):
 """Polyline with every corner rounded. r: radius, or one per point."""
 P=[np.array(p,float) for p in P];r=[r]*len(P) if np.isscalar(r) else r;O=[P[0]]
 for i in range(1,len(P)-1):
  a,c=P[i-1]-P[i],P[i+1]-P[i];la,lc=np.linalg.norm(a),np.linalg.norm(c)
  if la<1e-6 or lc<1e-6:continue
  a,c=a/la,c/lc;t=min(r[i],la*.48,lc*.48);A,C=P[i]+a*t,P[i]+c*t
  for k in np.linspace(0,1,seg):O.append(A*(1-k)**2+P[i]*2*k*(1-k)+C*k*k)
 O.append(P[-1]);return np.array(O)
def rahmen(d):d=U(d);a=U(np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0)));return d,a,np.cross(d,a)
def dreh(P,mat,o=(0,0,0),ax=(1,0,0),r=.022,n=112,zu=True,sy=1.):
 """Turned part: profile (position along the axis, radius), corners rounded."""
 P=runde(P,r);d,a,c=rahmen(ax);o=np.array(o,float);t=np.arange(n)/n*2*pi;R=np.cos(t)[:,None]*a+np.sin(t)[:,None]*c*sy;V=np.concatenate([o+d*x+R*max(q,1e-4) for x,q in P]);m=len(P);Q=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)]
 if zu:Q+=[tuple(range(n)),tuple(range((m-1)*n,m*n))]
 return netz(V,Q,mat)
def schale(P,a0,a1,dick,mat,o=(0,0,0),ax=(1,0,0),rund=.018,r=.03,k=None):
 """Curved armour plate: follows the profile between two angles."""
 P=runde(P,r,5);d,a,c=rahmen(ax);o=np.array(o,float);k=k or max(6,int(abs(a1-a0)/.06));t=np.linspace(a0,a1,k+1);m=len(P);G=np.gradient(P,axis=0);nn=np.stack([-G[:,1],G[:,0]],1);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;nn*=np.sign(nn[:,1].mean()) or 1
 g=lambda K:np.concatenate([o+d*x+q*(np.cos(t)[:,None]*a+np.sin(t)[:,None]*c) for x,q in K]);A,B=g(P),g(P+nn*dick);w=k+1;N=len(A);Q=[]
 for j in range(m-1):
  for i in range(k):q=(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i);Q+=[q[::-1],tuple(v+N for v in q)]
 E=[i for i in range(w)]+[j*w+k for j in range(1,m)]+[(m-1)*w+i for i in range(k-1,-1,-1)]+[j*w for j in range(m-2,0,-1)];Q+=[(E[i],E[(i+1)%len(E)],E[(i+1)%len(E)]+N,E[i]+N) for i in range(len(E))];return netz(np.r_[A,B],Q,mat,rund,3)
def klotz(c,l,w,h,mat,rund=.04,ax=None,taper=1.,seg=5):
 """Box with truly round edges, standing on c."""
 a,d,u=np.eye(3) if ax is None else [U(v) for v in ax];c=np.array(c,float);q=[(-1,-1),(1,-1),(1,1),(-1,1)];V=[c+a*l/2*i+d*w/2*j for i,j in q]+[c+u*h+a*l/2*i*taper+d*w/2*j*taper for i,j in q];return netz(V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,rund,seg)
def zug(P,rad,mat,n=20,step=.02,form=None,glatt=3):
 """Swept body along a smooth path. rad: radius or list along the way, form: (across, up) factors for flat sections."""
 P=np.array(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];m=max(12,int(s[-1]/step));x=np.linspace(0,s[-1],m);C=np.empty((m,3))
 T=np.gradient(P,s,axis=0) if len(P)>2 else np.repeat([(P[1]-P[0])/s[-1]],2,0)
 for i,v in enumerate(x):
  j=min(np.searchsorted(s,v,side='right')-1,len(P)-2);h=s[j+1]-s[j];q=(v-s[j])/h;C[i]=(2*q**3-3*q*q+1)*P[j]+(q**3-2*q*q+q)*h*T[j]+(-2*q**3+3*q*q)*P[j+1]+(q**3-q*q)*h*T[j+1]
 D=np.gradient(C,axis=0);D/=np.linalg.norm(D,axis=1)[:,None];a=rahmen(D[0])[1];R=np.interp(x/s[-1],np.linspace(0,1,len(rad)),rad) if not np.isscalar(rad) else np.full(m,rad);t=np.arange(n)/n*2*pi;V=[];fa,fb=form or (1,1)
 for i in range(m):a=U(a-D[i]*np.dot(a,D[i]));c=np.cross(D[i],a);co,si=np.cos(t),np.sin(t);e=.62 if form else 1.;V.append(C[i]+R[i]*(fa*(np.sign(co)*np.abs(co)**e)[:,None]*a+fb*(np.sign(si)*np.abs(si)**e)[:,None]*c))
 Q=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)]+[tuple(range(n)),tuple(range((m-1)*n,m*n))];return netz(np.concatenate(V),Q,mat,.0)
def leitung(P,r,mat='gummi',kopf='stahl',ringe=0):
 """Hose with proper fittings at both ends."""
 zug(P,r,mat,16)
 for a,c in ((P[0],P[1]),(P[-1],P[-2])):d=U(np.array(c,float)-a);dreh([(-r*1.2,r*1.2),(-r*1.2,r*1.9),(r*.8,r*1.9),(r*.8,r*1.45),(r*2.4,r*1.45),(r*2.4,r*1.0)],kopf,a,d,r*.25,28)
def schraube(p,n,r=.022):dreh([(-.02,r*1.45),(r*.25,r*1.45),(r*.25,r*.95),(r*.95,r*.95),(r*.95,r*.3)],'stahl',p,n,r*.2,20)
def kranz_schrauben(o,ax,R,n,r=.02,off=0.):d,a,c=rahmen(ax);[schraube(np.array(o,float)+R*(cos(t)*a+sin(t)*c),d,r) for t in np.arange(n)/n*2*pi+off]
def wendel(o,ax,R,L,turns,r,mat,n=10):d,a,c=rahmen(ax);t=np.linspace(0,1,int(turns*22));zug([np.array(o,float)+d*L*k+R*(cos(k*turns*2*pi)*a+sin(k*turns*2*pi)*c) for k in t],r,mat,n,step=.03)
