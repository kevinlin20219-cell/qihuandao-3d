#!/usr/bin/env python3
"""第一章布点 + 烘焙。先跑 ../tiles.py ../veg.py（只需一次）、terrain.py、veg1.py。"""
import numpy as np, os, sys, json, struct
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'v1')); from lib_bake import *
OUT=os.environ.get('OUT','/home/claude/w_ch1')
# 玩法点四周留空：踏石、石门、材料、藤门脚印
KEEP=[(-1.7,18.2,.95),(1.7,18.2,.95),(0,15.2,2.6),(-24.2,-7.2,1.1),(1.2,-16.2,.9),(0,-13.5,1.7),(0,-15.2,2.2),(-5,-46,1.6),(5,-46,1.6),(2.6,-48.6,1.2),(-6.5,-40,1.2),(0,-30,2.4),(-4.2,-81.5,1.95),(4.2,-81.5,1.95),(0,-86,3),(-1.5,-82.9,1),(-3.3,-90.1,1)]
BIG=[(-3.73,10.6,1.),(3.9,10.81,1.),(-5.6,17.,1.02),(5.4,17.4,1.02),(-4.52,22.62,1.02),(4.72,23.2,1.02),(-4.42,5.52,.74),(4.52,5.78,.74),(-4.14,-1.79,.74),(4.33,-1.51,.74),
 (-5.2,-39.,.90),(9.0,-85.1,.86),(-9.3,-91.4,.86)]   # 和碰撞圆柱同一个位置
SMALL=[(-6.95,-2.5,'oak',.72),(-15.6,-13.5,'oak',.72),(-23.3,-2.5,'oak',.78),(6.85,-13.5,'oak',.72),(15.62,-2.5,'oak',.72),(23.45,-13.5,'oak',.8),(-10.2,-2.1,'birch',1.25),(-21.54,-1.94,'birch',1.3),(-9.68,-15.4,'birch',1.3),(-19.06,-15.4,'birch',1.25),(9.43,-15.4,'birch',1.2),(18.86,-15.4,'birch',1.2),(10.63,-1.9,'birch',1.2),(21.35,-2.19,'birch',1.25),(-8.79,-13.5,'birch',.9),(8.92,-13.5,'birch',.9),(7.2,-2.5,'birch',.9),(-16.48,-13.5,'birch',.85),(16.48,-13.5,'birch',.85),(-24.06,-13.5,'birch',.85),(24.16,-13.5,'birch',.85),
 (-6.5,-22.6,'birch',1.35),(-6.5,-28.,'birch',1.3),(6.5,-22.5,'birch',1.35),(6.5,-28.,'birch',1.3),(-8.,-33.7,'oak',1.1),(7.,-33.,'birch',1.25),(-4.5,-24.5,'birch',1.4),(4.,-21.,'birch',1.45),
 (-11.46,-40.,'oak',1.25),(-11.5,-43.3,'oak',1.2),(-12.07,-47.4,'oak',1.25),(10.96,-39.5,'oak',1.25),(11.9,-42.6,'oak',1.2),(11.3,-46.75,'oak',1.25),(7.,-44.,'birch',.85),(5.5,-87.5,'birch',.85),(9.2,-97.,'birch',1.4)]
E=Bake(OUT,KEEP+[(x,z,1.5*s) for x,z,s in BIG],7); T,M,H,N,C,S,X0,Z0,P,R=E.T,E.M,E.H,E.N,E.C,E.S,E.X0,E.Z0,E.P,E.R; at,hy,ok,add,scatter=E.at,E.hy,E.ok,E.add,E.scatter
dw,din,wp,wr,ws,slope,inw,glade,gorge,pdm,cq,west,sd,u_,river=[T[k] for k in('dw','din','wp','wr','ws','slope','inw','glade','gorge','pdm','cq','west','sd','u','river')]; XX,ZZ=E.XX,E.ZZ
E.noise1=cv2.resize(gf(R.normal(0,1,(420,420)),2.2),(N,N),interpolation=cv2.INTER_CUBIC); E.noise1/=E.noise1.std()*1.6
rk=np.load(OUT+'/rocks.npz'); path=np.maximum(ss(.34,-.04,pdm),ss(1.95,1.65,np.abs(E.XX))*((E.ZZ>9.5)&(E.ZZ<34))*.96); seg=(ZZ>-16)*1.
def put(t,x,y,z,sz,yaw=None): P.setdefault(t,[]).append([x,y,z,R.random()*6.283 if yaw is None else yaw,sz,R.random()])
# ---- 古树、小树 ----
_raw=open(OUT+'/own_models.bin','rb').read(); _jl=struct.unpack('<I',_raw[:4])[0]; _hd=json.loads(_raw[4:4+_jl]); _v={k:np.frombuffer(_raw,'<f4',_hd[k][1]*3,4+_jl+_hd[k][0]).reshape(-1,3) for k in('elder','elder_b')}
def open_yaw(x,z,s,rd):
  """挑一个不挡藤拱的朝向：从空地里往藤门看，树冠落进「藤拱」那个方向的顶点最少"""
  V=_v['elder_b' if int(np.float32(np.floor(rd*255.99)/255)*997)%2 else 'elder']*s; best=(1e9,0.)
  for yw in np.arange(0,6.28,.2):
    c,s1=np.cos(yw),np.sin(yw); X=x+V[:,0]*c+V[:,2]*s1; Zz=z-V[:,0]*s1+V[:,2]*c; n=0
    for cz in(9.,6.,3.,.5): dz=cz-Zz; m=dz>1.5; n+=int((m&(np.abs(X)<dz*5.4/(cz+15.3))&(V[:,1]-2.4<dz*4.6/(cz+15.3))&(V[:,1]-2.4>dz*-.05)).sum())
    if n<best[0]: best=(n,yw)
  return best[1]
for x,z,s in BIG:
  put('elder',x,float(hy(x,z)[0])-.02,z,s)
  if -3<z<13 and abs(x)<5: q=P['elder'][-1]; q[3]=open_yaw(x,z,s,q[5])
for x,z,t,s in SMALL: add('young' if t=='birch' else 'broad',x,z,s,dy=-.1)
# ---- 石头：大小、顶高跟碰撞一致（中心 x,z、宽、深、顶）----
def rock_as(k,x,z,w,top,yaw=None,sink=0.):
  p=rk[f'{k}_p']; s=w/2/np.hypot(p[:,0],p[:,2]).max()*1.10; put(f'rock{k}',x,min(top-p[:,1].max()*s,float(hy(x,z)[0])-.02)-sink,z,s,yaw)
for i,(x,z,w,top) in enumerate([(12.96,-18.32,3.,1.03),(-12.95,-18.33,2.9,1.),(-16.6,-17.5,2.1,.82),(16.6,-17.3,2.4,1.),(19.2,-17.0,2.8,1.15),(-19.1,-17.,2.6,1.1),(-17.76,-13.18,3.2,1.5),(17.94,-13.1,2.6,1.09),(18.14,-3.57,2.9,1.03),(-18.3,-3.68,2.4,.76),(-18.11,1.72,2.6,1.14),(18.02,2.28,2.7,1.05),(17.79,7.49,3.1,1.3),(-17.8,8.08,2.6,.96),(-17.94,13.23,2.6,1.15),(18.37,13.16,2.2,.76),(17.,17.3,2.6,.9),(19.4,16.6,2.8,1.06),(-19.3,16.8,2.8,1.1),(-16.9,17.6,2.8,1.2),(12.8,17.97,3.2,1.26),(-12.6,18.44,2.5,.8),(-5.3,18.6,2.6,.95),(-28.1,-9.7,2.0,1.0),(-28.2,-6.6,2.2,.85),(-28.0,-8.1,1.0,.42)]): rock_as(i*2%5 if i!=6 else 0,x,z,w,top,sink=.07*w)
for x,z,w,t in((-7.6,-11.9,1.3,.7),(-6.3,-11.4,1.5,.85),(-4.9,-11.5,1.2,.6),(-3.7,-11.9,1.0,.5),(3.9,-12.3,1.1,.55),(5.1,-12.0,1.5,.75),(6.5,-12.4,1.2,.65)): rock_as(int(R.integers(5)),x,z,w,t)
# ---- 石板、踏脚石 ----
for x,y,z,yw,a,b in M['pave']: put(f'paver{int(np.argmin(np.abs(np.array([.52,.66,.82])-b/a)))}',x,y+.008,z,a*1.03,yw)
for z in(28.95,29.8,30.7,31.6,34.2,35.3,36.6):  # 起点往后石板越来越稀，拐进林子里
  for u in(-1,0,1):
    if R.random()<(.80 if z<32 else .45): put(f'paver{int(R.integers(3))}',u*.98+R.normal(0,.13)+(max(0,z-32)*.42),float(hy(u*.98,z)[0])+(.045 if z<32 else .02),z+R.normal(0,.13),(.62,.88,1.12)[int(R.integers(3))]*R.uniform(.94,1.06),R.normal(0,.5))
for x,y,z,yw,a,b in M['trail']:
  if abs(x)>14 and -5.6<z<-3: continue   # 这几处是旧树根，已经用灌木盖住
  if y-float(hy(x,z)[0])>.105: rock_as(int(R.choice([1,3])),x,z,a*1.10,y,yw)     # 高一点的用半埋的石头，不用石饼
  else: put('tstone',x,y-.018,z,(a+b)/2*1.22,yw)
# ---- 倒木、树桩、蘑菇圈 ----
put('mlog',.15,float(hy(.15,32.75)[0])-.04,32.75,1.12,.10)   # 起点背后的路口横着一根倒木，正好在看不见的墙上
for x,z,y in((-23.6,7.4,1.3),(23.4,10.8,1.8),(13.,27.2,.9),(-12.8,28.8,-.6),(26.8,-12.6,.3),(-15.5,24.5,.8),(-23.4,-12.6,.2)): add('mlog',x,z,R.uniform(.95,1.2),y,dy=-.05)
for x,z in((12.6,20.8),(-24.5,3.5),(24.,5.),(-12.4,-17.)): add('stump',x,z,1.1)   # 倒木、树桩没有碰撞，只放在走不到的地方
for x,z in((-4.9,-4.6),(4.9,-4.6)):   # 路口这两处离镜头太近，灌木会露底：换成矮石头，边上几片玉簪
  rock_as(1 if x<0 else 3,x,z,1.15,.40)
  for k in range(5): a=k*1.26+x; put('hosta',x+np.cos(a)*.72,float(hy(x+np.cos(a)*.72,z+np.sin(a)*.72)[0]),z+np.sin(a)*.72,R.uniform(.75,1.05))
