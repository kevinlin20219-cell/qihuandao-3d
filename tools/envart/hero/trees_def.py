#!/usr/bin/env python3
"""通用精修的树：每一团叶子放在哪、多大，都是手定的（PADS），不是随机撒球。
结构：树干（脚下板根）→ 主枝伸进每个叶团 → 叶团 = 几个扁圆并成的一整块，里面一个实心芯子，外面挂叶簇。
明暗按「团」算：法线取叶团的大形，顶上亮、侧面中、底下暗；单片叶子只在交界处打碎。
顶点色：R 天光遮蔽，G 随风摆多少，B 随机（叶）/ 青苔（木），A 255=叶 0=木。贴图排版见 leaf_bl.py。
用法：python3 trees_def.py mid 只做中模；python3 trees_def.py   → 写进 site/models/hero_v1/trees.wasm"""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import heropack
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def cell(x,y,w,h,m=3): return((x+m)/1024,(y+m)/1024,(x+w-m)/1024,(y+h-m)/1024)
DENSE,LOOSE,SPRAY,BARK,CARP,DROOP=cell(0,0,512,512),cell(512,0,512,512),cell(0,512,512,512),cell(512,512,256,512,2),cell(768,512,256,256),cell(768,768,256,256)
class M:
  def __init__(s,flat=False): s.p=[];s.n=[];s.u=[];s.c=[];s.i=[];s.k=0;s.flat=flat
  def add(s,p,n,u,c,i):
    if s.flat and len(p)==5: p=np.asarray(p,float); p=p[:4]+(p[4]-p[:4].mean(0))*.45; n,u,c=(np.asarray(x)[:4] for x in(n,u,c)); i=[[0,1,2],[0,2,3]]   # 中模：一簇叶子两个面，不拱起来
    s.p.append(np.asarray(p,float)); s.n.append(np.asarray(n,float)); s.u.append(np.asarray(u,float)); s.c.append(np.asarray(c,float)); s.i.append(np.asarray(i,int)+s.k); s.k+=len(p)
  def out(s):
    p,n,u,c,i=(np.concatenate(x) for x in(s.p,s.n,s.u,s.c,s.i)); return dict(p=p.astype('f4'),n=np.c_[np.round(nz(n)*127),np.zeros(len(n))].astype('i1'),u=np.round(np.clip(u,0,1)*65535).astype('u2'),c=np.round(np.clip(c,0,1)*255).astype('u1'),i=i.astype('u2'))
def bez(a,b,c,n): t=np.linspace(0,1,n)[:,None]; return(1-t)**2*a+2*t*(1-t)*b+t*t*c
REC=None   # 雕树干时（trunk_bl.py）只要骨架：把每根管子记下来，不出面
def tube(m,P,R,sides,rep,ao,wind=None,moss=None,shape=None,v0=0.):
  """沿一串点做管子。shape(角度,环号)→半径倍数，用来做板根和棱。树皮竖着贴，长了就来回翻着接，看不出接缝"""
  if REC is not None: REC.append(dict(P=np.asarray(P,float),R=np.asarray(R,float),wind=wind,trunk=shape is not None,twig=sides==4 and shape is None)); return
  P=np.asarray(P,float); R=np.asarray(R,float); n=len(P); T=nz(np.gradient(P,axis=0)); ref=np.array([1.,0,0]) if abs(T[0][0])<.8 else np.array([0,0,1.]); X=nz(np.cross(np.cross(T[0],ref),T[0])); th=np.linspace(0,2*np.pi,sides+1); V=np.zeros((n,sides+1,3)); 
  for k in range(n):
    X=nz(X-T[k]*(X@T[k])); Y=np.cross(T[k],X); f=np.array([shape(a,k) for a in th]) if shape else np.ones(sides+1); V[k]=P[k]+((np.cos(th)*f)[:,None]*X+(np.sin(th)*f)[:,None]*Y)*R[k]
  dA=np.roll(V[:,:-1],-1,1)-np.roll(V[:,:-1],1,1); dA=np.concatenate([dA,dA[:,:1]],1); N=nz(np.cross(dA,np.gradient(V,axis=0))); O=V-P[:,None]; N*=np.where((N*O).sum(-1,keepdims=True)<0,-1,1)
  L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]/2.+v0
  uv=np.zeros((n,sides+1,2)); uv[...,0]=np.linspace(0,rep,sides+1)[None]/16; uv[...,1]=L[:,None]/16   # 木头的贴图坐标 = 第几张树皮（1 张 = 1 米宽 2 米高）÷16，着色器里乘回来接着铺
  A=np.broadcast_to(np.asarray(ao,float).reshape(-1,1) if np.ndim(ao)<2 else ao,(n,sides+1)); W=np.zeros(n) if wind is None else wind; Mo=np.zeros((n,sides+1)) if moss is None else moss(V,N)
  C=np.stack([A,np.broadcast_to(np.asarray(W)[:,None],A.shape),Mo,np.zeros_like(A)],-1); a=np.arange(n-1)[:,None]*(sides+1)+np.arange(sides)[None]; F=np.stack([np.stack([a,a+sides+1,a+1],-1),np.stack([a+1,a+sides+1,a+sides+2],-1)],2).reshape(-1,3); q=V.reshape(-1,3); fn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); bad=(fn*N.reshape(-1,3)[F[:,0]]).sum(1)<0; F[bad]=F[bad][:,[0,2,1]]
  m.add(q,N.reshape(-1,3),uv.reshape(-1,2),C.reshape(-1,4),F)
