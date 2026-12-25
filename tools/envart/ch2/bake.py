#!/usr/bin/env python3
"""第二章布点 + 烘焙。先跑 ch2/terrain.py、veg.py；读 $OUT/terrain.npz，写 place.bin、terrain.bin、nao/splat/tint.png、flow.bin。工具在 ../lib_bake.py"""
import numpy as np, cv2, os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from lib_bake import *
from scipy.ndimage import gaussian_filter as gf_
OUT=os.environ.get('OUT','/home/claude/w')
KEEP=[(-12.5,26.5,1.9),(-14,25,1.6),(-12,15,.9),(-9,4,1.6),(-10,-8,.9),(-12,7,1.5),(-13.4,8,1.3),(-7.6,11,2.0),(-7,6,2.0),(-7,-16,1.5),(-5.9,-16,1.2),(7,-16,1.5),(7.2,-8,1.4),(-7,-8,1.6),(-11.2,13.2,1.4),
 (30.6,55.5,2.1),(39,50.9,.9),(32.9,56,.9),(43.8,50.9,.9),(31.5,48.6,2.2),(37.6,74,.6),(42.4,74,.6),(-16,-1,.8),(-20,13,.8),(16,4,.8),(11,-13,.8),(-13,-12,.8),(-15.5,-18,.8),(-20,-6,.7),(-19,-14,2.9),(-16.6,-14,1.3),(-7.5,-24,2.6),(7.5,-24,2.6),(39,66,1.6),(39,72,2.0)]
E=Bake(OUT,KEEP,5); T,M,H,N,C,S,X0,Z0,P,R=E.T,E.M,E.H,E.N,E.C,E.S,E.X0,E.Z0,E.P,E.R; at,hy,ok,add,scatter,segd,tuft,patches,far=E.at,E.hy,E.ok,E.add,E.scatter,E.segd,E.tuft,E.patches,E.far
sd,dw,wp,wr,ws,slope,pd,cl,upr,inw,rap,de=[T[k] for k in('sd','dw','wp','wr','ws','slope','pd','cl','upr','inw','rap','de')]
XX,ZZ=E.XX,E.ZZ
playd=dw  # 到可走区距离
river=(sd<0)&(cl<.5)&(pd>1)
# ---- 主角树（构图用，手摆）----
for t,x,z,s,y in [('oak',-25.6,10,1.35,.4),('oak',-24.8,31.5,1.15,2),('oak',-27,-31,1.3,1.2),('oak',26.3,-5,1.3,3),('oak',25,17.5,1.1,.7),('oak',33.2,73.2,1.12,1.1),('oak',47.2,73.6,1.2,4.2),('oak',27.5,-27,1.05,5),
 ('willow',9.4,20.5,1.1,.5),('willow',-9.5,33.8,1.05,2.2),('willow',9.5,-43.5,1.1,3),('willow',52.6,47.6,1.05,2),
 ('birch',-24.2,2,1.1,0),('birch',-25.4,.2,.95,1),('birch',-23.9,-10,1.0,2),('birch',24.6,4.2,1.05,3),('birch',26,2.4,.9,3),('birch',24.6,-14,1.1,3),('birch',15.5,17.4,1.0,1),('birch',17.4,16.8,.85,1),('birch',26.2,57,1.0,2),('birch',25.4,59.4,.85,2),('birch',52.4,54.6,.9,2),
 ('pine',-9.5,-49.8,1.0,0),('pine',11,-49.6,1.1,0),('pine',14.4,-48.4,.85,0),('pine',-13.2,-48.6,.85,0),('pine',34.4,79,1.0,0),('pine',48.5,79.5,1.05,0)]: add(t,x,z,s,y,dy=-.12)
for t,x,z,s,y in [('cherry',52.8,62.2,1.0,4),('cherry',-24.9,21.6,1.1,1),('cherry',24.6,-18.6,1.0,2),('cherry',30.0,71.4,.95,3),('cherry',-27.2,-13.2,1.08,5)]: add(t,x,z,s,y,dy=-.12)
# ---- 自制小道具：栅栏沿着外缘（正好是看不见的墙）、河沿的灯和路牌、营地、出口花门 ----
run=E.fence
for r in [(-22.4,28.5,-22.4,13.5),(-22.4,5,-22.4,-7),(-24.4,-21,-24.4,-36),(-21.5,30.4,-6.8,30.4),(22.4,4,22.4,-5),(-22.4,-7,-22.4,-11.2),(6.3,-40.4,10,-40.4),(-22.5,-40.4,-13.5,-40.4),(10,-40.4,19,-40.4),(22.4,13,22.4,4),(22.4,-5,22.4,-17),(24.4,-23,24.4,-35),
  (8.5,14.4,20.5,14.4),(27.6,52,27.6,58),(50.4,47.5,50.4,56.5),(50.4,59.5,50.4,67.5),(28.5,68.4,35.6,68.4),(44.4,68.4,49.6,68.4),(35.6,68.4,35.6,74.2),(44.4,68.4,44.4,74.2),(37,45.75,46,45.75),
  (-6.2,22.8,-6.2,19.6),(6.2,-11,6.2,-14),(6.2,-17.8,6.2,-20.8)]: run(*r)
for z in np.arange(5.6,13.2,1.0): add('bushA',-22.9+R.uniform(-.2,.3),z,R.uniform(.8,1.2),dy=-.08)
for z in np.arange(-20.4,-16.4,1.0): add('bushA',-22.9+R.uniform(-.2,.3),z,R.uniform(.8,1.2),dy=-.08)
add('gate',40,74,1.,0.); add('tent',-19.4,26.9,1.,1.72); add('bench',-12.6,28.9,1.,.12); add('bench',-9.7,26.2,.95,1.45); add('stump',-15.6,28.6,.85,1.)
for x,z,y in((-6.3,-1.4,3.14),(-11.9,-5.0,.2),(6.3,-5.2,0),(-11.9,-20.4,.1),(6.35,-22,0),(-6.3,15.6,3.14),(33.3,60.9,2.6),(44.3,60.3,-.8),(-22.2,12.8,0)): add('lamp',x,z,1.,y)
add('sign',-6.45,3.55,1.,2.9); add('sign',35.5,67.7,1.,-1.2); add('sign',6.4,-6.0,1.,.3)
for x,z,y in((-25.6,-27.5,1.2),(25.8,-30,.4),(12.5,16.6,.2),(51.9,57.8,1.4),(-24.2,9.2,1.7)): add('mlog',x,z,1.,y,dy=-.05)
for x,z in((23.9,9.4),(-25.6,-18.8),(27,62),(-24.3,4.4)): add('stump',x,z,1.1)
view=np.minimum(segd(12,37,39,56),segd(24,43,80,82))>6  # 漂流时看石龟、灯塔的视线走廊：两侧 6 米不种高的
land=(sd>1.1)&(dw>2.4)&(slope<1.1)&~upr&(de>4.5)&view
nearw=ss(2.4,5,dw)*ss(26,10,dw); farw=ss(12,24,dw)
clr=np.ones((N,N)); 
an=[('oak',6),('cherry',6),('willow',6),('birch',3),('pine',3.5)]
scatter('oak',26,land*nearw*(slope<.8),.8,1.25,7.5,against=an,dy=-.12)
scatter('birch',46,land*nearw,.75,1.15,3.2,against=[('oak',4.5),('cherry',5),('willow',4.5),('birch',2.6),('pine',3)],dy=-.1)
scatter('pine',60,land*(ss(6,16,dw)*ss(40,20,dw)+.8*((cl>.9)&(cl<6))),.8,1.3,4,against=an,dy=-.15)
scatter('willow',4,land*nearw*(sd<5),.8,1.1,8,against=an,dy=-.12)
scatter('oakF',230,land*farw*(slope<1),.85,1.5,5.5,dy=-.2); scatter('pineF',330,land*farw,.85,1.6,4,against=[('oakF',4)],dy=-.2)
# ---- 石头 ----
_RP=[(-3.2,6),(0,11),(0,26),(6,33),(12,37),(22,42),(27,45),(30.4,45.4)]; rd=np.min([segd(*a,*b) for a,b in zip(_RP[:-1],_RP[1:])],axis=0); E.ban=lambda x,z: at(rd,x,z)<2.3 # 木筏航线上不撒石头
edge=(np.abs(XX)>5.35)&(np.abs(XX)<6.25)&(ZZ>-40)&(ZZ<30)&((XX<0)|(ZZ<15))
gap=np.ones((N,N)); 
for z0,z1,side in((-10.4,-5.6,0),(-27.5,-20.5,0),(2.6,9.4,-1)):
  m=(ZZ>z0)&(ZZ<z1)&((side==0)|(np.sign(XX)==side)); gap[m]=0