for x,z,s in((-6.88,-4.37,.95),(-12.6,-4.6,.8),(15.4,-4.35,.9),(-19.9,-4.6,.85),(20.2,-4.7,.85),(12.7,-4.6,.75),(8.9,-11.6,.8),(3.2,-11.5,.6),(7.2,-11.8,.7),(-8.3,-11.2,.9),(-9.43,19.2,.8),(8.75,19.3,.8),(-3.7,18.5,.7),(-16.4,-11.8,1.),(16.8,-11.8,1.),(-19.4,8.,.9),(-16.9,14.6,.8),(19.6,13.3,.9)):
  add('bushA' if R.random()<.7 else 'bushB',x,z,s*1.15,dy=-.06)   # 旧模型留下的小碰撞（小树根）：上面长一丛灌木，玩家不会撞到看不见的东西
for cx,cz,rr in((11.6,2.4,1.25),(-8.2,24.6,.95)):
  for k in range(11): a=k*.571; add('mush',cx+np.cos(a)*rr,cz+np.sin(a)*rr*.85,R.uniform(1.2,2.0))
# ---- 森林 ----
rimd=u_<-1.6  # 离崖边 1.6 米以外才种大树
put('elder',-1.6,float(hy(-1.6,-103.5)[0])-.05,-103.5,1.5,.7)   # 鹿林尽头的母树
for x,z,s_ in((-14.2,-77.5,1.0),(14.4,-83.6,1.05),(-14.4,-96.5,1.12),(13.6,-95.,1.0),(-15.6,-34.,.95),(15.8,-31.5,1.0)): put('elder',x,float(hy(x,z)[0])-.05,z,s_)
for x,z,s_ in((-11.6,-100.,1.05),(21.5,-123.,1.25)): add('cherry',x,z,s_,dy=-.12)   # 第二棵开在路的尽头，迎着光，是鹿林这一段的目标
for k,x,z,s_ in((2,11.4,-115.4,1.7),(4,17.6,-113.6,1.9),(0,8.4,-111.6,1.1)): put(f'rock{k}',x,float(hy(x,z)[0])-.2,z,s_)   # 路尽头两块立石，像一道天然的门
land=(dw>1.6)&(slope<1.05)&(gorge<.02)&rimd&(pdm>1.9)&(cq>1.1)&~((XX<-28)&(np.abs(ZZ+8)<6+.24*np.abs(XX+28))); an=[('cherry',5.5),('elder',5.),('oak',5.),('broad',5.),('birch',2.8),('young',2.6),('pine',3.2)]
nr=ss(1.6,3.,dw)*ss(30,14,dw); fa=ss(20,30,dw)
scatter('elder',22,land*ss(5,8,dw)*ss(26,16,dw)*(ZZ<60),.72,1.0,10,against=[('elder',9.5)])
scatter('oak',150,land*nr,.85,1.4,4.6,against=an,dy=-.12); scatter('birch',52,land*nr*ss(20,9,dw),.8,1.25,2.6,against=[('elder',7.8),('oak',5.8),('broad',5.8),('birch',2.6),('young',4.),('pine',3.6)],dy=-.1); scatter('young',80,land*nr*ss(18,8,dw),.8,1.2,2.6,against=an,dy=-.1); scatter('pine',130,land*ss(5,14,dw)*ss(42,24,dw),.9,1.45,3.4,against=an,dy=-.15)
scatter('oakF',330,land*fa,.95,1.7,5.,against=[('oak',4),('pine',3.5)],dy=-.2); scatter('pineF',520,land*fa,.95,1.8,3.7,against=[('oakF',3.4),('oak',4),('pine',3)],dy=-.2)
# ---- 边界上的灌木丛：正好挡在看不见的墙上 ----
free=(1-path)*(gorge<.02)*(u_<-.6)*~((np.abs(XX)<3.2)&(ZZ<-49.)&(ZZ>-73.))*(slope<1.2)*(cq>1.05)*(pdm>.9)
ln=[(-10.3,32.4,-2.1,32.4),(2.4,32.4,10.3,32.4),(-10.4,15.6,-10.4,32.2),(10.4,15.6,10.4,32.2),(5.9,15.1,10.6,15.1),(-10.6,15.1,-5.9,15.1),(10.6,15.4,21.2,15.4),(-21.2,15.4,-10.6,15.4),(-21.4,-5.4,-21.4,15.2),(21.4,-5.4,21.4,15.2),(-21.4,-15.2,-21.4,-10.6),(21.4,-15.2,21.4,-10.6),(-21,-15.4,-9.2,-15.4),(7.2,-15.4,21,-15.4),(-27,-10.8,-21.4,-10.8),(-27,-5.2,-21.4,-5.2),(21.4,-10.8,25.4,-10.8),(21.4,-5.2,25.4,-5.2),(-8.3,-37.6,-8.3,-15.6),(8.3,-37.6,8.3,-15.6),(-13.3,-49.6,-13.3,-38.2),(13.3,-49.6,13.3,-38.2),(-13,-37.7,-8.4,-37.7),(8.4,-37.7,13,-37.7),(-10.4,-91.6,-10.4,-72.6),(10.4,-91.6,10.4,-72.6),(-10,-92.4,-2.4,-92.4),(2.9,-92.4,10,-92.4)]
for a,b,c,d in ln:
  L=np.hypot(c-a,d-b); n=int(L/.95)
  for i in range(n):
    t=(i+R.uniform(.2,.8))/n; x=a+(c-a)*t+R.normal(0,.16); z=b+(d-b)*t+R.normal(0,.16); u=R.random()
    if any(np.hypot(x-q[0],z-q[1])<1.35*q[2] for q in BIG): continue
    if u<.68: add('bushA',x,z,R.uniform(.95,1.65),dy=-.08)
    elif u<.86: add('bushB',x,z,R.uniform(.9,1.35),dy=-.08)
    else: add('fern',x,z,R.uniform(1.1,1.5))
put('bramble',25.15,.0,-7.95,1.0,1.5708); put('bramble',26.4,.0,-8.1,1.22,-1.5708); put('bramble',26.0,.0,-5.3,.8,.6); put('bramble',26.0,.0,-10.8,.8,2.4)   # 东边死路：荆棘墙（台词「全是刺」）
scatter('bushA',420,free*ss(.6,1.6,dw)*ss(16,5,dw),.8,1.7,1.35,dy=-.08,against=[('bushA',1.),('mlog',1.4),('stump',.9)]); scatter('bushB',120,free*ss(.5,1.4,dw)*ss(9,3,dw),.7,1.3,1.8,against=[('bushA',.9)],dy=-.08)
# 路两边：蕨、小灌木成团（离路 1.6 米以外，不挡镜头）
side=inw*ss(.9,1.7,pdm)*(1-glade*.7)
fp=E.patches(64,1.05,(side>.4)&(pdm<4.5)); scatter('fern',330,side*fp**1.3,.50,1.40,.42,kscale=.8,against=[('bushA',.7)])  # 路边蕨成簇，大小混着长; scatter('fern',620,(~inw)*free*ss(30,3,dw),.85,1.45,.8,against=[('bushA',.6)])
scatter('bushA',48,side*ss(1.8,3.,pdm),.5,.9,1.6,dy=-.06,against=[('fern',.6)]); scatter('bushB',36,side*ss(1.6,2.6,pdm)+.5*glade*inw*ss(2.2,.6,din)*(pdm>1.7),.55,.9,1.8,dy=-.06,against=[('bushA',.9),('fern',.6)])
# ---- 花 ----
gr=(pdm>.35)*(1-wp*.85)*(1-path)*(1-wr)*(slope<.8)*(dw<6)*(u_<-.5)
fm=(gr>.5)&(glade>.3); fs=(gr>.35)&(glade<.4)&(pdm>.5)
for t,n,c in(('flW',230,14),('flY',340,16),('flP',340,15),('flB',330,14)): scatter(t,n,E.patches(c,2.1,fm)**1.2*gr,.8,1.25,.32,kscale=.7)
for t,n,c in(('flW',260,20),('flP',190,15),('flB',200,15)): scatter(t,n,E.patches(c,1.0,fs)**1.4*gr,.85,1.25,.22,kscale=.7)
for sx in(-4.2,4.2):   # 苔花：两处引鹿的花丛（代替原来的小圆球）
  for k in range(9): a=k*.698+.3; r_=.16+.34*((k*7)%9)/9; add('flW' if k%3 else 'flY',sx+np.cos(a)*r_,-81.5+np.sin(a)*r_,R.uniform(1.0,1.35))
# ---- 草 ----
gsc=lambda x,z:float(.74+.42*at(glade,x,z)+.28*np.clip(at(dw,x,z)/3,0,1))
green=1-ss(.40,.66,T['litter'])  # 地上是绿的才长草，裸土上不撒
gw=(1-path)*(1-wr)*(slope<1.3)*np.where(inw,1.,ss(15,2,dw)*.75)*green*(.62+.38*glade)*(ZZ<46)*(cq>1.0)*(u_<-.15)
scatter('grass',56000,gw,.75,1.3,.165,kscale=.6,sfun=gsc)
nE=gf(E.noise1,2.2); nE/=nE.std(); scatter('grass',7600,(np.abs(pdm-.10-.10*nE)<.30)*ss(-.35,.55,nE)*(green>.4)*(u_<-.3)*(ZZ>-93)*(1-wr)*((inw)|(dw<1.5))*(~((np.abs(XX)<1.7)&(ZZ>9.5)&(ZZ<33))),.62,1.15,.17,kscale=.6)   # 路边短草，把草地和土路的边打碎
scatter('grassT',3300,gw*(pdm>.45)*(.35*(1-glade)+1.1*ss(.2,-.1,np.abs(glade-.45)-.25)+.7*ss(.1,1.,dw)),.7,1.25,.5,kscale=.95)
scatter('mush',140,(pdm>.75)*(1-glade*.8)*(dw<5)*(u_<-.5)*(slope<.6),.8,1.4,1.4)
# ---- 悬崖对岸：崖顶一圈灌木、垂藤，坡上几丛小树 ----
rim=(cq>1.03)*(XX<-40)*(slope<1.1); scatter('bushA',46,rim*(cq<1.20),1.1,2.2,1.5,dy=-.15); scatter('bushB',14,rim*(cq<1.3),1.1,1.7,2.,dy=-.15); scatter('young',9,rim*(cq>1.12)*(cq<1.7),.8,1.15,4.,dy=-.1); scatter('bushA',60,rim*(cq>1.2)*(cq<2.3),1.0,2.0,2.4,dy=-.15); scatter('grassT',160,rim*(cq<1.35),1.1,1.7,.8)
for z in np.arange(-20.5,5.,1.35):
  l_=np.where((cq[int((z-Z0)/C)]<1.)&(XX[0]<-40))[0]
  if len(l_): x=XX[0][l_[0]]; put('ivy',x+.25,float(hy(x-.8,z)[0])+.05,z+R.normal(0,.3),R.uniform(1.6,2.6),1.5708+R.normal(0,.2))
