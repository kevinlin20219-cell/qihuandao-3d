"""雪松（用户 12-26 21:18：原来的太粗糙，重做）。枝条是 bough6.py 拍出来的真针叶贴图：平伸的枝、往下垂的小枝帘子、压满雪的枝；
这里负责怎么长：一轮一轮往上收，下面的枝往下沉、枝头翘起，枝上压着一团团有厚度的雪，树干有树皮、有根。
细节四级：0 走到跟前 / 1 四十米内 / 2 九十米内 / 3 更远。m.ao = 每个顶点的天光（树冠里面暗、外面亮），不用再烘。"""
from kit import *
def spruce(seed,H,lod,fat=1.,sagk=1.,LO=.115,irr=0.):
  """fat 胖瘦，sagk 枝往下垂多少，LO 最低的枝离地多高，irr 歪不歪（一边长一边短）"""
  m=Mesh(); r=np.random.default_rng(seed*7+1); up=V(0,1,0); tr=.021*H+.022
  Rc=lambda t:H*fat*(.285*(1-np.clip(t,0,1))**.82+.018)                     # 树冠有多宽
  side=lambda a:1+irr*(np.sin(a+seed)+.55*np.sin(2*a+seed*1.7))
  bark=hexc(0x7a6353)*(1+r.normal()*.05); k=(11,8,5,4)[lod]; th=np.arange(k+1)*2*np.pi/k; w=1+.06*np.sin(th*3+seed)+.04*np.sin(th*5+1); w[-1]=w[0]
  ys=np.array(((-.5,-.05,.05,.16,.40,1.2,.55*H,.95*H),(-.5,.0,.12,.40,.5*H,.95*H),(-.5,.2,.95*H),(-.5,.95*H))[lod]); rad=np.where(ys<.4,tr*(1+1.1*np.exp(-np.maximum(ys+.05,0)/.13)),tr*np.clip(1-ys/H,.05,1)**.85); fl=np.exp(-np.maximum(ys,0)/.22)[:,None]*.28*np.sin(th*4+seed)[None]
  P=np.stack([rad[:,None]*(w+fl)*np.sin(th),np.repeat(ys[:,None],k+1,1),rad[:,None]*(w+fl)*np.cos(th)],-1); grid(m,P,bark,WOOD,np.stack(np.broadcast_arrays(ys[:,None]/.8,th[None]/(2*np.pi)*max(1,round(tr*9))),-1).reshape(-1,2),.0,True,flip=True)
  dark=hexc(0x5b5444); core=np.array([[.07,LO],[.15,LO+.07],[.13,.50],[.06,.80],[.01,.93]]); lathe(m,[(Rc((y-LO)/.85)*q*(.8,.95,1.25,1.6)[lod],y*H) for q,y in core],dark,LEAF,(9,8,6,5)[lod])      # 树心：暗绿，挡住对面透过来的光
  # ---- 远处：一圈圈的枝，每一瓣是一整枝 ----
  if lod>=2:
    nt,ns=((11,8),(7,6))[lod-2]
    for i in range(nt):
      t=(i/(nt-1))**.93; y=H*(LO+.80*t)+r.normal()*.006*H; R_=Rc(t)*(1.12 if lod==2 else 1.2); off=i*2.4; rows=np.array(((.02,.16),(.55,.10),(1.,-.30))) if lod==2 else np.array(((.02,.18),(1.,-.26)))
      for j in range(ns if t<.93 else 4):
        n_=ns if t<.93 else 4; a=off+(j+r.normal()*.13)*2*np.pi/n_; jj=r.uniform(.68,1.24)*side(a); yj=r.normal()*.021*H; hw=np.pi/n_*1.38; g=[]; U=[]
        for q,h in rows: wd=max(q,.10)*R_*jj*hw; dv=V(np.sin(a),0,np.cos(a)); sd=V(np.cos(a),0,-np.sin(a)); g.append([dv*q*R_*jj+sd*s_*wd+up*(y+yj+(h-(.05*q if s_ else 0))*R_*jj) for s_ in(-1,1)]); U.append([(q*.98+.01,v) for v in(.06,.94)])
        g=np.array(g); n=nz(V(np.sin(a),0,np.cos(a))*.62+up*.75); grid(m,g,np.array([.74,.82,.90])*r.uniform(.90,1.12),15,np.array(U).reshape(-1,2),0,N=np.broadcast_to(n,(g.shape[0]*2,3)),flip=True)
        if lod==2 and t<.8 and j%2==0:
          e=g[-1]; hC=R_*.34; q0=(g[-2]+e)/2; c=np.array([q0+up*.02*R_,q0-up*hC]); u0=r.random(); grid(m,c,np.ones(3)*.8,14,np.array([[u0,.05],[u0+1.6,.05],[u0,1.],[u0+1.6,1.]]),0,N=np.broadcast_to(nz(V(np.sin(a),.25,np.cos(a))),(4,3)),flip=True)
    lathe(m,[(.020*H,0),(.012*H,.03*H),(.002,.06*H)],(1,1,1),SNOW,5,(0,H*.945,0)); return ao(m,H,Rc,LO)
  # ---- 近处：一根枝一根枝长 ----
  nw=(20,14)[lod]; n0=0
  for i in range(nw):
    t=(i/(nw-1))**.92*1.05; nb=5 if t<.80 else 4; off=i*2.39996*.8+r.normal()*.2
    for j in range(nb):
      n0+=1; a=off+(j+r.normal()*.10)*2*np.pi/nb; tt=np.clip(t+r.normal()*.032,0,1.05); y0=H*(LO+(.92-LO)*tt)+r.normal()*.022*H; L=(Rc(tt)+.012*H*(tt>.9))*r.uniform(.70,1.24)*side(a)*(1.04 if lod else 1); dv=V(np.sin(a),0,np.cos(a)); sd=V(np.cos(a),0,-np.sin(a)); e0=-.02+.62*tt**1.3+r.normal()*.05; sag=(.52*max(0,1-tt)**.8+.10)*r.uniform(.8,1.2)*sagk; tip=.17*(1-.5*tt); bend=r.normal()*.10; W=L*r.uniform(.86,1.0)*(1.12 if lod else 1); tw=r.normal()*.10
      X=lambda u,v,h=0.:V(0,y0,0)+dv*(np.asarray(u)*L)[...,None]+sd*(np.asarray(v)*W/2+bend*L*np.asarray(u)**2)[...,None]+up*(L*(e0*np.asarray(u)-sag*np.asarray(u)**1.7+tip*np.asarray(u)**4)-W*.17*np.abs(v)**1.6*(.4+.6*np.asarray(u))+tw*np.asarray(v)*W/2+h)[...,None]
      soft=lambda n,q,s_:nz(n*.45+(dv*q+sd*s_*.45)*.55+up*.42); c0=np.array([1.10,1.07,1.02])*(1+r.normal()*.09)*np.array([1+r.normal()*.05,1,1+r.normal()*.04])
      def card(o,d,s_,l,wd,nu,nv,lay,tint,lift=0.,droop=.12,roof=.16):
        """一整枝：从 o 出发朝 d，长 l、宽 wd"""
        u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(-1,1,nv),indexing='ij'); p=o+d*(u*l)[...,None]+s_*(v*wd/2)[...,None]+up*(lift-droop*l*u**1.8-roof*wd*np.abs(v)**1.6)[...,None]; n=nz(np.cross(s_,d)); n=n if n[1]>0 else -n; N=np.stack([soft(n,.4+.6*uu,vv*.8) for uu,vv in zip(u.ravel(),v.ravel())]); grid(m,p,tint,lay,np.stack([.01+u*.98,.5+v*.47],-1).reshape(-1,2),0,N=N,flip=True)
      nu,nv=((6,5),(4,3))[lod]; u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(-1,1,nv),indexing='ij'); p=X(u,v); N=np.stack([soft(up,.35+.65*uu,vv) for uu,vv in zip(u.ravel(),v.ravel())]); grid(m,p,c0,13 if lod==0 and r.random()<.28 else 15,np.stack([.01+u*.98,.5+v*.47],-1).reshape(-1,2),0,N=N,flip=True)
      if lod==0 and tt<.90:                       # 两边再岔出两枝，一高一低，枝头就不是一个平面
        for s_ in(-1,1):
          uu=r.uniform(.22,.42); q=X(np.array(uu),np.array(s_*.10)); an=r.uniform(.55,.85)*s_; d=nz(dv*np.cos(an)+sd*np.sin(an)+up*(e0-sag*1.2*uu+r.uniform(-.10,.06))); card(q,d,nz(np.cross(up,d)),L*r.uniform(.52,.68),L*r.uniform(.46,.58),4,3,13,c0*r.uniform(.86,1.08),r.uniform(-.05,.03)*L)
      # 垂下来的小枝
      hs=[(0.,1.)]+([(-.5,.82),(.5,.82)] if lod==0 and tt<.72 else [])
      for vv,kk in hs:
        if tt>.66 or (lod and tt>.45 and j%2): continue
        hC=L*(.40-.16*tt)*kk*r.uniform(.8,1.2); uu=np.linspace(.10,.93 if not vv else .74,(5,3)[lod]); sway=r.normal(size=len(uu))*.03*L; q=X(uu,np.full(len(uu),vv)); g=np.stack([q+up*.015*L,q-up*hC*(.55+.45*np.sin(np.pi*np.clip(uu*.9+.12,0,1)))[:,None]+(dv*.10+sd*(vv*.25))*hC+sd*sway[:,None]]); u0=r.random(); UU=np.stack([np.stack([u0+uu*L*.83/hC,np.full(len(uu),vy)],-1) for vy in(.045,.985)]).reshape(-1,2); nn=nz(sd*(np.sign(vv) if vv else (1 if j%2 else -1))*.5+dv*.55+up*.25); grid(m,g,c0*.92,14,UU,0,N=np.broadcast_to(nn,(len(uu)*2,3)),flip=True)
      # 雪：一团团压在枝上，边上一瓣一瓣的，枝头露出来
      if lod==0 and r.random()<(.20 if tt<.9 else .3):
        a0,a1=((r.uniform(.02,.22),r.uniform(.55,.88)),(r.uniform(.08,.30),r.uniform(.52,.74)))[lod]; ns,nc=((11,8),(6,5))[lod]; uu=a0+(a1-a0)*np.linspace(0,1,ns); ph=r.uniform(0,6.28,4); T=(.105*L+.036)*r.uniform(.7,1.35); G=[]
        for z_,uq in enumerate(uu):
          s=z_/(ns-1); en=np.sin(np.pi*np.clip(s*.93+.05,0,1))**.45; hw=(.21,.44)[lod]*np.sin(np.pi*(uq*.80+.16))**.8*en; lb=1+.30*np.sin(uq*21+ph[0])+.16*np.sin(uq*43+ph[1]); rb=1+.30*np.sin(uq*19+ph[2])+.16*np.sin(uq*39+ph[3]); vv=np.linspace(-1,1,nc); vv=np.sign(vv)*np.abs(vv)**.8; lat=np.where(vv<0,vv*hw*lb,vv*hw*rb); hh=T*en*(1-np.abs(vv)**2.2)**.7*(1+.42*np.sin(uq*15+ph[1]+vv*2.4)+.18*np.sin(uq*31+ph[3]-vv*3)); hh=np.where(np.abs(vv)>.999,-.022*L-.006,hh+.004); G.append(X(np.full(nc,uq),lat,hh))
        G=np.array(G); G[0]=G[0]*.3+G[0].mean(0)*.7-up*.01; G[-1]=G[-1]*.35+G[-1].mean(0)*.65-up*.012; grid(m,G,(1,1,1),SNOW,None,0,flip=True)
  # 树尖：一根嫩枝立着，三片小枝围着，顶一小团雪
  lean=V(r.normal()*.02,0,r.normal()*.02)*H
  for q in range(4):
    a=q*np.pi*2/4+seed; d=V(np.sin(a),0,np.cos(a)); s_=V(np.cos(a),0,-np.sin(a)); l=.12*H; g=np.array([[V(0,H*.875,0)+d*(.016-.010*z_)*H+lean*z_+up*l*1.18*z_+s_*l*x*w_ for x in(-1,1)] for z_,w_ in((0,.21),(.5,.12),(1,.018))]); grid(m,g,np.ones(3)*1.05,13,np.array([[z_,.5+x*.44] for z_ in(0.01,.5,.99) for x in(-1,1)]),0,N=np.broadcast_to(nz(d*.7+up*.5),(6,3)),flip=True)
  if seed%3!=1: lathe(m,[(.006*H,-.012*H),(.017*H,-.002*H),(.016*H,.012*H),(.008*H,.024*H),(.001,.028*H)],(1,1,1),SNOW,(8,6)[lod],V(0,H*.955,0)+lean*.6,wob=.12,rng=r)
  return ao(m,H,Rc,LO)
