#!/usr/bin/env python3
"""第四章整章评审后的小修（mk4.sh 最后、hero4.py 之后跑一次；在模型包和布点上直接改，不重烘）：
  院子的石板压低埋进土里，缝边长矮草、压碎石；大门上的藤叶减掉一半、分出明暗，门框压深；机器人背上加木花槽，花草一丛一丛；肚子左边那格挂工具和架子。
跑第二遍会先认出已经改过（花槽在不在），直接退出。"""
import os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..',H+'/../hero']; os.environ.setdefault('OUT','/home/claude/w4n')
import heropack as h, lib_bake
from models4 import *
import belly4 as Y
S=H+'/../../../site/models/ch4_env/'; D=S+'models.wasm'; R=h.read(D)
if (R['floor4']['p'][:,2]>37).any() and R['floor4']['p'][R['floor4']['p'][:,2]>37][:,1].max()<.05: sys.exit('已经改过了')
def conv(b): pack({'x':puffize(b.out())},'/tmp/fix4.wasm'); return h.read('/tmp/fix4.wasm')['x']
def join(a,b):
  n=len(a['p']); assert n+len(b['p'])<65535; return {q:np.concatenate([a[q],b[q]+(n if q=='i' else 0)]).astype(a[q].dtype) for q in('p','n','u','c','i')}
# ---- 院子石板：低 2.4 厘米，外沿那圈不再压成黑边 ----
f=R['floor4']; p=f['p'].copy(); c=f['c'].copy(); y=p[:,2]>36.9; p[y,1]-=.024; e=y&(c[:,0]<90); c[e,0]=np.clip(c[e,0].astype(int)+80,0,150); f['p'],f['c']=p,c
# ---- 大门：藤叶减一半（门板和窗格中间减得多），剩下的有明有暗；铁框压深，从玻璃前面跳出来 ----
for k in('doorL','doorR'):
  f=R[k]; r=np.random.default_rng(12); c=f['c'].copy(); t=f['i']; lf=np.where((c[:,3]>=230))[0]; q=lf.reshape(-1,4); assert np.all(np.diff(q)==1); m=-1 if k=='doorR' else 1; dead=np.zeros(len(c),bool); base=c[:,0].astype(float)
  for v in q:
    x,yy,z=f['p'][v].mean(0); x*=m; edge=x<.30 or yy>2.45; kill=r.random()<(.40 if edge else .86)
    if kill: dead[v]=1; continue
    s=.62+.42*r.random()+.16*(yy/2.7-.5); base[v]=np.clip(base[v]*s,60,235); mid=f['p'][v].mean(0); pp=f['p'].copy(); pp[v]=mid+(pp[v]-mid)*(.70+.35*r.random()); f['p']=pp
  w=(c[:,3]<230)&(c[:,1]==0); base[w]*=.66; c[:,0]=np.clip(base,0,255).astype(np.uint8); f['c']=c; f['i']=t[~dead[t[:,0]]]
# ---- 机器人背上：木花槽、土、一丛一丛的花草 ----
XL,XR=Y.XL,Y.XR; b=B(); r=rg(405); x=XL+.05
while x<XR:
  L=min(r.uniform(2.3,3.3),XR-x); beam(b,(x+.02,3.07,.56),(x+L-.02,3.07,.56),.05,.12,k=int(r.integers(4)),ao=r.uniform(.8,1.0)); beam(b,(x+.02,3.14,.545),(x+L-.02,3.14,.545),.09,.03,k=1,ao=1.1); bar(b,(x,3.02,.60),(x,3.155,.60),.05,.03,s=BRASS,up=(0,0,1)); x+=L
