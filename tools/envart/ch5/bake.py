#!/usr/bin/env python3
"""第五章布点 + 烘焙。先跑 ch5/terrain.py、ch5/plants5.py。樱花树不在这里（ch5/sakura.py 自己画，因为要一片一片开花），这里只在树脚下留位置。"""
import numpy as np, os, sys, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from lib_bake import *
OUT=os.environ.get('OUT','/home/claude/e5'); SK=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'trees5.json')))   # 樱花树的位置 [x,z,大小,片区,类型]
KEEP=[(3.6,39.5,2.7),(0,-1,3.7),(3.5,13.1,1.5),(0,10,1.6),(-11,-5,1.5),(-1,-12.5,1.5),(8.2,-35,.8),(-10,-44,.9),(-4.9,-47.9,2.2),(0,-77,4.2),(0,-70.4,1.),(3.6,-70.2,1.4),(-7,-71.5,.8),(7.4,-71.6,.8),(11.8,-74,1.1),(-11.5,-65,1.),(11,-64.7,2.5),*[(x,z,1.5) for x,z in((-8,30),(9,24),(-4,16.5),(4.6,-21.5),(12.4,-32.2),(-5.2,-44.2),(-4,-63.2),(-17.2,.6))],*[(t[0],t[1],.5*t[2]) for t in SK]]
E=Bake(OUT,KEEP,55,ban=lambda x,z:(abs((x-9.5)*.371+(z+82.4)*.929)<1.75 and 8.2<x<24.5) or abs(x-3)<2.4 and -30<z<-22 or abs(x+2)<2.4 and -64<z<-56); T,H,N,C,S,X0,Z0,P,R=E.T,E.H,E.N,E.C,E.S,E.X0,E.Z0,E.P,E.R; at,add,scatter,XX,ZZ=E.at,E.add,E.scatter,E.XX,E.ZZ
dw,din,wp,ws,wr,slope,inw,sd,on,pdm=[T[k] for k in('dw','din','wp','ws','wr','slope','inw','sd','on','pdm')]; dry=(sd>.35).astype(np.float32); tw=np.full((N,N),99,np.float32)
for t in SK: tw=np.minimum(tw,np.hypot(XX-t[0],ZZ-t[1])/t[2])
# ---- 边界：杜鹃和灌木丛一团挨一团，中间高高低低，替掉方块树篱 ----
WALL=[(-6,34,-6,52.2),(6,34,6,52.2),(-6,52.2,6,52.2),(-18,34,-6,34),(6,34,18,34),(-18,12,-18,34),(18,12,18,34),(-18,12,-2.6,12),(2.6,12,18,12),(-2.6,8,-2.6,12),(2.6,8,2.6,12),(-8,8,-2.6,8),(2.6,8,8,8),(-24,7,-8,7),(8,7,24,7),(-24,-7,-9,-7),(9,-7,24,-7),(-24,-7,-24,7),(24,-7,24,7),(-9,-24,-9,-8),(9,-24,9,-8),(-14,-86,-14,-62),(14,-86,14,-62),(-14,-86,8.2,-86)]
def row(x0,z0,x1,z1):
  L=np.hypot(x1-x0,z1-z0); d=np.array([x1-x0,z1-z0])/L; nr=np.array([-d[1],d[0]]); m=np.array([(x0+x1)/2,(z0+z1)/2]); e=.7
  if at(inw,*(m+nr*e)): nr=-nr            # 往可走区外面长
  s=0.; k=0
  while s<L:
    big=.5+.5*np.sin((x0+d[0]*s)*.55+(z0+d[1]*s)*.8+1.7); sz=.62+.62*big*R.uniform(.55,1.15)+R.normal(0,.05); o=.50+.20*big+R.normal(0,.10); x,z=np.array([x0,z0])+d*s+nr*o; nz_=np.sin(x*.31+z*.27)+.35*np.sin(x*.9-z*.7); t='azal' if nz_>.80 else 'azal_b' if .42<nz_<.62 else 'bushA' if nz_>-.35 else 'bushB'
    if t in('azal','azal_b') and k%3==2: t='bushA'
    if R.random()<.25: add('grL' if k%2 else 'fern',x,z,R.uniform(.8,1.25)); add('bushC',x+d[0]*.55,z+d[1]*.55,R.uniform(.75,1.1),dy=-.04); add(f'rock{int(R.integers(5))}',x+nr[0]*.3,z+nr[1]*.3,R.uniform(.45,.85),dy=-.12); s+=R.uniform(.7,1.1); k+=1; continue      # 偶尔空一段，露石头和蕨
    add(t,x,z,sz,dy=-.05)
    if R.random()<.34: x2,z2=np.array([x,z])+nr*R.uniform(.7,1.2)+d*R.normal(0,.25); add(('bushA','bushB','bushA','bushA','azal_b')[int(R.integers(5))],x2,z2,sz*R.uniform(1.0,1.35),dy=-.05)
    if R.random()<.30: x2,z2=np.array([x0,z0])+d*(s+.4)+nr*.10; add(f'rock{int(R.integers(5))}',x2,z2,R.uniform(.22,.40),dy=-.10)
    s+=.72*sz+.12; k+=1
