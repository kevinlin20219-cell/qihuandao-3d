# 四 琉璃花语：大玻璃花房、浇水的老机器人、会笑的大花、苗圃
hx,hy=-2.6,2.6; ch=lambda y:2.0+.9*np.sin(y*.5+1.); st_=lambda x,y:(np.abs(x-ch(y))<1.25)&(y<-.6)
H=isle(21,10,lambda x,y,z:z*.6+1.4+1.3*ss(4,8,y)*ss(2,5,x)-1.5*(1-ss(.75,1.35,np.abs(x-ch(y))))*(y<-.4)); house_=lambda x,y:(np.abs(x-hx)<5.1)&(np.abs(y-hy)<4.2); cover(H,lambda x,y:house_(x,y)|st_(x,y)|sp(x,y,4.9,.9,2.4),(pkf,yl,orf),1.,gr,230); Z=float(H(hx,hy)[0])+.1
W_=water('渠',(.02,.45,.50)); y=np.linspace(-10.4,-.5,40); ribbon(ch(y),y,y*0+1.0,y*0+1.15,W_); sheet(float(ch(-10.3)),-10.3,.98,2.4,7.5,2.)
gl,gt=mat('玻璃'); gt.set(gt.b,'Base Color',(.70,.95,.92)); gt.set(gt.b,'Roughness',.06); gt.set(gt.b,'Alpha',.13); gt.set(gt.b,'Specular IOR Level',.8); ir=flat('铁',(.96,.97,.92),.4); GR_=flat('绿铁',(.05,.34,.24),.45)
box('基座',(hx,hy,Z+.25),(9.8,7.8,.9),BLK,bv=.06); w=4.6; y0,y1=hy-3.6,hy+3.6; a=np.linspace(0,np.pi,21); X=hx-w*np.cos(a); Zz=Z+.7+1.9*np.clip(np.sin(a)*6,0,1)+3.9*np.sin(a); mb=MB(); m2=MB()
V=np.concatenate([np.stack([X,X*0+y_,Zz],1) for y_ in(y0,y1)]); o=mesh('玻',V,np.array([[i,i+1,i+22,i+21] for i in range(20)]),gl); o.visible_shadow=False
V=np.concatenate([[(hx,y0,Z+.7)],np.stack([X,X*0+y0,Zz],1)]); o=mesh('山墙',V,np.array([[0,i+1,i+2] for i in range(20)]),gl,smooth=False); o.visible_shadow=False
for y_ in np.linspace(y0,y1,6): tube(m2 if y_ in(y0,y1) else mb,np.stack([X,X*0+y_,Zz],1),np.full(21,.17 if y_ in(y0,y1) else .09),8)
for i in range(0,21,2): tube(mb,np.array([(X[i],y0,Zz[i]),(X[i],y1,Zz[i])]),np.full(2,.08),6)
for x_ in(-3.1,-1.1,1.1,3.1): q=np.interp(hx+x_,X,Zz); tube(mb,np.array([(hx+x_,y0,Z+.7),(hx+x_,y0,q)]),np.full(2,.10),6)
for zq in(2.6,4.6): q=w*math.cos(math.asin(min(1,max(0,(zq-1.9)/3.9)))); tube(mb,np.array([(hx-q,y0,Z+.7+zq),(hx+q,y0,Z+.7+zq)]),np.full(2,.10),6)
mb.obj('骨架',[ir]); m2.obj('主架',[GR_])
lathe([(1.25,0),(1.25,1.0),(1.45,1.05),(1.1,1.7),(.5,2.1),(.10,2.2),(.08,2.9),(.001,3.)],GR_,(hx,hy,Z+6.3),24); [box('天窗',(hx+1.24*math.cos(b),hy+1.24*math.sin(b),Z+6.85),(.5,.08,.6),GOLD,b+math.pi/2) for b in np.linspace(-2.6,-.5,4)]
for sg in(-1,1): box('门',(hx+sg*.52,y0-.10,Z+1.85),(.98,.16,2.35),GR_,bv=.08); box('门窗',(hx+sg*.52,y0-.20,Z+2.2),(.62,.08,1.15),GOLD)
box('台阶',(hx,y0-.7,Z+.30),(2.8,1.0,.35),BLK); lamp((hx,hy,Z+4.2),900,(1,.86,.55),1.2); lamp((hx,y0-1.6,Z+2.4),120)
FL=[pkf,yl,orf,vi]; I_=[tree(20+k,[G1,G2][k%2],[4.6,3.9][k%2],[1.7,1.5][k%2],n=260,L=.36) for k in range(2)]+[fern(k,gr,12,2.2) for k in(1,2)]+[big(30+k,[st,f,ye],1.7,.45,9,2) for k,f in enumerate(FL)]
n=26; x=rg.uniform(hx-3.9,hx+3.9,n); y=rg.uniform(y0+.5,y1-.4,n); I=rg.integers(2,8,n); x[:3]=(hx-2.5,hx+2.3,hx-.2); y[:3]=(hy+.8,hy+1.2,hy+2.2); I[:3]=(0,1,0); scatter('室内',I_,np.stack([x,y,x*0+Z+.65],1),np.stack([x*0,x*0,rg.random(n)*6],1),rg.uniform(.85,1.2,n),I)
# 老机器人：铜绿身子、两只大圆眼、铜烟囱、履带轮，举着喷壶
R_=empty(5.0,.9,float(H(5.,.4)[0]),-.42,1.12); TE=flat('铜绿',(.05,.42,.36),.38,.25); BR=flat('黄铜',(.85,.45,.12),.32,.7); DK=flat('黑',(.02,.02,.025),.2)
box('身',(0,0,1.75),(3.0,1.9,1.9),TE,par=R_,bv=.16); box('面板',(0,-.96,1.85),(2.3,.14,1.25),flat('面板色',(.95,.86,.62),.5),par=R_,bv=.2)
for q in(-.72,0,.72): o=lathe([(.30,0),(.30,.10),(.24,.13),(.001,.13)],BR,(q,-1.03,2.1),20,R_); o.rotation_euler=(math.pi/2,0,0); o=lathe([(.23,.0),(.23,.02),(.001,.02)],wh,(q,-1.17,2.1),20,R_); o.rotation_euler=(math.pi/2,0,0); pole([(q,-1.20,2.1),(q+.12,-1.20,2.24)],.025,RED,5,par=R_)
[box('钮',(-.75+.375*k,-1.05,1.48),(.2,.1,.2),[RED,yl,BR,TE,RED][k],par=R_) for k in range(5)]
pole([(0,0,2.6),(0,0,3.15)],.26,BR,14,par=R_); box('头',(0,0,3.75),(2.2,1.5,1.25),TE,par=R_,bv=.22)
for sg in(-1,1):
    ball((sg*.50,-.72,3.85),.50,BR,(1,.35,1),par=R_); ball((sg*.50,-.80,3.85),.42,wh,(1,.40,1),par=R_); ball((sg*.45,-.96,3.83),.20,DK,(1,.4,1),par=R_); ball((sg*.45+.07,-1.04,3.91),.06,emis('高光',(1,1,1),3.),par=R_,sub=2)
    ball((sg*1.22,0,3.75),.34,BR,(.5,1,1),par=R_); [lathe([(.42,-.18),(.46,0),(.42,.18)],DK,(sg*1.15,q,.45),18,R_) for q in()]
    for q in(-.62,.0,.62): o=lathe([(.001,-.20),(.40,-.20),(.44,0),(.40,.20),(.18,.22),(.001,.24)],BR,(sg*1.42,q,.46),18,R_); o.rotation_euler=(0,sg*math.pi/2,0)
