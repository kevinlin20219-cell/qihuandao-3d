#!/usr/bin/env python3
"""把 side_new.py 做的几件装进仓库的 ch6.wasm，并给没有雪堆的石头脚下补雪堆（skirt 实例）。别的零件原样不动；石脚已经补过就只换零件。"""
import gzip,json,os,pickle,struct,sys,numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.interpolate import LinearNDInterpolator
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/models/ch6_env/ch6.wasm'); OUT=os.environ.get('OUT','/home/claude/w6')
b=gzip.decompress(open(F,'rb').read()); n=struct.unpack('<I',b[4:8])[0]; J=json.loads(b[8:8+n]); D=bytearray(b[8+n:])
def add(a):
  a=np.ascontiguousarray(a)
  while len(D)%4: D.append(0)
  r=[len(D),int(a.size),a.dtype.str[1:]]; D.extend(a.tobytes()); return r
u8=lambda v:(np.clip(v,0,1)*255+.5).astype(np.uint8); i8=lambda v:np.clip(np.round(v*127),-127,127).astype(np.int8); nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def uvbase(n,F,U): g=coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(n,n)); k,c=connected_components(g,False); lo=np.full((k,2),1e9); np.minimum.at(lo,c,U); return np.floor(lo)[c]
if os.path.exists(OUT+'/side_new.pkl'):
  for name,((P,N,U,C,L,Sn,T),sky,lamp,sun) in pickle.load(open(OUT+'/side_new.pkl','rb')).items():      # 和 pack6.mesh 一样的压法
    c=(P.max(0)+P.min(0))/2; q=float(np.abs(P-c).max())*1.0001; p=np.concatenate([np.round((P-c)/q*32767),np.zeros((len(P),1))],1).astype(np.int16); U=np.clip(np.round((U-uvbase(len(P),T,U))*512),-32767,32767).astype(np.int16)
    J['meshes'][name]=dict(c=[round(float(v),5) for v in c],q=round(q,6),n=len(P),p=add(p),nr=add(np.concatenate([i8(nz(N)),np.zeros((len(P),1),np.int8)],1)),uv=add(U),col=add(np.concatenate([u8(np.sqrt(np.clip(C/1.6,0,1))),u8(Sn)[:,None]],1)),cut=None,bk=add(np.concatenate([u8(sky)[:,None],u8(np.sqrt(np.clip(lamp/(1+.9*lamp)/4,0,1)))[:,None],u8(sun)[:,None],L.astype(np.uint8)[:,None]],1)),i=add(np.diff(T.astype(np.uint32).ravel(),prepend=np.uint32(0)).astype(np.uint32))); print('换',name,len(P))
I=lambda k:np.frombuffer(bytes(D[J['inst'][k][0]:J['inst'][k][0]+J['inst'][k][1]*4]),'<f4').reshape(-1,8).copy()
def put(k,a): J['inst'][k]=add(a.astype('<f4'))+[len(a)]
sk=I('skirt')
if len(sk)<30:
  g=J['meshes']['ground']; P=np.frombuffer(bytes(D[g['p'][0]:g['p'][0]+g['p'][1]*2]),'<i2').reshape(-1,4)[:,:3]/32767*g['q']+np.array(g['c']); H=LinearNDInterpolator(P[:,[0,2]],P[:,1]); GS=LinearNDInterpolator(P[:,[0,2]],np.frombuffer(bytes(D[g['bk'][0]:g['bk'][0]+g['bk'][1]]),'u1').reshape(-1,4)[:,0]/255.); r=np.random.default_rng(66); new=[]; low=lambda x,z,s: min(float(H(x,z)),min(float(H(x+np.sin(t)*1.25*s,z+np.cos(t)*1.25*s)) for t in np.arange(8)*np.pi/4)+.10*s)-.012      # 四周最低的一边也埋得住，不露硬边
  for k in[k for k in J['inst'] if k[:4] in('rock','crag')]:
    big=1.0 if k[0]=='c' else .92
    for x,y,z,ry,s,c,o,sky in I(k):
      if np.hypot(sk[:,0]-x,sk[:,2]-z).min()<.7*s: continue
      e=[float(H(x+np.sin(t)*s,z+np.cos(t)*s)) for t in np.arange(6)*np.pi/3]; h=float(H(x,z))
      if not np.isfinite(h+sum(e)) or max(e)-min(e)>.42*s: continue
      for j in range(1): t=r.random()*6.283; d=.10*s if j==0 else .72*s; new.append((x+np.sin(t)*d,low(x+np.sin(t)*d,z+np.cos(t)*d,s*(1. if j==0 else .56)),z+np.cos(t)*d,r.random()*6.283,s*big*(r.uniform(.92,1.08) if j==0 else r.uniform(.45,.68)),1.,1.,float(GS(x,z))))
  # 雪堆边上的法线慢慢转成朝天，和雪地的明暗接上，不露一圈硬边
  t=J['meshes']['skirt']; p=np.frombuffer(bytes(D[t['p'][0]:t['p'][0]+t['p'][1]*2]),'<i2').reshape(-1,4)[:,:3]/32767*t['q']+np.array(t['c']); N=np.frombuffer(bytes(D[t['nr'][0]:t['nr'][0]+t['nr'][1]]),'i1').reshape(-1,4).copy(); k=np.clip((np.hypot(p[:,0],p[:,2])/1.36-.45)/.40,0,1)[:,None]; q=nz(N[:,:3]/127.*(1-k)+np.array([0,1.,0])*k); N[:,:3]=i8(q); t['nr']=add(N)
  put('skirt',np.concatenate([sk,np.array(new,np.float32)])); print('石脚雪堆',len(sk),'→',len(sk)+len(new))
  a=I('rock2'); m=np.hypot(a[:,0]-10.4,a[:,2]-45.2)<.08; print('水车右边像碎壳的石头拿掉',m.sum()); put('rock2',a[~m])
  a=I('rock1'); m=np.hypot(a[:,0]-14.2,a[:,2]-17.)<.05; print('拿掉歪插的小石片',m.sum()); put('rock1',a[~m])
use=[]
def walk(x):
  if isinstance(x,list):
    if len(x)>2 and isinstance(x[2],str) and x[2] in('i2','u2','i1','u1','u4','f4'): use.append(x); return
    [walk(y) for y in x]
  elif isinstance(x,dict): [walk(y) for y in x.values()]
walk(J); out=bytearray()
for v in sorted(use,key=lambda v:v[0]):
  while len(out)%4: out.append(0)
  a=v[0]; v[0]=len(out); out+=D[a:a+v[1]*dict(i2=2,u2=2,i1=1,u1=1,u4=4,f4=4)[v[2]]]
h=json.dumps(J,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); z=gzip.compress(struct.pack('<II',0x36484351,len(h))+h+bytes(out),9,mtime=0); open(F,'wb').write(z); print(len(z))
