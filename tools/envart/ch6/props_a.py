"""第六章建模（一）：共用零件、雪松、岩石、灌木、木屋营地、雪原、工棚、石水房。每个函数往 Mesh 里加东西。"""
from kit import *
from lay6 import *
EMIT=10; BOULD=11                                                    # 自己发光的面（窗户、灯笼）
RED,WHITE,RAW,DARK,TURF=0xa8392c,0xf1ece0,0x9a7350,0x5d4433,0x7d8c4e
wh=hexc(WHITE); warm=np.array([1.,.62,.24])
def rg(s): return np.random.default_rng(s)
# ---------- 共用 ----------
LAMPS=[]                                                   # 每盏灯的位置和强弱，烘灯光时用
def lantern(m,p,rng=None,post=None,hang=False,k=1.):
  """铁皮小灯笼；post=灯柱高"""
  x,y,z=p; ir=hexc(0x3c444b)
  if post:
    r=rng or rg(int(abs(x*7+z*13))); tube(m,[(x,y-.1,z),(x+.012,y+post*.5,z),(x,y+post,z)],[.062,.056,.05],hexc(DARK),WOOD,8,.4); box(m,(x+.17,y+post-.07,z),(.44,.055,.055),hexc(DARK),WOOD,bev=.012,snow=.8); tube(m,[(x+.02,y+post-.34,z),(x+.26,y+post-.10,z)],.018,hexc(DARK),WOOD,6); pillow(m,.46,.09,.055,c=(x+.17,y+post-.045,z),seed=int(x*10)%9,nu=7,nv=5,lip=.015); lathe(m,[(.10,0),(.085,.05),(.03,.085)],(1,1,1),SNOW,8,(x,y+post-.01,z)); mound(m,(x,y,z),.42,.16,int(abs(x*3+z))); x+=.33; y=y+post-.50
  LAMPS.append((x,y+.17*k,z,1.*min(k,1.2))); h=.27*k; w=.095*k; box(m,(x,y+.02,z),(w*2.3,.03,w*2.3),ir,IRON,bev=.008); box(m,(x,y+h,z),(w*2.3,.025,w*2.3),ir,IRON,bev=.008); lathe(m,[(w*1.35,0),(w*.9,.05*k),(w*.25,.09*k),(w*.2,.12*k)],ir,IRON,4,(x,y+h+.01,z)); pillow(m,w*2.1,w*2.1,.035,c=(x,y+h+.055*k,z),nu=5,nv=5,lip=.004)
  for a in(-1,1):
    for b in(-1,1): box(m,(x+a*w,y+h/2+.01,z+b*w),(.016,h,.016),ir,IRON,bev=.003)
  lathe(m,[(w*.80,0),(w*.86,h*.5),(w*.78,h*.93)],warm*1.0,EMIT,8,(x,y+.03,z)); tube(m,[(x,y+h+.10*k,z),(x,y+h+.21*k,z)],.008,ir,IRON,5)
def mound(m,p,r,h,seed=0,k=0,flat=.0):
  """脚边一小堆雪：圆顶，边上慢慢铺开"""
  f=noise2(seed+3); k=k or (20 if r>.7 else 14); t=np.array([0,.25,.48,.68,.86,1.02,1.22]); y=np.array([1,.94,.74,.44,.18,.04,-.10]); th=np.arange(k+1)*2*np.pi/k; P=np.stack([np.stack([a*r*(1+.16*f(np.sin(th)*1.1+seed,np.cos(th)*1.1))*np.sin(th),b*h*(1+.16*a*f(np.sin(th)*1.3,np.cos(th)*1.3+seed)),a*r*(1+.16*f(np.sin(th)*1.1+seed,np.cos(th)*1.1))*np.cos(th)],-1) for a,b in zip(t,y)])+V(*p); P[:,-1]=P[:,0]; grid(m,P,(1,1,1),SNOW,P[...,[0,2]].reshape(-1,2)/SCALE[SNOW],0,True)
def drift(m,a,b,w,h,seed=0,n=14):
  """靠着墙根的一道雪：从 a 到 b，往右手边铺开 w，墙根高 h"""
  a,b=V(*a),V(*b); d=nz(b-a); s=np.cross(d,V(0,1,0)); f=noise2(seed+11); t=np.linspace(0,1,n); u=np.array([-.12,0,.16,.36,.60,.82,1.05]); pr=np.array([1,1,.80,.48,.20,.05,-.10]); e=np.minimum(1,np.minimum(t,1-t)*6); L=np.linalg.norm(b-a); P=a+(b-a)*t[:,None,None]+s*(u[None,:,None]*(w*(1+.35*f(t*L*.6,seed*1.)))[:,None,None])+V(0,1,0)*((pr[None]*h)*(e*(1+.35*f(t*L*.8+5,seed*1.)))[:,None]-.07*(1-ss(0,.12,np.minimum(t,1-t)))[:,None])[...,None]; grid(m,P,(1,1,1),SNOW,P[...,[0,2]].reshape(-1,2)/SCALE[SNOW],0,flip=True)
def log(m,a,b,r,rng,col=RAW,snow=.35,end=True,k=9):
  a,b=V(*a),V(*b); c=hexc(col)*(1+rng.normal()*.08); w=1+rng.normal(size=(2,k))*.03; tube(m,[a,b],r,c*.72,WOOD,k,snow,False,w)
  if end:
    d=nz(b-a)
    for p,s in((a,-1),(b,1)): Q=frame(d*s); lathe2(m,p,Q,r*.97,c)
def lathe2(m,p,Q,r,c):
  """锯开的木头截面：一圈圈年轮"""
  for i,(a,b,k) in enumerate(((0,.55,1.22),(.55,1.,1.02))):
    th=np.arange(10)*2*np.pi/9; P=np.stack([np.stack([np.cos(th)*q*r,np.sin(th)*q*r,np.full(10,.004*(1-i))],-1) for q in(max(a,.02),b)])@Q.T+p; grid(m,P,np.clip(c*k*V(1.25,1.12,.95),0,1),FINE,P[...,:2].reshape(-1,2),0,N=np.broadcast_to(Q[:,2],(20,3)),flip=False)
def table(m,c,w,d,h,rng,col=RAW,snow=0.):
  x,y,z=c; n=max(3,round(d/.2)); 
  for i in range(n): box(m,(x+rng.normal()*.006,y+h-.03,z-d/2+(i+.5)*d/n),(w+rng.uniform(-.02,.03),.06,d/n-.01),hexc(col)*(1+rng.normal()*.08),WOOD,bev=.012,jit=.002,rng=rng,snow=snow)
  for a in(-1,1):
    for b in(-1,1): box(m,(x+a*(w/2-.13),y+h/2-.03,z+b*(d/2-.10)),(.095,h-.05,.095),hexc(DARK)*1.1,WOOD,rotm(b*-.04,0,a*.04),bev=.014)
    box(m,(x+a*(w/2-.13),y+h*.36,z),(.05,.07,d-.24),hexc(DARK)*1.15,WOOD,bev=.012)
  box(m,(x,y+h-.10,z-d/2+.10),(w-.24,.09,.04),hexc(DARK)*1.2,WOOD,bev=.01); box(m,(x,y+h-.10,z+d/2-.10),(w-.24,.09,.04),hexc(DARK)*1.2,WOOD,bev=.01)
def window(m,c,R,w,h,rng,glow=1.,sill=True):
  """白窗框、十字窗格、暖黄的玻璃、窗台积雪；R 的 z 轴朝外"""
  c=V(*c); T=lambda x,y,z:c+R@V(x,y,z); LAMPS.append((*T(0,-.05,.42),1.5*w*h*glow)); P=np.array([[T(-w/2,-h/2,.012),T(w/2,-h/2,.012)],[T(-w/2,h/2,.012),T(w/2,h/2,.012)]]); g=np.array([[1.,.50,.17],[1.,.50,.17],[1.,.72,.36],[1.,.72,.36]])*glow; grid(m,P,g.reshape(2,2,3),EMIT,np.zeros((4,2)),0,N=np.broadcast_to(R[:,2],(4,3)),flip=True)
  for x,y,a,b in((0,h/2+.045,w+.26,.10),(0,-h/2-.04,w+.20,.08),(-w/2-.04,0,.09,h+.02),(w/2+.04,0,.09,h+.02)): box(m,T(x,y,.035),(a,b,.075),wh*(1+rng.normal()*.03),PAINT,R,bev=.012,snow=.7)
  box(m,T(0,0,.03),(.04,h,.035),wh,PAINT,R,bev=.008); box(m,T(0,h*.08,.03),(w,.04,.035),wh,PAINT,R,bev=.008)
  if sill: box(m,T(0,-h/2-.075,.07),(w+.24,.045,.15),wh*.95,PAINT,R,bev=.012); pillow(m,w+.20,.13,.055,R,T(0,-h/2-.055,.075),seed=int(abs(c[0]*5))%11,nu=9,nv=5,lip=.012); pillow(m,w+.22,.07,.05,R,T(0,h/2+.095,.035),seed=3,nu=9,nv=5,lip=.01)
