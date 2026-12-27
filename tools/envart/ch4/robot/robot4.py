#!/usr/bin/env python3
"""园丁机器人的外观（第四章）：一台老式洒水车。造型 → 展开 → 上色 → 写 site/models/ch4_env/robot4.*
  python3 robot4.py        全部重做（约 1 分钟，要 numba、opencv、scipy）
  python3 robot4.py geo    只改了形状、没有增减零件时用，贴图不动
坐标和玩法一致：原点在机器人脚下正中，脸朝 +z。这些位置是玩法定的，不能挪：舱盖转轴 (1.5,1.45,1.93)、舱口 (1.5,.95)、水枪转轴 (±3.4,3.1,.6) 和长度 2.62、小窗 (4.1,1.5)、喇叭 (-3.02,1.6)、眼睛 (±.65,4.4)、嘴 (0,4.06,1.372)。
颜色也有讲究：提示里说「紫色的是耳朵，黄色的是盖子，亮着的是小窗」，喇叭、舱盖、小窗要一直是这三种颜色。"""
import os,sys,time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/..')
from forge import *; from PIL import Image
SITE=HERE+'/../../../../site/models/ch4_env'; W=H=2048; NAME='robot4'; NOMOSS=(); LESS=0.   # 别的小件也用这里的 paint（见 ../tables）：换名字、图的大小、哪些材质不长青苔
ENA,DKT,SAGE,CREAM,BRASS,COPPER,STEEL,RUB,RED,YEL,PUR,PINK,HOSE,WOOD,MOSS,DIAL,GLOW,HOLE,LR,LY,LG,WATER,CANV,PURIN,SOIL=range(25)
X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1); ZF=1.86   # 机身正面
WHEELS=(-2.62,-1.67,-.72,.23,2.74)           # 舱口前面空出来，孩子钻得进去
def wheel(f,x,z,s,turn):
  c,k=math.cos(turn),math.sin(turn); M=np.eye(4); M[:3,:3]=np.array([[c,-k,0],[k,c,0],[0,0,1]]) if s>0 else np.array([[-c,k,0],[k,c,0],[0,0,-1]]); M[:3,3]=(x,.452,z); f.M=M
  q0=f.q; f.q=q0 if s>0 else q0*.42; f.lathe('whl',[(.30,-.21,RUB),(.400,-.21),(.440,-.13),(.440,.13),(.400,.205),(.310,.222),(.288,.180,BRASS),(.262,.200),(.238,.150,CREAM),(.122,.180,BRASS),(.108,.238),(.058,.258,RED),(.046,.290),(0,.303)],(0,0,0),Z,RUB,26,'disc',150,'wheel',b=.016,sharp=52); f.q=q0
  if f.q>.7 and s>0:
    for k in range(5): a=k*1.2566; f.rivet((math.cos(a)*.185,math.sin(a)*.185,.166),Z,.021,BRASS,hex=True)
    for k in range(16):
      a=k*np.pi/8; d=V(math.cos(a),math.sin(a),0); t=V(-d[1],d[0],0)
      g=1-2*(k%2); f.gplate('lug',np.array([(.085,.044),(-.075,.044),(-.075,-.044),(.085,-.044)]),d*.424+Z*g*.052,nz(Z+t*.35*g),nz(np.cross(d,nz(Z+t*.35*g))),.030,.012,RUB,nb=1,dens=120)
  f.M=None
def gauge(f,k,x,y,r,z,an):
  f.lathe('dial%d'%k,[(r+.075,0,BRASS),(r+.075,.045),(r+.040,.090),(r,.085),(r-.014,.045,DIAL),(0,.046)],(x,y,z),Z,BRASS,28,'disc',330,'dial%d'%k,b=.010)
  d=V(math.cos(an),math.sin(an),0); f.gplate('needle',np.array([(-r*.22,-.012),(r*.78,-.004),(r*.80,0),(r*.78,.004),(-r*.22,.012)]),(x,y,z+.054),d,np.cross(Z,d),.010,.003,RED,nb=1,rings=(1.,),dens=260); f.lathe('hub',[(.028,.05),(.026,.075),(0,.082)],(x,y,z),Z,BRASS,8,'disc',260)
  if f.q>.7: f.rivet([(x+math.cos(a)*(r+.057),y+math.sin(a)*(r+.057),z+.068) for a in np.arange(6)*np.pi/3+.5],nz(V(0,0,1)),.012,BRASS)
