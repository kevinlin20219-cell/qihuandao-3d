# 七 万叶重光：一棵撑满天的大树，八片光之叶亮在枝头，八个孩子围着树根站一圈
HR=int(W*.80); BR_=11.5
H=isle(57,BR_,lambda x,y,z:z*.8+1.1+1.1*np.exp(-(np.hypot(x,y-1.)/4.5)**2)-1.6*(1-ss(.9,1.5,np.abs(x-4.6-.5*np.sin(y*.5))))*(y<-3.),deep=.95)
riv=lambda x,y:(np.abs(x-4.6-.5*np.sin(y*.5))<1.4)&(y<-3.); cover(H,lambda x,y:riv(x,y)|sp(x,y,0,.6,2.6),(wh,yl,pkf),1.25,gr,230)
W_=water('溪',(.03,.46,.52)); y=np.linspace(-11.9,-3.4,24); ribbon(4.6+.5*np.sin(y*.5),y,y*0+.75,y*0+1.25,W_); sheet(4.6+.5*math.sin(-5.9),-11.8,.72,2.5,7,2.); put(rock(12,STN,5,.4,.9,link=True),4.4,-2.9,1.6,1,(1.7,1.0,1.1)); sheet(4.45,-3.5,2.0,1.0,1.2,.25); splash(4.45,-4.0,.8,1.6,18,.2)
g=np.random.default_rng(12); GL=leafmat('光叶',(.42,.24,.02),(.85,.50,.05),.5,var=.04); L1=leafmat('冠绿',(.055,.15,.014),(.24,.36,.035),.5,var=.05); TRK=pbr('古干','bark',.35,1.,.10,.85,tint=(3.6,2.5,1.7),moss=.6,mossup=.5)
# 树干：几股拧在一起
for j in range(7): a0=j*.898; u=np.linspace(0,1,22); tw=a0+1.5*u; r_=1.05*(1-u*.55)+1.7*np.exp(-u*11); mb=MB(); tube(mb,np.stack([r_*np.cos(tw)+.5*np.sin(u*3),.9+r_*.9*np.sin(tw),1.2+u*8.2],1),(.95*(1-u*.35)+.35*np.exp(-u*10)),14,bumps=.12); mb.obj('干',[TRK])
for j in range(12): a=j*.5236+.2; l=g.uniform(3.6,5.8); v=np.linspace(0,1,14)[:,None]; q=np.array((1.5*math.cos(a),.9+1.4*math.sin(a),2.7)); e=np.array((l*math.cos(a),.9+l*.9*math.sin(a),0.)); e[2]=float(H(e[0],e[1])[0])-.2; mb=MB(); tube(mb,q+(e-q)*v+np.array((0,0,.5))*np.sin(v*3.1)+np.array((-math.sin(a),math.cos(a),0))*.4*np.sin(v*5+j),.62*(1-v[:,0]*.85),10); mb.obj('根',[TRK])
C=[];R=[]; top=np.array((.35,.9,9.0)); BT=[]
for j in range(26):
    a=j*2.39996; lv=j/25; rx_=(12.6-4.6*lv)*math.sqrt(.25+.75*g.random()); e=np.array((rx_*math.cos(a),.9+rx_*.62*math.sin(a),9.6+7.4*lv+g.normal(0,.3)-.022*rx_**2)); v=np.linspace(0,1,12)[:,None]; mb=MB(); tube(mb,top+(e-top)*v+np.array((0,0,1.1))*np.sin(v*3.1)*(1-lv),.62*(1-v[:,0]*.86)*(1.1-lv*.5),8); mb.obj('枝',[TRK]); C.append(e+np.array((0,0,.3))); R.append(g.uniform(2.3,3.0)); BT.append(e)
    if j%2==0: C.append(top+(e-top)*.62+np.array((0,0,1.4))); R.append(2.2)