def horn(m,p,yaw,rng):
  """铜喇叭：木桩上一只大喇叭口，通着话"""
  x,y,z=p; box(m,(x,y+.58,z),(.12,1.24,.12),hexc(DARK),WOOD,bev=.02,snow=.5); R=rotm(-.12,yaw,0); b=hexc(0xd89a3a); N=Mesh(); lathe(N,[(.028,0),(.032,.18),(.05,.32),(.10,.43),(.19,.50),(.215,.505),(.205,.49),(.09,.40),(.03,.30)],b,IRON,16); m.join(N,R@rotm(math.pi/2,0,0),(x,y+1.22,z)); tube(m,[V(x,y+1.22,z),V(x,y+1.22,z)-R[:,2]*.12,V(x,y+1.05,z)-R[:,2]*.18,V(x,y+.72,z)-R[:,2]*.10],.026,b*.9,IRON,8); pillow(m,.15,.15,.05,c=(x,y+1.21,z),nu=5,nv=5,lip=.01) if 0 else None; mound(m,(x,y,z),.34,.12,int(abs(x+z)))
def cairn(m,p,rng,n=5,r=.34):
  y=p[1]-.04
  for i in range(n): g=ROCKS[rng.integers(3)]; q=r*(1-.17*i)*rng.uniform(.9,1.1); h=q*.62; add_org(m,g,hexc(0x8b949c)*(1+rng.normal()*.08),ROCK,.35,rotm(rng.normal()*.1,rng.uniform(0,6),rng.normal()*.1),(p[0]+rng.normal()*.02,y+h*.5,p[2]+rng.normal()*.02),(q,h*.62,q)); y+=h*.86
  lathe(m,[(r*(1-.17*n)*1.15,-.02),(r*.32,.05),(r*.12,.09),(.005,.10)],(1,1,1),SNOW,9,(p[0],y,p[2])); mound(m,(p[0],p[1],p[2]),r*1.5,.12,n+int(abs(p[0])))
def blade(m,P,c,snow=0.):
  """细叶子：正反两面，隔开一点点"""
  P=np.asarray(P,float); n=nz(np.cross(P[1,0]-P[0,0],P[0,1]-P[0,0]))*.003; grid(m,P+n,c,FINE,None,snow,N=np.broadcast_to(n/.003,(P.shape[0]*2,3)),flip=False); grid(m,P-n,c*.8,FINE,None,0,N=np.broadcast_to(-n/.003,(P.shape[0]*2,3)),flip=True)
# ---------- 雪松 ----------
def spruce(seed,H,lod,fat=1.):
  """雪松：每根枝是有厚度的一大团（上面鼓、边上往下弯），边上一根根针叶尖，雪压成厚厚一团；一层层互相搭着，看不见树芯"""
  m=Mesh(); r=rg(seed); g0=hexc(0x1b453f); g1=hexc(0x3f7462); tr=.030*H+.03; up=V(0,1,0)
  tube(m,[(0,-.4,0),(0,H*.30,0),(0,H*.93,0)],[tr*1.25,tr*.8,.02],hexc(0x5b4334),WOOD,(8,5,4,3)[lod],0,False)
  if lod>=2:
    k,nt=((10,8),(7,5))[lod-2]
    for i in range(nt):
      t=i/(nt-1); R_=H*fat*(.285*(1-t)**.86+.045); y=H*(.17+.70*t**.95)+r.normal()*.008*H; th=np.arange(k+1)*2*np.pi/k+i*1.7; j=1+r.normal(size=k+1)*.17; j[-1]=j[0]; dy=r.normal(size=k+1)*.10; dy[-1]=dy[0]; s1=np.clip(r.normal(size=(2,k+1))*.34+np.array([[1.10],[.72]]),0,1); s1[:,-1]=s1[:,0]
      P=np.stack([np.stack([q*R_*jj*np.sin(th),y+(h+dy*q)*R_,q*R_*jj*np.cos(th)],-1) for q,h,jj in((.06,.70,1+0*j),(.60,.26,1+(j-1)*.5),(1.,-.22,j),(.55,-.20,1+0*j))]); C=np.stack([np.broadcast_to(c,(k+1,3)) for c in(g0*1.0,g0*1.15,g1*.92,g0*.36)]); grid(m,P,C,NEEDLE,np.stack(np.broadcast_arrays(np.array([.06,.60,1.,.8])[:,None]*R_*.9,np.arange(k+1)*.5),-1).reshape(-1,2),np.concatenate([s1,np.zeros((2,k+1))]),True)
    lathe(m,[(.026*H,0),(.012*H,.040*H),(.002,.065*H)],(1,1,1) if seed%3==0 else g1,SNOW if seed%3==0 else LEAF,5,(0,H*.915,0)); return m
  nb=(50,28)[lod]; nu,nv=((6,7),(4,5))[lod]; lathe(m,[(H*.03*fat,H*.13),(H*.105*fat,H*.19),(H*.085*fat,H*.36),(H*.035*fat,H*.72),(.01,H*.95)],g0*.45,LEAF,(9,6)[lod],(0,0,0))
  prof=lambda u:np.sin(np.pi*np.clip(u*.80+.13,0,1))**.62
  for i in range(nb):
    t=i/(nb-1); a=i*2.39996+r.normal()*.14; y0=H*(.150+.755*t**.92)+r.normal()*.010*H; L=H*(.268*fat*(1-t)**.88+.046)*r.uniform(.82,1.15); W=L*r.uniform(.62,.82)*(1+.35*t)*(1.24 if lod else 1); T=L*r.uniform(.24,.33); dr=L*r.uniform(.26,.44)*(1-.45*t); dv=V(np.sin(a),0,np.cos(a)); sd=V(np.cos(a),0,-np.sin(a)); bend=r.normal()*.10
    X_=lambda u,v,h:V(0,y0,0)+dv*(np.asarray(u)*L)[...,None]+sd*(np.asarray(v)*W/2*prof(u)+bend*L*np.asarray(u)**2)[...,None]+up*(L*.18*np.sin(np.pi*np.asarray(u)*.8)*(1-t)-dr*np.asarray(u)**1.7-.10*L*np.abs(v)**2.6*prof(u)+h)[...,None]; top=lambda u,v:T*.60*prof(u)*(1-np.abs(v)**2.2)
    U_,B_=np.meshgrid(np.linspace(.02,1,nu),np.linspace(-1,1,nv),indexing='ij'); k=1+r.normal()*.10; e=np.clip(.25+.55*U_+.35*np.abs(B_)**2,0,1); C=(g0+(g1-g0)*e[...,None])*k*(.62+.38*np.clip(U_*1.6,0,1))[...,None]; n0=m.n; grid(m,X_(U_,B_,top(U_,B_)),C*1.12,NEEDLE,np.stack([U_*L/1.05+i*.37,.5+B_*.47],-1).reshape(-1,2),.0); m.N[-1]=nz(m.N[-1]+dv*.45+up*.30)
    q=slice(None,None,2 if lod==0 else 2); U2,B2=U_[:,::2],B_[:,::2]; grid(m,X_(U2,B2,-T*.30*prof(U2)*(1-B2**2)-.004),C[:,::2]*.42,LEAF,np.stack([U2*L,B2*W/2],-1).reshape(-1,2)/SCALE[LEAF],0,flip=True)
    nt=(9,3)[lod]; E=[(u,s) for s in(-1,1) for u in np.linspace(.16,.93,nt)]+[(1.,v) for v in((-.55,0,.55) if lod==0 else(0,))]; P=[];N_=[];Cc=[];F=[]; bw=.050*L*(1.8 if lod else 1)
    for u,s in E:
      s=float(s); u=float(np.clip(u+r.normal()*.02,.05,1)); tip=u>=.999; c0=X_(np.array(u),np.array(s if not tip else s),np.array(0.)); o=nz(sd*(np.sign(s) if not tip else s*.7)*(.80 if not tip else 1)+dv*(.62 if not tip else 1.)-up*r.uniform(.22,.48)); tn=nz(dv*.8+sd*np.sign(s)*-.3) if not tip else sd; l=L*r.uniform(.08,.135)*(1.25 if tip else 1)*(1.15 if lod else 1); bk=o*-.05*L; z=len(P); pts=[c0+bk-tn*bw,c0+bk+tn*bw,c0+o*l,c0+bk*.4+up*.018*L]; P+=pts+pts[:3]; n_=nz(up*.8+o*.5); N_+=[n_]*4+[-up]*3; cc=g1*k*r.uniform(.95,1.2); Cc+=[C[-1,0],C[-1,0],cc*1.12,cc]+[g0*.45,g0*.45,g1*.6]; f1=[(z,z+3,z+2),(z+3,z+1,z+2)]; f2=(z+4,z+6,z+5)
      for f in f1+[f2]: q3=np.array([P[x] for x in f]); w=np.cross(q3[1]-q3[0],q3[2]-q3[0])@(N_[f[0]]); F.append(f if w>0 else f[::-1])
    P=np.array(P); m.add(P,np.array(N_),P[:,[0,2]]/SCALE[LEAF],np.array(F),np.array(Cc),LEAF,0.)
    if r.random()<.96:
      a0,a1=r.uniform(.02,.09),r.uniform(.86,.99); vw=r.uniform(.76,.92); ns=(13,8)[lod]; rr=np.array(((0,.55,.90,1.,1.04),(0,.70,1.05))[lod]); hh=np.array(((1.,.86,.46,.12,-.9),(1.,.66,-.9))[lod]); th_=np.arange(ns+1)*2*np.pi/ns; wb=1+.10*np.sin(th_*3+i)+.07*np.sin(th_*5+i*2.1); wb[-1]=wb[0]; uc,ur=(a0+a1)/2,(a1-a0)/2; th=(.135*L+.030)*r.uniform(.75,1.30); lift=(.012,.035)[lod]*L
      uu=np.clip(uc+ur*np.outer(rr,np.cos(th_)*wb),.0,1.03); vv=np.clip(vw*np.outer(rr,np.sin(th_)*wb),-.93,.93); Pn=X_(uu,vv,top(uu,vv)+lift+th*hh[:,None]*(1 if 1 else 0)); Pn[-1]=X_(uu[-1],vv[-1],top(uu[-1],vv[-1])-.03*L); grid(m,Pn,(1,1,1),SNOW,None,0,True,flip=True)
  k=seed%3; lean=V((.03,-.045,.02)[k],0,(.02,.03,-.04)[k])*H*.6
  tube(m,[(0,H*.90,0),V(0,H*.965,0)+lean*.4,V(0,H*(1.015,.985,1.0)[k],0)+lean],[.016*H,.011*H,.002],g1*.8,LEAF,(6,5)[lod],0.,False)      # 树尖：有的顶着一团雪，有的歪着露出嫩枝
  if k==0: lathe(m,[(.020*H,-.006*H),(.027*H,.010*H),(.020*H,.034*H),(.003,.050*H)],(1,1,1),SNOW,(8,6)[lod],V(0,H*.925,0)+lean*.3,wob=.12,rng=r)
  elif k==1: lathe(m,[(.012*H,-.004*H),(.018*H,.006*H),(.011*H,.020*H),(.002,.026*H)],(1,1,1),SNOW,(7,5)[lod],V(.006*H,H*.950,0)+lean*.5,wob=.15,rng=r)
  return m
