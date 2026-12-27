#!/usr/bin/env python3
"""两张实验桌（第四章）：花圃里「水往哪边流」、种子库里「种子发芽要什么」。写 site/models/ch4_env/tables4.*
  python3 tables4.py        全部重做（约 1 分钟）
  python3 tables4.py geo    只改了形状、没有增减零件时用，贴图不动
玻璃和水不在这里，在 src/level/ch4_art.ts 的 tanks()。造型和上色的工具借 ../forge.py、../robot/robot4.py。
原点在桌子正中的地面，前面是 +z。玩法定死的位置：细管 (-.6,0) 半径 .10 高 .81–1.71；大盆 (.35,0) 半径 .42 高 .80–1.40；四个杯子 x=-1.05、-.35、.35、1.05。
四个杯子和题目一一对应，不能换：干土、湿土、湿土盖黑罩子、泡在水底。豆子都还没发芽，答案不能露在桌上。"""
import os,sys,time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE+'/..',HERE+'/../robot']
import robot4 as K; from robot4 import *; from robot4 import X,Y,Z; HERE=os.path.dirname(os.path.abspath(__file__))   # robot4 里也有个 HERE，不改回来会把排布表写到机器人那边
K.W,K.H=2048,1024; K.NAME='tables4'; W,H=K.W,K.H; X0=12.   # 做的时候第二张桌子放在 12 米外，写文件时挪回来
TERRA,SOILW,SOILD,BEAN,PAPER,RUBO,LEAF,CLOTH,BLUE,TIN=range(30,40)
RAMP.update({WOOD:[(0,(.022,.010,.005)),(.28,(.095,.042,.018)),(.52,(.270,.132,.055)),(.78,(.480,.275,.130)),(1.,(.74,.52,.30))],
 TERRA:[(0,(.060,.014,.006)),(.35,(.260,.075,.030)),(.65,(.540,.200,.090)),(1.,(.84,.50,.31))],SOILW:[(0,(.006,.003,.002)),(.5,(.040,.020,.010)),(1.,(.130,.072,.036))],SOILD:[(0,(.130,.080,.042)),(.5,(.390,.265,.150)),(1.,(.680,.520,.340))],
 BEAN:[(0,(.10,.12,.03)),(.45,(.40,.43,.16)),(.75,(.66,.67,.36)),(1.,(.92,.91,.68))],PAPER:[(0,(.22,.16,.09)),(.45,(.66,.58,.42)),(1.,(.96,.93,.82))],RUBO:[(0,(.050,.012,.004)),(.4,(.300,.080,.018)),(.7,(.560,.200,.050)),(1.,(.84,.50,.25))],
 LEAF:[(0,(.010,.040,.008)),(.4,(.050,.170,.020)),(.7,(.160,.360,.050)),(1.,(.48,.68,.20))],CLOTH:[(0,(.10,.08,.06)),(.4,(.46,.39,.29)),(.75,(.78,.72,.59)),(1.,(.95,.91,.80))],BLUE:[(0,(.004,.016,.060)),(.4,(.012,.070,.220)),(.7,(.040,.220,.470)),(1.,(.55,.80,.95))],TIN:[(0,(.020,.030,.028)),(.35,(.090,.135,.125)),(.65,(.240,.320,.295)),(1.,(.68,.76,.70))]})
GLOSS.update({WOOD:.20,TERRA:.08,SOILW:.10,SOILD:.02,BEAN:.42,PAPER:.02,RUBO:.26,LEAF:.24,CLOTH:.02,BLUE:.62,TIN:.74}); K.NOMOSS=tuple(range(50)); K.METAL=METAL+(TIN,); K.LESS=.22
def blob(f,key,p,r,mat,seg=10,ax=Y): r=np.broadcast_to(np.asarray(r,float),(2,)); f.lathe(key,[(math.sin(a)*r[0],-math.cos(a)*r[1]) for a in np.linspace(.0,np.pi,f.n(7,4))],p,ax,mat,seg,'strip',260,sharp=90)
def sheet(f,key,path,w,ax,mat,dens=170,tag=None,wave=.0,th=.008):
  """一块布或一片纸：沿 path 走、往 ax 两边各宽 w/2；正反两面"""
  p=smooth(np.asarray(path,float),f.n(14,6)); ax=nz(ax); t=nz(np.gradient(p,axis=0)); n=nz(np.cross(t,ax)); m=f.n(8,3); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; T=l/l[-1]
  for sg in(1,-1):
    P=[];N=[];U=[];F=[]
    for i in range(len(p)):
      for j in range(m+1): s=j/m-.5; P.append(p[i]+ax*s*w*(1-.06*T[i])+n[i]*(sg*th*.5+wave*T[i]**2*math.sin(s*17+T[i]*2))); N.append(nz(n[i]*sg-ax*sg*wave*T[i]**2*17/w*math.cos(s*17+T[i]*2)*1.)); U.append((s*w,l[i]))
    k=m+1
    for i in range(len(p)-1):
      for j in range(m): a=i*k+j; F+=[(a,a+1,a+k),(a+1,a+k+1,a+k)]
    f.add(key+('a' if sg>0 else 'b'),np.array(P),np.array(N),np.array(U),F,mat,None,dens if sg>0 else dens*.5,tag)
