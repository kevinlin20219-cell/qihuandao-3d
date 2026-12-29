"""竹丛五种 + 远处两种（12-28 重做：原来只有两种，叶子像往下垂的伞）。hero5.py 会调。叶子两格是 bl_bamboo5.py 拍的 wh0、wt0，贴在 leaf5.webp 空出来的 (2,0)、(3,0) 两格。"""
import numpy as np, os, cv2
exec(open(os.path.dirname(os.path.abspath(__file__))+'/../veg.py').read().split("RS=[(1,")[0])
SI,TP=CELL(2,0),CELL(3,0)
def bamboo(seed,n,H,R=.62,lean=(.2,1.2),way=None,low=.36,rad=1.,nb=12,sz=1.18,far=False):
  """n 根竿，H 高，R 丛半径，lean 弯多少，way 都往哪边弯（None = 往外），low 从多高开始有枝，nb 每根几节枝，sz 枝叶多大"""
  r=np.random.default_rng(seed); b=B(); cen=np.array([0,H*.55,0]); nr=lambda Q:nz((Q-cen)*[1,.40,1]+[0,1.0,0])
  for k in range(n):
    a=k*2.4+r.random(); q=R*(.25+.95*np.sqrt(k/n)); o=np.array([np.cos(a)*q,-.25,np.sin(a)*q]); h=H*r.uniform(.70,1.06); aw=a if way is None else way+r.normal(0,.35); d=np.array([np.cos(aw),0,np.sin(aw)]); L=r.uniform(*lean); m=4 if far else 8; t=np.linspace(0,1,m); P=o+np.stack([d[0]*L*t**2.6,h*t-.20*L*t**3,d[2]*L*t**2.6],1); rd=np.linspace(.060,.011,m)*r.uniform(.62,1.16)*rad; g=sw(24+int(r.integers(3))); at=lambda t_:(lambda i:P[min(int(i),m-2)]+(P[min(int(i),m-2)+1]-P[min(int(i),m-2)])*(i-min(int(i),m-2)))(t_*(m-1))
    tube(b,P,rd,4 if far else 6,(*g,*g),ao=np.linspace(.78,1.,m),wind=.55*t**2)
    if not far:      # 竹节：圈上发白、圈下一道暗影
      yk=r.uniform(.25,.55); gn=sw(26)
      while yk<h*.60: i=yk/h; p=at(i); ax=nz(at(min(1,i+.03))-p); rr=np.interp(i,t,rd); w5=.55*i**2; tube(b,np.array([p-ax*.050,p-ax*.010,p+ax*.022]),[rr*1.03,rr*1.17,rr*1.02],5,(*gn,*gn),ao=[.44,.62,.80],wind=[w5]*3); yk+=r.uniform(.54,.74)*(.85+.5*i)
    a0=r.random()*6.283; N=4 if far else nb
    for j in range(N):
      t_=low+(.97-low)*(j+.5*r.random())/N; p=at(t_)
      for s2 in range(1 if far or (j%3==2) else 2):
        a2=a0+j*2.2+s2*np.pi+r.normal(0,.30); s=(1.9 if far else sz)*r.uniform(.80,1.18)*(1.10-.42*(t_-low)/(1-low)); out=nz(np.array([np.cos(a2),r.uniform(-.02,.34)-.10*(1-t_),np.sin(a2)])); sd=nz(np.cross(out,[0,1,0])); ro=r.normal(0,.62); up=nz(np.cross(sd,out)); v=up*np.cos(ro)+sd*np.sin(ro); fl=r.random()<.5; ao=float(np.clip(.30+.70*((t_-low)/(1-low))**.8,.26,1)); rn=r.random(); X=np.array([0,.5,1.]); u0,v0,u1,v1=SI; Q=[];U=[]
        for y,vv in((-1,v1),(1,v0)):
          for x in X: Q.append(p+out*s*x-np.array([0,1,0])*s*.20*x*x+v*s*.5*y+v*s*.10*(-1 if fl else 1)*0); U.append((u0+(u1-u0)*x,(v0+v1)-vv if fl else vv))
        Q=np.array(Q)+v*s*(.10 if not fl else -.10); b.add(Q,nr(Q),U,[[ao*(.86 if x==0 else 1),.25+.45*t_+.25*x,rn,1] for _ in(0,1) for x in X],[[0,1,4],[0,4,3],[1,2,5],[1,5,4]])
    p=P[-1]; ax=nz(P[-1]-P[-2]+[0,.10*h/m,0]); s=(1.7 if far else 1.35*sz)*r.uniform(.85,1.1); rn=r.random()      # 竿梢：两片交叉的竹梢，接着竿往上长
    for w in range(1 if far else 2): sd=nz(np.cross(ax,[np.cos(a0+w*1.57),.05,np.sin(a0+w*1.57)])); u0,v0,u1,v1=TP; O=p-ax*s*.42; Q=np.array([O-sd*s*.44,O+sd*s*.56,O+sd*s*.56+ax*s,O-sd*s*.44+ax*s]); b.add(Q,nr(Q),[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],[1,.85,rn,1],[[0,1,2],[0,2,3]])
  return b.out()
def build():
  G=dict(bam0=bamboo(3,7,8.2,.60,(.15,.9),low=.46,rad=1.45,nb=9),bam1=bamboo(11,6,7.4,.50,(1.2,2.3),way=.6,low=.50,rad=1.45,nb=9),bam2=bamboo(23,4,9.0,1.05,(.10,.7),low=.55,rad=1.7,nb=9,sz=1.25),bam3=bamboo(31,9,5.2,.66,(.3,1.1),low=.34,rad=1.0,nb=7,sz=.95),bam4=bamboo(47,5,6.6,.85,(1.0,1.9),low=.46,rad=1.4,nb=9),bamF0=bamboo(5,6,7.8,.8,(.3,1.4),low=.40,rad=1.7,far=True),bamF1=bamboo(9,5,6.4,1.0,(.6,1.8),low=.36,rad=1.7,far=True)); R={}
  for k,m in G.items(): R[k]=dict(p=m['p'].astype('<f4'),n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1'),u=np.clip(np.round(m['u']*65535),0,65535).astype('<u2'),c=np.clip(np.round(m['c']*255),0,255).astype('u1'),i=m['i'].astype('<u2'))
  return R
def paste(im,D):
  """把两格竹枝贴进图集（im = BGRA 的 2048 图）。透明的地方也填上叶子的绿，缩小以后边上不发白"""
  for n,(x,y) in(('wh0',(2,0)),('wt0',(3,0))):
    q=cv2.resize(cv2.imread(f'{D}/{n}.png',-1),(512,512),interpolation=cv2.INTER_AREA); a=q[...,3:]/255.; g=(q[...,:3]*a).sum((0,1))/a.sum(); bl=cv2.GaussianBlur(q[...,:3]*a,(0,0),6)/np.maximum(cv2.GaussianBlur(np.repeat(a,3,2),(0,0),6),1e-3); w=np.clip(a*3,0,1); c=q[...,:3]*w+np.where(bl.sum(2,keepdims=True)>30,bl,g)*(1-w); im[y*512:y*512+512,x*512:x*512+512]=np.dstack([c,q[...,3]]).clip(0,255).astype(np.uint8)
  return im
