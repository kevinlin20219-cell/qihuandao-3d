#!/usr/bin/env python3
"""金色铁件（第四章）：苗床上的大花笼、上下两只大轮阀、三向转盘、水位尺。写 site/models/ch4_env/iron4.*
  python3 iron4.py        全部重做（约 1 分钟）
  python3 iron4.py geo    只改了形状、没有增减零件时用，贴图不动
造型和上色的工具借 ../forge.py、../robot/robot4.py。每件的原点和玩法里那个点一致。
玩法定死的位置：花笼的六根肋走 CGF 这条线（藤蔓 cageP 照着它爬）；手轮半径 .55，绕自己的 z 轴转；转盘指针朝 -z 是「门前水池」，三个接口在半径 1.15、夹角 1.1 弧度；
水位尺三根水柱在 z=.8、0、-.8，宽 .14、.30、.56，底在 -.75，绿线在 0。
三个地方的颜色从头到尾一致：高水塔蓝、门前水池绿、地下水池紫。只画它们是什么，不画哪个水面低（那是题目）。"""
import os,sys,time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE+'/..',HERE+'/../robot']
import robot4 as K; from robot4 import *; from robot4 import X,Y,Z; HERE=os.path.dirname(os.path.abspath(__file__))   # robot4 里也有个 HERE，不改回来会把排布表写到机器人那边
K.W,K.H=2048,1024; K.NAME='iron4'; W,H=K.W,K.H
STN=30; RAMP.update({STN:[(0,(.050,.048,.040)),(.3,(.170,.165,.140)),(.6,(.370,.360,.310)),(1.,(.70,.69,.62))]}); GLOSS.update({STN:.03}); K.NOMOSS=tuple(k for k in range(50) if k not in(STN,DKT)); K.LESS=.34
BLU,GRN,VIO=(.055,.230,.480),(.060,.290,.110),(.235,.110,.400); INK=(.020,.060,.066)
def blade(f,key,path,side,w,mat,dens=240,vein=.3,tip=.06):
  """铸出来的叶子：沿 path 走，往 side 两边展开，正反两面"""
  c=smooth(np.asarray(path,float),f.n(9,4)); a=nz(side); m=len(c); T=np.linspace(0,1,m); hw=w*np.maximum(np.sin(np.pi*np.clip(.10+.90*T**.8,0,1)),tip*(1-T)); t=nz(np.gradient(c,axis=0)); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
  for sg in(1,-1):
    P=[];N=[];U=[];F=[]
    for i in range(m):
      n=nz(np.cross(t[i],a))
      for s in(-1,0,1): P.append(c[i]+a*hw[i]*s+n*(abs(s)**1.4*hw[i]*vein+sg*.004)); N.append(nz(n*sg-a*np.sign(s)*vein*1.1*abs(s)**.4*sg)); U.append((hw[i]*s,l[i]))
    for i in range(m-1):
      for j in range(2): b=i*3+j; F+=[(b,b+1,b+3),(b+1,b+4,b+3)]
    f.add(key,np.array(P),np.array(N),np.array(U),F,mat,None,dens,'leaf')
def ball(f,key,p,r,mat,seg=8): f.lathe(key,[(math.sin(a)*r,-math.cos(a)*r) for a in np.linspace(0,np.pi,f.n(4,3))],p,Y,mat,seg,'strip',240,sharp=90)
def bolts(f,o,axis,R,k,r,mat=BRASS,off=0.):
  a,b,c=perp(axis); f.rivet([np.asarray(o)+(a*math.cos(t)+b*math.sin(t))*R for t in np.arange(k)*2*np.pi/k+off],c,r,mat,hex=True)
# ---------------------------------------------------------------- 花笼
RAD=lambda t:1.50+.42*np.sin(t*1.75)-1.40*t**2.4
HY=lambda t:.45+4.35*t**.92
TY=lambda y:(max(y-.45,0)/4.35)**(1/.92)
CGF=lambda a,t:V(np.cos(a)*RAD(t),HY(t),np.sin(a)*RAD(t))
def on(a,s,y):
  """花笼面上的点：离肋 a 沿箍走 s 米、高 y"""
  r=RAD(TY(y)); return V(math.cos(a+s/r)*r,y,math.sin(a+s/r)*r)
def ring6(f,key,y,r,w,mat,n=12,seg=8,dens=170):
  """一圈箍分成六段，六段共用一块图"""
  for k in range(6): t=np.linspace(k*np.pi/3+.52,(k+1)*np.pi/3+.52,f.n(n,6)+1); f.tube(key,np.stack([np.cos(t)*r,np.full(len(t),y),np.sin(t)*r],-1),w,mat,seg,dens,cap=False)
