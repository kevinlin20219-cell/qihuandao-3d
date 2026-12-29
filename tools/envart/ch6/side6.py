"""第六章支线的模型（设计：claude/第六章支线设计_v0.1.md）：吊架和倒挂的小木屋、吊篮、沙袋、倒过来的屋子、抽屉、检修台、风口、雪堆里的东西、小风车、路灯。
坐标和 src/level/ch6_store.ts、ch6_side.ts、ch6_lamps.ts 里的一样。没有放进 Blender 的整章烘光：各件自己算遮挡和灯光（cook），存在 m.ao、m.lampv、m.sunv。"""
from props_b import *
import props_a
from mathutils.bvhtree import BVHTree
def cook(m,lamps=(),n=20,far=1.2,floor=None,sun=1.,base=1.,gain=1.):
  """每个点往法线那半边打 n 条射线，算遮挡；灯光按距离、朝向、挡没挡算"""
  P,N,U,C,L,S,F=m.arrays(); f=F[L[F[:,0]]!=EMIT]; T=BVHTree.FromPolygons(P.tolist(),f.tolist()); r=np.random.default_rng(3); D=nz(r.normal(size=(n,3))); ao=np.zeros(len(P)); la=np.zeros(len(P)); key={}
  for i,(p,q) in enumerate(zip(P,N)):
    k=(round(p[0]*50),round(p[1]*50),round(p[2]*50),round(q[0]*3),round(q[1]*3),round(q[2]*3))
    if k in key: ao[i],la[i]=key[k]; continue
    o=p+q*.02; h=0.
    for d in D:
      d=nz(d+q*1.02); g=T.ray_cast(o,d,far)[3]; 
      if g is not None: h+=1-g/far*.7
      elif floor is not None and d[1]<-1e-3 and (o[1]-floor)/-d[1]<far: h+=.35
    ao[i]=max(0,1-h/n); s=0.
    for x,y,z,w in lamps:
      v=V(x,y,z)-o; dd=np.linalg.norm(v); v=v/dd; c=np.dot(v,q)*.8+.2
      if c<=0: continue
      g=T.ray_cast(o,v,max(.01,dd-.24))[3]; s+=w*c/(.30+dd*dd)*(1. if g is None else .12)
    la[i]=s; key[k]=(ao[i],la[i])
  m.ao=(base*ao).astype(np.float32); m.lampv=(la*gain).astype(np.float32); m.sunv=np.full(len(P),sun,np.float32); return m
def flipz(m,o,t): return m.join(o,rotm(0,0,math.pi),t)
def quad(m,a,b,c,d,col,lay,n=1,k=1):
  """a→b、a→d 张成的一块平面，正面朝 (b-a)×(d-a)"""
  a,b,c,d=map(lambda q:V(*q),(a,b,c,d)); u=np.linspace(0,1,n+1)[:,None,None]; w=np.linspace(0,1,k+1)[None,:,None]; P=(a*(1-u)+b*u)*(1-w)+(d*(1-u)+c*u)*w; l1=np.linalg.norm(b-a); l2=np.linalg.norm(d-a); return grid(m,P,col,lay,np.stack(np.broadcast_arrays(u[...,0]*l1,w[...,0]*l2),-1).reshape(-1,2)/SCALE[lay],0,N=np.repeat(nz(np.cross(b-a,d-a))[None],(n+1)*(k+1),0))
def chain(m,a,b,sag=.25,w=.075,link=.21):
  a,b=V(*a),V(*b); L=np.linalg.norm(b-a); n=max(3,int(L/link)); t=(np.arange(n)+.5)/n; c=a+(b-a)*t[:,None]-V(0,1,0)*(4*sag*t*(1-t))[:,None]; D=nz(np.gradient(c,axis=0)); ir=hexc(0x59646c)
  for i in range(n):
    R=frame(D[i]); s=R[:,0] if i%2 else R[:,1]; th=np.arange(9)*2*np.pi/8; p=c[i]+D[i]*(np.cos(th)*link*.66)[:,None]+s*(np.sin(th)*w)[:,None]; tube(m,p,.021,ir,IRON,4,.15,False)
def plankv(c,r,v=.07): return hexc(c)*(1+r.normal()*v)
# ---------- 雪地上的吊架、试力气的木架、倒挂的小木屋 ----------
def hut():
  """正着建：x 宽 4.2，z 深 3.6，墙高 2.4，山墙朝 +z（门开在这一面）。放进场景时整个翻过来"""
  m=Mesh(); r=rg(31); W,D,H,rise=4.2,3.6,2.4,1.55; S_=np.eye(3); Nn=rotm(0,math.pi,0); E=rotm(0,math.pi/2,0); Wt=rotm(0,-math.pi/2,0); gab=lambda a:H+.02+max(0,rise*(1-abs(a)/(W/2)))
  planks(m,V(0,.05,D/2-.05),W-.05,0,r,S_,.20,.06,RED,cut=lambda a:0 if abs(a)<.52 else gab(a)); planks(m,V(0,2.02,D/2-.05),1.05,0,r,S_,.20,.06,RED,cut=lambda a:gab(a)-1.97); planks(m,V(0,.05,-D/2+.05),W-.05,0,r,Nn,.20,.06,RED,cut=gab); planks(m,V(W/2-.05,.05,0),D-.05,H,r,E,.20,.06,RED); planks(m,V(-W/2+.05,.05,0),D-.05,H,r,Wt,.20,.06,RED)
  for zz in(-1,1):                                          # 山墙板后面垫一层实的：板缝里不透
    for i in range(14): a=-W/2+(i+.5)*W/14; hh=gab(abs(a)+W/28)-.12; box(m,(a,hh/2,zz*(D/2-.12)),(W/14+.01,hh,.05),hexc(0x3a201a),PAINT,bev=.003)
  box(m,(0,H/2,-.05),(W-.24,H,D-.36),hexc(0x3a201a),PAINT,bev=.01)
  for a in(-1,1):
    for b in(-1,1): box(m,(a*(W/2-.02),H/2,b*(D/2-.02)),(.17,H,.17),wh,PAINT,bev=.018,snow=.1)
  box(m,(0,H+.02,D/2),(W-.1,.13,.07),wh*.97,PAINT,bev=.014)
  # 底下的龙骨（翻过来以后在最上面），压着厚雪
  for i in range(5): box(m,(0,-.13,-D/2+.25+i*(D-.5)/4),(W+.1,.20,.18),plankv(DARK,r),WOOD,bev=.02)
  for s in(-1,1): box(m,(s*(W/2-.1),-.10,0),(.22,.22,D+.24),plankv(DARK,r),WOOD,bev=.02)
  # 屋顶
  L=math.hypot(W/2+.45,rise*(W/2+.45)/(W/2)); sl=math.atan2(rise,W/2); zl=D+.9
  for s in(-1,1):
    R=rotm(0,0,-s*sl); mid=V(s*(W/2+.45)/2,H+rise-rise*(W/2+.45)/W+.10,0); T=lambda a,b,c:mid+R@V(a,b,c)
    for i in range(9): box(m,T(0,0,-zl/2+(i+.5)*zl/9),(L,.06,zl/9-.012),plankv(0x6a3f22,r)*.75,WOOD,R,bev=.01,grain=0)
    f=noise2(40+s); A,B=np.meshgrid(np.linspace(-1,1,16),np.linspace(-1,1,20),indexing='ij'); e=np.clip(1-np.abs(A)**10,0,1)**.4*np.clip(1-np.abs(B)**10,0,1)**.4; Q=np.stack([A*(L/2+.03),.04+.15*e*(1+.3*f(A*3,B*3)),B*(zl/2+.03)],-1)@R.T+mid; gc=hexc(TURF)*(1+.25*f(A*5+2,B*6))[...,None]; grid(m,Q,gc*1.45,LEAF,np.stack([A*L/2,B*zl/2],-1).reshape(-1,2)/SCALE[LEAF],.06,flip=True)
    for b in(-1,1): box(m,T(0,.02,b*(zl/2+.05)),(L+.06,.22,.05),wh,PAINT,R,bev=.014,grain=0)
    # 草根往下垂（翻过来以后是屋檐朝下的草）
    for i in range(70): a,b=r.uniform(-L/2,L/2),r.uniform(-zl/2,zl/2); p=T(a,.17,b); q=nz(V(r.normal(),0,r.normal())); L2=r.uniform(.10,.26); w=.010; blade(m,[[p-q*w,p+q*w],[p+V(0,L2*.6,0)+q*.02-q*w*.7,p+V(0,L2*.6,0)+q*.02+q*w*.7],[p+V(0,L2,0)+q*.05-q*w*.1,p+V(0,L2,0)+q*.05+q*w*.1]],hexc(0x8f9558)*r.uniform(.7,1.2),.05)
  # 门开着：里面透出灯光；门板推在一边
  box(m,(0,1.02,D/2-.13),(1.0,1.94,.03),hexc(0xffcf85)*1.1,EMIT,bev=.004)
  for a in(-1,1): box(m,(a*.54,1.02,D/2+.01),(.11,2.04,.13),wh,PAINT,bev=.014)
  box(m,(0,2.07,D/2+.01),(1.22,.13,.14),wh,PAINT,bev=.014); box(m,(0,.03,D/2+.02),(1.1,.07,.2),hexc(RAW),WOOD,bev=.01)
  R=rotm(0,-1.9,0); o=V(-.52,0,D/2+.05)
  for i in range(5): box(m,o+R@V(.10+i*.19,1.02,0),(.18,1.88,.045),plankv(0x3f7a70,r,.05),PAINT,R,bev=.012)
  for y in(.4,1.6): box(m,o+R@V(.48,y,.035),(.86,.11,.03),hexc(0x2f5c57),PAINT,R,bev=.01)
  n=len(props_a.LAMPS); window(m,V(0,2.98,D/2-.02),S_,.50,.46,r,1.); window(m,V(1.38,1.35,D/2-.02),S_,.62,.72,r,1.); window(m,V(-1.38,1.35,D/2-.02),S_,.62,.72,r,1.); window(m,V(W/2-.02,1.35,0),E,1.0,.85,r,1.); window(m,V(-W/2+.02,1.35,0),Wt,1.0,.85,r,1.); window(m,V(-1.30,1.35,-D/2-.035),Nn,.72,.85,r,1.); window(m,V(1.30,1.35,-D/2-.035),Nn,.72,.85,r,1.); frontdoor(m,D,r); window(m,V(0,2.98,-D/2-.035),Nn,.50,.46,r,1.); stonewall(m,V(.9,H+.7,-.6),.6,1.75,.6,r,None,(.30,.17),0x9a9184,.14,.03); box(m,(.9,H+2.5,-.6),(.74,.12,.74),hexc(0x8d8b86),STONE,bev=.03); del props_a.LAMPS[n:]
  return m
