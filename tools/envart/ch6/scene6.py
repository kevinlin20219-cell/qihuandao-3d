"""把第六章所有零件摆进场景：静止的按地段分成几块，会动的单独成件，树石草是实例。供 bake6.py / pack6.py 使用。"""
from props_b import *
import props_a, props_b
from props_b import _T,_H,_X0,_Z0,_ST
R0=np.random.default_rng(66)
def put(m,o,t=(0,0,0),ry=0.,k=1.,R=None): return m.join(o,R if R is not None else rotm(0,ry,0),t,k)
def lamps_from(n,off=(0,0,0)):
  for i in range(n,len(props_a.LAMPS)): x,y,z,k=props_a.LAMPS[i]; props_a.LAMPS[i]=(x+off[0],y+off[1],z+off[2],k)
# ---------- 雪地上的三种脚印（谜题要用，压痕必须看得清先后）----------
PITS7=[(-13,34.5),(-10.7,31.5),(-8.3,28.5),(-5.75,26.05),(-4.,23.),(-2.,20.5),(0,18.)]
def tracks(m):
  """石巨人的大脚印：雪地真的陷下去，一圈软软的边"""
  blue=hexc(0xd3e2f1); f=noise2(9)
  for i,(x,z) in enumerate(PITS7):
    th=np.arange(37)*2*np.pi/36; gb=np.array([gy(x+1.62*math.sin(t),z+1.62*math.cos(t)) for t in th]); w=1+.045*f(np.sin(th)*1.3+i,np.cos(th)*1.3); w[-1]=w[0]; pr=[(.62,-.050),(.68,-.020),(.74,.012),(.84,.040),(.97,.038),(1.20,.018),(1.46,-.02)]
    P=np.stack([np.stack([x+k*w*np.sin(th),h+(.016*f(np.sin(th)*2,np.cos(th)*2+i) if h>.03 else 0*th)+gb*ss(.8,1.15,k),z+k*w*np.cos(th)],-1) for k,h in pr]); P[:,-1]=P[:,0]; C=np.stack([np.broadcast_to(blue*k if k<1 else np.ones(3),(37,3)) for k in(.90,.94,.98,1,1,1,1)]); Pq=P.copy(); Pq[...,1]=np.maximum(Pq[...,1],.05)+(np.array(pr)[:,0]>1)[:,None]*.05; grid(m,P,C,SNOW,P[...,[0,2]].reshape(-1,2)/SCALE[SNOW],0,True,flip=False,Q=Pq); Q=np.stack([np.stack([x+k*w*np.sin(th),np.full(37,h),z+k*w*np.cos(th)],-1) for k,h in((.02,-.052),(.42,-.050),(.66,-.040))]); Q[:,-1]=Q[:,0]; grid(m,Q,np.stack([np.broadcast_to(hexc(c),(37,3)) for c in(0x6fb4d8,0x82c0de,0xbfe0f0)]),ICE,Q[...,[0,2]].reshape(-1,2)/SCALE[ICE],np.array([.0,.0,.16])[:,None].repeat(37,1),True)
def decals():
  """贴在雪面上的压痕：[x,y,z,朝向,宽,长]；line 雪橇印、hoof 鹿蹄、boot 靴子、hare 兔子"""
  D={'line':[],'hoof':[],'boot':[],'hare':[]}; inpit=lambda x,z,q:any((x-u)**2+(z-v)**2<q*q for u,v in PITS7)
  a,b=V(-15.4,0,25),V(3.6,0,34.3); L=np.linalg.norm(b-a); d=(b-a)/L; s=np.cross(V(0,1,0),d); n=int(L/.6); ang=math.atan2(d[0],d[2])
  for o in(-.28,.28):
    for i in range(n): p=a+d*(i+.5)*L/n+s*o; inpit(p[0],p[2],1.16) or D['line'].append((p[0],gy(p[0],p[2])+.018,p[2],ang,.20*min(1,(i+.5)/9,(n-i-.5)/9,max(0,min(math.hypot(p[0]-u,p[2]-v) for u,v in PITS7)-1.1)/1.7),L/n))
  a,b=V(6,0,26.6),V(-8,0,21.6); d=nz(b-a); s=np.cross(V(0,1,0),d); ang=math.atan2(d[0],d[2]); H=[a+(b-a)*i/21+s*(.13 if i%2 else -.13) for i in range(22)]+[V(-4.05,0,22.95)]
  for p in H: q=min(math.hypot(p[0]-u,p[2]-v) for u,v in PITS7); y=-.030 if q<.60 else None if q<1.20 else gy(p[0],p[2])+.018; y is None or D['hoof'].append((p[0],y,p[2],ang,.21,.24))
  return D