def sdf(E,p,k=.35):
  """几个扁圆并成一团。E：每行 中心3 半径3；返回距离和向外的法线（大形）"""
  d=np.full(len(p),9.); 
  for e in E:
    q=(p-e[:3])/e[3:]; l=np.linalg.norm(q,axis=1); x=(l-1)*l/np.maximum(np.linalg.norm(q/e[3:],axis=1),1e-6); h=np.clip(.5+.5*(d-x)/k,0,1); d=d*(1-h)+x*h-k*h*(1-h)
  return d
def grad(E,p,e=.03): return nz(np.stack([sdf(E,p+np.eye(3)[a]*e)-sdf(E,p-np.eye(3)[a]*e) for a in range(3)],-1))
FIB=lambda n:(lambda i:np.stack([np.cos(i*2.39996)*np.sqrt(1-(1-2*(i+.5)/n)**2),1-2*(i+.5)/n,np.sin(i*2.39996)*np.sqrt(1-(1-2*(i+.5)/n)**2)],-1))(np.arange(n))
SKY=(lambda d:d[d[:,1]>-.25])(FIB(60))
def sky(p,ALL,skip=.25):
  """这一点朝上看，天被别的叶团挡掉多少（解析求交，不用射线库）"""
  o=np.zeros(len(p)); w=(SKY[:,1]+.45); w/=w.sum()
  for d,wi in zip(SKY,w):
    q=p+d*skip; hit=np.zeros(len(p))
    for e in ALL: a=(q-e[:3])/(e[3:]*.94); b=d/(e[3:]*.94); A=b@b; B=a@b; C=(a*a).sum(1)-1; D=B*B-A*C; t=(-B+np.sqrt(np.maximum(D,0)))/A; hit=np.maximum(hit,((D>0)&(t>0))*np.clip(t*np.sqrt(A)*.9,0,1))
    o+=wi*(1-hit*.92)
  return o
def cross(Q,E):
  """主枝从哪里钻进自己那团叶子：在那一圈挂上小叶子，遮住接口"""
  t=np.linspace(0,1,60); P=np.stack([np.interp(t*(len(Q)-1),np.arange(len(Q)),Q[:,c]) for c in range(3)],1); k=np.nonzero(sdf(E,P)<.10)[0]; w=t[k[0]] if len(k) else .75; return np.clip([w-.07,w-.04,w-.02,w,w+.02,w+.05,w+.09],.3,.98)
def carved(m,nm,T):
  """把 trunk_bl.py 雕好的树干拼进来。遮蔽 = 雕的时候打射线算的 × 越往叶团里钻越暗；青苔：根背上、朝上的地方"""
  z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'trunks',nm+'.npz')); p,n,l,b=z['p'].astype(float),z['n'].astype(float),z['l'],z['b']; r0=T['r']; ao=z['ao']*np.where(b,np.interp(l,[0,.45,.80,1],[.86,.80,.66,.46]),np.interp(p[:,1],[-.4,.1,.9,T['h']*.7,T['h']*1.2],[.55,.80,1.,.86,.40])); ALL_=T.get('_all'); ao=ao if ALL_ is None else ao*(lambda sd_:np.where(p[:,1]>1.2,np.interp(sd_,[-.35,-.05,.30,.9],[.34,.46,.72,1.]),1.))(np.min([np.linalg.norm((p-e[:3])/(e[3:]),axis=1)*e[3:].min()-e[3:].min() for e in ALL_],0)); mo=np.clip(1.05-p[:,1]/(1.5*r0+.35),0,1)*np.clip(n[:,1]*1.3+.42,0,1); m.add(p,n,z['uv']/16.,np.stack([np.clip(ao,0,1),np.where(b,l*.16,0),mo,z['s']*.40],-1),z['i'])
def thin(m,nm,LQ):
  """雕好的主枝，越往叶团里收得越细，末梢只剩一根细枝：不然从底下看是一截平切的粗木头停在叶子前面"""
  b=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'trunks',nm+'.npz'))['b'].astype(bool); p=m.p[0]; t=np.linspace(0,1,40); A=np.concatenate([np.stack([np.interp(t*(len(Q)-1),np.arange(len(Q)),np.asarray(Q)[:,c]) for c in range(3)],1) for Q,_ in LQ]); tt=np.concatenate([t*g for _,g in LQ]); k=np.nonzero(b)[0]
  from scipy.spatial import cKDTree; i=cKDTree(A).query(p[k])[1]; f=np.interp(tt[i],[.35,.60,.80,1.],[1.,.66,.34,.10]); p[k]=A[i]+(p[k]-A[i])*f[:,None]