def cage(f):
  hi=f.q>.7; T1,T2=.36,.70; y1,y2=HY(T1),HY(T2); r1,r2=RAD(T1),RAD(T2)
  for k in range(6):
    a=k*np.pi/3+.52; out=V(math.cos(a),0,math.sin(a)); up=V(-math.sin(a),0,math.cos(a)); o=out*1.5; T=np.linspace(.03,.985,f.n(21,10)); Q=np.array([V(math.cos(a)*q,HY(t),math.sin(a)*q) for t,q in((t,1.5+(RAD(t)-1.5)*ss(.03,.17,t)) for t in T)]); tn=nz(np.gradient(Q,axis=0)); no=nz(np.cross(up,tn)); no=np.where((no@out)[:,None]<0,-no,no)
    f.tube('rib',Q,.047,BRASS,9,200,cap=False,tag='rib'); f.tube('ribo',Q+no*.046,.0165,BRASS,6,130,cap=False)
    # 莲叶脚：铸铁盘、四颗大螺丝、三片往外翻的叶子
    f.lathe('foot',[(.19,.455),(.195,.470),(.195,.505),(.180,.520),(.125,.535),(.098,.570),(.082,.640),(.074,.760,BRASS),(.096,.775),(.102,.805),(.096,.835),(.070,.850),(.066,.905),(.052,.925)],o,Y,ENA,12,'strip',220,sharp=62,tag='foot')
    if hi: bolts(f,o+Y*.512,Y,.158,4,.021,BRASS,a+.785)
    for s,L in((0,1.),(-1.05,.82),(1.05,.82)): d=out*math.cos(s)+up*math.sin(s); blade(f,'fleaf',[o+Y*.555+d*.075,o+Y*(.70)+d*.092,o+Y*(.80+.04*L)+d*(.115+.03*L),o+Y*(.83+.03*L)+d*(.17+.05*L),o+Y*(.775)+d*(.215+.05*L)],np.cross(Y,d),.062*L,ENA,240)
    # 肋和箍的接头：铸铁套、铜环、正面一朵小铜花
    for t,s in((T1,1.),(T2,.82)):
      c=CGF(a,t); ax=nz(CGF(a,t+.01)-CGF(a,t-.01)); n_=nz(np.cross(up,ax)); n_=n_ if n_@out>0 else -n_; L=.165*s
      f.lathe('sleev%d'%(s<1),[(.046,-L),(.064,-L+.004),(.068,-L+.030),(.060,-L+.042,DKT),(.062,-L*.4),(.076,-.045),(.076,.045),(.062,L*.4),(.060,L-.042,BRASS),(.068,L-.030),(.064,L-.004),(.046,L)],c,ax,BRASS,10,'strip',230,sharp=75,tag='slv')
      if hi: f.lathe('flor',[(.082*s,0),(.086*s,.010),(.070*s,.024),(.036*s,.016,RED if s==1. else YEL),(.030*s,.034),(0,.042)],c+n_*.070,n_,BRASS,12,'disc',330,'flor',sharp=95,mod=lambda th,w:1+.17*np.abs(np.cos(th*3))*(1-w)**.4)
    # 涡卷撑：从肋上长出来，托住下面那道箍；一大一小两个卷，岔口一片叶子
    for s in(-1,1):
      g=lambda P,w: np.array([on(a,s*x,y1-.10+y) for x,y in P])
      f.tube('scrl',g([(.0,-.90),(.050,-.68),(.140,-.43),(.270,-.255),(.420,-.165),(.545,-.185),(.590,-.275),(.535,-.350),(.455,-.330),(.445,-.262),(.490,-.245)],1),(.012,.021,.020,.019,.018,.017,.016,.015,.014,.013,.020),BRASS,5,230,n=28)
      f.tube('scrs',g([(.095,-.545),(.205,-.475),(.285,-.525),(.290,-.605),(.225,-.640),(.175,-.600),(.200,-.560)],1),(.017,.016,.015,.014,.013,.013,.018),BRASS,5,230,n=17)
      if hi: p=g([(.100,-.500),(.150,-.560),(.185,-.665),(.165,-.760)],1); blade(f,'sleaf',p,nz(np.cross(nz(p[-1]-p[0]),out)),.036,BRASS,260)
    # 箍的花边：两道箍中间一串小圆环
    m=6; w=np.pi/3/m
    for j in range(m):
      b=a+(j+.5)*w; d=V(math.cos(b),0,math.sin(b)); e=V(-math.sin(b),0,math.cos(b)); q=np.linspace(0,2*np.pi,f.n(12,7)+1)[:-1]; rr_=.0735; f.tube('link',d*r1+Y*y1+np.cos(q)[:,None]*e*rr_+np.sin(q)[:,None]*Y*rr_,.0125,BRASS,4,190,closed=True)
      if hi: ball(f,'bead',d*r1+Y*y1,.024,YEL if j%2 else RED,6)
    # 箍上、两根肋正中：一朵珐琅小郁金香
    b=a+np.pi/6; d=V(math.cos(b),0,math.sin(b)); e=V(-math.sin(b),0,math.cos(b)); p=d*r1+Y*(y1+.11); c_=(PINK,YEL)[k%2]
    f.tube('tstm',[p,p+Y*.10,p+Y*.20],(.020,.014,.016),BRASS,6,170); f.lathe('tulp%d'%(k%2),[(.012,.18,BRASS),(.040,.20),(.046,.215,c_),(.072,.262),(.074,.310),(.058,.360),(.062,.385),(.050,.372),(.0,.30)],p,Y,c_,14,'strip',260,sharp=70,tag='tulp',mod=lambda th,w:1+.10*np.cos(3*th)*ss(.35,.8,w))
    if hi: [blade(f,'tleaf',[p+Y*.02+e*s_*.012,p+Y*.10+e*s_*.050,p+Y*.17+e*s_*.095,p+Y*.175+e*s_*.140],d,.026,BRASS,240) for s_ in(-1,1)]
  for d,w,m,key in((.092,.029,BRASS,'hpA'),(-.092,.029,BRASS,'hpA'),(.128,.012,DKT,'hpB'),(-.128,.012,DKT,'hpB')): ring6(f,key,y1+d,r1,w,m,10,7 if m==BRASS else 4)
  for d,w,m,key in((.0,.027,BRASS,'hpC'),(-.062,.012,DKT,'hpD'),(.062,.012,DKT,'hpD')): ring6(f,key,y2+d,r2,w,m,9,6 if m==BRASS else 4)
  # 顶冠：接住六根肋的铜圈、一圈翻开的叶子、瓜棱小圆顶
  f.lathe('crnA',[(0,4.655),(.40,4.665),(.500,4.690),(.560,4.735),(.575,4.765),(.575,4.835),(.560,4.860),(.500,4.880),(.440,4.885)],(0,0,0),Y,BRASS,30,'strip',190,sharp=34,tag='crnA')
  f.lathe('crnB',[(.445,4.875),(.450,4.900),(.420,4.985),(.330,5.075),(.215,5.130),(.125,5.165)],(0,0,0),Y,DKT,36,'strip',190,sharp=60,tag='crnB',mod=lambda th,w:1+.045*np.abs(np.cos(th*6))*np.sin(np.pi*np.clip(w*1.05,0,1)))
  f.lathe('crnC',[(.120,5.150),(.150,5.165),(.155,5.190),(.120,5.215),(.070,5.240),(.060,5.290),(.098,5.330),(.110,5.365),(.098,5.400),(.050,5.430),(.044,5.520)],(0,0,0),Y,BRASS,18,'strip',220,sharp=40)
  for k in range(12):
    a=k*np.pi/6+.26; d=V(math.cos(a),0,math.sin(a)); big=k%2==0; L=1. if big else .78; blade(f,'cleaf',[d*.545+Y*4.850,d*(.575+.02*L)+Y*(4.93+.03*L),d*(.60+.06*L)+Y*(4.98+.06*L),d*(.65+.09*L)+Y*(4.98+.06*L),d*(.68+.10*L)+Y*(4.945+.03*L)],np.cross(Y,d),.075*L,BRASS,240)
  if hi:
    for k in range(12): a=k*np.pi/6; f.rivet((math.cos(a)*.577,4.80,math.sin(a)*.577),V(math.cos(a),0,math.sin(a)),.022,BRASS)
  # 太阳：前后两面都是眯着眼笑的脸；一长一短的光芒
  c=V(0,5.775,0)
  for s in(1,-1):
    f.lathe('sunF',[(.275,.0,BRASS),(.285,.030),(.270,.056),(.246,.060,YEL),(.225,.075),(.16,.108),(.08,.124),(0,.128)],c,Z*s,YEL,28,'disc',560,'sun',sharp=40)
    f.lathe('sunN',[(.030,.110),(.028,.128),(.016,.146),(0,.150)],c-Y*.012,Z*s,YEL,10,'disc',300,sharp=80)
    for k in range(12):
      a=k*np.pi/6+np.pi/12*0; d=V(math.sin(a)*s,math.cos(a),0); e=np.cross(Z*s,d); w=k%2
      if w: blade(f,'rayW',[c+Z*s*.010+d*(.25+.30*t_)+e*.026*math.sin(t_*8.2) for t_ in np.linspace(0,1,7)],e,.044,YEL,230,.12)
      else: q=np.array([(.262,.052),(.262,-.052),(.30,-.056),(.605,-.004),(.605,.004),(.30,.056)]); f.gplate('rayS',q,c,d,e,.032,.012,BRASS,nb=1,rings=(1.,),dens=230)