for k in range(5):
  scatter(f'rock{k}',26,edge*gap,smin=.22,smax=.62,mind=.7,free=True,dy=-.08,kscale=.8,against=[('fence',1.75),('lamp',.8),('sign',.8)]+[(f'rock{j}',.55) for j in range(k)])
  scatter(f'rock{k}',34,1.*((sd>-1.2)&(sd<.9)&(np.abs(ZZ)<140)&~edge&(dw>.5)&(cl<.3)&(XX<70)&(slope<1.0))*(1+3*rap),.35,1.25,1.3,dy=-.18,against=[('fence',2.0)]+[(f'rock{j}',.9) for j in range(k)])
  if False: scatter(f'rock{k}',22,ss(.5,1.2,dw)*ss(3.2,1.6,dw)*(sd>1.2)*(de>3),.45,1.15,2.2,dy=-.2,against=[('fence',1.6),('lamp',1),('mlog',2),('stump',1.2)]+[(f'rock{j}',1.2) for j in range(k)])
  scatter(f'rock{k}',14,(pd>.18)&(pd<.62),.22,.5,.55,free=True,dy=-.06,kscale=.75,against=[(f'rock{j}',.42) for j in range(k)])
  scatter(f'rock{k}',14,ss(.6,.9,wr)*(dw>2)*ss(40,20,dw)*(slope<.7)*(rap<.12),.7,1.6,3,dy=-.75)
  scatter(f'rock{k}',10,(cl>-.9)&(cl<.05)&(ZZ<-44)&(np.abs(XX-2.6)<22),.7,1.9,1.6,dy=-.35)
