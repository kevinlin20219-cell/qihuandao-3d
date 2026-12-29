#!/usr/bin/env python3
"""镜框背板改浅、背面刻一朵大樱花（镜子转过来以后背面常被看到）。直接改 props5.wasm；重跑 props5.py、pack5.py 以后要再跑一次这个。"""
import os,sys,json,struct,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); exec(open(H+'/props5.py').read().split('# ==================== 茶亭')[0])
F=H+'/../../../site/models/ch5_env/props5.wasm'; TY=(('p','<f4',3),('n','i1',4),('u','<u2',2),('c','u1',4),('m','u1',4))
def rd(f):
  b=open(f,'rb').read(); n=struct.unpack('<I',b[:4])[0]; R={}
  for k,(o,nv,ni) in json.loads(b[4:4+n]).items():
    o+=4+n; m={}
    for q,t,w in TY: a=np.frombuffer(b,t,nv*w,o); o+=a.nbytes; m[q]=a.reshape(-1,w).copy()
    m['i']=np.frombuffer(b,'<u2',ni,o).copy(); R[k]=m
  return R
def wr(f,R):
  hd={};bl=[];off=0
  for k,m in R.items(): b=b''.join(m[q].astype(t).tobytes() for q,t,w in TY)+m['i'].astype('<u2').tobytes(); b+=b'\0'*(-len(b)%4); hd[k]=[off,len(m['p']),int(m['i'].size)]; bl.append(b); off+=len(b)
  j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(f,'wb').write(struct.pack('<I',len(j))+j+b''.join(bl))
R=rd(F); m=R['mhead']; p=m['p']
if (p[:,2]<-.075).any(): sys.exit('已经改过了')
s=(np.abs(p[:,0])<.47)&(np.abs(p[:,1])<.47)&(p[:,2]<-.02)&(p[:,2]>-.05); print('背板',s.sum()); m['c'][s,:3]=np.clip(m['c'][s,:3]*np.array([1.9,1.9,1.9]),0,255)
k=K(97); blossom(k,[0,0,-.052],.20,[0,0,-1],'#c07a68',PLAIN); [k.beam([-.46,y,-.055],[.46,y,-.055],.035,.05,WOOD,'#7a5236',.006) for y in(-.36,.36)]; [blossom(k,[x,y,-.05],.055,[0,0,-1],'#c98d78',PLAIN) for x,y in((-.30,.17),(.31,-.16),(.27,.22))]; k.ball((0,0,-.078),.018,PLAIN,'#d9b25a',8); save('/tmp/mh.wasm',{'x':fin(k,None)}); a=rd('/tmp/mh.wasm')['x']; n=len(p); R['mhead']={q:np.concatenate([m[q],a[q]+(n if q=='i' else 0)]).astype(m[q].dtype) for q in m}; wr(F,R)
