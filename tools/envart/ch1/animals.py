#!/usr/bin/env python3
"""第一章的小动物：松鼠、小鸟（三种颜色）。模型是「光滑融合的体块」转成网格，带骨骼权重；路线按地形和树、石头的位置算好。
→ site/models/ch1_env/animals.wasm（头 JSON：骨骼、路线；后面是网格）。先跑 bake.py（要 place.npz、terrain.npz）。没有碰撞，不影响玩法。"""
import numpy as np, json, os, struct, sys
from skimage.measure import marching_cubes
from skimage.graph import MCP_Geometric
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w_ch1'); D=HERE+'/../../../site/models/ch1_env'
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)/255
def ell(c,r,pitch=0.,roll=0.):
  c=np.array(c,float); r=np.array(r,float); cp,sp=np.cos(pitch),np.sin(pitch); cr,sr=np.cos(roll),np.sin(roll); R=np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])
  def f(p): q=(p-c)@R; k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1); return np.where(k1>1e-9,k0*(k0-1)/np.maximum(k1,1e-9),-r.min())
  return f
def cap(a,b,ra,rb=None):
  a,b=np.array(a,float),np.array(b,float); rb=ra if rb is None else rb
  def f(p): t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-t[...,None]*(b-a),axis=-1)-(ra+(rb-ra)*t)
  return f
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def build(parts,lo,hi,res,keep,disp=None):
  """parts=[(骨头号, sdf, 融合宽度)] → 顶点、法线、三角、每个顶点到每根骨头的距离"""
  ax=[np.arange(l,h+res,res) for l,h in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
  def F(p):
    d=None
    for _,f,k in parts: v=f(p); d=v if d is None else smin(d,v,k)
    return d+(disp(p) if disp else 0)
  v,f,_,_=marching_cubes(F(G),0.,spacing=(res,)*3); v=v+np.array(lo); import fast_simplification as fs; v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=keep); v=v.astype(float); e=res*.35; n=np.stack([F(v+np.eye(3)[i]*e)-F(v-np.eye(3)[i]*e) for i in range(3)],1); n=nz(n)
  fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); f=np.where(((fn*n[f[:,0]]).sum(1)<0)[:,None],f[:,::-1],f)
  a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); f=f[a>1e-9]
  nb=max(b for b,_,_ in parts)+1; W=np.full((len(v),nb),9.)
  for b,g,_ in parts: W[:,b]=np.minimum(W[:,b],g(v))
  return v,n,f,W
def skin(W,s=.010,NB=None):
  w=np.exp(-np.maximum(W-W.min(1,keepdims=True),0)/s); i=np.argsort(-w,1)[:,:4]; q=np.take_along_axis(w,i,1); q/=q.sum(1,keepdims=True); u=np.round(q*255).astype(int); u[:,0]+=255-u.sum(1); return i.astype(np.uint8),u.astype(np.uint8)
