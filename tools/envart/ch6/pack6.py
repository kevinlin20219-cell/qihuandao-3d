"""打包给游戏：ch6.wasm（gzip 二进制：开头一段 JSON 目录，后面是各种数组）+ 几张 webp。用法：OUT=... python3 pack6.py [目标目录]"""
import sys,gzip,json,pickle,struct,cv2,math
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
    l=L[F[:,0]]; k=(l==SNOW)|(((l==LEAF)|(l==12))&(Nn[F].mean(1)[:,1]<0))|((l==LEAF)&name.startswith('spruce')); o=np.argsort(k,kind='stable'); F=F[o]; cut=[0,int((~k).sum())*3]
  if name=='deer': cut=[0,int(M['deer'].cast)*3]                                            # 眼睛、挽具、流苏不画影子
  if name.startswith('ic_'):                                                             # 大的冰柱、冰边排前面；离远了小的不画
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    n=len(P); g=sp.coo_matrix((np.ones(len(F)*2),(np.concatenate([F[:,0],F[:,1]]),np.concatenate([F[:,1],F[:,2]]))),shape=(n,n)); k,c=connected_components(g,False); lo=np.full((k,3),1e9); hi=-lo; np.minimum.at(lo,c,P); np.maximum.at(hi,c,P); s=(hi-lo).max(1)[c[F[:,0]]]; o=np.argsort(-s,kind='stable'); F=F[o]; cut=[int((s>.20).sum())*3]
  c=(P.max(0)+P.min(0))/2; q=float(np.abs(P-c).max())*1.0001; p=np.concatenate([np.round((P-c)/q*32767),np.zeros((len(P),1))],1).astype(np.int16); U=np.clip(np.round((U-uvbase(len(P),F,U))*512),-32767,32767).astype(np.int16)
  toc['meshes'][name]=dict(c=[round(float(v),5) for v in c],q=round(q,6),n=len(P),p=add(p),nr=add(np.concatenate([i8(nz(Nn)),np.zeros((len(P),1),np.int8)],1)),uv=add(U),col=add(np.concatenate([u8(np.sqrt(np.clip(C/1.6,0,1))),u8(Sn)[:,None]],1)),cut=cut,bk=add(np.concatenate([u8(sky)[:,None],u8(np.sqrt(np.clip(lamp/(1+.9*lamp)/4,0,1)))[:,None],u8(sun)[:,None],L.astype(np.uint8)[:,None]],1)),i=add((np.diff(F.astype(np.uint32).ravel(),prepend=np.uint32(0))).astype(np.uint32)))
def smooth(v,F,n,k=1):
  """烘出来的噪点沿网格抹匀一点"""
  for _ in range(k): e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); s=v.copy(); c=np.ones(n); np.add.at(s,e[:,0],v[e[:,1]]); np.add.at(s,e[:,1],v[e[:,0]]); np.add.at(c,e[:,0],1); np.add.at(c,e[:,1],1); v=(s/c).astype(np.float32)
  return v
def dig(P,Nn,F):
  """雪橇路最后一段（到大门前那十来米）原来埋在雪坡里，车是从雪里穿过去的：把路上面的雪挖开，两边留出缓坡"""
  y=np.minimum(P[:,1],diglim(P)); ch=y<P[:,1]-1e-4
  if not ch.any(): return P,Nn
  P=P.copy(); P[:,1]=y; f=F[ch[F].any(1)]; n=np.zeros_like(P); fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); [np.add.at(n,f[:,j],fn) for j in range(3)]; Nn=Nn.copy(); q=ch&(np.linalg.norm(n,axis=1)>1e-9); Nn[q]=nz(n[q]); print('挖路',int(ch.sum()),'个点'); return P,Nn
def fillmap():
  """雪橇路在谷口拐角那一段原来悬空跨过去，只靠一条雪檐托着，两边露出黑窟窿（用户截图评审都指出来）：把路底下的地补实"""
  from scipy.spatial import cKDTree; c=ROAD[0]; l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); d=np.arange(104,131,.1); Q=np.stack([np.interp(d,l,c[:,k]) for k in range(3)],-1); T=cKDTree(Q[:,[0,2]]); G=np.gradient(Q,axis=0)[:,[0,2]]
  def f(x,z):
    D,i=T.query(np.stack([np.ravel(x),np.ravel(z)],-1),distance_upper_bound=14.); ok=np.isfinite(D); i=np.where(ok,i,0); go=map_coordinates(_T['go'].astype(float),[(np.ravel(z)-_Z0)/_ST,(np.ravel(x)-_X0)/_ST],order=1,mode='nearest'); en=ss(104,108,d[i])*(1-ss(127,130.5,d[i])); cs=((np.ravel(x)-Q[i,0])*-G[i,1]+(np.ravel(z)-Q[i,2])*G[i,0])>0; go=np.where(cs,go,0.); return np.where(ok,Q[i,1]-.10-np.maximum(D-(2.6-1.1*ss(.0,.05,go)),0)*(1.0+5.5*ss(.0,.10,go))-(1-en)*6,-99.),np.where(ok,D,99.)      # 靠峡谷那一侧收窄、立陡，藏在雪檐下面；靠山那一侧铺宽
  return f
