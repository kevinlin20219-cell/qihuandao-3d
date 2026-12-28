#!/usr/bin/env python3
"""手绘地面三张（可平铺，1024²）：hero_path 踩实的土路、hero_turf 草皮、hero_grav 卵石滩。法线不另存图，在 src/level/hero_ground.ts 里由高低算。
RGB = 颜色比例（线性平均 0.25，乘回 4 就是「比平均亮多少、偏什么色」），颜色由各章自己给，白天、夜里、雪地都能用；A = 高低，用来做草土交界和法线。
用法：python3 ground.py [预览.jpg]。全部是一笔一笔画出来的：先大块干湿，再石子、草叶，最后按高低压暗缝、提亮棱。"""
import cv2,numpy as np,os,sys
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/../../../site/models/hero_v1/'; S=2048
def fn(freq,seed,oct=4,gain=.5):  # 可平铺的起伏，平均 0、大约 ±1
  r=np.random.default_rng(seed); o=np.zeros((S,S),np.float32); a=1.
  for i in range(oct):
    n=freq*2**i
    if n>S//2: break
    g=r.standard_normal((n,n)).astype(np.float32); g=np.pad(g,3,mode='wrap'); k=S/n; M=np.float32([[k,0,-3*k+k/2],[0,k,-3*k+k/2]]); o+=a*cv2.warpAffine(g,M,(S,S),flags=cv2.INTER_CUBIC); a*=gain
  o-=o.mean(); return o/o.std()/1.6
def blur(a,s): p=int(s*4)+2; return cv2.GaussianBlur(cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_WRAP),(0,0),s)[p:-p,p:-p]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def warp(a,dx,dy): y,x=np.mgrid[0:S,0:S].astype(np.float32); return cv2.remap(cv2.copyMakeBorder(a,0,1,0,1,cv2.BORDER_WRAP),np.mod(x+dx.astype(np.float32),S),np.mod(y+dy.astype(np.float32),S),cv2.INTER_LINEAR)
def dabs(seed,n,L,W,amp,ang=None):  # 一笔笔宽刷子：同一笔里颜色一样，边上软，叠着画
  r=np.random.default_rng(seed); o=np.zeros((S,S),np.float32)
  for i in range(n):
    x,y=r.uniform(0,S,2); l=L*r.uniform(.6,1.4); w=W*r.uniform(.6,1.4); a=np.degrees((ang or 0)+r.normal(0,.55)) if ang is not None else r.uniform(0,180); v=float(r.normal(0,1))
    for ox in(-S,0,S):
      for oy in(-S,0,S):
        if -l<x+ox<S+l and -l<y+oy<S+l: cv2.ellipse(o,(int(x+ox),int(y+oy)),(int(l),int(w)),a,0,360,v,-1)
  return blur(o,2.2)*amp
def stone(r,rad,flat,seedr):  # 一颗石子：不圆的多边形，几个磨过的面，顶上平；返回小图（高 0–1、面的明暗、遮罩）
  k=int(rad*2.6)+6; y,x=np.mgrid[-k:k+1,-k:k+1].astype(np.float32); e=r.uniform(.62,.95); a=r.uniform(0,np.pi); u=(x*np.cos(a)+y*np.sin(a))/rad; v=(-x*np.sin(a)+y*np.cos(a))/rad/e
  n=r.integers(6,9); th=np.sort(r.uniform(0,2*np.pi,n)); d=np.full(x.shape,-9.,np.float32); F=np.zeros(x.shape,np.float32); T=[]
  for t in np.linspace(0,2*np.pi,n,endpoint=False)+r.uniform(-.28,.28,n): T.append(u*np.cos(t)+v*np.sin(t)-r.uniform(.80,1.0))
  T=np.stack(T); m=8.; d=np.log(np.exp(T*m).sum(0))/m-.04; h=1-np.clip(1+d,0,1)**r.uniform(3.2,5.); h*=(d<0); tilt=(u*r.normal(0,.16)+v*r.normal(0,.16)); h=np.clip(np.minimum(h*1.12,flat+tilt)/flat,0,1.1) if flat<1 else h
  return k,h.astype(np.float32),ss(0,-1.6/rad,d)
