"""每个人自己的修法。"""
from fixup import *; from emblems import *; from cloth import tone, plain, weave, buckle; from people import camo
sat=lambda c:c.max(-1)-c.min(-1)
def zipper(col,n,teeth='f7f0dc'):
    a,b=hx(col),hx(teeth)
    def f(q): t,u=q.st[:,0],q.st[:,1]*6; c=np.tile(a,(len(t),1)); mid=(u>2.05)&(u<2.95)|((u>1.6)&(u<3.4)&False); k=np.sin(t*n*6.283)>-.1; c=np.where((mid&k)[:,None],b,c); return c*np.where(mid&~k,.55,1)[:,None],np.where(mid,.45,.75)
    return f
def shade(P,N,c,m,col,mean=None):
    "换成 col 的颜色，保留原来的明暗褶皱"
    l=luma(c); q=np.median(l[m]) if m.any() else .5; return m.astype(float),np.clip(hx(col)*(l/max(q,.05))[:,None]**.85,0,1)
def fil(s,g,lo,hi,h,tri,paint,W=None,name='fill',dens=.6,**k):
    v,n,f=g.mesh(lo,hi,h,tri=tri); s.add(part(name,((v+[s.x0,0,0]).astype(np.float32),n,f),paint,W or s.r.body(),dens=dens,**k))
def split(s,xl,xr,y0,y1,inner,outer,wi=.045,wo=.016,zmin=0.,mi=0):
    "衣襟：xl/xr(y) 是左右两条门襟线，线内是内搭色，线外一窄条是外套色"
    x0=s.x0; o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); q=np.nonzero((P[:,2]>zmin)&(P[:,1]>y0)&(P[:,1]<y1)&(np.abs(P[:,0]-x0)<.12)&s.keep[T]&(s.lab[T]!=SKN)&(N[:,2]>-.55))[0]; p,c=P[q],im[ok[q]]; a,b=p[:,0]-xl(p[:,1]),xr(p[:,1])-p[:,0]; d=np.minimum(a,b) # >0 在里面
    si=inner(c)&(d>.004); so=outer(c)&(d<-.002)&(d>-.05); I,_=vavg(p[si],c[si],np.ones(si.sum()),p,.012,1.8); O,_=vavg(p[so],c[so],np.ones(so.sum()),p,.012,1.8); w=ss(-.0007,.0007,d)[:,None]; I=I*(1-.16*ss(.010,.0,d))[:,None]; y=I*w+O*(1-w); m=((d>0)&~((d>.012)&inner(c)))|((d<=0)&(d>-wo)&~outer(c)); c=np.where(m[:,None],y,c); im[ok[q]]=c; s.pad(mi)
def hoodback(s,col,outer,inner,d=.045,name='hoodback',tri=900):
    "整个帽兜背面重做成一片：外面照旧轮廓、里面掏空，前面在耳后断开，和旧帽兜的前片搭上"
    x0=s.x0; h=S(); h.loft(outer,cap=.014); h.loft(inner,comb=1,k=.010,cap=.02); h.plane((0,.35,1),(.35*.85+d)/np.hypot(.35,1),comb=2,k=.012); c0=hx(col); fil(s,h,(-.15,.74,-.16),(.15,.90,.09),.0045,tri,lambda q:(np.clip(c0*(1+.05*(noise(q.P,220)-.5)-.10*ss(-.2,-.8,q.N[:,1]))[:,None],0,1),.88),s.r.rigid('Spine2'),ao=.45,name=name)
def strap(s,P,w,th,col,sides=(-1,1),edge=None,rough=.82,**k):
    "肩带重做：贴着旧肩带盖一条干净的。P=[(离中线, 高)]"
    c0=hx(col); c1=hx(edge) if edge else c0*.72
    def pf(q): u=q.st[:,1]*6; a=np.abs(((q.st[:,1])%1)-.5); return np.tile(c0,(len(q.P),1))*(1+.05*(noise(q.P,500)-.5))[:,None],rough
    for sg in sides: s.ribbon([(s.x0+sg*a,b) for a,b in P],w,th,pf,dens=1.,name='strap',**k)
line=lambda z,x0=0.:(lambda y:np.interp(y,[p[1] for p in z[::-1]],[p[0] for p in z[::-1]])+x0)
def tangtuan():
    s=Fix('tangtuan'); o=s.o; x0=s.x0; P,c=s.cen,s.col; s.kill(o.prim>=2); s.lab[(luma(c)<.45)&(P[:,1]>1.15)&(P[:,1]<1.235)&(P[:,2]>.0)&(np.abs(P[:,0]-x0)<.128)&(s.rr>.05)&(c[:,0]>c[:,1])]=SKN
    grn=lambda c:(c[...,1]>c[...,0]*.90)&(luma(c)<.66); s.lab[(P[:,1]<1.19)&grn(c)&(P[:,1]>1.04)]=CLO; s.browkill(); s.crumbs(); s.kill(np.linalg.norm(P-[-.170,1.050,-.058],axis=1)<.008); s.armfix(.188,.985,1.13,-.0565,.09); s.armfix(.163,.985,1.13,-.047,.07); arm_=np.array([('Arm' in k) or ('Hand' in k) for k in o.names]); wv=(s.JW*arm_[s.JI]).sum(1)[o.F]; s.kill((np.ptp(wv,axis=1)>.45)&(P[:,2]<-.018)&(P[:,1]>.97)&(P[:,1]<1.14)&(np.abs(P[:,0]-x0)>.14)&(np.abs(P[:,0]-x0)<.27)); s.snap(); s.neckfix(1.114,1.140,lambda c:(c[...,1]>c[...,0]*.78)&(luma(c)<.62)&(c[...,2]<c[...,1]*.78),None,ylow=.09,rn=.0765); s.collar(1.119,1.142,'6a6b46',h=.015,th=.0056); near_=cKDTree(s.cen[grn(s.col)&(s.cen[:,1]<1.24)&(s.cen[:,1]>1.05)]); s.refill(lambda P,N,c,L:isskin(c)&(P[:,1]>s.chin-.02)&(P[:,1]<s.chin+np.where(P[:,2]<-.01,.085,.055))&(P[:,2]<.055)&(s.rad(P)[0]>np.where(P[:,2]<-.01,.062,.071))&(near_.query(P)[0]<.016)&(np.abs(P[:,0]-x0)<.13),lambda P,N,c,L:grn(c)&(P[:,1]<1.22)&(P[:,1]>1.08),h=.012,flat=False); s.refill(lambda P,N,c,L:isskin(c)&(L!=HAIR)&(P[:,1]<s.chin-.004)&(P[:,1]>s.chin-.11)&(s.rad(P)[0]>.0785)&(np.abs(P[:,0]-x0)<.2)&(N[:,1]>-.4),lambda P,N,c,L:grn(c)&(P[:,1]<1.17)&(P[:,1]>1.02),h=.012,flat=False); s.matte(cloth=.84); s.smooth_skin(); K=['5d6a39','3b4626','93855a','5b422e']
    g=S(); g.loft([(.742,0,.030,.150,.085,2.4),(.80,0,.030,.152,.088,2.4),(.90,0,.028,.153,.086,2.4),(1.0,0,.022,.150,.078,2.4),(1.075,0,.012,.120,.060,2.2)],cap=.02); pk=S(); pk.ell((0,s.chin+.011,.098),(.048,.008,.046)); fil(s,pk,(-.06,1.12,.06),(.06,1.17,.16),.005,120,lambda q:(np.tile(s.f.skinm*.93,(len(q.P),1)),.62),s.r.mix(lambda P:dict(Head=1+0*P[:,0])),mat='skin',ao=.2); fil(s,g,(-.17,.73,-.07),(.17,1.09,.13),.006,700,lambda q:(tone(q,camo(q.P,K)),.86))
    # 背包里面填实，不再露空
    b=S(); b.box((0,.93,-.125),(.152,.190,.070),.05).box((0,1.075,-.080),(.130,.045,.045),.03,k=.03).box((0,.80,-.120),(.135,.060,.062),.04,k=.03); fil(s,b,(-.18,.70,-.22),(.18,1.14,-.03),.008,420,plain('5a5e3a',.88),s.r.rigid('Spine2'),name='packin',dens=.35)
    s.kill((P[:,2]<-.03)&(P[:,2]>-.24)&(P[:,1]>.66)&(P[:,1]<.738)&(np.abs(P[:,0]-x0)<.2)&(s.fn[:,1]>-.2)&(np.abs(s.fn[:,2])<.35)&(s.area<2e-5)&(c[:,1]<.2))
    pou=lambda P:(P[:,2]>.1655)&(np.abs(P[:,0]-x0)<.115)&(P[:,1]>.795)&(P[:,1]<.938); flap=lambda P:ss(.0014,-.0014,np.maximum(np.abs(np.minimum.reduce([np.abs(P[:,0]-x0-q) for q in(-.0745,0.,.076)]))-.0365,-(P[:,1]-.8585-.006*np.cos(np.clip(np.minimum.reduce([np.abs(P[:,0]-x0-q) for q in(-.0745,0.,.076)])/.0365,0,1)*1.57*-1)+.006)))
    s.paint(lambda P,N,c:((pou(P)*flap(P)),shade(P,N,c,pou(P),'a8702f')[1]))
    s.paint(lambda P,N,c:(ss(.157,.152,P[:,2])*ss(.04,.07,P[:,2])*ss(.160,.150,np.abs(P[:,0]-x0))*ss(.795,.803,P[:,1])*ss(1.050,1.036,P[:,1])*(luma(c)>.18),np.clip(c*[1.27,1.19,1.07]+.022,0,1)))
    s.paint(lambda P,N,c:(((P[:,2]<-.03)&(P[:,1]>.55)&(P[:,1]<.79)&(luma(c)<.17)).astype(float)*.8,np.tile(hx('363a22'),(len(c),1))*(.8+1.2*luma(c))[:,None])); s.paint(lambda P,N,c:(((s.lab[o.texel(0)[3]]==HAIR)&(P[:,1]>1.345)&(P[:,1]<1.42)&(np.abs(P[:,0]-x0-.02)<.07)&(np.abs(P[:,2]-s.f.at(P[:,0],P[:,1],s.f.Zs))<.010)&(P[:,1]<1.40)).astype(float),np.tile(s.f.skinm*[.985,.965,.95],(len(c),1))))
    kn=s.r.j['LeftLeg']; pad=lambda P:np.maximum(np.abs(np.abs(P[:,0]-x0)-.133)-.047,np.abs(P[:,1]-.407)-.062)
    s.paint(lambda P,N,c:(ss(.001,-.002,pad(P))*ss(.112,.118,P[:,2])*(luma(c)>.2),shade(P,N,c,(pad(P)<-.01)&(P[:,2]>.12),'a07a3c')[1]))
    for x,d,sh in((-.0745,compass(),circle),(.000,star,starshape),(.076,knot,circle)): s.decal(d,sh,x0+x,.900,.0180,lift=.0014)
    return s