_FILL=fillmap(); _zz,_xx=np.meshgrid(_Z0+np.arange(_H.shape[0])*_ST,_X0+np.arange(_H.shape[1])*_ST,indexing='ij'); _fy,_fd=_FILL(_xx,_zz); _fy=_fy.reshape(_H.shape); _H0=_H.copy(); _FM=np.clip(gaussian_filter((_fy>_H+.05).astype(float),2.)*2.2,0,1); np.maximum(_H,_fy,out=_H)
def flat(P):
  """走得到的地方不要比脚底低：踩出来的小路只留浅浅一道（原来低三四厘米，人像浮着）"""
  s=lambda M:map_coordinates(M,[(P[:,2]-_Z0)/_ST,(P[:,0]-_X0)/_ST],order=1,mode='nearest'); d=s(_T['d']); f=floorY(P[:,0],P[:,2]); dy=P[:,1]-f; k=ss(.45,.05,d)*(np.abs(dy)<.12); P=P.copy(); P[:,1]=np.where(dy<.02,P[:,1]+k*(np.maximum(dy,.012+.25*dy)-dy),P[:,1]); print('路面抬平',int((k>.5).sum())); return P
def settle(x,y,z):
  """雪挖低以后，地面实际落了多少（按网格量），石头和草跟着落"""
  if not(-32<x<-4 and -72<z<-44): return 0.
  h=[b.ray_cast((float(x),30.,float(z)),(0,-1,0))[0] for b in(_G0,_G1)]; return 0. if None in h else max(0.,min(h[0][1]-h[1][1],y-h[1][1]+.12))
def sink(P,F):
  """插在路边的杆子、小雪堆：脚下的雪挖低了多少，就跟着落多少"""
  import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
  n=len(P); w=np.unique(np.round(P*2000).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); f=w[F]; m=w.max()+1; g=sp.coo_matrix((np.ones(len(f)*2),(np.concatenate([f[:,0],f[:,1]]),np.concatenate([f[:,1],f[:,2]]))),shape=(m,m)); k,c=connected_components(g,False); c=c[w]; cnt=np.bincount(c,minlength=k); cx=np.bincount(c,P[:,0],k)/np.maximum(cnt,1); cz=np.bincount(c,P[:,2],k)/np.maximum(cnt,1); q=np.stack([cx,cz*0,cz],-1); h=map_coordinates(_H0,[(cz-_Z0)/_ST,(cx-_X0)/_ST],order=1,mode='nearest'); hn=map_coordinates(_H,[(cz-_Z0)/_ST,(cx-_X0)/_ST],order=1,mode='nearest'); d=h-np.minimum(hn,diglim(q)); print('落下去的零件',int((d>.05).sum()),'抬起来的',int((d<-.05).sum())); P=P.copy(); P[:,1]-=d[c]; return P
def tuck(P):
  """崖顶往里铺的那片雪，在雪橇路贴着崖边的地方收回来，免得盖住车辙"""
  from scipy.spatial import cKDTree; n=S['cliff'].wall[0].shape[0]*25; Q=P[:n].copy().reshape(-1,25,3); c=ROAD[0]; l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); D=cKDTree(c[(l>112)&(l<126.5)][:,[0,2]]).query(Q[:,1][:,[0,2]])[0]; k=(1-ss(3.6,4.6,D))[:,None]; Q[:,0]=Q[:,0]*(1-k)+(Q[:,1]+(Q[:,0]-Q[:,1])*.2*V(1,0,1)-V(0,.12,0))*k; return np.concatenate([Q.reshape(-1,3),P[n:]])
def diglim(P):
  """挖过以后，这些地方最高能有多高"""
  from scipy.spatial import cKDTree
  c=ROAD[0]; l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); d=np.arange(108,l[-1],.1); Q=np.stack([np.interp(d,l,c[:,k]) for k in range(3)],-1); D,i=cKDTree(Q[:,[0,2]]).query(P[:,[0,2]]); k=ss(108,113,d[i]); lim=Q[i,1]-.32*(1-ss(130.5,133,d[i]))-.03+np.where(D<2.0,0,np.maximum(D-2.0,0)**1.25*1.0)+(1-k)*9; return lim
