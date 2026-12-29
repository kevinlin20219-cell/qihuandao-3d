#!/usr/bin/env python3
"""第三章换上通用精修的石头、岩壁、阔叶树（tools/envart/hero）。在 pack.py ch3 以后跑，每次重新打包都要再跑一次；从 $OUT 的原布点开始，重复跑结果一样。
石头一对一换：位置、朝向不动，大的换主石 B–F，小的换小石头三种。岩壁沿着陡崖一块接一块排，都在湖对面，人和船到不了。橡树只缩一点，让新树和旧树一样高。碰撞一点没动。"""
import sys,os,json,struct,shutil,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../hero'); import heropack
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from skimage.measure import find_contours
G=os.path.abspath(HERE+'/../../..'); D=G+'/site/models/ch3_env/'; HV=G+'/site/models/hero_v1/'; OUT=os.environ.get('OUT','/home/claude/w3')
for a,b in(('place.bin','place.wasm'),('terrain.bin','terrain.wasm'),('own_models.bin','models.wasm')): shutil.copy(f'{OUT}/{a}',D+b)
DT=np.dtype([('p','<u2',4),('y','u1'),('r','u1')])
b=open(D+'place.wasm','rb').read(); n=struct.unpack('<I',b[:4])[0]; A=np.frombuffer(b,DT,-1,4+n); P={}; o=0
for k,c in json.loads(b[4:4+n]).items(): P[k]=A[o:o+c].copy(); o+=c
xyz=lambda v:v['p'][:,:3]/128.-256
def row(x,y,z,yaw=0.,s=1.,r=.0): a=np.zeros(1,DT); a['p'][0]=[round((x+256)*128),round((y+256)*128),round((z+256)*128),round(s*3000)]; a['y']=round((yaw%(2*np.pi))/(2*np.pi)*255); a['r']=int(r*256); return a
def add(k,*a): P[k]=np.concatenate([P[k],row(*a)]) if k in P else row(*a)
# ---- 模型 ----
KIND=['wall'+c+x for x in('','x') for c in'ABCDE']; BIG=['rockB','rockC','rockD','rockE','rockF']; SM=['pebA','pebB','pebC']
got=heropack.take(HV+'hero.wasm',D+'models.wasm',KIND+BIG+SM+['rockG','talusA','talusAx'])+heropack.take(HV+'trees.wasm',D+'models.wasm',['treeA','treeA_b','treeA_c','treeDF','treeD_bF']); got+=heropack.take(HV+'pines.wasm',D+'models.wasm',['firA','firAF','firA_b','firA_bF','pinA','pinAF'])+heropack.take(HV+'shrub.wasm',D+'models.wasm',['shrA','shrAF','shrA_b','shrA_bF','shrC','shrCF'])+heropack.take(HV+'low.wasm',D+'models.wasm',['shrB*','fernA*','vine*']); print('拷进来',len(got),'个模型')
# ---- 石头一对一 ----
r=np.random.default_rng(31); old=0
for k in('rock0','rock1','rock2','rock3','rock4','block'):
  v=P.pop(k,None)
  if v is None: continue
  s=v['p'][:,3]/3000.; old+=len(v); big=s>=(.72 if k!='block' else .35); t=np.where(big,r.integers(0,5,len(v)),r.integers(0,3,len(v)))
  if k=='block': v['p'][:,3]=np.clip(v['p'][:,3]*1.12,0,65535)
  for g,L in((True,BIG),(False,SM)):
    for i,q in enumerate(L):
      w=v[(big==g)&(t==i)]
      if len(w): P[q]=np.concatenate([P[q],w]) if q in P else w
