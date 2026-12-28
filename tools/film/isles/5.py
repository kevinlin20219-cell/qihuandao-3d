# 五 樱海和鸣：巨大的樱花树、花池红桥、大鼓、石琴、打瞌睡的大鼓肚兽、红伞
px_,py_=.8,-4.2; pond=lambda x,y:np.hypot((x-px_)*.72,(y-py_)*1.05)<3.0
H=isle(31,10,lambda x,y,z:z+1.4+1.5*ss(2.,5.5,y+x*.15)-1.7*np.maximum(1-ss(2.3,3.1,np.hypot((x-px_)*.72,(y-py_)*1.05)),(1-ss(.7,1.3,np.abs(x-2.2)))*(y<-4))); PG=leafmat('花瓣草',(.10,.24,.02),(.42,.52,.08),.45)
cover(H,lambda x,y:pond(x,y)|((np.abs(x-2.2)<1.2)&(y<-4)),(wh,pkf,pkf),1.,PG,200); W_=water('池',(.03,.42,.48)); a=np.linspace(0,2*np.pi,65)[:-1]; V=np.concatenate([[(px_,py_,1.25)],np.stack([px_+4.6*np.cos(a),py_+3.2*np.sin(a),a*0+1.25],1)]); mesh('池面',V,np.array([[0,1+i,1+(i+1)%64] for i in range(64)]),W_); ribbon([2.2]*12,np.linspace(-10.3,-5,12),[1.22]*12,[1.15]*12,W_); sheet(2.2,-10.2,1.2,2.3,7.5,2.)
sb=pbr('樱皮','bark',.8,1.,.03,.7,tint=(3.2,2.2,1.8)); PK2=leafmat('樱深',(.88,.22,.42),(1.,.55,.70),.6,.6,.15,(1.12,.95,1.),.02)
# 主树：盘着的粗干，一大片花冠
g=np.random.default_rng(4); mb=MB(); u=np.linspace(0,1,14); ax=np.stack([-1.8+1.0*np.sin(u*3.4),3.4-.6*u,2.2+u*7.4],1); tube(mb,ax,.95*(1-u*.55)*(1+1.1*np.exp(-u*9)),16,bumps=.14); C=[];R=[]
for j in range(11): a=j*2.4; q=ax[8+j%6]; l=3.2+1.5*g.random(); e=q+np.array((math.cos(a)*l*1.15,math.sin(a)*l*.8,.9+1.7*g.random())); v=np.linspace(0,1,9)[:,None]; tube(mb,q+(e-q)*v+np.array((0,0,.7))*np.sin(v*3.1),.34*(1-v[:,0]*.8),8); C+=[e,q+(e-q)*.6+np.array((0,0,.7))]; R+=[1.55+.5*g.random(),1.35]
C.append(ax[-1]+np.array((0,0,1.9))); R.append(2.1); puffs(mb,C,R,900,.32,g,1,.72); mb.obj('大樱',[sb,PK],link=True)
for j in range(8): a=j*.8; q=np.array((-1.8,3.4,2.8)); v=np.linspace(0,1,9)[:,None]; e=np.array((-1.8+2.6*math.cos(a),3.4+2.2*math.sin(a),0)); e[2]=float(H(e[0],e[1])[0])-.15; m2=MB(); tube(m2,q+(e-q)*v+np.array((0,0,.35))*np.sin(v*3.1),.42*(1-v[:,0]*.8),8); m2.obj('根',[sb])
CH=[tree(10+k,[PK,PK2,PK][k],[6.4,5.6,5.0][k],[2.9,2.6,2.3][k],sb,520,.33) for k in range(3)]; plant('樱',CH,[6.2,8.4,4.0,-8.3,-7.2],[5.2,1.4,8.0,2.2,7.2],[1.1,.95,1.05,.95,1.05],H,[0,1,2,1,0]); plant('松',[conifer(3,bark,ND,H=8,R=.24,L0=2.4)],[1.6,8.0,-4.6],[8.8,6.2,8.9],[1.,.85,.9],H)
# 红桥
n=15
for i in range(n): q=(i+.5)/n; zz=1.75+1.25*math.sin(math.pi*q); box('桥板',(-2.2+6.8*q,-4.6,zz),(.50,1.7,.13),wood,ry=-math.cos(math.pi*q)*.52)
for sy in(-.9,.9):
    u=np.linspace(0,1,24); [ (lambda mb:(tube(mb,np.stack([-2.3+7.0*u,u*0-4.6+sy,1.75+1.25*np.sin(np.pi*u)+dz],1),np.full(24,.10),8),mb.obj('栏',[RED])))(MB()) for dz in(.0,1.0)]
    for i in range(7): q=i/6; x=-2.3+7.0*q; z0=1.75+1.25*math.sin(math.pi*q); pole([(x,-4.6+sy,z0-.3),(x,-4.6+sy,z0+1.25)],.13,RED,10); ball((x,-4.6+sy,z0+1.32),.17,BRS:=flat('铜帽',(.90,.58,.12),.35,.6),sub=3)
