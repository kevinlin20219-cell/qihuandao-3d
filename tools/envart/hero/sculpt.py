#!/usr/bin/env python3
"""通用精修 · 雕石头的工具箱（距离场雕刻）。
一块石头 = 几个手摆的大块（每块是一组切面）→ 棱线倒角和磕碰 → 主裂缝 → 草皮和青苔按厚度长上去 → 网格、减面、展开贴图 → 把颜色和法线画进图集。
每一刀的位置都写在 rocks_def.py 里，要改哪一刀就改哪一行；这里只有工具。坐标：米，y 朝上。"""
import numpy as np, math
from numba import njit, prange
J=dict(fastmath=True,cache=True)
@njit(**J)
def _h(i,j,k):
  n=(i*374761393+j*668265263+k*1274126177)&0xffffffff; n=((n^(n>>13))*1103515245)&0xffffffff; return ((n^(n>>16))&0xffff)/32767.5-1.
@njit(**J)
def noise(x,y,z):
  """平滑噪声 -1..1"""
  i,j,k=math.floor(x),math.floor(y),math.floor(z); u,v,w=x-i,y-j,z-k; i,j,k=int(i),int(j),int(k); u=u*u*u*(u*(u*6-15)+10); v=v*v*v*(v*(v*6-15)+10); w=w*w*w*(w*(w*6-15)+10)
  a=_h(i,j,k)*(1-u)+_h(i+1,j,k)*u; b=_h(i,j+1,k)*(1-u)+_h(i+1,j+1,k)*u; c=_h(i,j,k+1)*(1-u)+_h(i+1,j,k+1)*u; d=_h(i,j+1,k+1)*(1-u)+_h(i+1,j+1,k+1)*u
  return (a*(1-v)+b*v)*(1-w)+(c*(1-v)+d*v)*w
@njit(**J)
def fbm(x,y,z,o):
  s=0.;a=.5
  for _ in range(o): s+=a*noise(x,y,z); x=x*2.03+17.1; y=y*2.03-5.3; z=z*2.03+9.7; a*=.5
  return s
@njit(**J)
def flake(x,y,z):
  """凿痕：一片片浅浅的贝壳状断口，断口之间是清楚的棱。返回 0（棱上）–1（断口中心）"""
  i,j,k=int(math.floor(x)),int(math.floor(y)),int(math.floor(z)); m=9.
  for a in(-1,0,1):
    for b in(-1,0,1):
      for c in(-1,0,1):
        u,v,w=i+a,j+b,k+c; e,f,g=x-(u+.5+.42*_h(u,v,w)),y-(v+.5+.42*_h(u+31,v,w+7)),z-(w+.5+.42*_h(u,v+57,w-13)); q=.80*(e*e+f*f+g*g)+.42*(e*_h(u+3,v+71,w)+f*_h(u-19,v,w+5)+g*_h(u,v-37,w+11))+.16*_h(u-5,v+3,w+91)+.16
        if q<m: m=q
  return min(1.2,max(-.3,1-m*1.7))
@njit(**J)
def zig(t,sd):
  """折线：裂缝一段一段拐，不是蚯蚓一样弯"""
  i=math.floor(t); u=t-i; i=int(i); a=_h(i,sd,3)+.0; b=_h(i+1,sd,3); return a*(1-u)+b*u
# ---- 大块 ----
nz=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def rot(yaw,pitch=0.,roll=0.):
  a,b,c=yaw,pitch,roll; Y=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); X=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]); Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]); return Y@X@Z