for x_,z_,r_ in((-10.6,9.7,2.3),(-8.7,11.8,2.6),(-6.2,13.7,2.8),(-3.2,15.1,2.9),(0,15.7,3.),(3.2,15.1,2.9),(6.2,13.8,2.8),(8.7,11.9,2.6),(10.6,9.8,2.3),(7.2,10.4,2.6),(-7.2,10.2,2.6),(4.6,11.4,2.8),(-4.4,11.4,2.8),(1.2,12.6,2.9),(9.4,10.4,2.4)): C.append(np.array((x_+g.normal(0,.3),-.6+g.normal(0,.7),z_-.3))); R.append(r_)
mb=MB(); puffs(mb,C,R,1700,.36,g,0,.66); mb.obj('冠',[L1]); mb=MB(); puffs(mb,[c+np.array((0,-.12,.12)) for c in C],[r*1.03 for r in R],330,.38,g,0,.66); mb.obj('金叶',[GL])
mb=MB(); [ (lambda p,l:tube(mb,np.array([p,p+np.array((.1,0,-l*.5)),p+np.array((0,0,-l))]),np.array([.045,.035,.015]),5))(np.array((g.uniform(-11,11),g.uniform(-3.5,4),8.4)),g.uniform(1.4,3.6)) for _ in range(34)]; mb.obj('气根',[bark])
# 八片光之叶
LG=emis('光之叶',(1.,.43,.05),1.9)
for j,(x_,z_) in enumerate(((-9.6,8.3),(-7.0,11.4),(-4.0,8.7),(-2.2,13.6),(2.6,12.4),(4.4,8.9),(7.6,11.0),(10.0,8.5))):
    q=np.array((x_,-5.6+.22*abs(x_)*.9,z_-.1)); mb=MB(); blades(mb,np.array([q]),np.array([[.35*(-1)**j,-.2,-1.]]),np.array([[0,-1.,.2]]),1.35,.80,g,0,.12,.1,((0,.10),(.25,.85),(.5,1.),(.78,.62),(1,.03))); mb.obj('光叶片',[LG]); lamp(tuple(q+np.array((0,-.9,-.5))),260,(1,.72,.28),.5)
# 八座小石灯围一圈，和孩子一一对应
IDR=['beibei','oudi','paipai','jiashuo','youyou','jiaxun','tangtuan','hanhan']; AC=[('call_signal_raise',.6),('call_signal_raise',.75),('idle',.2),('call_signal_raise',.55),('call_signal_raise',.65),('idle',.5),('cheer',.35),('cheer',.5)]
for k,(x_,y_) in enumerate(((-7.4,-2.6),(-5.7,-4.4),(-3.8,-3.6),(-1.9,-5.6),(.1,-4.4),(2.0,-5.8),(6.9,-4.9),(8.6,-3.2))): child(IDR[k],*AC[k],x_,y_,float(H(x_,y_)[0]),-.05*x_,1.95)
for x_,y_ in((-9.2,-3.6),(-5.2,-8.1),(-.4,-9.6),(10.3,-1.2)): z=float(H(x_,y_)[0]); lathe([(.46,0),(.42,.2),(.24,.3),(.22,.8),(.44,.92),(.40,1.0)],BLK,(x_,y_,z),10); ball((x_,y_,z+1.32),.34,emis('石灯',(1.,.62,.2),5.),(1,1,1.15)); lamp((x_,y_-.8,z+1.5),90)
BU=[bush(1,G1),bush(2,G2,wh),bush(3,G1,pkf),bush(4,G3,vi)]; plant('丛',BU,[-10.2,-9.0,-7.6,9.4,10.2,7.6,-3.0,2.4,7.4],[.6,3.4,-6.4,2.8,-.8,-7.2,-10.,-8.6,5.2],[1.1,1.2,1.,1.2,1.1,1.,.8,.8,1.1],H); plant('蕨',[fern(k,gr,11,1.5) for k in(1,2)],[-4.4,-2.6,2.6,6.4,-8.4],[.6,3.2,3.4,1.0,-1.8],[1.1]*5,H)
path_([(-1.0,-3.4),(-1.4,-6.),(-2.,-9.4)],H)
n=150; scatter('光粒',[rock(61,emis('光粒',(1.,.80,.36),8.),2,.1,1.)],np.stack([rg.uniform(-12,12,n),rg.uniform(-9,1,n),rg.uniform(1.8,13,n)],1),None,rg.uniform(.04,.10,n))
EV=.16; CAM=((0,-46,12.5),(0,0,7.2),38.)