def tree(T,far=False,nm=None):
  """T：dict(seed, h 树干高, lean, r 树干粗, roots, pads=[(方位角°,离中轴,高,半径,厚,[小鼓包…])…], card 叶簇大小, per 每团几张)"""
  r=np.random.default_rng(T['seed']); m=M(bool(T.get('mid'))); lean=np.array([T['lean'][0],0,T['lean'][1]]); top=np.array([0,T['h'],0])+lean
  G=[]
  for az,rad,h,s,th,lumps in T['pads']:
    a=np.radians(az); c=np.array([np.cos(a)*rad,h,np.sin(a)*rad])+lean*min(1.3,h/T['h']); E=[np.r_[c,s,th,s*.94]]; out=np.array([np.cos(a),0,np.sin(a)]); side=np.array([-np.sin(a),0,np.cos(a)])
    for o,q,y,z in lumps: E.append(np.r_[c+out*o*s+side*q*s+[0,y*th,0],z*s,z*th*1.12,z*s])
    G.append(np.array(E))
  ALL=np.concatenate(G)
  # ---- 树干和板根
  n=5 if far else 10; P=bez(np.array([0,-.45,0]),np.array([-.55*lean[0],T['h']*.5,-.55*lean[2]]),top,n); y=P[:,1]; R=T['r']*(np.interp(y,[-.45,0,.35,1.0,2.4,T['h']],[1.95,1.55,1.18,.90,*T.get('taper',(.72,.46))])); K=T['roots']; ph=r.uniform(0,6.28); ro=[(ph+6.2832*k/K+r.normal(0,.16),r.uniform(.75,1.25)) for k in range(K)]
  def shape(a,k):
    f=np.interp(y[k],[-.45,.15,.8,2.2],[1,.85,.32,.08]); d=[abs((a-b+np.pi)%(2*np.pi)-np.pi) for b,_ in ro]; g=max(np.exp(-(q/.30)**2)*w for q,(_,w) in zip(d,ro)); return 1+f*(.95*g-.22)*T.get('flare',1.)
  gm=lambda V,N: np.clip(1.15-V[...,1]*.85,0,1)*np.clip(N[...,1]*1.6+.35,0,1)
  if nm: carved(m,nm,dict(T,_all=ALL))
  else: tube(m,P,R,7 if far else T.get('sides',15),T.get('rep',2),np.interp(y,[-.45,0,.5,2.,T['h']],[.30,.42,.74,.86,.52]),shape=shape,moss=gm)
  # ---- 主枝：从树干不同高度分出去，先往外再往上，一直伸到叶团当中
  # 叶片离树干多远：正好摆在树干上的叶簇会把树干横着切断，看着像锯平的桩，一律不要
  ta=np.linspace(0,1,60)*(len(P)-1); Pa=np.stack([np.interp(ta,np.arange(len(P)),P[:,c]) for c in range(3)],1); Ra=np.interp(ta,np.arange(len(P)),R); off=lambda p: float((np.linalg.norm(Pa-p,axis=1)-Ra).min())
  LQ=[]
  for j,(E,(az,rad,h,s,th,_)) in enumerate(zip(G,T['pads'])):
    if rad<.45: a=P[-2]; c=E[0][:3]; Q=bez(a,top+(top-a)*.6,c+[0,.1,0],3 if far else 5); LQ.append((Q,.35)); nm or tube(m,Q,np.linspace(R[-2]*.86,.06,len(Q)),4 if far else 7,1,.5); continue   # 从树干里头接上去，接口藏在里面
    if far and s<1.2: continue
    c=E[0][:3]-[0,E[0][4]*.10,0]; hb=np.clip(h-1.5-.42*rad,T.get('fork',2.15)+(j*.618%1)*T.get('gap',1.15),T['h']-.25); b=np.array([np.interp(hb,y,P[:,q]) for q in range(3)]); d=c-b; mid=b+d*[.62,T.get('rise',.40),.62]+r.normal(0,.20,3); Q=bez(b,mid,c,4 if far else 7); r0=T['r']*np.interp(s,[.8,2.0],[.20,.34]); Rr=r0*(1-np.linspace(0,1,len(Q)))**.75+.035; Rr[0]*=1.45
    if T['r']<.7: Rr=Rr*np.interp(np.linspace(0,1,len(Rr)),[0,.35,.62,1],[1,.94,.72,.50])   # 枝越往叶团里越细，进去的地方不再是一截粗钝头（老树不改：第一章的树洞照它的形状做的）
    LQ.append((Q,1.)); nm or tube(m,Q,Rr,4 if far else T.get('bs',7),1,np.interp(np.linspace(0,1,len(Q)),[0,.45,.80,1],[.66,.56,.10,.0]),wind=np.linspace(0,.16,len(Q)))
    if not far:
      TW=[]
      for e in E[1:3]: q0=Q[-3]; q2=e[:3]; q=bez(q0,(q0+q2)/2+r.normal(0,.16,3)-[0,.16,0],q2,3); TW.append(q); T.get('twig') and tube(m,q,np.linspace(Rr[-3]*.7,.02,3),4,1,np.array([.52,.30,.10]),wind=np.linspace(.08,.2,3))
      # 枝梢上长小叶子：主枝快钻进叶团的那一截不再是光棍
      rs=np.random.default_rng(T['seed']*31+j)
      for w,Q in([(w,Q) for w in (*cross(Q,E),.80,.90,.995)]+[(w,q_) for q_ in TW for w in(.84,.92,.995)] if T.get('sprig',True) else []):
        k=w*(len(Q)-1); a=int(k); p=Q[a]+(Q[min(a+1,len(Q)-1)]-Q[a])*(k-a); ax=nz(Q[min(a+1,len(Q)-1)]-Q[a]); sd=nz(np.cross(ax,rs.normal(size=3))); up=nz(sd*.65+ax*.85+[0,.10,0]); fc=nz(np.cross(ax,sd)*.7+[0,.7,0]); fc=nz(fc-up*(fc@up)); X=np.cross(up,fc); sz=T['card']*rs.uniform(.44,.62); o=p+up*sz*.44; c4=np.array([[-1,-1],[1,-1],[1,1],[-1,1.]]); V=np.r_[[o+X*q*sz*.5+up*t*sz*.5-fc*sz*.10*(t>0) for q,t in c4],[o+fc*sz*.05]]; un=(SPRAY[0]+SPRAY[2])/2; vn=(SPRAY[1]+SPRAY[3])/2; hu=(SPRAY[2]-SPRAY[0])/2; hv=(SPRAY[3]-SPRAY[1])/2; U=np.r_[[[un+q*hu,vn-t*hv] for q,t in c4],[[un,vn]]]; m.add(V,np.tile(nz(fc*.6+[0,.6,0]),(5,1)),U,np.c_[np.full(5,T.get('twao',.42)),np.full(5,.5),np.full(5,rs.random()),np.ones(5)],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]])
      for _ in range(4+2*len(TW)): r.normal(size=3); r.uniform(); r.random()   # 叶团的随机数照旧，枝梢怎么改都不动叶团
  if nm and LQ: thin(m,nm,LQ)
  if not far and T.get('fill',True):   # 叶团之间补叶：挨着的两团中间塞一簇暗一点的，挡住漏天的洞
    rx=np.random.default_rng(T['seed']+77); C0=np.array([E[0][:3] for E in G]); S0=np.array([E[0][3] for E in G])
    for a in range(len(G)):
      for b in range(a):
        L=np.linalg.norm(C0[a]-C0[b])
        if L<.6 or L>(S0[a]+S0[b])*1.22: continue
        p=(C0[a]*S0[b]+C0[b]*S0[a])/(S0[a]+S0[b]); out=nz((p-top)*[1,.35,1]+rx.normal(0,.05,3)); p=p-out*.12
        if off(p)<.62: rx.normal(size=3); rx.normal(size=3); rx.uniform(); rx.random(); continue
        fc=nz(out+rx.normal(0,.25,3)+[0,.25,0]); X=nz(np.cross(fc,rx.normal(size=3))); Yv=np.cross(fc,X); sz=T['card']*rx.uniform(1.0,1.25); kd=DENSE; un=(kd[0]+kd[2])/2; vn=(kd[1]+kd[3])/2; hu=(kd[2]-kd[0])/2; hv=(kd[3]-kd[1])/2; c4=np.array([[-1,-1],[1,-1],[1,1],[-1,1.]]); V=np.r_[[p+X*q*sz*.5+Yv*t*sz*.5-fc*sz*.12 for q,t in c4],[p+fc*sz*.06]]; m.add(V,np.tile(nz(fc+[0,.3,0]),(5,1)),np.r_[[[un+q*hu,vn-t*hv] for q,t in c4],[[un,vn]]],np.c_[np.full(5,.40),np.full(5,.3),np.full(5,rx.random()),np.ones(5)],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]])
  if not far and T.get('sprig',True):   # 主干顶上裹一圈叶簇：收尖的地方不露断口
    rc=np.random.default_rng(T['seed']+178); td_=nz(P[-1]-P[-2])
    for q_ in range(-2,9):
      an=q_*2.4; e1=nz(np.cross(td_,[.3,.2,1.])); e2=np.cross(td_,e1); o_=e1*np.cos(an)+e2*np.sin(an); p=top+td_*T['r']*(.2+.42*q_)+o_*T['r']*1.05; fc=nz(o_+rc.normal(0,.2,3)+[0,.15,0]); X=nz(np.cross(fc,rc.normal(size=3))); Yv=np.cross(fc,X); sz=T['card']*rc.uniform(.62,.82); kd=LOOSE if q_%2 else DENSE; un=(kd[0]+kd[2])/2; vn=(kd[1]+kd[3])/2; hu=(kd[2]-kd[0])/2; hv=(kd[3]-kd[1])/2; c4=np.array([[-1,-1],[1,-1],[1,1],[-1,1.]]); V=np.r_[[p+X*q*sz*.5+Yv*t*sz*.5-fc*sz*.14 for q,t in c4],[p+fc*sz*.06]]; m.add(V,np.tile(nz(fc+[0,.1,0]),(5,1)),np.r_[[[un+q*hu,vn-t*hv] for q,t in c4],[[un,vn]]],np.c_[np.full(5,.46),np.full(5,.25),np.full(5,rc.random()),np.ones(5)],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]])
  # ---- 叶团
  cen=np.array([0,np.mean([p[2] for p in T['pads']])-.6,0])+lean
  for j,E in enumerate(G):
    s=E[0][3]; tone=r.random(); lo=E[0][1]; th=E[0][4]
    def tint(p,n,extra=1.): # 遮蔽：天光 × 团里高低
      hh=np.clip((p[:,1]-(lo-th))/(2.*th),0,1); return np.clip((.22+.80*sky(p,ALL))*(.62+.45*hh)*1.08*extra,T.get('aomin',.22),1)
    # 芯子：比外形小一圈，满铺叶面，不透光
    d=FIB(14 if far else T.get('core',34)); d=d[d[:,1]>-.75] if far else d; x=E[0][:3]+d*.05
    for _ in range(26): x=x+d*np.maximum(.0,-(sdf(E,x)+(min(.46,s*.34) if not far else min(.44,s*.32))))[:,None]*.7
    from scipy.spatial import ConvexHull
    f=ConvexHull(d).simplices
    if not far:   # 芯子不许露出尖角和平底：半径跟邻居磨平（只收不放），底下再往里缩
      q0=E[0][:3]; rr=np.linalg.norm(x-q0,axis=1); ed=np.unique(np.sort(np.r_[f[:,:2],f[:,1:],f[:,[0,2]]],1),axis=0); dg=np.bincount(ed.ravel(),minlength=len(d))
      for _ in range(3): av=(np.bincount(ed[:,0],rr[ed[:,1]],len(d))+np.bincount(ed[:,1],rr[ed[:,0]],len(d)))/dg; rr=np.minimum(rr,rr*.35+av*.65)
      rr*=np.interp(d[:,1],[-1.,-.35,.1],[.78,.88,1.]); x=q0+d*rr[:,None]
    v=x[f]; fn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); b=(fn*(v.mean(1)-E[0][:3])).sum(1)<0; f[b]=f[b][:,[0,2,1]]; gn=grad(E,x); ao=tint(x,gn,.84); nf=len(f); sz=r.uniform(.42,.60,nf); ox=r.uniform(0,1-sz); oy=r.uniform(0,1-sz); tri=np.array([[0,0],[1,0],[.5,1.]]); uv=np.stack([CARP[0]+(CARP[2]-CARP[0])*(ox[:,None]+tri[None,:,0]*sz[:,None]),CARP[1]+(CARP[3]-CARP[1])*(oy[:,None]+tri[None,:,1]*sz[:,None])],-1).reshape(-1,2); ff=f.reshape(-1); m.add(x[ff],gn[ff],uv,np.stack([ao[ff],np.full(len(ff),.22),np.full(len(ff),tone),np.ones(len(ff))],-1),np.arange(nf*3).reshape(-1,3))
    # 叶簇：均匀铺在外皮上，底下少、边上多；大小有别
    n=int((T.get('fper',6.5) if far else T['per']*1.14)*(s/1.6)**1.6*(1.25 if len(E)>2 else 1)); d=FIB(int(n*1.5)); q=r.random((len(d),3))*.16; d=nz(d+q-.08); d=d[d[:,1]>(-.56 if far else -.80)]; x=E[0][:3]+d*.05
    for _ in range(30): x=x+d*(-(sdf(E,x)+.10))[:,None]*.75
    if T.get('rough'):   # 松：边上的针簇有的多伸出去一点，交界的明暗打散（单独的随机数，不动别的树）
      rj=np.random.default_rng(T['seed']*13+j); x=x+d*(rj.random(len(x))**2*T['rough'])[:,None]; jt=rj.normal(0,.10,len(x))
    if far and T.get('poke'): rp=np.random.default_rng(T['seed']*17+j); x=x+nz(d+[0,.30,0])*(rp.random(len(x))**2.2*T['poke'])[:,None]
    gn=grad(E,x); big=nz(x-cen)
    for k in range(len(x)):
      nn=gn[k]; dn=nn[1]<-.12; rim=abs(nn[1])<.45; sm=T['card']*(2.0 if far else 1.)*r.uniform(.82,1.18)*(.86 if s<1.1 else 1.)
      kind=DROOP if dn and r.random()<T.get('droop',.38 if far else .36) else SPRAY if r.random()<(.40 if rim else .28) else LOOSE if r.random()<.55 else DENSE
      fc=nz(nn*1.0+r.normal(0,.44,3)+[0,.10,0]); upv=nn*[1,0,1]*.9+[0,.75 if not dn else -.6,0]
      if kind is SPRAY: tg=nz(np.cross(nn,r.normal(size=3))); fc=nz(np.cross(tg,nn)*1.0+nn*.45+np.array([0,.35,0])*(abs(nn[1])<.6)); upv=nz(nn*1.0+tg*r.uniform(-.5,.5)+np.array([0,.15,0])); sm*=.92   # 叶梢从团里往外戳，叶尖翘起来：上面看下去才毛茸茸的，不是光球
      if kind is DROOP: fc=nz(nn*[1,.1,1]+[0,.35,0]+r.normal(0,.2,3)); upv=nz(nn*[1,0,1]*.55+[0,-.75,0]); sm*=.70   # 垂叶的叶片画得大，缩小才和别的叶子一样大
      Y=nz(upv-fc*(upv@fc)); X=np.cross(Y,fc)
      if kind in(DENSE,LOOSE): a=r.uniform(-1.1,1.1); X,Y=X*np.cos(a)+Y*np.sin(a),Y*np.cos(a)-X*np.sin(a)
      o=x[k]+(Y*sm*.19 if kind is SPRAY else Y*sm*.30 if kind is DROOP else 0); h=sm*.5; fl=r.choice([-1,1]); c4=np.array([[-1,-1],[1,-1],[1,1],[-1,1.]]); V=np.r_[[o+X*a*h+Y*b*h-fc*h*.30 for a,b in c4],[o+fc*h*.10]]
      un=(kind[0]+kind[2])/2; vn=(kind[1]+kind[3])/2; hu=(kind[2]-kind[0])/2; hv=(kind[3]-kind[1])/2; U=np.r_[[[un+a*fl*hu,vn-b*hv] for a,b in c4],[[un,vn]]]
      N=nz(grad(E,V)*.80+nz(V-cen)*.32+nn*.25); ao=tint(V,N); 
      if T.get('rough'): ao=np.clip(ao*(1+jt[k]),T.get('aomin',.22),1); N=nz(N+[0,jt[k]*.5,0])
      A=np.stack([ao,np.r_[np.full(4,.62),.34],np.full(5,(tone*.35+r.random()*.65)),np.ones(5)],-1)
      if not far and off(o)<sm*.46: continue
      if far: m.add(V[:4]+fc*h*.15,N[:4],U[:4],A[:4],[[0,1,2],[0,2,3]])
      else: m.add(V,N,U,A,[[0,1,4],[1,2,4],[2,3,4],[3,0,4]])
  return m.out()