# ---------------------------------------------------------------- 手轮
def wheel4(f):
  """原点在轮心，面朝 +z；红的那根辐条和红手柄看得出转了多少"""
  hi=f.q>.7; r=.55; m=f.n(54,24); t=np.arange(m)*2*np.pi/m; f.tube('rim',np.stack([np.cos(t)*r,np.sin(t)*r,0*t],-1),.042,BRASS,9,230,closed=True)
  for k in range(6):
    a=k*np.pi/3+np.pi/2; d,e=V(math.cos(a),math.sin(a),0),V(-math.sin(a),math.cos(a),0); f.tube('spkR' if k==0 else 'spk',[d*.075,d*.20+e*.030+Z*.012,d*.34+e*.018,d*.45-e*.012,d*.525-e*.012],(.040,.030,.022,.023,.034),RED if k==0 else BRASS,8,230,n=9)
    if k: tt=nz(-d*.0+e); f.lathe('rimc',[(.040,-.072),(.052,-.068),(.054,-.050),(.047,-.040),(.047,.040),(.054,.050),(.052,.068),(.040,.072)],d*(r-.0045),tt,BRASS,10,'strip',230,sharp=80)
  f.lathe('hubF',[(.118,-.050),(.128,-.040),(.128,.020),(.116,.036),(.088,.044,DKT),(.084,.058),(.066,.062,BRASS),(.060,.092),(.046,.100),(0,.104)],(0,0,0),Z,BRASS,22,'disc',330,'hubF',sharp=40); f.lathe('hubB',[(.118,.050),(.060,.062),(.055,.090),(0,.092)],(0,0,0),-Z,DKT,14,'disc',90,sharp=40)
  if hi: bolts(f,(0,0,.040),Z,.102,6,.013,BRASS,.26)
  p=V(0,r,0); f.lathe('knbS',[(.048,-.046),(.052,-.030),(.052,.040),(.030,.052),(.024,.075)],p,Z,BRASS,12,'strip',220,sharp=45); f.lathe('knb',[(.026,.070),(.050,.080),(.062,.105),(.060,.150),(.048,.200),(.052,.225),(.040,.250),(0,.262)],p,Z,RED,16,'strip',250,sharp=60,tag='knb')
# ---------------------------------------------------------------- 阀体：手轮朝 +z，轮轴在 (0,hy)，立管在 z=zc
def body(f,hy,zc,y0,front):
  """front：轮轴箱的前沿到哪（手轮的背面）"""
  hi=f.q>.7; o=V(0,0,zc)
  f.lathe('flg',[(.235,y0),(.250,y0+.008),(.250,y0+.042),(.238,y0+.050),(.150,y0+.054),(.128,y0+.075),(.120,y0+.12)],o,Y,DKT,22,'strip',210,sharp=40,tag='flg')
  if hi: bolts(f,o+Y*(y0+.050),Y,.200,8,.021)
  yb=y0+.32; f.lathe('bulb',[(.122,y0+.10),(.122,y0+.13),(.142,y0+.140,BRASS),(.150,y0+.155),(.142,y0+.170,DKT),(.165,yb-.11),(.215,yb-.04),(.226,yb+.02),(.205,yb+.09),(.150,yb+.150),(.142,yb+.160,BRASS),(.152,yb+.175),(.142,yb+.190,DKT),(.118,yb+.20)],o,Y,DKT,22,'strip',230,sharp=44,tag='bulb')
  f.lathe('plq',[(.098,0),(.104,.006),(.104,.016),(.096,.022),(.088,.016,CREAM),(0,.018)],o+V(0,yb+.012,.212),Z,BRASS,24,'disc',520,'plq',sharp=50)
  if hi: [f.rivet((s*.215,yb+.012,zc+.02),V(s,0,0),.030,BRASS,hex=True) for s in(-1,1)]
  return yb