def hanhan():
    s=Fix('hanhan'); c=s.col; m=(s.lab!=SKN)&(s.cen[:,1]>1.0)&(sat(c)<.12)&(luma(c)>.45)&~((np.abs(s.cen[:,0]-s.x0)<.09)&(s.cen[:,2]>-.02)&(s.cen[:,1]<1.15)); s.lab[m]=HAIR; s.eyekill(1.62,.024); s.kill((s.lab==SKN)&(s.cen[:,0]<-.1405)&(s.cen[:,1]>1.220)&(s.cen[:,1]<1.248)); s.kill((np.abs(s.cen[:,0]-.0915)<.007)&(s.cen[:,1]>1.250)&(s.cen[:,1]<1.283)&(s.cen[:,2]>.099)&(s.lab==HAIR)); s.crumbs(); s.snap(); s.matte(cloth=.88,hair=.66); pur=lambda c:(c[:,2]>c[:,1]*1.5)&(c[:,0]>.45); s.neckfix(1.0715,1.10,pur,'f3f1ee',ylow=.106,vee=(1.008,.036)); s.refill(lambda P,N,c,L:(np.abs(P[:,0]-s.x0)>.20)&(np.abs(P[:,0]-s.x0)<.44)&(P[:,1]>.95)&(P[:,1]<1.16)&(P[:,2]>-.055)&(P[:,2]<.09)&(L!=HAIR)&(luma(c)<.40)&~pur(c)&(np.abs(P[:,1]-s.r.j['LeftForeArm'][1])<.075),lambda P,N,c,L:pur(c)&(np.abs(P[:,0]-s.x0)>.18),h=.012,flat=False); s.collar(1.071,1.103,'f3f1ee'); s.smooth_skin()
    tail=lambda P,N,c,L:(P[:,1]>.80)&(P[:,2]<.02)&(np.abs(P[:,0]-s.x0)>.0)&(L!=SKN)&(luma(c)>.36)&(sat(c)<.30)&(P[:,1]>1.0); s.refill(tail,lambda P,N,c,L:(L==HAIR)&ishair(c)&(luma(c)<.3),h=.02,flat=False)
    s.regroup(['34333f','a452cf'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.68)&(P[:,1]<1.16)&(P[:,2]<-.045),h=.0034); return s
def bowl(s):
    "蘑菇头：外轮廓照原来的椭球，刘海有弧度和长短，后面顺着收到后颈"
    from head import Hair
    H=Hair(type('h',(),dict(hw=.115,H=.29,chin=1.018,cz=.02,rig=s.r,x0=s.x0,face0=None))(),tilt=14,rad=(.178,.157,.172),seed=3); H.C=V(0,1.186,.002); rn=np.random.default_rng(4)
    def aend(p,y): # 绕到 y 高度时离发旋多少度
        A=np.linspace(20,150,261); P,_=H.pt(A,np.full(261,p),0); k=np.nonzero(P[:,1]<y)[0]; return A[k[0]] if len(k) else 150.
    yb=lambda p:(lambda q:np.interp(q,[0,18,40,58,75,100,135,180],[1.166,1.160,1.153,1.142,1.134,1.128,1.106,1.090]))(min(p%360,360-p%360))
    p_=np.arange(0,360,5.); e_=np.array([aend(p,yb(p)+.012) for p in p_]); H.dome(lambda p:np.interp(np.asarray(p)%360,p_,e_,period=360),h=.002,k=.985,edge=-.008)
    def lk(p,dy,w,th,sw,h0,h1,a0=6): 
        ae=aend(p+sw,yb(p+sw)+dy); q=min((p+sw)%360,360-(p+sw)%360); tuck=-.020*ss(95,165,q); H.lock([a0,ae*.30,ae*.62,ae*.86,ae],[p-sw*.6,p-sw*.2,p+sw*.35,p+sw*.8,p+sw],[h0*.5,h0,h1,h1*.8+tuck*.4,-.001+tuck],w,th,n=15,root=.16,blunt=.74,tip=.62)
    ps=np.cumsum([23,17,26,19,24,16,27,20,25,18,24,21,17,26,19,20,18]); ps=ps*360/ps[-1]-6
    for k,p in enumerate(ps): fr=min(p%360,360-p%360)<62; lk(p,rn.uniform(.001,.012) if fr else rn.uniform(.0,.013),(.0375,.0270,.0335,.0235)[k%4],.0135,12,(.0060,.0110,.0070,.0125)[k%4],(.0070,.0135,.0085,.0155)[k%4],a0=8)
    for k,p in enumerate((-34,16,52,118,166,214,262,302)): lk(p,rn.uniform(.004,.018),.0105+.003*(k%2),.0085,14,.017,.0215,a0=18)
    for p,a,l in((20,8,.034),(75,10,.026)): # 头顶两根小呆毛
        b,N=H.pt(a,p,.004); d=unit(np.array([np.sin(np.radians(p))*.5,.9,np.cos(np.radians(p))*.4])); b=np.asarray(b).reshape(3); H.lock(None,None,None,.0075,.0055,n=9,P=[b,b+d*l*.5,b+d*l*.9+[.006,-.002,.006],b+d*l+[.016,-.008,.010]],N=[(0,.3,1.)]*9,root=.8,tip=.8)
    h=H.part('321e17',tipc='5b392b',dens=.80,rough=.58,groove=.8,streak=1.); s.add(h)
