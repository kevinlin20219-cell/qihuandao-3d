#!/usr/bin/env python3
"""给石头上色：先分大面的明暗，再提棱线、压凹处，最后是笔触。输入表面上的点，输出颜色（线性）、法线、遮蔽、青苔量。
青苔的颜色不画死在贴图里：只记「这里有多少青苔」，边缘在游戏里按细节贴图打碎，近看也是清楚的一簇一簇；以后要改成雪、枯草，换三个颜色就行。"""
import numpy as np
from sculpt import *
from sculpt import _ao
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
@njit(parallel=True,**J)
def nmap(p,sx,sy,sz_,sd,o):
  r=np.empty(len(p),np.float32)
  for i in prange(len(p)): r[i]=fbm(p[i,0]*sx+sd,p[i,1]*sy-sd,p[i,2]*sz_+sd*.7,o)
  return r
def ramp(t,S):
  """S：[(位置, 颜色)…]"""
  x=[a for a,_ in S]; return np.stack([np.interp(t,x,[c[k] for _,c in S]) for k in range(3)],-1)
ROCK=[(0,(.088,.079,.072)),(.16,(.172,.160,.148)),(.36,(.312,.294,.266)),(.55,(.500,.462,.396)),(.76,(.690,.628,.512)),(1.,(.900,.822,.655))]
MOSS=[(0,(.034,.066,.024)),(.35,(.098,.175,.036)),(.65,(.225,.330,.060)),(1.,(.420,.510,.125))]
BARK=[(0,(.022,.013,.008)),(.3,(.085,.052,.031)),(.6,(.205,.130,.078)),(1.,(.400,.275,.170))]
def prep(g,k=1.):
  """k：笔触和棱线的粗细（近看的石头 1，隔着十几米看的岩壁 1.8）"""
  g.k=k; g.b1=g.blur(.030*k); g.b2=g.blur(.10*k); g.b3=g.blur(.30*k); return g
def snap(g,p,it=4,lim=.25):
  q=p.astype(np.float32).copy()
  for _ in range(it): q=q-np.clip(sample(g.d,g.lo,g.v,q),-lim,lim)[:,None]*grad(g.d,g.lo,g.v,q,g.v)
  return q
