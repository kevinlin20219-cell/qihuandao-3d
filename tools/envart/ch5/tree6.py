#!/usr/bin/env python3
"""第五章樱花树的长法（sakura.py 调用，不单独跑）。
1. 先给树干和几根主枝的走向，再让枝条去「抢」树冠里的空位（空间殖民算法）：哪里空就往哪里长，自然分叉，越分越细，没有断头。
2. 粗细按「一根枝的截面 = 它分出去的所有枝加起来」算，从树干一路匀匀细到枝梢。
3. 粗的部分（树干、主枝）用距离场揉成一整块，树杈是连着长的；细的用管子接着做。
4. 花一小把一小把沿细枝挂；明暗按「头顶还有多少花挡着」算；近、中、远三档花都从同一副枝条上来，走远了还是同一棵树。"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a+1e-12),0,1))
def bez(P,n):
  """过控制点的顺滑曲线（Catmull-Rom），均匀取 n 点"""
  P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
  for i in range(1,len(Q)-2):
    t=np.linspace(0,1,24,endpoint=False)[:,None]; a,b,c,d=Q[i-1],Q[i],Q[i+1],Q[i+2]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
  o=np.vstack([*o,P[-1:]]); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]); x=np.linspace(0,s[-1],n); return np.stack([np.interp(x,s,o[:,j]) for j in range(3)],1)
class Skel:
  """枝条骨架：P 点、par 上一节、r 半径、seq 是不是手给的主干"""
  def __init__(s,step=.2): s.P=[];s.par=[];s.step=step;s.main=[];s.taper=.26;s.zig=.13;s.zigm=.10
  def path(s,pts,parent=-1):
    """手给一条枝：按步长切成一节节，返回每一节的编号"""
    L=np.sum(np.linalg.norm(np.diff(np.asarray(pts,float),axis=0),axis=1)); Q=bez(pts,max(3,int(round(L/s.step))+1)); ids=[]
    for i,q in enumerate(Q):
      if i==0 and parent>=0: ids.append(parent); continue
      s.P.append(q); s.par.append(ids[-1] if ids else parent); s.main.append(True); ids.append(len(s.P)-1)
    return ids
  def near(s,p): return int(np.argmin(np.linalg.norm(np.array(s.P)-np.asarray(p),axis=1)))
  def grow(s,A,can,Di,Dk,trop,r,inert=.45,jit=.18,iters=140,maxn=6000):
    """A 空位；can(节点编号)→能不能从这里分叉；Di 看得见多远的空位；Dk 多近算占到了；trop(点)→往哪偏"""
    A=np.asarray(A,float); P=s.P; par=s.par; st=s.step; ok=[bool(can(i)) for i in range(len(P))]; kids={}
    for i,q in enumerate(par): kids.setdefault(q,[]).append(i)
    d,_=cKDTree(np.array(P)).query(A); A=A[d>Dk]
    for it in range(iters):
      if not len(A) or len(P)>maxn: break
      ix=np.where(ok)[0]; T=cKDTree(np.array(P)[ix]); d,k=T.query(A,distance_upper_bound=Di); m=np.isfinite(d)
      if not m.any(): Di*=1.35; continue
      k=ix[k[m]]; v=nz(A[m]-np.array(P)[k]); new=[]
      for n in np.unique(k):
        w=v[k==n].sum(0); p=P[n]; g=nz(w)+trop(p)+r.normal(0,jit,3)
        if par[n]>=0: g=g+inert*nz(p-P[par[n]])
        q=p+nz(g)*st; c=kids.get(n,[])
        if any(np.linalg.norm(P[e]-q)<.55*st for e in c): continue
        new.append((n,q))
      if not new: A=A[r.random(len(A))>.15]; continue
      Q=np.array([q for _,q in new]); d,_=cKDTree(np.array(P)).query(Q); add=[]
      for (n,q),dd in zip(new,d):
        if dd<.42*st: continue
        P.append(q); par.append(n); s.main.append(False); ok.append(True); kids.setdefault(n,[]).append(len(P)-1); add.append(q)
      if not add: A=A[r.random(len(A))>.25]; continue
      d,_=cKDTree(np.array(add)).query(A); A=A[d>Dk]
    return s
  def twigs(s,r,every,L,up,cond,taper=(1.,.7)):
    """细枝两边再岔出短枝，左右轮着来，梢往上翘"""
    P=np.array(s.P); n0=len(P); kids={}
    for i,q in enumerate(s.par): kids.setdefault(q,[]).append(i)
    acc={}; sg=1
    for i in range(n0):
      q=s.par[i]
      if q<0 or not cond(i): continue
      acc[i]=acc.get(q,r.random()*every)+np.linalg.norm(P[i]-P[q])
      if acc[i]<every: continue
      acc[i]-=every*r.uniform(.8,1.2); sg=-sg; d=nz(P[i]-P[q]); b=nz(np.cross(d,[0,1,0])+1e-6); g=nz(d*r.uniform(.35,.8)+b*sg*r.uniform(.6,1.1)+np.array([0,1,0])*(up+r.normal(0,.22))); l=r.uniform(*L); m=max(1,int(round(l/s.step))); p=P[i]; k=i
      for j in range(m): g=nz(g+[0,up*.25,0]+r.normal(0,.13,3)); p=p+g*l/m; s.P.append(p); s.par.append(k); s.main.append(False); k=len(s.P)-1
    return s
  def finish(s,rt,base,ex=2.35,smooth=2):
    """rt 枝梢半径；base 树干脚下的半径。截面相加，再整体映射到想要的树干粗细"""
    P=np.array(s.P,float); par=np.array(s.par); n=len(P); ch=[[] for _ in range(n)]
    for i in range(n):
      if par[i]>=0: ch[par[i]].append(i)
    order=[];st=[i for i in range(n) if par[i]<0]
    while st: i=st.pop(); order.append(i); st+=ch[i]
    a=np.zeros(n)
    for i in reversed(order): a[i]=sum(a[c] for c in ch[i]) if ch[i] else rt**ex
    rr=a**(1/ex); g=np.log(base/rt)/np.log(rr.max()/rt); rr=rt*(rr/rt)**g
    mn=np.array(s.main)
    for _ in range(smooth):                              # 把一节一节的折角抹顺（手给的主枝和分叉点少动）
      Q=P.copy()
      for i in range(n):
        if par[i]>=0 and len(ch[i])>=1 and not mn[i]: c=max(ch[i],key=lambda e:rr[e]); Q[i]=.5*P[i]+.25*(P[par[i]]+P[c])
      P=Q
    q9=np.random.default_rng(n)                          # 细枝一节一折，不是一根直棍；越粗越直
    J=np.zeros_like(P)
    for i in range(n):
      if par[i]>=0 and rr[i]<.075:
        d=nz(P[i]-P[par[i]]); o=q9.normal(0,1,3); o=nz(o-d*(o@d)); J[i]=o*s.step*(s.zigm if mn[i] else s.zig)*ss(.075,.022,rr[i])*q9.uniform(.55,1.)*(1. if ch[i] else .5)
    P=P+J; dep=np.zeros(n)
    for i in order:
      if par[i]>=0: dep[i]=dep[par[i]]+np.linalg.norm(P[i]-P[par[i]])
    for i0 in [i for i in range(n) if par[i]<0]:           # 树干从脚下到分叉口慢慢收细，不是一截直筒
      c=[i0]
      while len(ch[c[-1]])==1: c.append(ch[c[-1]][0])
      if len(c)>2: q=dep[c]/max(dep[c[-1]],1e-6); rr[c]*=1-s.taper*q**1.3
    for i in order:                                       # 主枝离开树杈以后慢慢收细，进花里时不是一根粗桩
      if mn[i] and par[i]>=0 and base<.9: rr[i]*=1-.36*ss(1.2,3.6,dep[i])
    if .15<base<.9:                                       # 主枝在树杈上不能细得像鞭子：至少有树干的四成粗，往外三米多慢慢细下去
      fk=min([dep[i] for i in range(n) if len([c for c in ch[i] if mn[c]])>1],default=1e9)
      for i in order:
        if mn[i] and dep[i]>fk and a[i]>.03*a.max(): rr[i]=max(rr[i],.38*base*max(0.,1-(dep[i]-fk)/3.4))
    for i in order:                                       # 往上只会越来越细
      if par[i]>=0: rr[i]=min(rr[i],rr[par[i]]*.985)
    if base<.9:                                           # 分叉底下的树干跟着几根枝的总粗细走，每往下一米最多粗 0.11：不会一截粗桩顶着几根细枝
      for i in order[::-1]:
        c=[j for j in range(n) if par[j]==i and mn[j]]
        if mn[i] and c: rr[i]=min(rr[i],max(sum(rr[j]**2.2 for j in c)**(1/2.2),max(rr[j] for j in c))+.11*max(abs(dep[c[0]]-dep[i]),.02))
    tip=np.zeros(n)
    for i in reversed(order): tip[i]=max([tip[c]+np.linalg.norm(P[c]-P[i]) for c in ch[i]],default=0.)
    s.P,s.par,s.r,s.ch,s.order,s.dep,s.tip,s.main=P,par,rr,ch,order,dep,tip,mn; s.U=np.zeros((n,3))        # U：绕枝一圈从哪边算起，顺着枝条一路传下去，树皮不会拧断
    for i in order:
      t=nz(P[i]-P[par[i]]) if par[i]>=0 else np.array([0,1.,0]); u=s.U[par[i]] if par[i]>=0 else np.array([1.,0,0]); u=u-t*(u@t); s.U[i]=nz(u) if np.linalg.norm(u)>.15 else nz(np.cross(t,[.31,.12,1.]))
    return s
  def chains(s,rmin=0.):
    """把骨架拆成一条条枝：每条从分叉点出发，一直沿最粗的孩子走到梢"""
    out=[];st=[(i,-1) for i in range(len(s.P)) if s.par[i]<0]
    while st:
      i,p=st.pop(); c=[p] if p>=0 else []; c.append(i)
      while s.ch[i]:
        k=sorted((e for e in s.ch[i]),key=lambda e:-s.r[e]); st+=[(e,i) for e in k[1:] if s.r[e]>=rmin]
        if s.r[k[0]]<rmin: break
        i=k[0]; c.append(i)
      if len(c)>1: out.append((c,p>=0))
    return out
# ---------------------------------------------------------------- 粗的部分：距离场
base_big=lambda rb:rb>1
def sdf_wood(S,rmin,h,k=.10,extra=None,groove=0.,seed=0,pad=.35,cut=-.42,rb=0.,fz=1.15):
  """r > rmin 的枝揉成一整块。返回 顶点、面、法线、遮蔽、沿枝长度、枝的走向"""
  from skimage import measure
  P,par,r=S.P,S.par,S.r; ids=[i for i in range(len(P)) if par[i]>=0 and r[i]>=rmin*.82 and r[par[i]]>=rmin*.82]; seg=[(par[i],i) for i in ids]; pts=P[np.unique(np.array(seg))]; X_=np.array([q for e in extra or [] for q in e[:2]]+[pts[0]],float); lo=np.minimum(pts.min(0)-pad-.25,X_.min(0)-.7 if len(X_)>30 and base_big(rb) else 1e9); hi=np.maximum(pts.max(0)+pad+.25,X_.max(0)+.7 if len(X_)>30 and base_big(rb) else -1e9)     # 回声大树：范围一定要包住树根
  ax=[np.arange(lo[j],hi[j]+h,h,dtype=np.float32) for j in range(3)]; F=np.full([len(a) for a in ax],9.,np.float32)
  def cap(a,b,ra,rb,k):
    m=max(ra,rb)+k*1.6+h*2; i=[slice(max(0,int((min(a[j],b[j])-m-lo[j])/h)),max(0,int((max(a[j],b[j])+m-lo[j])/h)+2)) for j in range(3)]
    G=np.stack(np.meshgrid(*[ax[j][i[j]] for j in range(3)],indexing='ij'),-1); d=(b-a).astype(np.float32); t=np.clip(((G-a.astype(np.float32))@d)/(d@d+1e-9),0,1); q=np.linalg.norm(G-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t); f=F[i[0],i[1],i[2]]; e=np.clip(k-np.abs(f-q),0,None)/k; F[i[0],i[1],i[2]]=np.minimum(f,q)-e*e*k*.25
  for a,b in seg: cap(P[a],P[b],r[a],r[b],min(k,.9*max(r[a],r[b])))
  for a,b,ra,rb,kk,*_ in extra or []: cap(np.asarray(a,float),np.asarray(b,float),ra,rb,kk)
  if rb and .2<rb<1:                                        # 树杈一带抹平：几根大枝并在一起时不鼓成花瓶，也没有接缝（回声大树不用）
    c=[i for i in range(len(P)) if len(S.ch[i])>1 and S.main[i]]; fk=P[min(c,key=lambda i:S.dep[i])] if c else P[0]; g=[(a-fk[j])**2 for j,a in enumerate(ax)]; ds=np.sqrt(g[0][:,None,None]+g[1][None,:,None]+g[2][None,None,:]); w=ss(fz,fz*.4,ds); Fc=np.clip(F,-.30,.30); F=np.where(ds<fz,Fc*(1-w)+gaussian_filter(Fc,.062/h)*w,F).astype(np.float32)
  if groove:                                             # 顺着枝条走的浅沟：离枝心的方位角调制，粗的地方深
    T=cKDTree(P[[b for _,b in seg]]); near=np.abs(F)<.12; ix=np.stack(np.where(near),1); X=np.stack([ax[j][ix[:,j]] for j in range(3)],1); _,q=T.query(X); b=np.array([e[1] for e in seg])[q]; a=par[b]; d=nz(P[b]-P[a]); u=nz(np.cross(d,[.3,.1,1.])); w=np.cross(d,u); v=X-P[a]; an=np.arctan2((v*w).sum(1),(v*u).sum(1)); l=S.dep[a]+(v*d).sum(1); amp=groove*np.clip((r[b]-.05)/.22,0,1); F[ix[:,0],ix[:,1],ix[:,2]]+=(amp*(np.sin(an*7+l*1.7+1.6*np.sin(l*1.3+seed))+.55*np.sin(an*13-l*2.3+seed))).astype(np.float32)
  v,f,_,_=measure.marching_cubes(F,0.,spacing=(h,h,h)); v=v+lo; f=f[:,::-1]; return v.astype(np.float64),f,F,ax
def wood_mesh(S,rmin,h,tris,**kw):
  import fast_simplification as fs
  v,f,F,ax=sdf_wood(S,rmin,h,**kw); cut=kw.get('cut',-.42)
  # 只留最大的一块
  from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
  e=np.vstack([f[:,[0,1]],f[:,[1,2]]]); _,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(v),len(v))),directed=False); z=np.bincount(l).argmax(); f=f[l[f[:,0]]==z]
  out=[]; vf=v[np.unique(f)]; pr=vf[np.random.default_rng(1).integers(len(vf),size=700)]
  def cut_(tc):
    """减面；减完每根枝都得还在（原来表面上的点，离新表面不远），不够就多留些"""
    for _ in range(12):
      if len(f)<=tc: return v.astype(np.float32),f
      q,g=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=int(max(tc,60)),agg=5); a=q[g]; s=np.concatenate([a.mean(1),*[a[:,i]*(1-t)+a[:,(i+1)%3]*t for i in range(3) for t in(0,.25,.5,.75)]]); d=cKDTree(s).query(pr)[0]
      if np.quantile(d,.985)<h*4.5: return q,g
      tc*=1.22
    return q,g
  for tc in tris:
    q,g=cut_(tc); q=np.asarray(q,float); g=np.asarray(g); g=g[(q[g][:,:,1].max(1)>cut+.02)]; u=np.unique(g); mp=-np.ones(len(q),int); mp[u]=np.arange(len(u)); q=q[u]; g=mp[g]
    from scipy.interpolate import RegularGridInterpolator as RGI
    I=RGI(ax,F,bounds_error=False,fill_value=1.); d=h*.9; n=nz(np.stack([I(q+[d,0,0])-I(q-[d,0,0]),I(q+[0,d,0])-I(q-[0,d,0]),I(q+[0,0,d])-I(q-[0,0,d])],1)); fn=np.cross(q[g[:,1]]-q[g[:,0]],q[g[:,2]]-q[g[:,0]])
    if np.mean(np.sum(fn*n[g[:,0]],1))<0: g=g[:,::-1]
    ao=np.zeros(len(q)); [ao.__iadd__(np.clip(I(q+n*s)/s,0,1)*w) for s,w in((.06,.3),(.16,.35),(.38,.35))]; ao=np.clip(.25+.85*ao,0,1)*np.clip(.62+q[:,1]*.55,.5,1)
    # 每一点归哪一段枝：绕枝的角度、沿枝的长度，树皮照着贴；标了 'r' 的树根自己算一段
    ids=np.array([i for i in range(len(S.P)) if S.par[i]>=0 and S.r[i]>=rmin*.6]); A=S.P[S.par[ids]]; B=S.P[ids]; Rd=S.r[ids]; Ar=S.dep[S.par[ids]]; Uu=S.U[ids]; ro=[e for e in kw.get('extra') or [] if len(e)>5]
    def coat(A,B,Rd,Ar,Uu):
      mid=(A+B)/2; _,k=cKDTree(mid).query(q,k=min(5,len(mid))); dd=nz(B[k]-A[k]); ln=np.linalg.norm(B[k]-A[k],axis=2); vk=q[:,None]-A[k]; t=(vk*dd).sum(2); o=vk-t[...,None]*dd; ds=np.maximum(np.linalg.norm(vk-np.clip(t,0,ln)[...,None]*dd,axis=2)-Rd[k]*.9,0); w=1/(.03+ds)**3; w/=w.sum(1,keepdims=True)
      u=Uu[k]; u=nz(u-dd*(u*dd).sum(2,keepdims=True)); c_=np.stack([(o*u).sum(2),(o*np.cross(dd,u)).sum(2)],2); return nz((dd*w[...,None]).sum(1)),((Ar[k]+t)*w).sum(1),(Rd[k]*w).sum(1),nz((nz(c_)*w[...,None]).sum(1))
    axd,arc,rad,th=coat(A,B,Rd,Ar,Uu)
    if ro:                                               # 树干脚下往外撇的地方，长度顺着坡面量；再往外是一条条根，各贴各的
      rb=kw.get('rb',.45); rho=np.hypot(q[:,0],q[:,2]); low=ss(rb*2.2,rb*.8,q[:,1]); arc=arc-np.maximum(rho-rb*.72,0)*.8*low; a_=np.array([e[0] for e in ro]); b_=np.array([e[1] for e in ro]); l=0.; ar=[]
      for j in range(len(ro)): l=l+np.linalg.norm(b_[j-1]-a_[j-1]) if j and np.allclose(a_[j],b_[j-1]) else j*.37; ar.append(l)
      R2=coat(a_,b_,np.array([(e[2]+e[3])/2 for e in ro]),np.array(ar),nz(np.cross(nz(b_-a_),[.02,1.,.01]))); m=(rho>rb*1.45)&(q[:,1]<rb*1.6)
      for x_,y_ in zip((axd,arc,rad,th),R2): x_[m]=y_[m]
    out.append(dict(p=q,n=n,i=g,ao=ao,ax=axd,arc=arc,rad=rad,th=th))
  return out
# ---------------------------------------------------------------- 细的部分：管子
def slim(q,tol):
  """几乎在一条直线上的节去掉，省面"""
  k=np.zeros(len(q),bool); k[[0,-1]]=True; st=[(0,len(q)-1)]
  while st:
    a,b=st.pop()
    if b-a<2: continue
    d=q[b]-q[a]; l=np.linalg.norm(d)+1e-9; v=q[a+1:b]-q[a]; e=np.linalg.norm(v-np.outer(v@d/l/l,d),axis=1); m=int(np.argmax(e))
    if e[m]>tol: k[a+1+m]=True; st+=[(a,a+1+m),(a+1+m,b)]
  return np.where(k)[0]
def tubes(S,rmax,rmin,sides,flex,keep=1,minlen=0.,tol=.0):
  """从 rmax 以下开始做管子，起头伸进粗的那一段里；sides(r)→几边；keep=隔几节取一点"""
  V=[];N=[];I=[];AO=[];AX=[];ARC=[];FX=[];RD=[];TH=[]; off=0
  for c,br in S.chains(rmin):
    q=S.P[c]; r=S.r[c].copy()
    if br: r[0]=min(r[0],r[1]*1.35)
    j=np.where(r<rmax)[0]
    if not len(j): continue
    j=max(0,j[0]-1); q,r,cc=q[j:],r[j:],np.array(c)[j:]
    if len(q)<2: continue
    if keep>1 and len(q)>3: k=np.unique(np.r_[0,np.arange(1,len(q)-1,keep),len(q)-1]); q,r,cc=q[k],r[k],cc[k]
    L=np.sum(np.linalg.norm(np.diff(q,axis=0),axis=1))
    if L<minlen: continue
    if tol: k=slim(q,tol); q,r,cc=q[k],r[k],cc[k]
    n=sides(r[min(1,len(r)-1)]); t=nz(np.gradient(q,axis=0)); u=nz(np.cross(t[0],[.31,.12,1.])); a=np.arange(n)*2*np.pi/n; r=r.copy(); r[-1]*=.55; m=len(q); dp=S.dep[cc]
    for i in range(m): u=nz(u-t[i]*(u@t[i])); w=np.cross(t[i],u); d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*w; g=S.U[cc[i]]-t[i]*(S.U[cc[i]]@t[i]); g=nz(g); TH.append(np.stack([d@g,d@np.cross(t[i],g)],1)); V.append(q[i]+d*r[i]); N.append(d); AX.append(np.tile(t[i],(n,1))); ARC.append(np.full(n,dp[i])); FX.append(np.full(n,flex(cc[i]))); RD.append(np.full(n,r[i])); AO.append(np.full(n,.9))
    for i in range(m-1):
      for e in range(n): x=off+i*n+e; y=off+i*n+(e+1)%n; I+=[[x,x+n,y],[y,x+n,y+n]]
    off+=m*n
  if not V: return None
  return dict(p=np.vstack(V),n=np.vstack(N),i=np.array(I),ao=np.concatenate(AO),ax=np.vstack(AX),arc=np.concatenate(ARC),rad=np.concatenate(RD),fx=np.concatenate(FX),th=np.vstack(TH))
# ---------------------------------------------------------------- 花
class Dens:
  """花有多密：用来算明暗（头顶挡了多少）和朝向（往哪边是外面）"""
  def __init__(s,C,sz,h=.16,sig=.32):
    s.h=h; s.lo=C.min(0)-1.6; n=np.ceil((C.max(0)+1.6-s.lo)/h).astype(int)+1; D=np.zeros(n); i=np.floor((C-s.lo)/h).astype(int); np.add.at(D,(i[:,0],i[:,1],i[:,2]),sz**2*.62/h**3); s.D=gaussian_filter(D,1.1); s.B=gaussian_filter(D,sig/h); g=np.gradient(s.B,h); s.G=np.stack(g,-1)
  def at(s,A,p): i=np.clip(np.round((p-s.lo)/s.h).astype(int),0,np.array(A.shape[:3])-1); return A[i[:,0],i[:,1],i[:,2]]
  def sky(s,p,reach=3.,k=.55):
    """往上半球看，平均能透过多少光"""
    out=np.zeros(len(p)); W=0
    for el,na,w in((.25,6,.6),(.75,6,1.),(1.2,4,1.2),(1.57,1,1.3)):
      for a in range(na):
        t=a*6.2832/na+el*3; d=np.array([np.cos(t)*np.cos(el),np.sin(el),np.sin(t)*np.cos(el)]); acc=np.zeros(len(p))
        for l in np.arange(.22,reach,.22): acc+=s.at(s.D,p+d*l)*.22
        out+=np.exp(-k*acc)*w; W+=w
    return out/W
  def normal(s,p,c): g=-s.at(s.G,p); g=nz(g); return nz(g*1.0+nz(p-c)*.28+[0,.10,0])
