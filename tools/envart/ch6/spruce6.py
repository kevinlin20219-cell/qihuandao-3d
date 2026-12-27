"""雪松（用户 12-26 21:18：原来的太粗糙，重做）。枝条是 bough6.py 拍出来的真针叶贴图：平伸的枝、往下垂的小枝帘子、压满雪的枝；
这里负责怎么长：一轮一轮往上收，下面的枝往下沉、枝头翘起，枝上压着一团团有厚度的雪，树干有树皮、有根。
细节四级：0 走到跟前 / 1 四十米内 / 2 九十米内 / 3 更远。m.ao = 每个顶点的天光（树冠里面暗、外面亮），不用再烘。"""
from kit import *
def spruce(seed,H,lod,fat=1.,sagk=1.,LO=.09,irr=0.,tiers=11,snow=.55,top=1.):
  """用户 12-27 09:03 要求精做后的长法：每层六七枝，先平着出去再往下弯，一层盖一层，树干遮在里面；枝上有厚雪垫。
  四级细节用同一批枝条（同一个随机数），只减每枝的面数，所以走近时不会换样子、换颜色。
  fat 胖瘦，sagk 枝往下弯多少，LO 裙边离地多高，irr 歪不歪，tiers 几层，snow 多少枝有雪垫，top<1 断了尖"""
  m=Mesh(); r=np.random.default_rng(seed*7+1); up=V(0,1,0); tr=.020*H+.024; HH=H*top
  Rc=lambda t:H*fat*(.275*(1-np.clip(t,0,1))**.80+.020)
  side=lambda a:1+irr*(np.sin(a+seed)+.55*np.sin(2*a+seed*1.7))
  bark=hexc(0x7a6353)*(1+r.normal()*.05); k=(11,8,5,4)[lod]; th=np.arange(k+1)*2*np.pi/k; w=1+.06*np.sin(th*3+seed)+.04*np.sin(th*5+1); w[-1]=w[0]
  ys=np.array(((-.5,-.05,.05,.16,.40,.95*HH),(-.5,.0,.12,.40,.9*HH),(-.5,.2,.9*HH),(-.5,.9*HH))[lod]); rad=np.where(ys<.4,tr*(1+1.1*np.exp(-np.maximum(ys+.05,0)/.13)),tr*np.clip(1-ys/H,.05,1)**.85); fl=np.exp(-np.maximum(ys,0)/.22)[:,None]*.28*np.sin(th*4+seed)[None]
  P=np.stack([rad[:,None]*(w+fl)*np.sin(th),np.repeat(ys[:,None],k+1,1),rad[:,None]*(w+fl)*np.cos(th)],-1); grid(m,P,bark,WOOD,np.stack(np.broadcast_arrays(ys[:,None]/.8,th[None]/(2*np.pi)*max(1,round(tr*9))),-1).reshape(-1,2),.0,True,flip=True)
  core=[(Rc(q)*((.21-.12*q)*(1+.22*(-1)**int(q*40)) if q>.02 else .07),H*(LO+.035+(.93-LO)*q)) for q in np.linspace(0,1,(7,6,5,4)[lod])]; core=[(a,b) for a,b in core if b<HH*.95]+[(.012,HH*.955)]; lathe(m,core,hexc(0x24402f),LEAF,(10,8,6,5)[lod])      # 树心：深绿，枝缝里看进去是暗的绿，不是黑树干
  soft=lambda n,o,u:nz(n*.50+o*(.30+.45*u)+up*.40); lean=V(r.normal()*.02,0,r.normal()*.02)*H
  # 一层一层：下疏上密
  T=1-(1-np.linspace(0,1,tiers))**1.38
  for i,t in enumerate(T):
    n=7 if t<.55 else 6 if t<.85 else 5; off=i*2.39996+r.normal()*.12; ybase=H*(LO+.05+(.875-LO)*t); gap=H*(.875-LO)*max(T[min(i+1,tiers-1)]-t,t-T[max(i-1,0)])
    for j in range(n):
      q=r.random(12); z=r.normal(size=8); a=off+(j+z[0]*.10)*2*np.pi/n; L=Rc(t)*(1.03+.20*(q[0]-.5)*1.5)*side(a)*(1.10 if j%2 else .97); y0=ybase+gap*(.30*(j%2)+z[1]*.16)
      if y0>HH*.97 or (irr and q[1]<.05 and .15<t<.8): continue                     # 歪的树偶尔缺一枝
      o=V(np.sin(a),0,np.cos(a)); sd=V(np.cos(a),0,-np.sin(a)); drop=(.60-.26*t)*sagk*(1+.16*z[2]); rise=.13+.34*t; W=2*np.pi*Rc(t)/n*(1.42+.18*q[2]); W=min(max(W,L*.62),L*1.12); bend=z[3]*.09; tw=z[4]*.08
      X=lambda u,v,h=0.:V(0,y0,0)+lean*(y0/H)**2+o*(np.asarray(u)*L*(1-.10*np.asarray(u)**2))[...,None]+sd*(np.asarray(v)*W/2*(1-.12*np.asarray(u)**3)+bend*L*np.asarray(u)**2)[...,None]+up*(L*(rise*np.asarray(u)-(rise+drop)*np.asarray(u)**1.75+.07*np.asarray(u)**5)-W*.20*np.abs(v)**1.7*(.35+.65*np.asarray(u))+tw*np.asarray(v)*W/2+h)[...,None]
      nu,nv=((7,5),(4,3),(3,3),(2,3))[lod]; us=np.linspace(0,1,nu)**.92; u,v=np.meshgrid(us,np.linspace(-1,1,nv),indexing='ij'); p=X(u,v); e=1e-3; uc=np.maximum(u,.02); nn=np.cross(X(uc,v+e)-X(uc,v-e),X(uc+e,v)-X(uc-e,v)); nn=nz(nn); nn=np.where(nn[...,1:2]<0,-nn,nn); N=np.stack([soft(a_,o,b_) for a_,b_ in zip(nn.reshape(-1,3),u.ravel())]); tint=np.array([.94+.05*z[5],.97,1.0])*(1+z[6]*.07)*(1. if lod<2 else .96)
      sn_=q[3]<snow; grid(m,p,tint,15 if (sn_ or q[4]<.55) else 13,np.stack([.02+u*.97,.5+v*.47],-1).reshape(-1,2),0,N=N,flip=True)
      if lod==0 and t<.86:                                                      # 主枝两边各岔一枝，高低错开，枝头碎一点
        for s_ in(-1,1):
          uu=.30+.14*q[5]; b=a+s_*(.50+.16*q[6]); d=V(np.sin(b),0,np.cos(b)); s2=V(np.cos(b),0,-np.sin(b)); l=L*(.60+.12*q[7]); c0=X(np.array(uu),np.array(s_*.12))-up*.03*L; g_u,g_v=np.meshgrid(np.linspace(0,1,4),np.linspace(-1,1,3),indexing='ij'); pp=c0+d*(g_u*l)[...,None]+s2*(g_v*l*.40)[...,None]+up*(l*(.04*g_u-(.30+drop*.55)*g_u**1.6)-l*.10*np.abs(g_v))[...,None]; grid(m,pp,tint*.93,13,np.stack([.02+g_u*.97,.5+g_v*.47],-1).reshape(-1,2),0,N=np.stack([soft(up,d,x) for x in g_u.ravel()]),flip=True)
      if t<.97 and lod<3 and (lod<2 or j%2==0):                                 # 枝下垂着的小枝：短短一圈，把上下两层接起来
        hC=min(max(gap*1.10,L*.20),L*.42)*(.85+.3*q[8]); uu=np.linspace(-.80,.80,(5,3,2)[lod]); at=X(np.full(len(uu),.74),uu); g=np.stack([at+up*.012*L,at-up*hC*(1-.35*np.abs(uu))[:,None]+o*.05*L]); u0=q[9]; wU=W*.8/hC*.9; UU=np.stack([np.stack([u0+(uu+1)*.5*wU,np.full(len(uu),vy)],-1) for vy in(.045,.985)]).reshape(-1,2); grid(m,g,tint*.80,14,UU,0,N=np.broadcast_to(nz(o*.8+up*.25),(len(uu)*2,3)),flip=True)
      if sn_ and lod<2 and t<.97:                                               # 厚雪垫：顺着枝，枝根宽、枝头窄，边上鼓一鼓缩一缩
        ns,nc=((9,7),(4,4))[lod]; a0,a1=.10+.10*q[10],.66+.22*q[11]; ph=q[:4]*6.28; Tk=(.085*L+.030)*(.8+.5*q[7]); G=[]
        for z_ in np.linspace(0,1,ns):
          uq=a0+(a1-a0)*z_; en=max(0,np.sin(np.pi*np.clip(z_*.90+.07,0,1)))**.5; hw=.52*(1-.45*z_)*en; vv=np.linspace(-1,1,nc); vv=np.sign(vv)*np.abs(vv)**.85; lb=1+.22*np.sin(z_*9+ph[0]); rb=1+.22*np.sin(z_*8+ph[1]); lat=np.where(vv<0,vv*hw*lb,vv*hw*rb); hh=Tk*en*(1-np.abs(vv)**2.4)**.6*(1+.28*np.sin(z_*8+ph[2]+vv*1.6)); hh=np.where(np.abs(vv)>.999,-.020*L-.006,hh+.004); G.append(X(np.full(nc,uq),lat,hh))
        G=np.array(G); G[0]=G[0]*.35+G[0].mean(0)*.65-up*.01; G[-1]=G[-1]*.35+G[-1].mean(0)*.65-up*.012; grid(m,G,(1,1,1),SNOW,None,0,flip=True)
  # 树尖：四片窄枝合成一支笔尖，下面接着树心；断尖的树顶上是一坨雪
  if top>.99:
    for q in range((4,4,3,2)[lod]):
      a=q*np.pi*2/4+seed; d=V(np.sin(a),0,np.cos(a)); s_=V(np.cos(a),0,-np.sin(a)); l=.15*H; g=np.array([[V(0,H*.845,0)+lean+d*(.030*(1-z_)**.7)*H+up*l*z_+s_*l*x*w_ for x in(-1,1)] for z_,w_ in((0,.24),(.45,.15),(1,.02))]); grid(m,g,np.ones(3)*.95,13,np.array([[z_,.5+x*.44] for z_ in(0.02,.5,.98) for x in(-1,1)]),0,N=np.broadcast_to(nz(d*.7+up*.5),(6,3)),flip=True)
    lathe(m,[(.004*H,-.030*H),(.016*H,-.006*H),(.015*H,.008*H),(.007*H,.020*H),(.001,.026*H)],(1,1,1),SNOW,(8,6,5,4)[lod],V(0,H*.955,0)+lean,wob=.12,rng=np.random.default_rng(seed))
  else: lathe(m,[(.050*H,-.03*H),(.062*H,-.008*H),(.050*H,.016*H),(.022*H,.032*H),(.001,.038*H)],(1,1,1),SNOW,(9,7,6,4)[lod],V(0,HH*.95,0)+lean*top**2,wob=.18,rng=np.random.default_rng(seed))
  return ao(m,H,Rc,LO)
