#!/usr/bin/env python3
"""第五章「听见旋律的森林」地形：樱花小路、雾林、石琴空地、花湖、两座小岛、巨树岛。输出到 $OUT（默认 /home/claude/e5）
坐标：第五章局部 XZ，范围 [-112,112]×[-128,96]，从南往北走 = z 变小。可走区 y=0，和 ch5_layout.ts 一致；水面 -0.28。"""
import numpy as np, cv2, json, os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from lib_terrain import *
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
OUT=os.environ.get('OUT','/home/claude/e5'); N=2048; X0,Z0,S=-112.,-128.,224.; C=S/N; G=Grid(X0,Z0,S,N); X,Z,noise,sdline=G.X,G.Z,G.noise,G.sdline; LV=-.28
WALK=[(-6,6,34,52),(-18,18,12,34),(-2.5,2.5,8,12),(-8,8,-8,8),(-24,-8,-7,7),(8,24,-7,7),(-9,9,-24,-8),(-14,14,-86,-62)]; ISL=[(10,-34,3.5),(-8,-46,4.5)]
n1=noise(7,1,3); n2=noise(2.2,2,2); n3=noise(26,3,3,.42); n4=noise(64,4,4,.4); n5=noise(1.1,5,2)
inw=np.zeros((N,N),bool)
for a,b,c,d in WALK: inw|=(X>a)&(X<b)&(Z>c)&(Z<d)
for x,z,r in ISL: inw|=np.hypot(X-x,Z-z)<r
dw=edt(~inw).astype(np.float32)*C; din=edt(inw).astype(np.float32)*C
# ---------- 花湖 ----------
SH=[(-9,-24.4),(-13,-22.6),(-22,-19.4),(-33,-21),(-44,-29),(-49,-41),(-46,-55),(-37,-65),(-26,-66.5),(-17.5,-64.4),(-14,-62.0),(-5,-61.9),(5,-61.9),(14,-62.0),(18,-65),(27,-67),(38,-62.5),(47,-51),(48,-38),(40,-26.5),(29,-20.6),(18,-19.6),(12,-22.4),(9,-24.4),(3,-24.3),(-3,-24.3)]
q=catmull([(a,b,0) for a,b in SH+SH[:3]],.5)[:,:2]; k0=np.argmin(np.hypot(*(q-SH[1]).T)); k1=len(q)-1-np.argmin(np.hypot(*(q[::-1]-SH[1]).T)); q=q[k0:k1+1]
m=np.zeros((N,N),np.uint8); cv2.fillPoly(m,[np.round((q-[X0,Z0])/C*16).astype(np.int32)],1,shift=4); lake=edt(m>0)*C-edt(m==0)*C
main=-lake+(n1*1.0+n3*1.4)*ss(1.5,6,dw)+.18*n2
i_=np.maximum.reduce([r+.42-np.hypot(X-x,Z-z)+(.34*n1+.22*n2)*1. for x,z,r in ISL]+[r-np.hypot(X-x,(Z-z)*1.1)+.4*r*n1+.2*n2 for x,z,r in((-24,-33,2.6),(27,-46,3.2),(-31,-50,2.2),(20,-57,1.5),(34,-33,1.7))])
sh=np.maximum(main,i_); sh=np.where(inw,np.maximum(sh,np.minimum(.12+din*.5,.6)),sh); land=sh>0; sd=gf(np.where(land,edt(land)*C,-edt(~land)*C).astype(np.float32),.8)
_s1,_s2,_s3=gf(sd,7),gf(sd,18),gf(sd,42); _w=lambda e0,e1:ss(e0,e1,np.abs(sd)); hs=sd*(1-_w(.35,.9))+_s1*_w(.35,.9); hs=hs*(1-_w(1.2,2.8))+_s2*_w(1.2,2.8); hs=hs*(1-_w(3.5,7.))+_s3*_w(3.5,7.); hs=np.where(inw,sd,hs)*1.   # 离岸越远越抹平：岸线上的小锯齿不会变成一道道放射状的棱，把坡面和岸边拉花
# ---------- 高度：可走区平，四周缓缓抬成林坡；正北留一道口子看远山 ----------
H=np.where(hs>0,LV*(1-ss(0,.75,hs)),LV-1.9*(1-np.exp(-(np.clip(-hs,0,None)/3.0)**1.2)))
on=main>-1.5; berm=(.55+.35*n1+.3*n3)*ss(.35,2.6+.8*n3,dw); hill=ss(4,30,dw)*(3.0+2.2*n3+.6*n1)+ss(20,64,dw)*(7+6*n4+2*n3)
opn=1-.72*ss(26,8,np.abs(X-3))*ss(-90,-104,Z)-.35*ss(16,5,np.abs(X))*ss(56,66,Z)
H=np.where((sd>0)&on,H+(berm+hill)*opn*ss(.2,10,hs)*ss(.3,1.2,dw),H)
H=np.where((sd>0)&~on,H+(1-np.exp(-(np.clip(i_,0,None)/1.6)**1.4))*(.5+.5*n1)*ss(.2,1.2,dw)*(~inw),H)
gk=ss(9,4,np.hypot(X-20,Z+88)); H=H*(1-gk)+gk*np.maximum(H,2.4)                    # 树枝桥那头的坡
_e0,_e1=np.array([9.5,-82.4]),np.array([20.,-86.6]); _el=np.linalg.norm(_e1-_e0); _ed=(_e1-_e0)/_el; _eu=((X-_e0[0])*_ed[0]+(Z-_e0[1])*_ed[1])/_el; _ew=np.abs((X-_e0[0])*_ed[1]-(Z-_e0[1])*_ed[0]); _cap=np.clip(3.2*_eu-.75,-.05,None); _k=ss(2.9,1.7,_ew)*ss(-.05,.06,_eu)*ss(1.0,.90,_eu); H=np.where(inw,H,H*(1-_k)+np.minimum(H,_cap)*_k)   # 上山木梯底下的坡压低
H=np.where(inw,H*(1-ss(.0,.40,sd+.10*n3))*(sd<.6),H); st=np.hypot(*np.gradient(gf(H,2),C)); H=(H+np.where(dw>.8,ss(.8,1.5,st)*(np.abs(noise(3.6,21,2))-.35)*.4,0)).astype(np.float32)
# ---------- 路、砾石、岩石 ----------
PATHS=[([(0,54),(.3,48),(-.3,42),(.5,37),(0,33.5)],1.75),([(0,33.5),(-3.6,31.4),(-7.2,29.4),(-4.6,26.4),(2,25.6),(8,23.6),(5.2,20),(-.6,18.2),(-3.4,16.0),(-1.0,13.6),(0,12)],.85),([(0,12),(0,8),(0,5.4)],1.15),
 ([(-3.8,1),(-9.4,-.4),(-13,-.2),(-17,.7)],1.0),([(3.8,1),(9,.5),(13,.2),(16.6,.8)],1.0),([(15.6,.6),(17.2,.95),(18.6,1.1)],.42),([(-15.8,.4),(-18.2,.8),(-19.6,.9)],.42),([(-3.2,-14.6),(-4.0,-16.2),(-4.8,-17.2)],.42),([(-.4,-4.6),(-1.2,-9),(-2.6,-12.4),(-3.6,-15.4)],1.0),([(-1.4,-10),(1.2,-15),(2.8,-20),(3,-24.2)],1.15),([(3.4,14.8),(1.5,14),(0,12.6)],.7),
 ([(-2,-62),(-1.2,-65),(0,-68.4)],1.2),([(0,-66),(5,-66.6),(9.6,-68),(10.6,-73),(10.2,-79),(9.6,-82.6)],1.0),([(0,-66),(-5,-67),(-7,-70)],.85)]
