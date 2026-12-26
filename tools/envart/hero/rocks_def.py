#!/usr/bin/env python3
"""每件石头一刀一刀的定义。坐标：米，y 朝上，原点在落地处的中心。"""
from sculpt import *
D=np.radians
def rockA(v=.021):
  """主石 A（藤门左边那块）：左后一大块高的、右边一块平顶的、前面一级矮台，中间一道斜着的主裂；高块朝路的那个角崩掉，碎块躺在石脚"""
  r=Rock(11); r.fl=(.070,.80,.60)
  r.block((-1.25,1.45,.05),(1.40,2.35,2.25),yaw=D(12),lean=(D(12),D(9),D(3),D(14)),top=(.36,-.12),facet=3,tilt=.09,wear=.030,tone=.05,under=2.2,split=5,amp=.15,dip=(.22,-.05),flat=.75,
    cuts=[((1.15,1.55,1.75),(.78,.55,.72)),((-1.2,1.0,1.7),(-.80,.38,.62)),((-1.1,1.6,-1.6),(-.6,.7,-.6)),((.75,-.1,1.85),(.62,.05,.78))])   # 高块，斜着分几层；第一刀是朝路的大崩角
  r.block((1.02,1.10,-.40),(1.34,1.76,2.15),yaw=D(-10),lean=(D(7),D(8),D(8),D(0)),top=(.05,.09),facet=3,tilt=.09,wear=.030,tone=-.02,under=2.,split=5,amp=.14,dip=(-.10,.06),flat=.8,
    cuts=[((1.05,.75,1.75),(.80,.22,.80)),((.95,1.0,-1.35),(.72,.52,-.62)),((1.34,.55,-.6),(.90,.42,-.18)),((.1,1.2,2.0),(-.10,.62,.80))])            # 平顶块，树长在上面
  r.block((1.90,.10,.55),(.86,.95,1.15),yaw=D(38),lean=(D(10),D(5),D(12),D(5)),top=(.55,.22),facet=3,tilt=.09,wear=.028,tone=.08,under=1.1,split=2,amp=.10,dip=(.3,.1),
    cuts=[((.75,.3,.8),(.8,.35,.7))])                                                                                                             # 斜靠在平顶块上的一片
  r.block((.15,.22,1.72),(1.18,1.02,1.00),yaw=D(-34),lean=(D(8),0,D(14),D(8)),top=(-.12,.10),facet=3,tilt=.09,wear=.030,tone=.03,under=1.2,split=4,amp=.13,dip=(.06,.12),flat=.5,
    cuts=[((1.0,.75,.7),(.85,.62,.55)),((-.9,.8,.8),(-.35,.75,.6))])                                                                              # 前面的矮台，棱角朝外，从中间裂成两截
  r.block((-1.55,.00,1.98),(.78,.70,.66),yaw=D(24),roll=D(-9),lean=(D(12),.1,D(10),D(16)),top=(-.25,.2),facet=2,tilt=.10,wear=.026,tone=-.01,under=.8,split=2,amp=.10,cuts=[((.5,.5,.5),(.6,.7,.6))])
  r.block((2.36,.02,2.02),(.50,.42,.40),yaw=D(-30),roll=D(18),lean=(D(8),.1,D(12),D(9)),facet=2,tilt=.10,wear=.024,tone=.07,under=.6,cuts=[((-.3,.3,.3),(-.5,.8,.6)),((.35,.25,.25),(.7,.6,.5))])   # 崩下来的碎块，一大几小散在石脚
  for x,z,h,yw,ro in((1.55,2.45,.28,50,-14),(1.02,2.72,.17,10,20),(2.98,1.62,.20,70,-10),(-.72,2.72,.19,33,16),(-2.35,2.42,.24,80,12),(2.62,2.52,.13,20,-18)): r.block((x,-.03,z),(h*1.1,h*.85,h*.95),yaw=D(yw),roll=D(ro),lean=(D(12),.1,D(12),D(9)),facet=1,tilt=.12,wear=.020,tone=r.r.uniform(-.05,.07),under=.45)
  r.crack((-.80,1.7,1.9),(.90,.12,.34),up=(.14,1,-.05),w=.080,depth=.80,length=2.5,wob=.20)
  r.crack((2.2,1.75,.2),(-.10,.90,.30),up=(.1,-.25,1),w=.045,depth=.34,length=1.35,wob=.18)
  r.bites(18,(.14,.40),4,keep=lambda p:p[:,1]>.12)
  g=r.field((-3.4,-.75,-3.0),(3.4,4.4,3.3),v).fill(); return g.turf(th=.085,hang=.28,upmin=.80,seed=2.,ylo=.6,moss=.34,mth=.04)
rockA.keep=lambda c:c[:,1]>-.42
rockA.sd=2.; rockA.soft=.065; rockA.tint=(.94,.885,.78)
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
  g=r.field((-2.15,-.62,-2.15),(2.15,hi,2.15),v,warp=(.07,.50,.02,2.2)).fill(.035).pockets(.10,.04,.30,.015).shallow(.09,.05); return g.turf(th=.065,hang=.20,upmin=up,seed=seed,ylo=.55,moss=moss,mth=.032,k=.8)