SPH=(lambda i:np.stack([np.cos(2.39996*i)*np.sqrt(1-(1-2*(i+.5)/96)**2),1-2*(i+.5)/96,np.sin(2.39996*i)*np.sqrt(1-(1-2*(i+.5)/96)**2)],1))(np.arange(96))
class Rock:
  """一块石头 = 很多个凸块。block 摆一个大块，再按岩层劈成大小不一的几层几片，每片进出不一样；bites 在棱角上砸缺口；cracks 裂缝"""
  def __init__(s,seed): s.pl=[];s.off=[0];s.box=[];s.tone=[];s.wear=[];s.neg=[];s.r=np.random.default_rng(seed);s.C=[];s.seed=seed;s.fl=(.0,1.,.6);s.B=[];s.clump=0.;s.gap=0.;s.core=[];s.cut=[]   # gap：同一大块劈开的几片之间留多宽的缝（只有 rock_bl.py 用，留了缝就在里面垫一块芯子）
  def piece(s,G,tone,wear,neg=False,core=False):
    """G：[(法线, 面上一点, 是不是大面)…]（世界坐标）。空的、被切没了的不要"""
    from scipy.optimize import linprog; from scipy.spatial import HalfspaceIntersection
    n=np.array([g[0] for g in G]); h=np.array([g[0]@g[1] for g in G]); q=linprog([0,0,0,-1],A_ub=np.c_[n,np.ones(len(n))],b_ub=h,bounds=[(None,None)]*3+[(0,None)],method='highs')
    if q.status or q.x[3]<.02: return s
    v=HalfspaceIntersection(np.c_[n,-h],q.x[:3]).intersections; v=v[np.isfinite(v).all(1)]
    for (m,_,f),e in zip(G,h): s.pl.append([*m,e,f])
    s.off.append(len(s.pl)); s.box.append([*v.min(0),*v.max(0)]); s.tone.append(tone); s.wear.append(wear); s.neg.append(neg); s.core.append(core); return s
  def block(s,c,h,yaw=0.,pitch=0.,roll=0.,lean=(0.,0.,0.,0.),top=(0.,0.),cuts=(),facet=2,tilt=.10,wear=.05,tone=0.,under=None,split=1,amp=.12,dip=(0.,0.),flat=.62,side=1.,clump=None):
    """c 中心，h 半尺寸(x,y,z)。lean：前(+z)、后、右(+x)、左 四个侧面往里收的角度；top：顶面往 x、z 倾斜；cuts：[(点, 法线)…] 相对中心的手工刀（砍角）。
    split：劈成几片；amp：片和片之间进出差多少（米）；dip：岩层往 x、z 倾斜多少；flat：横着劈的机会（越大越像一层层，越小越像一根根）；side：侧面进出的比例"""
    r=s.r; clump=s.clump if clump is None else clump; R=rot(yaw,pitch,roll); L=np.tan(np.array(lean)); c=np.asarray(c,float); h=np.asarray(h,float); un=h[1] if under is None else under; F=[]
    for n,d,k in(((0,L[0],1),(0,0,h[2]),1.),((0,L[1],-1),(0,0,-h[2]),side),((1,L[2],0),(h[0],0,0),side),((-1,L[3],0),(-h[0],0,0),side),((top[0],1,top[1]),(0,h[1],0),.8),((0,-1,0),(0,-un,0),0.)): F.append((nz(n),np.asarray(d,float),k))
    return s._cells(F,np.array([-h[0],-un,-h[2]])*1.25,h*1.25,R,c,h,cuts,split,amp,dip,flat,facet,tilt,tone,wear,clump)
  def hull(s,PL,split=1,amp=.12,dip=(0.,0.),flat=.6,facet=1,tilt=.09,wear=.03,tone=0.,cuts=(),clump=None,side=1.,low=-.8):
    """外壳照着给定的大切面来：PL [(法线 x,y,z, 离原点多远)…]。换旧石头用：切面从旧石头上量出来，碰撞就还对得上。别的参数和 block 一样，cuts 用绝对坐标"""
    PL=[(nz(np.array(q[:3],float)),float(q[3])) for q in PL]; hi=np.array([max(q[1]*max(q[0][k],0)/max(abs(q[0][k]),.3)**1. for q in PL) for k in range(3)])+.15; hi=np.maximum(hi,.4)*1.15
    F=[(n,n*d,.8 if n[1]>.8 else side) for n,d in PL]+[(np.array([0.,-1.,0.]),np.array([0.,low,0.]),0.)]
    return s._cells(F,np.array([-hi[0],low,-hi[2]]),hi,np.eye(3),np.zeros(3),hi,cuts,split,amp,dip,flat,facet,tilt,tone,wear,s.clump if clump is None else clump)
  def _cells(s,F,lo_,hi_,R,c,h,cuts,split,amp,dip,flat,facet,tilt,tone,wear,clump):
    r=s.r
    cells=[(np.asarray(lo_,float),np.asarray(hi_,float),[])]
    while len(cells)<split:
      vol=[np.prod(b-a)*r.uniform(.45,1.) for a,b,_ in cells]; j_=int(np.argmax(vol))
      if clump and len(cells)>1 and r.random()<clump:   # 多半去劈已经小的那块：大面留整，碎块聚成一堆
        cd=[i for i,(a,b,_) in enumerate(cells) if np.sort(b-a)[-2]>1.15]; j_=min(cd,key=lambda i:np.prod(cells[i][1]-cells[i][0])) if cd else j_
      a,b,S=cells.pop(j_); e=b-a; ax=1 if r.random()<flat*min(1.6,e[1]/max(e[0],e[2])) else (0 if e[0]*r.uniform(.7,1.3)>e[2] else 2); t=r.uniform(.24,.76); m=np.zeros(3); m[ax]=1.
      if ax==1: m=m+np.array([dip[0]+r.normal(0,.05),0,dip[1]+r.normal(0,.04)])
      else: m=m+np.array([0,r.normal(0,.07),0])+r.normal(0,.05,3)*(1-m)
      q=(a+b)/2; q[ax]=a[ax]+e[ax]*t; b1=b.copy(); b1[ax]=q[ax]; a2=a.copy(); a2[ax]=q[ax]; m=nz(m); cells+=[(a,b1,S+[(m,q)]),(a2,b,S+[(-m,q)])]
    big=int(np.argmax([np.prod(b-a) for a,b,_ in cells]))
    for i,(a,b,S) in enumerate(cells):
      mid,ext=(a+b)/2,(b-a)/2*.8; G=[]; foot=s.gap and (c+R@np.array([mid[0],b[1],mid[2]]))[1]<.95   # 贴地的那一片不往里缩，不然上面那块像架空的
      tt=tilt*(1. if i==big else 1.25)
      for n,q,k in F:
        u=0. if i==big or split==1 or foot else amp*k*r.uniform(0.,1.)**1.3; u=min(u,.24*np.sort(b-a)[1]) if clump else u; q=q-n*u; G.append((n,q,1)); x=mid-n*((mid-q)@n); t1=nz(np.cross(n,[.3,.9,.2] if abs(n[1])<.8 else [1,0,.1])); t2=np.cross(n,t1)
        for j in range(facet if n[1]>-.5 else 0):
          w=r.uniform(0,6.283); d=np.cos(w)*t1+np.sin(w)*t2; G.append((nz(n+d*tt*r.uniform(.5,1.4)),x+d*(np.abs(d)@ext)*r.uniform(.15,.55),0))
      for p,n in cuts: G.append((nz(n),np.asarray(p,float),1)); d=nz(np.cross(nz(n),r.normal(0,1,3))); G.append((nz(nz(n)+d*tt),np.asarray(p,float)+d*.18*h.mean(),0))
      for m,q in S: G.append((m if not s.gap else nz(m+r.normal(0,.045,3)),q+m*(.02 if not s.gap or (c+R@q)[1]<.55 else -s.gap*r.uniform(.3,.7)*(.30 if abs(m[1])>.8 else 1.)),1))   # 横缝窄：上面那块是压在下面这块上的
      s.piece([(R@n,c+R@q,f) for n,q,f in G],tone+(0. if i==big else r.uniform(-.055,.055)),wear)
    if s.gap and split>1: s.piece([(R@n,c+R@(q-n*(.13+amp*.5)*(1. if n[1]>-.5 else 0.)),1) for n,q,_ in F]+[(R@nz(n),c+R@(np.asarray(p,float)-nz(n)*.22),1) for p,n in cuts],tone-.05,wear,core=True)
    return s
  def bites(s,n,size,seed=0,keep=lambda p:np.ones(len(p),bool),gap=1.6):
    """在凸出来的棱角上砸 n 个缺口，大小 size=(小,大)；位置按种子定，不满意就换种子"""
    s.B.append((n,size,seed,keep,gap)); return s
  def crack(s,p,n,up=(0,1,0),w=.05,depth=.5,length=2.,wob=.12):
    """裂缝：过 p 点、法线 n 的一道面；沿 up 方向两头 length 米以外收没"""
    s.C.append([*np.asarray(p,float),*nz(n),*nz(up),w,depth,length,wob]); return s
  def _run(s,lo,hi,vox,warp):
    N=np.ceil((np.asarray(hi)-lo)/vox).astype(int)+1; P=np.array(s.pl,np.float32); d,t=_field(np.asarray(lo,np.float32),vox,*N,P[:,:4],P[:,4].astype(np.int64),np.array(s.off),np.array(s.box,np.float32),np.array(s.neg),np.array(s.tone,np.float32),np.array(s.wear,np.float32),np.array(s.C,np.float32).reshape(-1,13),np.array(warp,np.float32),float(s.seed)*3.7,np.array(s.fl,np.float32)); return Grid(d,lo,vox,t)
  def field(s,lo,hi,vox,warp=(.10,.55,.025,2.1)):
    if s.B:   # 先粗雕一遍找棱角，再把缺口当成「反的石头」挖掉
      g=s._run(lo,hi,vox*2.2,warp); p,_=g.mesh()
      for n,(a,b),seed,keep,gap in s.B:
        r=np.random.default_rng(seed*77+s.seed); e=(a+b)*.30; B=g.blur(e*.6); q=p[keep(p)]; k=sample(B,g.lo,g.v,q)/(e*.6); w=np.clip(k-.17,0,.25); c=r.choice(len(q),min(int((w>0).sum()),6000),p=w/w.sum(),replace=False); got=[]; N=lambda x:grad(B,g.lo,g.v,np.atleast_2d(x).astype(np.float32),g.v*2)
        for i in c:
          if len(got)>=n: break
          z=r.uniform(a,b) if r.random()<.45 else r.uniform(a,(a+b)/2)
          if any(np.linalg.norm(q[i]-u)<gap*(z+v)*.5 for u,v in got): continue
          m=N(q[i])[0].astype(float); t1=nz(np.cross(m,[.3,.9,.2] if abs(m[1])<.8 else [1,0,.1])); t2=np.cross(m,t1); A=np.arange(12)*np.pi/12; D=np.cos(A)[:,None]*t1+np.sin(A)[:,None]*t2; ch=np.linalg.norm(N(q[i]+D*e)-N(q[i]-D*e),axis=1); d=D[int(ch.argmin())]
          if ch.max()-ch.min()<.45: continue   # 只砸真正的棱：顺着棱变化小、横着棱变化大
          if s.clump and (sample(g.d,g.lo,g.v,(q[i]+SPH*z*1.25).astype(np.float32))>0).mean()<.69: continue   # 周围大半要是空的：石缝两边不算棱，砸了会成一个个小黑洞
          got.append((q[i],z)); y=nz(m+r.normal(0,.22,3)); x=nz(d-y*(d@y)+y*r.normal(0,.12)); y=nz(y-x*(x@y)); R=np.c_[x,y,np.cross(x,y)]; H=z*np.array([r.uniform(.6,1.7),.60,1.25 if s.clump else 2.]); o=q[i]+m*z*(.60-r.uniform(.22,.42))
          s.piece([(R@nz(np.array(v,float)+np.array([0,-t,0])+r.normal(0,.12,3)),o+R@(np.array(v,float)*H),1) for v,t in(((1,0,0),.85),((-1,0,0),.85),((0,1,0),0.),((0,-1,0),0.),((0,0,1),0.),((0,0,-1),0.))],0.,a*.10,True)   # 两头往外敞开，像磕掉的，不像凿的方孔
    return s._run(lo,hi,vox,warp)
