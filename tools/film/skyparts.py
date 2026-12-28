"""树叶团（天空树、浮岛树、远处的林子共用）"""
from kit import *
def clump(seed,m,n=1100,r=8.5,L=.95):
    g=np.random.default_rng(seed); d=unit(g.normal(0,1,(n,3))); R=r*(.35+.65*g.random(n)**.4)*(1+1.3*(fbm(d[:,0]*2+seed*7,d[:,1]*2+d[:,2]*2,3)-.5)*2); P=d*R[:,None]*np.array((1,1,.55)); mb=MB(); blades(mb,P,unit(d*.6+g.normal(0,.7,(n,3))+np.array((0,0,-.2))),unit(d*.6+g.normal(0,.6,(n,3))+np.array((0,0,.8))),L*g.uniform(.7,1.3,n),L*.62,g,0); o=mb.obj('叶团',m); proto([o]); return o