def jiaxun():
    s=Fix('jiaxun'); x0=s.x0; o=s.o; s.cheeks(); s.crumbs(); e_=np.linalg.norm((s.cen-[x0,1.186,.002])/[.189,.167,.182],axis=1); s.kill((s.lab==HAIR)&(s.cen[:,1]>1.10)&~((e_<.86)&(s.cen[:,1]<1.165))); s.kill((s.lab==SKN)&(s.cen[:,1]>1.18)); bowl(s); s.snap(); s.matte(); s.smooth_skin(); v_=np.unique(o.F[(s.lab==SKN)&s.keep]); q_=s.P[v_]; q_=v_[(np.abs(q_[:,0]-x0)>.08)&(np.abs(q_[:,0]-x0)<.1175)&(q_[:,2]>.008)&(q_[:,2]<.075)&(q_[:,1]>1.055)&(q_[:,1]<1.150)]; s.N[q_]=unit(unit((s.P[q_]-[x0,1.11,-.012])*[1.,.55,1.])*.9+s.N[q_]*.1); zl=[(-.044,.955),(-.045,.86),(-.055,.76),(-.066,.66),(-.071,.612)]; zr=[(.042,.955),(.045,.86),(.053,.76),(.066,.66),(.073,.612)]; XL,XR=line(zl),line(zr)
    white=lambda c:(luma(c)>.62)&(sat(c)<.24); grn=lambda c:(c[:,1]>c[:,0]*1.12)&(c[:,1]>c[:,2]*1.12); tee=lambda P:(P[:,2]>.0)&(P[:,0]>XL(P[:,1])+.004)&(P[:,0]<XR(P[:,1])-.004)&(P[:,1]>.612)&(P[:,1]<.975)
    s.regroup(['3d6b35','e0a030','3a2a2c','f1e8dc'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.60)&(P[:,1]<1.02)&(np.abs(P[:,0]-x0)<.21),h=.0028); s.regroup(['3b3438','e0a030'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.16)&(P[:,1]<.60),h=.0030)
    s.refill(lambda P,N,c,L:tee(P)&(~white(c)),lambda P,N,c,L:white(c)&(P[:,1]<.99)&(P[:,1]>.6)&(P[:,2]>0),h=.012); split(s,XL,XR,.612,.955,white,grn); s.neckfix(.976,1.0,grn,'f5f1ea',ylow=.066,txw=.043,ribw=.010); T_=o.texel(0)[3]; og=grn(s.col)[T_]; dk=(luma(s.col)<.30)[T_]
    box_=lambda P:(P[:,1]>.905)&(P[:,1]<1.005)&(np.abs(P[:,0]-x0)<.115)&(P[:,2]>-.05)
    wy=lambda y_:np.interp(y_,[.90,.925,.955,.970,.985,1.0],[.044,.0445,.0465,.0500,.0530,.0530])
    s.refill(lambda P,N,c,L:box_(P)&~dk&(L!=HAIR)&(np.abs(P[:,0]-x0)>wy(P[:,1])-.0015)&~grn(c)&(s.rad(P)[0]>.050)&(P[:,1]>.925),lambda P,N,c,L:og&grn(c)&(P[:,1]>.88),h=.012); s.paint(lambda P,N,c:((tee(P)|((P[:,2]>.0)&(P[:,1]>.90)&(P[:,1]<.985)&(np.abs(P[:,0]-x0)<.05)))*white(c)*.75,np.tile(hx('f5f1ea'),(len(c),1))*np.clip(luma(c)/np.median(luma(c[tee(P)&white(c)])),.86,1.03)[:,None])); s.collar(.979,1.003,'f5f1ea',h=.010,th=.0042)
    for z in(zl,zr): s.ribbon(z,.0125,.0030,zipper('e2a531',70),dens=1.1)
    s.refill(lambda P,N,c,L:(np.abs(P[:,0]-x0)>.165)&(np.abs(P[:,0]-x0)<.392)&(P[:,1]>.82)&~white(c)&~grn(c)&(luma(c)>.55),lambda P,N,c,L:(np.abs(P[:,0]-x0)>.16)&(np.abs(P[:,0]-x0)<.40)&(P[:,1]>.8)&white(c),h=.016,flat=False,var=.03);     f_=s.topo((x0-.075,x0+.075),(.90,1.0),'F',1500,(s.cen[:,2]>-.01)&(s.cen[:,1]<1.004)&(s.lab!=HAIR),up=.0030); nu,nv_=21,11; u_=np.linspace(-1,1,nu); G=[] # T 恤领口一片：盖住帽兜和 T 恤犬牙交错的地方
    for t in np.linspace(0,1,nv_): y0_=.918+t*(.977-.918); X_=u_*wy(y0_+.006*t); Y_=y0_+t*.012*np.clip(np.abs(X_)/.046,0,1.25)**2; p_,_=f_(X_+x0,Y_,.0011*(1-np.abs(u_)**8)+.0002); G.append(p_)
    v,nv,f,st=grid_mesh(np.array(G),False); f=fixw(v,f,np.tile([0,.2,1.],(len(v),1))) if False else f; sgn=np.sign(np.median(nv[:,2])); f=f if sgn>0 else f[:,::-1].copy(); nv=nv*sgn; s.add(part('yoke',(v,nv,f,st),lambda q:(np.tile(hx('f5f1ea'),(len(q.P),1))*(1-.05*ss(.9,1.,np.abs(q.st[:,1]*2-1)))[:,None],.88),s.nearW((s.cen[:,1]<1.0)&(s.lab!=HAIR)&(s.cen[:,1]>.90)&(s.cen[:,2]>0)),dens=1.1,ao=.35,cast=False))
    s.decal(bear('a5632f',clover=True),bearshape,x0-.002,.835,.031,lift=.0013,keep=tee(s.cen)&(s.fn[:,2]>.2)); return s
def paipai():
    s=Fix('paipai'); x0=s.x0; P,c=s.cen,s.col; s.kill((P[:,0]-x0<-.140)&(P[:,1]>.49)&(P[:,1]<.725)&(P[:,2]<-.045)&~((c[:,0]>c[:,2]*1.35)&(luma(c)<.62))); s.eyekill(1.5,.02); s.crumbs(); s.lab[(s.lab==HAIR)&(np.abs(P[:,0]-x0)>.128)&(P[:,1]>1.10)&(P[:,1]<1.30)&(luma(c)>.30)]=CLO; s.snap(); s.refill(lambda P,N,c,L:(((np.abs(P[:,0]-x0)>.128)&(L==CLO))|((np.abs(P[:,0]-x0)>.150)&(P[:,1]>1.140)))&(P[:,1]>1.10)&(P[:,1]<1.30)&(luma(c)<.49)&(c[:,0]>c[:,1]),lambda P,N,c,L:(P[:,1]>1.10)&(P[:,1]<1.30)&(L==CLO)&(luma(c)>.5),h=.02,flat=False); s.matte(); s.smooth_skin(); s.opt['dropCharm']=True
    pink=lambda c:(c[:,0]>.6)&(c[:,0]-c[:,1]>.2)&(c[:,2]>c[:,1]*.92); white=lambda c:(luma(c)>.70)&(sat(c)<.20); zl=[(-.037,.925),(-.041,.86),(-.045,.78),(-.052,.70),(-.064,.625)]; zr=[(.032,.925),(.037,.86),(.041,.78),(.050,.70),(.066,.625)]; XL,XR=line(zl),line(zr)
    s.regroup(['ee8ca0','a27a52','4a4642','f3eee6'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.60)&(P[:,1]<.975)&(np.abs(P[:,0]-x0)<.33),h=.0028); split(s,XL,XR,.615,.930,white,pink); s.neckfix(.914,.945,pink,'f6f1e8',ylow=.050,lining=False,txw=.030,ribw=.009); s.collar(.918,.949,'f6f1e8'); s.refill(lambda P,N,c,L:isskin(c)&(np.abs(P[:,0]-x0)<.046)&(P[:,1]<np.where(np.abs(P[:,0]-x0)>.020,.922,.9135))&(P[:,1]>.86)&(P[:,2]>.0),lambda P,N,c,L:white(c)&(P[:,1]>.7)&(P[:,1]<.92)&(P[:,2]>0),h=.012); s.refill(lambda P,N,c,L:(np.abs(P[:,0]-x0)>.072)&(np.abs(P[:,0]-x0)<.150)&(P[:,1]>.885)&(P[:,1]<.975)&(luma(c)>.66)&(c[:,0]-c[:,2]>.13)&~pink(c),lambda P,N,c,L:(np.abs(P[:,0]-x0)>.072)&(P[:,1]>.80)&(luma(c)<.62)&(luma(c)>.40)&(c[:,0]>c[:,2]*1.3)&~pink(c),h=.012,flat=False)
    s.paint(lambda P,N,c:((pink(c)&(P[:,1]<.612)&(P[:,1]>.12)).astype(float)*.9,np.clip(c*[.90,.72,.79],0,1)))
    for z in(zl,zr): s.ribbon(z,.0095,.0026,zipper('f5c4cd',62,'fff8f2'),dens=1.)
    for bx in((-.119,-.0905,.852,.903,.05,.2),(.0845,.1155,.857,.903,.05,.2)): s.solid(bx,'4a4543',skip=pink)
    g=S(); C=np.array([-.158,.600,-.118]); cp=S(); cp.ell(C+[0,.018,0],(.036,.030,.034),k=0); cp.plane((0,-1,0),-(C[1]+.010),comb=2,k=.008); bd=S(); bd.ell(C+[0,-.012,0],(.0235,.028,.0225)); W=s.r.rigid('Spine2')
    def cap(q): p=q.P-C-[s.x0,0,0]; r=np.tile(hx('f26d7e'),(len(p),1)); dots=[(-.034,.026,.006),(-.012,.046,.006),(-.018,.030,.030),(-.018,.030,-.022),(.012,.044,-.004),(.024,.028,.018),(.022,.030,-.020),(.004,.030,.032)]; d=np.min([np.linalg.norm(p-np.array(a),axis=1)/w for a,w in zip(dots,(.0085,.0075,.0075,.0075,.008,.007,.007,.0075))],0); r=mixc(r,hx('fff6ea'),ss(1.05,.95,d)); return mixc(r,hx('ffe3cf'),ss(.0125,.0105,p[:,1])),.62
    def bod(q):
        p=q.P-C-[s.x0,0,0]; r=np.tile(hx('fff1dd'),(len(p),1)); u,v=p[:,2],p[:,1]; f=p[:,0]<0
        for a in(-.009,.009): r=mixc(r,hx('2e1c18'),f*ss(.0036,.0028,np.hypot(u-a,v+.010))); r=mixc(r,hx('f59a92'),f*.7*ss(.0040,.0022,np.hypot(u-a*1.65,v+.0165)))
        sm=np.abs(v+.0165+np.sqrt(np.maximum(.0045**2-u**2,0))*.6); return mixc(r,hx('2e1c18'),f*(np.abs(u)<.0045)*ss(.0011,.0006,sm)),.62
    for q,pp,t in((cp,cap,420),(bd,bod,320)): v,n,f=q.mesh(C-.05,C+.06,.003,tri=t); s.add(part('charm',((v+[s.x0,0,0]).astype(np.float32),n,f),pp,W,dens=1.2,mat='plain'))
    r=[(C[0]+.002,C[1]+.046,C[2]),(C[0]+.010,C[1]+.066,C[2]+.002),(C[0]+.026,C[1]+.084,C[2]+.004)]; Q=cat(np.array(r),8)+[s.x0,0,0]; s.add(part('cord',sweep(Q,ring(6),.0024,.0024,(0,0,1)),plain('b98a4a',.5),W,dens=.5)); return s
