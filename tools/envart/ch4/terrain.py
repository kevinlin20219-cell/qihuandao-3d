#!/usr/bin/env python3
"""第四章种子温室地形：温室里（花圃、门厅、种子库地面 y=0，四周是疯长的苗圃）、前院、外面的草坡，东北出口外抬到 3 米接上栈桥。输出到 $OUT（默认 /home/claude/w4）
坐标：第四章局部 XZ，范围 [-112,112]×[-107,117]，从南往北走 = z 变小。可走区里 y=0，和碰撞一致。"""
import numpy as np, cv2, json, os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from lib_terrain import *
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
OUT=os.environ.get('OUT','/home/claude/w4'); N=2048; X0,Z0,S=-112.,-107.,224.; C=S/N
G=Grid(X0,Z0,S,N); X,Z,noise,sdline=G.X,G.Z,G.noise,G.sdline
WALK=[(-10,10,36,52.7),(-5,5,26,36),(-11,14,-9,24),(14,24,-4,8),(24.6,30,-4,8),(-11,-5,26.5,29.5)]; UP=[(-17,-11,18,30),(-17,-14,-12,18),(-17,8,-24,-12),(8,18,-21,-15)]
rect=lambda a,b,c,d,X=X,Z=Z:np.hypot(np.maximum(np.maximum(a-X,X-b),0),np.maximum(np.maximum(c-Z,Z-d),0))
n1=noise(7,1,3); n2=noise(2.2,2,2); n3=noise(26,3,3,.42); n4=noise(64,4,4,.4); n5=noise(1.1,5,2)
inw=np.zeros((N,N),bool); up=np.zeros((N,N),bool)
for a,b,c,d in WALK: inw|=(X>a)&(X<b)&(Z>c)&(Z<d)
for a,b,c,d in UP: up|=(X>a)&(X<b)&(Z>c)&(Z<d)
dw=edt(~inw).astype(np.float32)*C; din=edt(inw).astype(np.float32)*C; du=edt(~up).astype(np.float32)*C
rD=np.hypot(X+5.2,Z-3.); dome=rD<29.6
H=ss(.25,2.2,dw)*(.16+.22*n1+.10*n3)*dome                                                        # 苗圃：小起伏
H=H+dome*(ss(3,7,dw)*ss(-17.6,-20.5,X)*(.35+.4*n1)+ss(2,5,dw)*ss(14.6,16.5,X)*ss(6.6,9,np.abs(Z-2))*(.25+.3*n1))
out=~dome; far=np.hypot(X-0,(Z-12)*.92); H=np.where(out,(ss(1,8,dw)*(.10+.12*n1)+ss(38,96,far)*(8+7*n4+3*n3)+ss(53,65,Z)*ss(10,30,np.abs(X))*(1.2+.8*n3))*ss(.4,3,rD-29.6)*ss(.2,1.2,dw),H)
P=catmull([(14,-18,0),(22,-18.6,0),(32,-21.5,0),(43,-27,0),(52,-37,0),(55,-51,0),(48,-66,0),(33,-78,0)],.4); dp_,_=sdline(P); wd=5.5+ss(16,40,X)*9      # 出口外的草坡：3 米高
hill=3.0+ss(20,60,X)*1.6+.15*n1*ss(1.6,4,dp_); k=ss(wd+9,wd,dp_+1.2*n1)*ss(29.55,30.0,rD)*ss(.3,6.5,rect(24.6,30,-4,8)); H=np.where(out,np.maximum(H,0)*(1-k)+np.maximum(hill,H)*k,H)
H=np.where(out&(dp_<2.6)&(X<19),2.985*ss(29.55,29.8,rD)+0*H,H)                                      # 和栈桥板面齐平
H=np.where(out&(rect(8,18.5,-21.1,-14.9)<.12),np.minimum(H,2.84),H)                                # 板子底下压低一点，草坡不戳上来
Hs=gf(H,26); H=np.where(out,H+(Hs-H)*ss(31.5,38,rD)*ss(1.5,6,dw)*ss(.0,3.,np.abs(X-13)+np.abs(Z+18)-12),H)                       # 坡脚放缓：平地慢慢变成坡，不再有一条硬折线
H=np.where(inw,-.006,H); H=np.where((~inw)&(dw<.35)&dome,np.minimum(H,.02),H).astype(np.float32)
# ---- 路 / 岩 / 碎石 ----
gz,gx=np.gradient(gf(H,1.2),C); slope=np.hypot(gx,gz)
gard=(X>-11.3)&(X<14.3)&(Z>-9.3)&(Z<24.3); hall=(np.abs(X)<5.3)&(Z>25.8)&(Z<36.3); seed=(X>14)&(X<24.3)&(Z>-4.3)&(Z<8.3)
from arch4_paths import PATHS4
pd_=np.full((N,N),99,np.float32)
for Q,w in PATHS4: d,_=sdline(catmull([(a,b,0) for a,b in Q])); pd_=np.minimum(pd_,d-w)
wp=np.where(dome,np.clip(.62+.35*n2+.25*n1,0,1),0); wp=np.where(gard,np.clip(.30+.5*n2+.35*n1+.5*ss(.5,-.3,pd_+.25*n2),0,1),wp); wp=np.where(hall|seed,1,wp); wp=np.where(up,np.clip(.85+.2*n2,0,1),wp)
yard=np.minimum(np.hypot((X)/1.,(Z-43.2)/.82)-5.2,np.maximum(np.abs(X)-1.7,np.maximum(36-Z,Z-60)))+.30*n2+.22*n1; yard=np.minimum(yard,np.hypot(X-4,Z-39)-2.0+.3*n2); dq_,_=sdline(catmull([(0,52,0),(0,60,0),(-3.5,67,0),(-10,74,0),(-19,82,0),(-31,92,0),(-48,104,0)],.4)); yard=np.minimum(yard,dq_-1.55+.22*n2+.16*n1); ws=ss(.35,-.25,yard)*out
ws=np.maximum(ws,ss(.4,-.2,dp_-1.5+.3*n2)*out*(X>15)*.9); wr=ss(.75,1.2,slope+.2*n2)*(dw>.5)*out
wp=np.where(out,ss(.55,.95,n1*.6+n2*.5)*.16*(1-ws),wp)
# ---- 色调 ----
t=np.clip(.5+.5*n3+.25*n1,0,1); col=np.ones((N,N,3),np.float32)
def tint(m,c):
  global col; m=np.clip(m,0,1); col=col*(1-m[...,None])+m[...,None]*col*np.array(c,np.float32)
