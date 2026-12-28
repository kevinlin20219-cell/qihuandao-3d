#!/usr/bin/env python3
"""把 rocks_def.py 里定义的石头做成游戏能用的东西：雕 → 网格 → 减面 → 展开 → 画进图集 → 写进 hero.wasm。
  python3 build.py            全部重做（每件约一分钟）
  python3 build.py rockA      只重做这几件，图集里别的格子不动
  Q=2 python3 build.py …      快做（雕刻格子放大一倍），看大形用
图集：hero_rock_c.webp 颜色 + 透明通道里的青苔量；hero_rock_n.webp 模型空间法线。每件占一格，格子在 SLOT 里。细节贴图另做，见 detail.py。"""
import sys,os,time,pickle,numpy as np,cv2; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sculpt import *; from sculpt import _ao; from paint import *; import rocks_def, heropack; from PIL import Image
SITE=os.path.join(HERE,'../../../site/models/hero_v1'); W=os.environ.get('HERO_OUT','/home/claude/w_hero'); os.makedirs(W,exist_ok=True); os.makedirs(SITE,exist_ok=True); QK=float(os.environ.get('Q','1'))
AT=(2048,2560)   # 图集 宽 高
# 名字: (图集格子 x y w h, 近模面数, 远模面数, 雕刻格子大小)
SLOT={'rockA':((0,0,704,768),4600,300,.021),'wallA':((704,0,448,768),3600,600,.040),'wallB':((1152,0,448,768),3600,600,.040),'wallC':((1600,0,448,768),3600,600,.040),'rootA':((0,768,512,256),1300,170,.017),'talusA':((512,768,640,256),1500,180,.030),
 'pebA':((1152,768,298,256),420,90,.0085),'pebB':((1450,768,298,256),420,90,.0085),'pebC':((1748,768,300,256),420,90,.0085),'wallD':((0,1024,448,768),3600,600,.040),'wallE':((448,1024,448,768),3600,600,.040),
 'rockB':((896,1024,576,1024),2300,220,.0135),'rockC':((1472,1024,576,1024),2300,220,.0135),'rockD':((0,2048,682,512),2300,220,.0135),'rockE':((682,2048,682,512),2300,220,.0135),'rockF':((1364,2048,682,512),2300,220,.0135),   # (1472,1706) 往右下 576×342 还空着
 **{'step'+c:((i*149,1792,149,256),150,0,.0068) for i,c in enumerate('ABCDEF')}}
KIND={'rootA':128,'rockA':30}   # 顶点颜色 B：0 近看的石头，128 树根，255 岩壁，30 Blender 做的近看石头（棱和缝是模型本身，法线用顶点的）（着色器按它选细节贴图的大小）
@njit(**J)
def raster(uv,F,w,h):
  I=np.full((h,w),-1,np.int32); B=np.zeros((h,w,3),np.float32)
  for t in range(len(F)):
    a,b,c=uv[F[t,0]],uv[F[t,1]],uv[F[t,2]]; x0=max(0,int(min(a[0],b[0],c[0])-1.5)); x1=min(w-1,int(max(a[0],b[0],c[0])+1.5)); y0=max(0,int(min(a[1],b[1],c[1])-1.5)); y1=min(h-1,int(max(a[1],b[1],c[1])+1.5)); D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(D)<1e-9: continue
    m=1./math.sqrt(abs(D))*.9
    for y in range(y0,y1+1):
      for x in range(x0,x1+1):
        px,py=x+.5,y+.5; v=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/D; q=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/D; u=1-v-q; lo=min(u,v,q)
        if lo>=0 or (lo>-m and I[y,x]<0): I[y,x]=t; B[y,x,0]=u;B[y,x,1]=v;B[y,x,2]=q
  return I,B
def clean(p,f):
  k=np.unique(f); o=np.full(len(p),-1); o[k]=np.arange(len(k)); return p[k],o[f]
def comps(n,f):
  import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; e=np.r_[f[:,[0,1]],f[:,[1,2]]]; return cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1]