def youyou():
    s=Fix('youyou'); x0=s.x0; c=s.col; P=s.cen; r=s.rr; red=lambda c:(c[...,0]>.42)&(c[...,1]<c[...,0]*.42)&(c[...,2]<c[...,0]*.42)
    st=(P[:,1]>.848)&(P[:,1]<.905)&(r>.095)&~red(c)&(np.abs(P[:,0]-x0)>.09); tan=(~red(c))&(c[:,0]>c[:,1])&(c[:,1]>c[:,2])&(P[:,1]>.848)&(r>.082)&(c[:,0]<.74)&~isskin(c); s.lab[st|tan]=HAIR
    # 帽兜里面、后颈的碎片全拆，换成一整片里衬 + 往下延的后脑头发
    s.kill((s.lab!=SKN)&(P[:,2]<.040)&(P[:,1]>.812)&(P[:,1]<.893)&(r<.098)&((s.out<.15)|(r<.075)|(P[:,1]>.868))&((s.lab!=HAIR)|(r<.080))); s.kill((s.lab!=SKN)&(s.lab!=HAIR)&(P[:,1]>.874)&(P[:,2]<.06)); s.crumbs(); s.kill(red(c)&(P[:,2]<-.012)&(P[:,1]>.776)&(P[:,1]<.90)&(np.abs(P[:,0]-x0)<.118)); s.snap(); s.refill(lambda P,N,c,L:(L==HAIR)&(P[:,1]<.93)&(P[:,1]>.80)&(np.abs(P[:,0]-x0)>.085)&(luma(c)>.27),lambda P,N,c,L:(L==HAIR)&(P[:,1]>.90)&(luma(c)<.27)&(luma(c)>.12),h=.02,flat=False); s.matte(); s.neckfix(.820,.85,red,'f7f4ee',ylow=.07,rn=.050); s.collar(.826,.850,'f7f4ee',h=.016,th=.0056); s.refill(lambda P,N,c,L:(P[:,2]>.02)&(P[:,1]>.775)&(P[:,1]<.826)&(np.abs(P[:,0]-x0)<.058)&(s.rad(P)[0]>.050)&~red(c),lambda P,N,c,L:red(c)&(P[:,2]>.0)&(c[:,0]>.6),h=.012,flat=False); s.smooth_skin()
    R=lambda P,N,c,L:red(c)&(P[:,1]>.7)&(c[:,0]>.75)
    s.refill(lambda P,N,c,L:(P[:,2]>0)&((np.hypot(P[:,0]-x0,P[:,1]-.768)<.031)|(np.hypot(np.abs(P[:,0]-x0)-.054,(P[:,1]-.768))<.021)),R,h=.012); s.refill(lambda P,N,c,L:(P[:,2]<0)&(np.hypot(np.abs(P[:,0]-x0)-.031,P[:,1]-.806)<.021),R,h=.012)
    s.hidden(-.085,.090,.57,.785,red); must=lambda c:(c[:,0]>c[:,1]*1.15)&(c[:,1]>c[:,2]*1.7)&(c[:,1]>.30); s.refill(lambda P,N,c,L:(P[:,2]<-.06)&(P[:,1]>.55)&(P[:,1]<.80)&(np.abs(P[:,0]-x0)<.13)&red(c)&(P[:,1]<.775),lambda P,N,c,L:must(c)&(P[:,2]<-.05),h=.012)
    nz=s.r.j['Neck'][2]; g=S(); g.cone((0,.79,nz+.002),(0,.915,nz+.004),.036,.036); fil(s,g,(-.06,.79,-.05),(.06,.92,.09),.004,260,lambda q:(np.tile(s.f.skinm,(len(q.P),1)),.62),s.r.mix(lambda P:dict(Neck=.6+0*P[:,0],Spine2=.4*ss(.86,.82,P[:,1])+1e-3,Head=.6*ss(.85,.90,P[:,1]))),mat='skin',ao=.3)
    hoodback(s,'d8321f',[(.768,0,-.050,.082,.074),(.792,0,-.034,.127,.095),(.822,0,-.026,.124,.103),(.850,0,-.022,.112,.104),(.872,0,-.022,.107,.103)],[(.812,0,-.008,.062,.062),(.850,0,-.012,.084,.084),(.90,0,-.016,.100,.100)],d=.058); s.kill((P[:,1]>.690)&(P[:,1]<.742)&(np.abs(P[:,0]-x0)<.055)&(P[:,2]>.122)&~red(s.col)&(luma(s.col)<.55))
    k=S(); k.ell((0,.900,-.036),(.086,.052,.064)).ell((0,.872,-.050),(.060,.030,.040),k=.03); 
    def nap(q): a=np.arctan2(q.P[:,0]-x0,-(q.P[:,2]+.0)); st_=noise(np.c_[a*16,q.P[:,1]*6,0*a],1.)-.5; return s.hairm*(1.0+.34*st_)[:,None],.60
    fil(s,k,(-.1,.82,-.13),(.1,.96,.04),.005,300,nap,s.r.rigid('Head'),name='nape',ao=.6)
    for sg in(-1,1):
        s.iron(x0+sg*.054,.768,.024); s.iron(x0+sg*.029,.796,.023,'B')
        s.refill(lambda P,N,c,L:(P[:,2]>.03)&(P[:,1]>.712)&(P[:,1]<.826)&(np.abs(P[:,0]-x0-sg*np.interp(P[:,1],[.72,.80],[.030,.037]))<.012)&~red(c),R,h=.012)
        for yy in(.797,.780,.763,.746,.729,.713): s.iron(x0-.0024+sg*.0300,yy,.0125,zlim=.02)
        Lp=[(a-.0024+x0*0,b) for a,b in ((sg*.0300,.812),(sg*.0318,.790),(sg*.0338,.770),(sg*.0345,.752))]; s.ribbon(Lp,.0072,.0044,lambda q:(lambda t:(mixc(np.tile(hx('fff1d6'),(len(t),1))*(1-.08*(np.sin(q.P[:,1]*2400+q.P[:,0]*1800)>0))[:,None],hx('8a5a34'),ss(.7620,.7605,q.P[:,1])),.8))(q.P),dens=1.2,name='cord',lift=.0004)
    s.regroup(['d8321f','a37a2a','4e3626'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.66)&(P[:,1]<.86)&(P[:,2]>-.02)&(np.abs(P[:,0]-x0)>.040)&(np.abs(P[:,0]-x0)<.15),h=.0030)
    strap(s,[(.0750,.830),(.0775,.816),(.0800,.804),(.0815,.795)],.037,.0045,'a37a2a'); s.decal(compass(),circle,x0-.001,.752,.0205,lift=.0016,keep=red(s.col)|((s.cen[:,1]>.735)&(np.hypot(s.cen[:,0]-x0,s.cen[:,1]-.768)<.026))); return s