@njit(parallel=True,**J)
def _field(lo,vox,nx,ny,nz_,P,G,off,box,neg,tone,wear,C,wp,sd,fl):
  D=np.empty((nx,ny,nz_),np.float32); T=np.empty((nx,ny,nz_),np.float32); B=len(off)-1
  for i in prange(nx):
    for j in range(ny):
      for k in range(nz_):
        x0,y0,z0=lo[0]+i*vox,lo[1]+j*vox,lo[2]+k*vox
        x=x0+wp[0]*noise(x0*wp[1]+sd,y0*wp[1],z0*wp[1])+wp[2]*noise(x0*wp[3],y0*wp[3]+sd,z0*wp[3]); y=y0+wp[0]*.7*noise(x0*wp[1],y0*wp[1]+sd+40,z0*wp[1])+wp[2]*noise(x0*wp[3]+70,y0*wp[3],z0*wp[3]+sd); z=z0+wp[0]*noise(x0*wp[1],y0*wp[1]+90,z0*wp[1]+sd)+wp[2]*noise(x0*wp[3],y0*wp[3]+33,z0*wp[3]+sd)
        best=1e9;bt=0.; nn=-9.;n2=0.;n3=0.; cut=-1e9;cw=0.
        for b in range(B):
          e=max(box[b,0]-x,x-box[b,3],0.); f=max(box[b,1]-y,y-box[b,4],0.); g=max(box[b,2]-z,z-box[b,5],0.); far=e*e+f*f+g*g
          if neg[b]:
            if far>.04: continue
          elif far>0 and (best<0 or far>(best+.10)**2): continue
          m1=-1e9;m2=-1e9;a1=off[b];a2=off[b]; gv=-1e9;ga=off[b]   # 每个大面（连同它的小面）先取最外，再在大面之间找最近的两个：倒角只磨大棱线
          for q in range(off[b],off[b+1]+1):
            if q==off[b+1] or G[q]==1:
              if q>off[b]:
                if gv>m1: m2=m1;a2=a1;m1=gv;a1=ga
                elif gv>m2: m2=gv;a2=ga
              if q==off[b+1]: break
              gv=-1e9;ga=q
            v=P[q,0]*x+P[q,1]*y+P[q,2]*z-P[q,3]
            if v>gv: gv=v
          if neg[b]:
            if -m1>cut: cut=-m1;cw=wear[b]
            continue
          if m1>best+.25: continue
          dt=P[a1,0]*P[a2,0]+P[a1,1]*P[a2,1]+P[a1,2]*P[a2,2]; sh=min(1.,max(0.,(1-dt)*2.2-.06)); d=m1
          if sh>0:
            if nn<-5: nn=.5+.5*noise(x0*1.3+sd,y0*1.3,z0*1.3); n2=noise(x0*4.1,y0*4.1+sd,z0*4.1); n3=noise(x0*.95-sd,y0*.95,z0*.95)
            w=wear[b]*sh*(.45+1.1*nn+.35*n2)+wear[b]*sh*2.2*max(0.,min(1.,(n3-.16)*1.5))   # 棱线倒角；隔一段磨得重一点（要长要缓：原来又短又陡，成了一个个螺丝孔）
            d=max(d,(m1+m2)/math.sqrt(2+2*dt)+w)
          if d<best: best=d;bt=tone[b]
        d=best
        if cut>-.3: d=max(d,cut,(d+cut)*.7071+cw)
        if fl[0]>0 and abs(d)<.22:
          a_=min(1.,max(0.,.5+.9*noise(x0*.75+sd*2,y0*.75,z0*.75))); d+=fl[0]*a_*flake(x/fl[1]+sd,y/fl[1]*fl[2],z/fl[1])+fl[0]*.30*(1-a_*.5)*flake(x/fl[1]*2.6,y/fl[1]*2.6*fl[2]+sd,z/fl[1]*2.6)
        if d<.3 and d>-1.6:
          for c in range(len(C)):
            q=C[c]; u,v,w_=x0-q[0],y0-q[1],z0-q[2]; La=(u*q[6]+v*q[7]+w_*q[8]); L=abs(La)/q[11]
            if L>1: continue
            g=u*q[3]+v*q[4]+w_*q[5]+q[12]*(.80*zig(La/q[11]*2.6+c*7.3,c+11)+.34*zig(La/q[11]*7.7,c+53)); w=q[9]*((1-L*L)*(.95+.55*noise(x0*1.7,y0*1.7,z0*1.7+c*3))-.22); r=1+d/q[10]   # 两头收到一定细就断掉，不拖一串点
            if r>0 and w>0: d=max(d,w*min(r,1.25)-abs(g))
        D[i,j,k]=d;T[i,j,k]=bt
  return D,T