def leaf(f,key,p,d,L,w,mat=LEAF):
  d=nz(d); a=nz(np.cross(Y,d)); q=[p,p+d*L*.35+Y*L*.10,p+d*L*.72+Y*L*.10,p+d*L-Y*L*.02]; q=np.array(q); t=f.n(6,4); c=smooth(q,t); P=[];N=[];U=[];F=[]
  for sg in(1,-1):
    P=[];N=[];U=[];F=[]
    for i in range(len(c)): h=w*math.sin(math.pi*min(.97,.08+.92*(i/(len(c)-1))**.85)); tt=nz(c[min(i+1,len(c)-1)]-c[max(i-1,0)]); n=nz(np.cross(tt,a)); n=n if n[1]>0 else -n; [(P.append(c[i]+a*h*s+n*(abs(s)*h*.25+sg*.002)),N.append(nz(n*sg-a*s*.25*sg)),U.append((h*s,L*i/(len(c)-1)))) for s in(-1,0,1)]
    for i in range(len(c)-1):
      for j in(0,1): b=i*3+j; F+=[(b,b+1,b+3),(b+1,b+4,b+3)]
    f.add(key,np.array(P),np.array(N),np.array(U),F,mat,None,300,'leaf')
def pot(f,key,p,r,h,mat=TERRA,soil=True): p=np.asarray(p,float); f.lathe(key,[(0,.002),(r*.68,.002),(r*.72,.01),(r*.94,h*.72),(r*1.04,h*.73),(r*1.06,h*.97),(r*1.0,h),(r*.90,h*.98)]+([(r*.88,h*.88,SOILW),(0,h*.93)] if soil else [(r*.72,h*.15),(0,h*.12)]),p,Y,mat,18,'strip',220,sharp=40,tag='pot')
def book(f,key,p,w,d,h,mat,ry=0.):
  c,s=math.cos(ry),math.sin(ry); a,b=V(c,0,-s),V(-s,0,-c); p=np.asarray(p,float); f.gplate(key+'p',rr(w-.008,d-.008,.004,1,0),p+Y*.006,a,b,h-.012,.002,PAPER,nb=1,dens=150,tag='pages'); f.gplate(key,rr(w,d,.010,1,0),p+Y*(h-.012),a,b,.012,.004,mat,nb=1,dens=220,tag='cover'); f.gplate(key+'u',rr(w,d,.010,1,0),p,a,b,.010,.003,mat,nb=1,dens=70)
