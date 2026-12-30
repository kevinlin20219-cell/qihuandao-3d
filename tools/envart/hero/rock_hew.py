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
def cells(P,f,seed):
  """一簇簇小绒团：离最近的团心多远，团心 1、团缝 0"""
  Q=P*f; I=np.floor(Q); b=np.full(len(P),9.)
  for x in(-1,0,1):
    for y in(-1,0,1):
      for z in(-1,0,1): g=I+(x,y,z); h=np.sin(g@np.array([[127.1,269.5,113.5],[311.7,183.3,271.9],[74.7,246.1,124.6]])+seed)*43758.5; b=np.minimum(b,((g+.15+.7*(h-np.floor(h))-Q)**2).sum(1))
  return np.clip(1-np.sqrt(b)*1.15,0,1)
def moss(V,F,seed,cover=.5,thick=.112,vox=.020,faces=2700,ymin=.35,bias=(0,0),scale=1.,flat=.80,big=.07,tufts=820,tall=.027,foot=.50,spots=()):
  """苔从石面往外长：f = 离石面多远 − 这里该长多厚。厚度中间大、往外慢慢到 0，所以边上贴着石头收掉，不翘、不悬空。再插一层短绒毛"""
  from skimage.measure import marching_cubes
  from scipy.spatial import cKDTree
  q=np.random.default_rng(seed); n=nz(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])); A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2; T=BVHTree.FromPolygons(V.tolist(),F.tolist()); S=groups(V,F,9.)[4]
  t=q.choice(len(F),26000,p=A/A.sum()); b=q.dirichlet((1,1,1),26000); P=(V[F[t]]*b[...,None]).sum(1); N=n[t]   # 石面上撒满点，每点算「适合长苔」几分
  wv=lambda p,f,s: sum(np.sin(p@(nz(np.random.default_rng(s+i).normal(size=3))*f*(.7+.5*i))+i*1.7) for i in range(4))/4
  K=cKDTree(P); nook=np.clip([((P[x].mean(0)-p)@m)/(.05*scale) for x,p,m in zip(K.query_ball_point(P,.16*scale),P,N)],-.6,1.2)   # 凹进去的地方（台阶根、石缝）更爱长
  up=np.clip((N[:,1]-.45)/.35,0,1)*(S[t]>big*scale*.6)*(P[:,1]>ymin); free=np.array([u>0 and T.ray_cast(Vector(p+m*.02),Vector((0,1,0)),1.2)[0] is None for p,m,u in zip(P,N,up)])
  g=wv(P,2.0/scale,seed*7+1)+.85*wv(P,4.4/scale,seed*7+2)+.28*wv(P,10./scale,seed*7+3)+1.3*nook+P[:,0]*bias[0]+P[:,2]*bias[1]; ok=free&(up>.8)
  if ok.sum()<60: return None
  w=np.where(free,up,0.)*np.clip((g-np.quantile(g[ok],1-cover))/(1.05*np.std(g[ok]))+.20,0,1)
  if foot: w=np.maximum(w,foot*np.clip(1-(P[:,1]-.02)/(.17*scale+.13*scale*wv(P,5./scale,seed+5)),0,1)*np.clip(wv(P,3.2/scale,seed+9)*3.2-.55,0,1)*(N[:,1]>-.25)*(P[:,1]>-.25))   # 石脚往上爬一点
  mk_=np.where(free,up,0.)>.5; NB=K.query_ball_point(P,.105*scale); w=np.array([w[x].mean()/max(mk_[x].mean(),.40)**.40 for x in NB])   # 除掉「周围有多少能长」：不然总是离石棱一截就缩回来，成了一个个椭圆饼
  w=np.minimum(w,1.)   # 抹匀：过了台沿还能往下挂一小截，越挂越薄
  e=np.nonzero(free&(up>.6)&(w>.004)&(w<.30))[0]   # 外圈零星几小撮
  if len(e):
    for x in q.choice(e,0):
      r_=scale*q.uniform(.035,.060); y=K.query_ball_point(P[x],r_*2.2); w[y]=np.maximum(w[y],.62*np.exp(-(np.linalg.norm(P[y]-P[x],axis=1)/r_)**2))
  for a in spots: w=np.maximum(w,(a[4] if len(a)>4 else .8)*np.exp(-(np.linalg.norm(P-np.array(a[:3]),axis=1)/a[3])**2))
  far_=np.array([w[x].mean() for x in K.query_ball_point(P,.17*scale)])*np.clip(N[:,1]*1.6-.15,0,1)   # 更外面一大圈：薄薄一层，着色器里打成由密到疏的小点
  wn=np.array([w[x].mean() for x in K.query_ball_point(P,.20*scale)])   # 这一带长得宽不宽：窄条、末梢自己变薄，不结成圆疙瘩
  # 下面的 .18 是最厚能算到多高，苔不能比它厚，不然顶上会开个口
  ok=np.maximum(w,far_)>.03; lo,hi=P[ok].min(0)-.18,P[ok].max(0)+.18; X,Y,Z=[np.arange(lo[k],hi[k]+vox,vox) for k in range(3)]; G=np.stack(np.meshgrid(X,Y,Z,indexing='ij'),-1).reshape(-1,3); d,k=K.query(G,k=6,distance_upper_bound=.18); f=np.full(len(G),.18); m=np.isfinite(d[:,5]); H=np.full(len(G),-.03)
  wt=1/(d[m]+.01)**2; ww=(w[k[m]]*wt).sum(1)/wt.sum(1); w3=(far_[k[m]]*wt).sum(1)/wt.sum(1); wd_=np.clip(((wn[k[m]]*wt).sum(1)/wt.sum(1)-.08)/.26,.34,1.); inn=lambda p: (lambda c: c(c,Vector(p),0))(lambda c,x,k: (lambda h: k%2 if h[0] is None or k>12 else c(c,h[0]+Vector((0,1e-4,0)),k+1))(T.ray_cast(x,Vector((.0013,1,.0007)))))
  f[m]=[(-1 if inn(p) else 1)*T.find_nearest(Vector(p))[3] for p in G[m]]   # 里外用「往上穿过几层面」判，靠最近那个面的朝向会在棱边上判错，长出刺来
  e=np.clip((ww-.10)/.75+(.17*wv(G[m],17./scale,seed+21)+.13*wv(G[m],31./scale,seed+22))*np.clip(ww*8,0,1)*np.clip(1.6-ww*2,0,1),0,1);   # 边上一凸一凹，不要一圈圆滑的
  cu=.6*cells(G[m],7.5/scale,seed)+.4*cells(G[m],14./scale,seed+3); st=lambda a,b: (lambda x: x*x*(3-2*x))(np.clip((e-a)/(b-a),0,1)); big_=cells(G[m],4.6/scale,seed+11)
  H[m]=thick*(.09*st(0,.10)+.34*e*(.65+.55*cu)+1.12*wd_*st(.12,1.)*(.14+.86*big_**.8)*(.64+.50*cu))-.012*(1-np.clip(e*6,0,1)); H[m]=np.maximum(H[m],np.where(w3>.05,.0030+.0110*np.clip(w3*2.2,0,1),-.02)); D=(f-H).reshape(len(X),len(Y),len(Z))
  from scipy.ndimage import maximum_filter as mx,minimum_filter as mn; W_=np.zeros(len(G)); W_[m]=ww; W_=mx(W_.reshape(D.shape),7); D=np.where(W_>.22,np.minimum(D,mx(mn(D,7),7)),D)   # 石缝口的苔别搭成小拱桥、留个窟窿：窄缝填实
  p,f,_,_=marching_cubes(D,0.); f=f[:,::-1].astype(int); p=p*vox+lo; o=mk('m',p,f); s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=3; p,f=get(o)
  hh=lambda p: np.array([(np.array(x)-np.array(a[0]))@np.array(a[1]) for x in p for a in[T.find_nearest(Vector(x))]]); c=hh(p); m=np.array([T.find_nearest(Vector(x))[1][1] for x in p[f].mean(1)])   # 竖面上的薄片也不要；特意让它往下挂的地方（spots）留着薄边
  for a_ in spots: m[np.linalg.norm(p[f].mean(1)-np.array(a_[:3]),axis=1)<a_[3]*2.2]=1.
  f=f[(c[f]>(thick*(.055+.30*np.clip((.50-m)/.25,0,1)))[:,None]).any(1)]; par=np.arange(len(p))   # 埋在石头里的底面、薄到着色器会裁掉的都不要，不然竖面上的零碎靠它和主苔连着，清不掉
  while True:
    m=par[f].min(1); z=par.copy(); [np.minimum.at(z,f[:,k],m) for k in range(3)]
    if (z==par).all(): break
    par=z
  cnt=np.bincount(par[f[:,0]],minlength=len(p)); r_=par[f[:,0]]; m=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); ny=np.bincount(r_,m[:,1],len(p))/np.maximum(np.bincount(r_,np.linalg.norm(m,axis=1),len(p)),1e-9); ny=ny*np.sign(ny[np.argmax(cnt)]); f=f[(cnt[r_]>.20*cnt.max())&((ny[r_]>.45)|(cnt[r_]==cnt.max()))];   # 太小的、整片贴在竖面上的单块不要：看着像贴纸
  u,i=np.unique(f,return_inverse=True); p=p[u]; f=i.reshape(-1,3); o=mk('m2',p,f); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1.,faces/len(f)); p,f=get(o); c=hh(p)
  if (np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])@[0,1,0]).sum()<0: f=f[:,::-1]
  fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); N=np.zeros_like(p); [np.add.at(N,f[:,k],fn) for k in range(3)]; N=nz(N); h=np.clip(c/(thick*.92),0,1.1); base=(p,f,N,h)
  # 短绒毛：一丛三根小尖，根暗尖亮，朝外斜着长。只有近模有
  a=np.linalg.norm(fn,axis=1); hf=h[f].mean(1); w=a*np.where(hf>.13,.9,.06)*np.clip((N[f].mean(1)[:,1]-.05)/.4,.10,1); t=q.choice(len(f),tufts,p=w/w.sum()); b=q.dirichlet((1,1,1),tufts); PP=(p[f[t]]*b[...,None]).sum(1); NN=nz((N[f[t]]*b[...,None]).sum(1)); HH=(h[f[t]]*b).sum(1); Tp,Tf,Tn,Th=[],[],[],[]
  for x,m,v in zip(PP,NN,HH):
    r=q.random()*6.28; u=nz(np.cross(m,[.3,.1,.9])); y=np.cross(m,u)
    for j in range(4):
      an=r+j*1.57+q.normal()*.3; d=u*np.cos(an)+y*np.sin(an); sd=np.cross(m,d); L=tall*scale*q.uniform(.65,1.25)*(.28+.80*min(1,v*1.6)); wd=L*.36; k=len(Tp)
      Tp+=[x-m*.006-sd*wd,x-m*.006+sd*wd,x+m*L*.85+d*L*.55]; Tn+=[m,m,nz(m+d*.25)]; Th+=[v*.75,v*.75,min(1.1,v*.8+.42)]; Tf.append([k,k+1,k+2])
  return base+((np.array(Tp),np.array(Tf),np.array(Tn),np.array(Th)),)
