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
def rock():
  r=np.random.default_rng(12); wx,wy=fb(4,4,300)*S*.035,fb(4,4,340)*S*.035; Y,X=np.mgrid[0:S,0:S].astype(np.float32); wrap=lambda a:cv2.remap(np.tile(a,(3,3)).astype(np.float32),(X+wx+S).astype(np.float32),(Y+wy+S).astype(np.float32),cv2.INTER_LINEAR)
  a=wrap(facets(S,4,1,.17,.55)); b=wrap(facets(S,9,11,.17,.55)); c=wrap(facets(S,19,21,.17,.55)); mk=ss(-.10,.25,fb(3,3,60)); mc=ss(.05,.30,fb(5,5,64)); ck=.62*cracks(r,2,2.6)*ss(-.35,.1,fb(4,4,68)); cb=blur(ck,1.4)
  h=nrm(a)*1.+nrm(b)*.26*(.15+.85*mk)+nrm(c)*.05*mc; h=blur(h,1.3)*.018*S-blur(ck,1.4)*5.-blur(ck,5.)*4.; d=lambda q:((np.roll(q,-1,1)-np.roll(q,1,1))/2,(np.roll(q,-1,0)-np.roll(q,1,0))/2)
  gx,gy=d(h); hb=blur(h,7.); lap=(h-blur(h,3.))*.55; gX,gY=d(blur(h,2.5)); lit=np.clip(gY*.9-gX*.45,-1.2,1.2)   # 上边亮、下边暗
  st=fb(9,46,130,3)*ss(-.15,.30,fb(5,5,140))+.8*fb(40,10,150,3)*ss(-.05,.35,fb(6,6,160)); gr=nrm(blur(np.random.default_rng(3).normal(size=(S,S)),.9))   # 清楚的笔触（横的一片、竖的一片）和砂面
  L=.5+.24*lit+.075*np.clip(lap,-.9,.8)+.018*np.clip(h-hb,-3,3)-.30*np.clip(cb*1.5,0,1)
  L+=.055*(ss(-.05,.05,fb(5,7,80))-.5)+.045*(ss(-.04,.04,fb(11,13,90))-.5)+.05*fb(26,30,95,2); chip=wrap(facets(S,34,31,.20,.60)); cg=d(blur(nrm(chip),1.)); L+=ss(.12,.34,fb(6,6,70))*np.clip(cg[1]*.9-cg[0]*.5,-.09,.09)*1.3
  L+=.13*st+.034*gr; L=L-.65*blur(L,150.); L=.5+(L-L.mean())*1.9; n=np.stack([-gx,gy,np.ones_like(gx)*1.35],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n,np.clip(L,0,1)
def moss():
  """细密的绒：先一垫一垫鼓起来，再长满很细很短的绒毛（不画一片片小叶，近看不像碎叶贴片）"""
  r=np.random.default_rng(5); pil=-nrm(np.sqrt(np.maximum(facets(S,9,501,1.,.10),0))); sm=-nrm(np.sqrt(np.maximum(facets(S,23,511,1.,.12),0))); base=.055*blur(pil,5.)+.085*blur(sm,2.)+.03*fb(5,5,500); V=base.astype(np.float32).copy(); N=70000; hh=np.sort(r.uniform(0,1,N)); G=blur(pil,9.); gy,gx=np.gradient(G)
  for k in range(N):
    x,y=r.uniform(0,S,2); ix0,iy0=int(x),int(y); L=r.uniform(6,13); w=r.uniform(1.3,2.3); a=np.arctan2(-1.-22*gy[iy0,ix0],-22*gx[iy0,ix0])+r.normal(0,.55); n=int(L)+1; t=np.linspace(0,1,n*2); px=x+np.cos(a)*L*t; py=y+np.sin(a)*L*t; v=base[iy0,ix0]+.20*hh[k]-.20+.26*t+r.uniform(-.05,.05)
    for o in np.arange(-w/2,w/2+.01,.7): q=np.abs(o)<w/2*(1.15-t); V[((py+np.cos(a)*o)[q]).astype(int)%S,((px-np.sin(a)*o)[q]).astype(int)%S]=v[q]
  V=blur(V,.8); V=V-.6*blur(V,120.); V=(V-V.mean())/V.std(); return np.clip(.50+V*.155,0,1)
if __name__=='__main__':
  n,L=rock(); m=moss(); im=np.dstack([n[...,0]*.5+.5,n[...,1]*.5+.5,L,m]); u=(np.clip(im,0,1)*255+.5).astype(np.uint8)
  from PIL import Image; os.makedirs(SITE,exist_ok=True); Image.fromarray(u,'RGBA').save(SITE+'/hero_rock_d.webp',quality=84,alpha_quality=80,method=6,exact=True); print('细节贴图',os.path.getsize(SITE+'/hero_rock_d.webp')//1024,'KB 石面深浅',u[...,2].mean().round(1),u[...,2].std().round(1),'青苔',u[...,3].mean().round(1),u[...,3].std().round(1))
  cv2.imwrite('/tmp/det.jpg',np.hstack([np.tile(u[...,2],(2,2)),np.tile(u[...,3],(2,2))]))
