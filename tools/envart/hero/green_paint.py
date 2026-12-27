#!/usr/bin/env python3
"""柳树单独一张 hero_willow.webp；睡莲叶画进 hero_low.webp 的空格子（别的格子一个像素不动）。存法同 hero_low：R 明暗、G 每片叶子的随机数、B 叶脉，A 透明。
睡莲叶 896,768 128×128（叶心在正中，缺口朝右）。用法：python3 green_paint.py"""
import os,numpy as np,cv2; from PIL import Image
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/models/hero_v1/hero_low.webp'); K=6
def poly(im,P,c): cv2.fillPoly(im,[np.round(np.asarray(P)*16).astype(np.int32)],c,cv2.LINE_AA,4)
def leaf(im,p,a,L,w,rnd,sh):
  """柳叶：细长、两头尖，中间一条脉，一半亮一半暗，叶根暗"""
  t=np.linspace(0,1,15); hw=w*np.sin(np.pi*t**.75)**.9; d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]]); cv=.10*L*t*t; C=p+t[:,None]*L*d+cv[:,None]*n; A=C+hw[:,None]*n; B=C-hw[:,None]*n
  for i in range(14):
    k=sh*(.42+.58*min(1,t[i]*2.6)); poly(im,[C[i],C[i+1],A[i+1],A[i]],(k*250,rnd,40*k,255)); poly(im,[C[i],C[i+1],B[i+1],B[i]],(k*190,rnd,10,255))
  for i in range(1,12): cv2.line(im,tuple((C[i]*16).astype(int)),tuple((C[i+1]*16).astype(int)),(sh*255,rnd,190*sh,255),max(1,int(w*.16)),cv2.LINE_AA,4)
def fill(c):
  """透明处的颜色往外抹开，缩小以后边上不发黑"""
  a=c[...,3:]; o=c[...,:3].copy(); k=(a[...,0]>8).astype(np.float32); q=o*k[...,None]; w=k.copy()
  for s in(2,5,12,30): g=cv2.GaussianBlur(k,(0,0),s); f=cv2.GaussianBlur(o*k[...,None],(0,0),s); q+=f*1e-2**(1+s/30); w+=g*1e-2**(1+s/30)
  return np.dstack([np.where(a>8,o,q/np.maximum(w,1e-9)[...,None]),a])
def twig(im,r,p,d,L,k,gy,lw,ll,sp,sh):
  """一根小枝：从 p 往 d 去，慢慢被重力拉下来；两边错开长细叶。k = 放大倍数"""
  P=[np.array(p,float)]; d=np.array(d,float)/np.hypot(*d); n=max(4,int(L/6)); D=[d]
  for i in range(n): d=d+[0,gy*6/L]; d=d/np.hypot(*d); P.append(P[-1]+d*L/n); D.append(d)
  for i in range(n): cv2.line(im,tuple((P[i]*k).astype(int)),tuple((P[i+1]*k).astype(int)),(sh*125,95,0,255),max(1,int(k*lw*.45*(1-.6*i/n))),cv2.LINE_AA)
  acc=0.; sd=1
  for i in range(n):
    acc+=L/n
    while acc>=sp: acc-=sp; sd=-sd; a=np.arctan2(D[i][1],D[i][0])+sd*r.uniform(.16,.62); e=1-.35*i/n; leaf(im,P[i]*k,a,k*ll*r.uniform(.75,1.2)*e,k*lw*r.uniform(.8,1.15)*e,float(r.uniform(15,250)),sh*r.uniform(.80,1.12))
  leaf(im,P[-1]*k,np.arctan2(D[-1][1],D[-1][0]),k*ll*.8,k*lw*.8,float(r.uniform(15,250)),sh)