def oudi():
    s=Fix('oudi'); x0=s.x0; P=s.cen; c=s.col; grn=lambda c:(c[...,1]>c[...,0]*1.15)&(c[...,1]>c[...,2]*1.3); X=P[:,0]-x0
    s.eyekill(2.0,.03); s.kill((P[:,1]>.866)&(P[:,1]<.95)&(X>.05)&(X<.15)&(P[:,2]>-.06)&(P[:,2]<.06)&(s.lab!=SKN)&(~ishair(c)|(c[:,1]>c[:,0]*.80)|(c[:,2]>c[:,0]*.55))); s.kill((s.lab!=SKN)&(~ishair(c))&(P[:,1]>.879)&((sat(c)>.22)|(luma(c)>.5)|(c[:,2]>c[:,0]*.98)|(c[:,1]>c[:,0]*1.02)))
    # 上身整个右半边用左半边翻过来：碎叶、尖刺一次清掉
    up=(P[:,1]>.522)&(P[:,1]<.905)&(s.lab!=SKN)&(s.lab!=HAIR)&(np.abs(X)<.345)&~((c[:,0]>c[:,1]*1.25)&(P[:,1]<.56)&(P[:,2]>-.045)&(luma(c)<.5)); L0=np.interp(P[:,1],[.535,.60,.68,.76,.825],[.068,.056,.047,.042,.038])+.004; hd=(P[:,1]>.832)&(s.rr<.125); L0=np.where(hd,.03,L0); coat=up&((P[:,2]>-.045)|hd); s.kill((P[:,1]>.866)&(s.rr<.072)&(s.lab!=SKN)&(s.lab!=HAIR)&(P[:,2]<.05)); r_,A_=s.comps(s.lab==HAIR); s.lab[(r_>=0)&(A_[r_]<4e-4)&(P[:,1]<.905)]=CLO; s.kill(hd&(P[:,2]<.012)&grn(c)); s.mirror(coat&(X<-L0+.013)&s.keep,coat&(X>=L0)); hoodback(s,'34a428',[(.788,0,-.034,.090,.060),(.806,0,-.024,.129,.079),(.826,0,-.020,.121,.083),(.850,0,-.017,.112,.086),(.876,0,-.016,.106,.083)],[(.818,0,-.006,.062,.052),(.850,0,-.010,.084,.068),(.90,0,-.014,.100,.084)],d=.046); s.crumbs(A=2.5e-4)
    s.cheeks(); s.snap(); s.matte(); s.smooth_skin(); zl=[(-.038,.825),(-.042,.76),(-.047,.68),(-.056,.60),(-.068,.535)]; zr=[(-a,b) for a,b in zl]; XL,XR=line(zl,x0),line(zr,x0); wh=lambda c:(luma(c)>.78)&(sat(c)<.12); tee=lambda P:(P[:,2]>0)&(P[:,0]>XL(P[:,1])+.004)&(P[:,0]<XR(P[:,1])-.004)&(P[:,1]>.533)&(P[:,1]<.822)
    s.refill(lambda P,N,c,L:tee(P)&~wh(c),lambda P,N,c,L:wh(c)&(P[:,2]>0)&(P[:,1]>.5)&(P[:,1]<.83),h=.014); coat=lambda P,c:(P[:,1]>.53)&(P[:,1]<.885)&(P[:,2]>-.05)&(np.abs(P[:,0]-x0)<.34)
    s.refill(lambda P,N,c,L:(L==CLO)&coat(P,c)&~tee(P)&~grn(c)&(((c[:,0]>.55)&(c[:,2]<.45)&(c[:,1]>.33))|(luma(c)>.62)),lambda P,N,c,L:grn(c)&(P[:,1]>.53),h=.010)
    s.refill(lambda P,N,c,L:(P[:,2]>0)&(P[:,0]>XL(P[:,1])-.0)&(P[:,0]<XR(P[:,1])+.010)&(P[:,1]>.541)&(P[:,1]<.80)&~wh(c)&~grn(c),lambda P,N,c,L:wh(c)&(P[:,2]>0)&(P[:,1]>.5)&(P[:,1]<.83),h=.014); s.refill(lambda P,N,c,L:(np.abs(P[:,0]-x0)>.33)&grn(c)&(luma(c)>.2),lambda P,N,c,L:isskin(c)&(np.abs(P[:,0]-x0)>.34),h=.012,flat=False); s.refill(lambda P,N,c,L:(P[:,1]>.36)&(P[:,1]<.518)&(np.abs(P[:,0]-x0)<.2)&(grn(c)|(luma(c)>.62)),lambda P,N,c,L:(P[:,1]>.36)&(P[:,1]<.53)&(c[:,0]>c[:,2]*1.7)&(luma(c)<.45),h=.012,flat=False); s.regroup(['34a025','6a4228','4a4348','fafaf6'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.53)&(P[:,1]<.885)&(P[:,2]>-.03),h=.0030); split(s,XL,XR,.533,.825,wh,grn); s.neckfix(.838,.862,grn,'fafaf6',ylow=.052,rib='35a428',txw=.036,ribw=.012); s.refill(lambda P,N,c,L:(L!=SKN)&~grn(c)&(((P[:,2]<.035)&(P[:,1]>.52)&(P[:,1]<.90)&(luma(c)>.60))|((P[:,1]>.846)&(P[:,1]<.905)&(P[:,2]<.045)&(L==CLO)&(s.rad(P)[0]>.056))),lambda P,N,c,L:grn(c)&(P[:,1]>.6),h=.012,flat=False); s.collar(.842,.866,'35a428')
    for m_ in(False,True): s.ribbon([(x+x0,y) for x,y in zl],.0115,.0030,zipper('f2b13a',60),dens=1.1,mir=m_)
    [s.solid((a_,b_,.512,.541,.122,.2),'e2a12c') for a_,b_ in((-.088,-.054),(.054,.088))]; s.refill(lambda P,N,c,L:(np.abs(P[:,0]-x0)>.106)&(np.abs(P[:,0]-x0)<.2)&(P[:,1]>.77)&(P[:,1]<.90)&(P[:,2]>.0)&~grn(c)&~isskin(c),lambda P,N,c,L:grn(c)&(P[:,1]>.7),h=.012,flat=False); [strap(s,[(.0825,.816),(.0880,.790),(.0915,.755),(.0930,.735)],.036,.0050,'74492b',sides=(-1,),mir=m_) for m_ in(False,True)]; s.decal(ball,circle,x0,.715,.0315,lift=.0014,keep=tee(s.cen)&(s.fn[:,2]>.2)); return s
def jiashuo():
    s=Fix('jiashuo'); x0=s.x0; P=s.cen; c=s.col; X=P[:,0]-x0; s.cheeks(); s.crumbs(); s.snap(); s.matte(); s.smooth_skin(); yel=lambda c:(c[:,0]>.72)&(c[:,1]>.5)&(c[:,2]<.45); navy=lambda c:(c[:,2]>c[:,0]*1.15)&(luma(c)<.35)
    s.regroup(['f0c02a','232a55'],lambda P,N,c,L:(L!=SKN)&(P[:,1]>.40)&(P[:,1]<.70)&(P[:,2]>-.02)&(np.abs(P[:,0]-x0)<.16)&(yel(c)|navy(c)|((np.abs(P[:,0]-x0)>.055)&(np.abs(P[:,0]-x0)<.135)&(P[:,1]>.50)&(P[:,1]<.68))),h=.0046)
    s.neckfix(.664,.69,yel,'f7f4ee',ylow=.05,rn=.060,txw=.040); s.collar(.670,.694,'f7f4ee',h=.016,th=.0056); s.refill(lambda P,N,c,L:(P[:,2]>.02)&(P[:,1]>.625)&(P[:,1]<.672)&(np.abs(P[:,0]-x0)<.062)&(s.rad(P)[0]>.052)&~yel(c)&~navy(c),lambda P,N,c,L:yel(c)&(P[:,2]>.0)&(P[:,1]>.6),h=.012,flat=False)
    side=lambda P:(P[:,0]-x0>.10)&(P[:,2]<.035)&(P[:,2]>-.18)&(P[:,1]>.40)&(P[:,1]<.60)&(P[:,0]-x0<.185); s.kill((X>.10)&(P[:,2]<.05)&(P[:,2]>-.12)&(P[:,1]>.44)&(P[:,1]<.60)&(yel(c)|(luma(c)>.6)|((c[:,0]>c[:,2]*1.3)&(luma(c)<.6)))&(s.fn[:,0]<-.3)&(X>.12))
    s.refill(lambda P,N,c,L:(side(P)&~navy(c)&(N[:,0]>-.4))|((P[:,0]-x0>.150)&(P[:,0]-x0<.23)&(P[:,2]<.02)&(P[:,1]>.38)&(P[:,1]<.565)&~navy(c)),lambda P,N,c,L:navy(c)&(P[:,2]<0),h=.012)
    T_=o_=s.o.texel(0)[3]; s.refill(lambda P,N,c,L:~yel(c)&~navy(c)&(luma(c)>.42)&(s.hoodfar[T_]<.010)&(s.rad(P)[0]>.069)&(s.rad(P)[0]<.16)&(P[:,1]>s.chin-.05)&(P[:,1]<s.chin+.040)&(P[:,2]<s.r.j['Neck'][2]+.025),lambda P,N,c,L:yel(c)&(P[:,1]>.62),h=.012,flat=False); s.refill(lambda P,N,c,L:~isskin(c)&(L!=HAIR)&(s.rad(P)[0]<.060)&(P[:,1]>.662)&(P[:,1]<.745)&(P[:,2]<.02),lambda P,N,c,L:isskin(c)&(s.rad(P)[0]<.075)&(P[:,1]>.66)&(P[:,1]<.78),h=.014,flat=False); s.refill(lambda P,N,c,L:~yel(c)&(np.abs(P[:,0]-x0)<.062)&(P[:,2]<s.r.j['Neck'][2]-.012)&(P[:,2]>-.06)&(P[:,1]>.686)&(P[:,1]<.738)&((N[:,1]>.12)|(s.fn[T_][:,1]>.12)),lambda P,N,c,L:yel(c)&(P[:,1]>.62),h=.014); pk_=navy(s.col)&(P[:,2]<-.035)&(P[:,1]>.37)&(P[:,1]<.70); s.relax(pk_,5,.55,False); s.paint(lambda P,N,c:(((P[:,2]<.0)&(P[:,1]>.37)&(P[:,1]<.70)&(luma(c)<.46)&((c[:,2]>c[:,0]*1.02)|((P[:,2]<-.12)&(sat(c)<.35)))).astype(float)*.72,np.tile(hx('2b3166'),(len(c),1))*(.72+1.25*luma(c))[:,None]))
    s.refill(lambda P,N,c,L:(P[:,2]>0)&(np.hypot((P[:,0]-x0),(P[:,1]-.578))<.046)&~yel(c),lambda P,N,c,L:yel(c)&(P[:,2]>0),h=.012); strap(s,[(.0765,.690),(.0805,.674),(.088,.650),(.094,.622),(.098,.592)],.030,.0052,'2c336c'); s.decal(bear('8f4f24'),bearshape,x0,.578,.040,lift=.0018)
    sk_=(P[:,1]>.085)&(P[:,1]<.165); s.regroup(['f4f2ee','efc13c'],lambda P,N,c,L:(P[:,1]>.10)&(P[:,1]<.165)&(luma(c)>.35)&~isskin(c),h=.002) if False else None
    s.refill(lambda P,N,c,L:(P[:,1]>.10)&(P[:,1]<.17)&(c[:,2]>c[:,0]*1.12),lambda P,N,c,L:(P[:,1]>.10)&(P[:,1]<.17)&(luma(c)>.8)&(sat(c)<.15),h=.008)
    s.refill(lambda P,N,c,L:navy(c)&(P[:,0]-x0>.105)&(P[:,0]-x0<.155)&(P[:,1]>.475)&(P[:,1]<.535)&(P[:,2]>.045),lambda P,N,c,L:yel(c)&(P[:,1]>.45),h=.012,flat=False)
    # 背包侧面的小熊挂件：重做成立体的
    f_=s.topo((-.16,-.04),(.44,.58),'B',1500,navy(s.col)); (bx,by)=(.098,.520); p_,_=f_(np.array([-bx-x0]),np.array([by])); C=np.array([bx+x0,by,p_[0,2]-.012]); s.refill(lambda P,N,c,L:(P[:,2]<-.12)&(P[:,1]>.42)&(P[:,1]<.60)&(yel(c)|(luma(c)>.45)),lambda P,N,c,L:navy(c)&(P[:,2]<-.10),h=.012,flat=False)
    b=S(); b.ell((0,0,0),(.034,.030,.017)).ell((.024,.026,0),(.0125,.0125,.010),k=.004).ell((-.024,.026,0),(.0125,.0125,.010),k=.004).ell((0,-.010,.012),(.016,.013,.010),k=.004); RB=rot('y',180)
    def bp(q):
        p=(q.P-C)@RB; r=np.tile(hx('f2b93a'),(len(p),1)); u,v,f=p[:,0],p[:,1],p[:,2]>0; r=mixc(r,hx('fff3e0'),f*ss(.0165,.0150,np.hypot(u,(v+.010)*1.2)))
        for a in(-.013,.013): r=mixc(r,hx('2a1a14'),f*ss(.0040,.0032,np.hypot(u-a,v-.006)))
        r=mixc(r,hx('2a1a14'),f*ss(.0052,.0044,np.hypot(u,(v+.003)*1.4))); return r,.7
    v,n,f=b.mesh((-.05,-.05,-.04),(.05,.05,.04),.0032,tri=520); ln=np.array([C+[0,.028,.002],C+[0,.044,.004],C+[0,.060,.012]]); s.add(part('cord',sweep(cat(ln,8),ring(6),.0026,.0026,(1,0,0)),plain('e9a92f',.6),s.r.rigid('Spine2'),dens=.6)); s.add(part('charm',((v@RB.T+C).astype(np.float32),(n@RB.T).astype(np.float32),f),bp,s.r.rigid('Spine2'),dens=1.,mat='plain')); return s