@njit(**J)
def tri(D,lo,iv,x,y,z):
  a=(x-lo[0])*iv;b=(y-lo[1])*iv;c=(z-lo[2])*iv; nx,ny,nq=D.shape; a=min(max(a,0.),nx-1.001);b=min(max(b,0.),ny-1.001);c=min(max(c,0.),nq-1.001); i,j,k=int(a),int(b),int(c);u,v,w=a-i,b-j,c-k
  return ((D[i,j,k]*(1-u)+D[i+1,j,k]*u)*(1-v)+(D[i,j+1,k]*(1-u)+D[i+1,j+1,k]*u)*v)*(1-w)+((D[i,j,k+1]*(1-u)+D[i+1,j,k+1]*u)*(1-v)+(D[i,j+1,k+1]*(1-u)+D[i+1,j+1,k+1]*u)*v)*w
@njit(parallel=True,**J)
def sample(D,lo,vox,p):
  o=np.empty(len(p),np.float32)
  for i in prange(len(p)): o[i]=tri(D,lo,1/vox,p[i,0],p[i,1],p[i,2])
  return o
@njit(parallel=True,**J)
def grad(D,lo,vox,p,e):
  o=np.empty((len(p),3),np.float32); iv=1/vox
  for i in prange(len(p)):
    x,y,z=p[i,0],p[i,1],p[i,2]; a=tri(D,lo,iv,x+e,y,z)-tri(D,lo,iv,x-e,y,z); b=tri(D,lo,iv,x,y+e,z)-tri(D,lo,iv,x,y-e,z); c=tri(D,lo,iv,x,y,z+e)-tri(D,lo,iv,x,y,z-e); l=max(math.sqrt(a*a+b*b+c*c),1e-9); o[i,0]=a/l;o[i,1]=b/l;o[i,2]=c/l
  return o
