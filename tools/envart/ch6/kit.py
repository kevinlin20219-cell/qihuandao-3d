"""第六章建模工具箱：numpy 拼硬件（木板、石块、管子、雪垫），Blender 做雕刻（石头、石巨人、驯鹿）。
坐标 = 游戏坐标（x 右、y 上、z 向南）。每个网格带：位置、法线、uv、颜色（线性倍数）、贴图层、积雪量。
Mesh.add(...) 里的面都是三角面，逆时针朝外。"""
import numpy as np, math
V=lambda *a:np.array(a,float)
nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def hexc(h):
  """0xRRGGBB → 线性颜色"""
  c=np.array([(h>>16)&255,(h>>8)&255,h&255],float)/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
SNOW,ROCK,WOOD,PAINT,STONE,ICE,LEAF,IRON,WOOL,FINE=range(10)
NEEDLE=12   # 松枝：贴图第 10 层，其余当 LEAF 处理
# 13 平伸的枝、14 垂下来的枝、15 压满雪的枝：带镂空的针叶贴图（bough6.py），只有雪松用
SCALE=[1.6,2.6,1.1,1.1,1.4,1.7,.9,.8,.42,1.2,1.,1.6,1.,1.,1.,1.]   # 一张贴图盖多少米
def rotm(rx=0,ry=0,rz=0,order='YXZ'):
  cx,sx,cy,sy,cz,sz=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
  X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]); Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); M=dict(X=X,Y=Y,Z=Z); return M[order[0]]@M[order[1]]@M[order[2]]
def frame(d,up=(0,1,0)):
  """列向量 = (右, 上, d)"""
  d=nz(d); up=V(*up); up=V(1,0,0) if abs(np.dot(d,nz(up)))>.98 else up; r=nz(np.cross(up,d)); return np.stack([r,np.cross(d,r),d],1)
class Mesh:
  def __init__(s): s.ice=None; s.ao=None; s.Q=[];s.P=[];s.N=[];s.U=[];s.C=[];s.L=[];s.S=[];s.F=[];s.n=0
  def add(s,P,N,U,F,col,lay,snow=0.,Q=None):   # Q = 烘光时取样的位置（往面里挪一点，免得取到埋住的边角）
    P=np.asarray(P,float); k=len(P); s.P.append(P); s.Q.append(P if Q is None else np.asarray(Q,float)); s.N.append(nz(N)); s.U.append(np.asarray(U,float)); c=np.asarray(col,float); s.C.append(np.broadcast_to(c,(k,3)).copy()); s.L.append(np.full(k,lay,int) if np.isscalar(lay) else np.asarray(lay,int)); s.S.append(np.broadcast_to(np.asarray(snow,float),(k,)).copy()); s.F.append(np.asarray(F,int)+s.n); s.n+=k; return s
  def join(s,o,R=None,t=(0,0,0),k=1.,col=None):
    if o.ice is not None and o.ice.n:
      if s.ice is None: s.ice=Mesh()
      s.ice.join(o.ice,R,t,k)
    if not o.n: return s
    P,N,U,C,L,S,F=o.arrays(); Q=np.concatenate(o.Q); k3=np.broadcast_to(np.asarray(k,float),(3,)); P=P*k3; Q=Q*k3; N=N/k3
    if R is not None: P=P@R.T; N=N@R.T; Q=Q@R.T
    if np.prod(k3)<0: F=F[:,::-1]
    return s.add(P+V(*t),N,U,F,C if col is None else C*np.asarray(col),L,S,Q+V(*t))
  def arrays(s): return tuple(np.concatenate(a) for a in(s.P,s.N,s.U,s.C,s.L,s.S,s.F))
  def tris(s): return sum(len(f) for f in s.F)
  def warp(s,fn): s.P=[fn(p) for p in s.P]; s.Q=[fn(p) for p in s.Q]; return s
  def probe(s): return np.concatenate(s.Q)