def pack(V,F,ang,q,sun=None,step=.34,moss_=None,R=1.1,occ=None,ground=-.05):
  """石头 + 苔 → 点、面、角法线、颜色"""
  n,A,g,wid,S=groups(V,F); tone={k:q.random() for k in np.unique(g)}; bev=(wid<.055)&(n[:,1]>-.4); T=BVHTree.FromPolygons(V.tolist(),F.tolist()) if occ is None else occ
  cn=np.repeat(n[:,None],3,1); C=corner(V,F,ang); smooth=False; P=V[F].reshape(-1,3); N=cn.reshape(-1,3); G=np.repeat(np.where(bev,1.,np.array([tone[k] for k in g])*.45),3)
  key=np.c_[np.round(P,4),np.round(N*50),np.round(G*40)]; _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); P,N,G=P[a],N[a],G[a]; f=b.reshape(-1,3); ao=sky(P,N,T,R)*(.58+.42*np.clip((P[:,1]+.10)/.42,0,1)**.8); col=np.c_[np.clip(ao,.02,1)*255,G*0,np.where(G>.9,74,52+np.round(G/.45*20)),np.zeros(len(P))]
  if moss_ is None: return P,f,N,col
  p,mf,mn,h=moss_[:4]
  if len(moss_)>4: a=moss_[4]; mf=np.r_[mf,a[1]+len(p)]; p=np.r_[p,a[0]]; mn=np.r_[mn,a[2]]; h=np.r_[h,a[3]]
  hh=np.clip(h/1.1,0,1); c2=np.c_[np.clip(.55+.45*hh,0,1)*255,hh*0,84+np.round(hh*22),np.zeros(len(p))]; return np.r_[P,p],np.r_[f,mf+len(P)],np.r_[N,mn],np.r_[col,c2]
