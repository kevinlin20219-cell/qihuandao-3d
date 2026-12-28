#!/usr/bin/env python3
"""石面细节贴图 hero_rock_d.webp（1024²，四边接得上，所有石头共用一张）：走近了才看得见的小凿面、细裂纹、笔触，和一簇一簇的青苔。
红绿 = 石面法线，蓝 = 石面深浅，透明通道 = 青苔高低。  python3 detail.py"""
import os,numpy as np,cv2; HERE=os.path.dirname(os.path.abspath(__file__)); SITE=os.path.join(HERE,'../../../site/models/hero_v1'); S=1024
from numba import njit
from math import floor
@njit(cache=True)
def hs(i,j,k): n=(i*374761393+j*668265263+k*1274126177)&0xffffffff; n=((n^(n>>13))*1103515245)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
@njit(cache=True)
def facets(S,n,sd,curv,tl):
  """一片片小平面，接缝是凸棱"""
  H=np.empty((S,S))
  for y in range(S):
    for x in range(S):
      u,v=(x+.5)/S*n,(y+.5)/S*n; i,j=int(floor(u)),int(floor(v)); m=9.
      for a in range(-3,4):
        for b in range(-3,4):
          p,q=(i+a)%n,(j+b)%n; e=u-(i+a+.5+.46*(2*hs(p,q,sd)-1)); f=v-(j+b+.5+.46*(2*hs(p,q,sd+1)-1)); h=curv*(e*e+f*f)+tl*(e*(2*hs(p,q,sd+2)-1)+f*(2*hs(p,q,sd+3)-1))+.30*hs(p,q,sd+4)
          if h<m: m=h
      H[y,x]=m
  return H
