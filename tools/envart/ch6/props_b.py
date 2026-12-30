"""第六章建模（二）：风口广场、三座塔、水槽、云桥、大石门、石巨人、驯鹿、雪橇、水池、路边的东西。"""
from props_a import *
import os
_T=np.load(os.path.join(os.environ.get('OUT','/home/claude/w6'),'terrain.npz')); _H,_X0,_Z0,_ST=_T['H'],float(_T['X0']),float(_T['Z0']),float(_T['ST'])
def gy(x,z):
  """地面有多高（雕过的雪地）"""
  i,j=(x-_X0)/_ST,(z-_Z0)/_ST; a,b=_H.shape; j0=int(np.clip(j,0,a-2)); i0=int(np.clip(i,0,b-2)); u,v=np.clip(i-i0,0,1),np.clip(j-j0,0,1); return float(_H[j0,i0]*(1-u)*(1-v)+_H[j0,i0+1]*u*(1-v)+_H[j0+1,i0]*(1-u)*v+_H[j0+1,i0+1]*u*v)
WALL_L=3.
GOLD,BLUE,STN=0xd9a441,0x3f6f9c,0x8b97a1
# ---------- 风口广场 ----------
def icebrick(m,a,b,y,h,d,r,snow=True):
  """冰砖矮墙：从 a 到 b"""
  a,b=V(a[0],y,a[1]),V(b[0],y,b[1]); L=np.linalg.norm(b-a); R=frame(np.cross(nz(b-a),V(0,1,0))); mid=(a+b)/2; rows=2
  for j in range(rows):
    n=max(1,round(L/.62)); o=.5*(j%2)
    for i in range(n+(j%2)):
      x0=max(-L/2,-L/2+(i-o)*L/n); x1=min(L/2,-L/2+(i-o+1)*L/n)
      if x1-x0<.08: continue
      c=hexc([0xa9d6ee,0x9accea,0xbfe2f3][r.integers(3)])*(.92+.14*r.random()); box(m,mid+R@V((x0+x1)/2,h*(j+.5)/rows,r.normal()*.01),(x1-x0-.02,h/rows-.018,d*(1-.06*j)),c,ICE,R,bev=.05,jit=.008,rng=r,snow=.25)
  snow and pillow(m,L-.05,d*.92,.15,R,mid+V(0,h-.01,0),seed=int(abs(mid[0]*3+mid[2])),nu=max(8,int(L/.2)),nv=6,lip=.035,droop=.05)
def post_stone(m,p,h,r,col=STN,lamp=True,w=.52):
  x,y,z=p; n=max(2,round(h/.42))
  for i in range(n): box(m,(x,y+h*(i+.5)/n,z),(w*(1-.05*i),h/n-.012,w*(1-.05*i)),hexc(col)*(1+r.normal()*.07),STONE,rotm(0,r.normal()*.05,0),bev=.05,jit=.01,rng=r,snow=.3)
  box(m,(x,y+h+.05,z),(w+.12,.13,w+.12),hexc(col)*1.08,STONE,bev=.04,snow=.6); 
  if lamp: lantern(m,(x,y+h+.11,z),k=1.35)
  else: pillow(m,w+.10,w+.10,.17,c=(x,y+h+.10,z),seed=int(abs(x+z)),nu=8,nv=8,lip=.02)
def runes(m,c,R,w,h,seed,col=0x5f6b75):
  """石头上刻的雪花、折线（浅浮雕）"""
  c=V(*c); r=rg(seed); 
  for i in range(3): a=i*np.pi/3; box(m,c+R@V(0,0,.0),(w*.8,.045,.03),hexc(col),STONE,R@rotm(0,0,a),bev=.01)
  for i in range(6): a=i*np.pi/3; [box(m,c+R@V(np.cos(a)*w*.27+0,np.sin(a)*w*.27,.0),(w*.20,.035,.028),hexc(col),STONE,R@rotm(0,0,a+s*.9),bev=.008) for s in(-1,1)]
def court(m):
  r=rg(21); y=Y1; h=.52
  box(m,(0,y-.055,5.5),(11.0,.10,11.0),hexc(0x6f9dbd),ICE,bev=.02)
  for a,b in(((-5.62,11.05),(-5.62,-.05)),((5.62,-.05),(5.62,11.05)),((-5.5,11.12),(-2.62,11.12)),((2.62,11.12),(5.5,11.12)),((-5.5,-.12),(1.18,-.12)),((3.22,-.12),(5.5,-.12))): icebrick(m,a,b,y-.06,h,.40,r)
  for x,z in((-5.62,11.12),(5.62,11.12),(-5.62,-.12),(5.62,-.12),(-2.62,11.12),(2.62,11.12)): post_stone(m,(x,y-.1,z),1.05,r)
  for x in(1.18,3.22): post_stone(m,(x,y-.1,-.12),1.5,r,lamp=False,w=.44)
  # 把手的铁座：石墩 + 铁盘
  for x,z in((HANDLE[0]+.9,HANDLE[1]),(HANDLE2[0]-.65,HANDLE2[1]+.6)): box(m,(x,y+.16,z),(.52,.34,.52),hexc(STN),STONE,bev=.05,snow=.3); lathe(m,[(.20,.32),(.20,.40),(.14,.46),(.10,.60),(.05,.62)],hexc(0x59646c),IRON,14,(x,y,z)); [box(m,(x+a,y+.36,z+b),(.05,.05,.05),hexc(0x8c979f),IRON,bev=.012) for a in(-.2,.2) for b in(-.2,.2)]
def tile():
  """一块冰砖（CELL-0.09 见方、0.05 厚；会翻面、会换颜色）：四边倒角、中间一圈浅槽"""
  m=Mesh(); s=2.11; a=s/2; t=.025; P=[]; ring=[(1,-t),(1,t-.012),(.985,t),(.90,t),(.885,t-.008),(.86,t-.008),(.845,t),(.0,t)]; n=8
  sq=lambda k,y:np.array([[k*a*np.clip(math.sqrt(2)*math.sin(q),-1,1),y,k*a*np.clip(math.sqrt(2)*math.cos(q),-1,1)] for q in(np.arange(n+1)*2*np.pi/n+np.pi/4*0)])
  sq=lambda k,y:np.array([[k*a*x,y,k*a*z] for x,z in((0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1),(0,1))],float)
  tone=[.80,.86,1.06,1.,.74,.74,1.,1.]; P=np.stack([sq(k,y) for k,y in ring]); C=np.repeat(np.array(tone)[:,None,None],9,1).repeat(3,2); grid(m,P,C,ICE,P[...,[0,2]].reshape(-1,2)/SCALE[ICE],0.); Q=P*V(1,-1,1); grid(m,Q,C*.95,ICE,P[...,[0,2]].reshape(-1,2)/SCALE[ICE],0.,flip=True); return m
def ramp(m,z0,z1,y0,y1,seed):
  """两块平台之间的雪坡：两边石头矮墙、横着的踏木"""
  r=rg(seed); f=lambda z:y0+(z0-z)/(z0-z1)*(y1-y0)
  for i in range(6): z=z0+(i+.5)*(z1-z0)/6; log(m,(-1.75,f(z)-.045,z+r.normal()*.03),(1.75,f(z)-.045,z+r.normal()*.03),.075,r,RAW,.8,True,8)
  for s in(-1,1):
    n=6
    for i in range(n): z=z0+(i+.5)*(z1-z0)/n; g=ROCKS[r.integers(5)]; R=rotm(0,r.uniform(0,6),0); k=(.50,.40,.52); t=(s*2.72,f(z)+.10,z); add_org(m,g,hexc(STN)*(1+r.normal()*.08),ROCK,.4,R,t,k); snowcap(m,g,.12,.45,R,t,k,seed=i)
    post_stone(m,(s*2.75,f(z0+.1)-.15,z0+.1),1.15,r,lamp=False)
# ---------- 三座塔 ----------
def head(kind):
  """木雕的动物头（朝 +z，宽约 0.6）"""
  m=Mesh(); B=None
  if kind=='deer':
    c=hexc(0xb5794a); g=blobs([((0,.05,0),(.19,.20,.19)),((0,-.06,.17),(.125,.12,.20)),((0,-.10,.31),(.095,.085,.09)),((-.27,.10,-.02),(.13,.055,.045),rotm(0,.2,.25)),((.27,.10,-.02),(.13,.055,.045),rotm(0,-.2,-.25)),((0,-.16,-.08),(.15,.20,.15))],.022,4,.16)
    add_org(m,g,lambda P,N:np.where((P[:,2]>.27)[:,None]&(P[:,1]<-.02)[:,None],hexc(0xead9bd),c)*(1+.2*N[:,1:2]),WOOD); antlers(m,(0,.20,-.02),.85,hexc(0xe6d2ae),0)
    lathe(m,[(.004,-.03),(.045,-.01),(.045,.02),(.004,.035)],hexc(0x3a2620),FINE,8,(0,-.075,.385)); ey=((-.115,.07,.155),(.115,.07,.155)); er=.030
  if kind=='bear':
    c=hexc(0x7c4a30); g=blobs([((0,0,0),(.26,.24,.22)),((0,-.08,.20),(.13,.10,.12)),((-.20,.20,-.02),(.085,.085,.05)),((.20,.20,-.02),(.085,.085,.05)),((-.13,-.08,.10),(.12,.11,.10)),((.13,-.08,.10),(.12,.11,.10))],.022,4,.16)
    add_org(m,g,lambda P,N:np.where(((P[:,2]>.215)&(P[:,1]<.0))[:,None],hexc(0xd9b48a),c)*(1+.2*N[:,1:2]),WOOD); lathe(m,[(.004,-.035),(.055,-.01),(.055,.02),(.004,.035)],hexc(0x2a1c18),FINE,8,(0,-.03,.315)); ey=((-.105,.055,.185),(.105,.055,.185)); er=.030
  if kind=='fox':
    c=hexc(0xd9702a); g=blobs([((0,0,0),(.25,.19,.18)),((0,-.08,.19),(.09,.07,.17)),((0,-.095,.33),(.045,.04,.05)),((-.17,-.06,.07),(.11,.10,.09)),((.17,-.06,.07),(.11,.10,.09))],.022,3,.18)
    add_org(m,g,lambda P,N:np.where(((P[:,1]<-.055)&(P[:,2]>-.02))[:,None],hexc(0xf3e8d6),c)*(1+.2*N[:,1:2]),WOOD)
    for s in(-1,1): lathe(m,[(.10,0),(.065,.13),(.004,.27)],c,WOOD,6,(s*.155,.12,-.03)); lathe(m,[(.055,0),(.03,.08),(.003,.16)],hexc(0x5b2c1c),WOOD,5,(s*.150,.15,.035))
    lathe(m,[(.004,-.03),(.035,-.005),(.035,.012),(.004,.03)],hexc(0x2a1c18),FINE,8,(0,-.075,.385)); ey=((-.105,.035,.150),(.105,.035,.150)); er=.028
  for e in ey: lathe(m,[(.002,-er),(er*.8,-er*.6),(er,0),(er*.8,er*.6),(.002,er)],hexc(0x1a1412),FINE,8,e); lathe(m,[(.001,-er*.3),(er*.32,0),(.001,er*.3)],(1,1,1),FINE,6,V(*e)+V(er*.25,er*.45,er*.72))
  return m