def shade(g,p,sd=0.,ground=-9.,K=28,R=1.1,foot=0.,key=(-.55,.35,.6),tint=(1,1,1),fade=None,lift=0.,flat=None):
  """→ 颜色(线性) 法线 遮蔽 青苔量。fade=(底, 顶, 量)：往下越来越暗，岩壁用"""
  p=p.astype(np.float32); q=g.k; n=grad(g.d,g.lo,g.v,p,g.v*1.1); nb=grad(g.b2,g.lo,g.v,p,g.v*2); S=lambda D:sample(D,g.lo,g.v,p)
  k1=S(g.b1)/(.030*q); k2=S(g.b2)/(.10*q); mo=S(g.m); tone=S(g.t); ao=_ao(g.d,g.lo,g.v,p,n,R*q,K,ground)
  N=lambda a,b,c,s,o=3: nmap(p,a/q,b/q,c/q,sd+s,o)
  mm=S(g.m1) if hasattr(g,'m1') else mo   # 青苔附近：石头的亮棱收掉，不在苔边冒白点
  if flat is not None: n=flat.astype(np.float32); k1=k1*0; k2=k2*0; ao=ao*0+1   # Blender 的石头：棱和缝是模型本身，这里再照距离场画一遍会沿着棱冒一排黑点
  near=q<1.3; edge=ss(.15 if near else .06,.42 if near else .30,k1)*ss(-.3,.25,N(2.3,2.3,2.3,1.)+.25)*(1-ss(.03,.20,mm)); wide=ss(.13 if near else .05,.36 if near else .26,k2)*(1-.6*ss(.05,.30,mm)); cav=ss(.04,.34,-k1); cav2=ss(.05,.34,-k2)
  f=nmap(grad(g.b1,g.lo,g.v,p,g.v*2),4.2,4.2,4.2,sd+5.,2)   # 同一个小面一个深浅：颜色跟着切面走，不是满脸噪点
  st=N(5.0,2.2,5.0,9.,3)*(1-np.abs(n[:,1]))+N(3.2,3.2,3.2,12.,3)*np.abs(n[:,1]); bed=N(.55,3.0,.55,15.,2)
  n1=grad(g.b1,g.lo,g.v,p,g.v*1.5) if flat is None else n; rel=n1-nb if flat is None else n*0; pa=N(1.5,1.3,1.5,120.,3); pb=N(3.9,3.0,3.9,124.,2)
  kt=.45*(nb@np.array(nz(key)))+.55*(n1@np.array(nz(key)))   # 朝向分三档，边界清楚
  v=.57+tone+.15*nb[:,1]+(.17 if q<1.3 else .095)*np.clip(f*1.8,-.6,.6)+.09*kt+(.10 if q>1.3 else .16)*(ss(-.12,.02,kt)-.5)+.09*(ss(.38,.50,kt)-.5)+.025+(.012 if near else .035)*st+(.018 if near else .05)*bed+.05*N(.5,.5,.5,20.,2)
  v=v+(.24 if q<1.3 else .36)*np.clip(rel[:,1],-.20,.3)+(.10 if q<1.3 else .16)*np.clip(rel[:,0]*-.6+rel[:,2]*.5,-.3,.3)   # 每片凿痕：朝上的半边亮、朝下的半边暗，阴影里也看得出起伏
  v=v+(.075*(ss(-.035,.035,pa)-.5)+.040*(ss(-.04,.04,pb)-.5) if q>1.3 else .035*(ss(-.30,.30,pa)-.5))   # 岩壁：一笔一笔有边的色块。近看的石头不要：等高线似的弯边走近了像水波纹
  v=v+(.20 if q>1.3 else .03)*edge*ss(-.45,.35,nb[:,1]+.5*kt)+(.09 if q>1.3 else .0)*wide*(1. if near else .6+.8*ss(-.2,.2,pb))-.20*cav*(1-.65*ss(.02,.22,mm))-.09*cav2*(1-.5*ss(.02,.22,mm))-(.24 if q<1.3 else .23)*(1-ss(.20,.85,ao)); v=v-.12*ss(.9,.0,p[:,1]-foot+.4*pa)
  if hasattr(g,'m1'):   # 台沿底下往下淌的水渍
    h=n*np.array([1,0,1]); w=0.
    for a in(.22,.5,.9,1.4): w=np.maximum(w,sample(g.m1,g.lo,g.v,(p+h*.05*q+np.array([0,a*q*.8,0])).astype(np.float32))*(1-a/1.8))
    v=v-.045*ss(.12,.5,w)*ss(-.25,.35,N(3.4,.35,3.4,140.,2)+.12)*(1-np.abs(n[:,1]))
  if flat is not None:
    from scipy.spatial import cKDTree; e1,e2=[cKDTree(x).query(p,distance_upper_bound=.2)[0] for x in g.ed]; j=N(5.,5.,5.,150.,3); v=v+.19*ss(.050+.045*j,.004,e1)*ss(-.30,.15,N(1.9,1.9,1.9,154.,3))-.16*ss(.055+.03*j,.0,e2)   # 棱上磕白的地方断断续续；凹角里积灰
  v=np.maximum(v,.17 if q>1.3 else .10)   # 缝里是冷灰，不是挖穿的黑洞
  if lift: v=np.where(v<lift,lift-(lift-v)*.42,v)   # 贴脸看的石头：暗处不画进贴图，交给游戏里的光；画进去走近了是一条条糊的黑带
  if fade: v=v-fade[2]*ss(fade[1],fade[0],p[:,1]+.8*pa)
  c=ramp(np.clip(v,0,1),ROCK)*np.array(tint); wm=(ss(-.35,.45,kt)-.5)[:,None]; c=c*(1+wm*np.array([[.035,.0,-.045]])+np.clip(tone*6.,-.5,.5)[:,None]*np.array([[.075,.01,-.095]]))   # 迎光的面偏暖、背光的面偏冷；石块和石块之间也有冷暖
  w=ss(.05,.45,N(.8,.8,.8,31.,3)); c=c*(1+w[:,None]*np.array([.10,.015,-.12]))   # 几处偏暖的水锈
  w=ss(.10,.45,N(.7,.7,.7,35.,2)); c=c*(1+w[:,None]*np.array([-.06,-.01,.06]))     # 几处偏冷
  li=(.25 if near else 1.)*ss(.30,.42,N(2.6,2.6,2.6,44.,3)+.10*nb[:,1])*ss(.25,.6,v)*(1-cav); c=c*(1-.10*li[:,None])+.10*li[:,None]*np.array([.52,.52,.40])   # 地衣：很淡，几小片
  dirt=ss(.45,.0,p[:,1]-foot+.35*N(1.3,1.3,1.3,50.,2)); c=c*(1-dirt[:,None]*np.array([.22,.32,.44]))
  halo=ss(.02,.30,mm); c=c*(1-.12*halo[:,None])   # 苔边压一圈暗，看得出厚度
  e=np.array([.02,0,0],np.float32); G2=np.stack([nmap(p+np.roll(e,a),6.,4.,6.,sd+90.,3)-nmap(p-np.roll(e,a),6.,4.,6.,sd+90.,3) for a in range(3)],-1); n2=n-G2*.35; n2/=np.maximum(np.linalg.norm(n2,axis=1,keepdims=True),1e-6)
  return np.clip(c,.004,.95),n2,ao,np.clip(mo,0,1)
