# 一 幽林虹桥：石门、绳桥、山涧、密林
gx=lambda y:.5*np.sin(y*.45); gap=lambda x,y:np.abs(x-gx(y))<2.5
H=isle(3,10,lambda x,y,z:z+np.where(x<gx(y),2.7,1.9)+1.6*ss(2.5,7,y)-(np.where(x<gx(y),5.9,5.1)+1.6*ss(2.5,7,y)-2.9*ss(4.6,5.2,y))*(1-ss(1.8,2.6,np.abs(x-gx(y)))))
cover(H,lambda x,y:gap(x,y)|sp(x,y,-5.6,.6,1.6)); W_=water('涧',(.03,.42,.50)); y=np.linspace(-10.6,5.0,52); ribbon(gx(y),y,y*0-1.0,y*0+2.5,W_); y=np.linspace(4.8,9.,14); ribbon(gx(y),y,y*0+1.75,y*0+2.4,W_); sheet(float(gx(5.)),5.0,1.8,3.8,3.2,.6); splash(float(gx(4.)),3.9,-.95,3.6); sheet(float(gx(-10.4)),-10.5,-.98,4.3,7.,2.2)
TR=[tree(k,[G1,G2,G1,G3][k],[7.4,6.6,6.0,7.8][k],[3.2,2.9,2.7,3.3][k]) for k in range(4)]; CF=[conifer(k,bark,ND,H=9.5,R=.26,L0=2.7) for k in range(2)]
plant('林',TR,[-8.0,-5.2,-2.9,3.8,6.6,8.4,-8.4,7.9],[3.2,6.6,7.6,7.4,5.2,1.4,-1.8,-3.4],[1.05,1.15,.95,1.05,1.15,.95,.62,.60],H,[3,0,1,1,0,2,2,1]); plant('松',CF,[-6.8,1.9,5.2],[5.2,8.6,7.8],[1.,.95,1.],H)
BU=[bush(1,G1),bush(2,G2,wh),bush(3,G3,vi),bush(4,G1,pkf)]; plant('丛',BU,[-9,-7.8,-4,-3.2,3.4,4.8,6.4,8.8,7,-6.6,3.6,9.2],[.6,-3.6,-6.8,3.6,3.4,-5.6,-6.2,-1.2,2.6,-5.2,-7.2,3.2],[1.2,1.,.9,1.1,1.1,.9,1.,1.1,1.2,.8,.9,1.],H); FE=[fern(k,gr,11,1.5) for k in(1,2)]; plant('蕨',FE,[-3.1,-3.4,3.2,3.4,-7.2,6.2,-4.6],[-4.6,1.4,.8,-3.8,-1.0,-2.8,-3.6],[1.]*7,H)
for k,(x,y,q) in enumerate(((-2.9,2.6,1.1),(3.1,3.9,1.3),(-2.7,-6.6,1.0),(3.0,-6.2,.9),(-9.,-2.6,1.),(8.8,4.4,1.2),(2.7,-.2,.7))): put(rock(k+3,STN,5,.4,.8,link=True),x,y,float(H(x,y)[0])+.1,k,q)
# 石门
A=empty(-5.7,.9,float(H(-5.7,.4)[0])-.1,.30,1.)
for sx in(-1,1):
    for j in range(5): box('门石',(sx*1.75+rg.normal(0,.04),0,.42+.72*j),(1.02+rg.normal(0,.05),1.15,.70),BLK,rg.normal(0,.03),par=A)