print('石头',old,'块 ->',{k:len(P[k]) for k in BIG+SM if k in P})
# ---- 橡树：新树高 10 米，旧的 8.3 米 ----
for k in('oak','oakF'): P[k]['p'][:,3]=np.round(P[k]['p'][:,3]*.86)
P['bushA']['p'][:,3]=np.round(P['bushA']['p'][:,3]*.80); P['fern3']['p'][:,3]=np.round(P['fern3']['p'][:,3]*1.35)            # 新灌木高一截，缩一点；新蕨矮一截，放大一点
# ---- 岩壁 ----
T=np.load(OUT+'/terrain.npz'); H=gf(T['H'],2); N=H.shape[0]; C=224/N; X0,Z0=-112,-128
hy=lambda x,z:map_coordinates(H,[(np.asarray(z,float)-Z0)/C-.5,(np.asarray(x,float)-X0)/C-.5],order=1,mode='nearest')
HS=gf(H,10); gz,gx=np.gradient(HS,C); st=gf(np.hypot(*np.gradient(H,C)),8)
at=lambda M,x,z:map_coordinates(M,[[(z-Z0)/C-.5],[(x-X0)/C-.5]],order=1,mode='nearest')[0]
W=[]; S=[]; last=[]
def cover(x,z,g,m=4.3):                                                         # 这一点前面已经有朝向差不多的岩壁挡着
  for w in W:
    f=np.array([np.sin(w[4]),np.cos(w[4])]); e=np.array([x-w[1],z-w[3]])
    if f@g>.62 and abs(e@np.array([f[1],-f[0]]))<m*w[5] and -4.5*w[5]<e@f<4.8*w[5]: return True
  return False
def prof(x,z,g):                                                               # 垂直崖面切一刀：崖顶、崖脚各在哪、多高
  u=np.arange(-9,9.1,.25); h=hy(x+g[0]*u,z+g[1]*u); k=np.gradient(h,.25); c=len(u)//2; m=np.abs(k)>1.0; i=c
  if not m[c-4:c+5].any(): return None
  i=c-4+int(np.argmax(np.abs(k[c-4:c+5]))); a=e=i
  while a>0 and m[a-1]: a-=1
  while e<len(u)-1 and m[e+1]: e+=1
  return u[a],h[a],u[e],h[e]                                                 # u 小的在山上
for lv in(8.,5.,12.,16.):
  for q in sorted(find_contours(H,lv),key=len,reverse=True):
    if len(q)<60: continue
    p=np.c_[X0+(q[:,1]+.5)*C,Z0+(q[:,0]+.5)*C]; p=p[(np.abs(p[:,0])<92)&(p[:,1]>-122)&(p[:,1]<8)]
    if len(p)<40: continue
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; s=0.
    while s<d[-1]:
      x,z=np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1]); g=-np.array([float(at(gx,x,z)),float(at(gz,x,z))]); g/=np.hypot(*g)+1e-6; step=1.
      if float(at(st,x,z))>1.75 and (pr:=prof(x,z,g)):
        ua,ha,ue,he=pr; hh=ha-he; k=float(np.clip(hh/11.2,.42,1.75))
        if hh>4.4 and g@np.array([4.-x,-48.-z])/np.hypot(4.-x,-48.-z)>.10 and not cover(x+g[0]*ua,z+g[1]*ua,g):
          c=[t for t in KIND if t[:5] not in last[-3:]]; t=c[int(r.integers(len(c)))]; last.append(t[:5]); o=.9*k                                          # 往外挪一点，盖住旧崖面
          W.append((t,x+g[0]*(ua+o),ha-.25*k,z+g[1]*(ua+o),float(np.arctan2(g[0],g[1])+r.normal(0,.05)),k,he)); step=2.
      s+=step
def tris(L):
  R=heropack.read(HV+'hero.wasm'); O=[]
  for k,x,y,z,yw,s,*_ in L: m=R[k]; p=m['p'].astype(float); c,q=np.cos(yw),np.sin(yw); O.append(np.c_[x+(p[:,0]*c+p[:,2]*q)*s,y+p[:,1]*s,z+(-p[:,0]*q+p[:,2]*c)*s][m['i'].astype(int)])
  return O
for i,w in enumerate(W):                                                       # 崖脚碎石堆：隔一块放一堆，脚在水边的放到水面
  if i%2: continue
  g=np.array([np.sin(w[4]),np.cos(w[4])]); a=np.array([g[1],-g[0]])*r.choice([-1,1])*4.6*w[5]; x,z=w[1]+g[0]*4.4*w[5]+a[0],w[3]+g[1]*4.4*w[5]+a[1]; S.append((('talusA','talusAx')[int(r.integers(2))],x,float(hy([x],[z])[0])-.25,z,float(w[4]+r.normal(0,.25)),float(r.uniform(.7,1.25)),0.))