def bot(f):
  hi=f.q>.7
  # ---- 底盘、机身、铜檐、鼓起来的顶
  f.prism('chas',3.30,1.98,.42,.16,.50,STEEL,.05,.05,(130,90,40)); f.prism('sill',3.25,1.94,.40,.50,.60,BRASS,.03,.03,(130,90,40),cap=(.09,0))
  f.prism('body',3.15,ZF,.42,.60,3.20,ENA,.02,0,(205,140,60),tag='body',ny=3); f.prism('corn',3.27,1.985,.46,3.16,3.33,BRASS,.055,.055,(150,100,40),cap=(.07,.08))
  f.gplate('roof',rr(3.17,1.88,.44,f.n(6,2),1),(0,3.31,0),X,-Z,.33,.31,ENA,nb=5,rings=(1.,.5),dens=150,tag='roof',dome=.03)
  if hi: f.rivet([(x,3.245,1.985) for x in np.arange(-2.75,2.8,.275)]+[(x,.55,1.94) for x in np.arange(-2.75,2.8,.275)],Z,.024,BRASS,.25)
  # 正面：下半截一圈踢脚板、两道竖接缝、右边一块补丁
  f.rplate('kickL',(-1.02,.80,ZF),1.72,.185,.05,.022,.012,DKT,dens=190); f.rplate('kickR',(2.52,.80,ZF),.26,.185,.05,.022,.012,DKT,dens=190)
  f.rplate('strL',(-2.52,2.10,ZF),.085,1.03,.03,.022,.012,DKT,dens=190); f.rplate('strR',(1.02,2.42,ZF),.075,.70,.03,.022,.012,DKT,dens=190)
  if hi:
    f.rivet([(x,.935,ZF+.022) for x in np.arange(-2.62,.66,.27)]+[(x,.935,ZF+.022) for x in(2.34,2.52,2.70)],Z,.022,DKT,.5); f.rivet([(-2.52,y,ZF+.022) for y in np.arange(1.2,3.1,.26)]+[(1.02,y,ZF+.022) for y in np.arange(1.84,3.1,.26)],Z,.022,DKT,.35)
    0
  f.rplate('patch',(2.52,1.36,ZF),.27,.17,.04,.016,.010,SAGE,A=nz(V(1,.07,0)),B=nz(V(-.07,1,0)),dens=260,tag='patch')
  if hi: f.rivet([(2.52+a*.22-b*.009,1.36+b*.12+a*.015,ZF+.016) for a in(-1,1) for b in(-1,1)],Z,.019,STEEL,.9)
  # ---- 肚子上的仪表板
  px,py=-.74,2.06; f.rplate('pback',(px,py,ZF),1.62,1.02,.46,.030,.016,DKT,dens=150); q=rr(1.50,.90,.36,f.n(6,2),0); f.tube('pfrm',np.c_[q+[px,py],np.full(len(q),ZF+.050)],.052,BRASS,8,170,closed=True); f.rplate('panel',(px,py,ZF),1.47,.87,.34,.050,.008,SAGE,nc=6,dens=250,tag='panel')
  z=ZF+.050; gauge(f,0,px-.92,py+.32,.340,z,2.2); gauge(f,1,px+.02,py+.40,.240,z,.9); gauge(f,2,px+.86,py+.32,.300,z,1.75)
  for k,(x0,y0,x1) in enumerate(((px-.92,py-.09,px-.56),(px+.02,py+.09,px-.20),(px+.86,py-.05,px+.30))): f.tube('ptube%d'%k,[(x0,y0,z+.03),(x0,py-.22-.05*k,z+.035),(x0+np.sign(x1-x0)*.09,py-.31-.05*k,z+.035),(x1-np.sign(x1-x0)*.10,py-.31-.05*k,z+.035),(x1,py-.40,z+.035),(x1,py-.50,z+.03)],.021,COPPER,7,170,n=12)
  f.rplate('manif',(px-.10,py-.545,z),.62,.060,.055,.060,.022,COPPER,dens=230)
  f.rplate('name',(px-1.05,py-.58,z),.27,.135,.05,.018,.010,BRASS,dens=420,tag='name'); 
  if hi: f.rivet([(px+a*1.36,py+b*.76,z) for a in(-1,1) for b in(-1,1)],Z,.030,BRASS,.0,hex=True); f.rivet([(px-1.05+a*.235,py-.58,z+.018) for a in(-1,1)],Z,.013,BRASS)
  for k in range(3): x=px+.72+k*.22; f.lathe('tog',[(.055,0),(.055,.018),(.030,.030),(.026,.055),(0,.060)],(x,py-.56,z),Z,BRASS,12,'disc',260); d=nz(V(0,(.75,-.7,.6)[k],1)); f.tube('togl',[V(x,py-.56,z+.045),V(x,py-.56,z+.045)+d*.085],(.012,.017),BRASS,6,200); f.lathe('togb%d'%k,[(.012,.075),(.026,.092),(.024,.115),(0,.124)],(x,py-.56,z+.045),d,(RED,CREAM,RED)[k],8,'disc',200)
  # ---- 三盏灯、散热口
  f.rplate('lampb',(1.62,2.72,ZF),.46,.135,.13,.030,.014,DKT,dens=190)
  for k,m in enumerate((LR,LY,LG)): f.lathe('lamp%d'%k,[(.105,0,BRASS),(.105,.045),(.088,.065),(.080,.055,m),(.074,.085),(.050,.112),(0,.125)],(1.34+k*.28,2.72,ZF+.030),Z,BRASS,14,'disc',250,'lamp',sharp=30)
  f.rplate('vfrm',(2.30,2.13,ZF),.50,.36,.09,.040,.018,DKT,dens=190); f.rplate('vhol',(2.30,2.13,ZF),.42,.285,.05,.043,.002,HOLE,nb=1,dens=100)
  for k in range(5): y=1.905+k*.112; a=nz(V(0,.80,.60)); f.rplate('slat%d'%k,(2.30,y,ZF+.040),.415,.062,.012,.014,.006,ENA,B=a,A=X,nb=1,nc=1,dens=190)
  # ---- 舱口：黄铜圈、黑洞、折叠踏脚
  f.lathe('hatch',[(.80,0,DKT),(.80,.030),(.735,.040),(.725,.070,BRASS),(.700,.100),(.620,.100),(.600,.060),(.595,.022,HOLE),(0,.020)],(1.5,.95,ZF),Z,DKT,36,'disc',190,'hatch')
  if hi: f.rivet([(1.5+math.cos(a)*.765,.95+math.sin(a)*.765,ZF+.034) for a in np.arange(14)*2*np.pi/14+.22],Z,.022,DKT,.4)
  for s in(-1,1): f.tube('stpR',[(1.5+s*.30,.32,1.95),(1.5+s*.30,.20,2.06),(1.5+s*.30,.115,2.18),(1.5+s*.30,.115,2.42)],.020,STEEL,7,120,n=8)
  f.rplate('stp',(1.5,.125,2.31),.37,.105,.02,.030,.010,WOOD,B=-Z,nb=1,dens=170)
  # ---- 轮子和挡泥板
  for k,x in enumerate(WHEELS): wheel(f,x,2.02,1,.3+k*1.1); f.arc('fend',(x,.45,0),.545,14,166,1.90,2.37,ENA,.05,14,150,BRASS)
  if hi:
    for k,x in enumerate((-2.5,-1.25,0,1.25,2.5)): wheel(f,x,-1.90,-1,k*.9)
  # ---- 喇叭（紫色的耳朵）：牵牛花样子的老式喇叭
  ax=nz(V(-.10,.10,1)); o=V(-3.02,1.60,1.62); fl=lambda t,w: 1+.060*ss(.45,1.,w)*np.cos(8*t); fi=lambda t,w: 1+.060*ss(.55,0.,w)*np.cos(8*t)
  f.lathe('hornO',[(.085,0),(.080,.12),(.105,.26),(.170,.40),(.300,.55),(.470,.665),(.590,.715)],o,ax,PUR,32,'strip',150,'hornO',mod=fl,sharp=60); f.lathe('hornI',[(.590,.715,BRASS),(.612,.728),(.600,.748),(.570,.742,PURIN),(.425,.672),(.245,.545),(.115,.370),(.070,.200),(0,.190)],o,ax,PURIN,32,'disc',210,'hornI',mod=fi,sharp=50)
  f.lathe('hornB',[(.17,-.02),(.17,.05),(.115,.09),(.115,.15),(.09,.17)],o,ax,BRASS,20,'strip',150); f.tube('hornT',[o+V(0,0,-.02),V(-3.02,1.60,1.45),V(-2.98,1.56,1.20),V(-2.90,1.50,1.05)],.085,BRASS,10,120,n=6)
  # ---- 右边的铜水罐：亮着的小窗、箍、铆缝、水位管
  T=V(4.1,0,.70); f.lathe('tkbase',[(1.05,-.02),(1.06,.06),(1.06,.30),(1.01,.38),(.96,.40)],T,Y,DKT,36,'strip',110,sharp=30); f.lathe('tank',[(.965,.38),(.965,1.45),(.965,2.62)],T,Y,COPPER,36,'strip',165,'tank',sharp=70); f.lathe('tkdome',[(1.00,2.56,BRASS),(1.015,2.60),(1.015,2.66),(.985,2.70),(.935,2.715,COPPER),(.86,2.765),(.70,2.835),(.45,2.895),(.20,2.92),(.185,2.925,BRASS),(.185,2.975),(.150,3.0),(0,3.012)],T,Y,COPPER,36,'disc',130,'tkdome',sharp=60)
  for y in(.50,): f.lathe('tkband',[(.968,y-.05),(1.005,y-.045),(1.012,y),(1.005,y+.045),(.968,y+.05)],T,Y,BRASS,36,'strip',120,sharp=60)
  an=lambda a,r,y: T+V(math.sin(a)*r,y,math.cos(a)*r)
  if hi:
    for a in(-.98,1.02,2.6): f.rivet([an(a+e,.966,y) for y in np.arange(.68,2.5,.175) for e in(-.045,.045)],V(math.sin(a),0,math.cos(a)),.021,COPPER,.35)
    f.rivet([an(a,1.013,2.63) for a in np.arange(-1.5,1.9,.2)],V(0,0,1),.020,BRASS,.0)
  f.lathe('win',[(.70,-.16,COPPER),(.70,-.02),(.665,.02,BRASS),(.665,.075),(.630,.110),(.500,.110),(.475,.070),(.470,.035,GLOW),(0,.045)],(4.1,1.5,1.66),Z,BRASS,40,'disc',230,'win')
  for A,B in((X,Y),(Y,-X)): f.rplate('winx',(4.1,1.5,1.70),.475,.022,.006,.030,.012,BRASS,A=A,B=B,nb=1,rings=(1.,),dens=170)
  if hi: f.rivet([(4.1+math.cos(a)*.588,1.5+math.sin(a)*.588,1.77) for a in np.arange(10)*2*np.pi/10+.31],Z,.026,BRASS,.0,hex=True)
  a=-.80; f.tube('sight',[an(a,1.045,.98),an(a,1.045,2.22)],.040,WATER,10,200,tag='sight')
  for y in(.94,2.26): f.lathe('sfit',[(.066,-.055),(.070,0),(.066,.055)],an(a,1.045,y),Y,BRASS,12,'strip',150); f.tube('sfit2',[an(a,.95,y),an(a,1.045,y)],.032,BRASS,7,120)
  f.tube('pipeA',[(2.55,3.45,-.15),(2.62,3.86,-.15),(2.95,4.00,-.10),(3.62,4.00,.12),(3.98,3.84,.30),(4.02,3.30,.42),(4.02,2.86,.42)],.095,COPPER,9,120,n=18); f.lathe('flng',[(.17,0),(.17,.045),(.125,.07),(.115,.11),(.10,.115)],(4.02,2.865,.42),Y,BRASS,12,'strip',120,sharp=50); f.lathe('flng',[(.17,0),(.17,.045),(.125,.07),(.115,.11),(.10,.115)],(2.55,3.62,-.15),Y,BRASS,12,'strip',120,sharp=50)
  # ---- 水枪的肩座
  for s in(-1,1): f.lathe('shl',[(.44,-.10),(.44,-.02),(.39,.03),(.30,.06),(.27,.12)],(s*3.14,3.02,.6),V(s,.12,0),BRASS,20,'strip',110,sharp=40)
  # ---- 左边墙上：水管盘、小铲子、小耙子
  R0=V(-3.16,1.86,-.62); f.lathe('reel',[(.56,0,DKT),(.56,.03),(.20,.05),(.17,.05,STEEL),(.17,.30),(.50,.31,DKT),(.50,.335),(.14,.355,BRASS),(.12,.40),(0,.41)],R0,-X,DKT,26,'disc',110,'reel')
  for k in range(3): t=np.arange(f.n(20,8))*2*np.pi/f.n(20,8); r=.27+.075*(k%3); f.tube('coil%d'%k,np.stack([np.full(len(t),R0[0]-.17-.02*k),R0[1]+np.sin(t)*r,R0[2]+np.cos(t)*r],-1),.042+.03*(k==2),HOSE,6,120,closed=True)
  f.tube('hosd',[R0+V(-.20,-.42,.05),R0+V(-.21,-.66,.12),R0+V(-.20,-.90,.02),R0+V(-.16,-1.02,-.22)],.036,HOSE,8,110,n=10)
  if hi:
    for z,k in((.34,0),(.72,1)):
      f.tube('hook',[(-3.14,2.62,z),(-3.24,2.60,z),(-3.27,2.66,z)],.014,STEEL,5,90,n=4); f.tube('hand',[(-3.215,2.56,z),(-3.215,2.10,z)],(.026,.034,.024),WOOD,8,150,tag='wood')
      if k==0: f.gplate('trow',np.array([(-.085,.0),(-.095,-.16),(-.055,-.32),(0,-.42),(.055,-.32),(.095,-.16),(.085,0)])[::1],(-3.205,2.00,z),Z,Y,.014,.006,STEEL,nb=1,rings=(1.,.5),dens=170); f.tube('neck',[(-3.215,2.12,z),(-3.235,2.05,z),(-3.215,1.94,z)],.014,STEEL,6,90,n=4)
      else:
        f.tube('neck',[(-3.215,2.12,z),(-3.215,1.96,z)],.014,STEEL,6,90); f.rplate('rake',(-3.22,1.95,z),.13,.020,.008,.022,.008,STEEL,A=Z,B=Y,nb=1,rings=(1.,),dens=120)
        for q in range(5): f.tube('tine',[(-3.225,1.94,z-.11+q*.055),(-3.24,1.84,z-.11+q*.055),(-3.30,1.79,z-.11+q*.055)],(.010,.009,.004),STEEL,5,70,n=3)
  # ---- 脖子、脑袋
  f.lathe('nckp',[(1.06,3.58),(1.06,3.66),(.99,3.69),(.90,3.695)],V(0,0,.2),Y,BRASS,28,'strip',110,sharp=40); f.lathe('nck',[(.90,3.56),(.90,3.72),(.84,3.735),(.84,3.80)],V(0,0,.2),Y,STEEL,28,'strip',110,sharp=40)
  f.gplate('head',rr(1.42,.735,.46,f.n(6,3),0),(0,4.36,.10),X,Y,1.16,.30,ENA,nb=4,dens=190,tag='head',side=130); f.gplate('hedb',rr(1.42,.735,.46,f.n(6,3),0),(0,4.36,.10),-X,Y,1.02,.34,ENA,nb=3,dens=70,side=70)
  q=rr(1.43,.745,.465,f.n(6,3),0); f.tube('hseam',np.c_[q+[0,4.36],np.full(len(q),.10)],.026,BRASS,6,90,closed=True)
  f.rplate('face',(0,4.37,1.26),1.24,.565,.36,.085,.030,SAGE,nc=6,dens=260,tag='face'); q=rr(1.255,.58,.375,f.n(6,2),0); f.tube('frim',np.c_[q+[0,4.37],np.full(len(q),1.272)],.034,BRASS,7,150,closed=True)
  for s in(-1,1):
    f.lathe('eyeb',[(.450,0,DKT),(.450,.020),(.425,.028),(.415,.060,BRASS),(.385,.100),(.330,.112),(.296,.088),(.284,.050),(.284,.0,HOLE),(0,.001)],(s*.65,4.40,1.345),Z,BRASS,40,'disc',250,'eyeb',sharp=34)
    if hi: f.rivet([(s*.65+math.cos(a)*.436,4.40+math.sin(a)*.436,1.368) for a in np.arange(8)*np.pi/4+.39],Z,.013,BRASS)
    f.arc('visr',(s*.65,4.415,0),.50,20 if s>0 else 50,130 if s>0 else 160,1.30,1.60,ENA,.036,14,190,BRASS,.018)
    f.lathe('chek',[(.150,0,BRASS),(.150,.014),(.132,.020,PINK),(.09,.034),(0,.040)],(s*.985,4.035,1.340),Z,PINK,18,'disc',240,'chek',sharp=40)
    f.lathe('earb',[(.38,-.05),(.38,.05),(.335,.085),(.24,.10),(.235,.165),(.205,.18,RED),(.200,.235),(.150,.275),(0,.29)],(s*1.40,4.36,.10),V(s,0,0),BRASS,22,'disc',150,'earb',sharp=40)
    if hi: f.rivet([(s*1.462,4.36+math.sin(a)*.30,.10+math.cos(a)*.30) for a in np.arange(6)*np.pi/3],V(s,0,0),.022,BRASS)
  if hi: f.rivet([(a*1.10,4.37+b*.43,1.345) for a in(-1,1) for b in(1,)],Z,.022,BRASS,hex=True)
  # ---- 头顶的小花园：铜边的浅盆、土、青苔；喷壶嘴天线
  f.prism('tray',1.26,.92,.34,4.98,5.13,BRASS,.03,.03,(120,90,50),o=(0,.12),cap=(.05,0)); f.gplate('soil',rr(1.21,.87,.31,f.n(5,2),1),(0,5.08,.12),X,-Z,.13,.10,MOSS,nb=3,rings=(1.,.6,.3),dens=80,dome=.06)
  f.tube('ant',[(.80,5.05,-.25),(.82,5.42,-.25),(.88,5.74,-.20),(1.02,5.95,-.06),(1.20,6.02,.10)],(.055,.046,.040),COPPER,10,130,n=14); f.lathe('antr',[(.040,0,BRASS),(.060,.05),(.170,.21),(.205,.235),(.205,.255),(.190,.262),(0,.285)],(1.19,6.015,.09),nz(V(.62,.35,.72)),BRASS,18,'disc',200,'rose2',sharp=40); f.lathe('antb',[(.10,5.12),(.10,5.18),(.065,5.21)],V(.80,0,-.25),Y,BRASS,14,'strip',110)
