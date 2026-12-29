#!/usr/bin/env python3
"""近看的石头，第十次重做：用平面切，不雕、不抹平。
  石头：rocks_def.py 摆好的凸块 → 每块留大平面、棱上倒一道窄斜边 → 沿棱敲几个真的缺口 → 并成一整块。面是平的、棱是硬的，走多近都清楚；不重铺格子、不减面（一减就软）。
  苔藓：一垫一垫的扁圆包，长在朝上的面和台沿上，融成一片，有厚度、圆边，搭在石头沿上往下垂一点。是模型，不是贴图。
hew(…) → dict(near=(点,面,角法线,顶点色), far=同样)。顶点色 R 遮蔽；B 种类带深浅：52–72 石面（一面一个深浅）、74 斜边（磕白的棱）、84–106 苔（越高越亮）。G 必须是 0：游戏里它是风吹的幅度，写了别的数石头会顺着棱裂开。"""
import numpy as np, bpy, bmesh
from rock_bl import nz,verts,mk,get,corner,noise3
from numba import njit,prange
from scipy.spatial import ConvexHull
from mathutils.bvhtree import BVHTree; from mathutils import Vector
def solid(n,h,bev,q):
  """一块凸石头：平面 + 一道窄斜边"""
  v=verts(n,h)
  if v is None: return None
  sz=np.ptp(v,axis=0).max(); b=bmesh.new(); [b.verts.new(p) for p in v]; g=bmesh.ops.convex_hull(b,input=b.verts); x=[e for e in g['geom_interior'] if isinstance(e,bmesh.types.BMVert)]; bmesh.ops.delete(b,geom=x,context='VERTS') if x else 0
  bmesh.ops.dissolve_limit(b,angle_limit=.035,verts=b.verts,edges=b.edges); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.02*min(1,sz)); E=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.50] if bev else []
  if E: bmesh.ops.bevel(b,geom=E,offset=bev*min(1.,sz/.9),offset_type='OFFSET',segments=1,profile=.5,affect='EDGES',clamp_overlap=True); bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.verts.index_update()
  P=np.array([x.co[:] for x in b.verts]); F=[[x.index for x in f.verts] for f in b.faces]; b.free(); return P,F
def chisel(n,h,q,big=.16,k=(1,3),ang=(7,17)):
  """大面上再斜着劈掉一两片：面和面之间折一道浅浅的棱，不是一整块水泥板"""
  v=verts(n,h)
  if v is None: return n,h
  u=ConvexHull(v); A={}
  for t,e in zip(u.simplices,u.equations): j=int(np.argmax(n@e[:3])); a=np.linalg.norm(np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]]))/2; z=A.setdefault(j,[0.,np.zeros(3)]); z[0]+=a; z[1]+=a*v[t].mean(0)
  N,H=[n],[h]
  for j,(a,c) in A.items():
    if a<big or n[j][1]<-.4: continue
    c=c/a; L=np.sqrt(a)
    for _ in range(q.integers(k[0],k[1]+1)):
      d=nz(np.cross(n[j],q.normal(size=3))); t=np.radians(q.uniform(*ang))*(.6 if n[j][1]>.8 else 1.); m=nz(n[j]*np.cos(t)+d*np.sin(t)); N.append(m[None]); H.append([m@(c+d*L*q.uniform(.02,.30))])
  return np.concatenate(N),np.concatenate(H)
def bump(c,r,q):
  """敲缺口用的小石片：随便七八个平面围成的一小块"""
  n=nz(q.normal(size=(9,3))); return verts(n,n@c+r*q.uniform(.55,1.,9))