for x in np.arange(XL+.3,XR,.42): blob(b,(x,3.09+r.normal(0,.010),.30+r.normal(0,.02)),(.36,.070+.03*r.random(),.17),SOIL,.9,12,6)
Y.bake(b,0,True,.80,.80); R['bellyB']=join(R['bellyB'],conv(b))
b=B(); r=rg(406); x=XL+.6
while x<XR-.3:      # 一丛：中间高两边矮，花高低错开；丛和丛之间露出土
  w=r.uniform(.38,.80); hh=r.uniform(.75,1.25); 
  for k in range(int(5+w*9)):
    u=r.uniform(-1,1); s_=r.uniform(.28,.46)*(1.15-.45*abs(u)); z=.30+r.uniform(-.22,.12); up=.16*hh*(1-abs(u)**1.6)*r.random(); a=.52+.46*r.random()*(1 if z>.3 else .7); card(b,(x+u*w,3.09+s_*.30+up,z),nz(V(u*.4,.4,1)),[u*.6+r.normal(0,.25),1,0],s_,s_,[BU,OA,FB,BU][int(r.integers(4))][0],nz(V(u*.3,.7,1)),[a,.12,r.random(),1],.06)
  for k in range(int(8*w)): blade(b,[x+r.uniform(-1,1)*w*1.15,3.10,.38+r.uniform(-.2,.08)],dirv(r.random()*6.28),r.uniform(.16,.36)*hh,.030,r.uniform(.2,.7),3,sw(LEAFL if r.random()<.5 else LEAFM),.5,1.1,r.random(),wind=.2)
  kd=int(r.integers(4))
  for k in range(int(r.integers(2,5))): u=r.uniform(-.85,.85); hy=(.24+.24*r.random())*hh; z=.40+r.uniform(-.14,.08); xx=x+u*w; tp=xx+r.normal(0,.05); pipe(b,[[xx,3.09,z],[(xx+tp)/2+.015,3.09+hy*.55,z+.01],[tp,3.09+hy,z+.05]],.014,LEAFM,5); hibi(b,V(tp,3.09+hy,z+.06),nz(V(r.normal(0,.5),.35,1)),r.uniform(.14,.23),(kd+(k==3))%4,r.random())
  x+=w*2+r.uniform(.15,.95)