def willow():
  """hero_willow.webp 1024×512：左 512×512 一团往外伸、往下垂的枝叶；右边两张 256×512 的帘子，每张十来根细柳条"""
  r=np.random.default_rng(12); k=3; a=np.zeros((512*k,512*k,4),np.float32)
  for ly,(n,sh) in enumerate(((26,.40),(26,.66),(22,1.0))):   # 从上往下一层盖一层，枝都往外下方倒，没有一个中心
    Q=[]
    for i in range(n): t=r.uniform(0,6.28); q=np.sqrt(r.random()); Q.append((256+np.cos(t)*158*q,190+np.sin(t)*122*q))
    for x,y in sorted(Q,key=lambda p:-p[1]): dx=(x-256)/158; twig(a,r,[x,y],[dx*1.1+r.normal(0,.35),.25+.5*(y-190)/122+r.normal(0,.2)],r.uniform(95,165),k,r.uniform(1.0,2.0),5.4,46,11.,sh*r.uniform(.88,1.05))
  out=[cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA)]
  for v in range(2):
    c=np.zeros((512*k,256*k,4),np.float32); m=12; xs=np.linspace(12,244,m)+r.normal(0,5,m)
    for ly in(0,1):
      for j in r.permutation(m)[:m if ly else m-4]: x=np.clip(xs[j]+(9 if ly==0 else 0),8,248); L=512*r.uniform(.58,.90); twig(c,r,[x,r.uniform(-8,95)],[r.normal(0,.05),1],L,k,.5,2.1,24,8.0,.95 if ly else .58)
    out.append(cv2.resize(c,(256,512),interpolation=cv2.INTER_AREA))
  im=np.clip(np.round(fill(np.hstack(out).astype(np.float32))),0,255).astype(np.uint8); f=F.replace('hero_low','hero_willow'); Image.fromarray(im,'RGBA').save(f,quality=72,alpha_quality=80,method=6,exact=True); print('hero_willow',os.path.getsize(f)//1024,'KB'); cv2.imwrite('/tmp/willow.png',np.where(im[...,3:]>107,im[...,:3],255)[...,::-1])
def pad():
  """睡莲叶：圆叶一道缺口，十几条脉从叶心放射、梢上分叉，边上一圈卷起的亮边"""
  S=128*K; y,x=np.mgrid[0:S,0:S].astype(np.float32); X,Y=(x+.5)/S*2-1,(y+.5)/S*2-1; R=np.hypot(X,Y); A=np.arctan2(Y,X); rim=.955+.012*np.sin(A*9+1)+.010*np.sin(A*17); ins=(R<rim)&~((np.abs(A)<.17+.10*R)&(R>.06)); n=17; f=((A+np.pi)/(2*np.pi)*n)%1-.5
  v=np.exp(-(f*2*np.pi/n*R/.016)**2)*np.clip(1.15-R,0,1); g=((A+np.pi)/(2*np.pi)*n*2)%1-.5; v=np.maximum(v,.6*np.exp(-(g*np.pi/n*R/.011)**2)*(R>.55)*np.clip(1.1-R,0,1)); mot=cv2.GaussianBlur(np.random.default_rng(4).normal(size=(S,S)).astype(np.float32),(0,0),S/14); mot/=mot.std()
  L=.66+.16*R+.05*mot-.16*np.exp(-(R/.16)**2)+.10*np.abs(f)*2*R; L=np.where(R>rim-.055,L+.22,L); L=np.where((R>rim-.10)&(R<=rim-.055),L-.18,L); o=np.dstack([np.clip(L,0,1)*255,np.clip(.5+.16*mot,0,1)*255,np.clip(v,0,1)*165,ins*255.]).astype(np.float32); o[~ins,:3]=(150,128,0); return cv2.resize(o,(128,128),interpolation=cv2.INTER_AREA)
def put(im,c,x,y):
  a=c[...,3:]; 
  if a.min()<250:  # 透明处的颜色往外抹开，缩小以后边上不发黑
    k=(a>8).astype(np.float32); q=c[...,:3]*k; w=k.copy()
    for s in(1,2,4,8): q+=cv2.GaussianBlur(q,(0,0),s)*.02; w+=cv2.GaussianBlur(w,(0,0),s)[...,None]*.02 if w.ndim==2 or w.shape[-1]!=1 else cv2.GaussianBlur(w[...,0],(0,0),s)[...,None]*.02
    c=np.dstack([np.where(a>8,c[...,:3],q/np.maximum(w,1e-6)),a])
  im[y:y+c.shape[0],x:x+c.shape[1]]=np.clip(np.round(c),0,255).astype(np.uint8)
if __name__=='__main__':
  willow()
  im=np.array(Image.open(F).convert('RGBA')); put(im,pad(),896,768); Image.fromarray(im,'RGBA').save(F,quality=90,alpha_quality=95,method=6,exact=True); print('hero_low',os.path.getsize(F)//1024,'KB')
  a=im[...,3:]>100; cv2.imwrite('/tmp/green.jpg',cv2.resize((im[768:,512:,:3][...,::-1]*a[768:,512:]),None,fx=2.5,fy=2.5))