def step_cut(p,n1,n2,q,s):
  """顺着一条棱斜着劈掉一长条：一头劈通到石头外面，另一头收成尖，留下一级台阶。两头都封住就成了一个方洞。p 在棱上，n1、n2 是棱两边的面"""
  t=nz(np.cross(n1,n2))*(1 if q.random()<.5 else -1); m=nz(n2-n1*(n2@n1)); d,w,L=s*q.uniform(.12,.26),s*q.uniform(.40,.95),s*q.uniform(1.2,2.4); j=lambda v:v+q.normal(size=3)*.06; N=[];H=[]
  for a,h in((j(-n1+t*d/L),d),(j(-m+t*w/L),w),(j(-n1),d*1.25),(j(-m),w*1.25),(-t,2.6),(t,L*1.05),(n1,.5),(m,.5)): l=np.linalg.norm(a); N.append(a/l); H.append((a@p+h)/l)
  return verts(np.array(N),np.array(H))
def outs(v):
  h=ConvexHull(v); return [x if np.cross(v[x[1]]-v[x[0]],v[x[2]]-v[x[0]])@y[:3]>0 else x[::-1] for x,y in zip(h.simplices,h.equations)]
def union(O,op='UNION'):
  o=O[0]; m=o.modifiers.new('u','BOOLEAN'); m.operation=op; m.operand_type='COLLECTION'; m.solver='EXACT'; co=bpy.data.collections.new('c'); bpy.context.scene.collection.children.link(co); [co.objects.link(x) for x in O[1:]]; m.collection=co; return outward(*get(o))
def outward(V,F):
  """面全朝外：并完、挖完以后有的三角形会翻过来，游戏里就是一个个窟窿"""
  b=bmesh.new(); v=[b.verts.new(p) for p in V]
  for f in F:
    try: b.faces.new([v[i] for i in f])
    except ValueError: pass
  bmesh.ops.recalc_face_normals(b,faces=b.faces); b.verts.index_update(); G=np.array([[x.index for x in f.verts] for f in b.faces]); P=np.array([x.co[:] for x in b.verts]); b.free(); return P,G
def solids(V,F,least=.02):
  """哪些三角形属于够大的整块：连在一起的体积太小的（劈剩的薄片、碎渣）不要"""
  par=np.arange(len(V))
  while True:
    m=par[F].min(1); z=par.copy(); [np.minimum.at(z,F[:,k],m) for k in range(3)]
    if (z==par).all(): break
    par=z
  v=np.einsum('ij,ij->i',V[F[:,0]],np.cross(V[F[:,1]],V[F[:,2]]))/6; c=par[F[:,0]]; S=np.abs(np.bincount(c,v,len(V))); return S[c]>least*S.max()
def groups(V,F,ang=4.):
  """共面的三角形归成一组"""
  n=nz(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])); A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2; par=list(range(len(F))); d={}
  def fd(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
  B={}
  for t in range(len(F)):
    for k in range(3): a,b=int(F[t,k]),int(F[t,(k+1)%3]); d.setdefault((min(a,b),max(a,b)),[]).append(t)
  c=np.cos(np.radians(ang))
  for e,t in d.items():
    if len(t)==2 and n[t[0]]@n[t[1]]>c: par[fd(t[0])]=fd(t[1])
  g=np.array([fd(t) for t in range(len(F))]); L=np.zeros(len(F))
  for e,t in d.items():
    if len(t)!=2 or g[t[0]]!=g[t[1]]: l=np.linalg.norm(V[e[0]]-V[e[1]]); [L.__setitem__(g[x],L[g[x]]+l) for x in t]
  S=np.bincount(g,A,len(F)); return n,A,g,2*S[g]/np.maximum(L[g],1e-6),S[g]   # 最后两个：大概有多宽、多大
def cut_long(V,F,step):
  b=bmesh.new(); v=[b.verts.new(p) for p in V]
  for f in F:
    try: b.faces.new([v[i] for i in f])
    except ValueError: pass
  for _ in range(5):
    L=[e for e in b.edges if e.calc_length()>step]
    if not L: break
    bmesh.ops.subdivide_edges(b,edges=L,cuts=1); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3],quad_method='SHORT_EDGE',ngon_method='BEAUTY')
  b.verts.index_update(); P=np.array([x.co[:] for x in b.verts]); G=np.array([[x.index for x in f.verts] for f in b.faces]); b.free(); return P,G