def rowan(seed,H=3.1,birch=False):
  """花楸：光枝子，压着雪，一串串红果"""
  m=Mesh(); r=rg(seed); bark=hexc(0xdad5cb if birch else 0x6d6058); tips=[]
  def br(p,d,L,R,k):
    n=4; q=[V(*p)]; dd=V(*d)
    for i in range(n): dd=nz(dd+r.normal(size=3)*.16+V(0,.10,0)); q.append(q[-1]+dd*L/n)
    tube(m,q,np.linspace(R,R*.55,n+1),bark if not birch or k<2 else hexc(0x6a4f45),WOOD,max(4,7-k)-(1 if birch else 0),.55,False); (birch and k<2) and [tube(m,[q[0]+(q[-1]-q[0])*t,q[0]+(q[-1]-q[0])*(t+.018)],R*(1.03-.45*t),hexc(0x2e2a28),WOOD,5,.2,False) for t in r.uniform(.05,.95,5-2*k)]
    if k<3:
      for i in range((4,3,3)[k]): s=q[r.integers(2,n+1)]; a=r.uniform(0,6.28); br(s,nz(dd*.55+V(np.sin(a),.35,np.cos(a))*.8),L*r.uniform(.55,.72),R*.52,k+1)
    else: tips.append((q[-1],dd))
  br((0,-.2,0),(0,1,0),H*.42,.075,0)
  for p,d in tips:
    if not birch and r.random()<.72:
      c=p+V(0,-.07,0)
      for i in range(6): lathe(m,[(.004,-.026),(.024,-.008),(.024,.010),(.004,.026)],hexc(0xc92a1c)*r.uniform(.8,1.15),FINE,5,c+r.normal(size=3)*.035)
      lathe(m,[(.055,-.012),(.045,.022),(.012,.040)],(1,1,1),SNOW,6,c+V(0,.035,0))
  mound(m,(0,0,0),.55,.16,seed); return m
def bush(seed,berry=True):
  m=Mesh(); r=rg(seed); 
  for i in range(16): a=r.uniform(0,6.28); d=nz(V(np.sin(a)*.6,1,np.cos(a)*.6)); L=r.uniform(.26,.52); p=V(np.sin(a),0,np.cos(a))*r.uniform(0,.16); q=[p-V(0,.05,0),p+d*L*.6,p+nz(d+r.normal(size=3)*.2)*L]; tube(m,q,[.011,.008,.004],hexc(0x6e4a38),WOOD,4,.6,False); (berry and r.random()<.7) and [lathe(m,[(.003,-.02),(.02,0),(.003,.02)],hexc(0xc02a20),FINE,5,q[2]+r.normal(size=3)*.02) for _ in range(3)]
  mound(m,(0,-.02,0),.40,.20,seed); return m
def tuft(seed):
  """雪里露出来的枯草"""
  m=Mesh(); r=rg(seed)
  for i in range(11): a=r.uniform(0,6.28); L=r.uniform(.16,.34); p=V(np.sin(a),0,np.cos(a))*r.uniform(0,.08); d=nz(V(np.sin(a)*.55,1,np.cos(a)*.55)); s=nz(np.cross(d,V(np.sin(a),0,np.cos(a))))*.011; t=np.linspace(0,1,4); C=p+d*(t*L)[:,None]+V(np.sin(a),0,np.cos(a))*(t**2*L*.35)[:,None]-V(0,1,0)*(t**2.4*L*.18)[:,None]; P=np.stack([C-s*(1-t*.85)[:,None],C+s*(1-t*.85)[:,None]],1); blade(m,P,hexc(0xb79b63)*r.uniform(.8,1.15))
  return m
def clods(seed):
  """雪面上滚落的小雪块"""
  m=Mesh(); r=rg(seed)
  for i in range(6): a=r.uniform(0,6.28); d=r.uniform(.05,.9)**1.2; q=r.uniform(.02,.06)*(1.2-d*.5); lathe(m,[(q*2.0,-q*.25),(q*1.35,q*.10),(q*1.0,q*.42),(q*.5,q*.66),(q*.04,q*.72)],(1,1,1),SNOW,9,(np.sin(a)*d,0,np.cos(a)*d),wob=.10,rng=r)
  return m
