#!/usr/bin/env python3
"""第四章布点 + 烘焙。先跑 ch4/tiles4.py、terrain.py、models4.py；读 $OUT/terrain.npz，写 place.bin、terrain.bin、nao/splat/tint.png、flow.bin。工具在 ../lib_bake.py"""
import json, numpy as np, os, sys
sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),os.path.dirname(os.path.abspath(__file__))]; from lib_bake import *; from plan4 import PLANTERS,POTS
OUT=os.environ.get('OUT','/home/claude/w4')
FLW=[(4,39),(-7,-5),(-2,-6)]
KEEP=[(0,45,1.2),*[(a,b,1.6) for a,b in FLW],(9,9.6,1.5),(-10.3,6,.9),(2,8,1.5),(9,.2,1.1),(12.6,-2.2,1.6),(3,-1,1.9),(6.2,14.7,3.3)]
E=Bake(OUT,KEEP,61); T,H,N,C,S,X0,Z0,P,R=E.T,E.H,E.N,E.C,E.S,E.X0,E.Z0,E.P,E.R; at,add,scatter=E.at,E.add,E.scatter; XX,ZZ=E.XX,E.ZZ
dw,wp,ws,slope,inw,din,up,du,rD,dp,gard,path=[T[k] for k in('dw','wp','ws','slope','inw','din','up','du','rD','dp','gard','path')]
own=lambda t,x,z,y=0.,yaw=0.,s=1.,rd=None: P.setdefault(t,[]).append([x,y,z,yaw,s,R.random() if rd is None else rd])
for t in('dome4','hall4','walls4','bridge4','deck4','floor4'): own(t,0,0)
domeY=lambda x,z:7+10.5*np.sqrt(max(0,1-((x+5.2)**2+(z-3)**2)/29.5**2))
FACE=lambda nx,nz:float(np.arctan2(nx,nz))
# ---- 花坛、盆栽 ----
def fill(x0,x1,z0,z1,big):
  w,d=x1-x0,z1-z0; L=max(w,d); n=max(1,int(L/2.2))
  for i in range(n): u=(i+.5)/n; x,z=(x0+w*u,(z0+z1)/2) if w>d else ((x0+x1)/2,z0+d*u); own(big[i%len(big)],x+R.normal(0,.12),z+R.normal(0,.12),.42,R.random()*6,R.uniform(.72,.95))
  for i in range(int(L*2.6)): x,z=R.uniform(x0+.35,x1-.35),R.uniform(z0+.35,z1-.35); own(['hibR','monst','fern','hibP','bushB','hibO','monst_b','flP','flW'][int(R.integers(9))],x,z,.42,R.random()*6,R.uniform(.42,.72))
for q,big in zip(PLANTERS,(['banan','palm_b'],['tfern_b','hibO'],['banan_b','tfern_b','hibR'],['tfern_b','banan_b'],['palm_b','banan_b'],['tfern_b','hibP','tfern_b'],['tfern_b','hibR','banan_b'])): fill(*q,big)
for t,x,z in POTS: own(t,x,z,0,{'barrow4':1.1,'sacks4':-np.pi/2}.get(t,R.random()*6),1.)
own('can4',-7.6,39.1,0,2.2); own('can4',4.0,28.3,0,1.); own('spout4',-9.75,43.5,0,np.pi/2)
# ---- 前院：两边修剪过的绿篱（正好是看不见的墙）、花门、外面的树 ----
def hedge(x0,z0,x1,z1):
  L=np.hypot(x1-x0,z1-z0); n=int(L/.62); d=np.array([x1-x0,z1-z0])/L
  for i in range(n+1):
    for o,y,s in((-.32,.0,1.36),(.32,.0,1.36),(0,.54,1.26)): x,z=x0+d[0]*L*i/n-d[1]*o,z0+d[1]*L*i/n+d[0]*o; q_=('bushB' if R.random()<.18 else 'bushA',x+R.normal(0,.04),z+R.normal(0,.04),y,R.random()*6,s*R.uniform(.92,1.08)); (own(*q_) if (i+(o>0)*2+(y>0)*3)%6 else None)   # 每六丛省一丛，丛子大一点补上
for x,z,s in((9.7,36.75,1.25),(10.5,36.6,1.35),(8.9,36.6,1.0),(-9.7,36.75,1.25),(-10.5,36.6,1.35)): own('bushA',x,z,0,x*1.7,s)       # 门厅侧翼玻璃框的尽头用灌木收住
hedge(-10.75,36.9,-10.75,53.3); hedge(10.75,36.9,10.75,53.3); hedge(-10.6,53.45,-3.1,53.45); hedge(3.1,53.45,10.6,53.45); own('gate',0,53.5,0,0,1.)
for x in(-3.6,3.6): own('lamp',x,46.6,0,3.14 if x<0 else 0)
for x0,x1 in((-9.8,-5.9),(5.9,9.8)):
  for k in range(16): x=R.uniform(x0,x1); own(['hibR','flW','hibO','flP','hibP','flB','monst'][k%7],x,36.45+R.uniform(0,.55),0,R.random()*6,R.uniform(.5,.95))
  own('ivyw_b',(x0+x1)/2,36.2,0,0,1.1)