def arm(f):
  """水枪：从原点往 +z 伸 2.62 米"""
  f.lathe('ball',[(.06,-.35),(.20,-.29),(.31,-.17),(.35,0),(.31,.17),(.24,.255),(.225,.30),(.225,.36),(.19,.38)],(0,0,0),Z,BRASS,22,'strip',130,sharp=60,tag='ball')
  P=[]; 
  for k in range(9): z=.36+k*.158; P+=[(.165,z),(.222,z+.045),(.222,z+.085),(.165,z+.135)]
  f.lathe('bell',P+[(.165,1.80)],(0,0,0),Z,CANV,18,'strip',130,sharp=80,tag='bell'); f.lathe('clmp',[(.20,1.755),(.235,1.765),(.240,1.81),(.235,1.86),(.20,1.87)],(0,0,0),Z,BRASS,18,'strip',140,sharp=80); f.lathe('clmp',[(.20,.33),(.235,.34),(.240,.385),(.235,.43),(.20,.44)],(0,0,0),Z,BRASS,18,'strip',140,sharp=80)
  f.lathe('noz',[(.17,1.86),(.185,1.93),(.205,2.05),(.285,2.24),(.405,2.425),(.455,2.475)],(0,0,0),Z,RED,28,'strip',170,'noz',sharp=50); f.lathe('rose',[(.440,2.465,BRASS),(.480,2.478),(.488,2.510),(.480,2.550),(.440,2.565),(.425,2.555),(.30,2.590),(.15,2.608),(0,2.614)],(0,0,0),Z,BRASS,32,'disc',230,'rose',sharp=50)
  f.tube('levr',[(0,.20,2.0),(0,.34,2.02),(0,.46,1.94),(0,.52,1.84)],(.020,.018,.026),BRASS,7,110,n=8); f.lathe('levb',[(.02,0),(.045,.02),(.045,.06),(0,.085)],(0,.51,1.86),nz(V(0,.5,-1)),RED,10,'disc',120)
  if f.q>.7:
    for k in(-1,1): f.rivet((k*.338,0,0),V(k,0,0),.075,STEEL,hex=True)