def litter(seed):
  """树底下的枯枝、松果、几根松针枝"""
  m=Mesh(); r=rg(seed)
  for i in range(4): a=r.uniform(0,6.28); p=V(r.normal()*.35,.012,r.normal()*.35); L=r.uniform(.18,.45); d=V(np.sin(a),.05,np.cos(a)); q=[p,p+d*L*.5+V(0,.012,0),p+nz(d+r.normal(size=3)*V(.3,.05,.3))*L]; tube(m,q,[.011,.009,.004],hexc(0x5f4636),WOOD,5,.4); tube(m,[q[1],q[1]+nz(d+V(.5,.2,-.4))*L*.3],[.007,.003],hexc(0x5f4636),WOOD,4,.3)
  for i in range(3): p=V(r.normal()*.4,.028,r.normal()*.4); K=Mesh(); lathe(K,[(.004,-.055),(.026,-.036),(.034,-.005),(.026,.025),(.012,.045),(.002,.055)],hexc(0x7a5238),FINE,8,wob=.12,rng=r); m.join(K,rotm(1.45,r.uniform(0,6),0),p)
  for i in range(3):
    a=r.uniform(0,6.28); p=V(r.normal()*.4,.02,r.normal()*.4); d=V(np.sin(a),0,np.cos(a)); sd=V(np.cos(a),0,-np.sin(a)); L=r.uniform(.16,.26); u=np.linspace(0,1,4); P=np.stack([p+d*(u*L)[:,None]+sd*s_*(.035*(1-u*.7))[:,None]+V(0,.012,0)*(1-abs(s_)) for s_ in(-1,0,1)],1); grid(m,P,hexc(0x2f5a48),LEAF,P[...,[0,2]].reshape(-1,2)*3,0.)
  return m
def prints(seed):
  """雪兔跑过的一串脚印：两个长的在前，两个小圆的在后"""
  m=Mesh(); r=rg(seed); blue=hexc(0x9db9d6)
  for i in range(5):
    z=-1.6+i*.80; x=.22*math.sin(i*1.1+seed)
    for dx,dz,rx,rz in((-.055,-.10,.022,.050),(.055,-.09,.022,.050),(-.018,.055,.018,.022),(.020,.115,.018,.022)):
      th=np.arange(9)*2*np.pi/8; pr=[(.05,.006,.5),(.80,.007,.6),(1.15,.016,1.),(1.6,-.006,1.)]; P=np.stack([np.stack([x+dx+rx*k*np.sin(th),np.full(9,h),z+dz+rz*k*np.cos(th)],-1) for k,h,_ in pr]); C=np.stack([np.broadcast_to(blue if c<1 else np.ones(3),(9,3)) for *_,c in pr]); grid(m,P,C,SNOW,None,0,True)
  return m
def boots(seed):
  """四个靴子印：一左一右踩过去"""
  m=Mesh(); r=rg(seed); blue=hexc(0x93b2d2)
  for i in range(3):
    x=(.085 if i%2 else -.085)+r.normal()*.015; z=-.42+i*.42; th=np.arange(13)*2*np.pi/12; wx=.052*(1-.22*np.cos(th*1.)*0); pr=[(.05,.005,.55),(.86,.005,.62),(1.08,.011,.98),(1.45,.008,1.),(1.95,-.007,1.)]
    P=np.stack([np.stack([x+(.050*(1+.16*np.cos(th)))*np.sin(th)*(k if k<1.2 else 1+(k-1)*1.1),np.full(13,h),z-.115*np.cos(th)*(k if k<1.2 else 1+(k-1)*.5)],-1) for k,h,_ in pr]); C=np.stack([np.broadcast_to(blue*.82 if c<.9 else np.ones(3)*c,(13,3)) for *_,c in pr]); grid(m,P,C,SNOW,None,0,True,flip=True)
  return m
# ---------- 岩石 ----------
ROCKS=[rock_mesh(s,(1,.72,.88),t,strata=q,cuts=c) for s,t,q,c in((11,420,.05,15),(12,420,.0,13),(13,420,.06,17),(14,620,.10,16),(15,620,.08,18))]
def foot(P,n=22,y=0.,b=.16):
  """石头贴地那一圈有多大：每个方向最远的点"""
  a=np.arctan2(P[:,0],P[:,2]); q=np.hypot(P[:,0],P[:,2])*(np.abs(P[:,1]-y)<b); th=np.arange(n)*2*np.pi/n; R=np.array([max(q[np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<2.2*np.pi/n].max(initial=.05),.05) for t in th]); R=(R+np.roll(R,1)+np.roll(R,-1))/3; return np.append(th,2*np.pi),np.append(R,R[0])
def collar(m,P,seed=0,h=.13,w=.46,y=None,c=(0,0),n=22):
  """石头脚边积的雪：贴着石头高一点，往外慢慢没进雪地。y(x,z)=地面高"""
  th,R=foot(P-V(c[0],0,c[1]),n,0. if y is None else float(np.mean([y(*c)])),.16 if y is None else .22); f=noise2(seed+61); q=1+.55*f(np.sin(th)*1.2+seed,np.cos(th)*1.2); q=np.clip(q,.35,1.7); s=float(R.mean()); g=(lambda x,z:0*x) if y is None else (lambda x,z:np.array([y(float(a),float(b)) for a,b in zip(x,z)])); row=[]
  for k,e in((-.30,1.),(-.02,.95),(.22,.62),(.55,.24),(1.,-.02),(1.35,-.55)): rr=R+k*w*s*q; x,z=c[0]+rr*np.sin(th),c[1]+rr*np.cos(th); row.append(np.stack([x,g(x,z)+e*h*s*2*(q if e>0 else 1),z],-1))
  P_=np.stack(row); grid(m,P_,(1,1,1),SNOW,P_[...,[0,2]].reshape(-1,2)/SCALE[SNOW],0,True,flip=False)
ROCKS_FAR=[rock_mesh(s,(1,.72,.88),110,strata=q,cuts=c) for s,q,c in((11,.05,15),(12,.0,13),(13,.06,17),(14,.10,16),(15,.08,18))]
def rock(i,snow=True,col=0x7e8790,far=False):
  m=Mesh(); g=(ROCKS_FAR if far else ROCKS)[i]; c0=hexc(col); f=noise3(i+40,3); add_org(m,g,lambda P,N:c0*(1+.10*f(P*2.2))[:,None]*(.80+.20*ss(-.6,.5,P[:,1]))[:,None],ROCK,.85 if far else .55)
  if not far and snow: snowcap(m,g,.10,.50,seed=i)
  return m
def crag(seed,far=False):
  """山坡上露出来的岩头：两三块大石头挤在一起，根埋在雪里"""
  m=Mesh(); r=rg(seed)
  for i,(x,y,z,k) in enumerate(((0,-.10,0,1.),(.78,-.30,.25,.70),(-.62,-.38,.42,.58))[:1 if far else 3]): g=ROCKS[(1 if far else 3,1,0)[i]]; k=k*(1.15 if far else 1); q=(k*r.uniform(.95,1.15),k*r.uniform(1.05,1.35),k*r.uniform(.9,1.1)); R=rotm(r.normal()*.10,r.uniform(0,6.28),r.normal()*.10); add_org(m,g,hexc(0x7d8791)*(1+r.normal()*.06),ROCK,.75,R,(x,y,z),q); snowcap(m,g,.13,.50,R,(x,y,z),q,seed=i)
  return m
