#!/usr/bin/env python3
"""大树旁的赏花席（12-30 重做：红纸伞、毛毡和草席、坐垫、漆桌、团子、三层食盒、茶具、花瓶、包袱、纸灯）。
直接换掉 props5.wasm 里 st_tree 那一块，别的一个点不动；可以反复跑。重跑 props5.py、pack5.py 以后要再跑一次这个（和 fix_mirror.py 一样）。
坐垫放在桌子四边，不放在 (±1.2, ±0.8)：歌唱完以后茶亭四个人站在那里（ch5_tree.ts 的 after）。席子最厚 4.5 厘米，再厚鞋会陷进去。"""
import os,sys,json,struct,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); exec(open(H+'/fix_mirror.py').read().split('R=rd(F)')[0])
AT=np.array([11.,0,-64.7]); BOX=(8.80,14.5,-67.8,-62.95); ACC={'st_hana':[],'hana1':[]}        # 这一块占的地方，换的时候整块拿掉
GOLD='#c99a3c'; BLK='#1d1514'; RED2='#7a1c20'
def add(k,ground=0.,cell=.03,to='st_hana',**a): ACC[to].append(ao(k.out(),ground,cell=cell,**a))
def smooth(u): return u*u*(3-2*u)
def slab(k,w,d,rad,y0,y1,b,mat,col,at=(0,0),R=None,n=5,top=None):
  """圆角板：四个角是圆的，上下棱磨圆"""
  o=[]
  for sx,sz,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)):
    for j in range(n+1): a=a0+j/n*pi/2; o.append((sx*(w/2-rad),sz*(d/2-rad),np.cos(a),np.sin(a)))
  o=np.array(o); m=len(o); V=[];N=[];C=[]; cc=hx(col); ct=cc if top is None else hx(top)
  for off,y,ny,c in((-b,y0,-1,cc),(0,y0+b,0,cc),(0,y1-b,0,cc),(-b*.35,y1-b*.3,.7,cc),(-b*1.2,y1,1,ct)): r=rad+off; V.append(np.stack([o[:,0]+o[:,2]*r,np.full(m,y),o[:,1]+o[:,3]*r],1)); N.append(np.stack([o[:,2]*(1-abs(ny)*.9),np.full(m,ny),o[:,3]*(1-abs(ny)*.9)],1)); C.append(np.tile(c,(m,1)))
  I=[]; [I.extend([[q*m+j,q*m+(j+1)%m,(q+1)*m+j],[q*m+(j+1)%m,(q+1)*m+(j+1)%m,(q+1)*m+j]]) for q in range(4) for j in range(m)]
  V.append([[0,y1,0]]);N.append([[0,1,0]]);C.append([ct]);V.append([[0,y0,0]]);N.append([[0,-1,0]]);C.append([cc]); t=5*m; I+=[[4*m+j,4*m+(j+1)%m,t] for j in range(m)]+[[(j+1)%m,j,t+1] for j in range(m)]
  V=np.vstack(V);N=nz(np.vstack(N));C=np.vstack(C);I=np.array(I); fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); fl=np.sum(fn*N[I].sum(1),1)<0; I[fl]=I[fl][:,::-1]; U=V[:,[0,2]] if w>=d else V[:,[2,0]]; R=np.eye(3) if R is None else R
  k.raw(V@R.T+np.array([at[0],0,at[1]]),N@R.T,U,I,[1,1,1],mat); k.c[-1][:,:3]=C; return k
def grid(k,xs,zs_,f,mat,col,tint=None,size=1.):
  """不等距的布：xs、zs_ 是格线，f(x,z)→高"""
  X,Z=np.meshgrid(xs,zs_); Y=np.array([[f(x,z) for x in xs] for z in zs_]); P=np.stack([X,Y,Z],2); nx,nz_=len(xs),len(zs_); gx=np.gradient(P,axis=1); gz=np.gradient(P,axis=0); n=nz(np.cross(gz,gx)).reshape(-1,3); n*=np.sign(n[:,1:2]+1e-9); I=[]
  for j in range(nz_-1):
    for i in range(nx-1): a=j*nx+i; I+=[[a,a+nx,a+1],[a+1,a+nx,a+nx+1]]
  p=P.reshape(-1,3); k.raw(p,n,p[:,[0,2]]*size,I,col,mat)
  if tint is not None: k.c[-1][:,:3]=np.clip(k.c[-1][:,:3]*np.array([tint(x,z) for x,z in zip(p[:,0],p[:,2])])[:,None],0,1)
  return k