# ---- 倒角方块：44 个三角面，法线按大面走，看起来四角是圆的 ----
def _cb():
  S=np.array([[i,j,k] for i in(-1,1) for j in(-1,1) for k in(-1,1)],float); idx={}; P=[];N=[];Fq=[]
  for c,v in enumerate(S):
    for a in range(3): idx[(c,a)]=len(P); P.append((c,a)); n=np.zeros(3); n[a]=v[a]; N.append(n)
  cid=lambda v:int((v[0]>0)*4+(v[1]>0)*2+(v[2]>0))
  F=[]
  def poly(q):
    p=[S[P[i][0]]*(1-.2*(np.arange(3)!=P[i][1])) for i in q]; ce=np.mean(p,0); n=np.cross(p[1]-p[0],p[2]-p[0]); q=q if np.dot(n,ce)>0 else q[::-1]
    for i in range(1,len(q)-1): F.append((q[0],q[i],q[i+1]))
  for a in range(3):
    b,c=[k for k in range(3) if k!=a]
    for s in(-1,1):
      q=[]
      for u,w in((-1,-1),(1,-1),(1,1),(-1,1)): v=np.zeros(3); v[a]=s; v[b]=u; v[c]=w; q.append(idx[(cid(v),a)])
      poly(q)
    for u in(-1,1):
      for w in(-1,1):
        v0=np.zeros(3); v0[b]=u; v0[c]=w; v1=v0.copy(); v0[a]=-1; v1[a]=1; poly([idx[(cid(v0),b)],idx[(cid(v1),b)],idx[(cid(v1),c)],idx[(cid(v0),c)]])
  for c in range(8): poly([idx[(c,0)],idx[(c,1)],idx[(c,2)]])
  return S,P,np.array(N),np.array(F)
_S,_CP,_CN,_CF=_cb()
def box(m,c,sz,col,lay=WOOD,R=None,bev=.02,snow=0.,jit=0.,rng=None,taper=None,grain=None,uvo=None,skew=None):
  """c 中心、sz 全尺寸。grain = 木纹沿哪个轴（默认最长的）；taper=(顶面缩放x,z)；jit = 每个角随机挪动"""
  h=np.asarray(sz,float)/2; b=np.minimum(bev*(1.45 if lay in(WOOD,PAINT) else 1.),h*.48); P=np.array([_S[k]*(h-b*(np.arange(3)!=a)) for k,a in _CP]); g=int(np.argmax(h)) if grain is None else grain
  U=np.zeros((24,2)); o=(rng.random(2)*7 if rng is not None else V(*(np.abs(np.asarray(c)[:2])*1.37%7))) if uvo is None else uvo
  for i,(k,a) in enumerate(_CP):
    q=[x for x in range(3) if x!=a]; u=g if g in q else q[0]; w=[x for x in q if x!=u][0]; U[i]=(P[i][u]/SCALE[lay]+o[0],P[i][w]/SCALE[lay]+o[1]+a*.31)
  if taper is not None: t=(P[:,1]/h[1]+1)/2; P[:,0]*=1+(taper[0]-1)*t; P[:,2]*=1+(taper[1]-1)*t
  if jit and rng is not None: J=rng.normal(size=(8,3))*jit; P=P+np.array([J[k] for k,_ in _CP])
  if skew is not None: P=skew(P)
  N=_CN; Q=P*np.array([[1. if x==a else 1-min(.32,.34/max(h[x],1e-6)) for x in range(3)] for _,a in _CP])
  if R is not None: P=P@R.T; N=N@R.T; Q=Q@R.T
  return m.add(P+np.asarray(c,float),N,U,_CF,col,lay,snow,Q+np.asarray(c,float))
def grid(m,P,col,lay,U=None,snow=0.,closeu=False,N=None,flip=False,Q=None):
  """(a,b,3) 的格子曲面，平滑法线"""
  a,b=P.shape[:2]; i=np.arange(a*b).reshape(a,b); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); F=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
  if flip: F=F[:,::-1]
  if N is None:
    X=P.reshape(-1,3); fn=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]); N=np.zeros_like(X); [np.add.at(N,F[:,k],fn) for k in range(3)]; N=N.reshape(a,b,3)
    if closeu: t=N[:,0]+N[:,-1]; N[:,0]=t; N[:,-1]=t
    N=N.reshape(-1,3)
  if U is None: U=np.stack([P[...,0],P[...,2]],-1).reshape(-1,2)/SCALE[lay]
  c=np.asarray(col,float); c=c.reshape(-1,3) if c.ndim==3 else c; sn=np.asarray(snow,float); return m.add(P.reshape(-1,3),N.reshape(-1,3),np.asarray(U).reshape(-1,2),F,c,lay,sn.reshape(-1) if sn.ndim else sn,None if Q is None else Q.reshape(-1,3))