def sky(P,N,T,R,ground=None,k=40):
  """从每个点往外看，看得见多少天"""
  i=np.arange(k)+.5; z=1-i/k; r=np.sqrt(1-z*z); a=2.39996*i; H=np.stack([r*np.cos(a),r*np.sin(a),z],1); o=np.zeros(len(P))
  for j,(p,n) in enumerate(zip(P,N)):
    x=np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0]); x/=np.linalg.norm(x); y=np.cross(n,x); w=0.
    for h in H:
      d=x*h[0]+y*h[1]+n*h[2]; q=T.ray_cast(Vector(p+n*.012),Vector(d),R)[3]
      w+=1. if q is None else (q/R)**.8
    o[j]=w/k
  return o
@njit(parallel=True,fastmath=True,cache=True)
def blobs(X,Y,Z,C,N,A,k):
  """扁圆包融在一起的距离：每个包中心 C、朝向 N、横向半径和厚度 A"""
  o=np.empty((len(X),len(Y),len(Z)),np.float32)
  for i in prange(len(X)):
    for j in range(len(Y)):
      for l in range(len(Z)):
        s=0.
        for t in range(len(C)):
          dx=X[i]-C[t,0]; dy=Y[j]-C[t,1]; dz=Z[l]-C[t,2]; r2=dx*dx+dy*dy+dz*dz
          if r2>(A[t,0]+.25)**2: continue
          h=dx*N[t,0]+dy*N[t,1]+dz*N[t,2]; q=np.sqrt(max(r2-h*h,0.)); e=np.sqrt((q/A[t,0])**2+(h/A[t,1])**2); s+=np.exp(-k*(e-1.)*A[t,1]*1.6)
        o[i,j,l]=-np.log(s+1e-9)/k
  return o