# 大鼓
e=empty(-5.9,-5.0,float(H(-5.9,-5.0)[0]),.35,1.3); o=lathe([(1.0,-.85),(1.22,-.4),(1.28,0),(1.22,.4),(1.0,.85)],RED,(0,0,1.75),32,e); o.rotation_euler=(math.pi/2,0,0); o=lathe([(1.03,0),(1.0,.05),(.001,.06)],CRM,(0,-.85,1.75),32,e); o.rotation_euler=(math.pi/2,0,0)
for q in np.arange(18)*6.283/18: ball((1.06*math.cos(q),-.78,1.75+1.06*math.sin(q)),.07,BRS,par=e,sub=2)
for sg in(-1,1): box('鼓架',(sg*1.15,0,.65),(.22,1.9,.22),wood2,par=e); [box('鼓腿',(sg*1.2,q,.8),(.2,.2,1.7),wood2,par=e) for q in(-.6,.6)]
mt=np.linspace(0,2*np.pi,20); [ (lambda mb:(tube(mb,np.stack([.42*math.cos(q)+.26*np.cos(mt)*.8,mt*0-.93,1.75+.42*math.sin(q)+.26*np.sin(mt)*.8],1),np.full(20,.045),6),setattr(mb.obj('鼓纹',[RED]),'parent',e)))(MB()) for q in(1.57,3.67,5.76)]
# 石琴
sl=pbr('琴石','rock',.55,.9,.06,.7,tint=(4.2,4.2,4.4),moss=.2)
for k in range(6): h=1.1+.42*k; x_=5.0+.78*k*.92; y_=-7.6+.62*k; x_=min(x_,8.9); z0=float(H(x_,y_)[0]); o=box('琴板',(x_,y_,z0+h/2-.1),(.72,.34,h),sl,.55,bv=.12); mb=MB(); t_=np.linspace(0,2*np.pi,16); tube(mb,np.stack([.17*np.cos(t_),t_*0-.21,.17*np.sin(t_)+h*.20],1),np.full(16,.04),5); q=mb.obj('刻',[GOLD]); q.location=o.location; q.rotation_euler=o.rotation_euler
# 大鼓肚兽：圆滚滚，抱着肚子睡
B_=empty(5.9,-.4,float(H(5.9,-.6)[0]),-.42,1.25); FU=flat('毛',(.62,.30,.12),.9); BL=flat('肚皮',(.96,.78,.52),.9); ball((0,0,1.35),1.6,FU,(1,.95,.92),par=B_); ball((0,-.62,1.25),1.12,BL,(1,.85,.95),par=B_); ball((0,-.35,2.85),1.02,FU,(1.08,.95,.88),par=B_); ball((0,-1.12,2.62),.46,BL,(1.15,.7,.75),par=B_)
for sg in(-1,1): ball((sg*.72,-.1,3.65),.36,FU,(1,.6,1),par=B_); ball((sg*.72,-.28,3.65),.22,pkf,(1,.5,1),par=B_); ball((sg*1.35,-.75,1.75),.42,FU,(.8,1.2,1.3),par=B_); ball((sg*.85,-1.05,.32),.50,FU,(1,1.3,.7),par=B_); t_=np.linspace(math.pi*1.1,math.pi*1.9,9); mb=MB(); tube(mb,np.stack([sg*.42+.20*np.cos(t_),t_*0-1.24,3.02+.14*np.sin(t_)],1),np.full(9,.045),6); o=mb.obj('闭眼',[flat('墨',(.06,.03,.02),.5)]); o.parent=B_; ball((sg*.72,-1.10,2.68),.17,pkf,(1,.4,.7),par=B_,sub=3)
ball((0,-1.46,2.80),.13,flat('鼻',(.10,.04,.03),.3),(1.3,.8,.8),par=B_,sub=3)
# 红伞和长凳、石灯笼
ux,uy=-7.6,-.7; uz=float(H(ux,uy)[0]); pole([(ux,uy,uz),(ux,uy,uz+3.5)],.08,wood2); lathe([(2.0,3.0),(1.98,3.05),(1.0,3.5),(.001,3.8)],RED,(ux,uy,uz),18); box('凳',(ux+.7,uy-.6,uz+.55),(2.0,.8,.14),RED,.2); [box('凳脚',(ux+.7+q,uy-.6,uz+.25),(.12,.6,.6),wood2,.2) for q in(-.8,.8)]
for x,y,q in((-1.2,-7.6,1.1),(3.2,-1.2,1.)): z=float(H(x,y)[0]); lathe([(.42,0),(.40,.18),(.17,.25),(.15,1.0),(.38,1.12),(.40,1.22)],sl,(x,y,z),8).scale=(q,)*3; box('灯室',(x,y,z+1.47*q),(.46*q,.46*q,.50*q),GOLD,.4); lathe([(.72,1.70),(.66,1.80),(.20,2.10),(.13,2.30),(.001,2.42)],sl,(x,y,z),6).scale=(q,)*3; lamp((x,y-.7,z+1.5),70)
for x,y,q in((-1.9,-2.0,.7),(4.8,-3.0,.8),(-1.4,-5.2,.6),(3.6,-5.9,.7)): put(rock(int(q*10)+3,STN,5,.4,.7,link=True),x,y,1.4,q*9,q)
BB=flat('竹',(.22,.50,.10),.4); mb=MB(); [tube(mb,np.array([(-9.0+.32*k+rg.normal(0,.1),4.6-.1*k,1.6),(-9.1+.30*k,4.6,4.5),(-9.4+.35*k,4.5,7.0+rg.random())]),np.full(3,.10),8) for k in range(6)]; mb.obj('竹',[BB]); mb=MB(); puffs(mb,[(-9.4+.35*k,4.5,5.2+.5*(k%4)) for k in range(6)],[.8]*6,150,.5,rg,0); mb.obj('竹叶',[G2])
BU=[bush(1,G1,pkf),bush(2,G2,wh),bush(3,G1)]; plant('丛',BU,[-9.0,-8.8,-4.2,-4.4,3.6,8.9,8.8,7.4,-7.6],[-2.8,.6,-7.4,-.4,1.4,-1.4,-3.4,-7.2+1.6,-6.2],[.9,1.,1.,.9,.9,.9,.8,.8,.9],H); path_([(-2.4,-4.8),(-3.2,-7.),(-3.4,-8.8)],H)
one=MB(); blades(one,np.zeros((1,3)),np.array([[1.,0,0]]),np.array([[0,0,1.]]),.30,.22,rg,0,.2,.2); PT_=one.obj('瓣',[PK],link=False); n=900; a=rg.random(n)*6.28; r=9.3*np.sqrt(rg.random(n)); x,y=r*np.cos(a),r*np.sin(a); zz=np.where(pond(x,y),1.32,H(x,y)+.28); scatter('落瓣',[PT_],np.stack([x,y,zz],1),np.stack([rg.normal(0,.3,n),rg.normal(0,.3,n),rg.random(n)*6.28],1),rg.uniform(.6,1.1,n)); n=150; scatter('飘瓣',[PT_],np.stack([rg.uniform(-9.5,9.5,n),rg.uniform(-8,2,n),rg.uniform(2.5,8,n)],1),rg.random((n,3))*6.28,rg.uniform(.7,1.3,n))
child('hanhan','cheer',.5,-3.5,-6.6,float(H(-3.5,-6.6)[0]),-.5); child('beibei','call_signal_raise',.6,.2,-4.7,3.02,.1); child('paipai','walk',.3,2.6,-4.6,2.95,.7); child('oudi','call_signal_raise',.8,4.2,-8.3,float(H(4.2,-8.3)[0]),.35)
CAM=((.5,-34,13.),(0,0,3.6),43.)