def mossy(c,n,ao,mo,p,sd=0.):
  """只给快看用：游戏里青苔是在着色器里长出来的"""
  t=.42+.32*n[:,1]+.40*nmap(p,4.5,4.5,4.5,sd+60.,3)+.4*nmap(p,16.,12.,16.,sd+66.,2)-.38*(1-ss(.2,.85,ao)); m=ss(.42,.58,mo+.35*nmap(p,9.,9.,9.,sd+70.,3))[:,None]; return c*(1-m)+ramp(np.clip(t,0,1),MOSS)*m
def bark(w,h,sd=0.,strips=3):
  """树皮条：横着是沿根走（左粗右细），竖着是绕一圈；三条不一样的。返回 颜色(线性)"""
  C=np.zeros((h,w,3)); b=h//strips
  for k in range(strips):
    y,x=np.mgrid[0:b,0:w]; a=(y+.5)/b*2*np.pi; t=(x+.5)/w*4.6; P=lambda f,s,o: np.stack([np.cos(a+.35*np.sin(t*1.7+k*2))*f,np.sin(a+.35*np.sin(t*1.7+k*2))*f,t*s],-1).reshape(-1,3).astype(np.float32); N=lambda f,s,o,n=3: nmap(P(f,s,o),1.,1.,1.,sd+k*31+o,n).reshape(b,w)
    r1=1-np.abs(N(1.7,.55,3.))*3.2; r2=1-np.abs(N(3.8,1.3,9.))*2.8; g=np.clip(r1,0,1)**2.2*.9+np.clip(r2,0,1)**2.4*.45; v=.66-.52*np.clip(g,0,1)+.16*np.clip(np.roll(g,-2,0)-np.roll(g,2,0),-.6,.6)+.10*N(1.2,.5,20.)+.05*(ss(-.04,.04,N(2.6,2.2,24.))-.5); c=ramp(np.clip(v,0,1),BARK); c*=(1+ss(.0,.4,N(.9,.6,30.))[...,None]*np.array([.12,.02,-.10])); C[k*b:(k+1)*b]=c
  return np.clip(C,.003,.9)