for w in WALL: row(*w)
# 水边：可走的岸沿摆一溜石头，路口空着
for x0,x1,z in((-9,1.6,-24.1),(4.5,9,-24.1),(-14,-3.6,-61.9),(-.4,14,-61.9)):
  x=x0
  while x<x1: s_=[.28,.40,.54,.70][int(R.integers(4))]*R.uniform(.88,1.12); add(f'rock{int(R.integers(5))}',x,z+(-.22 if z>-40 else .22)+R.normal(0,.12),s_,dy=-.14); [add(('grassT','reed','grL')[int(R.integers(3))],x+R.normal(0,.35),z+(-.10 if z>-40 else .10)+R.normal(0,.12),R.uniform(.65,1.05)) for _ in range(2)]; x+=s_*1.15+(R.uniform(.7,1.3) if R.random()<.22 else R.uniform(.0,.15))
for cx,cz,r in((10,-34,3.5),(-8,-46,4.5)):
  n=int(r*6.3/.8)
  for k in range(n):
    a=k/n*6.283+R.normal(0,.05); x,z=cx+np.cos(a)*(r+.18),cz+np.sin(a)*(r+.18)
    if min(np.hypot(x-p,z-q) for p,q in((7.42,-31.64),(7.05,-35.9),(-3.9,-44.0),(-6.4,-50.2)))<1.75 or R.random()<.18: continue
    add(f'rock{int(R.integers(5))}',x,z,[.36,.52,.72][int(R.integers(3))]*R.uniform(.88,1.12),dy=-.16)
for cx,cz,r in((10,-34,3.5),(-8,-46,4.5)):                 # 石头圈里还空着的地方补上小的：岸边是真石头，不露一截画上去的石子坡
  for a in np.arange(0,6.283,.30/r):
    x,z=cx+np.cos(a)*(r+.20),cz+np.sin(a)*(r+.20)
    if min(np.hypot(x-p,z-q) for p,q in((7.42,-31.64),(7.05,-35.9),(-3.9,-44.0),(-6.4,-50.2)))<1.45 or min([9]+[np.hypot(x-q[0],z-q[2])-.62*q[4] for k in range(5) for q in P.get(f'rock{k}',[])])<.10: continue
    add(f'rock{int(R.integers(5))}',x+R.normal(0,.05),z+R.normal(0,.05),[.24,.34,.52][int(R.integers(3))]*R.uniform(.88,1.12),dy=-.13)
