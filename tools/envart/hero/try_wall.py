"""第一章岩壁全换：峡谷两岸（x -98 到 82，跟着拐弯走）和西边天坑靠里的大半圈。沿崖边自动排十种岩壁（五种，各有左右反过来的一份），接缝脚下堆碎石。
拿掉嵌在崖上的旧石板，长在崖上的草木挪到新的台子上，崖沿、台沿重新挂藤。瀑布那一段（x -24 到 -18）的旧地形留着，水要从上面流。
ONLY=near 只换桥右手边一段（样品一原来的范围）。"""
import os,sys,struct,subprocess,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); import heropack, cliffs
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import map_coordinates
G=os.path.abspath(HERE+'/../../..'); KIND=['wall'+c+x for x in('','x') for c in'ABCDE']; NEAR=os.environ.get('ONLY')=='near'
b=subprocess.check_output(['git','-C',G,'show','origin/dev:site/models/ch1_env/terrain.wasm']); a_,c_,_=struct.unpack('<3I',b[:12]); V0=np.frombuffer(b,'<f4',c_//4,12+a_).reshape(-1,3)
xs=np.arange(-111,111.5,.5); zs=np.arange(-141,81.5,.5); H=LinearNDInterpolator(V0[:,[0,2]],V0[:,1])(*np.meshgrid(xs,zs)); H=np.where(np.isfinite(H),H,6.)
hy=lambda x,q:map_coordinates(H,[(np.asarray(q,float)-zs[0])/.5,(np.asarray(x,float)-xs[0])/.5],order=1,mode='nearest')
def sat(rim,x): return rim.s[np.argmin(np.abs(rim.p[:,0]-x))]   # 沿线哪里的横坐标是 x（两岸都是从一头到另一头单调的）
line=lambda p:p[(p[:,0]<-29)|(p[:,0]>-13.5)|(p[:,1]>-60)]   # 北岸溪口往里拐了一截，拉直
R=[cliffs.Rim(line(p),hy) for p,shut in cliffs.rims(H,xs,zs,hy) if not shut and np.ptp(p[:,0])>200]; north,south=sorted(R,key=lambda r:r.p[np.argmin(np.abs(r.p[:,0])),1])
pit=min((cliffs.Rim(p,hy,shut=True) for p,shut in cliffs.rims(H,xs,zs,hy,-2.) if shut and np.linalg.norm(p.mean(0)-[-45,-7])<8),key=lambda r:-r.L)
Y0=-10.72
class Bank:
  """一段岸：崖边线、换哪一截、崖脚高度、留空哪几截"""
  def __init__(s,rim,s0,s1,base,skip=(),low=(),seed=0,mid=None,drop=.15,**k):
    s.rim,s.s0,s.s1,s.base,s.skip=rim,min(s0,s1),max(s0,s1),base,[(min(a),max(a)) for a in skip]; s.W,s.T=cliffs.lay(rim,s.s0,s.s1,KIND,base,seed,mid,drop,[(min(a,b),max(a,b),v) for a,b,v in low],s.skip,**k)
  def off(s,x,z,pad=0.):
    """在不在换掉的范围里；离崖边多远"""
    o,i,d=s.rim.near(x,z); q=s.rim.s[i]; m=(q>s.s0+pad)&(q<s.s1-pad)&(d<12)
    for a,b in s.skip: m&=~((q>a-pad)&(q<b+pad))
    return m,o,i
N_=lambda x:sat(north,x); S_=lambda x:sat(south,x)
if NEAR: BANKS=[Bank(north,N_(2.),N_(43.),Y0,seed=3)]
else:
  pi=pit.p[:,0]<-37.; k=np.where(pi)[0]; roll=k[0] if not pi[0] else 0
  BANKS=[Bank(north,N_(-98.),N_(82.),Y0,skip=[(N_(-24.0),N_(-18.0))],low=[(N_(-4.6),N_(4.6),.50)],seed=3,mid=N_(0.)),Bank(south,S_(-98.),S_(82.),Y0,low=[(S_(-4.6),S_(4.6),.50)],seed=11,mid=S_(0.))]
  # 天坑：一圈是闭合的，把起点转到东边（不换的那一侧）再当成一段
  j=int(np.argmax(pit.p[:,0])); 
  for a in('p','n'): setattr(pit,a,np.roll(getattr(pit,a),-j,axis=0))
  pit.__dict__.pop('t',None); w=np.where(pit.p[:,0]<-37.)[0]; BANKS.append(Bank(pit,pit.s[w[0]],pit.s[w[-1]],-13.4,seed=21,drop=.6,H0=12.3,tal=-11.15,gap=.45))
for q_ in BANKS: q_.W=[('wallC',)+tuple(w)[1:] if w[0].startswith('wallE') and np.hypot(w[1]-8.82,w[3]+50.42)<.6 else w for w in q_.W]   # 桥头右手边最近的一段：斜层那种正对镜头是个大鼓面，换成坍口
for q_ in BANKS: q_.W=[('wallAx',)+tuple(w)[1:] if w[0]=='wallDx' and np.hypot(w[1]+47.36,w[3]+57.67)<.6 else w for w in q_.W]   # 瀑布左边远处那段碎块太多，挤成一团
W=[w for q in BANKS for w in q.W]; S=[t for q in BANKS for t in q.T]
def tris(L):
  R=heropack.read(HERE+'/../../../site/models/hero_v1/hero.wasm'); T=[]
  for k,x,y,z,yw,s,*_ in L:
    m=R[k]; p=m['p'].astype(float); c,q=np.cos(yw),np.sin(yw); T.append(np.c_[x+(p[:,0]*c+p[:,2]*q)*s,y+p[:,1]*s,z+(-p[:,0]*q+p[:,2]*c)*s][m['i'].astype(int)])
  return np.concatenate(T)
class Tops:
  def __init__(s,T):
    s.T=T; s.N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); s.A=np.linalg.norm(s.N,axis=1); s.N/=s.A[:,None]+1e-9; s.lo,s.hi=T.min(1),T.max(1); s.B={}
    for i in np.where(s.N[:,1]>.02)[0]:   # 一米一格先分好，找起来快
      for u in range(int(np.floor(s.lo[i,0])),int(np.floor(s.hi[i,0]))+1):
        for v in range(int(np.floor(s.lo[i,2])),int(np.floor(s.hi[i,2]))+1): s.B.setdefault((u,v),[]).append(i)
  def at(s,x,z):
    """这一点从上到下有哪些台面 → [(高度, 朝上的程度)]"""
    O=[]
    for i in s.B.get((int(np.floor(x)),int(np.floor(z))),()):
      if not(s.lo[i,0]<=x<=s.hi[i,0] and s.lo[i,2]<=z<=s.hi[i,2]): continue
      t=s.T[i]; ax,az,bx,bz,cx,cz=t[0,0],t[0,2],t[1,0],t[1,2],t[2,0],t[2,2]; D=(bx-ax)*(cz-az)-(cx-ax)*(bz-az)
      if abs(D)<1e-9: continue
      v=((x-ax)*(cz-az)-(cx-ax)*(z-az))/D; w=((bx-ax)*(z-az)-(x-ax)*(bz-az))/D
      if v>=0 and w>=0 and v+w<=1: O.append((t[0,1]*(1-v-w)+t[1,1]*v+t[2,1]*w,s.N[i,1]))
    return sorted(O,reverse=True)
