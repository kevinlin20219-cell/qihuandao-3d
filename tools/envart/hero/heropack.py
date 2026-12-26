#!/usr/bin/env python3
"""通用精修模型包的读、写、检查、搬运。格式和第一到五章的 models.wasm / common.wasm 完全一样，搬过去就能用。
  python3 heropack.py ls    包            列出每个模型的顶点数、面数、大小（米）
  python3 heropack.py check 包            检查能不能用（有问题就列出来，退出码 1）
  python3 heropack.py take  来源包 目标包 名字[=新名字] …    把模型拷进某一章的包；目标包里别的模型一个字节都不变；名字可以用 * 通配
一个模型 = 近模「名字」，可选中模「名字_m」，远模「名字_f」（树的远模也可以叫 名字F）。take 只写近模名字时，会把 _m、_f、F 一起带上。
顶点 24 字节：位置 f32×3、法线 i8×4、贴图坐标 u16×2（0–65535 = 0–1）、颜色 u8×4；三角形下标 u16，所以一个模型最多 65535 个顶点。"""
import sys,struct,json,fnmatch,numpy as np
def read(f):
  """→ {名字: dict(p, n, u, c, i)}，数组都是原始类型"""
  b=open(f,'rb').read(); n=struct.unpack('<I',b[:4])[0]; R={}
  for k,(o,nv,ni) in json.loads(b[4:4+n]).items():
    o+=4+n; g=lambda t,m,a: np.frombuffer(b,t,m,o+a)
    R[k]=dict(p=g('<f4',nv*3,0).reshape(-1,3),n=g('i1',nv*4,nv*12).reshape(-1,4),u=g('<u2',nv*2,nv*16).reshape(-1,2),c=g('u1',nv*4,nv*20).reshape(-1,4),i=g('<u2',ni,nv*24).reshape(-1,3))
  return R
def write(f,R):
  H={}; B=b''.join; out=[]; off=0
  for k,m in R.items():
    d=B([np.asarray(m['p'],'<f4').tobytes(),np.asarray(m['n'],'i1').tobytes(),np.asarray(m['u'],'<u2').tobytes(),np.asarray(m['c'],'u1').tobytes(),np.asarray(m['i'],'<u2').tobytes()]); d+=b'\0'*(-len(d)%4); H[k]=[off,len(m['p']),int(np.size(m['i']))]; out.append(d); off+=len(d)
  h=json.dumps(H).encode(); h+=b' '*(-len(h)%4); open(f,'wb').write(struct.pack('<I',len(h))+h+B(out))
def kin(k,S): return [x for x in(k,k+'_m',k+'_f',k+'F') if x in S]
def take(src,dst,names):
  S,D=read(src),read(dst); got=[]
  for q in names:
    a,_,b=q.partition('='); hit=fnmatch.filter(S,a) if '*' in a else kin(a,S)
    if not hit: sys.exit(f'来源包里没有 {a}')
    for k in hit: t=b+k[len(a):] if b else k; got.append((k,t,t in D)); D[t]=S[k]
  write(dst,D); return got
def check(R):
  bad=[]
  for k,m in R.items():
    e=lambda s: bad.append(f'{k}：{s}'); nv=len(m['p'])
    if not np.isfinite(m['p']).all(): e('位置里有坏数'); continue
    if nv>65535: e('顶点超过 65535')
    if len(m['i']) and m['i'].max()>=nv: e('三角形下标越界')
    if (np.abs(m['n'][:,:3].astype(int)).max(1)<20).any(): e('有顶点没有法线')
    a,b,c=(m['p'][m['i'][:,j]] for j in range(3)); z=(np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-9).sum()
    if z>len(m['i'])*.02: e(f'{z} 个面积为零的三角形')
    if not k.endswith(('_f','_m','F','H')) and len(m['i'])>400 and len(kin(k,R))==1 and not k.endswith('_b'): e('没有远模（名字_f）')
  return bad
if __name__=='__main__':
  if len(sys.argv)<3: sys.exit(__doc__)
  w,*a=sys.argv[1:]
  if w=='ls':
    for k,m in read(a[0]).items(): s=np.ptp(m['p'],axis=0); print(f'{k:16s} {len(m["p"]):6d} 顶点 {len(m["i"]):6d} 面  {s[0]:.2f}×{s[1]:.2f}×{s[2]:.2f} 米  底 y={m["p"][:,1].min():.2f}')
  elif w=='check':
    b=check(read(a[0])); print('\n'.join(b) or '检查通过'); sys.exit(1 if b else 0)
  elif w=='take':
    for k,t,old in take(a[0],a[1],a[2:]): print(k,'→',t,'（换掉原来的）' if old else '（新加）')
