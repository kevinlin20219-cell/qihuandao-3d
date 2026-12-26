#!/usr/bin/env python3
"""第三章星光湖地形：南岸（营火、湖岸）+ 湖心小岛 + 灯塔岛 + 几座小岛 + 四周林坡。输出到 $OUT（默认 /home/claude/w3）
坐标：第三章局部 XZ，范围 [-112,112]×[-128,96]，y 向上，从南往北走 = z 变小。可走区（WALK 里的陆地）内 y=0，和碰撞一致；码头、平台、星光路是木头 / 光，不算陆地。"""
import numpy as np, cv2, json, os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from lib_terrain import *
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
OUT=os.environ.get('OUT','/home/claude/w3'); N=2048; X0,Z0,S=-112.,-128.,224.; C=S/N
G=Grid(X0,Z0,S,N); X,Z,noise,sdline=G.X,G.Z,G.noise,G.sdline
WALK=[(-12,12,28,44),(-26,26,16,28),(-25,-15,-18,-10),(-6,22,-64,-42)]
ROUTE=[(14,8.4),(18,1),(10,-8),(0,-16),(4,-28),(8,-40.4)]
n1=noise(7,1,3); n2=noise(2.2,2,2); n3=noise(26,3,3,.42); n4=noise(64,4,4,.4); n5=noise(1.1,5,2)
# ---------- 湖岸线：闭合曲线里面是水 ----------
SH=[(-30,15.3),(-20,15.35),(-8,15.2),(4,15.25),(14,15.3),(28,15.2),(38,11),(49,2),(56,-13),(59,-30),(54,-49),(60,-69),(53,-88),(36,-99),(16,-103),(-5,-100),(-26,-103),(-44,-93),(-55,-75),(-51,-55),(-59,-37),(-56,-17),(-48,0),(-39,10)]
q=catmull([(a,b,0) for a,b in SH+SH[:3]],.5)[:,:2]; k0=np.argmin(np.hypot(*(q-SH[1]).T)); k1=len(q)-1-np.argmin(np.hypot(*(q[::-1]-SH[1]).T)); q=q[k0:k1+1]
m=np.zeros((N,N),np.uint8); cv2.fillPoly(m,[np.round((q-[X0,Z0])/C*16).astype(np.int32)],1,shift=4)
lake=edt(m>0)*C-edt(m==0)*C                                              # >0 湖里
calm=(np.abs(X)<27)*ss(24,19,np.abs(Z-9))                                # 可走岸边：岸线只小幅弯
main=-lake+(n1*1.6+n3*2.2)*(1-calm)*ss(16,8,Z*1.)*1.+n2*.22*(1-calm)+calm*(.32*n2+.18*n1)
def rrect(x0,x1,z0,z1,r): # 圆角矩形有符号距离：>0 里面
  dx=np.maximum(np.maximum(x0+r-X,X-(x1-r)),0); dz=np.maximum(np.maximum(z0+r-Z,Z-(z1-r)),0); ins=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Z-z0,z1-Z)); return np.where((dx>0)|(dz>0),r-np.hypot(dx,dz),np.minimum(ins,r) if False else ins)