def put(Hm,Id,Mk,x,y,k,h,m,z,idv,base):
  for ox in(-S,0,S):
    for oy in(-S,0,S):
      X,Y=int(x)+ox,int(y)+oy; x0,y0,x1,y1=max(X-k,0),max(Y-k,0),min(X+k+1,S),min(Y+k+1,S)
      if x0>=x1 or y0>=y1: continue
      sl=np.s_[y0:y1,x0:x1]; q=np.s_[y0-Y+k:y1-Y+k,x0-X+k:x1-X+k]; hh=base+h[q]*z; t=(hh>Hm[sl])*m[q]; Hm[sl]=Hm[sl]*(1-t)+hh*t; Id[sl]=np.where(t[...,None]>.5,idv,Id[sl]); Mk[sl]=np.maximum(Mk[sl]*(1-t),t)
def out(name,rgb,h,q=88):
  rgb=rgb/rgb.reshape(-1,3).mean(0)*.25; c=cv2.resize(rgb.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA); c=np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-6,1)**(1/2.4)-.055); h=cv2.resize(h.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA); lo,hi=np.percentile(h,[.3,99.7]); h=np.clip((h-lo)/(hi-lo),0,1)
  a=(np.dstack([c[...,::-1],h])*255+.5).clip(0,255).astype(np.uint8); cv2.imwrite(D+name+'.webp',a,[cv2.IMWRITE_WEBP_QUALITY,q]); print(name,os.path.getsize(D+name+'.webp')//1024,'KB'); return c,h
def cav(h,s): return blur(h,s)-h
def path():  # 一张盖 4 米：硬土壳、磨亮的走道、半埋的扁石、一窝窝小石子
  r=np.random.default_rng(11); w1,w2=fn(4,1),fn(5,2); big=fn(3,3,3); h=.5+.10*big+.045*warp(fn(9,4,3),w1*60,w2*60)
  crust=warp(fn(7,5,4,.55),w1*50,w2*50); pl=ss(-.45,.25,crust); h+=.026*pl  # 结成壳的一层，边上翘
  edge=ss(.10,.0,np.abs(crust+.03)); lum=1+.10*big+.10*pl+.022*edge+.085*blur(dabs(6,900,70,26,.8),9)*1.6+.05*blur(dabs(7,2600,30,11,.8),4)*1.4+.045*fn(120,8,2)+.050*fn(330,18,1)-.10*ss(1.15,1.6,fn(150,19,1)*1.6)+.08*ss(1.2,1.7,fn(190,20,1)*1.6)
  warm=.5+.5*np.tanh(warp(fn(4,9,3),w2*40,w1*40)*1.3); col=np.dstack([lum*(1+.055*(warm-.5)),lum*(1-.0*(warm-.5)),lum*(1-.22*(warm-.5))])
  Hs=h.copy(); H0=h.copy(); Id=np.zeros((S,S,3),np.float32); Mk=np.zeros((S,S),np.float32); cl=fn(3,21,3); bed=blur(h,14)
  def many(n,lo,hi,th,z,fl):
    k=0
    while k<n:
      x,y=r.uniform(0,S,2)
      if cl[int(y),int(x)]<th+r.normal(0,.22): 
        if r.random()>.05: continue
      k+=1; rad=lo*(hi/lo)**(r.random()**2.0); K,hh,m=stone(r,rad,fl,r); v=1.52+r.normal(0,.16); c=r.choice(4,p=[.42,.28,.2,.1]); tint=[(.98,1.02,1.10),(1.08,.98,.84),(.86,.98,1.20),(.72,.76,.86)][c]; put(Hs,Id,Mk,x,y,K,hh,m,z*(rad/hi)**.6,np.float32(tint)*v,bed[int(y),int(x)]-.012)
  many(420,4.5,9,.0,.030,1.); many(300,9,19,-.18,.070,1.); many(46,19,31,-.30,.100,1.)   # 石子是鼓的（flat=1 圆顶），一窝一窝的，中间留出干净的硬土；再大近看就糊了
  g=fn(60,12,3); sm=Id*(1+.10*g+.07*dabs(13,3000,22,8,.9))[...,None]*(1+.55*np.clip(Hs-blur(Hs,9),-.1,.1)*4)[...,None]; dust=ss(.75,.2,(Hs-bed)/.10)*.22
  col=col*(1-Mk[...,None])+(sm*(1-dust[...,None])+col*dust[...,None])*Mk[...,None]
  c1=np.clip(cav(H0,5)*9,-.35,.75); c2=np.clip(cav(H0,22)*4.5,-.3,.6); ld=blur(H0-np.roll(H0,(7,-5),(0,1)),1.6); sh=(1+np.clip(ld*9,-.38,.30))*(1-.20*np.clip(c1,0,1)+.22*np.clip(-c1,0,1))*(1-.34*np.clip(c2,0,1)+.2*np.clip(-c2,0,1)); dome=blur(np.where(Mk>.3,Hs-bed,0),2.5); dm=dome/(blur(np.float32(Mk>.3),2.5)*.075+1e-3); sh=sh*(1-Mk)+Mk*np.clip(.74+.42*np.clip(dm,0,1.1),.6,1.22); lo_=np.roll(blur(Mk,3.2),(6,-4),(0,1))*(1-Mk); col=col*sh[...,None]*(1-.26*lo_[...,None])   # 顶上亮、边上往下暗；只有背光那一侧有一小片影子，不描一整圈
  return out('hero_path',np.clip(col,.12,3.4),Hs)
def turf():  # 一张盖 2.4 米：一丛丛短草，外面往下倒、中间立着；丛和丛之间露暗底，夹几片三叶草
  r=np.random.default_rng(31); h=np.full((S,S),.0,np.float32); big=fn(4,32,3); L=np.full((S,S,3),.30,np.float32)*np.float32([.92,.95,.85]); L*=(1+.18*fn(30,33,3))[...,None]; HH=h; dirn=fn(3,34,2)*1.5+.6
  T=[(x+r.uniform(-38,38),y+r.uniform(-38,38)) for x in range(0,S,82) for y in range(0,S,82)]; B=[]
  for i,(x,y) in enumerate(T):
    v=big[int(y)%S,int(x)%S]; R=r.uniform(62,104)*(1+.12*v); tone=1+.09*v+r.normal(0,.08); da=float(dirn[int(y)%S,int(x)%S])+r.normal(0,.35); hue=r.normal(0,.6)
    for k in range(int(30+6*v)):
      a=r.uniform(0,2*np.pi); d=R*np.sqrt(r.random())*.55; B.append((d+r.uniform(0,10),x+np.cos(a)*d,y+np.sin(a)*d,np.arctan2(np.sin(a)*.42+np.sin(da),np.cos(a)*.42+np.cos(da))+r.normal(0,.42),R*r.uniform(.55,1.15),r.uniform(6.5,12.5),tone*(1+r.normal(0,.12)),hue+r.normal(0,.35),d/R))
  B.sort(key=lambda b:-b[0]+r.uniform(0,34))  # 外圈先画，中间的压在上面
  for _,x,y,a,l,w,t,hu,dr in B:
    b=r.normal(0,.5); n=5; P=[]; ang=a; px,py=x,y
    for j in range(n+1): P.append((px,py,ang)); ang+=b/n; px+=np.cos(ang)*l/n; py+=np.sin(ang)*l/n
    for ox in(-S,0,S):
      if not -110<x+ox<S+110: continue
      for oy in(-S,0,S):
        if not -110<y+oy<S+110: continue
        for j in range(n):
          f0,f1=j/n,(j+1)/n; wd=lambda f:w*(1-f**2.2)*(.72+.6*f if f<.5 else 1.02); A,Q=P[j],P[j+1]; nrm=lambda p,s:(p[0]+ox-np.sin(p[2])*s,p[1]+oy+np.cos(p[2])*s); g=t*(.46+.78*((f0+f1)/2)**.8); hz=.34+.5*(1-dr)*.6+.32*((f0+f1)/2)
          for sd,k in((1,1.10),(-1,.86)):
            pts=(np.float32([nrm(A,0),nrm(Q,0),nrm(Q,sd*wd(f1)),nrm(A,sd*wd(f0))])*16).astype(np.int32); c=g*k; cv2.fillConvexPoly(L,pts,tuple(float(q) for q in(c*(1+.10*hu),c,c*(1-.16*hu))),cv2.LINE_8,4); cv2.fillConvexPoly(HH,pts,float(hz),cv2.LINE_8,4)
  cl=fn(3,41,2)
  for _ in range(900):  # 三叶草
    x,y=r.uniform(0,S,2)
    if cl[int(y),int(x)]<.75: continue
    a0=r.uniform(0,7); R=r.uniform(13,20); t=r.uniform(.9,1.2)
    for k in range(3):
      a=a0+k*2.094; cx,cy=x+np.cos(a)*R*.8,y+np.sin(a)*R*.8
      for ox in(-S,0,S):
        for oy in(-S,0,S):
          if -40<cx+ox<S+40 and -40<cy+oy<S+40:
            C=(int(cx+ox),int(cy+oy)); cv2.ellipse(L,C,(int(R*.8),int(R*.66)),np.degrees(a),0,360,(float(t*.62),float(t*.70),float(t*.66)),-1); cv2.ellipse(L,C,(int(R*.66),int(R*.52)),np.degrees(a),0,360,(float(t*.80),float(t*.98),float(t*.90)),-1); cv2.ellipse(L,C,(int(R*.36),int(R*.16)),np.degrees(a),0,360,(float(t*1.06),float(t*1.22),float(t*1.12)),-1); cv2.ellipse(HH,C,(int(R*.8),int(R*.66)),np.degrees(a),0,360,.92,-1)
  c=np.clip(cav(blur(HH,1.5),14)*1.1,-.2,.5); L*=(1-.75*np.clip(c,0,1)+.25*np.clip(-c,0,1))[...,None]*(1+.05*dabs(42,700,90,40,.8))[...,None]
  return out('hero_turf',np.clip(L,.05,3.4),blur(HH,2.2),70)
def grav():  # 一张盖 2 米：大小三级的卵石挤在一起，缝里细沙
  r=np.random.default_rng(51); h=.20+.05*fn(6,52,3); Hs=h.copy(); Id=np.zeros((S,S,3),np.float32); Mk=np.zeros((S,S),np.float32); zone=fn(3,53,2); used=[]
  def lay(n,lo,hi,z,fl,gap,th):
    k=t=0
    while k<n and t<n*30:
      t+=1; x,y=r.uniform(0,S,2); rad=lo*(hi/lo)**(r.random()**1.6)
      if zone[int(y),int(x)]<th: continue
      if used:
        U=np.float32(used); dx=np.abs(U[:,0]-x); dy=np.abs(U[:,1]-y); dx=np.minimum(dx,S-dx); dy=np.minimum(dy,S-dy)
        if (np.hypot(dx,dy)<(U[:,2]+rad)*gap).any(): continue
      used.append((x,y,rad)); k+=1; K,hh,m=stone(r,rad,fl,r); c=r.choice(5,p=[.34,.24,.2,.14,.08]); tint=[(1,1,1.0),(1.10,.99,.86),(.90,.98,1.12),(.68,.70,.76),(1.18,1.10,1.02)][c]; put(Hs,Id,Mk,x,y,K,hh,m,z*(rad/hi)**.7,np.float32(tint)*(1+r.normal(0,.14)),.22+.03*r.random())
  lay(70,52,104,.46,.62,.84,-.5); lay(330,24,50,.34,.7,.80,-1.2); lay(2300,8,22,.22,.85,.74,-9); 
  g=fn(70,54,3); sand=(.60*(1+.10*g+.10*fn(20,55,2)))[...,None]*np.float32([1.06,1,.90]); sp=(r.random((S,S))>.9985).astype(np.float32); sand*=(1+2.5*blur(sp,1.6))[...,None]
  st=Id*(1+.08*g+.09*dabs(56,3600,34,10,.9))[...,None]; col=sand*(1-Mk[...,None])+st*Mk[...,None]; c1=np.clip(cav(Hs,6)*3.6,-.35,.8); c2=np.clip(cav(Hs,24)*2.2,-.3,.7); col*=((1-.70*np.clip(c1,0,1)+.34*np.clip(-c1,0,1))*(1-.42*np.clip(c2,0,1)+.18*np.clip(-c2,0,1)))[...,None]
  return out('hero_grav',np.clip(col,.05,3.4),Hs,78)
if __name__=='__main__':
  import time; t=time.time(); W=[f() for f in(path,turf,grav)]; print('%.0fs'%(time.time()-t))
  if len(sys.argv)>1:
    P=[]
    for (c,h),k in zip(W,([.42,.32,.23],[.35,.55,.18],[.45,.43,.40])):
      L=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)*4*np.float32(k)*.62; gy,gx=np.gradient(h*22); n=1/np.sqrt(gx*gx+gy*gy+1); lit=np.clip((-gx*.45-gy*.45+.77)*n,0,1)*1.05+.22; P.append((np.clip(L*lit[...,None],0,1)**(1/2.2)*255)[...,::-1])
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(P),np.hstack([cv2.resize(np.tile(p,(2,2,1)),(1024,1024),interpolation=cv2.INTER_AREA) for p in P])]))