# 阔叶树 A「伞盖」：低处三大团往外伸，中间三团错开，顶上收住；左右留两道缝看得见枝干
# 每团 = 一块扁圆 + 三四个大小不同的鼓包 [往外, 往旁, 往上, 大小]，鼓包故意有大有小、不对称
A=dict(seed=11,h=4.4,lean=(.45,-.25),r=.46,roots=6,card=1.46,per=26,pads=[
 (18,2.45,4.70,1.70,1.12,[(.62,.35,-.25,.55),(-.10,-.80,.15,.66),(.30,-.30,.62,.48),(.10,.85,-.10,.42)]),(140,2.70,4.35,1.62,1.02,[(.60,-.45,.10,.58),(.05,.78,-.15,.60),(-.30,.1,.60,.50)]),(258,2.50,5.00,1.66,1.10,[(.50,.60,-.20,.60),(-.15,-.80,.10,.52),(.45,-.35,.50,.46)]),
 (80,1.85,6.10,1.58,1.12,[(.45,-.60,.15,.58),(.25,.70,-.25,.55),(0,.1,.65,.50)]),(200,2.00,6.30,1.66,1.14,[(.50,.50,.05,.60),(.05,-.82,.10,.55),(.55,-.15,-.40,.45)]),(318,1.95,6.55,1.52,1.10,[(.50,-.45,-.15,.62),(.10,.75,.10,.50),(-.1,-.1,.60,.45)]),
 (0,.25,7.75,1.70,1.25,[(.55,.50,-.35,.60),(-.65,.15,-.25,.64),(.10,-.75,-.20,.55),(.2,.1,.55,.50)]),
 (60,3.25,3.75,1.00,.66,[(.4,.5,.1,.6),(-.3,-.5,.1,.5)]),(205,3.45,4.75,.95,.62,[(.4,-.5,0,.6)])])