ALL=dict(tangtuan=tangtuan,hanhan=hanhan,jiaxun=jiaxun,paipai=paipai,youyou=youyou,oudi=oudi,jiashuo=jiashuo)
from cloth import Body
from head import Hair
def grid_mesh(P,close=True,flipn=False):
    "P: (行, 列, 3) 的面；close=列首尾相接"
    a,b=P.shape[:2]; v=P.reshape(-1,3); j=np.arange(b if close else b-1); i=np.arange(a-1)[:,None]*b; q=i+j[None]; r=i+((j+1)%b)[None]; f=np.concatenate([np.stack([q,r,r+b],-1).reshape(-1,3),np.stack([q,r+b,q+b],-1).reshape(-1,3)]).astype(np.int32); f=f[:,::-1].copy() if flipn else f; n=normals(v,f); st=np.c_[np.repeat(np.linspace(0,1,a),b),np.tile(np.arange(b)/(b if close else b-1),a)]; return v.astype(np.float32),n.astype(np.float32),f,st
def legcol(s,sg):
    "大腿颜色跟着下面旧腿的贴图走"
    q_=(s.cen[:,1]>.36)&(s.cen[:,1]<.43)&s.keep&isskin(s.col); mi=int(np.bincount(s.o.mat[q_]).argmax()); ok,P,N,T=s.o.texel(mi); c=s.o.im[mi,'map'].reshape(-1,3)[ok]; m=isskin(c)&(P[:,1]>.385)&(P[:,1]<.425)&((P[:,0]-s.x0)*sg>0)&(np.abs(P[:,0]-s.x0)<.13)&s.keep[T]; P_,c_=P[m],c[m]
    def f(q): a,_=vavg(P_,c_,np.ones(len(P_)),np.c_[q.P[:,0],np.minimum(q.P[:,1],.412),q.P[:,2]],.010,1.8); return a,.62
    return f
