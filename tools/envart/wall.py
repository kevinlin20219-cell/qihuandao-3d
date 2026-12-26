#!/usr/bin/env python3
"""岩壁贴图 rockn.png（第 13 轮重做）：大大小小的岩面，有前有后、边角磨圆、缝里暗、上沿亮，层理断断续续，
和烘焙石块（rocks_hi.py）是同一种石头，石块之间露出来的坡面不再是一片光滑的褐色。
1024²，一格 9 米 × 7.2 米，四边可平铺。R = 横向坡度、G = 竖向坡度（行号越大越高）、B = 明暗。"""
import numpy as np, cv2, os
OUT=os.environ.get('OUT','/home/claude/w'); K=1024; MX,MY=9.,7.2
def pn(per,seed,oct=4,g=.55,n=K):
  r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1;t=0
  for k in range(oct):
    m=per*2**k; q=r.random((m,m)).astype(np.float32)*2-1; q=np.pad(q,3,mode='wrap'); s=n/m
    o+=a*cv2.warpAffine(q,np.float32([[s,0,-3*s+s/2],[0,s,-3*s+s/2]]),(n,n),flags=cv2.INTER_CUBIC); t+=a; a*=g
  return o/t*1.5
blur=lambda a,s:cv2.GaussianBlur(np.tile(a.astype(np.float32),(3,3)),(0,0),s)[K:2*K,K:2*K]
R=np.random.default_rng(417); yy,xx=np.mgrid[0:K,0:K].astype(np.float32)/K
U=(xx+pn(5,92,3)*.012+pn(26,93,2)*.0035)%1; V=(yy+pn(4,94,3)*.020+pn(22,95,2)*.0035)%1
# 不规则的石面：大块套小块，横向略长；每块自己歪一点、有前有后。块与块之间不是一圈黑边：缝有深有浅，很多地方只剩一道高低差
def cells(n_,sd,asp,wt):
  q=np.random.default_rng(sd); P=[]
  while len(P)<n_:
    c=q.random(2)
    if all(np.hypot(((c[0]-a+.5)%1-.5)/asp,((c[1]-b+.5)%1-.5)*asp)>.50/np.sqrt(n_) for a,b in P): P.append(tuple(c))
  best=np.full((K,K),9e9,np.float32); lab=np.zeros((K,K),np.int32); C=[]
  for i,(a,b) in enumerate(P):
    du=(U-a+.5)%1-.5; dv=(V-b+.5)%1-.5; th=q.normal(0,.28); x=du*np.cos(th)+dv*np.sin(th); y=dv*np.cos(th)-du*np.sin(th); as_=asp*q.uniform(.78,1.3)
    d=np.maximum(np.abs(x/as_),np.abs(y*as_))*.55+np.sqrt((x/as_)**2+(y*as_)**2)*.45-q.uniform(0,wt)/np.sqrt(n_); c=d<best; best=np.where(c,d,best); lab[c]=i; C.append((du,dv))
  return lab,C,q
def dist(lab):
  L=np.tile(lab,(3,3)); e=((L!=np.roll(L,1,0))|(L!=np.roll(L,1,1))).astype(np.uint8); return cv2.distanceTransform(1-e,cv2.DIST_L2,5)[K:2*K,K:2*K]*(MX/K)
H=np.zeros((K,K),np.float32); T=np.zeros((K,K),np.float32); n=1
for n_,sd,asp,wt,off,tl,tone,rr,dep in((13,417,1.45,.6,.62,.24,.060,.30,.085),(38,418,1.35,.6,.15,.17,.030,.15,.026)):
  lab,C,q=cells(n_,sd,asp,wt); n+=n_; Hc=np.zeros((K,K),np.float32)
  for i,(du,dv) in enumerate(C):
    m=lab==i; gx,gy=q.normal(0,tl),q.uniform(-1.7*tl,.25*tl); Hc[m]=(q.uniform(0,off)+du*MX*gx+dv*MY*gy)[m]; T[m]+=q.normal(0,tone)
  D=dist(lab); cut=np.clip(pn(9,sd+50,3)*1.3+.52,.06,1); r_=rr*(.45+.9*np.clip(pn(12,sd+51,2)+.5,0,1)); t=np.clip(D/r_,0,1)
  H+=blur(Hc,4.5 if n_<30 else 2.6)-dep*cut*(1-np.sqrt(np.clip(1-(1-t)**2,0,1)))
# 层理：横着断断续续的小台阶（上面一层往里收一点），跟着岩面走
ly=yy*MY+pn(4,75,3)*.34+H*.35; 
for y0,k in((.9,.12),(2.0,.08),(2.75,.14),(3.9,.09),(4.7,.13),(5.9,.08),(6.6,.11)):
  dd=(ly-y0+MY/2)%MY-MY/2; on=np.clip(pn(5,int(y0*100),2)*2.6+.35,0,1); H+=on*k*np.where(dd<0,np.exp(dd/.42),-np.exp(-dd/.30)*.55)*np.clip(np.abs(dd)/.02,0,1)
H+=.045*pn(7,72,4)+.014*pn(34,73,3)
# 少量长裂缝
crk=np.zeros((K,K),np.float32); q=np.random.default_rng(33)
for k in range(4):
  x,y=q.random()*K,q.random()*K; P=[(x,y)]
  for _ in range(int(q.integers(4,7))): x+=q.normal(0,30)+(16 if k%2 else -16); y+=q.uniform(30,66); P.append((x,y))
  for ox in(-K,0,K):
    for oy in(-K,0): c=np.zeros((K,K),np.float32); cv2.polylines(c,[np.array([(a+ox,b+oy) for a,b in P],np.int32)],False,1.,int(q.integers(3,6)),cv2.LINE_AA); crk=np.maximum(crk,c)
crk=blur(crk*np.clip(pn(7,66,2)*2.2+.9,0,1),1.6); H-=.028*crk
H=blur(H,1.5); W=np.pad(H,1,mode='wrap'); gu=(W[1:-1,2:]-W[1:-1,:-2])/2*K/MX; gv=(W[2:,1:-1]-W[:-2,1:-1])/2*K/MY
ao=np.clip((blur(H,6)-H)*2.4,0,1)*.35+np.clip((blur(H,26)-H)*2.6,0,1)*.65; hi=np.clip((H-blur(H,7))*3.0,0,.22)
B=np.clip(.60+T-.30*ao+hi*.8-.20*crk+.045*pn(40,98,2)+.05*pn(6,99,3),.30,1)
gu,gv=[.70*np.tanh(g/.70) for g in(gu,gv)]
u8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
cv2.imwrite(OUT+'/rockn.png',np.stack([u8(B),u8(np.clip(gv*.42,-1,1)*.5+.5),u8(np.clip(gu*.42,-1,1)*.5+.5)],-1))
nz=1/np.sqrt(1+gu**2+gv**2); l=np.array([.45,.62,.64]); li=np.clip((-gu*l[0]-gv*l[1]+l[2])*nz,0,1)
cv2.imwrite(OUT+'/rockn_prev.jpg',(np.clip(B*(.35+.9*li),0,1)*255).astype(np.uint8)[::-1]); print('石块',n-1,'坡度',np.percentile(np.abs(gu),[50,95]).round(2))