B=dict(A,seed=23,h=4.8,lean=(-.55,.35),r=.42,roots=5,pads=[
 (40,2.15,5.05,1.58,1.10,[(.60,.45,-.20,.60),(-.05,-.80,.10,.55),(.2,.1,.62,.48)]),(165,2.35,5.35,1.70,1.15,[(.55,-.50,.05,.58),(.10,.80,-.15,.60),(-.2,.0,.60,.46)]),(285,2.30,4.60,1.52,1.00,[(.50,.60,-.10,.58),(-.15,-.75,.15,.52)]),
 (105,1.55,6.85,1.58,1.15,[(.45,-.55,.10,.60),(.15,.72,-.20,.52),(.1,0,.6,.5)]),(235,1.65,7.10,1.52,1.12,[(.50,.50,0,.58),(.05,-.75,.10,.52)]),(345,1.60,6.45,1.48,1.08,[(.50,-.45,-.15,.58),(.0,.7,.15,.5)]),
 (0,.25,8.80,1.42,1.30,[(.50,.45,-.35,.62),(-.60,.10,-.25,.60),(.1,-.6,.1,.5)]),
 (110,3.05,3.95,.95,.64,[(.4,.5,.1,.6)]),(330,2.30,5.75,1.05,.74,[(.3,-.4,.1,.6)])])
