"""石巨人：一块一块雕的石头叠成的身子。每块有大切面、圆过的棱、崩角和一道裂；块和块之间留缝，缝里长苔；头上肩上有雪。
返回身子、头、手臂三件（原点和灰盒里的组一样）。预览：python3 giant6.py /tmp/g.jpg"""
from props_b import *
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
def stone(seed,size,tris=600,n=15,soft=.030,flat=(1,1,1),crack=True,lo=.76,chips=5):
  """雕一块石头：给定大小（半长），返回 (P,N,F,e)；e 是棱的强度（1=正在棱上）"""
  import bpy,bmesh; r=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6 if tris>500 else 5,radius=1.); D=nz(np.array([v.co[:] for v in bm.verts])); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
  i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; A=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],-1)@rotm(*r.uniform(0,6,3)).T; A=nz(A*V(*flat)+r.normal(size=A.shape)*.20); K=r.uniform(lo,1.0,n)
  c_=nz(r.normal(size=(chips,3))); A=np.concatenate([A,c_]); K=np.concatenate([K,r.uniform(.95,1.02,chips)])
  Q=np.where(D@A.T>.06,K/np.maximum(D@A.T,.06),9.); S=np.sort(Q,1); d=-soft*np.log(np.exp(-(Q-S[:,:1])/soft).sum(1))+S[:,0]; e=np.exp(-(S[:,1]-S[:,0])/.035)
  f=noise3(seed+5,4); g=noise3(seed+9,3); d=np.minimum(d,1.22); P=D*d[:,None]; d2=.012*f(P*4.5)+.020*g(P*1.7)
  if crack: a=nz(r.normal(size=3)*V(1,.5,1)); b=nz(np.cross(a,r.normal(size=3))); s=P@a-.12*g(P*2.2)-r.uniform(-.25,.25); w=ss(.030,.004,np.abs(s))*ss(-.15,.25,P@b); d2=d2-.050*w; e=e*(1-w)-w*1.3
  P=(P+D*d2[:,None])*V(*size); o=bl_from(P,F); mod(o,'DECIMATE',ratio=min(1,tris/len(F))); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); p,nn,ff=bl_eval(o); bpy.data.objects.remove(o); return p,nn,ff,e[cKDTree(P).query(p)[1]]
def occl(P,N,tree,far=.9,k=44,seed=1):
  """每个点往外射线，看多大一片天"""
  r=np.random.default_rng(seed); q=nz(r.normal(size=(k,3))); o=np.zeros(len(P))
  for i,(p,n) in enumerate(zip(P,N)):
    d=nz(q+n*1.02); h=0.
    for v in d: t=tree.ray_cast((p+n*.012).tolist(),v.tolist(),far)[3]; h+=0 if t is None else (1-t/far)**.7
    o[i]=1-h/k
  return o
ST=(0xb9bfba,0xa3adad,0xc6c7bc,0x98a5a9); MO=hexc(0x7fa04e)
class Part:
  def __init__(s): s.L=[]; s.m=Mesh()
  def add(s,seed,size,t,R=None,tone=0,snow=0.,moss=.5,**k): g=stone(seed,size,**k); R=np.eye(3) if R is None else R; s.L.append((g[0]@R.T+V(*t),g[1]@R.T,g[2],g[3],hexc(ST[tone%4]),snow,moss,seed)); return s
  def build(s,floor=None):
    P=np.concatenate([l[0] for l in s.L]); F=[]; n=0
    for l in s.L: F.append(l[2]+n); n+=len(l[0])
    F=np.concatenate(F); T=BVHTree.FromPolygons(P.tolist(),F.tolist()); ao=[]
    for p,nn,f,e,c,sn,mo,sd in s.L:
      a=occl(p,nn,T); 
      if floor is not None: a=a*(.55+.45*ss(floor,floor+.7,p[:,1]))
      g=noise3(sd+31,4); h=noise3(sd+41,3); tone=1+.07*g(p*2.3)+.05*h(p*.9)
      col=c*(tone*(1+.17*np.clip(e,0,1)-.42*np.clip(-e,0,1))*(.86+.14*ss(-.8,.5,nn[:,1])))[:,None]; col*=(1-(1-a)[:,None]*V(.42,.34,.26))
      k=ss(.46,.60,.62*(1-a)+.42*nn[:,1]+.42*g(p*3.1)+.20*h(p*7.)+.30*(mo-.5)); lit=MO*(.80+.40*ss(-.3,.6,g(p*9.)))[:,None]; col=col*(1-k[:,None])+lit*k[:,None]; s.m.add(p,nn,p[:,[0,2]]/SCALE[BOULD],f,col,BOULD,sn*ss(.5,.9,nn[:,1])); ao.append(.30+.70*a)
    s.ao=np.concatenate(ao); s.T=T; return s
  def done(s):
    P=s.m.arrays()[0]; a=np.ones(len(P)); a[:len(s.ao)]=s.ao; k=cKDTree(P[:len(s.ao)]); 
    if len(P)>len(s.ao): a[len(s.ao):]=np.maximum(.62,s.ao[k.query(P[len(s.ao):])[1]])
    s.m.ao=a; return s.m