top=b
# 垂藤和里面的草木照旧：把旧 bellyP 里花园那部分（高过 3 米）拿掉，接上新的
o=R['bellyP']; t=o['i']; hi=(o['p'][t][:,:,1].min(1)>2.985)&(o['p'][t][:,:,2].max(1)<.62); o['i']=t[~hi]; R['bellyP']=join(o,conv(top))
# ---- 水箱舱右头的空格子：小架子、挂着的扳手和管圈、地上的工具箱 ----
b=B(); r=rg(407); x0=14.72; z=-.62
for yy in(1.28,1.74): beam(b,(x0-.40,yy,z),(x0+.40,yy,z),.28,.04,k=1); [bar(b,(x0+s*.30,yy-.16,-.78),(x0+s*.30,yy-.02,-.52),.03,s=BRASSD) for s in(-1,1)]
for xx,yy,s1,s2 in((14.44,1.30,YEL,BRASS),(14.68,1.30,TERRA,2),(14.95,1.30,CREAM,BRASS),(14.52,1.76,RED,BRASSD),(14.88,1.76,CREAM,2)): k_=r.uniform(.8,1.1); lathe(b,[(.085*k_,0),(.095*k_,.02),(.095*k_,.17*k_),(.06,.20*k_),(.06,.23*k_)],12,s1,o=(xx,yy,z)); lathe(b,[(.075,.23*k_),(.075,.26*k_),(0,.265*k_)],12,s2,o=(xx,yy,z))
bar(b,(x0-.42,1.10,-.755),(x0+.42,1.10,-.755),.05,.03,s=2); bar(b,(14.46,.66,-.72),(14.46,1.02,-.72),.045,.02,s=STEEL,up=(0,0,1));
from side4 import oring
for yy in(1.04,.64): oring(b,V(14.46,yy,-.72),.052,.020,(0,0,1),(1,0,0),(0,1,0),14,6,STEEL)
for k in range(3): oring(b,V(14.86,.92-k*.012,-.72+k*.035),.155-.008*k,.024,(0,0,1),(1,0,0),(0,1,0),22,7,ORG)
boxc(b,(14.72,.16,-.56),(.62,.30,.30),(*sw(RED),*sw(RED)),m=2.); bar(b,(14.40,.31,-.56),(15.04,.31,-.56),.32,.035,s=BRASSD); bar(b,(14.56,.42,-.56),(14.88,.42,-.56),.035,s=STEEL); [bar(b,(q,.32,-.56),(q,.42,-.56),.03,s=STEEL) for q in(14.57,14.87)]
Y.bake(b); R['bellyA']=join(R['bellyA'],conv(b))
h.write(D,R)
# ---- 院子石板缝里的矮草和碎石（布点里追加）----
SL=np.load(os.environ['OUT']+'/slabs.npy')[~np.load(os.environ['OUT']+'/slabs_cut.npy')]; SL=SL[SL[:,1]>37]; print('院子石板',len(SL),{k:len(R[k]['p']) for k in('bellyA','bellyB','bellyP')},os.path.getsize(D)//1024,'KB')
import json,struct; from scipy.ndimage import map_coordinates
M=json.load(open(os.environ['OUT']+'/meta.json')); Hh=np.load(os.environ['OUT']+'/terrain.npz')['H']; C=M['S']/Hh.shape[0]; hy=lambda x,z: float(map_coordinates(Hh,[[(z-M['Z0'])/C-.5],[(x-M['X0'])/C-.5]],order=1,mode='nearest')[0])
b_=open(S+'place.wasm','rb').read(); n=struct.unpack('<I',b_[:4])[0]; cnt=json.loads(b_[4:4+n]); dt=np.dtype([('p','<u2',3),('s','<u2'),('y','u1'),('r','u1')]); A=np.frombuffer(b_,dt,offset=4+n); P={}; o=0
for k,v in cnt.items(): P[k]=A[o:o+v]; o+=v
r=rg(408); add={'grass':[],'grassT':[],'pebb':[]}
for x,z,rd in SL:
  if rd<.24: continue
  a0=r.random()*6.283
  for q in range(int(1+rd*9)):
    a=a0+r.normal(0,1.05); k=rd*r.uniform(1.0,1.16)+.02; X,Z=x+np.cos(a)*k,z+np.sin(a)*k
    if np.any(np.hypot(SL[:,0]-X,SL[:,1]-Z)<SL[:,2]*.90): continue
    t='grass' if r.random()<.97 else 'grassT'; add[t].append((X,hy(X,Z)-.01,Z,r.uniform(.34,.62) if t=='grass' else r.uniform(.30,.45)))
  if r.random()<.55: a=a0+2.6+r.normal(0,.6); X,Z=x+np.cos(a)*(rd+.06),z+np.sin(a)*(rd+.06); (np.any(np.hypot(SL[:,0]-X,SL[:,1]-Z)<SL[:,2]*.95) or add['pebb'].append((X,hy(X,Z)-.012,Z,r.uniform(.45,.85))))
for k,v in add.items():
  q=np.zeros(len(v),dt); v=np.array(v); q['p']=np.round((v[:,:3]+256)*128); q['s']=np.round(v[:,3]*3000); q['y']=r.integers(0,255,len(v)); q['r']=r.integers(0,255,len(v)); P[k]=np.concatenate([P[k],q])
# 出口外面的草坡（12）：路两边一片一片的小花和高草，草坡不再一整块平
from scipy.ndimage import distance_transform_edt; pd=distance_transform_edt(np.load(os.environ['OUT']+'/terrain.npz')['ws']<.35)*C; at=lambda M_,x,z: float(M_[int((z-M['Z0'])/C),int((x-M['X0'])/C)]); r=rg(409); new={}
for _ in range(400):
  cx,cz=r.uniform(17.5,44),r.uniform(-34,-9); d=at(pd,cx,cz)
  if not .35<d<4.5 or cx<20 and -22.5<cz<-13.5: continue
  if len(new.get('c',[]))>=26: break
  if any(np.hypot(cx-a_,cz-b_)<2.0 for a_,b_ in new.get('c',[])): continue
  new.setdefault('c',[]).append((cx,cz)); kind=['flW','flY','flP','flB'][int(r.choice(4,p=[.38,.26,.20,.16]))]
  for q in range(int(r.integers(5,12))):
    x,z=cx+r.normal(0,.55),cz+r.normal(0,.45)
    if at(pd,x,z)>.15: new.setdefault(kind,[]).append((x,hy(x,z)-.03,z,r.uniform(.8,1.3)))
  for q in range(int(r.integers(1,4))):
    x,z=cx+r.normal(0,.7),cz+r.normal(0,.6)
    if at(pd,x,z)>.2: new.setdefault('grassT',[]).append((x,hy(x,z)-.02,z,r.uniform(.6,1.0)))
new.pop('c',None)
for k,v in new.items():
  q=np.zeros(len(v),dt); v=np.array(v); q['p']=np.round((v[:,:3]+256)*128); q['s']=np.round(v[:,3]*3000); q['y']=r.integers(0,255,len(v)); q['r']=r.integers(0,255,len(v)); P[k]=np.concatenate([P[k],q])
print('出口外的花',{k:len(v) for k,v in new.items()})
j=json.dumps({k:len(v) for k,v in P.items()}).encode(); j+=b' '*(-len(j)%4); open(S+'place.wasm','wb').write(struct.pack('<I',len(j))+j+np.concatenate(list(P.values())).tobytes()); print('加草和碎石',{k:len(v) for k,v in add.items()})