def parts(p,f,least):
  """丢掉飘着的碎渣（草皮、裂缝里会冒出一些）"""
  lb=comps(len(p),f); n=np.bincount(lb[f[:,0]]); return clean(p,f[n[lb[f[:,0]]]>least])
def simp(p,f,n):
  import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('r'); me.vertices.add(len(p)); me.vertices.foreach_set('co',p.astype('f4').ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4')); me.update(calc_edges=True)
  o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o); w=o.modifiers.new('w','WELD'); w.merge_threshold=.004; d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1.,n/len(f)); bpy.context.view_layer.update(); e=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); e.calc_loop_triangles(); return parts(np.array([v.co[:] for v in e.vertices]),np.array([x.vertices[:] for x in e.loop_triangles]),6)
@njit(**J)
def _spot(occ,ys,xs,mh,mw):
  H,W=occ.shape
  for y in range(H-mh+1):
    for x in range(W-mw+1):
      ok=True
      for k in range(len(ys)):
        if occ[y+ys[k],x+xs[k]]: ok=False; break
      if ok: return y,x
  return -1,-1
def charts(p,f,lim=.62):
  """按朝向分片、各自正投影：石头是一块块平面，这样片少、不变形。xatlas 碰上减过面的缝会碎成九百多片"""
  import heapq; e=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); A=np.linalg.norm(e,axis=1); n=e/np.maximum(A,1e-12)[:,None]; d={}; nb=[[] for _ in f]
  for t in range(len(f)):
    for a,b in((0,1),(1,2),(2,0)): d.setdefault((min(f[t,a],f[t,b]),max(f[t,a],f[t,b])),[]).append(t)
  for v in d.values():
    if len(v)==2: nb[v[0]].append(v[1]); nb[v[1]].append(v[0])
  L=np.full(len(f),-1); M=[]
  for s0 in np.argsort(-A):
    if L[s0]>=0: continue
    c=len(M); m=n[s0]*A[s0]; q=[(0.,s0)]
    while q:
      _,t=heapq.heappop(q)
      if L[t]>=0 or (A[t]>1e-9 and n[t]@(m/np.linalg.norm(m))<lim and t!=s0): continue
      L[t]=c; m=m+n[t]*A[t]; [heapq.heappush(q,(-n[u]@n[t],u)) for u in nb[t] if L[u]<0]
    M.append(m)
  for _ in range(3):   # 太碎的片并给朝向最接近的邻居
    B=np.bincount(L,A,len(M))
    for t in np.nonzero(B[L]<.05)[0]:
      z=[(n[t]@(M[L[u]]/max(np.linalg.norm(M[L[u]]),1e-9)),L[u]) for u in nb[t] if B[L[u]]>=.05]
      if z and max(z)[0]>.25: L[t]=max(z)[1]
  B=np.bincount(L,A,len(M))/2; tiny=B[L]<.012; v=[];i=np.zeros_like(f);uv=[];lb=[];k=0   # 缝里的碎屑：全收到一小格里，不各占一块
  for c in [*np.unique(L[~tiny]),-9]:
    j=np.nonzero(tiny if c==-9 else (L==c)&~tiny)[0]
    if not len(j): continue
    u,g=np.unique(f[j],return_inverse=True); lb.append(np.full(len(u),c)); m=(n[j]*A[j][:,None]).sum(0); m/=max(np.linalg.norm(m),1e-9); x=np.cross([0,1,0] if abs(m[1])<.8 else [1,0,0],m); x/=np.linalg.norm(x); y=np.cross(m,x); v.append(u); uv.append(np.stack([p[u]@x,-(p[u]@y)],1)*(c!=-9)+(np.random.default_rng(1).random((len(u),2))*.10 if c==-9 else 0.)); i[j]=g.reshape(-1,3)+k; k+=len(u)
  return np.concatenate(v),i,np.concatenate(uv),np.concatenate(lb)
