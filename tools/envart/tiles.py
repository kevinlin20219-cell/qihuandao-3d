#!/usr/bin/env python3
"""手绘感贴图：det0.png（R草 G土 B岩 的明度细节，可平铺）、det1.png（R卵石 G大块斑驳 B水面高度）、leaf.png（植被图集 2048²）"""
import numpy as np, cv2, os
from scipy.ndimage import gaussian_filter as gf
from scipy.spatial import cKDTree
OUT=os.environ.get('OUT','/home/claude/w'); N=2048; R=np.random.default_rng(3)
def pn(per,seed,oct=4,g=.55,n=N):
  r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1;t=0
  for k in range(oct):
    m=per*2**k; q=r.random((m,m)).astype(np.float32)*2-1; q=np.pad(q,3,mode='wrap'); s=n/m
    M=np.float32([[s,0,-3*s+s/2],[0,s,-3*s+s/2]]); o+=a*cv2.warpAffine(q,M,(n,n),flags=cv2.INTER_CUBIC); t+=a; a*=g
  return o/t*1.5
SH=4; F=1<<SH
def wrap_poly(img,pts,val):
  x0,y0=pts.min(0); x1,y1=pts.max(0)
  for dx in ([0]+([N] if x0<0 else [])+([-N] if x1>=N else [])):
    for dy in ([0]+([N] if y0<0 else [])+([-N] if y1>=N else [])):
      cv2.fillPoly(img,[((pts+(dx,dy))*F).astype(np.int32)],float(val),cv2.LINE_AA,SH)
# ---------- 草 ----------
g=np.full((N,N),.20,np.float32)+.05*pn(8,1)
base=pn(3,2,3)
for L in range(5):
  cnt=[2600,2600,2400,1900,1100][L]; lum=[.28,.40,.52,.66,.80][L]
  for _ in range(cnt):
    x,y=R.random(2)*N; a=R.normal(-1.2+1.1*base[int(y),int(x)],.75); l=R.uniform(70,190)*(1-.08*L); w=R.uniform(6,12)*(1+.05*L); c=R.uniform(-.5,.5)
    t=np.linspace(0,1,6); aa=a+c*t; px=x+np.cumsum(np.cos(aa))*l/6; py=y+np.cumsum(np.sin(aa))*l/6; nx,ny=-np.sin(aa),np.cos(aa); ww=w*(1-t**1.6)*.5
    P=np.concatenate([np.stack([px+nx*ww,py+ny*ww],1),np.stack([px-nx*ww,py-ny*ww],1)[::-1]]); v=lum+R.normal(0,.055)
    wrap_poly(g,P,v); P2=np.concatenate([np.stack([px,py],1),np.stack([px-nx*ww,py-ny*ww],1)[::-1]]); wrap_poly(g,P2,v*.86)
g=np.clip(g*(1+.10*pn(4,9,3)),0,1)
# ---------- 点阵石头 ----------
def stones(img,hmap,n,rmin,rmax,lo,hi,seed,md):
  r=np.random.default_rng(seed); pts=[]; tree=None; out=0
  yy,xx=np.mgrid[0:N,0:N]
  for k in range(n):
    x,y=r.random(2)*N; rad=rmin+(rmax-rmin)*r.random()**2.4
    if any((min(abs(x-a),N-abs(x-a))**2+min(abs(y-b),N-abs(y-b))**2)<((rad+c)*md)**2 for a,b,c in pts[-900:]): continue
    pts.append((x,y,rad)); th=r.random()*6.28; el=r.uniform(.62,.95); q=int(rad*1.35)+2; v=r.uniform(lo,hi); ph=r.random(4)*6.28
    v_,u_=np.mgrid[-q:q+1,-q:q+1].astype(np.float32); c,s=np.cos(th),np.sin(th); a=(u_*c+v_*s)/rad; b=(-u_*s+v_*c)/(rad*el); an=np.arctan2(b,a); d=np.hypot(a,b)*(1+.09*np.sin(2*an+ph[0])+.06*np.sin(3*an+ph[1]))
    z=np.sqrt(np.clip(1-d**2.6,0,1)); gy,gx=np.gradient(z*rad*.55); li=np.clip((-gx*-.5-gy*-.62+.62)/np.sqrt(gx*gx+gy*gy+1),0,1.2); al=np.clip((1-d)*rad*.55,0,1); sh=np.clip((1.22-np.hypot(a-.12*0-(u_*0+.10),b-.14))/.3,0,1)*.5
    ix=(int(x)+np.arange(-q,q+1))%N; iy=(int(y)+np.arange(-q,q+1))%N; I=np.ix_(iy,ix)
    img[I]=img[I]*(1-sh*(1-al))*(1-al)+al*v*(.42+.78*li); out+=1
  return out
