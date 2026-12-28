# 二 激流飞筏：崖上瀑布、急流、木筏、船屋、石龟、粉樱和柳树
cx=lambda y:1.5*np.sin(y*.40+.5)+.5; hw=2.9; riv=lambda x,y:(np.abs(x-cx(y))<hw+.2)&(y<4.4)
def cut(x,y,z): cl=ss(4.3,5.0,y+.5*np.sin(x*1.3)); ch=1-ss(1.3,2.1,np.abs(x-cx(5.))); return z+1.2+5.2*cl*(1-.18*ch)*(1-.35*ss(5.5,9,np.abs(x-1)))-3.1*(1-ss(hw-.6,hw+.3,np.abs(x-cx(y))))*(1-cl)
H=isle(8,10,cut); cover(H,lambda x,y:riv(x,y)|(np.abs(x-cx(5.))<1.9)&(y>4)); W_=water('河',(.015,.42,.50)); y=np.linspace(-10.6,4.9,74); ribbon(cx(y),y,.95+.05*y,y*0+hw,W_)
x0=float(cx(5.)); zt=float(H(x0,6.)[0])+.15; ribbon([x0]*8,np.linspace(4.7,8.6,8),[zt]*8,[1.6]*8,W_); sheet(x0,4.55,zt+.05,3.0,zt-1.0,.9); splash(x0,3.3,1.25,3.6,50,.36); sheet(float(cx(-10.4)),-10.5,.44,5.6,8,2.2)
for k,(a,b,q) in enumerate(((-1.7,1.9,.85),(1.6,.2,.95),(-1.9,-4.6,.8),(1.7,-6.0,1.0),(-.2,-7.8,.6),(2.3,2.6,.8))):
    xk=float(cx(b))+a; zk=.95+.05*b; put(rock(k+3,STN,5,.4,.8,link=True),xk,b,zk+.05,k,q); splash(xk,b-.75*q,zk+.02,1.7*q,14,.20)