r=np.random.default_rng(12)
# ---- 红毛毡：厚一点、边上微微起伏，一圈金线和白线，两头有穗子 ----
k=K(301); W,D=4.0,3.0; e=np.array([0,.012,.05,.16]); mid=lambda L,n:np.linspace(-L/2+.30,L/2-.30,n); xs=np.concatenate([-W/2+e,mid(W,19),(W/2-e)[::-1]]); zs_=np.concatenate([-D/2+e,mid(D,15),(D/2-e)[::-1]])
wv=lambda x,z:.005*np.sin(x*3.1+z*1.7)+.004*np.sin(z*5.3-x*2.2)
def felt(x,z): q=min(W/2-abs(x),D/2-abs(z)); return -.03 if q<1e-6 else (.018 if q<.02 else .026)+wv(x,z)*min(1,q*6)+.012*np.exp(-((q-.05)/.07)**2)*max(0,np.sin(x*4.3+z*5.1))
grid(k,xs,zs_,felt,CLOTH,'#8f2a24',lambda x,z:1+.10*np.sin(x*2.1)*np.sin(z*1.7+1)-.14*(min(W/2-abs(x),D/2-abs(z))<.06),1.)
for q0,w_,c in((.085,.012,GOLD),(.115,.006,'#e9d9b8'),(.150,.012,GOLD)):       # 边上的织线，跟着毛毡起伏
  for s in(-1,1):
    t=np.linspace(-1,1,25); a=np.stack([t*(W/2-q0),[felt(x,s*(D/2-q0))+.004 for x in t*(W/2-q0)],0*t+s*(D/2-q0)],1); k.tube(a,w_/2,CLOTH,c,4,(0,0),flat=.35); b=np.stack([0*t+s*(W/2-q0),[felt(s*(W/2-q0),z)+.004 for z in t*(D/2-q0)],t*(D/2-q0)],1); k.tube(b,w_/2,CLOTH,c,4,(0,0),flat=.35)
for s in(-1,1):       # 穗子：细、密、长短不一，软软搭在草上
  for z in np.linspace(-D/2+.03,D/2-.03,84):
    L=r.uniform(.07,.14); b1,b2=r.normal(0,.010),r.normal(0,.020); k.tube([[s*(W/2-.012),.024,z],[s*(W/2+L*.35),.022+r.uniform(0,.010),z+b1],[s*(W/2+L*.75),.004+r.uniform(0,.012),z+b1+b2],[s*(W/2+L),-.012,z+b1+b2*1.8]],[.0045,.0052,.0050,.0030],CLOTH,'#c9b48a' if r.random()<.8 else GOLD,3,(0,0))
# ---- 两张草席并排：一条条灯芯草深浅不同，布边上织着小花 ----
def mat5(x0):
  w,d=1.72,2.44; g=np.random.default_rng(int(x0*10)+40); xs=np.linspace(-w/2+.055,w/2-.055,88); tn=g.uniform(.95,1.03,89)*np.where(np.arange(89)%2,.965,1.035); y0=.040
  f=lambda x,z:y0+.0022*np.sin(z*7+x0)+.0015*np.sin(x*9)
  grid(k,xs+x0,np.linspace(-d/2,d/2,5),f,CLOTH,'#b39c66',lambda x,z:tn[int(round((x-x0-xs[0])/(xs[1]-xs[0])))]*(1+.06*np.sin(z*5+x*3)))
  for s in(-1,1):
    b=np.array([-.034,-.032,0,.032,.034]); grid(k,x0+s*(w/2-.03)+b,np.linspace(-d/2-.006,d/2+.006,13),lambda x,z:.022 if abs(x-x0-s*(w/2-.03))>.033 else f(x,z)+.006,CLOTH,'#24402f')
    for j in range(9): z=-d/2+.10+j*(d-.2)/8; c=[x0+s*(w/2-.03),f(x0,z)+.0072,z]; blossom(k,c,.021,(0,1,0),GOLD if j%2 else '#d8c9a0',CLOTH,core='#7a1c20',a0=j)
  for s in(-1,1): grid(k,x0+np.linspace(-w/2+.05,w/2-.05,9),s*(d/2-.004)+np.array([-.008,0,.008]),lambda x,z:f(x,z)+.003,CLOTH,'#8a7440')