def solid(c,r,m=8,col=(0,0,0),bone=0,sq=(1,1,1)):
  """小圆球（眼睛、鼻子、橡果）"""
  P=[];I=[]
  for i in range(m//2+1):
    for j in range(m): t=np.pi*i/(m//2); a=j*6.283/m; P.append([np.sin(t)*np.cos(a),np.cos(t),np.sin(t)*np.sin(a)])
  for i in range(m//2):
    for j in range(m): a=i*m+j; b=i*m+(j+1)%m; I+=[[a,b,a+m],[b,b+m,a+m]]
  P=np.array(P); return P*r*np.array(sq)+np.array(c),nz(P/np.array(sq)),np.array(I),np.tile(col,(len(P),1)),np.tile([bone,0,0,0],(len(P),1)).astype(np.uint8),np.tile([255,0,0,0],(len(P),1)).astype(np.uint8)
def join(L):
  o=0;F=[]
  for q in L: F.append(q[2]+o); o+=len(q[0])
  return [np.concatenate([q[k] for q in L]) if k!=2 else np.concatenate(F) for k in range(6)]
mix=lambda a,b,t:a+(b-a)*np.clip(t,0,1)[:,None]; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ================= 松鼠：四脚着地、朝 +z =================
SB=dict(names=['hips','torso','head','armL','armR','legL','legR','tail1','tail2','tail3','nut'],parent=[-1,0,1,1,1,0,0,0,7,8,1],pos=[[0,.13,-.07],[0,.13,-.07],[0,.185,.125],[.034,.135,.08],[-.034,.135,.08],[.052,.11,-.085],[-.052,.11,-.085],[0,.165,-.15],[0,.255,-.25],[0,.36,-.275],[0,.045,.150]])
P_=[(0,ell((0,.140,-.080),(.066,.074,.092)),.02),(1,ell((0,.150,.045),(.054,.058,.090)),.045),(1,cap((0,.165,.10),(0,.200,.145),.043,.040),.03),(2,ell((0,.226,.176),(.056,.053,.057)),.022),(2,ell((0,.206,.217),(.030,.025,.031)),.020),(2,ell((.024,.206,.200),(.030,.026,.030)),.016),(2,ell((-.024,.206,.200),(.030,.026,.030)),.016)]
for s in(1,-1):
  P_+=[(2,cap((s*.032,.258,.158),(s*.040,.279,.146),.0215,.0180),.010),(2,cap((s*.040,.279,.146),(s*.042,.292,.140),.0165,.0100),.006),(5 if s>0 else 6,ell((s*.052,.102,-.080),(.034,.062,.064),-.25),.018),(5 if s>0 else 6,cap((s*.056,.022,-.085),(s*.060,.015,.010),.019,.014),.016),(3 if s>0 else 4,cap((s*.036,.118,.085),(s*.037,.024,.108),.022,.013),.018),(3 if s>0 else 4,ell((s*.037,.014,.120),(.015,.012,.021)),.010)]
TL=np.array([[0,.160,-.150],[0,.205,-.225],[0,.285,-.272],[0,.370,-.272],[0,.430,-.235],[0,.450,-.185]]); TR=[.042,.060,.069,.069,.055,.024]
for i in range(5): P_.append((7 if i<1 else 8 if i<3 else 9,cap(TL[i],TL[i+1],TR[i],TR[i+1]),.022))
def fur(p): t=np.clip((-p[...,2]-.17)/.04,0,1)*np.clip((p[...,1]-.17)/.05,0,1); a=np.arctan2(p[...,0],p[...,2]+.24); return t*(.0055*np.sin(a*7+p[...,1]*60)+.004*np.sin(a*4-p[...,1]*95))
v,n,f,W=build(P_,(-.11,-.01,-.36),(.11,.53,.28),.0070,4600,fur); v[:,1]=np.maximum(v[:,1],.001); bi,bw=skin(W)
org,drk,crm,pal,ear=[hx(c) for c in('#a85a28','#7a3c1a','#f1e0c2','#cf8d4c','#5c2f16')]; b0=bi[:,0]; c=mix(np.tile(org,(len(v),1)),drk,ss(.2,1.,n[:,1])*.55*(b0<7))
bel=np.maximum(ss(.046,.022,np.abs(v[:,0])-.012*(v[:,2]>.05)),ss(.168,.126,v[:,1])*.9)*ss(.35,-.15,n[:,1]-.55*n[:,2]*(v[:,2]>.02))*(b0<2)*(v[:,2]>-.10); c=mix(c,crm,bel); hd=b0==2
c=mix(c,crm,hd*ss(.222,.204,v[:,1])*ss(.14,.18,v[:,2])); c=mix(c,crm,hd*ss(.022,.010,np.hypot(np.hypot(v[:,0]-np.sign(v[:,0])*.043,v[:,1]-.238),v[:,2]-.206)-.004)*.75)
c=mix(c,ear,hd*ss(.276,.292,v[:,1])*.7); c=mix(c,hx('#e8b48a'),hd*(v[:,1]>.262)*(v[:,1]<.300)*ss(.35,.75,n[:,2])); c=mix(c,drk*.9,np.isin(b0,[3,4,5,6])*ss(.040,.018,v[:,1]))
seg=[(TL[i],TL[i+1],TR[i],TR[i+1]) for i in range(5)]; dl=np.min([np.linalg.norm(v[:,1:]-np.array(a)[1:]-np.clip(((v-a)@(b-a))/((b-a)@(b-a)),0,1)[:,None]*(b-a)[1:],axis=1) for a,b,_,_ in seg],0); tl=b0>=7; st=.5+.5*np.sin(v[:,1]*150+np.arctan2(v[:,0],v[:,2]+.24)*5)
c=np.where(tl[:,None],mix(mix(np.tile(org,(len(v),1)),drk,ss(.055,.0,np.abs(v[:,0]))*.45),pal,ss(.030,.060,dl)*.75+st*.18),c); c=mix(c,pal*1.05,tl*ss(.42,.47,v[:,1])*.6)
SQ=[(v,n,f,c,bi,bw)]
for s in(1,-1): SQ+=[solid((s*.0445,.238,.206),.0130,10,hx('#1c100a'),2,(.62,1.,.95)),solid((s*.0515,.2435,.2125),.0036,6,(1,1,1),2)]
SQ+=[solid((0,.2125,.2465),.0082,8,hx('#4a241a'),2,(1.1,.8,.8)),solid((0,.045,.150),.021,8,hx('#c98a3c'),10,(1,1.15,1)),solid((0,.058,.150),.0225,8,hx('#6e4420'),10,(1,.55,1)),solid((0,.074,.150),.005,6,hx('#4d2f16'),10,(.7,1.6,.7))]; SQ=join(SQ)
# ================= 小鸟：站着、朝 +z =================
BB=dict(names=['root','body','head','tail','wingL','tipL','wingR','tipR','fold','legs'],parent=[-1,0,1,1,1,4,1,6,1,0],pos=[[0,0,0],[0,.075,0],[0,.150,.040],[0,.095,-.070],[.036,.128,.020],[.115,.132,.010],[-.036,.128,.020],[-.115,.132,.010],[0,.115,0],[0,.060,0]])
Pb=[(1,ell((0,.105,.002),(.054,.056,.078),-.42),.02),(1,ell((0,.112,.030),(.049,.050,.046)),.02),(2,ell((0,.170,.050),(.0425,.041,.043)),.026),(3,ell((0,.078,-.118),(.021,.0075,.058),-.30),.018)]
for s in(1,-1): Pb.append((8,ell((s*.047,.106,-.022),(.0135,.034,.074),-.36,s*.18),.006))
v,n,f,W=build(Pb,(-.08,.02,-.20),(.08,.23,.12),.0050,2300); bi,bw=skin(W,.005); b0=bi[:,0]
def paint(k):
  back,breast,bel,face,wing,capc=[hx(q) for q in(('#7b5a38','#e8702a','#f4e2c4','#e8702a','#9c744c','#7b5a38'),('#7f9a4e','#f5c435','#f7dc7c','#fbf6ea','#4b7fb8','#3a78c2'),('#8b8f9a','#dd4a35','#f3e6da','#dd4a35','#747c90','#3a3b46'))[k]]
  fr=n[:,2]*.75-n[:,1]*.35; c=mix(np.tile(back,(len(v),1)),bel,ss(-.05,.35,-n[:,1]+.25*n[:,2])); c=mix(c,breast,(b0==1)*ss(-.05,.30,fr)*ss(-.02,.02,v[:,2])*ss(.070,.095,v[:,1])); h=b0==2
  hc=mix(np.tile(back if k!=2 else capc,(len(v),1)),face,ss(.052,.062,v[:,2]+.35*(.172-v[:,1])) if k!=1 else ss(.186,.176,v[:,1])); 
  if k==1: hc=mix(hc,capc,ss(.180,.188,v[:,1])); hc=mix(hc,hx('#22304a'),ss(.0075,.003,np.abs(v[:,1]-.172-.1*(v[:,2]-.06)))*ss(.055,.085,v[:,2]+np.abs(v[:,0]))); hc=mix(hc,hx('#22304a'),ss(.140,.132,v[:,1])*ss(.05,.075,v[:,2]))
  if k==2: hc=mix(hc,face,ss(.168,.156,v[:,1])*ss(.045,.065,v[:,2])); hc=mix(hc,capc,ss(.024,.017,np.linalg.norm(v-[0,.163,.090],axis=1)))
  c=np.where(h[:,None],hc,c); fo=b0==8; bar=ss(.4,.7,np.sin(v[:,2]*190+v[:,1]*60)*.5+.5); c=np.where(fo[:,None],mix(mix(np.tile(wing,(len(v),1)),wing*1.45,bar*.45),bel,ss(.006,.002,np.abs(v[:,1]-.112-.38*v[:,2]))*(k>0)*.8),c); c=np.where((b0==3)[:,None],mix(np.tile(wing,(len(v),1)),wing*.75,ss(-.12,-.16,v[:,2])),c)
  L=[(v,n,f,np.clip(c,0,1),bi,bw)]
  for s in(1,-1): L+=[solid((s*.0345,.177,.068),.0072,8,hx('#120c0a'),2,(.7,1,1)),solid((s*.0385,.1800,.0715),.0021,6,(1,1,1),2)]
  # 嘴：两片锥
  bk=hx(('#4a3a2a','#3a3a42','#4a4038')[k]); P=np.array([[0,.170,.086],[.0105,.164,.084],[0,.157,.084],[-.0105,.164,.084],[0,.1625,.112]]); I=np.array([[0,4,1],[1,4,2],[2,4,3],[3,4,0]]); L.append((P,nz(P-[0,.164,.080]),I,np.tile(bk,(5,1)),np.tile([2,0,0,0],(5,1)).astype(np.uint8),np.tile([255,0,0,0],(5,1)).astype(np.uint8)))
  lg=hx('#8a5a3a')   # 腿和脚趾
  def rod(a,b,r):
    a,b=np.array(a,float),np.array(b,float); d=nz(b-a); s_=nz(np.cross(d,[.3,.2,1.])); u=np.cross(d,s_); q=[(s_*np.cos(t)+u*np.sin(t)) for t in(0,2.094,4.189)]; P=np.array([a+x*r for x in q]+[b+x*r*.7 for x in q]); return P,np.array(q+q),np.array([[0,1,3],[1,4,3],[1,2,4],[2,5,4],[2,0,5],[0,3,5]]),np.tile(lg,(6,1)),np.tile([9,0,0,0],(6,1)).astype(np.uint8),np.tile([255,0,0,0],(6,1)).astype(np.uint8)
  for s in(1,-1):
    L.append(rod((s*.018,.062,.000),(s*.021,.006,.012),.0042))
    for a in(-.5,0,.5,3.14): L.append(rod((s*.021,.006,.012),(s*.021+np.sin(a)*.026,.0025,.012+np.cos(a)*(.028 if a<3 else .018)),.0034))
  # 张开的翅膀：内外两段，后缘是一根根羽毛
  for s in(1,-1):
    P=[];C=[];B_=[];Wg=[]; M=9
    for j in range(M+1):
      t=j/M; x=.030+.205*t; z0=.034-.030*t**1.6+.012*np.sin(t*3.1); ch=.112*(1-.84*t**1.7)*(1+(.16 if j%2 else -.04)*(t>.12)); y=.130+.032*np.sin(t*2.8)
      for q,(dz,dy) in enumerate(((0,-.006),(.36,.018),(1.,-.020))): P.append([s*x,y+dy,z0-ch*dz-.016*t*dz*3-.034*t*t]); C.append(mix(np.array([wing*(1.25 if q<1 else 1.)]),wing*.80,np.array([(q==2)*.8+.2*t]))[0] if q!=1 else wing*1.18); w=np.clip((x-.095)/.045,0,1); bn=(4,5) if s>0 else (6,7); B_.append([bn[0],bn[1],0,0]); Wg.append([255-int(w*255),int(w*255),0,0])
    I=[]
    for j in range(M):
      for q in(0,1): a=j*3+q; I+=[[a,a+3,a+1],[a+1,a+3,a+4]]
    P=np.array(P); L.append((P,np.tile([0,1.,0],(len(P),1)),np.array(I),np.clip(np.array(C),0,1),np.array(B_,np.uint8),np.array(Wg,np.uint8)))
  return join(L)
BD=[paint(k) for k in range(3)]
# ================= 路线 =================
T=np.load(OUT+'/terrain.npz'); M_=json.load(open(OUT+'/meta.json')); X0,Z0,S=M_['X0'],M_['Z0'],M_['S']; H=T['H']; N=H.shape[0]; C=S/N; PL=np.load(OUT+'/place.npz',allow_pickle=True); R=np.random.default_rng(77)
at=lambda A,x,z:A[int(np.clip((z-Z0)/C,0,N-1)),int(np.clip((x-X0)/C,0,N-1))]
def hy(x,z): fx,fz=(x-X0)/C-.5,(z-Z0)/C-.5; i,j=int(fx),int(fz); a,b=fx-i,fz-j; return float((H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b)
g=.25; gx=np.arange(-30,30,g); gz=np.arange(-98,36,g); GX,GZ=np.meshgrid(gx,gz); ij=(np.clip(((GZ-Z0)/C).astype(int),0,N-1),np.clip(((GX-X0)/C).astype(int),0,N-1)); inw=T['inw'][ij]>.5; pdm=T['pdm'][ij]; cost=np.where(inw,1.,60.)+np.where(T['slope'][ij]>.9,60,0)+np.where(T['gorge'][ij]>.02,1e4,0); solidm=np.zeros(GX.shape,bool)
for k in range(5):
  for x,y,z,yw,s,_ in np.concatenate([PL[t_].reshape(-1,6) for t_ in(f'big{k}',f'rock{k}') if t_ in PL]): solidm|=(np.hypot(GX-x,GZ-z)<.98*s)&(y+.8*s>hy(np.clip(x,-100,100),z)+.12) if abs(x)<32 and -100<z<38 else False
for k,r in(('elder',1.35),('broad',.6),('young',.35),('oak',.6),('maple',.6),('tfern',.4),('mlog',1.),('stump',.6),('bramble',1.5),('caps',.45),('mush',.35),('bushA',.62),('bushB',.62),('berry',.62),('hydr',.62)):
  for x,y,z,yw,s,_ in PL[k]: solidm|=np.hypot(GX-x,GZ-z)<r*s
for x,z,r in((-1.7,18.2,1.),(1.7,18.2,1.),(0,-30,1.8),(-6.5,-40,1.2),(-5,-46,.9),(5,-46,.9),(-3.3,14.,1.6),(3.3,14.,1.6)): solidm|=np.hypot(GX-x,GZ-z)<r
cost=np.where(solidm,3e3,cost); rk=np.load(OUT+'/rocks.npz')
def cell(x,z): return int(np.clip((z-gz[0])/g+.5,0,len(gz)-1)),int(np.clip((x-gx[0])/g+.5,0,len(gx)-1))
raw=open(OUT+'/own_models.bin','rb').read(); jl=struct.unpack('<I',raw[:4])[0]; HD=json.loads(raw[4:4+jl])
def mesh(k): o,nv,ni=HD[k]; p=4+jl+o; V=np.frombuffer(raw,'<f4',nv*3,p).reshape(-1,3); return V,np.frombuffer(raw,'<u2',ni,p+nv*24).reshape(-1,3)
EM={k:mesh(k) for k in('elder','elder_b')}
def trunk_r(k,a,y):  # 从外面朝树心打一条水平射线，返回树皮的半径
  V,F=EM[k]; F=F[(V[F][:,:,1].min(1)<=y)&(V[F][:,:,1].max(1)>=y)]; d=np.array([np.cos(a),0,np.sin(a)]); o=d*3+[0,y,0]; A=V[F[:,0]]; E1=V[F[:,1]]-A; E2=V[F[:,2]]-A; h=np.cross(-d,E2); q=(E1*h).sum(1); q=np.where(np.abs(q)<1e-9,1e-9,q); s_=o-A; u=(s_*h).sum(1)/q; g_=np.cross(s_,E1); w=(g_@-d)/q; t=(E2*g_).sum(1)/q; ok=(u>=-1e-5)&(w>=-1e-5)&(u+w<=1+1e-5)&(t>0); r=3-t[ok]; r=r[r<1.45]; return float(r.max()) if len(r) else .85
r3=lambda a:[round(float(q),3) for q in a]; SQR=[]
for tx,tz,box in((-4.52,22.62,(-9,9,16.5,30)),(4.33,-1.51,(1,15,-9,9)),(-4.42,5.52,(-15,-1,-8,12)),(-5.2,-39.,(-9,9,-47,-31)),(9.,-85.1,(-7,9,-91,-75))):
  e=PL['elder']; q=e[np.argmin(np.hypot(e[:,0]-tx,e[:,2]-tz))]; assert np.hypot(q[0]-tx,q[2]-tz)<.1; var='elder_b' if int(np.float32(np.floor(q[5]*255.99)/255)*997)%2 else 'elder'; s=q[4]
  ok=inw&~solidm&(GX>box[0])&(GX<box[1])&(GZ>box[2])&(GZ<box[3])&(np.hypot(GX-tx,GZ-tz)<9)&(np.hypot(GX-tx,GZ-tz)>2.2*s)&(pdm>-.55)&(pdm<.30)&~((GZ<-40.3)&(GX<-3.4)&(GZ>-50)); c_=np.stack([GX[ok],GZ[ok]],1); far=np.argmin(np.abs(np.hypot(c_[:,0]-tx,c_[:,1]-tz)-3.)); pts=[c_[far]]
  while len(pts)<7: d=np.min([np.hypot(*(c_-p).T) for p in pts],0)+R.uniform(0,1.6,len(c_)); pts.append(c_[np.argmax(d)])
  a=np.arctan2(pts[0][1]-tz,pts[0][0]-tx); cl=[]
  la=a+q[3]   # 模型自己的角度（绕 y 转 yaw：世界方位角 = 本地 - yaw）
  for y in np.arange(.15,2.5,.25): rr=trunk_r(var,la,y)*s; cl.append(r3([q[0]+np.cos(a)*rr,q[1]+y*s,q[2]+np.sin(a)*rr]))
  b0_=np.array([q[0]+np.cos(a)*(1.75*s),q[2]+np.sin(a)*(1.75*s)]); nodes=[b0_]+pts; rt={}
  for i in range(len(nodes)):
    m=MCP_Geometric(cost); m.find_costs([cell(*nodes[i])])
    for j in range(i+1,len(nodes)):
      p=np.array(m.traceback(cell(*nodes[j])),float); xy=np.stack([gx[0]+p[:,1]*g,gz[0]+p[:,0]*g],1)
      for _ in range(6): xy[1:-1]=.25*xy[:-2]+.5*xy[1:-1]+.25*xy[2:]
      xy=xy[np.unique(np.r_[np.arange(0,len(xy),2),len(xy)-1])]; rt[f'{i},{j}']=[r3([x,hy(x,z)+.0,z]) for x,z in xy]
  SQR.append(dict(tree=r3([q[0],q[2],s]),a=round(float(a),3),climb=cl,n=len(nodes),routes=rt)); print('松鼠',(tx,tz),var,'落脚点',[tuple(np.round(p,1)) for p in pts])
def rock_top(k,q):
  p=rk[f'{k}_p']; c_,s_=np.cos(q[3]),np.sin(q[3]); i=np.argmax(p[:,1]-.06*np.hypot(p[:,0],p[:,2])); return [q[0]+(p[i,0]*c_+p[i,2]*s_)*q[4],q[1]+p[i,1]*q[4],q[2]+(-p[i,0]*s_+p[i,2]*c_)*q[4]]
b=open(OUT+'/col.bin','rb').read() if False else None; BRD=[]
for name,(x0,x1,z0,z1),n_ in(('入口',(-9,9,16.5,31),3),('空地',(-15,15,-9,12),4),('桥头',(-10,10,-49,-32),3),('鹿林',(-9,9,-91,-75),3)):
  ok=inw&~solidm&(GX>x0)&(GX<x1)&(GZ>z0)&(GZ<z1)&(pdm<.15)&(pdm>-1.); c_=np.stack([GX[ok],GZ[ok]],1); pts=[c_[R.integers(len(c_))]]
  while len(pts)<12: d=np.min([np.hypot(*(c_-p).T) for p in pts],0)+R.uniform(0,1.2,len(c_)); pts.append(c_[np.argmax(d)])
  gr=[r3([x,hy(x,z),z,(hy(x+.3,z)-hy(x-.3,z))/.6,(hy(x,z+.3)-hy(x,z-.3))/.6]) for x,z in pts]; pe=[]
  for k,nm_ in[(k,f'big{k}') for k in range(5)]+[(f's{k}',f'rock{k}') for k in(0,1,3)]:
    for q in PL[nm_] if nm_ in PL else []:
      t=rock_top(k,q); y0=hy(np.clip(t[0],-100,100),t[2]) if abs(t[0])<100 else 0
      if x0-7<t[0]<x1+7 and z0-3<t[2]<z1+3 and .7<t[1]-max(y0,hy(*np.clip([q[0],q[2]],-100,60)))+.0<6.5: pe.append((t[1],r3(t)))
  for q in PL['stump']:
    if x0-7<q[0]<x1+7 and z0-3<q[2]<z1+3: pe.append((9,r3([q[0],q[1]+.475*q[4],q[2]])))
  pe.sort(key=lambda t:-t[0]); pk=[]
  for _,p in pe:
    if all(np.hypot(p[0]-q[0],p[2]-q[2])>1.6 for q in pk): pk.append(p)
    if len(pk)>=9: break
  BRD.append(dict(n=n_,ground=gr,perch=pk)); print('鸟',name,'落点',len(gr),'高处',len(pk),[p[1] for p in pk])
# ================= 打包 =================
hd=dict(squirrel=dict(bones=SB,geo=None),bird=dict(bones=BB,geo=[]),squirrels=SQR,birds=BRD); blob=b''
def put(q):
  global blob
  v,n,f,c,bi,bw=q; f=np.array(f); assert len(v)<65536; o=len(blob); blob+=np.round(np.array(v)*20000).astype('<i2').tobytes()+(b'\0\0' if len(v)%2 else b''); blob+=np.concatenate([np.round(nz(np.array(n))*127),np.zeros((len(v),1))],1).astype('i1').tobytes()+np.concatenate([np.round(np.clip(c,0,1)*255),np.zeros((len(v),1))],1).astype('u1').tobytes()+np.array(bi,np.uint8).tobytes()+np.array(bw,np.uint8).tobytes()+f.astype('<u2').tobytes(); blob+=b'\0'*(-len(blob)%4); print('网格',len(v),'点',len(f),'面'); return [o,len(v),len(f)*3]
hd['squirrel']['geo']=put(SQ); hd['bird']['geo']=[put(q) for q in BD]
j=json.dumps(hd,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(D+'/animals.wasm','wb').write(struct.pack('<I',len(j))+j+blob); print('animals.wasm',(len(j)+len(blob))//1024,'KB')
np.savez(OUT+'/animals.npz',**{f'{a}{i}':np.asarray(x) for a,q in(('s',SQ),('a',BD[0]),('b',BD[1]),('c',BD[2])) for i,x in enumerate(q)})