def antlers(m,p,k,col,snow=.4,lay=WOOD,r0=.030,tines=4):
  p=V(*p)
  for s in(-1,1):
    t=np.linspace(0,1,9); c=np.stack([s*(.07+.36*t-.10*t**3),.62*t**.85+.03,-.22*np.sin(t*2.6)+.05*t],-1)*k+p; tube(m,c,np.linspace(r0,r0*.42,9)*k*1.5,col,lay,6,snow)
    for i in range(tines): q=c[2+i*2-(i>2)]; d=nz(V(s*(.15+.10*i),.75,.55-.22*i)); L=(.26-.028*i)*k; tube(m,[q,q+d*L*.55,q+nz(d+V(0,.5,0))*L],[r0*k*1.1,r0*k*.8,r0*k*.32],col,lay,5,snow)
TC=(0xd59b38,0xa8392c,0x3f73a0)
def tower(i):
  """八角木塔（原点 = 塔脚中心）：石座、彩色竖板、白边、披着雪的木瓦尖顶、动物木雕"""
  m=Mesh(); r=rg(60+i); n=8; col=TC[i]; at=lambda k:(k+.5)*2*np.pi/n
  for k in range(n):
    a=k*2*np.pi/n; R=rotm(0,a,0); w=lambda rad:2*rad*np.tan(np.pi/n)
    stonewall(m,R@V(0,-.12,1.22),w(1.34)-.02,1.02,.24,r,R,(.42,.25),0x858f98,.12,.35)
    np_=5; q=w(1.17)/np_
    for j in range(np_): x=(j-(np_-1)/2)*q; box(m,R@V(x*.96,2.13,1.145+.011*((j*7+k*3)%3-1)),(q*.955-.020,2.50,.060),np.clip(hexc(col)*(1+r.normal()*.07),0,1),PAINT,R@rotm(-.028,0,0),bev=.012,jit=.003,rng=r,snow=.2)
    for y,h,d in((.96,.14,1.24),(3.24,.16,1.18),(2.62 if k%2 else 2.62,.075,1.175)): box(m,R@V(0,y,d),(w(d)+.05,h,.09),wh,PAINT,R,bev=.016,snow=.7)
    e=rotm(0,at(k)-0,0); box(m,e@V(0,2.1,1.245),(.13,2.3,.10),wh,PAINT,e@rotm(-.028,0,0),bev=.018,snow=.2)
    if k%2==0 and k: window(m,R@V(0,2.02,1.165),R@rotm(-.028,0,0),.34,.52,r,.9)
    box(m,R@V(0,3.30,1.42),(.09,.10,.62),wh*.95,PAINT,R@rotm(-.35,0,0),bev=.014,snow=.4)
  lathe(m,[(1.05,.9),(1.05,3.3)],hexc(0x3a241c),PAINT,8)
  th=np.arange(n+1)*2*np.pi/n+np.pi/n; rows=8                # 木瓦：一圈圈叠上去
  for j in range(rows):
    t0,t1=j/rows,(j+1)/rows; r0,r1=1.78*(1-t0)**1.05+.04,1.78*(1-t1)**1.05+.04; y0,y1=3.32+1.62*t0,3.32+1.62*t1; k=max(8,round(2*np.pi*r0/.24)); A=np.arange(k)*2*np.pi/k+j*.3
    for a in A: oc=1/np.cos((a+np.pi/n)%(2*np.pi/n)-np.pi/n); R=rotm(0,a,0); rr=(r0+r1)/2*oc*.97; box(m,R@V(0,(y0+y1)/2+.02,rr),(2*np.pi*r0/k*1.02,.032,math.hypot(r0-r1,y1-y0)*1.32),hexc(0x5d4433)*(1+r.normal()*.12),WOOD,R@rotm(math.atan2(y1-y0,r0-r1)-.05,0,0),bev=.008,grain=2,snow=.03)
  lathe(m,[(1.5,3.38),(.05,4.95)],hexc(0x3a2a22),WOOD,8)
  f=noise2(70+i); K=40; A=np.arange(K+1)*2*np.pi/K; rr=np.array([1.50,1.56,1.50,1.22,.85,.46,.20,.05]); yy=np.array([-.05,.04,.17,.21,.21,.19,.16,.10])   # 顶上的雪，边上参差
  P=np.stack([np.stack([(q*(1+.07*f(np.sin(A)*1.1+i,np.cos(A)*1.1)*(1.3-j*.12)))*np.sin(A),3.32+1.62*(1-(q/1.82))+h+0*A,(q*(1+.07*f(np.sin(A)*1.1+i,np.cos(A)*1.1)*(1.3-j*.12)))*np.cos(A)],-1) for j,(q,h) in enumerate(zip(rr,yy))]); P[:,-1]=P[:,0]; grid(m,P,(1,1,1),SNOW,P[...,[0,2]].reshape(-1,2)/SCALE[SNOW],0,True,flip=True)
  for k in range(26): a=r.uniform(0,6.28); L=r.uniform(.08,.32); lathe(m,[(.002,-L),(.022,-L*.3),(.03,0)],hexc(0xcfe9f6),ICE,5,(np.sin(a)*1.70,3.34,np.cos(a)*1.70))
  tube(m,[(0,4.85,0),(0,5.75,0)],.035,hexc(0x3a2a22),WOOD,7); lathe(m,[(.004,-.09),(.075,-.03),(.075,.03),(.004,.09)],hexc(GOLD),IRON,10,(0,5.10,0)); lathe(m,[(.003,-.06),(.045,0),(.003,.06)],hexc(GOLD),IRON,8,(0,5.78,0))
  # 动物盾牌：在水阀上方
  y=2.30; z=1.26; lathe3(m,(0,y,z),[(.60,-.05),(.62,.0),(.58,.05),(.50,.055),(.49,.03),(.0,.03)],[wh,wh,wh,wh*.9,hexc(0x35525e),hexc(0x35525e)]); H=head(('deer','bear','fox')[i]); m.join(H,None,(0,y-.02,z+.13),1.08 if i!=0 else .98); pillow(m,.80,.16,.10,c=(0,y+.58,z+.02),seed=i,nu=9,nv=5,lip=.03,taperu=None) if i else None
  # 水从哪里进出：一圈铁箍
  # 灯罩
  box(m,(0,3.0,1.17),(.10,.10,.24),hexc(0x3c444b),IRON,bev=.015); lathe(m,[(.23,.17),(.10,.27),(.02,.31)],hexc(0x3c444b),IRON,10,(0,3.0,1.35))
  for k in range(7): a=k*.9+.5; mound(m,(np.sin(a)*1.52,-.04,np.cos(a)*1.52),.55,.26,k+i*9,10) if abs(((a+np.pi)%(2*np.pi))-np.pi)>.8 else None
  return m
def lathe3(m,c,prof,cols,k=20,lay=PAINT):
  """朝 +z 的圆盘（盾牌、铃铛）"""
  p=np.asarray(prof,float); th=np.arange(k+1)*2*np.pi/k; P=np.stack([np.stack([q*np.sin(th),q*np.cos(th),np.full(k+1,h)],-1) for q,h in p])+V(*c); C=np.repeat(np.asarray(cols)[:,None],k+1,1); grid(m,P,C,lay,P[...,:2].reshape(-1,2)/SCALE[lay],.0,True,flip=False)
def valve(R0,col):
  """铁轮盘：外圈、六根辐条、红漆握柄"""
  m=Mesh(); ir=hexc(0x4d5962); th=np.linspace(0,2*np.pi,25); tube(m,[(R0*np.cos(t),R0*np.sin(t),0) for t in th],.045+R0*.02,hexc(col),PAINT,8,.0,False); tube(m,[(0,0,-.16),(0,0,.07)],.075+R0*.04,ir,IRON,10); lathe3(m,(0,0,.07),[(.07+R0*.05,0),(.05,.03),(0,.035)],[hexc(GOLD)]*3,12,IRON)
  for k in range(6): a=k*np.pi/3; box(m,(np.cos(a)*R0*.5,np.sin(a)*R0*.5,0),(R0,.05,.04),ir,IRON,rotm(0,0,a),bev=.012)
  for k in range(3): a=k*2*np.pi/3+.52; tube(m,[(np.cos(a)*R0,np.sin(a)*R0,.02),(np.cos(a)*R0,np.sin(a)*R0,.17)],.032,hexc(DARK),WOOD,7)
  return m
def lectern(m,x,z,y,r,ry=0.):
  R=rotm(0,ry,0); T=lambda a,b,c:V(x,y,z)+R@V(a,b,c); box(m,T(0,.5,0),(.13,1.05,.13),hexc(DARK),WOOD,R,bev=.02,snow=.3); [box(m,T(s*.16,.13,0),(.34,.07,.10),hexc(DARK),WOOD,R@rotm(0,0,-s*.5),bev=.014) for s in(-1,1)]; [box(m,T(0,.13,s*.16),(.10,.07,.34),hexc(DARK),WOOD,R@rotm(s*.5,0,0),bev=.014) for s in(-1,1)]
  for i in range(3): box(m,T(0,1.02,-.18+i*.18),(.72,.055,.172),hexc(RAW)*(1+r.normal()*.07),WOOD,R,bev=.012)
  box(m,T(0,1.06,.285),(.72,.05,.035),hexc(DARK)*1.1,WOOD,R,bev=.01)
  for s in(-1,1): box(m,T(s*.36,1.35,-.24),(.05,.70,.05),hexc(DARK),WOOD,R,bev=.012)
  rr=R@rotm(.0,0,0); [box(m,T(s*.23,1.76,-.10),(.54,.04,.62),hexc(RED)*(1+r.normal()*.05),PAINT,R@rotm(0,0,-s*.5),bev=.012,grain=2) for s in(-1,1)]; [pillow(m,.54,.62,.10,R@rotm(0,0,-s*.5),T(s*.23,1.795,-.10),seed=int(x)+s,nu=7,nv=8,lip=.015,droop=.0,pw=16,wave=0.,lipw=.2,lump=.05) for s in(-1,1)]; mound(m,(x,y-.01,z),.42,.12,int(abs(x*2+z)))
def dais(m):
  """喊口令的石台：平铺的扇形石板围一圈"""
  x,z=CALL; r=rg(33); y=Y1; P=lambda q,a,h:V(x+q*math.sin(a),y+h,z+q*math.cos(a))
  def slab(r0,r1,a0,a1,h,c): 
    k=4; A=np.linspace(a0,a1,k); g=.018; top=np.array([[P(q,a,h) for a in A] for q in(r0+g,r1-g)]); grid(m,top,c,STONE,None,.15,flip=False); o=np.array([[P(r1-g,a,h) for a in A],[P(r1-g+.02,a,-.05) for a in A]]); grid(m,o,c*.8,STONE,None,0,flip=False)
  for k in range(6): slab(.0,.42,k*np.pi/3+.01,(k+1)*np.pi/3-.01,.030,hexc(0x9fabb4)*(1+r.normal()*.05))
  for k in range(12): slab(.42,.86,k*np.pi/6+.012,(k+1)*np.pi/6-.012,.026,hexc(0x8b97a1)*(1+r.normal()*.08))
  for k in range(16): slab(.92,1.42,k*np.pi/8+.014,(k+1)*np.pi/8-.014,.020,hexc([0x78848d,0x8793a0][k%2])*(1+r.normal()*.05))