for w in W+S: add(w[0],w[1],w[2],w[3],w[4],w[5],.1)
# ---- 旧岩板拿掉；崖面上被新岩壁盖住的草木：有台子的抬到台面，没有的拿掉 ----
TR=tris(W); n=[0,0,0]; WX=np.array([(w[1]+np.sin(w[4])*1.6*w[5],w[3]+np.cos(w[4])*1.6*w[5],w[5]) for w in W])
def tops(i,x,z):
  O=[]
  for t in(TR[k] for k in np.where(np.hypot(WX[:,0]-x,WX[:,1]-z)<6.8*WX[:,2])[0]):
    a,b_,c=t[:,0],t[:,1],t[:,2]; Dn=(b_[:,0]-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(b_[:,2]-a[:,2]); Dn=np.where(np.abs(Dn)<1e-9,1e9,Dn); v=((x-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(z-a[:,2]))/Dn; w=((b_[:,0]-a[:,0])*(z-a[:,2])-(x-a[:,0])*(b_[:,2]-a[:,2]))/Dn; m=(v>=0)&(w>=0)&(v+w<=1)
    if m.any(): nn=np.cross(b_[m]-a[m],c[m]-a[m]); O+=list(zip(a[m,1]*(1-v[m]-w[m])+b_[m,1]*v[m]+c[m,1]*w[m],nn[:,1]/(np.linalg.norm(nn,axis=1)+1e-9)))
  return sorted(O,reverse=True)
v=P.get('slab')
if v is not None: q=xyz(v); m=np.array([np.min(np.hypot(WX[:,0]-a,WX[:,1]-c)/WX[:,2])<8.5 for a,_,c in q]); P['slab']=v[~m]; print('旧岩板拿掉',m.sum(),'还剩',(~m).sum())
for k in list(P):
  if k in KIND or k.startswith(('talus','wall','slab')): continue
  q=xyz(P[k]); keep=np.ones(len(q),bool)
  for i in np.where([len(WX) and np.min(np.hypot(WX[:,0]-a,WX[:,1]-c)/WX[:,2])<6.8 for a,_,c in q])[0]:
    x,y,z=q[i]; t=tops(i,x,z)
    if not t or y>t[0][0]-.15: continue                                        # 本来就在外面或者崖顶上
    g=[h for h,u in t if u>.72]; j=min(g,key=lambda h:abs(h-y)) if g else None
    if k in('oak','oakF','pine','pineF','birch','willow'): j=t[0][0] if t[0][1]>.7 and t[0][0]-y<2.6 else None
    if j is not None and abs(j-y)<3.: P[k]['p'][i,1]=round((j-(.25 if k.startswith(('oak','pine','birch','willow','rock','peb')) else .06)+256)*128); n[0]+=1
    else: keep[i]=False; n[1]+=1
  P[k]=P[k][keep]
print('岩壁',len(W),'块（大小',np.round([min(w[5] for w in W),max(w[5] for w in W)],2),'），碎石堆',len(S),'；草木抬到台面',n[0],'拿掉',n[1])
# ---- 岩壁两头的直边、崖顶的平线：种松树和灌木挡住 ----
rt=np.random.default_rng(77); nt=0
for w in W:
  g=np.array([np.sin(w[4]),np.cos(w[4])]); u=np.array([g[1],-g[0]]); k=w[5]
  for sd in(-1,1):
    e=np.array([w[1],w[3]])+u*sd*6.6*k+g*1.2*k
    if any(v_ is not w and np.hypot(*(np.array([v_[1]+np.sin(v_[4])*1.5*v_[5],v_[3]+np.cos(v_[4])*1.5*v_[5]])-e))<5.4*v_[5] for v_ in W): continue
    for j in range(3): p=e+u*sd*rt.uniform(-.6,1.6)+g*rt.uniform(-1.,3.4)*k; y=float(hy([p[0]],[p[1]])[0]); y>.2 and add('pineF',p[0],y-.25,p[1],rt.uniform(0,6.28),rt.uniform(.95,1.55),rt.random()); nt+=1
  for j in range(int(2+3*k)):
    p=np.array([w[1],w[3]])+u*rt.uniform(-5.2,5.2)*k-g*rt.uniform(1.4,4.2); y=float(hy([p[0]],[p[1]])[0])
    if y<w[2]-1.6: continue
    tr=rt.random()<.45; add('pineF' if tr else 'bushA',p[0],y-.2,p[1],rt.uniform(0,6.28),rt.uniform(.45,.95) if tr else rt.uniform(1.2,2.2),rt.random()); nt+=1
print('挡直边的树和灌木',nt)
# ---- 崖顶打破直线：一块块大石头高低压在边上，藤从边上垂下来；两头堆石头，一级级落到山坡或者水里 ----
rc=np.random.default_rng(88); nc=[0,0]; ow=[None]*len(W)
for i,(w,t) in enumerate(zip(W,TR)):
  g=np.array([np.sin(w[4]),np.cos(w[4])]); u=np.array([g[1],-g[0]]); k=w[5]; q=t.mean(1); al=(q[:,[0,2]]-[w[1],w[3]])@u; ou=(q[:,[0,2]]-[w[1],w[3]])@g
  def face(a,y,h=.8):                                                          # 这个高度上壁面最靠外的地方
    m=(np.abs(al-a)<.7*k)&(np.abs(q[:,1]-y)<h*k); return float(np.quantile(ou[m],.85)) if m.sum()>3 else None
  def crest(a): m=(np.abs(al-a)<.6*k)&(ou>-1.2*k); return float(np.quantile(q[m,1],.97)) if m.sum()>3 else None
  a=-5.*k
  while a<5.*k:
    y=crest(a); s_=float(rc.uniform(.8,2.3))*k**.7
    if y is not None and rc.random()<.80: p=np.array([w[1],w[3]])+u*a+g*rc.uniform(-.6,.5)*k; add(BIG[int(rc.integers(5))],p[0],y-.42*s_+rc.uniform(-.2,.35),p[1],rc.uniform(0,6.28),s_,rc.random()); nc[0]+=1
    if y is not None and rc.random()<.62:
      f=face(a,y-1.2*k)
      if f is not None: s2=float(rc.uniform(1.3,2.6))*k**.6; p=np.array([w[1],w[3]])+u*a+g*(f+.10); add(('vineA','vineB','vineC')[int(rc.integers(3))],p[0],y-.25*k,p[1],w[4]+rc.normal(0,.12),s2,rc.random()); nc[1]+=1
    a+=float(rc.uniform(1.3,2.7))*k
  for sd in(-1,1):
    e=np.array([w[1],w[3]])+u*sd*5.9*k+g*1.6*k
    if any(v_ is not w and np.hypot(*(np.array([v_[1]+np.sin(v_[4])*1.5*v_[5],v_[3]+np.cos(v_[4])*1.5*v_[5]])-e))<5.*v_[5] for v_ in W): continue
    lo=max(float(hy([e[0]],[e[1]])[0]),-.6); H_=w[2]-lo
    for j in range(5): fr=(.82,.60,.40,.22,.06)[j]; s_=float(rc.uniform(1.9,2.9))*max(k,.6); p=e+u*sd*(j*.62*k-.6*k)+g*rc.uniform(-.8,.9)*k; add(BIG[int(rc.integers(5))],p[0],lo+H_*fr-.35*s_,p[1],rc.uniform(0,6.28),s_,rc.random()); nc[0]+=1
print('崖顶和两头的石头',nc[0],'垂藤',nc[1])
# ---- 旧崖面往里推：只动看得见的地形，凡是伸到新岩壁前面的点都推到壁面后头。这里人走不到 ----
b=bytearray(open(D+'terrain.wasm','rb').read()); a_,c_,_=struct.unpack('<3I',b[:12]); V=np.frombuffer(bytes(b),'<f4',c_//4,12+a_).reshape(-1,3).copy()
for w,t in zip(W,TR):
  g=np.array([np.sin(w[4]),np.cos(w[4])]); u=np.array([g[1],-g[0]]); k=w[5]; e=np.c_[V[:,0]-w[1],V[:,2]-w[3]]; ou=e@g; al=e@u; m=(np.abs(al)<5.9*k)&(ou>-1.*k)&(ou<8.*k)&(V[:,1]<w[2]+.3)&(V[:,1]>w[6]-.2)
  if not m.any(): continue
  tl=(t[...,[0,2]]-[w[1],w[3]])@u; to=(t[...,[0,2]]-[w[1],w[3]])@g; ty=t[...,1]
  for i in np.where(m)[0]:                                                     # 从外往里打一条线，第一下打到的壁面在哪
    s_=(tl.min(1)<=al[i])&(tl.max(1)>=al[i])&(ty.min(1)<=V[i,1])&(ty.max(1)>=V[i,1])
    if not s_.any(): continue
    f=float(np.median(to[s_].mean(1)[np.argsort(-to[s_].mean(1))[:3]]))
    if ou[i]>f-.9*k: dq=ou[i]-(f-.9*k); V[i,0]-=g[0]*dq; V[i,2]-=g[1]*dq; n[2]+=1
b[12+a_:12+a_+c_]=V.astype('<f4').tobytes(); open(D+'terrain.wasm','wb').write(b); print('往里推的地形点',n[2])
got_=heropack.take(HV+'green.wasm',D+'models.wasm',['grass','grass_b','grassT','willow*','lily*']); print(len(got_),'个草、柳树、睡莲')   # 通用精修的（12-28）
MO=heropack.read(D+'models.wasm'); no=[k for k in MO if k in('pine_n','pine','pine_b','pine_c','pineF','pineF_b','pineF_c','fern3')]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../ch12'); from tuck import tuck; heropack.write(D+'models.wasm',tuck({k:m for k,m in MO.items() if k not in no})); print('用不上的旧模型拿掉',no)
q=xyz(P['reed']); P['reed']=P['reed'][np.hypot(q[:,0]-35.7,q[:,2]+6.7)>.8]   # 石头小岛右边孤零零一丛，只露出几个黑尖
# 营地开场镜头（ch3_lantern.ts 的 OPEN）右下角被两丛灌木挡住：往右后挪出画面，大的那丛缩小（用户 12-28 19:58）
for k_,x_,z_,to,sz in(('bushA',3.35,45.0,(4.6,.25,44.95),.75),('bushB',2.66,46.58,(3.9,1.02,47.2),.90)):
  q=xyz(P[k_]); m=np.where(np.hypot(q[:,0]-x_,q[:,2]-z_)<.15)[0]; assert len(m)==1,(k_,len(m)); P[k_]['p'][m[0]]=[round(to[0]*128)+32768,round(to[1]*128)+32768,round(to[2]*128)+32768,round(sz*3000)]
for x_,y_,z_,sz,yw in((3.30,.05,45.0,.36,60),(2.70,.28,45.2,.33,190)): V=P['bushA'][:1].copy(); V['p'][0]=[round(x_*128)+32768,round(y_*128)+32768,round(z_*128)+32768,round(sz*3000)]; V['y']=yw; P['bushA']=np.concatenate([P['bushA'],V])   # 原来那丛底下是光土坡，补两小丛矮的，开场画面里看不到
from flat import flat; P=flat(P); P={k:v for k,v in P.items() if len(v)}; h=json.dumps({k:len(v) for k,v in P.items()}).encode(); h+=b' '*(-len(h)%4); open(D+'place.wasm','wb').write(struct.pack('<I',len(h))+h+b''.join(v.tobytes() for v in P.values()))
import subprocess as _sp; _sp.check_call([sys.executable,os.path.dirname(os.path.abspath(__file__))+"/../hero/hew_def.py","put",D+"models.wasm"])   # 通用精修第七轮：石头换成重切的（README「第七轮」）。这一句必须跟在写 models.wasm 后面，不然旧石头会写回来
_sp.check_call([sys.executable,HERE+'/props3.py'])   # 码头、小船、实验台、帐篷重做（12-30）
if __name__=='__main__' and '-v' in sys.argv: [print(w[0],np.round(w[1:],1).tolist()) for w in W]
print({f:os.path.getsize(D+f)//1024 for f in('place.wasm','terrain.wasm','models.wasm')})
