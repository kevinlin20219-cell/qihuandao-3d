"""驯鹿（用户 12-27 09:50：鹿角和头分开了、模型粗）：整只重雕。身体、脖子、头、腿一次融成一整块；鹿角从头骨上的角座里长出来；
耳朵、眼睛、嘴、蹄子、尾巴、鬃毛单独做；毯子、项圈、肚带、笼头都贴着身子量出来。原点在脚底，头朝 +z。预览：python3 deer6.py /tmp/d.jpg"""
from props_b import *
from giant6 import occl
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
T_ALL=[]
def aim(d): return frame(nz(V(*d)))                     # 把朝 +z 的零件转向 d
def deer():
  T_ALL.clear(); m=Mesh(); R=rotm; br,dk,cr,wt=hexc(0x94643f),hexc(0x4c3324),hexc(0xd9bd98),hexc(0xf1e7d6)
  T_ALL.append(m.tris())
  # ---- 身体、脖子、头、腿 ----
  L=[((0,1.03,-.06),(.262,.262,.50)),((0,1.03,.33),(.232,.285,.25)),((0,1.05,-.46),(.225,.240,.235)),((0,1.21,.26),(.13,.115,.24)),((0,1.17,-.46),(.13,.12,.18)),
     ((0,1.24,.50),(.155,.25,.19),R(.55,0,0)),((0,1.40,.63),(.135,.22,.165),R(.45,0,0)),((0,1.08,.50),(.165,.22,.15)),
     ((0,1.605,.80),(.165,.150,.180)),((0,1.565,.965),(.110,.094,.16),R(.22,0,0)),((0,1.505,1.080),(.110,.084,.095)),((0,1.460,1.00),(.082,.050,.130)),((0,1.70,.80),(.095,.070,.10))]
  for s in(-1,1):
    L+=[((s*.078,1.535,.89),(.088,.095,.125)),((s*.088,1.690,.885),(.060,.030,.060),R(0,s*.5,s*-.2)),((s*.075,1.735,.765),(.042,.055,.042)),((s*.045,1.505,1.115),(.064,.062,.060)),
        ((s*.150,.88,.37),(.100,.225,.140)),((s*.158,.64,.405),(.068,.170,.080)),((s*.160,.465,.412),(.056,.066,.060)),((s*.160,.31,.408),(.039,.16,.045)),((s*.160,.165,.415),(.049,.050,.054)),((s*.160,.105,.435),(.041,.055,.047)),
        ((s*.150,.90,-.44),(.120,.235,.185)),((s*.160,.655,-.500),(.072,.175,.095),R(.30,0,0)),((s*.162,.470,-.565),(.050,.075,.064)),((s*.162,.32,-.540),(.041,.165,.050),R(-.12,0,0)),((s*.162,.165,-.505),(.049,.050,.056)),((s*.162,.105,-.485),(.041,.055,.048))]
  f3=noise3(5,3); f4=noise3(9,4)
  def fur(P,N):                                         # 短毛：顺着身子往后往下的细沟
    x,y,z=P.T; leg=ss(.72,.55,y); face=ss(.92,1.05,z)*ss(1.3,1.4,y); return (.0055*f4(P*V(26,7,7))+.004*f3(P*5))*(1-.75*leg)*(1-.9*face)
  g=blobs(L,.017,5,.17,fur); Tb=BVHTree.FromPolygons(g[0].tolist(),g[2].tolist())
  def col(P,N):
    x,y,z=P.T; ax=np.abs(x); f=f3(P*3.); q=f4(P*V(30,8,8)); c=np.broadcast_to(br,P.shape).copy()
    def mix(k,b): nonlocal c; k=np.clip(k,0,1)[:,None]; c=c*(1-k)+b*k
    mix(ss(1.16,1.30,y+.03*f)*ss(.60,.45,z)*.45,dk)                                       # 背上深一条
    mix(ss(.90,.78,y+.03*f)*ss(.36,.24,np.abs(z+.02))*.85,cr)                               # 肚皮浅
    mix(ss(.40,.52,z+.04*f)*ss(1.40,1.22,y-.35*(z-.5))*ss(.74,.86,y),wt)                      # 前胸
    mix(ss(-.60,-.68,z+.02*f)*ss(.86,.96,y),wt)                                          # 屁股一块白
    mix(ss(.66,.50,y+.03*f),dk); mix(ss(.215,.185,y+.012*f)*.92,cr)                             # 腿深，脚踝一圈浅
    h=ss(1.36,1.42,y)*ss(.66,.74,z); mix(h*ss(.99,1.07,z+.02*f),wt); mix(h*ss(1.50,1.455,y+.01*f)*ss(.84,.92,z),wt)              # 嘴周围、下巴
    mix(h*ss(.055,.02,ax)*ss(1.60,1.64,y)*ss(.92,.86,z)*.35,dk)
    e=np.minimum(np.linalg.norm(P-V(.142,1.615,.915),axis=1),np.linalg.norm(P-V(-.142,1.615,.915),axis=1)); mix(ss(.098,.072,e)*.85,cr)       # 眼圈
    return c*(1+.07*f+.10*q)[:,None]*(.86+.14*ss(-.9,.3,N[:,1]))[:,None]
  add_org(m,g,col,FINE,0.); core=len(m.P[0])
  T_ALL.append(m.tris())
  # ---- 鬃毛：一撮一撮盖下来，融成一片 ----
  r=rg(907); W=[]
  def hit(o,d): h=Tb.ray_cast(V(*o).tolist(),nz(V(*d)).tolist(),3.); return None if h[0] is None else (np.array(h[0]),np.array(h[1]))
  for i,(cy,cz,w,n) in enumerate(((1.375,.60,.95,9),(1.295,.575,1.02,10),(1.21,.55,1.05,10),(1.125,.525,1.0,10),(1.04,.50,.90,9),(.965,.47,.66,6))):
    for k in range(n):
      a=(k+.5*(i%2)-(n-1)/2)/(n/2)*1.38*w; h=hit((math.sin(a)*.9,cy+r.normal()*.008,cz+math.cos(a)*.9),(-math.sin(a),0,-math.cos(a)))
      if h is None: continue
      p,nn=h; t=nz(V(nn[0]*.22,-1,.02+nn[2]*.12)); l=.088*r.uniform(.9,1.12); F_=frame(t,nn); q=.044*r.uniform(.9,1.1); W+=[(p+nn*.004,(q,.022,l*.70),F_),(p+nn*.013+t*l*.50,(q*.80,.017,l*.56),F_),(p+nn*.016+t*l*.86+F_[:,0]*r.normal()*.005,(q*.42,.011,l*.36),F_)]
  g=blobs(W,.0100,3,.11); add_org(m,g,lambda P,N:(wt*(.80+.22*ss(-.7,.5,N[:,1]))[:,None]+(cr-wt)*(.55*ss(.12,.24,np.abs(P[:,0])))[:,None])*(1+.10*f4(P*V(44,8,44)))[:,None],FINE,0.)
  # 脸颊、尾巴
  W=[((0,1.17,-.665),(.052,.060,.050)),((0,1.13,-.715),(.050,.075,.040)),((0,1.065,-.745),(.036,.065,.028)),((.022,1.02,-.745),(.016,.045,.014)),((-.018,1.01,-.752),(.016,.045,.014))]; g=blobs(W,.010,2,.20,lambda P,N:.004*f4(P*V(40,8,40))); add_org(m,g,lambda P,N:wt*(1-.45*ss(-.71,-.68,P[:,2])*ss(1.10,1.16,P[:,1]))[:,None]*(1+.08*f4(P*20))[:,None],FINE,0.)
  T_ALL.append(m.tris())
  # ---- 蹄子：两瓣，前面斜，后面两粒小趾 ----
  hf=hexc(0x3a2c26)
  for s in(-1,1):
    for z,xc in((.450,.160),(-.470,.162)):
      W=[]; 
      for e in(-1,1): W+=[((s*xc+e*.025,.034,z+.018),(.0265,.046,.058),R(0,e*-.10,0)),((s*xc+e*.023,.072,z-.004),(.024,.034,.042))]
      g=blobs(W,.0075,1,.18); g[0][:,1]=np.maximum(g[0][:,1],0.); add_org(m,g,lambda P,N:hf*(.80+.75*ss(.02,.10,P[:,1]))[:,None],FINE,0.)
      for e in(-1,1): g=blobs([((s*xc+e*.024,.118,z-.058),(.013,.021,.014))],.006,1,.25); add_org(m,g,hf,FINE,0.)
  T_ALL.append(m.tris())
  # ---- 耳朵：一片卷起来的叶子，里面浅粉 ----
  for s in(-1,1):
    d=nz(V(s*.93,.20,-.16)); up=nz(V(-.25*s,.55,.80)); up=nz(up-d*(up@d)); sd=np.cross(d,up); t=np.linspace(0,1,12); u=np.linspace(-1,1,7); w=.076*np.sin(np.pi*np.clip(t*.90+.10,0,1)**.80)**.75*(1-.0*t); w[-1]=.003
    def leaf(k,dz): return np.stack([V(s*.100,1.690,.738)+d*(.287*a)+sd*(w[i]*k)*u[:,None]+up[None]*((.42*w[i]*k*np.abs(u)**1.8+dz*(1-np.abs(u)**4)-.05*a*a))[:,None] for i,a in enumerate(t)])
    A=leaf(1.,-.016); B=leaf(.93,.002); ca=np.clip(br*(.92),0,1)+(dk-br)*ss(.75,1.,t)[:,None]*.6; CA=np.repeat(ca[:,None],7,1); CB=np.repeat((hexc(0xf6c3ab)*1.25*(1-ss(.72,1,t)[:,None])+cr*ss(.72,1,t)[:,None])[:,None],7,1)*(1-.35*(1-np.abs(u))[None,:,None]*(1-t)[:,None,None]); fl=s>0
    grid(m,A,CA,FINE,None,0,flip=not fl); grid(m,B,CB,FINE,None,0,flip=fl)
    T_=np.concatenate([A[:,0],A[::-1,-1]]); tube(m,T_,.0065,br*.95,FINE,5,0)
  T_ALL.append(m.tris())
  # ---- 鹿角：角座包着毛，主干先往后再往前弯，眉枝、二枝、背枝、顶上三叉；整副融成一体 ----
  for s in(-1,1):
    A=Mesh(); c=np.array([(.072,1.735,.765),(.090,1.800,.750),(.130,1.900,.705),(.190,2.010,.660),(.245,2.120,.650),(.275,2.225,.690),(.278,2.310,.750)]); c[:,0]*=s
    def spl(q,n): q=np.asarray(q,float); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); from scipy.interpolate import CubicSpline; return CubicSpline(l,q)(np.linspace(0,l[-1],n))
    b=spl(c,22); t=np.linspace(0,1,22); tube(A,b,.0285*(1-t)**.75+.0125,(1,1,1),FINE,10)
    def tine(k,pts,r0): 
      p0=b[k]; q=spl([p0]+[p0+V(s*x,y,z) for x,y,z in pts],10); tt=np.linspace(0,1,10); tube(A,q,r0*(1-tt*.72)*np.sqrt(np.clip(1.06-tt**6,0.04,1)),(1,1,1),FINE,8)
    tine(3,[(.004,.030,.060),(.010,.085,.125),(.004,.150,.150)],.0190); tine(3,[(-.020,.030,.055),(-.040,.050,.105)],.0120)
    tine(9,[(.030,.040,.055),(.050,.110,.105),(.045,.180,.115)],.0165); tine(12,[(.050,.030,-.045),(.085,.085,-.075)],.0130)
    tine(17,[(.050,.055,-.015),(.075,.130,-.015)],.0140); tine(21,[(.010,.055,.030),(-.005,.120,.045)],.0125); tine(20,[(-.035,.060,-.015),(-.055,.110,-.010)],.0115)
    g=fuse(A,.0072,1150,3); add_org(m,g,lambda P,N:(hexc(0x8d6a4c)*(1-ss(1.76,2.02,P[:,1]))[:,None]+hexc(0xe2cba6)*ss(1.76,2.02,P[:,1])[:,None])*(1+.10*f4(P*V(24,5,24))+.16*ss(2.1,2.4,P[:,1]))[:,None],FINE,0.)
    t_=np.linspace(0,2*np.pi,19); d_=nz(c[1]-c[0]); f_=frame(d_); tube(m,[V(*c[0])+d_*(.030+.003*math.sin(5*a))+f_[:,0]*.034*math.cos(a)+f_[:,1]*.034*math.sin(a) for a in t_],.0095,hexc(0xa07c58),FINE,6,0,False)          # 角根一圈
    b2=Mesh(); lathe(b2,[(.060,-.060),(.053,-.025),(.044,.005),(.036,.026),(.030,.034)],br*.95,FINE,16); m.join(b2,np.stack([f_[:,0],f_[:,2],-f_[:,1]],1),c[0])
  T_ALL.append(m.tris())
  # ---- 眼睛 ----
  for s in(-1,1):
    E=Mesh(); a=np.linspace(0,1.75,12); rr=.0545; pf=[(rr*math.sin(t),rr*math.cos(t)) for t in a[::-1]]; cc=[]
    for t in a[::-1]: cc.append(hexc(0x0c0807) if t<.50 else hexc(0x4a2411) if t<.80 else hexc(0x7a4320) if t<.98 else hexc(0x1b0f0a) if t<1.10 else hexc(0xe9e0d6))
    lathe3(E,(0,0,0),pf,cc,18,FINE)
    for (x,y,q) in((.017,.022,.0130),(-.015,-.016,.0060)): z=math.sqrt(rr*rr-x*x-y*y)+.0012; e2=Mesh(); lathe3(e2,(0,0,0),[(q,-.001),(q*.7,.0012),(0,.0018)],[(1.6,1.6,1.6)]*3,10,FINE); E.join(e2,aim((x*s*0+x,y,z)),(x,y,z))
    # 上眼皮、下眼皮、睫毛
    th=np.linspace(-1.75,1.75,17); 
    for up_,lo,hi,cl in((1,.93,1.62,br*.72),(-1,1.12,1.62,cr*.85)):
      ph=np.linspace(lo,hi,6); q=rr*1.10; P=np.array([[V(q*math.sin(b_)*math.sin(t*.9),up_*q*(math.cos(t*.9)*math.sin(b_))*.985,q*math.cos(b_)) for t in th] for b_ in ph]); P[0]*=.965; grid(E,P,cl,FINE,None,0,flip=up_<0)
    for i in range(3): t=s*(.62+.34*i); p=V(q*math.sin(.95)*math.sin(t*.9),q*math.sin(.95)*math.cos(t*.9),q*math.cos(.95)); o=nz(V(math.sin(t),math.cos(t)*.9,.45)); tube(E,[p-o*.004,p+o*.013,p+o*.022+V(0,.008,0)],[.0042,.0032,.0010],hexc(0x1a100c),FINE,5)
    m.join(E,aim((s*.76,.05,.66)),(s*.119,1.615,.890))
  T_ALL.append(m.tris())
  # ---- 鼻头、鼻孔、嘴 ----
  g=blobs([((0,1.547,1.152),(.056,.034,.030)),((-.030,1.540,1.148),(.030,.028,.028)),((.030,1.540,1.148),(.030,.028,.028)),((0,1.519,1.156),(.016,.026,.020))],.008,3,.25); ns=hexc(0x2b1a17); add_org(m,g,lambda P,N:ns*(1+1.3*ss(.4,.95,N[:,1]))[:,None],FINE,0.)
  Tn=BVHTree.FromPolygons(g[0].tolist(),g[2].tolist()); lathe3(m,(-.014,1.568,1.167),[(.010,-.002),(.006,.002),(0,.003)],[(1.1,1.1,1.1)]*3,9,FINE)
  for s in(-1,1): h=Tn.ray_cast([s*.031,1.538,1.5],[0,0,-1])[0]; e2=Mesh(); lathe3(e2,(0,0,0),[(.0115,-.004),(.0100,.0018),(0,.0005)],[hexc(0x070404)]*3,10,FINE); m.join(e2,aim((s*.45,-.1,1)),V(*h)+V(0,0,.001),V(1,.72,1))
  def skin(p,off): q,nn,_,_=Tb.find_nearest(V(*p).tolist()); return np.array(q)+np.array(nn)*off
  M_=[skin(p,.0015) for p in [(-.112,1.545,1.015),(-.113,1.517,1.035),(-.108,1.494,1.062),(-.088,1.474,1.105),(-.045,1.470,1.155),(0,1.480,1.17),(.045,1.470,1.155),(.088,1.474,1.105),(.108,1.494,1.062),(.113,1.517,1.035),(.112,1.545,1.015)]]; from scipy.interpolate import CubicSpline; M_=[skin(p,.0010) for p in CubicSpline(np.arange(11),np.array(M_))(np.linspace(0,10,31))]; tube(m,M_,.0050,hexc(0x4a2c24),FINE,4)
  T_ALL.append(m.tris())
  # ---- 挽具：都贴着身子 ----
  n0=len(m.arrays()[0]); P_,_,_,_,_,_,F_=m.arrays(); Ta=BVHTree.FromPolygons(P_.tolist(),F_.tolist()); red,gd,lt=hexc(0xb52f27),hexc(0xe0a83c),hexc(0x6e4128)
  def loop(c,e1,e2,n,off,T=Ta,rmax=.75,sm=2):
    a=np.arange(n)*2*np.pi/n; D=np.cos(a)[:,None]*nz(V(*e1))+np.sin(a)[:,None]*nz(V(*e2)); q=[]
    for d in D: h=T.ray_cast((V(*c)+d*rmax).tolist(),(-d).tolist(),rmax)[0]; q.append(np.linalg.norm(np.array(h)-V(*c)) if h else np.nan)
    q=np.array(q); q=np.where(np.isfinite(q),q,np.nanmean(q)); 
    for _ in range(sm): q=np.maximum(q,(np.roll(q,1)+q+np.roll(q,-1))/3) if _==0 else (np.roll(q,1)+2*q+np.roll(q,-1))/4+.001
    P=V(*c)+D*(q+off)[:,None]; return np.concatenate([P,P[:1]]),np.concatenate([D,D[:1]])
  def strap(P,D,w,th,cl,lay=WOOL,edge=None):            # 扁带子：圆角截面沿环走
    T_=nz(np.roll(P[:-1],-1,0)-np.roll(P[:-1],1,0)); T_=np.concatenate([T_,T_[:1]]); B=nz(np.cross(T_,D)); S_=[(-1,-.6),(-1,.5),(-.80,1),(-.62,1.02),(.62,1.02),(.80,1),(1,.5),(1,-.6)]; G=np.stack([P+B*(w/2*x)+D*(th*y) for x,y in S_],1); C=np.broadcast_to(cl,G.shape).copy(); 
    if edge is not None: C[:,[1,2,5,6]]=edge
    grid(m,G,C,lay,np.stack(np.broadcast_arrays(np.linspace(0,6,len(P))[:,None],np.linspace(0,.3,8)[None]),-1).reshape(-1,2),0,flip=True)
  # 毯子
  nz_,na=23,45; Z=np.linspace(-.345,.215,nz_); A_=np.linspace(-1.62,1.62,na); H=np.zeros((nz_,na))
  for i,z in enumerate(Z):
    for j,a in enumerate(A_): d=V(math.sin(a),math.cos(a),0); h=Ta.ray_cast((V(0,1.0,z)+d*.7).tolist(),(-d).tolist(),.7)[0]; H[i,j]=np.linalg.norm(np.array(h)-V(0,1.0,z)) if h else .25
  from scipy.ndimage import gaussian_filter,maximum_filter; H=gaussian_filter(maximum_filter(H,3),1.4)+.012; u=np.linspace(0,1,nz_)[:,None]; v=np.linspace(-1,1,na)[None]; ed=np.minimum(np.minimum(u,1-u)*.56,(1-np.abs(v))*.44); H=H+.012*ss(0,.03,ed)+.012*ss(.75,1,np.abs(v))*(.5+.5*np.sin(np.linspace(0,1,nz_)*17))[:,None]
  P=np.stack([np.sin(A_)[None]*H,1.0+np.cos(A_)[None]*H,np.repeat(Z[:,None],na,1)],-1); C=np.broadcast_to(red,P.shape).copy(); x=np.repeat(u*.56,na,1); y=np.repeat((1-np.abs(v))*.44,nz_,0); cw=hexc(0xf3e9d6); gr=hexc(0x2f6b52)
  C[ed<.026]=cw; J=np.minimum(np.arange(na),na-1-np.arange(na)); C[2:-2,J==4]=gd; C[2:-2,J==12]=gr
  from scipy.ndimage import map_coordinates
  def on(a,b,o=.004): i_,j_=np.asarray(a)*(nz_-1),np.asarray(b)*(na-1); q=np.stack([map_coordinates(P[...,k],[i_,j_],order=1) for k in range(3)],-1); d=q-np.stack([q[:,0]*0,q[:,1]*0+1.,q[:,2]],-1); return q+nz(d)*o
  def cord(a,b,c,r=.0052): t=np.linspace(0,1,len(a)); n=max(len(a),2 if abs(a[1]-a[0])<.05 else 6); T_=np.linspace(0,1,n); tube(m,on(np.interp(T_,t,a),np.interp(T_,t,b)),r,c,WOOL,3,0,False)
  for e in(0,1):
    zz=np.linspace(.09,.91,29); tr=2*np.abs((np.linspace(0,7,29)%1)-.5); b=.135+.085*tr; q=on(zz,b if not e else 1-b); tube(m,q,.0055,cw,WOOL,3,0,False)
    for k in range(7): a0=.09+(k+.5)*.82/7; b0=.205; lathe3_=Mesh(); lathe3(lathe3_,(0,0,0),[(.0095,-.002),(.008,.003),(0,.005)],[gd]*3,7,WOOL); q=on([a0],[b0 if not e else 1-b0],.002)[0]; m.join(lathe3_,aim(q-V(0,1.,q[2])),q)
    bc=.395 if not e else .605                           # 每边一朵雪花
    for k in range(3): a=k*np.pi/3; dx,dy=math.cos(a)*.165,math.sin(a)*.080; cord([.5-dx,.5+dx],[bc-dy,bc+dy],cw)
    for k in range(6):
      a=k*np.pi/3
      for g_ in(-.45,.45): cord([.5+math.cos(a)*.095,.5+math.cos(a)*.095+math.cos(a+g_*1.6)*.055],[bc+math.sin(a)*.046,bc+math.sin(a)*.046+math.sin(a+g_*1.6)*.0265],cw,.0042)
  grid(m,P,C,WOOL,np.stack([x,y],-1).reshape(-1,2)/SCALE[WOOL],0,flip=False)
  for s,j in((-1,0),(1,na-1)):                           # 流苏
    for i in range(0,nz_): p=P[i,j]; tube(m,[p+V(0,.008,0),p+V(s*.004,-.024,0),p+V(s*.006,-.054,r.normal()*.004)],[.0075,.0105,.0050],gd if i%2 else cw,WOOL,4,0,False)
  rim=np.concatenate([P[0],P[1:,-1],P[-1,::-1][1:],P[::-1,0][1:]]); tube(m,rim,.0095,cw,WOOL,5,0,False)
  q,D=loop((0,1.0,.285),(1,0,0),(0,1,0),40,.006); strap(q,D,.050,.008,lt,FINE,lt*.7); 
  ps=[q[np.argmax(q[:,0]*s-np.abs(q[:,1]-.98)*2)] for s in(-1,1)]
  rg_=[q[np.argmax(q[:,0]*s-np.abs(q[:,1]-1.10)*2)]*V(0,1,1)+V(s*.292,0,0) for s in(-1,1)]
  # 项圈：红绒布卷，缝线，铜铃
  e2=nz(V(0,.94,-.34)); q,D=loop((0,1.16,.475),(1,0,0),e2,44,.016,rmax=.6,sm=5); tube(m,q,.030,red,WOOL,9,0,False); ax=nz(np.cross(V(1,0,0),e2))
  for k in range(0,44,2): p=q[k]+D[k]*.029; T_=nz(q[k+1]-q[k]); tube(m,[p-ax*.014+T_*.004,p+D[k]*.003,p+ax*.014-T_*.004],.0040,cw,WOOL,3,0,False)
  def bell(p,k,d=(0,0,1)):
    b=Mesh(); lathe(b,[(.0,-.034),(.020,-.031),(.034,-.016),(.037,-.003),(.0395,0),(.037,.003),(.034,.016),(.020,.031),(.008,.036),(.009,.046),(.0,.050)],gd,IRON,11); g_=hexc(0x3a2208)
    for a in(0,1): t=np.linspace(-.95,.95,9); w=[(math.sin(x)*.0352,-math.cos(x)*.0345,0) for x in t]; w=[(x,y,0) if a==0 else (0,y,x) for x,y,_ in w]; tube(b,w,.0032,g_,FINE,4)
    m.join(b,aim(d)@R(0,.78,0),p,k)
  lowest=np.argmin(q[:,1]); bell(q[lowest]+D[lowest]*.020+V(0,-.052,.030),1.45)
  for k in(3,6,-3,-6): i=(lowest+k)%44; bell(q[i]+D[i]*.040+V(0,-.020,.012),.80,(D[i][0],0,1))
  for s,p in zip((-1,1),ps): t=np.linspace(0,2*np.pi,17); tube(m,[p+V(s*.016,math.sin(a)*.026,math.cos(a)*.026) for a in t],.0062,gd,IRON,6,0,False)
  for s,p in zip((-1,1),rg_): t=np.linspace(0,2*np.pi,17); tube(m,[p-V(s*.045,0,0),p-V(s*.022,0,0)],.009,gd,IRON,7); tube(m,[p+V(s*math.cos(a)*.024,math.sin(a)*.024,0) for a in t],.0060,gd,IRON,6,0,False)
  # 笼头：鼻带、颊带、绕到耳后
  q,D=loop((0,1.535,.985),(1,0,0),(0,.99,.10),26,.003,Tb,.4,2); strap(q,D,.026,.0055,red,FINE,red*.65); nb=q
  for s in(-1,1):
    a=nb[np.argmax(nb[:,0]*s-np.abs(nb[:,1]-1.540))]; W=[a,V(s*.165,1.528,.925),V(s*.185,1.535,.860),V(s*.185,1.600,.770),V(s*.160,1.665,.690),V(s*.09,1.72,.665),V(0,1.735,.655)]; W=CubicSpline(np.arange(7),np.array(W))(np.linspace(0,6,31)); X=[]; Nn=[]
    for p in W: h=Tb.find_nearest(p.tolist()); X.append(np.array(h[0])+np.array(h[1])*.003); Nn.append(np.array(h[1]))
    X,Nn=np.array(X),np.array(Nn); T_=nz(np.gradient(X,axis=0)); B=nz(np.cross(T_,Nn)); Gs=np.stack([X+B*(.011*x)+Nn*(.0055*y) for x,y in((-1,-.6),(-1,.5),(-.75,1),(.75,1),(1,.5),(1,-.6))],1); C=np.broadcast_to(red,Gs.shape).copy(); C[:,[1,4]]=red*.65; a_=nz(np.cross(Gs[1:,3]-Gs[:-1,3],Gs[:-1,2]-Gs[:-1,3])); grid(m,Gs,C,FINE,None,0,flip=True); b_=Mesh(); lathe3(b_,(0,0,0),[(.017,-.002),(.015,.004),(.008,.007),(0,.008)],[gd]*4,12,IRON); m.join(b_,aim(Nn[0]),X[0]+Nn[0]*.006)
  T_ALL.append(m.tris())
  # ---- 环境暗部 ----
  P,N,U,C,La,S,F=m.arrays(); T=BVHTree.FromPolygons(P.tolist(),F.tolist()); a=occl(P,N,T,.55,36); a=a*(.70+.30*ss(0,.55,P[:,1])); m.ao=.30+.70*a; m.hook=(ps,rg_); m.cast=T_ALL[5]; return m
if __name__=='__main__':
  import sys,time; from prev import shoot; t=time.time(); m=deer(); print('各段',np.diff(T_ALL),'三角形',m.tris(),'秒',round(time.time()-t,1),'挂环',m.hook); P,N,U,C,La,S,F=m.arrays(); assert np.isfinite(P).all() and np.isfinite(N).all(); q=Mesh(); q.add(P,N,U,F,C*m.ao[:,None]**.5,La,S)
  shoot([(q,(0,0,0))],[((1.6,1.75,3.3),(0,1.15,.1)),((.05,1.75,3.0),(0,1.35,.6)),((3.6,1.5,.1),(0,1.12,.05)),((.75,1.80,1.95),(0,1.62,.85))],sys.argv[1],(900,760),18,(.5,.6,.6))