# ---- 竹林：雾林两侧和北边、两棵管树背后、茶亭后面 ----
bam=ss(.8,2.2,dw)*dry*(((ZZ>9)&(ZZ<36)&(np.abs(XX)>16)&(np.abs(XX)<31))|((np.abs(XX)>21)&(np.abs(XX)<34)&(np.abs(ZZ)<12)&(np.abs(ZZ)>5.5))|((XX>6.5)&(XX<17)&(ZZ>35.5)&(ZZ<46))|((np.abs(XX)>4)&(np.abs(XX)<15)&(ZZ>8.8)&(ZZ<11.4)&False))*(slope<.9)
bam=bam*ss(3.0,4.1,tw)*np.where((XX>18)&(XX<27)&(ZZ<7.5),0.,1.)   # 总览的镜头底下和月光树右边不堵成一堵墙
scatter('bamboo',46,bam*1.,.85,1.18,1.9); scatter('bamboo_b',34,bam*1.,.8,1.1,1.7,against=[('bamboo',1.3)]); far_b=ss(5,9,dw)*dry*(np.abs(XX)>27)*(np.abs(XX)<52)*(ZZ>2)*(ZZ<42)*(slope<1.0); scatter('bambF',90,far_b*1.,.95,1.3,2.4,against=[('bamboo',2.),('bamboo_b',2.)])
# ---- 树林：近处阔叶，远处阔叶混松；正北压低，露出巨树和远山 ----
opn=1-ss(22,9,np.abs(XX-2))*ss(-88,-98,ZZ); wood=ss(6,11,dw)*dry*opn*(slope<1.1)*ss(4.5,8.5,sd);   # 离水近的地方不种大树：不会直接站在水线上，也不挡住对岸的樱花
ag=[('bamboo',2.6),('bamboo_b',2.4),('bambF',1.8)]; notb=np.where((ZZ>4)&(ZZ<42)&(np.abs(XX)<50),.12,1.); sk_=ss(4.6,6.6,tw)*ss(.62,.40,slope)
scatter('oak',70,wood*ss(34,16,dw)*notb*sk_,.72,1.08,6.4,against=ag); scatter('pine',34,wood*ss(40,20,dw)*notb*sk_,.75,1.1,5.2,against=ag+[('oak',4.6)])
scatter('oakF',230,ss(24,34,dw)*dry*opn*notb*ss(4.5,8.5,sd),.85,1.35,6.2,against=[('oak',5),('pine',4)]); scatter('pineF',210,ss(26,40,dw)*dry*opn*ss(4.5,8.5,sd),.85,1.4,4.6,against=[('oak',4),('pine',3.4),('oakF',3.4)])
# ---- 樱花树、回声巨树（树冠和树干各一份，朝向一样）----
SET={0:'g',1:'b',2:'a',3:'f',4:'e',5:'h',6:'a',7:'f',8:'c',9:'g',10:'e',11:'d',12:'h',16:'b',17:'e',18:'a',19:'g',20:'f',21:'c',22:'f',23:'a',24:'d',25:'b',26:'h',27:'e',28:'h',29:'d',30:'e',31:'f',32:'d',33:'c',34:'g',35:'h',36:'e',37:'d',38:'f',39:'e',40:'b',41:'f',42:'d',43:'e',44:'g',45:'d',46:'e',47:'g',48:'h',49:'d',50:'f',51:'d',52:'e',53:'h',54:'c',**dict(enumerate('fahbgcedbaecgfadhbegcfdahecbgfd',55)),33:'h'}   # 13、14、15 挂着竹管，照旧用 a、b、c
HANG=[]; FIT=json.load(open(OUT+'/fit5.json'))           # 路边的树：fit_trees.py 挑好的树形和朝向，小路上头修枝以后还是满满一树
for i5,(x,z,s_,zo,t) in enumerate(SK):
  if i5 not in(13,14,15): t=SET.get(i5,'debfagdceh'[i5%10])
  yw=R.random()*6.283
  if str(i5) in FIT and i5 not in(28,33): t,yw=FIT[str(i5)][0].lower(),FIT[str(i5)][1]
  K=t.upper(); s_*={'g':.92,'e':1.04,'h':1.02,'f':.96}.get(t,1.)
  if i5 in(13,14,15): yw=(0.,np.pi,-.3708)[i5-13]             # 挂竹管的树：朝 +X 的那根横枝正好伸到竹管上头（竹管在 ch5_pipes.ts 里，不动）
  if i5==33: yw=1.3                                           # 入口镜头旁边那棵：小树，枝条不伸到镜头前
  if 38<=i5<67: s_*=R.uniform(.80,1.27)                       # 走不到的地方：高矮差开
  if i5>=70:
    s_*=R.uniform(.80,1.28)
    for _ in range(12):
      x1,z1=x+R.normal(0,1.6),z+R.normal(0,1.6)*(1 if abs(z)<60 else .6)
      if at(sd,x1,z1)>1.6 and at(dw,x1,z1)>2. and at(slope,x1,z1)<.48: x,z=x1,z1; break
    # 对岸的：高高低低、前前后后，不排成一行
  if i5==28: yw=2.6                                           # 入口镜头正上方那棵，大枝转开
  a_=np.arange(12)*.5236; lo5=min(float(np.min(E.hy(x+np.cos(a_)*q_*s_,z+np.sin(a_)*q_*s_))) for q_ in(.3,.55)); dy5=min(-.05,lo5-float(E.hy(x,z)[0])+.18)   # 坡上的树往下埋到最低那一侧，树根不悬空
  add('sk'+K,x,z,s_,yaw=yw,dy=dy5); add('skt'+K,x,z,s_,yaw=yw,dy=dy5)
  if i5 in(13,14,15): L=json.load(open(OUT+'/pipe_limb.json'))[K]; HANG.append([float(E.hy(x,z)[0])+dy5+L[1]*s_-(3.7,4.6,3.1)[i5-13],L[2]*s_,L[3]*s_,yw])      # 横枝比竹管顶高多少、偏多少、多粗、朝哪