def pads(m,L,seed,col=MO,lay=LEAF):
  """缝里鼓出来的苔藓垫"""
  f=noise3(seed,4); q=np.random.default_rng(seed); W=[]
  for c,r_ in L:                                           # 一垫苔藓 = 六七个小鼓包挨着，边上碎
    c,r_=V(*c),V(*r_); W.append((c,r_*V(.72,.8,.72)))
    for i in range(7): a=i*.9+q.random(); W.append((c+r_*V(math.cos(a)*.72,q.uniform(-.5,.35),math.sin(a)*.72),V(1,.85,1)*(.30*(r_[0]*r_[2])**.5+.02)*q.uniform(.65,1.15)))
  g=blobs(W,.028,2,.20,lambda P,N:.030*f(P*11)); add_org(m,g,lambda P,N:col*(.74+.34*ss(-.5,.8,N[:,1])+.22*f(P*7))[:,None],lay,lambda P,N:.10*ss(.6,.95,N[:,1]))
def giant():
  b=Part(); R=rotm
  b.add(501,(1.22,1.06,1.00),(0,1.28,0),R(.05,0,0),0,moss=.40,tris=1500,n=13,lo=.84,soft=.045)                  # 肚子
  b.add(502,(1.20,.60,.84),(0,2.40,-.10),R(-.06,.05,.02),2,moss=.55,tris=1100,n=12,lo=.80,flat=(1,1.3,1),soft=.035)      # 胸
  b.add(503,(.98,1.10,.55),(0,1.75,-.72),R(.08,0,0),1,snow=.5,moss=.6,tris=700,n=11)                                 # 背
  b.add(504,(.52,.30,.46),(0,2.98,.02),None,3,moss=.7,tris=300,n=10)                                                # 脖子
  for s in(-1,1):
    b.add(510+s,(.54,.47,.56),(s*1.14,2.62,-.02),R(0,s*.5,s*.22),1 if s<0 else 3,snow=.9,moss=.55,tris=650,n=11,soft=.035)      # 肩
    b.add(520+s,(.52,.50,.86),(s*.78,.60,.92),R(-.10,s*.10,s*.05),3 if s<0 else 0,moss=.6,tris=750,n=12,soft=.035)            # 大腿
    b.add(530+s,(.44,.52,.36),(s*.84,.62,1.70),R(.10,s*.12,0),2,moss=.45,tris=480,n=11)                             # 膝和小腿
    b.add(540+s,(.42,.24,.46),(s*.86,.20,2.04),R(0,s*.16,0),1,moss=.35,tris=420,n=11)                                 # 脚
    for i in range(3): b.add(550+i+s*5,(.155,.15,.19),(s*.86+(i-1)*.27+s*.03,.14,2.46-.05*abs(i-1)),R(0,(i-1)*.2,0),i+1,moss=.2,tris=110,n=9,crack=False)
    b.add(560+s,(.30,.24,.28),(s*.98,1.50,.52),R(0,s*.7,.2),3,moss=.8,tris=180,n=9,crack=False); b.add(565+s,(.34,.30,.30),(s*1.14,1.08,.10),R(.2,s*.4,0),2,moss=.8,tris=200,n=9,crack=False)
  b.build(0.); m=b.m; stones=Mesh(); [stones.add(l[0],l[1],l[0][:,[0,2]],l[2],(1,1,1),BOULD,0.) for l in b.L]
  K=Mesh(); ry=1.36; bl=hexc(0x3f97cf)
  for a in np.arange(6)*np.pi/3+np.pi/6:
    d=V(math.cos(a),math.sin(a),0); [box(K,V(0,ry,0)+d*t_,(.115,.062,.030),bl,STONE,R(0,0,a),bev=.012) for t_ in(.07,.165,.26,.355)]; [box(K,V(0,ry,0)+d*.25+V(math.cos(a+s*.95),math.sin(a+s*.95),0)*.075,(.15,.045,.028),bl,STONE,R(0,0,a+s*.95),bev=.010) for s in(-1,1)]
  [box(K,(np.cos(k*np.pi/8)*.53,ry+np.sin(k*np.pi/8)*.53,0),(.135,.05,.028),bl,STONE,R(0,0,k*np.pi/8+np.pi/2),bev=.012) for k in range(16)]; m.join(onto(K,stones))
  pads(m,[((-.62,2.90,.10),(.30,.10,.26)),((.60,2.92,.06),(.32,.10,.28)),((-.50,1.98,.62),(.26,.09,.14)),((.42,2.00,.64),(.34,.09,.13)),((.92,1.95,.32),(.16,.12,.22)),((-.96,1.94,.30),(.16,.12,.22)),((-.46,.86,.86),(.18,.16,.14)),((.44,.84,.88),(.18,.16,.14)),((.80,1.10,.98),(.24,.07,.34)),((-.82,1.12,1.10),(.26,.07,.28)),((.86,.42,1.98),(.20,.07,.12)),((-.86,.42,1.98),(.22,.07,.12))],61)
  for s in(-1,1): g=blobs([((s*1.16,3.03,-.10),(.40,.12,.38)),((s*.98,3.05,.02),(.26,.12,.26)),((s*1.36,2.98,-.02),(.22,.10,.26))],.045,4,.16,lambda P,N:.02*noise3(14+s,3)(P*3)); add_org(m,g,(1,1,1),SNOW,0.)
  [m.join(tuft(i),R(0,0,0),(x,yy,zz),.8) for i,(x,yy,zz) in enumerate(((.70,2.98,.24),(-.55,2.96,.26),(.95,1.18,1.2)))]; B=b.done()
  # ---- 头 ----
  h=Part(); h.add(601,(.72,.56,.60),(0,.38,-.06),R(.04,0,0),2,moss=.35,tris=1100,n=12,lo=.86,soft=.045); h.add(602,(.60,.30,.50),(0,.00,.02),None,0,moss=.5,tris=500,n=11,soft=.04); h.add(603,(.50,.150,.20),(0,.655,.41),R(.10,0,0),1,moss=.35,tris=420,n=12,flat=(1.6,1,1),lo=.88); h.add(604,(.180,.245,.21),(0,.27,.66),R(.16,0,0),0,moss=.0,tris=320,n=11,soft=.05,crack=False,lo=.86)
  for s in(-1,1): h.add(610+s,(.21,.165,.15),(s*.38,.13,.49),R(0,s*.4,0),2,moss=.15,tris=200,n=10,soft=.05,crack=False,lo=.86); h.add(620+s,(.12,.25,.21),(s*.74,.33,-.02),R(0,s*.3,-s*.16),3,moss=.5,tris=200,n=10,crack=False)
  h.add(630,(.30,.16,.28),(.10,.96,-.10),R(0,.5,.1),3,snow=.6,moss=.7,tris=200,n=9,crack=False); h.build(); H=h.m
  for s in(-1,1):
    lathe3(H,(s*.262,.425,.515),[(.150,-.05),(.150,.02),(.132,.052),(.08,.085),(0,.098)],[hexc(0x2c3a40)]*2+[hexc(0xf7f4e8)]*3,18,FINE); lathe3(H,(s*.248,.418,.596),[(.086,0),(.076,.024),(.0,.036)],[hexc(0x2f86b0),hexc(0x1d5873),hexc(0x10222c)],16,FINE); lathe3(H,(s*.248+.030,.452,.626),[(.024,0),(0,.012)],[(1,1,1)]*2,8,FINE)
  t=np.linspace(-1,1,15); tube(H,np.stack([t*.27,.035-.075*(1-t**2),.60-.10*t**2],-1),.022,hexc(0x3a474b),ROCK,6)
  dk_=hexc(0x6f9242); pads(H,[((-.20,.675,.60),(.13,.05,.06)),((.20,.675,.60),(.13,.05,.06)),((-.38,.62,.55),(.11,.045,.06)),((.38,.62,.55),(.11,.045,.06)),((-.42,.80,.02),(.24,.12,.32)),((.42,.80,-.02),(.24,.12,.32)),((0,.78,-.42),(.36,.16,.18))],62)
  L=[((0,-.20,.52),(.36,.13,.14)),((-.40,-.04,.40),(.12,.22,.14)),((.40,-.04,.40),(.12,.22,.14)),((0,-.38,.66),(.20,.22,.13)),((-.23,-.36,.63),(.13,.22,.12)),((.23,-.36,.63),(.13,.22,.12)),((0,-.53,.70),(.30,.10,.11)),((-.13,.03,.66),(.15,.050,.06),rotm(0,0,.35)),((.13,.03,.66),(.15,.050,.06),rotm(0,0,-.35))]
  for x,y0,k in((0,-.56,5),(-.25,-.53,4),(.25,-.53,4)): L+=[((x*(1+.10*i)+(.018 if i%2 else -.018),y0-.105*i,.74+.040*min(i,3)-.01*max(0,i-3)),(.100-.010*i,.078,.092-.008*i)) for i in range(k)]                       # 编成三条辫子
  g=blobs(L,.024,2,.24,lambda P,N:.019*np.sin(P[:,0]*46+4*noise3(6,3)(P*3))*ss(-.58,-.44,P[:,1])+.014*noise3(6,4)(P*12)); add_org(H,g,lambda P,N:dk_*(.82+.36*noise3(7,3)(P*V(16,4,16)))[:,None]*(.72+.40*ss(-1.,.1,P[:,1]))[:,None],LEAF,.12)
  for x,yy,zz in((0,-1.03,.845),(-.335,-.90,.855),(.335,-.90,.855)): lathe(H,[(.050,-.030),(.066,0),(.050,.030)],hexc(0xd8a146),IRON,12,(x,yy,zz),0.); lathe(H,[(.0,-.14),(.045,-.09),(.050,-.03),(.03,.02)],dk_*.9,LEAF,8,(x,yy-.02,zz),0.)
  g=blobs([((-.04,.90,-.12),(.52,.13,.44)),((-.18,1.00,-.10),(.34,.15,.32)),((.30,.92,.06),(.24,.10,.24)),((-.36,.86,.10),(.20,.09,.20)),((.10,1.10,-.12),(.20,.12,.20))],.040,4,.16,lambda P,N:.02*noise3(12,3)(P*3)); add_org(H,g,(1,1,1),SNOW,0.); H_=h.done()      # 头上的雪：一团松松的雪，边上圆
  # ---- 手臂（往下垂着，手指朝下）----
  a=Part(); a.add(701,(.37,.56,.38),(.10,-.50,.05),R(.04,0,.05),0,moss=.45,tris=620,n=12,soft=.035); a.add(702,(.27,.20,.27),(.14,-1.00,.10),None,3,moss=.75,tris=220,n=10,crack=False); a.add(703,(.42,.50,.41),(.17,-1.42,.20),R(-.18,.3,0),2,moss=.40,tris=620,n=12,soft=.035); a.add(704,(.25,.13,.24),(.17,-1.86,.32),None,3,moss=.6,tris=140,n=9,crack=False); a.add(705,(.46,.30,.30),(.17,-2.12,.38),R(-.2,0,0),1,moss=.25,tris=460,n=12,soft=.04)
  for i in range(3): x=.17+(i-1)*.29; a.add(710+i,(.135,.17,.15),(x,-2.42,.46),R(-.25,0,(i-1)*.12),i,moss=.1,tris=150,n=10,crack=False); a.add(720+i,(.120,.145,.13),(x+(i-1)*.03,-2.66,.55),R(-.45,0,(i-1)*.12),i+2,moss=.1,tris=130,n=10,crack=False)
  a.add(730,(.13,.18,.14),(-.32,-2.10,.48),R(-.2,0,.75),2,moss=.1,tris=140,n=10,crack=False); a.add(731,(.115,.14,.12),(-.46,-2.28,.56),R(-.3,0,.5),0,moss=.1,tris=120,n=10,crack=False); a.build(); A=a.m
  pads(A,[((.10,-.98,.12),(.30,.08,.28)),((.17,-1.86,.33),(.27,.07,.25)),((.02,-.10,.20),(.22,.10,.18))],63); return B,H_,a.done()
if __name__=='__main__':
  import sys; from prev import shoot; B,H,A=giant(); print([sum(1 for _ in [0]) and len(x.arrays()[6]) for x in(B,H,A)]); J=Mesh(); J.join(B); J.join(H,np.eye(3),(0,3.2,.12)); J.join(A,rotm(-.35,0,2.3),(1.15,2.5,.1)); M_=Mesh(); p,n,u,c,l,s,f=A.arrays(); M_.add(p*V(-1,1,1),n*V(-1,1,1),u,f[:,::-1],c,l,s); J.join(M_,rotm(-.35,0,-.5),(-1.15,2.5,.1)); shoot([(J,(0,0,0))],[((1.8,2.2,7.2),(0,1.9,0)),((-4.6,2.6,5.0),(0,1.9,.3)),((.6,3.4,3.6),(0,3.2,.3)),((0,1.5,4.4),(0,1.4,.5))],sys.argv[1],(900,760))