# 阔叶树 C「老树」：两人合抱的粗干，叶团从五米多高才开始，横着铺开，底下能走人
C=dict(seed=37,h=6.9,lean=(.5,.4),r=.80,roots=7,flare=.55,fork=5.5,gap=.9,rise=.55,rep=4,sides=20,bs=8,card=1.62,per=19,pads=[
 (10,4.55,7.45,2.26,1.35,[(.60,.45,-.20,.52),(-.05,-.80,.10,.62),(.25,-.25,.65,.45),(-.1,.85,-.1,.42)]),(78,4.75,6.90,2.06,1.20,[(.60,-.50,.10,.56),(.0,.80,-.15,.56),(-.3,.1,.6,.46)]),(150,4.35,7.80,2.21,1.35,[(.50,.60,-.20,.56),(-.10,-.80,.10,.52),(.4,-.3,.55,.42)]),(222,4.85,7.05,2.11,1.25,[(.55,-.50,.0,.58),(.05,.80,-.1,.55),(-.2,-.1,.6,.45)]),(292,4.30,7.65,2.16,1.30,[(.55,.50,-.1,.58),(.0,-.78,.15,.55),(.3,.2,.6,.42)]),
 (45,2.75,9.10,2.20,1.40,[(.50,-.55,.1,.58),(.15,.78,-.2,.54),(0,.1,.62,.48)]),(165,2.85,9.35,2.15,1.40,[(.50,.55,.0,.58),(.05,-.80,.1,.52),(.5,-.2,-.4,.42)]),(278,2.80,9.25,2.20,1.42,[(.50,-.50,-.1,.60),(.10,.78,.1,.50),(-.1,-.1,.6,.45)]),
 (0,.35,11.25,2.10,1.45,[(.55,.50,-.35,.60),(-.65,.15,-.25,.62),(.10,-.78,-.20,.54),(.2,.1,.55,.48)]),
 (200,.55,8.35,1.95,1.25,[(.5,.4,.1,.6),(-.3,-.6,.1,.55)]),
 (115,5.7,6.0,1.25,.80,[(.4,.5,.1,.6),(-.3,-.5,.1,.5)]),(330,5.8,6.1,1.20,.78,[(.4,-.5,0,.6)]),(255,2.0,7.6,1.35,.95,[(.4,.5,0,.6)])])