for x0 in(-.865,.865): mat5(x0)
add(k,None,.03,dist=.25,floor=.55)
# ---- 坐垫：鼓鼓的，中间一颗扣子，四角有穗 ----
def zab(k,at,a,c,c2):
  hw=.235; g=np.array([0,.14,.32,.575,.590,.785,.800,.90,.965,1.]); g=np.concatenate([-g[:0:-1],g]); o=K(int(abs(at[0]*70+at[1]*30))+9)
  def f(sg):
    def h(x,z): u,v=x/hw,z/hw; e_=(max(0,1-abs(u)**3.2)*max(0,1-abs(v)**3.2))**.55; rr=np.hypot(u,v); return .050+sg*(.046*e_*(1-.62*np.exp(-(rr/.20)**2))-.0035*np.cos(np.arctan2(v,u)*8)*np.exp(-((rr-.35)/.2)**2))
    return h
  st_=lambda x,z:1.
  for sg in(1,-1):
    grid(o,g*hw,g*hw,f(sg),CLOTH,c); p=o.p[-1]; q=np.maximum(np.abs(p[:,0]),np.abs(p[:,2]))/hw; pin=1-.055*(1-np.minimum(np.abs(p[:,0]),np.abs(p[:,2]))/hw)*(q>.7)*((q-.7)/.3); p[:,0]*=pin; p[:,2]*=pin
    if sg>0: s_=(np.maximum(*np.abs(np.stack(np.meshgrid(g,g)).reshape(2,-1)))>.58)&(np.maximum(*np.abs(np.stack(np.meshgrid(g,g)).reshape(2,-1)))<.79); o.c[-1][s_,:3]=hx(c2)          # 一圈浅色的边
    else: o.n[-1]*=-1; i=o.i[-1]; o.i[-1]=i[:,::-1]
  o.ball((0,.066,0),(.016,.010,.016),CLOTH,c2,8)
  for sx in(-1,1):
    for sz in(-1,1): q=np.array([sx*hw,.048,sz*hw]); d=np.array([sx*.7,0,sz*.7]); o.ball(q+d*.012,.011,CLOTH,GOLD,6); [o.tube([q+d*.015,q+d*.032+[0,-.012,0],q+d*.046+[w*sz*.010,-.034,-w*sx*.010]],[.006,.009,.007],CLOTH,GOLD,4,(0,1)) for w in(-1,0,1)]
  k.put(o,(at[0],.040,at[1]),rot(a))
k=K(302); zab(k,(.02,.77),.06,'#a8752a','#e2c88a'); zab(k,(-.95,.02),-.08,'#2f5872','#a9c4cc'); zab(k,(.96,.05),.10,'#a85068','#ecc3cb'); zab(k,(-.06,-.76),.04,'#5b7a3c','#c9d3a0')
# ---- 漆桌：圆角桌面，四条弯腿，桌沿一圈金线 ----
slab(k,1.10,.68,.09,.262,.300,.010,LACQ,BLK,top='#5c1a19'); slab(k,.98,.56,.06,.232,.264,.004,LACQ,'#3a1413')
t=np.linspace(0,6.2831853,45); sq=lambda a,w,d,p_=.28:(np.sign(np.cos(a))*abs(np.cos(a))**p_*w/2,np.sign(np.sin(a))*abs(np.sin(a))**p_*d/2)
k.tube([[*(lambda q:(q[0],.3012,q[1]))(sq(a,1.02,.60,.22))] for a in t],.0032,PLAIN,GOLD,4,(0,0),flat=.5)
for sx in(-1,1):
  for sz in(-1,1): k.tube([[sx*(.43+dx),y,sz*(.225+dx*.7)] for dx,y in((0,.25),(.030,.20),(.028,.14),(.008,.09),(.012,.055),(.040,.043))],[.040,.038,.029,.022,.024,.028],LACQ,BLK,8); k.ball((sx*.47,.050,sz*.253),(.030,.012,.026),BRASS,GOLD,8)
for x,z,s,a in((.44,.22,.040,.3),(.37,.255,.026,1.2),(.475,.13,.022,2.),(-.46,-.23,.034,.8)): blossom(k,(x,.3016,z),s,(0,1,0),GOLD,PLAIN,core='#5c1a19',a0=a)
TY_=.300; add(k,.03,.02,dist=.30,floor=.36); k=K(306)
# ---- 三色团子：青瓷长盘，四串 ----
def dish(k,at,w,d,c,a=0,h=.020):
  o=K(3); prof=[(.0,.004),(.80,.006),(.93,.5*h),(1.,h),(.985,h+.003),(.90,.62*h),(.78,.012),(0,.011)]; o.lathe([(q,y) for q,y in prof],CHINA,c,26,sharp=(1,3,4)); p=o.p[0:]; [np.multiply(q,[w/2,1,d/2],out=q) for q in o.p]; k.put(o,(at[0],TY_,at[1]),rot(a))