def lid(f):
  """舱盖：原点在上边的转轴，盖子往下挂"""
  o=V(0,-.50,.055); f.lathe('lidm',[(.675,0,BRASS),(.685,.030),(.670,.062),(.610,.070),(.600,.058,YEL),(.590,.066),(.42,.098),(.20,.116),(.185,.118,BRASS),(.175,.150),(.10,.165),(0,.170)],o,Z,YEL,38,'disc',240,'lid',sharp=30); f.lathe('lidk',[(.675,0),(.40,.004),(0,.004)],o,-Z,DKT,24,'disc',50)
  if f.q>.7: f.rivet([(math.cos(a)*.642,-.5+math.sin(a)*.642,.122) for a in np.arange(12)*np.pi/6+.26],Z,.024,BRASS,.0,hex=True)
  for k in range(5): a=k*1.2566+np.pi/2; d=V(math.cos(a),math.sin(a),0); f.tube('spok',[o+V(0,0,.150),o+d*.30+V(0,0,.185)],(.026,.020),RED,7,120)
  t=np.arange(f.n(22,10))*2*np.pi/f.n(22,10); f.tube('hwhl',np.stack([np.cos(t)*.31,-.5+np.sin(t)*.31,np.full(len(t),.242)],-1),.034,RED,7,150,closed=True)
  for s in(-1,1): f.rplate('hing',(s*.26,-.035,.030),.055,.115,.03,.045,.014,BRASS,nb=1,nc=1,dens=150); f.tube('hpin',[(s*.26-.075,.045,.050),(s*.26+.075,.045,.050)],.036,STEEL,9,130)
