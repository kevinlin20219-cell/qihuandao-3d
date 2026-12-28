#!/usr/bin/env python3
"""喷嚏花的贴图：花瓣、叶子、花蕊、脸，全部在平面上画好，存进一张 2048×1024 的图集。
花瓣只画深浅（0 最深 … 1 最亮）和一点偏暖偏冷，颜色在游戏里按粉、橙、紫三套色谱换；叶子、脸、花蕊直接画颜色。
同时画一张高度图，换成法线：叶脉、细皱、绒面。单位：花的大小 = 1，一个单位 = 500 像素。"""
import numpy as np, cv2, math
from numba import njit, prange
from scipy.interpolate import CubicSpline; from scipy.ndimage import gaussian_filter1d
S=500; AT=(2048,1024); M=11   # M：图块边上留白（像素）
J=dict(fastmath=True,cache=True)
SC_=lambda n: S*{'E':.86,'F':.86}.get(n,1.)   # 花领的图块画小一点
# 图块：x y 宽 高
TILE=dict(A=(0,0,368,592),B=(368,0,368,592),C=(736,0,368,592),D=(1104,0,368,592),E=(1472,0,288,256),F=(1472,256,288,256),
          bud=(1760,0,128,256),sep=(1888,0,88,256),brow=(1976,0,72,256),nose=(1792,256,256,256),
          G=(0,592,688,432),H=(688,592,688,432),eye=(1376,592,160,200),mouth=(1376,792,160,130),tong=(1376,922,160,102),skin=(1536,512,512,512))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ramp(t,R): x=[a for a,_ in R]; return np.stack([np.interp(t,x,[c[k] for _,c in R]) for k in range(3)],-1).astype(np.float32)
GREEN=[(0,(.008,.024,.012)),(.28,(.026,.080,.024)),(.52,(.066,.170,.038)),(.78,(.175,.315,.066)),(1.,(.440,.560,.180))]
GOLD=[(0,(.120,.024,.004)),(.25,(.400,.100,.008)),(.50,(.760,.300,.020)),(.75,(.930,.560,.062)),(1.,(1.,.830,.320))]
RED=[(0,(.085,.006,.012)),(.28,(.360,.026,.028)),(.55,(.740,.105,.070)),(.80,(.920,.300,.185)),(1.,(1.,.640,.480))]
@njit(**J)
def _h(i,j,k):
  n=(i*374761393+j*668265263+k*1274126177)&0xffffffff; n=((n^(n>>13))*1103515245)&0xffffffff; return ((n^(n>>16))&0xffff)/32767.5-1.
@njit(parallel=True,**J)
def _nz(x,y,k,o):
  r=np.empty(len(x),np.float32)
  for q in prange(len(x)):
    a=.5;t=0.;X=x[q];Y=y[q]
    for e in range(o):
      i=int(math.floor(X));j=int(math.floor(Y));u=X-i;v=Y-j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);z=k+e*17
      t+=a*((_h(i,j,z)*(1-u)+_h(i+1,j,z)*u)*(1-v)+(_h(i,j+1,z)*(1-u)+_h(i+1,j+1,z)*u)*v); a*=.5; X=X*2.03+7.1; Y=Y*2.03-3.7
    r[q]=t
  return r
def N(x,y,fx,fy,k,o=3): return _nz((x*fx).ravel().astype(np.float64),(y*fy).ravel().astype(np.float64),k,o).reshape(x.shape)
dab=lambda n,w=.05: ss(-w,w,n)-.5   # 一笔一笔有边的色块
B=lambda a,s: cv2.GaussianBlur(a,(0,0),s)

def smooth(P,n=400,pw=.5):
  """过这些点的光滑曲线，按弧长等分成 n 段；另外返回每个控制点在曲线上的位置"""
  P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**pw)]; c=CubicSpline(d,P); t=np.linspace(0,d[-1],n*4+1); q=c(t); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
  f=np.linspace(0,l[-1],n+1); return np.stack([np.interp(f,l,q[:,k]) for k in range(P.shape[1])],-1),np.interp(d,t,l)/l[-1],l[-1]