C2=dict(C,seed=52,lean=(-.6,.2),roots=6,h=7.1,pads=[(a+38,ra*(.94+.1*((k*7)%3)/2),h+(-.35 if k%2 else .30),s_*(.95+.09*((k*5)%4)/3),t,[(o,-q,y,z) for o,q,y,z in l]) for k,(a,ra,h,s_,t,l) in enumerate(C['pads'])])
# 阔叶树 D「小树」：细高，叶团一层层交错贴着树干往上收，像蜡烛火苗
D=dict(seed=71,h=6.2,lean=(.22,-.15),r=.235,roots=4,flare=.7,card=1.12,per=30,pads=[
 (20,1.10,2.95,1.10,.80,[(.5,.5,-.1,.6),(-.1,-.7,.15,.55),(.2,0,.6,.45)]),(150,1.20,3.55,1.15,.82,[(.5,-.5,0,.6),(.1,.7,.1,.5)]),(265,1.05,4.10,1.12,.85,[(.5,.4,-.2,.6),(0,-.7,.1,.5)]),(75,.95,4.75,1.12,.88,[(.5,-.4,.1,.58),(.1,.7,-.1,.5)]),(200,.85,5.45,1.08,.88,[(.5,.5,0,.58),(0,-.7,.1,.5)]),(320,.70,6.10,1.00,.88,[(.5,-.5,-.1,.6)]),(0,.15,7.20,.95,1.10,[(.4,.4,-.45,.65),(-.5,-.2,-.5,.65),(0,0,.6,.5)])])
D2=dict(D,seed=88,lean=(-.25,.2),h=5.6,pads=[(a*1.0+140,ra*1.12,h*(.93 if k<6 else .92),s_*(1.08 if k%2 else .95),t,[(o,-q,y,z) for o,q,y,z in l]) for k,(a,ra,h,s_,t,l) in enumerate(D['pads'])])
# 阔叶树 A 的第三个样子「斜干」：树干往一边斜出去，高一点、窄一点，树冠偏到一边
A3=dict(A,seed=97,h=5.7,lean=(1.95,.45),taper=(.64,.20),pads=[(a+75,ra*(.80 if k%3 else .52),h+(1.35 if k%2 else .75),s_*(.84 if k%2 else .94),t*1.08,[(o,-q,y,z) for o,q,y,z in l]) for k,(a,ra,h,s_,t,l) in enumerate(A['pads'])])
def far_(T):
  """远模的叶团：比近模收小一点，一高一低错开，最上面那团瘦高，边上的叶簇有的伸出去一截。撑大了隔远看是一团团圆球，把天空填满；要看得见团和团之间的空"""
  P=T['pads']; H=max(p[2] for p in P); h0=np.mean([p[2] for p in P]); g=min(1.,np.mean([p[3] for p in P])/1.55)   # g：树越瘦，动得越少
  Q=lambda x,y: x+(y-x)*g
  def one(k,a,q,h,s_,t,l):
    if h==H: return(a,q,h,s_*Q(1,.94),t,l)      # 最上面那团留着，跟下面接上：拔高收小了就是「细杆顶小球」
    if s_<1.2 and g==1.: return(a,q*.97,h,s_,t*.9,l)   # 边上的小团没有枝条接着，不往外挪
    if h<h0: return(a,q*Q(1,1.03),h0+(h-h0)*Q(1,1.08)-.10*g*(k%2),s_*Q(1,.95),t*Q(1,1.02),l)   # 靠下的几团不削薄：削薄了树杈和树干顶上的断茬就露出来
    return(a,q*Q(1,1.05),h0+(h-h0)*Q(1,1.10)+(.20,-.16,.0)[k%3]*g,s_*Q(1,(.98,.86,.92)[k%3]),t*Q(1,.84),l)
  return dict(pads=[one(k,*x) for k,x in enumerate(P)],poke=.26*g**3,fper=8.,taper=(.50,.14))