# ================================================================ 上色
RAMP={ENA:[(0,(.008,.046,.052)),(.25,(.016,.112,.122)),(.5,(.034,.232,.236)),(.75,(.092,.420,.392)),(1.,(.38,.70,.62))],DKT:[(0,(.005,.028,.034)),(.25,(.010,.064,.074)),(.5,(.020,.130,.142)),(.75,(.055,.250,.245)),(1.,(.27,.50,.46))],
 SAGE:[(0,(.05,.075,.055)),(.28,(.19,.255,.185)),(.55,(.43,.52,.37)),(.8,(.66,.72,.52)),(1.,(.88,.90,.72))],CREAM:[(0,(.09,.05,.02)),(.3,(.34,.235,.12)),(.55,(.64,.52,.32)),(.8,(.84,.75,.52)),(1.,(.97,.92,.76))],
 BRASS:[(0,(.030,.012,.003)),(.28,(.170,.078,.013)),(.55,(.480,.255,.045)),(.8,(.800,.520,.130)),(1.,(1.,.830,.400))],COPPER:[(0,(.030,.008,.004)),(.28,(.165,.040,.015)),(.55,(.440,.125,.045)),(.8,(.740,.290,.120)),(1.,(1.,.590,.330))],
 STEEL:[(0,(.012,.015,.018)),(.3,(.040,.050,.056)),(.55,(.085,.102,.110)),(.8,(.230,.255,.260)),(1.,(.55,.58,.57))],RUB:[(0,(.030,.027,.026)),(.3,(.060,.054,.050)),(.55,(.100,.090,.080)),(1.,(.250,.220,.185))],
 RED:[(0,(.060,.004,.004)),(.28,(.260,.014,.012)),(.55,(.640,.045,.028)),(.8,(.860,.160,.085)),(1.,(1.,.50,.34))],YEL:[(0,(.16,.060,.006)),(.28,(.520,.250,.014)),(.55,(.890,.540,.036)),(.8,(.985,.740,.130)),(1.,(1.,.91,.48))],
 PUR:[(0,(.022,.006,.050)),(.28,(.095,.028,.190)),(.55,(.250,.090,.440)),(.8,(.470,.240,.680)),(1.,(.78,.58,.90))],PINK:[(0,(.16,.02,.04)),(.4,(.62,.13,.17)),(.7,(.88,.30,.32)),(1.,(1.,.62,.58))],
 HOSE:[(0,(.006,.022,.008)),(.4,(.035,.130,.030)),(.7,(.110,.290,.060)),(1.,(.38,.58,.20))],WOOD:[(0,(.030,.012,.005)),(.35,(.130,.058,.024)),(.65,(.320,.165,.070)),(1.,(.60,.38,.19))],MOSS:[(0,(.012,.030,.008)),(.35,(.050,.115,.018)),(.65,(.150,.260,.040)),(1.,(.40,.52,.12))],
 DIAL:[(0,(.30,.25,.16)),(.5,(.78,.74,.62)),(1.,(.96,.95,.88))],GLOW:[(0,(.60,.22,.03)),(.5,(1.,.62,.20)),(1.,(1.,.90,.58))],HOLE:[(0,(.004,.003,.003)),(.5,(.018,.013,.011)),(1.,(.080,.055,.040))],LR:[(0,(.18,.008,.008)),(.5,(.70,.035,.030)),(1.,(1.,.46,.38))],LY:[(0,(.28,.12,.01)),(.5,(.92,.55,.05)),(1.,(1.,.92,.55))],LG:[(0,(.02,.10,.02)),(.5,(.10,.50,.10)),(1.,(.60,.95,.50))],
 WATER:[(0,(.02,.12,.20)),(.5,(.10,.42,.60)),(1.,(.80,.95,1.))],CANV:[(0,(.030,.018,.012)),(.35,(.110,.062,.036)),(.65,(.270,.170,.098)),(1.,(.52,.38,.24))],PURIN:[(0,(.040,.012,.080)),(.3,(.20,.075,.36)),(.6,(.52,.30,.70)),(.85,(.82,.66,.84)),(1.,(.98,.92,.86))],SOIL:[(0,(.02,.01,.005)),(1.,(.2,.12,.06))]}