# ---- 脚边长草 ----
for t_,r_ in(('elder',1.30),('oak',.62),('broad',.62),('birch',.3),('young',.3),('pine',.4),('stump',.62),('mlog',0.)):
  for q in P.get(t_,[]):
    if at(dw,q[0],q[2])>12 or q[1]>2: continue
    if t_=='mlog':
      for k in range(12): u=R.uniform(-1.7,1.7); w=R.choice([-1,1])*R.uniform(.28,.42); add('grassT',q[0]+np.cos(q[3])*u+np.sin(q[3])*w,q[2]-np.sin(q[3])*u+np.cos(q[3])*w,R.uniform(.45,.75))
    else:
      for k in range(int(4+r_*12)): 
        a=R.random()*6.28; d=r_*q[4]*R.uniform(.9,1.3); x,z=q[0]+np.cos(a)*d,q[2]+np.sin(a)*d
        if at(pdm,x,z)>.15: add('grassT' if R.random()<.75 or t_!='elder' else 'fern',x,z,R.uniform(.5,.9))
for t_ in('bushA','bushB'):   # 灌木往下沉一点，底边围一圈草，不再像扣在地上
  for q in P[t_]:
    q[1]-=.17*q[4]
    if at(dw,q[0],q[2])>4.5 or at(u_,q[0],q[2])>-.3: continue
    for k in range(int(4+3*q[4])):
      a=R.random()*6.28; d=q[4]*R.uniform(.72,.98); x,z=q[0]+np.cos(a)*d,q[2]+np.sin(a)*d
      if at(pdm,x,z)>.12: add('grassT',x,z,R.uniform(.45,.8))
for k in range(5):
  for q in list(P.get(f'rock{k}',[])):
    if q[4]<.6 or at(dw,q[0],q[2])>3: continue
    for _ in range(int(7*q[4])):
      a=R.random()*6.28; d=q[4]*R.uniform(.8,1.12); x,z=q[0]+np.cos(a)*d,q[2]+np.sin(a)*d
      if at(pdm,x,z)>.1: add('grassT' if R.random()<.8 else 'fern',x,z,R.uniform(.6,1.05))
# ---- 峡谷：河滩石头、崖壁台子上的草木、两岸垂藤 ----
gg=(u_>0)&(np.abs(XX)<100)
for k in range(5):
  scatter(f'rock{k}',30,gg*(np.abs(sd+.2)<1.5),.55,1.7,1.5,dy=-.2,against=[(f'rock{j}',1.) for j in range(k)]); scatter(f'rock{k}',9,gg*(sd<-1.6)*(sd>-6)*(np.abs(XX)<55),.9,1.9,5.,dy=-.1)
  scatter(f'rock{k}',14,gg*(slope<.8)*(H>-9.5)*(H<-1.),.5,1.2,2.2,dy=-.2)
led=gg*(slope<.95)*(H>-10.2)*(H<.2); scatter('bushA',150,led*1.,.8,1.7,1.3,dy=-.12); scatter('bushB',30,led*1.,.8,1.3,2.,dy=-.12); scatter('fern',130,led*1.,.9,1.6,.8); scatter('grassT',420,led+.25*gg*(sd>.4)*(sd<3),.8,1.5,.5); scatter('young',16,led*(np.abs(XX)>9),.55,.8,5.,dy=-.1)
for sg,yw0 in((1,3.1416),(-1,0.)):   # 南岸朝北、北岸朝南
  for x in np.arange(-66,66,1.15):
    if R.random()<.22 or (sg<0 and abs(x+21)<2.6) or abs(x)<1.7: continue
    i=int((x-X0)/C); col=u_[:,i]; zz=np.where(col>.30)[0]
    if not len(zz): continue
    j=zz[-1] if sg>0 else zz[0]; z=Z0+(j+.5)*C; y=float(H[min(max(j+sg*9,0),N-1),i]); put('ivy',x+R.normal(0,.2),y-.05,z+sg*.02,R.uniform(1.1,2.9)*(.7 if abs(x)<8 else 1.),yw0+R.normal(0,.22))
    if R.random()<.45 and abs(x)>3.2: j2=min(max(j+sg*int(R.uniform(6,16)),0),N-1); add('bushA',x,Z0+(j2+.5)*C,R.uniform(.8,1.5),dy=-.12) if at(dw,x,Z0+(j2+.5)*C)>.5 else None
for x in(-23.6,-18.5): put('rock4',x,.15,-72.3,1.45); put('rock2',x+.3,-.4,-74.6,1.5)   # 瀑布口两边的石头
for x,z in((-22.9,-76.2),(-21.,-77.6),(-19.2,-76.4)): add('bushA',x,z,1.6,dy=-.1)
E.ground_rocks(wet=-99)   # 峡谷里的石头都在 y<0，不按「淹在水里」删
# 藤门两边的两块大石头（放在 ground_rocks 之后：它们本来就埋一截，不用再下沉）；西边那块上长着一棵树（老地标）
for k,x,z,w,top,yw in((2,-5.6,-22.5,3.5,2.55,.4),(4,6.3,-27.2,3.8,3.25,1.),(0,6.75,-35.7,3.6,3.2,2.),(2,-6.0,-32.7,3.8,3.6,1.2),(3,-5.6,-17.6,2.6,1.75,.5),  # 巨石坡
 (1,-10.2,-39.6,5.4,4.45,1.45),(3,-10.25,-44.1,5.6,4.6,1.8),(1,-10.2,-48.7,5.4,4.55,1.7),(3,10.2,-39.6,5.4,4.35,1.3),(1,10.15,-44.1,5.6,4.3,1.6),(3,10.2,-48.6,5.6,4.8,1.9),  # 桥头两边的石墙
 (4,-9.2,-80.3,5.4,5.5,.6),(0,-8.9,-85.4,5.5,4.8,2.4),(2,-8.4,-89.9,4.8,4.55,1.),(0,9.4,-78.9,4.6,4.5,.4),(4,9.1,-88.9,4.7,4.6,2.),(1,-6.0,-85.3,1.9,2.4,.3),(3,-6.2,-89.3,2.,2.45,1.5)):  # 鹿林
  p_=rk[f'{k}_p']; s_=w/2/np.hypot(p_[:,0],p_[:,2]).max()*1.05; put(f'rock{k}',x,min(top-p_[:,1].max()*s_,float(hy(x,z)[0])-.03),z,s_,yw)
for z0,sg in((-50.95,1),(-71.25,-1)):   # 断崖边：石头三三两两埋进崖体里，中间用垂下来的草和灌木接上，不排成一串
  x=-13.6
  while x<13.6:
    x+=R.uniform(.5,1.1) if R.random()<.55 else R.uniform(1.6,3.2)
    if abs(x)<2.2: continue
    k=int(R.integers(5)); w=R.uniform(1.3,2.9); p_=rk[f'{k}_p']; s_=w/2/np.hypot(p_[:,0],p_[:,2]).max(); put(f'rock{k}',x,1.5+R.uniform(.10,.50)*(1 if abs(x)<6 else 1.4)-p_[:,1].max()*s_,z0+sg*R.uniform(.30,.85)*w*.5,s_)
  for x in np.arange(-13.5,13.6,.62):
    if abs(x)<1.9: continue
    u=R.random(); t='bushA' if u<.20 and abs(x)>3 else 'fern' if u<.52 else 'grassT'; put(t,x+R.normal(0,.12),1.42-R.uniform(.0,.22)-(.1 if t=='bushA' else 0),z0+sg*R.uniform(-.10,.22),R.uniform(.75,1.15))
def on_rock(k,row,x,z):
  p=rk[f'{k}_p']; c,s=np.cos(row[3]),np.sin(row[3]); X_=row[0]+(p[:,0]*c+p[:,2]*s)*row[4]; Z_=row[2]+(-p[:,0]*s+p[:,2]*c)*row[4]; m=np.hypot(X_-x,Z_-z)<.6; return row[1]+float(np.percentile(p[m,1],80))*row[4]
put('rock0',-5.75,-.30,-14.1,3.30,2.2); put('rock4',4.85,-.22,-13.9,1.72,1.1); A_,B_=P['rock0'][-1],P['rock4'][-1]
put('ivyW',*A_[:3],A_[4],A_[3]); put('ivyE',*B_[:3],B_[4],B_[3]); put('arch',0,0,-15.3,1.,0.)
put('rock2',-2.80,1.32,-30.1,1.72,.3); put('rock2',2.85,1.32,-29.9,1.66,3.4)   # 巨石两边的石头（碰撞本来就在）
put('rock2',-3.35,-.15,-15.75,1.60,.6); put('rock2',3.35,-.15,-15.75,1.50,2.9)   # 藤门两侧的石柱，在看不见的墙后面
for sx in(-1,1):
  for x,y in((3.0,3.0),(4.0,3.15),(4.95,2.9)): put('ivy',sx*x+R.normal(0,.08),y,14.0,R.uniform(.85,1.1),3.1416+R.normal(0,.05))   # 石门背面补藤
ty=on_rock(0,A_,-5.6,-14.5); put('elder',-5.6,ty-.10,-14.5,.44,1.); print('石头上的树 y',round(ty,2))
# ---- 12-25 加的植物：一部分是把现有的换成新品种（疏密不变），一部分是新撒的 ----
R2=np.random.default_rng(1225)
def swap(a,b,pr,cond=lambda q:True,k=1.):
  """把 a 里的一部分换成 b（按概率 pr）"""
  keep=[]
  for q in P.get(a,[]):
    if cond(q) and R2.random()<pr: P.setdefault(b,[]).append([*q[:4],q[4]*k,q[5]])
    else: keep.append(q)
  P[a]=keep
