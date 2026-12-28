"""只把几件零件换进 ch6.wasm，其余一个字节不动（整套重新打包时，烘焙的随机点会让全场的明暗都变一点点）。
用法：python3 splice6.py 新打包的ch6.wasm 仓库里的ch6.wasm 零件名 零件名…   名字前加 - 表示删掉"""
import gzip,json,struct,sys
SZ=dict(i2=2,u2=2,i1=1,u1=1,u4=4,f4=4)
def rd(f): b=gzip.decompress(open(f,'rb').read()); assert b[:4]==b'QCH6'; n=struct.unpack('<I',b[4:8])[0]; return json.loads(b[8:8+n]),b[8+n:]
N,n=rd(sys.argv[1]); O,o=rd(sys.argv[2]); o=bytearray(o)
def arrs(v): return [(k,r) for k,r in v.items() if isinstance(r,list) and len(r)>2 and isinstance(r[2],str)]
for k in sys.argv[3:]:
  if k[0]=='-': O['meshes'].pop(k[1:],None); print('删',k[1:]); continue
  v=dict(N['meshes'][k])
  for f,r in arrs(v):
    while len(o)%4: o.append(0)
    d=n[r[0]:r[0]+r[1]*SZ[r[2]]]; v[f]=[len(o),*r[1:]]; o+=d
  O['meshes'][k]=v; print('换',k,v['n'])
# 去掉没人用的旧数据
use=[]; J=O
def walk(x):
  if isinstance(x,list):
    if len(x)>2 and isinstance(x[2],str) and x[2] in SZ: use.append(x); return
    for y in x: walk(y)
  elif isinstance(x,dict):
    for y in x.values(): walk(y)
walk(J); out=bytearray()
for r in sorted(use,key=lambda r:r[0]):
  while len(out)%4: out.append(0)
  a=r[0]; r[0]=len(out); out+=o[a:a+r[1]*SZ[r[2]]]
h=json.dumps(J,separators=(',',':')).encode(); h+=b' '*((-len(h))%4); z=gzip.compress(struct.pack('<II',0x36484351,len(h))+h+bytes(out),9); open(sys.argv[2],'wb').write(z); print(len(z))
