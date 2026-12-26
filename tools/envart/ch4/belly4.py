"""机器人肚子里面：剖开的娃娃屋。三个舱 + 两头，铁皮和木头，藤从破口长进来；上面是机器人背上的小花园，下面是它的轮子。
局部坐标：原点 = BELLY（第一个舱的左下角）；x 往右一个舱 7.6 米、y 向上、z = -0.8 是后墙、+0.6 是剖开的那一面。灯光直接烘在顶点明暗里（每个舱一盏暖灯）。"""
import numpy as np
from models4 import *
from side4 import oring
CAB=7.6; XL,XR=-7.4,30.6; TOP=2.66; LAMP=[(CAB*i+3.3,2.30,.05) for i in(-1,0,1,2,3)]
def bake(b,k0=0,front=False,lo=.46,hi=1.35):
  """从第 k0 块开始，按离灯的远近改顶点明暗；front = 剖面外沿，吃外面的天光"""
  for k in range(k0,len(b.p)):
    P=np.asarray(b.p[k],float); C=np.array(b.c[k],float); a=np.full(len(P),lo)
    for x,y,z in LAMP: r2=(P[:,0]-x)**2+((P[:,1]-y)*1.25)**2+(P[:,2]-z)**2; a=np.maximum(a,lo+(hi-lo)/(1+r2*.30))
    if front: a=np.maximum(a,.86)
    C[:,0]*=a; b.c[k]=C
def panel(b,x0,x1,y0,y1,z,cell,ao=1.,n=6,m=3,m_=1.):
  """后墙的一块面板：切成小格，好让灯光一圈圈化开"""
  for i in range(n):
    for j in range(m):
      a0,a1=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; b0,b1=y0+(y1-y0)*j/m,y0+(y1-y0)*(j+1)/m; f=lambda q,w:(q/w)%1.
      u=lambda q:cell[0]+(cell[2]-cell[0])*(1-abs(((q-x0)/m_)%2-1)); v=lambda q:cell[3]-(cell[3]-cell[1])*(1-abs(((q-y0)/m_)%2-1)); b.add([V(a0,b0,z),V(a1,b0,z),V(a1,b1,z),V(a0,b1,z)],(0,0,1),[(u(a0),v(b0)),(u(a1),v(b0)),(u(a1),v(b1)),(u(a0),v(b1))],[ao,0,.5,0],[[0,1,2],[0,2,3]])
def flange(b,c,n,r,s=BRASS):
  c,n=V(*c),nz(V(*n)); rod(b,c-n*.035,c+n*.035,r,s,14); a=nz(np.cross(n,V(.3,.9,.2))); q=np.cross(n,a); [blob(b,c+n*.04+(a*np.cos(t)+q*np.sin(t))*r*.74,(.018,.018,.018),BRASSD,1,6,4) for t in np.arange(6)*1.047]
def gauge(b,c,r,t):
  c=V(*c); rod(b,c,c+V(0,0,.07),r*1.16,BRASS,20); disc(b,c+V(0,0,.074),(0,0,1),r,WHITE,20); [bar(b,c+V(np.cos(a)*r*.72,np.sin(a)*r*.72,.078),c+V(np.cos(a)*r*.90,np.sin(a)*r*.90,.078),.010,.004,s=DARK,caps=False) for a in np.linspace(-.6,3.74,9)]; bar(b,c+V(0,0,.082),c+V(np.cos(t)*r*.7,np.sin(t)*r*.7,.082),.016,.004,s=RED,caps=False); blob(b,c+V(0,0,.082),(.018,.018,.010),BRASSD,1,6,4)