dish(k,(-.275,.075),.40,.27,'#a9c6b8',.12)
for j in range(4):
  x=-.395+j*.080; R_=rot(.12+.05*(j-1.5)); c0=np.array([x,TY_+.045,.075]); A=c0+R_@np.array([0,.0,.115]); B=c0+R_@np.array([0,.026,-.155]); k.cyl(A,B,.0045,.0040,WOOD,LT,5)
  for w,c in enumerate(('#7d9f45','#efe6d2','#dc7f98')): q=A+(B-A)*(.13+w*.265); k.ball(q,(.036,.034,.036),CHINA,c,12)
# ---- 三层食盒：下面两层叠着，上面一层打开摆在旁边，盖子斜靠着 ----
def tier(k,at,y,a,col=BLK):
  o=K(5); w,h=.215,.062; [o.box((s*(w/2-.007),h/2,0),(.014,h,w),LACQ,col,None,.004) for s in(-1,1)]; [o.box((0,h/2,s*(w/2-.007)),(w,h,.014),LACQ,col,None,.004) for s in(-1,1)]; o.box((0,.006,0),(w-.01,.010,w-.01),LACQ,'#b04a34',None,.002); [o.box((0,h-.010,s*(w/2+.0006)),(w*.96,.004,.002),PLAIN,GOLD,None,.0005) for s in(-1,1)]; [o.box((s*(w/2+.0006),h-.010,0),(.002,.004,w*.96),PLAIN,GOLD,None,.0005) for s in(-1,1)]
  k.put(o,(at[0],y,at[1]),rot(a)); return o
B1=(.365,-.170); a1=.10; [tier(k,B1,TY_+q*.064,a1) for q in range(2)]; o=K(6); slab(o,.226,.226,.012,0,.022,.006,LACQ,BLK,top='#2a1512'); blossom(o,(.02,.0226,.0),.062,(0,1,0),GOLD,PLAIN,core=BLK,a0=.2); blossom(o,(-.062,.0226,.055),.034,(0,1,0),'#c26a7c',PLAIN,core=GOLD,a0=1.); blossom(o,(.070,.0226,-.068),.026,(0,1,0),GOLD,PLAIN,core=BLK); k.put(o,(B1[0],TY_+.128,B1[1]),rot(a1+.16))
B2=(.270,.120); a2=-.06; tier(k,B2,TY_,a2); F=K(7); fy=.014
F.box((0,fy+.022,0),(.006,.040,.190),LACQ,'#6b1b1a',None,.001); F.box((-.048,fy+.022,.0),(.092,.040,.006),LACQ,'#6b1b1a',None,.001)
for x,z,a in((-.073,-.048,.1),(-.026,-.050,-.15)):         # 饭团
  g=K(8); s_=.036; q=[(np.cos(b)*s_,np.sin(b)*s_) for b in(pi/2,pi/2+2.094,pi/2+4.189)]; pts=[]; [pts.extend([(np.cos(c_)*.012+x_*.80,np.sin(c_)*.012+y_*.80) for c_ in np.linspace(b-.9,b+.9,5)]) for (x_,y_),b in zip(q,(pi/2,pi/2+2.094,pi/2+4.189))]; pts=np.array(pts); m=len(pts)
  for s in(-1,1): g.poly([(p_[0],p_[1],s*.017) for p_ in pts],(0,0,s),CHINA,'#efe8d8')
  V=np.vstack([np.c_[pts,np.full(m,-.017)],np.c_[pts,np.full(m,.017)]]); N_o=nz(np.c_[np.vstack([pts,pts]),np.zeros(2*m)]); I=[]; [I.extend([[j,(j+1)%m,m+j],[(j+1)%m,m+(j+1)%m,m+j]]) for j in range(m)]; g.raw(V,N_o,V[:,:2],I,'#efe8d8',CHINA); g.box((0,-.016,0),(.030,.034,.0385),PLAIN,'#1d2a1e',None,.002); F.put(g,(x,fy+.036,z),rot(a,-.35))
for x in(-.076,-.048,-.020): F.box((x,fy+.022,.030),(.024,.030,.040),PLAIN,'#d9a93a',rot(.05),.007); F.box((x,fy+.0375,.030),(.013,.0016,.026),PLAIN,'#b9852a',rot(.05),.0005)   # 玉子烧
for x,z in((-.078,.074),(-.052,.080),(-.024,.074)): F.ball((x,fy+.022,z),.0155,CHINA,'#b8322a',9); F.ball((x,fy+.036,z),(.008,.003,.008),PLAIN,'#5f8a35',5)
for x,z in((.030,-.062),(.072,-.060),(.050,-.022)):     # 樱饼，外面包一片叶子
  F.ball((x,fy+.022,z),(.022,.019,.017),CHINA,'#d98a9c',10); F.sheet(lambda u,v,x=x,z=z:[x+(u-.5)*.050,fy+.022+.0215*np.sin(np.clip(v,0,1)*pi),z-.0200*np.cos(v*pi)],5,7,LEAF,'#5d7a35',True)
