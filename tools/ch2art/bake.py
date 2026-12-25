#!/usr/bin/env python3
"""布点 + 烘焙：读 terrain.npz，写 place.bin/json、terrain.bin（三角网分块）、nao.png（法线xz+天光遮蔽）、splat.png（路/岩/滩）、tint.jpg、flow.bin"""
import numpy as np, cv2, json, os, struct, subprocess, sys
from scipy.ndimage import gaussian_filter as gf, map_coordinates
OUT=os.environ.get('OUT','/home/claude/w'); T=np.load(OUT+'/terrain.npz'); M=json.load(open(OUT+'/meta.json')); X0,Z0,S=M['X0'],M['Z0'],M['S']
H,sd,dw,wp,wr,ws,slope,pd=[T[k] for k in('H','sd','dw','wp','wr','ws','slope','pd')]; N=H.shape[0]; C=S/N; cl=T['cl']; upr=T['upr']; inw=T['inw']; rap=T['rap']; de=T['de']
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
R=np.random.default_rng(5)
def at(A,x,z): 
  i=np.clip(((np.asarray(x)-X0)/C).astype(int),0,N-1); j=np.clip(((np.asarray(z)-Z0)/C).astype(int),0,N-1); return A[j,i]
def hy(x,z): return map_coordinates(H,[(np.atleast_1d(z)-Z0)/C-.5,(np.atleast_1d(x)-X0)/C-.5],order=1,mode='nearest')
KEEP=[(-12.5,26.5,1.9),(-14,25,1.6),(-12,15,.9),(-9,4,1.6),(-10,-8,.9),(-12,7,1.5),(-13.4,8,1.3),(-7.6,11,2.0),(-7,6,2.0),(-7,-16,1.5),(-5.9,-16,1.2),(7,-16,1.5),(7.2,-8,1.4),(-7,-8,1.6),(-11.2,13.2,1.4),
 (30.6,55.5,2.1),(39,50.9,.9),(32.9,56,.9),(43.8,50.9,.9),(31.5,48.6,2.2),(37.6,74,.6),(42.4,74,.6),(-16,-1,.8),(-20,13,.8),(16,4,.8),(11,-13,.8),(-13,-12,.8),(-15.5,-18,.8),(-20,-6,.7),(-19,-14,2.9),(-16.6,-14,1.3),(-7.5,-24,2.6),(7.5,-24,2.6),(39,66,1.6),(39,72,2.0)]
K=np.array(KEEP)
def ok(x,z,r=0,scale=1.): return np.all(np.hypot(x-K[:,0],z-K[:,1])>K[:,2]*scale+r)
P={}
def add(t,x,z,s,yaw=None,dy=0.):
  if t[:4]=='rock':  # 石头底（模型 -0.12 处）要低于四周 8 个方向的地面，坡上、岸边都不露圆底
    a_=np.arange(8)*.785; lo=float(np.min(hy(x+np.cos(a_)*s*.72,z+np.sin(a_)*s*.72))); h0=float(hy(x,z)[0]); dy=max(min(dy,lo-h0+.06*s),-.62*s)
  if t in('pine','oak','birch','cherry','willow'): dy-=min(float(at(slope,x,z)),1.)*.32*s
  P.setdefault(t,[]).append([x,float(hy(x,z)[0])+dy,z,R.random()*6.283 if yaw is None else yaw,s,R.random()])