AQ=[((-9,-20),(-15,-9),(.42,)),((-15,-9),(4.5,-14.8),(.24,.50,.76)),((4.5,-14.8),(15,-9),(.36,.68)),((15,-9),(19.5,0),(.55,))]
def aqueduct(m,skip=1.25):
  r=rg(41); y=Y1+2.7; legs=[]
  for (a,b,L) in AQ:
    p,q=V(a[0],y,a[1]),V(b[0],y,b[1]); D=np.linalg.norm(q-p); d=(q-p)/D; p2=p+d*(skip if a in((-15,-9),(4.5,-14.8),(15,-9)) else -.2); q2=q-d*(skip if b in((-15,-9),(4.5,-14.8),(15,-9)) else -.2); trough(m,[p2,q2],r,.56,L,gy)
    R=frame(d)
    for t in L: c=p2+(q2-p2)*t; [legs.append((c+R[:,0]*s*.54).tolist()) for s in(-1,1)]
  # 云桥那头：大门 → 桥边 → 山脚下
  for a,b,L in((V(11.9,Y2+3.5,-75.0),V(11.9,Y2+3.2,-58.2),(.30,.66,.985)),(V(11.9,Y2+3.2,-58.2),V(4.2,Y2+2.9,-57.4),(.5,)),(V(4.2,Y2+2.9,-57.4),V(3.1,Y2+2.95,-25),()),(V(3.1,Y2+2.95,-25),V(-9,Y1+2.8,-20),(.62,))):
    trough(m,[a,b],r,.56,L,gy); R=frame(b-a); 
    for t in L: c=a+(b-a)*t; [legs.append((c+R[:,0]*s*.54).tolist()) for s in(-1,1)]
  return legs
# ---------- 云桥 ----------
def bridge(m):
  r=rg(51); y=Y2; z0,z1=-25.,-57.; n=108
  for i in range(n):
    z=z0+(i+.5)*(z1-z0)/n; w=5.2+r.uniform(-.10,.14); box(m,(r.normal()*.03,y-.045+r.normal()*.004,z),(w,.09,(z0-z1)/n-.016),hexc([0x9a7350,0x8c6847,0xa67e59,0x7d5d42][r.integers(4)])*(1+r.normal()*.06),WOOD,rotm(0,r.normal()*.006,0),bev=.014,jit=.004,rng=r,snow=.12)
  for s in(-1,1):
    for k in range(8): a,b=z0+k*(z1-z0)/8,z0+(k+1)*(z1-z0)/8; log(m,(s*2.15,y-.27,a+.1),(s*2.15,y-.27,b-.1),.17,r,DARK,.1,True,9)
    # 栏杆：木桩、雪帽、两道下垂的绳
    P=[]
    for z in np.arange(-25.6,-57,-3.1): box(m,(s*2.5,y+.46,z),(.15,1.16,.15),hexc(DARK)*1.15,WOOD,rotm(r.normal()*.03,r.normal()*.2,r.normal()*.03),bev=.025,snow=.5); pillow(m,.17,.17,.11,c=(s*2.5,y+1.03,z),nu=6,nv=6,lip=.02); box(m,(s*2.5,y+.93,z),(.17,.045,.17),hexc(RED),PAINT,bev=.01); P.append(z); mound(m,(s*2.42,y-.01,z),.30,.10,int(abs(z)))
    for a,b in zip(P[:-1],P[1:]):
      for h,sg in((.95,.13),(.55,.10)): t=np.linspace(0,1,9); tube(m,np.stack([np.full(9,s*2.5),y+h-sg*4*t*(1-t),a+(b-a)*t],-1),.028,hexc(0xc9a56a),WOOL,6,.6,False)
      r.random()<.7 and pillow(m,.44,abs(b-a)*r.uniform(.6,.95),.12,c=(s*2.36,y-.005,(a+b)/2),seed=int(abs(a)),nu=7,nv=14,lip=.05,droop=.01,taperu=lambda B:(1-.5*np.abs(B)**2))
  # 两头的石墩
  for z,s in((z0+.35,1),(z1-.35,-1)):
    for x in(-1,1): post_stone(m,(x*2.95,y-.5,z),2.2,r,w=.62)
    stonewall(m,V(0,y-2.6,z-.2*s),6.4,2.45,.8,r,None,(.7,.4),0x7f8a93,.12,.2)
  # 左边的旧水管：木头掏空的，铁箍一道道，挂着冰
  x=-3.1; yy=y+2.9
  for k in range(9): a,b=z0-k*3.55,z0-(k+1)*3.55; tube(m,[(x,yy+r.normal()*.01,a-.02),(x,yy+r.normal()*.01,b+.02)],.17,hexc(RAW)*(.85+.2*r.random()),WOOD,12,.7); tube(m,[(x,yy,a-.09),(x,yy,a+.09)],.205,hexc(0x59646c),IRON,12,.6); pillow(m,.20,3.2,.09,c=(x,yy+.14,(a+b)/2),seed=k,nu=5,nv=16,lip=0,droop=.04)
  icicles(m,(x,yy-.15,z0-1),(x,yy-.15,z1+1),34,r,.10,.5)
  for s in(-1,1):
    for k,z in enumerate(np.arange(-27,-57,-7.)):
      xx=s*3.1 if s<0 else 4.2+(3.1-4.2)*((-57.4-z)/(-57.4+25)); log(m,(xx+s*.10,y-.6,z),(xx,y+2.72,z),.095,r,DARK,.3,False,8); log(m,(s*2.3,y-.35,z),(xx+s*.14,y-.45,z),.09,r,DARK,.5,True,8); log(m,(s*2.55,y-.2,z),(xx,y+.95,z),.05,r,DARK,.5,False,7); box(m,(xx,y+2.70,z),(.62,.09,.14),hexc(DARK)*1.1,WOOD,bev=.014,snow=.7)
      if s<0 and k%2: q=(xx+.0,y+1.95,z); lantern(m,(xx+.24,y+1.62,z),k=1.1); box(m,(xx+.14,y+2.02,z),(.30,.045,.045),hexc(DARK),WOOD,bev=.01)
  for z in WALLS: cairnwall(m,z,r)
def cairnwall(m,z,r):
  """石堆墙：大小石头一层层垒起来，顶上厚雪，迎风面挂冰"""
  y=Y2
  for k in range(4):
    n=(4,4,5,4)[k]; h=.36
    for i in range(n):
      for sx in(-1,1): g=ROCKS[r.integers(3)]; q=(.30,.235,WALL_L/n*.62); t=(sx*(.19-.02*k)+r.normal()*.015,y+.16+k*.335,z-WALL_L/2+(i+.5+(.18 if k%2 else -.10)*(1 if 0<i<n-1 else 0))*WALL_L/n); add_org(m,g,hexc([0x87929b,0x79848e,0x98a2aa][r.integers(3)])*(1+r.normal()*.06),ROCK,.3,rotm(r.normal()*.1,r.normal()*.22+(math.pi if r.random()<.5 else 0),r.normal()*.1),t,q)
  pillow(m,.80,WALL_L+.02,.26,c=(0,y+1.32,z),seed=int(-z),nu=11,nv=22,lip=.05,droop=.10); [pillow(m,.46,WALL_L+.5,.17,c=(s*.52,y-.005,z),seed=int(-z)+s,nu=8,nv=22,lip=.03,droop=.02) for s in(-1,1)]
  lathe(m,[(.10,0),(.12,.10),(.06,.13)],hexc(0x59646c),IRON,10,(0,y+1.42,z))
def flagpole():
  """石墙上的旗杆（原点在墙顶；旗子另外装）"""
  m=Mesh(); tube(m,[(0,-.05,0),(0,1.12,0)],.036,hexc(DARK),WOOD,8,.2); lathe(m,[(.003,-.05),(.055,0),(.003,.05)],hexc(GOLD),IRON,9,(0,1.15,0)); [tube(m,[(0,y-.02,0),(0,y+.02,0)],.05,hexc(0x59646c),IRON,8) for y in(.70,1.02)]; return m
def column(seed,tris=230):
  """一根凿出来的石柱：六七个竖着的面，顶上一两个斜切面，棱是硬的；半高 1"""
  import bpy,bmesh; r=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1.); D=nz(np.array([v.co[:] for v in bm.verts])*V(1,1.6,1)); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); n=r.integers(6,8); a=np.arange(n)*2*np.pi/n+r.uniform(-.28,.28,n)+r.uniform(0,6.28)
  pl=[(nz(V(np.sin(b),r.normal()*.10+.05,np.cos(b))),r.uniform(.70,.98)) for b in a]+[(nz(V(r.normal()*.28,1,r.normal()*.28)),r.uniform(.86,1.0)),(V(0,-1,0),1.)]+[(nz(V(np.sin(b),r.uniform(.55,1.1),np.cos(b))),r.uniform(.86,1.02)) for b in r.uniform(0,6.28,3)]+[(nz(V(np.sin(b),r.uniform(-.3,.4),np.cos(b))),r.uniform(.80,.95)) for b in r.uniform(0,6.28,3)]
  d=np.full(len(D),9.)
  for q,k in pl: c=D@q; d=np.minimum(d,np.where(c>.02,k/np.maximum(c,.02),9))
  P=D*d[:,None]; f=noise3(seed+7,4); g=noise3(seed+17,3); y=P[:,1]*3.1+g(P*1.2)*.6; P=P*(1+.030*f(P*3.)+.030*g(P*1.3))[:,None]; P[:,[0,2]]*=(1-.05*ss(.18,.0,np.abs((y%1)-.5)))[:,None]; o=bl_from(P,F); mod(o,'DECIMATE',ratio=min(1,tris/len(F))); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); sm=bl_eval(o); mod(o,'EDGE_SPLIT',split_angle=math.radians(34)); q=bl_eval(o); bpy.data.objects.remove(o); return q,sm
def dug(q):
  """雪橇路最后一段两边挖开以后，地面最高到哪儿（和 pack6.diglim 一样）"""
  from scipy.spatial import cKDTree; c=ROAD[0]; l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); d=np.arange(108,l[-1],.1); Q=np.stack([np.interp(d,l,c[:,k]) for k in range(3)],-1); D,i=cKDTree(Q[:,[0,2]]).query(q); k=ss(108,113,d[i]); return Q[i,1]-.32*(1-ss(130.5,133,d[i]))-.03+np.where(D<2.,0,np.maximum(D-2.,0)**1.25)+(1-k)*9