# ---------------------------------------------------------------- 桌子
def table(f,W_,D,nd,k):
  """W_、D 是半宽、半深；nd 个抽屉。台面在 .81，下层搁板在 .37（水淹到 .28 时还在水面上）"""
  hi=f.q>.7; r=np.random.default_rng(k); np_=4; pw=D*2/np_
  for i in range(np_): e=r.uniform(-.004,.004); f.rplate('plk%d%d'%(k,i),(e,.752,-D+pw*(i+.5)),W_+.03,pw/2-.0035,.008,.058+r.uniform(-.003,.003),.009,WOOD,A=X,B=-Z,nc=1,dens=300 if k==1 else 250,tag='plk%d'%i)
  f.rplate('und%d'%k,(0,.756,0),W_-.02,D-.02,.01,.002,.001,WOOD,A=X,B=Z,nb=1,nc=1,dens=40)
  for s in(-1,1):   # 台面两头包一道铁皮边
    f.rplate('band',(s*(W_+.024),.780,0),D+.004,.033,.008,.016,.004,BRASS,A=V(0,0,-s),B=Y,nb=1,nc=1,dens=170)
    if hi: f.rivet([(s*(W_+.040),.780,z) for z in np.linspace(-D+.06,D-.06,5)],V(s,0,0),.010,BRASS)
  lx,lz=W_-.13,D-.13
  for x in(-1,1):
    for z in(-1,1):
      o=(x*lx,z*lz); f.prism('legt',.056,.056,.010,.47,.752,WOOD,.004,.010,(210,210,210),o=o,nc=2,tag='wd'); f.lathe('leg',[(.040,.480),(.052,.455),(.030,.435),(.046,.405),(.054,.33),(.050,.22),(.036,.13),(.048,.115),(.050,.095),(.034,.085)][::-1],(o[0],0,o[1]),Y,WOOD,14,'strip',210,sharp=50,tag='turn'); f.lathe('foot',[(.075,-.06),(.075,.0),(.070,.018),(.050,.030),(.046,.088),(.040,.092)],(o[0],0,o[1]),Y,STEEL,14,'strip',150,sharp=40)
  # 围板、抽屉、铜拉手；转角的铁花撑
  for s,key in((1,'apF%d'%k),(-1,'apB%d'%k)): f.rplate(key,(0,.672,s*(D-.090)),lx-.05,.078,.006,.020,.006,SAGE,A=X*s,B=Y,nb=1,nc=1,dens=190 if s>0 else 90,tag='apron')
  for s in(-1,1): f.rplate('apS%d'%k,(s*(W_-.090),.672,0),lz-.05,.078,.006,.020,.006,SAGE,A=-Z*s,B=Y,nb=1,nc=1,dens=170)
  w=(lx-.09)/nd
  for i in range(nd):
    x=(i-(nd-1)/2)*2*w; f.rplate('drw%d%d'%(k,i),(x,.672,D-.070),w-.035,.056,.010,.018,.008,CREAM if i%2==0 else SAGE,nb=1,nc=2,dens=240,tag='drw'); t=np.linspace(np.pi,2*np.pi,f.n(9,5)); f.tube('pull',np.stack([x+np.cos(t)*.050,.680+np.sin(t)*.026,D-.048+.026*np.sin(t-np.pi)],-1),.0075,BRASS,7,260); f.rivet([(x+e*.052,.682,D-.052) for e in(-1,1)],Z,.014,BRASS)
  for x in(-1,1):
    for zz in((lz+.02),): t=np.linspace(0,np.pi/2,f.n(8,4)); f.tube('brc',np.stack([x*(lx-.045-.17*np.sin(t)),.42+.17*(1-np.cos(t)),np.full(len(t),zz)],-1),.011,DKT,6,150)
    f.tube('brc2',[(x*(lx-.05),.590,lz+.02),(x*(lx-.085),.545,lz+.02),(x*(lx-.060),.520,lz+.02),(x*(lx-.048),.545,lz+.02)],.007,DKT,5,150,n=8)
  # 下层搁板
  for s in(-1,1): f.rplate('rail%d'%(s+1),(s*lx,.345,0),lz,.026,.006,.026,.005,WOOD,A=-Z*s,B=Y,nb=1,nc=1,dens=130,tag='wd')
  for i in range(3): f.rplate('shf%d%d'%(k,i),(0,.352,(i-1)*lz*.66),lx+.04,lz*.27,.008,.022,.005,WOOD,A=X,B=-Z,nb=1,nc=1,dens=170,tag='plk%d'%(i+4))
def tank(f,k,x,r,h):
  """玻璃筒的铜座、上口的细铜圈、几根细拉杆"""
  f.lathe('tbase%d'%k,[(r+.070,.800,WOOD),(r+.074,.812),(r+.074,.826),(r+.066,.836),(r+.040,.838,BRASS),(r+.034,.852),(r+.016,.858),(r+.010,.876),(r+.001,.880)],(x,0,0),Y,BRASS,36 if k else 22,'strip',250,sharp=30,tag='tbase')
  f.lathe('tcol%d'%k,[(r+.001,h-.034),(r+.010,h-.034),(r+.012,h-.012),(r+.020,h-.008),(r+.022,h+.004),(r+.014,h+.013),(r-.004,h+.013),(r-.010,h+.002),(r-.008,h-.030)],(x,0,0),Y,BRASS,36 if k else 22,'strip',250,sharp=40)
  for a in((68,-68,128,-128) if k else (90,-90)):
    a=math.radians(a); d=V(math.sin(a),0,math.cos(a)); o=V(x,0,0)+d*(r+.034); f.tube('trod%d'%k,[o+Y*.840,o+Y*(h+.004)],.0075,BRASS,6,170); f.lathe('tlug',[(.0,-.018),(.015,-.014),(.018,0),(.015,.014),(.009,.020),(.012,.034),(.008,.046),(0,.050)],o+Y*(h-.006),Y,BRASS,8,'strip',260,sharp=60); f.tube('tarm',[o-d*.030+Y*(h-.010),o+Y*(h-.010)],.009,BRASS,6,200)