# ---------- 木屋营地 ----------
def cabin(m):
  r=rg(1); x,z=-7.,42.; W,Dp,H=5.,4.,2.35; X=lambda a,b,c:(x+a,b,z+c); E=rotm(0,math.pi/2,0); S_=np.eye(3); Nn=rotm(0,math.pi,0); Wt=rotm(0,-math.pi/2,0); rise=1.55; ov=.62; slope=math.atan2(rise,W/2)
  for R,o,w in((S_,X(0,0,Dp/2-.12),W+.1),(Nn,X(0,0,-Dp/2+.12),W+.1),(E,X(W/2-.12,0,0),Dp-.1),(Wt,X(-W/2+.12,0,0),Dp-.1)): stonewall(m,V(*o),w,.34,.30,r,R,(.44,.17),0x858d94,snow=.6)
  gab=lambda a:H-.34+max(0,rise*(1-abs(a)/(W/2)))
  planks(m,X(0,.34,Dp/2-.10),W-.06,0,r,S_,.19,.06,RED,cut=gab); planks(m,X(0,.34,-Dp/2+.10),W-.06,0,r,Nn,.19,.06,RED,cut=gab); planks(m,X(W/2-.10,.34,0),Dp-.1,H-.34,r,E,.19,.06,RED); planks(m,X(-W/2+.10,.34,0),Dp-.1,H-.34,r,Wt,.19,.06,RED)
  box(m,X(0,H/2,0),(W-.34,H,Dp-.34),hexc(0x3a201a),PAINT,bev=.01)
  for a in(-1,1):
    for b in(-1,1): box(m,X(a*(W/2-.03),H/2+.17,b*(Dp/2-.03)),(.19,H-.34,.19),wh,PAINT,bev=.018,snow=.3)
  for b in(-1,1): box(m,X(0,H+.02,b*(Dp/2+.0)),(W-.1,.14,.07),wh*.97,PAINT,bev=.014,snow=.8); pillow(m,W-.3,.07,.05,c=X(0,H+.09,b*(Dp/2+.012)),seed=4,nu=16,nv=5,lip=.012)
  # 屋顶：木板、桦树皮、厚厚一层草皮，再盖雪
  L=math.hypot(W/2+ov,rise*(W/2+ov)/(W/2)); zl=Dp+1.15
  for s in(-1,1):
    R=rotm(0,0,-s*slope); mid=V(*X(s*(W/2+ov)/2,H-.34+.34+rise-rise*(W/2+ov)/W+.08,0)); T=lambda a,b,c:mid+R@V(a,b,c)
    for i in range(12): box(m,T(0,.0,-zl/2+(i+.5)*zl/12),(L,.06,zl/12-.012),hexc(RAW)*(1+r.normal()*.07),WOOD,R,bev=.01,grain=0)
    box(m,T(0,.045,0),(L+.02,.035,zl+.02),hexc(0xe6d6bf),FINE,R,bev=.008); f=noise2(20+s); n1,n2=26,30; A,B=np.meshgrid(np.linspace(-1,1,n1),np.linspace(-1,1,n2),indexing='ij'); e=np.clip(1-np.abs(A)**10,0,1)**.4*np.clip(1-np.abs(B)**10,0,1)**.4; Q=np.stack([A*(L/2+.05),.065+.17*e*(1+.25*f(A*3,B*3)),B*(zl/2+.05)],-1)@R.T+mid; gc=hexc(TURF)*(1+.22*f(A*5+2,B*6))[...,None]; gc=gc*(1-.35*ss(.90,1,np.maximum(np.abs(A),np.abs(B))))[...,None]; grid(m,Q,gc,LEAF,np.stack([A*L/2,B*zl/2],-1).reshape(-1,2)/SCALE[LEAF],.1,flip=True)
    for i in range(170):                                  # 屋檐边垂下来的草
      ed=r.random(); 
      if ed<.6: a,b=s*(L/2+.04),r.uniform(-zl/2,zl/2); o=V(s*.5,0,0)
      else: a,b=r.uniform(-L/2,L/2),(1 if r.random()<.5 else -1)*(zl/2+.04); o=V(0,0,np.sign(b)*.5)
      p=T(a,.13,b); d=nz(R@o+V(0,.25*r.random(),0)); q=nz(np.cross(d,V(0,1,0))); w=r.uniform(.012,.02); L2=r.uniform(.07,.15); g=[p,p+d*L2*.55+V(0,-.005,0),p+d*L2*.85-V(0,L2*.45,0)]; lean=q*r.normal()*.03; blade(m,[[g_+lean*k-q*w*e,g_+lean*k+q*w*e] for g_,k,e in zip(g,(0,.5,1),(1,.8,.15))],hexc(0x8f9558)*r.uniform(.75,1.2),.1)
    pillow(m,L*.90,zl-.20,.30,R,T(-s*L*.045,.17,0),seed=30+s,nu=24,nv=30,lip=.05,droop=.07,lump=.30)
    for b in(-1,1): box(m,T(0,.03,b*(zl/2+.06)),(L+.10,.25,.055),wh,PAINT,R,bev=.014,snow=.6,grain=0); box(m,T(-s*(L/2+.12),.10,b*(zl/2+.06)),(.42,.12,.06),wh,PAINT,R,bev=.02,snow=.6)   # 山墙板在屋脊交叉
    icicles(m,T(s*(L/2+.03),-.02,-zl/2+.3),T(s*(L/2+.03),-.02,zl/2-.3),15,r,.10,.42)
  pillow(m,.9,zl-.18,.20,c=X(0,H+rise+.29,0),seed=9,nu=9,nv=26,lip=.06,droop=.10)
  # 烟囱
  stonewall(m,V(*X(-1.0,H+.9,-.7)),.66,2.25,.66,r,None,(.30,.17),0x9a9184,.14,.03); box(m,X(-1.0,H+3.20,-.7),(.80,.12,.80),hexc(0x8d8b86),STONE,bev=.03,snow=.8); pillow(m,.80,.80,.13,c=X(-1.0,H+3.25,-.7),seed=5,nu=8,nv=8,lip=.03)
  # 南边山墙的大窗、阁楼小窗、花箱
  window(m,X(-.35,1.42,Dp/2-.055),S_,1.05,.86,r); window(m,X(0,2.95,Dp/2-.055),S_,.46,.46,r,.9); window(m,X(1.55,1.42,Dp/2-.055),S_,.55,.86,r,.95)
  box(m,X(-.35,.80,Dp/2+.10),(1.15,.17,.22),wh*.9,PAINT,bev=.02,snow=.4)
  for i in range(9): q=X(-.80+i*.115,.93,Dp/2+.10); add_org(m,ROCKS[i%3],hexc(0x3d7059),LEAF,.5,rotm(0,i,0),q,.085); (i%2==0) and lathe(m,[(.004,-.02),(.021,0),(.004,.02)],hexc(0xc92a1c),FINE,5,V(*q)+V(.02,.06,.06))
  # 门、门廊、石阶
  dz=.8; dx=W/2-.055; T=lambda a,b,c:X(dx+c,b,dz-a); box(m,T(0,1.30,.03),(.06,1.92,1.02),hexc(0x2f5c57),PAINT,bev=.012)
  for i in range(5): box(m,T(-.36+i*.18,1.28,.07),(.035,1.72,.165),hexc(0x3f7a70)*(1+r.normal()*.05),PAINT,bev=.012)
  for y in(.62,1.95): box(m,T(0,y,.095),(.03,.12,.86),hexc(0x2f5c57),PAINT,bev=.01)
  for a in(-1,1): box(m,T(a*.55,1.32,.06),(.10,2.02,.13),wh,PAINT,bev=.014)
  box(m,T(0,2.36,.06),(.12,.13,1.30),wh,PAINT,bev=.014,snow=.5); lathe(m,[(.012,-.05),(.03,0),(.012,.05)],hexc(0xd8a13c),IRON,8,T(.30,1.22,.12)); tube(m,[V(*T(0,1.72,.10))+V(.02,.13*np.cos(t),.13*np.sin(t)) for t in np.linspace(0,2*np.pi,15)],.035,hexc(0x3d7059),LEAF,6,.5,False); [lathe(m,[(.003,-.018),(.02,0),(.003,.018)],hexc(0xc92a1c),FINE,5,V(*T(0,1.72,.14))+V(.03,.13*np.cos(t),.13*np.sin(t))) for t in np.linspace(.3,6.3,7)]
  for a in(-1,1): box(m,T(a*.80,.98,.44),(.11,1.94,.11),wh,PAINT,bev=.02,snow=.2); mound(m,T(a*.80,-.01,.44),.26,.11,int(a)+4)
  box(m,T(0,1.99,.44),(.12,.11,1.78),wh,PAINT,bev=.02)
  for i,(w,y,o) in enumerate(((1.25,.10,.62),(1.12,.22,.36))): box(m,T(0,y,o),(.42,.22,w),hexc(0x8d959b),STONE,bev=.035,jit=.012,rng=r,snow=.55)
  lantern(m,T(-1.22,1.50,.24),k=1.15); box(m,T(-1.22,1.91,.12),(.26,.03,.03),hexc(0x3c444b),IRON,bev=.006)
  # 放推理本的小木架
  box(m,X(W/2+.10,.80,41.3-z),(.26,.045,.56),hexc(RAW),WOOD,bev=.012); [box(m,X(W/2+.05,.70,41.3-z+a*.2),(.16,.16,.035),hexc(DARK),WOOD,bev=.01) for a in(-1,1)]; box(m,X(W/2+.045,1.42,41.3-z),(.10,.05,.62),hexc(RAW),WOOD,bev=.012); pillow(m,.13,.62,.06,c=X(W/2+.06,1.445,41.3-z),nu=5,nv=9,lip=.015)
  # 柴堆：带个小棚顶
  box(m,X(W/2+.62,.44,-1.36),(.96,.74,1.26),hexc(0x7d5c43),WOOD,bev=.02)
  for i in range(8):
    for j in range(5):
      if i<7 or j%2==0: q=X(W/2+.62+r.normal()*.02,.10+j*.152,-1.95+i*.172+(j%2)*.086); a=r.uniform(.092,.102); log(m,V(*q)-V(.52,0,0),V(*q)+V(.52,0,0),a,r,[0x9a7350,0x8b6a4d,0xa98662][r.integers(3)],.1,True,8)
  for a in(-1,1): box(m,X(W/2+.62+a*.52,.62,-2.10),(.07,1.24,.07),hexc(DARK),WOOD,bev=.012); box(m,X(W/2+.62+a*.52,.62,-.58),(.07,1.24,.07),hexc(DARK),WOOD,bev=.012)
  box(m,X(W/2+.62,1.27,-1.34),(1.30,.05,1.72),hexc(RAW)*.9,WOOD,rotm(0,0,-.10),bev=.012); pillow(m,1.32,1.74,.17,rotm(0,0,-.10),X(W/2+.62,1.315,-1.34),seed=12,nu=11,nv=13,lip=.05,droop=.06); icicles(m,X(W/2+1.26,1.18,-2.1),X(W/2+1.26,1.18,-.6),7,r,.06,.20)
  mound(m,X(1.10,-.01,Dp/2+.46),.46,.24,17)
  # 墙根的雪
  drift(m,X(-W/2-.05,0,Dp/2),X(W/2-.2,0,Dp/2),.62,.34,1); drift(m,X(-W/2,0,-Dp/2-.1),X(-W/2,0,Dp/2+.1),.7,.46,2); drift(m,X(W/2,0,Dp/2+.05),X(W/2,0,1.55),.5,.26,4,6)
  # 门边靠着的雪铲、滑雪板
  tube(m,[X(W/2+.32,.02,1.62),X(W/2+.10,1.35,1.52)],.018,hexc(RAW),WOOD,6); box(m,X(W/2+.32,.14,1.62),(.05,.34,.30),hexc(0xb8432f),PAINT,rotm(0,0,.17),bev=.012)
  for i in range(2): box(m,X(1.02+i*.15,.88,Dp/2+.30),(.085,1.95,.022),hexc([0x3b6f96,0x3b6f96][i]),PAINT,rotm(-.17,0,.05-i*.03),bev=.008); 