for q in range(11): a=r.random()*6.28; F.ball((.050+np.cos(a)*r.uniform(0,.030),fy+.020+r.uniform(0,.010),.058+np.sin(a)*r.uniform(0,.020)),.0135,MOSS,'#5d8a3a',6)
k.put(F,(B2[0],TY_,B2[1]),rot(a2))
# ---- 茶具：侧把小壶、三只杯子（里面有茶） ----
TP=(-.02,-.185); TC='#6e4030'; k.lathe([(0,0),(.034,0),(.040,.006),(.066,.030),(.068,.048),(.050,.070),(.036,.076),(.036,.080)],CHINA,TC,20,(TP[0],TY_,TP[1]),sharp=(1,6)); k.lathe([(.040,.078),(.036,.087),(.012,.093),(0,.094)],CHINA,TC,18,(TP[0],TY_,TP[1])); k.ball((TP[0],TY_+.101,TP[1]),(.010,.011,.010),CHINA,TC,8); k.tube([[TP[0]-.055,TY_+.040,TP[1]+.01],[TP[0]-.085,TY_+.060,TP[1]+.018],[TP[0]-.106,TY_+.084,TP[1]+.022]],[.016,.011,.008],CHINA,TC,8); k.tube([[TP[0]+.030,TY_+.052,TP[1]+.050],[TP[0]+.060,TY_+.070,TP[1]+.098]],[.011,.014],CHINA,TC,8); k.tube([[TP[0]+np.cos(b)*.067,TY_+.040,TP[1]+np.sin(b)*.067] for b in t[::3]],.0022,PLAIN,GOLD,4,(0,0))
for x,z,c in((-.445,-.075,'#d9cdb4'),(.045,.245,'#8fb0b4'),(.485,.075,'#d9cdb4')): k.lathe([(0,0),(.021,0),(.022,.006),(.031,.018),(.034,.054),(.0315,.055),(.029,.044)],CHINA,c,14,(x,TY_,z),sharp=(1,4,5)); k.lathe([(0,.045),(.0295,.045)],CHINA,'#7f8f35',14,(x,TY_,z))
# ---- 细口花瓶，插一枝樱花 ----
VP=np.array([-.30,TY_,-.215]); k.lathe([(0,0),(.028,0),(.046,.030),(.044,.058),(.018,.094),(.014,.120),(.020,.130),(.015,.130),(.010,.118)],CHINA,['#5f8f92']*4+['#8fb3b0']*5,16,VP,sharp=(1,6)); Q=np.array([[0,.11,0],[.010,.20,-.01],[.050,.29,-.02],[.035,.39,-.045],[.090,.47,-.05]])+VP; k.tube(Q,[.0065,.006,.005,.004,.0025],BARK,'#5a4034',6); k.tube([Q[2],Q[2]+[-.06,.05,.02],Q[2]+[-.085,.115,.03]],[.004,.003,.002],BARK,'#5a4034',5)
for c in(Q[4],Q[3]+[.012,.0,.02],Q[2]+[-.085,.115,.03],Q[2]+[-.05,.045,.03],Q[2]+[.02,.03,.018],(Q[3]+Q[4])/2+[.02,-.01,.02],Q[2]+[-.075,.085,-.0]):
  for j in range(3): n=nz(r.normal(size=3)+[0,.5,.7]); blossom(k,c+r.normal(0,.013,3),r.uniform(.024,.031),n,['#e79db2','#f0bccb','#dd87a0'][j],LEAF,a0=r.random()*6,core='#b84a66')