def bellyA():
  """不动的部分：地板、后墙、肋、管子、两头、上下剖面"""
  b=B(); r=rg(81)
  # ---- 地板：横铺的木板，靠后墙一条铜踢脚 ----
  for q in range(5):
    z=-.80+(q+.5)*.27; x=XL
    while x<XR: L=r.uniform(1.6,2.8); n0=len(b.p); beam(b,(x+.006,-.035,z),(min(XR,x+L)-.006,-.035,z),.258,.07,k=int(r.integers(4)),ao=r.uniform(.86,1.06)); x+=L
  # ---- 后墙：一格一格的面板，一个舱一种料；格子之间是带铜钉的立柱，顶上一道小拱（和外面温室同一种样子）----
  N=int(round((XR-XL)/1.267)); w=(XR-XL)/N
  for i in range(N):
    x0=XL+i*w; x1=x0+w; cx=(x0+x1)/2; ci=int(np.floor(cx/CAB)); z=-.80
    lowc,upc,ls,us=(BRK,None,1.,2.) if ci in(0,3) else (IRON,IRON,2.,2.) if False else (WOOD,WOOD,1.2,1.2)
    if ci==1:                                                               # 水箱舱：刷了青漆的铁板，一块块深浅不一
      for (y0,y1) in((0,.30),(.30,.60),(.60,.86),(.86,1.3),(1.3,1.75),(1.75,2.2),(2.2,TOP)): [quad(b,[V(x0+w*q/3,y0,z),V(x0+w*(q+1)/3,y0,z),V(x0+w*(q+1)/3,y1,z),V(x0+w*q/3,y1,z)],V(0,0,1),None,TEALD if y0<.8 else TEAL,(.92+.13*((i*3+int(y0*7))%3)/2)) for q in range(3)]
    else: panel(b,x0,x1,0,.86,z,lowc,1. if ci!=1 else .82,4,2,ls if lowc!=IRON else 1.3); (panel(b,x0,x1,.86,TOP,z,upc,1.,4,5,us) if upc is not None else [quad(b,[V(x0+w*q/3,y0,z),V(x0+w*(q+1)/3,y0,z),V(x0+w*(q+1)/3,y1,z),V(x0+w*q/3,y1,z)],V(0,0,1),None,CREAM if ci==0 else VERD,.90+.10*((i+int(y0*5))%2)) for (y0,y1) in((.86,1.3),(1.3,1.75),(1.75,2.2),(2.2,TOP)) for q in range(3)])
    ds=[k_*CAB+n for k_ in(0,1,2) for n in(2.2,4.4)]; seg=[]; e_=x0                     # 腰线和踢脚走到小拱门就断开
    for d in ds:
      if x0-.62<d<x1+.62: seg.append((e_,max(e_,d-.56))); e_=max(e_,min(x1,d+.56))
    seg.append((e_,x1))
    for p,q in seg:
      if q-p>.03: bar(b,(p,.88,z+.03),(q,.88,z+.03),.05,.10,s=2 if ci==2 else COPPER); bar(b,(p,.05,z+.02),(q,.05,z+.02),.05,.12,s=BRASSD)
    bar(b,(x0,0,z+.05),(x0,TOP,z+.05),.13,.10,s=VERDD if ci!=2 else 2,up=(0,0,1)); rivets(b,[(x0,y,z+.10) for y in np.arange(.2,2.5,.29)],(0,0,1),.022,BRASS)
    for j in range(7): f=lambda u:V(cx-np.cos(u*np.pi)*(w/2-.06),2.06+.46*np.sin(u*np.pi),z+.045); bar(b,f(j/7),f((j+1)/7),.055,.07,s=VERD if ci!=2 else BRASS,up=(0,0,1),caps=False)
    if i%3==1 and not any(abs(cx-d)<.95 for d in ds):                                                              # 圆窗：外面温室的光
      k=len(b.p); disc(b,(cx,2.02,z+.04),(0,0,1),.23,WARM,22); C=np.array(b.c[-1]); C[:,2]=1.; b.c[-1]=C; oring(b,V(cx,2.02,z+.06),.25,.035,(0,0,1),(1,0,0),(0,1,0),24,6,BRASS); bar(b,(cx-.22,2.02,z+.05),(cx+.22,2.02,z+.05),.022,.02,s=BRASSD); bar(b,(cx,1.80,z+.05),(cx,2.24,z+.05),.022,.02,s=BRASSD)
  # ---- 顺着墙走的管子：两头都有法兰，拐弯进墙 ----
  for y,rr,s,brk_ in((2.46,.075,COPPER,(5.05,)),):
    for i in range(-1,4):
      a0,a1=i*CAB+.15,i*CAB+4.75; z=-.60; pipe(b,smooth([[a0,y,-.80],[a0+.04,y,-.66],[a0+.18,y,z],[a1-.18,y,z],[a1-.04,y,-.66],[a1,y,-.80]],5),rr,s,10); [flange(b,(x,y,-.78),(0,0,1),rr*1.9) for x in(a0,a1)]; [rod(b,(x-.03,y,z),(x+.03,y,z),rr*1.45,BRASS,12) for x in np.linspace(a0+.6,a1-.6,4)]; [bar(b,(x,y,-.80),(x,y,z),.03,.03,s=STEELD) for x in np.linspace(a0+.95,a1-.95,3)]
  # ---- 舱里的小东西：表盘、小架子、提灯、长进来的植物 ----
  for x,y,rr,t in((.42,1.52,.15,1.1),(5.02,1.86,.13,2.2),(7.9,1.50,.14,.6),(12.62,1.86,.13,2.6),(15.55,1.5,.15,1.8),(20.2,1.86,.13,.9),(-2.0,1.5,.16,1.5),(24.6,1.5,.16,2.0)): gauge(b,(x,y,-.76),rr,t)
  for x,L in((-4.4,1.5),(-.9,.9),(23.9,1.6),(27.2,1.4)):                    # 两头的架子
    for y in(.98,1.52): beam(b,(x-L/2,y,-.62),(x+L/2,y,-.62),.32,.04,k=1); [bar(b,(x+s*(L/2-.12),y-.18,-.78),(x+s*(L/2-.12),y-.02,-.52),.03,s=BRASSD) for s in(-1,1)]
    for q,xx in enumerate(np.arange(x-L/2+.18,x+L/2-.1,.30)):
      for y in(1.0,1.54):
        o=(xx,y,-.62); t=(q*3+int(y*10))%5
        if t==0: lathe(b,[(.08,0),(.09,.02),(.09,.16),(.06,.19),(.06,.21)],12,TEALL,o=o); lathe(b,[(.075,.21),(.075,.24),(0,.245)],12,2,o=o)
        elif t==1: terra(b,.10,.14,o); [blade(b,V(*o)+V(0,.12,0),dirv(a),r.uniform(.14,.26),.04,.6,2,sw(LEAFL),.8,1.1,.5,wind=.05) for a in np.arange(6)*1.05]
        elif t==2: lathe(b,[(.06,0),(.09,.05),(.09,.12),(.04,.17),(.05,.20)],12,CLOTHL,o=o)
        elif t==3: [boxc(b,(xx-.08+j*.055,y+.11-.008*(j%2),-.62),(.045,.22-.016*(j%2),.17),(*sw(c),*sw(c)),m=2.) for j,c in enumerate((RED,TEALD,YEL))]
        else: rod(b,V(*o)+V(0,.05,0),V(*o)+V(0,.05,.10),.06,BRASS,12)
  for x,y,z,_ in((-.25,2.30,.10,0),):  # 入口：小门洞和三级铁梯，外面的光漏进来
    [bar(b,(x-.62,.0,-.55+s*.18),(x-.62,1.9,-.55+s*.18),.045,s=BRASS) for s in(-1,1)]; [bar(b,(x-.62,.25+k*.33,-.73),(x-.62,.25+k*.33,-.37),.035,s=BRASSD) for k in range(5)]
  for i,(lx,ly,lz) in enumerate(LAMP): lx+=1.42; rod(b,(lx,TOP,lz),(lx,2.56,lz),.018,BRASSD,6); lathe(b,[(.21,2.36),(.17,2.45),(.08,2.53),(.03,2.57)],18,VERDD,o=(lx,0,lz)); lathe(b,[(.205,2.365),(.16,2.44),(.07,2.52)],18,WARM,o=(lx,0,lz)); k=len(b.p); blob(b,(lx,2.33,lz),(.085,.095,.085),WARM,1,12,8); C=np.array(b.c[-1]); C[:,2]=1.; b.c[-1]=C
  for q in range(5):                                                       # 顶板：木条，两头搭在横梁上
    z=-.80+(q+.5)*.285; n_=24; [quad(b,[V(XL+(XR-XL)*k/n_,TOP-.005,z-.137),V(XL+(XR-XL)*(k+1)/n_,TOP-.005,z-.137),V(XL+(XR-XL)*(k+1)/n_,TOP-.005,z+.137),V(XL+(XR-XL)*k/n_,TOP-.005,z+.137)],V(0,-.45,.9),WOOD,1.05+.10*(q%2)) for k in range(n_)]
  for x in np.arange(XL+.4,XR,1.267*2): bar(b,(x,TOP-.06,-.80),(x,TOP-.06,.58),.12,.11,s=2,cell=WOOD)
  bake(b); A=b; b=B(); r=rg(84); k0=0
  # ---- 剖面外沿：上下两道厚铁皮，铜边、铆钉 ----
  for y0,y1 in((-.40,-.02),(TOP,3.02)):
    x=XL
    while x<XR: x2=min(XR,x+1.9); [quad(b,[V(x+(x2-x)*q/3,y0,.62),V(x+(x2-x)*(q+1)/3,y0,.62),V(x+(x2-x)*(q+1)/3,y1,.62),V(x+(x2-x)*q/3,y1,.62)],V(0,0,1),None,TEAL,r.uniform(.94,1.06)) for q in range(3)]; bar(b,(x2,y0,.63),(x2,y1,.63),.05,.03,s=VERDD,up=(0,0,1)); x=x2
    for y in(y0,y1): pipe(b,[(XL,y,.62),(XR,y,.62)],.042,BRASS,8)
    rivets(b,[(x_,(y0+y1)/2+s*.11,.625) for x_ in np.arange(XL+.2,XR,.38) for s in(-1,1)],(0,0,1),.024,BRASS)
    quad(b,[V(XL,y0,-.9),V(XR,y0,-.9),V(XR,y0,.62),V(XL,y0,.62)],V(0,-1,0),None,VERDD,.5); quad(b,[V(XL,y1,.62),V(XR,y1,.62),V(XR,y1,-.9),V(XL,y1,-.9)],V(0,1,0),None,SOIL,.9)
  # ---- 下面：轮子、弹簧、横梁 ----
  for i,x in enumerate(np.arange(XL+1.2,XR,3.05)):
    c=V(x,-1.02,.40); a=np.linspace(0,2*np.pi,29); u,v=sw(STEELD); tube(b,np.stack([x+np.cos(a)*.52,-1.02+np.sin(a)*.52,np.full(29,.40)],1),np.full(29,.115),9,(u,v,u,v)); rod(b,c-V(0,0,.12),c+V(0,0,.10),.44,YEL if i%2 else ORG,22); rod(b,c+V(0,0,.10),c+V(0,0,.15),.17,RED,16); blob(b,c+V(0,0,.16),(.07,.07,.05),BRASS,1,10,6); [blob(b,c+V(np.cos(t)*.31,np.sin(t)*.31,.10),(.032,.032,.028),BRASSD,1,8,5) for t in np.arange(6)*1.047]
    bar(b,(x,-1.02,.18),(x,-.40,.18),.12,s=VERDD); sp=np.linspace(0,1,34); X_=x+1.52; u,v=sw(STEEL); tube(b,np.stack([X_+np.cos(sp*31)*.095,-.42-.44*sp,.12+np.sin(sp*31)*.095],1),np.full(34,.024),6,(u,v,u,v)); rod(b,(X_,-.95,.12),(X_,-.89,.12),.130,BRASSD,18); rod(b,(X_,-.44,.10),(X_,-.40,.10),.19,BRASSD,18)
  bar(b,(XL,-1.04,.12),(XR,-1.04,.12),.30,.20,s=STEELD); bar(b,(XL,-.925,.275),(XR,-.925,.275),.035,.035,s=BRASSD); [rod(b,(x_,-1.04,.28),(x_,-1.04,.30),.035,BRASS,8) for x_ in np.arange(XL+.3,XR,.6)]
  bake(b,k0,True,.62,.62)
  return A,b