def moss(V,F,seed,cover=.5,thick=.056,size=(.075,.20),vox=.018,faces=1500,ymin=.35,bias=(0,0),scale=1.,flat=.80,big=.07):
  """在朝上的面上挑几片地方，撒扁圆包；靠台沿的几个往下挂"""
  from skimage.measure import marching_cubes
  q=np.random.default_rng(seed); n=nz(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])); A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2; T=BVHTree.FromPolygons(V.tolist(),F.tolist())
  up=(n[:,1]>flat)&(V[F].mean(1)[:,1]>ymin)&(groups(V,F,9.)[4]>big*scale); w=A*up
  if w.sum()<.05: return None
  t=q.choice(len(F),6000,p=w/w.sum()); b=q.dirichlet((1,1,1),6000); P=(V[F[t]]*b[...,None]).sum(1); N=n[t]
  free=np.array([T.ray_cast(Vector(p+m*.02),Vector((0,1,0)),1.2)[0] is None for p,m in zip(P,N)]); P,N=P[free],N[free]
  # 哪里长：几个中心，离得近的地方长得满，边缘自己收圆
  wv=lambda p,f,s: sum(np.sin(p@(nz(np.random.default_rng(s+i).normal(size=3))*f*(.7+.5*i))+i*1.7) for i in range(4))/4
  g=wv(P,2.1/scale,seed*7+1)+.75*wv(P,4.6/scale,seed*7+2)+P[:,0]*bias[0]+P[:,2]*bias[1]; keep=g>np.quantile(g,1-cover); P,N,g=P[keep],N[keep],g[keep]; g=(g-g.min())/max(np.ptp(g),1e-6)
  C,M,R=[],[],[]
  for p,m,e in zip(P,N,g):
    r=q.uniform(*size)*(.55+.60*min(1.,e*2.2))
    if all(np.linalg.norm(p-c)>.62*(r+s[0])*.92 for c,s in zip(C,R)): C.append(p+m*thick*.10); M.append(m); R.append((r,thick*(.55+.85*q.random()**1.5)*(.50+.70*min(1.,e*2.0))))
  E=[]   # 靠台沿的往下挂一截
  for c,m,(r,h) in zip(list(C),list(M),list(R)):
    if q.random()>.30: continue
    for a in q.permutation(8)[:4]:
      d=np.array([np.cos(a*.785),0,np.sin(a*.785)]); s=c+d*r*.95
      if T.ray_cast(Vector(s+np.array([0,.06,0])),Vector((0,-1,0)),.20)[0] is not None: continue
      z=T.find_nearest(Vector(s-np.array([0,q.uniform(.05,.15),0]))); 
      if z[0] is None or z[1][1]>.6 or np.linalg.norm(np.array(z[0])-c)>r*1.35: continue
      E.append((np.array(z[0]),np.array(z[1]),r*q.uniform(.38,.85),h*q.uniform(.6,.95))); break
  for p,m,r,h in E: C.append(p); M.append(m); R.append((r,h))
  for c,m,(a_,h) in zip(list(C),list(M),list(R)):   # 每垫外头铺一圈薄的
    for _ in range(2):
      d=nz(np.cross(m,q.normal(size=3))); z=T.find_nearest(Vector(c+d*a_*q.uniform(.7,1.5)-np.array([0,q.uniform(0,.05),0])))
      if z[0] is None or z[1][1]<-.1: continue
      C.append(np.array(z[0])); M.append(np.array(z[1])); R.append((a_*q.uniform(.7,1.15),thick*q.uniform(.22,.40)))
  C,M,R=np.array(C),np.array(M),np.array(R); lo,hi=C.min(0)-.40,C.max(0)+.40; X,Y,Z=[np.arange(lo[k],hi[k],vox) for k in range(3)]; D=blobs(X,Y,Z,C,M,R,62./scale); G3=np.stack(np.meshgrid(X,Y,Z,indexing='ij'),-1).reshape(-1,3); near=np.abs(D.ravel())<.09; wn=np.zeros(D.size); wn[near]=noise3(G3[near],15./scale,seed)*.013*scale+noise3(G3[near],32./scale,seed+1)*.006*scale; D=D+wn.reshape(D.shape).astype(np.float32)   # 包不是正圆，表面坑坑洼洼
  
  p,f,_,_=marching_cubes(D,0.); f=f[:,::-1]; p=p*vox+lo; o=mk('m',p,f.astype(int)); s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=2; p,f=get(o)
  for x in range(len(p)):   # 悬出石头外面的拉回来，贴着石面走
    z=T.find_nearest(Vector(p[x])); a=np.array(z[0]); k=np.linalg.norm(p[x]-a); lim=thick*1.05
    if k>lim*.5: p[x]=a+(p[x]-a)*(lim*(1-.5*np.exp(-(k-lim*.5)/(lim*.5)))/k)
  c=np.array([ (lambda z:(np.array(p_)-np.array(z[0]))@np.array(z[1]))(T.find_nearest(Vector(p_))) for p_ in p]); keep=(c[f]>-.018).any(1); f=f[keep]; u,i=np.unique(f,return_inverse=True); p=p[u]; f=i.reshape(-1,3); c=c[u]
  if len(f)<40: return None
  par=np.arange(len(p))
  while True:   # 连成一片的归一组，零零碎碎的小垫子不要
    m=np.minimum(np.minimum(par[f[:,0]],par[f[:,1]]),par[f[:,2]]); z=par.copy(); [np.minimum.at(z,f[:,k],m) for k in range(3)]
    if (z==par).all(): break
    par=z
  cnt=np.bincount(par[f[:,0]],minlength=len(p)); f=f[cnt[par[f[:,0]]]>.10*cnt.max()]; u,i=np.unique(f,return_inverse=True); p=p[u]; f=i.reshape(-1,3)
  o=mk('m2',p,f); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1.,faces/len(f)); p,f=get(o); c=np.array([(lambda z:(np.array(p_)-np.array(z[0]))@np.array(z[1]))(T.find_nearest(Vector(p_))) for p_ in p])
  if (np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])@[0,1,0]).sum()<0: f=f[:,::-1]
  fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); N=np.zeros_like(p); [np.add.at(N,f[:,k],fn) for k in range(3)]; return p,f,nz(N),np.clip(c/thick,0,1.6)