pole([(-.35,-.80,3.35),(.35,-.80,3.35)],.05,DK,8,par=R_); pole([(.8,.35,2.6),(.8,.35,4.9)],(.20,.16),BR,14,par=R_); lathe([(.16,0),(.36,.35),(.36,.45),(.001,.45)],BR,(.8,.35,4.85),18,R_); [ball((.8+.25*k,.35+.1*k,5.7+.55*k),.28+.12*k,FOAM,par=R_) for k in range(3)]
pole([(-1.4,-.2,2.2),(-2.35,-.9,2.5)],.15,BR,10,par=R_); lathe([(.42,0),(.46,.1),(.40,.75),(.001,.78)],BR,(-2.55,-1.05,2.05),20,R_); pole([(-2.8,-1.2,2.25),(-3.5,-1.6,2.95)],(.09,.12),BR,8,par=R_); lathe([(.10,0),(.26,.12),(.001,.14)],BR,(-3.52,-1.62,2.95),14,R_)
wd,_=mat('水滴'); [ (lambda q,b:pole([tuple(q),tuple(q+np.array((-.10*b,-.05*b,-.34)))],.028,FOAM,5,par=R_))(np.array((-3.65-.55*t_-.10*b,-1.65-.18*t_+.08*b,3.05-2.6*t_**2)),b) for t_ in np.linspace(.05,.95,8) for b in(-1.,0.,1.) ]; pole([(1.4,-.2,2.2),(2.1,-.7,3.1)],.15,BR,10,par=R_); ball((2.15,-.72,3.2),.28,BR,par=R_)
mb=MB(); puffs(mb,[(-.6,.1,4.45),(0,.15,4.5),(.45,.0,4.42)],[.36]*3,70,.24,rg,0); o=mb.obj('头顶苗',[G1]); o.parent=R_
# 会笑的大花
def face(x,y,h,r,f,rz,k):
    z0=float(H(x,y)[0]); u=np.linspace(0,1,12); mb=MB(); tube(mb,np.stack([x+.35*np.sin(u*2.6)*(1 if k%2 else -1),y+u*0,z0-.2+h*u],1),np.linspace(.17,.12,12),10); c=np.array((x+.35*math.sin(2.6)*(1 if k%2 else -1),y,z0-.2+h)); mb.obj('花杆',[flat('杆绿',(.10,.34,.05),.5)]); blades(m3:=MB(),np.array([[x,y,z0+h*.30],[x,y,z0+h*.45]]),np.array([[1,-.3,.5],[-1,-.3,.5]]),np.array([[0,-.4,1.],[0,-.4,1.]]),1.3,.75,rg,0); m3.obj('大叶',[G1])
    e=empty(*c,rz); e.rotation_euler=(1.15,0,rz)
    for q,rr,n_ in((0,1.,12),(.26,.78,12)): a=np.arange(n_)*6.283/n_+q; D=np.stack([np.cos(a),np.sin(a),a*0+.22],1); mb=MB(); blades(mb,D*r*.25,D,np.tile((0,0,1.),(n_,1)),r*rr,r*.52,rg,0,.10,.18,((0,.45),(.45,.95),(.8,1.),(1,.42))); o=mb.obj('大瓣',[f]); o.location=(0,0,.06*q*4); o.parent=e
    ball((0,0,.16),r*.42,flat('花脸',(1.,.72,.12),.6),(1,1,.45),par=e); [ball((sg*r*.15,r*.08,.16+r*.18),r*.055,DK,(1,1.3,.6),par=e,sub=3) for sg in(-1,1)]; t_=np.linspace(math.pi*1.18,math.pi*1.82,10); mb=MB(); tube(mb,np.stack([r*.19*np.cos(t_),r*.02+r*.17*np.sin(t_),t_*0+.17+r*.185],1),np.full(10,r*.022),6); o=mb.obj('嘴',[DK]); o.parent=e; [ball((sg*r*.27,-r*.02,.14+r*.14),r*.065,pkf,(1,.8,.4),par=e,sub=3) for sg in(-1,1)]