def mill(m):
  """冻住的水车：木架、石座、上头来水的木槽、挂满冰"""
  x,z=8.5,43.; r=rg(3)
  for s in(-1,1): stonewall(m,V(x+s*.52,0,z),.30,.62,1.15,r,rotm(0,0,0),(.32,.2),0x858d94,snow=.6); box(m,(x+s*.52,1.02,z),(.17,.86,.26),hexc(DARK),WOOD,bev=.02); box(m,(x+s*.52,1.44,z),(.24,.12,.44),hexc(DARK)*1.2,WOOD,bev=.02,snow=.8); [box(m,(x+s*.52,.86,z+a*.40),(.10,1.0,.10),hexc(DARK)*1.1,WOOD,rotm(-a*.55,0,0),bev=.015) for a in(-1,1)]; pillow(m,.24,.44,.09,c=(x+s*.52,1.49,z),nu=6,nv=8,lip=.02)
  trough(m,[(x,2.98,z-6.9),(x,2.78,z-.25)],r,legs=[.10,.52],ground=0.,ice=True)
  # 从槽口挂下来的冰瀑
  for i in range(13): a=-.24+i*.04; L=.45+.5*r.random(); lathe(m,[(.004,-L),(.03,-L*.6),(.055,-L*.2),(.05,0)],hexc(0xcbe7f6),ICE,6,(x+a,2.74,z-.16+r.normal()*.05))
  icicles(m,(x-.36,.62,z-.95),(x+.36,.62,z-.95),6,r,.16,.44,.045); mound(m,(x+.1,-.01,z+.2),1.75,.10,7,18)
def trough(m,path,r,w=.52,legs=(),ground=0.,ice=False,snowk=1.):
  """架空的木水槽（两头高低可以不同）；legs=在几成处立支架"""
  p=np.asarray(path,float); L=np.linalg.norm(p[1]-p[0]); d=nz(p[1]-p[0]); R=frame(d); at=lambda t,a=0,b=0:p[0]+(p[1]-p[0])*t+R@V(a,b,0); n=max(2,round(L/2.2))
  for i in range(n):
    t=(i+.5)/n; c=hexc(RAW)*(.92+.16*r.random()); box(m,at(t,0,0),(w,.055,L/n-.012),c*.9,WOOD,R,bev=.012,grain=2)
    for s in(-1,1): box(m,at(t,s*(w/2-.0),.125),(.055,.30,L/n-.012),c*(1+r.normal()*.05),WOOD,R,bev=.014,grain=2,snow=.5); pillow(m,.075,L/n-.04,.06*snowk,R,at(t,s*w/2,.27),seed=int(r.integers(90)),nu=5,nv=max(6,int(L/n/.24)),lip=.014)
    box(m,at((i+.02)/n,0,.10),(w+.14,.40,.075),hexc(DARK)*1.15,WOOD,R,bev=.014,snow=.4)
  if ice: P=np.array([[at(t,a,.10) for a in(-w/2+.03,w/2-.03)] for t in np.linspace(0,1,6)]); grid(m,P,hexc(0xbfe0f0),ICE,None,.25,flip=False); icicles(m,at(.06,-w/2-.02,-.02),at(.94,-w/2-.02,-.02),int(L*1.5),r,.08,.38); icicles(m,at(.06,w/2+.02,-.02),at(.94,w/2+.02,-.02),int(L*1.5),r,.08,.38)
  sd=R[:,0]
  for t in legs:
    q=at(t); g=ground(q[0],q[2]) if callable(ground) else ground; h=q[1]-g-.05
    for s in(-1,1): a=V(q[0],g-.12,q[2])+sd*s*(w/2+.26); b=V(q[0],q[1]-.06,q[2])+sd*s*(w/2-.02); log(m,a,b,.062,r,DARK,.3,False,7); mound(m,(a[0],g,a[2]),.30,.12,int(r.integers(50)),10)
    for y,k in((.34,.8),(.80,.55)): a=V(q[0],g+h*y,q[2]); log(m,a-sd*(w/2+.26*(1-y)+.10),a+sd*(w/2+.26*(1-y)+.10),.045,r,DARK,.7,False,6)
    box(m,V(q[0],q[1]-.09,q[2]),(w+.42,.10,.12),hexc(DARK)*1.1,WOOD,R,bev=.016,snow=.7)
def millwheel():
  m=Mesh(); r=rg(4); n=16; Rr=1.02
  for s in(-1,1):
    for i in range(n): a=(i+.5)*2*np.pi/n; box(m,(s*.33,np.sin(a)*Rr,np.cos(a)*Rr),(.06,.13,2*Rr*np.tan(np.pi/n)*1.03),hexc(RAW)*(1+r.normal()*.07),WOOD,rotm(-a+math.pi/2,0,0),bev=.012,snow=.3)
    for i in range(4): a=i*np.pi/4+.2; box(m,(s*.33,0,0),(.055,.10,Rr*2-.05),hexc(DARK)*1.2,WOOD,rotm(-a,0,0),bev=.012)
  for i in range(n): a=i*2*np.pi/n; box(m,(0,np.sin(a)*(Rr+.05),np.cos(a)*(Rr+.05)),(.70,.035,.34),hexc(RAW)*(.85+.25*r.random()),WOOD,rotm(-a,0,0),bev=.01,snow=.5,grain=0); (r.random()<.6) and pillow(m,.62,.26,.05,rotm(-a,0,0) if np.sin(a)>.35 else np.eye(3)*0+rotm(-a,0,0),(0,np.sin(a)*(Rr+.05)+.02*np.cos(a),np.cos(a)*(Rr+.05)),nu=6,nv=4,lip=0) if np.cos(a)*0+np.sin(a)>.5 else None
  tube(m,[(-.66,0,0),(.66,0,0)],.075,hexc(0x5f6a72),IRON,10); [tube(m,[(s*.33-.05,0,0),(s*.33+.05,0,0)],.17,hexc(0x4d565d),IRON,12) for s in(-1,1)]
  for i in range(11): a=r.uniform(0,6.28); p=V(r.uniform(-.3,.3),np.sin(a)*Rr,np.cos(a)*Rr); lathe(m,[(.003,-r.uniform(.12,.34)),(.022,-.06),(.034,0)],hexc(0xcfe9f6),ICE,5,p-V(0,.05,0))
  return m