def beibei():
    s=Fix('beibei'); o=s.o; x0=s.x0; P,c=s.cen,s.col; x,y,z=P[:,0]-x0,P[:,1],P[:,2]; BL='7f9fee'; 
    V_=o.P[o.F]-[x0,0,0]; inb=lambda a,b,c1,d,e,f:((V_[:,:,0]>a)&(V_[:,:,0]<b)&(V_[:,:,1]>c1)&(V_[:,:,1]<d)&(V_[:,:,2]>e)&(V_[:,:,2]<f)).all(1); piano=inb(.077,.166,.536,.660,.112,.30); bunny=(x>.140)&(x<.235)&(y>.530)&(y<.715)&(z>.055)&(z<.17)&((luma(c)>.45)|((luma(c)<.30)&(y>.612)&(y<.650)))
    sk=isskin(c); beret=(y>1.0)&(c[:,2]>c[:,0]*1.1); head=(y>.925); legs=(y<.437)&sk&(np.abs(x)<.13); shoes=y<.215; hands=(np.abs(x)>.322)&(y>.78)&sk; hair=(s.lab==HAIR)|(ishair(c)&(y>.58))
    rim=1.10+.62*z; beret&=(y>rim-.016); keephair=hair&(((y>.985)&(z>.062))|((z>.075)&(y>.86)&(np.abs(x)<.125))|((y>.925)&(z>.03)&(np.abs(x)<.125)))
    # 兔子头上多出来的第三片耳朵
    s.keep&=(piano|bunny|(head&~hair&(s.lab!=CLO))|beret|((y>1.06)&~hair)|legs|shoes|hands|keephair); s.kill((s.lab==CLO)&(y>.86)&(y<1.02)&~keephair&~sk)
    hw_=[]
    for sg in(-1,1): q_=hands&(x*sg>.358)&(x*sg<.374); a_=P[q_]; ce=np.r_[0,np.median(a_[:,1]),np.median(a_[:,2])]; hw_.append((sg,ce,np.percentile(np.hypot(a_[:,1]-ce[1],a_[:,2]-ce[2]),60),np.median(c[q_],0)))
    s.kill(hands&(np.abs(x)<.357)); s.kill(sk&(y>.86)&(np.abs(x)<.13)&((y<.917)|((y<.936)&(s.rr<.063)))); s.kill((np.abs(x)<.14)&(y>.84)&(y<.935)&(z>.05)&~sk); inr=(c[:,2]>c[:,0]*1.02)&(y>1.04)&((y<1.108+.62*z)|((np.hypot(x,z)<.1435)&(y<1.128+.62*z)&(s.fn[:,1]>.3)))&(s.fn[:,1]>.15)&(np.hypot(x,z)<.147)&(z>-.02); s.lab[inr]=HAIR; s.snap(); s.refill(lambda P,N,c,L:(L==HAIR)&(P[:,1]>1.02)&~ishair(c),lambda P,N,c,L:(L==HAIR)&(P[:,1]>1.02)&ishair(c),h=.012,flat=False); s.refill(lambda P,N,c,L:(P[:,1]>1.05)&(luma(c)>.72)&(sat(c)<.17)&(s.col[s.o.texel(0)[3]][:,2]>s.col[s.o.texel(0)[3]][:,0]*1.12),lambda P,N,c,L:(P[:,1]>1.05)&(c[:,2]>c[:,0]*1.2),h=.012,flat=False); s.matte(cloth=.88)
    for m in(1,): 
        if (m,'map') in o.im: pass
    s.smooth_skin(); b=Body(s.r); W=s.r.body(); add=lambda name,g,lo,hi,h,tri,pf,Wt=None,**k:s.add(part(name,(lambda q:((q[0]+[x0,0,0]).astype(np.float32),q[1],q[2]))(g.mesh(lo,hi,h,tri=tri)),(lambda f:(lambda q:(setattr(q,'P',q.P-[x0,0,0]),f(q))[1]))(pf),Wt or W,**k))
    sy,sz=b.sh[1],b.sh[2]; nz=s.r.j['Neck'][2]
    # 脖子和内搭
    g=S(); g.cone((0,.835,nz+.006),(0,.965,nz+.012),.040,.038).ell((0,.946,nz+.022),(.047,.007,.044),k=.012); s.opt['spread']=6; add('neck',g,(-.08,.83,-.06),(.08,.955,.12),.004,300,lambda q:(np.tile(s.f.skinm*.97,(len(q.P),1)),.62),s.r.mix(lambda P:dict(Neck=.7+0*P[:,0],Head=.7*ss(.90,.95,P[:,1]),Spine2=.7*ss(.88,.85,P[:,1])+1e-3)),mat='skin',ao=.5)
    for sg,ce,r_,co in hw_: g=S(); g.cone((sg*.318,ce[1],ce[2]),(sg*.372,ce[1],ce[2]),r_*.74,r_*.74); lo_,hi_=sorted((sg*.300,sg*.392)); add('wrist',g,(lo_,ce[1]-.03,ce[2]-.03),(hi_,ce[1]+.03,ce[2]+.03),.003,160,lambda q,co=co:(np.tile(co,(len(q.P),1)),.62),mat='skin',ao=.3)
    # 开衫
    sec=[(.632,.108,.092,.056),(.70,.103,.088,.056),(.78,.099,.080,.052),(.835,.088,.066,.044),(.872,.060,.050,.034),(.892,.047,.045,.031)]; slv=[(.055,.044,.043),(.115,.042,.041),(.20,.039,.039),(.235,.037,.039),(.30,.038,.039),(.332,.036,.036),(.345,.027,.028)]
    g=b.top(sec,slv,k=.035); b.sleeve_folds(g,.13,.32,.0026,6,5,.038); b.body_folds(g,[[(.095,.74,.0),(.085,.72,.09),(.06,.71,.12)],[(.07,.83,.09),(.085,.80,.08),(.09,.77,.05)]],.0022); full=S(); full.o=list(g.o)
    op=np.array([(-.026,.93),(.026,.93),(.030,.80),(.038,.70),(.046,.60),(-.046,.60),(-.038,.70),(-.030,.80)]); g.ext(op,.10,.004,k=.006,comb=1,c=(0,0,.165))
    kn=lambda P:np.sin(P[:,0]*900)*np.sin(P[:,1]*900)*.00018
    def card(q):
        r=tone(q,hx(BL),.04); P=q.P; e=np.abs(np.abs(P[:,0])-np.interp(P[:,1],[.60,.70,.80,.93],[.046,.038,.030,.026])); f=(P[:,2]>.05)&(np.abs(P[:,0])<.09); r=mixc(r,hx('a9c0f7'),f*ss(.0125,.0115,e)); r=mixc(r,[.25,.33,.62],f*.35*ss(.0012,.0004,np.abs(e-.0125))); r=mixc(r,hx('a9c0f7'),ss(.650,.6485,P[:,1])); r=mixc(r,[.25,.33,.62],.3*ss(.0014,.0004,np.abs(P[:,1]-.650))); ax=np.abs(P[:,0]); r=mixc(r,hx('a9c0f7'),ss(.322,.3235,ax)); r=mixc(r,[.25,.33,.62],.3*ss(.0014,.0004,np.abs(ax-.322)))
        pk=(P[:,2]>.05); u=np.maximum(np.abs(ax-.070)/.019,np.abs(P[:,1]-.690)/.017); r=mixc(r,[.25,.33,.62],pk*.30*ss(.09,.03,np.abs(u-1))); return r,.9
    def cb(q): P=q.P; rib=((P[:,1]<.650)|(np.abs(P[:,0])>.322)); a=np.where(np.abs(P[:,0])>.3,np.arctan2(P[:,1]-sy,P[:,2]-sz)*18,np.arctan2(P[:,0],P[:,2]-.05)*46); return np.where(rib,np.sin(a)*.0006,kn(P))
    add('card',g,(-.37,.615,-.06),(.37,.91,.17),.0042,3000,card,dens=.85,bump=cb)
    # 连衣裙上身（开衫里面）
    d=S(); d.loft([(y_,cz*0,cz,rx-.007,rz-.007,2.3) for y_,rx,rz,cz in sec],cap=.012)
    A,B,C_=hx('fbfcff'),hx('8fb0f2'),hx('5f86de')
    def ging(u,v,w=.0135): e=lambda t:ss(-.10,.10,np.sin(t*np.pi/w)); a,b_=e(u),e(v); return A*((1-a)*(1-b_))[:,None]+B*(a*(1-b_)+b_*(1-a))[:,None]+C_*(a*b_)[:,None]
    add('bodice',d,(-.12,.62,-.05),(.12,.90,.16),.005,520,lambda q:(ging(q.P[:,0],q.P[:,1])*(1+.04*(noise(q.P,300)-.5))[:,None],.9),dens=.9)
    # 娃娃领：贴着开衫，前面分两片
    top=S(); top.o=list(full.o); top.off(.003); n=61; m=9; rows=[]
    for sg in(1,-1):
        th=np.linspace(4,178,n); G=[]
        for k in range(m):
            t=k/(m-1); w=.045*np.minimum(1,np.sqrt(np.clip(1-((14-np.minimum(th,14))/14)**2,0,1))*1.0+.10); r=.043+w*t; a=np.radians(th); X=sg*np.sin(a)*r*1.06; Z=.030+np.cos(a)*r*1.02; Y=.915-.34*w*t-.30*ss(.0,1,t)*w-.012*np.cos(a)*t-.008*(np.cos(a)>0)*np.cos(a); q=np.c_[X,Y,Z].astype(np.float32); dd=top.d(q); _,N=top.fit(q,0); q=q+N*np.maximum(.0035-dd,0)[:,None]; G.append(q)
        G=np.array(G); nn=unit(np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0))); nn*=np.sign((nn*[0,1,0]+nn*(G-[0,.8,.03])).sum(-1,keepdims=True)); up=G+nn*.0045*(np.sin(np.linspace(.25,1,m)*np.pi)[:,None,None]**.5*.6+.4); full_=np.concatenate([G[::-1]-nn[::-1]*.0002,up],0); v,nv,f,st=grid_mesh(full_,False); ce=full_.reshape(-1,3).mean(0)
        if np.einsum('ij,ij->i',nv,np.repeat(np.concatenate([-nn[::-1],nn]),1,0).reshape(-1,3)).mean()<0: f=f[:,::-1].copy(); nv=-nv
        def cp(q): t=np.clip((q.st[:,0]-.5)*2,0,1); r=np.tile(hx('fbfbfe'),(len(t),1)); r=mixc(r,hx('7f9fee'),ss(.035,.02,np.abs(t-.80))*(q.st[:,0]>.5)); return r,.85
        s.add(part('collar',((v+[x0,0,0]).astype(np.float32),nv,f,st),cp,s.r.mix(lambda P:dict(Spine2=.7+0*P[:,0],Neck=.3+0*P[:,0])),dens=1.1,mat='plain',ao=.6))
    # 领口小花扣 + 扣子
    ball=lambda C,r,col,n_='btn',sq=.55,t=70:(lambda q:s.add(part(n_,((q[0]+[x0,0,0]).astype(np.float32),q[1],q[2]),plain(col,.35),W,dens=.7,mat='plain',ao=.5)))((lambda e:e.mesh(np.array(C)-r*1.4,np.array(C)+r*1.4,r/3.2,tri=t))(S().ell(C,(r,r,r*sq))))
    from cloth import drape
    for yy in(.825,.785,.745,.705,.665):
        for sg in(-1,1): Q_,_=drape(full,[(sg*(np.interp(yy,[.60,.70,.80,.93],[.046,.038,.030,.026])+.006),yy,.16)],.0012); ball(Q_[0],.0052,'f4f7ff')
    # 裙子：一整圈，24 道褶，里外两层
    N_=144; th=np.arange(N_)/N_*2*np.pi; R=[]; Y0,Y1=.668,.438; K=22
    for t in np.r_[np.linspace(0,1,16),1.012]:
        w=np.clip(t,0,1); rx=.092+.082*w**.80; rz=.076+.082*w**.80; a_=.055*ss(.05,.8,w); pl=1+a_*(np.cos(K*th)+.25*np.cos(2*K*th+1.)); R.append(np.c_[np.sin(th)*rx*pl,np.full(N_,Y0+(Y1-Y0)*t)+.006*w*np.cos(K*th),.055+np.cos(th)*rz*pl])
    IN=[]; 
    for t in(1.0,.8,.5,.2): w=t; rx=.092+.082*w**.80-.006; rz=.076+.082*w**.80-.006; pl=1+.055*ss(.05,.8,w)*np.cos(K*th); IN.append(np.c_[np.sin(th)*rx*pl,np.full(N_,Y0+(Y1-Y0)*t),.055+np.cos(th)*rz*pl])
    v,nv,f,st=grid_mesh(np.array(R+IN),True); mid=np.array([0,.55,.055]); 
    if np.einsum('ij,ij->i',nv[N_*8:N_*9],v[N_*8:N_*9]-mid).mean()<0: f=f[:,::-1].copy(); nv=-nv
    rows_=len(R)
    def skp(q):
        P=q.P-[x0,0,0]; a=np.arctan2(P[:,0]/1.24,P[:,2]-.055)/(2*np.pi); t=np.clip((Y0-P[:,1])/(Y0-Y1),0,1); inn=q.st[:,0]>(rows_-.5)/(rows_+3); r=ging(a*K*2*.0135,P[:,1],.0135); band=(t>.62)&(t<.86); u=(a*K/2)%1-.5; vv=(t-.735)*(Y0-Y1); sc=.030; ux=u*2*np.pi*.17/(K/2); vv=vv+np.where((np.floor(a*K/2)%2)==0,.010,-.010); ang=np.arctan2(vv,ux); rr=np.hypot(ux,vv); pet=.0165*(.62+.38*np.abs(np.cos(ang*2.5))); r=mixc(r,hx('fffdf4'),ss(.0006,-.0006,rr-pet)); r=mixc(r,hx('ffd257'),ss(.0006,-.0006,rr-.0052)); r=mixc(r,hx('5f86de'),ss(.012,.008,np.abs(t-.925))); r=mixc(r,hx('fbfcff'),ss(.968,.975,t)); r=r*(1+.10*(np.cos(a*2*np.pi*K)*ss(.05,.8,t)))[:,None]; return np.where(inn[:,None],hx('dfe8fb')*.9,np.clip(r,0,1)),.9
    def skw(P):
        X,Yy=P[:,0]-x0,P[:,1]; t=np.clip((Y0-Yy)/(Y0-Y1),0,1); fr=ss(-.09,.10,P[:,2]-.055); l=.86*t**.75*(.62+.38*fr); sx=ss(-.085,.085,X); return dict(Hips=1-l,LeftUpLeg=l*sx,RightUpLeg=l*(1-sx))
    s.add(part('skirt',((v+[x0,0,0]).astype(np.float32),nv,f,st),skp,s.r.mix(skw),dens=.85,ao=.7))
    bl=S(); bl.loft([(.50,0,.060,.098,.074,2.3),(.58,0,.058,.098,.078,2.3),(.645,0,.056,.090,.072,2.3)],cap=.02); bl.loft([(.462,.062,.062,.046,.050),(.50,.060,.062,.052,.056),(.56,.056,.060,.052,.060)],cap=.01,k=.015,m=1); add('bloom',bl,(-.13,.45,-.04),(.13,.66,.15),.006,420,plain('f4f6fd',.9),dens=.5)
    # 大腿：照着旧小腿的截面往上长，盖住旧腿参差的上沿
    rl=np.random.default_rng(5)
    for sg in(-1,1):
        f_=np.nonzero(sk&(y>.375)&(y<.455)&(x*sg>.004)&(x*sg<.125))[0]; b_=rl.dirichlet([1,1,1],(len(f_),160)); q=np.einsum('fsk,fkc->fsc',b_,o.P[o.F[f_]]).reshape(-1,3)-[x0,0,0]; q=q[(q[:,1]>.398)&(q[:,1]<.432)]; cx,cz=(np.percentile(q[:,0],2)+np.percentile(q[:,0],98))/2,(np.percentile(q[:,2],2)+np.percentile(q[:,2],98))/2; n_=36; th_=np.arange(n_)/n_*2*np.pi; an=np.arctan2(q[:,0]-cx,q[:,2]-cz); rr_=np.hypot(q[:,0]-cx,q[:,2]-cz)
        def rad_(yy): m_=np.abs(q[:,1]-yy)<.007; r_=np.array([np.percentile(rr_[m_&(np.abs((an-t+np.pi)%(2*np.pi)-np.pi)<.22)],85) if (m_&(np.abs((an-t+np.pi)%(2*np.pi)-np.pi)<.22)).sum()>4 else np.nan for t in th_]); r_=np.where(np.isnan(r_),np.nanmedian(r_),r_); return np.convolve(np.r_[r_[-3:],r_,r_[:3]],np.ones(7)/7,'valid')
        r1,r2=rad_(.405),rad_(.425); rows=[]
        for yy,rv in((.402,r1-.004),(.406,r1+.0002),(.412,r1*.65+r2*.35+.0011),(.425,r2+.0014),(.440,r2+.0020),(.470,r2*1.035),(.520,r2*1.08)): rows.append(np.c_[cx+np.sin(th_)*rv,np.full(n_,yy),cz+np.cos(th_)*rv])
        v,nv,f,st=grid_mesh(np.array(rows),True)
        if ((v-[cx,.45,cz])*nv*[1,0,1]).sum()<0: f=f[:,::-1].copy(); nv=-nv
        nv=nv.copy(); nv[:n_*3]=np.tile(nv[n_*4:n_*5],(3,1)); Wn=s.nearW(sk&(y>.33)&(y<.45)&(x*sg>0)&(np.abs(x)<.13),all_=True); s.add(part('thigh',((v+[x0,0,0]).astype(np.float32),nv,f,st),legcol(s,sg),lambda P,W=Wn:W(np.c_[P[:,0],np.minimum(P[:,1],.432),P[:,2]]),mat='skin',ao=0.,cast=False,dens=.6))
    # 口风琴背带：从右肩斜挎到左腰
    ps=[(-.052,.872,.035),(-.040,.855,.085),(-.015,.80,.133),(.030,.735,.145),(.075,.690,.140),(.108,.668,.140)]; bk=[(-.052,.872,.035),(-.045,.86,-.005),(-.01,.80,-.036),(.05,.72,-.036),(.098,.68,.01),(.118,.664,.09),(.118,.662,.135)]
    outer=S(); outer.o=list(full.o)
    for q_ in(ps,bk): Q_,N2=drape(outer,q_,.0045,22); s.add(part('strap',(lambda m:((m[0]+[x0,0,0]).astype(np.float32),*m[1:]))(sweep(Q_,np.array([[-1,-.5],[-1,.3],[-.8,.5],[.8,.5],[1,.3],[1,-.5]],float),.0085,.0045,N2)),plain('4a6fc4',.75),W,dens=.6))
    # 头发：帽子下面垂下来的大波浪
    H=Hair(s.f and type('h',(),dict(hw=.115,H=.29,chin=.925,cz=.045,rig=s.r,x0=x0,face0=None))(),seed=7); rn=np.random.default_rng(11)
    def tail(ang,bot,r0,r1,w,th_,amp,ph,n=26,wn=1.55,flick=.022,tip=1.05):
        zt=.020-np.cos(np.radians(ang))*r0*.92; top=1.122+.62*zt; r0=r0*.88; a=np.radians(ang); m_=13; t=np.linspace(0,1,m_); wv=np.sin(t*2*np.pi*wn+ph)*amp*ss(.10,.55,t); dp=np.cos(t*2*np.pi*wn+ph)*amp*.55*ss(.15,.6,t); rr=r0+(r1-r0)*ss(0,.55,t)+dp+flick*ss(.80,1,t); ca_,sa=np.cos(a),np.sin(a); X=sa*rr*1.20+ca_*wv; Z=.020-ca_*rr*.92+sa*wv*.7; Y=top+(bot-top)*t+.012*ss(.86,1,t); L_=np.c_[X,Y,Z]; N=np.c_[sa*np.ones(m_),np.full(m_,.10),-ca_*np.ones(m_)]; return H.lock(None,None,None,w,th_,n=n,P=L_,N=N,root=.86 if abs(ang)<78 else .30,tip=tip)
    # 里面一层打底，盖住缝；外面大波浪，粗细拉开
    bs=S(); bs.loft([(.665,0,-.050,.098,.036,2.2),(.72,0,-.046,.118,.044,2.2),(.82,0,-.036,.126,.050,2.2),(.92,0,-.022,.118,.054,2.2),(1.02,0,-.004,.108,.070,2.1),(1.10,0,.004,.100,.082,2.0),(1.16,0,.010,.076,.068,2.0)],cap=.02); bs.ext([(-.2,.55),(.2,.55),(.2,1.075),(-.2,1.075)],.10,.01,comb=1,k=.02,c=(0,0,.105))
    def bsp(q): a=np.arctan2(q.P[:,0]-x0,-(q.P[:,2]-.02)); sn=noise(np.c_[a*22,q.P[:,1]*5,0*a],1.)-.5; return hx('2c1b13')*(1+.9*sn)[:,None],.65
    hw_=s.r.mix(lambda P:(lambda t:dict(Head=t,Spine2=1-t))(ss(.78,.99,P[:,1]))); fil(s,bs,(-.15,.63,-.14),(.15,1.19,.12),.006,900,bsp,hw_,name='hairin',dens=.5)
    def wave(ang,bot,r0,r1,w,th_,amp,ph,tip=1.05): return tail(ang,bot,r0,r1,w,th_,amp,ph,n=24,wn=1.25,flick=.014,tip=tip)
    for k,ang in enumerate(np.linspace(-108,108,7)): wave(ang,.655+rn.uniform(-.010,.016),.108,.136,.060,.0155,.017,1.1+k*.55)
    for k,ang in enumerate(np.linspace(-84,84,6)): wave(ang,.628+rn.uniform(-.008,.020),.114,.150,.054 if k%2 else .044,.0165,.021,2.6+k*.62)
    for k,(ang,b) in enumerate(((-118,.72),(118,.72),(-52,.665),(8,.650),(58,.67))): wave(ang,b,.118,.156,.020,.0125,.024,k*1.3)
    # 贝雷帽滚边：遮住破口
    bl_=(y>1.0)&(c[:,2]>c[:,0]*1.1)&(s.fn[:,1]<-.45)&(np.hypot(x,z)>.118)&s.keep; th_a=np.arctan2(x,z); R_=[]
    for t in np.arange(0,360,15.):
        q=np.nonzero(bl_&(np.abs((np.degrees(th_a)-t+180)%360-180)<11))[0]; h_=y[q]-.62*z[q]
        if len(q)>3: q=q[np.argsort(h_)[:max(3,len(q)//3)]]; R_.append((np.radians(t),np.median(np.hypot(x[q],z[q])),np.median(y[q])))
    R_=np.array(R_); F_=lambda t:np.stack([np.ones_like(t),np.cos(t),np.sin(t),np.cos(2*t),np.sin(2*t),np.cos(3*t)],1); cr,cy=[np.linalg.lstsq(F_(R_[:,0]),R_[:,k],rcond=None)[0] for k in(1,2)]; t=np.linspace(0,2*np.pi,61); rr_,yy_=F_(t)@cr-.004,F_(t)@cy+.004; Q_=np.c_[np.sin(t)*rr_+x0,yy_,np.cos(t)*rr_]; s.add(part('beretrim',sweep(Q_,ring(8),.0125,.0085,np.c_[np.sin(t),0*t,np.cos(t)]),lambda q:(hx('7a99ea')*(1+.06*(noise(q.P,300)-.5))[:,None],.88),s.r.rigid('Head'),dens=.6,ao=.5)); print('  帽檐',rr_.round(3)[::10],yy_.round(3)[::10],flush=True)
    for P_ in([(-.100,1.140,.060),(-.112,1.09,.074),(-.120,1.03,.083),(-.126,.965,.096),(-.120,.915,.096),(-.108,.86,.112),(-.112,.80,.124),(-.098,.745,.130),(-.103,.70,.128)],[(.096,1.150,.064),(.106,1.09,.078),(.111,1.03,.088),(.106,.965,.102),(.096,.915,.103),(.092,.86,.116),(.101,.80,.126),(.092,.745,.132),(.098,.705,.128)]): # 胸前各一缕，接住原来的鬓发
        H.lock(None,None,None,.026,.017,n=26,P=P_,N=[(np.sign(P_[0][0])*.5,0,.85)]*26,root=.12,tip=1.)
    hp=H.part('2c1b13',W=hw_,tipc='573524',dens=.62,rough=.60,groove=.8); hp['v']=hp['v']; s.add(hp); return s
ALL['beibei']=beibei
