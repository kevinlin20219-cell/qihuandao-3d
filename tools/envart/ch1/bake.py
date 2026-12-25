#!/usr/bin/env python3
"""第一章布点 + 烘焙。先跑 ../tiles.py ../veg.py（只需一次）、terrain.py、veg1.py。这一版细做 z>-16（入口 → 林间空地），后面只是粗铺。"""
import numpy as np, os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..')); from lib_bake import *
OUT=os.environ.get('OUT','/home/claude/w_ch1')
# 玩法点四周留空：踏石、石门、材料、藤门脚印
KEEP=[(-1.7,18.2,.95),(1.7,18.2,.95),(0,15.2,2.6),(-24.2,-7.2,1.1),(1.2,-16.2,.9),(0,-13.5,1.7),(0,-15.2,2.2),(-5,-46,1.6),(5,-46,1.6),(2.6,-48.6,1.2),(-6.5,-40,1.2),(0,-30,2.4),(-4.2,-81.5,1.2),(4.2,-81.5,1.2),(0,-86,3),(-1.5,-82.9,1),(-3.3,-90.1,1)]
BIG=[(-3.73,10.6,1.),(3.9,10.81,1.),(-5.6,17.,1.02),(5.4,17.4,1.02),(-4.52,22.62,1.02),(4.72,23.2,1.02),(-4.42,5.52,.74),(4.52,5.78,.74),(-4.14,-1.79,.74),(4.33,-1.51,.74)]   # 和碰撞圆柱同一个位置
SMALL=[(-6.95,-2.5,'oak',.72),(-15.6,-13.5,'oak',.72),(-23.3,-2.5,'oak',.78),(6.85,-13.5,'oak',.72),(15.62,-2.5,'oak',.72),(23.45,-13.5,'oak',.8),(-10.2,-2.1,'birch',1.25),(-21.54,-1.94,'birch',1.3),(-9.68,-15.4,'birch',1.3),(-19.06,-15.4,'birch',1.25),(9.43,-15.4,'birch',1.2),(18.86,-15.4,'birch',1.2),(10.63,-1.9,'birch',1.2),(21.35,-2.19,'birch',1.25),(-8.79,-13.5,'birch',.9),(8.92,-13.5,'birch',.9),(7.2,-2.5,'birch',.9),(-16.48,-13.5,'birch',.85),(16.48,-13.5,'birch',.85),(-24.06,-13.5,'birch',.85),(24.16,-13.5,'birch',.85)]
E=Bake(OUT,KEEP+[(x,z,1.5*s) for x,z,s in BIG],7); T,M,H,N,C,S,X0,Z0,P,R=E.T,E.M,E.H,E.N,E.C,E.S,E.X0,E.Z0,E.P,E.R; at,hy,ok,add,scatter=E.at,E.hy,E.ok,E.add,E.scatter
dw,din,wp,wr,ws,slope,inw,glade,gorge,pdm=[T[k] for k in('dw','din','wp','wr','ws','slope','inw','glade','gorge','pdm')]; XX,ZZ=E.XX,E.ZZ
E.noise1=cv2.resize(gf(R.normal(0,1,(420,420)),2.2),(N,N),interpolation=cv2.INTER_CUBIC); E.noise1/=E.noise1.std()*1.6
rk=np.load(OUT+'/rocks.npz'); path=np.maximum(ss(.7,.15,pdm),ss(1.95,1.65,np.abs(E.XX))*((E.ZZ>9.5)&(E.ZZ<34))*.96); seg=(ZZ>-16)*1.
def put(t,x,y,z,sz,yaw=None): P.setdefault(t,[]).append([x,y,z,R.random()*6.283 if yaw is None else yaw,sz,R.random()])
# ---- 古树、小树 ----
for x,z,s in BIG: put('elder',x,float(hy(x,z)[0])-.02,z,s)
for x,z,t,s in SMALL: add(t,x,z,s,dy=-.1)
# ---- 石头：大小、顶高跟碰撞一致（中心 x,z、宽、深、顶）----
def rock_as(k,x,z,w,top,yaw=None,sink=0.):
  p=rk[f'{k}_p']; s=w/2/np.hypot(p[:,0],p[:,2]).max()*1.10; put(f'rock{k}',x,min(top-p[:,1].max()*s,float(hy(x,z)[0])-.02)-sink,z,s,yaw)