k.box((0,TY_-.012,0),(1.0,.02,.58),LACQ,'#5c1a19',None,.002); i0=sum(map(len,k.p)); add(k,.03,.014,'hana1',dist=.30,floor=.34)     # 桌面垫进来一块，遮蔽才算得对
# ---- 席上散的东西：紫包袱、小竹篮、折扇、纸灯 ----
k=K(303); fb=K(11); V=[]; 
fb.lathe([(0,0),(.12,.0),(.165,.035),(.170,.080),(.130,.135),(.060,.165),(.035,.178)],CLOTH,'#4a3566',24,star=lambda a:1+.045*np.cos(a*4)+.018*np.cos(a*9+1)); fb.ball((0,.190,0),(.040,.028,.034),CLOTH,'#563f76',10)
for s in(-1,1): fb.sheet(lambda u,v,s=s:[s*(.02+.150*v),.190+.075*np.sin(v*2.5)-.035*v+.010*np.cos(u*6.3),(u-.5)*(.030+.105*np.sin(min(1,v*1.15)*pi*.80))],7,9,CLOTH,'#5b437c',True); fb.tube([[s*.03,.182,.0],[s*.09,.165,.06],[s*.13,.115,.085]],[.016,.012,.009],CLOTH,'#4a3566',6,(0,0))
for q in range(9): a=q*2.4; h=.045+.075*((q*.618)%1); R1=.166 if h<.09 else .148; n=np.array([np.cos(a),.25 if h<.09 else .75,np.sin(a)]); blossom(fb,[np.cos(a)*(R1+.008),h,np.sin(a)*(R1+.008)],.022,n,'#d9b8d0',CLOTH,core=GOLD,a0=q)
k.put(fb,(-.56,.040,-1.20),rot(.5))
bk=K(12); 
for j in range(7): y=.012+j*.021; R1=.115+.022*np.sin(j/6*pi*.7); bk.tube([[np.cos(a)*R1*(1+.018*(-1)**(int(round(a/6.2831853*28))+j)),y,np.sin(a)*R1*(1+.018*(-1)**(int(round(a/6.2831853*28))+j))] for a in np.linspace(0,6.2831853,29)],.0125,BAMB,['#8a6a34','#76572a'][j%2],5,(0,0))
bk.lathe([(0,.012),(.11,.012)],THATCH,'#5a4524',14); bk.tube([[np.cos(a)*.118,.150+.19*np.sin(a),0] for a in np.linspace(0,pi,13)],.0085,BAMB,'#8a6a34',6); bk.sheet(lambda u,v:(lambda a,q:[np.cos(a)*q,.158+.012*np.sin(a*5)*v-.050*max(0,v-.72)*3.6,np.sin(a)*q])(u*6.2831853,.03+.122*v),25,7,CLOTH,'#7f9aa8',True)
for x,z,y,c in((.03,.03,.180,'#c4392c'),(-.045,.02,.178,'#c4392c'),(.0,-.05,.182,'#d58a2c'),(.055,-.035,.176,'#d58a2c')): bk.ball((x,y,z),(.034,.031,.034),CHINA,c,10); bk.cyl((x,y+.026,z),(x+.006,y+.044,z),.003,.002,WOOD,DK,4)
k.put(bk,(.50,.040,-1.20),rot(-.6))
fn_=K(13); n_=13
for q in range(n_): a0=(q/n_-.5)*2.2; a1=((q+1)/n_-.5)*2.2; am=(a0+a1)/2; fn_.sheet(lambda u,v,a0=a0,a1=a1:(lambda a,q_:[np.sin(a)*q_,.012+.010*(1-abs(u-.5)*2),-np.cos(a)*q_])(a0+(a1-a0)*u,.10+.13*v),3,5,PAPER,'#efe2cc',True); fn_.beam([0,.010,0],[np.sin(a0)*.225,.010,-np.cos(a0)*.225],.006,.004,BAMB,'#6d3a26',.001)
for m_ in fn_.c: 
  pass
for i_,p_ in enumerate(fn_.p):
  if fn_.m[i_][0,0]*255>7.5 and fn_.m[i_][0,0]*255<8.5: q_=np.hypot(p_[:,0],p_[:,2]); w_=np.clip((q_-.10)/.13,0,1)[:,None]; fn_.c[i_][:,:3]=hx('#e8d6bc')*(1-w_)+hx('#b8405c')*w_
for x,z,s in((.03,-.185,.022),(-.07,-.165,.017),(.10,-.150,.015)): blossom(fn_,(x,.0245,z),s,(0,1,0),'#f3e6d2',PLAIN,core=GOLD,a0=x*9)
fn_.ball((0,.014,0),(.007,.005,.007),BRASS,GOLD,6); k.put(fn_,(.03,.046,1.12),rot(.12,.46),1.12)     # 斜靠在前面那个坐垫上，哪边看都是扇子
ld=K(14)                                                     # 纸灯：木框、四面纸、提梁
for sx in(-1,1):
  for sz in(-1,1): ld.beam([sx*.085,0,sz*.085],[sx*.075,.33,sz*.075],.016,.016,LACQ,BLK,.003)
for y,w in((.028,.190),(.312,.168)):
  for s in(-1,1): ld.box((0,y,s*w/2*.93),(w,.015,.014),LACQ,BLK,None,.002); ld.box((s*w/2*.93,y,0),(.014,.015,w),LACQ,BLK,None,.002)