@njit(parallel=True,**J)
def _turf(D,S,lo,vox,th,hang,upmin,sd,ylo,moss,mth,K):
  """草皮：台面往外、往下多长一层，边上一绺一绺垂下来；青苔：薄一点，长在凹处和石脚。返回 新距离场、草皮量 0–1"""
  nx,ny,nq=D.shape; O=D.copy(); M=np.zeros(D.shape,np.float32); iv=1/vox
  for i in prange(1,nx-1):
    for j in range(1,ny-1):
      for k in range(1,nq-1):
        d=D[i,j,k]
        if d>.45*K or d<-.25*K: continue
        x,y,z=lo[0]+i*vox,lo[1]+j*vox,lo[2]+k*vox; e=.10*K
        gx=tri(S,lo,iv,x+e,y,z)-tri(S,lo,iv,x-e,y,z); gy=tri(S,lo,iv,x,y+e,z)-tri(S,lo,iv,x,y-e,z); gz=tri(S,lo,iv,x,y,z+e)-tri(S,lo,iv,x,y,z-e); l=max(math.sqrt(gx*gx+gy*gy+gz*gz),1e-9); gx/=l;gy/=l;gz/=l
        f=noise(x*3.1/K+sd,z*3.1/K,y*.3); f2=noise(x*6.2/K,z*6.2/K+sd,y*.4); hg=hang*max(.12,.55+.75*f+.45*f2); lump=.5+.5*noise(x*2.1,y*2.1,z*2.1+sd)
        m=0.; t=0.
        if hang>0 and y>ylo:
          hl=max(math.sqrt(gx*gx+gz*gz),1e-6); a=min(1.,hl*1.5)*.16*K; q=tri(S,lo,iv,x-gx/hl*a,y+hg-d*.6,z-gz/hl*a); g2=tri(S,lo,iv,x-gx/hl*a,y+hg+.12*K,z-gz/hl*a)-tri(S,lo,iv,x-gx/hl*a,y+hg-.12*K,z-gz/hl*a)
          up=max(gy,g2/(.24*K)*1.02); cover=noise(x*.62/K+sd*2,y*.8/K,z*.62/K)+.4*noise(x*1.7/K,y*1.7/K,z*1.7/K+sd)
          m=min(1.,max(0.,(q-.0)/(.05*K)))*min(1.,max(0.,(up-upmin)/.14))*min(1.,max(0.,(cover+.62)/.16)); t=th*(.55+.75*lump+.22*f2)*m
        if moss>0:   # 青苔：朝上的坡、凹处、石脚
          cav=min(1.,max(0.,(S[i,j,k]-D[i,j,k]*0-d)*-14.)); foot=min(1.,max(0.,1-(y-ylo)/1.1)); n_=noise(x*1.1-sd,y*1.1,z*1.1)+.55*noise(x*3.3,y*3.3+sd,z*3.3)
          mm=min(1.,max(0.,(gy*1.05+cav*.45+foot*.20+n_*.40-.98+(1-moss)*.4)/.10)); m2=mm*.62
          if mth*mm*(.5+lump)>t: t=mth*mm*(.5+.9*lump+.25*f2); 
          if m2>m: m=m2
        O[i,j,k]=d-t; M[i,j,k]=m
  return O,M