def house(f,hy,z0,z1):
  """轮轴箱：横着的铸铁鼓，前面一圈螺丝，轴从中间伸出来"""
  o=V(0,hy,z0); L=z1-z0; f.lathe('hous',[(0,-.030),(.090,-.028),(.165,.0),(.185,.040),(.188,L-.125),(.215,L-.120,BRASS),(.222,L-.112),(.222,L-.080),(.212,L-.072),(.140,L-.066,DKT),(.110,L-.040),(.084,L-.030,BRASS),(.080,L-.004),(.040,L)],o,Z,DKT,24,'strip',210,sharp=36,tag='hous')
  if f.q>.7: bolts(f,V(0,hy,z1-.074),Z,.180,8,.017)
def minig(f,p,s=1.):
  """箱顶上的小压力表"""
  p=np.asarray(p,float); f.tube('mgs',[p-Y*.13,p-Y*.05],.018,COPPER,7,160); f.lathe('mgn',[(.030,-.012),(.032,.0),(.030,.012)],p-Y*.115,Y,BRASS,6,'strip',160); n=nz(V(0,.18,1)); f.lathe('mgd',[(.070,-.028),(.088,-.020),(.090,.022),(.080,.036),(.070,.030,DIAL),(0,.022)],p,n,BRASS,20,'disc',420,'mgd',sharp=40)
def vdown(f):
  hi=f.q>.7; hy,zc=.95,-.09; f.prism('plin',.36,.31,.03,-.06,.115,STN,.022,0,(170,140,90),(0,zc+.02),4,'stn'); yb=body(f,hy,zc,.115,.08); f.lathe('neck',[(.116,yb+.19),(.112,hy-.14)],(0,0,zc),Y,DKT,16,'strip',160); house(f,hy,-.235,.085); minig(f,(0,hy+.33,-.10))
  for s in(-1,1):   # 左右两根铜管：接头、弯头，钻进地里
    f.lathe('nut',[(.088,.170),(.118,.175),(.118,.215),(.098,.222),(.098,.246),(.120,.250),(.120,.290),(.088,.296)],(0,yb,zc),V(s,0,0),BRASS,12,'strip',220,sharp=40); f.tube('cpip',[(s*.28,yb,zc),(s*.46,yb,zc),(s*.585,yb-.035,zc),(s*.635,yb-.15,zc),(s*.640,-.12,zc)],.080,COPPER,11,190,n=14,tag='cpip'); f.lathe('ccol',[(.080,-.03),(.098,-.026),(.102,0),(.098,.026),(.080,.03)],(s*.640,.10,zc),Y,BRASS,14,'strip',200,sharp=40)
def vup(f):
  hy,zc=1.10,-.35; f.tube('rise',[(0,-1.2,zc),(0,-.6,zc),(0,.02,zc)],.115,COPPER,11,120,cap=False); yb=body(f,hy,zc,.02,.0); f.tube('elb',[(0,yb+.18,zc),(0,hy-.20,zc),(0,hy-.05,zc+.045),(0,hy,zc+.16)],(.112,.112,.118,.125),DKT,13,190,n=11,cap=False); house(f,hy,-.200,-.045); minig(f,(0,hy+.33,-.12))
  f.tube('stmU',[(0,hy,-.06),(0,hy,.0)],.040,BRASS,9,120); f.lathe('hdl',[(.0,-.014),(.036,-.010),(.040,.010),(.030,.020),(0,.024)],(0,yb+.012,zc-.235),-Z,BRASS,12,'strip',160,sharp=50)
# ---------------------------------------------------------------- 三向转盘
def dial4(f):
  hi=f.q>.7; f.lathe('dbas',[(.87,-.06),(.87,.060),(.845,.085),(.70,.095)],(0,0,0),Y,STN,30,'strip',130,sharp=36,tag='dbas'); f.lathe('dfot',[(.745,.085),(.755,.095),(.755,.125),(.735,.138),(.655,.150),(.600,.195),(.575,.215)],(0,0,0),Y,DKT,32,'strip',170,sharp=36)
  f.lathe('drum',[(.580,.205),(.552,.24),(.545,.45),(.580,.505)],(0,0,0),Y,DKT,64,'strip',170,sharp=60,tag='drum',mod=lambda th,w:1+.022*np.abs(np.cos(th*12))-.011)
  f.lathe('dcol',[(.575,.490),(.600,.500,BRASS),(.612,.516),(.600,.532,DKT),(.640,.555),(.725,.590,BRASS),(.770,.605),(.790,.635),(.790,.675),(.774,.708),(.742,.722),(.722,.716),(.716,.704)],(0,0,0),Y,DKT,40,'strip',190,sharp=36,tag='dcol'); f.lathe('face',[(.720,.704),(.36,.706),(0,.707)],(0,0,0),Y,CREAM,36,'disc',430,'face')
  if hi: bolts(f,(0,.135,0),Y,.700,12,.022); f.rivet([(math.cos(a)*.791,.655,math.sin(a)*.791) for a in np.arange(24)*np.pi/12],Y,.0,BRASS) if False else None
  f.lathe('dhub',[(.110,.704),(.112,.718),(.095,.728),(.060,.734),(.055,.76)],(0,0,0),Y,BRASS,18,'strip',220,sharp=40)
  for i in(-1,0,1):   # 三根铜管从盘座接到三个彩色接口
    a=i*1.1; d=V(-math.sin(a),0,-math.cos(a)); f.lathe('dnut',[(.105,.52),(.135,.53),(.135,.585),(.112,.595),(.105,.62)],V(0,.235,0),d,BRASS,12,'strip',200,sharp=40); f.tube('dpip',[d*.56+Y*.235,d*.78+Y*.235,d*.95+Y*.200,d*1.10+Y*.130],.082,COPPER,11,190,n=9)
    f.lathe('cup',[(.265,-.10),(.270,.0),(.262,.020),(.215,.045),(.190,.080),(.186,.170),(.225,.195,BRASS),(.252,.205),(.256,.245),(.244,.262),(.216,.262),(.206,.240),(.200,.200)],d*1.15,Y,DKT,22,'strip',210,sharp=36,tag='cup')
    if hi: bolts(f,d*1.15+Y*.022,Y,.240,6,.017,BRASS,.3)
    f.lathe('lcap',[(.150,.428),(.186,.430),(.194,.442),(.186,.456),(.130,.470),(.070,.492),(.040,.500),(.036,.516),(.052,.530),(.050,.550),(.028,.566),(0,.570)],d*1.15,Y,BRASS,20,'strip',230,sharp=50)     # 彩色接口：盖一顶铜帽，围几根护条，像小彩灯
    for k in range(5): b=k*1.2566+a; e=V(math.sin(b),0,math.cos(b)); f.tube('lbar',[d*1.15+e*.214+Y*.24,d*1.15+e*.204+Y*.34,d*1.15+e*.186+Y*.440],.0085,BRASS,5,150)