def snowman(m,p,ry):
  M=Mesh(); ball=lambda y,R,sq,lo=-1.,hi=1.:lathe(M,[(R*math.sqrt(max(0,1-t*t)),y+R*sq*t) for t in np.linspace(lo,hi,11)],(1,1,1),SNOW,26); ball(.34,.47,.88,-.92,.86); ball(.80,.345,.86,-.8,.85); ball(1.14,.235,.92,-.8,1.)
  N=Mesh(); lathe(N,[(.034,0),(.022,.10),(.003,.22)],hexc(0xe0782a),FINE,7); M.join(N,rotm(math.pi/2,0,0),(0,1.14,.21)); [lathe(M,[(.003,-.022),(.022,0),(.003,.022)],hexc(0x23262a),FINE,7,q) for q in((-.075,1.21,.205),(.075,1.21,.205),(0,.86,.345),(0,.74,.342),(0,.36,.472))]
  tube(M,[(.21*np.sin(a),.985+.02*np.cos(a),.21*np.cos(a)) for a in np.linspace(0,6.283,17)],.045,hexc(0xb7352a),WOOL,7,0,False); box(M,(.095,.93,.275),(.10,.16,.035),hexc(0xb7352a),WOOL,rotm(-.62,.28,.05),bev=.012); box(M,(.11,.79,.345),(.10,.18,.032),hexc(0xb7352a),WOOL,rotm(.02,.28,.08),bev=.012); box(M,(.113,.715,.350),(.104,.035,.036),hexc(0xf0e6d4),WOOL,rotm(.02,.28,.08),bev=.008); lathe(M,[(.22,1.27),(.22,1.30),(.15,1.31),(.145,1.48),(.13,1.50),(.01,1.50)],hexc(0x33485a),WOOL,14); tube(M,[(.148*np.sin(a),1.335,.148*np.cos(a)) for a in np.linspace(0,6.283,13)],.016,hexc(0xb7352a),WOOL,5,0,False)
  for s in(-1,1): q=[V(s*.29,.80,0),V(s*.52,.98,.03),V(s*.70,1.16,.08)]; tube(M,q,[.018,.014,.008],hexc(0x6e4a38),WOOD,5,.4); tube(M,[q[1],V(s*.64,.98,.10)],[.010,.005],hexc(0x6e4a38),WOOD,4)
  put(m,M,p,ry)
def bench(m,x,z,ry,r):
  M=Mesh(); [log(M,(s*.55,0,0),(s*.55,.36,0),.13,r,RAW,.1,True,10) for s in(-1,1)]; box(M,(0,.42,0),(1.6,.09,.36),hexc(RAW),WOOD,bev=.025,snow=.2); pillow(M,1.05,.30,.12,c=(.2,.46,0),seed=5,nu=11,nv=6,lip=.02); put(m,M,(x,0,z),ry)
