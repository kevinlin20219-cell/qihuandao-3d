#!/usr/bin/env python3
"""第二章河谷地形：连续高度场 + 贴图（法线/AO、分层权重、色调）+ 三角网。输出到 $OUT（默认 /home/claude/w）
坐标：第二章局部 XZ，范围 [-100,124]×[-104,120]，y 向上。可走区（CH2_WALK）内 y=0，和碰撞一致。"""
import numpy as np, cv2, json, os, sys
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
from scipy.spatial import cKDTree
OUT=os.environ.get('OUT','/home/claude/w'); N=2048; X0,Z0,S=-100.,-104.,224.; C=S/N
xs=X0+(np.arange(N)+.5)*C; zs=Z0+(np.arange(N)+.5)*C; X,Z=np.meshgrid(xs,zs); X=X.astype(np.float32); Z=Z.astype(np.float32)
WALK=[(-22,-6,18,30),(-22,-6,-20,18),(-24,-6,-40,-20),(6,22,-20,14),(6,24,-40,-20),(28,50,46,52),(28,50,60,68),(28,34,52,60),(44,50,52,60),(36,44,68,76)]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(11)
def noise(scale,seed,oct=4,gain=.5):
  """值噪声 fbm，scale = 最大特征尺寸（米），约 -1..1"""
  r=np.random.default_rng(seed); out=np.zeros((N,N),np.float32); a=1.;t=0
  for o in range(oct):
    n=max(2,int(round(S/scale*2**o))+3); g=r.random((n,n)).astype(np.float32)*2-1
    m=cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC); out+=a*m; t+=a; a*=gain
  return out/t*1.6