def go(P,add,drop,xyz):
  T=Tops(tris(W+S)); r=np.random.default_rng(7); n=[0,0,0]
  for k,x,y,z,yw,s,*_ in W+S: add(k,x,y,z,yw,s,.1)
  mine=lambda v,pad=0.: [(q,*q.off(v[:,0],v[:,2],pad)) for q in BANKS]
  for k in list(P):
    if k.startswith(('wall','rockA','rootA','talus','oak','pine','elder','birch','maple','willow','young','broad','isle','arch')): continue
    v=P[k]; p=xyz(v); keep=np.ones(len(v),bool)
    if k in('slab','block'): P[k]=v[:0] if not NEAR else v[~((p[:,0]>1.6)&(p[:,0]<44.5)&(p[:,2]<-60)&(p[:,2]>-75))]; print('旧石板拿掉',len(v)-len(P[k])); continue
    for q,m,o,_ in mine(p):
      if k.startswith(('big','rock')):   # 崖上、崖脚、崖沿的旧石头；桥头两边的和能走到的地方不动（那里有碰撞）
        sm=k.startswith('rock'); walk=(np.abs(p[:,0])<18.5)&(o<(-.95 if sm else -.15)); g=m&(o>-1.4)&(o<6.2)&(p[:,1]<(3.7 if sm else 1.9))&~walk&~((np.abs(p[:,0])<3.2)&(p[:,1]>.8)); g|=m&sm&(o>-1.8)&(p[:,1]<hy(p[:,0],p[:,2])-.15); keep[g]=False; n[2]+=int(g.sum()); continue
      for i in np.where(m&(o>-2.2)&(o<6.8)&(p[:,1]<5.2)&(p[:,1]>q.base+.5))[0]:
        x,y,z=p[i]; t=T.at(x,z)
        if not t:
          if o[i]>-.3 and y<1.: keep[i]=False; n[1]+=1   # 脚下的旧崖面已经沉下去了
          continue
        if t[0][1]>.6 and t[0][0]-.12<y<t[0][0]+.5: continue            # 本来就站在台面上
        if y>t[0][0]+.5 and y>1.2: continue                             # 崖顶上的，不动
        g=[h for h,u in t if u>.80]; j=min(g,key=lambda h:abs(h-y)) if g else None
        if j is None or abs(j-y)>2.6 or k.startswith(('ivy','vfl','grassT','pamp','tfern')): keep[i]=False; n[1]+=1
        else: v['p'][i,1]=round((j-.05+256)*128); n[0]+=1
    P[k]=v[keep]
  print('岩壁',len(W),'块，碎石堆',len(S),'；草木挪到新台子',n[0],'去掉',n[1],'；旧石头拿掉',n[2])
  A,N,C=T.A,T.N,T.T.mean(1)
  up_=np.where(N[:,1]>.84)[0]; near=lambda c:up_[(np.abs(C[up_,0]-c[0])<.7)&(np.abs(C[up_,2]-c[2])<.7)&(np.abs(C[up_,1]-c[1])<.4)]
  for i in np.where((N[:,1]>.86)&(A>.10)&(C[:,1]<.4)&(C[:,1]>-9.4)&~((np.abs(C[:,0])<2.)&(C[:,1]>-1.8)))[0]:   # 台面上：蕨、玉簪、小灌木，有的台面空着
    if r.random()>.24 or A[near(C[i])].sum()<.9: continue   # 台面太小的不种：叶子会从石面里戳出来，像贴纸
    u=r.random(); add('fern' if u<.62 else 'hosta' if u<.80 else 'bushB',C[i,0],C[i,1]-.05,C[i,2],r.uniform(0,6.28),r.uniform(.5,1.05)*(.60 if u>=.8 else 1),r.random())
  for i in np.where((N[:,1]>.80)&(A>.05)&(np.abs(C[:,0])<6.2)&(np.abs(C[:,0])>2.3)&(C[:,1]>.0)&(C[:,1]<1.42))[0]:   # 桥头底下那块的顶面离镜头近：种满一点
    if any(-.2<q.rim.near(C[i:i+1,0],C[i:i+1,2])[0][0]<4.5 for q in BANKS[:2]) and r.random()<.55: u=r.random(); add('fern' if u<.35 else 'hosta' if u<.5 else 'grassT' if u<.85 else 'flW',C[i,0],C[i,1]-.05,C[i,2],r.uniform(0,6.28),r.uniform(.55,1.),r.random())
  for q in BANKS[:2]:   # 桥头两边的坡离镜头近：几丛矮灌木盖住
    for sx in(-1,1):
      for _ in range(7):
        x=sx*r.uniform(2.9,6.6); i=np.argmin(np.abs(q.rim.p[:,0]-x)); u=q.rim.p[i]+q.rim.n[i]*r.uniform(.3,3.0); t=T.at(*u)
        if t and t[0][0]>.1 and t[0][1]>.8: add('bushA' if r.random()<.7 else 'fern',u[0],t[0][0]-.08,u[1],r.uniform(0,6.28),r.uniform(.42,.72),r.random())
  for q,w_ in zip(BANKS[:2],(17.5,20.)):   # 人走得到的崖边：岩壁顶上照旁边的密度种满真的草，不然脚底下是一块平地毯
    d_,i,_=q.rim.near(C[:,0],C[:,2]); f=np.where((np.abs(C[:,0])<w_)&(np.abs(C[:,0])>1.22)&(d_>-.7)&(d_<np.where(np.abs(C[:,0])<7.,4.,2.6))&(N[:,1]>.70)&(C[:,1]>-.5)&(np.abs(C[:,2]-q.rim.p[i,1])<4.))[0]; f=np.array([j for j in f if A[near(C[j])].sum()>1.0],int)   # 石面上一个小缺口不种：叶子会从正面戳出来
    for k,den,a,b in(('grass',7.,.55,1.0),('grassT',.9,.45,.85)):
      for j in np.repeat(f,r.poisson(A[f]*den*np.where(np.abs(C[f,0])<7.,3.2,1.))):
        u,v_=r.random(2); u,v_=(u,v_) if u+v_<1 else (1-u,1-v_); c=T.T[j,0]*(1-u-v_)+T.T[j,1]*u+T.T[j,2]*v_; add(k,c[0],c[1]-.05,c[2],r.uniform(0,6.28),r.uniform(a,b),r.random())
  for q in BANKS:   # 还漏的小缝，拿藤盖住
    L={}
    for s_,_,y in cliffs.holes(q.rim,T.T,q.s0,q.s1,max(q.base,-10.7)+.4,.2 if q.rim is not pit else -.6,[(a-.4,b+.4) for a,b in q.skip],back=-.77): L.setdefault(round(s_/2.4),[]).append((s_,y))
    for v in L.values(): s_,y=np.mean([a[0] for a in v]),max(a[1] for a in v); p,d=q.rim.at(s_); add('ivy',p[0]+d[0]*.35,y+.45,p[1]+d[1]*.35,float(np.arctan2(d[0],d[1])+r.normal(0,.2)),r.uniform(.8,1.2),r.random()); print('盖住小缝',np.round([p[0],y,p[1]],1))
  def edge(x,z,h,d):   # 从台面往外走到真正的边上，藤才不会贴在石面当中
    for _ in range(40):
      t=T.at(x+d[0]*.08,z+d[1]*.08)
      if not t or t[0][0]<h-.45: return x,z,h
      x+=d[0]*.08; z+=d[1]*.08; h=t[0][0]
  m=k=e=0
  for q in BANKS:
    s=q.s0+1.
    while s<q.s1-1.:
      p,d=q.rim.at(s); ok=not any(a-1<s<b+1 for a,b in q.skip) and not(abs(p[0])<3.4 and q.rim is not pit)
      if ok:
        for j in range(r.integers(1,4)):
          u=p+np.array([-d[1],d[0]])*r.normal(0,.5); g=None; top=max(-.9,float(hy([p[0]-d[0]*1.2],[p[1]-d[1]*1.2])[0])-1.15)   # 只从崖顶那一圈往下垂，不从半腰的小坎上垂
          for w in np.arange(3.6,-1.2,-.15):   # 从外往里找到第一块够高的顶面
            t=T.at(*(u+d*w))
            if t and t[0][0]>top and t[0][1]>.8: g=(*(u+d*w),t[0][0]); break
          if g: add('ivy',g[0]+d[0]*.10,g[2]+r.uniform(-.06,.05),g[1]+d[1]*.10,float(np.arctan2(d[0],d[1])+r.normal(0,.22)),r.uniform(.45,1.25),r.random()); m+=1
      s+=r.uniform(.7,1.4) if r.random()<.80 else r.uniform(1.6,2.6)
    for w_,x,y,z,yw,sc,s in q.W:   # 每块岩壁：台沿垂一两条短藤；隔一块种一棵树蕨，给崖壁一个大小参照
      d=np.array([np.sin(yw),np.cos(yw)]); f=np.where((N[:,1]>.88)&(A>.18)&(C[:,1]<y-2.4)&(C[:,1]>max(q.base+1.6,-9.3))&(np.hypot(C[:,0]-x,C[:,2]-z)<5.4))[0]
      f=np.array([i for i in f if A[f][(np.hypot(C[f,0]-C[i,0],C[f,2]-C[i,2])<1.)&(np.abs(C[f,1]-C[i,1])<.5)].sum()>1.9],int)   # 台面够大才挂，不然像凭空贴在石面上
      for i in r.permutation(f)[:0]:   # 半腰台沿不垂藤了：远看像贴在石面当中
        g=edge(C[i,0],C[i,2],C[i,1],d)
        if g and np.hypot(g[0]-C[i,0],g[1]-C[i,2])<1.4: add('ivy',g[0]+d[0]*.10,g[2]-.02,g[1]+d[1]*.10,float(yw+r.normal(0,.25)),r.uniform(.55,.95),r.random()); k+=1
      if len(f) and r.random()<.5: i=f[np.argmax(A[f])]; c=C[i]-np.array([d[0],0,d[1]])*.15; add('tfern',c[0],c[1]-.12,c[2],r.uniform(0,6.28),r.uniform(.55,.86),r.random()); e+=1
  print('崖沿的藤',m,'台沿的藤',k,'树蕨',e); up=gone=0
  for k in list(P):   # 收尾：头顶上压着石头的草木，埋得浅的抬到面上，埋得深的拿掉（看不见，还会从石头侧面戳出几片叶子）
    if k.startswith(('wall','talus','rock','big','root','peb','step','ivy','vfl','oak','pine','elder','birch','maple','willow','young','broad','isle','arch','slab','block')): continue
    p=xyz(P[k]); keep=np.ones(len(p),bool); g=np.zeros(len(p),bool)
    for q in BANKS: m_,o,_=q.off(p[:,0],p[:,2]); g|=m_&(o>-1.5)
    for i in np.where(g)[0]:
      a=[t for t in T.at(p[i,0],p[i,2]) if t[0]>p[i,1]+.10]
      if not a or a[-1][0]-p[i,1]>2.2: continue
      if len(a)==1 and a[0][0]-p[i,1]<.45 and a[0][1]>.70: P[k]['p'][i,1]=round((a[0][0]-.05+256)*128); up+=1
      else: keep[i]=False; gone+=1
    P[k]=P[k][keep]
  for k in('bushA','bushB'):   # 崖壁半腰上的大灌木：没有台子托着，像飘在石面上
    if k in P: p=xyz(P[k]); g=np.zeros(len(p),bool); [g.__ior__(q.off(p[:,0],p[:,2])[0]&(q.off(p[:,0],p[:,2])[1]>-.5)&(p[:,1]<-1.)&(p[:,1]>q.base+2.)) for q in BANKS]; print('半腰的灌木',k,g.sum()); P[k]=P[k][~g]
  print('压在石头里的草木：抬起来',up,'拿掉',gone)
