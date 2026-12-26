#!/usr/bin/env python3
"""给小路边的樱花树挑树形和朝向：小路上头要修掉低枝（ch5_sakura.ts 的 TRIM），挑一个修得最少的，免得一棵树只剩光杆。
先跑 terrain.py、sakura.py；结果写到 fit5.json，bake.py 读它。"""
import numpy as np, json, os, struct
from scipy.ndimage import gaussian_filter
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/e5'); SK=json.load(open(D+'/trees5.json')); T=np.load(OUT+'/terrain.npz'); M=json.load(open(OUT+'/meta.json')); X0,Z0,S=M['X0'],M['Z0'],M['S']; wp=T['wp']; N=wp.shape[0]
q=wp.reshape(N//16,16,N//16,16).mean((1,3)); sm=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))          # 着色器里取的是 1024 图的第 3 级，一格约 1.75 米
def road(x,z):
  u=(x-X0)/S*(N//16)-.5; v=(z-Z0)/S*(N//16)-.5; i=np.clip(np.floor(u).astype(int),0,N//16-2); j=np.clip(np.floor(v).astype(int),0,N//16-2); f=u-i; g=v-j; return sm(.20,.52,q[j,i]*(1-f)*(1-g)+q[j,i+1]*f*(1-g)+q[j+1,i]*(1-f)*g+q[j+1,i+1]*f*g)
b=open(OUT+'/sak5.bin','rb').read(); n=struct.unpack('<I',b[:4])[0]; H=json.loads(b[4:4+n]); base=4+n; P={k:np.frombuffer(b,'<i2',H['sk'+k][2]*3,base+H['sk'+k][1]).reshape(-1,3)*H['pq'] for k in 'ABCDEFGH'}; SC=dict(G=.92,E=1.04,H=1.02,F=.96); res={}; cnt={}
near=[i for i,t in enumerate(SK) if i<55 and i not in(13,14,15)]
def loss(k,x,z,s):
  p=P[k]*s*SC.get(k,1.); o=[]
  for a in np.arange(0,6.283,.349):
    X=p[:,0]*np.cos(a)+p[:,2]*np.sin(a)+x; Z=-p[:,0]*np.sin(a)+p[:,2]*np.cos(a)+z; o.append((float((road(X,Z)*(p[:,1]<3.35)).mean()),round(float(a),3)))
  return min(o)
for i in near:
  x,z,s=SK[i][:3]; best=None
  for k in 'ABCDEFGH':
    l,a=loss(k,x,z,s); close=sum(1 for j,(k2,_,_) in res.items() if k2==k and np.hypot(SK[j][0]-x,SK[j][1]-z)<9); c=l+.05*close+.004*cnt.get(k,0)+(.10 if k=='D' and l>.004 else 0)+(.30 if k=='D' and (i in(9,10,12) or float(np.max(road(x+np.cos(np.arange(12)*.5236)*.9,z+np.sin(np.arange(12)*.5236)*.9)))>.02) else 0)+(.30 if i==1 and k not in 'ABG' else 0)+(.03 if k=='H' and i in(2,5) else 0)
    if best is None or c<best[0]: best=(c,k,a,l)
  res[i]=(best[1],best[2],round(best[3],3)); cnt[best[1]]=cnt.get(best[1],0)+1
json.dump({str(i):v for i,v in res.items()},open(OUT+'/fit5.json','w')); print('各树形几棵',cnt); print('修得最多的',sorted(((v[2],i,v[0]) for i,v in res.items()),reverse=True)[:8])
