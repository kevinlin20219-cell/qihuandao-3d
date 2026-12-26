#!/usr/bin/env python3
"""给石头上色：先分大面的明暗，再提棱线、压凹处，最后是笔触和青苔。输入表面上的点，输出颜色（线性）和法线。"""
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
ROCK=[(0,(.058,.060,.074)),(.16,(.135,.136,.150)),(.36,(.292,.282,.268)),(.55,(.485,.450,.388)),(.76,(.675,.615,.500)),(1.,(.890,.810,.640))]
MOSS=[(0,(.034,.066,.024)),(.35,(.098,.175,.036)),(.65,(.225,.330,.060)),(1.,(.420,.510,.125))]
def prep(g,k=1.):
  """k：笔触和棱线的粗细（近看的石头 1，隔着十几米看的岩壁 1.8）"""
  g.k=k; g.b1=g.blur(.030*k); g.b2=g.blur(.10*k); g.b3=g.blur(.30*k); return g
def snap(g,p,it=4,lim=.25):
  p=p.astype(np.float32).copy(); q=p.copy()
  for _ in range(it): q=q-np.clip(sample(g.d,g.lo,g.v,q),-lim,lim)[:,None]*grad(g.d,g.lo,g.v,q,g.v)
  return q
def shade(g,p,sd=0.,ground=-9.,K=28,R=1.1,foot=0.,key=(-.55,.35,.6),tint=(1,1,1)):
  """→ 颜色(线性) 法线 遮蔽 青苔量"""
  p=p.astype(np.float32); n=grad(g.d,g.lo,g.v,p,g.v*1.1); nb=grad(g.b2,g.lo,g.v,p,g.v*2); S=lambda D:sample(D,g.lo,g.v,p)
  q=g.k; k1=S(g.b1)/(.030*q); k2=S(g.b2)/(.10*q); k3=S(g.b3)/(.30*q); mo=S(g.m); tone=S(g.t); ao=_ao(g.d,g.lo,g.v,p,n,R*q,K,ground)
  N=lambda a,b,c,s,o=3: nmap(p,a/q,b/q,c/q,sd+s,o)
  edge=ss(.06,.30,k1)*ss(-.3,.25,N(2.3,2.3,2.3,1.)+.25); wide=ss(.05,.26,k2); cav=ss(.04,.34,-k1); cav2=ss(.05,.34,-k2)
  f=nmap(grad(g.b1,g.lo,g.v,p,g.v*2),4.2,4.2,4.2,sd+5.,2)   # 同一个小面一个深浅：颜色跟着切面走，不是满脸噪点
  st=N(5.5,1.1,5.5,9.,3)*(1-np.abs(n[:,1])) + N(3.2,3.2,3.2,12.,3)*np.abs(n[:,1])   # 笔触：立面上竖着刷，平面上随手扫
  bed=N(.55,3.6,.55,15.,2)
  n1=grad(g.b1,g.lo,g.v,p,g.v*1.5); rel=n1-nb; pa=N(1.5,1.1,1.5,120.,3); pb=N(3.9,2.4,3.9,124.,2); sc=N(13.,1.9,13.,128.,2)*(1-np.abs(n[:,1]))
  v=.55+tone+.15*nb[:,1]+.13*np.clip(f*1.8,-.6,.6)+.20*(nb@np.array(nz(key)))+.05*st+.05*bed+.05*N(.5,.5,.5,20.,2)
  v=v+.40*np.clip(rel[:,1],-.20,.3)+.16*np.clip(rel[:,0]*-.6+rel[:,2]*.5,-.3,.3)   # 每片凿痕：朝上的半边亮、朝下的半边暗，阴影里也看得出起伏
  v=v+.075*(ss(-.035,.035,pa)-.5)+.045*(ss(-.04,.04,pb)-.5)+.045*ss(.17,.24,sc)-.050*ss(.17,.24,-sc)   # 一笔一笔有边的色块，不是糊成一片的渐变
  v=v+.36*edge+.26*wide*(.6+.8*ss(-.2,.2,pb))-.22*cav-.10*cav2-.36*(1-ss(.20,.85,ao)); v=v-.17*ss(1.1,.0,p[:,1]-foot+.4*pa)
  c=ramp(np.clip(v,0,1),ROCK)*np.array(tint)
  w=ss(.05,.45,N(.8,.8,.8,31.,3)); c=c*(1+w[:,None]*np.array([.10,.015,-.12]))   # 几处偏暖的水锈
  li=ss(.30,.42,N(2.6,2.6,2.6,44.,3)+.10*nb[:,1])*ss(.25,.6,v)*(1-cav); c=c*(1-.22*li[:,None])+.22*li[:,None]*np.array([.52,.52,.40])   # 地衣：很淡，几小片
  dirt=ss(.55,.0,p[:,1]-foot+.35*N(1.3,1.3,1.3,50.,2)); c=c*(1-dirt[:,None]*np.array([.30,.40,.52]))
  mt=.40+.34*nb[:,1]+.42*N(4.5,4.5,4.5,60.,3)+.45*N(16.,9.,16.,66.,2)+.26*k1-.42*(1-ss(.2,.85,ao))
  mk=ss(.14,.30,mo+.10*N(9.,9.,9.,70.,2)); mc=ramp(np.clip(mt,0,1),MOSS); c=c*(1-mk[:,None]*.97)+mc*mk[:,None]*.97
  halo=ss(.02,.16,mo)*(1-mk); c=c*(1-.35*halo[:,None])   # 苔边压一圈暗，看得出厚度
  tex=N(26.,14.,26.,80.,2)*mk*.35+N(14.,14.,14.,84.,2)*(1-mk)*.05   # 细法线：苔面毛一点，石面几乎不动
  e=np.array([.02,0,0],np.float32); G=np.stack([nmap(p+np.roll(e,a),26.,14.,26.,sd+80.,2)-nmap(p-np.roll(e,a),26.,14.,26.,sd+80.,2) for a in range(3)],-1); G2=np.stack([nmap(p+np.roll(e,a),6.,3.4,6.,sd+90.,3)-nmap(p-np.roll(e,a),6.,3.4,6.,sd+90.,3) for a in range(3)],-1)
  n2=n-G*(mk*.55)[:,None]-G2*((1-mk)*.45)[:,None]; n2/=np.maximum(np.linalg.norm(n2,axis=1,keepdims=True),1e-6)
  return np.clip(c,.004,.95),n2,ao,mk
