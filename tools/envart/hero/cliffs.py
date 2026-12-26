#!/usr/bin/env python3
"""沿着崖边自动排岩壁。给它地形高度和一条崖边线，它一块接一块摆 wall*，跟着拐弯转向、按崖高放大缩小，相邻的不重样；接缝脚下堆碎石。
哪一章要换岩壁都可以用：高度函数换成那一章的，崖边线用 rims() 找。"""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from skimage.measure import find_contours
class Rim:
  """一段崖边：等间距的点 p，朝外（朝谷里）的方向 n，走过的长度 s"""
  def __init__(r,q,hy,smooth=4.,step=.25,shut=False):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s=np.arange(0,d[-1],step); p=np.stack([np.interp(s,d,q[:,k]) for k in(0,1)],1); m='wrap' if shut else 'nearest'; r.raw=p; p=gaussian_filter1d(p,smooth/step,axis=0,mode=m); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; n=np.c_[-t[:,1],t[:,0]]; k=np.sign(np.median(hy(*(p-3*n).T)-hy(*(p+3*n).T))); r.p=p;r.n=n*k;r.s=s;r.hy=hy;r.L=s[-1]
  def at(r,s): s=np.clip(s,0,r.L); f=lambda a:np.array([np.interp(s,r.s,a[:,k]) for k in(0,1)]); n=f(r.n); return f(r.p),n/np.linalg.norm(n)
  def near(r,x,z):
    """这一点离崖边多远：正的在外面（谷里），负的在崖顶；还有是沿线哪里"""
    from scipy.spatial import cKDTree
    if not hasattr(r,'t'): r.t=cKDTree(r.p)
    d,i=r.t.query(np.stack([x,z],-1)); v=np.stack([x,z],-1)-r.p[i]; return (v*r.n[i]).sum(-1),i,d
def rims(H,xs,zs,hy,lv=.6,least=60):
  """高度图上找崖边线：这一圈里头要真的陡下去"""
  O=[]
  for q in find_contours(H,lv):
    p=np.c_[q[:,1]*(xs[1]-xs[0])+xs[0],q[:,0]*(zs[1]-zs[0])+zs[0]]
    if len(p)>least: O.append((p,np.linalg.norm(p[0]-p[-1])<1.))
  return O