def needle(f):
  """原点在转轴，箭头朝 -z"""
  f.gplate('ndl',np.array([(-.026,-.10),(.026,-.10),(.030,.15),(.022,.345),(-.022,.345),(-.030,.15)]),(0,-.010,0),X,-Z,.034,.010,RED,nb=2,rings=(1.,),dens=300); t=np.arange(f.n(30,12))*2*np.pi/f.n(30,12); f.tube('nrg',np.stack([np.sin(t)*.118,np.full(len(t),.006),-.460+np.cos(t)*.118],-1),.0165,RED,7,260,closed=True); f.gplate('ntp',np.array([(-.052,.585),(.052,.585),(.0,.672)]),(0,-.010,0),X,-Z,.032,.009,RED,nb=2,rings=(1.,),dens=300)
  t=np.linspace(.35,2*np.pi-.35,f.n(16,8)); f.tube('ntl',np.stack([np.sin(t)*.052,np.full(len(t),.008),.155+np.cos(t)*-.052],-1),.013,RED,6,200); f.lathe('nhb',[(.082,-.030),(.084,.030),(.074,.044),(.050,.050,DKT),(.044,.062,BRASS),(.032,.082),(0,.088)],(0,0,0),Y,BRASS,18,'strip',260,sharp=40)
# ---------------------------------------------------------------- 水位尺：面朝 +x
def gauge4(f):
  hi=f.q>.7; A,B=-Z,Y; f.gplate('gbk',rr(1.34,.99,.06,4,0),(-.045,0,0),A,B,.055,.012,WOOD,nb=1,dens=120,tag='gbk'); f.gplate('gbb',rr(1.34,.99,.06,2,0),(-.045,0,0),-A,B,.002,.001,WOOD,nb=1,dens=50); f.gplate('gpl',rr(1.235,.885,.05,4,0),(.008,0,0),A,B,.022,.008,CREAM,nb=1,rings=(1.,),dens=300,tag='gpl')
  q=rr(1.29,.94,.075,5,2); f.tube('gfr',np.stack([np.full(len(q),.030),q[:,1],-q[:,0]],-1),.036,BRASS,9,120,closed=True)
  for s in(-1,1):
    for t in(-1,1): f.gplate('gcr',rr(.095,.095,.03,3,0),(.030,t*.90,s*1.25),A,B,.034,.010,DKT,nb=1,dens=230); f.rivet([(.064,t*.90+j*.045,s*1.25+j*.045*t*s) for j in(-1,1)],X,.017,BRASS,hex=True)
    f.gplate('gclp',rr(.050,.040,.012,3,0),(.030,0,s*1.262),A,B,.070,.010,BRASS,nb=1,dens=200); f.rivet((.101,0,s*1.262),X,.018,RED,hex=True)   # 夹住绿线两头的铜卡子
    f.lathe('gps',[(.075,-1.17),(.078,-1.13),(.060,-1.11),(.040,-1.085),(.036,-1.00),(.036,1.24),(.050,1.255),(.054,1.28),(.040,1.30),(.055,1.335),(.058,1.365),(.040,1.42),(0,1.43)],(-.065,0,s*1.10),Y,DKT,10,'strip',130,sharp=40)
  for i,w in enumerate((.14,.30,.56)):   # 三只水槽：铜底托、铜口沿、两根细杆
    z=.8-i*.8; h=w/2+.034
    for y,k in((-.795,'gtA'),(.765,'gtB')): f.gplate(k+str(i),rr(h+.018,.040 if k=='gtA' else .020,.016,3,0),(.028,y,z),A,B,.135 if k=='gtA' else .120,.010,BRASS,nb=1,dens=200)
    for s in(-1,1): f.tube('grd',[(.105,-.76,z+s*h),(.105,.75,z+s*h)],.0105,BRASS,7,170,cap=False)
    f.lathe('gmd%d'%i,[(.125,-.02),(.146,-.012),(.148,.020),(.136,.034),(.122,.026,CREAM),(0,.030)],(.020,1.105,z),X,BRASS,24,'disc',430,'gmd%d'%i,sharp=50); f.tube('gms',[(-.01,.97,z),(-.01,1.0,z)],.022,BRASS,6,120)
  t=np.linspace(-1.50,1.50,f.n(11,5)); rf=lambda z:1.375+.13*(1-(z/1.50)**2)
  ns=11; top=[(x_,rf(x_)-1.4-.015) for x_ in np.linspace(1.47,-1.47,15)]; bot=[]   # 花边：下沿一个个小圆弧
  for k in range(ns): x0=-1.47+2.94*k/ns; bot+=[(x0+2.94/ns*u_,rf(x0+2.94/ns*u_)-1.4-.105-.045*math.sin(np.pi*u_)) for u_ in((0,.2,.5,.8) if hi else(0,.5))]
  bot.append((1.47,rf(1.47)-1.4-.105)); n_=len(bot); P=[];N=[];U=[];F=[]
  for q in bot: tp=rf(q[0])-1.4-.012; P+=[(.128,1.4+q[1],-q[0]),(.128,1.4+tp,-q[0])]; N+=[X,X]; U+=[(q[0],q[1]-tp),(q[0],0.)]
  for j in range(n_-1): F+=[(2*j,2*j+2,2*j+1),(2*j+1,2*j+2,2*j+3)]
  f.add('gfas',P,N,U,F,ENA,None,190,'gfas')
  for s in(1,):   # 顶上一块弯的小雨檐，正中一滴铜水珠
    P=[];N=[];U=[];F=[]; pr=[(-.12,.040,0,1),(.13,-.010,.2,1),(.175,-.050,1,.3),(.165,-.062,.2,-1),(.125,-.030,0,-1),(-.12,.012,0,-1)]; m=len(pr); v=0
    for j,(x,y,nx,ny) in enumerate(pr):
      if j: v+=math.hypot(x-pr[j-1][0],y-pr[j-1][1])
      for z in t: P.append((x,rf(z)+y-.03,z)); N.append(nz(V(nx,ny,ny*.12*z))); U.append((z,v))
    n=len(t)
    for j in range(m-1):
      for k in range(n-1): b=j*n+k; F+=[(b,b+1,b+n),(b+1,b+n+1,b+n)]
    f.add('roof',np.array(P),np.array(N),np.array(U),F,ENA,np.array([1 if 2*(n-1)<=k<4*(n-1) else 0 for k in range(len(F))]),150,'roof')
  f.lathe('gdrp',[(.052,1.485),(.060,1.505),(.052,1.525),(.030,1.54),(.062,1.59),(.070,1.63),(.052,1.69),(.020,1.76),(0,1.80)],(.03,0,0),Y,BRASS,14,'strip',230,sharp=50)