@njit(parallel=True,**J)
def _ao(D,lo,vox,p,n,R,K,ground):
  """沿半球往外走，看多快碰到石头：近处的缝和远处的遮挡都算"""
  o=np.empty(len(p),np.float32); iv=1/vox
  for i in prange(len(p)):
    nx,ny,nq=n[i]; ax,ay,az=(0.,1.,0.) if abs(ny)<.9 else (1.,0.,0.); tx,ty,tz=ny*az-nq*ay,nq*ax-nx*az,nx*ay-ny*ax; l=math.sqrt(tx*tx+ty*ty+tz*tz); tx/=l;ty/=l;tz/=l; bx,by,bz=ny*tz-nq*ty,nq*tx-nx*tz,nx*ty-ny*tx; s=0.; W=0.
    for k in range(K):
      g=(k+.5)/K; ct=math.sqrt(1-g); st=math.sqrt(g); ph=k*2.39996; c,q=math.cos(ph)*st,math.sin(ph)*st; dx=nx*ct+tx*c+bx*q; dy=ny*ct+ty*c+by*q; dz=nq*ct+tz*c+bz*q; t=vox*2.; v=1.
      for _ in range(26):
        x,y,z=p[i,0]+nx*vox*1.2+dx*t,p[i,1]+ny*vox*1.2+dy*t,p[i,2]+nq*vox*1.2+dz*t
        if y<ground: v=min(v,.35); break
        h=tri(D,lo,iv,x,y,z)
        if h<vox*.2: v=min(v,t/R*.75); break
        v=min(v,max(0.,.25+2.6*h/t)); t+=max(h*.9,vox)
        if t>R: break
      s+=min(v,1.); W+=1
    o[i]=s/W
  return o