def tab1(f):
  hi=f.q>.7; table(f,1.,.5,2,1); tank(f,0,-.6,.10,1.71); tank(f,1,.35,.42,1.40)
  # 两只铜嘴、软管、红夹子（题目里「松开夹子」说的就是它）
  for p,q in((V(-.6,.880,.10),V(-.6,.880,.225)),(V(.12,.880,.33),V(.040,.880,.483))):
    d=nz(q-p); L=np.linalg.norm(q-p); f.lathe('noz%d'%(p[0]>0),[(.046,0),(.046,.014),(.026,.020),(.024,L*.42),(.036,L*.44),(.036,L*.62),(.024,L*.64),(.022,L*.86),(.028,L*.88),(.026,L)],p,d,BRASS,14,'strip',260,sharp=50); f.lathe('tap',[(.010,.0),(.010,.050),(.030,.054),(.034,.062),(.030,.070),(0,.073,RED)],p+d*L*.53,Y,BRASS,10,'strip',260,sharp=50)
  H_=[[-.6,.880,.205],[-.6,.866,.30],[-.53,.838,.41],[-.34,.836,.475],[-.14,.838,.520],[-.03,.862,.525],[.044,.880,.476]]; f.tube('hose',H_,.0255,RUBO,10,240,n=30,tag='hose')
  c=V(-.31,.838,.482); t=nz(V(.95,0,.25)); b=np.cross(t,Y)
  for s in(-1,1): f.tube('clip',[c+b*s*.030-Y*.012,c+b*s*.031+Y*.030,c+b*s*.012+Y*.062,c+b*s*.034+Y*.112,c+b*s*.040+Y*.142],(.012,.013,.011,.013,.015),RED,7,260,n=12,flat=1.7); f.tube('clipj',[c+b*s*.031-t*.030,c+b*s*.031+t*.030],.010,RED,6,260)
  f.tube('clips',[c+b*-.024+Y*.064,c+b*.024+Y*.064],.012,STEEL,7,260)
  # 桌上的东西：小苗、蓝瓶子、漏斗、两本书、本子和铅笔
  pot(f,'potA',(.885,.81,.33),.082,.135)
  for k,(a,L) in enumerate(((.4,.13),(2.5,.12),(4.3,.10),(5.5,.09))): leaf(f,'leaf%d'%(k%2),V(.885,.945+.012*k,.33),V(math.cos(a),.75,math.sin(a)),L,.036)
  f.tube('stem',[(.885,.925,.33),(.888,.99,.332)],.006,LEAF,5,200)
  f.lathe('btl',[(0,.001),(.050,.001),(.054,.010),(.054,.105),(.044,.130),(.018,.146),(.016,.178),(.023,.182),(.023,.196),(.015,.198,WOOD),(.014,.220),(0,.222)],(-.885,.81,-.20),Y,BLUE,16,'strip',260,sharp=40,tag='btl')
  f.lathe('fun',[(.008,0),(.011,.055),(.018,.075),(.070,.135),(.077,.138),(.074,.143),(.066,.137),(.014,.078),(0,.074)],(-.275,1.026,-.28),-Y,COPPER,18,'strip',240,sharp=50)
  book(f,'bkA',(-.27,.81,-.28),.120,.085,.040,DKT,.18); book(f,'bkB',(-.28,.85,-.285),.105,.078,.034,RED,-.12)
  f.gplate('note',rr(.125,.090,.006,1,0),V(-.855,.812,.20),nz(V(1,0,.18)),nz(V(.18,0,-1)),.012,.004,PAPER,nb=1,dens=420,tag='note'); f.tube('pcl',[(-.93,.832,.275),(-.775,.832,.225),(-.755,.830,.219)],(.0075,.0075,.0015),YEL,6,260)
  # 右边搭着一条擦手布
  sheet(f,'tow',[(.885,.819,-.17),(.98,.822,-.17),(1.045,.818,-.17),(1.066,.76,-.17),(1.064,.64,-.17),(1.070,.50,-.17)],.25,V(0,0,-1),CLOTH,240,'towel',.007)
  # 下层：摞着的花盆、铁皮浇水壶、一盘绳子
  for k in range(3): pot(f,'potS',(-.52-.0*k,.374+.052*k,.02),.105-.002*k,.145,soil=k==9)
  pot(f,'potT',(-.24,.374,-.08),.080,.115,soil=False); can(f,V(.38,.374,.02),1.)