sx=.56+.12*pn(5,21,5)+.05*pn(40,22,3); 
for _ in range(900): # 草屑
  x,y=R.random(2)*N; a=R.random()*6.28; l=R.uniform(14,46); w=R.uniform(1.5,3); d=np.array([np.cos(a),np.sin(a)]); n_=np.array([-d[1],d[0]]); p=np.array([x,y]); wrap_poly(sx,np.array([p,p+d*l*.5+n_*w,p+d*l,p+d*l*.5-n_*w]),R.uniform(.35,.85))
cr=np.abs(pn(7,23,4,.6)); sx*=1-.35*np.exp(-(cr/.035)**2); stones(sx,None,520,7,34,.62,.95,24,1.15); soil=np.clip(sx,0,1)
pb=np.full((N,N),.22,np.float32)+.05*pn(30,31,3); print('peb',stones(pb,None,9000,16,92,.55,.98,32,.92)); 
pb=np.clip(pb*(1+.12*pn(3,33,3)+.06*pn(60,34,2)),0,1)
# ---------- 岩：大切面 + 裂缝 + 颗粒 ----------
def facets(k,seed):
  r=np.random.default_rng(seed); p=r.random((k,2))*N; Q=np.concatenate([p+(a,b) for a in(-N,0,N) for b in(-N,0,N)]); wx,wy=pn(6,seed+1,3)*70,pn(6,seed+2,3)*70
  yy,xx=np.mgrid[0:N,0:N]; d,i=cKDTree(Q).query(np.stack([(xx+wx).ravel(),(yy*1.7+wy).ravel()/1.7*1.0],1),k=2,workers=-1); i=i%k
  nrm=r.normal(0,.5,(k,2)); val=.60+.22*(nrm[:,0]*-.6+nrm[:,1]*-.75); e=(d[:,1]-d[:,0]).reshape(N,N); return val[i[:,0]].reshape(N,N).astype(np.float32),e.astype(np.float32)
v1,e1=facets(38,41); v2,e2=facets(240,51); rk=.62*v1+.38*v2; rk*=1-.42*np.exp(-(e1/9)**2)-.16*np.exp(-(e2/5)**2); rk+=.10*np.exp(-((e1-20)/9)**2)
rk=np.clip(rk*(1+.16*pn(5,61,5)+.10*pn(90,62,2)),0,1)
S=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA); u8=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8)
wat=.5+.5*np.clip(pn(5,71,4,.5),-1,1); mac=.5+.5*np.clip(pn(3,81,5,.55),-1,1)
cv2.imwrite(OUT+'/det0.png',u8(np.stack([S(rk),S(soil),S(g)],-1))); cv2.imwrite(OUT+'/det1.png',u8(np.stack([S(wat),S(mac),S(pb)],-1)))
# ================= 叶片图集 =================
A=2048; im=np.zeros((A,A,3),np.float32); al=np.zeros((A,A),np.float32); CL=512
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
def poly(P,col,ox=0,oy=0,a=1.):
  global im,al
  P=(np.asarray(P)+(ox,oy)); q=(P*F).astype(np.int32); x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(P.max(0)).astype(int)+2,A)
  if x1<=x0 or y1<=y0: return
  m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[q-np.array([x0*F,y0*F])],255,cv2.LINE_AA,SH); m=m.astype(np.float32)/255*a
  im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-m[...,None])+m[...,None]*np.asarray(col,np.float32); al[y0:y1,x0:x1]=np.maximum(al[y0:y1,x0:x1],m)
