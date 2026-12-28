#!/usr/bin/env python3
"""每件石头一刀一刀的定义。坐标：米，y 朝上，原点在落地处的中心。"""
from sculpt import *
D=np.radians
def rockA(v=.021):
  """主石 A（藤门左边那块）：左后一大块高的、右边一块平顶的、前面一级矮台。用 Blender 做（rock_bl.py）：分块少、块面大、缝是真的挖进去的，不靠贴图画"""
  import rock_bl as rb; r=Rock(11); r.gap=.085
  r.block((-1.25,1.45,.05),(1.40,2.35,2.25),yaw=D(12),lean=(D(12),D(9),D(3),D(14)),top=(.36,-.12),facet=1,tilt=.10,tone=.05,under=2.2,split=4,amp=.20,dip=(.20,-.06),flat=.80,
    cuts=[((1.15,1.55,1.75),(.78,.55,.72)),((-1.2,1.0,1.7),(-.80,.38,.62)),((-1.1,1.6,-1.6),(-.6,.7,-.6)),((.75,-.1,1.95),(.62,.05,.78))])   # 高块，斜着分几层；第一刀是朝路的大崩角
  r.block((1.02,1.10,-.40),(1.34,1.76,2.15),yaw=D(-10),lean=(D(7),D(8),D(8),D(0)),top=(.05,.09),facet=1,tilt=.10,tone=-.02,under=2.,split=4,amp=.17,dip=(-.10,.06),flat=.75,
    cuts=[((1.05,.75,1.75),(.80,.22,.80)),((.95,1.0,-1.35),(.72,.52,-.62)),((.1,1.35,2.0),(-.10,.62,.80))])            # 平顶块，树长在上面
  r.block((1.90,.10,.55),(.86,.95,1.15),yaw=D(38),lean=(D(10),D(5),D(12),D(5)),top=(.55,.22),facet=1,tilt=.10,tone=.08,under=1.1,split=1,cuts=[((.75,.3,.8),(.8,.35,.7))])   # 斜靠在平顶块上的一片
  r.block((.15,.22,1.72),(1.18,1.02,1.00),yaw=D(-34),lean=(D(8),0,D(14),D(8)),top=(-.12,.10),facet=1,tilt=.10,tone=.03,under=1.2,split=3,amp=.15,dip=(.06,.12),flat=.6,
    cuts=[((1.0,.75,.7),(.85,.62,.55)),((-.9,.8,.8),(-.35,.75,.6))])                                                                              # 前面的矮台，棱角朝外
  r.block((-1.55,.00,1.98),(.78,.70,.66),yaw=D(24),roll=D(-9),lean=(D(12),.1,D(10),D(16)),top=(-.25,.2),facet=1,tilt=.10,tone=-.01,under=.8,cuts=[((.5,.5,.5),(.6,.7,.6))])
  r.block((2.36,.02,2.02),(.50,.42,.40),yaw=D(-30),roll=D(18),lean=(D(8),.1,D(12),D(9)),facet=1,tilt=.10,tone=.07,under=.6,cuts=[((-.3,.3,.3),(-.5,.8,.6)),((.35,.25,.25),(.7,.6,.5))])   # 崩下来的碎块，一大几小散在石脚
  for x,z,h,yw,ro in((1.55,2.45,.28,50,-14),(1.02,2.72,.17,10,20),(2.98,1.62,.20,70,-10),(-.72,2.72,.19,33,16),(-2.35,2.42,.24,80,12),(2.62,2.52,.13,20,-18)): r.block((x,-.03,z),(h*1.1,h*.85,h*.95),yaw=D(yw),roll=D(ro),lean=(D(12),.1,D(12),D(9)),facet=1,tilt=.12,tone=r.r.uniform(-.05,.07),under=.45)
  lo,hi=np.array((-3.4,-.75,-3.0)),np.array((3.4,4.4,3.3)); VH,FH,V,F=rb.bake(r,lo,hi,v,4300); d=rb.field(VH,FH,lo,hi,v)
  P=np.array(r.pl); c4=8; G=np.stack(np.meshgrid(*[lo[k]+np.arange(0,d.shape[k]+c4,c4)*v for k in range(3)],indexing='ij'),-1); best=np.full(G.shape[:3],9.); t=np.zeros(G.shape[:3],np.float32)   # 每块一个深浅
  for b in range(len(r.off)-1):
    if r.core[b]: continue
    a=P[r.off[b]:r.off[b+1]]; m=(G@a[:,:3].T-a[:,3]).max(-1); k=m<best; best[k]=m[k]; t[k]=r.tone[b]
  from scipy.ndimage import zoom; t=np.repeat(np.repeat(np.repeat(t,c4,0),c4,1),c4,2)[tuple(slice(0,n) for n in d.shape)]
  g=Grid(d,lo,v,t); g.turf(th=.075,hang=.24,upmin=.80,seed=2.,ylo=.6,moss=.30,mth=.035); g.bl=(V,F,rb.corner(V,F)); g.ed=rb.edges(V,F); return g
rockA.keep=lambda c:c[:,1]>-.42
rockA.lift=.30; rockA.sd=2.; rockA.key=(0,1,.15); rockA.tint=(.94,.885,.78)
# ---- 主石 B–F、小石头 A–C：外壳的大切面从第一章旧石头上量来（big0–4 按 1.5 倍、rock0/1/3 按 0.75 倍的大小），原点也一样，直接一对一替换，碰撞不用动 ----
HULL={'B':[(-.33,.61,.72,1.25),(-.79,.27,-.55,1.28),(.69,.26,.68,1.23),(.41,.23,-.88,1.38),(.05,.97,-.23,1.58),(-.75,-.12,.65,1.52),(.99,-.02,-.15,1.22),(.20,-.08,-.98,1.25),(-.73,.63,.27,1.33),(.51,-.08,.86,1.35)],
 'C':[(-.66,.31,.68,1.23),(.26,.14,-.96,1.24),(.71,.33,.63,1.37),(-.96,.24,-.16,1.44),(.10,.99,-.06,1.26),(.73,.61,-.31,1.36),(-.17,.19,.97,1.16),(-.53,.19,-.83,1.50),(.68,-.10,.72,1.34),(-.85,-.03,.52,1.27)],
 'D':[(.20,.50,-.84,1.32),(-.19,.30,.93,1.08),(-.96,.17,-.21,1.25),(.57,.42,.71,1.18),(.68,.11,-.73,1.19),(-.09,.96,-.25,1.38),(.68,-.10,.72,1.14),(.84,.47,-.25,1.31),(-.82,.37,.45,1.28),(-.18,.29,-.94,1.45)],
 'E':[(.30,.88,.36,1.20),(-.44,.41,-.80,1.39),(-.70,.13,.70,1.47),(.82,.23,-.53,1.43),(.17,.20,.96,1.51),(-.96,.24,-.16,1.62),(.15,.98,-.15,1.29),(-.31,.72,.62,1.36),(.78,-.07,.63,1.71),(.91,.39,.10,1.57)],
 'F':[(-.86,.30,.41,1.21),(.91,.25,-.34,1.30),(.34,.30,.89,1.57),(-.66,.28,-.70,1.53),(.10,.99,-.06,1.76),(-.17,.19,.97,1.46),(.94,-.06,.32,1.43),(-.98,-.04,.19,1.20),(-.03,.08,-1.0,1.38),(.37,.75,.55,1.76),(-.38,.65,.66,1.59)],
 'pA':[(-.96,.17,-.21,.63),(.45,.32,.83,.68),(-.50,.29,.81,.76),(-.26,.25,-.93,.66),(.64,.29,-.71,.75),(.06,1.,.07,.75),(1.,-.05,-.02,.65),(-.48,-.06,-.88,.65)],
 'pB':[(-.50,.29,.81,.69),(.81,0,.59,.71),(-.12,.04,-.99,.58),(.84,.47,-.25,.70),(-.21,.98,.01,.61),(-.81,-.08,.59,.65),(.22,.70,.68,.70),(-.96,.17,-.21,.76)],
 'pC':[(-.39,.52,-.76,.69),(.37,.68,.63,.68),(.62,.06,-.78,.62),(-.74,.06,.67,.77),(.23,.97,-.11,.62),(.80,.52,.30,.68),(-.95,.30,-.11,.83),(.32,-.06,.95,.85)]}