for i,(x,z,w,top) in enumerate([(12.96,-18.32,3.,1.03),(-12.95,-18.33,2.9,1.),(-16.6,-17.5,2.1,.82),(16.6,-17.3,2.4,1.),(19.2,-17.0,2.8,1.15),(-19.1,-17.,2.6,1.1),(-17.76,-13.18,3.2,1.5),(17.94,-13.1,2.6,1.09),(18.14,-3.57,2.9,1.03),(-18.3,-3.68,2.4,.76),(-18.11,1.72,2.6,1.14),(18.02,2.28,2.7,1.05),(17.79,7.49,3.1,1.3),(-17.8,8.08,2.6,.96),(-17.94,13.23,2.6,1.15),(18.37,13.16,2.2,.76),(17.,17.3,2.6,.9),(19.4,16.6,2.8,1.06),(-19.3,16.8,2.8,1.1),(-16.9,17.6,2.8,1.2),(12.8,17.97,3.2,1.26),(-12.6,18.44,2.5,.8),(-5.3,18.6,2.6,.95),(-28.1,-9.4,2.2,1.0),(-28.2,-7.2,2.4,.9)]): rock_as(i*2%5 if i!=6 else 0,x,z,w,top)
for x,z,w,t in((-7.6,-11.9,1.3,.7),(-6.3,-11.4,1.5,.85),(-4.9,-11.5,1.2,.6),(-3.7,-11.9,1.0,.5),(3.9,-12.3,1.1,.55),(5.1,-12.0,1.5,.75),(6.5,-12.4,1.2,.65)): rock_as(int(R.integers(5)),x,z,w,t)
def hang(rowk,row,n,ymin,ymax,front):
  """在石头朝外的面上挂藤"""
  p,nn=rk[f'{rowk}_p'],rk[f'{rowk}_n']; c,s=np.cos(row[3]),np.sin(row[3]); W=np.stack([row[0]+(p[:,0]*c+p[:,2]*s)*row[4],row[1]+p[:,1]*row[4],row[2]+(-p[:,0]*s+p[:,2]*c)*row[4]],1); Q=np.stack([nn[:,0]*c+nn[:,2]*s,nn[:,1],-nn[:,0]*s+nn[:,2]*c],1)
  m=np.where((W[:,1]>ymin)&(W[:,1]<ymax)&((Q[:,[0,2]]@np.array(front))>.25))[0]; got=[]
  for i in R.permutation(m):
    if len(got)>=n: break
    if any(np.hypot(*(W[i]-W[j])[[0,2]])<.75 for j in got): continue
    got.append(i); d=nn[i]; put('ivy',W[i,0]+Q[i,0]*.10,W[i,1]+.05,W[i,2]+Q[i,2]*.10,R.uniform(.8,1.25),float(np.arctan2(Q[i,0],Q[i,2])))
# ---- 石板、踏脚石 ----
for x,y,z,yw,a,b in M['pave']: put(f'paver{int(np.argmin(np.abs(np.array([.52,.66,.82])-b/a)))}',x,y+.008,z,a*1.03,yw)
for x,y,z,yw,a,b in M['trail']: put('tstone',x,y,z,(a+b)/2*1.12,yw)
# ---- 倒木、树桩、蘑菇圈 ----
for x,z,y in((-23.6,7.4,1.3),(23.4,10.8,1.8),(13.,27.2,.9),(-12.8,28.8,-.6),(26.8,-12.6,.3),(-15.5,24.5,.8),(-23.4,-12.6,.2)): add('mlog',x,z,R.uniform(.95,1.2),y,dy=-.05)
for x,z in((12.6,20.8),(-24.5,3.5),(24.,5.),(-12.4,-17.)): add('stump',x,z,1.1)   # 倒木、树桩没有碰撞，只放在走不到的地方
for x,z,s in((-6.88,-4.37,.95),(-12.6,-4.6,.8),(15.4,-4.35,.9),(-4.9,-4.6,.62),(4.9,-4.6,.62),(-19.9,-4.6,.85),(20.2,-4.7,.85),(12.7,-4.6,.75),(8.9,-11.6,.8),(3.2,-11.5,.6),(7.2,-11.8,.7),(-8.3,-11.2,.9),(-9.43,19.2,.8),(8.75,19.3,.8),(-3.7,18.5,.7),(-16.4,-11.8,1.),(16.8,-11.8,1.),(-19.4,8.,.9),(-16.9,14.6,.8),(19.6,13.3,.9)):
  add('bushA' if R.random()<.7 else 'bushB',x,z,s*1.15,dy=-.06)   # 旧模型留下的小碰撞（小树根）：上面长一丛灌木，玩家不会撞到看不见的东西
for cx,cz,rr in((11.6,2.4,1.25),(-8.2,24.6,.95)):
  for k in range(11): a=k*.571; add('mush',cx+np.cos(a)*rr,cz+np.sin(a)*rr*.85,R.uniform(1.2,2.0))