tint(ss(.45,.95,t),(1.12,1.05,.84)); tint(ss(.5,.0,t)*.8,(.84,.97,.86)); tint(dome*.6,(.86,1.0,.80)); tint(up*.6,(.72,.80,.76)); tint(ss(30,80,far)*.5,(.90,1.0,.95)); tint(dome*ss(-17,-19.5,X)*.9,(.72,.92,.96)); tint(dome*seed*1.,(1.12,1.0,.86))
tint(gard*ss(.05,.55,n2)*.85,(.70,.84,.84)); tint(gard*ss(.15,.7,n1)*.55,(1.16,1.05,.70)); tint(gard*ss(5.2,1.0,din+.8*n2)*1.,(.56,.66,.72)); tint(gard*1.,(.93,.95,.95))   # 花圃的草皮：一团深一团浅，不是一整片同样的绿
json.dump(dict(X0=X0,Z0=Z0,S=S,river=[[-60,-40],[0,-40],[60,-40]]),open(OUT+'/meta.json','w')); f4=lambda a:np.asarray(a).astype(np.float32); z=np.zeros((N,N),np.float32)
np.savez(OUT+'/terrain.npz',H=H,sd=z+99,dw=dw,din=din,pd=z+9,wp=f4(wp),wr=f4(wr),ws=f4(ws),col=col,slope=f4(slope),inw=inw,rap=z,cl=z-1,on=out,up=up,du=du,rD=f4(rD),dp=f4(dp_),gard=gard,path=f4(pd_))
print('H',H.min(),H.max(),'可走区',np.abs(H[inw]).max())
L=np.array([-.6,.7,.35]); sh=np.clip((-gx*L[0]+L[1]-gz*L[2])/np.sqrt(gx*gx+gz*gz+1),0,1)*.9+.25; b=np.array([.42,.56,.2])*col
for w,c in((wp,(.52,.38,.24)),(ws,(.8,.74,.6)),(wr,(.52,.5,.46))): b=b*(1-w[...,None])+w[...,None]*np.array(c)
im=(np.clip(b*sh[...,None],0,1)**.7*255)[...,::-1].astype(np.uint8).copy(); px=lambda x,z:(int((x-X0)/C),int((z-Z0)/C))
for a,b_,c,d in WALK: cv2.rectangle(im,px(a,c),px(b_,d),(60,60,255),3)
for a,b_,c,d in UP: cv2.rectangle(im,px(a,c),px(b_,d),(255,160,60),3)
cv2.circle(im,px(-5.2,3),int(29.5/C),(255,255,255),2); cv2.imwrite(OUT+'/prev.jpg',cv2.resize(im,(900,900),interpolation=cv2.INTER_AREA))