bump=lambda x,z,r,a: a*np.exp(-((X-x)**2+(Z-z)**2)/(r*r))
# 湖心小岛：比可走区大一圈；南边浮叶口子（x≈-20）贴着可走区
c_=rrect(-26.2,-13.9,-19.6,-9.45,2.6)+.45*n1*ss(1.5,4,np.abs(X+20)+np.maximum(0,-9.5-Z))+.22*n2-bump(-20,-9.2,1.6,.35)+bump(-26,-17,3,.9)+bump(-14,-17.5,2.6,.7)
# 灯塔岛：东边、西北多出一块长树的地；南边上岸口、北边星光路口子贴着可走区
e_=rrect(-7.4,27.5,-66.6,-41.35,5)+.9*n1*ss(2,5,np.minimum(np.abs(X-8)+np.abs(Z+42)*.6,np.abs(X-8)+np.abs(Z+64)*.6))+.25*n2-bump(8,-40.9,3.2,.55)-bump(8,-67.5,5.4,3.6)+bump(25,-58,6,3.4)+bump(-7.5,-61,4.5,2.4)-bump(27,-43,6,3.2)+bump(-7.2,-49,2.2,.8)+bump(17,-66.5,3,1.0)
isl=[(-40,-33,4.2),(35,-27,4.8),(-31,-69,5.4),(43,-73,5.0),(-9,-84,3.4),(27,-88,3.8),(33,-6,2.2),(-36,-8,2.0)]
i_=np.full((N,N),-99,np.float32)
for x,z,r in isl: i_=np.maximum(i_,r-np.hypot(X-x,(Z-z)*1.12)+.32*r*n1+.2*n2)
sh=np.maximum.reduce([main,c_,e_,i_]).astype(np.float32); inw=np.zeros((N,N),bool)
for a,b,c,d in WALK: inw|=(X>a)&(X<b)&(Z>c)&(Z<d)
dw=edt(~inw).astype(np.float32)*C; din=edt(inw).astype(np.float32)*C
sh=sh+np.where(sh>-6,.42*np.sin(X*1.9+2.2*np.sin(Z*.83)+.7)*np.cos(Z*1.7+1.9*np.sin(X*.71))+.16*np.sin(X*5.3+1.4*np.sin(Z*2.9))*np.cos(Z*4.7+X*.6),0)*ss(.5,1.8,dw)      # 岸线再碎一点：一小弯一小弯的，没有一刀切的直边
dr0,_=sdline(catmull([(a,b,0) for a,b in ROUTE]))
sh=np.where((dw>0)&(dw<2.6)&(dr0>2.2)&(np.abs(X+20)>2.2)&~((np.abs(X-8)<7)&(Z<-60)&(np.abs(X-8)<4)),np.maximum(sh,-dw+.95*np.clip(np.sin(X*1.15+1.3*np.sin(Z*.9))*np.cos(Z*1.05+1.1*np.sin(X*.8))+.35*np.sin(X*3.1+Z*2.3),0,1.2)),sh)      # 可走区外沿：一段一段往水里多伸出去一点，岸线不再是直的
sh=np.where(inw,np.maximum(sh,np.minimum(.12+din*.5,.6)),sh); land=sh>0
sd=gf(np.where(land,edt(land)*C,-edt(~land)*C).astype(np.float32),1.0)
# ---------- 高度 ----------
dr,_=sdline(catmull([(a,b,0) for a,b in ROUTE])); shoal=np.exp(-np.maximum(0,np.hypot((X-13)/.86,(Z+17)*.82)-3.9+.9*n1+.35*n2)**2/2.6) # 芦苇滩：水下一片浅
H=np.where(sd>0,-.35*(1-ss(0,.95,sd)),-.35-2.1*(1-np.exp(-(np.clip(-sd,0,None)/3.4)**1.25))-.12*np.clip(-sd,0,1)*(n2+1)*.5)
H=np.where(sd<0,np.maximum(H,-.35-2.1*(1-shoal*.86)+.12*n2*shoal),H); H=np.where((sd<0)&(dr<2.2),np.minimum(H,-1.15),H)
on=main>-1.5                                                             # 大陆（不是小岛）
bw=2.6+2.2*np.clip(n3+.4*n1,-.7,1.2); berm=(1.2+.5*n1+.4*n3)*ss(.1,bw,dw)
hill=ss(3,26,dw)*(3.6+2.4*n3+.7*n1)+ss(16,60,dw)*(9+7*n4+2.0*n3)
cliff=ss(.25,.55,n3)*ss(30,44,dw)                                         # 湖边只有几段是崖，其余是缓坡
sdn=sd+(3.4*noise(9.5,41,2)+1.5*noise(4.2,43,2))*ss(.5,4,sd)                # 崖面前凸后凹，不是一整片平滑的幕布
val=ss(.6,8,sdn)*cliff+ss(.6,30,sd)*(1-cliff)*(1-ss(6,2,dw))+ss(.3,9,sd)*(1-cliff)*ss(6,2,dw)
opn=1-.75*ss(20,6,np.abs(X-8))*ss(-88,-104,Z)                            # 正北压低：温室和天际露出来
H=np.where((sd>0)&on,H+val*(berm*ss(-2,3,Z-14)*0+berm+hill)*opn*ss(0,.6,sd),H)
_st=np.hypot(*np.gradient(gf(H,3),C)); _k=cliff*ss(26,36,dw)*ss(.9,1.6,_st)*(sd>0)*on; _k=gf(_k.astype(np.float32),2.); _t=(H+1.1*n3+.55*n1)/4.3; _f=_t-np.floor(_t); _T=4.3*(np.floor(_t)+ss(.30,.86,_f))-1.1*n3-.55*n1   # 崖面分层：一级一级的石台，不是一面滑坡
H=np.where(sd>0,H*(1-_k*.85)+np.maximum(_T,-.2)*_k*.85,H)
eh=(ss(22.4,26.5,X)*ss(-40,-46,Z)*(2.3+.8*n1)+ss(-5.8,-9,X)*ss(-57,-61,Z)*(1.0+.4*n1))*ss(.2,2.2,sd)       # 灯塔岛东侧岩台
ch=(ss(.2,2.2,np.maximum(-25-X,-18.2-Z))*(.7+.4*n1))*ss(.2,1.2,sd)*(np.abs(Z+14)<8)*(X<-12)*(X>-30)
ih=np.where(i_>0,1-np.exp(-(np.clip(i_,0,None)/2.2)**1.4),0)*(1.5+.9*n1+.6*n3)
H=np.where((sd>0)&~on,H+np.maximum.reduce([eh,ch,ih*np.where(i_>=np.maximum(c_,e_),.42,1)]),H)         # 小岛本身压低，露出来的主要是石头
gk=ss(9,3,np.hypot(X-8,Z+112)); H=H*(1-gk)+gk*np.where(sd>0,3.0,H)        # 温室脚下一块平台
rg_=ss(-117.8,-122.5,Z)*ss(46,34,np.abs(X-8)); H=np.where(rg_>0,np.maximum(H,H+(np.maximum(H,6.5+2.2*n1+1.5*n3)-H)*rg_),H)                    # 温室后面一道坡：挡住地图尽头那条白边
H=np.where(inw,H*(1-ss(.0,.52,sd+.16*n3))*(sd<.75),H)                    # 能走到的水边：缓缓斜下去，边线弯弯曲曲
rockn=np.abs(noise(3.6,21,2,.5)); steep=np.hypot(*np.gradient(gf(H,2),C)); H=H+np.where(dw>.6,ss(.7,1.4,steep)*(rockn-.35)*.55*ss(.6,2,dw),0)
H=np.where((sd<.05)&(dw<1.25)&(Z<-40)&(X>-8)&(X<24),np.maximum(H,-.40-.34*np.clip(dw+.30*n3+.12*n4,0,3)),H)           # 灯塔岛岸边：一圈看得见底的浅滩，水和岸慢慢过渡
H=H.astype(np.float32)
# ---------- 分层：路 / 岩 / 滩 ----------
PATHS=[([(.5,42),(0,38),(-.4,33),(.6,28.5),(1.5,24.6)],1.2),([(1.5,24.6),(-4,22.4),(-10,20.6),(-15,20),(-20,17.6),(-20,15.4)],1.1),([(1.5,24.6),(7,22.4),(12,20.4),(14,17.8),(14,15.4)],1.15),([(8,22),(14,22.6),(20,21.6)],.9),([(2.4,40.6),(3,41)],1.9),
 ([(-20,-14.6),(-20,-12.4),(-20,-9.6)],.95),([(8,-41.5),(8,-46),(8.2,-50),(8,-52.6)],1.25),([(8,-46),(3.4,-46),(-1.6,-46.4),(-3,-50),(-3.2,-55)],.95),([(8,-46.4),(11.6,-46.4),(14.8,-45.8)],1.0),
 ([(8.4,-50.6),(12.4,-52.6),(13,-57),(11,-61.4),(8,-64)],1.0),([(7.6,-50.6),(3.8,-52.6),(3,-57),(5,-61.4),(8,-64)],.9)]
