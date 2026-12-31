#!/usr/bin/env python3
"""只改第六章几个小棚顶上的雪：直接改 ch6.wasm 里的顶点；面、贴图坐标、烘好的光和别的零件都不动。要用带 bpy 的 python 跑。
从固定的旧模型（BASE 那个提交的 ch6.wasm）里认出是哪些顶点，所以可以反复跑；ROOFS 里的新参数要和 props_a.py、scene6.py 里的一样。"""
import gzip,json,struct,os,sys,subprocess,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0,H)
from kit import *; from props_a import FLAT
BASE='9d33050'; NM='site/models/ch6_env/ch6.wasm'; F=H+'/../../../'+NM; Rs,Rw=rotm(.16,0,0),rotm(0,0,-.10); FX=(15.,1.2+1.14,-6.6)
ROOFS=[('snow','工棚',(4.46,3.74),(-10.5,2.50,20.4),Rs,dict(seed=40,nu=26,nv=22),.36,dict(lip=.08,droop=.17,lump=.3),.27,FLAT,0),
 ('camp','木屋旁的柴棚',(1.36,1.78),(-3.88,1.36,40.66),Rw,dict(seed=12,nu=11,nv=13),.27,dict(lip=.05,droop=.06),.21,dict(FLAT,lip=.0,droop=.05),0),
 ('towers','狐狸塔前的木洞',(2.94,1.96),(FX[0],FX[1]+.30,FX[2]),None,dict(seed=17,nu=26,nv=22),.42,dict(lip=.10,droop=.20,pw=3.0,lump=.34),.30,dict(FLAT,lip=.05,droop=.09),0),
 ('towers','木洞顶上原来那个鼓包，压进雪里',(1.05,1.0),(FX[0]-.75,FX[1]+.52,FX[2]-.1),None,dict(seed=23,nu=14,nv=14),.16,dict(lip=.05,pw=2.2,lump=.3),.02,dict(lip=.05,pw=2.2,lump=.3),-.08)]
for x,z in((-12.9,-7.2),(2.3,-13.),(12.6,-7.4)):
  for s in(-1,1): ROOFS.append(('towers','告示牌小顶',(.54,.62),(x+s*.23,1.2+1.795,z-.10),rotm(0,0,-s*.5),dict(seed=int(x)+s,nu=7,nv=8),.13,dict(lip=.05,droop=.02,pw=7.),.10,dict(lip=.015,droop=.0,pw=16,wave=0.,lipw=.2,lump=.05),0))
def rd(b): b=gzip.decompress(b); n=struct.unpack('<I',b[4:8])[0]; return json.loads(b[8:8+n]),bytearray(b[8+n:])
def arr(D,r,t,w): return np.frombuffer(bytes(D[r[0]:r[0]+r[1]*np.dtype(t).itemsize]),t).reshape(-1,w).copy()
J0,D0=rd(subprocess.check_output(['git','show',BASE+':'+NM],cwd=H+'/../../..')); J,D=rd(open(F,'rb').read())
def mk(sz,c,R,o,t,k): m=Mesh(); pillow(m,*sz,t,R,c,**o,**k); a=m.arrays(); return a[0],a[1]
for k,nm,sz,c,R,o,t0,k0,t1,k1,dy in ROOFS:
  g0,g=J0['meshes'][k],J['meshes'][k]; P0=arr(D0,g0['p'],'<i2',4)[:,:3]/32767*g0['q']+np.array(g0['c']); Po,_=mk(sz,c,R,o,t0,k0); Pn,Nn=mk(sz,(c[0],c[1]+dy,c[2]),R,o,t1,k1); n=len(Po); tol=3*g0['q']/32767+2e-4
  j=[q for q in np.nonzero(np.abs(P0-Po[0]).max(1)<tol)[0] if q+n<=len(P0) and np.abs(P0[q:q+n]-Po).max()<tol]; assert len(j)==1,(nm,'找到',len(j),'处'); assert g['n']==g0['n'],k+' 的顶点数变了，先换 BASE'; i=slice(j[0],j[0]+n)
  raw=arr(D,g['p'],'<i2',4); nr=arr(D,g['nr'],'i1',4); q=(Pn-np.array(g['c']))/g['q']; assert np.abs(q).max()<=1; raw[i,:3]=np.round(q*32767); nr[i,:3]=np.round(nz(Nn)*127); D[g['p'][0]:g['p'][0]+raw.nbytes]=raw.tobytes(); D[g['nr'][0]:g['nr'][0]+nr.nbytes]=nr.tobytes(); print(nm,n,'个点')
h=json.dumps(J,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); open(F,'wb').write(gzip.compress(struct.pack('<II',0x36484351,len(h))+h+bytes(D),9,mtime=0)); print('写好了',os.path.getsize(F)//1024,'KB')
