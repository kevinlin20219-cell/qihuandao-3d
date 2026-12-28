#!/usr/bin/env python3
"""第三章布点 + 烘焙。先跑 ch3/terrain.py、ch3/models3.py；读 $OUT/terrain.npz，写 place.bin、terrain.bin、nao/splat/tint.png、flow.bin。工具在 ../lib_bake.py"""
import numpy as np, os, sys, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from lib_bake import *
OUT=os.environ.get('OUT','/home/claude/w3')
FLY=[(-8,34),(8,35),(-3,30)]; LAMPS3=[(-4,-55),(-3,-45),(3,-43.8)]
SL=[(-10.2,32.2),(10.4,37.4),(-24.4,25.2),(24.0,25.6),(20.0,-61.8),(-4.2,-62.0)]; STAR=[]   # 支线的六盏小路灯（和 ch3_layout.ts 的 SLAMPS 一样）
KEEP=[(0,40,1.4),(3,41,1.9),(5,39,.9),*[(a,b,1.0) for a,b in FLY],(21,22,1.0),(-14,18,2.6),(8,19,1.7),(14,17,1.6),(-20,17,1.5),(17.5,18.5,.8),(18.6,18.8,.8),(-20,-14,1.),(-19,-14.8,.8),(-20,-10.6,1.4),
 (8,-44.5,2.4),(8,-52.4,1.5),(6.4,-52.4,1.),(15.6,-47,3.0),(8,-56,3.7),(9,-63,1.8),(3,-52,.8),*[(a,b,1.6) for a,b in LAMPS3],*[(a,b,1.15) for a,b in SL],(-4.5,25,1.3),(24.4,19,1.1),(-18.6,26.4,1.0)]
E=Bake(OUT,KEEP,31); T,M,H,N,C,S,X0,Z0,P,R=E.T,E.M,E.H,E.N,E.C,E.S,E.X0,E.Z0,E.P,E.R; at,hy,ok,add,scatter,segd,tuft,patches,far=E.at,E.hy,E.ok,E.add,E.scatter,E.segd,E.tuft,E.patches,E.far
sd,dw,wp,wr,ws,slope,inw,din,on,shoal,dr,isl=[T[k] for k in('sd','dw','wp','wr','ws','slope','inw','din','on','shoal','dr','isl')]
XX,ZZ=E.XX,E.ZZ; n_=lambda s_,k:np.sin(XX*s_+k)*np.cos(ZZ*s_*1.13+k*2.1)
E.ban=lambda x,z: (at(dr,x,z)<2.6) or (abs(x+20)<1.9 and -10<z<16)            # 航线、浮叶路上不撒石头
lake=np.hypot((XX-2)/60,(ZZ+42)/60)<1.05
# ---- 主角树（构图用，手摆）----
for t,x,z,s,y in [('oak',-14.6,37.5,1.35,.4),('oak',15.2,40,1.3,2),('oak',-15,30.6,1.05,1.1),('oak',28.8,24.5,1.25,.3),('oak',-29.2,24,1.3,3),('oak',0,47.6,1.2,1.7),
 ('willow',-27.8,17.8,1.15,.6),('willow',27.6,17.4,1.1,2.2),
 ('birch',12.9,30.0,1.05,0),('birch',14.6,28.9,.9,1),('birch',-12.9,33.8,.95,2),('birch',-6.6,45.6,1.0,1),('birch',7.4,45.8,1.05,3),('birch',23,29.4,1.0,2),('birch',21.2,30.3,.85,1),
 ('birch',-25.3,-17.2,.95,1.0),('birch',-24.0,-18.1,.78,2.2),('oak',24.8,-58.4,.86,.6),('birch',26.0,-54.6,.92,1),('birch',24.9,-53.4,.74,2.2),('birch',-7.6,-60.0,1.0,0),('birch',-8.6,-62.6,.80,1.4),('cherry',-15.4,-17.6,.62,1.2),('cherry',19.6,30.6,1.0,4),('cherry',-19.8,29.9,1.05,1)]: add(t,x,z,s,y,dy=-.12)
for (x,z,r) in [(-40,-33,4.2),(35,-27,4.8),(-31,-69,5.4),(43,-73,5.0),(-9,-84,3.4),(27,-88,3.8)]:      # 装饰小岛：一两棵歪树 + 灌木 + 石头
  t=['pine','birch','pine','oak','pine','birch'][int(abs(x))%6]; add(t,x+.3*r*.3,z-.2*r,.62+.05*r,dy=-.15); add('pine',x-.36*r,z+.12*r,.5+.03*r,dy=-.15)
  for k in range(4): a=R.random()*6.28; add('bushA' if k%2 else 'bushB',x+np.cos(a)*r*.5,z+np.sin(a)*r*.42,R.uniform(.7,1.1),dy=-.08)
  for k in range(5): a=k*1.26+R.random(); add(f'rock{int(R.integers(5))}',x+np.cos(a)*r*.86,z+np.sin(a)*r*.76,R.uniform(.5,1.1),dy=-.25)