def frontdoor(m,D,r):
  """朝峡谷那面的正门：绿门、花环、门灯、三级石阶带扶手（翻过来以后台阶朝天，一眼看得出房子倒了）"""
  z=-D/2; 
  for i in range(5): box(m,(-.37+i*.185,1.03,z-.04),(.176,1.86,.05),plankv(0x5fa596,r,.05),PAINT,bev=.012)
  for y in(.45,1.6): box(m,(0,y,z-.075),(.88,.11,.03),hexc(0x2f5c57),PAINT,bev=.01)
  for a in(-1,1): box(m,(a*.52,1.03,z-.05),(.12,2.06,.13),wh,PAINT,bev=.014);
  box(m,(0,2.10,z-.05),(1.20,.14,.15),wh,PAINT,bev=.014); box(m,(0,2.28,z-.30),(1.42,.07,.66),hexc(RED),PAINT,rotm(.30,0,0),bev=.014)
  tube(m,[(.17*np.cos(t),1.42+.17*np.sin(t),z-.10) for t in np.linspace(0,6.283,17)],.045,hexc(0x4d8463),LEAF,6,0,False); [lathe(m,[(.003,-.022),(.024,0),(.003,.022)],hexc(0xd23a2a),FINE,6,(.17*np.cos(t),1.42+.17*np.sin(t),z-.145)) for t in np.linspace(.3,5.5,6)]
  for i in range(3): box(m,(0,.02-i*.17,z-.34-i*.26),(1.55,.16,.52),hexc(0x9aa5ae)*(1+r.normal()*.05),STONE,bev=.03)
  for a in(-1,1): box(m,(a*1.30,.80,z-.13),(.92,.17,.22),wh*.95,PAINT,bev=.02); [add_org(m,ROCKS[i%3],hexc(0x4d8463),LEAF,0,rotm(0,i,0),(a*1.30-.36+i*.12,.93,z-.13),.085) for i in range(7)]; [lathe(m,[(.004,-.03),(.030,0),(.004,.03)],hexc((0xd23a2a,0xf0b52a)[i%2]),FINE,6,(a*1.30-.30+i*.15,1.01,z-.17)) for i in range(5)]
def rig():
  m=Mesh(); r=rg(32); X=8.2
  # 两个人字架：一个在雪地边上，一个在崖顶
  def aframe(z,y0,h):
    for s in(-1,1): log(m,(X+s*1.15,y0-.3,z),(X+s*.20,h,z),.13,r,DARK,.25,True,10); mound(m,(X+s*1.12,y0-.02,z),.44,.16,int(z)%7+s+1)
    k=.45; log(m,(X-.95,y0+(h-y0)*k,z),(X+.95,y0+(h-y0)*k,z),.075,r,RAW,.5,True,8); [box(m,(X+s*.22,h-.12,z),(.16,.34,.34),hexc(0x59646c),IRON,rotm(0,0,s*.17),bev=.02) for s in(-1,1)]
  aframe(-19.9,Y1,6.05); aframe(-26.9,2.4,6.05)
  for s in(-1,1): box(m,(X+s*.13,6.22,-27.4),(.15,.26,16.4),hexc(DARK)*(1.05 if s>0 else .92),WOOD,bev=.025,snow=.5,grain=2)
  for z in np.arange(-34.8,-19.3,2.2): box(m,(X,6.38,z),(.52,.09,.20),hexc(0x59646c),IRON,bev=.015,snow=.5)
  for i in range(6): pillow(m,.40,2.2,.13,c=(X,6.36,-34+i*2.75),seed=i,nu=6,nv=12,lip=.03,droop=.02)
  # 高桅杆和拉索：长木梁才挑得出去
  log(m,(X,6.2,-26.9),(X,7.7,-26.9),.12,r,DARK,.2,True,10); lathe(m,[(.16,0),(.16,.07),(.05,.16),(.005,.19)],(1,1,1),SNOW,10,(X,7.7,-26.9)); hemp=hexc(0xb99a66)
  for z in(-34.9,-31.2,-20.0): [tube(m,[(X+s*.05,7.6,-26.9),(X+s*.16,6.36,z)],.022,hemp,WOOL,5,.2,False) for s in(-1,1)]
  # 滑轮和垂到两边的绳子
  for k,(rx,rz) in enumerate(((X-2.2,-17.2),(X+2.1,-16.9))):
    s=-1 if k==0 else 1; q=V(X+s*1.25,4.35,-19.55); box(m,(X+s*.85,4.42,-19.75),(1.1,.10,.12),hexc(DARK),WOOD,bev=.015,snow=.6); lathe3(m,q+V(0,0,.02),[(.15,-.05),(.15,-.03),(.11,-.02),(.11,.02),(.15,.03),(.15,.05),(.02,.055)],[hexc(0x59646c)]*7,14,IRON)
    g=V(rx,1.25,rz-.45); tube(m,[q+V(0,-.14,.02),g],.026,hemp,WOOL,6,.1,False); tube(m,[q+V(0,.15,0),V(X+s*.1,5.95,-19.9)],.024,hemp,WOOL,6,.1,False)
    [tube(m,[(rx+.23*k2*math.cos(a),1.24+.028*j,rz-.45+.23*k2*math.sin(a)) for a in np.linspace(0,6.283,15)],.024,hemp,WOOL,5,.2,False) for j,k2 in enumerate((1.,.92,.8))]
  # 试力气的木架：横梁、滑轮、有四道格子的木板
  x,z=X,-14.35
  for s in(-1,1): log(m,(x+s*.62,Y1-.2,z),(x+s*.62,Y1+2.25,z),.075,r,DARK,.2,True,9); mound(m,(x+s*.62,Y1-.01,z),.30,.12,s+5)
  box(m,(x,Y1+2.2,z),(1.62,.15,.17),hexc(RAW),WOOD,bev=.02,snow=.6); pillow(m,1.55,.16,.10,c=(x,Y1+2.27,z),seed=8,nu=14,nv=5,lip=.02); box(m,(x,Y1+1.12,z-.10),(.50,1.74,.05),hexc(0xe9dcbf),PAINT,bev=.012)
  for i in range(5): y=Y1+.42+i*.33; box(m,(x-.10,y,z-.070),(.26,.028,.02),hexc(0x7a4a2a),PAINT,bev=.004); 
  for i in range(4): y=Y1+.42+(i+.5)*.33; lathe3(m,(x-.18,y,z-.068),[(.052,0),(.052,.012),(0,.014)],[hexc([0xd23a2a,0xf0b52a,0x3f8f5a,0x3b7fb8][i])]*3,12)
  for y in(.55,1.75): box(m,(x,Y1+y,z-.165),(1.22,.075,.06),hexc(DARK),WOOD,bev=.012,snow=.3)
  for s in(-1,1): box(m,(x+s*.265,Y1+1.12,z-.07),(.045,1.80,.07),hexc(0xa8392c),PAINT,bev=.01)
  lathe3(m,(x,Y1+2.02,z+.02),[(.10,-.04),(.075,-.02),(.075,.02),(.10,.04),(.02,.045)],[hexc(0x59646c)]*5,12,IRON); tube(m,[(x+.075,Y1+2.0,z+.02),(x+.42,Y1+1.35,z+.42),(x+.46,Y1+.62,z+.50)],.018,hemp,WOOL,5,0,False)
  # 倒挂的小木屋
  h=hut(); flipz(m,h,(X,-1.0,-33.3)); pillow(m,3.3,2.7,.26,c=(X+.25,-.80,-33.2),seed=21,nu=22,nv=20,lip=.10,droop=.0,lump=.5); 
  for a,b in(((X-2.0,-.95,-31.6),(X-2.8,3.0,-27.4)),((X+2.0,-.95,-31.6),(X+2.7,2.0,-27.5)),((X-2.0,-.95,-34.9),(X-.12,6.1,-34.9)),((X+2.0,-.95,-34.9),(X+.12,6.1,-34.9))): chain(m,a,b)
  for q in((X-2.8,2.9,-27.2),(X+2.7,1.9,-27.3)): g=ROCKS[2]; add_org(m,g,hexc(0x7e8790),ROCK,.5,rotm(0,.7,0),q,.42); snowcap(m,g,.08,.45,rotm(0,.7,0),q,.42,seed=3)
  icicles(m,(X-2.4,-3.35,-31.05),(X+2.4,-3.35,-31.05),9,r,.10,.34); return cook(m,floor=None,n=14)