def _big(r,v,seed,moss=1.05,up=.88,hi=2.35):   # moss 越大苔越少
  g=r.field((-2.15,-.62,-2.15),(2.15,hi,2.15),v,warp=(.045,.50,.014,2.2)).fill(.035).pockets(.10,.04,.30,.015).shallow(.09,.05); return g.turf(th=.055,hang=.17,upmin=up-.05,seed=seed,ylo=.55,moss=moss,mth=.032,k=.8)
# B–F 第三版：和主石 A 一样，用两三块棱角利落的大块叠出来，侧面陡、顶面平或斜，大小差得开。原来照旧石头的外壳切，个个宽底窄顶，加个尖就像融化的蜡
def _ch(r,c,h,cuts=(),**k):
  """一块石头，四个竖角随机削掉两三个、深浅不一：平面看是五六边形，不是方砖"""
  q=np.random.default_rng(int(abs(c[0]*911+c[1]*377+c[2]*131+h[0]*57)*100)); o=[(1,1),(1,-1),(-1,1),(-1,-1)]; C=list(cuts)
  for a in q.permutation(4)[:3]:
    x,z=o[a]; t=q.uniform(.52,.86); w=q.uniform(.35,.65); C.append(((x*h[0]*t,0,z*h[2]*t),(x*w,q.uniform(-.04,.26),z*(1-w)*1.1)))
  return r.block(c,h,cuts=C,**k)
def rockB(v=.015):
  """主石 B「竖裂」：两大片竖石中间裂开，左高右低，顶都是斜的平面；右前脚下掉一小块"""
  r=Rock(101); r.fl=(.040,1.0,.55); r.clump=.5
  _ch(r,(-.52,.50,-.06),(.72,1.08,1.10),yaw=D(9),roll=D(4),lean=(D(5),D(5),D(3),D(5)),top=(.36,-.16),facet=3,tilt=.12,wear=.020,tone=.04,under=1.2,split=3,amp=.16,flat=.45,dip=(.34,.10),cuts=[((-.60,.70,.80),(-.62,.42,.62)),((.50,.92,.80),(.40,.66,.60))])
  _ch(r,(.72,.18,.04),(.50,.86,.98),yaw=D(-5),roll=D(-3),lean=(D(6),D(5),D(6),D(2)),top=(.10,.13),facet=3,tilt=.12,wear=.020,tone=-.04,under=.9,split=3,amp=.12,flat=.7,dip=(-.2,.05),cuts=[((.42,.55,.70),(.66,.48,.56))])
  _ch(r,(.50,-.02,1.08),(.40,.36,.30),yaw=D(28),roll=D(-14),pitch=D(10),lean=(D(8),.1,D(8),D(8)),facet=3,tilt=.10,wear=.016,tone=.05,under=.6)
  r.bites(3,(.20,.32),3,keep=lambda p:(p[:,1]>.35)&((p[:,0]<-.45)|(p[:,0]>.75))); return _big(r,v,21.,moss=1.2)   # 缺口不砸在中缝两边：那里一道横口像张嘴，整块石头像人脸
def rockC(v=.015):
  """主石 C「层叠」：三块厚板错开摞着，每层都露出一截平台"""
  r=Rock(112); r.fl=(.040,1.0,.60); r.clump=.3
  _ch(r,(.02,.02,.02),(1.30,.44,1.10),yaw=D(6),lean=(D(4),D(5),D(3),D(6)),top=(.05,.05),facet=3,tilt=.11,wear=.020,tone=-.03,under=.7,split=3,amp=.14,flat=.15,cuts=[((1.05,.1,.90),(.70,.12,.70))])
  _ch(r,(-.16,.64,-.12),(1.12,.27,.92),yaw=D(-13),roll=D(4),lean=(D(3),D(5),D(6),D(2)),top=(.07,.04),facet=3,tilt=.11,wear=.018,tone=.05,under=.32,split=2,amp=.12,flat=.1,cuts=[((-.90,.05,.75),(-.68,.10,.72))])
  _ch(r,(.26,1.06,-.26),(.72,.26,.62),yaw=D(24),roll=D(-8),lean=(D(4),D(5),D(3),D(5)),top=(-.05,.06),facet=3,tilt=.12,wear=.018,tone=.01,under=.30,cuts=[((.55,.12,.48),(.62,.30,.66))])
  return _big(r,v,33.,moss=1.1)
def rockD(v=.015):
  """主石 D「斜劈」：一大片厚石斜插进地里，旁边靠着一片小的、脚下一块更小的，朝向各不一样"""
  r=Rock(123); r.fl=(.040,.95,.55); r.clump=.4
  for x,hh,w,z,d,tn,yw in((-.42,1.16,.66,-.12,1.08,.05,6),(.52,.70,.36,.20,.92,-.04,-14),(.98,.30,.30,-.42,.55,.03,24)):
    r.block((x,.18,z),(w,hh,d),yaw=D(yw),roll=D(-24 if x<0 else -33 if x<.8 else -12),lean=(D(4),D(5),D(1),D(2)),top=(.42,.08),facet=3,tilt=.11,wear=.019,tone=tn,under=1.1,split=3,amp=.13,flat=.35,dip=(.12,.05),cuts=[((0,hh*.72,d*.84),(.10,.50,.80)),((-w*.5,hh*.3,-d*.80),(-.55,.12,-.75)),((w*.6,0,d*.80),(.62,.05,.60))])
  _ch(r,(-1.02,-.02,.62),(.46,.40,.42),yaw=D(22),roll=D(12),lean=(D(8),.1,D(8),D(8)),facet=3,tilt=.10,wear=.016,tone=.02,under=.6); _ch(r,(.74,.16,-.80),(.56,.56,.42),yaw=D(14),roll=D(-16),lean=(D(8),.1,D(8),D(8)),top=(.12,-.08),facet=3,tilt=.10,wear=.016,tone=.01,under=.8); _ch(r,(.42,.02,-.52),(.80,.52,.46),yaw=D(-7),roll=D(-14),lean=(D(8),.1,D(8),D(8)),top=(.1,-.1),facet=3,tilt=.10,wear=.016,tone=-.02,under=.7); _ch(r,(.12,.00,-.92),(.58,.50,.40),yaw=D(9),roll=D(-10),lean=(D(8),.1,D(8),D(8)),top=(.1,-.1),facet=3,tilt=.10,wear=.016,tone=.0,under=.7); _ch(r,(.02,-.10,1.02),(.42,.32,.34),yaw=D(-18),roll=D(-9),lean=(D(8),.1,D(8),D(8)),facet=3,tilt=.10,wear=.016,tone=-.02,under=.6)   # 斜石底下垫两块，不留黑洞
  r.crack((-1.05,.55,.10),(.55,.80,.12),up=(0,.15,1),w=.045,depth=.30,length=1.5,wob=.16); r.crack((-.85,.80,-.35),(-.25,.35,.9),up=(.6,.8,0),w=.032,depth=.24,length=.8,wob=.14)   # 大斜面上两道裂缝，不是一张白板
  r.bites(2,(.18,.30),5,keep=lambda p:(p[:,1]>.35)&(p[:,1]<.95)); return _big(r,v,45.,moss=1.15)