# ---- 栅栏沿着外缘（正好是看不见的墙）、灯、路牌、营地 ----
for r in [(-12.4,43.6,-12.4,35),(-12.4,31.4,-12.4,28.6),(12.4,28.6,12.4,32),(12.4,36,12.4,43.6),(-11.6,44.4,-4,44.4),(4,44.4,11.6,44.4),(-25.6,28.4,-13,28.4),(13,28.4,19,28.4),(22,28.4,25.6,28.4),(-26.4,27.6,-26.4,20),(26.4,20.4,26.4,27.6)]: E.fence(*r)
add('tent',-7.9,42.4,1.,1.1); add('bench',1.2,42.6,1.,.5); add('bench',5.1,42.3,.95,-.7); add('stump',2.0,37.7,.8,1.); add('sign',2.6,27.2,1.,-.35)
for x,z,y in((-1.5,29.2,3.0),(-9.2,22.6,1.2),(10.4,23.2,.4),(23.2,17.6,2.6),(5.2,17.0,1.4),(-18.2,-11.0,1.6),(12.7,-45.2,2.9),(11.9,-51.2,.6),(16.0,-61.2,.8),(4.4,-61.6,2.4)): add('lamp',x,z,1.,y)
for x,z,y in((-14.4,34.8,1.2),(24.2,29.6,.2),(-28.4,20.6,1.4),(18.4,-65.0,.3)): add('mlog',x,z,1.,y,dy=-.05)
# ---- 成片的树：围着湖一圈，近处几层，远处换粗模型 ----
land=(sd>1.4)&(dw>2.4)&(slope<1.15)&on; view=np.minimum(segd(8,-64,8,-128),99)>9
nearw=ss(2.4,5,dw)*ss(26,10,dw); farw=ss(12,24,dw)*ss(60,34,np.maximum(0,sd)); an=[('oak',6),('cherry',5),('willow',6),('birch',3),('pine',3.4)]
scatter('oak',22,land*nearw*(slope<.8),.85,1.3,7.2,against=an,dy=-.12); scatter('birch',30,land*nearw,.75,1.15,3.2,against=an,dy=-.1)
scatter('pine',46,land*(ss(5,14,dw)*ss(40,20,dw)),.62,1.28,3.4,against=an,dy=-.15)
scatter('willow',9,land*view*(sd<6)*(sd>1.8)*ss(20,40,dw)*(slope<.6),.9,1.2,12,against=an,dy=-.12)
scatter('oakF',300,land*view*farw*(slope<1)*(.35+(n_(.05,1)>-.2)),.85,1.5,5.2,dy=-.2); scatter('pineF',520,land*view*farw*(.4+(n_(.06,3)>-.1)),.62,1.62,3.4,against=[('oakF',4)],dy=-.2)
# ---- 石头 ----
shore=1.*((sd>-1.1)&(sd<.8)&(dw>.35)&(slope<1.1))
for k in range(5):
  ag=[('fence',1.9)]+[(f'rock{j}',.9) for j in range(k)]
  scatter(f'rock{k}',34,shore*(dw<9)*(XX>-32)*(XX<32),.28,.85,1.2,dy=-.16,against=ag); scatter(f'rock{k}',30,shore*lake*(dw>9),.5,1.5,2.2,dy=-.2,against=ag)
  scatter(f'rock{k}',10,shore*~on*(dw<8),.4,1.15,1.1,dy=-.18,against=ag); scatter(f'rock{k}',12,ss(.6,.9,wr)*(dw>2)*ss(46,20,dw)*(slope<.8),.7,1.6,3,dy=-.7)