def bellyP():
  """植物：背上的小花园、从破口垂进来的藤、墙脚的青苔和小蘑菇（用叶子材质）"""
  b=B(); r=rg(82); 
  for x in np.arange(XL,XR,.115): blade(b,[x+r.normal(0,.04),3.0,.40+r.uniform(-.5,.18)],dirv(r.random()*6.28),r.uniform(.14,.38),.035,r.uniform(.2,.7),2,sw(LEAFL if r.random()<.5 else LEAFM),.6,1.1,r.random(),wind=.25)
  for x in np.arange(XL+.3,XR,.62): z=.30+r.uniform(-.35,.15); s_=r.uniform(.42,.72); card(b,(x+r.normal(0,.1),3.0+s_*.36,z),nz(V(r.normal(0,.3),.35,1)),[r.normal(0,.3),1,0],s_,s_,[BU,OA,FB][int(r.integers(3))][0],nz(V(0,.7,1)),[.92,.15,r.random(),1],.06)
  for k,x in enumerate(np.arange(XL+.5,XR,.88)): h=r.uniform(.22,.46); z=.42+r.uniform(-.2,.12); pipe(b,[[x,3.0,z],[x+r.normal(0,.05),3.0+h,z+.05]],.009,LEAFM,4); hibi(b,V(x,3.0+h,z+.06),nz(V(r.normal(0,.4),.4,1)),r.uniform(.17,.27),k%4,r.random())
  for x in(-5.6,-1.2,5.9,7.36,13.5,14.95,21.1,22.55,25.0,28.6):               # 垂过铁皮外沿的藤
    for q in range(5): strand(b,(x+q*.13-.26,3.03,.68),(1,0,0),r.uniform(.45,1.25),int(r.integers(8)),r.random(),.06,1.3)
    card(b,(x,3.05,.66),nz(V(0,.5,1)),[0,1,0],.7,.5,BU[0],nz(V(0,.8,1)),[1.,.12,r.random(),1],.06)
  k0=len(b.p)
  for x,h in((.05,1.),(4.98,1.35),(7.72,.9),(12.7,1.3),(15.3,1.05),(20.25,1.3),(-3.0,1.2),(25.6,1.2)):   # 从顶上的破口长进来，顺着后墙往下
    P=smooth([[x,TOP,-.66],[x+.08,TOP-.4*h,-.68],[x-.06,TOP-.9*h,-.68],[x+.05,TOP-1.35*h,-.70]],5); u,v=sw(14); tube(b,P,np.linspace(.022,.007,len(P)),4,(u,v,u,v))
    for i,p in enumerate(P): s_=.40*(1-.55*i/len(P))*r.uniform(.8,1.2); a=(-1)**i*r.uniform(.4,1.3); card(b,p+V((-1)**i*s_*.24,0,.07),nz(V((-1)**i*.3,.2,1)),[np.sin(a),np.cos(a),0],s_,s_,(OA[0] if i%2 else BU[0]),nz(V(0,.5,1)),[1.,.10,r.random(),1],.04)
    hibi(b,P[len(P)//3]+V(.10,0,.12),nz(V(.3,.2,1)),.18,int(r.integers(4)),r.random())
  xs=[]; x=XL+.3
  while x<XR: xs+=list(x+np.cumsum(r.uniform(.10,.24,int(r.integers(1,5))))); x=xs[-1]+r.uniform(.6,2.2)
  for x in xs:                                                             # 墙脚的青苔和矮草：一丛一丛，有疏有密
    s_=r.uniform(.16,.44); card(b,(x,s_*.30,-.70),nz(V(0,.4,1)),[r.normal(0,.2),1,0],s_,s_*.8,OA[1],nz(V(0,.7,1)),[.9,.05,r.random(),1],.04)
  bake(b,k0,False,.42,1.25); return b
def nich4():
  """躲气锤的地方：一个铜框小拱，两边挂着叶子，地上一块软软的青苔垫。原点在垫子正中的地面；里面发绿光的底板在游戏里另画"""
  b=B(); r=rg(83); w=.50; z=-.70
  for s in(-1,1): bar(b,(s*w,0,z),(s*w,1.55,z),.09,.10,s=BRASS,up=(0,0,1)); blob(b,(s*w,.06,z+.02),(.085,.07,.085),BRASSD,.6,10,6)
  for j in range(10): f=lambda u:V(-np.cos(u*np.pi)*w,1.55+np.sin(u*np.pi)*.56,z); bar(b,f(j/10),f((j+1)/10),.09,.10,s=BRASS,up=(0,0,1),caps=False)
  for k in range(9): a=k/8*np.pi; blob(b,(-np.cos(a)*w,1.55+np.sin(a)*.56,z+.07),(.035,.035,.030),YEL,1,8,5); C=np.array(b.c[-1]); C[:,2]=1.; b.c[-1]=C
  for k in range(0): a=q=s_=0; blob(b,(np.cos(a)*q,.0,-.12+np.sin(a)*q*1.05),(s_,r.uniform(.035,.060),s_*r.uniform(.8,1.15)),MOSS if k%3 else LEAFM,.9,12,6,ao0=.75)   # 一团团挤在一起，边上不齐
  for k in range(60): a=r.random()*6.28; q=r.random()**.75; blade(b,[np.cos(a)*q*.62,.0,-.60+.06*np.sin(a)*q],dirv(r.random()*6.28),r.uniform(.05,.17)*(1.15-.5*q),.022,r.uniform(.2,.6),2,sw(LEAFL if k%3 else LEAFM),.8,1.2,r.random(),wind=.05)
  for k in range(5): a=k*1.3+.4; hibi(b,V(np.cos(a)*.44,.12,-.56+np.sin(a)*.05),V(0,1,.4),.10,3 if k%2 else 1,r.random())
  bake(b,0,False,.75,1.15); return b
def pist4(W):
  """气锤：圆角的红铁块，铜包角，下面一圈黄黑条和木头软垫，上面铜杆带弹簧。原点在 1.2 米高的块正中"""
  b=B(); D=.90; blob(b,(0,-.10,0),(W/2,.34,D/2),RED,.22,32,14,ao0=1.05,ao1=1.25)
  for x in(-1,1):
    for y in(-.36,.18): blob(b,(x*(W/2-.03),y,D/2-.04),(.085,.085,.085),BRASS,.5,10,8); blob(b,(x*(W/2-.03),y,D/2+.045),(.028,.028,.016),BRASSD,1,8,5)
  n=int(W/.105); 
  for k in range(n): x0=-W/2+W*k/n; bar(b,(x0,-.50,D/2-.01),(x0+W/n,-.50,D/2-.01),.05,.16,s=YEL if k%2 else DARK); bar(b,(x0,-.50,-D/2+.01),(x0+W/n,-.50,-D/2+.01),.05,.16,s=YEL if k%2 else DARK)
  for s in(-1,1): [bar(b,(s*(W/2-.01),-.50,-D/2+D*k/8),(s*(W/2-.01),-.50,-D/2+D*(k+1)/8),.05,.16,s=YEL if k%2 else DARK) for k in range(8)]
  blob(b,(0,-.555,0),(W/2+.02,.055,D/2+.02),2,.25,24,6)
  z=D/2+.012; k9=len(b.p); b.add([[-.17,-.10,z],[.17,-.10,z],[0,.21,z]],(0,0,1),np.tile(sw(DARK),(3,1)),[1,0,.5,0],[[0,1,2]]); b.add([[-.135,-.08,z+.006],[.135,-.08,z+.006],[0,.165,z+.006]],(0,0,1),np.tile(sw(YEL),(3,1)),[1.1,0,.5,0],[[0,1,2]]); bar(b,(0,-.005,z+.012),(0,.085,z+.012),.026,.006,s=DARK,up=(0,0,1)); blob(b,(0,-.04,z+.010),(.016,.016,.008),DARK,1,8,5)
  [b.p.__setitem__(j,np.asarray(b.p[j],float)-V(0,.10,0)) for j in range(k9,len(b.p))]; rod(b,(0,.22,0),(0,2.4,0),.085,BRASS,14); rod(b,(0,.22,0),(0,.31,0),.26,BRASSD,20); [blob(b,(np.cos(a)*.20,.33,np.sin(a)*.20),(.030,.025,.030),BRASS,1,8,5) for a in np.arange(6)*1.047]; sp=np.linspace(0,1,70); u,v=sw(STEEL); tube(b,np.stack([np.cos(sp*44)*.150,.33+2.0*sp,np.sin(sp*44)*.135],1),np.full(70,.022),6,(u,v,u,v)); return b
def pist4a(): return pist4(1.05*.72)
def pist4b(): return pist4(1.2*.72)
def vpipe4(k,rust=False):
  """竖着的水管：上下都有法兰接在地板和顶上，中间一块搪瓷牌：圆、三角、方；锈掉的那一舱看不清"""
  b=B(); r=rg(90+k); rod(b,(0,.02,0),(0,2.72,0),.115,WATER_,16); 
  for y,q in((.05,.23),(2.60,.23)): rod(b,(0,y-.04,0),(0,y+.04,0),q,BRASS,18); [blob(b,(np.cos(a)*q*.78,y+(.05 if y<1 else -.05),np.sin(a)*q*.78),(.022,.022,.022),BRASSD,1,6,4) for a in np.arange(8)*.785]
  for y in(.52,1.62,2.12): rod(b,(0,y-.045,0),(0,y+.045,0),.155,BRASS,16)
  for y,q in((.9,.12),(1.9,.09)): blob(b,(-.03,y,.085),(.018,q,.014),WHITE,1,8,6)
  c=V(0,1.07,.155); rod(b,c-V(0,0,.05),c,.215,BRASSD,24); rod(b,c,c+V(0,0,.014),.190,CREAM if not rust else BRICK,24); z=.012+.158
  if rust: [blob(b,c+V(np.cos(a)*q,np.sin(a)*q,.016),(.045+.03*r.random(),.030+.02*r.random(),.006),[BRASSD,SOIL,TERRA,CREAM][int(r.integers(4))],1,8,4) for a,q in((r.random()*6.28,.15*np.sqrt(r.random())) for _ in range(16))]
  elif k==0: disc(b,c+V(0,0,.020),(0,0,1),.105,DARK,24)
  elif k==1: b.add([c+V(-.125,-.085,.020),c+V(.125,-.085,.020),c+V(0,.13,.020)],(0,0,1),np.tile(sw(DARK),(3,1)),[1,0,.5,0],[[0,1,2]])
  else: quad(b,[c+V(-.095,-.095,.020),c+V(.095,-.095,.020),c+V(.095,.095,.020),c+V(-.095,.095,.020)],V(0,0,1),None,DARK)
  return b
def bulk4():
  """舱门：厚铁门，正面一道黄黑条，朝人那一面有个铜转轮。原点在门正中，厚 0.34、高 2.7、深 1.2"""
  b=B(); boxc(b,(0,0,0),(.30,2.66,1.16),(*sw(TEAL),*sw(TEAL)),m=.9); 
  for y in(-1.28,1.28): bar(b,(0,y,-.60),(0,y,.60),.36,.10,s=VERDD)
  for z in(-.56,.56): bar(b,(0,-1.3,z),(0,1.3,z),.36,.10,s=VERDD,up=(0,0,1))
  for k in range(9): y=-.36+k*.09; bar(b,(-.10+.0,y,.615),(.17,y,.615),.006,.088,s=YEL if k%2 else DARK) if False else None
  for k in range(8): z=-.52+k*.13; bar(b,(-.157,0,z),(-.157,0,z+.13),.010,.24,s=YEL if k%2 else DARK)
  for k in range(4): x=-.17+k*.085; bar(b,(x,0,.617),(x+.085,0,.617),.24,.008,s=YEL if k%2 else DARK,up=(0,0,1)) 
  rivets(b,[(-.155,y,z) for y in np.arange(-1.12,1.2,.28) for z in(-.44,.44)],(-1,0,0),.026,BRASS); rivets(b,[(x,y,.61) for x in(-.10,.10) for y in np.arange(-1.12,1.2,.28)],(0,0,1),.024,BRASS)
  c=V(-.26,.62,.0); oring(b,c,.24,.030,(1,0,0),(0,1,0),(0,0,1),24,7,BRASS); [bar(b,c,c+V(0,np.cos(a)*.24,np.sin(a)*.24),.028,s=BRASSD) for a in np.arange(5)*1.2566]; rod(b,c-V(.04,0,0),c+V(.12,0,0),.05,BRASS,10); return b
def gear4(R_,n,h=.10,s0=BRASS,s1=BRASSD):
  """齿轮：面朝 +z，有轮毂、五根辐条、齿"""
  b=B(); m=n*6; T=np.arange(m)*2*np.pi/m; ph=np.arange(m)%6; ro=np.where(ph<3,R_,R_*.85); ri=R_*.66
  for z,nn in((h,1),):
    P=np.concatenate([np.stack([np.cos(T)*ro,np.sin(T)*ro,np.full(m,z)],1),np.stack([np.cos(T)*ri,np.sin(T)*ri,np.full(m,z)],1)]); b.add(P,(0,0,1),np.tile(sw(s0),(2*m,1)),np.concatenate([np.tile([1.05,0,.5,0],(m,1)),np.tile([.80,0,.5,0],(m,1))]),[t for k in range(m) for t in([k,(k+1)%m,m+k],[(k+1)%m,m+(k+1)%m,m+k])])
  for k in range(m): p,q=V(np.cos(T[k])*ro[k],np.sin(T[k])*ro[k],0),V(np.cos(T[(k+1)%m])*ro[(k+1)%m],np.sin(T[(k+1)%m])*ro[(k+1)%m],0); quad(b,[q,p,p+V(0,0,h),q+V(0,0,h)],nz(V(p[1]-q[1],q[0]-p[0],0)*-1) if False else nz((p+q)/2),None,s1,.8)
  for k in range(m): p,q=V(np.cos(T[k])*ri,np.sin(T[k])*ri,0),V(np.cos(T[(k+1)%m])*ri,np.sin(T[(k+1)%m])*ri,0); quad(b,[p,q,q+V(0,0,h),p+V(0,0,h)],-nz((p+q)/2),None,s1,.6)
  for k in range(5): a=k*1.2566; d=V(np.cos(a),np.sin(a),0); bar(b,d*R_*.15+V(0,0,h*.55),d*R_*.70+V(0,0,h*.55),R_*.17,h*.6,s=s0,up=(0,0,1),caps=False)
  rod(b,(0,0,0),(0,0,h*1.25),R_*.24,s1,16); rod(b,(0,0,h*1.25),(0,0,h*1.7),R_*.11,s0,12); return b
def boil4():
  """第一个舱的锅炉：鼓鼓的铜肚子、两道铁箍、烟囱、炉门框（火在游戏里另画）。原点在地面"""
  b=B(); lathe(b,[(.70,0),(.80,.10),(.90,.40),(.92,.90),(.84,1.30),(.60,1.62),(.30,1.76),(.20,1.80)],30,COPPER,o=(0,0,-1.10)); 
  for y,q in((.22,.875),(1.18,.90)): lathe(b,[(q,y-.05),(q+.035,y-.04),(q+.035,y+.04),(q,y+.05)],30,BRASS,o=(0,0,-1.10)); [blob(b,(np.cos(a)*(q+.035),y,-1.10+np.sin(a)*(q+.035)),(.026,.026,.026),BRASSD,1,6,4) for a in np.linspace(.35,2.8,12)]
  rod(b,(0,1.74,-.86),(0,2.70,-.86),.15,VERDD,16); rod(b,(0,2.16,-.86),(0,2.24,-.86),.19,BRASS,16); oring(b,V(0,.74,-.19),.36,.055,(0,0,1),(1,0,0),(0,1,0),28,8,BRASS); [bar(b,(k*.13,.74-np.sqrt(.34**2-(k*.13)**2),-.17),(k*.13,.74+np.sqrt(.34**2-(k*.13)**2),-.17),.026,s=STEELD) for k in(-2,-1,0,1,2)]; bar(b,(-.42,.62,-.17),(-.42,.86,-.17),.05,s=BRASSD)
  gauge(b,(.0,1.36,-.30),.13,.8); pipe(b,smooth([[.78,1.0,-.72],[1.02,1.0,-.66],[1.10,1.25,-.66],[1.10,2.46,-.62]],5),.05,COPPER,8); flange(b,(1.10,2.40,-.62),(0,1,0),.10); bake(b,0,False,.45,1.2); return b
def tank4b():
  """第二个舱的水箱窗：铜圈、八颗螺丝（水和气泡在游戏里另画）。原点在窗正中"""
  b=B(); oring(b,V(0,0,.03),.57,.075,(0,0,1),(1,0,0),(0,1,0),34,9,BRASS); oring(b,V(0,0,.0),.67,.035,(0,0,1),(1,0,0),(0,1,0),34,6,VERDD); [blob(b,(np.cos(a)*.57,np.sin(a)*.57,.10),(.040,.040,.030),BRASSD,1,8,5) for a in np.arange(8)*.785+.39]; return b
def hring4():
  """第三个舱：机器人的心外面一圈花环，藤缠着铜圈"""
  b=B(); r=rg(95); oring(b,V(0,0,0),.72,.05,(0,0,1),(1,0,0),(0,1,0),36,8,BRASS)
  for k in range(26): a=k*2*np.pi/26; p=V(np.cos(a)*.74,np.sin(a)*.74,.05); s_=r.uniform(.22,.36); card(b,p,nz(V(np.cos(a)*.3,np.sin(a)*.3,1)),[np.cos(a+.8),np.sin(a+.8),0],s_,s_,(OA[0] if k%3 else FB[0]),nz(V(np.cos(a)*.4,.4+np.sin(a)*.3,1)),[1.05,.06,r.random(),1],.03)
  for k in range(9): a=k*2*np.pi/9+.2; hibi(b,V(np.cos(a)*.72,np.sin(a)*.72,.16),nz(V(np.cos(a)*.3,np.sin(a)*.3,1)),.20,k%4,r.random())
  return b
def all_():
  A_,B_=bellyA(); M=dict(bellyA=A_,bellyB=B_,bellyP=bellyP(),nich4=nich4(),pist4a=pist4a(),pist4b=pist4b(),bulk4=bulk4(),boil4=boil4(),tank4b=tank4b(),hring4=hring4(),gear4a=gear4(.62,14),gear4b=gear4(.40,10,.10,COPPER,BRASSD),gear4c=gear4(.26,8)); M.update({f'vpipe{k}':vpipe4(k) for k in range(3)}); M['vpipeR']=vpipe4(0,True); return M