dq=lambda q:float(at(dw,q[0],q[2])); pq=lambda q:float(at(pdm,q[0],q[2]))
swap('oak','birch',.16,lambda q:True,1.08); swap('oak','maple',.09); swap('oakF','mapleF',.06)                     # 林子里点缀金枫
swap('bushA','hydr',.15,lambda q:dq(q)<3.5 and q[1]>-1); swap('bushA','berry',.20,lambda q:dq(q)<9)
swap('fern','hosta',.24,lambda q:dq(q)<4,1.05); swap('mush','caps',.36); swap('ivy','vfl',.42)
for x,z,s_ in((-13.6,21.4,1.05),(14.3,-19.6,1.0),(-15.4,-54.2+4.4,1.1),(13.4,-86.6,1.05),(-12.6,-94.4,1.0)): add('maple',x,z,s_,dy=-.12)   # 几棵放在一眼看得到的地方
nw=(gorge<.02)*(slope<1.0)*(u_<-1.)
scatter('tfern',58,nw*(cq>1.06)*ss(1.0,1.8,dw)*ss(17,6,dw)*(pdm>2.2),.80,1.25,2.6,dy=-.05,against=[('elder',2.6),('oak',2.2),('broad',2.2),('maple',2.2),('birch',1.5),('young',1.5),('pine',2.)])
edge=gr*ss(.7,1.5,pdm); sunny=edge*(.35+.65*glade)
scatter('lupin',200,E.patches(20,1.5,(edge>.4)&(glade>.2))**1.3*edge,.62,1.28,.50,kscale=.9,against=[('bushA',.7),('hydr',.8),('berry',.8)])
scatter('foxg',120,E.patches(22,1.2,(edge>.4)&(glade<.5)&(pdm>1.2))**1.3*edge*(pdm>1.1),.80,1.15,.40,kscale=.9,against=[('bushA',.6),('hydr',.8),('berry',.8)])
scatter('goldr',130,E.patches(20,1.7,(edge>.4))**1.3*edge*(pdm>.9),.60,1.25,.55,kscale=.9,against=[('bushA',.6),('lupin',.4),('foxg',.5)])
scatter('pamp',30,gr*(pdm>1.9)*(.25+ss(.2,2.2,dw)+(ZZ<-37)),.72,1.12,1.5,kscale=1.1,against=[('bushA',.8),('tfern',1.4),('goldr',.6),('foxg',.6)])
for x,z,s_ in((-8.6,-48.6,1.),(9.,-48.3,1.05),(-6.9,-74.4,1.),(13.4,9.2,.95),(-13.9,9.8,.95)): add('pamp',x,z,s_)
scatter('flO',260,E.patches(16,1.7,fm)**1.2*gr+.8*E.patches(12,1.0,fs)**1.4*gr,.80,1.20,.32,kscale=.7); scatter('flC',260,E.patches(16,1.7,fm)**1.2*gr+.8*E.patches(12,1.0,fs)**1.4*gr,.80,1.20,.32,kscale=.7)
scatter('clov',330,(pdm>.12)*ss(1.6,.5,pdm)*(green>.35)*(1-path)*(1-wr)*(slope<.5)*(dw<2)*(u_<-.4),.65,1.15,.42,kscale=.8)
scatter('hosta',60,side*ss(.8,1.6,pdm),.8,1.3,.8,against=[('bushA',.7),('fern',.45),('hydr',.8),('berry',.8)])
back=(inw<.5)*(gorge<.02)*(slope<1.05)*(cq>1.04)*(u_<-.4)*(1-path)   # 林子后面的坡地：蕨、灌木、高草，不再像光秃的草坪
bp=.5+E.patches(260,3.4,(back>.4)&(dw>1.5)&(dw<26)); scatter('fern',680,back*bp*ss(28,6,dw)*ss(.6,1.6,dw),.9,1.7,.75,against=[('bushA',.6)]); scatter('bushA',300,back*bp*ss(34,8,dw)*ss(3,6,dw),.9,1.8,1.7,dy=-.2,against=[('elder',1.8),('oak',1.)])
scatter('grassT',7600,back*bp*ss(32,3,dw),.8,1.5,.42); scatter('goldr',36,back*bp*ss(16,4,dw)*ss(1,3,dw),.9,1.3,.9); scatter('caps',40,back*bp*ss(12,3,dw),1.2,1.9,1.6)
gb=(u_>0)&(np.abs(XX)<90); scatter('reed',90,gb*(np.abs(sd-.25)<.55),.75,1.15,.55); scatter('pamp',14,gb*(slope<.8)*(H>-10.3)*(H<-.5),.8,1.2,1.6)   # 峡谷河边的芦苇和芒草
R5b=np.random.default_rng(77)
for x,z,s in BIG:   # 古树干上的层菌：朝着路那一侧
  if R2.random()<.36:
    keep_=R5b.random()<.6; n_=1   # 菌菇少几丛，往树皮里插深一点
    a0=np.arctan2((0 if abs(x)<30 else x)-x,(z+3)-z)
    for k in range(n_): a=a0+R2.normal(0,.55)+k*.9; y=.55+R2.random()*1.0+k*.55; rr=float(np.interp(y,[0,.45,1.1,2.2,3.6],[.98,.93,.87,.78,.70]))*s*.86; fu_=(x+np.sin(a)*rr,float(hy(x,z)[0])+y,z+np.cos(a)*rr,R2.uniform(.9,1.35),a); keep_ and put('fung',*fu_)
for t_,r_ in(('maple',.62),('tfern',.34),('hydr',.8),('berry',.8)):
  for q in list(P.get(t_,[])):
    if dq(q)>3 or q[1]<-1: continue
    for k in range(int(4+r_*6)):
      a=R2.random()*6.28; d=r_*q[4]*R2.uniform(.85,1.1); x,z=q[0]+np.cos(a)*d,q[2]+np.sin(a)*d
      if at(pdm,x,z)>.12 and at(u_,x,z)<-.2: add('grassT',x,z,R2.uniform(.45,.8))
for t_ in('hydr','berry'):
  for q in P[t_]: q[1]-=.08*q[4]
_b=np.array([[q[0],q[2],q[4]] for t_ in('bushA','bushB','hydr','berry','tfern') for q in P[t_]])
for t_ in('caps','mush','flW','flY','flP','flB','flO','flC','clov'): P[t_]=[q for q in P[t_] if not (np.hypot(_b[:,0]-q[0],_b[:,1]-q[2])<_b[:,2]*.80).any()]   # 花和蘑菇不长在灌木里面
fr0=gf(E.noise1,5.); fr0/=fr0.std()
for x,z,a in((-.7,-74.2,1.05),(.9,-75.6,.8),(-1.5,-77.1,.9),(1.7,-78.4,1.0),(.2,-79.6,.7),(-1.1,-85.6,.85),(1.5,-87.2,1.05),(.5,-89.4,.8),(2.6,-91.0,.95),(1.2,-93.2,.75)): put('tstone',x,float(hy(x,z)[0])+.012,z,a)   # 鹿林这段路也铺几块贴地的踏脚石，打断大片黄土
bank=(slope>.62)*(np.abs(ZZ+27)<11)*(np.abs(XX)>7)*(np.abs(XX)<16)*(gorge<.02); scatter('bushA',46,bank*1.,.8,1.5,1.15,dy=-.15); scatter('fern',70,bank*1.,.9,1.5,.7); scatter('hosta',26,bank*1.,.9,1.3,.9)   # 坡两边的土壁：灌木和蕨盖住
sh=(pdm>-.15)*ss(1.7,.5,pdm)*(dw<2)*(1-green)*(u_<-.4); scatter('fall',240,(sh+.5*(np.abs(pdm+.2)<.35)*(1-wr))*ss(-.4,.9,fr0)*(slope<.6),.50,1.05,.50,kscale=.8)   # 路肩和路边：一小堆一小堆落叶
from scipy.spatial import cKDTree
R3=np.random.default_rng(2612)   # 下面的微调用自己的随机数，不搅动前面已经摆好的草木
_m=np.array([[q[0],q[2]] for t_ in('maple','elder') for q in P[t_]]); _d=cKDTree(_m).query(np.array([[q[0],q[2]] for q in P['fall']]))[0]   # 落叶：树底下留得多，路中间只剩零星几处
P['fall']=[[*q[:4],q[4]*R3.uniform(.75,1.5),*q[5:]] for q,d in zip(P['fall'],_d) if R3.random()<(.85 if d<5.5 else .32)*(.45 if at(pdm,q[0],q[2])<-.55 else 1)]
def alt(t_,x,z,f):   # 改掉离 (x,z) 最近的那一丛
  k=min(range(len(P[t_])),key=lambda i:(P[t_][i][0]-x)**2+(P[t_][i][2]-z)**2); q=P[t_].pop(k); f(q)
alt('hydr',-7.35,-50.62,lambda q:put('bushA',q[0],q[1],q[2],1.15)); alt('hydr',-20.98,-11.3,lambda q:put('hydr',-20.3,q[1]+.02,-12.3,1.12)); alt('hydr',23.44,-5.63,lambda q:put('hydr',23.9,q[1],-5.2,1.2))
alt('caps',5.47,-48.79,lambda q:None)
for sx in(-1,1):   # 坡两边 x=±8 的直土坎：灌木、蕨、玉簪贴着坎脚
  z=-22.6
  while z>-33.5:
    x=sx*R3.uniform(7.75,8.05); y0=float(hy(sx*7.3,z)[0]); t_=('bushA','fern','bushA','hosta')[R3.integers(4)]; put(t_,x,y0-.02+(.35 if t_=='bushA' else .1),z,R3.uniform(1.0,1.35)); z-=R3.uniform(.75,1.15)
    if t_!='bushA': put('fern',sx*8.15,float(hy(sx*8.3,z)[0])-.12,z+.4,R3.uniform(.9,1.2))
for k in range(46): x,z=R3.uniform(17.4,20.8),R3.uniform(-10.9,-8.8); (at(pdm,x,z)>.22+.5*R3.random()) and add('grassT' if k%4==0 else 'grass',x,z,R3.uniform(.55,1.))   # 荆棘路口左边那片空地
for x,z,a in((17.9,-10.4,.8),(20.2,-10.0,.75)): add('fern',x,z,a)
for x,z,t_ in((18.9,-9.7,'flW'),(19.3,-10.1,'flY'),(18.5,-10.0,'flP'),(19.7,-9.5,'flW')): add(t_,x,z,1.)
# ---- 12-25 用户「活动范围可以适当扩大一些」：灌木围成的边往外挪到新边界，新露出来的一圈补草花（和 colpack.py 的 WIDE、chapter1.ts 的 roam 一致）----
R4=np.random.default_rng(1207); OLDW=[(-10,10,14.6,32),(-21,21,-15,15),(-27.2,-21,-10.4,-5.6),(21,25,-10.4,-5.6),(-8,8,-38,-15),(-13,13,-50,-38),(-10,10,-92,-72)]; NEWW=[(-15,15,15,36),(-27,25,-15,15),(-18,18,-50,-33),(-15,15,-88.5,-72)]
inz=lambda x,z,W,m=0.:any(a-m<x<b+m and c-m<z<d+m for a,b,c,d in W)
for s_ in(-1,1):   # 桥头两侧中间那块大石头挪到外边，让出 4 米多宽的口子
  k=min(((i,t_) for t_ in('rock0','rock1','rock2','rock3','rock4') for i in range(len(P[t_]))),key=lambda q:np.hypot(P[q[1]][q[0]][0]-s_*10.2,P[q[1]][q[0]][2]+44.1)); q=P[k[1]][k[0]]; assert np.hypot(q[0]-s_*10.2,q[2]+44.1)<.3; q[0],q[2]=s_*16.6,-45.8; q[1]=float(hy(q[0],q[2])[0])-.15; q[3]+=1.9