# ---- 森林 ----
land=(dw>1.6)&(slope<1.05)&(gorge<.02); an=[('elder',5.),('oak',5.),('birch',2.8),('pine',3.2)]
nr=ss(1.6,3.,dw)*ss(30,14,dw); fa=ss(20,30,dw)
scatter('elder',16,land*ss(5,8,dw)*ss(26,16,dw)*(ZZ>-40)*(ZZ<60),.72,1.0,10,against=[('elder',9.5)])
scatter('oak',95,land*nr,.85,1.4,4.6,against=an,dy=-.12); scatter('birch',70,land*nr*ss(18,8,dw),.8,1.25,2.6,against=an,dy=-.1); scatter('pine',85,land*ss(5,14,dw)*ss(42,24,dw),.9,1.45,3.4,against=an,dy=-.15)
scatter('oakF',330,land*fa,.95,1.7,5.,against=[('oak',4),('pine',3.5)],dy=-.2); scatter('pineF',520,land*fa,.95,1.8,3.7,against=[('oakF',3.4),('oak',4),('pine',3)],dy=-.2)
# ---- 边界上的灌木丛：正好挡在看不见的墙上 ----
free=(1-path)*(gorge<.02)*(slope<1.2)
ln=[(-10.3,32.4,10.3,32.4),(-10.4,15.6,-10.4,32.2),(10.4,15.6,10.4,32.2),(5.9,15.1,10.6,15.1),(-10.6,15.1,-5.9,15.1),(10.6,15.4,21.2,15.4),(-21.2,15.4,-10.6,15.4),(-21.4,-5.4,-21.4,15.2),(21.4,-5.4,21.4,15.2),(-21.4,-15.2,-21.4,-10.6),(21.4,-15.2,21.4,-10.6),(-21,-15.4,-9.2,-15.4),(7.2,-15.4,21,-15.4),(-27,-10.8,-21.4,-10.8),(-27,-5.2,-21.4,-5.2),(21.4,-10.8,25.4,-10.8),(21.4,-5.2,25.4,-5.2),(25.5,-10.6,25.5,-5.4)]
for a,b,c,d in ln:
  L=np.hypot(c-a,d-b); n=int(L/.95)
  for i in range(n):
    t=(i+R.uniform(.2,.8))/n; x=a+(c-a)*t+R.normal(0,.16); z=b+(d-b)*t+R.normal(0,.16); u=R.random()
    if any(np.hypot(x-q[0],z-q[1])<1.35*q[2] for q in BIG): continue
    if u<.68: add('bushA',x,z,R.uniform(.95,1.65),dy=-.08)
    elif u<.86: add('bushB',x,z,R.uniform(.9,1.35),dy=-.08)
    else: add('fern',x,z,R.uniform(1.1,1.5))
for x,z in((25.3,-9.6),(25.4,-8.),(25.3,-6.5)):                                                      # 东边死路：一堆荆棘灌木
  for k in range(4): add('bushA',x+R.normal(0,.35),z+R.normal(0,.5),R.uniform(1.1,1.6),dy=-.1)