pdm=np.full((N,N),99,np.float32)
for P,w in PATHS: d,_=sdline(catmull([(a,b,0) for a,b in P])); pdm=np.minimum(pdm,d-w)
pe=pdm+.34*n2+.3*n1+.14*n5; wp=ss(.32,-.32,pe)*(sd>0.05)
wp=np.maximum(wp,ss(4.4,3.5,np.hypot(X-8,Z+56)+.4*n2)*.8)                 # 灯塔脚下一圈踩实的土
gx,gz=np.gradient(gf(H,1.2),C)[::-1]; slope=np.hypot(gx,gz)
wr=ss(.62,1.05,slope+.18*n2)*(dw>.3)*(sd>.0); wr=np.maximum(wr,ss(.8,.2,np.abs(sd-.35))*ss(.1,.6,n1)*(~on)*(dw>.4)*.8)
shoreb=ss(1.25,.30,sd+.45*n1+.2*n5); ws=np.where(sd<.05,1,shoreb)
ws=np.maximum(ws,ss(3.0,1.0,np.hypot(X-8,Z+42)+.8*n1)); wr*=1-.85*(sd<0); wp*=(1-wr); ws*=1-wr*.8
# ---------- 色调（夜里偏青、林子深处偏蓝）----------
t=np.clip(.5+.5*n3+.25*n1,0,1); col=np.ones((N,N,3),np.float32)
def tint(m,c):
  global col; col=col*(1-m[...,None])+m[...,None]*col*np.array(c,np.float32)