HERO=True
def cliffs(m):
  """云桥下面的谷壁：沿谷口走一圈，一根根岩柱、一道道台阶，台阶上积雪"""
  import cv2; from scipy.ndimage import gaussian_filter1d
  from props_b import _T; go=(_T['go']>.22).astype(np.uint8); go[:,int((52-_X0)/_ST):]=0; cs,_=cv2.findContours(go,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=len)[:,0].astype(float); c=gaussian_filter1d(c,3,axis=0,mode='wrap'); p=np.stack([c[:,0]*_ST+_X0,c[:,1]*_ST+_Z0],1); keep=p[:,0]<51; i=int(np.argmin(np.where(keep,0,1)*1.+0)); k0=np.nonzero(~keep)[0]; p=np.roll(p,-k0[-1]-1,0) if len(k0) and k0[-1]!=len(p)-1 else p; p=p[p[:,0]<51]
  l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); n=int(l[-1]/.62); t=np.linspace(0,l[-1],n); p=np.stack([np.interp(t,l,p[:,0]),np.interp(t,l,p[:,1])],1); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); nn=np.stack([d[:,1],-d[:,0]],1); q=p+nn*2.; inside=np.array([_T['go'][int(np.clip((z-_Z0)/_ST,0,_H.shape[0]-1)),int(np.clip((x-_X0)/_ST,0,_H.shape[1]-1))] for x,z in q]).mean()>.4; nn=nn if inside else -nn
  r=rg(93); nv=25; dep=np.concatenate([[0,0,.25],np.linspace(.7,15.5,nv-3)]); base=lambda d:1.15+2.5*(np.clip(d-.7,0,None)/14.8)**.6; off=np.concatenate([[-.5,.55,.95],base(dep[3:])]); S_,D_=np.meshgrid(t,dep,indexing='ij'); f=noise3(94,4)
  vis=lambda q:np.minimum(np.array([gy(a_,b_) for a_,b_ in q]),dug(q)); top=np.maximum(vis(p-nn*1.1),vis(p-nn*2.1)-.10); top=gaussian_filter1d(top,1.2); from scipy.spatial import cKDTree; RT=cKDTree(ROAD[0][:,[0,2]]); rd,ri=RT.query(p); wob=.55*f(np.stack([S_*.16,D_*.12,S_*0],-1))*np.concatenate([[0,.3,.7],np.ones(nv-3)]); o=off-.35*(D_>.5)+wob
  P=np.stack([p[:,0:1]+nn[:,0:1]*o,top[:,None]-D_+np.array([.05,.04,-.16]+[0]*(nv-3)),p[:,1:2]+nn[:,1:2]*o],-1); P[:,0,1]=top-.9; P[:,1,1]=top-.22; P[...,1]-=13*ss(45,51,P[...,0]); mid=(np.abs(P[...,0])<3.3); P[...,1]=np.where(mid,np.minimum(P[...,1],Y2-.22),P[...,1]); c=hexc(0x707b86)*(1+.12*f(P*.5))[...,None]
  fl=np.cross(P[1,5]-P[0,5],P[0,6]-P[0,5])@np.array([nn[0,0],0,nn[0,1]])<0; grid(m,P,c,ROCK,np.stack([S_,D_],-1).reshape(-1,2)/SCALE[ROCK],.85,flip=bool(fl)); m.wall=(p,nn,top,base)
  # 贴在谷壁上的大石柱：一块块凿出来的，上大下小地叠，顶上各有一撮雪
  G=[column(300+k) for k in range(7)]; row=((2.3,2.0),(5.6,2.1),(9.4,2.3))
  for k,(d0,step) in enumerate(row):
    s=r.uniform(0,step)
    while s<l[-1] and not HERO:                              # 换成通用精修的岩壁（pack6.py 里的 herowall），原来一根根的石柱不摆了
      i=min(int(s/l[-1]*(n-1)),n-1); w=r.uniform(.95,1.75); h=r.uniform(1.9,3.3)*(1. if k else .85); d1=d0+r.normal()*.8; x,z=p[i]; a=math.atan2(nn[i,0],nn[i,1]); s+=step*r.uniform(.55,.95)*w/1.2; y=top[i]-max(d1,h+.12); out=base(d1)-.55+r.normal()*.38
      if x>45 or y+h<-12 or (abs(x)<4.3 and y+h*1.2>Y2-1.0): continue
      near_=RT.query((x,z))
      if near_[0]<6. and k==0: continue                    # 雪橇路正下方不放头一排：只会露出一片被切平的石头
      y=min(y,ROAD[0][near_[1],1]-.55-h) if near_[0]<6. else y; q=(w,h,r.uniform(1.0,1.45)); R=rotm(r.normal()*.04-.05,a+r.normal()*.35,r.normal()*.07); T=(x+nn[i,0]*out,y,z+nn[i,1]*out); g,sm=G[r.integers(7)]; add_org(m,g,hexc((0x74808b,0x67727d,0x808b94)[r.integers(3)])*(1+r.normal()*.05),ROCK,lambda P,N:.95*ss(.62,.86,N[:,1]),R,T,q)
      r.random()
      if False:                                              # 顶面上一整块雪帽，斜着贴住顶面
        P_=sm[0]*V(*q)@R.T; N_=nz(sm[1]/V(*q))@R.T; e=N_[:,1]>.72; e&=P_[:,1]>P_[:,1].max()*.45
        if e.sum()>5 and np.ptp(P_[e][:,0])>.7 and np.ptp(P_[e][:,2])>.7: c_=P_[e].mean(0); ny=nz(N_[e].mean(0)); ax=nz(np.cross(ny,V(np.sin(a),0,np.cos(a)))); az=np.cross(ax,ny); X_=(P_[e]-c_)@ax; Z_=(P_[e]-c_)@az; pillow(m,max(.5,np.ptp(X_)*.92),max(.5,np.ptp(Z_)*.92),r.uniform(.20,.34),np.stack([ax,ny,az],1),c_+V(*T)+ax*(X_.max()+X_.min())/2+az*(Z_.max()+Z_.min())/2-ny*.05,seed=int(s*7)%97,nu=7,nv=7,lip=.05,droop=.16)
  # 崖沿的雪檐：厚厚一条，往外探、往下卷，厚薄不匀
  ins=np.clip((rd-1.95)/3.2,.08,1.); a=.95+.42*f(np.stack([t*.33,t*0,t*0+5],-1))+.22*f(np.stack([t*1.1,t*0,t*0+9],-1)); a=np.clip(a,.45,1.6)*(.35+.65*ss(3.0,5.2,np.abs(p[:,0]))); rch=.92+.5*f(np.stack([t*.5,t*0+3,t*0],-1)); prof=((-3.2,.0,0),(-2.0,.07,0),(-.8,.17,0),(.35,.27,.3),(1.05,.24,.8),(1.50,.06,1.),(1.62,-.20,1.),(1.46,-.42,1.),(1.05,-.52,.8),(.35,-.50,.3)); Q=[]
  for k,(u,v,e) in enumerate(prof):
    uu=(u*ins if u<0 else u)+e*(rch-.92); x,z=p[:,0]+nn[:,0]*uu,p[:,1]+nn[:,1]*uu; yv=vis(np.stack([x,z],1)) if u<-.5 else top; yg=gaussian_filter1d(yv if k==0 else np.maximum(yv,yv*.5+top*.5) if k==1 else np.maximum(yv,top),1.); y=(yg if u>=0 or k==2 else yg)+v*(a if k else 1)-(.05 if k==0 else 0); y=np.where(np.abs(x)<3.3,np.minimum(y,Y2-.20),y); Q.append(np.stack([x,y,z],-1))
  m.ncor=len(p)*len(prof); Q=np.stack(Q,1); Q[...,1]-=13*ss(45,51,Q[...,0]); grid(m,Q,(1,1,1),SNOW,Q[...,[0,2]].reshape(-1,2)/SCALE[SNOW],0,flip=bool(fl)); print('谷壁',m.n if hasattr(m,'n') else ''); return m
# ---------- 大石门 ----------
def pillar(m,x,z,y,h,r,k=1.):
  """刻花的门柱：底座、柱身一圈圈绳结纹、柱头"""
  c=hexc(0x7d8993); box(m,(x,y+.30,z),(1.35*k,.66,1.75*k),c*.95,STONE,bev=.08,jit=.012,rng=r,snow=.4); box(m,(x,y+.75,z),(1.16*k,.26,1.56*k),c,STONE,bev=.06,snow=.6); n=6
  for i in range(n): q=(h-1.55)/n; box(m,(x,y+.88+q*(i+.5),z),(1.0*k,q-.016,1.40*k),c*(1+r.normal()*.05),STONE,bev=.05,jit=.008,rng=r,snow=.25)
  for s in(-1,1):                                          # 正面的编绳浮雕
    t=np.linspace(0,1,41); P=np.stack([x+s*.20*np.sin(t*np.pi*5),y+1.1+t*(h-2.0),np.full(41,z+.72*k)+.035*np.cos(t*np.pi*5)*s],-1); tube(m,P,.060,c*1.28,STONE,6,.35)
  for i in range(5): lathe3(m,(x,y+1.1+(h-2.0)*(.1+.2*i),z+.71*k),[(.10,0),(.10,.05),(.04,.09),(0,.09)],[hexc(GOLD)*.9]*4,10,IRON)
  box(m,(x,y+h-.42,z),(1.24*k,.30,1.66*k),c*1.05,STONE,bev=.07,snow=.6); box(m,(x,y+h-.12,z),(1.46*k,.34,1.90*k),c,STONE,bev=.09,snow=.8)
def gatewall(m):
  r=rg(71); y=Y2; z=-75.5; c=hexc(0x7d8993)
  for s in(-1,1):
    stonewall(m,V(s*8.4,y-.3,z),9.2,5.9,.95,r,None,(1.02,.54),0x8b97a1,.17,.35)
    for i in range(7): box(m,(s*(4.4+i*1.33),y+5.86,z),(1.26,.42,1.30),c*(1+r.normal()*.05),STONE,bev=.07,jit=.012,rng=r,snow=.5)
    pillow(m,9.2,1.22,.34,c=(s*8.45,y+6.05,z),seed=5+s,nu=40,nv=10,lip=.06,droop=.12); icicles(m,(s*4.2,y+5.66,z+.64),(s*12.9,y+5.66,z+.64),30,r,.12,.62,.045)
    pillar(m,s*3.52,-75.4,y,6.9,r); pillar(m,s*13.1,-75.4,y,6.5,r,.95); drift(m,(s*3.9,y,z+.5) if s>0 else (-12.7,y,z+.5),(12.7,y,z+.5) if s>0 else (-3.9,y,z+.5),.75,.36,80+s,26); pillow(m,1.36,1.8,.30,c=(s*13.1,y+6.55,-75.4),seed=9,nu=10,nv=10,lip=.05,droop=.08)
    for q in(4.3,): lantern(m,(s*4.45,y+2.35,-74.68),k=1.7); box(m,(s*4.45,y+2.98,-74.82),(.07,.07,.42),hexc(0x3c444b),IRON,bev=.015)
  # 门楣：三层石梁，中间一只石雕驯鹿头，鹿角伸向两边
  box(m,(0,y+6.18,-75.4),(8.6,.62,1.56),c*1.02,STONE,bev=.09,snow=.4); 
  for i in range(9): box(m,(-3.6+i*.9,y+6.18,-74.60),(.62,.30,.07),c*1.25,STONE,rotm(0,0,(-1)**i*.55),bev=.02)
  for i in range(7): box(m,(-3.9+i*1.3,y+6.72,-75.4),(1.27,.44,1.42),c*(1+r.normal()*.05),STONE,bev=.06,jit=.01,rng=r,snow=.4)
  for (w,h0) in((5.2,7.16),(3.5,7.58),(1.9,7.98)):
    n=max(2,round(w/.95)); [box(m,(-w/2+(i+.5)*w/n,y+h0-.0,-75.4),(w/n-.02,.42,1.30),c*(1+r.normal()*.06),STONE,bev=.06,jit=.01,rng=r,snow=.4) for i in range(n)]
  for w,h0,x in((1.6,6.92,-3.4),(1.6,6.92,3.4),(.80,7.36,-2.15),(.80,7.36,2.15),(.75,7.77,-1.35),(.75,7.77,1.35)): pillow(m,w,1.36,.24,c=(x,y+h0,-75.4),seed=int(x*3)+20,nu=9,nv=10,lip=.05,droop=.08)
  g=blobs([((0,.15,0),(.62,.62,.55)),((0,-.20,.50),(.40,.38,.55)),((0,-.34,.95),(.31,.27,.26)),((-.82,.34,-.05),(.40,.16,.13),rotm(0,.25,.28)),((.82,.34,-.05),(.40,.16,.13),rotm(0,-.25,-.28)),((0,-.35,-.1),(.55,.5,.45))],.06,3,.30,lambda P,N:.018*noise3(3,4)(P*3)); T=(0,y+7.30,-74.55); add_org(m,g,c*1.22,ROCK,.5,None,T,1.); snowcap(m,g,.14,.55,None,T,1.,seed=3); antlers(m,V(*T)+V(0,.55,-.15),3.3,hexc(0xcbb692),.7,WOOD,.034,4)
  for s in(-1,1): lathe(m,[(.01,-.07),(.075,-.02),(.075,.03),(.01,.07)],hexc(0x23343a),FINE,10,V(*T)+V(s*.38,.10,.50)); lathe3(m,V(*T)+V(s*.13,-.30,1.19),[(.055,0),(.02,.01)],[hexc(0x3a4750)]*2,8,STONE)
  icicles(m,(-3.9,y+5.90,-74.7),(3.9,y+5.90,-74.7),22,r,.12,.50,.04)