def can(f,p,s=1.):
  f.lathe('canb',[(0,.0),(.105,.0),(.112,.008),(.112,.030),(.104,.036),(.100,.165),(.106,.172),(.106,.186),(.090,.192),(.060,.200),(.055,.196)],p,Y,TIN,20,'strip',230,sharp=40,tag='can'); f.tube('cans',[p+V(-.09,.045,0),p+V(-.16,.085,0),p+V(-.235,.185,0)],(.026,.019,.015),TIN,9,200,n=8); f.lathe('canr',[(.014,0),(.040,.036),(.043,.042),(.036,.048),(0,.054,BRASS)],p+V(-.230,.180,0),nz(V(-.6,.8,0)),TIN,12,'strip',240,sharp=50)
  t=np.linspace(-.5,2.6,f.n(12,6)); f.tube('canh',np.stack([p[0]+.075+np.sin(t)*.105-.02,p[1]+.125+np.cos(t)*.085,np.full(len(t),p[2])],-1),.011,TIN,7,180)
def tab2(f):
  hi=f.q>.7; g=V(X0,0,0); f.M=np.eye(4); f.M[:3,3]=g; table(f,1.5,.45,3,2)
  for k in range(4):   # 四个杯子：干土、湿土、湿土（盖罩子）、泡在水底；外面的玻璃和水在游戏里画
    o=V(-1.05+.7*k,.81,0); f.lathe('cst',[(.198,.0),(.202,.006),(.198,.014),(.188,.016),(.180,.012),(0,.012)],o,Y,WOOD,26,'disc',200,'cst',sharp=60)
    if k<3: m=SOILD if k==0 else SOILW; f.lathe('soil%d'%k,[(0,.020),(.126,.020),(.133,.030),(.139,.140),(.128,.152),(.070,.158),(0,.156)],o,Y,m,22,'strip',300,sharp=40,tag='soil%d'%min(k,1))
    B_=[(.055,.166,.050,.5),(-.050,.164,.030,1.9),(.010,.164,-.050,2.7),(-.030,.165,.085,.2)] if k<3 else [(.050,.030,.055,.5),(-.055,.030,.030,1.9),(.0,.030,-.050,2.7),(-.02,.032,.090,.2)]
    for q,(x,y,z,a) in enumerate(B_): bean(f,o+V(x,y,z),a)
    if k<3: bean(f,o+V(.0,.075+.0*k,.137),.2,V(0,.25,1)); bean(f,o+V(-.085,.100,.106),1.0,V(-.6,.2,.8))
  # 桌面别处：一碗豆子、小铲子、铜喷壶、本子和铅笔、放大镜
  o=V(.70,.81,.27); f.lathe('bowl',[(0,.004),(.050,.004),(.054,.012),(.096,.052),(.102,.060),(.096,.064),(.085,.054,BEAN),(.0,.066)],o,Y,CREAM,20,'strip',250,sharp=60,tag='bowl'); r=np.random.default_rng(5)
  for q in range(13 if hi else 0): a,d=q*2.4,.070*math.sqrt(q/13); bean(f,o+V(math.cos(a)*d,.070-.10*d,math.sin(a)*d),r.uniform(0,6))
  for x,z,a in((.86,.30,.4),(.88,.24,2.0),(.55,.36,1.1)): bean(f,V(x,.822,z),a)
  f.gplate('note2',rr(.135,.095,.006,1,0),V(-.70,.812,.24),nz(V(1,0,-.16)),nz(V(-.16,0,-1)),.012,.004,PAPER,nb=1,dens=420,tag='note2'); f.tube('pcl',[(-.62,.832,.33),(-.52,.832,.20),(-.507,.830,.184)],(.0075,.0075,.0015),YEL,6,260)
  t=np.linspace(0,2*np.pi,f.n(18,8)+1)[:-1]; f.tube('lens',np.stack([.02+np.cos(t)*.058,np.full(len(t),.824),.30+np.sin(t)*.058],-1),.009,BRASS,6,240,closed=True); f.tube('lensh',[(.075,.824,.320),(.185,.824,.362)],(.009,.014,.012),WOOD,7,220)
  f.tube('trwh',[(1.20,.835,.31),(1.32,.838,.33)],(.013,.018,.014),RED,8,220); f.tube('trwn',[(1.20,.835,.31),(1.15,.826,.302)],.006,STEEL,5,150); f.gplate('trwb',np.array([(.0,.030),(-.05,.042),(-.12,.032),(-.165,.0),(-.12,-.032),(-.05,-.042),(.0,-.030)])[::-1]*[-1,1]*[-1,1],V(1.155,.816,.303),nz(V(1,0,.16)),nz(V(.16,0,-1)),.010,.004,STEEL,nb=1,dens=200)
  s=V(-1.36,.81,-.12); f.lathe('spr',[(0,.0),(.058,.0),(.064,.008),(.066,.080),(.050,.130),(.024,.150),(.022,.185),(.030,.190),(.030,.206),(.012,.212),(.010,.232),(0,.236)],s,Y,COPPER,18,'strip',240,sharp=40); f.tube('sprn',[s+V(0,.197,0),s+V(.075,.205,.03)],(.012,.008),BRASS,7,200); f.tube('sprh',[s+V(-.030,.198,-.008),s+V(-.085,.175,-.025),s+V(-.092,.110,-.028)],(.008,.010,.008),BRASS,6,200,n=8); blob(f,'sprk',s+V(0,.240,0),(.018,.012),RED,8)
  # 下层：两袋土、摞着的花盆、一只装满小盆的木箱
  for x,c in((-.98,0),(-.66,1)): p=V(x,.374,.0); f.lathe('sack%d'%c,[(0,.0),(.105,.0),(.135,.030),(.140,.090),(.125,.155),(.085,.195),(.040,.212),(.036,.222),(.060,.250),(.052,.254),(.02,.232),(0,.23)],p,Y,CLOTH,18,'strip',210,sharp=70,tag='sack',mod=lambda t,w:1+.035*np.cos(3*t+1)+.05*ss(.55,.9,w)*np.cos(9*t)); f.lathe('tie',[(.040,-.008),(.050,0),(.040,.008)],p+V(0,.215,0),Y,RED,12,'strip',150)
  bx=V(.10,.374,.0)
  for s in(-1,1):
    for j in(0,1): f.rplate('crF%d'%j,bx+V(0,.045+.085*j,s*.17),.25,.036,.004,.014,.004,WOOD,A=X*s,B=Y,nb=1,nc=1,dens=190,tag='wd'); f.rplate('crS%d'%j,bx+V(s*.25,.045+.085*j,0),.165,.036,.004,.014,.004,WOOD,A=-Z*s,B=Y,nb=1,nc=1,dens=170,tag='wd')
  f.rplate('crB',bx+V(0,.004,0),.245,.165,.004,.008,.002,WOOD,A=X,B=-Z,nb=1,nc=1,dens=70)
  for q,(x,z) in enumerate(((-.155,.07),(.0,.07),(.155,.07),(-.155,-.08),(.0,-.08),(.155,-.08))): pot(f,'potC',bx+V(x,.012,z),.070,.150+.012*(q%2),soil=True); [leaf(f,'leaf%d'%(k%2),bx+V(x,.155,z),V(math.cos(a),.9,math.sin(a)),.075,.026) for k,a in enumerate((.6+q,3.6+q))] if q%2 else 0
  for k in range(3): pot(f,'potS',(.80,.374+.052*k,.02),.105-.002*k,.145,soil=False)
  can(f,V(1.18,.374,-.02)); f.M=None