tint(ss(.45,.95,t),(1.14,1.06,.80)); tint(ss(.5,.0,t)*.9,(.76,.94,.90)); tint(ss(6,0,sd)*(sd>0)*.5,(.82,1.0,.94)); tint(ss(8,30,dw)*.6,(.80,.92,1.0))
river=np.array([(-60,-40),(0,-40),(60,-40)],float)
json.dump(dict(X0=X0,Z0=Z0,S=S,river=river.tolist()),open(OUT+'/meta.json','w'))
f4=lambda a:a.astype(np.float32)
np.savez(OUT+'/terrain.npz',H=H,sd=sd,dw=dw,din=din,pd=np.full((N,N),9,np.float32),wp=f4(wp),wr=f4(wr),ws=f4(ws),col=col,slope=f4(slope),inw=inw,rap=np.zeros((N,N),np.float32),cl=np.full((N,N),-1,np.float32),on=on,shoal=f4(shoal),dr=f4(dr),isl=f4(i_))
print('H',H.min(),H.max(),'walk max|y|',np.abs(H[inw&(sd>.5)]).max(),'可走区里的水',int((inw&(sd<0)).sum()),'航线最浅',float(H[dr<1.7].max()),'浮叶路最浅',float(H[(np.abs(X+20)<.8)&(Z>-9.6)&(Z<9)].max()))
L=np.array([-.45,.62,-.64]); nx,nz=-gx,-gz; nl=np.sqrt(nx*nx+nz*nz+1); sh_=np.clip((nx*L[0]+L[1]+nz*L[2])/nl,0,1)*.9+.25
base=np.array([.42,.56,.2])*col
for w,c in((wp,(.72,.54,.33)),(ws,(.7,.64,.5)),(wr,(.52,.5,.46))): base=base*(1-w[...,None])+w[...,None]*np.array(c)
base=np.where((H<-.35)[...,None],base*.25+np.array([.1,.3,.36])*(.5+.5*np.clip(1+(H[...,None]+.35)/2,0,1)),base); im=np.clip(base*sh_[...,None],0,1)**(1/1.6)*255; im=im[...,::-1].astype(np.uint8).copy()
px=lambda x,z:(int((x-X0)/C),int((z-Z0)/C))
for a,b,c,d in WALK+[(-21.5,-18.5,-2,1),(-21.5,-18.5,9,16),(12.5,15.5,10,16),(4,12,-76,-64)]: cv2.rectangle(im,px(a,c),px(b,d),(60,60,255),2)
cv2.polylines(im,[np.array([px(*p) for p in ROUTE])],False,(80,220,255),2); cv2.imwrite(OUT+'/prev.jpg',cv2.resize(im,(1100,1100),interpolation=cv2.INTER_AREA))