def door():
  """会升起来的大石门板（原点在门脚中间）：两扇浮雕门，一圈雪花、两把锁的记号"""
  m=Mesh(); r=rg(72); c=hexc(0x9aa6b0); w,h=6.,5.7
  c=c*.80; box(m,(0,h/2,0),(w,h,.50),c*.62,STONE,bev=.03)
  for s in(-1,1):
    for x,y0,ww,hh in((s*.10,h/2,.16,h-.1),(s*2.86,h/2,.24,h-.1)): box(m,(x,y0,.26),(ww,hh,.14),c*1.06,STONE,bev=.03,snow=.2)
    for y0,hh in((.17,.30),(h-.17,.30),(2.05,.18),(4.55,.18)): box(m,(s*1.48,y0,.26),(2.58,hh,.13),c*1.06,STONE,bev=.03,snow=.5)
    for i in range(3): box(m,(s*(.62+i*.86),1.10,.265),(.80,1.52,.07),c*(.90+.05*r.random()),STONE,bev=.04); [box(m,(s*(.62+i*.86),1.10+a*.42,.31),(.46,.06,.05),c*1.15,STONE,rotm(0,0,b*.6),bev=.012) for a in(-1,0,1) for b in(-1,1)]
    # 门上的大圆纹：左边月亮、右边太阳；里面雪花
    lathe3(m,(s*1.48,3.30,.25),[(1.13,0),(1.13,.10),(1.04,.14),(.94,.10),(.94,.02),(.0,.02)],[c*1.1,c*1.15,c*1.2,c*.95,hexc(0x5f7f98),hexc(0x5f7f98)],30,STONE)
    for k in range(6): a=k*np.pi/3+np.pi/6; q=V(s*1.48+np.cos(a)*.42,3.30+np.sin(a)*.42,.31); box(m,q,(.80,.085,.07),hexc(0xdce9f2) if s<0 else hexc(GOLD),IRON if s>0 else STONE,rotm(0,0,a),bev=.018); [box(m,V(s*1.48+np.cos(a)*.52,3.30+np.sin(a)*.52,.31)+V(np.cos(a+b*.85)*.12,np.sin(a+b*.85)*.12,0),(.26,.06,.06),hexc(0xdce9f2) if s<0 else hexc(GOLD),IRON if s>0 else STONE,rotm(0,0,a+b*.85),bev=.014) for b in(-1,1)]
    lathe3(m,(s*1.48,3.30,.33),[(.16,0),(.14,.06),(0,.09)],[hexc(0xdce9f2) if s<0 else hexc(GOLD)]*3,14,IRON)
  box(m,(0,h/2,.33),(.09,h*.98,.07),hexc(0x4d5962),IRON,bev=.02)
  for y0 in(.7,2.05,3.3,4.55): box(m,(0,y0,.35),(.46,.17,.08),hexc(0x4d5962),IRON,bev=.03); [lathe3(m,(a,y0,.39),[(.035,0),(.02,.025),(0,.03)],[hexc(0x9aa5ad)]*3,8,IRON) for a in(-.16,.16)]
  pillow(m,5.7,.12,.06,c=(0,.33,.30),seed=2,nu=26,nv=4,lip=.0); return m
PY=Y2+1.62; SZ=1.9
def locks(m):
  r=rg(73); c=hexc(0x7d8993); x,z=LOCK_U; F=z-.30
  # 上锁：石框、木头小披檐、台阶石
  box(m,(x,PY,F-.06),(SZ+.46,SZ+.46,.20),hexc(0x55616a),IRON,bev=.03)
  for a,b,w,h in((0,SZ/2+.17,SZ+.62,.26),(0,-SZ/2-.17,SZ+.62,.26),(-SZ/2-.17,0,.26,SZ+.12),(SZ/2+.17,0,.26,SZ+.12)): box(m,(x+a,PY+b,F+.10),(w,h,.30),hexc(0x99a5ae),STONE,bev=.05,snow=.5)
  for a in(-1,1):
    for b in(-1,1): lathe3(m,(x+a*(SZ/2+.17),PY+b*(SZ/2+.17),F+.25),[(.12,0),(.11,.05),(0,.08)],[hexc(GOLD)]*3,12,IRON)
  hood(m,(x,PY+SZ/2+.86,F+.02),SZ+1.0,.95,r); box(m,(x,Y2+.05,z+.72),(2.2,.09,1.1),hexc(0x99a5ae),STONE,bev=.04,snow=.25) if 0 else None
  # 下锁：石板搭的矮洞
  x0,x1,z0,z1=-8.6,-6.4,-75.,-73.; cx=(x0+x1)/2; cz=(z0+z1)/2; LOW=1.14
  for s,xx in((-1,x0),(1,x1)):
    for k in range(3): box(m,(xx+s*.02,Y2+LOW/2-.02,z0+(k+.5)*(z1-z0)/3),(.30,LOW,(z1-z0)/3-.02),hexc(STN)*(1+r.normal()*.07),STONE,rotm(0,0,s*-.02),bev=.05,jit=.012,rng=r,snow=.2)
    g=ROCKS[3]; t=(xx+s*.42,Y2+.18,z1-.5); q=(.34,.36,.6); add_org(m,g,hexc(STN),ROCK,.4,rotm(0,s,0),t,q); snowcap(m,g,.10,.45,rotm(0,s,0),t,q)
  for k in range(2): box(m,(cx+r.normal()*.03,Y2+LOW+.17,z0+(k+.5)*(z1-z0)/2),(x1-x0+.62,.34,(z1-z0)/2-.02),hexc(0x87939d)*(1+r.normal()*.05),STONE,rotm(0,r.normal()*.03,0),bev=.09,jit=.02,rng=r,snow=.4)
  pillow(m,x1-x0+.5,z1-z0-.02,.30,c=(cx,Y2+LOW+.33,cz),seed=8,nu=16,nv=14,lip=.03,droop=.10); icicles(m,(x0+.1,Y2+LOW+.02,z1+.02),(x1-.1,Y2+LOW+.02,z1+.02),8,r,.05,.16,.022)
  box(m,(LOCK_D[0],Y2+.6,-74.95),(.98,.98,.12),hexc(0x55616a),IRON,bev=.03); lathe3(m,(LOCK_D[0],Y2+.6,-74.90),[(.40,0),(.40,.05),(.33,.075),(.30,.04),(0,.04)],[hexc(GOLD),hexc(GOLD),hexc(GOLD),hexc(0x39444c),hexc(0x39444c)],22,IRON)
  # 石耳朵：能听见水声的喇叭口（甲溯听石头）
  ex,ez=EAR; box(m,(11.9,Y2+3.45,-74.9),(.86,.70,.34),hexc(0x99a5ae),STONE,bev=.06,snow=.4); lathe3(m,(11.9,Y2+3.55,-74.72),[(.30,0),(.30,.06),(.22,.09),(.20,.02),(0,.0)],[c*1.2,c*1.25,c*1.25,c*.6,c*.3],16,STONE); lathe3(m,(ex+.0,Y2+1.05,-74.96),[(.42,0),(.42,.07),(.34,.12),(.24,.05),(.0,-.10)],[c*1.2,c*1.25,c*1.1,c*.35,c*.02],22,STONE)
  # 渗水的墙角：冰挂、冰面
  sx,sz=SEEP
  for i in range(9): h=.5+.6*r.random(); xx=sx-1.0+i*.24; lathe(m,[(.13,-.05),(.10,h*.35),(.055,h*.75),(.012,h)],hexc(0xbfe2f2)*(.95+.1*r.random()),ICE,7,(xx,Y2,sz-.95+r.normal()*.08),wob=.1,rng=r)
  for i in range(12): L=.8+1.7*r.random(); xx=sx-1.2+i*.22; lathe(m,[(.02,-L),(.07,-L*.7),(.10,-L*.25),(.09,0)],hexc(0xc6e6f5)*(.95+.1*r.random()),ICE,7,(xx,Y2+3.0+r.normal()*.12,-74.97+r.random()*.05))
  th=np.arange(25)*2*np.pi/24; f=noise2(8); P=np.stack([np.stack([k*(1+.14*f(np.sin(th),np.cos(th)))*np.sin(th)*1.05+sx,np.full(25,Y2+h),k*(1+.14*f(np.sin(th),np.cos(th)))*np.cos(th)*.66+sz-.1],-1) for k,h in((.01,.028),(.5,.028),(.92,.024),(1.04,-.02))]); P[:,-1]=P[:,0]; grid(m,P,hexc(0xb4dbef),ICE,None,.05,True)
def hood(m,p,w,d,r):
  """墙上的小披檐：红木板、白边、厚雪、两根斜撑"""
  x,y,z=p; R=rotm(.42,0,0); n=round(w/.24)
  for i in range(n): box(m,(x-w/2+(i+.5)*w/n,y,z+d/2),(w/n-.012,.05,d*1.12),hexc(RED)*(1+r.normal()*.06),PAINT,R,bev=.012,grain=2)
  q=V(x,y,z+d/2); box(m,q+R@V(0,-.02,d*.56),(w+.06,.13,.05),wh,PAINT,R,bev=.014); pillow(m,w-.02,d*1.06,.22,R,q+R@V(0,.03,-.02),seed=int(abs(x)),nu=18,nv=9,lip=.05,droop=.08); icicles(m,q+R@V(-w/2,-.09,d*.57),q+R@V(w/2,-.09,d*.57),int(w*4),r,.07,.26)
  for s in(-1,1): box(m,(x+s*(w/2-.14),y-.30,z+.34),(.08,.95,.08),hexc(DARK),WOOD,rotm(.80,0,0),bev=.014); box(m,(x+s*(w/2-.14),y-.22,z+.05),(.09,.95,.09),hexc(DARK),WOOD,bev=.014)