_BP=pickle.load(open(OUT+'/bakeP.pkl','rb')) if os.path.exists(OUT+'/bakeP.pkl') else {}
def rebake(k,P):
  """零件改了形状、没重新烘的时候，按最近的旧点取光照（bakeP.pkl 存着烘光那一版的点）"""
  o=_BP.get(k); s=BK['sky'].get(k)
  if s is None or len(s)==len(P): return
  assert o is not None and len(o)==len(s),k+' 要重新烘光'
  from scipy.spatial import cKDTree; i=cKDTree(o).query(P)[1]; print('借旧光照',k,len(P))
  for t in('sky','lamp','sun'):
    if k in BK[t]: BK[t][k]=BK[t][k][i]
for grp in(S,M,N):
  for k,m in grp.items():
    if k in('boot','hare'): continue
    P,Nn,U,C,L,Sn,F=m.arrays(); assert np.isfinite(P).all() and np.isfinite(Nn).all(),k+' 有空的坐标或法线（画面会全黑）'; Nn=np.where((np.abs(Nn).sum(1)<.05)[:,None],V(0,1,0),Nn); m.ao is None and rebake(k,P); [BK[t].pop(k) for t in('sky','lamp','sun') if m.ao is not None and k in BK[t] and len(BK[t][k])!=len(P)]; P=sink(P,F) if k=='way' else P; P,Nn=dig(P,Nn,F) if k=='cliff' else (P,Nn); n=len(P); z=np.zeros(n,np.float32)
    if m.ao is not None: BK['sky'][k]=m.ao
    if getattr(m,'lampv',None) is not None: BK['lamp'][k]=m.lampv; BK['sun'][k]=m.sunv      # 支线的零件：自己算好的遮挡和灯光
    if k=='pool': BK['sky'][k]=np.where(L==ROCK,np.maximum(BK['sky'][k],.42),BK['sky'][k])
    if k.startswith('giant'): BK['sky'][k]=.40+.60*smooth(BK['sky'][k],F,n,5)            # 石巨人会动：贴身的暗部只留淡淡一层，不留死黑
    if grp is S:
      hg=P[:,1]-map_coordinates(_H,[(P[:,2]-_Z0)/_ST,(P[:,0]-_X0)/_ST],order=1,mode='nearest'); Sn=np.where((L==SNOW)&(Nn[:,1]>.1),ss(.15,.03,hg),Sn)
      if k=='snow':                                                                          # 大脚印的外圈往外铺宽一点、压到雪地下面，盖住地面网格的缺口
        q=np.array(PITS7,float); d2=np.hypot(P[:,0:1]-q[None,:,0],P[:,2:3]-q[None,:,1]); i=d2.argmin(1); rp=d2.min(1); e=(L==SNOW)&(rp>1.33)&(rp<1.60)&(np.abs(P[:,1])<.35); P=P.copy(); c=q[i][e]; v=(P[e][:,[0,2]]-c)*1.42; Nn=Nn.copy(); Nn[e]=nz(Nn[e]*V(.15,1,.15)); P[e,0]=c[:,0]+v[:,0]; P[e,2]=c[:,1]+v[:,1]; P[e,1]=map_coordinates(_H,[(P[e,2]-_Z0)/_ST,(P[e,0]-_X0)/_ST],order=1,mode='nearest')-.035; hg=np.where(rp<2.4,9.,hg); print('坑沿铺宽',int(e.sum()))
      if k=='cliff':                                                                        # 石柱之间的缝里暗，探出来的面亮
        f=noise3(95,3); Sn=np.where(L==ROCK,np.clip(Sn*(.75+.8*np.clip(f(P*.42),-.5,.5)),0,1),Sn); from scipy.spatial import cKDTree; p_,nn_,top_,base_=m.wall; i=cKDTree(p_).query(P[:,[0,2]])[1]; o=((P[:,[0,2]]-p_[i])*nn_[i]).sum(1); Sn=Sn.copy(); w_=np.arange(len(P))>=len(P)-m.ncor; Sn=np.where(w_,ss(.10,.75,Nn[:,1]),Sn); q=ss(-.55,1.05,o-base_(top_[i]-P[:,1])); BK['sky'][k]=np.where(L==ROCK,np.maximum(BK['sky'][k],.42*ss(-9,2,P[:,1])+.10)*(.42+.62*q),np.maximum(BK['sky'][k],.72+.2*Nn[:,1]))
      if k in('snow','camp','court','towers'): P=P.copy(); P[:,1]-=np.where((L==SNOW)&(hg>-.12),.075*ss(.11,.0,hg),0)      # 雪堆、坑沿的边埋进地里，不露缝
      if k=='snow': rp=np.min([np.hypot(P[:,0]-u,P[:,2]-v) for u,v in PITS7],0); Sn=np.where((L==SNOW)&(rp>.80)&(rp<2.6),np.maximum(Sn,ss(.80,1.12,rp)),Sn)
      if k=='snow' and k in BK['sky']:                                                       # 大脚印的雪沿：天光按平地算，免得发黄
        rp=np.min([np.hypot(P[:,0]-u,P[:,2]-v) for u,v in PITS7],0); BK['sky'][k]=np.where((L==SNOW)&(rp<1.6)&(rp>.78),np.maximum(BK['sky'][k],.98),BK['sky'][k])
    mesh(k,P,Nn,U,C,L,Sn,F,smooth(BK['sky'].get(k,z+.7),F,n),smooth(BK['lamp'].get(k,z),F,n),BK['sun'].get(k,z+1))