json.dump(HANG,open(OUT+'/hang5.json','w')); print('竹管上头的横枝',np.round(HANG,3).tolist())
for t in('bigT','bigC'): add(t,0,-77,1.,yaw=0.)
for x,z,n,sp,ty in((-56,-30,3,3.6,'gbf'),(-54,-62,4,4.2,'aech'),(-33,-80,3,3.4,'dbg'),(45,-79,4,4.4,'cfae'),(60,-52,3,3.8,'bga'),(57,-22,3,3.6,'edc'),(-40,-10,2,3.4,'fa')):      # 对岸山坡上再添几丛，三三两两
  for j in range(n):
    for _ in range(30):
      a=R.random()*6.283; d=sp*np.sqrt(R.random())*1.25; x1,z1=x+np.cos(a)*d*1.3,z+np.sin(a)*d
      if at(sd,x1,z1)>2.2 and at(slope,x1,z1)<.48 and min([9]+[np.hypot(q[0]-x1,q[2]-z1) for K in 'ABCDEFGH' for q in P.get('sk'+K,[])])>3.4 and min([9]+[np.hypot(q[0]-x1,q[2]-z1) for K in('oak','pine','oakF','pineF') for q in P.get(K,[])])>3.3: K=ty[j].upper(); s_=R.uniform(.85,1.45); yw=R.random()*6.283; dy6=min(-.05,min(float(np.min(E.hy(x1+np.cos(np.arange(12)*.5236)*q_*s_,z1+np.sin(np.arange(12)*.5236)*q_*s_))) for q_ in(.3,.55))-float(E.hy(x1,z1)[0])+.18); add('sk'+K,x1,z1,s_,yaw=yw,dy=dy6); add('skt'+K,x1,z1,s_,yaw=yw,dy=dy6); break