def whole(m,T,k=.62):
  """远模：明暗跟着整个树冠走。一团一团各自上亮下暗，隔远了看就是一朵朵西兰花；树冠要一大片受光、一大片背光，团和团之间只留一点深浅"""
  P=np.array([[np.cos(np.radians(a))*q,h,np.sin(np.radians(a))*q,s_,t_] for a,q,h,s_,t_,_ in T['pads']]); lo=(P[:,1]-P[:,4]).min(); hi=(P[:,1]+P[:,4]).max(); c=np.array([T['lean'][0]*1.1,lo+(hi-lo)*.36,T['lean'][1]*1.1]); R=np.array([(np.hypot(P[:,0],P[:,2])+P[:,3]).max()]*3); R[1]=(hi-lo)*.62
  f=m['c'][:,3]>127; q=(m['p'][f]-c)/R; l=np.linalg.norm(q,axis=1); n=m['n'][f,:3]/127.; m['n'][f,:3]=np.round(nz(n*(1-k)+nz(q+[0,.08,0])*k*1.15)*127); ao=np.clip(.30+.42*np.clip((m['p'][f,1]-lo)/(hi-lo),0,1)**.8+.34*np.clip(l,0,1)**1.5,.3,1.); a=m['c'][f,0]/255.; m['c'][f,0]=np.round(np.clip(a*(1-k*.8)+ao*k*.8,.24,1)*255); return m
JOB={'treeA':A,'treeA_b':B,'treeA_c':A3,'treeC':C,'treeC_b':C2,'treeD':D,'treeD_b':D2}
def slim(z,n):
  """中模的树干：雕好的那根减到 n 个面，贴图坐标、遮蔽都跟着"""
  import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); p,i=z['p'].astype(float),z['i'].astype(int); q,g=np.unique(np.round(p,4),axis=0,return_inverse=True); g=g.ravel(); t=g[i]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); i=i[ok]; t=t[ok]; me=bpy.data.meshes.new('t'); me.from_pydata(q.tolist(),[],t.tolist()); L=me.uv_layers.new(name='u'); L.data.foreach_set('uv',z['uv'][i.ravel()].astype('f4').ravel())
  X=np.c_[z['l'],z['b'],z['ao'],z['s']].astype('f4'); A=me.color_attributes.new('a','FLOAT_COLOR','CORNER'); A.data.foreach_set('color',X[i.ravel()].ravel()); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1.,n/len(i)); e=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); e.calc_loop_triangles(); P=np.array([v.co[:] for v in e.vertices]); N=np.array([v.normal[:] for v in e.vertices]); K=np.array([x.loops[:] for x in e.loop_triangles]).ravel(); W=np.array([x.vertices[:] for x in e.loop_triangles]).ravel(); U=np.array([x.uv[:] for x in e.uv_layers[0].data])[K]; Y=np.array([x.color[:] for x in e.color_attributes[0].data])[K]
  _,a,b=np.unique(np.c_[W,np.round(U*512)],axis=0,return_index=True,return_inverse=True); Y=Y[a]; return dict(p=P[W[a]],n=N[W[a]],uv=U[a],l=Y[:,0],b=Y[:,1]>.5,ao=Y[:,2],s=Y[:,3],i=b.reshape(-1,3))
def mid():
  """阔叶树 A 三个样子的中模（名字后面加 M），给三角面紧张的第七章：叶簇位置和近模一模一样，每簇两个面；树干减半。
  存在 tools/envart/hero/mid.wasm，只给打包脚本读，不进 site，不占下载"""
  R={}; D_=os.path.dirname(os.path.abspath(__file__))
  for k in('treeA','treeA_b','treeA_c'):
    f=os.path.join(D_,'trunks',k+'_mid.npz'); np.savez_compressed(f,**slim(np.load(os.path.join(D_,'trunks',k+'.npz')),620)); R[k+'M']=tree(dict(JOB[k],mid=True,core=20),nm=k+'_mid'); os.remove(f); print(k+'M',len(R[k+'M']['i']),'面')
  f=os.path.join(D_,'mid.wasm'); heropack.write(f,R); print(heropack.check(R) or '检查通过',os.path.getsize(f)//1024,'KB')
def build():
  R={}
  for k,T in JOB.items(): R[k]=tree(T,nm=k); print(k,len(R[k]['p']),'顶点',len(R[k]['i']),'面')
  for k in JOB: R[k+'F']=whole(tree(dict(JOB[k],**far_(JOB[k])),True),JOB[k],.42); print(k+'F',len(R[k+'F']['i']),'面')
  return R
if __name__=='__main__' and sys.argv[1:]==['mid']: mid()
elif __name__=='__main__':
  R=build(); f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/models/hero_v1/trees.wasm'); heropack.write(f,R); print(heropack.check(R) or '检查通过',os.path.getsize(f)//1024,'KB')
