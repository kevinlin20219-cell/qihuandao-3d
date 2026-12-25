#!/usr/bin/env python3
"""第一章森林峡谷地形。坐标 = 世界坐标，范围 x[-112,112] × z[-142,82]。
可走区里的高度直接取自游戏碰撞（col.npz：far=0.25 米格 x-32..32 z-96..36，从 30 米高往下打；near=0.125 米格 x-32..32 z-20..36，从 1.7 米往下打，不含头顶树枝；near2=0.125 米格 x-16..16 z-96..-14，从 3.25 米往下打；单位毫米），所以脚一定踩在地上。"""
import numpy as np, cv2, json, os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..')); from lib_terrain import *
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, grey_opening, map_coordinates, label
OUT=os.environ.get('OUT','/home/claude/w_ch1'); os.makedirs(OUT,exist_ok=True); N=2048; X0,Z0,S=-112.,-142.,224.; C=S/N
G=Grid(X0,Z0,S,N); X,Z,noise,sdline=G.X,G.Z,G.noise,G.sdline
WALK=[(-10,10,14.6,32),(-21,21,-15,15),(-27.2,-21,-10.4,-5.6),(21,25,-10.4,-5.6),(-2.6,2.6,-18,-14.5),(-8,8,-38,-15),(-13,13,-50,-38),(-10,10,-92,-72)]
inw=np.zeros((N,N),bool)
for a,b,c,d in WALK: inw|=(X>a)&(X<b)&(Z>c)&(Z<d)
dw=edt(~inw).astype(np.float32)*C; din=edt(inw).astype(np.float32)*C
n1=noise(7,1,3); n2=noise(2.2,2,2); n3=noise(26,3,3,.42); n4=noise(64,4,4,.4); n5=noise(1.1,5,2)
# ---- 碰撞地面：去掉石头、树根、墙，留下连续的地面 ----
D=np.load(HERE+'/col.npz'); 
def ground(A,st,size,lim):
  A=A.astype(np.float32)/1000; bad=(A<-25)|(A>lim); F=np.where(bad,np.nan,A); W=(~bad).astype(np.float32); V=np.where(bad,0,A)
  i=edt(bad,return_distances=False,return_indices=True); V=V[tuple(i)]; k=int(size/st)|1; V=np.maximum(grey_opening(V,size=(k,3)),grey_opening(V,size=(3,k))); return gf(V,.35/st)  # 长条的土埂留下，石头和树根去掉
far=ground(D['far'],.25,5.,6.); near=ground(D['near'],.125,4.6,.62)
z2=-96+.125*np.arange(D['near2'].shape[0]); g0=lambda z:np.interp(z,[-26,-18],[1.5,0]).astype(np.float32); G2=g0(z2)[:,None]
def ground2():
  A=D['near2'].astype(np.float32)/1000-G2; x2=-16+.125*np.arange(A.shape[1])[None]; A=np.where((A<-1.1)|((np.abs(x2)>7.8)&(z2[:,None]>-52)&(z2[:,None]<-37)),-30,A); return ground(A*1000,.125,6.6,.95)+G2  # 桥头两边的石墙整条去掉
