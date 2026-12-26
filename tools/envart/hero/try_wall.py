"""样品一的岩壁：桥对面、桥的右手边一段（x 2–42），三种岩壁拼起来，脚下堆碎石。拿掉这一段嵌在崖上的旧石板；原来长在崖上的草木挪到新的台子上，崖沿重新挂藤。"""
import os,sys,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); import heropack
# 模型, x, 崖顶高度, z, 朝向, 大小
W=[('wallB',7.35,1.30,-71.10,.02,1.),('wallA',17.3,1.55,-71.25,-.06,1.04),('wallC',27.7,2.75,-70.75,.05,1.10),('wallB',38.4,3.00,-70.55,.12,1.12)]
Y0=-10.72   # 崖脚碎石滩的高度
S=[('talusA',12.3,Y0+.02,-67.6,.10,1.),('talusA',22.5,Y0-.02,-66.75,3.30,.95),('talusA',32.9,Y0-.02,-66.6,-.15,1.12),('talusA',3.6,Y0-.05,-67.9,2.95,.70),('talusA',18.3,Y0-.10,-66.95,.35,.78)]
X0,X1=2.6,43.
def tris(L):
  R=heropack.read(HERE+'/../../../site/models/hero_v1/hero.wasm'); T=[]
  for k,x,y,z,yw,s in L:
    if k not in R: continue
    m=R[k]; p=m['p'].astype(float); c,q=np.cos(yw),np.sin(yw); T.append(np.c_[x+(p[:,0]*c+p[:,2]*q)*s,y+p[:,1]*s,z+(-p[:,0]*q+p[:,2]*c)*s][m['i'].astype(int)])
  return np.concatenate(T)
class Tops:
  def __init__(s,T): s.T=T; s.N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); s.A=np.linalg.norm(s.N,axis=1); s.N/=s.A[:,None]+1e-9; s.lo,s.hi=T.min(1),T.max(1)
  def at(s,x,z):
    """这一点从上到下有哪些台面 → [(高度, 朝上的程度)]"""
    k=np.where((s.lo[:,0]<=x)&(s.hi[:,0]>=x)&(s.lo[:,2]<=z)&(s.hi[:,2]>=z)&(s.N[:,1]>.02))[0]; O=[]
    for i in k:
      t=s.T[i]; a,b,c=t[:,[0,2]]; D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
      if abs(D)<1e-9: continue
      v=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(z-a[1]))/D; w=((b[0]-a[0])*(z-a[1])-(x-a[0])*(b[1]-a[1]))/D
      if v>=0 and w>=0 and v+w<=1: O.append((t[0,1]*(1-v-w)+t[1,1]*v+t[2,1]*w,s.N[i,1]))
    return sorted(O,reverse=True)
def go(P,add,drop,xyz):
  T=Tops(tris(W+S)); R=np.random.default_rng(7); n=[0,0]
  for k,x,y,z,yw,s in W+S: add(k,x,y,z,yw,s,.1)
  drop(('slab','block'),lambda x,y,z:(x>1.6)&(x<X1+1.5)&(z<-60)&(z>-75)&(y<4.))
  for k in list(P):
    if k.startswith(('wall','rockA','rootA','talus','big','oak','pine','elder','birch','maple','willow','young','broad','isle')): continue
    v=P[k]; p=xyz(v); keep=np.ones(len(v),bool)
    for i in np.where((p[:,0]>X0-.6)&(p[:,0]<X1)&(p[:,2]>-73.4)&(p[:,2]<-62)&(p[:,1]<4.8)&(p[:,1]>-10.2))[0]:
      x,y,z=p[i]; t=T.at(x,z)
      if not t:
        if z>-71.4 and y<1.: keep[i]=False; n[1]+=1   # 脚下的旧崖面已经沉下去了
        continue
      if t[0][1]>.6 and t[0][0]-.12<y<t[0][0]+.5: continue            # 本来就站在台面上
      if y>t[0][0]+.5 and y>1.2: continue                             # 崖顶上的，不动
      g=[h for h,u in t if u>.80]; j=min(g,key=lambda h:abs(h-y)) if g else None
      if j is None or abs(j-y)>2.6 or k.startswith(('rock','ivy','vfl','grassT','pamp','tfern')): keep[i]=False; n[1]+=1
      else: v['p'][i,1]=round((j-.05+256)*128); n[0]+=1
    P[k]=v[keep]
  print('岩壁上的草木：挪到新台子',n[0],'去掉',n[1])
  A,N,C=T.A,T.N,T.T.mean(1)
  # 台面上：靠里的放灌木，别处蕨和玉簪，有的台面空着
  for i in np.where((N[:,1]>.86)&(A>.10)&(C[:,1]<.4)&(C[:,1]>-9.4))[0]:
    if R.random()>.30: continue
    u=R.random(); add('fern' if u<.62 else 'hosta' if u<.80 else 'bushB',C[i,0],C[i,1]-.05,C[i,2],R.uniform(0,6.28),R.uniform(.5,1.05)*(.60 if u>=.8 else 1),R.random())
  # 树蕨：两棵大台子上，给崖壁一个大小参照
  for x0,x1,h in((5.3,8.6,-4.),(24.8,30.8,-6.5),(14.5,20.5,-9.)):
    g=np.where((N[:,1]>.88)&(C[:,0]>x0)&(C[:,0]<x1)&(np.abs(C[:,1]-h)<2.6)&(A>.12))[0]
    if len(g): i=g[np.argmax(A[g])]; c=C[i]; add('tfern',c[0],c[1]-.12,c[2]-.10,R.uniform(0,6.28),R.uniform(.62,.86),R.random()); print('树蕨',c.round(1))
  # 挂藤：从台面往外走到真正的边上再挂，不会贴在石面当中
  def edge(x,z,h):
    for _ in range(40):
      t=T.at(x,z+.08)
      if not t or t[0][0]<h-.45: return z,h
      z+=.08; h=t[0][0]
    return None
  x=X0+.7; m=0
  while x<X1-1.:
    e=np.where((np.abs(C[:,0]-x)<.5)&(C[:,1]>-.6)&(N[:,1]>.85))[0]
    if len(e):
      c=C[e[np.argmax(C[e,2])]]
      for j in range(R.integers(1,4)):
        q=edge(c[0]+R.normal(0,.40),c[2]-.3,c[1])
        if q: add('ivy',c[0]+R.normal(0,.40) if j else c[0],q[1]+R.uniform(-.06,.05),q[0]+.10,R.normal(0,.22),R.uniform(.45,1.25),R.random()); m+=1
    x+=R.uniform(1.0,2.0) if R.random()<.5 else R.uniform(2.6,5.0)
  k=0
  for i in R.permutation(np.where((N[:,1]>.88)&(A>.18)&(C[:,1]<-1.6)&(C[:,1]>-8.5))[0]):   # 大台子边上也垂几条短的
    c=C[i]; q=edge(c[0],c[2],c[1])
    if k>=9: break
    if q and q[0]-c[2]<1.4: add('ivy',c[0],q[1]-.02,q[0]+.10,R.normal(0,.25),R.uniform(.35,.75),R.random()); k+=1
  print('崖沿的藤',m,'台沿的藤',k)