def tube(m,path,r,col,lay=WOOD,k=8,snow=0.,cap=True,wob=None,uk=None):
  """沿折线的圆管；r 可以逐点变"""
  p=np.asarray(path,float); T=nz(np.gradient(p,axis=0)); up=V(0,1,0) if np.abs(T[:,1]).max()<.95 else V(.31,.2,.93); A=nz(np.cross(np.broadcast_to(up,T.shape),T)); B=np.cross(T,A); th=np.arange(k+1)*2*np.pi/k; r=np.broadcast_to(r,len(p)); rr=np.repeat(r[:,None],k+1,1)
  if wob is not None: w=wob[:,:k]; rr=rr*np.concatenate([w,w[:,:1]],1)
  P=p[:,None]+(A[:,None]*np.cos(th)[None,:,None]+B[:,None]*np.sin(th)[None,:,None])*rr[...,None]; l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); su=SCALE[lay]; n=max(1,round(2*np.pi*r.mean()/su)) if uk is None else uk
  U=np.stack(np.broadcast_arrays(l[:,None]/su,th[None]/(2*np.pi)*n),-1); q=P.copy(); d0,d1=p[1]-p[0],p[-2]-p[-1]; q[0]+=d0*min(.32,.34/np.linalg.norm(d0)); q[-1]+=d1*min(.32,.34/np.linalg.norm(d1)); grid(m,P,col,lay,U,snow,True,flip=True,Q=q)
  if cap:
    for e,sg in((0,-1),(-1,1)):
      C=P[e][:-1]; c0=p[e]; n0=T[e]*sg; q=np.concatenate([[c0],C]); F=[(0,1+i,1+(i+1)%k) if sg>0 else (0,1+(i+1)%k,1+i) for i in range(k)]; m.add(q,np.repeat(n0[None],k+1,0),((q-c0)@np.stack([A[e],B[e]],1))/su+.5,F,col,lay,snow)
  return m
def lathe(m,prof,col,lay,k=20,c=(0,0,0),snow=0.,wob=0.,rng=None,sharp=None):
  """绕 y 轴转一圈：prof = [(半径, 高)...] 从下到上"""
  p=np.asarray(prof,float); th=np.arange(k+1)*2*np.pi/k; w=np.ones((len(p),k+1))
  if wob and rng is not None: w[:,:k]+=rng.normal(size=(1,k))*wob; w[:,k]=w[:,0]
  P=np.stack([p[:,0,None]*w*np.sin(th),np.repeat(p[:,1,None],k+1,1),p[:,0,None]*w*np.cos(th)],-1)+V(*c); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); n=max(1,round(2*np.pi*p[:,0].max()/SCALE[lay])); U=np.stack(np.broadcast_arrays(th[None]/(2*np.pi)*n,l[:,None]/SCALE[lay]),-1); return grid(m,P,col,lay,U,snow,True,flip=True)
def noise2(seed,oct=4):
  """平滑的二维噪声函数 f(x,z)，大约 -1..1"""
  r=np.random.default_rng(abs(int(seed))); K=[(r.uniform(-1,1,(6,2))*2**o,r.uniform(0,6.28,6),.55**o) for o in range(oct)]
  def f(x,z): 
    v=0
    for k,ph,a in K:
      for (a1,a2),p in zip(k,ph): v=v+a*np.sin(a1*x*3+a2*z*3+p)
    return v/4.2
  return f
def pillow(m,w,d,t,R=None,c=(0,0,0),seed=0,nu=None,nv=None,lip=.05,droop=0.,col=(1,1,1),pw=3.2,lump=.22,taperu=None,wave=.6,lipw=.7):
  """一块积雪：盖在 w×d 的平面上（本地 x、z），厚 t，四边圆、边上探出去 lip、往下垂 droop"""
  nu=nu or int(np.clip(w/.16,5,26)); nv=nv or int(np.clip(d/.16,5,26)); f=noise2(seed); u=np.sin(np.linspace(-1,1,nu)*np.pi/2)*.5+np.linspace(-1,1,nu)*.5; v=np.sin(np.linspace(-1,1,nv)*np.pi/2)*.5+np.linspace(-1,1,nv)*.5; A,B=np.meshgrid(u,v,indexing='ij'); e=np.clip(1-np.abs(A)**pw,0,1)**(1/2.2)*np.clip(1-np.abs(B)**pw,0,1)**(1/2.2)
  x=A*(w/2+lip*(1+lipw*f(B*2+seed,A*0+1.3))); z=B*(d/2+lip*(1+lipw*f(A*2+3.1,B*0+seed))); h=t*e*(1+lump*f(x*.9+seed,z*.9)); ed=np.maximum(np.abs(A),np.abs(B)); y=h-droop*ss(.80,1,ed)*(1+wave*f(x*2.3,z*2.3+seed)); y=np.where(ed>.999,y-t*.10,y)
  if taperu is not None: x=x*taperu(B)
  P=np.stack([x,y,z],-1); 
  if R is not None: P=P@R.T
  return grid(m,P+V(*c),col,SNOW,np.stack([x,z],-1).reshape(-1,2)/SCALE[SNOW],0.,flip=True)