for q in range(4): Rq=rot(q*pi/2); o=K(15); o.sheet(lambda u,v:[(u-.5)*(.158-.02*v),.035+.27*v,.079-.010*v],3,3,PAPER,'#ecd9b0',True,glow=1.); o.beam([-.078,.17,.077],[.078,.17,.077],.006,.006,LACQ,BLK,.001); o.beam([0,.035,.081],[0,.305,.072],.006,.006,LACQ,BLK,.001); blossom(o,(.036,.10,.0815),.022,(0,.04,1),'#c26a7c',PLAIN,core=GOLD,a0=q); ld.put(o,(0,0,0),Rq)
slab(ld,.21,.21,.012,.325,.342,.005,LACQ,BLK); ld.tube([[np.cos(a)*.055,.34+.055*np.sin(a),0] for a in np.linspace(0,pi,9)],.006,BRASS,GOLD,6); k.put(ld,(1.64,.040,-.22),rot(.35))
add(k,.03,.016,dist=.30,floor=.36); k=K(307)
for q in range(64):                                          # 落在席上的花瓣
  x,z=r.uniform(-1.9,1.9),r.uniform(-1.4,1.4)
  if abs(x)<.60 and abs(z)<.40: continue
  a=r.random()*6.28; s=r.uniform(.016,.024); y=.050 if abs(x)<1.6 and abs(z)<1.1 else .040; c=np.array([x,y,z]); d=np.array([np.cos(a),r.normal(0,.12),np.sin(a)]); w=np.array([-np.sin(a),r.normal(0,.12),np.cos(a)]); k.poly([c+(d*t_+w*y_)*s for t_,y_ in((-1,0),(-.3,.62),(.5,.60),(.95,.22),(.75,0),(.95,-.22),(.5,-.60),(-.3,-.62))],(0,1,0),PLAIN,['#e3a0b3','#edc0cc','#d98aa2'][q%3])
add(k,None,.02,'hana1',dist=.1,floor=.8)
# ---- 大红纸伞 ----
um=K(127); NR=36; RR=1.56; YT=2.60; nu=NR*4+1; rs=np.array([.045,.16,.32,.468,.473,.577,.582,.80,1.02,1.24,1.40,1.488,1.493,1.533,1.537,1.56])
hy=lambda q:YT-.10*(q/RR)-.44*(q/RR)**1.55
def cano(u,v): i=v*(len(rs)-1); j=min(int(i+1e-6),len(rs)-2); q=rs[j]+(rs[j+1]-rs[j])*(i-j); a=u*6.2831853; f=abs(np.sin(u*NR*pi)); return [np.cos(a)*q*(1-.012*f*(q>1.5)),hy(q)-.030*f*(q/RR)**.8,np.sin(a)*q*(1-.012*f*(q>1.5))]
um.sheet(cano,nu,len(rs),PAPER,RED2,True)
for side in(-2,-1):
  C=um.c[side].reshape(len(rs),nu,4); f=np.abs(np.sin(np.linspace(0,1,nu)*NR*pi)); 
  for j,q in enumerate(rs):
    w=q/RR; c=hx('#6c1a18')*(1-w)+hx('#8a2a22')*w
    if .47<q<.58: c=hx('#d8c19a')
    if q<.1: c=hx('#2c1a18')
    if 1.49<q<1.535: c=hx('#d8c19a')
    if q>1.535: c=hx('#2c1a18')
    C[j,:,:3]=np.clip(c*(1 if side==-2 else 1.12)*(.80+.24*f)[:,None],0,1)          # 贴着伞骨的地方深一条
for q in range(NR):
  a=q*6.2831853/NR; d=np.array([np.cos(a),0,np.sin(a)]); P=[d*x+[0,hy(x)-.013,0] for x in(.05,.55,1.05,RR+.022)]; um.tube(P,[.0065,.007,.007,.006],BAMB,'#a97f3e',4,(0,1)); um.ball(d*(RR+.024)+[0,hy(RR+.02)-.013,0],(.0095,.0095,.0095),BRASS,GOLD,5); um.tube([d*.045+[0,1.98,0],d*.86+[0,hy(.86)-.022,0]],[.0060,.0070],BAMB,'#8a5f2c',4,(0,0))
L5=['#c9922e','#2f7f86','#b8405c','#5f8a3a','#d9cdb0']      # 伞里的五色彩线：在支骨之间来回穿
ys=lambda q:1.98+(hy(.86)-.022-1.98)*(q-.045)/(.86-.045)
for z0,z1,c_ in((.26,.36,0),(.38,.48,1),(.50,.60,2),(.62,.72,3)):
  P=[]; [P.append([np.cos(q*6.2831853/NR)*(z0 if q%2 else z1),ys(z0 if q%2 else z1),np.sin(q*6.2831853/NR)*(z0 if q%2 else z1)]) for q in range(NR+1)]; um.tube(P,.0045,PLAIN,L5[c_],3,(0,0))