GLOSS={ENA:.50,DKT:.46,SAGE:.44,CREAM:.44,BRASS:.92,COPPER:.90,STEEL:.72,RUB:.10,RED:.54,YEL:.52,PUR:.54,PINK:.50,HOSE:.24,WOOD:.10,MOSS:.02,DIAL:.62,GLOW:.60,HOLE:.02,LR:.66,LY:.66,LG:.66,WATER:.66,CANV:.12,PURIN:.46,SOIL:.02}
METAL=(BRASS,COPPER,STEEL); COAT=(ENA,DKT,SAGE,CREAM,RED,YEL,PUR,PINK,PURIN)
dab=lambda n,w=.05: ss(-w,w,n)-.5
def decal(tag,u,P,v,c,g,hh,mat,NN):
  """各个零件自己的图案。u 是零件上的平面坐标；改 v（深浅）、c（直接上色的盖层 [(量, 颜色)…]）、g（光泽）、hh（凹凸）"""
  x,y=u[:,0],u[:,1]; r=np.hypot(x,y); a=np.arctan2(y,x); lay=[]
  if tag.startswith('dial'):   # 表盘：彩色弧、刻度、小图（水滴、太阳、小芽）、玻璃反光
    k=int(tag[4]); R=(.340,.240,.300)[k]-.014; f=mat==DIAL; q=r/R; an=np.degrees(a)%360; s=(230-an)%360; on=(s<280)&f; v[f]=.74-.30*ss(.70,1.,q[f])+.10*y[f]/R+.05*NN(6.)[f]
    for a0,a1,col in((0,95,(.07,.30,.10)),(95,190,(.85,.48,.05)),(190,280,(.62,.045,.030))): lay.append(((on&(s>=a0+2)&(s<a1-2)&(q>.80)&(q<.92))*.92*ss(-.35,-.1,NN(14.)),col))
    t=(s+3.5)%28; lay.append((on*(np.abs(t-3.5)*q*R*np.pi/180<.0046)*(q>.60)*(q<.76)*.9,(.03,.02,.018))); t=(s+3.5)%7; lay.append((on*(np.abs(t-3.5)*q*R*np.pi/180<.0022)*(q>.68)*(q<.76)*.75,(.05,.035,.03)))
    X_,Y_=x/R,(y/R+.40)
    if k==0: w=np.hypot(X_,Y_+.04)-.13; w=np.where(Y_>-.02,np.abs(X_)/(1-np.clip((Y_+.02)/.30,0,.999))**.8-.125,w); lay.append((f*ss(.012,-.012,w),(.04,.24,.46)))
    elif k==1: w=np.hypot(X_,Y_); ry=(np.cos(np.arctan2(Y_,X_)*8)>.25)&(w>.17)&(w<.27); lay.append((f*np.maximum(ss(.135,.115,w),ry*1.),(.80,.33,.02)))
    else:
      w=np.minimum(np.hypot((X_-.11),(Y_-.05-.4*(X_-.11)))/.13,np.hypot((X_+.11),(Y_-.05+.4*(X_+.11)))/.13)+0; w=np.minimum(np.abs(np.hypot(X_-.02-.0,Y_)*0+w),9); lay.append((f*np.maximum(ss(1.08,.9,np.minimum(np.hypot((X_-.12)/.14,(Y_-.07-.45*(X_-.12))/.065),np.hypot((X_+.12)/.14,(Y_-.07+.45*(X_+.12))/.065))),(np.abs(X_)<.018)*(Y_<.08)*(Y_>-.17)),(.05,.27,.06)))
    lay.append((f*.42*ss(.05,0.,np.abs((x+y*.55)/R+.30+.10*q)-.10)*ss(.95,.80,q)*(y>-.2*R),(1.,.98,.92))); g[f]=.62
  elif tag=='panel':   # 仪表板：一圈手描的线、正中一枚小苗徽记（和门厅马赛克是同一个）
    d=np.maximum(np.abs(x)-1.47+.34,0),np.maximum(np.abs(y)-.87+.34,0); e=.34-np.hypot(*d); e=np.where((d[0]==0)|(d[1]==0),np.minimum(1.47-np.abs(x),.87-np.abs(y)),e); wr=ss(-.34,-.12,NN(3.6)); lay.append((ss(.010,.006,np.abs(e-.135))*wr*.9,(.020,.120,.125))); lay.append((ss(.0055,.0025,np.abs(e-.160))*wr*.7,(.62,.09,.04)))
    X_,Y_=(x-.86)/.20,(y+.22)/.20
  elif tag=='name':
    f=mat==BRASS; bx=ss(.008,.004,np.abs(np.maximum(np.abs(x)-.225,np.abs(y)-.098))); lf=np.minimum(np.hypot((x-.060)/.062,(y-.018-.35*(x-.060))/.027),np.hypot((x+.060)/.062,(y-.018+.35*(x+.060))/.027)); l=np.maximum(ss(1.12,.92,lf),(np.abs(x)<.007)*(y<.02)*(y>-.075)); v-=.36*np.maximum(bx,l*0)*f; lay.append((l*f,(.030,.165,.060))); hh-=.0015*np.maximum(bx,l)
  elif tag=='patch':   # 谁在补丁上画了一朵小雏菊
    X_,Y_=x+.02,y-.022; q=np.hypot(X_,Y_); t=np.arctan2(Y_,X_)+.2; pt=.030+.060*np.abs(np.cos(t*4))**.6; lay.append((((np.abs(X_+.012*np.sin(Y_*30))<.0055)*(Y_<-.04)*(Y_>-.135))*.9,(.05,.24,.07))); lay.append((ss(1.1,.85,np.hypot((X_-.036)/.034,(Y_+.098-.5*(X_-.036))/.014))*.9,(.06,.29,.08))); lay.append((ss(.006,-.002,q-pt)*(q>.02)*.95,(.93,.92,.86))); lay.append((ss(.003,-.002,np.abs(q-pt+.002)-.0015)*.35,(.35,.36,.38))); lay.append((ss(.028,.023,q),(.90,.50,.03)))
  elif tag=='bodyL':   # 左边墙上一圈描线
    Z_,Y_=P[:,2]+.10,P[:,1]-1.98; ax_,ay_=np.abs(Z_)-1.33,np.abs(Y_)-.93; e=np.where((ax_>0)&(ay_>0),np.hypot(np.maximum(ax_,0),np.maximum(ay_,0))-.14,np.maximum(ax_,ay_)-.14); lay.append((ss(.0105,.0060,np.abs(e))*(P[:,0]<-3.1)*ss(-.36,-.10,NN(3.1))*.80,(.80,.70,.46)))
  elif tag=='hatch':   # 舱口里面：画出来的纵深，深处透一点暖光和两根管子
    f=mat==HOLE; q=r/.60; v[f]=(.18+.50*ss(.75,1.,q)*(y<0)+.10*ss(.8,1.,q))[f]; lay.append((f*.75*np.exp(-(((x-.05)/.30)**2+((y+.02)/.26)**2)),(.42,.17,.045)))
    for x0 in(-.24,.27): t=np.abs(x-x0)/.055; lay.append((f*(t<1)*(q<.93)*.9,(.055,.028,.016))); lay.append((f*np.exp(-((t-.35)/.25)**2)*(t<1)*(q<.93)*.5,(.34,.14,.05)))
    lay.append((f*ss(.84,.99,q)*.8,(.006,.004,.004)))
  elif tag=='wheel':
    f=mat==CREAM; v+=.20*f+.10*(mat==RUB); t=np.abs(((a/(2*np.pi/5)+.5)%1)-.5)*2; e=np.hypot((r-.185)/.036,(np.abs(((a/(2*np.pi/5)))%1-.5)*2*np.pi/5*r)/.040); hol=ss(1.12,.90,e)*f; lay.append((hol*.94,(.012,.010,.010))); v+=.12*np.exp(-((e-1.28)/.16)**2)*f; hh-=.010*hol; lay.append((ss(.008,.004,np.abs(r-.245))*f*0,(0,0,0)))
  elif tag in('rose','rose2'):
    s=1. if tag=='rose' else .43; f=(mat==BRASS)&(r<.42*s); hol=np.zeros(len(r))
    for n_,q in((1,0.),(6,.125),(12,.235),(18,.335)):
      for k in range(n_): t=k*2*np.pi/n_+q*3; hol=np.maximum(hol,ss(.0225*s,.0165*s,np.hypot(x-math.cos(t)*q*s,y-math.sin(t)*q*s)))
    lay.append((hol*f*.96,(.012,.008,.006))); hh-=.006*hol*f; v+=.07*f
  elif tag=='hornI':
    f=mat==PURIN; q=r/.86; v[f]=(.86-.66*ss(.16,.92,q)+.10*np.cos(8*a)*ss(.35,.95,q)+.05*NN(9.))[f]; lay.append((f*ss(.24,.06,q)*.9,(.020,.008,.022))); lay.append((f*.55*np.exp(-((q-.30)/.10)**2),(.95,.72,.30)))
  elif tag=='hornO': v+=.10*np.cos(8*x/.59)*ss(.35,.95,y/1.02)
  elif tag=='lid':   # 舱盖：黄漆，一圈磨损的深色斜纹
    f=mat==YEL; wr=ss(-.40,-.18,NN(4.)); lay.append((f*ss(.013,.007,np.abs(r-.575))*wr*.85,(.060,.034,.018))); lay.append((f*ss(.006,.002,np.abs(r-.545))*wr*.7,(.060,.034,.018))); v+=f*(.10*ss(.34,.52,r)-.10*ss(.36,.22,r))
  elif tag=='win':
    f=mat==GLOW; v[f]=(.95-.62*ss(.10,.47,r)-.16*(y<-.10)+.05*NN(5.))[f]; lay.append((f*.35*ss(.02,-.02,y+.10+.018*np.sin(x*22)),(.30,.60,.62))); lay.append((f*.45*ss(.05,0,np.abs(x+y*.6+.20)-.05)*(r<.42),(1,1,.95)))
  elif tag=='sight': v[:]=.30+.55*ss(.5,1.,np.cos(x/.040*1.+.6)); lay.append(((y>.86)*.80,(.75,.82,.80))); lay.append((ss(.012,.004,np.abs(y-.86))*.9,(1.,1.,1.)))
  elif tag=='eyeb': f=mat==HOLE; v[f]=.3
  elif tag=='chek': f=mat==PINK; v[f]=(.66-.18*ss(.05,.14,r)+.14*np.exp(-(((x+.04)/.04)**2+((y-.045)/.03)**2)))[f]
  elif tag=='lamp': f=np.isin(mat,(LR,LY,LG)); v[f]=(.48+.42*np.exp(-(((x+.025)/.026)**2+((y-.032)/.020)**2))-.16*ss(.05,.09,r)+.14*np.exp(-(((x-.02)/.05)**2+((y+.045)/.025)**2)))[f]
  elif tag=='face':
    e=np.minimum(1.24-np.abs(x),.565-np.abs(y)); wr=ss(-.34,-.12,NN(3.6)); lay.append((ss(.008,.004,np.abs(np.where((np.abs(x)>.88)&(np.abs(y)>.205),.36-np.hypot(np.abs(x)-.88,np.abs(y)-.205),e)-.085))*wr*.75,(.020,.120,.125)))
  elif tag=='bodyF':   # 机身右半边一圈奶油色描线
    X_,Y_=P[:,0],P[:,1]; e=np.maximum(np.abs(X_-1.985)-.875,np.abs(Y_-2.385)-.575); q=np.hypot(np.maximum(np.abs(X_-1.985)-.735,0),np.maximum(np.abs(Y_-2.385)-.435,0))-.14; e=np.where((np.abs(X_-1.985)>.735)&(np.abs(Y_-2.385)>.435),q,e); lay.append((ss(.0085,.0045,np.abs(e))*(P[:,2]>1.8)*ss(-.36,-.10,NN(3.1))*.85,(.80,.70,.46)))
  return lay