pdm=np.full((N,N),99,np.float32)
for P,w in PATHS: d,_=sdline(catmull([(a,b,0) for a,b in P])); pdm=np.minimum(pdm,d-w)
pe=pdm+.30*n2+.26*n1+.12*n5; wp=ss(.30,-.30,pe)*(sd>.05); rh=np.hypot(X,Z+1); wp=np.maximum(wp,ss(4.9,4.2,rh+.3*n2)*ss(3.2,3.9,rh)*.9); wp=np.maximum(wp,ss(3.6,2.6,np.hypot(X-3.6,Z-39.5)+.35*n2)*.8)
for tx_,tz_ in((-20,1),(19,1),(-5,-17.5)): wp=np.maximum(wp,ss(2.7,1.1,np.hypot(X-tx_,Z-tz_)+.75*n2+.55*n1)*.85*(sd>.05))      # 小路走到树根散成一片踩秃的土，不齐口断掉
gx,gz=np.gradient(gf(H,1.2),C)[::-1]; slope=np.hypot(gx,gz); wr=ss(.70,1.15,slope+.18*n2)*(dw>.4)*(sd>0); wr=np.maximum(wr,ss(.7,.2,np.abs(sd-.3))*ss(.15,.7,n1)*(~on)*(dw>.3)*.7)
ws=np.where(sd<.03,1,ss(.92,.08,sd+.34*n1+.22*n5+.72*np.clip(n1*1.6+n5*.9,-.5,1.4))); ws=np.maximum(ws,ss(3.55,3.30,rh)); wr*=1-.85*(sd<0); wp*=(1-wr)*(1-ss(3.6,3.3,rh)); ws*=1-wr*.8      # 石琴四周一圈耙过的白砂
# ---------- 色调：春天的嫩绿，雾林偏青苔，树下偏粉暖 ----------
t=np.clip(.5+.5*n3+.25*n1,0,1); col=np.ones((N,N,3),np.float32)
def tint(m,c):
  global col; col=col*(1-m[...,None])+m[...,None]*col*np.array(c,np.float32)
