#!/usr/bin/env python3
"""第五章几张平铺贴图：木纹石纹 mat5.png、樱花树皮 bark5.png（R 高低、G 横着的皮孔、B 大片深浅）、落花 petal5.png。改了才要跑；樱花的花图和树在 sakura.py。"""
import numpy as np, cv2, os
OUT=os.environ.get('OUT','/home/claude/e5')
_t=np.array([0,.18,.42,.66,.86,.97]); _w=np.array([.05,.20,.36,.42,.33,.13]); PET=np.vstack([np.stack([_t,_w],1),[[.89,0]],np.stack([_t,-_w],1)[::-1]])
# ---- 木纹 R、樱花树皮 G、细麻面 B（512 可平铺）----
n=1024; r=np.random.default_rng(1)
def pn(sx,sy,seed,o=4):
  r_=np.random.default_rng(seed); f=np.fft.rfft2(r_.normal(size=(n,n))); ky=np.fft.fftfreq(n)[:,None]*n; kx=np.fft.rfftfreq(n)[None]*n; a=np.fft.irfft2(f*np.exp(-((kx/sx)**2+(ky/sy)**2)),s=(n,n)); return a/a.std()
N1=lambda a:np.clip((a-a.mean())/a.std()*.17+.5,0,1); g=N1(pn(3,26,2)*1.+pn(2,70,3)*.55+np.sin((np.arange(n)[:,None]/n*6.2832*9+pn(2,4,4)*2.6))*.75+pn(9,170,5)*.35)   # 纹路沿 x（长度方向）拉长
def wor(cx,cy,seed,warp):                              # 一片片竖着的老树皮：裂缝深、块面大，每块明暗不同
  rr=np.random.default_rng(seed); yy,xx=np.mgrid[0:n,0:n]/n; xx=xx+warp*pn(5,3,seed+1); yy=yy+warp*1.6*pn(4,3,seed+2); X_=xx*cx; Y_=yy*cy; f1=np.full((n,n),9.); f2=f1.copy(); idv=np.zeros((n,n)); gx=np.zeros((n,n)); J=rr.random((cy,cx,3))
  for a in range(-1,2):
    for b_ in range(-1,2):
      ix=np.floor(X_).astype(int)+a; iy=np.floor(Y_).astype(int)+b_; q=J[iy%cy,ix%cx]; dx=ix+.15+.7*q[...,0]-X_; dy=iy+.15+.7*q[...,1]-Y_; d=np.sqrt(dx*dx+dy*dy); m=d<f1; f2=np.where(m,f1,np.minimum(f2,d)); idv=np.where(m,q[...,2],idv); gx=np.where(m,dx,gx); f1=np.where(m,d,f1)
  return f2-f1,idv,gx