def pack(V,F,ang,q,sun=None,step=.34,moss_=None,R=1.1,occ=None,ground=-.05):
  """石头 + 苔 → 点、面、角法线、颜色"""
  n,A,g,wid,S=groups(V,F); tone={k:q.random() for k in np.unique(g)}; bev=(wid<.055)&(n[:,1]>-.4); T=BVHTree.FromPolygons(V.tolist(),F.tolist()) if occ is None else occ
  cn=np.repeat(n[:,None],3,1); C=corner(V,F,ang); smooth=False; P=V[F].reshape(-1,3); N=cn.reshape(-1,3); G=np.repeat(np.where(bev,1.,np.array([tone[k] for k in g])*.45),3)
  key=np.c_[np.round(P,4),np.round(N*50),np.round(G*40)]; _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); P,N,G=P[a],N[a],G[a]; f=b.reshape(-1,3); ao=sky(P,N,T,R)*(.58+.42*np.clip((P[:,1]+.10)/.42,0,1)**.8); col=np.c_[np.clip(ao,.02,1)*255,G*0,np.where(G>.9,74,52+np.round(G/.45*20)),np.zeros(len(P))]
  if moss_ is None: return P,f,N,col
  p,mf,mn,h=moss_; hh=np.clip(h/1.1,0,1); c2=np.c_[np.clip(.62+.38*hh,0,1)*255,hh*0,84+np.round(hh*22),np.zeros(len(p))]; return np.r_[P,p],np.r_[f,mf+len(P)],np.r_[N,mn],np.r_[col,c2]