def icicles(m,a,b,n,rng,lmin=.12,lmax=.5,r=.035,col=None,rim=True):
  """屋檐下的一排冰柱（用户 12-26 21:18：原来的不逼真，重做）：先沿檐口结一道疙疙瘩瘩的冰边，冰柱从冰边上长出来，成簇，长短不一；
  细长、往下收成尖，身上一圈圈鼓，略有点弯。不放进 m，另放一个 m.ice，游戏里用透明的冰材质画。"""
  rng.random(4*n); a,b=V(*a),V(*b); q=np.random.default_rng(int(abs(a@V(73.1,151.7,37.3)+b@V(11.3,5.1,97.7))*100)%999983); S=np.linalg.norm(b-a); d=(b-a)/S; sd=nz(np.cross(d,V(0,1,0))); f=noise2(int(S*1000)+n,3)
  if m.ice is None: m.ice=Mesh()
  I=m.ice; K=r/.035; x=q.uniform(.0,.06); L_=[]
  while x<S-.01:
    e=.5+.5*np.clip(f(x*.55,3.)*1.9,-1,1); g=q.beta(1.15,2.3); L=(lmin*.45+(lmax*1.25-lmin*.45)*g*(.35+.95*e))*q.uniform(.85,1.1); L_.append((x,L,(.0070+.030*L)*(.8+.4*q.random())*K**.5)); x+=(.018+.055*q.random()+L_[-1][2]*1.1)*(1 if q.random()<.88 else q.uniform(2.,4.))
  n1=max(4,int(S/.055)); u=np.linspace(0,S,n1+1); th=np.arange(9)*2*np.pi/8; rr=.010+.007*np.array([f(z*3.1,1.) for z in u])
  for x,L,ro in L_: rr=np.maximum(rr,(ro*.72)*np.exp(-((u-x)/(ro*3.4))**2))
  rr=rr*np.minimum(1,np.minimum(u,S-u)/.05+.15); P=a+d*u[:,None,None]+sd*(np.cos(th)*rr[:,None])[...,None]*1.15+V(0,1,0)*(np.sin(th)*rr[:,None]*.95-.002)[...,None]; rim and grid(I,P,(1,1,1),ICE,np.stack(np.broadcast_arrays(th[None]/6.283,u[:,None]),-1).reshape(-1,2),.62,True,flip=False)
  for x,L,ro in L_:
    nr=int(np.clip(L/.042,5,11)); s=np.linspace(0,1,nr)**.92; k=7; t2=np.arange(k+1)*2*np.pi/k; ph=q.uniform(0,6.28,3); R_=ro*(.60*(1-s)**1.15+.40*(1-s)**.55)+ro*.32*np.exp(-s*L/.035)+.0016; R_=R_*(1+np.where(s>.06,.055,0)*np.sin(s*nr*2.1+ph[0])+np.where(s>.06,.04,0)*np.sin(s*nr*.9+ph[1])); R_[-1]=.0008; w=1+.10*np.sin(t2*2+ph[1]); w[-1]=w[0]; bd=(d*q.normal()+sd*q.normal())*.035*L; c=a+d*x+bd*(s**2)[:,None]+(d*np.sin(s*7+ph[2])[:,None]*.0045)-V(0,1,0)*(s*L-.035)[:,None]; P=c[:,None]+(d*np.cos(t2)[None,:,None]+sd*np.sin(t2)[None,:,None])*(R_[:,None]*w[None])[...,None]; grid(I,P,(1,1,1),ICE,np.stack(np.broadcast_arrays(t2[None]/6.283,(s*L)[:,None]),-1).reshape(-1,2),np.broadcast_to(np.clip(1-s*1.35,0,1)[:,None]**1.5,(nr,k+1)),True,flip=True)