def basket():
  """站得下一个人的大藤篮：站的地方在 y=.1"""
  m=Mesh(); r=rg(33); c0=0xb98a4e; box(m,(0,.05,0),(1.04,.09,.94),hexc(RAW),WOOD,bev=.02)
  def ring(y,k): th=np.linspace(0,2*np.pi,25); e=2.8; return np.stack([.50*k*np.sign(np.cos(th))*np.abs(np.cos(th))**(2/e),np.full(25,y),.45*k*np.sign(np.sin(th))*np.abs(np.sin(th))**(2/e)],-1)
  for i in range(11): y=.10+i*.062; k=.94+.10*(i/10); tube(m,ring(y,k)*V(1,1,1)+V(0,.008*(-1)**i,0),.036,hexc(c0)*(1+.10*(-1)**i+r.normal()*.05),WOOD,6,.12,False)
  R=ring(0,1.)
  for i in range(0,24,2): p=R[i]; tube(m,[p*V(.97,1,.97)+V(0,.06,0),p*V(1.06,1,1.06)+V(0,.42,0),p*V(1.05,1,1.05)+V(0,.80,0)],.020,hexc(DARK),WOOD,5,.1,False)
  for y in(.80,.85): tube(m,ring(y,1.06),.042,hexc(0x9a6a38),WOOD,7,.35,False)
  hemp=hexc(0xb99a66); [tube(m,[(a*.49,.84,b*.44),(a*.30,1.75,b*.27),(0,2.60,0)],.020,hemp,WOOL,5,.1,False) for a in(-1,1) for b in(-1,1)]; lathe3(m,(0,2.60,0),[(.09,-.03),(.09,.03),(.03,.035)],[hexc(0x59646c)]*3,12,IRON); tube(m,[(.07*np.cos(a),2.66+.07*np.sin(a),0) for a in np.linspace(0,6.283,11)],.016,hexc(0x59646c),IRON,5,0,False); return cook(m,floor=0)
def sack():
  m=Mesh(); lathe(m,[(.02,-.24),(.17,-.23),(.225,-.12),(.215,.02),(.13,.14),(.06,.19),(.10,.26),(.085,.27)],hexc(0xcbb088),WOOL,16,wob=.05,rng=rg(5)); tube(m,[(.070*np.cos(a),.19,.070*np.sin(a)) for a in np.linspace(0,6.283,11)],.016,hexc(0xa8392c),WOOL,5,0,False); tube(m,[(0,.22,0),(0,1.70,0)],.016,hexc(0xb99a66),WOOL,5,0,False); return cook(m)