def railfence(m,x0,x1,z,y,r,h=.92,ry=None,end=True):
  """北欧斜条木篱笆：成对的立桩夹着一根根斜放的劈木"""
  n=max(1,round((x1-x0)/1.25)); q=(x1-x0)/n
  for i in range(n+1):
    x=x0+i*q; g=y if ry is None else ry(x)
    for s in(-1,1): box(m,(x+s*.02,g+h/2-.06,z+s*.075),(.06,h+.22+r.uniform(-.05,.08),.055),hexc(DARK)*(1+r.normal()*.08),WOOD,rotm(s*.03,r.normal()*.2,r.normal()*.03),bev=.014,snow=.5,jit=.004,rng=r); pillow(m,.065,.065,.045,c=(x+s*.02,g+h+.03,z+s*.075),nu=4,nv=4,lip=.004)
  k=int((x1-x0)/.34)
  for i in range(k):
    x=x0+(i+.5)*(x1-x0)/k; g=y if ry is None else ry(x); a=.50+r.normal()*.03; L=min(1.72,(h-.10)/math.sin(a)); cx=min(max(x,x0+.45),x1-.45); box(m,(cx,g+h*.47,z+r.normal()*.012),(L,.075,.04),hexc(RAW)*(.80+.3*r.random()),WOOD,rotm(0,0,a),bev=.013,jit=.006,rng=r,snow=.75)
    (i%2==0) and pillow(m,L*.8,.045,.035,rotm(0,0,a),(cx,g+h*.47+.045,z),seed=i%9,nu=9,nv=4,lip=.006)
def gate_pal(x0,x1,h,seed,col=DARK,paint=None):
  """会沉下去的木栅门（原点在中间、门脚）：竖木桩、两道横梁、铁箍、中间一块圆盾木牌"""
  m=Mesh(); r=rg(seed); w=x1-x0; n=max(3,round(w/.30)); q=w/n
  for i in range(n): x=-w/2+(i+.5)*q; H=h*(1+.10*math.cos(x/w*math.pi*1.0))+r.uniform(-.03,.03); log(m,(x,-.05,0),(x,H,0),q*.40,r,paint or RAW,.3,False,8); lathe(m,[(q*.40,0),(q*.24,.10),(.01,.17)],hexc(paint or RAW)*.9 if not paint or i%2 else wh*.95,WOOD,8,(x,H,0)); lathe(m,[(q*.31,.055),(q*.19,.13),(.01,.185)],(1,1,1),SNOW,7,(x,H,0))
  for y in(.34,h-.32): box(m,(0,y,.13),(w-.06,.14,.10),hexc(col)*1.2,WOOD,bev=.02,snow=.6); pillow(m,w-.14,.09,.05,c=(0,y+.07,.135),seed=seed,nu=int(w/.2)+4,nv=5,lip=.012); [lathe(m,[(.028,0),(.02,.018),(.004,.022)],hexc(0x59646c),IRON,6,(0,0,0)) if 0 else None for _ in range(0)]
  return m
# ---------- 雪原 ----------
def pipe_burst(m):
  x,z=6.4,27.2; r=rg(5); ir=hexc(0x6d8391)
  for s in(-1,1):
    tube(m,[(x+s*.30,.3,z),(x+s*.9,.3,z),(x+s*1.78,.28,z)],.235,ir,IRON,18,.75); [tube(m,[(x+s*a-.04,.3,z),(x+s*a+.04,.3,z)],.295,ir*.85,IRON,18,.7) for a in(.98,1.66)]
    for i in range(8): a=i*np.pi/4+.2; lathe(m,[(.03,0),(.03,.03),(.012,.045)],ir*.7,IRON,6,(x+s*(.98+.045),.3+np.sin(a)*.262,z+np.cos(a)*.262)) if 0 else box(m,(x+s*(.98+.055),.3+np.sin(a)*.265,z+np.cos(a)*.265),(.035,.045,.045),ir*.65,IRON,rotm(-a,0,0),bev=.012)
    pillow(m,1.30,.30,.10,c=(x+s*1.05,.505,z),seed=6+s,nu=12,nv=7,lip=0,droop=.05); mound(m,(x+s*1.9,-.02,z),.62,.40,8+s)
  for i in range(9):                                       # 往外翻开的铁皮
    a=i*2*np.pi/9+.15
    for s in(-1,1): u=np.linspace(0,1,5); L=r.uniform(.22,.34); wd=.085*(1-u*.62)+.012; c=np.stack([s*(.31-.20*u-.02*u**3),.235+L*u**1.6,0*u],-1); B=np.stack([np.stack([c[:,0],c[:,1],c[:,2]+q*wd*(.235+L*u**1.6)/.235*.9],-1) for q in(-1,0,1)],1); B[:,1,1]+=.012; Rr=rotm(a,0,0); Pp=B@Rr.T+V(x,.3,z); grid(m,Pp,ir*1.05,IRON,None,.3,flip=s>0); grid(m,Pp*1.0+(-(B@Rr.T)*V(0,1,1)*.012),ir*.62,IRON,None,0,flip=s<0)
  for i in range(16): a=r.uniform(0,6.28); t=r.uniform(.3,1); d=nz(V(r.normal()*.55,np.sin(a),np.cos(a))); L=r.uniform(.14,.34)*(1.2 if d[1]>0 else .7); Q=frame(d); N=Mesh(); lathe(N,[(.055,0),(.062,L*.55),(.004,L)],hexc(0xc6e6f7)*r.uniform(.9,1.08),ICE,6,wob=.10,rng=r); m.join(N,np.stack([Q[:,0],Q[:,2],-Q[:,1]],1),V(x,.3,z)+d*.10)
  mound(m,(x,-.02,z+.1),.95,.10,3,16)
def jars_table(m): table(m,(3.4,0,30.6),1.95,.84,.76,rg(6)); mound(m,(2.56,0,30.92),.30,.09,2); mound(m,(4.245,0,30.28),.26,.08,3)
def waterhouse(m):
  """石水房：大块石头砌的矮房，三扇小窗的石框，屋顶边一圈石檐和积雪，侧面石阶"""
  x,z=10.,22.; S=3.2; H=1.5; r=rg(7); b=S/2
  for R,o in((np.eye(3),(x,0,z+b-.14)),(rotm(0,math.pi,0),(x,0,z-b+.14)),(rotm(0,math.pi/2,0),(x+b-.14,0,z)),(rotm(0,-math.pi/2,0),(x-b+.14,0,z))): stonewall(m,V(*o),S,H-.10,.30,r,R,(.52,.30),0x8a949d,.10,.45)
  box(m,(x,H/2,z),(S-.42,H-.12,S-.42),hexc(0x4d565e),STONE)
  for i in range(6):
    for j in range(6):
      if (i,j) in((1,2),(1,3),(2,2),(2,3)): continue
      a=-S/2-.12+(i+.5)*(S+.24)/6; c=-S/2-.12+(j+.5)*(S+.24)/6; box(m,(x+a,H-.02+r.normal()*.006,z+c),((S+.24)/6-.018,.17,(S+.24)/6-.018),hexc(0x99a3ab)*(1+r.normal()*.08),STONE,bev=.035,jit=.008,rng=r,snow=.5)
  for (cx,cz,w,d,s) in((x+.95,z,1.35,3.2,1),(x-.85,z-1.18,1.5,.85,2),(x-.85,z+1.13,1.5,.95,3)): pillow(m,w,d,.17,c=(cx,H+.06,cz),seed=s,nu=12,nv=14,lip=.02,droop=.04)
  def frame_(c,R):
    c=V(*c)
    for a,b2,w,h in((0,.60,1.36,.20),(0,-.60,1.36,.18),(-.60,0,.18,1.02),(.60,0,.18,1.02)): box(m,c+R@V(a,b2,0),(w,h,.20),hexc(0xa3adb5)*(1+r.normal()*.05),STONE,R,bev=.035,snow=.5)
  frame_((x,.8,z+b+.03),np.eye(3)); frame_((x+b+.03,.8,z),rotm(0,math.pi/2,0)); frame_((x-.85,H+.05,z-.1),rotm(-math.pi/2,0,0)); icicles(m,(x-1.55,H-.10,z+b+.12),(x-.72,H-.10,z+b+.12),6,r,.08,.3); icicles(m,(x+.72,H-.10,z+b+.12),(x+1.6,H-.10,z+b+.12),6,r,.08,.34); icicles(m,(x+b+.12,H-.10,z-1.5),(x+b+.12,H-.10,z+1.5),12,r,.08,.3)
  for a,c,e,f,h in STEPS:
    n=2 if f-e<1 else 3
    for k in range(n): w=(c-a)/n; q=(a+(k+.5)*w,h-.09,(e+f)/2); box(m,q,(w-.014,.18,f-e+.03),hexc(0x98a1a9)*(1+r.normal()*.07),STONE,bev=.03,jit=.006,rng=r,snow=.35)
    stonewall(m,V((a+c)/2,-.10,(e+f)/2),c-a-.05,h-.06,f-e-.02,r,None,(.4,.2),0x7f8992,.1,.2)
  drift(m,(x-b,0,z+b),(x+b+.1,0,z+b),.45,.20,21); drift(m,(x+b,0,z+b+.1),(x+b,0,z-b),.5,.26,22); mound(m,(x+b+.1,-.02,z+b+.1),.6,.3,5)
  # 房子后面来水的木槽
  trough(m,[(x+.6,1.95,z-1.2),(x+3.4,2.9,z-6.4)],r,legs=[.45],ground=.4,ice=True)