# ---- 树下：蕨、灌木、石头 ----
ag2=[(q,.7) for q in('azal','azal_b','bushA','bushB')]
scatter('fern',330,dry*ss(.4,1.4,dw)*ss(16,3,dw)*(1+1.4*(ZZ>9)*(ZZ<35)),.7,1.35,.8,against=ag2); scatter('bushA',90,dry*ss(1.6,3,dw)*ss(18,5,dw),.7,1.7,1.7,against=ag2); scatter('bushB',60,dry*ss(1.2,2.6,dw)*ss(12,4,dw),.7,1.5,1.9,against=ag2); scatter('azal',46,dry*ss(1.6,3,dw)*ss(10,3,dw),.8,1.3,2.0,against=ag2)
for k in range(5): scatter(f'rock{k}',26,(dw>1.4)*ss(24,4,dw)*dry*ss(1.5,2.4,tw),.4,1.12,2.4,dy=-.16)
for k in range(5): scatter(f'rock{k}',7,((sd<-.1)&(sd>-2.4)&(dw>1.6)).astype(np.float32),.4,1.0,2.2,dy=-.2)
MISTT=[(t[0],t[1]) for t in SK if 12<t[1]<34 and abs(t[0])<18]
for x,z in MISTT+[(-20,1),(19,1),(-5,-17.5)]:             # 树根旁边：青苔石头、蕨、一两朵蘑菇
  a0=R.random()*6.28
  for k in range(4): a=a0+k*1.5+R.normal(0,.3); q=R.uniform(.75,1.05); add(['rock1','fern','rock3','fern'][k],x+np.cos(a)*q,z+np.sin(a)*q,[.26,.55,.2,.7][k]*R.uniform(.85,1.2),dy=-.06 if k%2==0 else 0)
  for k in range(2 if (int(x*7)+int(z*3))%4==0 else 0): a=a0+R.random()*6; add('mush',x+np.cos(a)*.62,z+np.sin(a)*.62,R.uniform(.75,1.15))
# ---- 草地 ----
walkg=inw*(1-wp)*(1-ss(.2,.5,ws))*dry; near=ss(17,2,dw)*dry; edge=ss(1.7,.15,din)*inw; tuft=E.patches(150,1.25,(walkg>.6))**1.5
glen=((ZZ<34)&(ZZ>12)&(np.abs(XX)<18)).astype(np.float32); base=walkg*(.20+.55*edge)+tuft*walkg*.85
scatter('grass',11500,(base*(1-.45*glen)+near*(~inw)*.8)*(1-wp)**2,.55,1.05,.19,kscale=.6); scatter('grassT',820,(walkg*edge*.8+near*(~inw)*.55)*(1-wp),.5,1.0,.55,kscale=.7,against=ag2)
scatter('grass',2300,E.patches(120,.8,inw)*ss(.46,.04,np.abs(pdm-.20))*(1-ss(.25,.55,wp))*inw*dry*(1-ss(.2,.5,ws)),.38,.75,.13,kscale=.6); scatter('grassT',620,ss(.42,.05,np.abs(pdm-.20))*inw*dry*(1-wp)**.5,.24,.50,.30,kscale=.8); scatter('grassT',240,ss(.55,.0,np.abs(sd-.45))*(dw<3),.45,.95,.42,kscale=.8)                     # 小路边上一撮撮草
fm=(near>.35)&(slope<.7)
for t_,m_ in(('flW',260),('flY',90),('flB',190),('flP',120)): scatter(t_,m_,E.patches(16,1.7,fm|(walkg>.6))*np.maximum(near*(~inw),walkg*edge)*dry,.75,1.25,.26,kscale=.8)
lawn=(walkg>.7)*(dw<.01)*ss(.62,.80,E.patches(9,2.2,(walkg>.7)))
for t_,m_ in(('flW',150),('flB',90),('flY',60)): scatter(t_,m_,lawn*1.,.55,.85,.30,kscale=.8)
scatter('pebb',190,ss(.34,.0,np.abs(pdm-.10))*inw*dry,.32,.80,.80,kscale=.8); scatter('reed',70,((sd<.1)&(sd>-.7)&(dw>1.5)&(np.abs(XX)>11)).astype(np.float32),.7,1.05,.7,dy=.05); scatter('lily',34,((sd<-1.2)&(sd>-4.5)&(dw>2.2)&(np.abs(XX)>13)).astype(np.float32),.9,1.4,1.2)
for q in P['lily']: q[1]=-.27
# 湖里几座小岛：一圈石头、水草和芦苇，不像一只龟壳；两座走得到的岛，岸边石头缝里也长草
for x,z,r in((-24,-33,2.6),(27,-46,3.2),(-31,-50,2.2),(20,-57,1.5),(34,-33,1.7)):
  n=int(r*6); a0=R.random()*6
  for k in range(n):
    a=a0+k*6.283/n+R.normal(0,.10); q=r*R.uniform(.86,1.04); t=['rock1','grassT','rock3','reed','rock0','grL','rock4','grassT'][k%8]; add(t,x+np.cos(a)*q,z+np.sin(a)*q,(R.uniform(.30,.66) if t[:4]=='rock' else R.uniform(.75,1.2)),dy=-.14 if t[:4]=='rock' else 0)
  for k in range(int(r*2)): a=R.random()*6.28; q=r*R.uniform(.1,.6); add(['azal','bushC','fern','grassT'][k%4],x+np.cos(a)*q,z+np.sin(a)*q,R.uniform(.55,.85))
