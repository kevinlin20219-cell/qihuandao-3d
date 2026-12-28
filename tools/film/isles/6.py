# 六 雪境寻源：雪峰、冰瀑、木水槽和水车、红木屋、滑道、雪人
def pk(x,y,x0,y0,r,h,sd): m=np.clip(1-np.hypot(x-x0,(y-y0)*1.1)/r,0,1); return h*m**1.05*(.55+.75*ridged(x*.24+sd,y*.24+sd*2,6))
cx=lambda y:.9+.6*np.sin(y*.5); riv=lambda y:1.35
def cut(x,y,z): return z+1.2+np.maximum.reduce([pk(x,y,2.4,5.6,6.6,13.5,3),pk(x,y,-3.6,6.6,5.0,9.,7),pk(x,y,7.6,5.0,4.2,7.,11)])-1.4*(1-ss(1.1,1.7,np.abs(x-cx(y))))*(1-ss(.2,1.4,y))
H=isle(43,10,cut); W_=water('冰水',(.03,.42,.66)); y=np.linspace(-10.5,1.2,44); ribbon(cx(y),y,y*0+1.12,y*0+1.55,W_); sheet(float(cx(-10.4)),-10.4,1.08,3.1,7.5,2.2)
ICE,it=mat('冰瀑'); it.set(it.b,'Base Color',(.55,.86,1.)); it.set(it.b,'Roughness',.18); it.set(it.b,'Emission Color',(.35,.75,1.)); it.set(it.b,'Emission Strength',.22); it.set(it.b,'Normal',it.n('ShaderNodeBump',{'Strength':.6,'Distance':.2,'Height':it.n('ShaderNodeTexNoise',{0:it.n('ShaderNodeMapping',{0:it.n('ShaderNodeTexCoord').outputs['Object'],3:(2.,2.,.25)}),2:1.5}).outputs[0]}))
zt=5.0; sheet(1.3,2.1,zt+.2,2.7,zt-.8,1.1,m_=ICE); [pole([(1.3+q,1.0-.25*abs(math.sin(q*5)),zt-.3-abs(q)*.4),(1.3+q,.75,zt-1.6-1.6*abs(math.sin(q*7+1)))],(.17,.02),ICE,8) for q in np.linspace(-1.5,1.5,13)]; splash(1.3,.4,1.15,3.2,36,.30); [put(rock(50+k,STN,5,.45,1.,link=True),x,1.7,zz,k,(1.3,1.0,1.7)) for k,(x,zz) in enumerate(((-.9,2.6),(3.6,2.8),(-.6,4.4),(3.3,4.6)))]
snm,snt=mat('雪针'); a_=snt.attr('rnd').outputs['Fac']; no=snt.n('ShaderNodeTexNoise',{0:snt.n('ShaderNodeTexCoord').outputs['Object'],2:1.5,3:4.}).outputs[0]; sn=snt.math('MULTIPLY',snt.rng(snt.math('ADD',snt.math('MULTIPLY',a_,.45),no),.55,.78),.94); snt.set(snt.b,'Base Color',snt.mix(sn,snt.mix(a_,(.02,.13,.09),(.06,.26,.16)),(.93,.96,1.)))
CN=[conifer(k+1,bark,snm,H=6.6,R=.22,L0=2.2) for k in range(3)]; plant('雪松',CN,[-8.6,-7.4,-9.2,-6.4,-9.2,8.8,8.6,7.3,5.4,-4.4,4.2],[2.2,3.8,-.6,5.2,-3.0,1.2,-1.4,-6.0,-7.6,-8.2,1.9],[1.1,1.25,.85,1.2,.6,1.1,.85,.75,.55,.55,.7],H)
zf=float(H(-5.2,-1.2)[0]); hs=house(-5.4,.2,zf,.30,flat('红木',(.66,.07,.04),.6),SNW,4.0,3.0,2.3,1.12,wood); lamp((-4.2,-2.6,zf+1.6),160); [ball((-4.4+.12*k,.7-.1*k,zf+4.9+.6*k),.26+.12*k,FOAM) for k in range(4)]
# 水槽和水车
wx,wy=4.7,-2.9; zg=float(H(wx,wy)[0]); wh_=empty(wx-.9,wy-.2,zg+1.95,-.30,1.25); mb=MB(); t_=np.linspace(0,2*np.pi,41)
for q in(-.5,.5): [tube(mb,np.stack([rr*np.cos(t_),t_*0+q,rr*np.sin(t_)],1),np.full(41,w_),8) for rr,w_ in((1.75,.13),(1.15,.09))]
for k in range(10): a=k*2*np.pi/10; [tube(mb,np.array([(0,q,0),(1.75*math.cos(a),q,1.75*math.sin(a))]),np.full(2,.08),6) for q in(-.5,.5)]
tube(mb,np.array([(0,-1.1,0),(0,1.1,0)]),np.full(2,.17),10); o=mb.obj('轮',[wood]); o.parent=wh_
for k in range(10): a=k*2*np.pi/10+.1; o=box('斗',(1.55*math.cos(a),0,1.55*math.sin(a)),(.66,1.05,.11),wood2,par=wh_); o.rotation_euler=(0,-a,0)
A=np.array((6.6,2.4,zg+5.4)); Bq=np.array((wx-.7,wy+.0,zg+4.6)); u=np.linspace(0,1,12)[:,None]
def trough(A,B,m=wood,w=.42):
    d=unit(B-A); sd=unit(np.cross(d,(0,0,1))); up=np.cross(sd,d); V=np.array([p+sd*a_*w+up*b_*w for p in(A,B) for a_,b_ in((-1,.9),(-1,0),(1,0),(1,.9))]); o=mesh('槽',V,np.array([[0,1,5,4],[1,2,6,5],[2,3,7,6]]),m,smooth=False); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.12; V=np.array([p+sd*a_*w*.92+up*w*.55 for p in(A,B) for a_ in(-1,1)]); return V
