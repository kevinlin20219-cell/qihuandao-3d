#!/usr/bin/env python3
"""第一章自己的地面细节图（12-25 晚，按 9 分评审重画）→ $OUT/det01.png，和共用 det0 同样大小、同样通道：R 草、G 土、B 岩。
土：踩实的土面 + 成簇的小石子 + 落叶碎屑，不再到处是同款鹅卵石和蚯蚓纹；岩：一块块凿出来的面，每块有自己的明暗过渡，亮棱、少量断断续续的裂口，不再是龟裂线"""
import numpy as np, cv2, os
from scipy.ndimage import gaussian_filter as gf
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w_ch1'); N=2048; R=np.random.default_rng(33); SH=4; F=1<<SH
src=open(HERE+'/../tiles.py').read(); f=lambda a,b:src[src.index(a):src.index(b)]; exec(f('def pn(','SH=4;')); exec(f('def wrap_poly(','# ---------- 草')); exec(f('def stones(','sx=.56'))
w=lambda a,s:gf(a,s,mode='wrap'); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); old=cv2.imread(OUT+'/det0.png').astype(np.float32)/255
# ---- 草：把原来一根根很碎的笔触压成一簇一簇，细节还在，但先看到团块 ----
g0=cv2.resize(old[...,2],(N,N),interpolation=cv2.INTER_CUBIC); cl=pn(14,5,3); g=.5+(w(g0,1.6)-.5)*.55+(w(g0,14)-w(g0,60))*1.1+.13*cl
# ---- 土 ----
b1=pn(4,101,4); b2=pn(18,102,3); s=.55+.13*b1+.07*b2
sl=np.zeros((N,N),np.float32)   # 扁刷子横着抹出来的土面
for _ in range(2600):
  x,y=R.random(2)*N; a=R.normal(.35,.5); l=R.uniform(60,210); h=R.uniform(10,30); d=np.array([np.cos(a),np.sin(a)]); q=np.array([-d[1],d[0]]); t=np.linspace(-1,1,9); e=np.sqrt(np.clip(1-t**2,0,1)); P=np.concatenate([[np.array([x,y])+d*l*.5*u+q*h*.5*v for u,v in zip(t,e)],[np.array([x,y])+d*l*.5*u-q*h*.5*v for u,v in zip(t[::-1],e[::-1])]]); wrap_poly(sl,P,R.uniform(-1,1))
s+=.075*w(sl,2.2)
gm=ss(.10,.62,pn(6,103,3)); st=s.copy(); stones(st,None,1500,5,24,.58,.90,24,1.05); s=s*(1-gm)+st*gm    # 小石子只在一片一片的地方有
LM=pn(5,104,3)
for _ in range(1500):  # 落叶碎屑：成片，亮暗都有
  x,y=R.random(2)*N
  if LM[int(y),int(x)]<.38+.25*R.random(): continue
  a=R.random()*6.28; l=R.uniform(16,44); h=l*R.uniform(.22,.42); d=np.array([np.cos(a),np.sin(a)]); q=np.array([-d[1],d[0]]); p=np.array([x,y]); v=R.choice([.36,.42,.70,.76]); wrap_poly(s,np.array([p,p+d*l*.3+q*h*.5,p+d*l*.7+q*h*.4,p+d*l,p+d*l*.7-q*h*.4,p+d*l*.3-q*h*.5]),v); wrap_poly(s,np.array([p,p+d*l*.3+q*h*.5,p+d*l*.7+q*h*.4,p+d*l]),v*.86)
soil=np.clip(w(s,.9),0,1)
# ---- 岩 ----
def planes(k,seed,wob,asp):
  r=np.random.default_rng(seed); p=r.random((k,2))*N; Q=np.concatenate([p+(a,b) for a in(-N,0,N) for b in(-N,0,N)])*[1,asp]; wx,wy=pn(5,seed+1,4)*wob,pn(5,seed+2,4)*wob; yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
  X=np.stack([(xx+wx).ravel(),((yy+wy)*asp).ravel()],1); d,i=cKDTree(Q).query(X,k=2,workers=-1); c=Q[i[:,0]]; j=i%k; a=r.random(k)*6.283; di=np.stack([np.cos(a),np.sin(a)],1); base=r.normal(0,1,k); sz=N/np.sqrt(k)
  val=base[j[:,0]]*.55+((X-c)*di[j[:,0]]).sum(1)/sz*1.15; lo=base[j[:,0]]-base[j[:,1]]; e=(d[:,1]-d[:,0]); return val.reshape(N,N).astype(np.float32),e.reshape(N,N).astype(np.float32),lo.reshape(N,N).astype(np.float32)
v1,e1,l1=planes(30,41,110,1.55); v2,e2,l2=planes(150,57,60,1.35); m1,m2=pn(4,71,3),pn(9,72,3)
k=.50+.150*np.tanh(v1)+.085*np.tanh(v2)*(.6+.8*ss(-.3,.5,m1))
k+=.17*np.exp(-(e1/13)**2)*ss(0,.8,l1)*ss(-.25,.35,m2)+.08*np.exp(-(e2/8)**2)*ss(0,.8,l2)*ss(0,.5,m1)      # 亮棱：只在亮的一侧，断断续续
k-=.20*np.exp(-(e1/7)**2)*ss(.12,.55,-m2)*ss(-.2,.8,-l1)                                              # 少量裂口
br=np.zeros((N,N),np.float32)
for _ in range(3000): x,y=R.random(2)*N; a=R.normal(1.15,.35); l=R.uniform(40,150); h=R.uniform(6,18); d=np.array([np.cos(a),np.sin(a)]); q=np.array([-d[1],d[0]]); p=np.array([x,y]); wrap_poly(br,np.array([p-d*l/2,p+q*h/2,p+d*l/2,p-q*h/2]),R.uniform(-1,1))
k+=.045*w(br,1.8)+.022*pn(60,73,2)+.05*pn(3,74,3); rk=np.clip(w(k,1.0)+.11,0,1)  # 平均亮度和共用那张接近，路石、岩坡的混合阈值不用动
S=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA); u8=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8)
o=u8(np.stack([S(rk),S(soil),S(np.clip(g,0,1))],-1)); cv2.imwrite(OUT+'/det01.png',o); cv2.imwrite(OUT+'/det01_prev.jpg',np.hstack([o[:700,:700,i] for i in(2,1,0)])); print('det01',o.reshape(-1,3).mean(0).round(1),old.reshape(-1,3).mean(0)*255)