for cx,cz,r in((10,-34,3.5),(-8,-46,4.5)):
  for k in range(int(r*7)):
    a=R.random()*6.283; x,z=cx+np.cos(a)*(r+R.uniform(-.25,.16)),cz+np.sin(a)*(r+R.uniform(-.25,.16))
    if min(np.hypot(x-p,z-q) for p,q in((7.42,-31.64),(7.05,-35.9),(-3.9,-44.0),(-6.4,-50.2)))<1.5: continue
    add(['grassT','grassT','grL','pebb','grL'][k%5],x,z,[.85,.70,.55,1.,.62][k%5]*R.uniform(.85,1.2))
# 草坪上一小片一小片的花和高草，不是一整块绿绒布；走得到的地方只放踩得过去的
def isle5(n,mask,mind,walk):
  pr=np.where(mask.ravel())[0]; got=[]
  for _ in range(n*60):
    if len(got)>=n: break
    j,i=divmod(int(pr[R.integers(len(pr))]),N); x,z=X0+(i+.5)*C,Z0+(j+.5)*C
    if any(np.hypot(x-p,z-q)<mind for p,q in got): continue
    got.append((x,z)); kind=int(R.integers(4)); rr=R.uniform(.55,1.25); el=R.uniform(.55,1.); th=R.random()*3.14; L=([('flW',13),('grassT',4),('flY',3)],[('flB',9),('flW',5),('grassT',4)],[('grassT',9),('flP',6)],[('flY',9),('flB',4),('grassT',5)])[kind]
    if not walk: L=L+[('rock%d'%int(R.integers(5)),2),('fern',2),('pebb',1)]
    else: L=L+[('pebb',1)]
    for t,m in L:
      for _ in range(m): a=R.random()*6.283; q=rr*np.sqrt(R.random()); u,v=np.cos(a)*q,np.sin(a)*q*el; add(t,x+u*np.cos(th)-v*np.sin(th),z+u*np.sin(th)+v*np.cos(th),R.uniform(.22,.42) if t[:4]=='rock' else R.uniform(.55,.95) if t in('fern','grassT') else R.uniform(.7,1.1),dy=-.06 if t[:4]=='rock' else 0)