def sink(f):
  """旧崖面平着往后推到新岩壁里面（只动看得见的地形，不动碰撞；这里人走不到），不然旧台子会从新岩壁前面戳出来。高低不变，万一哪里有缝，看到的也还是石头。水面附近的旧崖脚压到水下去，不然会从新石头中间露出一块块黄的"""
  b=bytearray(open(f,'rb').read()); a,c,_=struct.unpack('<3I',b[:12]); V=np.frombuffer(b,'<f4',c//4,12+a).reshape(-1,3).copy(); n=0
  for q in BANKS:
    m,o,i=q.off(V[:,0],V[:,2],1.1); d=q.rim.n[i]; head=(np.abs(V[:,0])<2.8)&(q.rim is not pit); g=m&(o>-.8)&(o<9.)&(V[:,1]<1.05)&(V[:,1]>q.base)&~(head&(V[:,1]>-1.2)); t=(o[g]+.8)*.98; V[g,0]-=d[g,0]*t; V[g,2]-=d[g,1]*t
    k=m&~g&~head&(o>-.95)&(o<3.)&(V[:,1]>1.0); V[k,0]-=d[k,0]*(o[k]+.95); V[k,2]-=d[k,1]*(o[k]+.95); n+=int(g.sum())   # 崖顶的边往里收到岩壁草皮底下；桥头那一小段土沿不动
  w=np.zeros(len(V),bool)
  for q in BANKS[:2]: m,o,_=q.off(V[:,0],V[:,2],1.1); w|=m&(o>.1)&(o<9.)&(V[:,1]<=q.base)&(V[:,1]>-12.)
  V[w,1]-=1.1; print('压到水下的旧崖脚',int(w.sum()))
  b[12+a:12+a+c]=V.astype('<f4').tobytes(); open(f,'wb').write(b); print('往后推的地形点',n)
if __name__=='__main__':
  import collections; print(collections.Counter(w[0] for w in W)); [print(w[0],np.round(w[1:],2).tolist()) for w in W]; T=tris(W); g=hy(pit.p[:,0]-pit.n[:,0]*1.5,pit.p[:,1]-pit.n[:,1]*1.5); print('天坑边上的地面',np.percentile(g,[5,50,95]).round(2))
  for n,q in zip(('北岸','南岸','天坑'),BANKS): O=cliffs.holes(q.rim,T,q.s0,q.s1,max(q.base,-10.7)+.4,.2 if n!='天坑' else -.6,[(a-.4,b+.4) for a,b in q.skip],back=-.77); print(n,'漏缝',len(O),sorted({(x,y) for _,x,y in O})[:24])