# ---- 冰柱：单独一层，透明材质。太阳照不照得到在 bake6 里查过；灯笼的暖光按距离算 ----
_IS=pickle.load(open(OUT+'/icesun.pkl','rb')) if os.path.exists(OUT+'/icesun.pkl') else {}
def icesun(k,P):
  """冰柱改了形状、没重新烘的时候，按最近的旧点取太阳"""
  s=BK['sun'].get('ic_'+k)
  if s is not None and len(s)==len(P): return s
  if k in _IS: from scipy.spatial import cKDTree; return _IS[k][1][cKDTree(_IS[k][0]).query(P)[1]]
  return np.ones(len(P),np.float32)
for grp in(S,M):
  for k,m in grp.items():
    if m.ice is None or not m.ice.n: continue
    P,Nn,U,C,L,Sn,F=m.ice.arrays(); la=np.zeros(len(P))
    if grp is S:
      for x,y,z,q in props_a.LAMPS: la+=q*.55/(.25+((P-V(x,y,z))**2).sum(1))
    mesh('ic_'+k,P,Nn,U*V(1,1),C,L,Sn,F,np.full(len(P),.8,np.float32),np.clip(la,0,3).astype(np.float32),icesun(k,P)); print('冰柱',k,len(F))
# ---- 地形 ----
P,Nn,F=_T['P'],_T['N'],_T['F']; P0_=P; P=flat(P); fy_,fd_=_FILL(P[:,0],P[:,2]); up_=fy_>P[:,1]+.01; P=P.copy(); P[:,1]=np.maximum(P[:,1],fy_); f_=F[up_[F].any(1)]; n_=np.zeros_like(P); [np.add.at(n_,f_[:,j_],np.cross(P[f_[:,1]]-P[f_[:,0]],P[f_[:,2]]-P[f_[:,0]])) for j_ in range(3)]; Nn=Nn.copy(); Nn[up_]=nz(n_[up_]); rk_=np.where(up_,ss(.80,.60,Nn[:,1]),_T['rock']); BK['sky']['ground']=np.where(up_,.9,BK['sky']['ground']); BK['sun']['ground']=np.where(up_,1.,BK['sun']['ground']); print('补实',int(up_.sum()),'个点'); P,Nn=dig(P,Nn,F); n=len(P); from mathutils.bvhtree import BVHTree; _G0,_G1=[BVHTree.FromPolygons(q.tolist(),F.tolist()) for q in(P0_,P)]; BK['sky']['ground']=np.maximum(BK['sky']['ground'],.62); mesh('ground',P,Nn,np.zeros((n,2)),np.ones((n,3)),np.zeros(n,int),rk_*np.clip((diglim(P)-P[:,1]*0-Y2-.35)/1.6,0,1)**.5,F,BK['sky']['ground'],np.zeros(n),BK['sun']['ground'])
# ---- 雪橇路最后一段：雪坡和崖顶之间原来有条缝，补一条雪路面 ----
def bed():
  c=ROAD[0]; l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); d=np.arange(111,134.6,.5); Q=np.stack([np.interp(d,l,c[:,k]) for k in range(3)],-1); t=nz(np.gradient(Q[:,[0,2]],axis=0)); f=noise2(77); u=np.array([-4.2,-3.0,-2.3,-1.75,-1.2,-.4,.4,1.2,1.75,2.3,3.0,4.2]); h=np.array([-3.4,-1.15,-.36,-.10,-.045,-.04,-.04,-.045,-.10,-.36,-1.15,-3.4]); e=.5*(1-ss(111,113.5,d))+.35*ss(132.5,134.5,d)
  U=u[None]*(1+.10*np.stack([f(d*.35,d*0+k) for k in range(12)],-1)*(np.abs(u)>1.6)); P=np.stack([Q[:,0,None]+t[:,1,None]*U,Q[:,1,None]+h[None]+(ss(116,120,d)*(1-ss(130.5,133,d)))[:,None]*np.interp(u,[.4,1.2,1.75,2.3,3.,4.2],[0,.05,.17,.66,2.05,5.2])[None]-e[:,None]+.05*np.stack([f(d*.6+3,d*0+k*1.7) for k in range(12)],-1)*(np.abs(u)>1.5),Q[:,2,None]-t[:,0,None]*U],-1)
  # 挨着悬崖的一边：不垂下去，卷成一道雪檐
  for sg in(-1,1):
    J=[i for i in range(12) if u[i]*sg>1.6]; J=J if sg>0 else J[::-1]; a_=Q[:,0]+t[:,1]*4.6*sg; b_=Q[:,2]-t[:,0]*4.6*sg; g=map_coordinates(_H,[(b_-_Z0)/_ST,(a_-_X0)/_ST],order=1,mode='nearest'); w=ss(1.0,2.6,gaussian_filter(Q[:,1]-g,2.))
    for i,(uu,hh) in zip(J,((1.75,-.07),(2.15,-.20),(2.18,-.52),(1.2,-.95))): e_=np.stack([Q[:,0]+t[:,1]*uu*sg,Q[:,1]+hh-e,Q[:,2]-t[:,0]*uu*sg],-1); P[:,i]=P[:,i]*(1-w[:,None])+e_*w[:,None]
  gq=P.reshape(-1,3); g_=np.minimum(map_coordinates(_H,[(gq[:,2]-_Z0)/_ST,(gq[:,0]-_X0)/_ST],order=1,mode='nearest'),diglim(gq)).reshape(P.shape[:2])
  for sg in(-1,1):
    a_=Q[:,0]+t[:,1]*4.6*sg; b_=Q[:,2]-t[:,0]*4.6*sg; g=map_coordinates(_H,[(b_-_Z0)/_ST,(a_-_X0)/_ST],order=1,mode='nearest'); w=1-ss(1.0,2.6,gaussian_filter(Q[:,1]-g,2.))
    for i in range(12):
      if u[i]*sg>1.: k=float(ss(1.1,2.6,abs(u[i]))); y=P[:,i,1]*(1-k)+(g_[:,i]-.03-.5*(abs(u[i])>4))*k; P[:,i,1]=P[:,i,1]*(1-w)+y*w
  m=Mesh(); grid(m,P,(1,1,1),SNOW,P[...,[0,2]].reshape(-1,2)*.5,1.,flip=False); p,n,uv,C,L,Sn,F=m.arrays()
  if n[:,1].mean()<0: F=F[:,::-1]; n=-n
  mesh('bed',p,n,uv,C,L,ss(.35,.8,n[:,1]),F,np.full(len(p),.95,np.float32),np.zeros(len(p)),np.ones(len(p),np.float32)); print('雪路面',len(F))