def unwrap(p,n,f,w,h,pad,own=False):
  """xatlas 切块展开，再自己把一块块塞进 w×h 的格子（xatlas 只会塞成正方形，长条格子会浪费一半）"""
  if own: v,i,uv,lb=charts(p,f); ids=np.unique(lb[i[:,0]]); C=[]
  else:
   import xatlas; A=xatlas.Atlas(); A.add_mesh(p.astype(np.float32),f.astype(np.uint32),n.astype(np.float32)); co=xatlas.ChartOptions(); co.max_cost=9.; co.normal_deviation_weight=1.; co.max_iterations=4; po=xatlas.PackOptions(); po.texels_per_unit=60.; po.resolution=0; po.rotate_charts=False; A.generate(co,po); v,i,uv=A[0]; i=i.astype(int); uv=(uv*[A.width,A.height]/60.).astype(np.float64); lb=comps(len(v),i); ids=np.unique(lb[i[:,0]]); C=[]
  for c in ids:
    t=i[lb[i[:,0]]==c]; k=np.unique(t); q=uv[k]; o=np.full(len(v),-1); o[k]=np.arange(len(k)); q=q-q.mean(0); b=None
    for a in np.linspace(0,np.pi/2,10)[:-1]:   # 转到外框最小
      R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); z=q@R.T; e=np.ptp(z,axis=0).prod()
      if b is None or e<b[0]*.98: b=(e,z-z.min(0))
    C.append((k,o[t],b[1]))
  C.sort(key=lambda c:-np.ptp(c[2],axis=0).max()*np.ptp(c[2],axis=0).min()**.3); area=np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1).sum()/2; g=2
  def fit(D):
    occ=np.zeros((h//g,w//g),np.uint8); out=np.zeros_like(uv); r=np.random.default_rng(1)
    for k,t,z in C:
      best=None
      for rot in(0,1,2,3):
        u=z if rot==0 else np.stack([z[:,1],z[:,0].max()-z[:,0]],1) if rot==1 else z.max(0)-z if rot==2 else np.stack([z[:,1].max()-z[:,1],z[:,0]],1); u=u*D+pad; mw,mh=(np.ceil((u.max(0)+pad)/g).astype(int)+1)
        if mw>occ.shape[1] or mh>occ.shape[0]: continue
        m=np.zeros((mh,mw),np.uint8)
        for a in np.round(u[t]/g*16).astype(np.int32): cv2.fillConvexPoly(m,a,1,8,4)
        m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=max(1,(pad+1)//g)); ys,xs=np.nonzero(m); e=r.permutation(len(ys)); y,x=_spot(occ,ys[e],xs[e],mh,mw)
        if y>=0 and (best is None or y+mh<best[0]): best=(y+mh,y,x,ys,xs,u)
      if best is None: return None
      _,y,x,ys,xs,u=best; occ[y+ys,x+xs]=1; out[k]=u+[x*g,y*g]
    return out
  lo,hi=2.,(w*h/area)**.5; res=None
  for _ in range(7):
    m=(lo+hi)/2 if res is not None else hi*.80; r_=fit(m)
    if r_ is not None: lo,res=m,r_
    else: hi=m
  if res is None: res=fit(lo)
  print('  展开：每米',round(lo),'像素，块数',len(C),'利用率',round(area*lo*lo/w/h,2)); return v,i,res
def sharp(a,k,r=1.1):
  """贴图缩到游戏里会糊一层，先锐一点"""
  a=a.astype(np.float32); return a+(a-cv2.GaussianBlur(a,(0,0),r))*k
def tube(k):
  """树根：网格是扫出来的，贴图是三条树皮，大家共用；法线用顶点的"""
  (X,Y,w,h),*_=SLOT[k]; sd=getattr(rocks_def,k).sd; M={}
  for sfx,(p,n,u,ao,i) in zip(('','_f'),getattr(rocks_def,k)()):
    b=h//3; U=np.c_[(X+4+u[:,0]*(w-8))/AT[0],(Y+u[:,2]*b+2.5+u[:,1]*(b-5))/AT[1]]; q=np.unique(i); o=np.full(len(p),-1); o[q]=np.arange(len(q)); c=np.zeros((len(q),4)); c[:,0]=np.clip(ao[q],.15,1)*255; c[:,2]=KIND[k]
    M[k+sfx]=dict(p=p[q].astype('<f4'),n=np.c_[np.round(n[q]*127),np.zeros(len(q))].astype('i1'),u=np.round(U[q]*65535).astype('<u2'),c=c.astype('u1'),i=o[i].astype('<u2')); print('  ',k+sfx,len(i),'面',len(q),'点',p[q].min(0).round(2),p[q].max(0).round(2))
  a=bark(w,h,sd); C=np.zeros((h,w,4)); C[...,:3]=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055); np.savez_compressed(f'{W}/{k}.npz',c=(np.clip(C,0,1)*255+.5).astype(np.uint8),n=np.full((h,w,3),128,np.uint8)); pickle.dump(M,open(f'{W}/{k}.pkl','wb'))
def vn(V,F): f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],f) for k in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def shell(g,least=1500):
  """Blender 做的石头 + 单独一层青苔：苔有厚度，边缘扎进石头里。返回 点、面、点的法线、每个角的法线（展开以后再按它把硬棱两边的点拆开：先拆开的话，一条棱就是一条接缝，贴图会碎成一千多块）"""
  V,F,C=g.bl; q,i,nr=V,F,vn(V,F)
  p,f=g.mesh(1,.012); S=lambda D,x:sample(D,g.lo,g.v,x.astype(np.float32)); c_=p[f].mean(1); f=f[(S(g.rock,c_)>.012)&(c_[:,1]>-.2)]; c_=p[f].mean(1); f=f[_ao(g.rock,g.lo,g.v,(c_+[0,.03,0]).astype(np.float32),np.tile(np.array([0,1,0],np.float32),(len(f),1)),.6,24,-9.)>.42]; p,f=parts(p,f,400); p,f=simp(p.astype(float),f,least); n=grad(g.b1,g.lo,g.v,p.astype(np.float32),g.v*2); t=S(g.rock,p); p=p-n*(ss(.034,.012,t)*.024)[:,None]
  print('   苔',len(f),'面，石头',len(F),'面，点',len(q)); return np.r_[q,p],np.r_[i,f+len(q)],np.r_[nr,n],np.r_[C,n[f]]