def rockB(v=.015):
  """主石 B「竖裂」：从上到下一道大裂缝劈成两半，左边一片高出来往外歪，右前角崩掉"""
  r=Rock(101); r.fl=(.055,.95,.55); r.clump=.4
  r.hull(HULL['B'],split=5,amp=.17,dip=(.10,-.06),flat=.42,facet=1,tilt=.08,wear=.024,tone=.02,cuts=[((.80,1.30,.62),(.66,.55,.52)),((-.2,1.36,-.95),(-.10,.72,-.70))])
  r.block((-.62,.72,.10),(.50,1.12,.86),yaw=D(17),roll=D(9),lean=(D(7),D(5),D(3),D(6)),top=(.30,-.10),facet=2,tilt=.08,wear=.022,tone=.06,under=1.3,split=3,amp=.10,flat=.7,dip=(.2,.05),cuts=[((-.42,.85,.6),(-.62,.55,.56))])
  r.crack((-.12,1.35,.5),(.93,.10,.30),up=(.08,1,-.1),w=.060,depth=.75,length=1.9,wob=.14); r.bites(5,(.24,.44),3,keep=lambda p:p[:,1]>.35); return _big(r,v,21.)
def rockC(v=.015):
  """主石 C「层叠」：三四层厚板摞着，一层比一层往里收，层沿长苔"""
  r=Rock(112); r.fl=(.050,1.0,.60); r.clump=.25
  r.hull(HULL['C'],split=6,amp=.30,dip=(.13,-.07),flat=.97,facet=1,tilt=.08,wear=.026,tone=.0,cuts=[((-.75,1.02,.70),(-.55,.58,.60))])
  r.block((.35,1.02,-.25),(.72,.36,.66),yaw=D(-22),roll=D(-4),lean=(D(9),D(8),D(10),D(7)),top=(-.06,.05),facet=2,tilt=.09,wear=.022,tone=.05,under=.5,split=2,amp=.08,flat=.9)
  r.crack((.55,.8,.9),(.80,.05,-.60),up=(.05,1,.1),w=.040,depth=.40,length=1.1,wob=.12); r.bites(5,(.22,.40),5,keep=lambda p:p[:,1]>.35); return _big(r,v,33.,moss=.95)
def rockD(v=.015):
  """主石 D「斜劈」：岩层斜着插进地里，像几本倒下去的书，右边一刀劈平"""
  r=Rock(123); r.fl=(.050,.95,.55); r.clump=.35
  r.hull(HULL['D'],split=5,amp=.13,dip=(.62,.16),flat=.97,facet=1,tilt=.07,wear=.024,tone=.02,cuts=[((.55,1.12,.45),(.74,.62,.26))])
  r.block((-.45,.80,-.30),(.42,.98,.78),yaw=D(8),roll=D(-31),lean=(D(6),D(6),D(3),D(4)),top=(.05,.12),facet=2,tilt=.08,wear=.022,tone=-.03,under=1.1,split=2,amp=.08,flat=.3)
  r.bites(5,(.24,.44),2,keep=lambda p:p[:,1]>.35); return _big(r,v,45.,moss=1.1)
def rockE(v=.015):
  """主石 E「平顶」：又宽又矮，顶上平，前沿缺一大口，掉下来的一块还靠在脚边"""
  r=Rock(134); r.fl=(.055,1.0,.55); r.clump=.4
  r.hull(HULL['E'],split=4,amp=.20,dip=(-.07,.05),flat=.70,facet=1,tilt=.07,wear=.026,tone=.01,cuts=[((.62,.86,.98),(.42,.46,.78)),((-1.15,.80,.2),(-.80,.55,.10))])
  r.block((.86,.42,1.08),(.46,.42,.36),yaw=D(-28),roll=D(17),pitch=D(12),lean=(D(8),.1,D(10),D(8)),facet=2,tilt=.10,wear=.020,tone=.07,under=.7,split=2,amp=.06,cuts=[((-.3,.3,.25),(-.5,.8,.5))])
  r.crack((-.35,1.1,.6),(.55,.12,.83),up=(.1,1,-.1),w=.050,depth=.50,length=1.5,wob=.16); r.bites(5,(.24,.44),6,keep=lambda p:p[:,1]>.35); return _big(r,v,57.,moss=1.05,up=.90)
def rockF(v=.015):
  """主石 F「双峰」：一高一矮两个尖，中间夹一道深缝"""
  r=Rock(145); r.fl=(.055,.95,.55); r.clump=.4
  r.hull(HULL['F'],split=5,amp=.18,dip=(.16,.08),flat=.50,facet=1,tilt=.08,wear=.026,tone=.0,cuts=[((.62,1.18,-.10),(.64,.75,-.12)),((-.55,1.50,-.45),(-.45,.76,-.46))])
  r.block((-.18,1.08,.12),(.62,1.02,.70),yaw=D(-14),roll=D(5),lean=(D(12),D(9),D(11),D(8)),top=(.34,-.16),facet=3,tilt=.09,wear=.024,tone=.05,under=1.3,split=3,amp=.13,flat=.6,dip=(-.2,.1),cuts=[((.35,.72,.5),(.55,.62,.55))])
  r.crack((.42,1.05,.4),(.94,.22,.25),up=(-.2,1,-.05),w=.055,depth=.65,length=1.5,wob=.14); r.bites(5,(.24,.44),4,keep=lambda p:p[:,1]>.35); return _big(r,v,69.)