def bean(f,p,a,up=Y): d=nz(np.cross(up,V(math.cos(a),.13,math.sin(a)))); f.lathe('bean',[(math.sin(t)*.0165,-math.cos(t)*.027) for t in np.linspace(0,np.pi,f.n(7,4))],p,d,BEAN,8 if f.q>.7 else 5,'strip',420,sharp=90,tag='bean')
# ---------------------------------------------------------------- 图案
def decal(tag,u,P,v,c,g,hh,mat,NN):
  x,y=u[:,0],u[:,1]; lay=[]
  def grain(a,b,sd,ring=1.):   # a 顺着木纹，b 横着；两种粗细的纹加几个结
    Q=np.stack([a*1.1,b*16.,np.full(len(a),sd*7.3)],-1); q1=nz3(Q,1.,1.,1.,sd,3); Q2=np.stack([a*3.,b*70.,np.full(len(a),sd*3.1)],-1); q2=nz3(Q2,1.,1.,1.,sd+5,2); w=b+.018*nz3(np.stack([a*1.6,b*2.,np.full(len(a),sd*1.)],-1),1.,1.,1.,sd+9,2); rg_=np.sin(w*150.*ring+q1*2.2); return .17*q1+.13*q2+.055*rg_
  if tag.startswith('plk'):
    k=int(tag[3:]); up=np.abs(y)<9; v[:]+=grain(x,y,k+1)+(-.03,.05,.0,-.05,-.10,-.06,-.12)[k]-.02
    r=np.random.default_rng(k+3)
    for _ in range(2): a,b=r.uniform(-.85,.85),r.uniform(-.07,.07); q=np.hypot((x-a)/.030,(y-b)/.015); lay.append((np.exp(-q*q)*.75,(.050,.022,.010))); v+=.10*np.sin(q*7.)*np.exp(-(q/2.6)**2)
    if k<4:   # 台面：几圈水渍、一点颜料、细小的划痕
      for _ in range(2): a,b,R=r.uniform(-.9,.9),r.uniform(-.10,.10),r.uniform(.045,.075); q=np.hypot(x-a,y-b); lay.append((np.exp(-((q-R)/.0045)**2)*.34*ss(-.35,.1,NN(9.)),(.060,.030,.016)))
      if k==2: q=np.hypot(x-.52,(y+.03)*1.2)+.012*NN(20.); lay.append((ss(.030,.022,q)*.55,(.05,.26,.30)))
      hh+=.0010*grain(x,y,k+1)
  elif tag=='wdF' or tag=='wdL' or tag=='wdR' or tag=='wdB': v[:]+=grain(y,x,3.)-.04
  elif tag=='wd': v[:]+=grain(x,y,8.)-.05
  elif tag=='turn': v[:]+=.8*grain(y,x,5.)
  elif tag=='cst': f=np.hypot(x,y); v[:]+=grain(x,y,11.)+.04; lay.append((ss(.004,.002,np.abs(f-.168))*.6,(.07,.035,.018)))
  elif tag=='tbase': f=mat==WOOD; v[f]+=(.7*grain(x,y,6.)+.05)[f]
  elif tag=='drw':
    e=np.minimum(np.abs(x).max()-np.abs(x),np.abs(y).max()-np.abs(y)); lay.append((ss(.0032,.0014,np.abs(e-.017))*ss(-.34,-.12,NN(6.))*.75,(.030,.150,.150)))
    for s in(-1,1):   # 抽屉两边各画一枝小叶子
      a=s*x-np.abs(x).max()*.62; b=y; st=(np.abs(b-.004*np.sin(a*60))<.0017)*(np.abs(a)<.050); lf=np.zeros(len(x))
      for q in(-.030,-.008,.014,.036):
        for t in(-1,1): X_=a-q-.008; Y_=b*t-.012; lf=np.maximum(lf,ss(1.15,.85,np.hypot((X_*.8+Y_*.6)/.0135,(-X_*.6+Y_*.8)/.0055)))
      lay.append((np.maximum(st,lf)*.85,(.060,.230,.090)))
  elif tag=='apron': v-=.05
  elif tag=='pages': v+=.10*np.sin(y*2600)*0; lay.append((.25*(np.abs(P[:,1]*400%1-.5)<.2),(.45,.36,.22)))
  elif tag=='cover': q=np.minimum(np.abs(x).max()-np.abs(x),np.abs(y).max()-np.abs(y)); lay.append((ss(.0025,.0012,np.abs(q-.012))*.8,(.62,.40,.10))); lay.append((ss(.020,.018,np.hypot(x,y*1.0))*.8,(.62,.40,.10)))
  elif tag=='note':   # 本子：画着两只连起来的瓶子，没画水面
    v[:]=.74+.06*NN(8.); L=lambda d: ss(.0022,.0010,d); ink=(.045,.07,.11)
    for i in range(6): lay.append((.35*ss(.0012,.0006,np.abs(y+.062-.025*i)),(.30,.45,.55)))
    bx=lambda x0,w,h: np.where((np.abs(x-x0)<w+.002)&(y>-.045)&(y<h),np.minimum(np.abs(np.abs(x-x0)-w),np.abs(y+.045)),9.)
    lay.append((np.maximum(L(bx(-.060,.010,.055)),L(bx(.035,.038,.030)))*.9,ink)); lay.append((L(np.where((x>-.06)&(x<.035),np.abs(y+.045+.012*np.sin((x+.06)/.095*np.pi)),9.))*.9,(.60,.14,.04)))
  elif tag=='note2':  # 四个小方格，等着记结果
    v[:]=.74+.06*NN(8.); ink=(.045,.07,.11)
    for i in range(4): a=x+.0885-.059*i; lay.append((ss(.0020,.0009,np.abs(np.maximum(np.abs(a)-.023,np.abs(y-.015)-.030)))*.85,ink)); lay.append(((ss(1.1,.85,np.hypot(a/.008,(y-.002)/.0055)))*.85,(.30,.34,.10))); lay.append((.4*ss(.0014,.0007,np.abs(y+.038+.014*(i%2)))*(np.abs(x)<.10),(.30,.45,.55)))
  elif tag=='towel':
    v+=.05*np.sin(x*900)*np.sin(y*900); s=np.abs(((y-.05)%.42)-.21); lay.append(((np.abs(y-.40)<.010)*.8+(np.abs(y-.375)<.0045)*.8,(.06,.24,.30))); lay.append(((np.abs(y-.425)<.0045)*.8,(.55,.10,.05)))
  elif tag=='sack': v+=.05*np.sin(x*700)*np.sin(y*700)-.10; q=np.hypot(((x+.44)%.8796-.44-.22),(y-.20)*1.0); lay.append((ss(.0045,.002,np.abs(q-.050))*.7,(.05,.20,.09))); lf=np.minimum(np.hypot((x-.24)/.020,(y-.206-.3*(x-.24))/.009),np.hypot((x-.20)/.020,(y-.206+.3*(x-.20))/.009)); lay.append((np.maximum(ss(1.15,.85,lf),(np.abs(x-.22)<.003)*(y<.206)*(y>.168))*.75,(.05,.20,.09)))
  elif tag=='pot': v+=.05*np.sin(P[:,1]*260)*(mat==TERRA); lay.append(((mat==TERRA)*.40*ss(.05,.45,NN(7.)),(.62,.50,.38)))
  elif tag=='can': v+=.12*NN(5.); lay.append((.35*ss(.1,.5,NN(6.)),(.20,.10,.05))); lay.append((ss(.0040,.0018,np.abs(np.abs(y-y.mean())-.040))*0,(0,0,0)))
  elif tag in('soil0','soil1'): v[:]=.50+.42*NN(16.)+.30*NN(45.); hh+=.004*NN(16.); [lay.append((ss(.60,.70,NN(q))*.8,(.52,.47,.38) if tag=='soil1' else (.80,.72,.58))) for q in(24.,)]
  elif tag=='bean': v[:]=.62+.14*np.cos(x*120)+.08*NN(30.); lay.append((ss(.0065,.003,np.hypot(x-.010,(y-y.mean())*.55))*.8,(.16,.12,.05)))
  elif tag=='leaf': v[:]=.50+.10*NN(12.)+.9*np.abs(x)+.16*ss(.0032,.0010,np.abs(x))
  elif tag=='bowl': f=mat==CREAM; lay.append((f*((np.abs(y-.075)<.0035)|(np.abs(y-.087)<.002))*.8,(.04,.22,.30))); v[mat==BEAN]=.35
  elif tag=='btl': f=mat==BLUE; v+=f*(.30*ss(.9,1.,np.cos(x/.054-2.2))+.10*ss(.6,1.,np.cos(x/.054-5.2))); lay.append(((np.abs(y-.105)<.026)*(np.abs(((x/.054-1.2+np.pi)%(2*np.pi))-np.pi)<.75)*f*.92,(.80,.74,.58)))
  elif tag=='hose': v+=.05*np.sin(y*420)
  return lay