# ---------- 石巨人 ----------
def _bould(seed,size,tris=760): return rock_mesh(seed,size,tris,.03,11,.17,5)
def onto(K,B):
  """把一片刻纹（在 z=0 平面上）贴到 B 朝 +z 的表面"""
  from mathutils.bvhtree import BVHTree; P,N,U,C,L,S,F=B.arrays(); T=BVHTree.FromPolygons(P.tolist(),F.tolist()); o=Mesh(); p,n,u,c,l,s,f=K.arrays(); q=p.copy()
  for i,v in enumerate(p): h=T.ray_cast((v[0],v[1],5.),(0,0,-1))[0]; q[i,2]=(h[2] if h else 0)+v[2]+.018
  return o.add(q,n,u,f,c,l,0.)
def fuse(M,vox,tris,sm=3):
  """把一堆石头融成一整块再减面"""
  P,N,U,C,L,S,F=M.arrays(); o=bl_from(P,F); mod(o,'REMESH',mode='VOXEL',voxel_size=vox,use_smooth_shade=True); mod(o,'SMOOTH',factor=.5,iterations=sm); p,n,f=bl_eval(o); import bpy; bpy.data.objects.remove(o); o=bl_from(p,f); mod(o,'DECIMATE',ratio=min(1,tris/len(f))); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); q=bl_eval(o); bpy.data.objects.remove(o); return q
def gsap():
  """石巨人肩上的小雪松：单独一件（镂空的针叶材质）"""
  m=Mesh(); sp=spruce(7,1.05,0,1.1,.8,.03,.1,5,.6); m.join(sp,rotm(.10,0,-.22),(-1.10,2.92,-.12)); m.ao=sp.ao; return m
def giant():
  """三块：身子、头、手臂（各自的原点和灰盒里的组一样）"""
  st,dk,mo=hexc(0xc3cbc4),hexc(0xadb7b0),hexc(0x86a062); f=noise3(91,3)
  def put(m,g,R,t,c,sn=.5,moss=.0,cap=None):
    def col(P,N): 
      a=ss(.15,.65,N[:,1]+.45*f(P*1.9)-.25)*moss; b=c*(1+.10*f(P*2.6))[:,None]*(.82+.18*ss(-.7,.4,N[:,1]))[:,None]; return b*(1-a[:,None])+mo*(1+.18*f(P*5))[:,None]*a[:,None]
    add_org(m,g,col,BOULD,sn if cap else .10,R,t,1.); cap and snowcap(m,g,cap,.52,R,t,1.,seed=int(abs(t[0]*7+t[1]*3)))
  B=Mesh(); R_=Mesh(); caps=[]
  put(R_,rock_mesh(101,(1.16,1.52,.98),1300,.05,17,.09,5),None,(0,1.62,-.02),st,moss=.30); put(R_,rock_mesh(102,(1.12,.62,.86),800,.04,14,.09,5),rotm(-.05,.3,0),(0,2.56,-.18),st*1.04,moss=.45)
  for i,(x,yy,zz,k) in enumerate(((-.62,.98,.58,.42),(.66,1.05,.55,.40),(-.30,.62,.80,.34),(.34,.60,.80,.36),(-.02,.78,.74,.36),(-1.0,1.15,.10,.40),(1.0,1.2,.05,.42))): put(R_,_bould(150+i,(k,k*.8,k*.7),200),rotm(0,i,0),(x,yy,zz),(st if i%2 else dk)*1.05,moss=.5)
  for s in(-1,1):
    put(R_,_bould(104,(.52,.50,.92),640),rotm(-.18,s*-.05,0),(s*.74,.50,.92),dk*1.05,moss=.5,cap=None); put(R_,_bould(105,(.45,.40,.52),520),rotm(0,s*.3,0),(s*.76,.34,1.72),st*.98,moss=.2); [put(R_,_bould(106+i,(.17,.17,.22),120),rotm(0,i,0),(s*.78+(i-1)*.27,.18,2.20),dk) for i in range(3)]
    put(R_,_bould(107,(.56,.50,.56),640),rotm(0,s*.5,s*.2),(s*1.05,2.56,0),st*1.02,moss=.5)
  g=fuse(R_,.055,9000); fb=noise3(96,4)
  def cb(P,N): a=ss(.20,.72,N[:,1]+.50*f(P*1.7)-.15+.25*ss(1.2,.3,P[:,1])); q=st*(1+.12*fb(P*2.2))[:,None]*(.78+.22*ss(-.7,.4,N[:,1]))[:,None]; return q*(1-a[:,None]*.85)+mo*(1+.18*f(P*5))[:,None]*a[:,None]*.85
  add_org(B,g,cb,BOULD,lambda P,N:.30*ss(1.9,2.4,P[:,1]))
  K=Mesh(); [box(K,(math.cos(a_)*.92*.8*t_,1.62+math.sin(a_)*.92*.8*t_,.012),(.155,.05,.032),hexc(0x4f9cc4),STONE,rotm(0,0,a_),bev=.01) for a_ in np.arange(3)*np.pi/3 for t_ in(-.4,-.2,0,.2,.4)]; runes(K,(0,1.62,0),np.eye(3),.92,.92,3,0x4f9cc4); [box(K,(np.cos(k*np.pi/6)*.54,1.62+np.sin(k*np.pi/6)*.54,0),(.17,.045,.03),hexc(0x4f9cc4),STONE,rotm(0,0,k*np.pi/6+np.pi/2),bev=.012) for k in range(12)]; B.join(onto(K,B))
  [B.join(tuft(i),rotm(0,0,0),(x,yy,zz),.9) for i,(x,yy,zz) in enumerate(((.86,2.95,.22),(.30,2.88,.42),(-.4,2.95,-.1)))]
  H=Mesh(); R_=Mesh(); put(R_,_bould(111,(.66,.60,.60),900),None,(0,.32,0),st*1.05); put(R_,_bould(112,(.70,.30,.62),520),rotm(0,.4,0),(0,.70,-.04),st); put(R_,_bould(113,(.17,.24,.20),260),rotm(.15,0,0),(0,.24,.62),st); put(R_,_bould(114,(.40,.20,.24),320),rotm(.1,0,0),(0,-.06,.44),st)
  for s in(-1,1): put(R_,_bould(116,(.20,.16,.14),200),None,(s*.36,.14,.44),st); put(R_,_bould(117,(.12,.20,.18),160),rotm(0,0,s*-.2),(s*.66,.30,-.02),st); put(R_,_bould(115,(.25,.095,.16),220),rotm(.25,0,-s*.26),(s*.27,.615,.52),st)
  g=fuse(R_,.032,4200,2); add_org(H,g,lambda P,N:st*1.06*(1+.10*f(P*3))[:,None]*(.80+.20*ss(-.7,.4,N[:,1]))[:,None]*(1-.55*(ss(.52,.58,P[:,1])*ss(.70,.64,P[:,1])*ss(.40,.50,P[:,2]))[:,None])+(mo-st)*(.75*ss(.54,.60,P[:,1])*ss(.72,.66,P[:,1])*ss(.42,.52,P[:,2]))[:,None],BOULD,.1); snowcap(H,g,.13,.62,seed=8)
  for s in(-1,1):
    lathe3(H,(s*.255,.41,.505),[(.135,-.03),(.135,.03),(.118,.055),(.07,.085),(0,.095)],[hexc(0x2c3a40)]*2+[hexc(0xf4f1e4)]*3,16,FINE); lathe3(H,(s*.245,.405,.580),[(.075,0),(.066,.022),(.0,.032)],[hexc(0x2a6d86),hexc(0x1d4b60),hexc(0x14262e)],14,FINE); lathe3(H,(s*.245+.026,.434,.607),[(.020,0),(0,.010)],[(1,1,1)]*2,8,FINE)
  t=np.linspace(-1,1,13); tube(H,np.stack([t*.24,.045-.05*(1-t**2)+0*t,.655-.05*t**2+0*t],-1),.017,hexc(0x3a474b),ROCK,5); 
  g=blobs([((0,-.20,.50),(.36,.17,.17)),((-.20,-.34,.50),(.17,.24,.14)),((.20,-.34,.50),(.17,.24,.14)),((0,-.46,.52),(.20,.36,.15)),((-.11,-.70,.48),(.10,.20,.09)),((.12,-.66,.48),(.10,.18,.09)),((-.38,.02,.36),(.12,.25,.14)),((.38,.02,.36),(.12,.25,.14))],.028,2,.22,lambda P,N:.030*noise3(6,4)(P*9)); add_org(H,g,lambda P,N:mo*(.80+.35*noise3(7,3)(P*7))[:,None]*(.75+.35*ss(-.9,.1,P[:,1]))[:,None],LEAF,.35)   # 苔藓胡子
  A=Mesh(); R_=Mesh(); put(R_,_bould(121,(.38,.66,.38),640),None,(.10,-.52,.06),st*1.02,moss=.35,cap=None); put(R_,_bould(122,(.37,.52,.37),560),rotm(-.2,0,0),(.16,-1.38,.22),dk*1.08,moss=.15); put(R_,_bould(123,(.44,.33,.34),480),None,(.16,-1.98,.36),st)
  for i in range(3): put(R_,_bould(124+i,(.12,.22,.13),140),rotm(-.35,0,(i-1)*.12),(.16+(i-1)*.24,-2.18,.52),dk*1.1)
  put(R_,_bould(127,(.12,.19,.12),140),rotm(-.2,0,.7),(-.22,-1.98,.44),dk*1.1)
  g=fuse(R_,.034,3000,2); add_org(A,g,lambda P,N:st*(1+.12*f(P*2.4))[:,None]*(.80+.20*ss(-.7,.4,N[:,1]))[:,None]+(mo-st)*(.6*ss(.35,.8,N[:,1]+.5*f(P*2)))[:,None],BOULD,.1); return B,H,A
