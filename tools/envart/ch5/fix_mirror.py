#!/usr/bin/env python3
"""镜框背板改浅、四角卡着碎镜子；镜片两面都是镜子（镜子转过来以后背面常被看到）。直接改 props5.wasm；重跑 props5.py、pack5.py 以后要再跑一次这个。"""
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
if len(p)>850 and R['mgl0']['p'][:,2].min()<-.05: sys.exit('已经改过了')
s=(np.abs(p[:,0])<.47)&(np.abs(p[:,1])<.47)&(p[:,2]<-.02)&(p[:,2]>-.05); print('背板',s.sum()); m['c'][s,:3]=np.clip(m['c'][s,:3]*np.array([1.9,1.9,1.9]),0,255)
k=K(97)      # 空镜框四角还卡着几片碎镜子，两面都有：一看就知道是面碎了的镜子
for sg,z in((-1,-.052),):      # 只留背面的：正面那几片映着湖水，看着像背板漏了四个洞
  for a,b,w,h_ in((-1,1,.30,.20),(1,1,.17,.27),(1,-1,.33,.15),(-1,-1,.15,.24)):
    c=np.array([a*.435,b*.435]); P=[c,c-[a*w,0],c-[a*w*.62,b*h_*.30],c-[a*w*.50,b*h_*.62],c-[a*w*.18,b*h_*.55],c-[0,b*h_]]; k.poly([(x,y,z) for x,y in P],(0,0,sg),MIRROR,'#dff2f7')
save('/tmp/mh.wasm',{'x':fin(k,None)}); a=rd('/tmp/mh.wasm')['x']; n=len(p); R['mhead']={q:np.concatenate([m[q],a[q]+(n if q=='i' else 0)]).astype(m[q].dtype) for q in m}; 
# 镜片背面也是镜子：两面都能照
CR=[[(-.44,.44),(.06,.44),(-.02,.20),(.05,-.04),(-.44,-.12)],[(.08,.44),(.44,.44),(.44,-.10),(.07,-.045),(.0,.20)],[(-.44,-.14),(.05,-.06),(.44,-.12),(.44,-.44),(-.44,-.44)]]
for i,P in enumerate(CR): k=K(98); P=np.array(P); c=P.mean(0); k.poly([(x,y,-.060) for x,y in c+(P-c)*.985],(0,0,-1),MIRROR,'#dff2f7'); save('/tmp/mh.wasm',{'x':k.out()}); a=rd('/tmp/mh.wasm')['x']; m=R['mgl%d'%i]; n=len(m['p']); R['mgl%d'%i]={q:np.concatenate([m[q],a[q]+(n if q=='i' else 0)]).astype(m[q].dtype) for q in m}
wr(F,R)