gm=(ss(.7,1.3,dw)*ss(3.6,2.0,dw)*(sd>1.4)*(slope<.7)).astype(np.float64); gp=gm.ravel().cumsum(); GC=[]; tr=0; H0=[(np.array(P[a])[:,[0,2]],d) for a,d in(('fence',1.3),('lamp',1.2),('mlog',2.2),('oak',1.6),('cherry',1.6),('birch',1.))]
while len(GC)<12 and tr<20000:                                                # 草地石头成组：1 大 2 中 4 小
  tr+=1; j,i=divmod(int(np.searchsorted(gp,R.random()*gp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C
  if any(np.hypot(x-a,z-b)<7.5 for a,b in GC) or not ok(x,z,1.) or any((np.hypot(A[:,0]-x,A[:,1]-z)<d+.6).any() for A,d in H0): continue
  GC.append((x,z)); big=R.uniform(.9,1.4); add(f'rock{int(R.integers(5))}',x,z,big,dy=-.24*big)
  for sz,m_,dd in((R.uniform(.42,.68),2,1.0),(R.uniform(.18,.3),4,1.45)):
    for _ in range(m_):
      a=R.random()*6.28; d=big*dd*R.uniform(.85,1.25); u,v_=x+np.cos(a)*d,z+np.sin(a)*d; s_=sz*R.uniform(.8,1.2)
      if ok(u,v_,.3) and at(dw,u,v_)>.35 and at(sd,u,v_)>.6: add(f'rock{int(R.integers(5))}',u,v_,s_,dy=-.2*s_)
  for _ in range(9): a=R.random()*6.28; d=big*R.uniform(.75,1.3); add('grassT',x+np.cos(a)*d,z+np.sin(a)*d,R.uniform(.7,1.1))
for k in range(5): scatter(f'rock{k}',34,((sd>-.55)&(sd<.75)&(slope<1.3)&(dw<16)&(dw>.25))*1.,.07,.26,.34,kscale=.5,dy=-.025)      # 岸边散石：一颗颗大小、朝向都不一样，不再用成组的石子; scatter('pebb',26,1.*(wp>.45)*(wp<.9)*(dw<1.5),.3,.5,1.6,kscale=.6,dy=-.03)
# ---- 营火一圈石头 ----
for k in range(9): a=k*.698; P.setdefault(f'rock{k%5}',[]).append([3+np.cos(a)*.62,-.05,41+np.sin(a)*.62,a*2,.17+.03*(k%3),.5])
tuft(-9.9,40.6,-5.9,44.2); tuft(-14.9,17.2,-13.1,18.8); tuft(7.0,18.3,9,19.7,p=.6)
for t_,r_ in(('oak',.62),('cherry',.6),('willow',.7),('birch',.3),('pine',.4),('stump',.5),('mlog',.0),('lamp',.13),('sign',.13)):
  for q in P.get(t_,[]):
    if at(dw,q[0],q[2])>14: continue
    if t_=='mlog':
      for k in range(12): u=R.uniform(-1.7,1.7); w=R.choice([-1,1])*R.uniform(.28,.42); add('grassT',q[0]+np.cos(q[3])*u+np.sin(q[3])*w,q[2]-np.sin(q[3])*u+np.cos(q[3])*w,R.uniform(.45,.75))
    else:
      for k in range(int(3+r_*9)): a=R.random()*6.28; d=r_*q[4]*R.uniform(.85,1.25); add('grassT',q[0]+np.cos(a)*d,q[2]+np.sin(a)*d,R.uniform(.5,.85))
E.ground_rocks()
# ---- 水边：芦苇、睡莲 ----
gapw=(segd(-20,16,-20,-10)>2.6)&(segd(14,16,14,6)>2.6)&(dr>3.0)&(np.hypot(XX-8,ZZ+41)>4)&(np.hypot(XX-8,ZZ+68)>6)&~((np.abs(XX)<26)&(ZZ>13)&(n_(.33,0)<.1))   # 码头、浮叶、航线、上岸口留空；湖岸正面隔一段露出水面
wet=1.*((sd>-.95)&(sd<.15))*gapw
scatter('reed',150,wet*(dw<12)*(n_(.42,1)>-.1),.8,1.3,.42,kscale=.9); scatter('reed',170,wet*(dw>12)*lake*(n_(.21,2)>.0),.9,1.5,.8)
scatter('reed',150,(shoal>.42)*(dr>2.7)*1.*(n_(1.15,3)>-.05),.8,1.65,.36,kscale=.9); scatter('reed',30,(shoal>.2)*(shoal<.6)*(dr>2.7)*1.,.5,.95,.9)                         # 芦苇滩：密密一片，孩子一眼看出要绕开
lw=((sd<-.6)&(sd>-4.5))*gapw*1.*((dw<16)|~on)+2.2*((shoal>.12)&(shoal<.5)&(dr>2.6))+.7*((dr>3.4)&(dr<6)&(sd<-1)&(n_(.3,4)>.35)); lp_=lw.ravel().cumsum(); LC=[]
while len(LC)<74:
  j,i=divmod(int(np.searchsorted(lp_,R.random()*lp_[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C
  if any(np.hypot(x-a,z-b)<2.4 for a,b in LC): continue
  LC.append((x,z))
  for k in range(int(R.integers(2,5))): a=R.random()*6.28; d=0 if k==0 else R.uniform(.7,1.25); u,v_=x+np.cos(a)*d,z+np.sin(a)*d; P.setdefault('lily',[]).append([u,-.33,v_,R.random()*6.28,R.uniform(.75,1.25),R.random()])
# ---- 灌木蕨花草 ----
gr=(sd>.3); meadow=gr*(1-wp)*(1-wr)*(1-ws*.9)
bw=ss(.4,1.3,dw)*ss(9,2.5,dw)*gr*(slope<1.2)
scatter('bushA',210,bw,.75,1.5,1.25,dy=-.08,against=[('mlog',1.4),('sign',1),('lamp',.8)]); scatter('bushB',76,bw,.6,1.1,1.6,against=[('bushA',1.0),('lamp',.8)],dy=-.08); scatter('bushA',70,land*ss(8,14,dw)*ss(26,16,dw),1.,1.8,2.5,dy=-.1)
scatter('fern3',14,gr*(slope<.75)*(1-wp)*(ss(-.2,.8,dw)*ss(6,2,dw)+.35*inw*ss(3.2,.8,din)+.5*(sd<2)*(sd>.6)*(dw>.1)),.38,.72,.75,kscale=.9,against=[('bushA',.6)])
fm=(dw<7)&gr&(wp<.1)&(ws<.3)&(sd>.6)
for t,m_,c in(('flW',330,17),('flB',420,16),('flP',330,13),('flY',160,7)): scatter(t,m_,patches(c,1.9,fm)**1.5*(meadow*(dw<9)*(wp<.10)),.55 if t=='flW' else .7,.90 if t=='flW' else 1.15,.24,kscale=.7)
gw=meadow*np.where(inw,1,ss(14,4,dw))*ss(.40,.12,wp); gsc=lambda x,z:float(.70+.5*np.clip(at(dw,x,z)/2.5,0,1)+.25*(1-min(1,max(0,at(sd,x,z))/2)))
scatter('grass',42000,gw,.90,1.52,.205,kscale=.55,sfun=gsc); scatter('weed',3000,gw,.75,1.45,.30,kscale=.6); scatter('litter',520,((wp>.30)*(dw<1.2)*(.35+.65*(wp<.80)))*1.,.8,1.25,.75,kscale=.5,dy=.004); scatter('grass',7500,meadow*inw*ss(.03,.12,wp)*ss(.52,.34,wp),.62,1.05,.16,kscale=.5,sfun=gsc); scatter('grassT',2600,gw*(ss(-.4,.6,dw-din*.35)*ss(8,3,dw)+.8*(sd<1.6)*(dw<6)),.8,1.35,.6,kscale=.9)
scatter('mush',90,gr*ss(.2,.9,dw)*ss(3,1.0,dw)*(1-wp),.9,1.7,1.2)
for x,z in((-14.0,38.6),(13.8,38.9),(-24.4,-15.6),(23.6,-58.2)):
  for k in range(8): a=k*.785; add('mush',x+np.cos(a)*.9,z+np.sin(a)*.8,R.uniform(1.1,1.9))
# ---- 本章自己的模型（models3.py）----
own=lambda t,x,z,y=0.,yaw=0.,s=1.: P.setdefault(t,[]).append([x,y,z,yaw,s,.5])
own('pierR',-20,12.5); own('pierB',14,13); own('plat',-20,-.5); own('fireW',3,41); own('pumpB',-14,18); own('table3',8,19); own('bench3',15.6,-47); own('stone3',11,-65.9,yaw=-.35)
for x,z,r_,y in((10.1,-66.2,.62,-.34),(11.9,-66.1,.70,-.36),(11.1,-66.65,.8,-.42),(11.75,-65.45,.36,-.20),(10.3,-65.5,.30,-.18)): add(f'rock{int(r_*10)%5}',x,z,r_,dy=0); P[f'rock{int(r_*10)%5}'][-1][1]=y
for x,z in LAMPS3: own('lamp3',x,z)
own('hook',-18.75,-.6); own('hook',-18.75,9.9); own('glass',8,-112,3.0); own('tower3',8,-56)
for k,(x,z) in enumerate(SL): own('slamp',x,z,yaw=k*.7)
own('flag3',-4.5,25); own('wreck3',-8.5,-22,y=-.35,yaw=-.80)
# ---- 崖壁：嵌石块、崩落的石堆、石台上的灌木。单独的随机数，不打乱前面的布点 ----
from scipy.ndimage import gaussian_filter as gf_
RB=np.random.default_rng(303); gz_,gx_=np.gradient(gf_(H,2),C); st_=np.hypot(gx_,gz_); B0=[]; BX=np.array([(a,b,c) for a in(-.95,0,.95) for b in(-.6,0,.6) for c in(-.55,0,.55)]); SX=np.array([(a,b,c) for a in(-1.6,0,1.6) for b in(-1.1,0,1.1) for c in(-.45,0,.45)])
wall=(slope>.95)&(H>-.3)&(sd>.2)&(sd<34)&(dw>14)&on
for kind,Q_,em_,L_ in(('slab',SX,.42,((60,2.5,3.9),)),):
  for n_k,s0,s1 in L_:
    w_=wall*np.clip(st_,0,2.5)*np.sqrt(1+st_**2)*ss(40,18,np.minimum(dw,40)-14+8); w_=wall*np.clip(st_,0,2.5); cp=w_.ravel().cumsum(); k=0
    if cp[-1]<=0: break
    for _ in range(26000):
      if k>=n_k: break
      j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; s_=RB.uniform(s0,s1); g=np.array([-float(at(gx_,x,z)),-float(at(gz_,x,z))]); g/=np.hypot(*g)+1e-6; y=float(hy(x,z)[0])
      if at(dw,x,z)<8+1.5*s_ or any((x-a)**2+(z-b)**2+(y-c)**2<((.70 if kind=='slab' else .56)*(s_+d))**2 for a,b,c,d in B0): continue
      yw=np.arctan2(g[0],g[1])+RB.normal(0,.16 if kind=='slab' else .26); em=em_*s_; cx,cy,cz=x-g[0]*em,y-.08*s_,z-g[1]*em; q=Q_*s_; wx=cx+q[:,0]*np.cos(yw)+q[:,2]*np.sin(yw); wz=cz-q[:,0]*np.sin(yw)+q[:,2]*np.cos(yw); ins=hy(wx,wz)>cy+q[:,1]
      if y<3.2: continue
      if not .56<ins.mean()<.92 or ins[q[:,1]<0].mean()<.90: continue
      k+=1; B0.append((x,z,y,s_)); P.setdefault(kind,[]).append([cx,cy,cz,yw,s_,RB.random()])
foot=(sd>-1.2)&(sd<3.4)&(dw>14)&on&(gf_((slope>1.0).astype(np.float32),14)>.10); cp=foot.ravel().cumsum(); k=0                      # 崖脚崩落的石堆
for _ in range(4000):
  if k>=110 or cp[-1]<=0: break
  j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; s_=RB.choice([RB.uniform(.5,.9),RB.uniform(1.,1.9)],p=[.65,.35]); y=float(hy(x,z)[0]); k+=1; P.setdefault('block' if RB.random()<.45 else f'rock{int(RB.integers(5))}',[]).append([x,y-.16*s_,z,RB.random()*6.28,s_,RB.random()])
cl=(sd>.4)&(sd<30)&(dw>9)&on&(slope>.95)&(slope<4.)&(H>1.2)&(gf_((H>1.2).astype(np.float32),4)>.6); cp=cl.ravel().cumsum(); k=0                   # 崖壁上：石缝里长出一丛丛灌木、挂下来的草，把大块平的深色打散
for _ in range(9000):
  if k>=330 or cp[-1]<=0: break
  j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; k+=1; t_='grassT' if k%3==0 else 'bushB' if k%5==0 else 'bushA'; P[t_].append([x,float(hy(x,z)[0])-(.05 if t_=='grassT' else .34),z,RB.random()*6.28,RB.uniform(1.,1.7) if t_=='grassT' else RB.uniform(.75,1.75),RB.random()])
led=(sd>.6)&(sd<30)&(dw>14)&on&(slope<.75)&(gf_((slope>1.1).astype(np.float32),8)>.22); cp=led.ravel().cumsum(); k=0                   # 石台上长灌木
for _ in range(3000):
  if k>=90 or cp[-1]<=0: break
  j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; k+=1; P['bushA' if k%3 else 'bushB'].append([x,float(hy(x,z)[0])-.1,z,RB.random()*6.28,RB.uniform(.9,1.9),RB.random()])
print('崖壁石块',len(B0))
for k in range(34): x=8+RB.uniform(4.5,34)*RB.choice([-1,1]); z=RB.uniform(-126.5,-119.5); P['pineF' if RB.random()<.7 else 'oakF'].append([x,float(hy(x,z)[0])-.2,z,RB.random()*6.28,RB.uniform(.7,1.25),RB.random()])      # 温室后面的坡上种树
for k in range(9): x=8+(k-4)*1.55+RB.uniform(-.4,.4); z=-122.5+(k%3)*1.7-1.7; P['pineF'].append([x,float(hy(x,z)[0])-.2,z,RB.random()*6.28,RB.uniform(.8,1.3),RB.random()])      # 正中间一排高松树：从圆顶后面露出一整片树梢，也挡住地图尽头
for k in range(12): x=8+RB.uniform(-6,6); z=RB.uniform(-123,-119); P['bushA'].append([x,float(hy(x,z)[0])-.15,z,RB.random()*6.28,RB.uniform(1.5,2.3),RB.random()])      # 正中间只种灌木：不会像从圆顶上长出来的
rim=(slope<.6)&(sd>3)&(sd<40)&(dw>14)&on&(gf_((slope>1.4).astype(np.float32),5)>.12)&(H>5); cp=rim.ravel().cumsum(); k=0          # 崖顶边上一圈灌木和小树：大树不再像插在蛋糕上
for _ in range(3000):
  if k>=90 or cp[-1]<=0: break
  j,i=divmod(int(np.searchsorted(cp,RB.random()*cp[-1])),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C; k+=1; t_='pineF' if k%5==0 else 'bushA'; P[t_].append([x,float(hy(x,z)[0])-.12,z,RB.random()*6.28,RB.uniform(.35,.6) if t_=='pineF' else RB.uniform(1.1,2.2),RB.random()])
for (x,z,r,t_) in [(33,-6,2.2,'pine'),(-36,-8,2.0,'pine'),(-9,-84,3.4,'oak'),(27,-88,3.8,'birch'),(-40,-33,4.2,''),(35,-27,4.8,''),(-31,-69,5.4,''),(43,-73,5.,'')]:      # 小岛：一圈大石块叠上去，把圆滑的「鲸鱼背」打碎；岛心长灌木和一棵歪树
  def put_(n,u,v,s_,dy): P.setdefault(n,[]).append([u,float(hy(u,v)[0])+dy,v,RB.random()*6.28,s_,RB.random()])
  m=int(6+r*3.0)
  for k in range(m): a=k*6.2832/m+RB.uniform(-.25,.25); q=r*RB.uniform(.58,1.0); s_=RB.uniform(.8,1.5)*(.62+r*.12); put_(f'rock{int(RB.integers(5))}',x+np.cos(a)*q,z+np.sin(a)*q*.9,s_,-.30*s_)
  for k in range(3): a=RB.random()*6.28; s_=RB.uniform(1.,1.6)*(.55+r*.10); put_(f'rock{int(RB.integers(5))}',x+np.cos(a)*r*.3,z+np.sin(a)*r*.3,s_,-.34*s_)
  for k in range(int(3+r)): a=RB.random()*6.28; q=r*RB.uniform(.1,.62); put_('bushA' if k%2 else 'bushB',x+np.cos(a)*q,z+np.sin(a)*q,RB.uniform(.6,1.15),-.10)
  if t_: put_(t_,x+.18*r,z-.1*r,.40+.06*r,-.15); put_('pine',x-.30*r,z+.05*r,.26+.05*r,-.12)
  for k in range(int(6+3*r)): a=RB.random()*6.28; q=r*RB.uniform(.3,.95); put_('grassT',x+np.cos(a)*q,z+np.sin(a)*q,RB.uniform(.7,1.1),-.03)
# ---- 温室前面的小路、台阶石和灌木 ----
for k in range(11): z=-101.6-k*.62; x=8+.35*np.sin(k*1.1); P.setdefault('flag',[]).append([x,float(hy(x,z)[0])-.075,z,RB.random()*6.28,1.15,RB.random()])
for k in range(26):
  a=RB.uniform(-.2,3.35); q=RB.uniform(5.6,8.4); x,z=8+np.cos(a)*q,-112+np.sin(a)*q
  if abs(x-8)<1.4: continue
  P['bushA' if k%2 else 'bushB'].append([x,float(hy(x,z)[0])-.08,z,RB.random()*6.28,RB.uniform(.8,1.5),RB.random()])
for t_ in('rock0','rock1','rock2','rock3','rock4','pebb','grassT','reed','block'): P[t_]=[q for q in P.get(t_,[]) if not(abs(q[0]-7)<5.4 and -76<q[2]<-62.9+.4*(t_ in('grassT','pebb')))]   # 星光路上不留半截石头和断草
for dx,dz,s_,k in((-.46,.10,.50,1),(.62,.12,.66,3),(.12,.38,.44,3),(1.05,-.22,.50,1),(-.72,-.34,.36,1),(.1,-.6,.6,3)): P[f'rock{k}'].append([11+dx,-.32-.32*s_,-65.9+dz,RB.random()*6.28,s_,RB.random()])      # 石碑脚下一圈石头：不再尖着一个角悬在水上
scatter('rock1',26,((sd>-.45)&(sd<.25)&(dw>.3)&(dw<1.5)&(np.abs(XX-8)>1.6))*1.,.26,.56,1.1,dy=-.20); scatter('rock3',26,((sd>-.45)&(sd<.25)&(dw>.3)&(dw<1.5)&(np.abs(XX-8)>1.6))*1.,.24,.5,1.1,dy=-.18)      # 可走区外沿的岸边多压几块石头：盖住直边
for x,z,s_,k in((9.9,-40.95,.34,1),(10.5,-41.1,.24,3),(11.0,-40.8,.42,3),(12.3,-41.0,.30,1),(5.6,-40.95,.36,3),(4.9,-41.1,.26,1),(12.6,-64.3,.52,1),(13.3,-64.1,.36,3),(12.0,-64.5,.30,3)): P[f'rock{k}'].append([x,-.27-.30*s_,z,RB.random()*6.28,s_,RB.random()])
for x,z in((10.2,-41.0),(11.6,-41.0),(12.0,-40.9),(5.2,-41.0),(12.9,-64.1),(12.3,-64.2),(13.7,-64.0)): P['grassT'].append([x,float(hy(x,z)[0])-.03,z,RB.random()*6.28,RB.uniform(.7,1.),RB.random()])
P['pebb']=[q for q in P['pebb'] if not(-6<q[0]<4.5 and -45<q[2]<-39.5)]
for j,x in enumerate(np.linspace(5.9,10.3,13)): z=-41.75+.22*np.sin(j*2.3); P[f'rock{(1,3,2)[j%3]}'].append([float(x+.12*np.sin(j*5.1)),-.235-.03*(j%2),float(z),RB.random()*6.28,(.20,.13,.26,.15,.22)[j%5],RB.random()])   # 灯塔岛上岸口的水边：小石头打断那条直边
for j,x in enumerate(np.linspace(5.6,10.6,9)): P['pebb'].append([float(x),float(hy(x,-42.15+.12*np.cos(j*3.))[0])+.01,float(-42.15+.12*np.cos(j*3.)),RB.random()*6.28,.8,RB.random()])
P['pebb']=[q for q in P['pebb'] if not(5.4<q[0]<10.8 and -42.6<q[2]<-41.6)]
for x,s_ in((5.7,.42),(6.5,.30),(7.7,.36),(8.9,.28),(9.6,.40),(10.5,.46)): z=-42.05+.18*np.sin(x*7); P['grassT'].append([x,float(hy(x,z)[0])-.04,z,RB.random()*6.28,s_,RB.random()])       # 上岸口水边几丛矮草，盖住那条直边
scatter('scree',420,(wp>.35)*(dw<1.2)*1.,.75,1.35,.55,kscale=.5,dy=-.012)
SQ_=np.array([(q[0],q[2],q[4]) for k in range(5) for q in P[f'rock{k}'] if q[4]>.12 and q[1]<.4])
for t_ in('scree','litter'): P[t_]=[q for q in P[t_] if float(hy(q[0],q[2])[0])>-.045 and min(float(np.min(hy(q[0]+.55*np.cos(A0),q[2]+.55*np.sin(A0)))) for A0 in(np.arange(8)*.7854,))>-.09 and not np.any((SQ_[:,0]-q[0])**2+(SQ_[:,1]-q[2])**2<(SQ_[:,2]*1.0+.45)**2)]           # 小石子和落叶：只在干地上，不粘在大石头侧面
BI_=[q for q in P['oakF'] if q[2]>12]; BI_=[BI_[k] for k in range(0,len(BI_),3)][:20]
for q in BI_: P['oakF'].remove(q); P['birch'].append([q[0],q[1],q[2],q[3],RB.uniform(1.0,1.45),q[5]])           # 再插进一些瘦高的白桦
for t_ in('rock0','rock1','rock2','rock3','rock4'): P[t_]=[q for q in P[t_] if not(float(at(st_,q[0],q[2]))>1.05 and q[1]>.8)]           # 圆石头不粘在陡壁上
for t_ in('rock0','rock1','rock2','rock3','rock4'): P[t_]=[q for q in P[t_] if not(11.9-.6*q[4]<q[0]<16.1+.6*q[4] and 9.6<q[2]<16.6+.6*q[4]) and not(-22.6-.6*q[4]<q[0]<-17.4+.6*q[4] and 9.<q[2]<16.2+.6*q[4])]           # 石头不顶穿码头
P['rock2'].append([-11.7,-.55,-84.1,1.1,1.65,.5])           # 小岛石头堆里的黑窟窿：补一块
def fast_(q):                                                                 # 大岩板：下半截要全埋在山体里，上面最多露出一小半；悬在崖前的不要
  w=SX*q[4]; wx=q[0]+w[:,0]*np.cos(q[3])+w[:,2]*np.sin(q[3]); wz=q[2]-w[:,0]*np.sin(q[3])+w[:,2]*np.cos(q[3]); ins=hy(wx,wz)>q[1]+w[:,1]; return ins[w[:,1]<0].all() and ins.mean()>.66
n0_=len(P.get('slab',[])); P['slab']=[q for q in P.get('slab',[]) if fast_(q) and np.hypot(q[0]-71.6,q[2]+27.7)>2]; print('岩板',n0_,'->',len(P['slab']))
SR_=np.array([(q[0],q[2],q[4]) for k in range(5) for q in P[f'rock{k}'] if q[4]>.2 and q[1]<.4])
for t_ in('grass','grassT','weed'): P[t_]=[q for q in P[t_] if float(hy(q[0],q[2])[0])>-.13 and not np.any((SR_[:,0]-q[0])**2+(SR_[:,1]-q[2])**2<(SR_[:,2]*.80)**2)]           # 石头上、水里不长草
for t_ in('bushA','bushB'): P[t_]=[q for q in P[t_] if float(at(st_,q[0],q[2]))<1.45 or q[1]<.6]           # 陡壁中间不挂灌木团
for q in [q for q in P['oakF'] if q[2]>12 and RB.random()<.38]: P['oakF'].remove(q); P['pineF'].append([q[0],q[1],q[2],q[3],q[4]*RB.uniform(.75,1.15),q[5]])           # 营地那一岸混进松树：远看不是一排同样的圆树冠
A_=np.arange(8)*.7854
for t_ in('oak','oakF','birch','pine','pineF','cherry'):                       # 树根悬在崖外的树：往山里挪，挪不到平处就不要
  L=[]
  for q in P.get(t_,[]):
    ok=False
    for _ in range(5):
      y=float(hy(q[0],q[2])[0]); rd=1.0*q[4]; e_=hy(q[0]+rd*np.cos(A_),q[2]+rd*np.sin(A_))
      if y-float(np.min(e_))<.95*q[4]: ok=True; break
      gx0,gz0=float(at(gx_,q[0],q[2])),float(at(gz_,q[0],q[2])); g0=np.hypot(gx0,gz0)+1e-6; q=[q[0]+gx0/g0*1.1,q[1],q[2]+gz0/g0*1.1,*q[3:]]; q[1]=float(hy(q[0],q[2])[0])-.18
    if ok: L.append(q)
  print(t_,len(P.get(t_,[])),'->',len(L)); P[t_]=L
P['litter']=[q for q in P['litter'] if float(hy(q[0],q[2])[0])>-.045]           # 落叶和石子只在干地上，不漂在水里
for t_ in('grass','grassT','reed','weed','daisy'): P[t_]=[q for q in P.get(t_,[]) if not(11.9<q[0]<16.1 and 9.4<q[2]<16.9) and not(-23.4<q[0]<-16.6 and 8.6<q[2]<16.4)]           # 码头木板底下不长草
# ---- 2026-12-26 精修：岸边石头成堆、落地；单独的随机数，前面的布点不变 ----
RS=np.random.default_rng(1226); n_a=sum(len(P[f'rock{k}']) for k in range(5)); SM=[]; GP=[]
for t_ in('rock0','rock1','rock2','rock3','rock4'):                          # 一排差不多大的「鸡蛋」拆成一堆一堆：堆里有大有小，堆和堆之间空出来长草
  L=[]
  for q in P[t_]:
    s_=q[4]; sd_=float(at(sd,q[0],q[2]))
    if .20<s_<.95 and q[1]<.5 and -.75<sd_<.7 and float(at(dw,q[0],q[2]))<2.4 and not(np.hypot(q[0]-11,q[2]+65.9)<2.4):
      v_=np.sin(q[0]*.92+1.7*np.sin(q[2]*.61)+.4)*np.cos(q[2]*.87+1.3*np.sin(q[0]*.47))
      if v_<.02 and RS.random()<.80: GP.append((q[0],q[2],sd_)); continue
      if v_>.30: q=[*q[:4],s_*RS.uniform(1.05,1.55),q[5]]; SM.append((q[0],q[2],q[4]))
      else: q=[*q[:4],s_*RS.uniform(.55,1.0),q[5]]
    L.append(q)
  P[t_]=L
for x,z,s_ in SM:                                                            # 大石头脚下几颗小的，塞住缝
  for k in range(int(RS.integers(1,4))): a=RS.random()*6.28; d=s_*RS.uniform(.75,1.25); u,v_=x+np.cos(a)*d,z+np.sin(a)*d; w_=RS.uniform(.09,.22); P[f'rock{int(RS.integers(5))}'].append([u,float(hy(u,v_)[0])-.03*w_,v_,RS.random()*6.28,w_,RS.random()])
for x,z,sd_ in GP:                                                           # 空出来的地方：矮草、散石子
  if sd_>.12 and RS.random()<.75: u,v_=x+RS.uniform(-.3,.3),z+RS.uniform(-.2,.2); P['grassT'].append([u,float(hy(u,v_)[0])-.04,v_,RS.random()*6.28,RS.uniform(.42,.80),RS.random()])
  for k in range(int(RS.integers(1,4))): u,v_=x+RS.uniform(-.5,.5),z+RS.uniform(-.35,.35); w_=RS.uniform(.05,.14); P[f'rock{int(RS.integers(5))}'].append([u,float(hy(u,v_)[0])-.02*w_,v_,RS.random()*6.28,w_,RS.random()])
P['block']=[q for q in P['block'] if not any(np.hypot(q[0]-a,q[2]-b)<2.2 for a,b in((58.3,-24.7),(-50.,-84.),(-51.5,-84.3)))]           # 崖脚这几块正好把一整面平的背光面对着湖，去掉
RA=np.arange(8)*.7854
for t_,rr0,k0,k1 in [(f'rock{k}',.78,.05,.50) for k in range(5)]+[('bushA',.55,-.02,.45),('bushB',.55,-.02,.45),('stump',.4,-.02,.2)]:      # 落地：四周取八个点，按最低的那边往下沉，底边不再露缝
  for q in P.get(t_,[]):
    if q[4]<.16 or np.hypot(q[0]-11,q[2]+65.9)<2.6: continue                     # 石碑脚下那圈要露出水面，不动
    lo=max(-.44,float(np.min(hy(q[0]+rr0*q[4]*np.cos(RA),q[2]+rr0*q[4]*np.sin(RA))))); q[1]=max(min(q[1],lo+k0*q[4]),q[1]-k1*q[4]-(.22 if t_[:4]=='rock' else 0.))          # 水里的只要坐到水面以下就够
for t_ in('grass','grassT','weed'):                                          # 新挪大的石头上不长草
  S2=np.array(SM); P[t_]=[q for q in P[t_] if not np.any((S2[:,0]-q[0])**2+(S2[:,1]-q[2])**2<(S2[:,2]*.72)**2)]
print('岸石',n_a,'->',sum(len(P[f'rock{k}']) for k in range(5)),'堆',len(SM),'空出',len(GP))
P['lampN']=P.pop('lamp')                                                     # 换成灯体小一号的路灯
print({k:len(v) for k,v in P.items()})
# ---- 湖水几乎不流：一圈慢慢转的细流 ----
n=512; c5=S/n; ds=lambda A:cv2.resize(A.astype(np.float32),(n,n),interpolation=cv2.INTER_AREA); gx,gz=np.meshgrid(X0+(np.arange(n)+.5)*c5,Z0+(np.arange(n)+.5)*c5); a=np.arctan2(gz+42,gx-2); fx,fz=-np.sin(a)*.10,np.cos(a)*.10
dep=ds(np.clip(-.35-H,0,3)); open(OUT+'/flow.bin','wb').write(np.stack([fx*127+128,fz*127+128,np.sqrt(dep/3)*255,dep*0],-1).clip(0,255).astype(np.uint8).tobytes())
ao=E.shade([('oak',4.9,.40),('willow',4.0,.40),('birch',2.3,.30),('pine',1.6,.42),('oakF',3.4,.5),('pineF',2.,.55),('bushA',.75,.55),('bushB',.7,.5),*[(f'rock{k}',.85,.55) for k in range(5)],('cherry',4.6,.38),('fence',.55,.22),('lampN',.28,.5),('block',.9,.5),('sign',.28,.5),('stump',.62,.55),('mlog',1.0,.5),('bench',.6,.5),('tent',1.7,.5)],
  [(-14,18,.95,.55),(8,19,1.3,.5),(8,-56,3.4,.55),(15.6,-47,1.8,.4),(9,-66,.5,.5),*[(x,z,.6,.5) for x,z in LAMPS3],*[(x,z,.42,.45) for x,z in SL],(-4.5,25,.3,.4)])
for k in [k for k,v in P.items() if not len(v)]: print('空的',k); P.pop(k)
E.maps(ao,ws,wr,wp); E.mesh(bed=(sd<-1.4)&(H<-1.0),max_error=.032); E.write()