# ---------- 驯鹿、雪橇 ----------
def deer():
  m=Mesh(); L=[((0,.98,-.05),(.27,.27,.56)),((0,1.02,.36),(.24,.28,.27)),((0,1.00,-.48),(.23,.25,.24)),((0,1.25,.62),(.155,.30,.18),rotm(.55,0,0)),((0,1.50,.80),(.135,.145,.17)),((0,1.44,1.00),(.095,.095,.17)),((0,1.42,1.14),(.082,.078,.07)),((0,1.06,.56),(.17,.26,.15)),((0,1.08,-.72),(.055,.09,.07))]
  for s in(-1,1): L+=[((s*.21,1.60,.72),(.10,.042,.035),rotm(0,s*-.3,s*.35)),((s*.16,.78,.36),(.095,.22,.11)),((s*.165,.80,-.44),(.115,.24,.15)),((s*.16,.50,.40),(.055,.20,.06)),((s*.165,.52,-.50),(.058,.20,.065)),((s*.16,.26,.40),(.045,.20,.05)),((s*.165,.26,-.47),(.047,.20,.052)),((s*.162,.09,.40),(.044,.10,.048)),((s*.162,.09,-.47),(.044,.10,.048))]
  g=blobs(L,.030,4,.20); br,wt,dk=hexc(0x8d6244),hexc(0xe9dcc6),hexc(0x4a3226)
  def col(P,N): x,y,z=P.T; c=np.broadcast_to(br,P.shape).copy(); f=noise3(5,3)(P*3); k=ss(-.05,.12,y-1.0+.05*f)*0; a=np.maximum(ss(.45,.60,z)*ss(1.42,1.28,y)*ss(.72,.9,y),ss(-.62,-.72,z)); a=np.maximum(a,ss(.84,.74,y+.04*f)*ss(.62,.72,y)*ss(.30,.2,np.abs(z))); c=c*(1-a[:,None])+wt*a[:,None]; b=ss(.52,.38,y); c=c*(1-b[:,None])+dk*b[:,None]; e=ss(1.05,1.12,z); c=c*(1-e[:,None])+wt*e[:,None]*.95; return c*(1+.10*f)[:,None]
  add_org(m,g,col,FINE,.0)
  for s in(-1,1):
    for z in(.40,-.47): lathe(m,[(.052,-.02),(.060,.02),(.056,.07),(.040,.13)],hexc(0x2f2520),FINE,9,(s*.162,.0,z))
    lathe(m,[(.002,-.026),(.024,-.012),(.026,.004),(.002,.026)],hexc(0x17110f),FINE,8,(s*.118,1.535,.885)); lathe(m,[(.001,-.007),(.008,0),(.001,.007)],(1,1,1),FINE,6,(s*.140,1.546,.895))
  lathe3(m,(0,1.435,1.195),[(.045,0),(.036,.022),(0,.028)],[hexc(0x2a1c18)]*3,10,FINE); antlers(m,(0,1.62,.72),1.05,hexc(0xe6d6b8),.2,FINE,.021,4)
  # 红毯子、挽具、铜铃
  t=np.linspace(-1.25,1.25,25); P=np.array([[V(np.sin(a)*(.300+.02*abs(a)),.995+np.cos(a)*.292-(.03 if abs(a)>1.1 else 0),z) for a in t] for z in np.linspace(-.36,.22,13)]); C=np.broadcast_to(hexc(0xb7352a),P.shape).copy(); C[:,[2,3,21,22]]=hexc(0xf0e6d4); C[[0,1,11,12]]=hexc(0xf0e6d4); grid(m,P,C,WOOL,np.stack(np.meshgrid(np.linspace(0,.6,13),np.linspace(0,.75,25),indexing='ij'),-1).reshape(-1,2)/SCALE[WOOL],0,flip=False)
  th=np.linspace(0,2*np.pi,21); tube(m,[(np.sin(a)*.225,1.13+np.cos(a)*.27,.52+np.cos(a)*-.10) for a in th],.028,hexc(0xb7352a),WOOL,7,0,False); lathe(m,[(.05,-.05),(.055,-.02),(.035,.025),(.012,.04)],hexc(GOLD),IRON,10,(0,.85,.655)); [lathe(m,[(.003,-.022),(.022,0),(.003,.022)],hexc(GOLD),IRON,8,(np.sin(a)*.245,1.13+np.cos(a)*.285,.52+np.cos(a)*-.10+.03)) for a in(2.2,2.6,3.68,4.08)]
  return m
def sled():
  """六个人的木雪橇：弯头滑板、红漆花边厢板、毯子、铃铛、灯（原点在地面，头朝 +z）"""
  m=Mesh(); r=rg(81); red=hexc(0xb23a2c)
  for s in(-1,1):
    t=np.linspace(0,1,16); run=np.array([(s*.47,.045,-1.35)]+[(s*.47,.045,z) for z in np.linspace(-1.1,1.15,6)]+[(s*.47,.045+.62*(1-math.cos(a))*.5*1.15,1.15+.55*math.sin(a)) for a in np.linspace(.3,2.75,9)]); 
    for a,b in zip(run[:-1],run[1:]): box(m,(a+b)/2+V(0,.0,0),(.075,.07,np.linalg.norm(b-a)+.03),hexc(0x6b7780),IRON,frame(b-a),bev=.014); box(m,(a+b)/2+frame(b-a)[:,1]*.055,(.085,.05,np.linalg.norm(b-a)+.03),red*1.05,PAINT,frame(b-a),bev=.012)
    for z in(-.95,-.25,.45,1.05): box(m,(s*.46,.20,z),(.06,.22,.08),hexc(RAW),WOOD,rotm(0,0,s*.10),bev=.012)
    # 弧形厢板
    z=np.linspace(-1.20,1.22,15); top=.66+.10*np.cos((z+1.2)/2.42*np.pi)+.05*np.sin(z*2.6); 
    for x,fl in((s*.585,s<0),(s*.545,s>0)): P=np.stack([np.stack([np.full(15,x)+s*.05*k,.30+(top-.30)*k,z],-1) for k in(0,.33,.66,1.)]); grid(m,P,red*(1.0 if (x*s)>.56 else .8),PAINT,np.stack([P[...,2],P[...,1]],-1).reshape(-1,2)/SCALE[PAINT],.1,flip=fl)
    tube(m,np.stack([np.full(15,s*.615),top+.01,z],-1),.030,wh,PAINT,7,.2)
    for i in range(7): zz=-1.0+i*.33; q=V(s*.612,.47,zz); [lathe4(m,q+V(0,.045*np.cos(a),.045*np.sin(a)),s,.024,wh) for a in np.arange(5)*2*np.pi/5]; lathe4(m,q+V(s*.004,0,0),s,.022,hexc(GOLD))
  for i in range(6): box(m,(-.45+i*.18,.32,.03),(.172,.045,2.46),hexc(RAW)*(1+r.normal()*.07),WOOD,bev=.01)
  for z,h in((-1.20,.86),(1.24,.52)): planks(m,(0,.30,z),1.10,h-.30,r,None if z<0 else None,.185,.05,0xb23a2c); tube(m,[(-.57,h+.02,z),(-.28,h+.07,z),(0,h+.09,z),(.28,h+.07,z),(.57,h+.02,z)],.032,wh,PAINT,7,.2)
  for i,z in enumerate((-.62,.10,.78)): box(m,(0,.40,z),(1.02,.10,.34),hexc(RAW)*.95,WOOD,bev=.02); f=noise2(i+3); A,B=np.meshgrid(np.linspace(-1,1,21),np.linspace(-1,1,6),indexing='ij'); P=np.stack([A*.50,.463+.03*(1-B**2)+.006*f(A*4,B*4)-.05*np.abs(B)**6,z+B*.20],-1); C=np.broadcast_to(hexc([0x3f6f9c,0xb7352a,0x3d7a62][i]),P.shape).copy(); C[[2,3,17,18]]=hexc(0xf0e6d4); grid(m,P,C,WOOL,np.stack([A*.5,B*.2],-1).reshape(-1,2)/SCALE[WOOL],0,flip=True)
  tube(m,[(-.47,.62,1.45),(-.2,.52,1.62),(0,.49,1.66),(.2,.52,1.62),(.47,.62,1.45)],.028,hexc(DARK),WOOD,7); [lathe(m,[(.045,-.05),(.05,-.02),(.03,.025),(.01,.04)],hexc(GOLD),IRON,9,(x,.44,1.66)) for x in(-.18,0,.18)]
  lantern(m,(.47,.80,1.24),k=.9); box(m,(.47,.67,1.24),(.05,.30,.05),hexc(DARK),WOOD,bev=.01); return m
def reins():
  """驯鹿和雪橇之间的两根辕木、一条缰绳（骑行时才出现；原点同雪橇）"""
  m=Mesh(); 
  for s in(-1,1): tube(m,[(s*.40,.50,1.50),(s*.40,.62,2.1),(s*.36,.92,2.75),(s*.31,1.02,3.15)],.030,hexc(DARK)*1.2,WOOD,7,.2); tube(m,[(s*.10,.98,1.10),(s*.16,.96,1.8),(s*.20,1.05,2.5),(s*.16,1.30,3.35)],.014,hexc(0xb7352a),WOOL,5,0,False)
  return m
def lathe4(m,p,s,q,c): th=np.arange(8)*2*np.pi/7; P=np.stack([np.stack([np.full(8,s*h),k*q*np.sin(th),k*q*np.cos(th)],-1) for k,h in((1,0),(.8,.012),(0.01,.015))])+V(*p); grid(m,P,c,PAINT,None,0,flip=s<0)
# ---------- 路上、平台边 ----------
def stake(m,x,z,r,h=1.35):
  """雪橇路边的红白标杆"""
  y=gy(x,z); R=rotm(r.normal()*.05,r.uniform(0,6),r.normal()*.05); T=lambda b:V(x,y,z)+R@V(0,b,0)
  for a,b,c in((-.3,h*.62,DARK),(h*.62,h*.82,None),(h*.82,h,RED)): tube(m,[T(a),T(b)],.042,hexc(c) if c else wh,PAINT,7,.1)
  lathe(m,[(.055,0),(.045,.05),(.005,.085)],(1,1,1),SNOW,7,T(h)); mound(m,(x,y-.02,z),.34,.15,int(abs(x*3+z)),10)
