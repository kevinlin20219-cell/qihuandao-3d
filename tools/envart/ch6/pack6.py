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
    if k.startswith('giant'): BK['sky'][k]=.40+.60*smooth(BK['sky'][k],F,n,5)            # 石巨人会动：贴身的暗部只留淡淡一层，不留死黑
    if grp is S:
      hg=P[:,1]-map_coordinates(_H,[(P[:,2]-_Z0)/_ST,(P[:,0]-_X0)/_ST],order=1,mode='nearest'); Sn=np.where((L==SNOW)&(Nn[:,1]>.1),ss(.15,.03,hg),Sn)
      if k=='snow' and k in BK['sky']:                                                       # 大脚印的雪沿：天光按平地算，免得发黄
        rp=np.min([np.hypot(P[:,0]-u,P[:,2]-v) for u,v in PITS7],0); BK['sky'][k]=np.where((L==SNOW)&(rp<1.6)&(rp>.78),np.maximum(BK['sky'][k],.98),BK['sky'][k])
    mesh(k,P,Nn,U,C,L,Sn,F,smooth(BK['sky'].get(k,z+.7),F,n),smooth(BK['lamp'].get(k,z),F,n),BK['sun'].get(k,z+1))
# ---- 地形 ----
P,Nn,F=_T['P'],_T['N'],_T['F']; n=len(P); mesh('ground',P,Nn,np.zeros((n,2)),np.ones((n,3)),np.zeros(n,int),_T['rock'],F,BK['sky']['ground'],np.zeros(n),BK['sun']['ground'])
# ---- 远山（mount6.py 先算好）----
_M=np.load(OUT+'/mount.npz'); _c=_M['P'][_M['F']].mean(1); _k=(np.floor((np.arctan2(_c[:,0],-(_c[:,2]+30))/(2*np.pi)+1+.125)*4)%4).astype(int)
for j in range(4): u,f=np.unique(_M['F'][_k==j],return_inverse=True); n=len(u); mesh(f'mountains{j}',_M['P'][u],_M['N'][u],np.zeros((n,2)),np.ones((n,3)),np.zeros(n,int),_M['rk'][u],f.reshape(-1,3),_M['sk'][u],np.zeros(n),_M['sv'][u])
print('远山',len(_M['F']))
# ---- 实例 ----
TH,TW=BK['shape']; BX,BZ=_T['BX'],_T['BZ']; nr=lambda k,x,z:float(map_coordinates(BK['sun' if k=='sun' else 'sky']['near'].reshape(TH,TW),[[(z-BZ[0])/(BZ[1]-BZ[0])*TH],[(x-BX[0])/(BX[1]-BX[0])*TW]],order=1,mode='nearest')[0])
from mathutils.bvhtree import BVHTree
for k,L in SC.items():
  if not L: continue
  a=np.zeros((len(L),8),np.float32)
  for j,(x,y,z,ry,s,c) in enumerate(L): inn=BX[0]<x<BX[1] and BZ[0]<z<BZ[1]; tree=k.startswith(('spruce','birch','rock','crag','bush','skirt')); rg_=2.9 if k.startswith(('spruce','birch')) else 1.9; g=max(nr('sky',x+np.sin(t)*rg_*s,z+np.cos(t)*rg_*s) for t in np.arange(8)*np.pi/4) if tree and inn else nr('sky',x,z) if inn else .85; a[j]=(x,y,z,ry,s,c,1.,np.clip(g*1.10+.06,.66 if tree else .35,1))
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
