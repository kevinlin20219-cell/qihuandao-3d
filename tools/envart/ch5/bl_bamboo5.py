#!/usr/bin/env python3
"""竹枝的两格（12-28 重画：原来那格画的就是一把往下垂的伞）。python3 bl_bamboo5.py → $OUT/bl6/wh0.png 横着平展的侧枝（左根右梢）、wt0.png 往上长的竹梢"""
from bl_leaf6 import *
def fan(c,p,d,n,sp,g,k=1.22):
  """一小节上散开的一把叶子：中间长、两边短，尖稍稍往下坠"""
  r=c.r; d=np.asarray(d,float); d/=np.linalg.norm(d); a0=math.atan2(d[2],d[0])
  for i in range(n):
    u=(i-(n-1)/2)/max(1,(n-1)/2); an=a0+u*sp+r.normal(0,.09); c.leaf(p,np.array([math.cos(an),r.uniform(-.35,.35),math.sin(an)-g]),k*(1.08-.26*abs(u))*r.uniform(.86,1.08))
def bez(o,m,e,n=9): t=np.linspace(0,1,n)[:,None]; return (1-t)**2*np.array(o,float)+2*t*(1-t)*np.array(m,float)+t*t*np.array(e,float)
def side(name,seed,W=1.05):
  c=Leaf('w',W,seed,1.); r=c.r; c.ok=lambda p,q:max(abs(p[0]),abs(p[2]),abs(q[0]),abs(q[2]))<.490
  M_=bez((-.485,0,-.10),(-.05,0,.10),(.36,0,.04),14); c.T.tube(M_,np.linspace(.0062,.0022,14)/W,0,5)
  for j,t in enumerate(np.linspace(.16,.95,13)):
    i=t*13; i0=int(min(i,12)); p=M_[i0]+(M_[i0+1]-M_[i0])*(i-i0); s=1 if j%2 else -1; L=r.uniform(.16,.27)*(1.12-.45*t); e=p+np.array([L*r.uniform(.75,1.05),r.uniform(-.12,.12),s*L*r.uniform(.70,1.0)-.03]); Q=bez(p,(p+e)/2+np.array([.0,0,s*.035]),e,7); c.T.tube(Q,np.linspace(.0032,.0014,7)/W,0,4)
    for q in(.34,.67,1.0): k=int(q*6); d=Q[k]-Q[k-1]; fan(c,Q[k],d,int(r.integers(3,5)) if q<1 else int(r.integers(4,6)),.62,.10+.10*(s<0))
  fan(c,M_[-1],M_[-1]-M_[-2],5,.70,.12); c.done(name,512,512)
def top(name,seed,W=1.15):
  c=Leaf('w',W,seed,1.); r=c.r; c.ok=lambda p,q:max(abs(p[0]),abs(p[2]),abs(q[0]),abs(q[2]))<.490
  M_=bez((-.06,0,-.485),(-.04,0,.05),(.12,0,.34),14); c.T.tube(M_,np.linspace(.0085,.0020,14)/W,0,5)
  for j,t in enumerate(np.linspace(.12,.96,17)):
    i=t*13; i0=int(min(i,12)); p=M_[i0]+(M_[i0+1]-M_[i0])*(i-i0); s=1 if j%2 else -1; L=r.uniform(.20,.34)*(1.15-.70*t); e=p+np.array([s*L*r.uniform(.8,1.05),r.uniform(-.14,.14),L*r.uniform(.30,.75)]); Q=bez(p,(p+e)/2+np.array([0,0,.05]),e,7); c.T.tube(Q,np.linspace(.0034,.0014,7)/W,0,4)
    for q in(.34,.67,1.0): k=int(q*6); d=Q[k]-Q[k-1]; fan(c,Q[k],d,int(r.integers(3,5)),.66,.26)
  fan(c,M_[-1],M_[-1]-M_[-2],5,.60,.05); c.done(name,512,512)
if __name__=='__main__': side('wh0',1301); top('wt0',1317)