e1,i1,g1=wor(15,3,31,.010); e2,i2,g2=wor(34,8,41,.008); ssn=lambda a,b_,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b_-a),0,1))
bk=(.24+.34*i1+.16*g1)+.20*ssn(0,.30,e1)+.09*(i2-.5)*2*ssn(0,.2,e2)+.035*pn(40,7,9); bk=np.clip(bk*(.30+.70*ssn(.0,.16,e1))*(.86+.14*ssn(0,.12,e2)),0,1); bk=cv2.GaussianBlur(bk.astype(np.float32),(0,0),1.2); bk=np.clip((bk-bk.mean())/bk.std()*.135+.5,0,1); fine=N1(pn(120,120,11)+.8*pn(40,40,12)+.6*pn(12,12,13))
cv2.imwrite(OUT+'/mat5.png',(np.dstack([fine,bk,g])*255).astype(np.uint8))
# ---- 樱花树皮 bark5：一块块竖着的老皮，中间裂开；一圈圈横着的皮孔（樱花树皮最好认的样子）----
rb_=np.random.default_rng(12); a1,b1,c1=wor(8,2,61,.024); a2,b2,c2=wor(19,5,67,.016)
Bk=.50+.13*(b1-.5)+.07*(b2-.5)-.30*(1-ssn(0,.17,a1))-.055*(1-ssn(0,.16,a2))+.05*c1+.011*pn(3,34,71)+.008*pn(5,80,72)+.022*pn(46,5,74)+.016*pn(70,70,73); Bk=cv2.GaussianBlur(Bk.astype(np.float32),(0,0),1.3); Lt=np.zeros((n,n),np.float32)
for k in range(150):
  y=rb_.random()*n; x=rb_.random()*n
  for q in range(int(rb_.integers(1,4))):                 # 几个排成一行，中间一道缝，上下两片唇
    w5=rb_.uniform(20,72); h5=rb_.uniform(5.5,10.); x5=(x+q*rb_.uniform(60,150))%n; y5=(y+rb_.normal(0,5))%n; yy=np.arange(int(y5-h5*3),int(y5+h5*3)+1); xx=np.arange(int(x5-w5*1.4),int(x5+w5*1.4)+1); Y,X=np.meshgrid(yy,xx,indexing='ij'); Y=Y-3.*np.sin((X-x5)/w5*1.6+k); u=np.exp(-((X-x5)/w5)**2*2.2); lip=np.exp(-((Y-y5)/h5)**2*1.1)*u; slit=np.exp(-((Y-y5)/(h5*.26))**2)*np.exp(-((X-x5)/w5/.75)**2*2.6); v=lip*.22-slit*.42; ix=(yy[:,None]%n,xx[None]%n); np.add.at(Bk,ix,v*rb_.uniform(.30,.62)); np.maximum.at(Lt,ix,np.clip(lip*1.15-slit*.9,0,1))
Bk=np.clip(cv2.GaussianBlur(Bk,(0,0),.9),0,1); mc=np.clip(.5+.17*pn(4,3,81)+.07*pn(14,11,82),0,1); cv2.imwrite(OUT+'/bark5.png',(np.dstack([mc,np.clip(Lt,0,1),Bk])*255).astype(np.uint8))
# ---- 落花图：R 花瓣、G 先后（密度到了才出现）、B 明暗 ----
n=1024; pm_=np.zeros((n,n,3),np.float32); pm_[...,1]=.5; r=np.random.default_rng(4)
def petal(x,y,s,a,rank,sh):
  P=(PET-[.5,0])*[s,s*r.uniform(.75,1.05)]; c_,s_=np.cos(a),np.sin(a); P=P@np.array([[c_,s_],[-s_,c_]])
  for dx in(-n,0,n):
    for dy in(-n,0,n):
      Q=P+[x+dx,y+dy]
      if Q.max(0).min()<-4 or Q.min(0).max()>n+4: continue
      x0,y0=np.maximum(np.floor(Q.min(0)).astype(int)-4,0); x1,y1=np.minimum(np.ceil(Q.max(0)).astype(int)+5,n)
      if x1<=x0 or y1<=y0: continue
      m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.round((Q-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4); e=cv2.dilate(m,np.ones((7,7),np.uint8))>0; k=(m/255.)[...,None]; t=pm_[y0:y1,x0:x1]; yy,xx=np.mgrid[y0:y1,x0:x1]; g=np.clip(.5+((xx-x-dx)*c_+(yy-y-dy)*s_)/s,0,1)
      rim=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)),(0,0),2.2)/255.; t[...,2]*=1-.55*rim*(1-m/255.); t[...,1]=np.where(e,rank,t[...,1]); t[...,0]=np.maximum(t[...,0],m/255.); t[...,2]=t[...,2]*(1-k[...,0])+k[...,0]*np.clip(sh*(.46+.60*g),0,1)
for k in range(2300): u_=1-k/2300; petal(r.random()*n,r.random()*n,r.uniform(17,42),r.random()*6.283,.06+.86*u_**.75,r.uniform(.62,1.08))
cv2.imwrite(OUT+'/petal5.png',(pm_[...,::-1]*255).astype(np.uint8))
