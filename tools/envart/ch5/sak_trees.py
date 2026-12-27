#!/usr/bin/env python3
"""第五章八种樱花树和回声大树的树形（长法在 tree6.py）。sakura.py 调用。
A B C 染井吉野（伞形）；D 垂枝樱；E 八重樱（矮圆、深粉）；F 山樱（高、分层、带嫩叶）；G 斜着长的老树；H 几根细干的小树。
A、B、C 朝 +X 方向各有一根横枝，挂竹管的三棵树转好方向以后，竹管就挂在这根枝上（位置写进 pipe_limb.json，props5.py 用它做红绳）。"""
from tree6 import *
def crown(r,n,R,top,bot,lobes=.12,void=5,shell=.65,cx=(0.,0.),sq=1.,vr=(.35,.65)):
  """树冠里撒空位：top(q)、bot(q) 是上下沿（q = 离中心 / 半径）；外沿起伏，再挖几个透光的空"""
  ph=r.random(4)*6.283; A=[]
  while len(A)<n:
    x,z=r.uniform(-1.25,1.25,2)*R; a=np.arctan2(z,x); Rm=R*(1+lobes*np.sin(2*a+ph[0])+lobes*.8*np.sin(3*a+ph[1])+lobes*.5*np.sin(5*a+ph[2])); q=np.hypot(x,z/sq)/Rm
    if q>1: continue
    t=top(q)+.09*R*np.sin(x*6.2/R+ph[3])*np.cos(z*5.6/R+ph[0]); b=bot(q)
    if t<=b: continue
    u=r.random(); A.append((x+cx[0],t-(t-b)*(u**1.7 if r.random()<shell else u),z+cx[1]))
  A=np.array(A); hi=A[:,1].max()
  for _ in range(void):
    c=A[int(r.integers(len(A)))]; q=np.hypot(c[0]-cx[0],c[2]-cx[1])/R
    if q<.35: continue
    A=A[np.linalg.norm((A-c)*[1,1.25,1],axis=1)>r.uniform(*vr)*R/3.3]
  return A
def limb(S,st,a,L,h,r,rise=.42,sag=.80,wob=.12):
  """一根主枝：先往上窜，再往外弯平，梢微微翘"""
  d=np.array([np.cos(a),0,np.sin(a)]); p=S.P[st]; dy=h-p[1]; return S.path([p,p+d*L*.20+[0,dy*rise,0],p+d*L*.56+[0,dy*sag,0]+r.normal(0,wob,3),p+d*L+[0,dy,0]],st)
droop=lambda R,k=.7,u=.10,d=-.10:(lambda p:np.array([0,u,0]) if np.hypot(p[0],p[2])<R*k else np.array([0,d,0]))
def somei(seed,R,H,lean,az,th=1.35,base=.30,bots=(2.75,.95),pipe=None,Dk=.42,n=2600,void=6,flat=1.75):
  r=np.random.default_rng(seed); S=Skel(.2); S.rng=r; fork=np.array([lean*.5,th,r.normal(0,.08)]); tr=S.path([[0,-.5,0],[-lean*.12,.35,.03],[lean*.16,.85,-.04],fork]); nt=len(tr)
  if pipe: x,h=pipe; f=S.P[tr[-1]]; S.pl=S.path([f,[f[0]*.6+.06,f[1]+(h-f[1])*.52,.02],[x*.62,h-.13,.0],[x,h,.0],[x+.62,h+.22,.10],[R*.74,h+.18,.22]],tr[-1])
  for k,(a,L,h) in enumerate(az): limb(S,tr[-1-(k%3)],a,L*R,h,r)
  f=S.P[tr[-1]]; S.path([f,f+[r.normal(0,.15),(H-f[1])*.30,r.normal(0,.15)],f+[r.normal(0,.3),(H-f[1])*.66,r.normal(0,.3)]],tr[-1])
  A=crown(r,n,R,lambda q:H-flat*q**2.3,lambda q:bots[0]-bots[1]*q**1.6+(1-ss(.0,.35,q))*.9,void=void); fk=f.copy()
  S.grow(A,lambda i:i>=nt and np.linalg.norm(S.P[i]-fk)>.80,1.3,Dk,droop(R),r); return S.finish(.0062,base)