def scatter(t,n,w,smin,smax,mind,r=0,dy=0.,kscale=1.,against=(),clump=None,sfun=None,free=False):
  """按权重图 w 泊松撒点；mind 同类最小间距；against=[(类型,距离)]"""
  w=np.clip(w,0,None).astype(np.float64); p=w.ravel().cumsum(); pts=[];tries=0
  if p[-1]<=0: return
  grid={}; cs=max(mind,.05)
  oth=[(np.array([q[:3] for q in P[a]])[:,[0,2]],d) for a,d in against if P.get(a)]
  while len(pts)<n and tries<n*12:
    B=4096; k=np.searchsorted(p,R.random(B)*p[-1]); jx=R.random((B,2))
    for q in range(B):
      tries+=1; j,i=divmod(int(k[q]),N); x=X0+(i+jx[q,0])*C; z=Z0+(j+jx[q,1])*C; c=(int(x//cs),int(z//cs)); bad=False
      for a in(-1,0,1):
        for b in(-1,0,1):
          for (u,v) in grid.get((c[0]+a,c[1]+b),()):
            if (u-x)**2+(v-z)**2<mind*mind: bad=True
      if bad or not ok(x,z,r,kscale): continue
      if t[:4]=='rock' and (at(rd,x,z)<2.3 or (not free and at(inw,x,z))): continue  # 可走区里、木筏航线上一律不撒石头
      if any((np.hypot(A[:,0]-x,A[:,1]-z)<d).any() for A,d in oth): continue
      grid.setdefault(c,[]).append((x,z)); pts.append((x,z)); s=smin+(smax-smin)*R.random()**1.4
      add(t,x,z,s if sfun is None else s*sfun(x,z),dy=dy)
      if len(pts)>=n or tries>=n*12: break
XX,ZZ=np.meshgrid(X0+(np.arange(N)+.5)*C,Z0+(np.arange(N)+.5)*C)
playd=dw  # 到可走区距离
river=(sd<0)&(cl<.5)&(pd>1)
# ---- 主角树（构图用，手摆）----
for t,x,z,s,y in [('oak',-25.6,10,1.35,.4),('oak',-24.8,31.5,1.15,2),('oak',-27,-31,1.3,1.2),('oak',26.3,-5,1.3,3),('oak',25,17.5,1.1,.7),('oak',33.2,73.2,1.12,1.1),('oak',47.2,73.6,1.2,4.2),('oak',27.5,-27,1.05,5),
 ('willow',9.4,20.5,1.1,.5),('willow',-9.5,33.8,1.05,2.2),('willow',9.5,-43.5,1.1,3),('willow',52.6,47.6,1.05,2),
 ('birch',-24.2,2,1.1,0),('birch',-25.4,.2,.95,1),('birch',-23.9,-10,1.0,2),('birch',24.6,4.2,1.05,3),('birch',26,2.4,.9,3),('birch',24.6,-14,1.1,3),('birch',15.5,17.4,1.0,1),('birch',17.4,16.8,.85,1),('birch',26.2,57,1.0,2),('birch',25.4,59.4,.85,2),('birch',52.4,54.6,.9,2),
 ('pine',-9.5,-49.8,1.0,0),('pine',11,-49.6,1.1,0),('pine',14.4,-48.4,.85,0),('pine',-13.2,-48.6,.85,0),('pine',34.4,79,1.0,0),('pine',48.5,79.5,1.05,0)]: add(t,x,z,s,y,dy=-.12)
for t,x,z,s,y in [('cherry',52.8,62.2,1.0,4),('cherry',-24.9,21.6,1.1,1),('cherry',24.6,-18.6,1.0,2),('cherry',30.0,71.4,.95,3),('cherry',-27.2,-13.2,1.08,5)]: add(t,x,z,s,y,dy=-.12)
# ---- 自制小道具：栅栏沿着外缘（正好是看不见的墙）、河沿的灯和路牌、营地、出口花门 ----
def run(x0,z0,x1,z1):
  L=np.hypot(x1-x0,z1-z0); n=max(1,int(round(L/3.0))); yaw=np.arctan2(-(z1-z0),(x1-x0))
  for i in range(n): t=(i+.5)/n; add('fence',x0+(x1-x0)*t,z0+(z1-z0)*t,L/n/3.0,yaw,dy=-.02)
for r in [(-22.4,28.5,-22.4,13.5),(-22.4,5,-22.4,-7),(-24.4,-21,-24.4,-36),(-21.5,30.4,-6.8,30.4),(22.4,4,22.4,-5),(-22.4,-7,-22.4,-11.2),(6.3,-40.4,10,-40.4),(-22.5,-40.4,-13.5,-40.4),(10,-40.4,19,-40.4),(22.4,13,22.4,4),(22.4,-5,22.4,-17),(24.4,-23,24.4,-35),
  (8.5,14.4,20.5,14.4),(27.6,52,27.6,58),(50.4,47.5,50.4,56.5),(50.4,59.5,50.4,67.5),(28.5,68.4,34.8,68.4),(45.2,68.4,49.6,68.4),(35.6,68.4,35.6,74.2),(44.4,68.4,44.4,74.2),(37,45.75,46,45.75),
  (-6.2,22.8,-6.2,19.6),(6.2,-11,6.2,-14),(6.2,-17.8,6.2,-20.8)]: run(*r)
for z in np.arange(5.6,13.2,1.0): add('bushA',-22.9+R.uniform(-.2,.3),z,R.uniform(.8,1.2),dy=-.08)
for z in np.arange(-20.4,-16.4,1.0): add('bushA',-22.9+R.uniform(-.2,.3),z,R.uniform(.8,1.2),dy=-.08)
add('gate',40,74,1.,0.); add('tent',-19.4,26.9,1.,1.72); add('bench',-12.6,28.9,1.,.12); add('bench',-9.7,26.2,.95,1.45); add('stump',-15.6,28.6,.85,1.)
for x,z,y in((-6.3,-1.4,3.14),(-11.9,-5.0,.2),(6.3,-5.2,0),(-11.9,-20.4,.1),(6.35,-22,0),(-6.3,15.6,3.14),(33.3,60.9,2.6),(44.3,60.3,-.8),(-22.2,12.8,0)): add('lamp',x,z,1.,y)
add('sign',-6.35,8.7,1.,2.9); add('sign',35.5,67.7,1.,-1.2); add('sign',6.4,-6.0,1.,.3)
for x,z,y in((-25.6,-27.5,1.2),(25.8,-30,.4),(12.5,16.6,.2),(51.9,57.8,1.4),(-24.2,9.2,1.7)): add('mlog',x,z,1.,y,dy=-.05)
for x,z in((23.9,9.4),(-25.6,-18.8),(27,62),(-24.3,4.4)): add('stump',x,z,1.1)
def segd(ax,az,bx,bz): t=np.clip(((XX-ax)*(bx-ax)+(ZZ-az)*(bz-az))/((bx-ax)**2+(bz-az)**2),0,1); return np.hypot(XX-ax-t*(bx-ax),ZZ-az-t*(bz-az))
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
_RP=[(-3.2,6),(0,11),(0,26),(6,33),(12,37),(22,42),(27,45),(30.4,45.4)]; rd=np.min([segd(*a,*b) for a,b in zip(_RP[:-1],_RP[1:])],axis=0)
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
def tuft(x0,z0,x1,z1,step=.42,p=.75,big=.9):
  for ax,az,bx,bz in((x0,z0,x1,z0),(x1,z0,x1,z1),(x1,z1,x0,z1),(x0,z1,x0,z0)):
    L=np.hypot(bx-ax,bz-az); n=max(1,int(L/step))
    for i in range(n):
      if R.random()>p: continue
      t=(i+R.random())/n; x=ax+(bx-ax)*t+R.normal(0,.06); z=az+(bz-az)*t+R.normal(0,.06)
      if at(wp,x,z)<.55: add('grassT',x,z,R.uniform(.45,.8)*big)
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
for t_,x,z,s in(('rock1',26.6,47.4,1.05),('rock3',25.4,48.5,.7),('rock0',27.2,46.4,.45),('rock4',26.0,46.6,.35)): add(t_,x,z,s,dy=-.28*s)
for x,z in((25.7,47.3),(26.4,48.7),(24.8,47.6)): add('fern',x,z,R.uniform(.9,1.2))
for _ in range(22): a=R.random()*6.28; d=R.uniform(.5,2.3); add('grassT',26.0+np.cos(a)*d,47.4+np.sin(a)*d*.9,R.uniform(.7,1.15))
for x,z in((24.6,48.6),(26.9,49.2)): add('bushA',x,z,.85,dy=-.08)
add('shelf',-8.55,11,1.,0)
for t_,x,z,yw in(('dock',-7,6,0),('crate',-12,7,.06),('trough',-7.6,11,0),('mats',-13.35,8,.4)): P[t_]=[[x,0.,z,yw,1.,.5]]
# 石头逐块检查：转好角度后，朝下的面离地（含水底）不许超过 8 厘米，超了就往下沉；沉到快看不见的删掉
_rk=np.load(OUT+'/rocks.npz'); nd_=0
for k in range(5):
  p_,n_=_rk[f'{k}_p'],_rk[f'{k}_n']; dn=p_[(n_[:,1]<-.12)&(p_[:,1]<.45*p_[:,1].max())]; keep_=[]
  for q in P.get(f'rock{k}',[]):
    c_,s_=np.cos(q[3]),np.sin(q[3]); x=q[0]+(dn[:,0]*c_+dn[:,2]*s_)*q[4]; z=q[2]+(-dn[:,0]*s_+dn[:,2]*c_)*q[4]; gap=float(np.max(q[1]+dn[:,1]*q[4]-hy(x,z)))
    lm_=.02 if q[4]>.85 else .08 # 大石头底边一条缝都看得见，压得更实
    if gap>lm_: q[1]-=min(gap-lm_,.80*q[4]); nd_+=1
    top=q[1]+p_[:,1].max()*q[4]; g0=float(hy(q[0],q[2])[0])
    if top<g0+.10*q[4]+.02 or (g0<-.12 and top<-.16): continue  # 只露一个平顶在水面上的也不要
    keep_.append(q)
  P[f'rock{k}']=keep_
print('下沉的石头',nd_)
# ---- 水边 ----
wet=1.*((sd>-.75)&(sd<.18)&(cl<0)&(XX<60))
scatter('reed',185,wet*np.where((ZZ>-40)&(ZZ<30)&(np.abs(XX)<7),gap*.9,1)*(1-.9*rap)*(np.sin(ZZ*.55+XX)*.5+.5>.42),.75,1.25,.42,kscale=.9)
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
def patches(n,rad,mask):
  w=np.zeros((N,N),np.float32); pr=np.where(mask.ravel())[0]
  for q in R.choice(pr,n,replace=False): j,i=divmod(int(q),N); r=rad*(.6+.8*R.random()); d=np.hypot(XX-xs(i),ZZ-zs(j)); w=np.maximum(w,np.exp(-(d/r)**2*1.5))
  return w
xs=lambda i:X0+i*C; zs=lambda j:Z0+j*C
fm=(dw<7)&gr&(wp<.1)&(ws<.3)&(sd>.6)
for t,n,c in(('flW',420,17),('flY',380,15),('flP',340,13),('flB',300,12)): scatter(t,n,patches(c,1.9,fm)**1.5*(meadow*(dw<9)),.75,1.25,.24,kscale=.7)
gw=~((XX>-8.35)&(XX<-4.4)&(ZZ>4.4)&(ZZ<7.6))*meadow*(np.where(inw,1,ss(16,5,dw)))*(.35+.65*ss(.1,.5,1-wp))
gsc=lambda x,z:float(.72+.5*np.clip(at(dw,x,z)/2.5,0,1)+.25*(1-min(1,max(0,at(sd,x,z))/2)))
play=((np.abs(XX)>6)&(np.abs(XX)<22)&(ZZ>-20)&(ZZ<30)); gw=gw*np.where(play,1.5,1)*np.where(dw>9,.6,1)
scatter('grass',56000,gw,.75,1.3,.165,kscale=.55,sfun=gsc)
scatter('grassT',2600,gw*(ss(-.4,.6,dw-T['din']*.35)*ss(8,3,dw)+.8*(sd<1.6)*(dw<6)),.8,1.35,.6,kscale=.9)
scatter('mush',46,gr*ss(.3,1,dw)*ss(3,1.2,dw)*(1-wp),.7,1.3,1.5)
print({k:len(v) for k,v in P.items()})
# ---- 流向（势流）----
n=512; f=N//n; ds=lambda A:cv2.resize(A.astype(np.float32),(n,n),interpolation=cv2.INTER_AREA); c5=S/n
Rv=np.array(M['river']); from scipy.spatial import cKDTree
gx,gz=np.meshgrid(X0+(np.arange(n)+.5)*c5,Z0+(np.arange(n)+.5)*c5); kd=cKDTree(Rv[:,:2]); _,ii=kd.query(np.stack([gx.ravel(),gz.ravel()],1)); ii=np.clip(ii,1,len(Rv)-2)
tg=Rv[ii+1,:2]-Rv[ii-1,:2]; tg/=np.linalg.norm(tg,axis=1,keepdims=True); side=((gx.ravel()-Rv[ii,0])*tg[:,1]-(gz.ravel()-Rv[ii,1])*tg[:,0]).reshape(n,n)
wat=ds(river)>.5; RK=[(1.0,25.0+6*0,0)]
def path(d,u=0):
  Q=np.array([(-3.2,6),(0,11),(0,26),(6,33),(12,37),(22,42),(27,45),(30.4,45.4)],float); 
  for a,b in zip(Q[:-1],Q[1:]):
    L=np.linalg.norm(b-a)
    if d<=L: t=(b-a)/L; p=a+t*d; return p,t
    d-=L
  return Q[-1],t
obs=[]
for d,u in((25,1.),(31,-1.),(37,.9)): p,t=path(d); obs.append((p[0]+t[1]*u,p[1]-t[0]*u,1.0)); obs.append((p[0]-t[1]*u,p[1]+t[0]*u,.0))
psi=np.where(side>0,1.,0.); ps=np.clip(.5+side/10,0,1); ps=np.where(wat,ps,psi)
for it in range(2500):
  q=.25*(np.roll(ps,1,0)+np.roll(ps,-1,0)+np.roll(ps,1,1)+np.roll(ps,-1,1)); ps=np.where(wat,q,psi)
ps=gf(ps,1.); vz,vx=-np.gradient(ps,axis=1),np.gradient(ps,axis=0); sp=np.hypot(vx,vz)+1e-6
al=(vx*tg[:,0].reshape(n,n)+vz*tg[:,1].reshape(n,n)).sum(); vx,vz=(vx,vz) if al>0 else(-vx,-vz)
spd=np.clip(sp/np.percentile(sp[wat],97),.12,1); fx,fz=vx/sp*spd,vz/sp*spd
dep=ds(np.clip(np.where(pd<1,-.12,-.35)-H,0,3)); # 水里的石头四周也算「浅」：着色器就会在石头边上画一圈细水沫
for k_ in P:
  if k_[:4]!='rock' and k_!='reef': continue
  for q in P[k_]:
    if q[4]<.38 or at(sd,q[0],q[2])>.5 or q[1]+q[4]<-.40: continue
    ci,cj=(q[0]-X0)/c5,(q[2]-Z0)/c5; a_=int(q[4]*2/c5)+3; i0,i1,j0,j1=max(0,int(ci)-a_),min(n,int(ci)+a_),max(0,int(cj)-a_),min(n,int(cj)+a_)
    v_,u_=np.mgrid[j0:j1,i0:i1]; dd=np.hypot(u_+.5-ci,v_+.5-cj)*c5; dep[j0:j1,i0:i1]=np.minimum(dep[j0:j1,i0:i1],np.clip(dd-q[4]*.78,0,None)*.42+.015)
shore=ds(np.clip(-np.where(pd<1.5,pd,sd),0,2)); rp=ds(rap)
fl=np.stack([fx*127+128,fz*127+128,np.sqrt(dep/3)*255,np.clip(shore/2*127,0,127)+128*(0)],-1).clip(0,255).astype(np.uint8); fl[...,3]=np.clip(rp*255,0,255)
open(OUT+'/flow.bin','wb').write(fl.tobytes())
# ---- 天光遮蔽 ----
src=r'''
#include <math.h>
#include <stdlib.h>
void ao(const float*h,int n,float c,float*o){int D=16;for(int j=0;j<n;j++)for(int i=0;i<n;i++){float s=0;for(int d=0;d<D;d++){float a=6.2831853f*(d+.5f*((i*7+j*13)%16)/16.f)/D,dx=cosf(a),dz=sinf(a),m=0;float r=1;for(int k=0;k<14;k++){int x=i+(int)(dx*r),z=j+(int)(dz*r);if(x<0||z<0||x>=n||z>=n)break;float t=(h[z*n+x]-h[j*n+i])/(r*c);if(t>m)m=t;r*=1.42f;}s+=1.f-m/sqrtf(1+m*m);}o[j*n+i]=s/D;}}
'''
open('/tmp/ao.c','w').write(src); subprocess.check_call('gcc -O3 -march=native -ffast-math -shared -fPIC -o /tmp/ao.so /tmp/ao.c -lm',shell=True)
import ctypes; L=ctypes.CDLL('/tmp/ao.so'); m=1024; h1=cv2.resize(H,(m,m),interpolation=cv2.INTER_AREA).astype(np.float32).copy(); ao=np.zeros((m,m),np.float32)
L.ao(h1.ctypes.data_as(ctypes.c_void_p),m,ctypes.c_float(S/m),ao.ctypes.data_as(ctypes.c_void_p)); ao=gf(ao,1.0)
blob=np.zeros((m,m),np.float32); c1=S/m
def bl(t,r,k):
  for x,y,z,yw,s,_ in P.get(t,[]):
    rr=r*s/c1; i,j=(x-X0)/c1,(z-Z0)/c1; a=int(rr*2.2)+2; i0,i1,j0,j1=max(0,int(i)-a),min(m,int(i)+a),max(0,int(j)-a),min(m,int(j)+a)
    if i1<=i0 or j1<=j0: continue
    v,u=np.mgrid[j0:j1,i0:i1]; b=k*np.exp(-((u+.5-i)**2+(v+.5-j)**2)/(rr*rr)); blob[j0:j1,i0:i1]=1-(1-blob[j0:j1,i0:i1])*(1-b)
bl('oak',4.9,.46);bl('willow',4.0,.44);bl('birch',2.3,.34);bl('pine',1.6,.45);bl('oakF',3.4,.5);bl('pineF',2.,.55);bl('bushA',.75,.55);bl('bushB',.7,.5)
for k in range(5): bl(f'rock{k}',.85,.55)
bl('cherry',4.6,.42)
for t_,r_,k_ in(('fence',.55,.22),('lamp',.28,.5),('sign',.28,.5),('stump',.62,.55),('mlog',1.0,.5),('bench',.6,.5),('tent',1.7,.5),('shelf',.6,.35),('reef',.8,.3)): bl(t_,r_,k_)
for x,z in((37.6,74),(42.4,74)): P['_b']=[[x,0,z,0,1,0]]; bl('_b',.45,.55)
P.pop('_b',None)
for x,z,r,k in((-19,-14,2.6,.5),(-12,7,.7,.5),(-7.6,11,1.1,.45),(39,56,3,.35),(-8,-24,1.6,.5),(8,-24,1.6,.5)): P.setdefault('_b',[]);P['_b']=[[x,0,z,0,1,0]]; bl('_b',r,k)
P.pop('_b'); ao=np.clip(ao,0,1)*(1-blob); ao=np.clip(ao,.12,1)
gz_,gx_=np.gradient(gf(H,1.1),C); nl=np.sqrt(gx_**2+gz_**2+1); nx,nz=ds2(-gx_/nl) if False else cv2.resize((-gx_/nl).astype(np.float32),(m,m),interpolation=cv2.INTER_AREA),cv2.resize((-gz_/nl).astype(np.float32),(m,m),interpolation=cv2.INTER_AREA)
u8=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8)
cv2.imwrite(OUT+'/nao.png',np.stack([u8(ao),u8(nz*.5+.5),u8(nx*.5+.5)],-1))
cv2.imwrite(OUT+'/splat.png',np.stack([u8(ws),u8(wr),u8(wp)],-1))
cv2.imwrite(OUT+'/tint.png',u8(cv2.resize(T['col'],(512,512),interpolation=cv2.INTER_AREA)[...,::-1]*.5))
# ---- 三角网 ----
from pydelatin import Delatin
far=np.clip((dw-14)/30,0,1); hm=H*(1-far)+gf(H,9)*far; hm=np.where((sd<-.6)&(cl<0),np.minimum(hm,-1.0),hm).astype(np.float32); K2=2; hs=np.ascontiguousarray(cv2.resize(hm,(N//K2+1,N//K2+1),interpolation=cv2.INTER_LINEAR)); hs[inw_:=cv2.resize(inw.astype(np.uint8),(N//K2+1,N//K2+1),interpolation=cv2.INTER_NEAREST)>0]*=1
wgt=1/(1+3.2*np.clip((cv2.resize(dw,(N//K2+1,)*2)-10)/40,0,1)); 
tin=Delatin((hs*wgt).astype(np.float32),max_error=.05); V=tin.vertices.reshape(-1,3); F=tin.triangles.reshape(-1,3)
mm=N//K2; x=X0+V[:,0]*S/mm; z=Z0+(V[:,1])*S/mm; ii=V[:,0].astype(int); jj=V[:,1].astype(int); 
y=hs[jj,ii]; 
if abs(hs[jj,ii]*wgt[jj,ii]-V[:,2]).max()>1e-2: jj=mm-jj; z=Z0+jj*S/mm; y=hs[jj,ii]; assert abs(y*wgt[jj,ii]-V[:,2]).max()<1e-2
v=np.stack([x,y,z],1); a,b,c=v[F[:,0]],v[F[:,1]],v[F[:,2]]; ny=np.cross(b-a,c-a)[:,1]; F[ny<0]=F[ny<0][:,::-1]
cen=(v[F[:,0]]+v[F[:,1]]+v[F[:,2]])/3; CELL=32; key=((cen[:,0]-X0)//CELL).astype(int)*100+((cen[:,2]-Z0)//CELL).astype(int)
hd=[];blobv=[];blobi=[];vo=io=0
for kx in np.unique(key):
  f_=F[key==kx]; u,inv=np.unique(f_,return_inverse=True); vv=v[u].astype(np.float32); ix=inv.reshape(-1).astype(np.uint16 if len(u)<65536 else np.uint32); assert len(u)<65536
  hd.append([vo,len(u),io,len(ix)]); blobv.append(vv); blobi.append(ix); vo+=len(u); io+=len(ix)
print('terrain tris',len(F),'chunks',len(hd),'verts',vo)
j=json.dumps(dict(chunks=hd)).encode(); j+=b' '*(-len(j)%4); bv=np.concatenate(blobv).tobytes(); bi=np.concatenate(blobi).tobytes()
open(OUT+'/terrain.bin','wb').write(struct.pack('<III',len(j),len(bv),len(bi))+j+bv+bi)
# ---- 远处：浮空岛（带小树）、灯塔（下一章目标）----
for d,u in((25,1),(31,-1),(37,.9)):
  (px,pz),t_=path(d); px+=-t_[1]*u; pz+=t_[0]*u; P.setdefault('reef',[]).append([px,-.92,pz,d*1.3,.98,.5])
  for k in range(2): a=d*2+k*2.4; P['reef'].append([px+np.cos(a)*1.15,-.72,pz+np.sin(a)*1.0,a,.42+.1*k,.5])
def far(t,x,y,z,s,yaw): P.setdefault(t,[]).append([x,y,z,yaw,s,R.random()])
for x,y,z,s in((-70,58,-185,14),(-128,46,-120,10),(104,60,-128,12),(168,50,20,14),(-150,60,40,15),(66,44,205,13)):
  yw=R.random()*6.28; far('isle',x,y,z,s,yw); far('isleV',x,y,z,s,yw)
  for k in range(int(5+s*.7)): a=R.random()*6.28; d=s*.72*np.sqrt(R.random()); far('pineF' if R.random()<.45 else 'oakF',x+np.cos(a)*d,y+s*.09,z+np.sin(a)*d,R.uniform(.55,.95),a)
far('light',103.5,float(hy(103.5,98.5)[0])-.6,98.5,1.35,2.2)
R=np.random.default_rng(612) # 放最后、单独的随机数：不打乱前面已经定稿的布点
scatter('grassT',260,((ZZ>22)&(ZZ<47)&(XX>1)&(XX<30)&(sd>.35)&(sd<6.5)&(slope<.84)&(H>-.1))*1.,.7,1.25,.55,kscale=.9) # 急流两岸的光绿坡：漂流时离得最近，补高草
scatter('fern',16,((ZZ>22)&(ZZ<47)&(XX>1)&(XX<30)&(sd>.5)&(sd<5)&(slope<.7)&(H>-.1))*1.,.8,1.2,1.8)
m_=((XX>5)&(XX<15)&(ZZ>26)&(ZZ<32)&(sd>.25)&(slope<.75))*(.25+wr)
scatter('grassT',95,m_,.75,1.3,.34); scatter('grass',150,m_,.9,1.3,.22); scatter('fern',9,m_,.8,1.15,.9); scatter('flW',16,m_,.8,1.2,.4)
bad=[(k,round(q[0],1),round(q[2],1),round(q[4],2)) for k in P if k[:4]=='rock' for q in P[k] if q[4]>.5 and at(inw,q[0],q[2]) and at(sd,q[0],q[2])>.35 and at(pd,q[0],q[2])>.8 and not(abs(q[0])<6.55 and q[2]<31)]; print('可走区内大石头',bad); assert not bad
order=list(P); j=json.dumps({k:len(P[k]) for k in order}).encode(); j+=b' '*(-len(j)%4)
arr=np.concatenate([np.array(P[k],np.float64) for k in order]); pk=np.zeros(len(arr),dtype=[('p','<u2',3),('s','<u2'),('y','u1'),('r','u1')])  # 每株 10 字节：xyz 量到 8 毫米、大小、朝向、随机数
pk['p']=np.round((arr[:,:3]+256)*128); pk['s']=np.round(arr[:,4]*3000); pk['y']=np.round((arr[:,3]%6.2831853)/6.2831853*255.99-.5).clip(0,255); pk['r']=np.floor(arr[:,5]*255.99)
open(OUT+'/place.bin','wb').write(struct.pack('<I',len(j))+j+pk.tobytes())
np.savez(OUT+'/place.npz',**{k:np.array(v) for k,v in P.items()})
os.system(f'ls -la {OUT}')