tint(ss(.45,.95,t),(1.09,1.03,.85)); tint(ss(.5,.0,t)*.9,(.88,.99,.95)); tint(ss(8,30,dw)*.5,(.84,.94,1.0)); tint(ss(33,28,Z)*ss(10,15,Z)*ss(24,17,np.abs(X))*.75,(.82,.94,.90)); tint(ss(3.58,3.34,rh),(1.10,1.09,1.10)); tint(ss(34,38,Z)*ss(9,5,np.abs(X))*.5,(1.10,1.02,.92))
json.dump(dict(X0=X0,Z0=Z0,S=S,river=[(-50,-42),(0,-42),(50,-42)]),open(OUT+'/meta.json','w')); f4=lambda a:a.astype(np.float32)
np.savez(OUT+'/terrain.npz',H=H,sd=sd,dw=dw,din=din,pd=np.full((N,N),9,np.float32),wp=f4(wp),wr=f4(wr),ws=f4(ws),col=col,slope=f4(slope),inw=inw,rap=np.zeros((N,N),np.float32),cl=np.full((N,N),-1,np.float32),on=on,pdm=pdm,isl=f4(i_))
H=np.where((sd>1)&(dw>1.5),np.maximum(H,.02),H); print('H',H.min(),H.max(),'可走区最大起伏',np.abs(H[inw&(sd>.5)]).max(),'可走区里的水',int((inw&(sd<0)).sum()))
L=np.array([-.45,.62,-.64]); nx,nz=-gx,-gz; nl=np.sqrt(nx*nx+nz*nz+1); sh_=np.clip((nx*L[0]+L[1]+nz*L[2])/nl,0,1)*.9+.25; base=np.array([.42,.56,.2])*col
for w,c in((wp,(.72,.54,.33)),(ws,(.8,.76,.66)),(wr,(.52,.5,.46))): base=base*(1-w[...,None])+w[...,None]*np.array(c)
base=np.where((H<LV)[...,None],np.array([.25,.5,.56])*np.clip(1+(H[...,None]+.28)/3,.3,1),base); im=(np.clip(base*sh_[...,None],0,1)**(1/1.6)*255)[...,::-1].astype(np.uint8).copy(); px=lambda x,z:(int((x-X0)/C),int((z-Z0)/C))
for a,b,c,d in WALK: cv2.rectangle(im,px(a,c),px(b,d),(60,60,255),2)
cv2.imwrite(OUT+'/prev.jpg',cv2.resize(im,(900,900),interpolation=cv2.INTER_AREA))