face(-7.9,-4.0,2.9,1.45,pkf,.25,0); face(-6.0,-6.1,2.0,1.15,vi,.12,1); face(7.3,-5.2,2.0,1.25,orf,-.22,0); face(8.7,-2.4,3.2,1.15,pkf,-.3,1)
# 苗圃木箱
for bx,by in((-3.4,-5.4),(-.7,-6.4)):
    z0=float(H(bx,by)[0]); box('木箱',(bx,by,z0+.22),(2.3,1.25,.62),wood,.06,bv=.06); box('土',(bx,by,z0+.50),(2.05,1.0,.12),flat('土色',(.16,.08,.04),.95),.06); X_=np.repeat(np.linspace(-.8,.8,4),2)+bx; Y_=np.tile((-.25,.25),4)+by; scatter('苗',[big(50+k,[st,f,ye],.95,.30,7,2) for k,f in enumerate((yl,pkf,wh))],np.stack([X_,Y_,X_*0+z0+.5],1),None,rg.uniform(.9,1.2,8))
path_([(hx,y0-1.4),(-2.3,-2.8),(-1.6,-4.4),(.0,-8.)],H,.5); box('小桥',(float(ch(-3.2)),-3.2,1.72),(3.4,1.3,.16),wood)
TR=[tree(k,[G1,G2,G3][k],[6.4,5.8,6.8][k],[2.9,2.6,3.0][k]) for k in range(3)]+[tree(11,PK,6.2,2.8,n=520,L=.34)]; plant('树',TR,[-8.6,4.2,7.4,8.7,-6.6,1.9],[3.,6.6,5.0,1.8,7.4,8.4],[.9,1.05,1.05,.8,1.05,1.],H,[0,3,2,1,2,0])
BU=[bush(1,G1),bush(2,G2,wh),bush(3,G3,vi),bush(4,G1,pkf)]; plant('丛',BU,[-8.,-7.8,3.0,3.4,8.9,5.2,-9.2,4.4],[-1.2,1.0,2.4,-6.2,.0,-6.9,-2.2,-3.6],[1.,1.,1.,.9,1.,.9,.9,.75],H)
child('beibei','call_signal_raise',.6,-4.6,-3.1,float(H(-4.6,-3.1)[0]),.2); child('jiashuo','walk',.3,float(ch(-3.2)),-3.2,1.82,.8); child('oudi','call_signal_raise',.75,-.4,-3.4,float(H(-.4,-3.4)[0]),-.15); bx,by=.5,-4.3; bz=float(H(bx,by)[0])+.42; ball((bx,by,bz),.36,wh); P_=unit(np.array([(0,-1,.1),(.75,-.55,.5),(-.75,-.55,.5),(.5,-.6,-.7),(-.5,-.6,-.7),(0,-.2,1)])); [ball(tuple(np.array((bx,by,bz))+p*.27),.13,DK,sub=2) for p in P_]
CAM=((1.,-34,13.),(0,0,2.7),41.)