def stonewall(m,o,w,h,d,rng,R=None,size=(.42,.24),col=0x8b97a1,var=.12,snow=.3,lay=STONE,back=True):
  """一块块石头砌的墙：中心底边 o，宽 w、高 h、厚 d"""
  c0=hexc(col); y=0; r0=0
  while y<h-.02:
    hh=min(size[1]*rng.uniform(.8,1.25),h-y); hh=h-y if h-y-hh<size[1]*.45 else hh; x=-w/2; 
    while x<w/2-.02:
      ww=min(size[0]*rng.uniform(.65,1.45),w/2-x); ww=w/2-x if w/2-x-ww<size[0]*.4 else ww; c=c0*(1+np.clip(rng.normal(),-1.15,1.3)*var)*(1+rng.normal(size=3)*var*.18); p=V(x+ww/2,y+hh/2,rng.normal()*.012); s=(ww-.022,hh-.022,d+rng.uniform(-.02,.05))
      p2=p if R is None else R@p; box(m,V(*o)+p2,s,np.clip(c,0,1),lay,R,bev=min(.05,hh*.2),snow=snow,jit=.010,rng=rng); x+=ww
    y+=hh; r0+=1
def planks(m,o,w,h,rng,R=None,pw=.17,th=.05,col=0xa5372b,lay=PAINT,vert=True,var=.10,gap=.017,snow=0.,ends=.0,cut=None):
  """一面木板墙：左下角在 o - w/2；cut(x)=这块板的高度（山墙用）"""
  n=max(1,round(w/pw)); q=w/n; c0=hexc(col)
  for i in range(n):
    x=-w/2+(i+.5)*q; H=h if cut is None else cut(x); 
    if H<=.03: continue
    c=np.clip(c0*(1+rng.normal()*var)*(1+rng.normal(size=3)*var*.25),0,1); e=rng.uniform(-ends,ends); z_=rng.normal(); z_=float(np.clip(z_,-1.4,1.4))*.011; p=V(x,H/2+e/2,z_) if vert else V(H/2,x+w/2,z_); s=(q-gap,H+e,th) if vert else (H,q-gap,th); p=p if R is None else R@p; box(m,V(*o)+p,s,c,lay,R,bev=.012,snow=snow,jit=.003,rng=rng)
# ---- Blender ----
def bl_reset():
  import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); return bpy
def bl_from(P,F,name='o'):
  import bpy; me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(P,float).tolist(),[],np.asarray(F,int).tolist()); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def bl_eval(o):
  """算完修改器，返回（顶点, 顶点法线, 三角面）"""
  import bpy; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); n=len(me.vertices); P=np.zeros(n*3); me.vertices.foreach_get('co',P); N=np.zeros(n*3); me.vertices.foreach_get('normal',N); F=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',F); e.to_mesh_clear(); return P.reshape(-1,3),N.reshape(-1,3),F.reshape(-1,3)
def mod(o,t,**k):
  x=o.modifiers.new(t,t); [setattr(x,a,b) for a,b in k.items()]; return x
def noise3(seed,oct=4,lac=2.03,gain=.5):
  r=np.random.default_rng(abs(int(seed))); K=[(nz(r.normal(size=(7,3)))*lac**o,r.uniform(0,6.28,7),gain**o) for o in range(oct)]
  def f(P):
    v=0
    for k,ph,a in K: v=v+a*np.sin(P@k.T*1.0+ph+1.7*np.sin(P@k[::-1].T*.7+ph[::-1])).sum(-1)
    return v/5
  return f
def blobs(balls,res=.05,smooth=6,ratio=None,disp=None,name='b'):
  """一堆椭球（中心, 半径xyz, 旋转矩阵或 None）融成一团 → 重新布线 → 磨圆；disp(P,N) 返回沿法线的位移"""
  import bpy; P=[];F=[];n=0; bm=None
  import bmesh
  me=bpy.data.meshes.new(name); bm=bmesh.new()
  for b in balls:
    c,r=b[0],np.broadcast_to(np.asarray(b[1],float),(3,)); R=b[2] if len(b)>2 and b[2] is not None else np.eye(3); g=bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.)
    for v in g['verts']: q=R@(np.array(v.co)*r)+np.asarray(c,float); v.co=q
  bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); mod(o,'REMESH',mode='VOXEL',voxel_size=res,use_smooth_shade=True)
  if smooth: mod(o,'SMOOTH',factor=.5,iterations=smooth)
  P,N,F=bl_eval(o); bpy.data.objects.remove(o)
  if disp is not None: P=P+N*disp(P,N)[:,None]
  o=bl_from(P,F,name); 
  if ratio: mod(o,'DECIMATE',ratio=ratio)
  o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); P,N,F=bl_eval(o); bpy.data.objects.remove(o); return P,N,F
