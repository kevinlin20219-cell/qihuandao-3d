"""样品一的岩壁：桥对面、桥的右手边一段（x 2–36），四件拼起来，两种模型。拿掉这一段嵌在崖上的旧石板，原来长在崖上的草木挪到新的台子上。"""
import os,sys,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); import heropack
# 模型, x, 崖顶高度, z, 朝向, 大小
W=[('wallB',7.05,1.42,-70.95,.03,1.),('wallA',15.35,1.45,-71.45,-.05,1.02),('wallB',24.6,2.55,-71.25,-.10,1.10),('wallA',33.6,3.05,-70.35,.10,1.12)]
def tris():
  R=heropack.read(HERE+'/../../../site/models/hero_v1/hero.wasm'); T=[]
  for k,x,y,z,yw,s in W:
    m=R[k]; p=m['p'].astype(float); c,q=np.cos(yw),np.sin(yw); T.append(np.c_[x+(p[:,0]*c+p[:,2]*q)*s,y+p[:,1]*s,z+(-p[:,0]*q+p[:,2]*c)*s][m['i'].astype(int)])
  return np.concatenate(T)
def go(P,add,drop,xyz):
  T=tris(); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(N,axis=1); N/=A[:,None]+1e-9; lo,hi=T.min(1),T.max(1)
  def tops(x,z):
    """这一点上方到下方有哪些台面 → [(高度, 朝上的程度)]"""
    k=np.where((lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,2]<=z)&(hi[:,2]>=z)&(N[:,1]>.02))[0]; O=[]
    for i in k:
      a,b,c=T[i][:,[0,2]]; D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
      if abs(D)<1e-9: continue
      v=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(z-a[1]))/D; w=((b[0]-a[0])*(z-a[1])-(x-a[0])*(b[1]-a[1]))/D
      if v>=0 and w>=0 and v+w<=1: O.append((T[i][0,1]*(1-v-w)+T[i][1,1]*v+T[i][2,1]*w,N[i,1]))
    return sorted(O,reverse=True)
  for k,x,y,z,yw,s in W: add(k,x,y,z,yw,s,.1)
  drop(('slab','block'),lambda x,y,z:(x>1.6)&(x<38.5)&(z<-60)&(z>-75)&(y<2.5))
  R=np.random.default_rng(7); n=[0,0]
  for k in list(P):
    if k.startswith(('wall','rockA','big','oak','pine','elder','birch','maple','willow','young','broad','isle')): continue
    v=P[k]; p=xyz(v); keep=np.ones(len(v),bool)
    for i in np.where((p[:,0]>1.8)&(p[:,0]<38.3)&(p[:,2]>-73.2)&(p[:,2]<-62)&(p[:,1]<4.6)&(p[:,1]>-11.4))[0]:
      x,y,z=p[i]; t=tops(x,z)
      if not t:
        if 3.4<x<36.4 and z>-71.3 and y>-10.6 and y<1.1: keep[i]=False; n[1]+=1   # 脚下的旧崖面已经沉下去了
        continue
      if t[0][1]>.6 and t[0][0]-.12<y<t[0][0]+.5: continue            # 本来就站在台面上
      if y>t[0][0]+.5 and y>1.2: continue                    # 崖顶上的，不动
      g=[h for h,u in t if u>.80]; j=min(g,key=lambda h:abs(h-y)) if g else None
      if j is None or abs(j-y)>2.6 or k.startswith(('rock','ivy','vfl','grassT','pamp')): keep[i]=False; n[1]+=1
      else: v['p'][i,1]=round((j-.05+256)*128); n[0]+=1
    P[k]=v[keep]
  print('岩壁上的草木：挪到新台子',n[0],'去掉',n[1])
  # 新台子上补几丛：靠里放灌木和树蕨，靠边放蕨和高草；台沿垂一两条藤
  for i in np.where((N[:,1]>.86)&(A>.10))[0]:
    c=T[i].mean(0)
    if c[1]>.6 or c[1]<-9.6 or R.random()>.42: continue
    u=R.random(); add('fern' if u<.60 else 'hosta' if u<.80 else 'bushB',c[0],c[1]-.05,c[2],R.uniform(0,6.28),R.uniform(.55,1.05)*(.62 if u>=.8 else 1),R.random())