def leaf(x,y,a,l,w,col,ox,oy,bend=.2,rib=True,tip=1.5):
  t=np.linspace(0,1,9); aa=a+bend*(t-.5); px=x+np.concatenate([[0],np.cumsum(np.cos(aa[:-1]))])*l/8; py=y+np.concatenate([[0],np.cumsum(np.sin(aa[:-1]))])*l/8; nx,ny=-np.sin(aa),np.cos(aa); ww=w*.5*np.sin(np.pi*np.clip(t,.0,1)**(1/tip))**.8; ww[0]=ww[-1]=0
  l1=np.stack([px+nx*ww,py+ny*ww],1); l2=np.stack([px-nx*ww,py-ny*ww],1); c=np.stack([px,py],1); col=np.array(col)
  up=1 if ny.mean()<0 else -1
  poly(np.concatenate([l1,c[::-1]]),np.clip(col*(1.07 if up>0 else .92),0,1),ox,oy); poly(np.concatenate([l2,c[::-1]]),np.clip(col*(.92 if up>0 else 1.07),0,1),ox,oy)
  if rib: poly(np.concatenate([c+np.stack([nx,ny],1)*w*.028,(c-np.stack([nx,ny],1)*w*.028)[::-1]]),np.clip(col*1.16+.02,0,1),ox,oy,.6)
def cluster(cx,cy,n,rad,ll,lw,cols,seed,droop=0,rough=.25,back=170):
  """一团叶子：外圈往外伸，先画暗的里层再画亮的外层"""
  r=np.random.default_rng(seed); ox,oy=cx*CL,cy*CL; c0=CL/2
  for L in range(4):
    k=[.68,.81,.94,1.07][L]; m=int(n*[.34,.28,.24,.14][L])
    for _ in range(m):
      th=r.random()*6.283; rr=rad*np.sqrt(r.random())*[1,.95,.85,.7][L]*(1+rough*np.sin(3*th+seed)*.5); x,y=c0+rr*np.cos(th),c0+rr*np.sin(th)*.92; a=th+r.normal(0,.7)+droop*.5; l=r.uniform(*ll); w=r.uniform(*lw)
      m2=.88+.24*(1-(y/CL)); c=hexc(cols[r.integers(len(cols))])*k*m2*r.uniform(.95,1.05)
      ex=x+np.cos(a)*l; ey=y+np.sin(a)*l
      if min(ex,ey)<8 or max(ex,ey)>CL-8: continue
      leaf(x,y,a,l,w,c,ox,oy,bend=r.uniform(-.5,.5))
OAK=['#4c9238','#5aa343','#3e8231','#74b04b']; BIR=['#9bc44e','#aed05c','#86b244','#c0d970']; BU=['#4f8640','#5f9646','#437639','#76a54c']; PK=['#f59ec0','#fbbfd6','#ea7faa','#ffe0ea']
cluster(0,0,230,185,(46,78),(24,38),OAK,1); cluster(1,0,190,180,(50,84),(26,40),OAK,2,rough=.6); cluster(2,0,300,190,(26,44),(20,30),BIR,3,rough=.6); cluster(1,1,230,185,(40,66),(26,38),BU,5)
# 松枝：主枝 + 两侧小枝，每根小枝一簇细针，边缘是锯齿状的剪影
r=np.random.default_rng(7); ox,oy=3*CL,0
tw=[]
for k in range(15):
  t_=k/14; x=26+t_*400; L_=(214-150*t_**1.15)*(.62 if k==0 else 1)
  for sg in(-1,1): tw.append((x+ (8 if sg>0 else 0),256,sg*(1.02-.30*t_)+r.normal(0,.05),L_*r.uniform(.88,1.08)))
tw.append((420,256,0,86))
for pas in range(3):
  for x,y,a,l in tw:
    dx,dy=np.cos(a),np.sin(a); nx,ny=-dy,dx; n_=int(l/4.2)
    if pas==0: # 暗底
      s_=np.linspace(0,1,14); w_=15*np.sin(np.pi*np.clip(s_*.8+.18,0,1))*(1+.35*(np.arange(14)%2)); P=np.concatenate([np.stack([x+dx*l*s_+nx*w_,y+dy*l*s_+ny*w_],1),np.stack([x+dx*l*s_-nx*w_,y+dy*l*s_-ny*w_],1)[::-1]]); poly(P,hexc('#264a34')*.8,ox,oy); continue
    for k in range(n_):
      s_=k/n_; bx,by=x+dx*l*s_,y+dy*l*s_
      for sg in(-1,1):
        na=a+sg*r.uniform(.45,.85); nl=r.uniform(19,30)*(1-.35*s_); c=hexc(['#3d6b47','#6a9c62'][pas-1])*r.uniform(.8,1.15)*(.86+.28*s_)
        if pas==2 and r.random()<.35: continue
        e=(bx+np.cos(na)*nl,by+np.sin(na)*nl)
        if not(6<e[0]<506 and 6<e[1]<506): continue
        q=np.array([-np.sin(na),np.cos(na)])*2.3; poly([(bx-q[0],by-q[1]),(bx+q[0],by+q[1]),e],c,ox,oy)