for t,x,z,s in [('oak',-24.0,38.0,1.25),('oak',16.2,45.5,1.3),('oak',-16.4,55.6,1.05),('oak',23.5,57.0,1.05),('cherry',-17.8,47.6,1.0),('cherry',15.4,38.6,.85),('cherry',15.6,49.0,.72),('oak',-10.6,63.6,.9),('oak',27.0,68.0,.95),('oak',39.5,21.0,1.1),('oak',36.5,-1.5,1.2),('cherry',34.4,7.2,.8)]: add(t,x,z,s,dy=-.12)
# ---- 温室里：西边蕨庭、南北东三块苗圃 ----
J=(rD<28.2)&(~inw)&(dw>.55)&(~up); low=J&(du<3.4); tall=J&(du>3.2)&(dw>1.7); inst=[('palm',2.6),('banan',2.2),('tfern',1.7),('oak',4)]
add('oak',-23.6,-7.2,1.5,.7,dy=-.1);                                     # 顶破穹顶的大树：树冠从西边的破洞冒出去
add('oak',20.2,17.6,.86,1.2,dy=-.1); add('oak',-27.0,18.5,1.0,2.2,dy=-.1); add('oak',18.8,-10.2,.92,.2,dy=-.1)
scatter('palm',12,tall*1.*(rD<26.5),.95,1.2,4.6,against=inst); scatter('palm_b',9,tall*1.*(rD<27),.9,1.1,3.6,against=inst+[('palm',3.2)]); scatter('banan',18,(J&(du>2.7)&(dw>1.2)&(rD<27.4))*np.where(XX<-17,.35,1.),.8,1.1,2.6,against=inst+[('palm_b',2.)])
scatter('tfern',16,(J&(XX<-17.5)&(du>1.9)&(du<9))*1.,1.25,1.7,2.4,against=[('banan',1.8),('palm',1.4),('oak',1.8)]); scatter('tfern',44,(J&(dw>.9)&(du>1.6))*1.,.85,1.2,2.1,against=[('banan',1.8),('palm',1.4),('oak',1.8),('willow',1.8)]); scatter('tfern_b',26,(J&(du>.6)&(dw>.7))*1.,.8,1.2,1.7,against=[('banan',1.4),('tfern',1.6)]); scatter('banan_b',10,(low&(du>2.0)&(dw>.9)&(XX>-17))*1.,.7,.95,2.2,against=[('banan',1.8),('tfern',1.5),('tfern_b',1.3)])
ag=[('oak',.9),('palm',.5),('banan',.6),('tfern',.6),('willow',.9)]
scatter('monst',120,J*(ss(5,.5,np.minimum(dw,du))+.25),.7,1.35,1.05,against=ag); scatter('monst_b',60,J*1.,.8,1.3,1.4,against=ag+[('monst',.8)])
for t,n_ in(('hibR',34),('hibO',26),('hibP',30),('bushB',30)): scatter(t,n_,J*(ss(4,.4,np.minimum(dw,du))+.15),.75,1.25,1.3,against=ag+[(q,.9) for q in('hibR','hibO','hibP','monst') if q!=t])
scatter('fern',220,(J|(up&(rD<28)&~inw))*(1.+1.2*up),.7,1.35,.7,against=ag); scatter('bushA',70,J*1.,.8,1.35,1.2,against=ag+[('monst',.7)])
scatter('mush',40,((up|J)&(dw>.4))*1.,1.,2.,1.2)
for k in range(5): scatter(f'rock{k}',9,(J&(dw>1))*1.,.35,.9,2.2,dy=-.16,against=ag)
# 穹顶上垂下来的藤：沿着主肋挂，花圃上方不低于 5 米，栈桥上方不低于 6.6 米；靠近圆墙的更密
n=0; HG=[]
from arch4 import HOLES
for x0,z0,R_ in HOLES:                                                    # 破洞口上：外面的粗藤一大把一大把灌进来
  m_=int(R_*1.9)
  for j in range(m_):
    a=j/m_*6.283+R.normal(0,.10); x,z=x0+np.cos(a)*R_*1.0,z0+np.sin(a)*R_*1.0
    if np.hypot(x+5.2,z-3)>28.6 or np.hypot(x+12.6,z-23)<13.5: continue                                # 门厅楼梯口往里看的那条视线上不挂
    y=domeY(x,z)-.05; need=6.7 if at(du,x,z)<1.4 else 5.4 if at(inw,x,z) else 2.0; s_=min(R.uniform(1.0,2.5) if j%3 else R.uniform(2.0,3.0),(y-need)/3.6)
    if s_>.45: own(['hang_c','hang'][j%2],x,z,y,a+1.57,s_); HG.append((x,z))
while n<32:
  k=int(R.integers(24)); a=k*np.pi/12+R.normal(0,.012); r_=29.5*np.cos(R.uniform(.03,.92)**1.15*np.pi/2*.9025); x,z=-5.2+np.cos(a)*r_,3+np.sin(a)*r_; y=domeY(x,z)-.12; s_=R.uniform(.9,1.9)
  if np.hypot(x+12.6,z-23)<13.5 or np.hypot(x+10.6,z-7)<6.3 or np.hypot(x+22.8,z+6.6)<6.0 or np.hypot(x-9.5,z-15)<3.4 or (abs(x)<5.8 and z>24) or any(np.hypot(x-p,z-q)<1.5 for p,q in HG): continue
  need=6.7 if at(du,x,z)<1.4 else 5.2 if at(inw,x,z) else 2.2; s_=min(s_,(y-need)/3.6)
  if s_<.5: continue
  own(['hang','hang_c','hang_b'][n%3],x,z,y,FACE(np.cos(a),np.sin(a))+(0 if n%2 else 1.57),s_*(.85 if n%3==1 else 1)); HG.append((x,z)); n+=1
for k in range(48):                                                       # 圆墙檐口下的一圈花藤
  a=(k+.5)*np.pi/24; x,z=-5.2+np.cos(a)*29.15,3+np.sin(a)*29.15
  if (abs(x)<6.2 and z>20) or R.random()<.34: continue
  own('garl',x,z,6.85,FACE(np.cos(a),np.sin(a)),1.0)
for _q in P['garl']: _q[1]+=.45 if 12<_q[0]<16 and -21<_q[2]<-17 else 0       # 出口拱门底下那条花藤抬高，不垂到镜头跟前
for z in(27,31,35): own('garl',4.95,z,2.95,1.57,.5) ; own('garl',-4.95,z,2.95,1.57,.5) if z>30 else None
for x0,z0,x1,z1 in((-11.1,-9,-11.1,24),(-11.1,24.1,14,24.1),(-11,-9.1,14,-9.1),(14.1,9,14.1,24)):
  L=np.hypot(x1-x0,z1-z0); n=int(L/2)
  for i in range(n):
    if R.random()<.80: own('garl',x0+(x1-x0)*(i+.5)/n,z0+(z1-z0)*(i+.5)/n,2.78,0 if z0==z1 else 1.57,.5)