def cloudy(seed,R,H,lean,az,th=1.35,base=.33,pipe=None,pl=None):
  """一团一团的樱花：先定十来个分得开的大花团（S.lobes：中心和半径），大枝一直伸到每个团底下，细枝只在团里长"""
  r=np.random.default_rng(seed); S=Skel(.2); S.rng=r; tr=S.path([[0,-.5,0],[-lean*.12,.35,.03],[lean*.16,.85,-.04],[lean*.5,th,r.normal(0,.06)]]); nt=len(tr); f=S.P[tr[-1]].copy(); LB=[]
  def twig(st,c,ry,k=.45):
    p=S.P[st]; e=np.array(c)-[0,ry*k,0]; m=(p+e)/2+[0,-.10*np.linalg.norm(e-p),0]+r.normal(0,.05,3); return S.path([p,m,e],st)
  if pipe:
    x,h=pipe; S.pl=S.path([f,[f[0]*.6+.06,f[1]+(h-f[1])*.52,.02],[x*.62,h-.13,.0],[x,h,.0],[x+.62,h+.22,.10],[R*.70,h+.30,.22]],tr[-1]); LB+=[(R*.80,h+.78,.30,1.06,.72),(R*.42,h+1.28,-.42,.98,.74)]; twig(S.pl[-3],LB[1][:3],.74)
  for k,(a,L,h) in enumerate(az):                          # 每根大枝：梢上一大团，半路分一根枝到旁边高一点的一团
    b=limb(S,tr[-1-(k%2)],a,L*R*.86,h-.30,r,.46,.84,.07); d=np.array([np.cos(a),0,np.sin(a)]); s=r.uniform(.92,1.12); LB.append((*(d*L*R*1.04+[0,h+.10,0]),1.02*s,.74*s)); a3=a+(.42 if k%2 else -.40); s3=r.uniform(.60,.74); e3=np.array([np.cos(a3),0,np.sin(a3)]); LB.append((*(e3*L*R*1.12+[0,h-.42,0]),s3,.52)); twig(b[-2],LB[-1][:3],.2)
    a2=a+(.62 if k%2 else -.58)*r.uniform(.85,1.15); d2=np.array([np.cos(a2),0,np.sin(a2)]); s=r.uniform(.80,1.0); c=(*(d2*L*R*.66+[0,h+r.uniform(.78,1.05),0]),.94*s,.72*s); LB.append(c); twig(b[len(b)//2],c[:3],c[4])
  t=S.path([f,f+[r.normal(0,.12),(H-f[1])*.34,r.normal(0,.12)],[lean*.2,H-.95,r.normal(0,.15)]],tr[-1]); LB.append((lean*.2,H-.40,0.,1.10,.76)); c=(-lean*1.6-.3,H-.95,.75*(1 if r.random()<.5 else -1),.98,.72); LB.append(c); twig(t[len(t)//2],c[:3],c[4])
  S.lobes=np.array(LB,float); A=[]
  for x,y,z,a,b in LB:
    n=int(210*a*a); d=nz(r.normal(0,1,(n,3))); u=r.uniform(.40,.97,n)[:,None]**.7; A.append(np.array([x,y,z])+d*u*[a,b,a])
  A=np.vstack(A); S.grow(A,lambda i:i>=nt and min(np.linalg.norm((S.P[i]-q[:3])/[q[3],q[4],q[3]]) for q in S.lobes)<1.25,1.0,.34,lambda p:np.array([0,.06,0]),r); return S.finish(.0062,base)
def lobed(S,LB,r,can,rt,base,Dk=.34,up=.06,n=210,Di=1.0):
  """花团定好以后：细枝只在团里长"""
  S.lobes=np.array(LB,float); A=[]
  for x,y,z,a,b in LB: k=int(n*a*a); d=nz(r.normal(0,1,(k,3))); A.append(np.array([x,y,z])+d*(r.uniform(.40,.97,k)[:,None]**.7)*[a,b,a])
  S.grow(np.vstack(A),lambda i:can(i) and min(np.linalg.norm((S.P[i]-q[:3])/[q[3],q[4],q[3]]) for q in S.lobes)<1.25,Di,Dk,lambda p:np.array([0,up,0]),r); return S.finish(rt,base)
def twig(S,r,st,c,ry,k=.45,sag=.10):
  """从骨架第 st 节分一根枝到花团 c 底下"""
  p=S.P[st]; e=np.array(c[:3])-[0,ry*k,0]; m=(p+e)/2+[0,-sag*np.linalg.norm(e-p),0]+r.normal(0,.05,3); return S.path([p,m,e],st)
def lobe_of(S,C):
  """每朵花在哪个团上：团上的朝向、离团心多远（1=表面）、在团里的高低（-1 底 1 顶）、离第二近的团多远"""
  L=S.lobes; q=np.stack([np.linalg.norm((C-l[:3])/[l[3],l[4],l[3]],axis=1) for l in L],1); o=np.argsort(q,axis=1); a=np.arange(len(C)); l=L[o[:,0]]; rr=np.stack([l[:,3],l[:,4],l[:,3]],1); v=(C-l[:,:3])/rr; return nz(v/rr),q[a,o[:,0]],np.clip(v[:,1],-1,1),q[a,o[:,1]]
def skin(S,r,gap,size):
  """花团表面铺一层花把：团和团交叠的地方不铺，底下疏一点"""
  C=[];Z=[];X=[]
  for j,(x,y,z,a,b) in enumerate(S.lobes):
    n=int(12.57*((a*a*2+0)/2*.5+a*b*.5)*1.0/gap**2); i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); t=np.pi*(1+5**.5)*i+r.random()*6; d=np.stack([np.cos(t)*np.sin(ph),np.cos(ph),np.sin(t)*np.sin(ph)],1); d=nz(d+r.normal(0,.10,d.shape)); bump=1+.07*np.sin(d[:,0]*7+j)+.07*np.sin(d[:,2]*8+j*2)+.05*np.sin(d[:,1]*9+j*3); p=np.array([x,y,z])+d*bump[:,None]*r.uniform(.90,1.03,n)[:,None]*[a,b,a]
    m=(r.random(n)<np.where(d[:,1]<-.35,.62,1.))&np.all([np.linalg.norm((p-l[:3])/[l[3],l[4],l[3]],axis=1)>.90 for k,l in enumerate(S.lobes) if k!=j],axis=0); C.append(p[m]); Z.append(r.uniform(*size,m.sum())); X.append(nz(np.cross(d[m],r.normal(0,1,(m.sum(),3)))))
  return np.vstack(C),np.concatenate(Z),np.vstack(X)
def braid(S,base,r,n=3,turn=3.5):
  """树干外面几股拧着往上，顶上并进分叉"""
  o=[]; q=S.P[:]; T=np.linspace(0,1,9); Y=[-.35+1.62*t for t in T]; m=[i for i in range(len(S.P)) if S.main[i] and S.P[i][1]<1.35 and np.hypot(S.P[i][0],S.P[i][2])<.4]; m=sorted(m,key=lambda i:S.P[i][1]); yy=S.P[m][:,1]
  for k in range(n):
    a0=k*6.283/n+r.uniform(-.2,.2); w=base*r.uniform(.52,.62); P=[]
    for t,y in zip(T,Y): a=a0+turn*t; R_=base*(.74-.26*t)*(1-.62*ss(.45,1.,t)); P.append(np.array([np.interp(y,yy,S.P[m][:,0])+np.cos(a)*R_,y,np.interp(y,yy,S.P[m][:,2])+np.sin(a)*R_]))
    W=[w*(1.12-.34*t)*(1-.72*ss(.42,.95,t)) for t in T]; o+=[(P[i],P[i+1],W[i],W[i+1],.022,'r') for i in range(8)]
  S.r[m]*=.62+.34*ss(.45,1.15,yy); return o                                  # 芯子收细，外面几股才分得出来
def yae(seed):
  """八重樱：矮、圆，花团又大又挤，像一把绣球"""
  r=np.random.default_rng(seed); S=Skel(.18); S.rng=r; R=2.45; H=4.75; tr=S.path([[0,-.5,0],[-.06,.4,.04],[.03,.85,-.02],[.06,1.22,0]]); nt=len(tr); a0=r.random()*6; LB=[]
  for k in range(5):
    a=a0+k*1.257+r.uniform(-.16,.16); h=r.uniform(2.95,3.35) if k%2 else r.uniform(2.60,2.95); L=R*r.uniform(.64,.74); d=np.array([np.cos(a),0,np.sin(a)]); s=r.uniform(.92,1.1); c=(*(d*L+[0,h+.12,0]),.92*s,.74*s); LB.append(c); b=limb(S,tr[-1-k%3],a,L*.86,h-.28,r,.50,.86,.06)
    a2=a+.63; g=np.array([np.cos(a2),0,np.sin(a2)]); s=r.uniform(.86,1.04); c=(*(g*R*.40+[0,h+r.uniform(.72,.95),0]),.84*s,.68*s); LB.append(c); twig(S,r,b[len(b)//2],c,c[4])
  f=S.P[tr[-1]]; t=S.path([f,f+[.05,1.2,.05],[.05,H-.95,-.05]],tr[-1]); LB.append((.05,H-.55,-.05,.95,.72))
  return lobed(S,LB,r,lambda i:i>=nt,.0066,.27)
def yama(seed):
  """山樱：主干一分为二往上走，侧枝一层一层斜着向上，每根枝头一团花，层和层之间透空"""
  r=np.random.default_rng(seed); S=Skel(.2); S.rng=r; tr=S.path([[0,-.5,0],[.05,.6,.02],[.0,1.35,-.03],[.04,1.95,.03]]); nt=len(tr); f=S.P[tr[-1]]; L1=S.path([f,f+[.28,1.3,.10],f+[.30,2.9,.02],f+[.12,4.55,-.12]],tr[-1]); L2=S.path([f,f+[-.42,1.05,-.16],f+[-.78,2.4,-.22],f+[-.86,3.55,-.10]],tr[-1]); a=r.random()*6; LB=[(f[0]+.12,f[1]+4.80,-.12,.78,.74),(f[0]-.90,f[1]+3.78,-.10,.80,.68),(f[0]+.42,f[1]+3.55,.42,.74,.58)]
  for k in range(10):
    L=(L1,L2)[k%2]; i=L[int(np.clip((.10+.78*(k//2)/4.4)*len(L),1,len(L)-2))]; a+=2.39; p=S.P[i]; q=1.95*(1-.075*k)*r.uniform(.90,1.10); d=np.array([np.cos(a),0,np.sin(a)]); y=p[1]+q*r.uniform(.40,.62); s=r.uniform(.90,1.12)*(1-.025*k); b=limb(S,i,a,q*.90,y-.18,r,.36,.74,.05); LB.append((*(p*[1,0,1]+d*q+[0,y+.12,0]),.84*s,.54*s))
    if k<6: e=a+(.75 if k%2 else -.75); g=np.array([np.cos(e),0,np.sin(e)]); s=r.uniform(.60,.72); c=(*(p*[1,0,1]+g*q*.72+[0,y+.38,0]),s,s*.68); LB.append(c); twig(S,r,b[len(b)//2],c,c[4])
  return lobed(S,LB,r,lambda i:i>=nt,.0060,.27,up=.12)
def old(seed):
  """老树：粗干斜着长，一根长枝低低地伸出去，树冠歪向一边；花团一摊一摊搁在枝上"""
  r=np.random.default_rng(seed); S=Skel(.2); S.rng=r; tr=S.path([[-.22,-.55,0],[-.20,.25,.02],[.02,.85,.07],[.36,1.42,.03],[.66,1.90,-.05]]); nt=len(tr); f=S.P[tr[-1]].copy()
  lo=S.path([S.P[tr[-3]],[1.25,2.12,.18],[2.35,2.30,.30],[3.35,2.62,.22],[4.05,2.90,.10]],tr[-3]); LB=[(4.05,3.06,.10,.92,.62),(2.95,3.02,.62,.84,.56),(2.60,3.16,-.62,.86,.58)]; m=len(lo); twig(S,r,lo[int(m*.62)],LB[1],.5); twig(S,r,lo[int(m*.52)],LB[2],.5)
  for k,(a,L,h) in enumerate(((1.25,2.7,3.85),(-1.05,2.9,3.7),(2.55,2.3,4.15),(-2.35,2.2,4.0))):
    b=limb(S,tr[-1],a,L*.86,h-.28,r,.45,.82); d=np.array([np.cos(a),0,np.sin(a)]); o=f*[1,0,1]; s=r.uniform(.94,1.12); LB.append((*(o+d*L*1.02+[0,h+.10,0]),1.04*s,.70*s))
    for sg,l,u,w in((1,.66,.72,.88),(-1,.95,-.40,.70)): e=a+sg*(.62 if k%2 else -.62); g=np.array([np.cos(e),0,np.sin(e)]); s=r.uniform(.90,1.10); c=(*(o+g*L*l+[0,h+u,0]),w*s,w*.72*s); LB.append(c); twig(S,r,b[len(b)//2] if sg>0 else b[-3],c,c[4],.45 if sg>0 else .2)
  t=S.path([f,f+[.1,1.0,0],f+[.0,2.35,.1]],tr[-1]); LB+=[(f[0],4.62,.1,1.05,.70)]
  return lobed(S,LB,r,lambda i:i>=nt and np.linalg.norm(S.P[i]-f)>.75,.0062,.44)
def young(seed):
  """几根细干的小树：每根梢上一小团，干和干之间再低低地塞几团"""
  r=np.random.default_rng(seed); S=Skel(.17); S.rng=r; a0=r.random()*6; LB=[]
  for k in range(4):
    a=a0+k*1.571+r.uniform(-.3,.3); d=np.array([np.cos(a),0,np.sin(a)]); H=r.uniform(3.2,4.2); q=r.uniform(.85,1.35); e=S.path([d*.07-[0,.4,0],d*.20+[0,H*.25,0],d*.42+[0,H*.58,0]+r.normal(0,.07,3),d*q+[0,H-.30,0]]); s=r.uniform(.90,1.12); LB.append((*(d*q+[0,H-.05,0]),.74*s,.60*s))
    b=a+r.uniform(.6,.9); g=np.array([np.cos(b),0,np.sin(b)]); s=r.uniform(.54,.66); c=(*(g*1.12+[0,H*.66+.12,0]),s,s*.80); LB.append(c); twig(S,r,e[int(len(e)*.50)],c,c[4])
  S.path([[.02,-.4,.03],[-.05,1.1,.02],[.06,2.5,-.05],[.0,3.75,.04]]); LB.append((0,4.02,.04,.78,.62)); return lobed(S,LB,r,lambda i:S.P[i][1]>1.15,.0055,.105,Dk=.30,up=.12)
def shidare(seed):
  """垂枝樱：几根枝先往上拱、再弯下来，细长的枝一条条垂着，长短差得多"""
  r=np.random.default_rng(seed); S=Skel(.2); S.zigm=.015; S.zig=.04; S.rng=r; tr=S.path([[0,-.5,0],[-.14,.5,.05],[-.02,1.35,.06],[.10,2.15,.02]]); a0=r.random()*6; tops=[]; LB=[(.10,5.42,.02,.92,.52)]
  for k in range(8):
    a=a0+k*.785+r.uniform(-.22,.22); d=np.array([np.cos(a),0,np.sin(a)]); L=r.uniform(1.75,2.55); h=r.uniform(4.3,5.35) if k%3 else 5.6; p=S.P[tr[-1-k%3]]; hh=h-p[1]; sw=np.array([-d[2],0,d[0]])*r.normal(0,.16); e=S.path([p,*[p+d*L*u+sw*np.sin(u*2.6)+[0,hh*v,0] for u,v in((.07,.30),(.17,.60),(.30,.83),(.46,.965),(.62,1.),(.78,.955),(.91,.84),(1.,.66))]],tr[-1-k%3]); tops+=[(i,d) for i in e[4:]]; m=S.P[e[int(len(e)*.62)]]; s=r.uniform(.88,1.10); LB.append((m[0],m[1]+.10,m[2],.80*s,.42*s)); m=S.P[e[-3]]; LB.append((m[0],m[1]+.06,m[2],.58*s,.34*s))
    for j in(int(len(e)*.42),int(len(e)*.62)):               # 每根再岔两根小的
      b=a+(1 if j%2 else -1)*r.uniform(.55,.95); g=np.array([np.cos(b),0,np.sin(b)]); q=S.P[e[j]]; l=r.uniform(.7,1.15); m=S.path([q,q+g*l*.28+[0,.12,0],q+g*l*.55+[0,.17,0],q+g*l*.80+[0,.05,0],q+g*l+[0,-.20,0]],e[j]); tops+=[(i,g) for i in m[1:]]
  used=[]
  for t in r.permutation(len(tops)):
    i,d=tops[t]; p=np.array(S.P[i]); sd=np.array([-d[2],0,d[0]])
    if any(np.hypot(p[0]-u[0],p[2]-u[2])<.18 for u in used) or len(used)>=88: continue
    used.append(p); rr=np.hypot(p[0],p[2]); y0=max(1.05,p[1]-.45-(3.6*r.random()**1.5)*(.55+.45*min(rr/1.6,1))); L=p[1]-y0; o=d*r.uniform(.10,.30)+sd*r.normal(0,.12); w=r.normal(0,.035,3)*[1,0,1]
    S.path([p,p+o*.42+[0,.035,0],p+o*.78+[0,-.08,0],p+o*1.0+w+[0,-.14-L*.38,0],p+o*1.05-w*.6+[0,-L,0]],i)
  S.lobes=np.array(LB,float); return S.finish(.0052,.27)
def flexof(S,k=1.):
  """随风摆多少：粗枝不动，细梢动得多"""
  return np.clip(k*(.34*np.exp(-S.r/.016)*(1-np.exp(-S.dep/2.5))),0,1)
def bunches(S,r,rm,every,size,jit=.05,rstep=None):
  """沿细枝挂花：一把一把，左右错开；枝梢的小一点。返回 位置、大小、枝的走向、第几节"""
  C=[];Z=[];X=[];K=[];acc={}
  for i in S.order:
    p=S.par[i]
    if p<0: continue
    v=S.P[i]-S.P[p]; L=np.linalg.norm(v); acc[i]=acc.get(p,r.random()*every)+L
    if S.r[i]>rm: acc[i]=r.random()*every; continue
    d=v/(L+1e-9)
    while acc[i]>every: acc[i]-=every*r.uniform(.8,1.2); o=nz(np.cross(d,r.normal(0,1,3))); C.append(S.P[p]+v*r.random()+o*r.uniform(.3,1.2)*jit); Z.append(r.uniform(*size)*(.70+.30*np.clip(S.tip[i]/.35,0,1))); X.append(d); K.append(i)
    if not S.ch[i]: C.append(S.P[i]+d*.02); Z.append(size[0]*.78); X.append(d); K.append(i)
  return np.array(C),np.array(Z),np.array(X),np.array(K)
def sprays(S,r,rm,step,length,skip=.0):
  """中景：一小枝一小枝的花（顺着枝条放的长卡片）"""
  C=[];Z=[];X=[];K=[]
  for c,_ in S.chains():
    q=S.P[c]; m=S.r[c]<=rm
    if not m.any(): continue
    j=max(0,int(np.argmax(m))-1); q=q[j:]; ids=c[j:]; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); L=s[-1]
    if L<.10: continue
    n=max(1,int(round(L/step)))
    for k in range(n):
      t=L-(k+.5)*L/n; p=np.array([np.interp(t,s,q[:,a]) for a in range(3)]); e=np.array([np.interp(min(t+.12,L),s,q[:,a]) for a in range(3)])-np.array([np.interp(max(t-.12,0),s,q[:,a]) for a in range(3)])
      if r.random()<skip: continue
      C.append(p+r.normal(0,.03,3)); Z.append(length*r.uniform(.88,1.15)*np.clip(.62+.5*L/n/step,.65,1.08)); X.append(nz(e)); K.append(ids[int(np.argmin(np.abs(s-t)))])
  return np.array(C),np.array(Z),np.array(X),np.array(K)
def clumps(C,Z,X,K,r,cell,size,mean):
  """远景：相邻的花并成一团，团的大小跟着花的多少走"""
  g=np.floor(C/cell+r.random(3)).astype(int); _,inv=np.unique(g,axis=0,return_inverse=True); inv=inv.ravel(); n=inv.max()+1; w=Z**2; W=np.bincount(inv,w,n); c=np.stack([np.bincount(inv,w*C[:,j],n)/W for j in range(3)],1); x=nz(np.stack([np.bincount(inv,w*X[:,j],n) for j in range(3)],1)); k=np.zeros(n,int); k[inv]=K; m=W>.12*np.median(W); return c[m],size*np.clip((W[m]/mean)**.45,.55,1.30),x[m],k[m]
SPEC=dict(
 A=lambda:cloudy(3,3.30,5.35,.42,[(1.35,.72,3.75),(2.75,.78,3.45),(4.25,.72,3.95)],pipe=(.676,3.28)),
 B=lambda:cloudy(11,3.45,5.30,-.30,[(1.00,.74,3.70),(2.20,.80,3.30),(3.55,.72,3.60),(5.00,.76,3.35)],th=1.25,base=.33,pipe=(.62,3.90)),
 C=lambda:cloudy(24,3.10,5.80,.62,[(1.75,.80,4.00),(3.15,.74,3.50),(4.70,.80,4.10)],th=1.50,base=.31,pipe=(.69,2.96)),
 D=lambda:shidare(5),E=lambda:yae(7),F=lambda:yama(9),G=lambda:old(13),H=lambda:young(17))