poly([(6,252),(430,255),(430,258),(6,262)],hexc('#4d3b2c'),ox,oy)
# 柳条：竖挂，占 (0,1)-(0,2) 两格；每根长短不同、往下渐细，叶子小、方向乱一点
ox,oy=0,CL; r=np.random.default_rng(8)
for s in range(8):
  x0=52+s*58+r.uniform(-10,10); ph=r.random()*6.28; ln=[990,640,860,1000,560,920,740,980][s]
  for L in range(2):
    for k in range(int(ln/9.5)):
      t_=r.random()**.85; y=8+t_*ln; x=x0+22*np.sin(t_*3+ph)*t_; sgn=1 if r.random()<.5 else -1; c=hexc(['#7dae4a','#96c25a','#68993f'][r.integers(3)])*(.70+.36*L)*(1.08-.22*t_); leaf(np.clip(x,24,488),y,np.pi/2+sgn*r.uniform(.12,.80)+r.normal(0,.22),min(r.uniform(30,54)*(1-.35*t_),1016-y),r.uniform(8,12),c,ox,oy,bend=-sgn*.5,rib=L>0)
  for t_ in np.linspace(0,.96,24): x=x0+22*np.sin(t_*3+ph)*t_; y=8+t_*ln; poly([(x-1.7,y),(x+1.7,y),(x+1.7,y+ln/24+1),(x-1.7,y+ln/24+1)],hexc('#7d8a45'),ox,oy)
# 蕨叶 (2,1)：从下往上
ox,oy=2*CL,CL; r=np.random.default_rng(9)
for k in range(30):
  t=k/30; y=500-t*470; hw=(150*np.sin(np.pi*min(1,t*.92+.12))**.8)*(1-t*.25); 
  for sg in(-1,1): c=hexc(['#6f9a3c','#83ab45','#5f8a36'][k%3])*(.82+.3*t); leaf(256,y,-np.pi/2+sg*(1.22-.35*t),hw+14,26*(1-.55*t)+4,c,ox,oy,bend=-sg*.5)
poly([(252,508),(260,508),(258,24),(254,24)],hexc('#8a9a4a'),ox,oy)
# 开花灌木 (3,1)
cluster(3,1,170,185,(36,58),(24,34),BU,11); r=np.random.default_rng(12); ox,oy=3*CL,CL
def bloom(x,y,rad,n,cp,cc,ox,oy,w=.62,ph=0,dark=.86):
  for k in range(n):
    a=ph+k*6.283/n; c=hexc(cp)*(1. if k%2 else dark); leaf(x+np.cos(a)*rad*.12,y+np.sin(a)*rad*.12,a,rad*.9,rad*w,c,ox,oy,bend=0,rib=False,tip=1.9)
  th=np.linspace(0,6.283,18); poly(np.stack([x+np.cos(th)*rad*.26,y+np.sin(th)*rad*.26],1),hexc(cc),ox,oy); poly(np.stack([x-rad*.05+np.cos(th)*rad*.15,y-rad*.06+np.sin(th)*rad*.15],1),np.clip(hexc(cc)*1.25,0,1),ox,oy)
for _ in range(44):
  th=r.random()*6.28; q=165*np.sqrt(r.random()); bloom(256+q*np.cos(th),256+q*np.sin(th),r.uniform(24,34),5,['#f4d9e4','#f0c3d6','#fbeef2'][r.integers(3)],'#e7b04a',ox,oy,ph=r.random()*6)