for z in np.arange(-10.5,18,1.7): own('hang_b',-13.93,z+R.normal(0,.3),2.92,1.57,R.uniform(.45,.85))
for x in np.arange(-12.6,7.6,1.9): own('hang_b',x+R.normal(0,.3),-11.93,2.92,0,R.uniform(.4,.8))
for z in np.arange(19,30,2.1): own('hang_b',-10.93,z,2.9,1.57,R.uniform(.4,.7)) if not 26<z<30 else None
for x in np.arange(15,24,1.5):
  for u in(-1,1): own('hang_b',x+R.normal(0,.3),2+u*R.uniform(1.6,5.4),3.9,R.random()*6,R.uniform(.28,.46))
for x,z in((2.9,31.0),(-2.9,33.4)): own('basket',x,z,6.9,R.random()*6,1.25)
LS={}
for x,z,y,s in((-2.3,29.6,8.0,1.4),(2.3,32.6,8.0,1.4),(17.43,-.6,3.88,1.05),(21,2,4.62,1.05),(15.0,-18.0,8.2,1.5)): own('lant4',x,z,y,.4,s); LS[(round(x,1),round(z,1))]=s
for x,z,y in((9.5,6.,8.4),): own('basket',x,z,y,R.random()*6,1.4)
# 贴墙的藤：花圃四面墙里外都有，留出门和水阀
def ivy(x0,z0,x1,z1,nx,nz,step=1.7,p=.68,s=(.55,1.2),y=0.):
  L=np.hypot(x1-x0,z1-z0); n=int(L/step)
  for i in range(n):
    if R.random()>p: continue
    u=(i+R.uniform(.2,.8))/n; own('ivyw_b' if R.random()<.4 else 'ivyw',x0+(x1-x0)*u+nx*.16,z0+(z1-z0)*u+nz*.16,y,FACE(nx,nz),R.uniform(*s))
for q in((-11.1,-9,-11.1,24,1,0),(-11.1,24,-11.1,-9,-1,0),(-11,24.1,14,24.1,0,-1),(-11,24.1,-5,24.1,0,1),(-11,-9.1,14,-9.1,0,1),(-11,-9.1,14,-9.1,0,-1),(14.1,-9,14.1,-4.5,-1,0),(14.1,8.6,14.1,24,-1,0),(14.1,9,14.1,24,1,0),(14.6,8.1,24,8.1,0,1),(14.6,-4.1,24,-4.1,0,-1),(24.1,-4,24.1,8,1,0),(5.1,26.5,5.1,36,1,0),(-5.1,30.2,-5.1,36,-1,0)): ivy(*q)
for q in((-4.4,36.3,-2.4,36.3,0,1),(2.4,36.3,4.6,36.3,0,1),(-9.8,36.2,-5.6,36.2,0,1),(5.6,36.2,9.8,36.2,0,1)): ivy(*q,step=1.1,p=.8)
own('wvine',0,0)                                                          # 穹顶圆墙里外的爬藤
for k in range(16):                                                       # 细铁柱上的藤
  a=k*np.pi/8+.2; x,z=-5.2+np.cos(a)*20.5,3+np.sin(a)*20.5
  if any(x0-.7<x<x1+.7 and z0-.7<z<z1+.7 for x0,x1,z0,z1 in((-5.4,5.4,25,37),(-17,-11,18,30),(-17,-14,-12,18),(-17,8,-24,-12),(-11,14,-9,24),(14,24,-4,8),(-11,-5,26,30),(8,18,-21,-15))): continue
  own('vcol',x,z,0,R.random()*6,R.uniform(1.1,1.7))
# 外面往穹顶上爬的藤：一大片一大片，正面两侧、顶上也有
own('dvine',0,0)
for x,z,s_ in((22.6,.6,1.5),(15.2,-.4,1.3),(17.6,-1.9,1.2),(21.2,3.4,1.4),(16.2,5.8,1.5),(18.6,1.2,1.0)): own('straw4',x,z,.03,R.random()*6,s_)
# 北平台上的家什（碰撞在 POTS_UP）
from plan4 import POTS_UP,FLOWERS4
for t,x,z,y in POTS_UP: own(t,x,z,3.0,y,1.)
# 栈桥板子上零星的草、花盆
for x,z in((-16.4,28.9),(-11.7,20.2),(-16.4,-11.0),(6.9,-12.9)): own('potC' if R.random()<.5 else 'potA',x,z,3.0,R.random()*6,.85)
for k in range(70):
  q=R.random(); x,z=(-17+R.random()*3,-12+R.random()*30) if q<.35 else (-17+R.random()*6,18+R.random()*12) if q<.5 else (-17+R.random()*25,-24+R.random()*12); e=min(abs(x+17),abs(x+14) if z>-12 and z<18 else 9,abs(z+24),abs(z-30),abs(z+12) if x>-14 else 9)
  if e<.7: own('grassT' if k%2 else 'clump',x,z,2.99,R.random()*6,R.uniform(.35,.65)) if k%2 else own('fern',x,z,2.99,R.random()*6,R.uniform(.3,.55))
# ---- 各区自己的样子：西边蕨庭 = 猪笼草、倒木、蘑菇；门厅和前院 = 三角梅；东边 = 彩叶、仙人掌（在花盆里）----
for k in range(13):                                                       # 猪笼草吊在西边的细铁柱和大树下
  a=R.uniform(2.3,4.1); r_=R.uniform(15,24); x,z=-5.2+np.cos(a)*r_,3+np.sin(a)*r_
  if at(du,x,z)<1.3 or at(inw,x,z): continue
  own('pitch',x,z,R.uniform(3.6,5.2),R.random()*6,R.uniform(1.2,1.7))
for x,z,s_ in((-19.6,8.6,1.6),(-19.8,-3.6,1.5),(-19.4,16.8,1.5),(-12.6,3.0,1.2),(-12.5,12.2,1.2)): own('pitch',x,z,3.7,R.random()*6,s_)
for x,z,y in((-21.6,11.4,.6),(-23.4,-8.6,2.1),(-20.4,1.4,1.3)): add('mlog',x,z,1.1,y,dy=-.05)
for x,z in((-20.8,10.2),(-22.4,-7.4),(-19.4,1.0),(-21.6,2.6)):
  for k in range(7): a=k*.9; add('mush',x+np.cos(a)*.8,z+np.sin(a)*.7,R.uniform(1.6,3.0))