bed()
# ---- 远山（mount6.py 先算好）----
_M=np.load(OUT+'/mount.npz'); _c=_M['P'][_M['F']].mean(1); _k=(np.floor((np.arctan2(_c[:,0],-(_c[:,2]+30))/(2*np.pi)+1+.125)*4)%4).astype(int)
for j in range(4): u,f=np.unique(_M['F'][_k==j],return_inverse=True); n=len(u); mesh(f'mountains{j}',_M['P'][u],_M['N'][u],np.zeros((n,2)),np.ones((n,3)),np.zeros(n,int),_M['rk'][u],f.reshape(-1,3),_M['sk'][u],np.zeros(n),_M['sv'][u])
print('远山',len(_M['F']))
# ---- 实例 ----
TH,TW=BK['shape']; BX,BZ=_T['BX'],_T['BZ']; nr=lambda k,x,z:float(map_coordinates(BK['sun' if k=='sun' else 'sky']['near'].reshape(TH,TW),[[(z-BZ[0])/(BZ[1]-BZ[0])*TH],[(x-BX[0])/(BX[1]-BX[0])*TW]],order=1,mode='nearest')[0])
from mathutils.bvhtree import BVHTree
_gone=[]; _r=np.random.default_rng(66); _sp=[]                                    # 烘光时只分了三种雪松，这里打散成五种；换种类时高矮跟着折算
for i in range(3): _sp+=[(q,SPR[i][1]) for q in SC.pop(f'spruce{i}')]
for i in range(5): SC[f'spruce{i}']=[]
_rt=__import__('scipy.spatial',fromlist=['x']).cKDTree(np.concatenate([q[:,[0,2]] for q in ROAD]))
for (x,y,z,ry,s,c),h in _sp:
  if _rt.query((x,z))[0]<.30*s*h+1.6: _gone.append((x,z,.34*s*h)); continue      # 树枝不伸到雪橇路上
  k=int(_r.choice(5,p=(.24,.20,.18,.18,.20))); SC[f'spruce{k}'].append((x,y,z,ry,s*h/SPR[k][1]*(1.18 if k==3 else 1.)*_r.uniform(.90,1.12),c))