# 睡莲叶 (2,2)、莲花 (1,2)
ox,oy=2*CL,2*CL; th=np.linspace(.22,6.06,60); rr=236*(1+.015*np.sin(9*th)); P=np.concatenate([[[256,256]],np.stack([256+rr*np.cos(th),256+rr*np.sin(th)],1)]); poly(P,hexc('#5d8a45'),ox,oy); P2=(P-256)*.93+256; poly(P2,hexc('#78a552'),ox,oy)
for a in np.linspace(.4,5.9,13): poly([(256,253),(256+215*np.cos(a-.012),256+215*np.sin(a-.012)),(256+215*np.cos(a+.012),256+215*np.sin(a+.012))],hexc('#a3c46d'),ox,oy,.85)
ox,oy=CL,2*CL
for n_,rad,c in((9,235,'#e9a9c4'),(8,185,'#f4c6d8'),(7,130,'#fbe4ec')): bloom(256,256,rad,n_,c,'#f2c24b',ox,oy,w=.5,ph=n_,dark=.9)
# 花头：四种挤在 (0,3) 一格里
bloom(128,128,118,13,'#fdfbf3','#f0b52e',0,3*CL,w=.3,dark=.92); bloom(384,128,116,7,'#fbd44a','#e08e22',0,3*CL,w=.66,dark=.9); bloom(128,384,116,6,'#a983d6','#f3e27a',0,3*CL,w=.62,dark=.86); bloom(384,384,116,5,'#6fa4e6','#fbf3c0',0,3*CL,w=.8,dark=.88)
# 樱花团 (2,3)
cluster(2,3,60,150,(30,48),(20,28),['#c9608f','#d4749f'],21); r=np.random.default_rng(22); ox,oy=2*CL,3*CL
for L in range(3):
  for _ in range(105):
    th=r.random()*6.28; q=(205-L*22)*np.sqrt(r.random()); cc_=PK[[2,0,1][L] if r.random()<.7 else 3]; bloom(256+q*np.cos(th),256+q*np.sin(th)*.92,r.uniform(20,30),5,cc_,'#ffe3a0',ox,oy,ph=r.random()*6,dark=.94)
# 蝴蝶半边翅膀 (3,3) 左上=蓝 右上=橙：身体在左边缘。前翅朝上外展、后翅圆，深色边、浅色斑都在翅膀里面
def spl(P,n=14):
  P=np.array(P,float); o=[]; N_=len(P)
  for i in range(N_):
    a,b,c,d=P[i-1],P[i],P[(i+1)%N_],P[(i+2)%N_]
    for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
  return np.array(o)
FW=spl([(2,122),(40,62),(108,22),(176,10),(214,24),(212,62),(176,104),(120,130),(56,138),(6,140)]); HW=spl([(2,132),(60,132),(118,138),(160,162),(166,200),(134,232),(92,230),(48,200),(16,164)])
for q,(c1_,c2_,c3_) in enumerate((('#58a8ec','#23508c','#e2f4ff'),('#f6a53a','#7c3f18','#fff0c4'))):
  ox,oy=3*CL+q*256,3*CL
  for W_g,cx_,cy_ in((HW,60,168),(FW,70,100)):
    poly(W_g,hexc(c2_),ox,oy); I_=np.array([cx_,cy_])+(W_g-[cx_,cy_])*.86; poly(I_,hexc(c1_),ox,oy); poly(np.array([cx_*.6,cy_])+(W_g-[cx_*.6,cy_])*.52,hexc(c1_)*.55+hexc(c3_)*.45,ox,oy,.55)
  for (x0_,y0_),(x1_,y1_) in(((4,128),(196,36)),((4,130),(188,78)),((6,132),(140,112)),((6,136),(150,186)),((6,138),(112,216))):
    d_=np.array([x1_-x0_,y1_-y0_],float); n_=np.array([-d_[1],d_[0]])/np.linalg.norm(d_); poly(np.array([[x0_,y0_]+n_*1.6,[x1_,y1_]+n_*.7,[x1_,y1_]-n_*.7,[x0_,y0_]-n_*1.6]),hexc(c2_),ox,oy,.55)
  for x_,y_,r_ in((192,34,8),(196,56,6),(178,82,5),(148,186,8),(132,212,6),(104,220,5)): th=np.linspace(0,6.28,18); poly(np.stack([x_+r_*np.cos(th),y_+r_*np.sin(th)],1),hexc(c3_),ox,oy)