scatter('crot',26,(J&(XX>8)|(J&(ZZ>22)))*(ss(4,.5,np.minimum(dw,du))+.1),.9,1.4,1.5); scatter('crot_b',16,(J&(XX<-11)&(XX>-14))*1.+J*.1*(XX>-14),.8,1.2,1.6)
for x,z,nx,nz,s_ in((-9.0,36.25,0,1,1.25),(9.0,36.25,0,1,1.3),(-5.55,33.4,-1,0,1.2),(5.5,33.6,1,0,1.3),(23.9,3.2,-1,0,1.0),(23.9,-1.4,-1,0,.9),(16.5,7.9,0,-1,1.0),(-10.9,20.6,1,0,1.15),(-10.9,1.6,1,0,1.05),(13.9,18.4,-1,0,1.2),(13.9,8.2,-1,0,1.0),(7.6,23.9,0,-1,1.2),(-5.6,23.9,0,-1,1.1),(9.2,-8.9,0,1,1.05)): own('boug' if s_>1.1 else 'boug_b',x,z,.42,FACE(nx,nz),s_)
for k in range(9):
  a=R.uniform(-.2,.75) if k%2 else R.uniform(1.75,2.4); [own('boug' if y else 'boug_b',-5.2+np.cos(a+o)*29.1,3+np.sin(a+o)*29.1,y,FACE(-np.cos(a),-np.sin(a)),k_) for y,o,k_ in((.05,0,1.5),(2.0,.012,1.4))]   # 从地上长起来，上下两丛接着
for q in((10.9,21.6),(3.0,22.8),(13.0,14.2),(12.2,-7.4),(4.4,-8.0),(-10.0,13.2)): own('crot',q[0]+R.normal(0,.2),q[1]+R.normal(0,.2),.42,R.random()*6,R.uniform(.8,1.0))
# ---- 荒了多年的痕迹：破洞下面塌下来的断梁和碎玻璃、到处的落叶 ----
own('debris',-20.6,-5.4,float(E.hy(-20.6,-5.4)[0]),.5,1.3); own('debris',15.9,16.6,float(E.hy(15.9,16.6)[0]),1.9,1.15); own('debris',-24.4,8.0,float(E.hy(-24.4,8.)[0]),2.6,1.2)
for x0,x1,z0,z1,y,n_ in((-15.65,-15.35,-10.5,16.5,3.0,26),(-15.8,-12.2,19.3,28.7,3.0,16),(-15.8,6.8,-22.8,-13.2,3.0,36),(9,17,-20.5,-15.5,3.0,9),(-3.5,3.5,27.7,34.4,.02,16),(15.7,22.5,-2.0,6.2,.025,12),(-9,9,37,47.5,.02,14)):
  for _ in range(n_): x,z=R.uniform(x0,x1),R.uniform(z0,z1); q_=('litter' if R.random()<.5 else 'litter_b',x,z,y+(float(E.hy(x,z)[0]) if y<.021 and z>36 else 0),R.random()*6,R.uniform(.7,1.2),R.random()); (own(*q_) if y!=.025 or _%2 else None)   # 种子库里少一半落叶（随机数照取，别的布点不变）
# ---- 花圃地上：贴地的小东西（可以走过去）----
low_=(gard&inw&(path>.25)).astype(np.float32); SL=np.load(OUT+'/slabs.npy')
for x,z,rd in SL: q=np.hypot(XX-x,ZZ-z)<rd*.95; low_[q]=0                    # 石板上不长草

for x0,x1,z0,z1 in PLANTERS: low_[(XX>x0-.1)&(XX<x1+.1)&(ZZ>z0-.1)&(ZZ<z1+.1)]=0
scatter('fern',44,low_*1.,.35,.62,1.5); scatter('monst',22,low_*ss(3.5,.5,din),.34,.5,1.8); tufts=E.patches(26,1.25,(low_>.5)&(path>.75))**1.4; scatter('grass',1500,low_*np.where(din<1.6,.55,0)+tufts,.7,1.2,.2,kscale=.7); lw_=low_*ss(.42,.20,wp)*(din>.8); scatter('grass',2300,lw_*(.60+E.patches(30,1.6,lw_>.4)),.42,.85,.26,kscale=.6); scatter('flW',26,lw_*1.,.55,.8,.5,dy=-.07); scatter('flY',18,lw_*1.,.55,.8,.5,dy=-.07); scatter('grassT',130,low_*ss(2.2,.5,din)+.8*tufts,.5,.85,.6)
for t,m_ in(('flW',34),('flP',30),('flY',26),('flB',30)): scatter(t,m_,E.patches(9,1.5,low_>.5)*low_,.8,1.25,.32,kscale=.8,dy=-.08)
scatter('reed',34,(gard&inw&(path>.5))*ss(1.1,.4,din)*(low_>0),.55,.85,.55,dy=.28); scatter('fern',40,low_*ss(4,.6,din),.5,.8,.9); scatter('mush',22,low_*ss(3.2,1.2,din),.9,1.5,1.4); scatter('pebb',60,low_*1.,.6,1.1,1.2)
for x,z in((-5.0,10.8),(-7.6,13.4),(10.4,6.2),(-6.6,4.4),(6.6,5.6),(-8.2,1.0)): own('lily',x,z,.30,R.random()*6,R.uniform(.85,1.15))
# 石板边上：缝里长出来的矮草、崩下来的小石子，石头不再像摊在地上的饼
S_=np.load(OUT+'/slabs.npy'); 
for x,z,rd in S_:
  if not at(gard,x,z) or rd<.22: continue
  if R.random()<.10: continue                                            # 有几块干干净净，不要每块都一样
  a0_=R.random()*6.283
  for q in range(int(2+rd*13)):
    a=a0_+R.normal(0,.85); k=rd*R.uniform(1.04,1.22)+.03; X_,Z_=x+np.cos(a)*k,z+np.sin(a)*k
    if np.any(np.hypot(S_[:,0]-X_,S_[:,1]-Z_)<S_[:,2]*.92) or at(din,X_,Z_)<.15: continue
    if R.random()<.72: add('grass',X_,Z_,R.uniform(.28,.62))
    elif R.random()<.5: add('pebb',X_,Z_,R.uniform(.30,.5))