# ---------------------------------------------------------------- 图案
def icon(k,x,y,s):
  """三个地方的小图：0 高水塔、1 门前水池、2 地下水池。x、y 以图心为原点，s 是半径；水面都不画，只画是什么。返回 [(量, 颜色)…]"""
  x,y=x/s,y/s; col=(BLU,GRN,VIO)[k]; L=[]; w=.035; box=lambda cx,cy,hx,hy: ss(w,-w,np.maximum(np.abs(x-cx)-hx,np.abs(y-cy)-hy)); ln=lambda ax,ay,bx,by,t: (lambda h: ss(t+w,t-w,np.hypot(x-ax-(bx-ax)*h,y-ay-(by-ay)*h)))(np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1))
  if k==0:
    for a in((-.34,-.02,-.46,-.86),(.34,-.02,.46,-.86),(-.40,-.44,.40,-.44),(-.36,-.10,.44,-.80),(.36,-.10,-.44,-.80)): L.append((ln(*a,.035),INK))
    L+= [(box(0,.26,.44,.30),col),(ss(w,-w,np.maximum(np.abs(x)-.56*(1-(y-.56)/.34),np.abs(y-.73)-.17)),INK),(box(0,.26,.44,.035)*.8,(.70,.78,.80)),(box(0,-.03,.50,.035),INK)]
  elif k==1:
    q=np.hypot(x/.86,(y+.34)/.34); L+=[(ss(1.10,1.02,q),(.30,.29,.24)),(ss(.90,.82,q),col)]; L+=[((np.abs(q-r_)<.035)*(q<.9)*.75,(.62,.80,.62)) for r_ in(.30,.58)]
    for a in((-.52,-.22,-.56,.62),(-.36,-.20,-.32,.40)): L.append((ln(*a,.028),INK)); L.append((ln(a[2],a[3]-.10,a[2],a[3]+.12,.065),(.30,.14,.05)))
    L.append((ss(1.1,.85,np.hypot((x-.30)/.20,(y+.22)/.085)),(.20,.45,.12))); L.append((ss(.11,.05,np.hypot(x-.30,y+.10)),(.82,.36,.42)))
  else:
    L+=[(box(0,.34,.92,.045),(.10,.24,.05)),(ss(w,-w,np.maximum(np.maximum(np.abs(x)-.62,np.abs(y+.36)-.46),np.hypot(np.maximum(np.abs(x)-.40,0),np.maximum(np.abs(y+.36)-.24,0))-.22)),INK),(ss(w,-w,np.maximum(np.maximum(np.abs(x)-.52,np.abs(y+.36)-.36),np.hypot(np.maximum(np.abs(x)-.36,0),np.maximum(np.abs(y+.36)-.20,0))-.16)),col),(box(0,.44,.13,.14),INK),(box(0,.60,.20,.045),INK)]
    L+=[(ln(a,.38,a+b,.62,.022),(.10,.30,.06)) for a,b in((-.72,-.06),(-.62,.05),(.60,-.04),(.72,.06))]
  return L
def GX(x,y):
  """朝 +x 的圆牌：摊平的坐标 → 站在前面看的 右、上"""
  a,b,_=perp(X); return -(x*a[2]+y*b[2]),x*a[1]+y*b[1]