# ---------- 检修台、风口、雪堆里的东西、小风车 ----------
def deck():
  """架在水渠边的小木台（原点在台面）：木栏杆，一边是铺了雪的滑梯，一直滑到狐狸塔前面"""
  m=Mesh(); r=rg(34)
  for i in range(8): box(m,(-.82+i*.234,-.045,0),(.222,.07,1.5),plankv(RAW,r),WOOD,bev=.012,snow=.35)
  for a in(-1,1): box(m,(0,-.13,a*.62),(1.9,.12,.12),hexc(DARK),WOOD,bev=.015)
  for a,b in((-.88,-.70),(-.88,.70),(.88,-.70),(.88,.70)): log(m,(a,-4.25,b),(a,.78 if b<0 or a<0 else .20,b),.062,r,DARK,.1,True,8)
  for a in(-1,1): log(m,(a*.88,-3.6,-.70),(a*.88,-.5,.70),.036,r,RAW,.1,False,6)
  for y in(.40,.74): log(m,(-.88,y,-.70),(.88,y,-.70),.036,r,RAW,.4,False,7); log(m,(-.88,y,-.70),(-.88,y,.70),.036,r,RAW,.4,False,7)
  t=np.linspace(0,1,17); c=np.stack([.35+1.30*t,.02-2.85*(t*t*(3-2*t))*.98-.02,.72+6.0*t],-1); d=nz(np.gradient(c,axis=0)); s=nz(np.cross(np.broadcast_to(V(0,1,0),d.shape),d)); n=np.cross(d,s)
  u=np.array([-.52,-.50,-.42,-.22,0,.22,.42,.50,.52]); hh=np.array([-.10,.17,.20,.05,.02,.05,.20,.17,-.10]); P=c[:,None]+s[:,None]*u[None,:,None]+n[:,None]*hh[None,:,None]; grid(m,P,(1,1,1),SNOW,None,0,flip=False if np.dot(np.cross(P[1,4]-P[0,4],P[0,5]-P[0,4]),V(0,1,0))>0 else True)
  c=c.copy(); k_=ss(.80,1.,t)[:,None]; c[:,1]+=(k_*.16)[:,0]; n=nz(n*(1-k_)+V(0,1,0)*k_); s=nz(np.cross(n,d)*np.sign((np.cross(n,d)*s).sum(1))[:,None])
  for sg in(-1,1):                                         # 两边的红护板：外面一面、里面一面、白的上沿
    b=c+s*(sg*.53)+n*-.03; tp=c+s*(sg*.55)+n*.24; o=s*(sg*.055)
    for A_,B_,fl in((b+o,tp+o,sg<0),(b,tp,sg>0)): P=np.stack([A_,B_],1); f_=np.dot(np.cross(P[1,0]-P[0,0],P[0,1]-P[0,0]),s[0]*sg)>0; grid(m,P,(hexc(RED)*1.12)[None,None]*np.where((np.arange(17)//2)%2,1.10,.86)[:,None,None]*np.ones((1,2,1)),PAINT,None,0,flip=(not f_) if B_ is not tp else f_)
    tube(m,tp+o*.5+n*.02,.048,hexc(0xf1ece0),PAINT,7,.25)
    tube(m,b+o*.6+n*-.045,.050,hexc(DARK)*1.15,WOOD,6,0)      # 护板薄一点，底下露出一根木梁，隔一段一根立档
    for j in range(1,16,2): log(m,b[j]+o[j]*1.25+n[j]*-.07,tp[j]+o[j]*1.25+n[j]*-.01,.026,r,DARK,0,False,5)
  ice=c+n*.034; P=np.stack([ice+s*u_ for u_ in(-.24,-.12,0,.12,.24)],1); up=np.cross(P[1,2]-P[0,2],P[0,3]-P[0,2])[1]>0; grid(m,P,hexc(0xa9d3ec),ICE,None,.12,flip=not up)
  i=8; [log(m,c[i]+V(0,-.10,0)+s[i]*a*.46,V(*(c[i]+s[i]*a*.62))*V(1,0,1)+V(0,-4.25,0),.075,r,DARK,.1,False,8) for a in(-1,1)]; log(m,c[i]+V(0,-.16,0)-s[i]*.62,c[i]+V(0,-.16,0)+s[i]*.62,.06,r,RAW,.3,True,8)
  pillow(m,.62,.95,.09,c=(-.48,-.012,-.18),seed=4,nu=9,nv=10,lip=.02); [lathe(m,[(.075,0),(.06,.05),(.01,.09)],(1,1,1),SNOW,9,(a,.77,b_)) for a,b_ in((-.88,-.70),(-.88,.70),(.88,-.70))]; [mound(m,(a,-4.24,b_),.30,.13,int(abs(a*5+b_*3))+1) for a in(-.88,.88) for b_ in(-.70,.70)]; [mound(m,V(*(c[8]+s[8]*a*.62))*V(1,0,1)+V(0,-4.24,0),.30,.13,3) for a in(-1,1)]
  return cook(m,n=14)
def vent():
  m=Mesh(); r=rg(35)
  for i in range(10): a=i*.6283; box(m,(.64*math.cos(a),.02,.64*math.sin(a)),(.20,.16,.37),hexc(0x8b97a1)*(1+r.normal()*.08),STONE,rotm(0,-a,0),bev=.03,snow=.25,jit=.008,rng=r)
  lathe(m,[(.56,-.02),(.0,-.03)],hexc(0x15222c),IRON,18); [box(m,(x,.055,0),(.035,.03,2*math.sqrt(max(.01,.56**2-x*x))),hexc(0x59646c),IRON,bev=.006) for x in np.linspace(-.42,.42,6)]; box(m,(0,.05,0),(1.1,.03,.04),hexc(0x59646c),IRON,bev=.006); return cook(m,floor=0)
def hare():
  g=blobs([((0,.17,0),(.17,.155,.24)),((0,.15,.20),(.115,.105,.12)),((.06,.10,-.10),(.10,.10,.13)),((-.06,.10,-.10),(.10,.10,.13)),((0,.15,-.24),.05),((.05,.05,.22),(.035,.03,.07)),((-.05,.05,.22),(.035,.03,.07))],.022,4,.35); m=Mesh(); add_org(m,g,lambda P,N:hexc(0xe9e2d8)*(.82+.22*ss(.02,.26,P[:,1]))[:,None],WOOL,0)
  for s in(-1,1):                                          # 睡着了，耳朵贴在背上
    c=[V(s*.045,.235,.175),V(s*.062,.300,.100),V(s*.078,.330,.0),V(s*.088,.318,-.100),V(s*.090,.290,-.170)]; tube(m,c,[.022,.034,.038,.030,.010],hexc(0xf4efe6),WOOL,8,0,True); tube(m,[q+V(s*.014,.016,0) for q in c[1:4]],[.012,.018,.012],hexc(0xdfb6ac),WOOL,6,0,True); tube(m,[(s*.062,.175,.288),(s*.080,.168,.272),(s*.096,.172,.250)],.0055,hexc(0x3a2c28),FINE,4,0,False)
  lathe(m,[(.002,-.012),(.014,0),(.002,.012)],hexc(0xd98f8a),FINE,6,(0,.155,.322)); return cook(m,floor=0)
def hat():
  m=Mesh(); lathe(m,[(.52,.030),(.50,.012),(.34,.040),(.285,.075),(.275,.24),(.25,.33),(.13,.36),(.0,.335)],hexc(0x5b4a5e),WOOL,24,wob=.03,rng=rg(6)); tube(m,[(.288*np.cos(a),.095+.012*np.sin(a*2),.288*np.sin(a)) for a in np.linspace(0,6.283,25)],.030,hexc(0xa8392c),WOOL,6,.1,False); mound(m,(.10,.33,.03),.16,.05,3); [box(m,(.22*math.cos(a),.18,.22*math.sin(a)),(.10,.09,.10),hexc(0x8a6a4a),WOOL,rotm(0,-a,0),bev=.02) for a in(.6,)]; return cook(m,floor=0)
def cone():
  m=Mesh(); r=rg(7); lathe(m,[(.02,0),(.085,.05),(.095,.12),(.06,.22),(.01,.28)],hexc(0x5d3b22),WOOD,10)
  for k in range(9):
    for j in range(8): a=j*.785+k*.42; y=.035+k*.027; R=.092*math.sin(math.pi*min(1,(k+1.6)/11)); box(m,(R*math.cos(a),y,R*math.sin(a)),(.032,.016,.045),hexc(0x8a5a34)*(1+r.normal()*.1),WOOD,rotm(0,-a,.55),bev=.005,snow=.15)
  R=rotm(0,.5,1.25); n=Mesh(); n.join(m,R,(0,.10,0)); return cook(n,floor=0)
def stick():
  m=Mesh(); tube(m,[(0,-.44,0),(0,.02,0)],.0105,hexc(RAW),WOOD,7); lathe(m,[(.002,-.46),(.014,-.44),(.002,-.42)],hexc(0xa8392c),PAINT,7); return cook(m)
def wheel():
  """四片彩色叶子的小风车（圆心在原点，朝 +z）"""
  m=Mesh(); cs=(0xd23a2a,0xf0b52a,0x3f8f5a,0x3b7fb8)
  for k in range(4):
    a=k*np.pi/2; e=lambda q:V(np.cos(a+q),np.sin(a+q),0); c0=V(0,0,.010); p1=e(0)*.185; p2=e(.80)*.150+V(0,0,.004); p3=e(.42)*.085+V(0,0,.050); col=hexc(cs[k])
    for sd in(1,-1): P=np.array([[c0,p1],[p3*.6+c0*.4,p2],[c0+V(0,0,.02),p3+V(0,0,.01)]])+V(0,0,sd*.0015); grid(m,P,np.array([[col*.8,col*.8],[col,col]]).repeat(2,0)[:3] if False else np.broadcast_to(col*(1 if sd>0 else .75),(3,2,3)),PAINT,None,0,flip=sd<0)
  lathe3(m,(0,0,.030),[(.022,0),(.018,.012),(0,.016)],[hexc(GOLD)]*3,8,IRON); return cook(m)
def post():
  """路边小灯：灯泡的位置在 y=1.17（灯泡和光晕在游戏里画，亮不亮由玩法定）"""
  m=Mesh(); r=rg(36); ir=hexc(0x3c444b); tube(m,[(0,-.25,0),(.012,.5,0),(0,1.0,0)],[.060,.054,.046],hexc(DARK),WOOD,8,.4); box(m,(0,1.02,0),(.25,.035,.25),ir,IRON,bev=.008); box(m,(0,1.35,0),(.27,.03,.27),ir,IRON,bev=.008); lathe(m,[(.17,1.36),(.11,1.43),(.03,1.48),(.022,1.52)],ir,IRON,4); pillow(m,.24,.24,.07,c=(0,1.42,0),nu=6,nv=6,lip=.02)
  for a in(-1,1):
    for b in(-1,1): box(m,(a*.105,1.185,b*.105),(.020,.33,.020),ir,IRON,bev=.004)
  mound(m,(0,0,0),.36,.15,4); m.ao=np.ones(len(m.arrays()[0]),np.float32); return cook(m,floor=0)
# ---------- 倒过来的屋子（原点在脚下的地板中间；脚下是以前的天花板）----------
CWD,CHT=.44,.29; CAB=((3,3,-1.85),(4,3,1.35))
def drawer():
  m=Mesh(); w,h=CWD-.05,CHT-.05; c=hexc(0xd6ab6e); box(m,(0,0,.125),(w,h,.035),c,WOOD,bev=.010); box(m,(0,0,.145),(w-.09,h-.09,.012),c*1.08,WOOD,bev=.006)
  for s in(-1,1): box(m,(s*(w/2-.02),0,-.02),(.018,h-.05,.26),c*.8,WOOD,bev=.004)
  box(m,(0,-h/2+.03,-.02),(w-.04,.015,.26),c*.7,WOOD,bev=.003); box(m,(0,0,-.14),(w-.04,h-.05,.015),c*.7,WOOD,bev=.003); lathe3(m,(0,0,.150),[(.012,0),(.010,.014),(.024,.022),(.026,.034),(.014,.044),(0,.046)],[hexc(0x7a3a22)]*6,10); cook(m,lamps=((1.2,.3,2.6,1.6),)); m.sunv[:]=0; m.ao[:]=m.ao*.85; return m
def crate():
  m=Mesh(); c=hexc(0x8a5a34); box(m,(0,0,0),(.32,.15,.21),c,WOOD,bev=.012); box(m,(0,.085,0),(.335,.045,.225),c*1.15,WOOD,bev=.014); [box(m,(s*.10,.01,.0),(.026,.19,.235),hexc(GOLD),IRON,bev=.005) for s in(-1,1)]; box(m,(0,.04,.115),(.05,.06,.02),hexc(GOLD),IRON,bev=.006); cook(m,lamps=((1.2,.3,2.6,1.6),)); m.sunv[:]=0; return m
def chair(r,col=0xa8392c):
  m=Mesh(); box(m,(0,.43,0),(.42,.045,.40),plankv(col,r,.04),PAINT,bev=.014); [box(m,(a*.17,.21,b*.16),(.045,.43,.045),plankv(RAW,r),WOOD,bev=.010) for a in(-1,1) for b in(-1,1)]; [box(m,(a*.18,.68,-.18),(.045,.52,.04),plankv(RAW,r),WOOD,bev=.010) for a in(-1,1)]; [box(m,(0,y,-.18),(.40,.075,.03),plankv(col,r,.04),PAINT,bev=.010) for y in(.66,.82,.93)]; return m
def logwall(m,a,b,h,r,col=0xd2ab78,holes=()):
  """从里面看的原木墙：a→b 沿墙走，朝左手边鼓。只有里面一面，镜头在外面就看得穿"""
  a,b=V(a[0],0,a[1]),V(b[0],0,b[1]); L=np.linalg.norm(b-a); d=(b-a)/L; n=V(-d[2],0,d[0]); R=.125; k=int(round(h/(2*R))); R=h/(2*k); nu=max(2,int(L/.13)); u=np.linspace(0,L,nu+1)
  for j in range(k):
    th=np.linspace(-1.25,1.25,6); c=plankv(col if j<k*.62 else 0x5f938c,r,.06)*(1+.08*(j%2)); P=np.stack([a+d*x+n*(np.cos(th)*R*.62)[:,None]+V(0,1,0)*((j+.5)*2*R+np.sin(th)/math.sin(1.25)*R)[:,None] for x in u]); fl=np.dot(np.cross(P[1,3]-P[0,3],P[0,4]-P[0,3]),n)>0; grid(m,P,np.asarray(c)[None,None]*np.interp(np.abs(th),[0,.80,1.25],[1.,.95,.50])[None,:,None]*np.ones((len(u),1,1)),WOOD,np.stack(np.broadcast_arrays(u[:,None],th[None]*R),-1).reshape(-1,2)/SCALE[WOOD]+r.random(2),0,flip=not fl)
def cup(m,p,k,c,r):
  q=Mesh(); lathe(q,[(.0,.0),(.034,.0),(.040,.012),(.044,.085),(.047,.092),(.040,.092),(.036,.02),(.0,.015)],hexc(c),PAINT,14); lathe(q,[(.0445,.030),(.0455,.046)],wh,PAINT,14); tube(q,[(.043+.028*math.sin(t),.050+.026*math.cos(t),0) for t in np.linspace(0,math.pi,8)],.0065,hexc(c),PAINT,5,0,False); m.join(q,rotm(0,r.uniform(-.7,.7)+1.2,0),p,k)
def room():
  m=Mesh(); r=rg(37); hx,hz,hy=3.6,3.0,3.4; J=lambda o,p,R=None:m.join(o,R if R is not None else np.eye(3),p)
  # 脚下：以前的天花板。头顶：以前的地板
  for i in range(24): x=-hx+(i+.5)*2*hx/24; c=plankv(0x7d5a3c,r,.16); edge=np.array([.56,.95,1.,1.,.95,.56])[None,:,None]*np.ones((27,1,1)); quad(m,(x+.15,0,hz),(x+.15,0,-hz),(x-.15,0,-hz),(x-.15,0,hz),c*edge,WOOD,26,5); quad(m,(x-.146,hy,-hz),(x+.146,hy,-hz),(x+.146,hy,hz),(x-.146,hy,hz),plankv(0x6f4c33,r,.09),WOOD,1,12)
  for z in(-1.9,0.,1.9): box(m,(0,.02,z),(2*hx,.10,.16),hexc(0x6b4c35),WOOD,bev=.02,grain=0)
  logwall(m,(-hx,-hz),(hx,-hz),hy,r); logwall(m,(hx,hz),(-hx,hz),hy,r); logwall(m,(-hx,hz),(-hx,-hz),hy,r); logwall(m,(hx,-hz),(hx,hz),hy,r)
  for a in(-1,1):
    for b in(-1,1): box(m,(a*(hx-.05),hy/2,b*(hz-.05)),(.16,hy,.16),hexc(0x6b4c35),WOOD,bev=.02)
  for a_,b_,sz in(((0,2.115,-hz+.12),0,(2*hx,.13,.07)),((0,2.115,hz-.12),0,(2*hx,.13,.07)),((-hx+.12,2.115,0),0,(.07,.13,2*hz)),((hx-.12,2.115,0),0,(.07,.13,2*hz))): box(m,a_,sz,hexc(0x8a5a36),WOOD,bev=.012)      # 以前的墙裙压条
  # 头顶的家具
  T=Mesh(); table(T,(0,0,0),1.7,.95,.76,r,0x9a7350); lathe(T,[(.0,.77),(.16,.77),(.19,.80),(.17,.80),(.14,.785),(.0,.782)],hexc(0x3b7fb8),PAINT,18); flipz(m,T,(.2,hy,.35))
  for x,z,a,c in((-.95,.25,1.5,0xa8392c),(1.35,.5,-1.6,0x3b6f96),(.15,1.25,3.1,0x3f7a70),(.4,-.75,.1,0xd9a441)): q=chair(r,c); m.join(q,rotm(0,a,0)@rotm(0,0,math.pi),(x,hy,z))
  for R0,c,y in((1.55,0xa8392c,hy-.012),(1.36,0xf0e2c4,hy-.018),(1.18,0x3b6f96,hy-.024),(.62,0xf0e2c4,hy-.030),(.46,0xa8392c,hy-.036)): th=np.linspace(0,6.2832,41); P=np.stack([np.stack([.2+k*R0*np.cos(th)*1.15,np.full(41,y),.35+k*R0*np.sin(th)],-1) for k in(0.,1.)]); fl=np.cross(P[1,0]-P[0,0],P[1,1]-P[1,0])[1]>0; grid(m,P,hexc(c),WOOL,None,0,flip=bool(fl)); 
  B=Mesh(); box(B,(0,.24,0),(2.0,.12,.95),hexc(RAW),WOOD,bev=.02); box(B,(0,.40,0),(1.9,.24,.90),hexc(0xeae0cc),WOOL,bev=.09); box(B,(.25,.46,0),(1.45,.20,.98),hexc(0x3b6f96),WOOL,bev=.08); box(B,(-.72,.56,0),(.42,.16,.70),wh,WOOL,bev=.07); [box(B,(s*1.0,.34,0),(.08,.62,1.0),hexc(0xd9a441),PAINT,bev=.02) for s in(-1,1)]; [box(B,(.25-.5+i*.25,.565,0),(.10,.02,.96),hexc((0xf0e2c4,0xc8402c)[i%2]),WOOL,bev=.006) for i in range(5)]; flipz(m,B,(-2.45,hy,2.25))
  # 炉子也在头顶，烟囱管一直通到脚下的屋顶
  F=Mesh(); box(F,(0,.42,0),(.62,.62,.52),hexc(0x3a4046),IRON,bev=.04); box(F,(0,.40,.27),(.34,.30,.03),hexc(0x59646c),IRON,bev=.02); [box(F,(a*.24,.06,b*.18),(.06,.14,.06),hexc(0x3a4046),IRON,bev=.01) for a in(-1,1) for b in(-1,1)]; flipz(m,F,(-3.1,hy,-2.45)); tube(m,[(-3.1,hy-.72,-2.45),(-3.1,0,-2.45)],.095,hexc(0x4a5258),IRON,12,0,False); [lathe(m,[(.105,y-.03),(.115,y),(.105,y+.03)],hexc(0x6b757c),IRON,12,(-3.1,0,-2.45)) for y in(.06,1.0,1.9)]
  # 从地上往上长的灯
  ir=hexc(0x3c444b); lx,lz=0.,.5; lathe(m,[(.17,.0),(.17,.03),(.06,.05),(.026,.09)],ir,IRON,16,(lx,.02,lz)); tube(m,[(lx,.06,lz),(lx,.92,lz)],.020,ir,IRON,8,0,False); [tube(m,[(lx+.030*math.cos(a+k*.9),.10+k*.10,lz+.030*math.sin(a+k*.9)) for k in range(8)],.007,ir,IRON,4,0,False) for a in(0,3.14)]
  lathe(m,[(.03,.90),(.15,.94),(.16,.965),(.05,.97)],ir,IRON,14,(lx,0,lz)); lathe(m,[(.105,.975),(.125,1.06),(.115,1.17),(.07,1.23),(.0,1.24)],hexc(0xffd08a)*1.15,EMIT,16,(lx,0,lz)); [tube(m,[(lx+.13*math.cos(a),.96,lz+.13*math.sin(a)),(lx+.14*math.cos(a),1.10,lz+.14*math.sin(a)),(lx+.05*math.cos(a),1.27,lz+.05*math.sin(a))],.007,ir,IRON,4,0,False) for a in np.arange(6)*1.047]
  # 两个柜子（翻过来了：柜脚朝上，顶上的花边朝下）
  for k,(n,mm,cx) in enumerate(CAB):
    c=hexc((0x3f7a70,0x3b6f96)[k]); w,h=n*CWD,mm*CHT; cy=1.16; z0=-2.66
    box(m,(cx,cy,z0-.16),(w+.04,h+.04,.02),hexc(0x3a261a),WOOD,bev=.004)
    for s in(-1,1): box(m,(cx+s*(w/2+.045),cy,z0-.06),(.09,h+.18,.42),c,PAINT,bev=.014); box(m,(cx,cy+s*(h/2+.045),z0-.06),(w+.02,.09,.42),c,PAINT,bev=.014)
    for i in range(1,n): box(m,(cx-w/2+i*CWD,cy,z0-.05),(.045,h,.34),c*.9,PAINT,bev=.006)
    for j in range(1,mm): box(m,(cx,cy-h/2+j*CHT,z0-.05),(w,.045,.34),c*.9,PAINT,bev=.006)
    box(m,(cx,cy-h/2-.13,z0-.04),(w+.28,.08,.50),c*1.12,PAINT,bev=.02); box(m,(cx,cy-h/2-.19,z0+.02),(w+.10,.05,.38),wh,PAINT,bev=.015)
    [lathe(m,[(.045,0),(.05,.05),(.03,.10),(.035,.17),(.02,.20)],c*.85,PAINT,10,(cx+s*(w/2-.06),cy+h/2+.09,z0+q)) for s in(-1,1) for q in(-.10,.06)]
    for s in(-1,1): box(m,(cx+s*(w/2-.18),cy-h/2-.30,z0-.12),(.09,.24,.30),hexc(0x6b4c35),WOOD,rotm(.5,0,0),bev=.015)      # 墙上的托架
    for s in(-1,1):                                         # 漆在两边的小花
      for t in range(3): y=cy+(t-1)*.30; [lathe3(m,(cx+s*(w/2+.045)+.018*math.cos(a),y+.018*math.sin(a),z0+.151),[(.012,0),(0,.004)],[hexc(0xf0b52a)]*2,6) for a in np.arange(5)*1.2566]
    P=(cx-w/2-.36,1.55,z0-.12) if k else (cx+w/2+.32,1.60,z0-.12); box(m,P,(.27,.33,.008),hexc(0xf6ecd2),FINE,rotm(0,0,.05*(1-2*k)),bev=.002); box(m,(P[0],P[1]+.155,P[2]+.010),(.03,.03,.02),hexc(0xb7352a),PAINT,bev=.006); box(m,(P[0],P[1]-.01,P[2]+.007),(.15,.12,.004),hexc(0x8a6446),FINE,rotm(0,0,.05*(1-2*k)),bev=.001); box(m,(P[0]+.02,P[1]+.02,P[2]+.011),(.03,.03,.003),hexc(0xe8862a),FINE,bev=.001)
  # 左边墙：杯架（八个小的、一个大的）、挂钩（八个小的、一个大的）
  X=-hx+.12
  for y in(1.05,1.62): box(m,(X+.10,y,.30),(.26,.045,2.5),hexc(RAW),WOOD,bev=.012,grain=2)
  for z in(-.95,.30,1.55): box(m,(X+.10,1.33,z),(.24,.62,.04),hexc(DARK),WOOD,bev=.012)
  cc=(0xa8392c,0xf0b52a,0x3f8f5a,0x3b7fb8,0xd98f8a,0x7a5a9a,0xe8862a,0x59a5a0)
  for i in range(8): cup(m,(X+.12,1.072,-.80+i*.262+(.06 if i>3 else 0)),1.75,cc[i],r)
  cup(m,(X+.13,1.642,1.22),4.4,0x8b97a1,r)
  for i in range(8): z=-.86+i*.235; box(m,(X+.115,1.785,z),(.035,.26,.12),hexc(cc[i]),WOOL,rotm(0,0,.04*(-1)**i),bev=.014); box(m,(X+.115,1.68,z),(.037,.035,.124),wh,WOOL,bev=.008); box(m,(X+.02,1.995,z),(.03,.10,.07),hexc(0xf0e2c4),WOOD,bev=.008); tube(m,[(X+.03,1.975,z),(X+.10,1.965,z),(X+.115,2.005,z)],.009,ir,IRON,5); box(m,(X+.035,2.035,z),(.012,.03,.04),hexc(cc[i]),PAINT,bev=.004)
  # 大挂钩上的大围巾：对折挂着，有褶子、有条纹、下面一排流苏（原来是一块平板，像扁扁的水壶）
  for q_,(oz,yb,ph) in enumerate(((-.05,.98,0.),(.07,1.10,1.7))):
    nv,nu=20,19; v_=np.linspace(0,1,nv)[:,None]; u_=np.linspace(-1,1,nu)[None]; hw=.075+.115*np.clip(v_*3.2,0,1)**.7; Z=2.05+oz*np.clip(v_*2,0,1)+u_*hw; fold=(.012+.030*np.clip(v_*2.4,0,1))*np.cos(u_*7.5+ph+v_*1.1); Xf=X+.30-.10*q_+.035*(1-u_**2)*1.2+fold; Y=1.99-(1.99-yb)*v_+.012*np.cos(u_*5+ph)*v_; P=np.stack(np.broadcast_arrays(Xf,Y,Z),-1)
    st=v_[:,0]; col=np.array([hexc(0x8a4560) if not(.62<t<.68 or .74<t<.80 or .90<t<.96) else hexc(0xf0e2c4) for t in st])[:,None]*(.80+.32*np.clip(fold/.042*.5+.5,0,1))[...,None]; [grid(m,P-V(sd*.012,0,0),col,WOOL,np.stack(np.broadcast_arrays(Z,Y),-1).reshape(-1,2)/SCALE[WOOL],0,flip=bool(sd)) for sd in(0,1)]
    for i in range(1,nu,2): p=P[-1,i]; tube(m,[p,p+V(.006*(-1)**(i//2),-.05,.004),p+V(0,-.10,0)],.0085,hexc((0x8a4560,0xf0e2c4)[i//2%2]),WOOL,4)
  box(m,(X+.03,1.93,2.05),(.05,.24,.16),hexc(0xf0e2c4),WOOD,bev=.015); tube(m,[(X+.05,1.91,2.05),(X+.24,1.87,2.05),(X+.30,2.01,2.05)],.030,ir,IRON,8); box(m,(X+.05,2.02,2.05),(.02,.05,.10),hexc(0x8b97a1),PAINT,bev=.006)
  # 右边墙：上下颠倒的门（开着，外面亮）和窗
  X=hx-.10; box(m,(X,1.12,.9),(.05,1.86,.98),hexc(0xffe2b4)*.34,EMIT,bev=.004)
  for s in(-1,1): box(m,(X-.02,1.14,.9+s*.55),(.14,2.02,.12),wh*.95,PAINT,bev=.014)
  box(m,(X-.02,.12,.9),(.16,.14,1.24),wh*.95,PAINT,bev=.014); box(m,(X-.02,2.12,.9),(.16,.10,1.24),hexc(DARK),WOOD,bev=.014); R=rotm(0,-.55,0); o=V(X-.06,0,1.45)
  for i in range(5): box(m,o+R@V(-.05,1.13,.10+i*.185),(.045,1.82,.175),plankv(0x3f7a70,r,.05),PAINT,R,bev=.012)
  for y in(.62,1.66): box(m,o+R@V(-.09,y,.47),(.03,.11,.84),hexc(0x2f5c57),PAINT,R,bev=.01)
  box(m,(X,1.75,-1.35),(.04,.80,.86),hexc(0xbfdcf0)*.42,EMIT,bev=.004)
  for s in(-1,1): box(m,(X-.03,1.75,-1.35+s*.46),(.10,.98,.09),wh,PAINT,bev=.012); box(m,(X-.03,1.75+s*.44,-1.35),(.10,.09,1.0),wh,PAINT,bev=.012)
  box(m,(X-.03,1.75,-1.35),(.05,.82,.04),wh,PAINT,bev=.006); box(m,(X-.03,1.75,-1.35),(.05,.04,.86),wh,PAINT,bev=.006)
  # 墙脚一圈深色踢脚；以前的窗（倒着的，外面是雪天的蓝）；倒挂的挂毯和画；墙边堆的柴、桶、靴子
  for a_,sz in(((0,.10,-hz+.13),(2*hx,.20,.07)),((0,.10,hz-.13),(2*hx,.20,.07)),((-hx+.13,.10,0),(.07,.20,2*hz)),((hx-.13,.10,-1.4),(.07,.20,3.0))): box(m,a_,sz,hexc(0x4a3020),WOOD,bev=.014)
  def win(c,sd,w=.86,h=.80):      # sd: 0 = 后墙（朝 +z），1 = 左墙（朝 +x）
    R=np.eye(3) if sd==0 else rotm(0,math.pi/2,0); G=lambda p,s,col,lay=PAINT,b=.012: box(m,V(*c)+R@V(*p),s,col,lay,R,bev=b); G((0,0,0),(w,h,.03),hexc(0x3f8fd0)*1.25,PAINT,.004); G((0,-h*.33,.018),(w,h*.34,.006),hexc(0xcfe6f8)*1.35,PAINT,.002); [box(m,V(*c)+R@V(x,y,.017),(k,k,.006),hexc(0x1f5a4a),PAINT,R@rotm(0,0,math.pi/4),bev=.002) for x,q in((-w*.26,1.),(w*.20,.78),(w*.36,.55)) for y,k in((-h*.12,.17*q),(-h*.12+.09*q,.13*q),(-h*.12+.17*q,.085*q))]
    for s in(-1,1): G((s*(w/2+.03),0,.03),(.09,h+.16,.09),wh); G((0,s*(h/2+.03),.03),(w+.16,.09,.09),wh)
    G((0,0,.03),(.04,h,.05),wh); G((0,0,.03),(w,.04,.05),wh); G((0,h/2+.13,.07),(w+.30,.05,.20),hexc(0x6b4c35),WOOD); [G((s*(w/2+.17),-.02,.05),(.20,h+.10,.05),hexc(0xc8402c),WOOL,.02) for s in(-1,1)]
  win((-hx+.13,2.72,-.95),1); win((.35,2.76,-hz+.13),0,1.0,.78)
  def rug(c,sd,w,h,cs):
    R=np.eye(3) if sd==0 else rotm(0,math.pi/2,0); G=lambda p,s,col,lay=WOOL,b=.008: box(m,V(*c)+R@V(*p),s,col,lay,R,bev=b); G((0,0,0),(w,h,.025),hexc(cs[0]))
    for s in(-1,1): G((0,s*h*.36,.014),(w*.98,h*.07,.012),hexc(cs[1])); G((0,s*h*.25,.014),(w*.98,h*.045,.012),hexc(cs[2])); G((0,s*(h/2+.03),.01),(w+.12,.04,.05),hexc(0x6b4c35),WOOD)
    for k in range(5): x=(k-2)*w*.185; [G((x+dx*.045,dy*.045,.016),(.036,.036,.012),hexc(cs[1+(abs(dx)+abs(dy))%2]),WOOL,.003) for dx in(-1,0,1) for dy in(-1,0,1)]
  rug((-hx+.14,2.70,1.05),1,1.05,.72,(0xa8392c,0xf0e2c4,0x3b6f96)); rug((-1.75,2.76,-hz+.14),0,.95,.66,(0x3b6f96,0xf0e2c4,0xd9a441))
  for i in range(11): k=i if i<5 else i-5 if i<9 else i-9; j=0 if i<5 else 1 if i<9 else 2; tube(m,[(-1.98+k*.155+j*.075,.075+j*.125,-hz+.16),(-1.98+k*.155+j*.075+r.normal()*.01,.075+j*.125,-hz+.52)],.070,plankv(0x7a5a40,r,.15),WOOD,9,0,True)
  lathe(m,[(.0,.02),(.15,.02),(.19,.32),(.195,.34),(.17,.34),(.14,.06),(.0,.05)],hexc(0x9a7350),WOOD,18,(-.88,0,-hz+.40)); [lathe(m,[(.158+.12*(y-.05)*1.1,y-.018),(.166+.12*(y-.05)*1.1,y),(.158+.12*(y-.05)*1.1,y+.018)],hexc(0x59646c),IRON,18,(-.88,0,-hz+.40)) for y in(.09,.26)]; [tube(m,[(-.92+k*.05,.10,-hz+.38+.03*(k%2)),(-.98+k*.09,.62+.05*(k%3),-hz+.30)],.012,hexc(0x8a6240),WOOD,5) for k in range(4)]
  for i,(cz,cc_) in enumerate(((-.62,0xa8392c),(-.36,0xa8392c),(.18,0x3f7a70),(.40,0x3f7a70))): box(m,(X+.30,.07,cz),(.27,.09,.11),hexc(cc_),PAINT,bev=.035); lathe(m,[(.055,.06),(.062,.14),(.060,.27),(.068,.29),(.068,.31),(.045,.31),(.04,.10)],hexc(cc_),PAINT,12,(X+.22,0,cz)); lathe(m,[(.069,.285),(.076,.30),(.069,.32)],wh,WOOL,12,(X+.22,0,cz))
  # 掉到脚下的东西：书、木球、垫子、小板凳
  for i in range(4): box(m,(2.75,.05+i*.062,2.45),(.34-.02*i,.055,.25),hexc([0xa8392c,0x3b6f96,0xd9a441,0x3f7a70][i]),WOOL,rotm(0,.3*i-.4,0),bev=.008); 
  box(m,(1.7,.13,2.5),(.58,.22,.50),hexc(0xd98f5a),WOOL,rotm(.1,.4,0),bev=.09); lathe(m,[(.12*math.sqrt(max(0,1-t*t)),.12+.12*t) for t in np.linspace(-1,1,11)],hexc(0xc8402c),PAINT,16,(-1.2,0,2.3)); q=chair(r,0x8a6446); m.join(q,rotm(1.57,.9,0),(-2.2,.24,-.9)) if False else None
  L=((lx,1.32,lz,7.2),(-2.7,.75,-2.3,.0)); cook(m,L,n=16,far=1.1); m.ao=np.clip(m.ao,.03,1)**1.45*.50; m.lampv=m.lampv*(.35+.65*np.clip(m.ao/.40,0,1))
  # 从门和窗照进来的天光：地上两块斜斜的亮斑，越往里越淡
  P,N=m.arrays()[:2]; def_=lambda x0,x1,z0,z1,k:ss(x0-.16,x0+.16,P[:,0])*(1-ss(x1-.05,x1+.12,P[:,0]))*ss(z0-.10,z0+.10,P[:,2]+k*(hx-P[:,0]))*(1-ss(z1-.10,z1+.10,P[:,2]+k*(hx-P[:,0])))*(P[:,1]<.4)*(N[:,1]>.5)
  m.sunv=np.clip(.8*def_(2.0,3.7,.42,1.38,.10)*ss(1.7,3.4,P[:,0]),0,1).astype(np.float32); return m
def ice():
  """冻住水车下半圈的冰：几大块透明的冰，底下挂着冰柱（原点在碎片的位置）"""
  m=Mesh(); m.ice=Mesh(); r=rg(38)
  for i,(p,k) in enumerate((((-.06,.02,0),(.24,.27,.27)),((.20,.0,.0),(.24,.40,.42)),((-.06,-.40,.44),(.24,.20,.22)),((.02,-.36,.18),(.36,.30,.36)),((-.03,-.34,-.36),(.36,.32,.34)),((.16,.10,-.34),(.24,.30,.26)),((.18,.08,.36),(.22,.26,.24)))):
    P,N,F=rock_mesh(170+i,k,700,.0,15,.05,5)
    if i==0: continue      # 包着碎片的那块透明冰像玻璃片，不要了：碎片直接嵌在冰窝里（哈气化掉的是 ch6_side.ts 里整个冰窝）
    else: c=hexc(0x86c3ea)*(.80+.55*ss(-.3,.6,N[:,1]))[:,None]; m.add(P*(.80 if p[0]<0 else 1.)+V(*p)-(V(-.02,.16,0) if p[0]<0 else 0),N,P[:,[0,2]]/SCALE[ICE],F,c,ICE,.10+.35*ss(.4,.9,N[:,1]))
  icicles(m,(-.30,-.40,-.60),(-.30,-.44,.50),10,r,.12,.42); pillow(m,.34,.42,.10,rotm(0,0,.1),(.06,.34,.02),seed=6,nu=8,nv=9,lip=.03); return cook(m)
def sheath():
  """水车上冻住的水：从木槽口落到轮顶，顺着外圈的叶板往下淌，越往下越厚，到底和石座、雪地冻成一块（章节坐标；冰窝化开以后它还在）"""
  m=Mesh(); r=rg(46); f=noise2(23,3); g2=noise2(61,3); x0,y0,z0=8.5,1.35,43.; ns,nt=120,20; s=np.linspace(0,1,ns); a=1.80-3.75*s; th=np.linspace(0,2*np.pi,nt+1)[::-1]
  hw=np.interp(s,[0,.12,.45,.75,1],[.16,.30,.36,.46,.34])*(1+.16*f(s*5,s*0+1)); tk=np.interp(s,[0,.10,.40,.70,.94,1],[.05,.09,.13,.24,.20,.04]); pd=np.abs(np.sin(a*8)); tk=tk*(.88+.22*pd**.8)*(1+.22*f(s*13,s*0+7)); hw=hw*(.94+.10*pd**.6); R0=1.045+tk*.25
  P=np.zeros((ns,nt+1,3)); 
  for j,t in enumerate(th): b=1+.22*f(s*9,np.full(ns,math.cos(t)*1.7+3))+.10*g2(s*22,np.full(ns,math.sin(t)*3)); rr=R0+np.sin(t)*tk*b*(1. if math.sin(t)>0 else .8); P[:,j]=np.stack([x0+np.cos(t)*hw*(1+.10*f(s*7,np.full(ns,t))),y0+np.sin(a)*rr,z0+np.cos(a)*rr],-1)
  P[:,-1]=P[:,0]; P[...,1]=np.maximum(P[...,1],.03); N0=np.sin(th)[None]*np.ones((ns,1)); col=hexc(0x9fd2f0)[None,None]*(.74+.50*np.clip(N0*.5+.5,0,1)*(.8+.4*np.clip(f(s*6,s*0)[:,None]*.5+.5,0,1)))[...,None]; q=Mesh(); grid(q,P,col,ICE,np.stack(np.broadcast_arrays(s[:,None]*4.4,th[None]/6.283*1.6),-1).reshape(-1,2)/SCALE[ICE],.12,True)
  p_,n_=q.arrays()[:2]; c_=np.stack([np.full(len(p_),x0),p_[:,1]*0+y0,np.full(len(p_),z0)],-1); mid=np.repeat(np.stack([np.full(ns,x0),y0+np.sin(a)*R0,z0+np.cos(a)*R0],-1),nt+1,0)
  if ((p_-mid)*n_).sum(1).mean()<0: q=Mesh(); grid(q,P,col,ICE,np.stack(np.broadcast_arrays(s[:,None]*4.4,th[None]/6.283*1.6),-1).reshape(-1,2)/SCALE[ICE],.12,True,flip=True)
  m.join(q)
  # 从木槽口到轮顶：几股粗冰
  for i in range(9): x=x0-.24+i*.06; k=6; t=np.linspace(0,1,k); tube(m,np.stack([x+.02*np.sin(t*3+i),2.80-t*.36,z0-.20-.02*t+.03*np.sin(i*2.1)],-1),(.036+.022*r.random())*(1+.25*np.sin(t*6+i)),hexc(0xb9e0f5)*(.9+.2*r.random()),ICE,7)
  # 外圈和叶板边上往下挂的冰柱：一簇一簇
  for i in range(70):
    a_=r.choice([.393,.0,-.393,-.785])+r.normal()*.03; x=x0+r.uniform(-.37,.37); R_=1.13+.12*r.random(); L=(.12+.40*r.random()**1.5)*(1.1-.35*abs(a_)); o=V(x,y0+math.sin(a_)*R_,z0+math.cos(a_)*R_); o[1]-=.05; L=min(L,o[1]-.10); lathe(m,[(.003,-L),(.012,-L*.62),(.026,-L*.25),(.042,.02),(.0,.05)],hexc(0xc6e7f8)*(.85+.25*r.random()),ICE,6,o)
  # 脚下：冻在石座和雪地上的一大摊
  for i,(p,k) in enumerate((((x0-.05,.10,z0+.22),(.50,.17,.52)),((x0+.02,.10,z0+.74),(.48,.26,.46)),((x0-.10,.02,z0+1.12),(.42,.11,.36)),((x0-.34,.09,z0-.10),(.26,.13,.40)))):
    P_,N_,F_=rock_mesh(270+i,k,420,.0,11,.12,4); m.add(P_+V(*p),N_,P_[:,[0,2]]/SCALE[ICE],F_,hexc(0x93caec)*(.80+.45*ss(-.2,.7,N_[:,1]))[:,None],ICE,.06+.30*ss(.6,.95,N_[:,1]))
  return cook(m,far=.8)
def side_movers(): return {'s_rig':rig(),'s_basket':basket(),'s_sack':sack(),'s_deck':deck(),'s_vent':vent(),'s_hare':hare(),'s_hat':hat(),'s_cone':cone(),'s_stick':stick(),'s_wheel':wheel(),'s_post':post(),'s_drawer':drawer(),'s_box':crate(),'s_ice':ice(),'s_sheath':sheath(),'s_room':room()}
if __name__=='__main__':
  import time,pickle,os
  t=time.time(); M=side_movers(); print({k:m.tris() for k,m in M.items()},round(time.time()-t),'s'); pickle.dump(M,open(os.environ.get('OUT','/home/claude/w6')+'/side.pkl','wb'))