def lay(rim,s0,s1,kinds,base,seed=0,mid=None,drop=.15,low=(),skip=(),H0=12.15,W=9.5,fit=(.90,1.22),gap=.06,tal=None):
  """把 s0 到 s1 这一截排满。mid：正中先放一块（桥头正下方）；kinds 可用的岩壁；base 崖脚高度；low [(沿线从,到,再低多少)]：桥头这种地方顶上要低一截；skip [(从,到)]：留空的地方（瀑布）。
  每一小截按长度等分，宁可多排一块（岩壁最窄处 10.2 米，按 9.5 米排，相邻的搭接半米多），两头正好顶到边上。tal：碎石堆放多高（脚在水里的，放到水面）"""
  r=np.random.default_rng(seed); O=[]
  def high(s):
    p,n=rim.at(s); O_=np.array([.8,1.2,1.6]); G=float(np.clip(min(np.median(rim.hy(a[0]-b[0]*O_,a[1]-b[1]*O_)) for a,b in map(rim.at,(s-3.6,s,s+3.6))),1.2,3.6))   # 按这块宽度里最低的地面算，顶上不会高出脚下的地
    y=G-drop-sum(v for a,b,v in low if a<s<b); return p,n,y,float(np.clip((y-base)/H0,*fit))
  cut=sorted([(s0,s0),(s1,s1),*[(max(a,s0),min(b,s1)) for a,b in skip]]+([(mid-W*.49*high(mid)[3],mid+W*.49*high(mid)[3])] if mid is not None else [])); C=[mid] if mid is not None else []
  for (_,a),(b,_) in zip(cut[:-1],cut[1:]):
    if b-a<W*.35: continue
    g=np.linspace(a,b,max(3,int((b-a)/.8))); q=np.array([1/(W*high(u)[3]) for u in g]); q=np.r_[0,np.cumsum((q[1:]+q[:-1])/2*np.diff(g))]; n=max(1,int(np.ceil(q[-1]-.06))); C+=np.interp((np.arange(n)+.5)/n*q[-1],q,g).tolist()   # 每块占多宽，按它自己的大小算
  C=sorted(C)
  for s in C:
    p,n,y,k=high(s); past=[o[0] for o in O]; nb=max(1,len({q[:5] for q in kinds})-2); c=[q for q in kinds if q[:5] not in [w[:5] for w in past[-nb:]] and q not in past[-2*nb:]] or [q for q in kinds if q[:5] not in [w[:5] for w in past[-2:]]] or kinds;   # 同一种隔开至少三块（五种的时候）；镜像也算同一种
    o=(-1)**len(O)*r.uniform(.22,.62)-.10; O.append((c[int(r.integers(len(c)))],p[0]+n[0]*o,y,p[1]+n[1]*o,float(np.arctan2(n[0],n[1])+r.normal(0,.07)),k,s))
  T=[]
  for a,b in zip(O[:-1],O[1:]):   # 接缝脚下堆碎石；偶尔空一处
    if b[-1]-a[-1]>W*1.6 or r.random()<gap: continue
    p,n=rim.at((a[-1]+b[-1])/2+r.uniform(-2.4,2.4)); o=r.uniform(3.5,4.7)*(a[5]+b[5])/2; T.append((['talusA','talusAx'][int(r.integers(2))],p[0]+n[0]*o,(base if tal is None else tal)+r.uniform(-.34,-.12),p[1]+n[1]*o,float(np.arctan2(n[0],n[1])+r.normal(0,.22)),r.choice([r.uniform(.50,.75),r.uniform(.8,1.05),r.uniform(1.15,1.42)],p=[.35,.40,.25]),0.))   # 大小拉开，不排成一串
  return O,T
def holes(rim,T,s0,s1,y0,y1,skip=(),back=.30,step=.25):
  """查漏：正对着崖壁一条条射线看过去，哪里能看穿到旧崖面。T：岩壁的三角面（世界坐标）→ [(沿线, 横坐标, 高度)]"""
  lo,hi=T.min(1),T.max(1); O=[]; Y=np.arange(y0,y1,.35)
  for s in np.arange(s0+.6,s1-.6,step):
    if any(a<s<b for a,b in skip): continue
    p,n=rim.at(s); a=p+n*8.; b=p+n*back; m=(lo[:,0]<=max(a[0],b[0]))&(hi[:,0]>=min(a[0],b[0]))&(lo[:,2]<=max(a[1],b[1]))&(hi[:,2]>=min(a[1],b[1])); t=T[m]
    u=(t[:,:,0]-p[0])*-n[1]+(t[:,:,2]-p[1])*n[0]; w=(t[:,:,0]-p[0])*n[0]+(t[:,:,2]-p[1])*n[1]; v=t[:,:,1]   # 竖着切一刀：u=0 的平面上看 (w,v)
    ok=(u.min(1)<=0)&(u.max(1)>=0); u,w,v=u[ok],w[ok],v[ok]; g=np.zeros(len(Y),bool)
    for k in range(len(u)):
      q=[]
      for i,j in((0,1),(1,2),(2,0)):
        if (u[k,i]<0)!=(u[k,j]<0): c=u[k,i]/(u[k,i]-u[k,j]); q.append((v[k,i]+(v[k,j]-v[k,i])*c,w[k,i]+(w[k,j]-w[k,i])*c))
      if len(q)==2 and min(q[0][1],q[1][1])>back-.05: g|=(Y>=min(q[0][0],q[1][0])-.02)&(Y<=max(q[0][0],q[1][0])+.02)
    O+=[(round(float(s),2),round(float(p[0]),1),round(float(y),1)) for y in Y[~g]]
  return O