GATE_=[(-15.5,-7.6,-46.8,-41.2),(7.6,15.5,-46.8,-41.2)]
for t_ in('bushA','bushB','berry','hydr','tfern'):
  keep=[]
  for q in P[t_]:
    x,z=q[0],q[2]
    if inz(x,z,GATE_) or(inz(x,z,NEWW,.1) and not inz(x,z,OLDW)):
      if not inz(x,z,GATE_) and not inz(x,z,OLDW,1.6) and R4.random()<.22 and q[4]<1.35: keep.append(q); continue   # 里面留几丛散的
      a,b,c,d=next((w for w in NEWW if w[0]-.1<x<w[1]+.1 and w[2]-.1<z<w[3]+.1),NEWW[2]); o=R4.uniform(.3,1.9)
      if t_=='tfern': o+=.8
      e=min(((abs(x-a),(a-o,z)),(abs(b-x),(b+o,z)),*(((abs(z-d),(x,d+o)),) if d==36 else ()),*(((abs(z-c),(x,c-o)),) if False else ())),key=lambda v:v[0])[1]; x,z=e
      if inz(x,z,NEWW,.15) or gorge[int((z-Z0)/C),int((x-X0)/C)]>.02: continue
      dy_=q[1]-float(hy(q[0],q[2])[0]); q=[x,float(hy(x,z)[0])+dy_,z,*q[3:]]
    keep.append(q)
  P[t_]=keep
for s_ in(-1,1):   # 桥头往坡上多出来的那一块：后沿补一排灌木
  for k in range(11): x=s_*R4.uniform(8.6,18.6); z=-32.6+R4.uniform(-.1,1.5); put('bushA' if k%4 else 'berry',x,float(hy(x,z)[0])-.1,z,R4.uniform(1.0,1.6))
_R=E.R; E.R=R4; rg=np.zeros((N,N)); 
for a,b,c,d in NEWW: rg=np.maximum(rg,((XX>a-.6)&(XX<b+.6)&(ZZ>c-.6)&(ZZ<d+.6))*1.)
for a,b,c,d in OLDW: rg*=~((XX>a+.6)&(XX<b-.6)&(ZZ>c+.6)&(ZZ<d-.6))
rg=rg*(slope<.6)*(gorge<.02)*(pdm>.3); pf=np.clip(.55+.5*n0_,0,None) if 'n0_' in globals() else 1.
scatter('grass',2300,rg,.62,1.15,.20,kscale=.6); scatter('grassT',170,rg,.5,.85,.9); scatter('fern',46,rg,.7,1.15,1.3); scatter('clov',46,rg,.7,1.1,.9); scatter('hosta',14,rg,.8,1.1,1.6)
pa=E.patches(16,1.5,rg>.5)
for t_,n_ in(('flW',44),('flY',30),('flO',26),('flC',22),('flP',26)): scatter(t_,n_,pa*rg,.8,1.15,.42)
scatter('lupin',14,pa*rg,.7,1.1,.6); scatter('goldr',12,pa*rg,.7,1.1,.6); E.R=_R
for t_ in('grass','grassT','fern','hosta','clov','fall','flW','flY','flO','flC','flP','flB','bushA','bushB','berry','hydr','mush','caps','lupin','goldr','foxg','tfern','pamp','rock0','rock1','rock2','rock3','rock4'):   # 木盒：四周留空，从路上一眼能看到
  P[t_]=[q for q in P[t_] if not(np.hypot(q[0]+4.6,q[2]+42.2)<(1.25 if t_ in('grass','clov','fall') else 1.7) or np.hypot(q[0]+3.7,q[2]+41.4)<(1.0 if t_ in('grass','clov','fall') else 1.5) or (t_ in('grassT','fern','hosta','bushA','bushB','berry','lupin','goldr','foxg') and -5.2<q[0]<-1.2 and -42.4<q[2]<-37.6))]
wp=np.maximum(wp,.9*np.exp(-(np.hypot(XX+3.7,ZZ+41.4)/1.05)**4))   # 站人的那一圈踩成土
# ---- 12-26 严格评审第 2 轮：踏脚石边上长草、垂藤成簇、桥头接口（用自己的随机数，不搅动前面）----
R5=np.random.default_rng(1226); _R=E.R; E.R=R5
for q in list(P['tstone']):   # 每块踏脚石围半圈短草、三叶草，边上挤几颗碎石，像是埋在土里的
  if q[2]<-92: continue
  a0=R5.random()*6.28; r0=q[4]*.53
  for k in range(int(R5.integers(5,11))): a=a0+R5.normal(0,.70); d=r0*R5.uniform(1.0,1.14); add('grass',q[0]+np.cos(a)*d,q[2]+np.sin(a)*d,R5.uniform(.34,.66),dy=-.012)
P['grass']=[q for q in P['grass'] if not(at(wp,q[0],q[2])>.62 and at(pdm,q[0],q[2])<-.05 and q[4]>.75)]   # 路中间不留草茬
vc=[(-15.5,1),(7.5,1),(-6.5,-1),(13.5,-1),(-34,1),(31,-1)]   # 垂藤：一簇一簇，长短差三倍以上，中间留空；花只集中在几处
rim_=[(t_,q) for t_ in('ivy','vfl') for q in P[t_] if q[1]>-1 and (-54.5<q[2]<-47 or -77<q[2]<-67) and abs(q[0])<24]; cn=np.interp(np.arange(-70,71),np.arange(-70,71),gf(R5.normal(0,1,141),1.6)); cn/=cn.std()
for t_ in('ivy','vfl'):
  keep=[]
  for q in P[t_]:
    if q[1]>-1 and (q[2]<-47) and (gorge[int(np.clip((q[2]-Z0)/C,0,N-1)),int(np.clip((q[0]-X0)/C,0,N-1))]>.0 or -54.5<q[2]<-47 or -77<q[2]<-67):
      sg_=1 if q[2]>-62 else -1; v=np.interp(q[0]*1.0+sg_*31,np.arange(-70,71),cn)
      if v<-.35 and R5.random()<.86: continue
      q=[*q]; q[4]=float(np.clip(q[4]*np.interp(v,[-.4,.2,1.6],[.42,.85,1.55])*R5.uniform(.75,1.3),.45,3.9)); f=min((abs(q[0]-x_) for x_,s_ in vc if s_==sg_),default=99)<2.6
      if f!=(t_=='vfl'): P.setdefault('_mv',[]).append(('vfl' if f else 'ivy',q)); continue
    keep.append(q)
  P[t_]=keep
for t_,q in P.pop('_mv',[]): P[t_].append(q)
for z_,sg in((-49.72,1),(-72.28,-1)):   # 桥头：几块石板压住断口，两边各一块石头
  for k,x in enumerate((-1.04,.02,1.06)): put(f'paver{(k+(sg>0))%3}',x,1.5+.040,z_+sg*(.36+.03*(k%2)),R5.uniform(1.0,1.08),R5.normal(0,.06))
  for sx in(-1,1): put(f'rock{int(R5.integers(5))}',sx*2.15,1.36,z_+sg*.28,.46); put('grassT',sx*1.72,1.46,z_+sg*.25,.6); put('fern',sx*2.55,1.44,z_+sg*.05,.8)
# 垂柳：把几棵离路最近、最显眼的圆树换掉，水边和空地边上多一种轮廓
for x,z,s_ in((-15,-53,1.15),(16,-53.5,1.2),(-14,-73,1.15),(17,-72.5,1.2),(-23,9,1.15),(22,1,1.1),(13.5,22,1.05),(-30,-66,1.2),(28,-62,1.2)):
  c_=[(np.hypot(q[0]-x,q[2]-z),t_,i) for t_ in('oak','young','birch','maple') for i,q in enumerate(P.get(t_,[])) if q[1]>-3]; d_,t_,i=min(c_)
  if d_<7: q=P[t_].pop(i); P.setdefault('willow',[]).append([*q[:4],s_,q[5]])
# ---- 崖壁：一块块凸出来的岩板和石块嵌进去，岩层一级一级（模型是雕刻烘焙过的 slab / block）----
RC=np.random.default_rng(808); WL=[]; Hs=gf(H,2.); GZ,GX=np.gradient(Hs,C)
def wallpt(x,z0,dz,y):   # 从崖顶往谷里走，找到崖面降到高度 y 的那一点和朝外的方向
  z=z0
  for _ in range(260):
    h=float(hy(x,z)[0])
    if h<=y: j=int((z-Z0)/C); i=int((x-X0)/C); n=np.array([-GX[j,i],-GZ[j,i]]); L_=np.hypot(*n); return (x,z,n/L_) if L_>.55 else None
    z+=dz*.12
  return None
SR=np.load(OUT+'/rocks.npz'); SN=('A','B','C'); BN=('A','E')
def top_of(t,rd,u):   # 这块石头在横向 u 处的顶有多高（和游戏里挑模型的算法一致）
  nm=SN if t=='slab' else BN; p_=SR[f"{t}{nm[int(np.floor(rd*255.99)/256*997)%len(nm)]}_p"]; m=np.abs(p_[:,0]-u)<.45; m=m if m.any() else np.ones(len(p_),bool); q=p_[m]; k=q[:,1].argmax(); return float(q[k,1]),float(q[k,2])
def cap(row,t,n,pr=1.):   # 石块顶沿长出短草和垂下来的藤，不再是平切的绿毯子
  x,y,z,yw,s_,rd=row; tx=np.array([np.cos(yw),-np.sin(yw)]); oz=np.array([np.sin(yw),np.cos(yw)]); W_=1.9 if t=='slab' else .9
  for k in range(n):
    if RC.random()>pr: continue
    u=RC.uniform(-W_,W_); h,zz=top_of(t,rd,u); px=x+(tx[0]*u+oz[0]*(zz+.10))*s_; pz=z+(tx[1]*u+oz[1]*(zz+.10))*s_; py=y+h*s_-.05; v=RC.random()
    if v<.40: pass   # 不放长草：悬在崖边的细叶远看是一串黑点
    elif v<.58: put('fern',px,py-.03,pz,RC.uniform(.6,1.0))
    elif y>-6: put('ivy',px,py+.02,pz,RC.uniform(.55,1.45),yw+RC.normal(0,.2))