near2=ground2()
smp=lambda A,st,x0,z0: map_coordinates(A,[(Z-z0)/st,(X-x0)/st],order=1,mode='nearest').astype(np.float32)
Hf=smp(far,.25,-32,-96); Hn=smp(near,.125,-32,-20); k=ss(-19,-16.5,Z); Hc=Hf*(1-k)+Hn*k; H2=smp(near2,.125,-16,-96); k=ss(-16.2,-17.8,Z)*(np.abs(X)<15.9); Hc=Hc*(1-k)+H2*k; Hc=np.where(Z>14.6,np.where(np.abs(X)<10.5,np.minimum(Hc,.30),Hc),Hc)
# ---- 外面：林下缓坡 → 两边山坡把空地围住 ----
low=.10+.10*n1*ss(0,3,dw)+.35*ss(.5,5,dw)*(n3*.6+.35)
hill=ss(5,40,dw)*(5.5+3.2*n3+.8*n1)+ss(26,92,dw)*(17+9*n4+3*n3)
Ho=np.interp(Z[:,0],[-142,-92,-72,-50,-38,-26,-18,40],[2.2,1.5,1.5,1.5,1.5,1.5,0,0])[:,None].astype(np.float32)+low+hill
e=ss(0,1.6,dw); H=np.where(inw,Hc,Hc*(1-e)+Ho*e)
# 西边死路尽头：真的是悬崖（台词「这边是悬崖……下面好深」），对面山放低，露出天空
cq=np.hypot((X+44.5)/15.6,(Z+8)/17)+.05*n1+.03*n2+.14*n3*ss(-31,-36,X); chasm=np.where(inw,0,ss(1.0,.80,cq)); west=ss(-27,-36,X)*ss(34,14,np.abs(Z+8)-.25*np.abs(X+28)); H=np.where(inw,H,H*(1-.62*west)); H=H*(1-chasm)+chasm*np.minimum(H,-15+1.2*n1+.8*n3)
# 巨石坡两侧：路夹在两道土坡之间
sl=ss(-15,-19,Z)*ss(-39,-35,Z); H=H+sl*ss(3.6,8,np.abs(X))*(1.2+.5*n1)*~inw
# 峡谷：东西走向，桥下一段正好和两岸断口对齐，往两头拐弯（从桥上看不到尽头）；崖壁中间有一道台子，谷底是河
mz=lambda x:-61.1-34*ss(28,95,-x)+27*ss(30,92,x); zc=mz(X); calm=ss(9,20,np.abs(X))*(1-ss(10,3,np.abs(X+21))); hw=10.2+calm*(1.5*n3+.9*n1)+.05*np.clip(np.abs(X)-26,0,60)
sl_=1/np.sqrt(1+np.gradient(mz(X[0]),C)[None,:]**2); u=(hw-np.abs(Z-zc))*sl_.astype(np.float32); u=np.where(inw,-1,u); gorge=ss(-.1,.5,u)
H=np.where(~inw&(u>-34),np.minimum(H,np.maximum(3.6+1.6*n3+.7*n1+.62*np.clip(-u-3,0,40),1.5)*(1-ss(-26,-34,u))+H*ss(-26,-34,u)),H)   # 崖顶别太高：崖太高贴图会拉成一条条
drop=7.0*ss(0,1.5,u+.35*n2*calm)+6.0*ss(2.4,4.1,u+.9*n1*calm+.4*n2); bed=-10.55-2.9*ss(4.4,8.4,u+.8*n1)+.30*n1; k=ss(2.9,4.6,u+.9*n1*calm); H=np.where(u>-.2,(H-drop)*(1-k)+k*np.minimum(bed,H),H)
nt=ss(.9,-.2,np.abs(X+21)-1.75)*ss(-77.5,-75.8,Z)*(Z<-68); H=H*(1-nt)+nt*np.minimum(H,.75)   # 瀑布的豁口：x=-21，北岸
rockn=np.abs(noise(3.6,21,2,.5)); steep=np.hypot(*np.gradient(gf(H,2),C)); H=H+np.where(dw>1,ss(.7,1.4,steep)*(rockn-.35)*.5*ss(1,3,dw),0); H=H.astype(np.float32)
H=H.astype(np.float32); river=(H<-11.02)&(u>1.5); sd=np.where(river,-edt(river)*C,edt(~river)*C); sd=np.where(np.abs(Z-zc)<hw+3,gf(sd,1.),99).astype(np.float32); rap=np.maximum(ss(-34,-27,X)*ss(-9,-15,X),ss(9,14,X)*ss(30,24,X))*(u>0)
# ---- 石板、小路上的踏脚石：从碰撞里一块块量出来 ----
from scipy.ndimage import binary_erosion
def blobs(A,st,x0,z0,thr,amin,amax,z1=99,er=0):  # er：先往里缩几格再分块，挨在一起的石板才分得开
  A=A.astype(np.float32)/1000; base=grey_opening(np.where((A<-25)|(A>.5),0,A),size=(int(1.3/st),)*2); m=(A-base>thr)&(A<.5); m=binary_erosion(m,iterations=er) if er else m; lab,n=label(m); out=[]
  for q in range(1,n+1):
    j,i=np.where(lab==q); ar=len(j)*st*st
    if not amin<ar<amax: continue
    x,z=x0+i*st,z0+j*st; cx,cz=x.mean(),z.mean(); cv=np.cov(np.stack([x-cx,z-cz])); w,v=np.linalg.eigh(cv); a,b=4*np.sqrt(w[1]),4*np.sqrt(max(w[0],1e-6))
    if ar<.55*a*b*.785 or cz>z1: continue  # 不是一整块（树根、星形）
    out.append([cx,float(np.percentile(A[j,i],70)),cz,float(np.arctan2(-v[1,1],v[0,1])),a*.87+2*er*st,b*.87+2*er*st])
  return out