def ao(m,H,Rc,LO):
  P,N,U,C,L,S,F=m.arrays(); rho=np.hypot(P[:,0],P[:,2])/np.maximum(Rc((P[:,1]/H-LO)/.805),.02); a=.34+.66*ss(.15,.95,rho); a=np.where(L==SNOW,.62+.38*ss(.05,.7,rho),a); a=np.where(L==14,a*(.80+.20*ss(.05,.9,U[:,1]%1.0001)),a); a=np.where((L==WOOD),.60+.32*ss(.5,.0,P[:,1]),a); a=np.where(L==LEAF,.66,a); m.ao=np.clip(a,0,1).astype(np.float32); return m
def wood(seed=5):
  """山脚远林用的小树：三层带尖角的塔，24 个面。上面挂雪，下面深绿"""
  m=Mesh(); r=np.random.default_rng(seed); g=hexc(0x24453c); w=V(.80,.86,.94); k=8; th=np.arange(k)*2*np.pi/k
  for j,(y0,y1,q) in enumerate(((.6,4.2,1.75),(2.8,6.0,1.32),(4.8,7.8,.86))):
    a=th+j*.5; e=np.where(np.arange(k)%2,.72,1.12)*q*r.uniform(.9,1.1,k); lo=np.stack([np.sin(a)*e,y0-.35*(np.arange(k)%2==0)+r.uniform(-.15,.15,k),np.cos(a)*e],-1)
    for i in range(k): b=(i+1)%k; P=np.array([lo[i],lo[b],[0,y1,0]]); d=np.array([P[0]*V(1,0,1),P[1]*V(1,0,1),P[0]*.5+P[1]*.5]); d[:,1]=.55; s_=r.uniform(.15,.75); m.add(P,nz(d),np.zeros((3,2)),[[0,1,2]],np.array([g*.8,g*.8,g*(1-s_)*1.25+w*s_]),0)
  m.ao=np.tile(V(.72,.72,1.),k*3); return m
