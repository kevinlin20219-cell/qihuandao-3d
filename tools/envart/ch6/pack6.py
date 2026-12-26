"""打包给游戏：ch6.wasm（gzip 二进制：开头一段 JSON 目录，后面是各种数组）+ 几张 webp。用法：OUT=... python3 pack6.py [目标目录]"""
import sys,gzip,json,pickle,struct,cv2
from scene6 import *
from props_b import _T,_H,_X0,_Z0,_ST
from scipy.ndimage import map_coordinates,gaussian_filter
OUT=os.environ.get('OUT','/home/claude/w6'); DST=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/models/ch6_env'); os.makedirs(DST,exist_ok=True); BK=pickle.load(open(OUT+'/bake.pkl','rb'))
S,legs=statics(); M=movers(); N=natures(); SC=BK['scatter']; dat=[]; off=0; toc={'meshes':{},'inst':{},'legs':[[round(v,3) for v in p] for p in legs]}
def add(a,nm=None):
  global off
  b=np.ascontiguousarray(a).tobytes(); pad=(-len(b))%4; dat.append(b+b'\0'*pad); r=[off,int(a.size),a.dtype.str[1:]]; off+=len(b)+pad; return r
u8=lambda v:(np.clip(v,0,1)*255+.5).astype(np.uint8); i8=lambda v:np.clip(np.round(v*127),-127,127).astype(np.int8)
def order(P,L,F):
  import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
  key=np.round(P*2000).astype(np.int64); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel(); f=w[F]; m=w.max()+1; g=sp.coo_matrix((np.ones(len(f)*2),(np.concatenate([f[:,0],f[:,1]]),np.concatenate([f[:,1],f[:,2]]))),shape=(m,m)); _,c=connected_components(g,False); c=c[w]; n=c.max()+1; lo=np.full((n,3),1e9); hi=-lo; np.minimum.at(lo,c,P); np.maximum.at(hi,c,P); d=np.sort(hi-lo,1); big=(d[:,2]>.55)&(d[:,1]>.07); b=big[c[F[:,0]]]; l=L[F[:,0]]; sn=np.isin(l,(SNOW,ICE)); D2=d[c[F[:,0]],2]; D1=d[c[F[:,0]],1]
  # 排成五段：小雪 | 大雪 | 大件 | 中件 | 小零件。影子画 大件+中件，很远时画 大雪+大件，不太近时画前四段
  dy=(hi-lo)[c[F[:,0]],1]; sn=sn&~((l==SNOW)&(dy>.42)&(D1>.30)); huge=((D2>1.5)&(D1>.16))|((l==STONE)&(D2>.28)); b=b|((l==STONE)&(D2>.28)); k=np.where(sn,np.where((D2>1.5)&(D1>.16),1,np.where(D2>.45,0,4)),np.where(b,np.where(huge,2,3),4)); o=np.argsort(k,kind='stable'); n=[int((k==i).sum())*3 for i in range(5)]; return F[o],[n[0]+n[1],n[2]+n[3],n[0],n[1]+n[2],sum(n[:4])]
def uvbase(n,F,U):
  import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
  g=sp.coo_matrix((np.ones(len(F)*2),(np.concatenate([F[:,0],F[:,1]]),np.concatenate([F[:,1],F[:,2]]))),shape=(n,n)); k,c=connected_components(g,False); lo=np.full((k,2),1e9); np.minimum.at(lo,c,U); return np.floor(lo)[c]
def mesh(name,P,Nn,U,C,L,Sn,F,sky,lamp,sun):
  cut=None
  if name in S: F,cut=order(P,L,F)
  elif name in N or name in('giantB','giantH','giantA','sled','deer','mill'):                       # 影子只画枝叶正面和树干，雪、背面、小颗粒不画
    l=L[F[:,0]]; k=(l==SNOW)|(((l==LEAF)|(l==12))&(Nn[F].mean(1)[:,1]<0)); o=np.argsort(k,kind='stable'); F=F[o]; cut=[0,int((~k).sum())*3]
  c=(P.max(0)+P.min(0))/2; q=float(np.abs(P-c).max())*1.0001; p=np.concatenate([np.round((P-c)/q*32767),np.zeros((len(P),1))],1).astype(np.int16); U=np.clip(np.round((U-uvbase(len(P),F,U))*512),-32767,32767).astype(np.int16)
  toc['meshes'][name]=dict(c=[round(float(v),5) for v in c],q=round(q,6),n=len(P),p=add(p),nr=add(np.concatenate([i8(nz(Nn)),np.zeros((len(P),1),np.int8)],1)),uv=add(U),col=add(np.concatenate([u8(np.sqrt(np.clip(C/1.6,0,1))),u8(Sn)[:,None]],1)),cut=cut,bk=add(np.concatenate([u8(sky)[:,None],u8(np.sqrt(np.clip(lamp/(1+.9*lamp)/4,0,1)))[:,None],u8(sun)[:,None],L.astype(np.uint8)[:,None]],1)),i=add((np.diff(F.astype(np.uint32).ravel(),prepend=np.uint32(0))).astype(np.uint32)))
