#!/usr/bin/env python3
"""大树的叶子，用 Blender 拍真的三维小枝（pip 装的 bpy 就能跑）。bl_sakura.py、bl_leaf6.py 是从第五章拷来的底子。
python3 bl_tree7.py → $OUT/bl6/{t7a,t7b,t7v}.png：t7a 朝镜头的一团；t7b 从底下中间往上伸开的一枝（树冠边上用）；t7v 垂下来的一串"""
from bl_leaf6 import *
G6['b']=dict(L=.060,col=('#3f7f35','#a4d25a'),w=(.36,.46),curl=(.06,.30))
def clump(name,seed):
  c=Leaf('b',.62,seed,1.); r=c.r; m=22; a0=r.random()*6.28; o=np.array([0,.14,0]); c.ok=lambda p,q:max(math.hypot(p[0],p[2]),math.hypot(q[0],q[2]))<.494
  for j in range(m):
    a=a0+j*6.283/m+r.normal(0,.13); L=r.uniform(.24,.42); p=np.array([math.cos(a)*L,r.uniform(-.06,.10),math.sin(a)*L]); b=np.array([-math.sin(a),0,math.cos(a)])*r.normal(0,.07); Q=np.array([o*(1-t)+p*t+b*math.sin(t*3.1)+np.array([0,-.06*math.sin(t*3.1),0]) for t in np.linspace(0,1,7)]); c.along(Q,.0050,.0022,.36,.22)
    if L>.34: i=int(r.integers(3,6)); d=Q[i]-Q[i-1]; d=d/np.linalg.norm(d)+np.array([-math.sin(a),0,math.cos(a)])*r.choice([-1,1])*.8; c.along(branch(Q[i],d/np.linalg.norm(d),r.uniform(.10,.17),0,r,4,.1),.003,.0016,.34)
  for j in range(26): a=r.random()*6.28; q=r.uniform(.04,.27); p=np.array([math.cos(a)*q,r.uniform(-.22,-.10),math.sin(a)*q]); c.along(np.array([o,p*.6+o*.4,p]),.003,.002,.30,.35)
  c.done(name,512,512)
def spray(name,seed):
  c=Leaf('b',.66,seed,1.); r=c.r; o=np.array([0,.02,-.49]); c.ok=lambda p,q:max(abs(p[0]),abs(q[0]))<.49 and max(p[2],q[2])<.49 and min(p[2],q[2])>-.495
  for j in range(9):
    a=(j-4)*.215+r.normal(0,.06); L=r.uniform(.72,.90)*(1-.10*abs(a)); e=o+np.array([math.sin(a)*L,r.uniform(-.10,.10),math.cos(a)*L]); m=o+(e-o)*.5+np.array([math.sin(a)*-.05,r.normal(0,.03),.05]); t=np.linspace(0,1,10)[:,None]; Q=(1-t)**2*o+2*t*(1-t)*m+t*t*e; c.along(Q,.0062,.0020,.34,.16)
    for k in range(3): i=int(r.integers(3,8)); d=Q[i+1]-Q[i]; d=d/np.linalg.norm(d)+np.array([r.choice([-1,1])*r.uniform(.6,1.),r.uniform(-.3,.3),.1]); c.along(branch(Q[i],d/np.linalg.norm(d),r.uniform(.12,.22),0,r,4,.1),.003,.0016,.34)
  c.done(name,512,512)
def hang(name,seed):
  G6['b']=dict(G6['b'],L=.050); c=Leaf('b',.62,seed,1.); r=c.r; c.ok=lambda p,q:max(abs(p[0]),abs(q[0]))<.49 and max(abs(p[2]),abs(q[2]))<.496
  for j in range(7):
    x=(j-3)*.128+r.normal(0,.012); L=[.62,.90,.74,.97,.80,.93,.58][j]*r.uniform(.92,1.0); y=r.uniform(-.05,.05); ph=r.random()*6; Q=np.array([[x+.016*math.sin(t*6+ph),y,.49-L*t] for t in np.linspace(0,1,14)]); c.along(Q,.0040,.0014,.30,.02)
  c.done(name,512,512)
if __name__=='__main__':
  for n in(sys.argv[1:] or ['t7a','t7b','t7v']): {'t7a':lambda:clump('t7a',711),'t7b':lambda:spray('t7b',722),'t7v':lambda:hang('t7v',733)}[n]()