spot=np.ones((N,N),bool)
for x,z,r in KEEP: spot&=np.hypot(XX-x,ZZ-z)>r+1.0
isle5(44,(walkg>.75)&(pdm>.9)&spot&(din>.4),2.7,True); isle5(46,(~inw)&(dw>.5)&(dw<15)&(sd>1.)&(slope<.5)&(wood<.9)&(tw>1.4),3.1,False)
# 树根桥两头、上山木梯两头：石头、蕨、草把断面盖住（中间走路的地方空着）
for (ax,az),(bx,bz) in(((3,-24),(8.13,-31.03)),((6.95,-35.96),(-3.66,-43.10)),((-6.36,-50.19),(-2,-62)),((9.5,-82.4),(20,-86.6))):
  d=np.array([bx-ax,bz-az])/np.hypot(bx-ax,bz-az); w=np.array([-d[1],d[0]])
  for (ex,ez),sg in(((ax,az),-1),((bx,bz),1)):
    for s in(-1,1):
      for u,v,t,sc in((.10,1.50,'rock1',.50),(.46,1.28,'rock3',.34),(-.30,1.62,'rock4',.40),(.30,1.72,'fern',.80),(.62,1.12,'grassT',.55),(.70,1.42,'grL',.62)):
        if (ax,az)==(9.5,-82.4) and sg<0 and t[:4]=='rock' and sc>.45: continue
        q=np.array([ex,ez])+d*sg*(u+R.normal(0,.05))+w*s*(v+R.normal(0,.06)); add(t,q[0],q[1],sc*R.uniform(.88,1.12),dy=-.07 if t[:4]=='rock' else 0)
for q in P.get('reed',[]): q[1]=max(q[1],-.42)
steep=ss(.42,.62,slope)*ss(1.35,1.0,slope)*(sd>.5)*ss(0.,3.,dw)*(dw<34)      # 湖边的陡坡：放真的石头、灌木和蕨，不只靠一张糊的贴图
for k in range(5): scatter(f'rock{k}',22,steep*1.,1.0,2.7,2.6,dy=-.25)
for k in range(5):                                        # 离路近的地方，一整块的大石头换成大小几块挨着的一堆，轮廓碎一点、缝里长草
  L5=P.get(f'rock{k}',[]); big5=[q for q in L5 if q[4]>1.22 and at(dw,q[0],q[2])<19]; P[f'rock{k}']=[q for q in L5 if not(q[4]>1.22 and at(dw,q[0],q[2])<19)]
  for q in big5:
    x,z,a0=q[0],q[2],R.random()*6.283; add(f'rock{(k+1)%5}',x,z,R.uniform(1.0,1.18),dy=-.10)
    for j in range(5): a=a0+j*1.2566+R.normal(0,.25); d=R.uniform(.78,1.25)*(.62+.24*q[4]); add(f'rock{(k+j)%5}',x+np.cos(a)*d,z+np.sin(a)*d,[.86,.52,.72,.40,.62][j]*R.uniform(.88,1.12),dy=-.10)
    for j in range(4): a=a0+.6+j*1.5708+R.normal(0,.3); d=R.uniform(1.1,1.6)*(.62+.24*q[4]); add(['fern','bushC','grL','bushA'][j],x+np.cos(a)*d,z+np.sin(a)*d,R.uniform(.75,1.15),dy=-.04)