def catmull(P,step=.15):
  P=np.array(P,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
  for i in range(1,len(P)-2):
    n=max(2,int(np.linalg.norm(P[i+1]-P[i])/step)); t=np.linspace(0,1,n,endpoint=False)[:,None]
    o.append(.5*((2*P[i])+(-P[i-1]+P[i+1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t**2+(-P[i-1]+3*P[i]-3*P[i+1]+P[i+2])*t**3))
  o.append(P[-2:-1]); return np.vstack(o)
def sdline(P,cols=None):
  k=cKDTree(P[:,:2]); d,i=k.query(np.stack([X.ravel(),Z.ravel()],1),workers=-1); return d.reshape(N,N).astype(np.float32),i.reshape(N,N)
# ---------- 河 ----------
RIV=[(2.5,-56,6.0),(1.0,-49,8.5),(0,-41,6.0),(0,-34,5.1),(0,-24,5.6),(0,-14,5.0),(0,-8,5.65),(0,0,5.0),(0,6,5.3),(0,14,5.1),(.2,22,5.2),(1.6,28,5.0),(6,33,4.6),(12,37,4.5),(18,40.2,4.2),(24,41.6,4.4),(31,41.8,5.2),(40,40.5,6.0),(50,38,7.5),(62,37,11),(78,40,18),(98,46,30),(130,52,46)]
Rc=catmull(RIV); dr,ir=sdline(Rc); hw=Rc[:,2].astype(np.float32)[ir]
inw=np.zeros((N,N),bool)
for a,b,c,d in WALK: inw|=(X>a)&(X<b)&(Z>c)&(Z<d)
pool=(X>34)&(X<44)&(Z>52)&(Z<60)
dw=edt(~(inw|pool)).astype(np.float32)*C; din=edt(inw|pool).astype(np.float32)*C
n1=noise(7,1,3); n2=noise(2.2,2,2); n3=noise(26,3,3,.42); n4=noise(64,4,4,.4); n5=noise(1.1,5,2)
calm=np.maximum.reduce([1-ss(1.8,4,np.abs(Z+8)),(1-ss(3.5,6,np.abs(Z-6)))*(X<0),1-ss(3,5,np.abs(Z+24))])*(np.abs(X)<9)
sh=dr-hw+(n1*.75+n2*.22)*(1-calm)                       # 岸线有符号距离：>0 岸上
g=(Z<30)&(Z>-41)&(np.abs(X)<12)
sh=np.where(g,np.maximum(sh,(np.abs(X)-5.95)),sh)       # 可走区一定是陆地
sh=np.where((Z>43)&(X>26)&(X<54)&(Z<70),np.maximum(sh,(Z-46.05)+.12+1.35*(.5-.5*np.cos((X-30.7)*6.2832/7.6))**1.2*(X>30.7)+.7*np.clip((30.7-X)/2.5,0,1)+.30*np.clip(n1*.5+n2*.5+.3,0,1.2)),sh) # 浅滩北缘
land=sh>0; sd=np.where(land,edt(land)*C,-edt(~land)*C).astype(np.float32); sd=gf(sd,1.0)
# ---------- 高度 ----------
rap=ss(24,31,Z)*(1-ss(27,31,X))*(1-ss(46,50,Z))*ss(-8,-3,X)              # 急流峡谷段
bank=-.35*(1-ss(0,.95,sd)); h=np.where(sd>0,bank,-.35-1.75*(1-np.exp(-(np.clip(-sd,0,None)/(2.6+3.0*ss(22,26,X)*ss(54,50,X)*ss(41,43.5,Z)*(Z<50)))**1.3))-.12*np.clip(-sd,0,1)*(n2+1)*.5)
val=ss(.2,7,sd)*(1-rap)+ss(.1,1.7,sd)*rap                                 # 河谷：离水越近越低；峡谷段一出水就起崖
bw=2.6+2.2*np.clip(n3+.4*n1,-.7,1.2); berm=(1.3+.5*n1+.4*n3)*ss(.1,bw,dw)
hill=ss(3,26,dw)*(3.4+2.4*n3+.7*n1)+ss(18,70,dw)*(8+7*n4+2.0*n3)
hc=rap*ss(.2,2.4,sd)*(2.3+1.3*n1+.8*n3)*ss(0,3,dw)
out=1-ss(48,66,X)*ss(4,24,sd)*0
H=h+val*(berm+hill)*ss(0,.6,sd)+hc
# 东边湖口：山放低，露出天际
H=np.where(sd>0,H*(1-.55*ss(56,92,X)*ss(62,20,np.abs(Z-46))),H)
# 上游瀑布崖：半圆形崖壁，崖顶平台，瀑布豁口在 x 0.6..4.6
xc=2.6; zl=-47.2-3.2*n3-1.6*n1-6.5*np.exp(-((X-xc)/6.5)**2)-.0035*(X-xc)**2           # 崖线：瀑布处往里凹，两侧弯开
cl=(zl-Z)/3.4                                                            # 0..1 = 从崖脚到崖顶
ter=8.6+1.3*n3+.35*n1+.06*np.clip(-Z-60,0,60)
step=ss(.0,.28,cl)*.36+ss(.40,.62,cl)*.3+ss(.72,1.,cl)*.34
side=ss(46,22,np.abs(X-xc)); up=step*side; H=np.where(Z<-41,np.maximum(H,H*(1-up)+up*ter),H)
rx=xc+3.0*np.sin((Z+56)*.07)*ss(-57,-75,Z); nd=np.abs(X-rx)-2.0-.3*n1       # 崖顶上游的小河
notch=ss(.9,-.1,nd)*ss(.55,.95,cl); H=H*(1-notch)+notch*np.minimum(H,6.9)
upr=(nd<.9)&(cl>.6)
# 石龟潭：圆角、岸线微微内凹（只往池内收，不往外扩）
q=np.maximum(np.abs(X-39)-5+2.4,0),np.maximum(np.abs(Z-56)-4+2.4,0); pd=np.hypot(*q)+np.minimum(np.maximum(np.abs(X-39)-5+2.4,np.abs(Z-56)-4+2.4),0)-2.4+.28*(n1*.5+.5)+.1*n5
near=(np.abs(X-39)<9)&(np.abs(Z-56)<8); H=np.where(near&(pd<0),-.02-.95*ss(0,1.9,-pd)-.05*n2*ss(0,.5,-pd),H)
# 出口山谷：小路往南上坡
EX=catmull([(40,70,0),(40,76,0),(41,84,.9),(45,93,2.2),(52,103,3.6),(58,122,4.6)]); de,ie=sdline(EX); eh=EX[:,2].astype(np.float32)[ie]
k=(1-ss(1.8,8.5,de+.6*n1))*ss(74.5,78,Z); H=H*(1-k)+k*(eh+.05*n2)
# 可走区压平（留 1 cm 内的起伏在贴图里做），边缘 0.4 m 过渡
flat=inw&(sd>.25); H=np.where(inw,H*(1-ss(0,.25,sd))*(sd<.4),H)
H=np.where(inw&(np.abs(X)>6.05)|((Z>46.25)&inw),0,H)
rockn=np.abs(noise(3.6,21,2,.5)); steep=np.hypot(*np.gradient(gf(H,2),C))
H=H+np.where(dw>.6,ss(.7,1.4,steep)*(rockn-.35)*.55*ss(.6,2,dw),0)        # 陡处碎岩起伏
mk=ss(4.2,1.6,np.hypot(X-26.0,Z-47.6)); H=np.where((dw>.02)&(sd>.3),H*(1-mk)+mk*np.minimum(H,.10),H)  # 上岸处那个光秃土包压平
H=H.astype(np.float32)
# ---------- 分层：路 / 岩 / 滩 ----------
PATHS=[([(-14,33),(-13.8,25),(-12.6,18),(-11.0,12),(-9.6,7),(-9.1,4),(-9.6,0),(-9.4,-6),(-9.8,-13),(-10.6,-19),(-11.2,-25),(-10.6,-33)],1.25),
 ([(-10.4,8),(-8.6,6.4),(-6,6)],1.15),([(-9.3,-6.5),(-7.6,-8),(-6,-8)],1.0),([(-10,-11),(-13,-13.4),(-16.4,-14)],1.0),([(-12.5,21),(-12.5,26.5)],1.7),([(-9.4,-14.5),(-7,-16)],.95),
 ([(6,-8),(8.2,-8),(9.4,-4),(12,1.5),(16,5)],1.0),([(8.4,-8),(8.2,-12),(7.4,-16),(10.6,-20),(11.2,-25),(10.4,-32)],1.0),([(-10.6,9.5),(-9,11)],1.0),
 ([(31.8,46),(31.6,50),(31.2,56),(32.2,62),(36.5,64),(40,66),(40,78)],1.3),([(32,50),(36,49.4),(39,49.2),(44,49.8),(46.6,53),(46.8,59),(44.5,63.4),(40.5,65)],1.05)]
pdm=np.full((N,N),99,np.float32)
for P,w in PATHS: d,_=sdline(catmull([(a,b,0) for a,b in P])); pdm=np.minimum(pdm,d-w)
pdm=np.minimum(pdm,de-1.25+ss(76,74,Z)*99); pe=pdm+.34*n2+.3*n1+.14*n5
wp=ss(.32,-.32,pe)*(sd>0.1)
gx,gz=np.gradient(gf(H,1.2),C)[::-1]; slope=np.hypot(gx,gz)
wr=ss(.62,1.05,slope+.18*n2)*(dw>.3); shz=ss(22,24.5,X)*ss(52,49,X)*ss(43.3,44.6,Z)*ss(49.5,48,Z); wr=wr*(1-shz); wr=np.maximum(wr,ss(.25,.7,(1-shz)*rap*ss(2.2,.3,np.abs(sd-.8)))*.9*(dw>.3))
shoreb=ss(1.35,.35,sd+.45*n1+.2*n5); ws=np.where((sd<.05),1,shoreb); ws=np.maximum(ws,upr*1.); ws=np.maximum(ws,ss(3.4,1.4,np.hypot(X-26.2,Z-47.2))*(sd>0)*.95); ws=np.maximum(ws,shz*ss(1.2,.2,sd))
ws=np.maximum(ws,near*ss(1.5,.5,pd+.35*n1+.15*n5)); ws=np.maximum(ws,ss(4.2,1.2,np.hypot(X-32,Z-46.6)+1.0*n1)*(Z>44))
wr*=1-.85*(sd<0); wp*=(1-wr); ws*=1-wr*.8
# ---------- 色调 ----------
t=np.clip(.5+.5*n3+.25*n1,0,1); dry=ss(.45,.95,t); wetg=ss(6,0,sd)*(sd>0)
col=np.ones((N,N,3),np.float32)
def tint(m,c): 
  global col; col=col*(1-m[...,None])+m[...,None]*col*np.array(c,np.float32)
tint(dry,(1.22,1.08,.72)); tint(ss(.5,.0,t)*.9,(.74,.92,.82)); tint(wetg*.55,(.8,.97,.86)); tint(ss(8,30,dw)*.6,(.86,.95,.9)); tint(np.clip(noise(14,31,3),0,1)*.5,(1.1,.98,.82))
json.dump(dict(X0=X0,Z0=Z0,S=S,river=Rc[::6].round(3).tolist()),open(OUT+'/meta.json','w'))
np.savez(OUT+'/terrain.npz',H=H,sd=sd,dw=dw,din=din,pd=np.where(near,pd,9).astype(np.float32),wp=wp.astype(np.float32),wr=wr.astype(np.float32),ws=ws.astype(np.float32),col=col.astype(np.float32),slope=slope.astype(np.float32),pdm=pe.astype(np.float32),de=de,inw=inw,rap=rap.astype(np.float32),upr=upr,cl=np.clip(cl,-1,3).astype(np.float32),pool=pool)
print('H',H.min(),H.max(),'walk max|y|',np.abs(H[inw&(sd>.5)]).max())
# 预览
L=np.array([-.45,.62,-.64]); nx,nz=-gx,-gz; nl=np.sqrt(nx*nx+nz*nz+1); sh_=np.clip((nx*L[0]+L[1]+nz*L[2])/nl,0,1)*.9+.25
base=np.array([.42,.56,.2])*col; 
for w,c in((wp,(.72,.54,.33)),(ws,(.7,.64,.5)),(wr,(.52,.5,.46))): base=base*(1-w[...,None])+w[...,None]*np.array(c)
base=np.where((((H<-.35)&(Z>-60))|(nd<.3)&(cl>.8))[...,None],base*.35+np.array([.16,.4,.42])*.6,base)
im=np.clip(base*sh_[...,None],0,1)**(1/1.6)*255; im=im[...,::-1].astype(np.uint8).copy()
for a,b,c,d in WALK: cv2.rectangle(im,(int((a-X0)/C),int((c-Z0)/C)),(int((b-X0)/C),int((d-Z0)/C)),(60,60,255),1)
cv2.imwrite(OUT+'/prev.jpg',cv2.resize(im,(1200,1200),interpolation=cv2.INTER_AREA))