def decal(tag,u,P,v,c,g,hh,mat,NN):
  x,y=u[:,0],u[:,1]; r=np.hypot(x,y); a=np.arctan2(y,x); lay=[]; dot=lambda cx,cy,q,col,am=1.: lay.append((ss(q*1.12,q*.88,np.hypot(x-cx,y-cy))*am,col))
  if tag=='sun':   # 眯着眼笑的太阳脸：眉、眼、脸蛋、嘴都是浅浮雕
    f=(mat==YEL)*1.; s=.246; X_,Y_=x/s,y/s; v+=f*(.10*np.exp(-((X_+.25)**2+(Y_-.40)**2)/.18)-.10*ss(.70,1.,r/s)); arcl=lambda cx,cy,R,t0,t1,w: ss(w,w*.45,np.abs(np.hypot(X_-cx,Y_-cy)-R))*(np.abs((np.arctan2(Y_-cy,X_-cx)-(t0+t1)/2+np.pi)%(2*np.pi)-np.pi)<(t1-t0)/2)
    E=np.zeros(len(x))
    for q in(-1,1): E=np.maximum(E,arcl(q*.36,.03,.155,.25,np.pi-.25,.040)); E=np.maximum(E,.8*arcl(q*.38,.20,.22,.75,np.pi-.75,.032)); lay.append((.55*f*np.exp(-(((X_-q*.52)/.17)**2+((Y_+.20)/.12)**2)),(.86,.22,.08)))
    m=arcl(0,-.10,.36,np.pi+.55,2*np.pi-.55,.042); E=np.maximum(E,m); E=np.maximum(E,.8*arcl(-.35,-.31,.07,1.6,3.6,.030)); E=np.maximum(E,.8*arcl(.35,-.31,.07,-.5,1.5,.030)); lay.append((E*f*.92,(.125,.045,.010))); hh-=.0020*E*f; v+=.10*f*ss(.045,.09,np.abs(r/s-.93)*-1+.09)*0
  elif tag=='face':   # 盘面：三块扇形、小图、刻度；屏幕上方（y 正）是哪边由下面算
    f=mat==CREAM; X_,Z_=P[:,0]-OFF['dial4'][0],P[:,2]-OFF['dial4'][2]; q=np.hypot(X_,Z_)/.72; th=np.arctan2(-X_,-Z_); lay=[]; wr=ss(-.60,-.36,NN(5.)); v[f]=(.72+.05*NN(4.)-.10*ss(.9,1.,q))[f]
    for i,col in enumerate((BLU,GRN,VIO)):
      c0=(i-1)*1.1; d=np.abs(th-c0); lay.append((ss(.49,.475,d)*ss(.965,.95,q)*ss(.40,.415,q)*.16,col)); lay.append((ss(.49,.475,d)*ss(.965,.95,q)*ss(.865,.875,q)*.92*wr,col)); lay.append((np.maximum(ss(.010,.004,np.abs(d-.482)*q)*(q>.40)*(q<.965),ss(.010,.004,np.abs(q-.41))*(d<.482))*.8*wr,INK))
      ox,oz=-math.sin(c0)*.72*.64,-math.cos(c0)*.72*.64; ph=c0*.30; U_=(X_-ox)*math.cos(ph)-(Z_-oz)*math.sin(ph); V_=-(Z_-oz)*math.cos(ph)-(X_-ox)*math.sin(ph); lay+=[(am*np.minimum(1,.35+wr),co) for am,co in icon(i,U_,V_,.104)]
    b=th%(2*np.pi/48); b=np.minimum(b,2*np.pi/48-b); far=np.abs(th)>1.66; lay.append((far*(b*q<.0062)*(q>.86)*(q<.95)*.85,INK)); lay.append((ss(.006,.003,np.abs(q-.955))*.8*wr,INK)); lay.append((far*ss(.006,.003,np.abs(q-.85))*.7*wr,INK))
    # 没有接口的那半边：一枝手描的叶子花纹
    s=np.abs(np.pi-np.abs(th)); m=np.sign(th); vine=ss(.012,.006,np.abs(q-.66-.035*np.sin(s*9)))*(s<1.30)*far; lf=np.zeros(len(x))
    for k in range(6): t0=.14+k*.205; qx=(s-t0)*q*1.; qy=q-.66-.035*math.sin(t0*9)-(.055 if k%2 else -.055); lf=np.maximum(lf,ss(1.12,.86,np.hypot((qx*.8+qy*(.6 if k%2 else -.6))/.060,(-qx*(.6 if k%2 else -.6)+qy*.8)/.026)))
    lay.append((np.maximum(vine,lf*far)*.80*wr,(.045,.230,.110))); lay.append((far*ss(1.1,.85,np.hypot(s*q,(q-.66))/.052)*.9,(.62,.10,.045))); lay.append((far*ss(1.1,.8,np.hypot(s*q,(q-.66))/.020)*.9,(.88,.52,.06)))
  elif tag=='gpl':   # 尺面：三格淡色底、小图、刻度
    f=mat==CREAM; wr=ss(-.42,-.18,NN(4.)); v[f]=(.74+.05*NN(3.)-.12*ss(.80,.90,np.abs(y)))[f]
    for i,(w,col) in enumerate(zip((.14,.30,.56),(BLU,GRN,VIO))):
      X_=x-(-.8+.8*i); lay.append((ss(.004,-.004,np.maximum(np.abs(X_)-w/2-.034,np.abs(y+.01)-.76))*.20,(.10,.20,.24)))
      R=w/2+.052   # 刻度画在水槽两边
      for s in((-1,1) if i<2 else(-1,)):
        k=((y+.75+.075)%.15)-.075; j=np.round((y+.75)/.15); lay.append(((np.abs(k)<.0058)*(np.abs(y)<.78)*(s*X_>R)*(s*X_<R+np.where(j%5==0,.075,.045))*.88*wr,INK)); k2=((y+.75+.0375)%.075)-.0375; lay.append(((np.abs(k2)<.0032)*(np.abs(y)<.78)*(s*X_>R)*(s*X_<R+.026)*.6*wr,INK))
    e=np.minimum(1.235-np.abs(x),.885-np.abs(y)); lay.append((ss(.0055,.0025,np.abs(e-.040))*.75*wr,(.030,.150,.150)))
  elif tag=='gfas': w_=2.94/11; k=((x+1.47)%w_)/w_-.5; e=y+.093+.045*np.cos(k*np.pi); wr=ss(-.36,-.12,NN(3.)); lay.append((ss(.0055,.0025,np.abs(e-.014))*wr*.9,(.80,.70,.46))); lay.append((ss(1.1,.86,np.hypot(k*w_,y+.062)/.017)*wr,(.80,.70,.46))); lay.append((ss(.004,.0015,np.abs(y+.018))*wr*.8,(.80,.70,.46)))
  elif tag.startswith('gmd'): f=mat==CREAM; k=int(tag[3]); lay+=[(am*f,co) for am,co in icon(k,-y if False else GX(x,y)[0],GX(x,y)[1],.098)]; lay.append((f*ss(.0045,.002,np.abs(r-.112))*.85,(BLU,GRN,VIO)[k]))
  elif tag=='gbk': n=np.stack([x*1.1,y*16.,0*x],-1); v[:]+=.16*nz3(n,1.,1.,1.,4,3)-.06; lay.append((ss(.004,.002,np.abs((y+.99)%.33-.165)-.0)*0,(0,0,0)))
  elif tag=='roof': lay.append((ss(.006,.003,np.abs(y-.235))*.8*ss(-.36,-.12,NN(3.)),(.80,.70,.46))); v+=.05*np.sin(x*46)
  elif tag=='plq':   # 阀体上的小珐琅牌：一滴水
    f=mat==CREAM; X_,Y_=x/.088,(y/.088+.20); w=np.where(Y_>.0,np.abs(X_)/(1-np.clip(Y_/.86,0,.999))**.75-.42,np.hypot(X_,Y_)-.42); lay.append((f*ss(.03,-.03,w)*.95,BLU)); lay.append((f*ss(.03,-.03,w)*ss(1.2,.8,np.hypot((X_+.16)/.09,(Y_+.06)/.16))*.8,(.75,.88,.93))); lay.append((f*ss(.05,.02,np.abs(r/.088-.86))*.7,INK))
  elif tag=='mgd':   # 小压力表
    f=mat==DIAL; q=r/.070; an=(np.degrees(a)-225)%360; s=360-an; on=(s<270); lay.append((f*on*(q>.70)*(q<.86)*(s<190)*.9,(.06,.30,.10))); lay.append((f*on*(q>.70)*(q<.86)*(s>=190)*.9,(.62,.05,.03))); t=(s+5)%27; lay.append((f*on*(np.abs(t-5)*q<2.2)*(q>.52)*(q<.70)*.8,INK)); d=V(math.cos(1.9),math.sin(1.9)); l=x*d[0]+y*d[1]; m=np.abs(-x*d[1]+y*d[0]); lay.append((f*(l>-.012)*(l<.050)*ss(.0050,.0028,m)*.95,(.55,.03,.02))); lay.append((f*ss(.012,.009,r),(.16,.08,.02)))
  elif tag=='flor': f=mat==BRASS; v+=f*(.12*np.cos(a*6)*ss(.02,.07,r)); hh+=.0012*np.cos(a*6)*f
  elif tag=='leaf': v+=.10-.30*ss(.0045,.0012,np.abs(x))+.12*np.abs(x)/.06+.05*np.cos((y-np.abs(x)*.9)*260); hh-=.0010*ss(.0045,.0012,np.abs(x))
  elif tag=='rib': v+=.05*np.sin(y*2.1)
  elif tag=='rim': v+=.14*np.cos(18*y/.55)
  elif tag=='hubF': lay.append(((mat==DKT)*0.,(0,0,0)))
  elif tag=='tulp': f=np.isin(mat,(PINK,YEL)); v+=f*(.18*ss(.26,.12,y)*0+.10*np.cos(x/.074*3))
  elif tag=='ndl': e=0; lay.append((ss(.0045,.002,np.abs(np.hypot(x*1.,(y-.42)*.62)-.052))*.7,(.92,.80,.52)))
  elif tag in('drum',): v+=.10*np.abs(np.cos(x/.58*12))-.05
  elif tag=='crnB': v+=.10*np.abs(np.cos(x/.45*6))-.05
  elif tag.startswith('stn') or tag=='dbas': v+=.10*NN(5.)+.06*NN(24.)
  return lay