# ---- 外面：草坪、花、树林 ----
lawn=((rD>30.2)&(ws<.3)).astype(np.float32); near=np.maximum(ss(46,20,np.minimum(np.minimum(np.hypot(XX,ZZ-44),np.hypot(XX-28,ZZ-2)*1.2),np.hypot(XX-24,ZZ+20)*1.1)),.8*ss(26,8,np.hypot((XX-44)*.8,ZZ+29))); hx=((np.abs(np.abs(XX)-10.75)<.8)&(ZZ>36)&(ZZ<54.1))|((np.abs(ZZ-53.5)<.8)&(np.abs(XX)<11.2))
lawn[hx]=0; lawn[(XX>7)&(XX<18.9)&(ZZ>-21.5)&(ZZ<-14.5)]=0; bay=(XX>-10)&(XX<10)&(ZZ<36.8)&(ZZ>30); lawn[bay]=0
scatter('grass',12000,lawn*near*(1-.7*wp),.8,1.4,.2,kscale=.6); scatter('grassT',900,lawn*near*(ss(.5,-.3,-dw+din*.0+.6)+.12)*(~inw),.7,1.2,.6)
fm=(lawn>.5)&(near>.35)
for t,m_ in(('flW',240),('flY',170),('flP',200),('flB',170)): scatter(t,m_,E.patches(12,2.2,fm)*lawn,.8,1.35,.28)
for (x0,x1,z0,z1) in((30.4,31.6,-4.6,8.6),): scatter('bushA',14,((XX>x0)&(XX<x1)&(ZZ>z0)&(ZZ<z1))*1.,1.,1.4,.9); scatter('bushB',6,((XX>x0)&(XX<x1)&(ZZ>z0)&(ZZ<z1))*1.,.9,1.2,1.4)
scatter('bushA',60,lawn*((rD<33)&(dw>1.2)&(dp>3.4)),.8,1.4,1.5); scatter('hibR',18,lawn*((rD<32.5)&(dw>1.2)&(dp>3.2)),.8,1.2,2.); scatter('hibP',18,lawn*((rD<32.5)&(dw>1.2)&(dp>3.2)),.8,1.2,2.)
E.fence(16.2,-14.3,24,-14.9); E.fence(16.2,-21.9,24,-23.2); own('lamp',19.0,-15.3,float(E.hy(19.0,-15.3)[0]),1.6); own('sign4',20.2,-16.0,float(E.hy(20.2,-16.0)[0]),0.);
# 小路拐弯进树林的地方：两边的树丛和花，把路尾巴遮住
for t,x,z,s_ in(('oak',47.5,-38.5,1.05),('oak',61.5,-35.0,1.15),('oak',52.0,-58.0,1.1),('cherry',44.0,-24.5,.95),('oak',66.0,-52.0,1.1)): add(t,x,z,s_,dy=-.12)
for k in range(26): a_=R.random(); q_=np.array([[36,-24],[45,-29.5],[53,-39],[56,-50]]); i_=int(a_*3); p_=q_[i_]+(q_[i_+1]-q_[i_])*(a_*3-i_); sd_=1 if k%2 else -1; add(['bushA','bushB','hibR','hibP'][k%4],p_[0]+sd_*R.uniform(4.2,5.8),p_[1]-sd_*R.uniform(2.0,3.2),R.uniform(1.1,1.7)) 
o2=lawn*(rD>36)*(dw>6)*(dp>5.5)*(1-ss(9,4,np.abs(XX-(3+(ZZ-52)*.28)))*(ZZ>52)*(ZZ<92));   # 从南边高处看过来的那条视线上不种大树
o2=o2*(np.hypot(XX-10,ZZ-70)>25)                                          # 从南边高处看过来的那块坡地空出来，不让树冠糊住镜头
an=[('oak',6),('cherry',5),('birch',3),('pine',3.4),('willow',6)]; c_=np.hypot(XX,ZZ-10)
scatter('oak',26,o2*(c_<62),.9,1.4,7.5,against=an,dy=-.12);  scatter('cherry',9,o2*(c_<56),.8,1.05,8,against=an,dy=-.12); scatter('pine',26,o2*(c_>48)*(c_<78),.9,1.3,4,against=an,dy=-.15)
scatter('oakF',230,o2*(c_>58)*(c_<106),.95,1.6,5.2,dy=-.2); P['oakF']=[[*q[:4],q[4]*(.66 if np.hypot(q[0]-12.4,q[2]+17.6)<27 else 1.),*q[5:]] for q in P['oakF']]; scatter('pineF',300,o2*(c_>62)*(c_<108),.9,1.7,3.9,against=[('oakF',4)],dy=-.2)
for k in range(5): scatter(f'rock{k}',12,lawn*(dw>1.5)*(c_<60)*(dp>2.4),.4,1.2,3,dy=-.18)
for x,z,t,s_ in((-20.4,5.2,'monst',1.2),(-21.4,6.0,'tfern_b',1.1),(-20.0,4.2,'fern',1.3),(-21.2,4.6,'monst_b',1.1),(-19.7,6.3,'fern',1.2)): add(t,x,z,s_)            # 栈桥西边露出来的空地补上
for k in range(9): add(['bushA','bushB','fern'][k%3],10.2+k*.95+R.normal(0,.2),-22.6-.35*(k%3)-k*.12,R.uniform(1.0,1.5))   # 出口左边玻璃后面的坡
for k in range(5): add(['bushA','monst','fern'][k%3],15.5+k*1.1,-13.4+R.normal(0,.3),R.uniform(.9,1.3))
E.ground_rocks()
for x,z,t,s_ in((8.9,-22.6,'bushB',1.0),(11.4,-22.9,'bushA',1.3),(12.4,-23.0,'bushA',1.2)): add(t,x,z,s_)            # 出口栈桥左边露出来的一溜空地
for a_ in(-68,-64.5,-61,-33,-29.5,-26): own('ivyw_b' if int(a_)%2 else 'ivyw',-5.2+np.cos(np.radians(a_))*28.55,3+np.sin(np.radians(a_))*28.55,0.,FACE(-np.cos(np.radians(a_)),-np.sin(np.radians(a_))),1.20+.15*(int(a_)%3),.5)   # 出口两边：玻璃外面贴着土坡，里面爬一片藤挡住
for t in('pine','pineF'):                                                 # 机器人身后那片天空前面的几棵松树拿掉，免得黑乎乎地戳在头顶
  if t in P: P[t]=[q for q in P[t] if not(q[2]<-24 and -14<q[0]<16+.35*(-24-q[2]) and np.hypot(q[0]+1.7,q[2]+10.3)<78)]