for f_,s_ in((rockB,3.),(rockC,6.),(rockD,9.),(rockE,12.),(rockF,15.)): f_.keep=lambda c:c[:,1]>-.42; f_.sd=s_; f_.k=.8; f_.soft=.040; f_.key=(0,1,0); f_.scale=1/1.5; f_.ground=-9.; f_.foot=-.10; f_.tint=(.94,.885,.78)   # 每处埋的深浅不一样，入土的地方交给游戏里算
def _peb(r,v): return r.field((-1.15,-.42,-1.15),(1.15,.98,1.15),v,warp=(.035,.9,.012,4.)).fill(.016).pockets(.05,.02,.16,.008).turf(th=.03,hang=.08,upmin=.965,seed=float(r.seed),ylo=.30,moss=1.2,mth=.016,k=.45)
def pebA(v=.0085): r=Rock(201); r.fl=(.030,1.6,.55); r.hull(HULL['pA'],split=3,amp=.09,dip=(.16,.1),flat=.6,facet=1,tilt=.10,wear=.014,low=-.45,cuts=[((.38,.55,.35),(.62,.6,.5))]); r.bites(7,(.05,.15),2,keep=lambda p:p[:,1]>.1); return _peb(r,v)
def pebB(v=.0085): r=Rock(212); r.fl=(.030,1.6,.55); r.hull(HULL['pB'],split=3,amp=.10,dip=(-.3,.1),flat=.9,facet=1,tilt=.10,wear=.014,low=-.45,cuts=[((-.35,.46,.4),(-.5,.62,.6))]); r.bites(7,(.05,.15),3,keep=lambda p:p[:,1]>.1); return _peb(r,v)
def pebC(v=.0085): r=Rock(223); r.fl=(.030,1.6,.55); r.hull(HULL['pC'],split=4,amp=.12,dip=(.1,-.2),flat=.5,facet=1,tilt=.10,wear=.014,low=-.45,cuts=[((.1,.50,-.5),(.1,.72,-.68))]); r.crack((-.1,.45,.4),(.9,.1,.42),up=(.1,1,0),w=.022,depth=.22,length=.8,wob=.08); r.bites(7,(.05,.15),4,keep=lambda p:p[:,1]>.1); return _peb(r,v)
for f_,s_ in((pebA,18.),(pebB,21.),(pebC,24.)): f_.keep=lambda c:c[:,1]>-.30; f_.sd=s_; f_.k=.5; f_.soft=.022; f_.key=(0,1,0); f_.scale=1/.75; f_.ground=-9.; f_.foot=-.10; f_.tint=(.94,.885,.78)
# ---- 踏脚石 A–F：原点在顶面中心，大约 1.05×0.85 米，顶上不平、边上有磕口，陷在土里一截 ----
STEP=[(301,7,.52,.42,0),(312,6,.53,.40,1),(323,8,.50,.44,0),(334,5,.52,.43,2),(345,7,.54,.38,1),(356,6,.49,.45,0)]
def _step(j):
  def f(v=.0068):
    sd,n,a,b,cr=STEP[j]; r=Rock(sd); r.fl=(.016,2.4,.5); q=r.r; w=np.sort((np.arange(n)+q.uniform(-.30,.30,n))/n*2*np.pi); P=[(np.array([q.uniform(-.045,.045),1.,q.uniform(-.045,.045)]),np.array([0,.035,0]),1)]
    for x in w: d=np.array([np.cos(x),q.uniform(.05,.22),np.sin(x)]); P.append((nz(d),np.array([np.cos(x)*a,.0,np.sin(x)*b])*q.uniform(.86,1.04),1))
    for x in q.uniform(0,6.28,3): P.append((nz(np.array([np.cos(x)*.13,1.,np.sin(x)*.13])),np.array([np.cos(x)*.22,.032,np.sin(x)*.18]),0))
    for x in q.uniform(0,6.28,2): d=np.array([np.cos(x),.55,np.sin(x)]); P.append((nz(d),np.array([np.cos(x)*a*.90,.0,np.sin(x)*b*.90]),0))   # 两个磕掉的角
    P.append((np.array([0,-1.,0]),np.array([0,-.24,0]),0)); r.piece([(nz(m),p,k) for m,p,k in P],q.uniform(-.03,.06),.016)
    for c in range(cr): x=q.uniform(0,np.pi); r.crack((q.uniform(-.12,.12),.03,q.uniform(-.1,.1)),(np.cos(x),.05,np.sin(x)),up=(-np.sin(x),0,np.cos(x)),w=.016,depth=.05,length=.6,wob=.05)
    g=r.field((-.66,-.30,-.58),(.66,.13,.58),v,warp=(.022,1.6,.007,6.)).fill(.012); return g.turf(th=.0,hang=0.,upmin=2.,seed=float(sd),ylo=-.02,moss=2.25,mth=.012,k=.35)
  f.__name__='step'+'ABCDEF'[j]; f.keep=lambda c:c[:,1]>-.15; f.sd=27.+j*3; f.k=.42; f.soft=.012; f.ground=-9.; f.foot=-.10; f.key=(0,1,0); f.tint=(.66,.64,.605); return f