um.lathe([(.030,1.94),(.060,1.95),(.064,2.01),(.050,2.03),(.030,2.03)],LACQ,BLK,14,sharp=(1,2)); um.lathe([(.030,2.48),(.055,2.49),(.055,2.55),(.030,2.56)],LACQ,BLK,14)
um.lathe([(.120,2.565),(.115,2.592),(.060,2.635),(.045,2.690),(.050,2.700),(.030,2.712),(.022,2.755),(.0,2.775)],PLAIN,['#2c1a18']*4+[GOLD]*2+['#2c1a18']*2,18,star=None)
um.cyl([0,.10,0],[0,1.05,0],.034,.033,LACQ,BLK,12); um.cyl([0,1.05,0],[0,2.60,0],.027,.022,LACQ,'#5c1a19',12); [um.lathe([(.034,y),(.041,y+.006),(.041,y+w-.006),(.034,y+w)],BRASS,GOLD,14) for y,w in((.98,.075),(.20,.05),(1.88,.03))]
ti=np.array([.060,1.90,.030]); um.tube([[.02,1.93,.01],ti,ti-[0,.12,0]],.0045,CLOTH,'#b8405c',4,(0,0)); um.ball(ti-[0,.135,0],.020,BRASS,GOLD,8); um.tube([ti-[0,.15,0],ti-[0,.20,0],ti-[0,.30,0]],[.010,.017,.021],CLOTH,'#9a2a2e',8)
T=rot(0,.13,.09); u0=np.array([1.69,0,-1.19]); k=K(304); k.put(um,u0,T); add(k,.0,.045,dist=.9,floor=.42)
# 伞座：两根十字叠放的黑漆方木，包铜角
k=K(305)
for a,y in((.10,.066),(.10+pi/2,.130)):
  R_=rot(a); q=K(16); q.box((0,0,0),(.52,.075,.115),LACQ,BLK,None,.010); [q.box((s*.235,0,0),(.055,.080,.120),BRASS,GOLD,None,.006) for s in(-1,1)]; k.put(q,u0+[0,y,0],R_)
k.lathe([(.075,.165),(.070,.22),(.048,.245),(.036,.245)],LACQ,BLK,16,(u0[0],0,u0[2]),sharp=(1,));
add(k,.0,.03,floor=.40)
# ==================== 写进 props5.wasm：st_tree 里旧的拿掉，新的单独两块（st_hana 大件，hana1 桌上的小东西和花瓣，远了不画） ====================
FN=H+'/../../../site/models/ch5_env/props5.wasm'; R=rd(FN); m=R['st_tree']; p=m['p']; I=m['i'].reshape(-1,3); b=(p[:,0]>BOX[0])&(p[:,0]<BOX[1])&(p[:,2]>BOX[2])&(p[:,2]<BOX[3]); s=b[I].sum(1); assert set(np.unique(s))<={0,3},'有别的东西跨在框边上'
I=(np.cumsum(~b)-1)[I[s==0]]; R['st_tree']={**{q:m[q][~b] for q in('p','n','u','c','m')},'i':I.ravel().astype('<u2')}; print('st_tree 拿掉',int((s==3).sum()),'面')
for nm,L in ACC.items():
  off=0; Z={q:[] for q in 'pnucmi'}
  for a in L: [Z[q].append(a[q]+(off if q=='i' else 0)) for q in 'pnucmi']; off+=len(a['p'])
  Z={q:np.concatenate(Z[q]) for q in Z}; Z['p']=Z['p']+AT; q=Z['p']; print(nm,len(q),'点',len(Z['i']),'面',q.min(0).round(2),q.max(0).round(2)); save('/tmp/hn.wasm',{'x':Z}); R[nm]=rd('/tmp/hn.wasm')['x']
wr(FN,R)
# 从毛毡里钻出来的草、花、石子拿掉（不改别的布点）
sys.path[:0]=[H+'/../hero']; import try_ch1 as t5; PF=H+'/../../../site/models/ch5_env/place.wasm'; P=t5.rd(open(PF,'rb').read()); c=0
for q in P: w=P[q]['p'][:,[0,2]]/128-256; s=(np.abs(w[:,0]-AT[0])<2.36)&(np.abs(w[:,1]-AT[2])<1.86); (print('拿掉',q,int(s.sum())) if s.any() else None); P[q]=P[q][~s]; c+=int(s.sum())
if c: t5.wr(PF,P)
print('写好了',os.path.getsize(FN)//1024,'KB')