for k,(x,q,z,h) in enumerate(((-3.2,1.5,3.6,1.6),(-6.,1.7,3.2,1.5),(5.6,1.6,3.4,1.6),(-1.2,1.2,2.2,1.5),(4.3,1.2,2.,1.5),(7.8,1.3,2.6,1.3))): put(rock(k+20,STN,5,.45,1.,link=True),x,4.5,z,k,(q,q*.8,h))
rf=empty(float(cx(-1.6)),-1.6,1.22,-.22,1.25); rf.rotation_euler=(.10,.05,-.22)
for k in range(7): o=pole([(-1.26+.42*k,-1.9+rg.normal(0,.1),0),(-1.26+.42*k,1.9+rg.normal(0,.1),0)],.23,wood,12,par=rf)
for q in(-1.2,1.2): pole([(-1.5,q,.22),(1.5,q,.22)],.09,ROPE,6,par=rf)
pole([(0,1.3,0),(0,1.3,4.0)],.08,wood,8,par=rf); V=np.array([(0,1.3,3.95),(1.75,1.5,3.45),(0,1.3,2.75)]); o=mesh('旗',V,np.array([[0,1,2]]),RED,smooth=False); o.parent=rf; pole([(1.55,-1.0,.9),(.7,-2.9,-.5)],.06,wood,6,par=rf); splash(float(cx(-3.6))+.3,-4.1,.98,3.0,34,.24); splash(float(cx(-1))+1.9,-1.6,1.02,.6,12,.2); splash(float(cx(-1))-1.7,-1.6,1.02,.6,12,.2)
for k,a,ph,dx,dy,rz in(('youyou','call_signal_raise',.6,-.5,-1.2,-.25),('tangtuan','cheer',.35,.75,-.2,.25),('hanhan','call_signal_raise',.75,-.75,.55,-.2)): child(k,a,ph,float(cx(-1.6))+dx*1.15,-1.6+dy*1.15,1.45,rz)
house(-6.4,.2,float(H(-6.4,-.6)[0])-.1,.45,wood,flat('红瓦',(.62,.14,.07),.7),3.3,3.0,2.2,1.05); path_([(-6.1,-2.0),(-5.4,-3.6),(-4.2,-4.6)],H)
for i in range(5): pole([(-3.6,-5.0+.0*i,.9),(-3.6,-5.0,2.0)],.1,wood2) if i==0 else None
for k in range(5): box('栈桥',(-2.75+.42*k*.9,-5.0,1.62),(.36,1.7,.12),wood)
for x in(-2.9,-1.4): [pole([(x,-5.0+q,.2),(x,-5.0+q,2.1)],.12,wood2) for q in(-.85,.85)]
# 石龟
tx,ty=6.7,-4.4; tz=float(H(tx,ty)[0]); e=empty(tx,ty,tz+.15,-.7,1.25); o=put(rock(31,STN,5,.25,.75,link=True),0,0,.55,0,(1.15,1.0,1.05)); o.parent=e; [ball((a,b,.15),.36,STN,(1.2,1,.7),par=e) for a,b in((-.85,-.7),(.85,-.7),(-.85,.7),(.85,.7))]; ball((0,-1.35,.75),.42,STN,(.9,1.1,.9),par=e); [ball((sg*.19,-1.72,.86),.07,flat('眼',(.02,.02,.02),.2),par=e,sub=2) for sg in(-1,1)]
PT=tree(11,PK,6.6,3.1,n=560,L=.34); TR=[tree(k,[G1,G2,G1][k],[6.8,6.0,7.2][k],[3.0,2.7,3.1][k]) for k in range(3)]
def willow(seed,H_=6.5):
    g=np.random.default_rng(seed); mb=MB(); u=np.linspace(0,1,9); tube(mb,np.stack([.5*u**2,u*0,-.3+u*H_*.7],1),.42*(1-u*.5),12); P=[];D=[]
    for j in range(90): a=g.random()*6.28; r=2.9*g.random()**.5; top=np.array((.5+r*math.cos(a),r*math.sin(a),H_*(1.02-.10*r))); l=g.uniform(2.6,4.8)*(.55+.18*r); v=np.linspace(0,1,34)[:,None]; q=top+np.array((math.cos(a)*.5,math.sin(a)*.5,0))*v**.5-np.array((0,0,l))*v; P.append(q+g.normal(0,.05,(34,3))); D.append(np.tile((0,0,-1.),(34,1))+g.normal(0,.35,(34,3)))
    P=np.concatenate(P); D=np.concatenate(D); blades(mb,P,unit(D),unit(g.normal(0,.6,(len(P),3))+np.array((0,-.6,.3))),.42,.13,g,1); puffs(mb,[(.5,0,H_*.98)],[2.3],700,.34,g,1,.45); return mb.obj('柳',[bark,G2],link=False)
plant('树',TR+[PT,willow(3)],[-8.6,-6.8,-4.2,6.4,8.6,-3.6,7.6,-8.8],[3.4,7.0,8.2,7.6,4.6,6.4,-.2,-3.4],[.85,1.1,1.0,1.1,.95,.95,1.0,.62],H,[0,1,2,2,0,3,4,1]); plant('松',[conifer(k,bark,ND,H=8,R=.24,L0=2.4) for k in range(2)],[3.6,-1.4],[8.6,8.9],[.9,1.],H)
BU=[bush(1,G1),bush(2,G2,wh),bush(3,G3,vi),bush(4,G1,pkf)]; plant('丛',BU,[-9.2,-8.4,-4.4,-3.7,5.0,8.6,5.0,-7.0,8.2,6.0],[.8,-1.6,2.6,-6.6,1.6,-2.4,-7.4,-5.6,-5.8,3.4],[1.,1.1,1.,.8,1.1,1.,.9,1.,.9,1.],H)
RE=mat('蒲')[0]; plant('草丛',[fern(k,gr,11,1.4) for k in(1,2)],[-2.9,-3.6,4.1,4.6,3.6],[.8,-1.6,-2.6,-.6,-8.2],[1.]*5,H)
for x,y,q,m in((-5.0,-6.3,.95,RED),(-5.7,-6.6,.65,RED),(5.2,-5.9,.8,orf)): shroom(x,y,float(H(x,y)[0]),q,m)
CAM=((2.,-34,14.),(0,0,2.5),41.)