scatter('bushA',74,steep*1.,.9,1.6,1.9); scatter('bushC',84,steep*1.,.9,1.5,1.5); scatter('azal',22,steep*1.,.9,1.4,2.6); scatter('fern',110,steep*1.,.9,1.6,1.0); scatter('grassT',700,ss(.30,.48,slope)*ss(1.5,1.1,slope)*(sd>.4)*(dw<40)*1.,.7,1.4,.55); scatter('grL',60,steep*1.,.8,1.3,1.5)
glade=((XX>18)&(XX<30)&(ZZ>-8)&(ZZ<7.5)&(dw>1.6)).astype(np.float32)*dry; scatter('bushA',10,glade,.9,1.5,2.2); scatter('azal',7,glade,.9,1.3,2.2); scatter('grL',12,glade,.8,1.2,1.4)
# 出口楼梯两边清空；树岛东南角的灌木不压到水上
LAND=('fern','grL','grassT','bushA','bushB','bushC','azal','azal_b','flW','flY','flB','flP')
RK=np.array([(q[0],q[2],q[4]) for k in range(5) for q in P.get(f'rock{k}',[])]); P['mush']=[q for q in P.get('mush',[]) if np.min(np.hypot(RK[:,0]-q[0],RK[:,1]-q[2])-.75*RK[:,2])>.12]      # 蘑菇不长进石头里
for k in LAND: P[k]=[q for q in P.get(k,[]) if at(sd,q[0],q[2])>.16]          # 花草不长在水里
def keep_(k,q): x,z,s_=q[0],q[2],q[4]; u=(x-9.5)*.929-(z+82.4)*.371; w=abs((x-9.5)*.371+(z+82.4)*.929); big=k in('bushA','bushB','bushC','grL','azal','azal_b','fern','grassT') or k[:4]=='rock' or k[:4]=='bamb'; return not(big and -1.<u<12.5 and w<1.55+.85*s_) and not(k in('oak','pine','oakF','pineF') and -1<u<13 and w<3.4) and not(k in('bushA','bushB','azal','azal_b') and at(sd,x,z)<.55)
for k in list(P): P[k]=[q for q in P[k] if keep_(k,q)]
print({k:len(v) for k,v in P.items()})
E.ground_rocks(wet=-.10,flat=-.10)
n=512; c5=S/n; ds=lambda A_:cv2.resize(A_.astype(np.float32),(n,n),interpolation=cv2.INTER_AREA); gx,gz=np.meshgrid(X0+(np.arange(n)+.5)*c5,Z0+(np.arange(n)+.5)*c5); a=np.arctan2(gz+43,gx); dep=ds(np.clip(-.28-H,0,3)); open(OUT+'/flow.bin','wb').write(np.stack([-np.sin(a)*.10*127+128,np.cos(a)*.10*127+128,np.sqrt(dep/3)*255,dep*0],-1).clip(0,255).astype(np.uint8).tobytes())
ao=E.shade([('oak',4.6,.42),('pine',1.8,.42),('oakF',3.4,.5),('pineF',2.,.55),('bamboo',1.7,.42),('bamboo_b',1.6,.42),('bambF',1.9,.42),('bushA',.8,.55),('bushB',.75,.5),('azal',.8,.55),('azal_b',.8,.55),*[(f'rock{k}',.9,.55) for k in range(5)]],
  [*[(t[0],t[1],1.0*t[2],.50) for t in SK],*[(t[0],t[1],3.6*t[2],.26) for t in SK if t[4]!='weep'],(0,-77,3.9,.62),(0,-77,9.,.24)],[(3.6,39.5,4.2,4.2,0,.7,.35),(-11,-5,1.9,1.,0,.4,.5),(3.5,13.1,1.6,.8,-.16,.35,.5)])
CH=np.array([(q[0],q[2]) for k in 'ABCDEFGH' for q in P.get('sk'+k,[])])                 # 绿树不和樱花树长在一起，枝叶不穿来穿去
for t,d_ in(('oak',5.4),('oakF',5.4),('pine',4.2),('pineF',4.2)): P[t]=[q for q in P.get(t,[]) if np.min(np.hypot(CH[:,0]-q[0],CH[:,1]-q[2]))>d_*min(1.1,max(.8,q[4]))]
for t in('oak','oakF'):                                   # 绿树换成自己长的三种（sak_green.py）：叶子和树干各一份，朝向一样
  for q in P.pop(t,[]):
    k='KMN'[int(q[5]*9973)%3]; s_=q[4]*dict(K=.98,M=1.10,N=.98)[k]; [P.setdefault(n,[]).append([q[0],q[1],q[2],q[3],s_,q[5]]) for n in('g'+k,'gt'+k)]
E.maps(ao,ws,wr,wp); E.mesh(bed=(sd<-2.6)&(H<-1.0),max_error=.030); E.write()