lw2=low_*((XX>-9.6)&(XX<-1.2)&(ZZ>-4.6)&(ZZ<1.6))*ss(.60,.35,wp); scatter('grass',150,lw2,.45,.85,.26,kscale=.6)      # 喷嚏花前面那块草皮补几丛
for t in('grass','grass_b'):                                              # 外面远一点的草隔一丛省一丛（省三角面，看不出来）
  if t in P: P[t]=[q for i,q in enumerate(P[t]) if i%2 or np.hypot(q[0]+5.2,q[2]-3)<30 or np.hypot(q[0],q[2]-44)<9 or (abs(q[0])<26 and 38<q[2]<74)]
def drop(pre,fn):                                                         # 事后拿掉长错地方的几棵（不动前面的随机数，别的都不挪）
  for t in P:
    if t.startswith(pre): P[t]=[q for q in P[t] if not fn(*q[:3])]
drop('bushA',lambda x,y,z:29.5<x<34.5 and -24.5<z<-19.5)                  # 出口小路正中的灌木
drop('fern',lambda x,y,z:2.9<y<3.4 and -17.1<x<-13.8 and -12<z<18)        # 西栈桥木板上的蕨
drop('boug',lambda x,y,z:22.3<x<24.3 and 1.0<z<3.8 and y<2.2)             # 从种子架背板里穿出来的粉花
drop('hib',lambda x,y,z:16.5<x<22 and -18<z<-13)                        # 出口灯柱前面那几朵比灯还大的花
for _t in('pine','pineF'): drop(_t,lambda x,y,z:16<x<42 and -52<z<-23)   # 出口左前方那几棵近处的针叶树：大枝片怼着镜头，换成灌木
drop('cherry',lambda x,y,z:17<x<24 and -31<z<-23)                         # 紧挨出口的那棵：离镜头太近，花片看着像碎纸
drop('cherry',lambda x,y,z:z<-22 and -26<x<18)                            # 机器人背后的粉花树：下半截被挡住，像一头飘着的粉色大象
_pd=lambda x,z:float(dp[int(np.clip((z-Z0)/C,0,N-1)),int(np.clip((x-X0)/C,0,N-1))])
for _t in('bush','hib','fern','crot','reed'): drop(_t,lambda x,y,z:x>17 and z<-14 and _pd(x,z)<2.4)   # 出口小路上和路边不长灌木
_pt=lambda x,z:float(path[int(np.clip((z-Z0)/C,0,N-1)),int(np.clip((x-X0)/C,0,N-1))]); _ws=lambda x,z:float(wp[int(np.clip((z-Z0)/C,0,N-1)),int(np.clip((x-X0)/C,0,N-1))])
for _t in('flP','flB','flY','flW','reed'): drop(_t,lambda x,y,z:-11<x<14 and -9<z<24 and (_ws(x,z)>.42 or _pt(x,z)<.35))   # 花圃里人走的泥地上不长高花，免得花茎戳穿背包
drop('boug',lambda x,y,z:22.3<x<24.4 and -3.4<z<-.8)                      # 种子库墙角那丛没有根的粉花
for _t in('vcol','ivyw','fern','tfern','monst'): drop(_t,lambda x,y,z:abs(x)<3.6 and 19.5<z<25.9)   # 门厅玻璃墙后面正中让开一块，看得见里面
drop('hang',lambda x,y,z:y>4.4 and (x*37.17+z*17.31)%1<.30)               # 头顶的垂藤稀三成，给天空留地方
for _t in[f'rock{k}' for k in range(5)]: drop(_t,lambda x,y,z:16<x<34 and -30<z<-12)   # 出口小路边那块像揉皱纸袋的大石头，还压着栅栏
drop('pebb',lambda x,y,z:(x*53.1+z*29.7)%1<.35)                           # 小石子稀一点
_r2=np.random.default_rng(4411)                                           # 下面自己的随机数，不动前面的布点
def lay(t,x,z,s_,dy=0.): P.setdefault(t,[]).append([x,float(E.hy(x,z)[0])+dy,z,_r2.random()*6.283,s_,_r2.random()])
def heap(x,z,n_,sd=.32):                                                  # 一小堆落叶：中间密、外面零星几片，大小拉开
  for _ in range(n_): lay('litter' if _r2.random()<.5 else 'litter_b',x+_r2.normal(0,sd),z+_r2.normal(0,sd),_r2.uniform(.34,.60) if _r2.random()<.7 else _r2.uniform(.75,1.0),.012)
def tuft(x,z,n_=6,k=.6):                                                  # 一簇挨在一起、往上长的草
  for _ in range(n_): lay('grassT' if _%3==0 else 'grass',x+_r2.normal(0,.07),z+_r2.normal(0,.07),_r2.uniform(.7,1.1)*k)