for k in('clod0','clod1'): SC[k]=SC[k][::2]
def sprinkle(num=120):
  """空雪地上添一点东西：半埋在雪里的小雪松、枯枝，三三两两挨着，避开走路和驾雪橇的地方"""
  r=np.random.default_rng(424); S_=lambda M,x,z:float(map_coordinates(M,[[(z-_Z0)/_ST],[(x-_X0)/_ST]],order=1,mode='nearest')[0]); f=noise2(88); H=lambda x,z:S_(_H,x,z); from scipy.spatial import cKDTree; big=cKDTree([(q[0],q[2]) for i in range(5) for q in SC[f'spruce{i}']]); n=0; c=ROAD[0]; rd=cKDTree(np.concatenate([q[:,[0,2]] for q in ROAD])); got=[]
  for _ in range(60000):
    if n>=num: break
    x,z=r.uniform(-46,40),r.uniform(-78,56); d=S_(_T['d'],x,z)
    if not(.9<d<9) or S_(_T['go'],x,z)>.01 or S_(_T['rockm'],x,z)>.1 or f(np.array([x*.16]),np.array([z*.16]))[0]<.12 or rd.query((x,z))[0]<3.3 or big.query((x,z))[0]<1.7 or math.hypot(H(x+.6,z)-H(x-.6,z),H(x,z+.6)-H(x,z-.6))>.75: continue
    if any((x-a)**2+(z-b)**2<.8 for a,b in got): continue
    got.append((x,z)); n+=1; y=H(x,z)
    if r.random()<.62: k=int(r.integers(5)); k%=2; s=r.uniform(.55,1.45)/SAPH; SC.setdefault(f'sap{k}',[]).append((x,y-.14*s*SAPH,z,r.uniform(0,6.28),s,r.uniform(.9,1.1)))
    else: SC['bush'].append((x,y-.03,z,r.uniform(0,6.28),r.uniform(.6,1.15),r.uniform(.9,1.1)))
  print('添的小树苗和枯枝',n)
sprinkle()
def pillars(num=230):
  """近处的陡崖上嵌石柱：原来只是一张贴图铺在坡上。朝坡下站着，一半埋在坡里"""
  r=np.random.default_rng(77); gz_,gx_=np.gradient(gaussian_filter(_H,1.5),_ST); sl=np.hypot(gx_,gz_); K=(_T['rockm']>.30)&(sl>1.05)&(_T['d']>1.3)&(_T['d']<17)&(_T['go']<.01); I=np.argwhere(K); r.shuffle(I); c=np.concatenate([q[:,[0,2]] for q in ROAD]); from scipy.spatial import cKDTree; rd=cKDTree(c); got=[]; n=0; al=[]
  for i,j in I:
    if n>=num: break
    x,z=_X0+j*_ST,_Z0+i*_ST; s=r.uniform(1.25,2.5)*(1 if _T['d'][i,j]>3 else .72); k=int(r.integers(4)); w=(.74,.95,.62,1.15)[k]*s
    if _T['d'][i,j]<.5+w or rd.query((x,z))[0]<1.9+w or any(math.hypot(x-a,z-b)<.62*(w+e) for a,b,e in got): continue
    a=math.atan2(-gx_[i,j],-gz_[i,j]); got.append((x,z,w)); n+=1; al.append((k,x+math.sin(a)*.24*s*min(1.6,sl[i,j]),_H[i,j]-s*r.uniform(.42,.66),z+math.cos(a)*.24*s*min(1.6,sl[i,j]),a+r.normal()*.25,s,r.uniform(.92,1.08)))
  q=np.array([(l[1],l[3]) for l in al]); nb=np.array([(np.hypot(*(q-v).T)<3.4).sum()-1 for v in q]); kp=nb>=3; kp=np.array([k and (np.hypot(*(q[kp]-v).T)<3.4).sum()>=3 for k,v in zip(kp,q)]); [SC.setdefault(f'col{l[0]}',[]).append(l[1:]) for l,k in zip(al,kp) if k]; print('嵌石柱',n,'成组留下',int(kp.sum()))      # 孤零零一根立在雪坡上不像山岩，只留三根以上挤在一起的