for j_ in range(6): globals()['step'+'ABCDEF'[j_]]=_step(j_)
# ---- 岩壁模块：原点在崖顶边线上（y=0 是崖顶地面，z 朝外），往下约 12.3 米到崖脚的碎石滩。先定大块，再劈层、砸口子，裂缝最少 ----
def wallA(v=.040):
  """岩壁 A「柱」：偏左一根通到崖顶的大岩柱，棱角朝外；右边一簇三根细柱，一根比一根矮；左边一根中等的，断在半腰；脚下是裂开的基座"""
  r=Rock(23); r.clump=.62; r.fl=(.11,1.55,.55); dp=(.13,.05)
  r.block((0,-6.6,-.80),(5.1,7.0,1.5),lean=(D(3),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.07,split=11,amp=.62,dip=(-0.16,0.05),flat=.6,side=0.,clump=.30)                                                       # 后墙
  r.block((-1.35,-5.75,.95),(2.05,6.35,2.05),yaw=D(27),roll=D(-3.5),lean=(D(4),0,D(4),D(6)),top=(.18,.10),facet=4,tilt=.085,wear=.065,tone=.05,split=6,amp=.46,dip=(.26,.06),flat=.50,
    cuts=[((1.75,4.7,1.8),(.72,.50,.62)),((-1.9,2.4,1.9),(-.78,.16,.66)),((.9,-3.3,2.0),(.45,-.10,.90))])                                                                                     # 主柱：最大的一块
  r.block((-4.45,-7.6,.35),(1.05,4.55,1.55),yaw=D(-14),roll=D(3),lean=(D(5),0,D(2),D(4)),top=(.25,.12),facet=3,tilt=.07,wear=.055,tone=-.02,split=4,amp=.30,dip=(0.30,0.04),flat=.8,cuts=[((-.6,3.7,1.2),(-.6,.6,.6))])   # 左边断在半腰的
  r.block((1.62,-7.15,.55),(.82,5.05,1.45),yaw=D(-24),roll=D(-2),lean=(D(4),0,D(3),D(2)),top=(-.20,.16),facet=3,tilt=.07,wear=.050,tone=.02,split=5,amp=.26,dip=(-0.24,0.06),flat=.9)                  # 细柱一
  r.block((3.02,-8.15,.80),(.66,4.05,1.30),yaw=D(10),roll=D(-4),lean=(D(5),0,D(4),D(1)),top=(.24,.10),facet=3,tilt=.07,wear=.045,tone=-.04,split=4,amp=.22,dip=(0.20,0.05),flat=.9)                   # 细柱二
  r.block((4.28,-8.05,.25),(.80,5.10,1.40),yaw=D(-9),roll=D(2),lean=(D(4),0,D(4),D(3)),top=(.14,.18),facet=3,tilt=.07,wear=.050,tone=.04,split=4,amp=.24,dip=(-0.12,0.03),flat=.85,cuts=[((.5,4.2,1.1),(.7,.55,.45))])   # 细柱三，退在后面
  r.block((2.35,-11.05,1.75),(1.95,1.65,1.35),yaw=D(14),roll=D(-5),lean=(D(9),0,D(9),D(5)),top=(.08,.16),facet=3,tilt=.09,wear=.060,tone=.03,split=5,amp=.30,dip=(-.08,.1),flat=.4,cuts=[((1.6,1.2,1.1),(.7,.55,.6))])   # 基座右
  r.block((-3.35,-11.45,1.95),(1.35,1.35,1.25),yaw=D(-32),roll=D(9),lean=(D(10),0,D(8),D(10)),top=(-.10,.14),facet=3,tilt=.09,wear=.055,tone=-.02,split=3,amp=.26,flat=.4,cuts=[((1.1,.9,1.),(.55,.7,.6))])            # 基座左
  r.bites(8,(.95,1.6),7,keep=lambda p:(p[:,2]>.2)&(p[:,1]>-12.),gap=1.5)
  return _wall(r,v,6.,(-.16,.05))
def wallB(v=.040):
  """岩壁 B「层台」：中间凹进去。左上一大块托在下面的石头上，三级台子一级宽、两级窄，左右错开；右边斜倚一大片石板"""
  r=Rock(37); r.clump=.62; r.fl=(.11,1.55,.50); dp=(-.10,.04)
  r.block((0,-6.6,-.95),(5.3,7.0,1.5),lean=(D(4),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.08,split=11,amp=.62,dip=(0.18,0.04),flat=.7,side=0.,clump=.30)
  r.block((-3.35,-2.55,.30),(1.95,3.05,1.70),yaw=D(22),lean=(D(3),0,D(3),D(3)),top=(.12,.12),facet=3,tilt=.07,wear=.065,tone=.05,split=3,amp=.30,dip=(-0.22,0.05),flat=.8,cuts=[((1.7,2.0,1.5),(.75,.42,.55))])     # 左上大块
  r.block((-3.75,-7.9,.35),(1.65,2.75,1.45),under=5.,yaw=D(6),lean=(D(-5),0,D(2),D(3)),top=(.05,.05),facet=3,tilt=.08,wear=.060,tone=-.05,split=3,amp=.30,dip=(0.12,0.04),flat=.55)                                             # 托着它的石头，往里收
  r.block((-.35,-8.0,1.05),(2.55,3.05,1.75),under=4.8,yaw=D(-8),lean=(D(5),0,D(3),D(4)),top=(.06,.08),facet=3,tilt=.07,wear=.065,tone=.04,split=7,amp=.38,dip=(-0.15,0.05),flat=.7,cuts=[((2.2,2.2,1.5),(.62,.5,.65)),((-.7,-.6,1.75),(-.32,.02,.95))])   # 第一级台：最宽
  r.block((2.55,-9.55,1.45),(1.10,2.75,1.45),yaw=D(24),lean=(D(6),0,D(4),D(3)),top=(-.05,.12),facet=3,tilt=.08,wear=.055,tone=-.03,split=4,amp=.28,dip=(0.28,0.02),flat=.8,cuts=[((-.9,2.1,1.2),(-.6,.6,.6))])        # 第二级：窄
  r.block((4.05,-5.1,.45),(1.25,5.0,1.05),yaw=D(-20),roll=D(14),pitch=D(-5),lean=(D(3),0,D(2),D(3)),top=(-.30,.10),facet=4,tilt=.07,wear=.055,tone=.07,split=5,amp=.24,dip=(.02,.02),flat=.9)              # 斜倚的大石板
  r.block((-2.55,-11.55,1.95),(1.25,1.45,1.35),yaw=D(-26),roll=D(6),lean=(D(8),0,D(6),D(8)),top=(.12,.14),facet=3,tilt=.09,wear=.055,tone=.02,split=3,amp=.24,flat=.5,cuts=[((1.,1.,1.1),(.6,.62,.6))])     # 第三级
  r.block((.55,-11.85,2.45),(1.55,1.10,1.15),yaw=D(12),roll=D(-7),lean=(D(9),0,D(9),D(8)),top=(.06,.12),facet=3,tilt=.09,wear=.055,tone=.05,split=4,amp=.24,flat=.4,cuts=[((1.3,.7,.9),(.6,.65,.55))])
  r.crack((-.1,-7.3,2.8),(.88,.10,.30),up=(.10,1,0),w=.10,depth=.8,length=2.0,wob=.40)
  r.bites(8,(.95,1.6),5,keep=lambda p:(p[:,2]>.0)&(p[:,1]>-12.),gap=1.5)
  return _wall(r,v,9.,(.18,.04))
def wallC(v=.040):
  """岩壁 C「坍口」：左边一大块往外倾，右边整片塌下来，几大块歪着堆成斜坡，打破一排直柱"""
  r=Rock(52); r.clump=.62; r.fl=(.11,1.55,.55); dp=(.20,.04)
  r.block((0,-6.7,-1.0),(5.3,7.0,1.5),lean=(D(5),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.08,split=11,amp=.62,dip=(-0.17,0.05),flat=.75,side=0.,clump=.30)
  r.block((-2.95,-5.4,.65),(2.15,6.0,1.85),under=7.8,yaw=D(-19),roll=D(-7),lean=(D(3),0,D(2),D(6)),top=(.20,.10),facet=4,tilt=.085,wear=.065,tone=.05,split=5,amp=.44,dip=(.30,.04),flat=.55,
    cuts=[((1.9,4.4,1.6),(.70,.52,.55)),((-1.9,3.2,1.7),(-.70,.35,.65)),((1.9,-2.6,1.8),(.75,-.12,.65))])                                                                    # 左边一大块，往外倾
  r.block((.75,-4.1,-.05),(1.30,3.3,1.25),under=6.6,yaw=D(18),roll=D(5),lean=(D(4),0,D(3),D(3)),top=(-.18,.14),facet=3,tilt=.08,wear=.055,tone=-.02,split=4,amp=.28,dip=(0.24,0.03),flat=.8,cuts=[((1.,2.6,1.),(.6,.6,.5))])
  r.block((3.55,-2.9,-.25),(1.75,2.9,1.20),under=7.2,yaw=D(-10),roll=D(-3),lean=(D(6),0,D(3),D(3)),top=(.16,.16),facet=3,tilt=.08,wear=.060,tone=.02,split=5,amp=.32,dip=(-0.28,0.04),flat=.7,cuts=[((-1.4,-2.2,1.1),(-.4,-.6,.7))])
  r.block((1.85,-8.1,1.25),(1.75,2.35,1.35),yaw=D(33),roll=D(-24),pitch=D(8),lean=(D(4),0,D(4),D(4)),top=(.05,.05),facet=3,tilt=.08,wear=.065,tone=.06,split=4,amp=.26,dip=(.05,0),flat=.7)       # 塌下来的一大块，歪着
  r.block((4.30,-8.7,.95),(1.15,2.2,1.25),yaw=D(-28),roll=D(19),lean=(D(5),0,D(5),D(4)),top=(.05,.08),facet=3,tilt=.09,wear=.055,tone=-.03,split=3,amp=.24,flat=.7)
  r.block((-.05,-10.9,2.05),(1.45,1.35,1.20),yaw=D(-21),roll=D(13),lean=(D(8),0,D(7),D(7)),top=(.1,.1),facet=3,tilt=.09,wear=.055,tone=.03,split=3,amp=.22,flat=.5,cuts=[((1.1,.9,.9),(.6,.6,.55))])
  r.block((3.05,-11.6,2.25),(1.25,1.05,1.05),yaw=D(41),roll=D(-11),lean=(D(8),0,D(8),D(8)),facet=3,tilt=.10,wear=.050,tone=-.01,split=2,amp=.18,cuts=[((.9,.7,.8),(.6,.7,.5))])
  r.block((-2.45,-11.8,2.35),(1.05,1.05,.95),yaw=D(16),roll=D(8),lean=(D(8),0,D(8),D(8)),facet=3,tilt=.10,wear=.045,tone=.04,split=2,amp=.18)
  r.bites(8,(.95,1.6),8,keep=lambda p:(p[:,2]>.0)&(p[:,1]>-12.),gap=1.5)
  return _wall(r,v,12.,(-.17,.05))
def wallD(v=.040):
  """岩壁 D「凹龛」：两边两根粗墩子，中间整片凹进去，上面探出一块檐，脚下一个宽台"""
  r=Rock(67); r.clump=.62; r.fl=(.11,1.55,.55)
  r.block((0,-6.6,-1.15),(5.3,7.0,1.5),lean=(D(2),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.08,split=11,amp=.62,dip=(.14,.04),flat=.55,side=0.,clump=.30)                                                     # 后墙，比别的更靠里
  r.block((-4.10,-6.4,.75),(1.35,6.6,1.95),under=6.8,yaw=D(16),roll=D(-3),lean=(D(4),0,D(4),D(3)),top=(.16,.12),facet=3,tilt=.08,wear=.065,tone=.04,split=5,amp=.42,dip=(.22,.05),flat=.55,cuts=[((1.2,3.6,1.8),(.70,.30,.62))])   # 左墩，通到底
  r.block((4.05,-7.7,.70),(1.45,5.2,1.85),under=5.6,yaw=D(-19),roll=D(4),lean=(D(4),0,D(3),D(4)),top=(-.22,.14),facet=3,tilt=.08,wear=.065,tone=.02,split=5,amp=.42,dip=(-.24,.05),flat=.60,cuts=[((-1.1,4.3,1.6),(-.62,.55,.55))])   # 右墩，矮一截
  r.block((-1.45,-1.95,.20),(1.95,2.15,1.45),yaw=D(6),roll=D(-9),lean=(D(3),0,D(4),D(2)),top=(.16,.10),facet=3,tilt=.08,wear=.065,tone=.05,split=3,amp=.36,dip=(.20,.05),flat=.80)   # 檐：左边一块往下探得多，右边一块短，底边都是斜的——不是一根横梁
  r.block((1.80,-1.10,-.15),(1.55,1.40,1.30),yaw=D(-9),roll=D(7),lean=(D(3),0,D(2),D(4)),top=(-.08,.10),facet=3,tilt=.08,wear=.060,tone=.02,split=2,amp=.26,dip=(.14,.05),flat=.80)
  r.block((-.25,-10.6,1.35),(2.65,1.75,1.75),under=2.6,yaw=D(-6),lean=(D(7),0,D(5),D(5)),top=(.06,.09),facet=3,tilt=.08,wear=.060,tone=.02,split=5,amp=.34,dip=(.12,.05),flat=.45,cuts=[((-2.2,1.3,1.4),(-.58,.60,.55))])       # 宽台
  r.block((1.75,-8.35,.35),(.95,1.25,1.05),yaw=D(24),roll=D(-10),lean=(D(6),0,D(5),D(5)),top=(.1,.1),facet=3,tilt=.09,wear=.050,tone=-.03,split=2,amp=.20,flat=.8)
  r.bites(8,(.95,1.6),9,keep=lambda p:(p[:,2]>.0)&(p[:,1]>-12.),gap=1.5); return _wall(r,v,17.,(.14,.04))
def wallE(v=.040):
  """岩壁 E「斜层」：岩层斜着 28 度，像一排往右倒的厚书，一层高过一层，顶上是锯齿"""
  r=Rock(83); r.clump=.55; r.fl=(.11,1.55,.55); dp=(.52,.04)
  r.block((0,-6.7,-1.05),(5.3,7.0,1.5),lean=(D(4),0,0,0),facet=3,tilt=.075,wear=.05,tone=-.07,split=11,amp=.62,dip=dp,flat=.95,side=0.,clump=.30)
  for x,y,z,w,h,d,tn,am in((-4.35,-6.9,.30,1.30,5.6,1.55,.03,.34),(-1.95,-5.9,.85,1.35,6.3,1.70,.05,.40),(.70,-7.2,.55,1.30,5.3,1.60,-.02,.36),(3.05,-5.6,.25,1.25,6.0,1.45,.04,.34)):
    r.block((x,y,z),(w,h,d),under=h+1.2,yaw=D(r.r.uniform(-14,14)),roll=D(-11+r.r.uniform(-3,3)),lean=(D(4),0,D(2),D(3)),top=(.50,.10),facet=3,tilt=.07,wear=.060,tone=tn,split=6,amp=am,dip=(dp[0]+r.r.uniform(-.08,.08),.05),flat=.92,cuts=[((w*.8,h*.8,d*.9),(.62,.52,.58))])
  r.block((2.15,-10.9,1.55),(1.95,1.35,1.45),yaw=D(12),roll=D(-24),lean=(D(8),0,D(7),D(6)),top=(.05,.08),facet=3,tilt=.09,wear=.055,tone=.05,split=3,amp=.22,dip=(.1,.05),flat=.8)      # 滑下来的一大片，还斜着
  r.block((-2.9,-11.3,1.95),(1.45,1.15,1.20),yaw=D(-22),roll=D(9),lean=(D(8),0,D(8),D(8)),facet=3,tilt=.09,wear=.050,tone=.00,split=2,amp=.18,flat=.6)
  r.bites(8,(.95,1.6),10,keep=lambda p:(p[:,2]>.0)&(p[:,1]>-12.),gap=1.5); return _wall(r,v,21.,dp)
def _wall(r,v,seed,dip):
  q=np.random.default_rng(int(seed*13+1))
  h=np.random.default_rng(int(seed*13+2)); W_=h.permutation([1.75,1.25,.95,.75,.60])   # 后墙前面几根背景石柱：宽窄、高低都不一样，一直通到崖脚。贴小方块会像砖墙
  for w,x in zip(W_,np.cumsum(W_*2)-W_-W_.sum()):
    t=h.uniform(-7.2,-1.5); H=h.uniform(1.5,2.6); r.block((x*1.02+h.uniform(-.25,.25),t-H,h.uniform(-.20,.25)),(w*1.08,H,h.uniform(.65,.90)),under=13.-H+t,yaw=h.uniform(-.28,.28),roll=-dip[0]*.35+h.uniform(-.05,.05),lean=(D(3),0,D(4),D(4)),top=(h.choice([-1,1])*h.uniform(.15,.45),.12),facet=3,tilt=.10,wear=.05,tone=h.uniform(-.07,.03),split=3,amp=.34,dip=dip,flat=.60)
  x=-5.7   # 崖脚：一溜塌下来的碎石板，高高低低，把岩壁和地面接上
  while x<5.9:
    w=q.uniform(.55,1.25); r.block((x+w*.6,-12.35+q.uniform(-.25,.45),q.uniform(1.9,4.0)),(w,q.uniform(.45,.95),q.uniform(.8,1.5)),yaw=q.uniform(-.7,.7),roll=q.uniform(-.28,.28),pitch=q.uniform(.02,.30),lean=(D(8),0,D(8),D(8)),facet=2,tilt=.10,wear=.040,tone=q.uniform(-.07,.05),under=1.4,split=int(q.integers(1,4)),amp=.16,flat=.4); x+=w*1.05
  g=r.field((-6.1,-13.4,-1.7),(6.1,2.0,5.7),v,warp=(.20,.24,.05,1.05)).fill(.085).pockets().shallow(.22,.055)
  y=(g.lo[1]+g.v*np.arange(g.d.shape[1]))[None,:,None]; z=(g.lo[2]+g.v*np.arange(g.d.shape[2]))[None,None,:]; rp=((y-.02-np.maximum(0,z+.35)*.52+np.maximum(0,-.50-z)*1.0)*.88).astype(np.float32); g.d=np.maximum(np.minimum(g.d,np.maximum(rp,(z-.28).astype(np.float32))),rp)   # 崖顶朝里的一面削成缓坡：人站在崖边往外看，是长草的坡，不是石头背面；石块之间的凹坑先拿土填平；后沿斜着扎进土里，不露侧面
  return g.turf(th=.17,hang=.60,upmin=.80,seed=seed,ylo=-11.,moss=.40,mth=.07,k=2.)
for w_,sd_ in((wallA,5.),(wallB,8.),(wallC,11.),(wallD,30.),(wallE,33.)): w_.keep=lambda c:(c[:,1]>-13.)&((c[:,2]>-.45)|(c[:,1]>-6.)&(c[:,2]>-.95)|(c[:,1]>-.6)&(c[:,2]>-1.3)); w_.k=1.8; w_.soft=.105; w_.sd=sd_; w_.ground=-99.; w_.foot=-60.; w_.key=(-.6,.35,.45); w_.tint=(.80,.735,.625); w_.fade=(-12.5,-3.,.16)
def talusA(v=.030):
  """崖脚碎石堆：两三块大的、一堆中小的，挡住岩壁和地面的接缝；长 6 米，靠墙放"""
  r=Rock(71); r.fl=(.07,.95,.6); q=r.r
  for x,z,h,hy,yw,ro,sp in((-1.55,.55,1.05,.95,24,-12,3),(.75,.35,.85,1.15,-33,10,2),(2.35,.75,.70,.62,51,14,2),(-2.75,.95,.52,.50,-18,18,1),(-.35,1.45,.58,.46,63,-14,1),(1.45,1.55,.50,.42,12,20,1),(-1.6,1.95,.36,.32,40,-20,1),(.55,2.15,.30,.26,75,12,1),(2.55,1.9,.33,.27,-40,-16,1),(-.75,2.35,.20,.19,10,24,1),(3.05,1.35,.26,.25,33,10,1),(-2.6,1.75,.27,.24,70,-12,1),(1.7,2.35,.17,.16,20,15,1),(-3.25,.55,.30,.34,5,8,1),(0.2,-.2,.9,1.4,8,-6,2)):
    r.block((x,-.05,z),(h,hy,h*q.uniform(.72,.98)),yaw=D(yw),roll=D(ro),pitch=D(q.uniform(-10,10)),lean=(D(8),.08,D(9),D(8)),top=(q.uniform(-.2,.2),q.uniform(0,.2)),facet=3 if h>.5 else 2,tilt=.10,wear=.030 if h>.5 else .020,tone=q.uniform(-.07,.07),under=.7,split=sp,amp=.16,cuts=[((h*.7,hy*.7,h*.6),(.6,.6,.5)),((-h*.7,hy*.75,h*.5),(-.6,.65,.4))][:2 if h>.5 else 1])
  r.bites(14,(.18,.42),2,keep=lambda p:p[:,1]>.1)
  return r.field((-3.9,-.95,-1.3),(3.8,1.9,3.0),v,warp=(.10,.4,.03,1.5)).fill(.06).turf(th=.09,hang=.22,upmin=.88,seed=3.,ylo=.55,moss=0.,mth=.04,k=1.4)
talusA.keep=lambda c:(c[:,1]>-.62)&(c[:,2]>-1.0); talusA.k=1.4; talusA.sd=15.; talusA.ground=0.; talusA.key=(-.6,.35,.45); talusA.tint=(.68,.635,.555)
# ---- 抓着主石 A 的树根：和 rockA 同一个原点，摆在一起用（上面随便长哪种树） ----
def rootA():
  """两棵树干脚下的根：从树干里伸出来，撇开成板根，在平顶上趴一段，再翻过石沿贴着石面往下抓，越往下越细，末梢扎进石缝或土里。
  不走雕刻那一套：沿着路线扫一根圆管，又圆又省面。返回 (近模, 远模)，每个是 位置 法线 贴图(0–1：沿根、绕根、第几条树皮) 遮蔽 面"""
  g=rockA(.034); S=Grid(g.rock,g.lo,g.v,g.t); S.d=np.minimum(S.d,S.blur(.12)-.015)   # 小缝小坎直接跨过去，棱角上贴着真的石面
  N=lambda p:grad(S.d,S.lo,S.v,np.atleast_2d(p).astype(np.float32),.07)[0].astype(float); D=lambda p:float(sample(S.d,S.lo,S.v,np.atleast_2d(p).astype(np.float32))[0])
  def on(p,k=8):
    for _ in range(k): p=p-np.clip(D(p),-.10,.10)*N(p)
    return p
  r=np.random.default_rng(8); L=[]
  def crawl(p,d,length,r0,r1,head=(),wig=.5,fork=()):
    p=on(np.asarray(p,float),30); d=nz(d); st=.06; n=int(length/st); P=list(head); w=r.uniform(0,6.28); f=r.uniform(.9,1.4)
    for i in range(n+1):
      t=i/n; m=N(p); a=r0*(1-t)**.60+r1; P.append((p+m*a*(.56-2.6*max(0.,t-.91)/.09),a,m)); s_=1-max(0.,m[1]); w=np.sin(t*length*f*1.9+f*9)*wig*.24+r.normal(0,.05); d=nz(d+np.array([0,-1.,0])*.36*s_+np.cross(m,d)*w); d=nz(d-m*(d@m)); p=on(p+d*st)
      for t_,k_,l_ in fork:
        if i==int(n*t_): crawl(p,nz(d+np.cross(m,d)*k_*.7),l_,a*.62,r1,[(p+m*a*.30-d*.22,a*.60,m),(p+m*a*.40-d*.08,a*.64,m)],wig*1.2)
      if p[1]<-.34: break
    L.append(P)
  A=np.array([1.02,2.93,-.72]); E=np.array([.10,2.93,-.30])   # 拱树、老树的树干脚（中心）
  def from_trunk(c,R,ax,ang,length,r0,wig=.5,fork=()):
    """ax：树干往哪边斜；ang：往哪边长（0 = 朝镜头 +z，90 = 朝路 +x）"""
    r0*=.84; d=np.array([np.sin(np.radians(ang)),0,np.cos(np.radians(ang))]); q=on(c+d*(R+.32),30); ax=nz(ax); e=nz(d-ax*(d@ax)); at=lambda h,k:c+ax*h+e*k
    crawl(q,d,length,r0,.046,[(at(.80,R-.22),r0*.60,e),(at(.44,R-.10),r0*1.0,nz(e+ax*.2)),(at(.16,R+.05),r0*1.20,nz(d*.8+ax))],wig,fork)
  TA=(.56,.81,-.19); TE=(0,1.,0)
  from_trunk(A,.46,TA,-22,4.6,.145,.9,((.30,.9,1.6),(.52,-.8,1.3)))   # 正面往下抓的一根大的，一直爬到地上
  from_trunk(A,.46,TA, 40,4.0,.125,.8,((.42,-.9,1.3),))
  from_trunk(A,.46,TA, 96,3.5,.135,.8,((.42,.8,1.2),))
  from_trunk(A,.46,TA,150,1.9,.095,.6)
  from_trunk(E,.40,TE,-24,3.4,.135,1.1,((.46,-.8,1.2),))
  from_trunk(E,.40,TE, 30,1.5,.085,.9)
  from_trunk(E,.40,TE,-150,1.4,.090,.5); from_trunk(E,.40,TE,175,1.2,.085,.5)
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
      for b in range(sides+1): w=2*np.pi*b/sides; n=u*np.cos(w)+v*np.sin(w); V.append(q[i]+n*R[i]*(1+.10*np.sin(3*w+l[i]*4))); NN.append(n); U.append((min(l[i]/4.6,1.),b/sides,strip)); C.append(.98-.55*max(0.,-np.cos(w))**.7-.10*(np.cos(w)<.2))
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
      b=b+1 if h[i]<.055 else 0
      if b>3: P=P[:max(i-b+3,2)]; break
    n_=min(len(P)-1,13); return [(p,a,m) if j<len(P)-n_ else (lambda t:(p-m*a*1.25*t**1.6,a*(1-.68*t),m))((j-len(P)+n_+1)/n_) for j,(p,a,m) in enumerate(P)]   # 末梢收细，扎进石头里
  def build(paths,sides,tol,seg):
    paths=[P for P in map(trim,paths) if len(P)>9]
    O=[[],[],[],[],[]]
    for j,P in enumerate(paths):
      T=tube(P,sides(P[len(P)//4][1]),tol,j%3); b=len(O[0]); [O[a].extend(T[a]) for a in range(4)]; O[4]+=[(x+b,y+b,z+b) for x,y,z in T[4]]
    
    V=np.array(O[0]); F=np.array(O[4]); s_=sample(g.d,g.lo,g.v,V.astype(np.float32)); K=(s_[F]>.045).any(1)   # 只露一丝丝的也不要：远看会断成一串黑点
    for T in [collar(A,.46,TA,1,seg,(-22,40,96,150)),collar(E,.40,TE,2,seg,(-24,30,-150,175))]: b=len(V); V=np.concatenate([V,np.array(T[0])]); [O[a].extend(T[a]) for a in(1,2,3)]; F=np.concatenate([F,np.array(T[4])+b]); K=np.r_[K,np.ones(len(T[4]),bool)]
    K=np.repeat(K.reshape(-1,2).any(1),2); F=F[K]; return V,np.array(O[1]),np.array(O[2]),np.array(O[3]),F   # 整片埋在石头里的面不要
  L.sort(key=lambda P:-len(P)*P[len(P)//4][1]); return build(L,lambda a:7 if a>.075 else 5,.018,20),build(L[:9],lambda a:4,.09,9)
rootA.tube=True; rootA.sd=4.