def rock_mesh(seed,size=(1,1,1),tris=700,strata=.0,cuts=16,soft=.10,sub=5):
  """削出来的石头：球 → 用一堆平面去削 → 加层理和碎纹 → 减面"""
  r=np.random.default_rng(seed); import bpy,bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.); P=np.array([v.co[:] for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); D=nz(P); d=np.full(len(P),9.)
  for i in range(cuts): n=nz(r.normal(size=3)*V(1,.8,1)); k=r.uniform(.62,1.02); c=D@n; q=np.where(c>.05,k/np.maximum(c,.05),9); d=-soft*np.logaddexp(-d/soft,-q/soft) if soft else np.minimum(d,q)
  P=D*np.clip(d,.3,1.35)[:,None]; f=noise3(seed+7,5); g=noise3(seed+17,3); P=P*(1+.035*f(P*3.1)+.05*g(P*1.4))[:,None]
  if strata: y=P[:,1]*5.2+g(P*1.1)*.9; P[:,[0,2]]*=(1+strata*(np.abs((y%1)-.5)*2-.5)*.5)[:,None]
  P=P*np.asarray(size); o=bl_from(P,F); mod(o,'DECIMATE',ratio=min(1,tris/len(F))); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); q=bl_eval(o); bpy.data.objects.remove(o); return q
def add_org(m,g,col,lay,snow=0.,R=None,t=(0,0,0),k=1.):
  """把 (P,N,F) 放进来；贴图走三向投影，uv 不用"""
  P,N,F=g; P=P*k; N=N/np.broadcast_to(np.asarray(k,float),(3,)); 
  if R is not None: P=P@R.T; N=N@R.T
  P=P+V(*t); c=col(P,nz(N)) if callable(col) else col; s=snow(P,nz(N)) if callable(snow) else snow; return m.add(P,N,P[:,[0,2]]/SCALE[lay],F,c,lay,s)
def snowcap(m,g,t=.12,lo=.42,R=None,tr=(0,0,0),k=1.,seed=0,col=(1,1,1),keep=.55):
  """石头、巨人头顶的积雪：把朝上的那一片面抬高一层，边上收圆"""
  P,N,F=g; P=P*k; N=nz(N/np.broadcast_to(np.asarray(k,float),(3,)))
  if R is not None: P=P@R.T; N=N@R.T
  w=ss(lo,lo+.35,N[:,1]+.10*noise3(seed,3)(P*2.4)); use=(w[F]>.22).all(1); 
  if use.sum()<6: return m
  # 只留连成片的大块，零碎的小片不要
  import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
  f0=F[use]; g_=sp.coo_matrix((np.ones(len(f0)*2),(np.concatenate([f0[:,0],f0[:,1]]),np.concatenate([f0[:,1],f0[:,2]]))),shape=(len(P),len(P))); _,cc=connected_components(g_,False); cn=np.bincount(cc[f0[:,0]]); ok=cn[cc[F[:,0]].clip(0,len(cn)-1)]>=max(8,.22*cn.max()); use=use&ok
  if use.sum()<6: return m
  F=F[use]; u,i=np.unique(F,return_inverse=True); F=i.reshape(-1,3); q=P[u]; n=nz(N[u]*V(.6,1,.6)); a=w[u]; e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); ue,ec=np.unique(e,axis=0,return_counts=True); rim=np.zeros(len(q),bool); rim[ue[ec==1].ravel()]=True; a=np.where(rim,.22,a); q=q+n*(t*np.clip((a-.22)/.78,0,1)**.55-np.where(rim,.022,.010))[:,None]; fn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); NN=np.zeros_like(q); [np.add.at(NN,F[:,j],fn) for j in range(3)]; NN=nz(nz(NN)*.55+V(0,1,0)*.45*a[:,None]+N[u]*.2)
  q=q+V(*tr); return m.add(q,NN,q[:,[0,2]]/SCALE[SNOW],F,col,SNOW)