for x,z in((13.55,1.2),(13.6,4.4),(13.45,6.0),(11.6,.5),(-9.9,-6.8),(-8.6,-1.2),(-2.6,-7.6),(-.6,4.4),(5.2,10.6),(-7.4,13.2),(8.8,20.8),(-1.4,20.6),(3.4,15.2)): heap(x,z,int(_r2.integers(4,8)))
for x,z in((13.62,.95),(13.7,1.9),(13.66,2.5),(13.7,3.9),(13.62,4.8),(13.7,5.7),(13.5,6.5),(12.7,7.1),(11.9,2.0),(10.7,1.1),(-9.8,-5.9),(-9.9,-4.4),(-6.1,-7.9),(-1.6,-7.8)): tuft(x,z,7,_r2.uniform(.5,.8))
for x,z,k in((12.2,4.9,2.3),(11.5,3.4,1.7),(10.9,1.9,2.0),(-1.6,-1.2,2.2),(-3.0,-6.4,2.0),(-8.3,-4.2,2.1),(1.2,5.0,1.9)):       # 泥地里半埋着的几块石头，旁边一两撮草、几片叶子
  lay('pebb',x,z,k,-.012*k); lay('pebb',x+.34,z-.22,k*.6,-.01*k); tuft(x+.30,z+.16,5,.55); heap(x-.2,z+.25,3,.22)
for x,z in((13.6,3.2),(13.62,5.2),(13.55,.5)): lay('fern',x,z,_r2.uniform(.36,.5))
_cl=lambda x,z:np.sin(x*.62+1.3)*.6+np.sin(z*.55+.4)*.6+np.sin((x+z)*.31+2.)*.5                                           # 一团一团的疏密
for _t in('ivyw','garl','hang_b','hang_c'): drop(_t,lambda x,y,z:-17.5<x<24.5 and -13<z<37 and _cl(x,z)<-.05)          # 花圃围墙、栈桥边上的藤：聚成几丛，中间留白
for _t in('vcol','tfern','monst','fern','crot'): drop(_t,lambda x,y,z:np.hypot(x+5.2,z-3)<29.5 and not(-11<x<14 and -9<z<24) and not(-5.4<x<5.4 and z>24) and _cl(x+3,z-5)<-.30)   # 围墙和穹顶之间的大叶子也稀一点
for _t in('banan','banan_b','palm_b'): drop(_t,lambda x,y,z:(-14.4<x<-10.6 and -12.5<z<19) or (-18.9<x<-16.8 and -13<z<31))      # 栈桥两边：大芭蕉叶会穿过铁栏和玻璃
drop('hib',lambda x,y,z:abs(x)<6 and 25.2<z<26.8); drop('hib',lambda x,y,z:4.2<x<5.6 and 27<z<29.5)                                  # 从门厅砖墙里戳出来的几簇花
for _t in('banan','banan_b'): drop(_t,lambda x,y,z:abs(x)<7.6 and 25<z<37)   # 大叶子和花苞从门厅墙里戳出来
drop('garl',lambda x,y,z:-8.5<x<3.2 and (abs(z-24.1)<.4 or abs(z+9.1)<.4)); drop('ivyw',lambda x,y,z:-4.2<x<2.6 and abs(z-24.1)<.6)   # 门厅正中看机器人的那条线上：花藤让开
for z_ in(-3.7,-5.4,-2.2): own('ivyw_b',-11.28,z_,0,FACE(-1,0),.95)   # 栈桥上往下看，围墙砖脚从叶缝里露出一小块，补上
drop('boug',lambda x,y,z:y>1.9)                                       # 二层那几团悬在半空的粉花
for q in list(P.get('boug',[]))+list(P.get('boug_b',[])):                 # 三角梅的根脚围一圈矮灌木，不露一根细棍
  if -11.3<q[0]<14.3 and -9.3<q[2]<24.3: own('bushB',q[0]+np.sin(q[3])*.25,q[2]+np.cos(q[3])*.25,q[1]-.42 if q[1]>.4 else q[1],q[0]*2.1,.62)
P['bushA']=[[*q[:4],q[4]*(.72 if 14<q[0]<18 and q[2]<-21 else 1.),*q[5:]] for q in P['bushA']]
drop('grassT',lambda x,y,z:2.9<y<3.1)                                     # 木板面上不长草
_on=lambda x,z,m:bool((np.hypot(SL[:,0]-x,SL[:,1]-z)<SL[:,2]*1.02+m).any())
drop('grassT',lambda x,y,z:_on(x,z,.13)); drop('grass',lambda x,y,z:_on(x,z,.0)); drop('reed',lambda x,y,z:_on(x,z,.2)); drop('fern',lambda x,y,z:_on(x,z,.1))   # 石板上不长草
for k_ in('grass','grassT','pebb','flW','flP','flY','flB','fern','reed'): drop(k_,lambda x,y,z:any(np.hypot(x-a,z-c)<1.16*s_ for a,c,s_ in FLOWERS4) and y<2)   # 喷嚏花底下清空，草不从花瓣里戳出来
SL=S_=SL[~np.load(OUT+'/slabs_cut.npy')]                                  # 花底下那几块石板没有铺；前面照旧算它们，是为了随机数不变、别的布点一棵不动
drop('grassT',lambda x,y,z:-11<x<14 and -9<z<24 and _cl(x*1.6,z*1.6)<.35)   # 泥地上的高草只留几丛，别的空着
for q in P['grass']:                                                      # 泥地上的草矮一截：太高太稀像撒了一地绿钉子
  if -11<q[0]<14 and -9<q[2]<24 and q[1]<.3 and _ws(q[0],q[2])>.30: q[4]*=.55
for q in P['grassT']: q[1]-=.05*q[4]                                      # 草根埋进土里，不露平切口
for t_,n_ in(('crot','hibR'),('crot_b','bushA')):                          # 一团团橙红色的像碎纸堆，比机器人还抢眼：换成矮花丛
  P.setdefault(n_,[]).extend([[*q[:4],q[4]*.85,*q[5:]] for q in P[t_][1:]]); P[t_]=P[t_][:1]