@njit(cache=True)
def vn(S,nx,ny,sd):
  """接得上边的平滑噪声 -1..1"""
  H=np.empty((S,S))
  for y in range(S):
    for x in range(S):
      u,v=(x+.5)/S*nx,(y+.5)/S*ny; i,j=int(floor(u)),int(floor(v)); a,b=u-i,v-j; a=a*a*(3-2*a); b=b*b*(3-2*b); g=lambda p,q:hs(p%nx,q%ny,sd)
      H[y,x]=2*((g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b)-1
  return H
def fb(nx,ny,sd,o=3): return sum(vn(S,nx*2**k,ny*2**k,sd+k*7)*.5**(k+1) for k in range(o))
nrm=lambda h:(h-h.mean())/h.std()
blur=lambda a,w:cv2.GaussianBlur(np.tile(a,(3,3)).astype(np.float32),(0,0),w)[S:2*S,S:2*S]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def cracks(r,n,w):
  """几道细裂纹，一段一段拐，带小岔"""
  M=np.zeros((S*3,S*3),np.uint8)
  def line(p,a,L,t):
    P=[p]
    while L>0: d=r.uniform(.03,.09)*S; a+=r.normal(0,.42); p=p+np.array([np.cos(a),np.sin(a)])*d; P.append(p); L-=d/S; 
    P=np.array(P)
    for i in range(len(P)-1):
      k=max(1,int(round(t*(1-i/len(P))+.6)))
      for ox in(0,S,2*S):
        for oy in(0,S,2*S): cv2.line(M,tuple(np.round((P[i]+[ox,oy])*8).astype(int).tolist()),tuple(np.round((P[i+1]+[ox,oy])*8).astype(int).tolist()),255,k,cv2.LINE_AA,3)
    return P,a
  for _ in range(n):
    P,a=line(r.uniform(0,S,2),r.uniform(0,6.28),r.uniform(.35,.8),w*r.uniform(.7,1.3))
    if len(P)>4: i=r.integers(1,len(P)-2); line(P[i],np.arctan2(*(P[i+1]-P[i])[::-1])+r.choice([-1,1])*r.uniform(.6,1.1),r.uniform(.12,.28),w*.6)
  return M[S:2*S,S:2*S]/255.
@njit(cache=True)
def planes(S,n,sd,tl,jt):
  """一片片斜面拼成的石面：返回高低、和离最近那道棱有多远（以格子为单位）"""
  H=np.empty((S,S)); D=np.empty((S,S))
  for y in range(S):
    for x in range(S):
      u,v=(x+.5)/S*n,(y+.5)/S*n; i,j=int(floor(u)),int(floor(v)); m=9.; m2=9.
      for a in range(-3,4):
        for b in range(-3,4):
          p,q=(i+a)%n,(j+b)%n; e=u-(i+a+.5+jt*(2*hs(p,q,sd)-1)); f=v-(j+b+.5+jt*(2*hs(p,q,sd+1)-1)); h=.17*(e*e+f*f)+tl*(e*(2*hs(p,q,sd+2)-1)+f*(2*hs(p,q,sd+3)-1))+.30*hs(p,q,sd+4)
          if h<m: m2=m; m=h
          elif h<m2: m2=h
      H[y,x]=m; D[y,x]=m2-m
  return H,D
def rock():
  """敲出来的石面：大斜面，棱上一线亮、背着光的一侧压暗，棱边崩掉一串小口；几道横着的断层；剩下的地方干净，只有细砂"""
  r=np.random.default_rng(12); Y,X=np.mgrid[0:S,0:S].astype(np.float32)
  def warp(a,k,sd,n=5): wx,wy=fb(n,n,sd)*S*k,fb(n,n,sd+40)*S*k; return cv2.remap(np.tile(a,(3,3)).astype(np.float32),(X+wx+S).astype(np.float32),(Y+wy+S).astype(np.float32),cv2.INTER_LINEAR)
  rough=lambda a,sd:warp(warp(a,.030,sd),.006,sd+3,22)
  Ha,Da=planes(S,4,1,.55,.46); Hb,Db=planes(S,9,11,.55,.46); Hc,Dc=planes(S,26,21,.6,.46); a,da=rough(Ha,300),rough(Da,300); b,db=rough(Hb,310),rough(Db,310); c,dc=warp(Hc,.004,320,20),warp(Dc,.004,320,20)
  mk=ss(.0,.30,fb(3,3,60)); ea=np.exp(-da/.030)*ss(-.35,.20,fb(6,6,66)); eb=np.exp(-db/.035)*mk; chip=ss(.30,.75,ea*1.15+eb*.55+.45*fb(9,9,70)-.05)   # 棱边才崩口
  st=np.zeros((S,S),np.float32)   # 横的断层：上层压着下层，层边一道暗
  for q,(y0,x0,L) in enumerate(((.16,.05,.62),(.47,.45,.70),(.80,.20,.55))):
    yy=(Y/S-y0-.035*fb(3,2,500+q)-.016*fb(14,3,510+q)-.006*fb(48,3,515+q,2)+.5)%1-.5; xx=(X/S-x0)%1; w=ss(0,.16,xx)*ss(L,L-.22,xx)*ss(-.45,.15,fb(9,3,518+q)); st+=w*np.where(yy>0,np.exp(-yy/.045),0)
  ck=.50*cracks(r,2,2.0)*ss(-.35,.1,fb(4,4,68)); cb=blur(ck,1.2)
  h=nrm(a)*1.25+nrm(b)*.62*(.35+.65*mk)+nrm(c)*.30*chip; h=blur(h,1.0)*.020*S-st*9.-blur(ck,1.2)*6.-blur(ck,5.)*3.; d=lambda q:((np.roll(q,-1,1)-np.roll(q,1,1))/2,(np.roll(q,-1,0)-np.roll(q,1,0))/2)
  gx,gy=d(h); lit=np.clip(d(blur(h,1.6))[1]*.95-d(blur(h,1.6))[0]*.55,-1.1,1.1); hi=blur(h,1.2)-blur(h,5.); gr=nrm(blur(np.random.default_rng(3).normal(size=(S,S)),.8)); pit=ss(1.7,2.6,nrm(blur(np.random.default_rng(8).normal(size=(S,S)),2.6)))*ss(-.05,.25,fb(5,5,90))
  L=.5+.34*np.clip(d(blur(nrm(a)*1.25+nrm(b)*.62*(.35+.65*mk),1.4))[1]*55.-d(blur(nrm(a)*1.25+nrm(b)*.62*(.35+.65*mk),1.4))[0]*38.,-.8,.8)+.10*lit+.030*np.clip(hi,-1.6,2.2)+.085*(ss(-.06,.06,fb(4,5,80))-.5)+.05*(ss(-.05,.05,fb(9,11,95))-.5)+.045*fb(24,28,97,3)+.020*gr-.16*pit-.34*np.clip(cb*1.5,0,1)-.16*np.clip(st,0,1)**2
  L=L-.6*blur(L,150.); L=(L-L.mean())/L.std(); L=.5+np.clip(L,-3.4,2.6)*.108; n=np.stack([-gx,gy,np.ones_like(gx)*1.2],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n,np.clip(L,0,1)
def moss():
  """细密的绒：先一垫一垫鼓起来，再长满很细很短的绒毛（不画一片片小叶，近看不像碎叶贴片）"""
  r=np.random.default_rng(5); pil=-nrm(np.sqrt(np.maximum(facets(S,9,501,1.,.10),0))); sm=-nrm(np.sqrt(np.maximum(facets(S,23,511,1.,.12),0))); base=.055*blur(pil,5.)+.085*blur(sm,2.)+.03*fb(5,5,500); V=base.astype(np.float32).copy(); N=70000; hh=np.sort(r.uniform(0,1,N)); G=blur(pil,9.); gy,gx=np.gradient(G)
  for k in range(N):
    x,y=r.uniform(0,S,2); ix0,iy0=int(x),int(y); L=r.uniform(6,13); w=r.uniform(1.3,2.3); a=np.arctan2(-gy[iy0,ix0],-gx[iy0,ix0])+r.normal(0,.75); n=int(L)+1; t=np.linspace(0,1,n*2); px=x+np.cos(a)*L*t; py=y+np.sin(a)*L*t; v=base[iy0,ix0]+.20*hh[k]-.20+.26*t+r.uniform(-.05,.05)
    for o in np.arange(-w/2,w/2+.01,.7): q=np.abs(o)<w/2*(1.15-t); V[((py+np.cos(a)*o)[q]).astype(int)%S,((px-np.sin(a)*o)[q]).astype(int)%S]=v[q]
  V=blur(V,.8); V=V-.6*blur(V,120.); V=(V-V.mean())/V.std(); return np.clip(.50+V*.155,0,1)
if __name__=='__main__':
  n,L=rock(); m=moss(); im=np.dstack([n[...,0]*.5+.5,n[...,1]*.5+.5,L,m]); u=(np.clip(im,0,1)*255+.5).astype(np.uint8)
  from PIL import Image; os.makedirs(SITE,exist_ok=True); Image.fromarray(u,'RGBA').save(SITE+'/hero_rock_d.webp',quality=84,alpha_quality=100,method=6,exact=True); print('细节贴图',os.path.getsize(SITE+'/hero_rock_d.webp')//1024,'KB 石面深浅',u[...,2].mean().round(1),u[...,2].std().round(1),'青苔',u[...,3].mean().round(1),u[...,3].std().round(1))
  cv2.imwrite('/tmp/det.jpg',np.hstack([np.tile(u[...,2],(2,2)),np.tile(u[...,3],(2,2))]))