def rockE(v=.015):
  """主石 E「平顶」：一张又宽又矮的石台，后面坐着半高的一块，前沿缺一大口，掉下来的靠在脚边"""
  r=Rock(134); r.fl=(.045,1.0,.55); r.clump=.4
  _ch(r,(-.05,.10,-.02),(1.50,.74,1.28),yaw=D(-6),roll=D(6),pitch=D(4),lean=(D(6),D(6),D(4),D(6)),top=(.12,.10),facet=3,tilt=.11,wear=.022,tone=.0,under=.8,split=4,amp=.17,flat=.35,cuts=[((1.05,.30,1.05),(.62,.34,.70)),((-1.30,.35,.80),(-.72,.40,.56))])
  _ch(r,(-.52,.86,-.42),(.76,.34,.66),yaw=D(31),roll=D(-7),lean=(D(4),D(3),D(5),D(3)),top=(.24,.18),facet=3,tilt=.07,wear=.011,tone=.05,under=.5,split=3,amp=.14,flat=.8,dip=(.14,.06),cuts=[((.60,.20,.50),(.70,.30,.62)),((-.62,.24,.40),(-.60,.42,.62))])
  _ch(r,(1.10,.20,1.02),(.56,.50,.46),yaw=D(-30),roll=D(16),pitch=D(12),lean=(D(6),.1,D(7),D(6)),facet=3,tilt=.09,wear=.016,tone=.06,under=.7,cuts=[((-.3,.28,.2),(-.5,.8,.5))])
  r.bites(4,(.22,.40),6,keep=lambda p:p[:,1]>.30); return _big(r,v,57.,moss=1.15,up=.90)
def rockF(v=.015):
  """主石 F「叠靠」：一大块宽厚的主石，顶是一整面斜坡；右边靠着矮一半的一块，前面一级台"""
  r=Rock(145); r.fl=(.045,.95,.55); r.clump=.5
  _ch(r,(-.26,.46,-.18),(.98,1.10,.98),yaw=D(-10),roll=D(3),lean=(D(7),D(6),D(4),D(6)),top=(.30,-.10),facet=3,tilt=.12,wear=.022,tone=.04,under=1.2,split=2,amp=.10,flat=.05,cuts=[((.62,.80,.30),(.72,.62,.16)),((.62,.70,.80),(.40,.52,.74)),((-.88,.50,.74),(-.70,.24,.66)),((-.2,1.00,-.80),(-.10,.72,-.66))])
  _ch(r,(.86,.10,.12),(.52,.74,.86),yaw=D(12),roll=D(9),lean=(D(6),D(5),D(6),D(2)),top=(.10,.14),facet=3,tilt=.12,wear=.020,tone=-.04,under=.9,split=2,amp=.10,flat=.8,cuts=[((.40,.42,.60),(.66,.45,.58))])
  _ch(r,(-.30,.02,.96),(.74,.40,.40),yaw=D(-14),lean=(D(8),0,D(6),D(6)),top=(.06,.10),facet=3,tilt=.08,wear=.018,tone=.02,under=.7,split=2,amp=.08,flat=.2)
  r.crack((-.25,.75,.8),(.52,.80,.20),up=(.80,-.55,.1),w=.040,depth=.40,length=1.1,wob=.16)
  r.bites(4,(.22,.40),4,keep=lambda p:p[:,1]>.35); return _big(r,v,69.,moss=1.25)
for f_,s_ in((rockB,3.),(rockC,6.),(rockD,9.),(rockE,12.),(rockF,15.)): f_.keep=lambda c:c[:,1]>-.42; f_.sd=s_; f_.k=.8; f_.soft=.040; f_.key=(0,1,0); f_.scale=1/1.5; f_.ground=-9.; f_.foot=-.10; f_.tint=(.94,.885,.78)   # 每处埋的深浅不一样，入土的地方交给游戏里算
def _peb(r,v): return r.field((-1.15,-.42,-1.15),(1.15,.98,1.15),v,warp=(.035,.9,.012,4.)).fill(.016).pockets(.05,.02,.16,.008).turf(th=.03,hang=.08,upmin=.965,seed=float(r.seed),ylo=.30,moss=1.2,mth=.016,k=.45)
def pebA(v=.0085): r=Rock(201); r.fl=(.030,1.6,.55); r.hull(HULL['pA'],split=3,amp=.09,dip=(.16,.1),flat=.6,facet=1,tilt=.10,wear=.014,low=-.45,cuts=[((.38,.55,.35),(.62,.6,.5))]); r.bites(7,(.05,.15),2,keep=lambda p:p[:,1]>.1); return _peb(r,v)
def pebB(v=.0085): r=Rock(212); r.fl=(.030,1.6,.55); r.hull(HULL['pB'],split=3,amp=.10,dip=(-.3,.1),flat=.9,facet=1,tilt=.10,wear=.014,low=-.45,cuts=[((-.35,.46,.4),(-.5,.62,.6))]); r.bites(7,(.05,.15),3,keep=lambda p:p[:,1]>.1); return _peb(r,v)
def pebC(v=.0085): r=Rock(223); r.fl=(.030,1.6,.55); r.hull(HULL['pC'],split=4,amp=.12,dip=(.1,-.2),flat=.5,facet=1,tilt=.10,wear=.014,low=-.45,cuts=[((.1,.50,-.5),(.1,.72,-.68))]); r.crack((-.1,.45,.4),(.9,.1,.42),up=(.1,1,0),w=.022,depth=.22,length=.8,wob=.08); r.bites(7,(.05,.15),4,keep=lambda p:p[:,1]>.1); return _peb(r,v)
for f_,s_ in((pebA,18.),(pebB,21.),(pebC,24.)): f_.keep=lambda c:c[:,1]>-.30; f_.sd=s_; f_.k=.5; f_.soft=.022; f_.key=(0,1,0); f_.scale=1/.75; f_.ground=-9.; f_.foot=-.10; f_.tint=(.94,.885,.78)
# ---- 踏脚石 A–F：原点在顶面中心，大约 1.05×0.85 米，顶上不平、边上有磕口，陷在土里一截 ----
STEP=[(301,9,.52,.42,0),(312,8,.53,.40,1),(323,10,.50,.44,0),(334,8,.52,.43,1),(345,9,.54,.38,0),(356,8,.49,.45,0)]
def _step(j):
  def f(v=.0068):
    sd,n,a,b,cr=STEP[j]; r=Rock(sd); r.fl=(.016,2.4,.5); q=r.r; w=np.sort((np.arange(n)+q.uniform(-.30,.30,n))/n*2*np.pi); P=[(np.array([q.uniform(-.045,.045),1.,q.uniform(-.045,.045)]),np.array([0,.035,0]),1)]
    for x in w: d=np.array([np.cos(x),q.uniform(.05,.22),np.sin(x)]); P.append((nz(d),np.array([np.cos(x)*a,.0,np.sin(x)*b])*q.uniform(.86,1.04),1))
    for x in q.uniform(0,6.28,3): P.append((nz(np.array([np.cos(x)*.13,1.,np.sin(x)*.13])),np.array([np.cos(x)*.22,.032,np.sin(x)*.18]),0))
    for x in q.uniform(0,6.28,2): d=np.array([np.cos(x),.55,np.sin(x)]); P.append((nz(d),np.array([np.cos(x)*a*.90,.0,np.sin(x)*b*.90]),0))   # 两个磕掉的角
    P.append((np.array([0,-1.,0]),np.array([0,-.24,0]),0)); r.piece([(nz(m),p,k) for m,p,k in P],q.uniform(-.03,.06),.032)
    for c in range(cr): x=q.uniform(0,np.pi); r.crack((q.uniform(-.12,.12),.03,q.uniform(-.1,.1)),(np.cos(x),.05,np.sin(x)),up=(-np.sin(x),0,np.cos(x)),w=.016,depth=.05,length=.6,wob=.05)
    g=r.field((-.66,-.30,-.58),(.66,.13,.58),v,warp=(.022,1.6,.007,6.)).fill(.012); return g.turf(th=.0,hang=0.,upmin=2.,seed=float(sd),ylo=-.02,moss=2.25,mth=.012,k=.35)
  f.__name__='step'+'ABCDEF'[j]; f.keep=lambda c:c[:,1]>-.15; f.sd=27.+j*3; f.k=.42; f.soft=.012; f.ground=-9.; f.foot=-.10; f.key=(0,1,0); f.tint=(1.06,1.03,.98); return f