def remoss(near,far,s,seed,**kw):
  """石头一个面都不动，剥掉旧苔、长上新苔。near、far = 包里的模型，s = 打包时乘过的倍数"""
  bpy.ops.wm.read_factory_settings(use_empty=True)
  def strip(m): F=np.asarray(m['i'],int).reshape(-1,3); F=F[m['c'][F[:,0],2]<79]; u,i=np.unique(F,return_inverse=True); return {k:m[k][u].copy() for k in 'pnuc'},i.reshape(-1,3)
  def add(m,F,p,f,n,h): hh=np.clip(h/1.1,0,1); k=len(p); z=np.zeros(k); return dict(p=np.r_[m['p'],(p*s).astype('f4')],n=np.r_[m['n'],np.c_[np.round(n*127),z].astype('i1')],u=np.r_[m['u'],np.zeros((k,2),'u2')],c=np.r_[m['c'],np.c_[np.clip(.55+.45*hh,0,1)*255,z,84+np.round(hh*22),z].astype('u1')],i=np.r_[F,f+len(m['p'])].astype('u2'))
  m,F=strip(near); g,G=strip(far); _,a,b=np.unique(np.round(m['p'],4),axis=0,return_index=True,return_inverse=True); V=m['p'][a].astype(float)/s; W=b.reshape(-1)[F]; W=W[(W[:,0]!=W[:,1])&(W[:,1]!=W[:,2])&(W[:,0]!=W[:,2])]
  p,f,n,h,t=moss(V,W,seed,**kw); o=mk('fm',p,f); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1.,240/len(f)); p2,f2=get(o); fn=np.cross(p2[f2[:,1]]-p2[f2[:,0]],p2[f2[:,2]]-p2[f2[:,0]]); N=np.zeros_like(p2); [np.add.at(N,f2[:,k],fn) for k in range(3)]; N=nz(N); j=[int(np.argmin(((p-x)**2).sum(1))) for x in p2]
  return add(m,F,np.r_[p,t[0]],np.r_[f,t[1]+len(p)],np.r_[n,t[2]],np.r_[h,t[3]]),add(g,G,p2+N*(-.012+.026*np.clip(h[j]/.30,0,1))[:,None],f2,N,np.maximum(h[j],.3))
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