V=trough(A,Bq); mesh('槽水',V,np.array([[0,1,3,2]]),W_); sheet(*(Bq+np.array((-.1,-.1,.2))),.8,3.3,.4,rz=-.6)
for q in(.12,.55,.92): p=A+(Bq-A)*q; z0=float(H(p[0],p[1])[0]); [pole([(p[0]+sg*.65,p[1]+sg*.35,z0-.2),(p[0]+sg*.30,p[1]+sg*.16,p[2]-.05)],.12,wood2,8) for sg in(-1,1)]
splash(wx-1.6,wy-.4,1.3,1.5,20,.24)
# 红滑道
u=np.linspace(0,1,40); Q=np.stack([-1.5-1.5*u-.55*np.sin(u*5.5),3.4-10.6*u,6.2-4.8*u**.75],1); Q[:,2]=np.maximum(Q[:,2],H(Q[:,0],Q[:,1])+.28); 
d=np.gradient(Q,axis=0); sd=unit(np.cross(d,(0,0,1))); V=np.concatenate([np.stack([Q+sd*a_*.75+np.array((0,0,b_)) for a_,b_ in((-1,.45),(-.8,.02),(.8,.02),(1,.45))],1)]).reshape(-1,3); i=np.arange(160).reshape(40,4); o=mesh('滑道',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),RED); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.10
# 雪橇
k_=30; e=empty(*Q[k_],math.atan2(d[k_][1],d[k_][0])+math.pi/2,1.15); e.location=Q[k_]+np.array((0,0,.12)); [box('橇板',(q,0,.32),(.24,1.9,.08),wood,par=e) for q in(-.3,0,.3)]; [pole([(q,-1.1,.35),(q,.9,.06)],.06,RED,6,par=e) for q in(-.42,.42)]; child('jiaxun','call_signal_raise',.7,Q[k_][0],Q[k_][1],Q[k_][2]+.5,math.atan2(d[k_][1],d[k_][0])+math.pi/2)
# 雪人、路灯、小旗、冰晶
sx,sy=-6.3,-5.2; sz=float(H(sx,sy)[0]); ball((sx,sy,sz+.75),.95,SNW); ball((sx,sy,sz+2.0),.66,SNW); [ball((sx+q,sy-.60,sz+2.15),.075,flat('炭',(.02,.02,.02),.5),sub=2) for q in(-.2,.2)]; pole([(sx,sy-.6,sz+1.98),(sx+.05,sy-1.15,sz+1.93)],(.11,.02),orf,8); lathe([(.62,2.05-.40),(.66,1.72),(.55,1.80)],RED,(sx,sy,sz-.12),20); lathe([(.75,2.50),(.75,2.58),(.42,2.6),(.40,3.1),(.001,3.12)],flat('帽',(.05,.06,.12),.6),(sx,sy,sz),20); [pole([(sx+q*.7,sy,sz+1.3),(sx+q*1.6,sy-.2,sz+1.9)],.05,bark,6) for q in(-1,1)]
for x,y in((-4.3,-3.4),(2.9,-5.6)): z=float(H(x,y)[0]); lantern(x,y,z,2.4,130); ball((x+.55,y,z+2.42),.30,SNW,(1,1,.45),sub=3)
for k,(x,y,q) in enumerate(((3.1,-7.9,.8),(-1.2,-3.6,.6),(6.9,-3.6,.9),(-.8,-8.6,.7),(3.2,-1.2,.7))): put(rock(k+3,STN,5,.4,.8,link=True),x,y,float(H(x,y)[0])+.1,k,q); ball((x,y,float(H(x,y)[0])+.45*q),.82*q,SNW,(1.05,1.0,.45))
CR=flat('冰晶',(.45,.85,1.),.1); [pole([(8.0+dx,-4.4+dy,float(H(8.,-4.4)[0])-.2),(8.0+dx*2.2,-4.4+dy,float(H(8.,-4.4)[0])+h)],(.26,.03),CR,6) for dx,dy,h in((0,0,2.1),(-.35,.1,1.4),(.35,-.1,1.6),(.1,-.4,1.0))]
n=170; scatter('雪花',[ball((0,0,0),1,emis('雪光',(1,1,1),1.6),sub=1)],np.stack([rg.uniform(-10,10,n),rg.uniform(-9,3,n),rg.uniform(2,11,n)],1),None,rg.uniform(.04,.09,n))
child('tangtuan','cheer',.35,3.1,-4.2,float(H(3.2,-4.2)[0]),-.2); child('paipai','call_signal_raise',.6,-4.4,-5.6,float(H(-4.4,-5.6)[0]),.1)
EV=.28; CAM=((-1.,-34,13.),(0,0,3.6),43.)