K.decal=decal; K.SHARE=('rivet','leg','foot','brc','pull','potS','potC','bean','leaf','cst','pcl','band','legt','rail','can','tlug','tarm','tap','clip')
def make(q):
  G={}
  for nm,fn in(('tab1',tab1),('tab2',tab2)): f=Forge(q); fn(f); G[nm]=f
  return G
def build(geo=False):
  t=time.time(); A=make(1.); B=make(.42); allC=[c for f in A.values() for c in f.C]; K.DRIP=[d for f in A.values() for d in f.drip]; f_=HERE+'/rects.json'
  if geo: R={k:(v[0],v[1],v[2],v[3],v[4],bool(v[5])) for k,v in json.load(open(f_)).items()}
  else: R=pack(allC,W,H); json.dump(R,open(f_,'w'),default=lambda o:o.item())
  o=0;PP=[];FF=[]
  for c in allC: PP.append(c['P']);FF.append(c['F']+o);o+=len(c['P'])
  tri=bvh(np.concatenate(PP),np.concatenate(FF))
  if not geo: K.paint(allC,R,tri)
  O={}
  for k in A:
    for sfx,G in(('',A),('_f',B)): m=K.mesh([c for c in G[k].C if c['key'] in R],R,tri); m['p']=m['p']-(V(X0,0,0) if k=='tab2' else 0); O[k+sfx]=m
  write(SITE+'/tables4.wasm',O)
  for k,m in O.items(): print(k,len(m['i']),'面',len(m['p']),'点',m['p'].min(0).round(2),m['p'].max(0).round(2))
  print('%.0f 秒'%(time.time()-t),{f:os.path.getsize(SITE+'/'+f)//1024 for f in('tables4.wasm','tables4.webp','tables4n.webp')},'KB')
if __name__=='__main__': build('geo' in sys.argv[1:])