pave=blobs(D['pave'],.04,-2.4,10,.0015,.05,.9,er=2); trail=[q for q in blobs(D['trail'],.08,-27,-11,.03,.03,1.1) if q[4]<1.3]; trail+=[[q[0],q[1]+float(g0(q[2])),*q[2:]] for q in blobs(D['near2']-np.round(G2*1000),.125,-16,-96,.028,.05,1.5) if q[4]<1.6 and (-49.8<q[2]<-16.5 or -91.8<q[2]<-72.6) and (abs(q[0])<7.6)]; print('石板',len(pave),'踏脚石',len(trail))
H=np.where((np.abs(X)<2.6)&(Z>9.6)&(Z<33),H-.035*ss(2.5,1.9,np.abs(X))*ss(9.6,10.4,Z)*ss(33,32,Z),H)  # 铺石板的一段土面压低 3 厘米，石板露出厚度
# ---- 路 ----
PATHS=[([(17,58),(10,49),(4.6,41),(1.2,35.5),(0,31),(.05,28),(-.05,22),(0,16),(0,11)],1.55),([(0,12),(.15,8),(-.35,4),(.3,0),(.1,-4),(0,-8)],1.62),([(-31,-8.4),(-26,-8.1),(-20,-7.6),(-13,-8.5),(-7,-7.7),(0,-8),(6,-7.7),(12,-8.5),(18,-7.6),(24,-8),(30,-8.2)],1.35),([(0,-7),(.2,-11),(0,-15),(.2,-20),(-.25,-25),(0,-30),(.2,-35),(0,-40),(0,-45),(0,-52)],1.6),
 ([(-1.2,-6.6),(-1.0,-9.4)],1.5),([(1.3,-6.8),(1.2,-9.4)],1.4),([(0,-70),(.2,-75),(-.2,-80),(0,-84),(.4,-90),(1.8,-96),(6.5,-105),(16,-116),(30,-126)],1.55),([(0,-43),(-2.8,-44.6),(-5,-46)],1.5),([(0,-43),(2.8,-44.4),(5,-46)],1.5),([(0,-47),(1.6,-47.6),(2.7,-48.6)],1.1),([(-.4,-41),(-3.4,-41.4),(-6.3,-41.2)],1.1),([(0,-45.5),(0,-46)],2.6),([(-.6,-80.8),(.6,-81.4)],2.1)]
