#!/usr/bin/env python3
"""手绘的水图 hero_water.webp（1024²，四边能接）：R = 往下落的水丝（竖着用），G = 花边一样的白沫（数越大越先出现，拿白沫多少当门槛），B = 一团团翻起来的沫（圆鼓鼓的高低）。
用法：python3 water.py [预览.jpg]"""
import cv2,numpy as np,os,sys
from scipy.spatial import cKDTree
from ground import fn as _fn,warp as _warp,S as GS
D=os.path.dirname(os.path.abspath(__file__))+'/../../../site/models/hero_v1/'; S=1024
fn=lambda *a:cv2.resize(_fn(*a),(S,S),interpolation=cv2.INTER_AREA); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def blur(a,s): p=int(s*4)+2; return cv2.GaussianBlur(cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_WRAP),(0,0),s)[p:-p,p:-p]
def warp(a,dx,dy): y,x=np.mgrid[0:S,0:S].astype(np.float32); return cv2.remap(cv2.copyMakeBorder(a,0,1,0,1,cv2.BORDER_WRAP),np.mod(x+dx.astype(np.float32),S),np.mod(y+dy.astype(np.float32),S),cv2.INTER_LINEAR)
def cell(n,seed,jit=1.):  # 最近、第二近的点有多远（四边能接）
  r=np.random.default_rng(seed); P=r.uniform(0,S,(n,2)); y,x=np.mgrid[0:S,0:S]; d,_=cKDTree(P,boxsize=S).query(np.stack([x.ravel()+.5,y.ravel()+.5],-1)%S,k=2,workers=-1); k=np.sqrt(S*S/n); return (d[:,0]/k).reshape(S,S).astype(np.float32),(d[:,1]/k).reshape(S,S).astype(np.float32)
def strands():  # 一缕缕：两头尖、中间宽，粗的少细的多，几缕聚成一股
  r=np.random.default_rng(3); o=np.zeros((S,S),np.float32); y=np.arange(S)
  hub=r.uniform(0,S,9)
  def one(cx,y0,L,w,v):
    k=np.arange(int(L)); t=(k+.5)/L; ww=w*np.sin(np.pi*t**.62)**.8; xx=cx+3.5*np.sin(t*4+cx)*w**.3; yy=((y0+k)%S).astype(int)
    for dx in range(-int(w)-3,int(w)+4):
      X=np.floor(xx+dx).astype(int); a=np.clip(ww-np.abs(X+.5-xx)+.5,0,1)*v*(1-.30*np.clip(np.abs(X+.5-xx)/np.maximum(ww,.5),0,1)**2); X%=S; o[yy,X]=np.maximum(o[yy,X],a)
  for _ in range(46): one(r.choice(hub)+r.normal(0,26),r.uniform(0,S),r.uniform(.35,.8)*S,r.uniform(9,24),r.uniform(.42,.62))
  for _ in range(230): one(r.choice(hub)+r.normal(0,44),r.uniform(0,S),r.uniform(.18,.6)*S,r.uniform(2.5,8),r.uniform(.6,.85))
  for _ in range(420): one(r.uniform(0,S),r.uniform(0,S),r.uniform(.08,.34)*S,r.uniform(1.,2.6),r.uniform(.75,1.))
  return np.clip(.10+.9*blur(o,1.0),0,1)
def lace():  # 白沫：大大小小的泡破了连成网，网眼有大有小，线有粗有细
  w1,w2=fn(5,11,3),fn(5,12,3); w3,w4=fn(17,13,2),fn(17,14,2); w=lambda a,k:warp(a,w1*k+w3*k*.28,w2*k+w4*k*.28); a1,a2=cell(70,21); b1,b2=cell(330,22); c1,c2=cell(1500,23)
  A=1-ss(0,.42,w(a2-a1,34)); B=1-ss(0,.50,w(b2-b1,20)); C=1-ss(0,.60,w(c2-c1,8)); m=.5+.5*np.tanh(fn(4,31,3)*1.4); o=np.maximum(A,B*(.30+.55*m)); o=np.maximum(o*.96,C*(.18+.5*m*A)); o=o*.80+.20*m; r=np.argsort(np.argsort(o.ravel())).reshape(S,S)/(S*S); return (.35*o/o.max()+.65*r).astype(np.float32)
def puffs():
  r=np.random.default_rng(41); o=np.zeros((S,S),np.float32); y,x=np.mgrid[0:S,0:S].astype(np.float32)
  for n,lo,hi in((26,70,120),(110,34,66),(420,12,30)):
    for _ in range(n):
      cx,cy=r.uniform(0,S,2); R=r.uniform(lo,hi); k=int(R)+1; Y,X=np.mgrid[-k:k+1,-k:k+1]; h=np.sqrt(np.clip(1-(X*X+Y*Y)/R/R,0,1))*R/120+.22*(R<67)+.16*(R<31); ix=(int(cx)+X)%S; iy=(int(cy)+Y)%S; q=X*X+Y*Y<R*R; o[iy[q],ix[q]]=np.maximum(o[iy[q],ix[q]],h[q])
  o=blur(o,2.2); return np.clip(o/np.percentile(o,99.5),0,1)
R,G,B=strands(),lace(),puffs(); im=(np.dstack([B,G,R])*255+.5).astype(np.uint8); cv2.imwrite(D+'hero_water.webp',im,[cv2.IMWRITE_WEBP_QUALITY,84]); print('hero_water',os.path.getsize(D+'hero_water.webp')//1024,'KB')
if len(sys.argv)>1: t=lambda q:(ss(q-.1,q+.1,G)*255).astype(np.uint8); cv2.imwrite(sys.argv[1],np.vstack([np.hstack([(a*255).astype(np.uint8)for a in(R,G,B)]),np.hstack([t(.85),t(.6),t(.35)])]))