ROWS=[(-1.05,1.20,.52),(-3.55,1.35,.60),(-6.1,1.30,.62),(-8.6,1.30,.66)]
def foot(w,ymax):   # 从崖面往外走，走到平一点的台子或岸边，放一大两小半埋的石头；落不了脚就不放（不再有单个方块贴在崖壁上）
  x,z,q=w
  for k in range(1,26):
    px,pz=x+q[0]*k*.25,z+q[1]*k*.25; h=float(hy(px,pz)[0])
    if h<min(ymax,-8.2) and at(slope,px,pz)<.33 and at(slope,px+q[0]*.5,pz+q[1]*.5)<.42:
      a=RC.uniform(0,6.28); s0=RC.uniform(.62,1.12)
      for s1,d in((s0,0.),(s0*RC.uniform(.45,.62),s0*1.05)): u,v_=px+np.cos(a)*d,pz+np.sin(a)*d; put(f'rock{int(RC.integers(5))}',u,float(hy(u,v_)[0])-.48*s1,v_,s1); a+=RC.uniform(1.6,2.6)
      return
def slabs(xs,z0f,dz,skip):
  for r_,(y0,sz,emb) in enumerate(ROWS):
    x=xs[0]; ph=r_*2.1+dz
    while x<xs[1]:
      on=np.sin(x*.23+ph)+.55*np.sin(x*.61-ph*1.7); s_=sz*RC.uniform(.88,1.14)
      if on<-1.05: x+=1.6; continue
      y=y0+.42*np.sin(x*.13+ph)+RC.normal(0,.10); RC.random(); t='slab'; w=None if skip(x,y) else wallpt(x,z0f(x),dz,y)   # 同一层的石板一块挨一块，顺着岩层走
      if w is not None and t=='slab':   # 崖面拐弯的地方不嵌石板：板子的侧面会整个露出来，像一颗颗倒挂的牙
        e_=[wallpt(x+k*1.5*s_,z0f(x+k*1.5*s_),dz,y) for k in(-1,1)]; w=None if any(a is None or float(a[2]@w[2])<.55 for a in e_) else w
      if w is not None:   # 底下要有崖体托着：板子前沿下方悬空就往里推，还悬空就不放
        q=w[2]; bot=y-1.42*s_; ok=False
        for push in(0.,.25,.5):
          fx,fz=w[0]+q[0]*s_*(.95-emb-push),w[1]+q[1]*s_*(.95-emb-push)
          tx_,tz_=q[1]*1.9*s_,-q[0]*1.9*s_
          if all(float(hy(fx+k*tx_,fz+k*tz_)[0])>bot for k in(-1,0,1)): ok=True; break
        w=(w[0]-q[0]*s_*push,w[1]-q[1]*s_*push,q) if ok else None
      if w is not None:
        q=w[2]; row=[w[0]-q[0]*s_*emb,y,w[1]-q[1]*s_*emb,float(np.arctan2(q[0],q[1])+RC.normal(0,.07)),s_,RC.random()]; P.setdefault(t,[]).append(row); WL.append(row); abs(x)<46 and cap(row,t,5 if r_<2 else 3)
        if RC.random()<.62 and abs(x)<46: foot(w,y-.9*s_)   # 石板脚下的碎石
      x+=(3.3 if t=='slab' else 1.9)*s_*RC.uniform(.86,1.04)
mz_=lambda x:np.interp(x,[a_[0] for a_ in M['river']],[a_[1] for a_ in M['river']]); rimz=lambda sg:(lambda x:float(mz_(x)+sg*(11.8 if abs(x)<26 else 14)))
slabs((-60,60),rimz(1),-1.,lambda x,y:False); slabs((-60,60),rimz(-1),1.,lambda x,y:abs(x+21)<4.2)
for x,y,s_,k in((-24.6,.10,1.0,'block'),(-17.2,.05,1.0,'block'),(-25.2,-2.6,1.15,'slab'),(-16.9,-2.8,1.15,'slab'),(-25.4,-7.6,1.2,'slab'),(-16.6,-7.8,1.2,'slab')):   # 瀑布两边的框：离水留开
  w=wallpt(x,-76.,1.,y)
  if w: row=[w[0]-w[2][0]*s_*.55,y,w[1]-w[2][1]*s_*.55,float(np.arctan2(w[2][0],w[2][1])),s_,RC.random()]; P.setdefault(k,[]).append(row); cap(row,k,3)
for k in range(18):   # 西边悬崖
  z=RC.uniform(-20,5); y=float((-.9,-3.4,-7.2)[k%3])+RC.normal(0,.15); l_=np.where((H[int((z-Z0)/C)]<y)&(XX[0]<-29)&(XX[0]>-62))[0]
  if len(l_): i=l_[0]; j=int((z-Z0)/C); n=np.array([-GX[j,i],-GZ[j,i]]); n/=max(np.hypot(*n),1e-3); s_=RC.uniform(1.25,1.7); row=[XX[0][i]-n[0]*s_*.85,y,z-n[1]*s_*.85,float(np.arctan2(n[0],n[1])),s_,RC.random()]; P.setdefault('slab',[]).append(row); cap(row,'slab',4)
P['grassT']=[q for q in P['grassT'] if not(q[1]<-1.2 and at(slope,q[0],q[2])>.9 and at(gorge,q[0],q[2])>.5 and q[4]<1.5 and not any(abs(q[0]-w[0])+abs(q[2]-w[2])<3.4*w[4] and q[1]>w[1] for w in WL))]   # 贴在陡崖面上的小草团看着像污渍
for t_ in('lupin','foxg'):   # 大石头身上、石头后面不长高花：只露半截花穗，像断在半空
  _rk=np.array([[q[0],q[2],q[4]] for k in range(5) for q in P[f'rock{k}'] if q[4]>.7 and q[1]>-1]); P[t_]=[q for q in P[t_] if not (np.hypot(_rk[:,0]-q[0],_rk[:,1]-q[2])<_rk[:,2]*1.25).any()]
P['grassT']=[q for q in P['grassT'] if q[1]<-1 or not (np.hypot(_rk[:,0]-q[0],_rk[:,1]-q[2])<_rk[:,2]*.72).any()]   # 大石头身上的高草逆光时是一撮黑
for t_ in('hydr','berry','bushA','bushB'):   # 花球、灌木也不长在大石头身上（会露出半截悬着）
  P[t_]=[q for q in P[t_] if not (np.hypot(_rk[:,0]-q[0],_rk[:,1]-q[2])<_rk[:,2]*.85).any()]
for t_ in('oak','oakF','pine','pineF','mapleF','maple','birch','young','elder','bushA','bushB'):   # 地形边上十几米不种树：地面收进雾里了，树不能悬着
  P[t_]=[q for q in P.get(t_,[]) if min(q[0]+112,112-q[0],q[2]+142,82-q[2])>17]
for t_ in('grass','grassT'):   # 靠近路边的草一截一截矮下去，不是一排齐刷刷的长草悬在路面上
  P[t_]=[[*q[:4],q[4]*float(.42+.58*ss(-.05,.75,at(pdm,q[0],q[2]))) if q[1]>-1 else q[4],*q[5:]] for q in P[t_]]
lf=(pdm<.25)*(pdm>-1.0)*(1-wr)*(gorge<.02)*(dw<.6)*(ZZ<33)*(ZZ>-93); E.R=RC; scatter('fall',170,E.patches(24,1.1,lf>.5)**1.5*lf,.55,1.2,.30,kscale=.5)   # 路上一堆一堆的落叶
print('崖壁石块',len(WL),{t:len(P[t]) for t in('slab','block')})
E.R=_R
_s=np.array([[q[0],q[2],q[4]*(.50 if t_=='tstone' else .52)] for t_ in('tstone','paver0','paver1','paver2') for q in P[t_]]); _k=cKDTree(_s[:,:2])
for t_ in('grass','grassT','clov','fall','flW','flY','flP','flB','flO','flC'):   # 踏石上不长草
  A_=np.array([[q[0],q[2]] for q in P[t_]]); d_,i_=_k.query(A_); P[t_]=[q for q,d,i in zip(P[t_],d_,i_) if d>_s[i,2]+.03]
_g=np.array([[q[0],q[2]] for t_ in('grass','grassT') for q in P[t_]]); _kg=cKDTree(_g); c_=_kg.query_ball_point([[q[0],q[2]] for q in P['grass']],.45,return_length=True); P['grass']=[q for q,n_ in zip(P['grass'],c_) if n_>=4]   # 孤零零的草叶去掉，只留成簇的
for t_ in list(P):   # 瀑布那一溜不长东西
  if not t_.startswith(('isle','elder')): P[t_]=[q for q in P[t_] if not(abs(q[0]+21)<2.7 and -73.5<q[2]<-64.5 and q[1]<1.2) and not(abs(q[0]+21)<3.4 and -82<q[2]<-69 and t_ not in('slab','block','grass'))]
for x,z in((-4.2,-81.5),(4.2,-81.5),(-1.53,-83.1)): wp=np.maximum(wp,.92*np.exp(-(np.hypot(XX-x,ZZ-z)/1.05)**4))   # 引鹿的两处苔花：地上露出一圈土，光圈看得清
print('植物种类与数量',{k:len(v) for k,v in P.items() if k not in('grass','grassT') and not k.startswith(('rock','paver','isle','tstone'))})
ao=E.shade([('maple',4.9,.40),('tfern',1.9,.36),('hydr',.78,.5),('berry',.78,.5),('hosta',.5,.22),('mapleF',3.6,.5),('elder',6.0,.34),('oak',4.9,.42),('broad',4.9,.42),('birch',2.3,.30),('young',2.3,.30),('willow',3.4,.36),('pine',1.8,.42),('oakF',3.6,.5),('pineF',2.2,.55),('bushA',.78,.5),('bushB',.7,.45),*[(f'rock{k}',.95,.62) for k in range(5)],('stump',.62,.55),('mlog',1.,.5),('fern',.5,.22)],[(x,z,1.5*s,.45) for x,z,s in BIG]+[(q[0],q[2],.56,.24) for q in M['pave']]+[(q[0],q[2],.62,.16) if q[1]-float(hy(q[0],q[2])[0])>.105 else (q[0],q[2],.55,.26) for q in M['trail']]+[(0,-30,1.25,.42),(-4.6,-42.2,1.15,.55)]+[(sx*k,15.6,.9,.32) for sx in(-1,1) for k in(2.9,3.9,4.9)])
# 天上的浮空岛这一章不放：林子里只从树冠缝里露出一个底，看着像穿帮（12-26 评审）
for t_ in('mush','caps'): P[t_]=[q for q in P[t_] if at(pdm,q[0],q[2])>.30 and at(wp,q[0],q[2])<.30]   # 蘑菇只长在草里，不立在路面上
P.pop('pamp',None); P['reed']=[q for q in P['reed'] if q[1]>-6]
for t_ in('hosta','clov','fern'): P[t_]=[q for q in P[t_] if not(q[1]<-1.2 and at(slope,q[0],q[2])>.75 and t_!='fern')]   # 平贴在崖面上的大叶子像贴纸
cl_=[(np.cos(t)*r,np.sin(t)*r) for t in np.arange(8)*.7854 for r in(.7,1.3)]; hq=lambda x,z:float(hy(x,z)[0])
P['grassT']=[q for q in P['grassT'] if q[2]>-38 or q[2]<-84 or q[1]>-2.5 and min(hq(q[0]+u,q[2]+v) for u,v in cl_)>q[1]-.85]   # 峡谷边沿悬空的长草：细叶伸到水面上，远看是一串黑点
# 大小石头分成两套模型：一米二以上用劈开的大石头 big0–4，小的用圆润的 rock0/1/3
_sr=np.load(OUT+'/rocks.npz')
for k in range(5):
  A_=P.pop(f'rock{k}',[])
  for q in A_:
    if q[4]>1.2: P.setdefault(f'big{k}',[]).append(q); continue
    j=(0,1,3)[int(q[5]*997)%3]; y_=q[1]+float(_sr[f'{k}_p'][:,1].max()-_sr[f's{j}_p'][:,1].max())*q[4]; P.setdefault(f'_r{j}',[]).append([q[0],min(y_,float(hy(q[0],q[2])[0])-.05-.10*q[4]) if q[1]>-1 else y_,*q[2:]])