pillars()
sys.path.insert(0,'../hero'); import heropack; HV=heropack.read('../../../site/models/hero_v1/hero.wasm')
def herowall():
  """云桥峡谷：沿谷壁一块接一块排通用精修的岩壁（site/models/hero_v1，五种加左右反过来的）；原点在崖顶边线，+z 朝谷里"""
  p,nn,top,base=S['cliff'].wall; l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); r=np.random.default_rng(616); from scipy.spatial import cKDTree; RT=cKDTree(ROAD[0][:,[0,2]]); K=['A','B','C','D','E']; last=[]; n=0; at=lambda v,s:np.array([np.interp(s,l,v[:,k]) for k in range(v.shape[1])]) if v.ndim>1 else float(np.interp(s,l,v))
  s=3.
  while s<l[-1]-2:
    k_=1.02+r.uniform(-.07,.10); a_,b_=at(p,max(0,s-3.8)),at(p,min(l[-1],s+3.8)); t=(b_-a_)/max(1e-6,np.linalg.norm(b_-a_)); q=np.array([t[1],-t[0]]); m=at(nn,s); q=q if q@m>0 else -q; c=at(p,s); x,z=c+q*1.15
    y=min(at(top,np.clip(s+d,0,l[-1])) for d in(-4.6,-2.3,0,2.3,4.6))-.42; dn,i=RT.query((x,z)); y=min(y,ROAD[0][i,1]-.75) if dn<7 else y
    if x<49:
      if abs(x)<8: y=min(y,Y2-1.1)
      c_=[k for k in K if k not in last[-3:]]; k=str(r.choice(c_)); mx='x' if r.random()<.5 else ''; ry=math.atan2(q[0],q[1])
      if abs(x-8.2)<13 and z>-34:                             # 倒挂的小木屋旁边：石脚不许伸进屋里，换一种或者往后退
        def hit(kk,back,ks): p_=HV['wall'+kk]['p']*ks; X_=x-q[0]*back+p_[:,0]*math.cos(ry)+p_[:,2]*math.sin(ry); Z_=z-q[1]*back-p_[:,0]*math.sin(ry)+p_[:,2]*math.cos(ry); return int(((np.abs(X_-8.2)<2.62)&(Z_<-31.0)&(Z_>-36.4)&(p_[:,1]+y<-.6)).sum())
        o=min(((hit(a+b,bk,ks),bk+(1.05-ks)*2.6,j,bk,ks) for ks in(1.02,.88,.76) for bk in(0,.3,.6,.9,1.2,1.8) for j,(a,b) in enumerate((a,b) for a in c_ for b in('','x'))),key=lambda t:(t[0]>0,t[0] if t[0] else 0,t[1])); k,mx=[(a,b) for a in c_ for b in('','x')][o[2]]; k_=o[4]; x-=q[0]*o[3]; z-=q[1]*o[3]; print('小屋旁的岩壁',k+mx,'后退',o[3],'大小',k_,'还碰着',o[0])
      last.append(k); SC.setdefault('hw'+k+mx,[]).append((x,y,z,ry,k_,r.uniform(.94,1.06))); n+=1
    s+=7.7*k_
  print('通用岩壁',n,'块')
herowall()
from scene6 import HEROB,gy as _gy
for i in range(5): SC[f'rock{i}']=[q for j,q in enumerate(SC[f'rock{i}']) if q[4]>.34 or j%3==0]      # 小碎石少一些：远看像撒的白渣
for i,x,z,q in HEROB: SC['crag%d'%(i%2) if q>.55 else 'rock%d'%(i%5)].append((x,_gy(x,z)-.02,z,i*1.3,q*(1.25 if q>.55 else 1.05),1.))
for k in[k for k in SC if k.startswith('col')]: SC[k]=[(x,y-.80*s,z,a,s*1.5,c) for x,y,z,a,s,c in SC[k][::2]]      # 换成通用大石：原点在石脚，不在正中
for k,L in SC.items():
  if not L: continue
  if k.startswith(('rock','crag')): L=[(x,y-(.16 if k.startswith('rock') else .10)*s,z,ry,s,c) for x,y,z,ry,s,c in L]      # 石头埋深一点
  if k.startswith('spruce'):                                # 坡上的树往下坐：下坡那边的裙边才不会悬空
    g0=lambda x,z:float(map_coordinates(_H,[[(z-_Z0)/_ST],[(x-_X0)/_ST]],order=1,mode='nearest')[0]); L=[(x,y-min(.55*s,max(0.,max(g0(x,z)-g0(x+math.cos(t)*1.1*s,z+math.sin(t)*1.1*s) for t in np.arange(8)*np.pi/4)-.10)*.62),z,ry,s,c) for x,y,z,ry,s,c in L]
  a=np.zeros((len(L),8),np.float32)
  for j,(x,y,z,ry,s,c) in enumerate(L): inn=BX[0]<x<BX[1] and BZ[0]<z<BZ[1]; tree=k.startswith(('spruce','sap','hw','col','birch','rock','crag','bush','skirt')); rg_=2.9 if k.startswith(('spruce','birch')) else 1.9; g=max(nr('sky',x+np.sin(t)*rg_*s,z+np.cos(t)*rg_*s) for t in np.arange(8)*np.pi/4) if tree and inn else nr('sky',x,z) if inn else .85; a[j]=(x,y,z,ry,s,c,1.,np.clip(g*1.10+.06,.66 if tree else .35,1))
  a[:,1]=np.minimum(a[:,1],diglim(a[:,:3].astype(float))+(-.05 if k!='skirt' else 0)) if not k.startswith('hw') else a[:,1]; a[:,1]-=[0. if k.startswith('hw') else settle(*q[:3]) for q in a]; toc['inst'][k]=add(a)+[len(L)]