K.decal=decal; K.SHARE=('rivet','foot','fleaf','sleev','flor','scrl','scrs','sleaf','link','bead','tstm','tulp','tleaf','cleaf','ray','spk','nut','rimc','cpip','ccol','flg','bulb','plq','hous','mg','dnut','dpip','cup','lcap','lbar','gclp','gcr','gps','grd','hp','rib')
# 做的时候各件分开放，互相不挡光；会转的两件抬到半空。写文件时挪回来
OFF=dict(cage4=V(0,0,0),wheel4=V(6,2.2,0),vstD=V(10,0,0),vstU=V(14,0,0),dial4=V(18,0,0),need4=V(22,2.2,0),gauge4=V(27,1.17,0))
TURN={'vstU':np.array([[0,0,1.],[0,1,0],[-1,0,0]])}   # 上面那只手轮朝 +x
def make(q):
  G={}
  for nm,fn in(('cage4',cage),('wheel4',wheel4),('vstD',vdown),('vstU',vup),('dial4',dial4),('need4',needle),('gauge4',gauge4)):
    f=Forge(q); f.M=np.eye(4); f.M[:3,3]=OFF[nm]; f.M[:3,:3]=TURN.get(nm,np.eye(3)); fn(f); G[nm]=f
  return G
def build(geo=False):
  t=time.time(); A=make(1.); B=make(.42); allC=[c for f in A.values() for c in f.C]; K.DRIP=[]; f_=HERE+'/rects.json'
  if geo: R={k:(v[0],v[1],v[2],v[3],v[4],bool(v[5])) for k,v in json.load(open(f_)).items()}
  else: R=pack(allC,W,H); json.dump(R,open(f_,'w'),default=lambda o:o.item())
  o=0;PP=[];FF=[]
  for c in allC: PP.append(c['P']);FF.append(c['F']+o);o+=len(c['P'])
  tri=bvh(np.concatenate(PP),np.concatenate(FF))
  if not geo:
    K.paint(allC,R,tri); n_=SITE+'/iron4n.webp'; q=np.array(Image.open(n_).convert('RGB')).astype(int); d=q[...,:2]-128; q[...,:2]=128+np.sign(d)*np.maximum(np.abs(d)-3,0); Image.fromarray(q.astype(np.uint8)).save(n_,quality=90,method=5)   # 很缓的起伏在 8 位图里会变成一圈圈细线，压平
  O={}
  for k in A:
    for sfx,G in(('',A),('_f',B)): m=K.mesh([c for c in G[k].C if c['key'] in R],R,tri); m['p']=m['p']-OFF[k]; O[k+sfx]=m
  write(SITE+'/iron4.wasm',O)
  for k,m in O.items(): print(k,len(m['i']),'面',len(m['p']),'点',m['p'].min(0).round(2),m['p'].max(0).round(2))
  print('%.0f 秒'%(time.time()-t),{f:os.path.getsize(SITE+'/'+f)//1024 for f in('iron4.wasm','iron4.webp','iron4n.webp')},'KB')
if __name__=='__main__': build('geo' in sys.argv[1:])
