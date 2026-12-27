#!/usr/bin/env python3
"""绿树和灌木的叶子格子（和 bl_sakura.py 同一套拍法）。python3 bl_leaf6.py [格子名…]  输出 $OUT/bl6/<名>.png
ls 一小枝（0.80 米，左根右梢）、lc 一团枝（1.5 米）—— 阔叶树；bb 一小把（0.30 米见方）—— 灌木"""
from bl_sakura import *
G6=dict(w=dict(L=.20,col=('#4f8f38','#b6d86e'),w=(.062,.078),curl=(.10,.40)),l=dict(L=.078,col=('#4a8c33','#a6d65c'),w=(.31,.38),curl=(.12,.42)),b=dict(L=.044,col=('#47842f','#a2d060'),w=(.33,.42),curl=(.05,.30)))
class Leaf:
  def __init__(s,k,W,seed,asp):
    s.t0=time.time(); s.s=scene(asp); s.K=G6[k]; s.W=W; s.asp=asp; s.r=np.random.default_rng(seed); s.T=M(); s.n=0; s.ph=s.r.random(3)*6.283; s.tw=mat('tw',*(('#5a4636','#7d6a4a') if k!='w' else ('#7d8f45','#9aa85a')),0.,.85,.05); lf=mat('lf',*s.K['col'],.50,.7,.11,.015); s.LF=[leafm(np.random.default_rng(i+3),[lf,s.tw],s.r.uniform(*s.K['w']),s.r.uniform(.18,.36),s.r.uniform(*s.K['curl']),.03) for i in range(7)]; s.L=s.K['L']/W
  def ok(s,p,q):
    for a in(p,q):
      if s.asp==1.:
        an=math.atan2(a[2],a[0])
        if math.hypot(a[0],a[2])>.485*(.90+.07*math.sin(2*an+s.ph[0])+.05*math.sin(3*an+s.ph[1])): return False
      elif abs(a[0])>.492 or abs(a[2])>.5*s.asp*(.84+.10*math.sin(a[0]*9+s.ph[0]+(a[2]>0)*2.)+.05*math.sin(a[0]*21+s.ph[1])): return False
    return True
  def leaf(s,p,d,k=1.):
    r=s.r; d=np.asarray(d,float); d=d/np.linalg.norm(d); l=s.L*r.uniform(.74,1.12)*k; q=p+d*l
    if not s.ok(p,q): return
    link(s.LF[int(r.integers(7))],aimx(d,np.array([0,-1.,.75])+r.normal(0,.34,3),l,p)); s.n+=1
  def along(s,Q,r0,r1,every=.60,t0=.0):
    """一根细枝两边交错着长叶子，梢上一两片"""
    r=s.r; s.T.tube(Q,np.linspace(r0,r1,len(Q))/s.W,0,5); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); st=s.L*every; x=L[-1]*t0+st*r.random(); sg=1
    while x<L[-1]:
      p=np.array([np.interp(x,L,Q[:,j]) for j in range(3)]); e=np.array([np.interp(min(x+.02,L[-1]),L,Q[:,j])-np.interp(max(x-.02,0),L,Q[:,j]) for j in range(3)]); e/=np.linalg.norm(e)+1e-9; b=np.cross(e,[0,1,0]); b/=np.linalg.norm(b)+1e-9; sg=-sg; s.leaf(p+np.array([0,r.normal(0,.012),0]),e*r.uniform(.45,.9)+b*sg*r.uniform(.6,1.05)+np.array([0,r.uniform(-.55,.30),-.12]),.80+.25*np.sin(np.pi*min(1,x/L[-1]*1.05))); x+=st*r.uniform(.75,1.25)
    e=Q[-1]-Q[-2]; [s.leaf(Q[-1],e/np.linalg.norm(e)+r.normal(0,.28,3)) for _ in range(2)]
  def done(s,name,w,h): link(s.T.mesh('tw',[s.tw]),Matrix.Identity(4)); shoot6(s.s,name,w,h); print(name,s.n,'片叶 %.0f 秒'%(time.time()-s.t0),flush=True)
def lspray(name,seed,W=.80,side=9,asp=.5):
  c=Leaf('l',W,seed,asp); r=c.r; ph=r.random()*6; f=lambda t:np.array([-.52+.90*t,.02*math.sin(t*5+ph),.028*math.sin(t*4.2+ph)*min(1,t*3)-.02*t]); main=np.array([f(t) for t in np.linspace(0,1,16)]); c.along(main,.0058 if W<1 else .010,.0020,.44,.10)
  for j in range(side):
    t=.06+.84*(j+r.uniform(.15,.85))/side; p=f(t); sg=1 if j%2 else -1; d=np.array([r.uniform(.75,1.2),r.uniform(-.40,.40),sg*r.uniform(.55,.95)]); d/=np.linalg.norm(d); L=min(.43*asp/max(abs(d[2]),.35),r.uniform(.22,.36))*(1.05-.35*t); Q=branch(p,d,L,0,r,6,.11); c.along(Q,.0034 if W<1 else .0058,.0016,.40)
    for q in range(2 if W<1 else 4):
      i=int(r.integers(1,5)); d2=(Q[i+1]-Q[i]); d2=d2/np.linalg.norm(d2)+np.array([.25,r.uniform(-.4,.4),r.choice([-1,1])*r.uniform(.5,.9)]); d2/=np.linalg.norm(d2); c.along(branch(Q[i],d2,L*r.uniform(.35,.60),0,r,4,.12),.0024,.0014,.40)
  c.done(name,1024,int(1024*asp))