pdm=np.full((N,N),99,np.float32)
for P,w in PATHS: d_,_=sdline(catmull([(a,b,0) for a,b in P])); pdm=np.minimum(pdm,d_-w)
pe=pdm+.36*n2+.48*n1+.16*n5; wp=ss(.34,-.34,pe)
gx,gz_=np.gradient(gf(H,1.2),C)[::-1]; slope=np.hypot(gx,gz_)
# 林间空地：中间亮草地，四周树荫下是苔藓和落叶土
gl=np.maximum(np.hypot((np.abs(X)-10.5)/6.2,(Z-4.5)/10.5),0); glade=ss(1.25,.72,gl+.10*n1); glade=np.maximum(glade,ss(1.25,.72,np.hypot(X/9.6,(Z+81)/10.5)+.10*n1)); glade=np.maximum(glade,.55*ss(1.2,.7,np.hypot(X/9,(Z+44)/6.5)+.1*n1)); shade=1-glade
litter=shade*ss(.24,.72,n1*.6+n2*.40+.20)*.60*(slope<.9)*ss(16,6,dw); wp=np.maximum(wp,litter)
wr=ss(.72,1.15,slope+.18*n2)*(dw>.5); wr=np.maximum(wr,np.maximum(gorge,ss(1.06,.98,cq)*~inw)*ss(.35,.8,slope)); wp*=1-wr
ws=ss(.55,-.2,np.abs(pe)-.05+.35*n5)*.42*(np.abs(X)<30)*(Z>-52)*(wp>.2)       # 路边碎石
ws=np.maximum(ws,gorge*ss(1.8,.3,sd+.5*n1)); ws=np.where(river,1,ws)       # 河滩
ws*=1-wr
# ---- 色调：树荫下偏冷偏深，空地偏暖偏亮 ----
t=np.clip(.5+.5*n3+.25*n1,0,1); col=np.ones((N,N,3),np.float32)
def tint(m,c):
  global col; col=col*(1-m[...,None])+m[...,None]*col*np.array(c,np.float32)
tint(shade*.85,(.76,.90,.80)); tint(glade*.8*(Z>-30),(1.14,1.08,.86)); tint(glade*.8*(Z<=-30),(.98,1.02,.80)); tint(ss(.55,.95,t)*.6,(1.14,1.05,.80)); tint(ss(.45,.05,t)*.6,(.80,.95,.86)); tint(ss(10,40,dw)*.4,(.88,.96,.92))
json.dump(dict(X0=X0,Z0=Z0,S=S,river=[[round(float(x),2),round(float(mz(np.array(x))),2)] for x in np.arange(-111,112,1.5)],pave=pave,trail=trail),open(OUT+'/meta.json','w'))
np.savez(OUT+'/terrain.npz',H=H,sd=sd,rap=rap.astype(np.float32),pd=np.full((N,N),99,np.float32),u=u.astype(np.float32),river=river,dw=dw,din=din,wp=wp.astype(np.float32),wr=wr.astype(np.float32),ws=ws.astype(np.float32),col=col.astype(np.float32),slope=slope.astype(np.float32),pdm=pe.astype(np.float32),inw=inw,glade=glade.astype(np.float32),gorge=gorge.astype(np.float32),cq=np.where(X<-24,cq,9).astype(np.float32),west=west.astype(np.float32),litter=litter.astype(np.float32))
m=inw&(Z>-15); print('H',H.min(),H.max(),'空地可走区',np.percentile(H[m],[0,5,50,95,100]).round(3))
base=np.array([.36,.50,.2])*col
for w,c in((wp,(.62,.46,.30)),(ws,(.7,.64,.5)),(wr,(.52,.5,.46))): base=base*(1-w[...,None])+w[...,None]*np.array(c)
nl=np.sqrt(gx**2+gz_**2+1); sh=np.clip((gx*.45+.62+gz_*.64)/nl,0,1)*.9+.25; im=(np.clip(base*sh[...,None],0,1)**(1/1.5)*255)[...,::-1].astype(np.uint8).copy()
for a,b,c,d in WALK: cv2.rectangle(im,(int((a-X0)/C),int((c-Z0)/C)),(int((b-X0)/C),int((d-Z0)/C)),(60,60,255),1)
cv2.imwrite(OUT+'/prev.jpg',cv2.resize(im,(1100,1100),interpolation=cv2.INTER_AREA)); cv2.imwrite(OUT+'/prev2.jpg',im[1050:1800,700:1350])