# 树皮 (3,2) 左半=棕树皮 右半=白桦
ox,oy=3*CL,2*CL; bx=np.tile(np.linspace(0,1,256),(512,1)); nb=cv2.resize(pn(8,91,4,n=512),(256,512)); nf=cv2.resize(pn(24,95,3,n=512),(256,512)); st=.55*np.abs(np.sin((bx*13+nb*1.1)*3.1416))**.7+.45*np.abs(np.sin((bx*29+nb*1.6+nf*.5)*3.1416))**.8; c1=hexc('#5e4733'); c2=hexc('#94775a'); f_=np.clip(st*.72+.14*nb+.10*nf+.10,0,1)[...,None]; im[oy:oy+512,ox:ox+256]=c1*(1-f_)*.92+c2*f_; al[oy:oy+512,ox:ox+512]=1
wb=np.ones((512,256,3),np.float32)*hexc('#e6ddcb')*(1+.06*cv2.resize(pn(5,92,4,n=512),(256,512)))[...,None]
r=np.random.default_rng(13)
for _ in range(46): x,y=r.random(2)*(256,512); w=r.uniform(14,70); cv2.ellipse(wb,(int(x),int(y)),(int(w),int(r.uniform(2,6))),r.uniform(-6,6),0,360,(.30,.27,.24),-1,cv2.LINE_AA)
im[oy:oy+512,ox+256:ox+512]=wb
# 木板 (1,3)：竖向木纹，四块拼板，边缘压暗
ox,oy=CL,3*CL; yy_,xx_=np.mgrid[0:512,0:512].astype(np.float32)
for k in range(4):
  gr_=cv2.resize(pn(6,301+k,4,.6,512),(128,2048))[k*300:k*300+512]; gr2=cv2.resize(pn(24,311+k,3,.6,512),(128,3072))[k*200:k*200+512]; b0=hexc(['#8a5f3d','#976b46','#7c5535','#8f6540'][k]); e_=np.minimum(np.arange(128),127-np.arange(128)).astype(np.float32); sh_=(1+.13*gr_+.12*gr2)*(1-.55*np.exp(-(e_/3.5)**2))[None]
  im[oy:oy+512,ox+k*128:ox+k*128+128]=np.clip(b0*sh_[...,None],0,1)
al[oy:oy+512,ox:ox+512]=1
# 色块：(3,3) 最底下一排
SW=['#c0392b','#f3ead8','#7a5533','#6f8f3a','#8a6a44','#3f5a2a','#b98a4a','#ffffff','#ffd98a','#3a2f28','#e8a23c','#8d8a80','#c9a875','#f4b9cc','#5b3b24','#c9dde2','#9c7a50','#7a5836','#4a3220','#a8652e','#f0dec0','#c98550','#2f8fd0','#1f6fae']; 
for k,c in enumerate(SW): r_=k//16; k=k%16; im[A-32-32*r_:A-32*r_,1536+k*32:1536+(k+1)*32]=hexc(c); al[A-32-32*r_:A-32*r_,1536+k*32:1536+(k+1)*32]=1
# 透明处填邻近颜色，避免缩小后发黑边
so_=(al>.93).astype(np.float32); f=im.copy(); a=so_.copy()[...,None] # 只信完全不透明的像素：半透明边缘是和黑底混出来的，留着就是一圈黑边
for s in(1,2,4,8,16,40): w=cv2.GaussianBlur(so_,(0,0),s)[...,None]+1e-5; b=cv2.GaussianBlur(im*so_[...,None],(0,0),s)/w; f=np.where(a>.5,f,b); a=np.maximum(a,(w>.02)*1.)
out=np.concatenate([np.clip(f,0,1)[...,::-1],al[...,None]],-1); cv2.imwrite(OUT+'/leaf.png',(out*255+.5).astype(np.uint8))
prev=np.clip(f*al[...,None]+(1-al[...,None])*np.array([.55,.6,.65]),0,1); cv2.imwrite(OUT+'/leaf_prev.jpg',cv2.resize((prev[...,::-1]*255).astype(np.uint8),(1100,1100),interpolation=cv2.INTER_AREA))
d=[cv2.imread(OUT+'/det0.png')[...,k] for k in(2,1,0)]+[cv2.imread(OUT+'/det1.png')[...,k] for k in(2,1,0)]; cv2.imwrite(OUT+'/det_prev.jpg',cv2.resize(np.vstack([np.hstack(d[:3]),np.hstack(d[3:])]),(1500,1000),interpolation=cv2.INTER_AREA))