for j_ in range(6): globals()['step'+'ABCDEF'[j_]]=_step(j_)
# ---- 岩壁模块：原点在崖顶边线上（y=0 是崖顶地面，z 朝外），往下约 12.3 米到崖脚的碎石滩。先定大块，再劈层、砸口子，裂缝最少 ----
def wallA(v=.040):
  """岩壁 A「柱」：偏左一根通到崖顶的大岩柱，棱角朝外；右边一簇三根细柱，一根比一根矮；左边一根中等的，断在半腰；脚下是裂开的基座"""
  r=Rock(23); r.clump=.62; r.fl=(.050,1.9,.55); dp=(.13,.05)
  r.block((0,-6.6,-.80),(5.1,7.0,1.5),lean=(D(3),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.07,split=11,amp=.62,dip=(-0.16,0.05),flat=.6,side=0.,clump=.30)                                                       # 后墙
  r.block((-1.45,-9.1,1.05),(2.20,3.35,2.15),under=4.2,yaw=D(24),roll=D(-3),lean=(D(4),0,D(4),D(5)),top=(.24,.12),facet=4,tilt=.085,wear=.065,tone=.02,split=4,amp=.44,dip=(.26,.06),flat=.62,cuts=[((1.9,1.6,1.9),(.62,.30,.72))])   # 主柱下半截，宽一圈，露出一道窄台
  r.block((-1.20,-3.20,.80),(1.92,3.75,1.85),under=4.4,yaw=D(31),roll=D(-4),lean=(D(5),0,D(4),D(6)),top=(.18,.10),facet=4,tilt=.085,wear=.065,tone=.06,split=4,amp=.40,dip=(.26,.06),flat=.55,
    cuts=[((1.65,2.2,1.7),(.72,.50,.62)),((-1.8,-.2,1.7),(-.78,.16,.66))])                                                                                     # 主柱上半截：往后错开、转一点
  r.block((-4.45,-7.6,.35),(1.05,4.55,1.55),yaw=D(-14),roll=D(3),lean=(D(5),0,D(2),D(4)),top=(.25,.12),facet=3,tilt=.07,wear=.055,tone=-.02,split=4,amp=.30,dip=(0.30,0.04),flat=.8,cuts=[((-.6,3.7,1.2),(-.6,.6,.6))])   # 左边断在半腰的
  r.block((1.62,-7.15,.55),(.82,5.05,1.45),yaw=D(-24),roll=D(-2),lean=(D(4),0,D(3),D(2)),top=(-.20,.16),facet=3,tilt=.07,wear=.050,tone=.02,split=5,amp=.26,dip=(-0.24,0.06),flat=.9)                  # 细柱一
  r.block((3.02,-8.15,.80),(.66,4.05,1.30),yaw=D(10),roll=D(-4),lean=(D(5),0,D(4),D(1)),top=(.24,.10),facet=3,tilt=.07,wear=.045,tone=-.04,split=4,amp=.22,dip=(0.20,0.05),flat=.9)                   # 细柱二
  r.block((4.28,-8.05,.25),(.80,5.10,1.40),yaw=D(-9),roll=D(2),lean=(D(4),0,D(4),D(3)),top=(.14,.18),facet=3,tilt=.07,wear=.050,tone=.04,split=4,amp=.24,dip=(-0.12,0.03),flat=.85,cuts=[((.5,4.2,1.1),(.7,.55,.45))])   # 细柱三，退在后面
  r.block((2.35,-11.05,1.75),(1.95,1.65,1.35),yaw=D(14),roll=D(-5),lean=(D(9),0,D(9),D(5)),top=(.08,.16),facet=3,tilt=.09,wear=.060,tone=.03,split=5,amp=.30,dip=(-.08,.1),flat=.4,cuts=[((1.6,1.2,1.1),(.7,.55,.6))])   # 基座右
  r.block((-.85,-11.35,2.75),(1.55,1.25,1.15),yaw=D(19),roll=D(-6),lean=(D(10),0,D(10),D(9)),top=(.10,.14),facet=3,tilt=.09,wear=.055,tone=.0,split=3,amp=.24,flat=.4,cuts=[((1.2,.8,.9),(.6,.62,.55))])   # 主柱脚下的墩子：柱子坐在它上面
  r.block((-3.35,-11.45,1.95),(1.35,1.35,1.25),yaw=D(-32),roll=D(9),lean=(D(10),0,D(8),D(10)),top=(-.10,.14),facet=3,tilt=.09,wear=.055,tone=-.02,split=3,amp=.26,flat=.4,cuts=[((1.1,.9,1.),(.55,.7,.6))])            # 基座左
  r.bites(6,(.75,1.25),4,keep=lambda p:(p[:,2]>.2)&(p[:,1]>-12.),gap=1.5)
  return _wall(r,v,6.,(-.16,.05))
def wallB(v=.040):
  """岩壁 B「层台」：中间凹进去。左上一大块托在下面的石头上，三级台子一级宽、两级窄，左右错开；右边斜倚一大片石板"""
  r=Rock(37); r.clump=.62; r.fl=(.050,1.9,.50); dp=(-.10,.04)
  r.block((0,-6.6,-.95),(5.3,7.0,1.5),lean=(D(4),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.08,split=11,amp=.62,dip=(0.18,0.04),flat=.7,side=0.,clump=.30)
  r.block((-3.35,-2.55,.30),(1.95,3.05,1.70),yaw=D(22),lean=(D(3),0,D(3),D(3)),top=(.12,.12),facet=3,tilt=.07,wear=.065,tone=.05,split=6,amp=.40,dip=(-0.22,0.05),flat=.68,cuts=[((1.7,2.0,1.5),(.75,.42,.55)),((-1.6,-.4,1.6),(-.62,.30,.72))])     # 左上大块
  r.block((-3.75,-7.9,.35),(1.65,2.75,1.45),under=5.,yaw=D(6),lean=(D(-5),0,D(2),D(3)),top=(.05,.05),facet=3,tilt=.08,wear=.060,tone=-.05,split=3,amp=.30,dip=(0.12,0.04),flat=.55)                                             # 托着它的石头，往里收
  r.block((-.35,-8.0,1.05),(2.55,3.05,1.75),under=4.8,yaw=D(-8),lean=(D(5),0,D(3),D(4)),top=(.06,.08),facet=3,tilt=.07,wear=.065,tone=.04,split=7,amp=.38,dip=(-0.15,0.05),flat=.7,cuts=[((2.2,2.2,1.5),(.62,.5,.65)),((-.7,-.6,1.75),(-.32,.02,.95))])   # 第一级台：最宽
  r.block((2.55,-9.55,1.45),(1.10,2.75,1.45),yaw=D(24),lean=(D(6),0,D(4),D(3)),top=(-.05,.12),facet=3,tilt=.08,wear=.055,tone=-.03,split=4,amp=.28,dip=(0.28,0.02),flat=.8,cuts=[((-.9,2.1,1.2),(-.6,.6,.6))])        # 第二级：窄
  r.block((4.05,-5.1,.45),(1.25,5.0,1.05),under=8.4,yaw=D(-20),roll=D(14),pitch=D(-5),lean=(D(3),0,D(2),D(3)),top=(-.30,.10),facet=4,tilt=.07,wear=.055,tone=.07,split=8,amp=.38,dip=(.10,.04),flat=.78,cuts=[((-.9,2.2,1.0),(-.55,.42,.72))])              # 斜倚的大石板
  r.block((-2.55,-11.55,1.95),(1.25,1.45,1.35),yaw=D(-26),roll=D(6),lean=(D(8),0,D(6),D(8)),top=(.12,.14),facet=3,tilt=.09,wear=.055,tone=.02,split=3,amp=.24,flat=.5,cuts=[((1.,1.,1.1),(.6,.62,.6))])     # 第三级
  r.block((.55,-11.85,2.45),(1.55,1.10,1.15),yaw=D(12),roll=D(-7),lean=(D(9),0,D(9),D(8)),top=(.06,.12),facet=3,tilt=.09,wear=.055,tone=.05,split=4,amp=.24,flat=.4,cuts=[((1.3,.7,.9),(.6,.65,.55))])
  r.crack((-.1,-7.3,2.8),(.88,.10,.30),up=(.10,1,0),w=.10,depth=.8,length=2.0,wob=.40)
  r.bites(8,(.95,1.6),5,keep=lambda p:(p[:,2]>.0)&(p[:,1]>-12.),gap=1.5)
  return _wall(r,v,9.,(.18,.04))
def wallC(v=.040):
  """岩壁 C「坍口」：左边一大块往外倾，右边整片塌下来，几大块歪着堆成斜坡，打破一排直柱"""
  r=Rock(52); r.clump=.62; r.fl=(.050,1.9,.55); dp=(.20,.04)
  r.block((0,-6.7,-1.0),(5.3,7.0,1.5),lean=(D(5),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.08,split=11,amp=.62,dip=(-0.17,0.05),flat=.75,side=0.,clump=.30)
  r.block((-2.95,-5.4,.65),(2.15,6.0,1.85),under=7.8,yaw=D(-19),roll=D(-7),lean=(D(3),0,D(2),D(6)),top=(.20,.10),facet=4,tilt=.085,wear=.065,tone=.05,split=8,amp=.50,dip=(.30,.04),flat=.66,
    cuts=[((1.9,4.4,1.6),(.70,.52,.55)),((-1.9,3.2,1.7),(-.70,.35,.65)),((1.9,-.8,1.8),(.70,.12,.70))])                                                                    # 左边一大块，往外倾
  r.block((.75,-4.1,-.05),(1.30,3.3,1.25),under=6.6,yaw=D(18),roll=D(5),lean=(D(4),0,D(3),D(3)),top=(-.18,.14),facet=3,tilt=.08,wear=.055,tone=-.02,split=4,amp=.28,dip=(0.24,0.03),flat=.8,cuts=[((1.,2.6,1.),(.6,.6,.5))])
  r.block((3.75,-7.1,.75),(1.60,2.35,1.35),under=4.2,yaw=D(-15),roll=D(2),lean=(D(5),0,D(3),D(3)),top=(-.20,.14),facet=3,tilt=.08,wear=.060,tone=-.03,split=3,amp=.30,dip=(-.22,.04),flat=.7)
  r.block((3.45,-2.5,-.30),(1.60,2.5,1.15),under=2.9,yaw=D(-6),roll=D(-4),lean=(D(6),0,D(3),D(3)),top=(.16,.16),facet=3,tilt=.08,wear=.060,tone=.03,split=4,amp=.34,dip=(-0.28,0.04),flat=.7)
  r.block((1.85,-8.1,1.25),(1.75,2.35,1.35),yaw=D(33),roll=D(-24),pitch=D(8),lean=(D(4),0,D(4),D(4)),top=(.05,.05),facet=3,tilt=.08,wear=.065,tone=.06,split=4,amp=.26,dip=(.05,0),flat=.7)       # 塌下来的一大块，歪着
  r.block((4.30,-8.7,.95),(1.15,2.2,1.25),yaw=D(-28),roll=D(19),lean=(D(5),0,D(5),D(4)),top=(.05,.08),facet=3,tilt=.09,wear=.055,tone=-.03,split=3,amp=.24,flat=.7)
  r.block((-.05,-10.9,2.05),(1.45,1.35,1.20),yaw=D(-21),roll=D(13),lean=(D(8),0,D(7),D(7)),top=(.1,.1),facet=3,tilt=.09,wear=.055,tone=.03,split=3,amp=.22,flat=.5,cuts=[((1.1,.9,.9),(.6,.6,.55))])
  r.block((3.05,-11.6,2.25),(1.25,1.05,1.05),yaw=D(41),roll=D(-11),lean=(D(8),0,D(8),D(8)),facet=3,tilt=.10,wear=.050,tone=-.01,split=2,amp=.18,cuts=[((.9,.7,.8),(.6,.7,.5))])
  r.block((-2.45,-11.8,2.35),(1.05,1.05,.95),yaw=D(16),roll=D(8),lean=(D(8),0,D(8),D(8)),facet=3,tilt=.10,wear=.045,tone=.04,split=2,amp=.18)
  r.bites(8,(.95,1.6),8,keep=lambda p:(p[:,2]>.0)&(p[:,1]>-12.),gap=1.5)
  return _wall(r,v,12.,(-.17,.05))
def wallD(v=.040):
  """岩壁 D「凹龛」：两边两根粗墩子，中间整片凹进去，上面探出一块檐，脚下一个宽台"""
  r=Rock(67); r.clump=.62; r.fl=(.050,1.9,.55)
  r.block((0,-6.6,-1.15),(5.3,7.0,1.5),lean=(D(2),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.08,split=11,amp=.62,dip=(.14,.04),flat=.55,side=0.,clump=.30)                                                     # 后墙，比别的更靠里
  r.block((-4.10,-6.4,.75),(1.35,6.6,1.95),under=6.8,yaw=D(16),roll=D(-3),lean=(D(4),0,D(4),D(3)),top=(.16,.12),facet=3,tilt=.08,wear=.065,tone=.04,split=8,amp=.48,dip=(.22,.05),flat=.68,cuts=[((1.2,3.6,1.8),(.70,.30,.62))])   # 左墩，通到底
  r.block((4.05,-7.7,.70),(1.45,5.2,1.85),under=5.6,yaw=D(-19),roll=D(4),lean=(D(4),0,D(3),D(4)),top=(-.22,.14),facet=3,tilt=.08,wear=.065,tone=.02,split=7,amp=.48,dip=(-.24,.05),flat=.70,cuts=[((-1.1,4.3,1.6),(-.62,.55,.55))])   # 右墩，矮一截
  r.block((-1.45,-2.50,.20),(1.95,2.05,1.45),yaw=D(6),roll=D(-9),lean=(D(3),0,D(4),D(2)),top=(.16,.10),facet=3,tilt=.08,wear=.065,tone=.05,split=5,amp=.42,dip=(.20,.05),flat=.72)   # 檐：左边一块往下探得多，右边一块短，底边都是斜的——不是一根横梁
  r.block((1.80,-1.75,-.15),(1.55,1.35,1.30),yaw=D(-9),roll=D(7),lean=(D(3),0,D(2),D(4)),top=(-.08,.10),facet=3,tilt=.08,wear=.060,tone=.02,split=2,amp=.26,dip=(.14,.05),flat=.80)
  r.block((-.25,-10.6,1.35),(2.65,1.75,1.75),under=2.6,yaw=D(-6),lean=(D(7),0,D(5),D(5)),top=(.06,.09),facet=3,tilt=.08,wear=.060,tone=.02,split=5,amp=.34,dip=(.12,.05),flat=.45,cuts=[((-2.2,1.3,1.4),(-.58,.60,.55))])       # 宽台
  r.block((1.75,-8.35,.35),(.95,1.25,1.05),yaw=D(24),roll=D(-10),lean=(D(6),0,D(5),D(5)),top=(.1,.1),facet=3,tilt=.09,wear=.050,tone=-.03,split=2,amp=.20,flat=.8)
  r.bites(8,(.95,1.6),9,keep=lambda p:(p[:,2]>.0)&(p[:,1]>-12.),gap=1.5); return _wall(r,v,17.,(.14,.04))
def wallE(v=.040):
  """岩壁 E「斜层」：岩层斜着 28 度，像一排往右倒的厚书，一层高过一层，顶上是锯齿"""
  r=Rock(83); r.clump=.55; r.fl=(.050,1.9,.55); dp=(.52,.04)
  r.block((0,-6.7,-1.05),(5.3,7.0,1.5),lean=(D(4),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.07,split=11,amp=.62,dip=dp,flat=.95,side=0.,clump=.30)
  for x,y,z,w,h,d,tn,am in((-4.35,-6.9,.30,1.30,5.6,1.55,.03,.34),(-1.95,-5.9,.85,1.35,6.3,1.70,.05,.40),(.70,-7.2,.55,1.30,5.3,1.60,-.02,.36),(3.05,-5.6,.25,1.25,6.0,1.45,.04,.34)):
    r.block((x,y,z),(w,h,d),under=h+1.2,yaw=D(r.r.uniform(-14,14)),roll=D(-11+r.r.uniform(-3,3)),lean=(D(4),0,D(2),D(3)),top=(.50,.10),facet=3,tilt=.07,wear=.060,tone=tn,split=8,amp=am*1.12,dip=(dp[0]+r.r.uniform(-.08,.08),.05),flat=.92,cuts=[((w*.8,h*.8,d*.9),(.62,.52,.58))])
  r.block((2.15,-10.9,1.55),(1.95,1.35,1.45),yaw=D(12),roll=D(-24),lean=(D(8),0,D(7),D(6)),top=(.05,.08),facet=3,tilt=.09,wear=.055,tone=.05,split=3,amp=.22,dip=(.1,.05),flat=.8)      # 滑下来的一大片，还斜着
  r.block((-2.9,-11.3,1.95),(1.45,1.15,1.20),yaw=D(-22),roll=D(9),lean=(D(8),0,D(8),D(8)),facet=3,tilt=.09,wear=.050,tone=.00,split=2,amp=.18,flat=.6)
  r.bites(8,(.95,1.6),10,keep=lambda p:(p[:,2]>.0)&(p[:,1]>-12.),gap=1.5); return _wall(r,v,21.,dp)
def _wall(r,v,seed,dip):
  q=np.random.default_rng(int(seed*13+1))
  h=np.random.default_rng(int(seed*13+2)); W_=h.permutation([1.75,1.25,.95,.75,.60])   # 后墙前面几根背景石柱：宽窄、高低都不一样，一直通到崖脚。贴小方块会像砖墙
  for n_,(w,x) in enumerate(zip(W_,np.cumsum(W_*2)-W_-W_.sum())):
    t=h.uniform(-1.1,-.3) if n_%2==int(seed)%2 else h.uniform(-3.6,-1.4); H=h.uniform(1.5,2.6); r.block((x*1.02+h.uniform(-.25,.25),t-H,h.uniform(-.10,.55)),(w*1.08,H,h.uniform(.70,1.0)),under=13.-H+t,yaw=h.uniform(-.28,.28),roll=-dip[0]*.35+h.uniform(-.05,.05),lean=(D(3),0,D(4),D(4)),top=(h.choice([-1,1])*h.uniform(.15,.45),.12),facet=3,tilt=.10,wear=.05,tone=h.uniform(-.07,.03),split=4,amp=.46,dip=dip,flat=.75)
  x=-5.7   # 崖脚：一溜塌下来的碎石板，高高低低，把岩壁和地面接上
  while x<5.9:
    w=q.uniform(.55,1.25); r.block((x+w*.6,-12.35+q.uniform(-.25,.45),q.uniform(1.9,4.0)),(w,q.uniform(.45,.95),q.uniform(.8,1.5)),yaw=q.uniform(-.7,.7),roll=q.uniform(-.28,.28),pitch=q.uniform(.02,.30),lean=(D(8),0,D(8),D(8)),facet=2,tilt=.10,wear=.040,tone=q.uniform(-.07,.05),under=1.4,split=int(q.integers(1,4)),amp=.16,flat=.4); x+=w*1.05
  g=r.field((-6.1,-13.4,-1.7),(6.1,2.0,5.7),v,warp=(.20,.24,.05,1.05)).fill(.085).pockets().shallow(.22,.055)
  y=(g.lo[1]+g.v*np.arange(g.d.shape[1]))[None,:,None]; z=(g.lo[2]+g.v*np.arange(g.d.shape[2]))[None,None,:]; rp=((y-.02-np.maximum(0,z+.35)*.52+np.maximum(0,-.50-z)*1.0)*.88).astype(np.float32); g.d=np.maximum(np.minimum(g.d,np.maximum(rp,(z-.28).astype(np.float32))),rp)   # 崖顶朝里的一面削成缓坡：人站在崖边往外看，是长草的坡，不是石头背面；石块之间的凹坑先拿土填平；后沿斜着扎进土里，不露侧面
  return g.turf(th=.15,hang=.22,upmin=.80,seed=seed,ylo=-11.,moss=.95,mth=.07,k=2.)
for w_,sd_ in((wallA,5.),(wallB,8.),(wallC,11.),(wallD,30.),(wallE,33.)): w_.keep=lambda c:(c[:,1]>-13.)&((c[:,2]>-.45)|(c[:,1]>-6.)&(c[:,2]>-.95)|(c[:,1]>-.6)&(c[:,2]>-1.3)); w_.k=1.8; w_.soft=.105; w_.sd=sd_; w_.ground=-99.; w_.foot=-60.; w_.key=(-.6,.35,.45); w_.tint=(.80,.735,.625); w_.fade=(-12.5,-3.,.16)
def talusA(v=.030):
  """崖脚碎石堆：两三块大的、一堆中小的，挡住岩壁和地面的接缝；长 6 米，靠墙放"""
  r=Rock(71); r.fl=(.07,.95,.6); q=r.r
  for x,z,h,hy,yw,ro,sp in((-1.70,.50,1.25,1.05,20,-9,3),(.95,.30,1.05,1.30,-28,8,2),(2.70,.55,.62,.70,48,12,2),(-.30,1.25,.66,.55,60,-10,2),(1.70,1.55,.46,.40,14,16,1),(-3.05,.95,.40,.36,-18,14,1),(-1.35,2.05,.52,.38,35,-14,1),(.15,-.2,.9,1.4,8,-6,2)):
    r.block((x,-.05-.10*max(0.,z-.9),z),(h,hy,h*q.uniform(.68,.95)),yaw=D(yw),roll=D(ro),pitch=D(q.uniform(-8,8)),lean=(D(6),.08,D(6),D(6)),top=(q.uniform(-.22,.22),q.uniform(0,.2)),facet=3 if h>.5 else 2,tilt=.09,wear=.026 if h>.5 else .013,tone=q.uniform(-.08,.08),under=.7,split=sp,amp=.16,cuts=[((h*.7,hy*.7,h*.6),(.6,.6,.5)),((-h*.7,hy*.75,h*.5),(-.6,.65,.4))][:2 if h>.5 else 1])
  r.bites(14,(.18,.42),2,keep=lambda p:p[:,1]>.1)
  return r.field((-3.9,-.95,-1.3),(3.8,1.9,3.0),v,warp=(.10,.4,.03,1.5)).fill(.06).turf(th=.09,hang=.22,upmin=.88,seed=3.,ylo=.55,moss=0.,mth=.04,k=1.4)
for w_ in(wallA,wallB,wallC,wallD,wallE): w_.key=(0,.85,.5)   # 有左右反过来的一份：左右的明暗不能画死，不然背光面黑两遍、反过来的又亮错边
talusA.keep=lambda c:(c[:,1]>-.62)&(c[:,2]>-1.0); talusA.k=1.4; talusA.sd=15.; talusA.ground=0.; talusA.key=(0,1,.25); talusA.tint=(.68,.635,.555)
# ---- 抓着主石 A 的树根：和 rockA 同一个原点，摆在一起用（上面随便长哪种树） ----
def rootA():
  """两棵树干脚下的根：从树干里伸出来，撇开成板根，在平顶上趴一段，再翻过石沿贴着石面往下抓，越往下越细，末梢扎进石缝或土里。
  不走雕刻那一套：沿着路线扫一根圆管，又圆又省面。返回 (近模, 远模)，每个是 位置 法线 贴图(0–1：沿根、绕根、第几条树皮) 遮蔽 面"""
  g=rockA(.034); S=Grid(g.rock,g.lo,g.v,g.t); S.d=np.minimum(S.d,S.blur(.07)-.008)   # 小缝小坎直接跨过去，棱角上贴着真的石面
  N=lambda p:grad(S.d,S.lo,S.v,np.atleast_2d(p).astype(np.float32),.07)[0].astype(float); D=lambda p:float(sample(S.d,S.lo,S.v,np.atleast_2d(p).astype(np.float32))[0])
  def on(p,k=8):
    for _ in range(k): p=p-np.clip(D(p),-.10,.10)*N(p)
    return p
  r=np.random.default_rng(8); L=[]
  def crawl(p,d,length,r0,r1,head=(),wig=.5,fork=()):
    p=on(np.asarray(p,float),30); d=nz(d); st=.06; n=int(length/st); P=list(head); w=r.uniform(0,6.28); f=r.uniform(.9,1.4)
    for i in range(n+1):
      t=i/n; m=N(p); a=r0*(1-t)**.85+r1*.8; P.append((p+m*a*(.52-2.6*max(0.,t-.86)/.14),a,m)); s_=1-max(0.,m[1]); w=np.sin(t*length*f*1.9+f*9)*wig*.24+r.normal(0,.05); d=nz(d+np.array([0,-1.,0])*.62*s_+np.cross(m,d)*w*.62); d=nz(d-m*(d@m)); p=on(p+d*st)
      for t_,k_,l_ in fork:
        if i==int(n*t_): crawl(p,nz(d+np.cross(m,d)*k_*.42),l_,a*.52,r1*.8,[(p+m*a*.30-d*.22,a*.60,m),(p+m*a*.40-d*.08,a*.64,m)],wig*1.2)
      if p[1]<-.34: break
    h_=len(head); q_=np.array([a_[0] for a_ in P]); k_=np.array([1,2,3,4,3,2,1.])/16   # 翻过石沿的地方转圆，不折死角
    if len(P)>h_+12:
      for _ in range(3): z_=np.pad(q_[h_:],((3,3),(0,0)),'edge'); z_=np.stack([np.convolve(z_[:,c_],k_,'valid') for c_ in range(3)],1); z_[0],z_[-1]=q_[h_],q_[-1]; q_[h_:]=z_
      P=[(q_[i_],)+a_[1:] for i_,a_ in enumerate(P)]
    L.append(P)
  A=np.array([1.02,2.93,-.72]); E=np.array([.10,2.93,-.30])   # 拱树、老树的树干脚（中心）
  def from_trunk(c,R,ax,ang,length,r0,wig=.5,fork=()):
    """ax：树干往哪边斜；ang：往哪边长（0 = 朝镜头 +z，90 = 朝路 +x）"""
    r0*=.84; d=np.array([np.sin(np.radians(ang)),0,np.cos(np.radians(ang))]); q=on(c+d*(R+.32),30); ax=nz(ax); e=nz(d-ax*(d@ax)); at=lambda h,k:c+ax*h+e*k
    crawl(q,d,length,r0,.046,[(at(.80,R-.22),r0*.60,e),(at(.44,R-.10),r0*1.0,nz(e+ax*.2)),(at(.16,R+.05),r0*1.20,nz(d*.8+ax))],wig,fork)
  TA=(.56,.81,-.19); TE=(0,1.,0)
  # 粗细、长短、间距都拉开：一根主根爬到地上，旁边是细的；只有主根分一次小岔，不然像一把把夹子
  from_trunk(A,.46,TA,-14,4.8,.160,.75,((.58,1.0,1.0),))
  from_trunk(A,.46,TA, 22,2.3,.070,1.1)
  from_trunk(A,.46,TA, 58,3.9,.115,.9)
  from_trunk(A,.46,TA,104,3.2,.135,.7)
  from_trunk(A,.46,TA,150,1.9,.080,.6)
  from_trunk(E,.40,TE,-38,3.6,.125,1.0)
  from_trunk(E,.40,TE, -8,1.7,.060,1.2)
  from_trunk(E,.40,TE,-150,1.4,.080,.5); from_trunk(E,.40,TE,175,1.2,.075,.5)
  def collar(c,R,ax,strip,seg,lobes):
    """树干脚往外撇开的根盘：上口贴着树干，下口落在石面上，朝着每条根的方向鼓出去"""
    ax=nz(ax); V=[];NN=[];U=[];C=[];F=[]; S_=(0,.38,.72,1.)
    for b in range(seg+1):
      w=2*np.pi*b/seg; dh=np.array([np.sin(w),0,np.cos(w)]); e=nz(dh-ax*(dh@ax)); lb=max([max(0.,np.cos(w-np.radians(g_)))**10 for g_ in lobes]); T0=c+ax*(.78+.24*lb)+e*R*.93; B0=on(c+dh*R*(1.42+.62*lb),14); B0=B0+N(B0)*.004; K0=c+ax*(.10+.10*lb)+e*R*(1.03+.12*lb)
      for a_ in S_: V.append(T0*(1-a_)**2+K0*2*a_*(1-a_)+B0*a_*a_); U.append((a_*.17+.02,(b/seg*1.999)%1.,strip)); C.append(.95-.45*a_**2); NN.append(e)
    n_=len(S_)
    for b in range(seg):
      for a_ in range(n_-1): x=b*n_+a_; y=x+n_; F+=[(x,x+1,y+1),(x,y+1,y)]
    V=np.array(V); F_=np.array(F); fn=np.cross(V[F_[:,1]]-V[F_[:,0]],V[F_[:,2]]-V[F_[:,0]]); g_=np.zeros_like(V); [np.add.at(g_,F_[:,k],fn) for k in range(3)]; g_[:n_]+=g_[-n_:]; g_[-n_:]=g_[:n_]; g_/=np.linalg.norm(g_,axis=1,keepdims=True)+1e-9
    if (g_*np.array(NN)).sum()<0: g_=-g_; F=[(x,z,y) for x,y,z in F]
    return list(V),list(g_),U,C,F
  def tube(P,sides,tol,strip):
    q=np.array([a[0] for a in P]); R=np.array([a[1] for a in P]); m=np.array([a[2] for a in P]); k=[0,len(q)-1]   # 拐弯的地方才留环
    while True:
      k.sort(); w=None
      for i,j in zip(k[:-1],k[1:]):
        if j-i<2: continue
        t=np.linspace(0,1,j-i+1)[1:-1,None]; e=np.linalg.norm(q[i+1:j]-(q[i]*(1-t)+q[j]*t),axis=1)+np.abs(R[i+1:j]-(R[i]*(1-t[:,0])+R[j]*t[:,0])); z=int(e.argmax())
        if e[z]>tol and (w is None or e[z]>w[0]): w=(e[z],i+1+z)
      if w is None: break
      k.append(w[1])
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; V=[];NN=[];U=[];C=[];F=[]
    for a,i in enumerate(k):
      d=nz(q[min(i+1,len(q)-1)]-q[max(i-1,0)]); u=nz(m[i]-d*(d@m[i])); v=np.cross(d,u)
      for b in range(sides+1): w=2*np.pi*b/sides; n=u*np.cos(w)+v*np.sin(w); V.append(q[i]+n*R[i]*(1+.10*np.sin(3*w+l[i]*4))); NN.append(n); U.append((min(l[i]/4.6,1.),b/sides,strip)); C.append(1.-.62*np.clip(.35-np.cos(w),0.,1.)**.8)
      if a:
        for b in range(sides): x=(a-1)*(sides+1)+b; y=a*(sides+1)+b; F+=[(x,y+1,y),(x,x+1,y+1)]
    return V,NN,U,C,F
  try:   # 真正画出来的石面（减过面的）和雕刻的底子差几厘米：用它算根露出来多高
    import pickle,os; m_=pickle.load(open(os.environ.get('HERO_OUT','/home/claude/w_hero')+'/rockA.pkl','rb'))['rockA']; T_=m_['p'].astype(float)[m_['i'].astype(int)]; n_=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); A_=np.linalg.norm(n_,axis=1); n_/=A_[:,None]+1e-9; j_=r.choice(len(T_),160000,p=A_/A_.sum()); u_=r.random((160000,2)); u_=np.where((u_.sum(1)>1)[:,None],1-u_,u_); X_=T_[j_,0]+(T_[j_,1]-T_[j_,0])*u_[:,:1]+(T_[j_,2]-T_[j_,0])*u_[:,1:]; from scipy.spatial import cKDTree; K_=cKDTree(X_)
    up=lambda p:(lambda i:((p-X_[i])*n_[j_[i]]).sum(1))(K_.query(p)[1])
  except FileNotFoundError: up=lambda p:sample(g.d,g.lo,g.v,p.astype(np.float32))
  def trim(P):
    """根钻进石头超过一拃，后面的就不要了；只露一丝的也不要"""
    q=np.array([a[0]+a[2]*a[1] for a in P]); h=up(q); b=0
    for i in range(3,len(P)):
      b=b+1 if h[i]<.030 else 0
      if b>3: P=P[:max(i-b+3,2)]; break
    n_=min(len(P)-1,13); return [(p,a,m) if j<len(P)-n_ else (lambda t:(p-m*(a*1.9*t**1.5+.05*t*t),a*(1-.86*t),m))((j-len(P)+n_+1)/n_) for j,(p,a,m) in enumerate(P)]   # 末梢收细，扎进石头里
  def build(paths,sides,tol,seg):
    paths=[P for P in map(trim,paths) if len(P)>9]
    O=[[],[],[],[],[]]
    for j,P in enumerate(paths):
      T=tube(P,sides(P[len(P)//4][1]),tol,j%3); b=len(O[0]); [O[a].extend(T[a]) for a in range(4)]; O[4]+=[(x+b,y+b,z+b) for x,y,z in T[4]]
    
    V=np.array(O[0]); F=np.array(O[4]); s_=sample(g.d,g.lo,g.v,V.astype(np.float32)); K=(s_[F]>.030).any(1)   # 只露一丝丝的也不要：远看会断成一串黑点
    for T in [collar(A,.46,TA,1,seg,(-14,58,104,150)),collar(E,.40,TE,2,seg,(-38,-8,-150,175))]: b=len(V); V=np.concatenate([V,np.array(T[0])]); [O[a].extend(T[a]) for a in(1,2,3)]; F=np.concatenate([F,np.array(T[4])+b]); K=np.r_[K,np.ones(len(T[4]),bool)]
    K=np.repeat(K.reshape(-1,2).any(1),2); F=F[K]; return V,np.array(O[1]),np.array(O[2]),np.array(O[3]),F   # 整片埋在石头里的面不要
  L.sort(key=lambda P:-len(P)*P[len(P)//4][1]); return build(L,lambda a:9 if a>.075 else 6,.014,20),build(L[:9],lambda a:4,.09,9)
rootA.tube=True; rootA.sd=4.