for j in(0,1,3): P[f'rock{j}']=P.pop(f'_r{j}',[])
P.pop('block',None)
# 每一段路有自己的主花：入口粉、空地紫、桥头黄、鹿林紫配粉；别的花只零星留几株
_z=lambda z:0 if z>8 else 1 if z>-24 else 2 if z>-62 else 3
for t_,keep in(('foxg',(1.,.12,.10,.55)),('lupin',(.12,1.,.15,1.)),('goldr',(.10,.25,1.,.12))): P[t_]=[q for q in P[t_] if R5.random()<keep[_z(q[2])]]
# 垂藤：崖沿只留一小半，成簇；桥上和桥头不长东西
for t_,kp in(('ivy',.55),('vfl',.60)): P[t_]=[q for i,q in enumerate(P[t_]) if q[2]>-30 or .5+.5*np.sin(q[0]*.55+q[2]*.2)>1-kp]
for t_ in P: 
  if t_ not in('big0','big1','big2','big3','big4','rock0','rock1','rock3','slab') and len(P[t_]): P[t_]=[q for q in P[t_] if np.hypot(abs(q[0])-4.2,q[2]+81.5)>1.48 and np.hypot(abs(q[0])-1.6,q[2]-18.2)>1.42 and not(abs(q[0])<1.9 and (-74.2<q[2]<-73. or -51.5<q[2]<-48.9 or -73.<q[2]<-51.5 and q[1]>-1.2))]
# 石头换过外形：长在石头肚子里的草木清掉（不然叶尖从石面上戳出来、浮在半空）
from scipy.spatial import Delaunay as _Dl
SKIP=('big0','big1','big2','big3','big4','rock0','rock1','rock3','slab','ivy','vfl','ivyW','ivyE','arch','elder','broad','oak','oakF','pine','pineF','maple','mapleF','willow','fung','tstone','paver0','paver1','paver2')
_fp=[]
for t_ in('big0','big1','big2','big3','big4','rock0','rock1','rock3'):
  m_=_sr[(t_[3:] if t_[0]=='b' else 's'+t_[4:])+'_p']; m_=m_[m_[:,1]>.05]
  for q in P.get(t_,[]):
    if q[4]>.45: c_,s_=np.cos(q[3]),np.sin(q[3]); _fp.append((q[0],q[2],1.35*q[4],_Dl(np.stack([q[0]+(m_[:,0]*c_+m_[:,2]*s_)*q[4]*.97,q[2]+(-m_[:,0]*s_+m_[:,2]*c_)*q[4]*.97],1)),q[1]+m_[:,1].max()*q[4]))
_ft=cKDTree([(a[0],a[1]) for a in _fp]); n0_=sum(len(v) for v in P.values())
for t_ in P:
  if t_ in SKIP or not len(P[t_]): continue
  A_=np.array(P[t_],float); bad=np.zeros(len(A_),bool)
  for i,L_ in enumerate(_ft.query_ball_point(A_[:,[0,2]],4.6)):
    for j in L_:
      f_=_fp[j]
      if np.hypot(A_[i,0]-f_[0],A_[i,2]-f_[1])<f_[2] and A_[i,1]<f_[4]-.12 and f_[3].find_simplex(A_[i,[0,2]])>=0: bad[i]=True; break
  P[t_]=[q for q,b_ in zip(P[t_],bad) if not b_]
print('石头里清掉',n0_-sum(len(v) for v in P.values()),'株')
# 点名清掉的：贴在陡崖上没有支撑的小石头、露出空壳的石板、漂着的平板、和垂柳长在一起的金枫
for t_ in('rock0','rock1','rock3'): P[t_]=[q for q in P[t_] if not(q[1]<-1 and at(slope,q[0],q[2])>.75) and not(-1<=q[1] and min(float(hy(q[0]+u*q[4],q[2]+v*q[4])[0]) for u,v in((1.1,0),(-1.1,0),(0,1.1),(0,-1.1)))<q[1]-.42)]   # 崖沿上露出半截底的也不要
for t_ in('big0','big1','big2','big3','big4'): P[t_]=[q for q in P[t_] if not(q[4]<1.45 and q[1]>-1 and min(float(hy(q[0]+u*q[4],q[2]+v*q[4])[0]) for u,v in((1.,0),(-1.,0),(0,1.),(0,-1.)))<q[1]-.55)]
P['slab']=[q for q in P['slab'] if not any(np.hypot(q[0]-x,q[2]-z)<r and y0<q[1]<y1 for x,z,r,y0,y1 in((-1.85,-69.84,.6,-9,-4),(-2.9,-69.0,1.7,-9,-4),(15.24,-50.31,.6,-6,-1),(55.12,-62.3,1.2,-4.6,-2.6),(51.7,-65.,3.6,-.9,3)))]
P['maple']=[q for q in P['maple'] if min([np.hypot(q[0]-w[0],q[2]-w[2]) for w in P.get('willow',[])]+[99])>7.5]; P['mapleF']=[q for q in P['mapleF'] if min([np.hypot(q[0]-w[0],q[2]-w[2]) for w in P.get('willow',[])]+[99])>7.5]
# 峡谷台子上的灌木：去掉一小半、大小拉开，不再是一排一样大的球；近处那道竖缝用灌木和蕨盖住
for t_ in('bushA','bushB'): P[t_]=[([*q[:4],q[4]*R5.uniform(.5,1.55),q[5]] if q[1]<-1.5 else q) for q in P[t_] if q[1]>-1.5 or R5.random()>.42]
for x,z,s_,t_ in((8.7,-51.2,.95,'bushA'),(9.3,-51.7,1.0,'bushA'),(8.9,-52.3,1.0,'bushA'),(9.6,-51.0,1.2,'bushA'),(8.3,-51.7,.9,'fern'),(9.0,-50.8,1.0,'fern'),(9.9,-52.0,1.1,'fern'),(8.6,-51.5,1.0,'bushA'),(9.0,-51.4,1.1,'bushA'),(7.9,-50.4,1.1,'fern'),(8.5,-50.1,.9,'fern'),(9.1,-50.4,1.0,'fern'),(7.5,-50.8,.9,'fern'),(8.2,-50.7,.9,'bushA'),(-11.2,-71.9,1.25,'bushB'),(-11.9,-72.4,1.3,'bushA'),(-12.6,-72.6,1.0,'bushB')): P[t_].append([x,float(hy(x,z)[0])-.10,z,R5.random()*6.28,s_,R5.random()])
# 点名补花：石门两边一丛丛粉色毛地黄，西边花田的紫、橙、粉
P['elder']=[q for q in P['elder'] if np.hypot(q[0]-15.8,q[2]+31.5)>1]   # 俯瞰镜头跟前那棵没有碰撞的古树：叶子糊在镜头上，挡住桥头
P.pop('fung',None)   # 树干上的层菌远看像贴着的飞碟，不要了
R6=np.random.default_rng(61)
for t_,x0,z0,n_,r_,s0,s1 in(('foxg',7.1,18.4,7,1.0,.95,1.25),('foxg',6.8,15.8,5,.8,.9,1.15),('foxg',6.4,20.5,4,.6,.85,1.1),('foxg',-6.9,15.2,5,.8,.9,1.15),('lupin',-10.4,-1.2,8,1.1,.9,1.25),('lupin',-11.2,-4.2,6,1.0,.9,1.2),('flO',-9.2,-3.2,12,1.5,.9,1.25),('flP',-8.6,-1.6,9,1.3,.9,1.2),('flO',-12.,-6.,10,1.6,.9,1.25)):
  for k in range(n_):
    a=R6.random()*6.283; d=r_*np.sqrt(R6.random()); x,z=x0+np.cos(a)*d,z0+np.sin(a)*d
    if float(at(pdm,x,z))>.25 and min(np.hypot(x-q[0],z-q[1])-.95*q[2] for q in BIG)>.25: P[t_].append([x,float(hy(x,z)[0])-.02,z,R6.random()*6.283,R6.uniform(s0,s1),R6.random()])
# 路上的踏脚石：贴着地面，只露一点边
P['tstone']=[list(q) for q in P['tstone']]
for x,y,z,yw,a,b in M['trail']:
  if y-float(hy(x,z)[0])>.105:
    for t_ in('rock0','rock1','rock3'): P[t_]=[q for q in P[t_] if np.hypot(q[0]-x,q[2]-z)>.08]   # 换成平放的踏脚石：石头歪着露半边，怎么看都像浮着
    P['tstone'].append([x,min(float(hy(x+u_*(a+b)*.62,z+v_*(a+b)*.62)[0]) for u_,v_ in((0,0),(1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7)))-.012+float(np.clip((y-float(hy(x,z)[0]))*.35,.012,.035)),z,yw,(a+b)/2*1.30,R5.random()])
  else:
    for q in P['tstone']:
      if np.hypot(q[0]-x,q[2]-z)<.05: q[1]=min(float(hy(x+u_,z+v_)[0]) for u_,v_ in((0,0),(.35,0),(-.35,0),(0,.35),(0,-.35)))+float(np.clip((y-float(hy(x,z)[0]))*.5,.018,.036))