def drifts(m,P):
  from scipy.spatial import cKDTree; T_=cKDTree(np.concatenate([c[:,[0,2]] for c in ROAD]))
  for i,(x,y,z) in enumerate(P):
    if T_.query((x,z))[0]<3.6: continue                    # 雪橇镜头贴着走的地方不放雪包：太近，边和影子都露馅
    for a,b,q in((0,0,.82),(.62,.34,.62),(-.52,.48,.66)): mound(m,(x+a,y-.05,z+b),q*1.35,q*.30,i*3+int(q*10),14); Q_=m.P[-1]; w_=np.repeat([0,.1,.35,.7,.95,1,1],len(Q_)//7); Q_[:,1]+=(np.array([gy(u_,v_) for u_,v_ in Q_[:,[0,2]]])-(y-.05)-.02)*w_      # 雪包的边贴着坡，不悬出硬边
def broken(m):
  """断桥：只剩两根桩子、几块翘起来的板、一段垂下去的绳"""
  r=rg(85); ex,y,ez=ROAD[2][-1]
  for s in(-1,1): log(m,(ex+s*1.45,y-.6,ez-.2),(ex+s*1.45,y+1.25,ez-.2),.11,r,DARK,.4,True,9); t=np.linspace(0,1,9); tube(m,np.stack([np.full(9,ex+s*1.45)+s*.1*t,y+1.05-2.6*t**1.6,ez-.25-1.9*np.sin(t*1.5)],-1),.032,hexc(0xc9a56a),WOOL,6,.4)
  for i in range(6): box(m,(ex+r.normal()*.12,y+.06-.20*i+.02*i*i,ez-.5-i*.42),(2.6*r.uniform(.6,1.),.07,.32),hexc(RAW)*(1+r.normal()*.08),WOOD,rotm(.35*(i-1)*.4,r.normal()*.14,r.normal()*.16),bev=.015,snow=.5)
  box(m,(ex,y+.72,ez+.25),(1.9,.34,.06),hexc(RED),PAINT,rotm(0,0,.10),bev=.015,snow=.5); pillow(m,1.8,.10,.07,rotm(0,0,.10),(ex,y+.90,ez+.25),nu=14,nv=4,lip=.01)
def runestone(m,p,h,r,seed=0,plate=True):
  """立着的石碑"""
  x,y,z=p; g=rock_mesh(130+seed,(.62,1.0,.34),620,.02,13,.10,5); add_org(m,g,hexc(0x8a959e),ROCK,.3,rotm(0,.05,0),(x,y+h*.45,z),(1,h*.58,1)); snowcap(m,g,.12,.5,rotm(0,.05,0),(x,y+h*.45,z),(1,h*.58,1)); mound(m,(x,y-.02,z),.85,.22,seed,14)
  if plate: box(m,(x,y+h*.44,z+.36),(.74,.52,.07),hexc(0xc9d3da),STONE,rotm(-.06,0,0),bev=.03,snow=.3); [box(m,(x+(-.02 if k%2 else .02),y+h*.44+.15-k*.10,z+.405),(.52 if k<3 else .30,.028,.012),hexc(0x4d5962),STONE,rotm(-.06,0,0),bev=.004) for k in range(4)]
ICELAMP=[(-9.6,-88.0),(-11.6,-95.4),(-6.6,-102.2),(6.9,-102.0),(11.7,-94.8),(9.4,-87.6)]
def icelamp(m,x,y,z):
  """岸边的冰灯：冰碗里点着蜡烛"""
  P=[(.21,0,1.),(.265,.10,.95),(.275,.24,.62),(.25,.34,.42),(.20,.35,.60),(.10,.33,1.05),(.01,.34,1.15)]; th=np.arange(15)*2*np.pi/14; grid(m,np.stack([np.stack([x+a*np.sin(th),np.full(15,y+b),z+a*np.cos(th)],-1) for a,b,_ in P]),np.stack([np.broadcast_to(np.array([1.,.52+.10*c,.16+.12*c])*c,(15,3)) for *_,c in P]),EMIT,None,0,True,flip=True); [box(m,(x+.27*math.cos(a),y+.06,z+.27*math.sin(a)),(.09,.14,.09),hexc(0xb9e0f3),ICE,rotm(0,a,0),bev=.02) for a in np.arange(7)*.9]; LAMPS.append((x,y+.55,z,1.)); mound(m,(x,y,z),.5,.10,int(abs(x*3)))
def pool(m):
  """山顶水池：石头围边、冰沿、后面一道冻住的瀑布崖"""
  r=rg(87); cx,cz,A,B=0,-94.,12.5,10.75; y=Y2-.5
  for i in range(34):
    a=i*2*np.pi/34+r.normal()*.05; x,z=cx+np.sin(a)*(A+.25+r.normal()*.25),cz+np.cos(a)*(B+.25+r.normal()*.25)
    if z>-84.6 and abs(x)<3.4: continue
    k=r.uniform(.55,1.05); g=ROCKS[r.integers(5)]; R=rotm(0,r.uniform(0,6),0); t=(x,y+.10,z); q=(k,k*.62,k*.9); add_org(m,g,hexc(0x7f8a93)*(1+r.normal()*.07),ROCK,.5,R,t,q); snowcap(m,g,.15,.45,R,t,q,seed=i)
  th=np.arange(61)*2*np.pi/60; f=noise2(4); w=1+.055*f(np.sin(th)*2.4,np.cos(th)*2.4); P=np.stack([np.stack([cx+A*k*(1+(w-1)*(j<2)*2.2)*np.sin(th),np.full(61,y+h),cz+B*k*(1+(w-1)*(j<2)*2.2)*np.cos(th)],-1) for j,(k,h) in enumerate(((.86,.01),(.875,.05),(.95,.06),(1.03,.09)))]); P[:,-1]=P[:,0]; C=np.stack([np.broadcast_to(c,(61,3)) for c in(hexc(0x9fd3ee),hexc(0xd6eef9),hexc(0xf2f9fd),np.ones(3))]); grid(m,P,C,ICE,None,0,True)
  # 冻瀑布：四股，有宽有窄、有前有后，一级一级鼓出来，中间露出后面的崖石
  f=noise2(31,5); g3_=noise2(32,3)
  for q_,(xc,w_,zf,tp,ph) in enumerate(((-5.0,1.35,.15,5.7,.3),(-1.9,1.95,.95,7.1,1.7),(1.65,1.30,.25,6.9,2.9),(4.7,1.75,.70,5.9,4.4))):
    nx,ny=38,26; u=np.linspace(-1,1,nx); P=np.zeros((nx,ny,3)); C=np.zeros((nx,ny,3))
    for j in range(ny):
      v=j/(ny-1); wd=w_*(1.02+.42*(1-v)**2+.13*np.sin(v*7+ph)+.10*np.sin(v*17+ph*2)-.10*v); lv=(v*3.6+ph*.37+.10*g3_(u*1.1+ph,u*0+v)); fr=lv-np.floor(lv); tier=(1-fr)**1.5*np.minimum(1,fr*9); fl=.55*np.abs(np.sin(u*wd*2.6+ph+.5*np.sin(v*5)))**.7+.30*np.abs(np.sin(u*wd*5.9+ph*2))**.7; rd_=np.sqrt(np.clip(1-u**2,0,1)); x_=xc+u*wd+.16*f(u*2+ph,u*0+v*2.2); P[:,j]=np.stack([x_,y-.15+tp*v+.10*g3_(u*2,u*0+v*4),-106.9+zf+rd_*(.75+.75*(1-v)**2)+tier*.42*rd_+fl*.34*rd_*(1-.3*v)-1.5*np.maximum(0,v-.90)*10*(v-.90)*4],-1); C[:,j]=hexc(0x86c1e4)+(hexc(0xe9f7fd)-hexc(0x86c1e4))*np.clip(fl*.75+tier*.5-.15,0,1)[:,None]
    grid(m,P,C,ICE,np.stack([P[...,0],P[...,1]],-1).reshape(-1,2)/SCALE[ICE],.30,flip=False)
    for i in range(9): j_=r.integers(4,nx-4); lv=r.integers(1,4); v=np.clip((lv-ph*.37%1+.04)/3.6,.12,.92); L=r.uniform(.45,1.5); p_=P[j_,int(v*(ny-1))]; lathe(m,[(.01,-L),(.05,-L*.7),(.10,-L*.25),(.11,0),(.04,.10)],hexc(0xd3eefa)*(.92+.12*r.random()),ICE,7,p_+V(0,0,.16),.2)
  # 几股后面还有一层薄冰，把它们连在一起；上沿齐着崖口往外翻
  nx,ny=80,12; X=np.linspace(-6.9,6.9,nx); P=np.zeros((nx,ny,3)); C=np.zeros((nx,ny,3)); tp=5.7+1.3*np.cos(X/6.5*1.2)+.35*g3_(X*.7,X*0); fl=np.abs(np.sin(X*2.1+.4))**.7*.55+np.abs(np.sin(X*5.3))**.7*.25
  for j in range(ny): v=j/(ny-1); P[:,j]=np.stack([X+.10*f(X*.8,X*0+v*2),y-.15+tp*v,-106.75+.45*fl+.35*f(X*.5,X*0+v*1.2)+.9*(1-v)**2.5-.9*np.maximum(0,v-.88)**2*70],-1); C[:,j]=hexc(0x6fa9cf)+(hexc(0xb9def1)-hexc(0x6fa9cf))*np.clip(fl*1.1,0,1)[:,None]
  grid(m,P,C,ICE,np.stack([P[...,0],P[...,1]],-1).reshape(-1,2)/SCALE[ICE],.30,flip=False)
  for i in range(26): j_=r.integers(2,nx-2); v=r.uniform(.72,.97); L=r.uniform(.5,1.6); p_=P[j_,int(v*(ny-1))]; lathe(m,[(.01,-L),(.05,-L*.7),(.10,-L*.25),(.11,0),(.04,.10)],hexc(0xd3eefa)*(.92+.12*r.random()),ICE,6,p_+V(0,0,.12),.2)
  CL=[column(340+k) for k in range(5)]                      # 后面的崖：石柱一排排立着
  for i in range(19): x=-8.4+i*.94+r.normal()*.12; h=r.uniform(2.6,3.5); tp=6.3+1.3*math.cos(x/6.5*1.2)+r.normal()*.45; R=rotm(-.05,r.uniform(-.5,.5),r.normal()*.05); T=(x,y+tp-h,-108.3-.35*(i%2)); q=(r.uniform(.75,1.05),h,.9); g,sm=CL[i%5]; add_org(m,g,hexc((0x6f7b86,0x65717c,0x7a8690)[i%3])*(1+r.normal()*.05),ROCK,.15,R,T,q); snowcap(m,sm,.24,.5,R,T,q,seed=i)
  for i in range(20): x=-7.4+i*.78+r.normal()*.3; k=r.choice([.35,.6,1.1],p=[.4,.4,.2])*r.uniform(.8,1.2); g=ROCKS[r.integers(5)]; R=rotm(r.normal()*.2,r.uniform(0,6),r.normal()*.2); add_org(m,g,hexc([0xa9d8f0,0xc4e5f5,0xd8eff9][r.integers(3)]),ICE,.8,R,(x,y+.05,-104.7+r.normal()*.55),(k,k*.7,k*.8))
  for x,z in ICELAMP: icelamp(m,x,y+.16,z)
  for i in range(18): s=-1 if i%2 else 1; x=s*(7.2+i*.62+r.normal()*.4); h=r.uniform(1.6,3.2); g=ROCKS[3+i%2]; R=rotm(0,r.uniform(0,6),0); t=(x,y+h*.35+.4*(i%3),-105.6-r.uniform(-.8,2.2)); q=(h*.75,h*1.05,h*.7); add_org(m,g,hexc(0x76828c)*(1+r.normal()*.06),ROCK,.5,R,t,q); snowcap(m,g,.26,.45,R,t,q,seed=i)
  for i,(x,dy,dz,q) in enumerate(((-6.9,-.9,.7,(1.3,1.0,1.1)),(-3.1,.5,.2,(1.5,.95,1.2)),(.75,1.0,-.2,(1.1,.8,1.)),(3.7,.2,.4,(1.3,1.0,1.1)),(6.8,-1.3,.8,(1.5,1.2,1.2)))): g=ROCKS[3+i%2]; R=rotm(0,r.uniform(0,6),0); t=(x,y+6.0+1.3*math.cos(x/6.5*1.2)+dy*.6,-107.1+dz); add_org(m,g,hexc(0x76828c),ROCK,.5,R,t,q); snowcap(m,g,.30,.40,R,t,q,seed=i)      # 崖口只留几块大石头，嵌在石柱中间
  for s in(-1,1): post_stone(m,(s*3.0,Y2-.15,-82.6),1.5,r,w=.6); 
  for i in range(5): box(m,(-2.2+i*1.1,Y2-.03,-83.4),(1.07,.22,2.0),hexc(0x99a5ae)*(1+r.normal()*.05),STONE,bev=.05,jit=.012,rng=r,snow=.4)
