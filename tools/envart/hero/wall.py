#!/usr/bin/env python3
"""手绘的木板 hero_plank、石砖 hero_brick（1024²，四边能接）。RGB = 颜色比例（线性平均 0.25），A = 高低，和 ground.py 一样的存法。
木板：一张 1.5 米见方，六块板竖着（顺着 v），接头错开，有钉子、节疤、磨亮的边。石砖：一张 2.4 米见方，六层，宽窄不一，角上磕过。用法 python3 wall.py [预览.jpg]"""
import cv2,numpy as np,sys
from ground import S,fn,blur,ss,warp,dabs,out,cav
Y,X=np.mgrid[0:S,0:S].astype(np.float32)
def plank():
  r=np.random.default_rng(5); n=6; W=S/n; h=np.zeros((S,S),np.float32); C=np.zeros((S,S,3),np.float32); wv=fn(3,91,2)*5; stretch=lambda f,sd:cv2.resize(fn(f,sd,3)[:S//8],(S,S),interpolation=cv2.INTER_CUBIC)
  g1=stretch(60,92); g2=stretch(170,93); fine=stretch(420,94)
  for i in range(n):
    x0=i*W; xs=(X-x0); m=(xs>=0)&(xs<W); cut=sorted(r.uniform(0,S,2)); cut=[cut[0],cut[0]+S*r.uniform(.38,.62)]
    for k in range(2):
      a,b=cut[k],cut[(k+1)%2]+(S if k else 0); L=b-a; ys=np.mod(Y-a,S); q=m&(ys<L); kn=[(r.uniform(.2,.8)*W,r.uniform(.12,.88)*L,r.uniform(9,20)) for _ in range(r.integers(0,3))]; u=xs+wv; bend=np.zeros((S,S),np.float32); kd=np.full((S,S),9.,np.float32)
      for kx,ky,kr in kn: d=np.hypot((xs-kx),(ys-ky)*.42); bend+=np.sign(xs-kx)*kr*1.5*np.exp(-(d/(kr*1.7))**2); kd=np.minimum(kd,d/kr)
      rings=.5+.5*np.sin((u-bend)*r.uniform(.16,.26)+3.2*np.interp(ys,np.linspace(0,S,9),r.normal(0,.7,9)).astype(np.float32)+g1*1.6); t=1+r.normal(0,.13); w=r.normal(0,1); e=np.minimum.reduce([xs,W-xs,ys,L-ys]); ed=ss(1,13,e+2.5*g2)
      lum=t*(1+.14*g1+.20*(rings-.5)+.07*g2+.05*fine); lum*=1-.55*np.exp(-kd**2*.9)-.22*np.exp(-((kd-1.25)/.3)**2); lum*=1+.22*np.exp(-((e-14)/7)**2); c=np.dstack([lum*(1+.05*w),lum,lum*(1-.10*w)])*(.16+.84*ed)[...,None]; hh=ed*(.72+.10*r.random()+.05*(rings-.5)+.03*g2-.10*np.exp(-kd**2))
      for ny in(26,L-26):
        for nx in(W*.24,W*.76): d=np.hypot(xs-nx,ys-ny); nm=ss(8.5,6.5,d)[...,None]; c=c*(1-nm)+np.float32([.52,.56,.64])*(1+.5*ss(5,0,np.hypot(xs-nx+2,ys-ny+2)))[...,None]*nm; c*=(1-.5*np.exp(-((d-9.5)/2.2)**2))[...,None]; hh=hh+.05*nm[...,0]
      C[q]=c[q]; h[q]=hh[q]
  C*=(1+.09*dabs(95,900,120,14,.8,np.pi/2))[...,None]; return out('hero_plank',np.clip(C,.05,3.2),blur(h,1.2),80)
def brick():
  r=np.random.default_rng(9); rows=6; Hh=S/rows; h=np.zeros((S,S),np.float32); C=np.zeros((S,S,3),np.float32); g=fn(8,101,4); f=fn(60,102,3); wx,wy=fn(10,103,3)*5,fn(10,104,3)*5; Xw,Yw=np.mod(X+wx,S),np.mod(Y+wy,S); C[:]=np.float32([.42,.40,.36]); C*=(1+.18*f)[...,None]; h[:]=.12+.03*f
  for j in range(rows):
    ws=r.uniform(.7,1.5,5); ws=ws/ws.sum()*S; x0=r.uniform(0,S)
    for w in ws:
      xs=np.mod(Xw-x0,S); ys=Yw-j*Hh; q=(xs<w)&(ys>=0)&(ys<Hh); x0+=w; rr=r.uniform(14,30); dx=np.maximum(np.abs(xs-w/2)-(w/2-9-rr),0); dy=np.maximum(np.abs(ys-Hh/2)-(Hh/2-9-rr),0); d=rr-np.hypot(dx,dy)
      for _ in range(r.integers(1,4)):  # 磕掉的角
        a=r.integers(4); px,py=(0 if a%2 else w),(0 if a<2 else Hh); k=r.uniform(.5,1.6); d=np.minimum(d,(np.abs(xs-px)*k+np.abs(ys-py)/k)*.62-r.uniform(14,40))
      top=ss(0,16,d+3*f); m=(ss(0,5,d+2*f)*q)[...,None]; tl=r.normal(0,.05,2); t=1+r.normal(0,.15); wm=r.normal(0,1); pit=ss(1.15,1.7,fn(130,110+j,2)*1.5); lum=t*(1+.13*g+.08*f-.13*pit+.24*np.exp(-((d-15)/8)**2)); hh=.16+top*(.62+.10*r.random()+tl[0]*(xs/w-.5)*2+tl[1]*(ys/Hh-.5)*2+.05*g-.06*pit)
      C=C*(1-m)+np.dstack([lum*(1+.03*wm),lum,lum*(1-.045*wm)])*m; h=h*(1-m[...,0])+hh*m[...,0]
  C*=(1+.10*dabs(105,1400,46,14,.8))[...,None]; c1=np.clip(cav(h,9)*2.6,-.3,.8); C*=(1-.6*np.clip(c1,0,1)+.22*np.clip(-c1,0,1))[...,None]; return out('hero_brick',np.clip(C,.05,3.2),blur(h,1.2),80)
if __name__=='__main__':
  P=[]
  for (c,h),k in((plank(),[.40,.24,.12]),(brick(),[.42,.40,.36])): L=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)*4*np.float32(k)*.62; gy,gx=np.gradient(h*22); n=1/np.sqrt(gx*gx+gy*gy+1); lit=np.clip((-gx*.45-gy*.45+.77)*n,0,1)*1.05+.22; P.append((np.clip(L*lit[...,None],0,1)**(1/2.2)*255)[...,::-1].astype(np.uint8))
  if len(sys.argv)>1: cv2.imwrite(sys.argv[1],np.hstack(P))