_s=np.array([[q[0],q[2],q[4]*.56] for q in P['tstone']]); _k=cKDTree(_s[:,:2])   # 后来换上去的踏脚石：石头范围里的草和花也清掉
for t_ in('grass','grassT','clov','fall','flW','flY','flP','flB','flO','flC','fern','hosta'):
  A_=np.array([[q[0],q[2]] for q in P[t_]]); d_,i_=_k.query(A_); P[t_]=[q for q,d,i in zip(P[t_],d_,i_) if d>_s[i,2]+.06]
# 峡谷里那几棵上尖下圆的小树，像一样的圣诞树：换成矮而散的树蕨和灌木
for q in [q for q in P['young'] if q[1]<-1.5]:
  P['young']=[a for a in P['young'] if a is not q]; P['tfern'].append([q[0],q[1],q[2],q[3],.72+.25*R6.random(),q[5]])
  for k in range(3): a=R6.random()*6.283; x,z=q[0]+np.cos(a)*1.1,q[2]+np.sin(a)*1.1; h_=float(hy(x,z)[0]); abs(h_-q[1])<1.2 and P[('bushA','bushB','fern')[k]].append([x,h_-.10,z,R6.random()*6.283,R6.uniform(.7,1.15),R6.random()])
P['ivy']=[[*q[:4],q[4]*(R6.uniform(.40,1.12) if q[2]<-30 else 1.),q[5]] for q in P['ivy']]   # 崖沿垂藤长短不一
for t_ in('lupin','foxg','goldr','flP','flO'): P[t_]=[q for q in P[t_] if min(np.hypot(q[0]-x,q[2]-z) for x,z in((-4.52,22.62),(4.33,-1.51),(-4.42,5.52),(-5.2,-39.),(9.,-85.1)))>2.3]   # 松鼠上下的那几棵树脚下不长高花
for t_ in('grass','grassT','fern','hosta','clov','flW','flB','flO','flC'): P[t_]=[q for q in P[t_] if np.hypot(q[0]-7.4,q[2]+85.15)>.95]   # 鹿林那只松鼠上下树的地方
# 桥底贴在陡壁上的花丛、缺了底的小石头不要；桥头两边几棵树收小一点，从高处看得到桥头
for t_ in('bushA','bushB','hydr','fern','rock0','rock1','rock3'): P[t_]=[q for q in P[t_] if not(-5<q[0]<4.5 and -70.5<q[2]<-67 and q[1]<-3)]
for x,z,k_ in((11.,-39.5,.74),(11.9,-42.6,.78),(11.3,-46.8,.88),(-11.5,-40.,.84),(-8.,-33.7,.88),(-11.5,-43.3,.95),(-12.1,-47.4,1.0)):
  P['broad']=[[*q[:4],k_,q[5]] if np.hypot(q[0]-x,q[2]-z)<.6 else q for q in P['broad']]
for x,z,s_,t_ in((7.2,-51.05,.75,'bushB'),(6.6,-51.15,.75,'bushA'),(6.9,-50.65,1.0,'fern'),(7.6,-51.35,.8,'bushA'),(6.2,-50.9,.9,'fern'),(7.4,-50.4,.9,'fern')): P[t_].append([x,float(hy(x,z)[0])-.10,z,R6.random()*6.28,s_,R6.random()])   # 南岸崖沿镜头跟前那一小条光地盖上
# 瀑布上面那截小溪：两岸石头、水口两块分水石
for x,z,s_,k in((-22.35,-78.3,.85,0),(-19.7,-78.0,.75,1),(-22.1,-79.7,.60,3),(-19.9,-79.6,.55,0),(-21.75,-76.7,.50,1),(-20.35,-76.6,.46,3),(-22.55,-71.6,.55,3),(-19.5,-71.4,.60,1)): P[f'rock{k}'].append([x,(max(float(hy(x,z)[0]),.6) if z<-70 else -4.85)-.12,z,R5.random()*6.28,s_,R5.random()])
for t_ in P:
  if t_ not in SKIP and len(P[t_]): P[t_]=[q for q in P[t_] if not(abs(q[0]+21)<1.05 and -81.2<q[2]<-70)]
# 草顺着一个方向长：每片地有自己的风向，稍微打散
_w1=lambda x,z:1.1+.9*np.sin(x*.11+z*.07)+.6*np.sin(z*.17-x*.05)
for t_ in('grass','grassT'): P[t_]=[[*q[:3],float(-_w1(q[0],q[2])+R5.normal(0,1.05)),*q[4:]] for q in P[t_]]
for k_ in [k for k in P if not len(P[k])]: P.pop(k_)   # 过滤空了的种类不写进布点文件
P.pop('pamp',None)   # 芒草远看只剩几根浅色秃杆，像插着的筷子
for i,q in enumerate(P['young']):
  if np.hypot(q[0]-5.5,q[2]+87.5)<.6: P['young'].pop(i); P['birch'].append([*q[:4],1.05,q[5]]); break   # 鹿旁边那棵圆球树换成白桦，不压住后面的石头
# ---- 地面上色（tint 图：草地上乘在草色上，路面上乘在土色上）+ 路面浮雕（只进法线，不改地形网格）----
fr=lambda q:(lambda a:a/a.std())(gf(E.noise1,q)); n1_,n3_,n9_,n30=fr(1.2),fr(3.2),fr(9.),fr(30.); mx=lambda a,b,t:a+(np.asarray(b,np.float32)-a)*t[...,None]
co=E.T['col'].astype(np.float32).copy()
co*=mx(mx(np.ones((N,N,3),np.float32),(1.12,1.01,.78),ss(.15,1.1,n30)),(.80,.98,.94),ss(-.10,-1.1,n30))      # 大块冷暖：一片偏金、一片偏青
co*=mx(np.ones((N,N,3),np.float32),(.86,.90,.88),ss(.1,1.2,-n9_)*.8)
lit_=back*ss(1.2,3.,dw)*ss(-.55,.65,.62*n9_+.50*n3_+.38*n1_); co=mx(co,(1.16,.80,.52),lit_*.62)                   # 林下落叶：碎边的暖褐，仍旧是草皮的质感
dp=-pdm; pm=ss(.16,-.10,pdm)*(1-wr); so=mx(np.ones((N,N,3),np.float32),(.80,.80,.84),ss(.62,.02,dp+.10*n3_)); so=mx(so,(1.14,1.07,.94),ss(.55,1.15,dp+.16*n3_)*.85*np.where(ZZ<-70,.25,1.))  # 路：中间踩亮，两边潮暗
so=mx(so,(.92,.62,.38),ss(.25,.95,.70*n9_+.55*n1_+.25*n3_)*ss(1.6,.4,dp)*.85); so=mx(so,(.86,.90,.96),ss(.55,1.3,-n9_)*.55); co=mx(co,so,pm)
rut=np.exp(-((dp-.62-.07*n9_)/.17)**2)*ss(-.9,.3,n9_)*(dp>.1); H0=E.H; so=mx(so,(.74,.72,.70),rut*.55); co=mx(co,so,pm); E.H=H0+pm*(-.085*rut+.022*n3_+.009*n1_)
fd_=np.ones((N,N),np.float32)   # 路上每块石头脚边一圈潮暗的土：石头是半埋在土里的，不是摆上去的
for x,y,z,yw,a,b in M['trail']:
  if at(pdm,x,z)>.4: continue
  hi_=y-float(hy(x,z)[0])>.105; r_=(a*.62 if hi_ else (a+b)/2*.60)+.10; k_=int(np.ceil((r_+.25)/C)); jj,ii=int((z-Z0)/C),int((x-X0)/C)
  if not(k_<jj<N-k_ and k_<ii<N-k_): continue
  w_=np.s_[jj-k_:jj+k_+1,ii-k_:ii+k_+1]; fd_[w_]=np.minimum(fd_[w_],1-(.26 if hi_ else .20)*ss(r_+.20,r_-.04,np.hypot(XX[w_]-x,ZZ[w_]-z)))
co=co*(fd_[...,None]**np.array([.92,1.,1.04],np.float32))
for t_ in('maple','tfern','hydr','berry','hosta','mapleF','elder','oak','broad','birch','young','willow','pine','oakF','pineF','bushA','bushB','stump','mlog','fern'): P.setdefault(t_,[])   # 最后再算一遍脚下的阴影：前面删掉的草木不留影子
ao=E.shade([('maple',4.9,.40),('tfern',1.9,.36),('hydr',.78,.5),('berry',.78,.5),('hosta',.5,.22),('mapleF',3.6,.5),('elder',6.0,.34),('oak',4.9,.42),('broad',4.9,.42),('birch',2.3,.30),('young',2.3,.30),('willow',3.4,.36),('pine',1.8,.42),('oakF',3.6,.5),('pineF',2.2,.55),('bushA',.78,.5),('bushB',.7,.45),*[(f'{t_}',.95,.62) for t_ in('big0','big1','big2','big3','big4','rock0','rock1','rock3') if t_ in P],('stump',.62,.55),('mlog',1.,.5),('fern',.5,.22)],[(x,z,1.5*s,.45) for x,z,s in BIG]+[(q[0],q[2],.56,.24) for q in M['pave']]+[(q[0],q[2],.62,.16) if q[1]-float(hy(q[0],q[2])[0])>.105 else (q[0],q[2],.55,.26) for q in M['trail']]+[(0,-30,1.25,.42),(-4.6,-42.2,1.15,.55)]+[(sx*k,15.6,.9,.32) for sx in(-1,1) for k in(2.9,3.9,4.9)])
for k_ in [k for k in P if not len(P[k])]: P.pop(k_)
_T=E.T; E.T=dict(H=_T['H'],dw=_T['dw'],pd=_T['pd'],rap=(_T['rap']*np.clip(.18+.95*ss(3.4,.4,-_T['sd']),0,1)*ss(-.5,.9,n9_+.5*n30)).astype(np.float32),sd=_T['sd'],inw=_T['inw'],slope=_T['slope'],col=np.clip(co,0,1.98)); ws=np.maximum(ws,(.04+.50*ss(.35,1.5,.55*n9_+.55*n3_+.45*n1_)+.34*ss(.36,.10,dp)*ss(-.2,1.,n3_+.4*n1_))*pm); E.flow(river,level=-11.,still_level=-11.); E.maps(ao,ws,wr,wp); E.H=H0+.020*np.where(inw|(dw<.4),1,0)*ss(2.2,.6,pdm); E.fine=ss(1.8,.2,pdm)*(dw<1); E.mesh(bed=(sd<-.7)&(u_>0)); E.write()