def smooth(v,F,n,k=1):
  """烘出来的噪点沿网格抹匀一点"""
  for _ in range(k): e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); s=v.copy(); c=np.ones(n); np.add.at(s,e[:,0],v[e[:,1]]); np.add.at(s,e[:,1],v[e[:,0]]); np.add.at(c,e[:,0],1); np.add.at(c,e[:,1],1); v=(s/c).astype(np.float32)
  return v
for grp in(S,M,N):
  for k,m in grp.items():
    if k in('boot','hare'): continue
    P,Nn,U,C,L,Sn,F=m.arrays(); n=len(P); z=np.zeros(n,np.float32)
    if grp is S:
      hg=P[:,1]-map_coordinates(_H,[(P[:,2]-_Z0)/_ST,(P[:,0]-_X0)/_ST],order=1,mode='nearest'); Sn=np.where((L==SNOW)&(Nn[:,1]>.1),ss(.15,.03,hg)*(P[:,1]>-.03),Sn)
    mesh(k,P,Nn,U,C,L,Sn,F,smooth(BK['sky'].get(k,z+.7),F,n),smooth(BK['lamp'].get(k,z),F,n),BK['sun'].get(k,z+1))
# ---- 地形 ----
P,Nn,F=_T['P'],_T['N'],_T['F']; n=len(P); mesh('ground',P,Nn,np.zeros((n,2)),np.ones((n,3)),np.zeros(n,int),_T['rock'],F,BK['sky']['ground'],np.zeros(n),BK['sun']['ground'])
# ---- 远山：两圈起伏的雪山，正北（大门后面）一座主峰 ----
def mountains():
  # 先在方格上堆出被冰川切过的山：带坡度衰减的噪声（陡的地方细节少，山脊清楚），再按一圈圈取样
  G_=900; ax=np.linspace(-450,450,G_); XX,ZZ=np.meshgrid(ax,ax-30); st=ax[1]-ax[0]; r=np.random.default_rng(12)
  def vn(sc,seed):
    q=np.random.default_rng(seed).normal(size=(64,64)); q/=np.abs(q).max(); u=(XX*sc)%64; v=(ZZ*sc)%64; return map_coordinates(np.pad(q,3,mode='wrap'),[v+3,u+3],order=3)
  wx=vn(.012,1)*16+vn(.03,3)*5; wz=vn(.012,2)*16+vn(.03,4)*5
  def vw(sc,seed): q=np.random.default_rng(seed).normal(size=(64,64)); q/=2.2; return map_coordinates(np.pad(q,3,mode='wrap'),[((ZZ+wz)*sc)%64+3,((XX+wx)*sc)%64+3],order=3)
  dx=dz=0.; det=0.; sc=.0135; amp=1.
  for o in range(6): n=vw(sc,20+o); n=1-np.abs(n)*1.5 if o<3 else n; gz,gx=np.gradient(n,st); dx=dx+gx*amp*34; dz=dz+gz*amp*34; det=det+amp*n/(1+.55*(dx**2+dz**2)); amp*=.50; sc*=2.03
  env=0.; 
  for az,rad,hh,w in((.06,228,150,62),(-.30,205,74,60),(.42,212,84,58),(-.72,190,96,66),(.86,196,78,60),(1.32,190,92,66),(-1.18,205,88,70),(1.9,200,70,70),(-1.75,200,96,66),(2.5,215,86,74),(-2.4,210,78,74),(3.1,230,64,80),(-.05,330,120,90),(.75,340,130,90),(-.95,330,140,90)): px,pz=math.sin(az)*rad,-30-math.cos(az)*rad; D=np.hypot(XX-px,(ZZ-pz))/w; env=np.maximum(env,hh*(.84*np.exp(-D**2*1.0)+.16*np.clip(1-D*.95,0,1)))
  R_=np.hypot(XX,ZZ+30); H=-26+ss(98,152,R_+26*vw(.0125,51)+10*vw(.033,52))*(14+env*(.64+.44*det)+17*det); H=gaussian_filter(H,.9)
  # 近处的山壁：一层层台阶（台阶上积雪）、一道道竖的扶壁
  gz,gx=np.gradient(H,st); sl=np.hypot(gx,gz); rb=1-np.abs(vw(.055,61))*1.7; H=H+ss(.7,1.5,sl)*(rb*5.0+vw(.11,62)*2.2); wv=vw(.02,63)*1.1; q=H/8.5+wv; fl=np.floor(q); tt=q-fl; H=H+(fl+ss(.28,.72,tt)-q)*8.5*.80*ss(.55,1.2,sl); H=gaussian_filter(H,.55)
  na,nr=520,58; th=np.arange(na+1)*2*np.pi/na; rr=np.concatenate([np.linspace(104,215,42),np.linspace(221,290,9),np.linspace(305,425,7)]); A,Rr=np.meshgrid(th,rr,indexing='ij'); X,Z=np.sin(A)*Rr,-30-np.cos(A)*Rr; smp=lambda M:map_coordinates(M,[(Z+30-ax[0])/st,(X-ax[0])/st],order=1); h=smp(H); gz,gx=np.gradient(H,st); N_=np.stack([-smp(gx),np.ones_like(h),-smp(gz)],-1).reshape(-1,3)
  P=np.stack([X,h,Z],-1).reshape(-1,3); i=np.arange((na+1)*nr).reshape(na+1,nr); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); F=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F=F[:,::-1] if fn[:,1].mean()<0 else F; Nn=nz(N_); sl=np.hypot(N_[:,0],N_[:,2]); rk=ss(.80,1.45,sl)
  from mathutils.bvhtree import BVHTree; BV=BVHTree.FromPolygons(P.tolist(),F.tolist()); SUN=nz(V(-21,16,9)); sv=np.array([BV.ray_cast(tuple(p+m*1.2),tuple(SUN),500.)[0] is None for p,m in zip(P,Nn)],float); r2=np.random.default_rng(3); D=nz(r2.normal(size=(14,3))); D[:,1]=np.abs(D[:,1]); D=nz(D); hit=np.zeros(len(P)); wt=np.zeros(len(P))
  for d_ in D:
    c_=np.clip(Nn@d_,0,1); wt+=c_; tl=tuple(d_.tolist()); hit+=c_*np.array([1. if c<=0 else (BV.ray_cast(tuple(p),tl,46.)[0] is None) for p,c in zip((P+Nn*.8).tolist(),c_.tolist())])
  sk=np.clip(.12+.88*(hit/np.maximum(wt,1e-3)),0,1); return P,Nn,F,rk,sv,sk