def lbunch(name,seed):
  c=Leaf('b',.30,seed,1.); r=c.r; m=11; a0=r.random()*6.28; o=np.array([0,.09,-.02])
  for j in range(m):
    a=a0+j*6.283/m*1.0+r.normal(0,.22); L=r.uniform(.24,.42); p=np.array([math.cos(a)*L,r.uniform(-.10,.05),math.sin(a)*L]); Q=np.array([o+(p-o)*t+np.array([0,-.03*math.sin(t*3.1),0]) for t in np.linspace(0,1,6)]); c.along(Q,.0034,.0018,.32,.18)
  for j in range(8): p=np.array([r.normal(0,.10),-.12,r.normal(0,.09)]); c.along(np.array([o,p*.6+o*.4,p]),.003,.002,.28,.2)
  c.done(name,512,512)
def lbush(name,seed,col=None):
  """灌木用的一大把（0.52 米）：十几根小枝往外伸，长短不一，边上是一枝枝的叶子，不是一个圆球"""
  if col: G6['b']=dict(G6['b'],col=col)
  G6['b']=dict(G6['b'],L=.052); c=Leaf('b',.52,seed,1.); r=c.r; m=15; a0=r.random()*6.28; o=np.array([0,.12,-.02]); c.ok=lambda p,q:max(math.hypot(p[0],p[2]),math.hypot(q[0],q[2]))<.492
  for j in range(m):
    a=a0+j*6.283/m+r.normal(0,.16); L=r.uniform(.27,.47); p=np.array([math.cos(a)*L,r.uniform(-.06,.08),math.sin(a)*L]); b=np.array([-math.sin(a),0,math.cos(a)])*r.normal(0,.06); Q=np.array([o*(1-t)+p*t+b*math.sin(t*3.1)+np.array([0,-.05*math.sin(t*3.1),0]) for t in np.linspace(0,1,7)]); c.along(Q,.0044,.0020,.36,.25)
    if L>.36: i=int(r.integers(3,6)); d=Q[i]-Q[i-1]; d=d/np.linalg.norm(d)+np.array([-math.sin(a),0,math.cos(a)])*r.choice([-1,1])*.8; c.along(branch(Q[i],d/np.linalg.norm(d),r.uniform(.10,.16),0,r,4,.1),.003,.0016,.34)
  for j in range(13): a=r.random()*6.28; q=r.uniform(.05,.25); p=np.array([math.cos(a)*q,r.uniform(-.20,-.10),math.sin(a)*q]); c.along(np.array([o,p*.6+o*.4,p]),.003,.002,.30,.35)
  c.done(name,512,512)
def lbamboo(name,seed,W=1.25):
  """竹枝：细枝从上头往外下方垂，每个小节一把五六片细长叶子，尖朝下"""
  c=Leaf('w',W,seed,1.); r=c.r; c.ok=lambda p,q:max(abs(p[0]),abs(p[2]),abs(q[0]),abs(q[2]))<.492; tw=[]
  for j in range(12):
    a=(j+.5)/12*2-1+r.normal(0,.05); o=np.array([a*.05,r.uniform(-.02,.05),.47-.05*abs(a)]); e=np.array([a*.44+r.normal(0,.03),r.uniform(-.14,.12),.47-r.uniform(.45,.86)*(1-.30*abs(a))]); m=(o+e)/2+np.array([a*.09,0,.10]); t=np.linspace(0,1,9)[:,None]; Q=(1-t)**2*o+2*t*(1-t)*m+t*t*e; c.T.tube(Q,np.linspace(.0040,.0014,9)/W,0,5); tw.append(Q)
  for Q in tw:
    for q in np.arange(.16,1.01,.105):
      i=min(q*(len(Q)-1),len(Q)-1.001); i0=int(i); p=Q[i0]+(Q[i0+1]-Q[i0])*(i-i0); d0=Q[i0+1]-Q[i0]; d0=d0/np.linalg.norm(d0); sd=r.choice([-1,1])
      for k in range(int(r.integers(4,7))):
        an=(k-2.2)*.30+sd*.30+r.normal(0,.08); d=np.array([math.sin(an)*.9+d0[0]*.5,r.uniform(-.45,.25),-math.cos(an)*.95-.15]); c.leaf(p,d,r.uniform(.72,1.12))
  c.done(name,512,512)
JL={'wb0':lambda:lbamboo('wb0',1207),'gb0':lambda:lbush('gb0',1101,('#3f7a2c','#93c455')),'gb1':lambda:lbush('gb1',1123,('#5b8a2e','#b4d05e')),**{f'ls{i}':(lambda i=i:lspray(f'ls{i}',900+i*13)) for i in range(4)},**{f'lc{i}':(lambda i=i:lspray(f'lc{i}',960+i*13,1.5,14)) for i in range(2)},**{f'bb{i}':(lambda i=i:lbunch(f'bb{i}',990+i*13)) for i in range(4)}}
if __name__=='__main__':
  for n in(sys.argv[1:] or JL): JL[n]()