class Grid:
  def __init__(s,d,lo,vox,t): s.d=d;s.lo=np.asarray(lo,np.float32);s.v=float(vox);s.t=t;s.m=np.zeros_like(d);s.rock=d
  def blur(s,w):
    import cv2; from scipy.ndimage import gaussian_filter; return gaussian_filter(s.d,w/s.v,mode='nearest',truncate=2.5)
  def fill(s,r=.045):
    """大块之间又窄又深的夹缝填实（半径 r 的小球伸不进去的地方）：不留里面的空洞，凹角自然接圆"""
    from scipy.ndimage import label,distance_transform_edt as edt; m=s.d>r; lb,_=label(m); e=np.unique(np.concatenate([lb[0].ravel(),lb[-1].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()])); m=np.isin(lb,e[e>0]); q=edt(~m,sampling=s.v).astype(np.float32); from scipy.ndimage import gaussian_filter as gf; f=gf(r-q,1.2)+s.v*1.2; s.d=np.where(m,s.d,np.minimum(s.d,f)).astype(np.float32); return s
  def pockets(s,R=.22,dep=.08,ext=.66,left=.03):
    """几块石头的角碰在一起，中间会留个小空隙，远看像一个个钻孔：小的（不到 ext 米）填平，长的是石缝，留着"""
    from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,label,find_objects,binary_dilation as bd; o=s.d>0; e=edt(o,sampling=s.v)>R; q=edt(~e,sampling=s.v)<=R; D=(edt(~q,sampling=s.v)*o).astype(np.float32); lb,_=label(D>dep); M=np.zeros(o.shape,bool); n=0
    for k,sl in enumerate(find_objects(lb),1):
      if max(a.stop-a.start for a in sl)*s.v<ext: M[sl]|=lb[sl]==k; n+=1
    M=bd(M,iterations=max(2,int(.09/s.v))); f=gf(np.where(M,left-D,.2),1.)+s.v*.5; s.d=np.where(M&o,np.minimum(s.d,f),s.d).astype(np.float32); print('  填平小坑',n); return s
  def shallow(s,R=.17,depth=.11):
    """半径 R 的球伸不进去的窄处，最多只留 depth 深：石缝里积了土。没有这一步，石面上会有几个像钻出来的小黑洞"""
    from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf; o=s.d>0; e=edt(o,sampling=s.v)>R; q=edt(~e,sampling=s.v)<=R; q=edt(~q,sampling=s.v).astype(np.float32); f=gf(depth-q,1.2)+s.v*.6; s.d=np.where(o&(q>depth*.6),np.minimum(s.d,f),s.d).astype(np.float32); return s
  def turf(s,th=.09,hang=.30,upmin=.62,seed=1.,ylo=0.,moss=.7,mth=.035,k=1.):
    from scipy.ndimage import gaussian_filter as gf
    s.rock=s.d; s.S=s.blur(.05*k); s.d,s.m=_turf(s.d,s.S,s.lo,s.v,th,hang,upmin,seed,ylo,moss,mth,k); s.m1=gf(s.m,.07*k/s.v,mode='nearest',truncate=2.); return s
  def mesh(s,step=1,soft=0.):
    from skimage.measure import marching_cubes
    p,f,_,_=marching_cubes((s.blur(soft)-soft*.10 if soft else s.d)[::step,::step,::step],0.); p=p*s.v*step+s.lo; return p.astype(np.float32),f.astype(np.int32)