for j in range(9): a=math.pi*(j+.5)/9; box('拱石',(1.78*math.cos(a),0,3.75+1.55*math.sin(a)),(.68,1.2,.98),BLK,0,par=A,ry=math.pi/2-a)
mb=MB(); g=np.random.default_rng(5); puffs(mb,[(1.85*math.cos(a),-.5+g.normal(0,.1),3.9+1.75*math.sin(a)) for a in np.linspace(.2,2.9,9)]+[(-2.2,-.55,z) for z in(3.6,3.,2.3,1.5)]+[(2.25,-.5,z) for z in(3.4,2.7)],[.55]*15,90,.26,g,0); o=mb.obj('门藤',[G1]); o.parent=A
path_([(-5.6,-6.9),(-6.3,-4.),(-5.9,-1.2),(-5.6,1.8)],H,.55); path_([(-5.5,-1.6),(-4.2,-1.9),(-3.,-2.)],H,.5)
# 绳桥
BY=-2.2; zA,zB=float(H(-3.1,BY)[0])+.1,float(H(3.2,BY)[0])+.1; n=17; sag=lambda u:zA+(zB-zA)*u-.8*np.sin(np.pi*u); u=np.linspace(0,1,24)
for i in range(n): q=(i+.5)/n; box('桥板',(-3.2+6.4*q,BY,sag(q)+.08),(.34,1.9,.13),wood,rg.normal(0,.03),ry=math.cos(math.pi*q)*.36)
for sy in(-.95,.95):
    for dz in(.05,1.15): mb=MB(); tube(mb,np.stack([-3.3+6.6*u,u*0+BY+sy,sag(u)+dz],1),np.full(24,.075),6); mb.obj('绳',[ROPE])
    for i in range(1,12): q=i/12; pole([(-3.3+6.6*q,BY+sy,sag(q)),(-3.3+6.6*q,BY+sy,sag(q)+1.15)],.035,ROPE,5)
    for sx,zz in((-1,zA),(1,zB)): pole([(sx*3.4,BY+sy,zz-.4),(sx*3.4,BY+sy,zz+1.75)],(.21,.17),wood,12)
lantern(-3.9,BY-1.5,zA-.1,2.2); lantern(4.0,BY-1.5,zB-.1,2.2); flags((-3.4,BY-.95,zA+1.7),(3.4,BY-.95,zB+1.7),11,.35)
for x,y,q,m in((-4.4,-5.4,1.05,RED),(-5.1,-5.9,.7,RED),(5.2,-3.9,1.,orf),(5.9,-4.4,.7,orf),(-7.9,-2.6,.8,RED)): shroom(x,y,float(H(x,y)[0]),q,m)
for i,(dx,dz) in enumerate(((0,.3),(.62,.3),(1.24,.3),(.31,.84),(.93,.84),(.62,1.38))): pole([(5.2+dx,.2,float(H(5.6,0)[0])+dz),(5.2+dx,2.3,float(H(5.6,0)[0])+dz)],.30,wood,12)
q=.52; child('tangtuan','walk',.25,-3.2+6.4*q,BY,sag(q)+.15,-math.pi/2+.55); q=.2; child('hanhan','cheer',.5,-3.2+6.4*q,BY,sag(q)+.15,-.55); child('paipai','call_signal_raise',.6,-5.2,-3.0,float(H(-5.2,-3.0)[0]),.35)
CAM=((3.,-34,13.5),(0,0,2.5),41.)
# 瀑布水雾上的一道虹
rb,rt=mat('虹'); v_=rt.n('ShaderNodeSeparateXYZ',{0:rt.n('ShaderNodeUVMap').outputs[0]}).outputs[0]; col=rt.ramp(v_,[(0.,(.45,.12,.95)),(.2,(.10,.35,1.)),(.4,(.05,.85,.45)),(.6,(1.,.90,.08)),(.8,(1.,.42,.03)),(1.,(1.,.08,.08))]); ed_=rt.math('MULTIPLY',rt.rng(v_,0.,.14),rt.rng(v_,1.,.86)); mx=rt.n('ShaderNodeMixShader',{0:rt.math('MULTIPLY',ed_,.62),1:rt.n('ShaderNodeBsdfTransparent'),2:rt.n('ShaderNodeEmission',{0:col,1:1.25})}); rt.set(rt.out,0,mx)
a=np.linspace(0,np.pi,61); q=np.linspace(0,1,9); A_,Q_=np.meshgrid(a,q,indexing='ij'); r_=4.3+1.35*Q_; V=np.stack([.2-r_*np.cos(A_)*1.05,A_*0+3.4,1.2+r_*np.sin(A_)*1.25],-1).reshape(-1,3); i=np.arange(61*9).reshape(61,9); o=mesh('虹',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),rb,uv=np.stack([Q_,A_/np.pi],-1).reshape(-1,2)); o.visible_shadow=False; o.visible_diffuse=False