def ao(m,H,Rc,LO):
  P,N,U,C,L,S,F=m.arrays(); rho=np.hypot(P[:,0],P[:,2])/np.maximum(Rc((P[:,1]/H-LO)/.805),.02); a=.26+.74*ss(.12,.98,rho); a=np.where(L==SNOW,.62+.38*ss(.05,.7,rho),a); a=np.where(L==14,a*(.80+.20*ss(.05,.9,U[:,1]%1.0001)),a); a=np.where((L==WOOD),.60+.32*ss(.5,.0,P[:,1]),a); a=np.where(L==LEAF,.56,a); m.ao=np.clip(a,0,1).astype(np.float32); return m
def wood(seed=5):
  """山脚远林用的小树：三层带尖角的塔，24 个面。上面挂雪，下面深绿"""
  m=Mesh(); r=np.random.default_rng(seed); g=hexc(0x24453c); w=V(.80,.86,.94); k=8; th=np.arange(k)*2*np.pi/k
  for j,(y0,y1,q) in enumerate(((.6,4.2,1.75),(2.8,6.0,1.32),(4.8,7.8,.86))):
    a=th+j*.5; e=np.where(np.arange(k)%2,.72,1.12)*q*r.uniform(.9,1.1,k); lo=np.stack([np.sin(a)*e,y0-.35*(np.arange(k)%2==0)+r.uniform(-.15,.15,k),np.cos(a)*e],-1)
    for i in range(k): b=(i+1)%k; P=np.array([lo[i],lo[b],[0,y1,0]]); d=np.array([P[0]*V(1,0,1),P[1]*V(1,0,1),P[0]*.5+P[1]*.5]); d[:,1]=.55; s_=r.uniform(.15,.75); m.add(P,nz(d),np.zeros((3,2)),[[0,1,2]],np.array([g*.8,g*.8,g*(1-s_)*1.25+w*s_]),0)
  m.ao=np.tile(V(.72,.72,1.),k*3); return m