def mould_table(m):
  x,z=3.2,20.6; r=rg(8); box(m,(x,.42,z),(1.30,.72,1.30),hexc(DARK)*1.1,WOOD,bev=.03)
  for i in range(7): box(m,(x,.80,z-.66+i*.22),(1.56,.085,.212),hexc(RAW)*(1+r.normal()*.08),WOOD,bev=.014,jit=.003,rng=r)
  for a in(-1,1):
    for b in(-1,1): box(m,(x+a*.66,.40,z+b*.66),(.15,.80,.15),hexc(DARK),WOOD,bev=.02); box(m,(x+a*.74,.80,z+b*.74),(.10,.115,.10),hexc(0x59646c),IRON,bev=.012)
  for a in(-1,1): box(m,(x+a*.68,.30,z),(.05,.14,1.2),hexc(RAW)*.85,WOOD,bev=.012); box(m,(x,.30,z+a*.68),(1.2,.14,.05),hexc(RAW)*.85,WOOD,bev=.012)
  for a,b in((0,-1.),(-1.,0)): p=V(x+a*.98,0,z+b*.98); lantern(m,(p[0],.02+0,p[2]),r,1.55) if 0 else None
  mound(m,(x-.7,0,z+.7),.36,.10,3); mound(m,(x+.8,0,z-.5),.42,.14,4)
def shed(m):
  a,b=-10.5,20.4; r=rg(9); R=rotm(.16,0,0)
  for p,q in((-1.7,-1.2),(1.7,-1.2),(-1.7,1.2),(1.7,1.2)): y=2.45-.16*q-.1; log(m,(a+p,-.1,b+q),(a+p,y,b+q),.095,r,DARK,.2,False,9); mound(m,(a+p,0,b+q),.34,.14,int(p*3+q*5)+20)
  box(m,(a,1.18,b-1.30),(3.36,2.30,.03),hexc(RED)*.55,PAINT,bev=.004); box(m,(a-1.80,1.10,b-.55),(.03,2.15,1.33),hexc(RED)*.55,PAINT,bev=.004); planks(m,(a,0.02,b-1.26),3.42,2.35,r,None,.21,.05,RED,snow=.2); planks(m,(a-1.76,.02,b-.55),1.35,2.2,r,rotm(0,-math.pi/2,0),.21,.05,RED,snow=.2)
  for q in(-1.2,1.2): log(m,(a-1.95,2.34-.16*q,b+q),(a+1.95,2.34-.16*q,b+q),.085,r,DARK,.3,True,9)
  for i in range(16): box(m,(a-2.1+(i+.5)*4.2/16,2.46,b),(.255,.05,3.35),hexc(RED)*(1+r.normal()*.07),PAINT,R,bev=.012,grain=2)
  box(m,(a,2.46-.16*1.68,b+1.68),(4.24,.14,.05),wh,PAINT,R,bev=.014); [box(m,(a+s*2.12,2.46,b),(.05,.14,3.36),wh,PAINT,R,bev=.014) for s in(-1,1)]
  pillow(m,4.1,3.2,.32,R,(a,2.485,b),seed=40,nu=26,nv=22,lip=.07,droop=.09,lump=.3); icicles(m,(a-2.0,2.10,b+1.72),(a+2.0,2.10,b+1.72),17,r,.08,.40)
  # 木屑堆、木料、工具、锯木架
  f=noise2(5); th=np.arange(19)*2*np.pi/18; P=np.stack([np.stack([k*(1+.10*f(np.sin(th)*2,np.cos(th)*2))*np.sin(th)*.82,np.full(19,h),k*(1+.10*f(np.sin(th)*2,np.cos(th)*2))*np.cos(th)*.82],-1) for k,h in((.02,.74),(.22,.64),(.5,.38),(.8,.12),(1.05,-.05))])+V(a+.8,0,b-.3); P[:,-1]=P[:,0]; grid(m,P,hexc(0xe2bd80),FINE,P[...,[0,2]].reshape(-1,2)*1.5,0,True); [box(m,(a+.8+r.normal()*.5,.04+max(0,.5-abs(r.normal())*.4)*0,b-.3+r.normal()*.5),(.09,.012,.03),hexc(0xeccb92),FINE,rotm(r.normal()*.4,r.uniform(0,6),0),bev=.003) for _ in range(26)]
  for i in range(9): box(m,(a-1.1+r.normal()*.03,.09+(i//3)*.09,b-.75+(i%3)*.20),(.95+r.uniform(-.1,.15),.07,.17),hexc(RAW)*(1+r.normal()*.1),WOOD,bev=.012,jit=.004,rng=r)
  for i,(q,h,c) in enumerate(((-1.0,1.55,0x59646c),(-.55,1.62,0x59646c),(0.1,1.6,0x59646c))): box(m,(a+q,h,b-1.20),(.04,.50,.03),hexc(RAW),WOOD,bev=.01); box(m,(a+q+(.07 if i<2 else 0),h+.22,b-1.19),(.20 if i<2 else .34,.11,.035),hexc(c),IRON,bev=.012)
  tube(m,[(a+1.25,1.70+.16*np.cos(t),b-1.19+.0) if 0 else (a+1.25+.17*np.sin(t),1.65+.17*np.cos(t),b-1.19) for t in np.linspace(0,2*np.pi,15)],.022,hexc(0xc9a56a),WOOL,6,0,False); lantern(m,(a+1.45,1.62,b+1.12),k=1.1)
  # 实验二：长桌和两排挂冰条的架子
  A,B=-7.4,24.6; table(m,(A,0,B),2.05,.94,.76,r)
  for i in range(3):
    for s in(-1,1): box(m,(A+s*.62,.85,B-.27+i*.27),(.085,.19,.095),hexc(DARK),WOOD,bev=.014)
  for i in range(7): add_org(m,ROCKS[i%3],hexc(0x7e8891),ROCK,.2,rotm(0,i,0),(A+.80+r.normal()*.07,.80+.045*(i%2),B-.1+r.normal()*.13),.062)
  mound(m,(A-.895,0,B+.37),.30,.09,6); mound(m,(A+.895,0,B-.37),.28,.08,7)
  # 水桶
  X,Z=-10.2,22.4; n=16
  for i in range(n): t=i*2*np.pi/n; R2=rotm(0,t,0)@rotm(.105,0,0); box(m,V(X,.385,Z)+rotm(0,t,0)@V(0,0,.455),(.186,.78,.045),hexc(RAW)*(1+r.normal()*.08),WOOD,R2,bev=.012,snow=.3)
  for y,q in((.16,.445),(.60,.495)): tube(m,[(X+q*np.sin(t),y,Z+q*np.cos(t)) for t in np.linspace(0,2*np.pi,25)],.017,hexc(0x59646c),IRON,6,0,False)
  th=np.arange(17)*2*np.pi/16; P=np.stack([np.stack([k*np.sin(th),np.zeros(17),k*np.cos(th)],-1) for k in(.01,.25,.45)])+V(X,.60,Z); grid(m,P,hexc(0x4c9cc4),ICE,None,0,True); mound(m,(X,0,Z),.78,.12,9,16)
def snowball_deco(m,p,seed): pass