def hew(r,seed,bev=.020,chips=9,steps=4,bend=1.,chip=(.04,.11),floor=-.75,step=.60,moss_kw=None,far=True,ch=None):
  bpy.ops.wm.read_factory_settings(use_empty=True); q=np.random.default_rng(seed); PL=np.array(r.pl,float); O=[]
  for b in range(len(r.off)-1):
    if len(r.core) and r.core[b]: continue
    a=PL[r.off[b]:r.off[b+1]]; nn,hh=chisel(a[:,:3],a[:,3],np.random.default_rng(seed*31+b),**(ch or {})); z=solid(nn,hh,bev,q)
    if z is not None: O.append(mk(f'p{b}',*z))
  V,F=union(O) if len(O)>1 else get(O[0]); n,A,g,wid,S=groups(V,F); V0,F0=V,F
  if chips:   # 先劈几级台阶，再沿着棱磕小口子（浅，只在棱上）
    E={}
    for t,f in enumerate(F):
      for k in range(3): a,b=int(f[k]),int(f[(k+1)%3]); E.setdefault((min(a,b),max(a,b)),[]).append(t)
    B=np.nonzero((wid<bev*2.4)&(n[:,1]>-.15)&(V[F].mean(1)[:,1]>.10))[0]; big=[]   # 斜边和它两旁的大面
    for t in B:
      z=[u for k in range(3) for u in E[(min(F[t][k],F[t][(k+1)%3]),max(F[t][k],F[t][(k+1)%3]))] if u!=t and S[u]>.10 and wid[u]>.2]
      if z: big.append((t,z[0]))
    K=[mk('all',V,F)]; got=[]; q.shuffle(big); T0=BVHTree.FromPolygons(V.tolist(),F.tolist())
    for t,u in big:
      if len(got)>=steps: break
      o=[w for w in big if w[0]!=t and g[w[0]]==g[t] and g[w[1]]!=g[u]]
      if not o: continue
      n1,n2=n[u],n[o[0][1]]; c=V[F[t]].mean(0)
      if n1@n2>.75 or n1@n2<-.35 or any(np.linalg.norm(c-x)<.55 for x in got): continue
      if n2[1]>n1[1]+.3 and q.random()<.5: n1,n2=n2,n1
      z=.62*np.clip(min(wid[u],wid[o[0][1]])/.75,.35,1.); v=step_cut(c+n[t]*.02,n1,n2,q,z)   # 薄板上少劈，免得剩一片刀片
      if v is None or len(v)<6: continue
      K.append(mk('c',v,outs(v))); got.append(c)
      t_=nz(np.cross(n1,n2)); a=T0.find_nearest(Vector(c+t_*z*q.choice([-1,1])*q.uniform(.5,.9)))   # 换个方向再补一刀小的：裂口拐个弯、有宽有窄
      if a[0] is not None and bend>0:
        v=step_cut(np.array(a[0]),nz(n1+q.normal(size=3)*.20),nz(n2+q.normal(size=3)*.20),q,z*.55*bend)
        if v is not None and len(v)>5: K.append(mk('c',v,outs(v)))
    w=A[B]/A[B].sum()
    for _ in range(chips):
      t=q.choice(B,p=w); c=(V[F[t]]*q.dirichlet((1,1,1))[:,None]).sum(0); s_=chip[0]+(chip[1]-chip[0])*q.random()**2.5; v=bump(c+n[t]*s_*.82,s_,q)
      if v is not None: K.append(mk('c',v,outs(v)))
    V,F=union(K,'DIFFERENCE')
  o=mk('w',V,F); d=o.modifiers.new('w','WELD'); d.merge_threshold=.004; V,F=outward(*get(o)); F=F[solids(V,F)]; k=V[F].mean(1)[:,1]>floor; F=F[k]; ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); F=F[ar>1e-7]; u,i=np.unique(F,return_inverse=True); V,F=V[u],i.reshape(-1,3)
  m=moss(V,F,seed+3,**moss_kw) if moss_kw else None; Vs,Fs=cut_long(V,F,step); out=dict(near=pack(Vs,Fs,20.,np.random.default_rng(seed+9),moss_=m))
  if far:   # 远模：同样几块，不倒斜边、不敲缺口，直接并起来。不减面：一减，斜边就被撕开，露出一条条缝
    O=[]
    for b in range(len(r.off)-1):
      if len(r.core) and r.core[b]: continue
      a=PL[r.off[b]:r.off[b+1]]; nn,hh=chisel(a[:,:3],a[:,3],np.random.default_rng(seed*31+b),**(ch or {})); z=solid(nn,hh,0,q)
      if z is not None: O.append(mk(f'f{b}',*z))
    Vf,Ff=union(O) if len(O)>1 else get(O[0]); o=mk('fw',Vf,Ff); d=o.modifiers.new('w','WELD'); d.merge_threshold=.004; Vf,Ff=outward(*get(o)); Ff=Ff[Vf[Ff].mean(1)[:,1]>floor]; mf=None
    if m is not None:
      o=mk('fm',m[0]-m[2]*.004,m[1]); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1.,170/len(m[1])); p,f=get(o); T=BVHTree.FromPolygons(Vf.tolist(),Ff.tolist()); fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); N=np.zeros_like(p); [np.add.at(N,f[:,k],fn) for k in range(3)]; mf=(p,f,nz(N),np.array([np.interp(np.linalg.norm(np.array(T.find_nearest(Vector(x))[0])-x),[0,.05],[.25,1.1]) for x in p]))
    out['far']=pack(Vf,Ff,20.,np.random.default_rng(seed+9),moss_=mf)
  return out