def one(k):
  t0=time.time(); (X,Y,w,h),nn,nf,vx=SLOT[k]; info=getattr(rocks_def,k).__dict__; g=getattr(rocks_def,k)(vx*QK); ground=info.get('ground',0.); foot=info.get('foot',0.); sd=info.get('sd',0.)
  if k.startswith('wall') and hasattr(g,'m1'): from scipy.ndimage import gaussian_filter as gf_; MB=gf_(g.m,.40/g.v,mode='nearest',truncate=2.)
  g=prep(g,info.get('k',1.)); p,f=g.mesh(2,info.get('soft',.085*g.k)); f=f[info['keep'](p[f].mean(1))]
  p,f=parts(p,f,400 if g.v>.01 else 120); print(k,'细模',len(f),'面 %.0fs'%(time.time()-t0))
  M={};out=np.zeros((h,w,4),np.float32);on=np.zeros((h,w,3),np.float32);cov=np.zeros((h,w),bool); fh=h//11
  fh=fh if nf else 0
  for sfx,n_,box in((('',nn,(0,0,w,h-fh)),('_f',nf,(0,h-fh,w,fh))) if nf else (('',nn,(0,0,w,h)),)):
    if hasattr(g,'bl') and not sfx: q,i,nr,cn=shell(g)
    else: q,i=simp(p,f,n_); nr=grad(g.b1,g.lo,g.v,q.astype(np.float32),g.v*2)
    v,i,uv=unwrap(q,nr,i,box[2],box[3],3 if not sfx else 2,own=hasattr(g,'bl') and not sfx); q,nr=q[v],nr[v]; uv=uv+[box[0],box[1]]
    if hasattr(g,'bl') and not sfx: _,a_,b_=np.unique(np.c_[i.ravel(),np.round(cn.reshape(-1,3)*24).astype(int)],axis=0,return_index=True,return_inverse=True); w_=i.ravel()[a_]; q,uv,nr,i=q[w_],uv[w_],cn.reshape(-1,3)[a_],b_.reshape(-1,3)
    I,B=raster(uv.astype(np.float64),i,w,h); m=(I>=0)&~cov; tr=i[I[m]]; b=B[m][...,None]; P0=(q[tr]*b).sum(1); N0=(nr[tr]*b).sum(1); N0/=np.maximum(np.linalg.norm(N0,axis=1,keepdims=True),1e-6); P=P0.astype(np.float32); L=.12*g.k
    for _ in range(4): P=P-(np.clip(sample(g.d,g.lo,g.v,P),-L,L)[:,None]*N0).astype(np.float32)*.8
    BL=hasattr(g,'bl') and not sfx; P=P0.astype(np.float32) if BL else snap(g,P,2,.05); c,n2,ao,mk=shade(g,P,sd,ground,foot=foot,key=info.get('key',(-.55,.35,.6)),tint=info.get('tint',(.88,.84,.76)),fade=info.get('fade'),lift=info.get('lift',0.),flat=N0 if BL else None)
    if BL: a_=_ao(g.d,g.lo,g.v,(P0+N0*.035).astype(np.float32),N0.astype(np.float32),.60,72,ground); c=c*(.20+.80*ss(.03,.58,a_))[:,None]   # 缝里的黑一点一点算，按顶点算的话会是一团团锅底灰
    ds=np.linalg.norm(P-P0,axis=1)/g.k; wd=ss(.07,.17,ds)[:,None]   # 减面以后有的面横跨石缝，贴图被拖成一条条白道：这些地方盖成一片平的暗灰
    c=c*(1-wd)+wd*np.array([.125,.115,.098])*np.array(info.get('tint',(1,1,1))); n2=n2*(1-wd)+N0*wd; n2/=np.maximum(np.linalg.norm(n2,axis=1,keepdims=True),1e-6)
    if k.startswith('step'):   # 边上积着土：石头和路面之间没有一刀切的硬边
      rm=ss(.70,1.02,np.hypot(P[:,0]/.53,P[:,2]/.43)+.20*nmap(P,5.,5.,5.,sd,3)); rm=np.maximum(rm,ss(.0,-.035,P[:,1]))[:,None]; c=c*(1-rm*.88)+rm*.88*np.array([.46,.30,.17])*(.9+.35*nmap(P,14.,14.,14.,sd+9.,2)[:,None])
    if k=='rockA' and os.path.exists(f'{W}/rootA.pkl'):   # 树根压着的地方：一道暗缝，两边沾一点苔，根才像长在石头上
      from scipy.spatial import cKDTree; r_=pickle.load(open(f'{W}/rootA.pkl','rb'))['rootA']; t_=r_['p'].astype(float)[r_['i'].reshape(-1,3).astype(int)]; b_=np.random.default_rng(3).dirichlet((1,1,1),(len(t_),40)); e_=cKDTree(np.einsum('nkc,ncd->nkd',b_,t_).reshape(-1,3)).query(P0)[0]
      c=c*(1-.68*ss(.105,.015,e_)[:,None]); mk=np.maximum(mk,ss(.17,.05,e_+.10*nmap(P,3.,3.,3.,sd+7.,3))*.62*ss(-.25,.35,n2[:,1]+.35))
    if k.startswith('wall') and hasattr(g,'m1'): mk=mk*ss(.10,.26,sample(MB,g.lo,g.v,P))   # 巴掌大的孤零零一点苔像贴纸，去掉
    out[m]=np.c_[c,mk];on[m]=n2;cov|=m
    va=_ao(g.b1,g.lo,g.v,q.astype(np.float32),nr,2.6*g.k,48,ground); vc=np.zeros((len(q),4)); vc[:,0]=np.clip(.30+va*1.05,.2,1)*255
    if hasattr(g,'bl') and not sfx: v2=_ao(g.d,g.lo,g.v,(q+nr*.03).astype(np.float32),nr.astype(np.float32),.55,48,ground); vc[:,0]=np.clip(vc[:,0]/255*(.52+.48*ss(.02,.62,v2)),.04,1)*255   # 缝里黑、缝口外面不黑：硬棱两边各有各的点
    vc[:,2]=KIND.get(k,255 if k.startswith(('wall','talus')) else 0)*(k!='rockA' or not sfx); U=np.c_[(uv[:,0]+X)/AT[0],(uv[:,1]+Y)/AT[1]]
    M[k+sfx]=dict(p=(q*info.get('scale',1.)).astype('<f4'),n=np.c_[np.round(nr*127),np.zeros(len(q))].astype('i1'),u=np.round(np.clip(U,0,1)*65535).astype('<u2'),c=vc.astype('u1'),i=i.astype('<u2')); print('  ',k+sfx,len(i),'面',len(q),'点',q.min(0).round(2),q.max(0).round(2),'%.0fs'%(time.time()-t0))
  # 边上的空白用最近的颜色填满：缩小的时候不会渗黑边
  from scipy.ndimage import distance_transform_edt as edt; ix=edt(~cov,return_distances=False,return_indices=True); out=out[ix[0],ix[1]]; on=on[ix[0],ix[1]]; out[...,:3]=np.clip(sharp(out[...,:3],.80 if g.k>1.3 else .40),.003,.95); on=sharp(on,.55); on/=np.maximum(np.linalg.norm(on,axis=-1,keepdims=True),1e-6); C=out.copy(); a=out[...,:3]; C[...,:3]=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055); np.savez_compressed(f'{W}/{k}.npz',c=(np.clip(C,0,1)*255+.5).astype(np.uint8),n=(np.clip(on*.5+.5,0,1)*255+.5).astype(np.uint8)); pickle.dump(M,open(f'{W}/{k}.pkl','wb')); print('  画完 %.0fs'%(time.time()-t0))