P,Nn,F,rk,sv,sk=mountains(); n=len(P); mesh('mountains',P,Nn,np.zeros((n,2)),np.ones((n,3)),np.zeros(n,int),rk,F,sk,np.zeros(n),sv); print('远山',len(F))
# ---- 实例 ----
TH,TW=BK['shape']; BX,BZ=_T['BX'],_T['BZ']; nr=lambda k,x,z:float(map_coordinates(BK['sun' if k=='sun' else 'sky']['near'].reshape(TH,TW),[[(z-BZ[0])/(BZ[1]-BZ[0])*TH],[(x-BX[0])/(BX[1]-BX[0])*TW]],order=1,mode='nearest')[0])
from mathutils.bvhtree import BVHTree
for k,L in SC.items():
  if not L: continue
  a=np.zeros((len(L),8),np.float32)
  for j,(x,y,z,ry,s,c) in enumerate(L): inn=BX[0]<x<BX[1] and BZ[0]<z<BZ[1]; tree=k.startswith(('spruce','birch')); g=max(nr('sky',x+np.sin(t)*2.9*s,z+np.cos(t)*2.9*s) for t in np.arange(8)*np.pi/4) if tree and inn else nr('sky',x,z) if inn else .85; a[j]=(x,y,z,ry,s,c,1.,np.clip(g*1.10+.06,.6 if tree else .35,1))
  toc['inst'][k]=add(a)+[len(L)]
dc=decals()
for k in('boot','hare'): dc[k]=[(x,y,z,ry,s,s) for x,y,z,ry,s,c in SC.get(k,[])]; toc['inst'].pop(k,None)
toc['dec']={k:add(np.asarray(v,np.float32))+[len(v)] for k,v in dc.items() if v}
h=json.dumps(toc,separators=(',',':')).encode(); h+=b' '*((-len(h))%4); raw=struct.pack('<II',0x36484351,len(h))+h+b''.join(dat); z=gzip.compress(raw,9); open(DST+'/ch6.wasm','wb').write(z)
# ---- 贴图 ----
for f in('alb','nrm','orh'): open(f'{DST}/{f}.webp','wb').write(open(f'{OUT}/{f}.webp','rb').read())
enc=lambda v:np.clip(v*.5+.5,0,1); W_=lambda f,a,q:cv2.imwrite(f'{DST}/{f}.webp',(np.clip(a[...,::-1],0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
W_('gnd',np.dstack([enc(-_T['dnx']*1.0),enc(-_T['dnz']*1.0),_T['tmap']]),86)
g=lambda k,s:gaussian_filter(BK[k]['near'].reshape(TH,TW),s); W_('gnl',np.dstack([g('sky',.9),np.sqrt(np.clip(g('lamp',.9)/(1+.9*g('lamp',.9))*2,0,1)),g('sun',.7)]),90)
print('原始',len(raw)//1024,'KB 压缩',len(z)//1024,'KB',{f:os.path.getsize(f'{DST}/{f}')//1024 for f in sorted(os.listdir(DST))})