# ================= 云：一圈 2048×512，R=受光 A=厚度（经度 × 仰角 0..60°）=================
W_,H_=2048,512; hm=np.full((H_,W_+600),-1e3,np.float32); r=np.random.default_rng(77); yy,xx=np.mgrid[0:H_,0:W_+600].astype(np.float32)
# 积云：几大团贴着天边、几小朵飘在上面；顶缘是一圈圈清楚的小团，底边平而软。R=明暗（顶亮底暗）A=厚度
bank=[(90,.90,150,.52),(330,.93,110,.42),(560,.89,170,.56),(820,.93,120,.44),(1080,.90,160,.50),(1330,.94,100,.40),(1560,.89,175,.55),(1840,.92,130,.46),
 (210,.70,95,.46),(700,.66,120,.50),(960,.72,70,.40),(1220,.64,105,.48),(1720,.68,115,.50),(1950,.73,80,.42),(430,.50,70,.36),(1040,.46,60,.34),(1480,.48,84,.38),(1880,.44,58,.34),(20,.40,50,.32)]
lum=np.zeros((H_,W_+600),np.float32); am=np.zeros((H_,W_+600),np.float32)
for bx_,by_,w_,asp in sorted(bank,key=lambda b:b[1]):   # 一朵一朵画好、收好底边，再叠上去：远的（高的）先画
  cy=by_*H_; h0=w_*asp; L_=[]; a1=np.zeros_like(am); l1=np.zeros_like(lum)
  for lv,(n_,r0,r1) in enumerate(((16,.20,.32),(30,.11,.18),(60,.055,.10))):   # 大团在后、小团在前，小团沿轮廓鼓出来
    for q in range(n_):
      t=np.clip(r.normal(0,.46),-1,1); top=(1-abs(t)**2.2)*(.72+.28*np.sin(t*5+bx_)); hh=top*(r.random()**.55 if lv else r.random()*.8); rad=w_*r.uniform(r0,r1)*(1-.42*abs(t)); L_.append((lv+r.random()*.8,(bx_+t*w_)%W_,cy-rad*.45-hh*h0*.86,rad))
  for _,x,y,rad in sorted(L_):
    y=min(y,cy-rad*.30)
    for X in(x,x+W_):
      x0,x1=max(0,int(X-rad)-2),min(W_+600,int(X+rad)+3); y0,y1=max(0,int(y-rad)-2),min(H_,int(y+rad)+3)
      if x1<=x0 or y1<=y0: continue
      U=(xx[y0:y1,x0:x1]-X)/rad; V=(yy[y0:y1,x0:x1]-y)/rad; d2=U*U+V*V; zz=np.sqrt(np.clip(1-d2,0,1)); a_=np.clip((1-np.sqrt(d2))*rad*.75,0,1); ht=np.clip((cy-yy[y0:y1,x0:x1])/h0,0,1)
      li_=np.clip(.42+.36*(-V*.80-U*.42)+.18*zz,0,1)*(.60+.40*ht)+.18*ht; m=a_*np.clip((1-np.sqrt(d2))*2.6,0,1)**.5; l1[y0:y1,x0:x1]=l1[y0:y1,x0:x1]*(1-m)+li_*m; a1[y0:y1,x0:x1]=np.maximum(a1[y0:y1,x0:x1],a_)
  f_=np.clip((cy+8-yy)/(h0*.20+8),0,1); a1*=f_*f_*(3-2*f_); lum=lum*(1-a1)+l1*a1; am=np.maximum(am,a1)