class Shape:
  """一片瓣（或叶）的平面外形。L 左边从根到左肩、T 肩上（瓣尖那一段）、R 右边从根到右肩；坐标 (横, 从根往外)。边上的缺口、不对称都直接点在这里"""
  def __init__(s,name,L,T,R):
    s.name=name; P=L+T+R[::-1]; q,k,_=smooth(P,1600); s.q=q; a,b=k[len(L)-1],k[len(L)+len(T)]; f=np.linspace(0,1,len(q)); at=lambda x: np.stack([np.interp(x,f,q[:,i]) for i in(0,1)],-1)
    s.left=lambda v: at(v*a); s.top=lambda u: at(a+u*(b-a)); s.right=lambda v: at(1-v*(1-b)); s.Lp=q[:,1].max()
    # 离边多远（格子图，建模也用）
    s.k=400; s.x0=q[:,0].min()-.12; s.y0=-.12; w=int((np.ptp(q[:,0])+.24)*s.k); h=int((s.Lp+.24)*s.k); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.round((q-[s.x0,s.y0])*s.k*16).astype(np.int32)],1,8,4)
    s.D=(cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5)).astype(np.float32)/s.k
    # 每一行的半宽；过了最宽处不再收，脉才会散开伸到边上，不会挤到尖上
    hw=np.zeros((h,2))+.05
    for y in range(h):
      e=np.nonzero(m[y])[0]
      if len(e): hw[y]=max(.05,-(e[0]/s.k+s.x0)),max(.05,e[-1]/s.k+s.x0)
    hw=np.maximum.accumulate(hw,axis=0); s.hw=gaussian_filter1d(hw,14,axis=0,mode='nearest')
  def dist(s,x,y): return cv2.remap(s.D,((np.asarray(x)-s.x0)*s.k).astype(np.float32),((np.asarray(y)-s.y0)*s.k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(np.shape(x))
  def phi(s,x,y):
    r=np.clip((np.asarray(y)-s.y0)*s.k,0,len(s.hw)-1); i=np.arange(len(s.hw)); l=np.interp(r,i,s.hw[:,0]); g=np.interp(r,i,s.hw[:,1]); return np.where(x>0,x/g,x/l)
  def xof(s,f,y): r=np.clip((np.asarray(y)-s.y0)*s.k,0,len(s.hw)-1); i=np.arange(len(s.hw)); return np.where(f>0,f*np.interp(r,i,s.hw[:,1]),f*np.interp(r,i,s.hw[:,0]))
# ---------------------------------------------------------------- 瓣形、叶形（手点的）
PET={
 'A':Shape('A',[(-.080,0),(-.112,.14),(-.190,.33),(-.285,.56),(-.327,.78),(-.285,.96)],[(-.205,1.062),(-.095,1.100),(.005,1.052),(.090,1.108),(.205,1.075)],[(.080,0),(.120,.15),(.212,.36),(.306,.60),(.326,.80),(.288,.965)]),
 'B':Shape('B',[(-.075,0),(-.100,.13),(-.165,.30),(-.262,.50),(-.318,.70),(-.300,.90)],[(-.232,1.030),(-.120,1.118),(-.010,1.140),(.110,1.092),(.190,.985)],[(.075,0),(.115,.14),(.215,.33),(.318,.54),(.338,.70),(.272,.880)]),
 'C':Shape('C',[(-.085,0),(-.125,.15),(-.225,.35),(-.322,.58),(-.336,.78),(-.262,.955)],[(-.170,1.030),(-.085,1.018),(-.020,1.090),(.075,1.128),(.180,1.068)],[(.085,0),(.112,.15),(.180,.35),(.268,.58),(.316,.78),(.270,.965)]),
 'D':Shape('D',[(-.078,0),(-.105,.14),(-.178,.33),(-.270,.55),(-.300,.74),(-.330,.90)],[(-.260,1.040),(-.140,1.075),(-.035,1.128),(.080,1.075),(.165,1.090)],[(.078,0),(.118,.15),(.205,.35),(.290,.56),(.333,.77),(.282,.975)]),
 'E':Shape('E',[(-.085,0),(-.120,.10),(-.185,.22),(-.205,.34)],[(-.165,.455),(-.070,.505),(.000,.470),(.085,.515)],[(.085,0),(.130,.11),(.200,.24),(.180,.420)]),
 'F':Shape('F',[(-.080,0),(-.125,.11),(-.200,.25),(-.190,.400)],[(-.100,.495),(-.010,.525),(.080,.480),(.140,.490)],[(.080,0),(.115,.10),(.180,.22),(.210,.36)]),
}
LEAF={
 'G':Shape('G',[(-.050,0),(-.060,.15),(-.130,.36),(-.245,.58),(-.330,.76),(-.340,.92),(-.285,1.05),(-.195,1.155)],[(-.105,1.238),(.004,1.326),(.092,1.232)],[(.050,0),(.064,.16),(.140,.37),(.265,.60),(.340,.78),(.335,.93),(.268,1.05),(.180,1.150)]),
 'H':Shape('H',[(-.050,0),(-.066,.16),(-.150,.37),(-.270,.60),(-.342,.78),(-.328,.93),(-.262,1.04),(-.176,1.130)],[(-.095,1.206),(-.012,1.298),(.078,1.200)],[(.050,0),(.058,.14),(.115,.34),(.225,.57),(.325,.76),(.345,.90),(.292,1.03),(.190,1.120)]),
}
SEP=Shape('sep',[(-.060,0),(-.070,.12),(-.078,.24)],[(-.050,.38),(.004,.485),(.050,.37)],[(.060,0),(.072,.13),(.074,.25)])

def grid(o,W,H):
  """图块里每个像素对应的 (横, 从根往外)，2 倍精度"""
  q=SC_(o.name); k=q*2; x,y=np.meshgrid((np.arange(W*2)+.5)/k-W/2/q,(np.arange(H*2)+.5)/k-M/q); return x.astype(np.float32),y.astype(np.float32),k
def lines(shape,k,L,W,H):
  """L：[(点 n×2, 宽 n)…] 画成 0–1 的线"""
  m=np.zeros(shape,np.uint8)
  for p,w in L:
    q=np.round((p+[W/k,2*M/k])*k*16).astype(np.int32)
    for i in range(len(q)-1): cv2.line(m,tuple(int(v) for v in q[i]),tuple(int(v) for v in q[i+1]),255,max(1,int(round(w[i]*k))),cv2.LINE_AA,4)
  return m.astype(np.float32)/255
half=lambda a: cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA)
def nrm(h,k,g=1.):
  """高度 → 切线空间法线"""
  dx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*k*g; dy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*k*g; n=np.stack([-dx,-dy,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)

def petal(o,seed,frk=26,deep=0.,flame=1.):
  """花瓣：返回 (深浅, 冷暖, 法线)。frk 斑点数；deep 整体压深；flame 根部深色往外窜多远"""
  _,_,W,H=TILE[o.name]; x,s,k=grid(o,W,H); r=np.random.default_rng(seed); d=o.dist(x,s); f=o.phi(x,s).astype(np.float32); f=f+.035*N(x,s,3.,2.2,seed+1,2); L=o.Lp; t=s/L
  # 脉：根部一把，越往外越分叉
  mains,subs=[],[]
  def vein(f0,s0,w,lv):
    s1=(r.uniform(.34,.50) if lv==0 else r.uniform(.66,.80))*L if lv<2 else L*1.02; q=np.linspace(s0,min(s1,L*1.02),16); wob=.012*np.sin(q*r.uniform(5,9)+r.uniform(0,6)); (mains if lv<1 else subs).append((np.stack([o.xof(np.full(16,f0)+wob*(lv<2),q),q],-1),np.linspace(w,w*.72,16)))
    if lv<2:
      e=(.080 if lv==0 else .042)*r.uniform(.8,1.2); a=q[-1]; b=min(a+.34*L,L*1.02)
      for g in(-1,1):
        u=np.linspace(0,1,14); fq=f0+g*e*(u**.8); sq=a+(b-a)*u; subs.append((np.stack([o.xof(fq,sq),sq],-1),np.linspace(w*.72,w*.50,14)))
        if b<L: vein(f0+g*e,b,w*.50,2 if lv else 1) if lv==0 else subs.append((np.stack([o.xof(np.full(8,f0+g*e),np.linspace(b,L*1.02,8)),np.linspace(b,L*1.02,8)],-1),np.linspace(w*.5,w*.3,8)))
  for f0 in(-.86,-.68,-.50,-.32,-.155,0,.150,.315,.49,.67,.85): vein(f0+r.uniform(-.022,.022),.01,.0085 if f0 else .0125,0)
  m1=lines(x.shape,k,mains,W,H); m2=lines(x.shape,k,subs,W,H); v1=B(m1,2.2); v2=B(m2,1.6); wide=B(np.maximum(m1,m2*.7),7.)
  # 深浅：根部深、往外亮；交界处顺着脉窜成一条条焰纹
  st=.125*N(f,t,8.5,.75,seed+3,2)+.075*N(f,t,21.,1.3,seed+4,2); q=t-st*flame*1.9*(1-.55*t); base=np.interp(q,[0,.10,.22,.36,.52,.70,.88,1.],[.05,.13,.25,.40,.545,.690,.805,.860]).astype(np.float32)
  v=base-.13*np.exp(-(f/.27)**2)*(1-ss(.16,.74,t))-.045*np.exp(-(f/.10)**2)*(1-ss(.5,1.,t))
  v+=.070*dab(N(f,t,5.5,2.1,seed+7,3),.05)+.050*dab(N(f,t,13.,3.6,seed+8,2),.05)+.030*N(x,s,2.4,1.9,seed+9,2)   # 笔触：顺着脉一笔一笔
  v+=.024*N(f,t,58.,5.,seed+10,2)*ss(.05,.25,t)
  v-=(.125*v1+.085*v2)*(1.05-.72*ss(.30,1.,t)); v+=.050*(np.roll(v2,-3,1)+np.roll(v1,-4,1))*ss(.25,.7,t); v-=.030*wide*(1-ss(.5,1.,t))
  # 边：一圈亮边，里面紧跟一圈暗，看得出卷起来的厚度；断断续续，不是描边
  brk=.55+.45*ss(-.25,.25,N(x,s,7.,7.,seed+12,2)); v+=.155*np.exp(-(np.maximum(d,0)/.0125)**2)*brk*ss(.12,.38,t)+.055*np.exp(-((d-.030)/.020)**2)*ss(.2,.5,t); v-=.072*np.exp(-((d-.072)/.024)**2)*brk*ss(.2,.5,t)
  # 斑点：根部深色的小水滴，顺着脉排，越往外越小越稀
  fr=np.zeros_like(v)
  for _ in range(frk):
    a=r.uniform(-.62,.62); b=.17+.36*r.random()**1.35; p=[float(o.xof(np.array(a),np.array(b*L))),b*L]; z=(.0145-.010*(b-.17)/.36)*r.uniform(.7,1.25); sl=(o.xof(np.array(a),np.array(b*L+.03))-p[0])/.03; c=np.round((np.array(p)+[W/k,2*M/k])*k*16).astype(int)
    cv2.ellipse(fr,tuple(int(i) for i in c),(int(z*.72*k*16),int(z*1.5*k*16)),-math.degrees(math.atan(float(sl))),0,360,1.,-1,cv2.LINE_AA,4)
  fr=B(fr,1.3); v-=.27*fr*(1-.35*ss(.3,.6,t)); v+=.05*np.roll(B(fr,2.),-5,0)*(1-fr)
  tip=.045*ss(.80,1.,t)*dab(N(x,s,6.5,3.,seed+13,2),.06); v+=tip
  c=.20*N(x,s,2.1,1.7,seed+20,2)+.16*dab(N(f,t,4.,1.4,seed+21,2),.10)+.26*np.exp(-(np.maximum(d,0)/.05)**2)*ss(.4,.8,t)+.24*(1-ss(.02,.18,t))-.18*fr-.16*np.exp(-((t-.36)/.13)**2)
  h=-.0040*B(m1,3.4)-.0021*B(m2,2.4)-.0042*wide*.6+.0011*N(f,t,44.,7.,seed+30,2)+.0024*N(f,t,13.,3.2,seed+31,2)+.0015*N(x,s,16.,12.,seed+32,2)-.0012*fr
  return half(np.clip(v-deep,.02,1.)),half(np.clip(c,-.42,.42)),half(nrm(h.astype(np.float32),k,1.15)),half((d>-.004).astype(np.float32))

def leaf(o,seed,W,H,n=8):
  """大叶：主脉、羽状侧脉，脉和脉之间鼓起来；颜色直接画"""
  x,s,k=grid(o,W,H); r=np.random.default_rng(seed); d=o.dist(x,s); L=o.Lp; t=s/L; mid=lambda q:.020*np.sin(q*3.1+seed)
  q=np.linspace(0,L*.985,40); M1=[(np.stack([mid(q),q],-1),np.interp(q/L,[0,.5,1],[.030,.017,.006]))]; S2=[]
  for g in(-1,1):
    for i in range(n):
      a=(.10+.80*(i+.5*(g>0)*.7)/n+r.uniform(-.010,.010))*L; u=np.linspace(0,1,18); ln=.44*(1-.55*a/L)+.05; an=math.radians(r.uniform(46,56)-16*a/L); p=np.stack([mid(a)+g*ln*np.sin(an)*u*(1-.10*u),a+ln*np.cos(an)*u+.13*u**2.2],-1); inn=o.dist(p[:,0],p[:,1])>.018; p=p[:max(3,int(inn.sum()))]; S2.append((p,np.linspace(.0100,.0035,len(p))))
  m1=lines(x.shape,k,M1,W,H); m2=lines(x.shape,k,S2,W,H); al=np.maximum(m1,m2); dv=cv2.distanceTransform((al<.5).astype(np.uint8),cv2.DIST_L2,5)/k; pil=1-np.exp(-dv/.030); g1=np.where(x>mid(s),1.,-1.)
  v=.40+.17*pil+.07*ss(.25,1.,t)-.12*(1-ss(.0,.22,t))-.055*g1*(1-t*.5)+.055*dab(N(x,s,4.2,3.2,seed+1,3),.05)+.040*dab(N(x,s,10.,8.,seed+2,2),.05)+.04*N(x,s,1.6,1.6,seed+3,2)
  v-=.12*np.exp(-(dv/.011)**2)*(1-al); v=v*(1-al)+(.70-.10*t)*al; lit=np.clip(np.roll(pil,6,1)-np.roll(pil,-6,1)+np.roll(pil,6,0)-np.roll(pil,-6,0),-.7,.7); v+=.11*lit
  brk=.4+.6*ss(-.2,.25,N(x,s,6.,6.,seed+5,2)); v+=.15*np.exp(-(np.maximum(d,0)/.010)**2)*brk-.06*np.exp(-((d-.034)/.016)**2)*brk
  c=ramp(np.clip(v,0,1),GREEN); y=ss(.05,.5,N(x,s,1.3,1.1,seed+7,2)+.35*ss(.7,1.,t)); c*=1+y[...,None]*np.array([.30,.06,-.18],np.float32); b=ss(-.1,.4,N(x,s,1.5,1.5,seed+8,2)); c*=1+b[...,None]*np.array([-.12,.0,.22],np.float32)
  sp=ss(.40,.52,N(x,s,9.,9.,seed+9,2))*ss(.10,.0,d)*ss(.45,.8,t); c=c*(1-sp[...,None])+sp[...,None]*np.array([.20,.105,.030],np.float32)   # 叶边几点枯黄
  h=.0110*pil-.0040*B(m1,3.)+.0012*N(x,s,40.,40.,seed+10,2)+.0030*N(x,s,8.,8.,seed+11,2); return half(np.clip(c,.003,.95)),half(nrm(h.astype(np.float32),k,1.)),half((d>-.004).astype(np.float32))

def bud(W,H,seed=5):
  """花蕊：图块上边是根，下边是尖；左右绕一圈"""
  u,t=np.meshgrid((np.arange(W*2)+.5)/W/2,(np.arange(H*2)+.5)/H/2); a=u*2*np.pi; cx,cy=np.cos(a),np.sin(a); q=t+.05*N(cx*2.+9,cy*2.+t*.6,1.,1.,seed,2)
  v=np.interp(q,[0,.12,.32,.58,.80,1.],[.08,.16,.33,.53,.70,.86])+.12*dab(N(cx*2.6+7,cy*2.6+t*.7,1.,1.,seed+1,3),.04)+.06*N(cx*8+7,cy*8+t*1.5,1.,1.,seed+2,2); c=ramp(np.clip(v,0,1),GOLD); return half(c.astype(np.float32)),None
def sepal(W,H,seed=9):
  x,s,k=grid(SEP,W,H); d=SEP.dist(x,s); t=s/SEP.Lp; v=.40+.22*t+.06*dab(N(x,s,9.,3.,seed,2),.05)-.10*np.exp(-(x/.010)**2)+.14*np.exp(-(np.maximum(d,0)/.008)**2)-.14*(1-ss(0,.3,t)); c=ramp(np.clip(v,0,1),GREEN); w=ss(.72,1.,t)[...,None]; return half((c*(1-w*.7)+w*.7*np.array([.42,.10,.07],np.float32)).astype(np.float32)),half(nrm((-.004*np.exp(-(x/.010)**2)).astype(np.float32),k))
def brow(W,H,seed=11):
  """眉毛和睫毛：深棕，顺着长的方向一根根毛"""
  u,t=np.meshgrid((np.arange(W*2)+.5)/W/2,(np.arange(H*2)+.5)/H/2); v=.5+.5*N(u,t,9.,3.,seed,3)+.25*dab(N(u,t,16.,4.,seed+1,2),.08); return half(ramp(np.clip(v,0,1),[(0,(.030,.009,.004)),(.5,(.110,.038,.014)),(1.,(.270,.110,.040))])),None
def nose(W,H,seed=21):
  """鼻头：正面投影。-1…1；下面两个鼻孔。高光画成一块软软的亮面，不是玻璃珠"""
  x,y=np.meshgrid((np.arange(W*2)+.5)/W-1,1-(np.arange(H*2)+.5)/H); x*=1.08;y*=1.08; r=np.hypot(x,y); v=.52+.17*y-.20*ss(.55,1.05,r)*(1-.5*ss(-.2,.8,y))+.05*dab(N(x,y,2.2,2.6,seed,3),.06)+.035*N(x,y,9.,9.,seed+1,2)
  hl=ss(1.,.30,np.hypot((x+.24)/.44,(y-.46+.18*x)/.25)+.22*N(x,y,4.,4.,seed+2,2)); v+=.27*hl; no=np.zeros_like(v)
  for g in(-1,1): e=np.hypot((x-g*.36+g*.10*(y+.50))/.155,(y+.53)/.120); no=np.maximum(no,ss(1.12,.72,e)); v+=.07*np.exp(-((e-1.42)/.20)**2)*(y>-.62)
  c=ramp(np.clip(v,0,1),RED); w=no[...,None]; c=c*(1-w)+w*np.array([.040,.006,.010],np.float32); pore=ss(.34,.46,N(x,y,13.,13.,seed+4,1))*ss(1.,.5,r)*(1-no); c*=1-.20*pore[...,None]; h=-.010*no-.0010*pore+.0009*N(x,y,12.,12.,seed+5,2); return half(c.astype(np.float32)),half(nrm(h.astype(np.float32),W*2/.2,1.))
def eye(W,H,seed=31):
  """眼珠：一颗又大又圆的深棕眼睛，底下一弯暖光，左上一大一小两点高光"""
  x,y=np.meshgrid((np.arange(W*2)+.5)/W-1,1-(np.arange(H*2)+.5)/H); x*=1.06;y*=1.06; r=np.hypot(x,y); c=np.zeros(x.shape+(3,),np.float32)+np.array([.020,.0065,.0045],np.float32); lo=np.exp(-(((y+.60)/.30)**2+(x/.62)**2)); c+=(lo*ss(1.0,.82,r))[...,None]*np.array([.26,.095,.024],np.float32); c+=(np.exp(-((r-.80)/.07)**2)*ss(-.35,-.85,y))[...,None]*np.array([.22,.105,.032],np.float32)
  h1=ss(1.,.84,np.hypot((x+.30+.16*(y-.4))/.33,(y-.42)/.30)); h2=ss(1.,.76,np.hypot((x-.36)/.135,(y+.20)/.125)); w=np.clip(h1+.9*h2,0,1)[...,None]; return half(c*(1-w)+w*np.array([.96,.94,.89],np.float32)),None
def mouth(W,H):
  """嘴里：图块上边是唇，下边是最里面"""
  t=np.repeat(((np.arange(H)+.5)/H)[:,None],W,1); u=np.repeat(((np.arange(W)+.5)/W)[None],H,0); v=np.interp(t,[0,.12,.35,1.],[.60,.34,.16,.0])+.04*N(np.cos(u*6.283)*3+9,t*5,1.,1.,41,2); return ramp(np.clip(v,0,1),[(0,(.018,.003,.006)),(.35,(.090,.012,.018)),(.7,(.33,.060,.050)),(1.,(.6,.16,.10))]),None
def tongue(W,H):
  x,y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2); v=.60+.20*y-.24*np.exp(-(x/.10)**2)*ss(-.9,.2,y)+.10*np.exp(-((np.abs(x)-.34)/.16)**2)-.16*ss(.7,1.,np.hypot(x,y))+.04*N(x,y,5.,5.,43,2); return ramp(np.clip(v,0,1),[(0,(.16,.020,.030)),(.4,(.50,.090,.095)),(.7,(.80,.230,.200)),(1.,(.95,.52,.44))]),None