# ---------- 静止的部分 ----------
def statics():
  S={}; r=rg(500)
  m=S['camp']=Mesh(); cabin(m); mill(m); snowman(m,(-2.6,0,46.9),.5) ; put(m,rowan(3),(-10.2,0,46.6)); put(m,rowan(8,3.4),(10.1,0,47.6),1.); put(m,rowan(12,3.0),(-9.9,0,38.0),2.); bench(m,4.3,48.7,math.pi+.25,r)
  for x,z in((6.3,47.6),(-1.9,37.2),(1.9,37.2),(-10.6,43.6),(-10.6,47.4)): lantern(m,(x,gy(x,z),z),r,1.75,k=1.15)
  for x,z,q in((-1.0,49.4,1),(6.6,49.3,2),(10.3,41.2,3),(-9.9,40.2,4),(9.9,37.0,5)): put(m,bush(q),(x,gy(x,z),z),q)
  for i,(x,z,q) in enumerate(((5.4,46.2,.34),(6.1,46.5,.22),(10.4,45.2,.5),(-10.3,36.9,.45),(10.2,36.9,.42))): g=ROCKS[i]; t=(x,gy(x,z)+q*.18,z); add_org(m,g,hexc(0x7e8790),ROCK,.55,rotm(0,i,0),t,q); snowcap(m,g,.10,.45,rotm(0,i,0),t,q,seed=i); collar(m,(g[0]*np.asarray(q))@rotm(0,i,0).T+V(*t),i,.10,.60,gy,(x,z))
  m=S['snow']=Mesh(); pipe_burst(m); jars_table(m); waterhouse(m); mould_table(m); shed(m); tracks(m)
  for x,z in((-2.9,17.2),(2.9,17.2),(5.4,24.4),(-6.2,20.2),(14.6,26.0),(-14.8,33.0)): lantern(m,(x,gy(x,z),z),r,1.75,k=1.15)
  for i,(x,z,q) in enumerate(((14.9,18.0,.75),(14.2,17.0,.42),(-15.0,17.6,.7),(-14.0,16.9,.4),(15.0,33.8,.62),(-15.2,28.8,.55),(15.2,21.4,.5),(5.0,17.0,.34),(-5.1,16.9,.40),(13.9,34.9,.40))): g=ROCKS[i%5]; t=(x,gy(x,z)+q*.18,z); add_org(m,g,hexc(0x7e8790),ROCK,.55,rotm(0,i,0),t,q); snowcap(m,g,.12,.45,rotm(0,i,0),t,q,seed=i); collar(m,(g[0]*np.asarray(q))@rotm(0,i,0).T+V(*t),i,.10,.60,gy,(x,z))
  for i,(x,z) in enumerate(((-14.6,20.2),(14.4,30.6),(4.3,17.2),(-13.6,35.0),(9.6,34.6),(-6.6,17.0),(16.05,17.95))): put(m,bush(20+i),(x,gy(x,z),z),i)
  put(m,tuft(5),(14.15,gy(14.15,18.75)-.02,18.75),0)
  m=S['court']=Mesh(); court(m); ramp(m,16,11,0,Y1,1)
  m=S['towers']=Mesh(); legs=aqueduct(m); dais(m); ramp(m,-20,-25,Y1,Y2,2)
  for i,(x,z) in enumerate(((-15,-9),(4.5,-14.8),(15,-9))): n=len(props_a.LAMPS); put(m,tower(i),(x,Y1,z)); lamps_from(n,(x,Y1,z))
  for (x,z) in((-12.9,-7.2),(2.3,-13.),(12.6,-7.4)): lectern(m,x,z,Y1,r)
  foxhole(m)
  for x,z in((-6.3,-3.1),(6.3,-3.1),(-9.4,-14.6),(10.6,-15.2),(-3.3,-18.8),(3.3,-18.8),(-18.6,-4.2),(18.6,-3.6)): lantern(m,(x,gy(x,z),z),r,1.75,k=1.15)
  for i,(x,z,q) in enumerate(((-18.8,-17.9,.9),(-17.6,-18.7,.5),(18.8,-17.6,.85),(17.5,-18.8,.5),(-18.9,-1.5,.6),(18.7,-1.3,.6),(-7.6,-18.6,.55))): g=ROCKS[i%5]; t=(x,gy(x,z)+q*.18,z); add_org(m,g,hexc(0x7e8790),ROCK,.55,rotm(0,i,0),t,q); snowcap(m,g,.12,.45,rotm(0,i,0),t,q,seed=i); collar(m,(g[0]*np.asarray(q))@rotm(0,i,0).T+V(*t),i,.10,.60,gy,(x,z))
  for i,(x,z) in enumerate(((-19,-12.4),(19,-13),(-11.6,-18.8),(12.8,-1.2),(-12.4,-1.4),(7.4,-1.4))): put(m,bush(40+i),(x,gy(x,z),z),i)
  m=S['bridge']=Mesh(); bridge(m)
  m=S['cliff']=Mesh(); cliffs(m)
  m=S['gate']=Mesh(); gatewall(m); locks(m); runestone(m,(10.5,Y2,-60.5),1.62,r)
  for x,z in((-3.6,-58.6),(3.6,-58.6),(-11.6,-66.5),(11.6,-67.5),(-11.4,-58.4)): post_stone(m,(x,gy(x,z)-.1,z),1.25,r)
  for i,(x,z,q) in enumerate(((-11.8,-73.4,.8),(-10.7,-74.0,.45),(11.9,-73.6,.75),(12.0,-58.6,.6),(-11.9,-70.,.42),(12.1,-64.2,.5))): g=ROCKS[i%5]; t=(x,gy(x,z)+q*.18,z); add_org(m,g,hexc(0x7e8790),ROCK,.55,rotm(0,i,0),t,q); snowcap(m,g,.12,.45,rotm(0,i,0),t,q,seed=i); collar(m,(g[0]*np.asarray(q))@rotm(0,i,0).T+V(*t),i,.10,.60,gy,(x,z))
  m=S['pool']=Mesh(); pool(m)
  m=S['way']=Mesh(); broken(m); D=DRIFT; drifts(m,D)
  c=ROAD[0]; 
  for i in range(6,len(c)-8,9): d=nz(c[i+1]-c[i]); s=V(d[2],0,-d[0]); [stake(m,c[i][0]+s[0]*q*2.35,c[i][2]+s[2]*q*2.35,r) for q in(-1,1) if (i//9)%2==(q>0)]
  return S,legs
def foxhole(m):
  """狐狸塔前的矮木洞：原木框、草皮和雪的圆顶（顶只有 1.14 米高）"""
  r=rg(77); x0,x1,z0,z1=13.9,16.1,-7.5,-5.7; cx=(x0+x1)/2; y=Y1; LOW=1.14
  for s,x in((-1,x0),(1,x1)): 
    for k in range(6): z=z0+(k+.5)*(z1-z0)/6; log(m,(x,y-.1,z),(x,y+LOW,z),.145,r,RAW,.1,False,9)
    pillow(m,.85,z1-z0+.05,.70,c=(x+s*.58,y-.10,(z0+z1)/2-.05),seed=7+s,nu=10,nv=12,lip=.02,pw=2.4)
  for k in range(8): z=z0+(k+.5)*(z1-z0)/8; log(m,(x0-.32,y+LOW+.13,z),(x1+.32,y+LOW+.13,z),.125,r,DARK,.2,True,9)
  pillow(m,x1-x0+.74,z1-z0+.16,.42,c=(cx,y+LOW+.30,(z0+z1)/2),seed=17,nu=26,nv=22,lip=.10,droop=.20,pw=3.0,lump=.34); pillow(m,1.05,1.0,.30,c=(cx-.75,y+LOW+.62,(z0+z1)/2+.1),seed=23,nu=14,nv=14,lip=.05,pw=2.2,lump=.3); log(m,(x0-.32,y+LOW+.06,z1+.02),(x1+.32,y+LOW+.06,z1+.02),.12,r,DARK,.15,True,9); icicles(m,(x0+.2,y+LOW+.04,z1+.08),(x1-.2,y+LOW+.04,z1+.08),7,r,.05,.13,.02)
  box(m,(cx,y+LOW+.30,z1+.34),(.62,.42,.06),hexc(0x3f73a0),PAINT,bev=.02,snow=.5); [box(m,(cx+a_*.24,y+LOW+.45,z1+.20),(.04,.04,.30),hexc(DARK),WOOD,bev=.008) for a_ in(-1,1)]; H=head('fox'); put(m,H,(cx,y+LOW+.31,z1+.42),0,.42)
def _drift():
  """和 ch6_sled.ts 里的雪堆同一批位置"""
  c=ROAD[0]; l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); L=l[-1]; F_=[]
  for i in(3,6,9): p=V(SLED[i][0],SLED[i][2],SLED[i][1]); F_.append(l[np.argmin(np.linalg.norm(c-p,axis=1))])
  out=[]
  for d,u in((F_[0]*.55,-.75),(F_[0]*.86,.8),(F_[0]+13,.75),(F_[0]+21,-.8),(F_[1]+10,-.75),(F_[1]+19,.75)): p=V(*[np.interp(d,l,c[:,k]) for k in range(3)]); q=V(*[np.interp(d+.4,l,c[:,k]) for k in range(3)]); t=nz(q-p); s=V(t[2],0,-t[0]); e=p-s*u*1.75; out.append((e[0],e[1],e[2]))
  return out
DRIFT=_drift()
# ---------- 会动的零件：各自的原点和游戏里的组一样 ----------
def movers():
  M={}; m=M['gate_yard']=Mesh(); railfence(m,-11,11,0,0,rg(3)); M['gate_w1']=gate_pal(-2.5,2.5,1.75,1); M['gate_w2']=gate_pal(-2.5,2.5,1.75,2,BLUE,0x4f86b3); M['gate_court']=gate_pal(-.9,.9,1.5,3,RED,0xb8432f); M['gate_bridge']=gate_pal(-2.5,2.5,1.35,4)
  for k in('gate_w1','gate_w2'): H=Mesh(); lathe3(H,(0,0,0),[(.40,-.03),(.40,.04),(.33,.055),(.0,.055)],[hexc(RED),hexc(RED),wh,wh],20); [box(H,(0,0,.07),(.52,.06,.03),hexc(RED),PAINT,rotm(0,0,a*np.pi/3),bev=.01) for a in range(3)]; M[k].join(H,None,(0,1.0,.20))
  M['reins']=reins(); M['door']=door(); M['mill']=millwheel(); [M.__setitem__(f'valve{i}',valve(q,c)) for i,(q,c) in enumerate(((.36,0xc8402c),(.52,0xc8402c),(.27,0xc8402c)))]; M['pole']=flagpole()
  from giant6 import giant as giant_new; B,H,A=giant_new(); M['gsap']=gsap(); M['giantB'],M['giantH'],M['giantA']=B,H,A; M['sled']=sled(); from deer6 import deer as deer_new; M['deer']=deer_new(); from seed6 import seed,bud; M['seed']=seed(); M['bud']=bud(); from side6 import side_movers; M.update(side_movers()); M['tile']=tile()
  m=M['book']=Mesh(); box(m,(0,0,0),(.085,.40,.31),hexc(0x2c5f8c),WOOL,bev=.014); box(m,(-.004,0,.006),(.062,.375,.305),hexc(0xf3ead2),FINE,bev=.006); box(m,(.046,.04,0),(.012,.20,.17),hexc(0xf3ead2),PAINT,bev=.004); box(m,(.05,-.12,0),(.012,.03,.20),hexc(GOLD),IRON,bev=.003); box(m,(0,0,-.10),(.092,.41,.022),hexc(0xb7352a),WOOL,bev=.004)
  m=M['lever']=Mesh(); box(m,(0,.0,0),(.055,.72,.055),hexc(0x59646c),IRON,bev=.012); lathe(m,[(.01,.29),(.065,.32),(.075,.37),(.05,.43),(.008,.45)],(1,1,1),PAINT,12)      # 圆头的颜色在游戏里给
  m=M['flag']=Mesh(); tube(m,[(0,-.03,0),(0,.92,0)],.022,hexc(RAW),WOOD,7); lathe(m,[(.003,-.03),(.032,0),(.003,.03)],hexc(GOLD),IRON,7,(0,.94,0)); 
  for s in(-1,1): u=np.linspace(0,1,7); v=np.linspace(0,1,4); A_,B_=np.meshgrid(u,v,indexing='ij'); P=np.stack([.02+A_*.40,.87-B_*.27*(1-.35*A_)-.03*A_,.028*np.sin(A_*7)*A_+s*.003],-1); grid(m,P,hexc(0xd23a2a)*(1. if s>0 else .85),WOOL,np.stack([A_*.4,B_*.27],-1).reshape(-1,2)/SCALE[WOOL],0,N=None,flip=s>0)
  m=M['pinpole']=Mesh(); tube(m,[(0,-.21,0),(0,.23,0)],.015,hexc(RAW),WOOD,6); lathe(m,[(.045,-.21),(.03,-.18),(.012,-.17)],hexc(0x59646c),IRON,8)
  m=M['pinwheel']=Mesh(); cols=(1,1,1)
  for k in range(4):
    a=k*np.pi/2; e=lambda q:V(np.cos(a+q),np.sin(a+q),0); c0=V(0,0,.012); p1=e(0)*.185; p2=e(.80)*.150+V(0,0,.004); p3=e(.42)*.085+V(0,0,.055)
    for sd in(1,-1): P=np.array([[c0,p1],[p3*.6+c0*.4,p2],[c0+V(0,0,.02),p3+V(0,0,.01)]])+V(0,0,sd*.0015); grid(m,P,np.array([[.8,.8,.8],[1,1,1]])[None].repeat(3,0)*(1 if sd>0 else .8),FINE,None,0,flip=sd<0)
  lathe3(m,(0,0,.035),[(.022,0),(.018,.012),(0,.016)],[hexc(GOLD)]*3,8,IRON)
  m=M['sheet']=Mesh(); r=rg(4); A_,B_=np.meshgrid(np.linspace(-1,1,7),np.linspace(-1,1,6),indexing='ij'); P=np.stack([A_*.235,.012+.018*np.abs(A_)**3*(B_>0)+.010*np.abs(B_)**4,B_*.195],-1); grid(m,P,hexc(0xf6ecd2),FINE,None,0,flip=True); [box(m,(-.02+.0*k,.017,-.12+k*.052),(.34-.10*(k==4),.004,.010),hexc(0x6a5646),FINE,bev=.001) for k in range(5)]; box(m,(0,.02,-.175),(.13,.03,.035),hexc(0xb7352a),PAINT,bev=.008)
  m=M['cup']=Mesh(); lathe(m,[(.30,-.14),(.33,-.10),(.33,.02),(.29,.05),(.26,.03),(.26,-.02)],hexc(0x59646c),IRON,20)       # 下锁按钮的铁圈
  # 冻住的大冰疙瘩（上锁）、雪疙瘩（下锁门口、滚来滚去的雪球）
  m=M['iceshell']=Mesh(); r=rg(5)
  for i,(x,y,k) in enumerate(((0,.05,1.),(-.55,-.35,.62),(.58,-.30,.58),(-.42,.62,.52),(.50,.55,.55),(0,-.78,.60),(.02,.92,.42))): add_org(m,rock_mesh(140+i,(k*1.02,k*1.05,k*(1.1 if i else 1.25)),420,.0,14,.05,4),hexc([0x9fd0ec,0x86c0e6,0xb4dcf1][i%3]),ICE,.40,None,(x,y,.12*(i%3)))
  for i in range(9): x=-.9+i*.225; L=r.uniform(.30,.70)*(1-.4*abs(x)); lathe(m,[(.004,-L),(.05,-L*.45),(.085,0),(.05,.10)],hexc(0xb4dcf1),ICE,7,(x,-.72-.42*(1-abs(x)),.35))
  f=noise3(77,4); g=blobs([((0,0,0),1.)],.09,2,.30,lambda P,N:.050*f(P*2.6)+.018*f(P*7)); m=M['snowlump']=Mesh(); add_org(m,g,(1,1,1),SNOW)
  return M
# ---------- 树、石头、草 ----------
SPR=((11,5.6,1.02,1.,.07,.05,11,.55),(12,4.4,1.30,.85,.05,.08,9,.75),(13,6.8,.80,1.15,.08,.05,13,.45),(14,7.6,.64,1.45,.10,.06,15,.40),(15,6.2,1.12,1.,.13,.26,11,.55,.86))      # 五种雪松：种子、高、胖瘦、下弯、离地、歪、几层、雪、断尖 → 匀称／矮胖雪厚／瘦高／笔直垂枝／歪的断尖
SAPH=1.25                                                             # 小树苗单独长：五层，枝相对大，雪压得多
def natures():
  N={}
  for i,q in enumerate(SPR): [N.__setitem__(f'spruce{i}_{l}',spruce(q[0],q[1],l,*q[2:])) for l in(0,1,2,3)]
  for i,q in enumerate(((41,SAPH,1.25,.75,.02,.12,5,.8),(42,SAPH,.95,.95,.02,.10,6,.6))): [N.__setitem__(f'sapm{i}_{l}',spruce(q[0],q[1],l,*q[2:])) for l in(1,2,3)]
  for i in range(4):                                       # 岩壁上嵌着的石柱：半高 1，朝 +z
    for l in(0,1):
      m=N[f'col{i}'+('_1' if l else '')]=Mesh(); g,sm=column(360+i,(330,110)[l]); q=((.74,1.,.70),(.95,1.,.75),(.62,1.,.62),(1.15,.92,.80))[i]; add_org(m,g,hexc((0x75818c,0x687480,0x808b95,0x6e7a85)[i]),ROCK,.12,None,(0,0,0),q); snowcap(m,sm,.13,.55,None,(0,0,0),q,seed=i); P_=m.arrays()[0]; m.ao=np.clip(.42+.34*ss(-1.,.6,P_[:,1])+.30*ss(-.3,.6,P_[:,2]),0,1)
  N['wood']=wood(); N['birch0']=rowan(31,5.2,True); N['birch1']=rowan(33,4.6,True)
  for i in range(5): N[f'rock{i}']=rock(i); N[f'rock{i}_1']=rock(i,far=True)
  K=N['skirt']=Mesh(); mound(K,(0,-.05,0),1.36,.25,9,18); N['crag0']=crag(1); N['crag1']=crag(2); N['crag0_1']=crag(1,True); N['crag1_1']=crag(2,True); N['bush']=bush(5); N['tuft']=tuft(2); N['clod0']=clods(1); N['clod1']=clods(2); N['litter']=litter(4); N['hare']=prints(3); N['boot']=boots(1); return N
def seg(x,z,a,b,c,d): L=(c-a)**2+(d-b)**2; t=max(0,min(1,((x-a)*(c-a)+(z-b)*(d-b))/L)); return math.hypot(x-a-t*(c-a),z-b-t*(d-b))
def scatter():
  """树：木屋背后和两侧成林，往山上越来越稀；中间留出望见大门的口子"""
  d=_T['d']; rk=_T['rockm']; go=_T['go']; D=lambda M,x,z:float(M[int(np.clip((z-_Z0)/_ST,0,M.shape[0]-1)),int(np.clip((x-_X0)/_ST,0,M.shape[1]-1))]); r=np.random.default_rng(77); f=noise2(51,3); out={k:[] for k in('spruce0','spruce1','spruce2','birch0','birch1','rock0','rock1','rock2','rock3','rock4','crag0','crag1','bush','skirt','tuft','clod0','clod1','litter','hare','boot')}; T=[]
  def slope(x,z): return math.hypot(gy(x+.6,z)-gy(x-.6,z),gy(x,z+.6)-gy(x,z-.6))/1.2
  for j,(x,z,s) in enumerate(((-17.2,-101.,1.05),(-20.8,-104.6,1.3),(-15.6,-106.4,.8),(17.4,-101.4,1.1),(21.,-105.,1.3),(15.8,-107.,.85),(-19.4,-96.,.9),(19.6,-95.6,.9))): T.append((x,z,2.6*s)); out['spruce%d'%(j%3)].append((x,gy(x,z)-.06,z,j*1.7,s,1.))      # 水源池两边：给夜景一个框
  for _ in range(9000):
    x,z=r.uniform(-74,60),r.uniform(-128,66); q=D(d,x,z); y=gy(x,z)
    if q<2.0 or D(go,x,z)>.05 or y<-3.5 or y>15 or slope(x,z)>.95 or math.hypot(x/14.5,(z+93.5)/13)<1 or (abs(x)<13 and -117<z<-98) or any(seg(x,z,0,14,a_,-8.5)<2.9 for a_ in(-15,4.5,15)) or seg(x,z,-23.7,39.6,-15,-8.5)<2.4 or seg(x,z,-23.7,40.5,-27.6,29.)<6.8: continue
    if math.hypot(x+29.8,z-21)<5.5: continue
    dens=(.95 if z>30 else .62 if z>-25 else .42 if z>-60 else .30)*(1 if q<20 else .55)*np.clip(.55+1.1*f(x*.06,z*.06),0.05,1.3)
    if abs(x)<16 and 50<z<56: dens*=.35                      # 出生点背后别挡镜头
    if r.random()>dens: continue
    s=r.choice([r.uniform(.55,.8),r.uniform(.85,1.15),r.uniform(1.15,1.45)],p=[.28,.47,.25])*(1.08 if q>8 else 1); g=2.35*s*(1.0 if z>25 else 1.25)
    if any((a-x)**2+(b-z)**2<((g+c)*.5)**2*2.2 for a,b,c in T): continue
    T.append((x,z,g)); k='spruce%d'%r.integers(3) if r.random()<.90 else 'birch%d'%r.integers(2); out[k].append((x,y-.05,z,r.uniform(0,6.28),s,r.uniform(.84,1.12)))
    if len(T)>=330: break
  for k,(x,z) in enumerate(((-29.9,21.2),(-30.7,18.9),(-30.4,16.5))): out['spruce%d'%k].append((x,gy(x,z)-.03,z,k*1.,(.66,.98,.52)[k],1.))      # 断桥那边的三棵
  # 小树苗围着大树
  for x,z,g in T[:160]:
    if r.random()<.45: a=r.uniform(0,6.28); X,Z=x+np.sin(a)*1.9,z+np.cos(a)*1.9; (D(d,X,Z)>1.3 and D(go,X,Z)<.05) and out['spruce%d'%r.integers(3)].append((X,gy(X,Z)-.04,Z,r.uniform(0,6.28),r.uniform(.24,.42),1.05))
  n=0
  for _ in range(6000):
    x,z=r.uniform(-70,58),r.uniform(-125,64); q=D(d,x,z); y=gy(x,z)
    if q<.9 or y<-6: continue
    st=D(rk,x,z)
    if .38<slope(x,z)<1.0 and q>3 and r.random()<.10 and D(go,x,z)<.02 and not(abs(x)<14 and z<-82) and f(x*.05+3,z*.05)>.10 and all((a-x)**2+(b-z)**2>5 for a,b,_ in T) and seg(x,z,-23.7,39.6,-15,-8.5)>4.2 and all(seg(x,z,0,14,a_,-8.5)>3.6 for a_ in(-15,4.5,15)): s=r.choice([.7,1.1,2.1])*r.uniform(.85,1.15); out['crag%d'%r.integers(2)].append((x,y-.10*s,z,r.uniform(0,6.28),s,r.uniform(.88,1.08))); n+=1
    elif q<9 and r.random()<.11 and slope(x,z)<.7 and D(go,x,z)<.02 and all((a-x)**2+(b-z)**2>1.6 for a,b,_ in T): s=r.uniform(.22,.85)*(1 if q>2 else .6); out['rock%d'%r.integers(5)].append((x,y+s*.02,z,r.uniform(0,6.28),s,r.uniform(.88,1.10))); n+=1
    if n>230: break
  for _ in range(7000):
    x,z=r.uniform(-46,27),r.uniform(-80,58); q=D(d,x,z)
    if q>.12 and q<5 and D(go,x,z)<.05 and f(x*.35,z*.35)>.02-.12*(q<1.2): out['tuft'].append((x,gy(x,z)-.03,z,r.uniform(0,6.28),r.uniform(.8,1.5),r.uniform(.85,1.1)))
    if q>1.0 and q<6 and D(go,x,z)<.05 and r.random()<.03: out['bush'].append((x,gy(x,z)-.03,z,r.uniform(0,6.28),r.uniform(.8,1.3),1.))
    if len(out['tuft'])>680: break
  # 地上的小东西：雪块沿着路边和坡脚，枯枝松果在树底下，兔子脚印在没人走的地方
  for _ in range(9000):
    x,z=r.uniform(-44,27),r.uniform(-80,56); q=D(d,x,z)
    if D(go,x,z)<.03 and q<7 and not(abs(x)<5.8 and -.5<z<11.5) and not(abs(x)<2.8 and -57<z<-25) and D(_T['rockm'],x,z)<.2:
      e=np.exp(-abs(q-.35)/.8) if q>0 else .10
      if r.random()<e*.55 and q>.05: out['clod%d'%r.integers(2)].append((x,gy(x,z)+.002,z,r.uniform(0,6.28),r.uniform(.7,1.7),1.))
    if len(out['clod0'])+len(out['clod1'])>230: break
  n=0
  for _ in range(6000):
    x,z=r.uniform(-34,24),r.uniform(-78,52); q=D(d,x,z)
    if .1<q<2.2 and D(go,x,z)<.03 and f(x*.22+9,z*.22)>.28 and slope(x,z)<.6: s=r.choice([.16,.26,.42]); out['rock%d'%r.integers(5)].append((x,gy(x,z)-.02*s,z,r.uniform(0,6.28),s*r.uniform(.8,1.2),r.uniform(.9,1.1))); n+=1
    if n>70: break
  for x,z,g in T:
    for _ in range(2):
      if r.random()<.5: a=r.uniform(0,6.28); k=r.uniform(.5,1.5); X,Z=x+np.sin(a)*k,z+np.cos(a)*k; D(go,X,Z)<.03 and slope(X,Z)<.16 and out['litter'].append((X,gy(X,Z)+.004,Z,r.uniform(0,6.28),r.uniform(.8,1.3),1.))
  for i in range(5):
    for x,y,z,a,s,c in out['rock%d'%i]:
      if slope(x,z)<.05 and D(d,x,z)>0: out['skirt'].append((x,gy(x,z),z,a,s,1.))
  TR=[[(0,50),(.2,44),(0,37)],[(-.4,43.6),(-3.2,41.8)],[(0,35),(1.2,30),(.4,22),(0,16.5)],[(1.2,30),(4.4,29.0)],[(8.6,26.2),(12.9,24.2),(13,21.6)],[(5,26),(3.4,22.8)],[(.8,26),(-4.6,26.2),(-8.8,23.4)],[(2.2,-.6),(1.2,-3),(0,-6),(0,-19)],[(0,-6),(-6,-6.6),(-13.4,-6.6)],[(0,-9),(3,-11.8)],[(0,-6),(7,-5.6),(13.2,-5.2)],[(0,-58),(0,-68)],[(0,-66),(-4,-70.4),(-7.2,-71.6)],[(0,-66),(5,-70.2),(8.2,-72.2)],[(0,-68),(1.8,-73)],[(-11.6,-61),(-6,-62),(0,-63)]]
  for ps in TR:
    for (a,c),(e,g) in zip(ps,ps[1:]):
      L=math.hypot(e-a,g-c); ang=math.atan2(e-a,g-c)
      for k in range(max(1,int(L/1.25))):
        for w in(-1,1) if r.random()<.6 else(1,): t=(k+r.uniform(.1,.9))*1.25/L; o=r.normal()*.42; x,z=a+(e-a)*t+math.cos(ang)*o,c+(g-c)*t-math.sin(ang)*o; all((x-u)**2+(z-v)**2>2.6 for u,v in PITS7) and out['boot'].append((x,gy(x,z)+.018,z,ang+r.normal()*.14+(math.pi if r.random()<.3 else 0),r.uniform(.72,.94),1.))
  n=0
  for _ in range(3000):
    x,z=r.uniform(-40,26),r.uniform(-78,54); q=D(d,x,z)
    if 1.2<q<6 and D(go,x,z)<.03 and slope(x,z)<.30 and D(_T['rockm'],x,z)<.1 and all((a-x)**2+(b-z)**2>4 for a,b,_ in T): out['hare'].append((x,gy(x,z)+.018,z,r.uniform(0,6.28),1.,1.)); n+=1
    if n>44: break
  return out