def paint(C,R,occ_tri,rs=1):
  t0=time.time(); I=np.full((H,W),-1,np.int32); B=np.zeros((H,W,2),np.float32); off=0; tab=[]; seen=set(); FF=[];OF=0;PP=[];NN_=[];UU=[]
  for ci,c in enumerate(C):
    if c['key'] in seen: continue
    seen.add(c['key']); uv=uvpx(c,R); i,b=raster(uv,c['F'],W,H); m=i>=0; I[m]=i[m]+off; B[m]=b[m]; tab.append((off,len(c['F']),ci)); off+=len(c['F']); FF.append(c['F']+OF); OF+=len(c['P']); PP.append(c['P']);NN_.append(c['N']);UU.append(c['U'])
  FF,PP,NN_,UU=(np.concatenate(a) for a in(FF,PP,NN_,UU)); mt=np.concatenate([C[t[2]]['mat'] for t in tab]); ed=np.concatenate([C[t[2]]['edge'] for t in tab]); ch=np.concatenate([np.full(t[1],k) for k,t in enumerate(tab)]); M=I>=0; T=I[M]; b=B[M]; w=np.c_[1-b.sum(1),b]; f=FF[T]; P=(PP[f]*w[...,None]).sum(1); N=nz((NN_[f]*w[...,None]).sum(1)); U=(UU[f]*w[...,None]).sum(1); mat=mt[T]; cid=ch[T]; print('  铺开 %.0f 万像素 %.0fs'%(M.sum()/1e4,time.time()-t0))
  # 离棱多远（米）：每块图自己算
  dE=np.full((H,W),9.,np.float32);dC=dE.copy();DN=np.ones((H,W),np.float32); EE=np.zeros((H,W)); EE[M]=ed[T]; CI=np.full((H,W),-1); CI[M]=cid
  for k,t in enumerate(tab):
    c=C[t[2]]; uv=uvpx(c,R); x0,y0=np.maximum(uv.min(0).astype(int)-3,0); x1,y1=uv.max(0).astype(int)+4; s=(slice(y0,y1),slice(x0,x1)); q=CI[s]==k; d=R[c['key']][2]; DN[s][q]=d
    for sg,A in((1,dE),(-1,dC)):
      e=q&(EE[s]*sg>0)
      if e.any(): z=cv2.distanceTransform((~e).astype(np.uint8),cv2.DIST_L2,5)/d; A[s][q]=z[q]
  e=dE[M]; ec=dC[M]; dn=DN[M]
  # 遮蔽：半分辨率打射线，再放大
  yy,xx=np.nonzero(M); hf=(yy%2==0)&(xx%2==0); ao=occ(P[hf],N[hf],occ_tri,hemi(40),.16,1.5,0.,3.1); from scipy.ndimage import distance_transform_edt as edt; A=np.ones((H//2,W//2,2),np.float32); m2=np.zeros((H//2,W//2),bool); A[yy[hf]//2,xx[hf]//2]=ao; m2[yy[hf]//2,xx[hf]//2]=1; ix=edt(~m2,return_distances=False,return_indices=True); A=A[ix[0],ix[1]]; A=cv2.GaussianBlur(A,(0,0),.9); A=cv2.resize(A,(W,H),interpolation=cv2.INTER_LINEAR)[M]; a1,a2=A[:,0].copy(),A[:,1].copy(); q=np.isin(cid,[k for k,t in enumerate(tab) if C[t[2]]['tag']=='ball']); a1[q]=1.; a2[q]=.85   # 球头会转，不画死的暗
  print('  遮蔽 %.0fs'%(time.time()-t0))
  cache={}
  def Nz(fr,sd=0,o=3,sy=None):
    k=(fr,sd,o,sy)
    if k not in cache: cache[k]=nz3(P,fr,sy if sy else fr,fr,sd+3.,o)
    return cache[k]
  big=Nz(.75,1,2); mid=Nz(2.6,2); fin=Nz(7.,3); hf_=Nz(22.,4,2); str_=Nz(15.,5,2,1.1); vert=ss(.75,.35,np.abs(N[:,1]))
  met=np.isin(mat,METAL); coat=np.isin(mat,COAT); drp=drips(P,N,np.array(DRIP,float)) if DRIP else np.zeros(len(P))
  # 深浅：大面分明暗 → 笔触 → 棱上提亮 → 缝里压暗
  v=.50+.11*N[:,1]+.05*big+.060*dab(mid)+.050*dab(fin)+.035*hf_+.035*str_*vert+.05*ss(.4,3.2,P[:,1])
  brk=.45+.55*ss(-.25,.2,Nz(6.,7)); v+=.17*np.exp(-(e/.011)**2)*brk+.055*np.exp(-(e/.055)**2); v-=.16*np.exp(-(ec/.012)**2); v-=.34*(1-ss(.35,.98,a1))+.26*(1-ss(.25,.95,a2)); v-=.10*ss(.55,.15,P[:,1])
  v=np.maximum(v,.10); c=np.zeros((len(P),3),np.float32); g=np.zeros(len(P),np.float32); hh=.0060*mid*(~met)+.0016*fin+.0004*hf_+np.where(mat==COPPER,.0050*Nz(8.,9,2),0)+np.where(mat==ENA,.0080*Nz(1.6,11,2),0); LAY=[]
  for k,t in enumerate(tab):
    tg=C[t[2]]['tag']
    if tg:
      s=cid==k; vv,gg,h_=v[s].copy(),np.full(s.sum(),-1.,np.float32),hh[s].copy(); ly=decal(tg,U[s],P[s],vv,None,gg,h_,mat[s],lambda fr: nz3(P[s],fr,fr,fr,31.,3)); v[s]=vv; hh[s]=h_; g[s]=np.where(gg>=0,gg+2,0); LAY.append((s,ly))
  for m,rp in RAMP.items(): s=mat==m; c[s]=ramp(v[s],rp); g[s]=np.where(g[s]>1.5,g[s]-2,GLOSS[m])
  for s,ly in LAY:
    q=c[s]
    for am,col in ly: am=np.clip(np.asarray(am,np.float32),0,1)[:,None]; q=q*(1-am)+am*np.array(col,np.float32)
    c[s]=q
  mix=lambda am,col: c*(1-am[:,None])+am[:,None]*np.asarray(col,np.float32)
  # 掉漆：棱上和几处磕碰露出底漆，再里面是铁；雨水从铆钉往下淌锈印
  fade=lambda fr: ss(.34,.13,fr/dn); n9=Nz(9.,13)*fade(9.); n24=Nz(24.,14,2)*fade(24.); wd=np.clip(9./dn,.035,.16); chip=(1.02-e/.026)*.50+.95*n9+.50*n24-.30*(mat==YEL)-.12*(mat==PUR)-LESS*np.isin(mat,(SAGE,CREAM)); sp=Nz(4.2,15)+.22*n24-.10*np.isin(mat,(YEL,RED))-.40*(mat==PUR)-.05*(mat==SAGE)-LESS*.6*np.isin(mat,(SAGE,CREAM)); s1=(a1>.5)*1.; z=np.maximum(ss(.60-wd,.60+wd,chip),ss(.455-wd*.6,.455+wd*.6,sp)*s1*.9)*coat; pr=np.maximum(ss(.44-wd,.44+wd,chip),ss(.405-wd*.6,.405+wd*.6,sp)*s1)*coat*(mat!=PURIN); pc=np.where(np.isin(mat,(ENA,DKT))[:,None],np.array([.36,.44,.33]),np.array([.58,.50,.36])).astype(np.float32); c=mix(pr*.55,pc); v2=.42+.35*n24+.25*n9; c=mix(z*.92,ramp(v2,[(0,(.040,.016,.008)),(.5,(.150,.066,.032)),(1.,(.34,.22,.14))])); g=g*(1-.75*z)*(1-.25*pr); hh-=.0022*z+.0010*pr
  rust=np.clip(drp*(.75+.6*Nz(30.,16,2)),0,1)*(coat|(mat==STEEL)); c=mix(rust*.62,np.array([.210,.080,.026])); g*=1-.5*rust
  # 缝里和脚下的灰土；铜绿；朝上的地方一层薄青苔
  dirt=np.clip((1-ss(.40,.92,a1))*.85+ss(.75,.18,P[:,1]+.25*mid)*.42,0,1)*ss(-.45,.15,mid+.2)*(mat!=HOLE)*(mat!=DIAL)*(mat!=GLOW); c=mix(dirt*.42,np.array([.050,.046,.026])); g*=1-.45*dirt
  pat=np.clip((1-ss(.45,.95,a1))*1.05+.55*ss(.05,.45,Nz(3.2,18))+.65*ss(.10,.5,Nz(9.,19,2,1.4))*ss(2.0,2.6,P[:,1])-.18,0,1)*(mat==COPPER); c=mix(pat*.55,np.array([.115,.300,.245])); g*=1-.55*pat; pb=np.clip((1-ss(.40,.92,a1))*.9+.35*ss(.15,.5,Nz(5.,20))-.10,0,1)*(mat==BRASS); c=mix(pb*.45,np.array([.085,.070,.026])); g*=1-.40*pb
  up=ss(.55,.92,N[:,1]); ms=ss(.02,.22,up*(.62+.75*Nz(2.3,21)+.35*Nz(11.,22,2))+.55*(1-a1)*up-.42)*(~np.isin(mat,(DIAL,GLOW,HOLE,RUB,WATER,YEL)+NOMOSS))*(P[:,1]>.2); c=mix(ms*.88,ramp(.42+.5*Nz(16.,23,2)+.25*n24,RAMP[MOSS])); g*=1-.95*ms; hh+=.004*ms*(1+Nz(28.,24,2))
  warm=ss(-.1,.45,big)[:,None]; c*=1+warm*np.array([.07,.015,-.05],np.float32)
  c=np.clip(c,.0025,.96); g=np.clip(g,0,1); print('  上色 %.0fs'%(time.time()-t0))
  O=np.zeros((H,W,4),np.float32);HH=np.zeros((H,W),np.float32); O[M]=np.c_[srgb(c),g]; HH[M]=hh; ix=edt(~M,return_distances=False,return_indices=True); O=O[ix[0],ix[1]]; HH=HH[ix[0],ix[1]]; DD=DN[ix[0],ix[1]]; dx=cv2.Sobel(HH,cv2.CV_32F,1,0,ksize=3)/8*DD; dy=cv2.Sobel(HH,cv2.CV_32F,0,1,ksize=3)/8*DD; Q=np.stack([-dx,-dy,np.ones_like(dx)],-1); Q=cv2.resize(Q,(W//2,H//2),interpolation=cv2.INTER_AREA); Q/=np.linalg.norm(Q,axis=-1,keepdims=True)
  Image.fromarray((np.clip(O,0,1)*255+.5).astype(np.uint8),'RGBA').save(SITE+'/'+NAME+'.webp',quality=88,alpha_quality=70,method=5,exact=True); Image.fromarray(((Q*.5+.5)*255+.5).astype(np.uint8)).save(SITE+'/'+NAME+'n.webp',quality=84,method=5); Image.fromarray((np.clip(O[...,:3],0,1)*255+.5).astype(np.uint8)).save('/home/claude/w4n/'+NAME+'.png')
EMI={GLOW:255,LR:110,LY:110,LG:110,WATER:40}; SHARE=('whl','lug','fend','rivet','winx','sfit','flng','shl','hing','spok','tine','tog','clmp','eyeb','visr','chek','earb')
def mesh(C,R,tri):
  P,N,U,K,F=[],[],[],[],[];o=0
  for c in C:
    n=len(c['P']); k=np.zeros((n,4)); k[:,0]=1.
    if c['key'].startswith(SHARE): k[:,0]=.45+.55*occ(c['P'],c['N'],tri,hemi(24),.16,1.5,0.,1.)[:,1]
    for m,e in EMI.items(): k[np.unique(c['F'][c['mat']==m]),2]=e/255
    P.append(c['P']);N.append(c['N']);U.append(uvpx(c,R)/[W,H]);K.append(k);F.append(c['F']+o);o+=n
  P,N,U,K,F=(np.concatenate(a) for a in(P,N,U,K,F)); return dict(p=P,n=N,u=U,c=K,i=F)
def make(q):
  G={}
  for nm,fn in(('bot',bot),('arm',arm),('lid',lid)): f=Forge(q); fn(f); G[nm]=f
  return G
def build(geo=False):
  t=time.time(); A=make(1.); B=make(.42); allC=[c for f in A.values() for c in f.C]; global DRIP; DRIP=A['bot'].drip; f_=HERE+'/rects.json'
  if geo: R={k:(v[0],v[1],v[2],v[3],v[4],bool(v[5])) for k,v in json.load(open(f_)).items()}
  else: R=pack(allC,W,H); json.dump(R,open(f_,'w'),default=lambda o:o.item())
  # 射线场景：机身 + 合着的舱盖；水枪会动，不算
  sc=[(c['P'],c['F']) for c in A['bot'].C]+[(c['P']+[1.5,1.45,1.93],c['F']) for c in A['lid'].C]; o=0;PP=[];FF=[]
  for p,i in sc: PP.append(p);FF.append(i+o);o+=len(p)
  tri=bvh(np.concatenate(PP),np.concatenate(FF)); self_={'bot':tri}
  for k in('arm','lid'): p=np.concatenate([c['P'] for c in A[k].C]); o=np.cumsum([0]+[len(c['P']) for c in A[k].C]); self_[k]=bvh(p+[0,9.,0],np.concatenate([c['F']+o[i] for i,c in enumerate(A[k].C)]))
  if not geo: paint(allC,R,tri)
  O={}
  for k in A: O[k]=mesh(A[k].C,R,self_[k]); O[k+'_f']=mesh([c for c in B[k].C if c['key'] in R],R,self_[k])
  write(SITE+'/robot4.wasm',O)
  for k,m in O.items(): print(k,len(m['i']),'面',len(m['p']),'点',m['p'].min(0).round(2),m['p'].max(0).round(2))
  print('%.0f 秒'%(time.time()-t),{f:os.path.getsize(SITE+'/'+f)//1024 for f in('robot4.wasm','robot4.webp','robot4n.webp')},'KB')
if __name__=='__main__': build('geo' in sys.argv[1:])