scatter('bushA',420,free*ss(.6,1.6,dw)*ss(16,5,dw),.8,1.7,1.35,dy=-.08,against=[('bushA',1.),('mlog',1.4),('stump',.9)]); scatter('bushB',120,free*ss(.5,1.4,dw)*ss(9,3,dw),.7,1.3,1.8,against=[('bushA',.9)],dy=-.08)
# 路两边：蕨、小灌木成团（离路 1.6 米以外，不挡镜头）
side=inw*seg*ss(.9,1.7,pdm)*(1-glade)
scatter('fern',150,side*(ss(3.6,1.6,pdm)+.35),.85,1.35,.8,kscale=.8,against=[('bushA',.7)]); scatter('fern',620,(~inw)*free*ss(30,3,dw),.85,1.45,.8,against=[('bushA',.6)])
scatter('bushA',30,side*ss(1.8,3.,pdm),.5,.9,1.6,dy=-.06,against=[('fern',.6)]); scatter('bushB',22,side*ss(1.6,2.6,pdm)+.5*glade*inw*ss(2.2,.6,din),.55,.9,1.8,dy=-.06,against=[('bushA',.9),('fern',.6)])
# ---- 花 ----
gr=(1-wp*.85)*(1-path)*(1-wr)*(slope<.8)*(dw<6)*seg
fm=(gr>.5)&(glade>.3); fs=(gr>.35)&(glade<.4)&(pdm>.5)
for t,n,c in(('flW',150,9),('flY',240,11),('flP',230,10),('flB',230,10)): scatter(t,n,E.patches(c,2.1,fm)**1.2*gr,.8,1.25,.32,kscale=.7)
for t,n,c in(('flW',150,12),('flP',110,9),('flB',120,9)): scatter(t,n,E.patches(c,1.0,fs)**1.4*gr,.85,1.25,.22,kscale=.7)
# ---- 草 ----
gsc=lambda x,z:float(.74+.42*at(glade,x,z)+.28*np.clip(at(dw,x,z)/3,0,1))
gw=(1-path)*(1-wr)*(slope<1.3)*(np.where(inw,1.,ss(17,3,dw)*.8))*(.22+.78*glade+.25*(1-wp))*(1-.55*wp*(1-glade))*(ZZ>-24)*(ZZ<46)
clump=ss(.34,.62,.5+.5*E.noise1); gw=gw*np.where(glade>.5,1.,clump); gw=np.where(gw<.10,0,gw)   # 树荫下的草一丛一丛长，不要稀稀拉拉的单根
scatter('grass',33000,gw,.75,1.3,.165,kscale=.6,sfun=gsc)
scatter('grass',7000,(1-path)*(gorge<.02)*(ZZ<=-24)*(dw<8)*(1-.6*wp),.8,1.3,.3,kscale=.6)
scatter('grassT',2100,gw*(.35*(1-glade)+1.1*ss(.2,-.1,np.abs(glade-.45)-.25)+.7*ss(.1,1.,dw)),.7,1.25,.5,kscale=.95)
scatter('mush',85,(pdm>.75)*(1-glade)*(dw<5)*seg*(slope<.6),.8,1.4,1.4)
scatter('pebb',60,1.*(wp>.45)*(np.abs(pdm)<.5)*seg*(dw<3),.5,.95,1.1,kscale=.6)
# ---- 脚边长草 ----
for t_,r_ in(('elder',1.30),('oak',.62),('birch',.3),('pine',.4),('stump',.62),('mlog',0.)):
  for q in P.get(t_,[]):
    if at(dw,q[0],q[2])>12 or q[1]>2: continue
    if t_=='mlog':
      for k in range(12): u=R.uniform(-1.7,1.7); w=R.choice([-1,1])*R.uniform(.28,.42); add('grassT',q[0]+np.cos(q[3])*u+np.sin(q[3])*w,q[2]-np.sin(q[3])*u+np.cos(q[3])*w,R.uniform(.45,.75))
    else:
      for k in range(int(4+r_*12)): 
        a=R.random()*6.28; d=r_*q[4]*R.uniform(.9,1.3); x,z=q[0]+np.cos(a)*d,q[2]+np.sin(a)*d
        if at(pdm,x,z)>.15: add('grassT' if R.random()<.75 or t_!='elder' else 'fern',x,z,R.uniform(.5,.9))
for k in range(5):
  for q in list(P.get(f'rock{k}',[])):
    if q[4]<.6 or at(dw,q[0],q[2])>3: continue
    for _ in range(int(7*q[4])):
      a=R.random()*6.28; d=q[4]*R.uniform(.8,1.12); x,z=q[0]+np.cos(a)*d,q[2]+np.sin(a)*d
      if at(pdm,x,z)>.1: add('grassT' if R.random()<.8 else 'fern',x,z,R.uniform(.6,1.05))
E.ground_rocks()
# 藤门两边的两块大石头（放在 ground_rocks 之后：它们本来就埋一截，不用再下沉）；西边那块上长着一棵树（老地标）
def on_rock(k,row,x,z):
  p=rk[f'{k}_p']; c,s=np.cos(row[3]),np.sin(row[3]); X_=row[0]+(p[:,0]*c+p[:,2]*s)*row[4]; Z_=row[2]+(-p[:,0]*s+p[:,2]*c)*row[4]; m=np.hypot(X_-x,Z_-z)<.6; return row[1]+float(np.percentile(p[m,1],80))*row[4]
put('rock0',-5.75,-.30,-14.1,3.30,2.2); put('rock4',4.85,-.22,-13.9,1.72,1.1); A_,B_=P['rock0'][-1],P['rock4'][-1]
hang(0,A_,6,2.0,3.3,(0,1)); hang(4,B_,3,1.2,2.0,(0,1)); ty=on_rock(0,A_,-5.6,-14.5); put('elder',-5.6,ty-.10,-14.5,.44,1.); print('石头上的树 y',round(ty,2))
ao=E.shade([('elder',6.0,.34),('oak',4.9,.42),('birch',2.3,.30),('pine',1.8,.42),('oakF',3.6,.5),('pineF',2.2,.55),('bushA',.78,.5),('bushB',.7,.45),*[(f'rock{k}',.9,.5) for k in range(5)],('stump',.62,.55),('mlog',1.,.5),('fern',.5,.22)],[(x,z,1.5*s,.45) for x,z,s in BIG]+[(q[0],q[2],.62,.42) for q in M['pave']]+[(sx*k,15.6,.9,.32) for sx in(-1,1) for k in(2.9,3.9,4.9)])
E.maps(ao,ws,wr,wp); E.mesh(); E.write()