def out_(m):
  """朝外的面占多少：树根曾经整根翻在里面，只看得到几条黑边"""
  p=m['p'].astype(float); i=m['i'].reshape(-1,3).astype(int); f=np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]); a=np.linalg.norm(f,axis=1); return a[(f*m['n'][i][...,:3].astype(float).mean(1)).sum(1)>0].sum()/a.sum()
def pack():
  C=np.zeros((AT[1],AT[0],4),np.uint8);C[...,:3]=110;N=np.full((AT[1],AT[0],3),128,np.uint8);R={}
  for k,((x,y,w,h),*_) in SLOT.items():
    if os.path.exists(f'{W}/{k}.npz'):
      z=np.load(f'{W}/{k}.npz')
      if z['c'].shape!=(h,w,4): print('  跳过旧格子',k); continue
      C[y:y+h,x:x+w]=z['c'];N[y:y+h,x:x+w]=z['n']; R.update(pickle.load(open(f'{W}/{k}.pkl','rb')))
  for k in [k for k in R if k.startswith(('wall','talus'))]:   # 左右反过来的一份（名字后面加 x）：贴图不用再画，多一种样子
    m=R[k]; q=k.replace('_f','')+'x'+('_f' if k.endswith('_f') else ''); c=m['c'].copy(); c[:,3]=255; R[q]=dict(p=(m['p']*np.array([-1,1,1],'<f4')).astype('<f4'),n=(m['n']*np.array([-1,1,1,1],'i1')).astype('i1'),u=m['u'],c=c,i=m['i'].reshape(-1,3)[:,::-1].copy())
  Image.fromarray(C,'RGBA').save(SITE+'/hero_rock_c.webp',quality=88,alpha_quality=80,method=5,exact=True); Image.fromarray(N,'RGB').save(SITE+'/hero_rock_n.webp',quality=88,method=5); heropack.write(SITE+'/hero.wasm',R); bad=[k for k,m in R.items() if out_(m)<.9]; print((f'面朝反了：{bad}' if bad else '')+str(heropack.check(R) or '' if not bad else '') or '检查通过',{f:os.path.getsize(SITE+'/'+f)//1024 for f in sorted(os.listdir(SITE))},'KB')
if __name__=='__main__':
  for k in sys.argv[1:] or SLOT: (tube if getattr(getattr(rocks_def,k),'tube',0) else one)(k)
  pack()