# 草地石头成组：1 大 2 中 4 小，根部围高草
gm=(ss(.7,1.3,dw)*ss(3.6,2.0,dw)*(sd>1.6)*(de>3)*(slope<.7)).astype(np.float64); gp=gm.ravel().cumsum(); GC=[]; tr=0; H0=[(np.array(P[a])[:,[0,2]],d) for a,d in(('fence',1.3),('lamp',1.2),('mlog',2.2),('stump',1.5),('oak',1.6),('cherry',1.6),('birch',1.),('sign',1.3))]
while len(GC)<17 and tr<20000:
  tr+=1; j,i=divmod(int(np.searchsorted(gp,R.random()*gp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C
  if any(np.hypot(x-a,z-b)<8.5 for a,b in GC) or not ok(x,z,1.) or any((np.hypot(A[:,0]-x,A[:,1]-z)<d+.6).any() for A,d in H0): continue
  GC.append((x,z)); big=R.uniform(.95,1.45); add(f'rock{int(R.integers(5))}',x,z,big,dy=-.24*big)
  for sz,n_,dd in((R.uniform(.42,.68),2,1.0),(R.uniform(.18,.3),4,1.45)):
    for _ in range(n_):
      a=R.random()*6.28; d=big*dd*R.uniform(.85,1.25); u,v_=x+np.cos(a)*d,z+np.sin(a)*d; s_=sz*R.uniform(.8,1.2)
      if ok(u,v_,.3) and at(dw,u,v_)>.35 and at(sd,u,v_)>.8: add(f'rock{int(R.integers(5))}',u,v_,s_,dy=-.2*s_)
  for _ in range(9): a=R.random()*6.28; d=big*R.uniform(.75,1.3); add('grassT',x+np.cos(a)*d,z+np.sin(a)*d,R.uniform(.7,1.1))
# 岸边小石子
scatter('pebb',230,((np.abs(sd+.05)<.55)&(cl<0)&(XX<62)&(slope<1.3))*1.*(1-.6*rap)+.5*((pd>.1)&(pd<.8)),.7,1.5,.75,kscale=.5)
scatter('pebb',80,1.*(wp>.45)*(wp<.9)*(dw<1.5),.4,.8,1.6,kscale=.6)
# 东岸草地的小发现：倒木、树桩、蘑菇圈；灌木一簇
add('mlog',17.2,-8.2,1.,.0,dy=-.05); add('stump',14.6,-9.8,1.,.6)
for k in range(9): a=k*.698; add('mush',15.9+np.cos(a)*1.25,-11.6+np.sin(a)*1.05,R.uniform(1.1,1.7))
for x,z,s in((13.1,-14.6,1.05),(14.1,-14.1,.8),(12.6,-15.6,.85),(19.8,-3.6,1.),(20.4,-4.6,.75)): add('bushA',x,z,s,dy=-.08)
# 道具脚边长草：木箱、水槽、帐篷、船屋、树干……不再像搁在地毯上
tuft(-12.65,6.35,-11.35,7.65); tuft(-8.4,9.5,-6.8,12.5); tuft(-20.9,25.3,-17.7,28.5); tuft(-21.0,-15.9,-16.95,-12.1,p=.7); tuft(-14.2,7.6,-12.7,9.0,p=.6)
for t_,r_ in(('oak',.62),('cherry',.6),('willow',.7),('birch',.3),('pine',.4),('stump',.62),('mlog',.0),('lamp',.13),('sign',.13)):
  for q in P.get(t_,[]):
    if at(dw,q[0],q[2])>14: continue
    if t_=='mlog':
      for k in range(12): u=R.uniform(-1.7,1.7); w=R.choice([-1,1])*R.uniform(.28,.42); add('grassT',q[0]+np.cos(q[3])*u+np.sin(q[3])*w,q[2]-np.sin(q[3])*u+np.cos(q[3])*w,R.uniform(.45,.75))
    else:
      for k in range(int(3+r_*9)): a=R.random()*6.28; d=r_*q[4]*R.uniform(.85,1.25); add('grassT',q[0]+np.cos(a)*d,q[2]+np.sin(a)*d,R.uniform(.5,.85))
# 樱花树下的落花
for t_ in np.array(P['cherry']):
  for _ in range(11): a=R.random()*6.28; d=4.2*np.sqrt(R.random()); add('petal',t_[0]+np.cos(a)*d+.6,t_[2]+np.sin(a)*d+.4,R.uniform(.9,1.4),dy=.01)
for t_,x,z,s in(('rock1',26.6,47.6,.42),('rock3',25.4,48.5,.38),('rock0',27.2,46.8,.26),('rock4',26.0,47.0,.2)): add(t_,x,z,s,dy=-.28*s)
for x,z in((25.7,47.3),(26.4,48.7),(24.8,47.6)): add('fern',x,z,R.uniform(.9,1.2))
for _ in range(22): a=R.random()*6.28; d=R.uniform(.5,2.3); add('grassT',26.0+np.cos(a)*d,47.4+np.sin(a)*d*.9,R.uniform(.7,1.15))
for x,z in((24.6,48.6),(26.9,49.2)): add('bushA',x,z,.85,dy=-.08)
add('shelf',-8.55,11,1.,0)
for t_,x,z,yw in(('dock',-7,6,0),('crate',-12,7,.06),('trough',-7.6,11,0),('mats',-13.35,8,.4)): P[t_]=[[x,0.,z,yw,1.,.5]]
E.ground_rocks()
# ---- 水边 ----
wet=1.*((sd>-.75)&(sd<.18)&(cl<0)&(XX<60))
scatter('reed',185,wet*np.where((ZZ>-40)&(ZZ<30)&(np.abs(XX)<7),.13687649723032716*.9,1)*(1-.9*rap)*(np.sin(ZZ*.55+XX)*.5+.5>.42),.75,1.25,.42,kscale=.9) # 0.137：定稿时的系数，保留到最后一位是为了重新生成时逐字节不变
scatter('reed',13,(pd>-.35)&(pd<.02)&(np.sin(XX*1.1+ZZ*.7)>.2),.55,.8,.4,kscale=.9)
lw=1.*((sd<-.45)&(sd>-1.6)&(cl<0))*(1-rap)*((np.abs(XX)>3.4)|(ZZ>44)|(ZZ<-41))*np.where(np.abs(ZZ+8)<2.8,0,1)*np.where((np.abs(ZZ-6)<4.5)&(XX<0),0,1)*(XX<58)*(segd(-3.2,6,0,14)>2.6)*(segd(0,26,12,37)>2.6)*(segd(22,42,31.5,47.6)>2.8)+.8*((pd<-.5)&(pd>-1.5))
lp_=lw.ravel().cumsum(); LC=[]
while len(LC)<17:
  j,i=divmod(int(np.searchsorted(lp_,R.random()*lp_[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C
  if any(np.hypot(x-a,z-b)<2.6 for a,b in LC): continue
  LC.append((x,z)); wy=-.10 if at(pd,x,z)<.2 else -.33
  for k in range(int(R.integers(2,4))): a=R.random()*6.28; d=0 if k==0 else R.uniform(.7,1.15); u,v_=x+np.cos(a)*d,z+np.sin(a)*d; P.setdefault('lily',[]).append([u,wy,v_,R.random()*6.28,R.uniform(.7,1.05),R.random()])
# ---- 灌木蕨花草 ----
gr=(sd>.35)&(pd>.35)&~upr; meadow=gr*(1-wp)*(1-wr)*(1-ws*.9)
bw=view*ss(.4,1.3,dw)*ss(9,2.5,dw)*(de>2.6)*gr*(slope<1.2)
scatter('bushA',240,bw,.7,1.45,1.25,dy=-.08,against=[('mlog',1.4),('sign',1)]); scatter('bushB',80,bw,.6,1.1,1.6,against=[('bushA',1.0)],dy=-.08)
scatter('bushA',60,land*ss(8,14,dw)*ss(26,16,dw),1.,1.8,2.5,dy=-.1)
scatter('fern',260,gr*(slope<.75)*(1-wp)*(ss(-.2,.8,dw)*ss(6,2,dw)+.35*inw*ss(3.2,.8,T['din'])+.6*(sd<2)*(sd>.6)*(dw>.1)),.6,1.15,.75,kscale=.9,against=[('bushA',.6)])
fm=(dw<7)&gr&(wp<.1)&(ws<.3)&(sd>.6)
for t,n,c in(('flW',420,17),('flY',380,15),('flP',340,13),('flB',300,12)): scatter(t,n,patches(c,1.9,fm)**1.5*(meadow*(dw<9)),.75,1.25,.24,kscale=.7)
gw=~((XX>-8.35)&(XX<-4.4)&(ZZ>4.4)&(ZZ<7.6))*meadow*(np.where(inw,1,ss(16,5,dw)))*(.35+.65*ss(.1,.5,1-wp))
gsc=lambda x,z:float(.72+.5*np.clip(at(dw,x,z)/2.5,0,1)+.25*(1-min(1,max(0,at(sd,x,z))/2)))
play=((np.abs(XX)>6)&(np.abs(XX)<22)&(ZZ>-20)&(ZZ<30)); gw=gw*np.where(play,1.5,1)*np.where(dw>9,.6,1)
scatter('grass',56000,gw,.75,1.3,.165,kscale=.55,sfun=gsc)
scatter('grassT',2600,gw*(ss(-.4,.6,dw-T['din']*.35)*ss(8,3,dw)+.8*(sd<1.6)*(dw<6)),.8,1.35,.6,kscale=.9)
scatter('mush',46,gr*ss(.3,1,dw)*ss(3,1.2,dw)*(1-wp),.7,1.3,1.5)
print({k:len(v) for k,v in P.items()})
# ---- 流向 ----
def path(d,u=0):
  Q=np.array([(-3.2,6),(0,11),(0,26),(6,33),(12,37),(22,42),(27,45),(30.4,45.4)],float); 
  for a,b in zip(Q[:-1],Q[1:]):
    L=np.linalg.norm(b-a)
    if d<=L: t=(b-a)/L; p=a+t*d; return p,t
    d-=L
  return Q[-1],t
E.flow(river)
# ---- 天光遮蔽 ----
ao=E.shade([('oak',1.5,.34),('cherry',1.3,.30),('willow',1.4,.3),('birch',.7,.3),('pine',1.0,.3),('oak',4.9,.46),('willow',4.0,.44),('birch',2.3,.34),('pine',1.6,.45),('oakF',3.4,.5),('pineF',2.,.55),('bushA',.75,.55),('bushB',.7,.5),*[(f'rock{k}',.95,.62) for k in range(5)],('cherry',4.6,.42),
  ('fence',.42,.34),('lamp',.28,.5),('sign',.28,.5),('stump',.62,.55),('deer',.55,.42),('fawn',.5,.42),('rabbit',.26,.45),('pot',.85,.3),('rug',.95,.25),('mlog',1.0,.5),('bench',.6,.5),('tent',1.7,.5),('shelf',.6,.35),('reef',.8,.3)],
  [(37.6,74,.45,.55),(42.4,74,.45,.55),(-19,-14,2.6,.5),(-12,7,.7,.5),(-7.6,11,1.1,.45),(39,56,3,.35),(-8,-24,1.6,.5),(8,-24,1.6,.5)],
  [(-19,-14,3.9,3.7,0,.95,.80),(-12,7,1.12,1.12,.06,.62,.80),(-7.6,11,1.4,2.75,0,.60,.75),(-8.55,11,.42,2.4,0,.42,.55),(-13.35,8,.9,1.2,.4,.45,.7),(-19.4,26.9,2.7,3.1,1.72,.7,.7)])
_m=ao.shape[0]; _g=(np.arange(_m)+.5)*S/_m; _x,_z=np.meshgrid(X0+_g,Z0+_g)   # 两处一直死黑的坡：瀑布左边那面崖、湖左岸，天光补一点
for x0,x1,z0,z1,lo in((-9,1.5,-62,-52.5,.62),(31,54,19,36,.66)): w_=np.clip(np.minimum(np.minimum(_x-x0,x1-_x),np.minimum(_z-z0,z1-_z))/2.,0,1); ao=np.maximum(ao,lo*w_)
_H0=H.copy(); _w=np.exp(-(((XX-11.42)**2+(ZZ-44.5)**2)/1.3**2)**2); H[:]=H*(1-_w)+np.minimum(H,gf_(H,14))*_w   # 右岸崖顶孤零零的一根尖锥：只在出地形的时候抹平，不影响石头怎么摆
# 整面雕刻的峭壁（cliff.py）盖住的地方：地形压到石面下面，完全看不见的三角面删掉
from scipy.ndimage import map_coordinates as _mc, minimum_filter as _minf, maximum_filter as _maxf
_c=np.load(OUT+'/cliff_top.npz'); CT=np.full((N,N),-9.,np.float32); CM=np.zeros((N,N),np.float32); CL_=np.zeros((N,N),np.float32)
for n_ in('north','south','falls'):
  x_,z_,h_=_c[n_+'_b']; t_=_c[n_+'_top']; q_=_mc(t_,[(XX-x_)/h_,(ZZ-z_)/h_],order=0,mode='constant',cval=-9); m_=_c[n_+'_m']; CT=np.maximum(CT,np.where(m_>.02,q_,-9)); CM=np.maximum(CM,m_); CL_=np.maximum(CL_,_mc(_c[n_+'_low'],[(XX-x_)/h_,(ZZ-z_)/h_],order=0,mode='constant',cval=0))
CT=np.where((CT>-.10)&((CM>.98)|(CT>H-.33)),CT,-9)      # 每一处最高的石面；-9 = 没有
_lo=_minf(np.where(CT>-9,CT,99),size=11); _hv=np.where(_lo<90,np.minimum(H,_lo-.16),H); _gs=np.hypot(*np.gradient(gf_(H,3),C)); from scipy.ndimage import distance_transform_edt as _edt; _dwt=_edt(H>-.32)*C; _sw=(_gs>.42)&(_dwt<3.2)&(_minf(np.where(CT>.6,0,1),size=17)<1); _hv=np.where(_maxf(_sw,size=5),np.minimum(_hv,np.where(_dwt<.9,-.31,-.20)),_hv); H[:]=np.where(CM>.25,_hv,H); HV=H.copy()   # 贴着水的陡壁：地形整个让开，露出来的都是雕刻过的石头
E.mesh(bed=(sd<-.6)&(cl<0)); _hid=(CT-HV>.10)&(_minf(CT,size=9)>.30)&(_minf(CL_,size=5)>.5)&(CM>.9); _hid=~_maxf(~_hid,size=33)
def _drop():
  import struct,json; d=open(OUT+'/terrain.bin','rb').read(); a,b_,c_=struct.unpack('<III',d[:12]); J=json.loads(d[12:12+a]); V=np.frombuffer(d[12+a:12+a+b_],np.float32).reshape(-1,3); I=np.frombuffer(d[12+a+b_:],np.uint16); ch=[];o=[];n0=0
  for vo,vn,io,n_ in J['chunks']:
    t=I[io:io+n_].reshape(-1,3); p=V[vo+t.astype(int)]; k=np.ones(len(t),bool)
    for w_ in((1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(.33,.33,.34)): q=(p*np.array(w_)[None,:,None]).sum(1); k&=at(_hid,q[:,0],q[:,2])
    n0+=k.sum(); t=t[~k]; ch.append([vo,vn,sum(len(x) for x in o),t.size]); o.append(t.reshape(-1))
  j=json.dumps(dict(chunks=ch)).encode(); j+=b' '*(-len(j)%4); i_=np.concatenate(o).astype(np.uint16).tobytes(); open(OUT+'/terrain.bin','wb').write(struct.pack('<III',len(j),b_,len(i_))+j+d[12+a:12+a+b_]+i_); print('峭壁底下删掉地形面',n0)
_drop()
H[:]=np.maximum(HV,CT); _ao2=E.shade([(t_,r_*.8,k_*.6) for t_,r_,k_ in(('oak',4.9,.46),('willow',4.0,.44),('birch',2.3,.34),('pine',1.6,.45),('oakF',3.4,.5),('pineF',2.,.55))]); H[:]=_H0; _w=gf_(cv2.resize(CM,(_m,_m),interpolation=cv2.INTER_AREA),2); ao=ao*(1-_w)+np.maximum(_ao2,.40)*_w   # 石台上的草按新的石面算明暗
_st=np.hypot(*np.gradient(gf_(HV,2),C)); wr=np.maximum(wr,ss(.05,.3,CM)*ss(.7,1.2,_st)); wp=wp*(1-ss(.05,.3,CM)*ss(.7,1.2,_st)); H[:]=HV; E.maps(ao,ws,wr,wp); H[:]=_H0
# ---- 远处：浮空岛（带小树）、灯塔（下一章目标）----
for d,u in((25,1),(31,-1),(37,.9)):
  (px,pz),t_=path(d); px+=-t_[1]*u; pz+=t_[0]*u; P.setdefault('reef',[]).append([px,-1.02,pz,d*1.3,1.28,.5])
  for k in range(2): a=d*2+k*2.4; P['reef'].append([px+np.cos(a)*1.15,-.72,pz+np.sin(a)*1.0,a,.55+.12*k,.5])
for x,y,z,s in((-70,58,-185,14),(-128,46,-120,10),(104,60,-128,12),(168,50,20,14),(-150,60,40,15),(66,44,205,13)):
  yw=R.random()*6.28; far('isle',x,y,z,s,yw); far('isleV',x,y,z,s,yw)
  for k in range(int(5+s*.7)): a=R.random()*6.28; d=s*.72*np.sqrt(R.random()); far('pineF' if R.random()<.45 else 'oakF',x+np.cos(a)*d,y+s*.09,z+np.sin(a)*d,R.uniform(.55,.95),a)
far('light',103.5,float(hy(103.5,98.5)[0])-.6,98.5,1.35,2.2)
R=E.R=np.random.default_rng(612) # 放最后、单独的随机数：不打乱前面已经定稿的布点
scatter('grassT',260,((ZZ>22)&(ZZ<47)&(XX>1)&(XX<30)&(sd>.35)&(sd<6.5)&(slope<.84)&(H>-.1))*1.,.7,1.25,.55,kscale=.9) # 急流两岸的光绿坡：漂流时离得最近，补高草
scatter('fern',16,((ZZ>22)&(ZZ<47)&(XX>1)&(XX<30)&(sd>.5)&(sd<5)&(slope<.7)&(H>-.1))*1.,.8,1.2,1.8)
m_=((XX>5)&(XX<15)&(ZZ>26)&(ZZ<32)&(sd>.25)&(slope<.75))*(.25+wr)
scatter('grassT',95,m_,.75,1.3,.34); scatter('grass',150,m_,.9,1.3,.22); scatter('fern',9,m_,.8,1.15,.9); scatter('flW',16,m_,.8,1.2,.4)
# ---- 岩壁嵌石块：峡谷两岸和瀑布崖，大中小三档；朝外的面顺着岩壁，一多半埋在里面。单独的随机数 ----
vz=segd(13.6,31.5,38.5,56); RB=np.random.default_rng(77); gz,gx=np.gradient(gf_(H,2),C); st_=np.hypot(gx,gz); B0=[]; BX=np.array([(a,b,c) for a in(-.95,0,.95) for b in(-.6,0,.6) for c in(-.55,0,.55)])
can=(slope>.95)&(H>-.55)&(ZZ>21)&(ZZ<np.where(XX>19,42.5,50))&(XX>-3)&(XX<32)&(pd>1.6); fal=(slope>.95)&(H>-.55)&(ZZ<-42)&(ZZ>-66)&(np.abs(XX-1)<22)
# 先铺大板：左岸那面光坡盖住七成
WL=[]; w_=can*(st_>1.0)*1.; cp=w_.ravel().cumsum()
for _ in range(14000):
  if len(WL)>=26: break
  j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; s_=RB.uniform(.62,1.05); g=np.array([-float(at(gx,x,z)),-float(at(gz,x,z))]); g/=np.hypot(*g)+1e-6; y=float(hy(x,z)[0]); f_=(x-13.6)*.584+(z-31.5)*.812; sd_=(x-13.6)*-.812+(z-31.5)*.584
  if at(rd,x,z)<2.5+.45*s_ or at(dw,x,z)<.5+.9*s_ or np.hypot(x-13.6,z-31.5)<1.2+1.7*s_ or (f_>.3 and (sd_+1.7*s_)/f_>-.36 and (np.hypot(x-13.6,z-31.5)<4.5 or float(at(vz,x,z))<1.2+1.6*s_)) or any((x-a)**2+(z-b)**2+(y-c)**2<(1.15*(s_+d))**2 for a,b,c,d in WL): continue
  yw=np.arctan2(g[0],g[1])+RB.normal(0,.14); em=.10*s_; cx,cy,cz=x-g[0]*em,y-.05*s_,z-g[1]*em; q=np.array([(a,b,c) for a in(-1.6,0,1.6) for b in(-1.1,0,1.1) for c in(-.45,0,.45)])*s_; wx=cx+q[:,0]*np.cos(yw)+q[:,2]*np.sin(yw); wz=cz-q[:,0]*np.sin(yw)+q[:,2]*np.cos(yw); up_=hy(wx,wz)>cy+q[:,1]
  if not .40<up_.mean()<.80 or up_[q[:,2]<0].mean()<.70: continue
  WL.append((x,z,y,s_)); P.setdefault('slab',[]).append([cx,cy,cz,yw,s_,RB.random()])
print('大岩板',len(WL)); B0+=[(a,b,c,d*1.15) for a,b,c,d in WL]
for wall,gap_,L_ in((can,.80,((17,1.35,2.0),(46,.8,1.2),(80,.42,.72))),(fal,.50,((30,1.45,2.2),(66,.9,1.4),(130,.42,.8)))):
  for n_,s0,s1 in L_:
    w_=wall*np.clip(st_,0,2.5)*np.sqrt(1+st_**2); cp=w_.ravel().cumsum(); k=0
    for _ in range(9000):
      if k>=n_: break
      j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; s_=RB.uniform(s0,s1); g=np.array([-float(at(gx,x,z)),-float(at(gz,x,z))]); g/=np.hypot(*g)+1e-6; y=float(hy(x,z)[0])
      if at(rd,x,z)<2.6+.5*s_ or at(dw,x,z)<.35+.6*s_ or abs(x-2.2)<3.0+1.05*s_ and z<-50 or (((x-13.6)*.584+(z-31.5)*.812)>.3 and ((x-13.6)*-.812+(z-31.5)*.584+1.3*s_)/((x-13.6)*.584+(z-31.5)*.812)>-.36 and (np.hypot(x-13.6,z-31.5)<1.8+1.6*s_ or float(at(vz,x,z))<1.3+1.3*s_)) or np.hypot(x-13.6,z-31.5)<1.+1.2*s_ or any((x-a)**2+(z-b)**2+(y-c)**2<(gap_*(s_+d))**2 for a,b,c,d in B0): continue
      yw=np.arctan2(g[0],g[1])+RB.normal(0,.24); em=(.42 if wall is fal else .38)*s_; cx,cy,cz=x-g[0]*em,y-.12*s_,z-g[1]*em; q=BX*s_; wx=cx+q[:,0]*np.cos(yw)+q[:,2]*np.sin(yw); wz=cz-q[:,0]*np.sin(yw)+q[:,2]*np.cos(yw); ins=(hy(wx,wz)>cy+q[:,1]).mean()
      lo=(hy(wx,wz)>cy+q[:,1])[q[:,1]<0].mean()   # 下半截有没有靠
      if not .54<ins<.88 or lo<.72: continue   # 埋得不够（悬空）或者全埋住的不要
      k+=1; B0.append((x,z,y,s_)); P.setdefault('block',[]).append([cx,cy,cz,yw,s_,RB.random()])
# ---- 空地的看点：花丛（大中小、一丛一色）、踏脚石、小动物、营地的锅和毯子 ----
RF=np.random.default_rng(141)
for t_ in('flW','flY','flP','flB'): P[t_]=[q for q in P[t_] if RF.random()>.30]
def bed(t_,x,z,r_,n_):
  m=0
  for _ in range(n_*6):
    if m>=n_: break
    a=RF.random()*6.283; d=r_*np.sqrt(RF.random()); u,v_=x+np.cos(a)*d*1.25,z+np.sin(a)*d*.8
    if at(wp,u,v_)>.25 or at(sd,u,v_)<.6 or not ok(u,v_,0,.8): continue
    m+=1; P[t_].append([u,float(hy(u,v_)[0]),v_,RF.random()*6.28,RF.uniform(.95,1.45)*(1.12-.4*d/r_),RF.random()])
for x,z,c in((-16.6,6.6,'PWY'),(-17.4,1.6,'YWB'),(-15.2,-4.6,'BWP'),(-17.2,18.2,'WYP'),(-9.2,24.4,'YPW'),(-15.0,-9.6,'PYW'),(13.6,2.6,'BWY'),(18.6,.2,'PWB'),(12.6,-3.2,'YWP'),(18.6,-7.4,'WBY'),(10.8,8.6,'WPY'),(19.0,8.2,'YPB'),(-18.6,-23.0,'BPW'),(33.6,69.6,'PYW'),(46.6,64.4,'YWB'),(48.2,53.0,'WPB'),(36.4,47.6,'BYW')):
  a=RF.random()*6.28; bed('fl'+c[0],x,z,1.25,26); bed('fl'+c[1],x+np.cos(a)*1.7,z+np.sin(a)*1.3,.85,14); bed('fl'+c[2],x+np.cos(a+2.2)*1.6,z+np.sin(a+2.2)*1.3,.5,7)
for x,z,y in((16.55,5.75,.3),(17.45,6.55,1.9),(18.45,7.05,4.),(19.45,7.75,5.2),(20.3,8.7,.9)): P.setdefault('flag',[]).append([x,float(hy(x,z)[0])+.045,z,y,RF.uniform(.82,1.0),RF.random()])
def free(x,z,r_):   # 往旁边挪到没有树、灌木、石头挡着的地方
  for q in range(400):
    d=.06*np.sqrt(q)*3; a=q*2.4; u,v_=x+np.cos(a)*d,z+np.sin(a)*d
    if all((np.hypot(np.array(P[t_])[:,0]-u,np.array(P[t_])[:,2]-v_)>r_+e).all() for t_,e in(('oak',.5),('birch',.3),('pine',.6),('cherry',.5),('bushA',.7),('bushB',.7),('fence',.5),('stump',.5),('mlog',1.2),*[(f'rock{k}',.6) for k in range(5)])): return u,v_
  return x,z
for t_,x,z,y,s_ in(('deer',24.4,-6.6,-2.2,1.),('fawn',23.7,-7.9,-1.3,.66),('deer',-24.6,-1.6,1.3,.95),('rabbit',-23.4,8.6,1.8,1.25),('rabbit',-24.5,10.6,.9,1.0),('rabbit',23.3,1.6,-1.9,1.25),('rabbit',24.6,-.3,-1.2,1.),('rabbit',34.8,69.9,2.6,1.2),('fawn',46.9,70.4,3.6,.72),('rabbit',-23.7,-9.4,1.2,1.1),('rabbit',20.4,15.4,3.3,1.2)):
  u,v_=free(x,z,.35); P.setdefault(t_,[]).append([u,float(hy(u,v_)[0]),v_,y,s_,RF.random()])
for x,z,s_ in((-15.6,28.6,.85),(23.9,9.4,1.1),(14.6,-9.8,1.)): P.setdefault('squir',[]).append([x,float(hy(x,z)[0])+.47*s_,z,1.2 if x<0 else -1.4,1.25,RF.random()])
LA=np.array(P['lily'])
for x,z in((-4.5,-1),(5,9),(4.6,-15),(36.4,54.4),(41,58),(9,24),(-4.6,17)): q=LA[np.argmin(np.hypot(LA[:,0]-x,LA[:,2]-z))]; P.setdefault('frog',[]).append([q[0]+.05,q[1]+.004,q[2],RF.random()*6.28,1.15,RF.random()])
P['grass']=[q for q in P['grass'] if not(-10.2<q[0]<-6.4 and -19.5<q[2]<-14.6)]; P['grassT']=[q for q in P['grassT'] if not(-10.2<q[0]<-6.4 and -19.5<q[2]<-14.6)]
P['oak']=[q for q in P['oak'] if not(-17<q[0]<-6 and 30<q[2]<40)]   # 营地后面别让一棵大树把俯瞰全挡了
P['pot']=[[-12.5,0.,26.5,.4,1.,.5]]; P['rug']=[[-16.7,float(hy(-16.7,26.9)[0])+.01,26.9,.18,1.,.5]]

# 左岸那面墙和石块缝里：碎石、草丛，盖住台阶的边
wl=can&(slope>.5)&(slope<1.6)
for t_,n_,s0,s1 in(('grassT',150,.6,1.1),('fern',16,.6,1.),('bushA',7,.45,.8)):
  cp=(wl*1.).ravel().cumsum()
  for _ in range(n_): j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; P[t_].append([x,float(hy(x,z)[0])-.05,z,RB.random()*6.28,RB.uniform(s0,s1),RB.random()])
P['mush']=[q for q in P['mush'] if at(slope,q[0],q[2])<.45 and at(wr,q[0],q[2])<.3]
# 近处那面陡坡（镜头贴着走的地方）手摆：从机位往画面里的点打射线，落在坡面哪里就放哪里
def stick(o,l,items,em=.16,dy=0.,tm=14,ys=.12):
  o=np.array(o,float); f_=np.array(l,float)-o; f_/=np.linalg.norm(f_); r_=np.cross(f_,[0,1,0]); r_/=np.linalg.norm(r_); u_=np.cross(r_,f_); k=np.tan(np.radians(27.5))
  for px,py,t_,s_,*ro in items:
    d=f_+r_*(px/1280*2-1)*k*1280/740+u_*(1-py/740*2)*k; d/=np.linalg.norm(d); q=None
    for t in np.arange(.4,tm,.05):
      p=o+d*t
      if p[1]<float(hy(p[0],p[2])[0]): q=p; break
    if q is None: print('没打中',px,py); continue
    g=np.array([-float(at(gx,q[0],q[2])),-float(at(gz,q[0],q[2]))]); g/=np.hypot(*g)+1e-6; dr=float(at(rd,q[0],q[2])); print('手摆',t_,s_,np.round(q,1),'距镜头',round(t,1),'距航线',round(dr,1))
    if dr<2.3+.5*s_: print('  太靠近航线，不放'); continue
    P[t_].append([q[0]-g[0]*em*s_,q[1]-dy*s_,q[2]-g[1]*em*s_,np.arctan2(g[0],g[1])+RB.normal(0,ys),s_,RB.random()])
stick((13.6,2.2,31.5),(19,1.6,39),((150,560,'slab',.50),(285,640,'slab',.36),(300,430,'block',.46),(60,330,'slab',.44),(210,250,'block',.55),(345,560,'block',.30),(390,680,'block',.30),(230,120,'block',.5)))
stick((13.9,2.9,38.0),(24,1.2,43.1),((60,300,'slab',.55),(150,470,'slab',.42),(120,170,'block',.6),(205,340,'block',.4)),.62,.45)
stick((40,2.3,62),(41,2.0,80),((120,500,'slab',.46),(300,520,'slab',.40),(35,600,'block',.5),(400,560,'block',.34),(955,460,'slab',.36),(1010,500,'block',.34)),.30,.12)   # 出口左右那两面光坡
# 12-25 第 13 轮：左岸那面光溜溜的斜坡（08、09 里最显眼的空白）盖上石块
stick((13.6,2.2,31.5),(19,1.6,39),((447,55,'block',0.55),(471,150,'block',0.5),(492,248,'block',0.48),(506,346,'block',0.42),(530,441,'block',0.42),(518,531,'block',0.34),(553,551,'block',0.28)),.34)
stick((4,2.8,29),(12,.5,38),((342,134,'block',0.55),(366,213,'block',0.5),(382,293,'block',0.46),(392,370,'block',0.4),(321,339,'block',0.42),(333,425,'block',0.4),(278,461,'block',0.36)),.34)
_b=P['block']+P['slab']; P['block']=[q for q in P['block'] if q[4]>1.2 or sum(np.hypot(q[0]-w[0],q[2]-w[2])+abs(q[1]-w[1])<1.5*(q[4]+w[4]) for w in _b)>1]   # 孤零零粘在坡上的小块不要
# 峡谷左岸坡脚：几堆落石
ft=(ZZ>24)&(ZZ<47)&(XX>-3)&(XX<33)&(H>-.45)&(H<.60)&(slope>.22)&(rd>3.0)&(dw>.8); cp=(ft*1.).ravel().cumsum(); FC=[]
for _ in range(4000):
  if len(FC)>=26 or cp[-1]<=0: break
  j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C
  if any(np.hypot(x-a,z-b)<2.1 for a,b in FC): continue
  FC.append((x,z))
  for q in range(6):
    s_=[.95,.62,.5,.36,.3,.24][q]*RB.uniform(.85,1.15); a=RB.random()*6.28; d=0 if q==0 else RB.uniform(.7,1.35); u,v_=x+np.cos(a)*d,z+np.sin(a)*d
    if at(rd,u,v_)<2.6+.5*s_ or at(dw,u,v_)<.3+.6*s_: continue
    P[f'rock{int(RB.integers(5))}'].append([u,float(hy(u,v_)[0])-.30*s_,v_,RB.random()*6.28,s_,RB.random()])
# 石龟池边：小石子、草，打散那条直直的水边线
for _ in range(90):
  a=RB.random()*6.283; x,z=39+np.cos(a)*6.2,56+np.sin(a)*5.2
  for k in range(40):
    if abs(float(at(pd,x,z))-RB.uniform(-.10,.14))<.06: break
    x+=(39-x)*.03; z+=(56-z)*.03
  t_=('pebb','pebb','grassT','rock%d'%int(RB.integers(5)))[int(RB.integers(4))]; s_={'pebb':RB.uniform(.8,1.3),'grassT':RB.uniform(.45,.7)}.get(t_,RB.uniform(.20,.44)); P[t_].append([x,float(hy(x,z)[0])-(.12*s_ if t_[:4]=='rock' else 0),z,RB.random()*6.28,s_,RB.random()])
# 漂流时看石龟、樱花、灯塔的视线里不留大树
sv=np.minimum(np.minimum(segd(0,20,14,38),segd(2,24,39,56)),segd(4,28,70,75))
for t_,d_ in(('oak',7.),('willow',6.),('birch',4.5),('pine',4.5),('oakF',6.5),('pineF',4.5),('cherry',0.)): P[t_]=[q for q in P[t_] if not(float(at(sv,q[0],q[2]))<d_ and q[2]>21)]
for k in range(5):   # 漂流后半段镜头贴着岸走：航线两边的大石头换成小的，别占掉半张画面
  for q in P[f'rock{k}']:
    if q[4]>.45 and float(at(rd,q[0],q[2]))<5.2 and q[2]>34: q[4]=.36; q[1]=float(hy(q[0],q[2])[0])-.13
# 摆完统一检查：峡谷、瀑布、出口的石头，悬空的往下按，按不实的不要；孤零零粘在坡上的小块不要
_k0=sum(len(P[k]) for k in P if k[:4] in('rock','bloc','slab')); _al=np.array([[q[0],q[1],q[2],q[4]*(1.7 if k=='slab' else 1)] for k in('block','slab') for q in P[k]])
def _ins(q,ex): b=np.array([(a,c,d) for a in(-1,0,1) for c in(-1,0,1) for d in(-1,0,1)],float)*ex*q[4]; c_,s_=np.cos(q[3]),np.sin(q[3]); X_=q[0]+b[:,0]*c_+b[:,2]*s_; Z_=q[2]-b[:,0]*s_+b[:,2]*c_; return (hy(X_,Z_)>q[1]+b[:,1])
for t_,ex,need in(('block',(.85,.55,.5),.40),('slab',(1.7,1.1,.42),.38)):
  out=[]
  for q in P[t_]:
    if t_=='block' and q[4]<.8 and (np.sqrt(((_al[:,:3]-np.array(q[:3]))**2).sum(1))<1.0*(q[4]+_al[:,3])).sum()<2: continue
    i_=_ins(q,ex)
    if i_.mean()>=need and i_[np.arange(27)//3%3==0].mean()>=.5: out.append(q)
  P[t_]=out
for k in range(5):
  out=[]
  for q in P[f'rock{k}']:
    if not(20<q[2]<50 and -4<q[0]<34) and not(q[2]<-42) and not(q[2]>69): out.append(q); continue
    a_=np.arange(8)*.7854; h_=hy(q[0]+np.cos(a_)*.58*q[4],q[2]+np.sin(a_)*.58*q[4]); low=float(np.sort(h_)[1]); d_=(q[1]+.10*q[4])-low   # 八个脚点里至少七个要埋进去
    if d_>.62*q[4]: continue
    q[1]-=max(0,d_); out.append(q)
  P[f'rock{k}']=out
# 12-25 第 20 轮：漂流到 46 米时左边那面光坡、09 露底模的两处、瀑布左边那面黑崖，贴坡铺扁石头
_n0={k:len(P[k]) for k in('slab','block')}
stick((14.462,2.037,36.432),(14.462+.8564,2.037-.2133,36.432+.4702),((35,420,'slab',.50),(128,452,'block',.52),(205,430,'rock1',.44),(70,565,'slab',.36),(168,548,'block',.40),(30,655,'rock3',.46),(128,655,'block',.36),(215,520,'block',.28),(95,350,'block',.46),(170,350,'slab',.30),(20,500,'block',.42),(235,610,'rock0',.24),(182,640,'rock2',.38),(205,668,'rock4',.28)),.10,.10,ys=.42)
stick((14.462,2.037,36.432),(14.462+.8564,2.037-.2133,36.432+.4702),((190,600,'grassT',1.1),(160,665,'grassT',1.2),(215,655,'grassT',1.),(100,612,'fern',.9),(60,500,'grassT',.9),(150,500,'grassT',.8)),0,.04)
stick((13.6,2.2,31.5),(19,1.6,39),((300,700,'slab',.34),(370,705,'block',.38),(440,700,'block',.34),(485,715,'block',.28),(425,440,'block',.40),(455,520,'rock2',.34),(440,600,'block',.32),(480,650,'rock0',.28),(500,730,'rock3',.24)),.22,.06,ys=.3)
stick((2,2.5,-38),(2,3,-58),((512,190,'block',.75),(545,235,'block',.55),(515,285,'block',.70),(552,325,'block',.50),(520,375,'block',.72),(556,405,'block',.46),(500,420,'block',.6)),.30,.05,26)
def seat(q,ex):   # 底面 9 个点至多露 1 个：不够就往坡里、往下推，推不进去的不要
  for _ in range(9):
    b=np.array([(a,-1,d) for a in(-1,0,1) for d in(-1,0,1)],float)*ex*q[4]; c_,s_=np.cos(q[3]),np.sin(q[3]); X_=q[0]+b[:,0]*c_+b[:,2]*s_; Z_=q[2]-b[:,0]*s_+b[:,2]*c_
    if (hy(X_,Z_)>q[1]+b[:,1]-.02).sum()>=8: return True
    q[0]-=s_*.07*q[4]; q[2]-=c_*.07*q[4]; q[1]-=.09*q[4]
  return False
for t_,ex in(('block',(.80,.55,.5)),('slab',(1.55,1.0,.42))):
  P[t_]=[q for i,q in enumerate(P[t_]) if q[2]<20 and i<_n0[t_] or (seat(q,ex) and _ins(q,ex).mean()<.95)]
for q in P['block']:
  if np.hypot(q[0]-8.24,q[2]+52.0)<.2 and abs(q[1]-1.02)<.3: q[5]=.2; q[1]-=.30; print('瀑布右边那块尖朝下的换了形状')
_rt=np.load(E.COMMON+'/rocks.npz')
for k in range(5): _t=_rt[f'{k}_p'][:,1].max(); P[f'rock{k}']=[q for q in P[f'rock{k}'] if not(at(sd,q[0],q[2])<.5 and at(pd,q[0],q[2])>.6 and float(hy(q[0],q[2])[0])<-.45 and q[1]+_t*q[4]<-.22) and not(at(pd,q[0],q[2])<-.45)]   # 沉在水下、只剩一团影子的不要
# 湖左岸那面坡：草、蕨、灌木铺一半
lb=(XX>32)&(XX<52)&(ZZ>21)&(ZZ<35)&(sd>.4)&(slope<2.2); cp=(lb*1.).ravel().cumsum()
for t_,n_,s0,s1 in(('grassT',420,.8,1.5),('fern',30,.8,1.3),('bushA',12,.6,1.0),('bushB',6,.6,.9)):
  for _ in range(n_): j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; P[t_].append([x,float(hy(x,z)[0])-.05,z,RB.random()*6.28,RB.uniform(s0,s1),RB.random()])
print('石头检查：删掉',_k0-sum(len(P[k]) for k in P if k[:4] in('rock','bloc','slab')),'块')
# 草、蕨、灌木、花也查：脚下一圈往下探，最低处和根差太多（长在崖边、一半悬在外面）就不种，差一点就往下按
_k1=sum(len(v) for v in P.values())
for t_,r_,tol in(('grass',.10,.10),('grassT',.16,.12),('fern',.30,.22),('bushA',.38,.26),('bushB',.38,.26),('flW',.08,.08),('flY',.08,.08),('flP',.08,.08),('flB',.08,.08),('reed',.10,.30),('mush',.06,.06)):
  if not P.get(t_): continue
  A_=np.array(P[t_],float); rr=r_*A_[:,4]; lo_=np.full(len(A_),9e9)
  for a in np.arange(6)*1.0472: lo_=np.minimum(lo_,hy(A_[:,0]+np.cos(a)*rr,A_[:,2]+np.sin(a)*rr))
  c_=hy(A_[:,0],A_[:,2]); gap=c_-lo_; keep=gap<tol*np.maximum(A_[:,4],.6)*2.2
  if t_!='reed': A_[:,1]=np.minimum(A_[:,1],lo_+.35*gap)      # 坡上的往下按到最低脚点附近
  P[t_]=[list(q) for q,k_ in zip(A_,keep) if k_]
for t_ in('grass','grassT','fern','bushA','bushB','flW','flY','flP','flB','pebb'): P[t_]=[q for q in P[t_] if not at(pd,q[0],q[2])<-.45]   # 石龟池底不长草
for t_ in('deer','fawn','rabbit'):   # 小动物脚边压几簇草，不再像摆上去的
  for q in P[t_]:
    for _ in range(5): a=RB.random()*6.28; d=RB.uniform(.12,.42)*(1.5 if t_=='deer' else 1); x,z=q[0]+np.cos(a)*d,q[2]+np.sin(a)*d; P['grassT'].append([x,float(hy(x,z)[0])-.03,z,RB.random()*6.28,RB.uniform(.35,.6) if t_=='rabbit' else RB.uniform(.5,.85),RB.random()])
print('草木落地检查：删掉',_k1-sum(len(v) for v in P.values()),'株')
P['kfish']=[[6.0,-1.75,-46.4,-2.6,1.55,.5]]
for k in range(5):   # 林边那两块叠在一起看着像蘑菇：小的拿掉，大的坐低
  P[f'rock{k}']=[q for q in P[f'rock{k}'] if np.hypot(q[0]-23.16,q[2]+.30)>.35]
  for q in P[f'rock{k}']:
    if np.hypot(q[0]-24.52,q[2]+.59)<.3: q[1]-=.32
print('岩壁石块',len(B0))
# ---- 峭壁换成整面雕刻之后：原来嵌的石块拿掉，草木重新落到石台上，落不稳的不要，再给石台补草 ----
HC=np.maximum(HV,CT); RC=np.random.default_rng(2612); hc=lambda x,z: _mc(HC,[(np.atleast_1d(z)-Z0)/C-.5,(np.atleast_1d(x)-X0)/C-.5],order=1,mode='nearest')
def spread(x,z,r_): a=np.arange(8)*.7854; h_=np.array([hc(x+np.cos(t)*r_,z+np.sin(t)*r_) for t in a]); return h_.max(0)-h_.min(0),h_.min(0)
for t_ in('block','slab'):
  P[t_]=[]
  if not P[t_]: del P[t_]
n0_=sum(len(v) for v in P.values())
for t_,r_,tol in(('grass',.12,.10),('grassT',.16,.12),('fern',.28,.16),('bushA',.40,.30),('bushB',.40,.30),('flW',.10,.08),('flY',.10,.08),('flP',.10,.08),('flB',.10,.08),('mush',.08,.06),('oak',.5,.8),('oakF',.6,1.2),('birch',.3,.5),('pine',.4,.7),('pineF',.5,1.2),('cherry',.5,.8),('willow',.5,.8),('pebb',.3,.12)):
  if not P.get(t_): continue
  A_=np.array(P[t_],float); m_=at(CM,A_[:,0],A_[:,2])>.02; on=at(CT,A_[:,0],A_[:,2])>-9; s_,lo_=spread(A_[:,0],A_[:,2],r_*np.maximum(A_[:,4],.6)); A_[:,1]=np.where(m_,np.where(t_ in('oak','oakF','birch','pine','pineF','cherry','willow'),lo_-.10,lo_-.03),A_[:,1]); P[t_]=[list(q) for q,k_ in zip(A_,~(m_&on&(s_>tol*np.maximum(A_[:,4],.7)))) if k_]
for k in range(5): P[f'rock{k}']=[q for q in P[f'rock{k}'] if at(CM,q[0],q[2])<=.02 or at(CT,q[0],q[2])<q[1]+.45*q[4]]
fl_=(CT>-.15)&(CM>.3); gz_,gx_=np.gradient(gf_(HC,1.2),C); fl_&=np.hypot(gx_,gz_)<.42; fl_=(fl_*(1+2.5*(rd<11))).astype(np.float64)
for t_,n_,s0,s1,r_,tol in(('grass',2600,.7,1.15,.12,.10),('grassT',620,.6,1.15,.15,.11),('fern',70,.6,1.05,.26,.15),('bushA',26,.5,.95,.36,.28),('bushB',9,.5,.8,.36,.28),('flW',60,.8,1.2,.1,.08),('flY',50,.8,1.2,.1,.08)):
  cp=fl_.ravel().cumsum(); k=np.searchsorted(cp,RC.random(n_)*cp[-1]); j,i=np.divmod(k,N); x=X0+(i+RC.random(n_))*C; z=Z0+(j+RC.random(n_))*C; sz=RC.uniform(s0,s1,n_); s_,lo_=spread(x,z,r_*sz)
  for a in np.where(s_<tol)[0]: P[t_].append([x[a],lo_[a]-.03,z[a],RC.random()*6.28,sz[a],RC.random()])
# 台面边上往下挂的藤：找「脚下平、往外一步就掉下去一米多」的地方
_ys=np.linspace(0,6.2832,12,endpoint=False); ev=((CT>.9)&(CM>.6)&(np.hypot(gx_,gz_)>.9)).astype(np.float64); cp=ev.ravel().cumsum(); V_=[]
for _ in range(26000):
  if len(V_)>=60: break
  j,i=divmod(int(np.searchsorted(cp,RC.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; h0=float(hc(x,z)[0]); hs=hc(x+np.cos(_ys)*.34,z+np.sin(_ys)*.34); a=_ys[int(np.argmin(hs))]; hb=float(hc(x-np.cos(a)*.22,z-np.sin(a)*.22)[0]); dr=hb-float(hs.min())
  if dr<1.25 or abs(hb-h0)>.12 or hc(x+np.cos(a)*.9,z+np.sin(a)*.9)[0]>hb-1.1 or (z>20 and any(np.hypot(x-c1,z-c2)<1.6 for c1,c2 in((13.6,31.5),(4,29)))) or any(np.hypot(x-c1,z-c2)<.55 for c1,c2,*_q in V_): continue
  V_.append((x,z,hb,a,dr))
P['vine']=[[x+np.cos(a)*.10,h_+.02,z+np.sin(a)*.10,np.pi/2-a,float(np.clip(dr/1.9*RC.uniform(.75,1.05),.55,1.25)),RC.random()] for x,z,h_,a,dr in V_]; print('藤',len(V_))
for cx_,cz_ in((52.8,62.2),(30.0,71.4)): P['oak']=[q for q in P['oak'] if np.hypot(q[0]-cx_,q[2]-cz_)>7.2]; P['birch']=[q for q in P['birch'] if np.hypot(q[0]-cx_,q[2]-cz_)>4.2]   # 樱花不再从别的树冠里穿出来
# 路边：一簇簇渐稀的矮草，草和路咬在一起
_pe=T['pdm']; em=((_pe>-.10)&(_pe<.55)&(sd>.5)&((dw<.4)|(ZZ>70))&(T['wr']<.3))*(ss(.55,-.05,_pe)*.5+.5).astype(np.float64); cp=em.ravel().cumsum(); k=np.searchsorted(cp,RC.random(3300)*cp[-1]); j,i=np.divmod(k,N); x=X0+(i+RC.random(3300))*C; z=Z0+(j+RC.random(3300))*C
for a in range(3300):
  if not ok(x[a],z[a],0,.6): continue
  w_=np.clip((_pe[int((z[a]-Z0)/C),int((x[a]-X0)/C)]+.10)/.45,0,1); P['grass'].append([x[a],float(hy(x[a],z[a])[0])-.055,z[a],RC.random()*6.28,RC.uniform(.46,.70)+.30*w_,RC.random()])
# 高低不一：一片高、一片矮，中间几块草稀的地方
_nz=cv2.resize(RC.random((58,58)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*.6+cv2.resize(RC.random((21,21)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*.4
G_=np.array(P['grass']); w_=at(_nz,G_[:,0],G_[:,2]); G_[:,4]*=np.clip(1.06+(w_-.5)*1.6,.80,1.40); P['grass']=[list(q) for q in G_]
_nf=0
for k in range(5):
  out=[]
  for q in P[f'rock{k}']:
    if at(CM,q[0],q[2])>.02 or at(pd,q[0],q[2])<.8: out.append(q); continue
    a_=np.arange(12)*.5236; lo_=float(np.min(np.r_[hy(q[0]+np.cos(a_)*.80*q[4],q[2]+np.sin(a_)*.80*q[4]),hy(q[0]+np.cos(a_)*.45*q[4],q[2]+np.sin(a_)*.45*q[4])])); top=q[1]+.85*q[4]
    if q[1]-.02>lo_: _nf+=1; q[1]=max(lo_+.02,q[1]-.62*q[4])
    if q[1]+.80*q[4]<float(hy(q[0],q[2])[0])+.06 or q[1]-.25*q[4]>lo_: continue   # 沉没了的、坡太陡坐不住的不要
    out.append(q)
  P[f'rock{k}']=out
print('按实落地的石头',_nf)
_f=np.array(P['fence']); _u=np.stack([np.cos(_f[:,3]),-np.sin(_f[:,3])],1); _pp=np.concatenate([_f[:,[0,2]],_f[:,[0,2]]-_u*1.5*_f[:,4:5]]); _e=_f[:,[0,2]]+_u*1.5*_f[:,4:5]   # 每段栅栏自带两根柱子，另一头要靠下一段接上：接不上的补一根收尾柱
P['fpost']=[[q[0],float(hy(q[0],q[1])[0])-.02,q[1],RC.random()*6.28,1.,RC.random()] for q in _e if np.hypot(*(_pp-q).T).min()>.16]; print('收尾柱',len(P['fpost']))
# 出口左右两面光坡：原来搭着大石板，改成坐进坡里的石头 + 灌木 + 高草
def rayhit(o,l,px,py,tm=30):
  o=np.array(o,float); f_=np.array(l,float)-o; f_/=np.linalg.norm(f_); r_=np.cross(f_,[0,1,0]); r_/=np.linalg.norm(r_); u_=np.cross(r_,f_); k=np.tan(np.radians(27.5)); d=f_+r_*(px/1280*2-1)*k*1280/740+u_*(1-py/740*2)*k; d/=np.linalg.norm(d)
  for t in np.arange(.5,tm,.05):
    p=o+d*t
    if p[1]<float(_mc(HV,[[(p[2]-Z0)/C-.5],[(p[0]-X0)/C-.5]],order=1)[0]): return p
  return None
for cam,look,items in((((40,2.3,62),(41,2.,80)),None,((35,515,'rock1',1.15,5.84),(120,520,'rock3',.95,3.88),(205,505,'rock0',.80,.64),(285,500,'rock2',.62,2.31),(75,560,'grassT',1.3),(150,560,'grassT',1.2),(30,575,'bushA',1.),(230,545,'bushA',.9),(180,470,'bushB',.9),(960,460,'rock3',.8),(1015,485,'rock1',.6),(330,520,'fern',1.1),(100,475,'fern',1.2))),
  (((24.4,2.2,45.4),(37,1.4,56)),None,((150,640,'rock3',.50),(95,600,'rock1',.42),(185,690,'rock0',.40),(130,715,'rock4',.34),(170,590,'grassT',.9),(120,660,'grassT',.9),(200,640,'grassT',.8),(60,690,'grassT',1.),(150,700,'grassT',.8)))):
  for px,py,t_,s_,*ro in items:
    q=rayhit(*cam,px,py)
    if q is not None: P[t_].append([q[0],q[1]-(.30*s_ if t_[:4]=='rock' else .05),q[2],ro[0] if ro else RC.random()*6.28,s_,RC.random()])
for t_ in('grass','grassT','fern','reed','flW','flY','flP','flB'): P[t_]=[q for q in P[t_] if not(-8.55<q[0]<-4.6 and 4.35<q[2]<7.65)]   # 码头木板里不长草
P['pine']=[q for q in P['pine'] if not(abs(q[0]-2)<8.5 and q[2]<-49)]; P['pineF']=[q for q in P['pineF'] if not(abs(q[0]-2)<6 and -66<q[2]<-49)]   # 瀑布顶上那棵只露下半截的
P['vine']=[q for q in P['vine'] if np.hypot(q[0]-16.88,q[2]-32.66)>.8]
for x,y,z,s_,t_ in((17.15,1.10,32.30,1.05,'fern'),(16.85,1.12,32.42,.8,'fern'),(17.32,1.12,32.12,1.,'grassT'),(17.0,1.12,32.22,.9,'grassT')): P[t_].append([x,y,z,RC.random()*6.28,s_,RC.random()])   # 大石头底下那道深窝：长一丛蕨
P['reed']=[q for q in P['reed'] if not(at(CM,q[0],q[2])>.2 and at(CT,q[0],q[2])>q[1]+.35)]   # 从石台里穿出来的香蒲不要
for x,z,s_,t_ in((17.95,35.98,.85,'fern'),(18.32,36.12,.60,'bushA'),(17.72,35.52,.70,'fern'),(18.1,35.62,.9,'grassT'),(17.55,35.75,.8,'grassT'),(18.0,36.2,.7,'grassT'),(19.15,35.62,.8,'fern'),(19.05,35.35,.8,'fern')): P[t_].append([x,float(hc(x,z)[0])-.05,z,RC.random()*6.28,s_,RC.random()])   # 登岸前左手那级石台
for x,z,s_,k in((1.7,39.2,1.15,2),(.35,38.9,.95,0),(1.0,38.3,.60,4),(2.5,38.8,.55,1),(-.5,38.2,.62,3)): P[f'rock{k}'].append([x,float(hc(x,z)[0])*0+float(_mc(HV,[[(z-Z0)/C-.5],[(x-X0)/C-.5]],order=1)[0])-.22*s_,z,RC.random()*6.28,s_,RC.random()])   # 右岸那块悬挑的大石头底下垫几块
# 登岸口左下那道陡坎：几块石头和草盖住
for x,z,s_,k in((25.15,46.55,.62,1),(25.75,46.95,.50,3),(24.75,46.95,.44,0),(26.35,46.45,.34,4),(25.35,47.35,.36,2)): P[f'rock{k}'].append([x,float(hy(x,z)[0])-.20*s_,z,RC.random()*6.28,s_,RC.random()])
for _ in range(26): a=RC.random()*6.28; d_=RC.uniform(.4,1.3); x,z=25.5+np.cos(a)*d_*1.2,46.9+np.sin(a)*d_*.7; P['grassT'].append([x,float(hy(x,z)[0])-.04,z,RC.random()*6.28,RC.uniform(.6,1.),RC.random()])
P['birch']=[q for q in P['birch'] if not(np.hypot(q[0]-26,q[2]-58)<3.5)]; P['fern']=[q for q in P['fern'] if np.hypot(q[0]-25.6,q[2]-46.9)>2.2]
print('峭壁上重新落草木',n0_,'→',sum(len(v) for v in P.values()))
bad=[(k,round(q[0],1),round(q[2],1),round(q[4],2)) for k in P if k[:4]=='rock' for q in P[k] if q[4]>.5 and at(inw,q[0],q[2]) and at(sd,q[0],q[2])>.35 and at(pd,q[0],q[2])>.8 and not(abs(q[0])<6.55 and q[2]<31)]; print('可走区内大石头',bad); assert not bad
E.write()
if os.environ.get('DBG'): np.savez(OUT+'/dbg.npz',HV=HV,CT=CT,CM=CM,H=H,sd=sd)
