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
class Rock:
  """parts：大块；cracks：裂缝；tone：每块自己的深浅"""
  def __init__(s,seed): s.P=[];s.G=[];s.off=[0];s.tone=[];s.r=np.random.default_rng(seed);s.C=[];s.wear=[];s.seed=seed;s.fl=(.0,1.,.6)
  def block(s,c,h,yaw=0.,pitch=0.,roll=0.,lean=(0.,0.,0.,0.),top=(0.,0.),cuts=(),facet=5,tilt=.13,wear=.05,tone=0.,under=None):
    """c 中心，h 半尺寸(x,y,z)。lean：前(+z)、后、右(+x)、左 四个侧面往里收的角度；top：顶面往 x、z 倾斜；cuts：[(点, 法线)…] 相对中心的手工刀（砍角）；facet：每个面再凿成几个小面，tilt：小面歪多少"""
    r=s.r; R=rot(yaw,pitch,roll); L=np.tan(np.array(lean)); F=[]
    for n,d in(((0,L[0],1),h[2]),((0,L[1],-1),h[2]),((1,L[2],0),h[0]),((-1,L[3],0),h[0]),((top[0],1,top[1]),h[1]),((0,-1,0),h[1] if under is None else under)):
      n=nz(n); F.append((n,n*0+np.array([np.sign(n[0])*h[0] if abs(n[0])>.7 else 0,(h[1] if n[1]>0 else -(h[1] if under is None else under)) if abs(n[1])>.7 else 0,np.sign(n[2])*h[2] if abs(n[2])>.7 else 0]),h))
    for p,n in cuts: F.append((nz(n),np.asarray(p,float),np.asarray(h)*.45))
    o=len(s.P); c=np.asarray(c,float)
    for fi,(n,q,ext) in enumerate(F):
      a=nz(np.cross(n,[.3,.9,.2] if abs(n[1])<.8 else [1,0,.1])); b=np.cross(n,a); k=facet if n[1]>-.5 else 1; ex=np.abs(a)@np.asarray(ext); ey=np.abs(b)@np.asarray(ext)
      s.P.append([*(R@n),(R@n)@(c+R@q)]); s.G.append(1)
      for i in range(k):   # 小面：绕着面上的一点歪一点，凸着接起来，棱线自然
        t=r.uniform(0,6.283); w=np.array([np.cos(t+i*2.4),np.sin(t+i*2.4)]); m=nz(n+(a*w[0]+b*w[1])*tilt*r.uniform(.6,1.5)); pt=q+a*w[0]*ex*r.uniform(.25,.6)+b*w[1]*ey*r.uniform(.25,.6); s.P.append([*(R@m),(R@m)@(c+R@pt)]); s.G.append(0)
    s.off.append(len(s.P)); s.tone.append(tone); s.wear.append(wear); return s
  def crack(s,p,n,up=(0,1,0),w=.05,depth=.5,length=2.,wob=.12):
    """裂缝：过 p 点、法线 n 的一道面；沿 up 方向两头 length 米以外收没"""
    s.C.append([*np.asarray(p,float),*nz(n),*nz(up),w,depth,length,wob]); return s
  def field(s,lo,hi,vox,warp=(.10,.55,.025,2.1),yclip=None):
    N=np.ceil((np.asarray(hi)-lo)/vox).astype(int)+1; P=np.array(s.P,np.float32); d,t=_field(np.asarray(lo,np.float32),vox,*N,P,np.array(s.G),np.array(s.off),np.array(s.tone,np.float32),np.array(s.wear,np.float32),np.array(s.C,np.float32).reshape(-1,13),np.array(warp,np.float32),float(s.seed)*3.7,np.array(s.fl,np.float32))
    return Grid(d,lo,vox,t)
@njit(parallel=True,**J)
def _field(lo,vox,nx,ny,nz_,P,G,off,tone,wear,C,wp,sd,fl):
  D=np.empty((nx,ny,nz_),np.float32); T=np.empty((nx,ny,nz_),np.float32); B=len(off)-1
  for i in prange(nx):
    for j in range(ny):
      for k in range(nz_):
        x0,y0,z0=lo[0]+i*vox,lo[1]+j*vox,lo[2]+k*vox
        x=x0+wp[0]*noise(x0*wp[1]+sd,y0*wp[1],z0*wp[1])+wp[2]*noise(x0*wp[3],y0*wp[3]+sd,z0*wp[3]); y=y0+wp[0]*.7*noise(x0*wp[1],y0*wp[1]+sd+40,z0*wp[1])+wp[2]*noise(x0*wp[3]+70,y0*wp[3],z0*wp[3]+sd); z=z0+wp[0]*noise(x0*wp[1],y0*wp[1]+90,z0*wp[1]+sd)+wp[2]*noise(x0*wp[3],y0*wp[3]+33,z0*wp[3]+sd)
        best=1e9;bt=0.; nn=-9.
        for b in range(B):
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
          if m1>best+.25: continue
          dt=P[a1,0]*P[a2,0]+P[a1,1]*P[a2,1]+P[a1,2]*P[a2,2]; sh=min(1.,max(0.,(1-dt)*2.2-.06)); d=m1
          if sh>0:
            if nn<-5: nn=.5+.5*noise(x0*1.3+sd,y0*1.3,z0*1.3); n2=noise(x0*4.1,y0*4.1+sd,z0*4.1); n3=noise(x0*2.2-sd,y0*2.2,z0*2.2)
            w=wear[b]*sh*(.45+1.1*nn+.35*n2)+wear[b]*sh*2.6*max(0.,min(1.,(n3-.38)*4.))   # 棱线倒角；隔一段磕掉一口
            d=max(d,(m1+m2)/math.sqrt(2+2*dt)+w)
          if d<best: best=d;bt=tone[b]
        d=best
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
  def turf(s,th=.09,hang=.30,upmin=.62,seed=1.,ylo=0.,moss=.7,mth=.035,k=1.):
    s.rock=s.d; s.S=s.blur(.05*k); s.d,s.m=_turf(s.d,s.S,s.lo,s.v,th,hang,upmin,seed,ylo,moss,mth,k); return s
  def mesh(s,step=1,soft=0.):
    from skimage.measure import marching_cubes
    p,f,_,_=marching_cubes((s.blur(soft)-soft*.10 if soft else s.d)[::step,::step,::step],0.); p=p*s.v*step+s.lo; return p.astype(np.float32),f.astype(np.int32)