toc['inst']['wood']=add(_M['wood'].astype(np.float32))+[len(_M['wood'])]
dc=decals(); dc={k:[(q[0],max(q[1],float(floorY(np.array([q[0]]),np.array([q[2]]))[0])+.030) if q[1]>-.02 else q[1],*q[2:]) for q in v] for k,v in dc.items()}
for k in('boot','hare'): dc[k]=[(x+o*np.sin(ry),y,z+o*np.cos(ry),ry,s,s) for j,(x,y,z,ry,s,c) in enumerate(SC.get(k,[])) for o in[(.22 if j%2 else -.20)+_r.normal()*.05 if k=='boot' else 0.]]      # 两个人的靴子印错开半步，不要并排; toc['inst'].pop(k,None)
toc['dec']={k:add(np.asarray(v,np.float32))+[len(v)] for k,v in dc.items() if v}
h=json.dumps(toc,separators=(',',':')).encode(); h+=b' '*((-len(h))%4); raw=struct.pack('<II',0x36484351,len(h))+h+b''.join(dat); z=gzip.compress(raw,9); open(DST+'/ch6.wasm','wb').write(z)
# ---- 贴图 ----
for f in('alb','nrm','orh','farn','farm'): open(f'{DST}/{f}.webp','wb').write(open(f'{OUT}/{f}.webp','rb').read())
enc=lambda v:np.clip(v*.5+.5,0,1); W_=lambda f,a,q:cv2.imwrite(f'{DST}/{f}.webp',(np.clip(a[...,::-1],0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
def _keep(sh):
  zz,xx=np.meshgrid(np.linspace(BZ[0],BZ[1],sh[0]),np.linspace(BX[0],BX[1],sh[1]),indexing='ij'); return 1-map_coordinates(_FM,[(zz-_Z0)/_ST,(xx-_X0)/_ST],order=1,mode='nearest')      # 补实的地方，原来的坡面法线不能用了
W_('gnd',np.dstack([enc(-_T['dnx']*1.0*_keep(_T['dnx'].shape)),enc(-_T['dnz']*1.0*_keep(_T['dnx'].shape)),_T['tmap']]),86)
g=lambda k,s:gaussian_filter(BK[k]['near'].reshape(TH,TW),s); # 雪橇路挖开的那一段：光照原来是按埋在雪里烘的，会发黄，改成露天的
zz,xx=np.meshgrid(BZ[0]+(np.arange(TH)+.5)/TH*(BZ[1]-BZ[0]),BX[0]+(np.arange(TW)+.5)/TW*(BX[1]-BX[0]),indexing='ij'); q_=np.stack([xx.ravel(),zz.ravel()*0,zz.ravel()],-1); h_=map_coordinates(_H,[(q_[:,2]-_Z0)/_ST,(q_[:,0]-_X0)/_ST],order=1,mode='nearest'); from scipy.spatial import cKDTree as _K; c_=ROAD[0]; l_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c_,axis=0),axis=1))]); rn=_K(c_[l_>106][:,[0,2]]).query(q_[:,[0,2]])[0]; w_=np.maximum.reduce([ss(.02,.25,h_-diglim(q_)),ss(5.2,3.6,rn),ss(3.4,2.2,_K(S['cliff'].wall[0]).query(q_[:,[0,2]])[0]),.85*ss(3.0,2.0,_K(np.array(PITS7)).query(q_[:,[0,2]])[0])]).reshape(TH,TW);
for a_,b_,q0_ in _gone:                                   # 挪走的树：地上的暗影也一起去掉（树影往太阳的反方向拖）
  for k_ in range(6): w_=np.maximum(w_,ss(q0_*1.5+1.,q0_*.9,np.hypot(xx-a_-k_*q0_*.55*.92,zz-b_+k_*q0_*.55*.39)))
w_=np.clip(gaussian_filter(w_,2.)*1.15,0,1); g0=g; g=lambda k,s:g0(k,s)*(1-w_)+dict(sky=np.maximum(g0(k,s),.93),lamp=g0(k,s)*.4,sun=np.maximum(g0(k,s),.95))[k]*w_; g1=g; g=lambda k,s:np.maximum(g1(k,s),.66) if k=='sky' else g1(k,s)      # 天光不要太低，雪地才不发黄
W_('gnl',np.dstack([g('sky',.9),np.sqrt(np.clip(g('lamp',.9)/(1+.9*g('lamp',.9))*2,0,1)),g('sun',.7)]),90)
print('原始',len(raw)//1024,'KB 压缩',len(z)//1024,'KB',{f:os.path.getsize(f'{DST}/{f}')//1024 for f in sorted(os.listdir(DST))})