for t_ in('flB','flY','flP','flW'): P[t_]=[[*q[:4],q[4]*(.66 if -11<q[0]<14 and -9<q[2]<24 and q[1]<.3 else 1.),*q[5:]] for q in P[t_]]
for _t in('hibR','hibO','hibP','bushA','bushB','monst','monst_b','tfern','tfern_b','banan_b','crot','crot_b','fern'): drop(_t,lambda x,y,z:np.hypot(x+5.2,z-3)<29.0 and not(-11.2<x<14.2 and -9.2<z<24.2) and not(-5.6<x<5.6 and z>24) and _cl(x+1.5,z+2.)<.02 and y<2.)   # 围墙后面：一丛一丛，丛和丛之间留出安静的空地
for _t in('ivyw','ivyw_b'): drop(_t,lambda x,y,z:-11.4<x<14.4 and -9.4<z<24.4 and _cl(x+2,z)<.12)
gr_=np.clip(low_*ss(.50,.24,wp),0,1)*(din>.25); scatter('grass',5200,gr_,.36,.60,.13,kscale=.5)      # 草皮上铺一层矮草：鞋底踩进草里，脚边有草叶挡着
drop('hang',lambda x,y,z:14<x<24.4 and -4.2<z<8.3 and 3.<y<4.4)           # 种子库里挂在半空、看不出吊在哪的几小束
own('bushB',-11.50,-3.25,0,1.2,.74,.5); own('bushA',-11.62,-4.10,0,2.6,.62,.5)   # 从栈桥上看，挡住叶缝里露出的那块砖脚
drop('bushA',lambda x,y,z:np.hypot(x-10.34,z+22.6)<.5)                     # 出口左边戳穿玻璃的那一丛
# 石板边上再补草（12-27，裁判说石板像摆在土上）：每块挑一两段边长成一溜，草根压着石板边；用自己的随机数，别的布点一棵不动
_r9=np.random.default_rng(909)
for x,z,rd in SL:
  yard=z>36.6; inn=-11<x<14 and -9<z<24
  if rd<.17 or not(yard or inn) or (inn and np.hypot(x-3,z+1)<2.6): continue
  for _ in range(int(_r9.random()<.45) if yard else int(_r9.integers(1,3))):
    a0=_r9.random()*6.283; w9=_r9.uniform(.35,.8)
    for _ in range(int(3+rd*(9 if yard else 14))):
      a=a0+_r9.normal(0,w9); k=rd*_r9.uniform(1.03,1.13)+.015; X_,Z_=x+np.cos(a)*k,z+np.sin(a)*k
      if np.any(np.hypot(SL[:,0]-X_,SL[:,1]-Z_)<SL[:,2]*.95) or any(np.hypot(X_-q0,Z_-q1)<1.16*s_ for q0,q1,s_ in FLOWERS4): continue
      if yard and abs(X_)<.9 and _r9.random()<.6: continue
      add('grass',X_,Z_,_r9.uniform(.30,.58)*(.72 if yard else .85))
print('空的',[k for k in P if not P[k]]); [P.pop(k) for k in list(P) if not P[k]]
print({k:len(v) for k,v in P.items()})
# ---- 水：花圃里一片静水（着色器按 F.b² ×3 算水深，这里到处一样深）----
n=512; c5=S/n; gx,gz=np.meshgrid(X0+(np.arange(n)+.5)*c5,Z0+(np.arange(n)+.5)*c5); a=np.arctan2(gz-8,gx-4); dep=np.full((n,n),.286,np.float32)
open(OUT+'/flow.bin','wb').write(np.stack([-np.sin(a)*13+128,np.cos(a)*13+128,np.sqrt(dep/3)*255,dep*0],-1).clip(0,255).astype(np.uint8).tobytes())
ao=E.shade([('oak',4.5,.34),('crot',.7,.45),('crot_b',.6,.45),('debris',1.1,.45),('palm',1.2,.35),('palm_b',1.1,.35),('banan',1.1,.42),('banan_b',.9,.4),('tfern',1.0,.45),('tfern_b',.9,.42),('monst',.8,.5),('monst_b',.85,.5),('bushA',.8,.5),('bushB',.75,.5),('hibR',.8,.5),('hibO',.8,.5),('hibP',.8,.5),('cherry',4.2,.34),('pine',1.6,.4),('oakF',3.4,.5),('pineF',2.,.55),*[(f'rock{k}',.85,.55) for k in range(5)],('citrus',.7,.5),('cactA',.5,.5),('cactB',.5,.5),('potA',.55,.55),('potB',.6,.55),('barrow4',.8,.45),('lamp',.28,.5)],
  [(6.25,16,2.6,.5),(6.25,13.6,2.6,.5),(9,.2,.8,.5),(12.6,-2.2,1.1,.5),(3,-1,1.9,.5),(2,8,1.2,.45),(4,39,.9,.4),(-7,-5,1.3,.4),(-2,-6,1.3,.4),(19.5,-3.2,2.8,.35),(20,6.1,1.4,.4)])
rim=np.ones((1024,1024),np.float32); 
b=lambda A:cv2.resize(A.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
ao=ao*(1-.45*b(np.clip(1-np.abs(dw-.0)/.7,0,1)*(rD<29)*(~inw)))*(1-.38*b(gf(up.astype(np.float32),6)))*(1-.50*b(np.clip(1-din/1.1,0,1)*gard*inw)); ao=np.clip(np.clip(ao,0,1)**1.22,.12,1)
sk=np.zeros(XX.shape,np.float32)
for x,z,rd in SL: q=np.hypot(XX-x,ZZ-z)-rd*.90; sk=np.maximum(sk,np.where(q<0,1.,np.exp(-(q/.24)**2)))   # 石板四周压一圈暗：是埋在土里的，不是贴上去的
ao=np.clip(ao*(1-.58*cv2.resize(sk,ao.shape[::-1],interpolation=cv2.INTER_AREA)),.10,1)
wp=np.maximum(wp,(np.clip(sk-.10,0,1)*.95*gard*inw).astype(np.float32))    # 石板四周露一圈土：是陷在地里的
E.maps(ao,ws,T['wr'],wp); E.mesh(max_error=.014); E.write(); cv2.imwrite(OUT+'/leaf4.webp',cv2.imread(OUT+'/leaf4.png',-1),[cv2.IMWRITE_WEBP_QUALITY,88]); open(OUT+'/extra.json','w').write(json.dumps(dict(slabs=[[round(float(v),2) for v in q] for q in S_],lamps=[[round(float(x),2),round(float(y-1.06*s_),2),round(float(z),2),round(float(s_),2)] for x,y,z,s_ in [(q[0],q[1],q[2],LS.get((round(float(q[0]),1),round(float(q[2]),1)),1.4)) for q in P.get('lant4',[])]])))
