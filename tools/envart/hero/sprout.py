#!/usr/bin/env python3
"""旅行幼苗的贴图 hero_sprout.webp（1024²）：左上陶土（左右能接）、左下盆里的土、右半一片叶子（A = 轮廓，叶柄朝下）。形状在 src/level/hero_sprout.ts 里算。"""
import cv2,numpy as np,os
from ground import fn as _fn
D=os.path.dirname(os.path.abspath(__file__))+'/../../../site/models/hero_v1/'; N=512; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
fn=lambda *a:cv2.resize(_fn(*a),(N,N),interpolation=cv2.INTER_AREA); y,x=np.mgrid[0:N,0:N].astype(np.float32)/N
def clay():  # 手拉的陶：一圈圈指痕、深浅火色、细砂眼、盆脚有返潮的白霜和泥印
  v=1-y; ring=np.zeros((N,N),np.float32); r=np.random.default_rng(2)
  for _ in range(26): c=r.uniform(.03,.97); w=r.uniform(.004,.013); ring+=r.uniform(-.09,.09)*np.exp(-((y-c+.006*np.sin(x*2*np.pi+c*9))/w)**2)
  tone=1+.10*fn(3,61,3)+.05*fn(14,62,2)+ring; c=np.dstack([.60*tone,.205*tone*(1+.03*fn(4,63,2)),.078*tone]); pit=ss(1.5,2.1,fn(100,64,1)*1.6)[...,None]; c*=1-.35*pit
  frost=(ss(.30,.02,v+.10*fn(5,65,3))*ss(-.3,.6,fn(9,66,3)))[...,None]; c=c*(1-.22*frost)+np.float32([.80,.66,.53])*.22*frost; mud=(ss(.9,1.5,fn(4,67,3)*1.5)*ss(.75,.35,v))[...,None]; return c*(1-.5*mud)+np.float32([.34,.20,.12])*.5*mud
def soil():
  h=fn(26,71,4); b=ss(.1,1.2,fn(13,72,2)); c=(.105*(1+.36*h)+.03*b)[...,None]*np.float32([1.12,.76,.50]); p=ss(1.5,1.7,fn(60,73,1)*1.6)[...,None]; return c*(1-p)+np.float32([.30,.25,.19])*p
def leaf():  # 512×1024：底色三档、主脉两边的肉一块块鼓起来、边上浅
  H=1024; Y,X=np.mgrid[0:H,0:N].astype(np.float32); t=1-(Y+.5)/H; u=(X+.5)/N*2-1; ser=.022*np.abs(((t*13)%1)-.35); w=np.where(t<.10,.035+.06*ss(.06,.10,t),.93*np.sin(np.pi*np.clip((t-.085)/.915,0,1)**.72)**.80-ser)+.0; w=np.clip(w,.03*(t<.12),1); a=ss(0,.02,w-np.abs(u))
  side=np.abs(u); k=(t-.10-side*.24-side**2*.05); vein=np.abs((k*8.2)%1-.5)*2; on=ss(.02,.06,side)*ss(.10,.16,t); vl=ss(.86,.985,vein)*on*(1-.45*side/np.maximum(w,.05)); mid=ss(.030*(1.25-t),.012*(1.25-t),side); puff=(1-vein**3)*on
  g=1+.10*np.resize(fn(5,81,3),(H,N))*.6; base=np.dstack([np.full((H,N),.165),np.full((H,N),.42),np.full((H,N),.070)]).astype(np.float32)*g[...,None]; base*=(.84+.24*puff)[...,None]; tip=ss(.35,1.,t)[...,None]; base=base*(1-.35*tip)+np.float32([.36,.60,.14])*.35*tip; edge=ss(.10,.0,w-side)[...,None]; base=base*(1-.45*edge)+np.float32([.44,.66,.20])*.45*edge
  V=np.float32([.56,.74,.32]); base=base*(1-.42*vl[...,None])+V*.42*vl[...,None]; base*=(1-.22*ss(.72,.84,vein)*(1-vl)*on)[...,None]; base=base*(1-.85*mid[...,None])+V*1.04*.85*mid[...,None]; return np.dstack([base,a])
O=np.ones((1024,1024,4),np.float32); O[:N,:N,:3]=clay(); O[N:,:N,:3]=soil(); L=leaf(); O[:,N:]=L; c=L[...,3:]; s=cv2.GaussianBlur(L[...,:3]*c,(0,0),14)/np.maximum(cv2.GaussianBlur(np.repeat(c,3,2),(0,0),14),1e-3); O[:,N:,:3]=np.where(c>.5,L[...,:3],s)
q=np.clip(O[...,:3],0,1); q=np.where(q<.0031308,q*12.92,1.055*q**(1/2.4)-.055); cv2.imwrite(D+'hero_sprout.webp',(np.dstack([q[...,::-1],O[...,3]])*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]); print(os.path.getsize(D+'hero_sprout.webp')//1024,'KB'); cv2.imwrite('/tmp/pp.png',(np.dstack([(q*(.3+.7*O[...,3:]))[...,::-1]])*255).astype(np.uint8))