fold=lambda A:np.concatenate([np.where(am[:,W_:W_+600]>am[:,:600],A[:,W_:W_+600],A[:,:600]),A[:,600:W_]],1)
lm_,al_=fold(lum),np.concatenate([np.maximum(am[:,:600],am[:,W_:W_+600]),am[:,600:W_]],1); PD=200; lm_,al_=[np.concatenate([A[:,-PD:],A,A[:,:PD]],1).astype(np.float32) for A in(lm_,al_)]
wx,wy=[np.pad(pn(24,q_,4,.6,2048)[:512]*k_,((0,0),(PD,PD)),mode='wrap') for q_,k_ in((201,9),(202,6))]; mx,my=np.meshgrid(np.arange(W_+2*PD,dtype=np.float32),np.arange(H_,dtype=np.float32)); wp_=lambda a:cv2.remap(a,mx+wx,my+wy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
pm=lm_*al_; li=wp_(cv2.GaussianBlur(pm,(0,0),1.3))/np.maximum(wp_(cv2.GaussianBlur(al_,(0,0),1.3)),1e-3); al_=wp_(cv2.GaussianBlur(al_,(0,0),.8)); li=np.where(al_>.02,li,.7)
li,al_=li[:,PD:PD+W_],np.clip(al_[:,PD:PD+W_],0,1); print('云覆盖',(al_[170:]>.5).mean())
cl=np.stack([u8(li),u8(al_),u8(al_)],-1); cv2.imwrite(OUT+'/cloud.png',cl[...,::-1]); cv2.imwrite(OUT+'/cloud_prev.jpg',(np.clip((al_*(.35+.65*li)+(1-al_)*.25),0,1)*255).astype(np.uint8))

# ================= 岩壁块面：1024²，一格 9 米（横 × 竖）。RG=法线（横、竖）B=明暗（块与块深浅不同、缝里暗、上沿亮）=================
K=1024; yy,xx=np.mgrid[0:K,0:K].astype(np.float32)/K; r=np.random.default_rng(91); wu,wv=pn(5,92,3,n=K)*.016,pn(4,94,3,n=K)*.022; U,V=(xx+wu)%1,(yy+wv)%1
# 凿开的石面：每块是一个平面、大小不一，每块直接写自己的朝向（块与块之间没有描边）；再加少量断断续续的长裂缝。立体感主要靠嵌进去的石块模型
def cells(n_,sd,wt,asp,slo):
  q=np.random.default_rng(sd); P=[]
  while len(P)<n_:
    c=q.random(2)
    if all(np.hypot((c[0]-a+.5)%1-.5,(c[1]-b+.5)%1-.5)>.52/np.sqrt(n_) for a,b in P): P.append(tuple(c))
  best=np.full((K,K),9e9,np.float32); o=np.zeros((K,K,3),np.float32)
  for a,b in P:
    du=(U-a+.5)%1-.5; dv=(V-b+.5)%1-.5; th=q.normal(0,.35); x=du*np.cos(th)+dv*np.sin(th); y=dv*np.cos(th)-du*np.sin(th); as_=asp*q.uniform(.75,1.35); d=(x/as_)**2+(y*as_)**2-q.uniform(0,wt)/n_; c=d<best; best=np.where(c,d,best); o[c]=(q.normal(0,slo),q.normal(-.25*slo,.9*slo),q.uniform(-1,1))
  return o
A=cells(26,5,.55,1.25,.34)*[1,1,.12]+cells(120,6,.5,1.15,.20)*[1,1,.07]+cells(520,7,.5,1.1,.09)*[1,1,.03]; crk=np.zeros((K,K),np.float32); q=np.random.default_rng(33)
for k in range(5):
  x,y=q.random()*K,q.random()*K; pts=[(x,y)]
  for _ in range(int(q.integers(4,8))): x+=q.normal(0,38)+(22 if k%2 else -22); y+=q.uniform(35,80); pts.append((x,y))
  for ox_ in(-K,0,K):
    for oy_ in(-K,0): L=np.zeros((K,K),np.float32); cv2.polylines(L,[np.array([(a+ox_,b+oy_) for a,b in pts],np.int32)],False,1.,int(q.integers(4,7)),cv2.LINE_AA); crk=np.maximum(crk,L)
crk*=np.clip(pn(7,66,2,n=K)*2.2+.9,0,1); wr=lambda a,s_:cv2.GaussianBlur(np.tile(a,(3,3)),(0,0),s_)[K-4:2*K+4,K-4:2*K+4]
c2,g2=wr(crk.astype(np.float32),2.2),wr(pn(22,97,3,n=K).astype(np.float32),1.5); gv,gu=[g[4:-4,4:-4]*K for g in np.gradient(-c2*.010+g2*.0016)]
A=np.stack([wr(A[...,k].astype(np.float32),1.6)[4:-4,4:-4] for k in range(3)],-1); gu,gv=gu+A[...,0],gv+A[...,1]; B_=np.clip(.58+A[...,2]-.30*c2[4:-4,4:-4]+.06*pn(40,98,2,n=K),0,1)
cv2.imwrite(OUT+'/rockn.png',np.stack([u8(B_),u8(np.clip(gv*.42,-1,1)*.5+.5),u8(np.clip(gu*.42,-1,1)*.5+.5)],-1))
