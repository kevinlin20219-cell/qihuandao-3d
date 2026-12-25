# 整件重做的帽衫（保留原来的款式和颜色）：一张干净的衣身 + 一张带褶的帽兜面，不在旧网格上贴补
from fixes import *; from cloth import Body, weave
SOFT=dict()
def wb(s): return s.r.body(side=1.,soft=SOFT.get(s.id,1.))
def ring_mesh(G,close,out):
    "行=从里到外的剖面，列=绕一圈；out(中点)→应该朝外的方向，用来判断正反"
    v,nv,f,st=grid_mesh(np.asarray(G),close)
    if np.einsum('ij,ij->i',nv,out(v)).mean()<0: f=f[:,::-1].copy(); nv=-nv
    return v,nv,f,st
def hoodie(s,col,sec,slv,hood,hem,cuffx,cut=None,tee=None,pocket=None,seed=3,tri=3200,h=.0042,rough=.88,folds=1.,sr=.044,cufft=None,W=None,box=None,slvc=None,lines=(),teew=None):
    """衣身 sec=[(y,半宽,半厚,中心z[,方度])]，袖子 slv=[(x,半高,半厚)]；hood=[(离正前方角度, 帽口半径, 帽口高, 外鼓, 鼓的位置往下多少, 底边半径, 底边高)]；
    hem=下摆罗纹上沿高；cuffx=袖口罗纹起点；cut=前襟开口多边形；tee=(颜色, 缩进)；pocket=[(x,y)...] 袋鼠口袋右半边轮廓"""
    b=Body(s.r); x0=s.x0; O=np.array([x0,0,0]); W=W or wb(s); nz=s.r.j['Neck'][2]; c0=np.asarray(hx(col) if isinstance(col,str) else col,float); dkc=c0*[.62,.66,.66]
    g=b.top(sec,slv,k=.034); b.sleeve_folds(g,.135,cuffx-.012,.0030*folds,6,seed,sr)
    ys=[q[0] for q in sec]; yl,yh=min(ys),max(ys); L=lambda y,k:np.interp(y,ys,[q[k] for q in sec]); fz=lambda x,y:L(y,3)+L(y,2)*np.sqrt(max(0,1-(abs(x)/L(y,1))**2.3)); yy=lambda t:hem+(yh-hem)*t
    b.body_folds(g,[[(.100,yy(.62),.0),(.092,yy(.55),.09),(.066,yy(.50),fz(.066,yy(.5)))],[(.082,yy(.80),.08),(.090,yy(.70),.085),(.078,yy(.60),fz(.078,yy(.6)))],[(.110,yy(.20),.02),(.092,yy(.13),.09),(.060,yy(.10),fz(.06,yy(.1)))],[(.112,yy(.34),-.01),(.104,yy(.28),.07)]],.0021*folds)
    full=S(); full.o=list(g.o)
    if pocket: # 袋鼠口袋：衣身整体外扩一层，只留口袋形状
        pk=np.array(pocket,float); two=pk[:,0].min()>1e-6; pl=pk if two else np.vstack([pk,np.c_[-pk[::-1,0],pk[::-1,1]]]); g.push(); [g.o.append(o) for o in b_only(b,sec).o]; g.off(.0052); g.ext(pl,.10,.004,k=.002,comb=2,c=(0,0,.17),**(dict(m=1) if two else {})); g.pop(k=.0012); full=S(); full.o=list(g.o)
    if cut is not None: g.ext(np.array(cut,float),.145,.004,k=.005,comb=1,c=(0,0,.152))
    ax_h,ay_h=b.sh[2],b.sh[1]; ct=np.asarray(hx(cufft) if cufft else c0*.97,float)
    def pf(q):
        P=q.P-O; ax=np.abs(P[:,0]); y=P[:,1]; r=tone(q,c0,.05); ct_=ct
        if slvc: sc_=np.asarray(hx(slvc[0])); r=mixc(r,tone(q,sc_,.04),ss(slvc[1]-.0006,slvc[1]+.0006,ax)); r=mixc(r,dkc,.6*ss(.0020,.0004,np.abs(ax-slvc[1]))); ct_=np.where((ax>.2)[:,None],sc_*.97,ct)
        rib=np.maximum(ss(hem+.0008,hem-.0008,y)*(ax<.16),ss(cuffx-.0008,cuffx+.0008,ax)); r=mixc(r,ct_,rib); d=np.where(ax>.2,np.abs(ax-cuffx),np.abs(y-hem)); r=mixc(r,np.where((ax>.2)[:,None],ct_*.72,dkc) if slvc else dkc,.55*ss(.0018,.0004,d)*((ax>.2)|(ax<.16)))
        if pocket: # 口袋明线
            e=edge_d(np.c_[ax,y] if two else P[:,:2],pl); f=(P[:,2]>.05)&(ax<.13); r=mixc(r,dkc,f*.42*ss(.0012,.0004,np.abs(e+.0050))*(np.sin((P[:,0]+P[:,1])*1500)>-.3)); r=mixc(r,dkc,f*.50*ss(.0016,.0003,np.abs(e)))
        for (a_,b_,lw,lc) in lines:
            a_,b_=np.array(a_,float),np.array(b_,float); pp=np.c_[ax,y]; t_=np.clip(((pp-a_)@(b_-a_))/((b_-a_)@(b_-a_)),0,1); r=mixc(r,dkc if lc is None else hx(lc),(P[:,2]>.04)*.9*ss(lw*.5+.0006,lw*.5-.0004,np.linalg.norm(pp-a_-t_[:,None]*(b_-a_),axis=1)))
        return r,rough
    def bf(q):
        P=q.P-O; ax=np.abs(P[:,0]); rib=((P[:,1]<hem)&(ax<.16))|(ax>cuffx); a=np.where(ax>.2,np.arctan2(P[:,1]-ay_h,P[:,2]-ax_h)*15,np.arctan2(P[:,0],P[:,2]-.04)*44); return np.where(rib,np.sin(a)*.0007,weave(q.P,1.2))
    xm=max(q[0] for q in slv)+.012; bx=box or ((-xm,yl-.012,-.09),(xm,max(yh,b.sh[1]+.062)+.012,.19)); m=g.mesh(*bx,h,tri=tri); s.add(part('coat',((m[0]+O).astype(np.float32),m[1],m[2]),pf,W,dens=.95,bump=bf,ao=.30))
    if tee: # 里面的 T 恤
        tc,ins,low=(*tee,None)[:3]; tw=teew or (max(abs(a_) for a_,_ in cut)+.034 if cut else .1); tc=np.asarray(hx(tc)); rows=[(y,0,cz,rx,rz,2.3) for y,rx,rz,cz in low] if low else [(yl+.006,0,L(yl+.006,3),min(L(yl+.006,1)-ins-.004,.098),L(yl+.006,2)-ins,2.3),(hem+.004,0,L(hem,3),min(L(hem-.002,1)-ins-.004,.099),L(hem-.002,2)-ins,2.3)]; d=S(); d.loft(rows+[(y,0,cz,min(rx-ins-.003,tw),rz-ins,2.3) for y,rx,rz,cz,*_ in sec if y>hem+.03],cap=.010); yl=min(yl,rows[0][0]); lw_=low[1][0] if low else -9; m=d.mesh((-.16,yl-.01,-.08),(.16,yh+.02,.18),.0048,tri=900); s.add(part('tee',((m[0]+O).astype(np.float32),m[1],m[2]),lambda q:(mixc(tone(q,tc,.02),tc*.80,.5*ss(.0016,.0004,np.abs(q.P[:,1]-lw_))),.88),W,dens=.9,bump=lambda q:np.where(q.P[:,1]<lw_,np.sin(np.arctan2(q.P[:,0]-x0,q.P[:,2]-.04)*46)*.0006,weave(q.P)),ao=.35)); s.tee=d
    if hood: hoodpart(s,hood,c0,dkc,W,cut is not None,rough,seed)
    s.coat=full; s.coatcut=g; return full
def b_only(b,sec):
    g=S(); g.loft([(y,0,cz,rx,rz,(e[0] if e else 2.3)) for y,rx,rz,cz,*e in sec],cap=.012); return g
def edge_d(p,pl):
    "点到多边形边的有符号距离（里负外正）"
    d=np.full(len(p),9.); ins=np.zeros(len(p),bool); n=len(pl)
    for i in range(n):
        a,b_=pl[i],pl[(i+1)%n]; e=b_-a; w=p-a; t=np.clip((w@e)/max(e@e,1e-12),0,1); d=np.minimum(d,np.linalg.norm(w-t[:,None]*e,axis=1)); c=((a[1]>p[:,1])!=(b_[1]>p[:,1])); x=(b_[0]-a[0])*(p[:,1]-a[1])/np.where(abs(b_[1]-a[1])<1e-9,1e-9,b_[1]-a[1])+a[0]; ins^=c&(p[:,0]<x)
    return np.where(ins,-d,d)
def hoodpart(s,prof,c0,dkc,W,open_,rough,seed,m=20,n=76):
    "放下来的帽兜：一整张面。里壁→帽口卷边→外面鼓出来→塞进肩膀；沿圈有几道斜褶"
    nz=s.r.j['Neck'][2]; p=np.asarray(prof,float); a0=p[0,0]; a=np.linspace(a0,360-a0,n) if open_ else np.arange(n)/n*360.; aa=np.minimum(a,360-a); I=lambda k:np.interp(aa,p[:,0],p[:,k]); sm=lambda v:(np.convolve(np.r_[v[-3:],v,v[:3]],np.ones(7)/7,'valid') if not open_ else np.convolve(np.pad(v,3,'reflect',reflect_type='odd'),np.ones(7)/7,'valid')); rr,ry,bu,hh,br,by=[sm(I(k)) for k in range(1,7)]
    if not open_: ry=ry-.0065*np.exp(-(aa/9.)**2) # 正前方左右帽边交叠出的小 V
    rn=np.random.default_rng(seed); q=np.radians(a); G=[]
    for j in range(n):
        R0,Y0,B,H,Rb,Yb=rr[j],ry[j],bu[j],hh[j],br[j],by[j]; C=np.array([(min(R0-.016,.060),Yb-.012),(R0-.0135,Y0-.030),(R0-.0075,Y0-.0085),(R0-.001,Y0),(R0+.0055,Y0-.0045),(R0+B*(.62-.10*ss(110,160,aa[j])),Y0-H*.52),(R0+B,Y0-H),(R0+B*.72,(Y0-H)*.45+Yb*.55),(Rb+.004,Yb),(Rb-.010,Yb-.014)]); Q=cat(np.c_[C,0*C[:,0]],m)[:,:2]; t=np.linspace(0,1,m); w=np.exp(-((t-.60)/.17)**2)+.55*np.exp(-((t-.22)/.10)**2)
        f=0.
        for k_,(fr,ph,sl,am) in enumerate(((5.,.6,2.2,.0021),(8.,2.1,-3.1,.0013),(3.,4.0,1.3,.0020))): f=f+1.7*am*np.sin(q[j]*fr+ph+sl*t*2.2)
        bk=ss(105,150,aa[j]); f=f+bk*.0038*np.sin((t-.42)*2*np.pi*2.1)
        f*=w*min(1,B/.018)*(1. if not open_ else ss(a0,a0+22,aa[j])); r=Q[:,0]+f; G.append(np.c_[np.sin(q[j])*r,Q[:,1]+f*.35,nz+np.cos(q[j])*r])
    G=np.array(G).transpose(1,0,2)
    if open_: # 两头收进拉链口
        for e,sg in((0,1),(-1,-1)): c=G[:,e].mean(0); G[:,e]=c+(G[:,e]-c)*.55; G[:,sg*1 if e==0 else -2]=c*.12+G[:,1 if e==0 else -2]*.88
    v,nv,f,st=ring_mesh(G,not open_,lambda V_:V_*[1,0,1]-[0,0,nz]); ok=np.repeat(np.linspace(0,1,m),n)
    outw=np.einsum('ij,ij->i',nv,unit(v*[1,0,1]-[0,0,nz])); 
    if outw[ok>.55].mean()<0: f=f[:,::-1].copy(); nv=-nv
    tr=3/9.
    def pf(q_):
        t=q_.st[:,0]; r=tone(q_,c0,.05); r=r*np.where(t<tr-.02,.86,1.)[:,None]; r=mixc(r,dkc,.60*ss(.010,.004,np.abs(t-.452))); r=mixc(r,dkc,.35*ss(.02,.0,t))
        a_=np.degrees(np.arctan2(q_.P[:,0]-s.x0,q_.P[:,2]-nz)); r=mixc(r,dkc,.55*(np.abs(a_)>150)*ss(.0016,.0005,np.abs(q_.P[:,0]-s.x0))*(t>.36)); return r,rough # 后中缝
    ytop=np.interp(180,p[:,0],p[:,2]); yb=p[:,6].mean(); Wh=s.r.mix(lambda P:dict(Spine2=.80+0*P[:,0],Neck=.20+0*P[:,0])); Wm=blendW(s,lambda Q:ss(yb+.004,yb+.034,Q[:,1]))(W,Wh)
    s.add(part('hood',((v+[s.x0,0,0]).astype(np.float32),nv,f,st),pf,Wm,dens=1.,bump=lambda q_:weave(q_.P,1.2),ao=.45,cast=True))
def front(s,g):
    "正面投影到一个形状上：返回 f(X,Y,h)→(点,法线)，给拉链、图案、抽绳用"
    def f(X,Y,h=0.):
        X=np.asarray(X,float); Y=np.asarray(Y,float); P=np.c_[X-s.x0,Y,np.full(len(X),.24)].astype(np.float32)
        for _ in range(90): P[:,2]-=np.clip(g.d(P)*.8,-.004,.03)
        _,N=g.fit(P.copy(),0); N=unit(N); return P+[s.x0,0,0]+N*np.broadcast_to(h,X.shape)[:,None],N
    return f
def onto(s,name,W):
    '权重取最近那件衣服表面上的点：贴在上面的零件和衣服一起变形'
    v=np.concatenate([p['v'] for p in s.extra if p['name']==name]); T=cKDTree(v); I,A=W(v)
    def f(Q):
        Q=np.asarray(Q,float); d,q=T.query(Q,k=10); w=1/(d+.004)**2; D=np.zeros((len(Q),len(s.r.names)))
        for a in range(10):
            for b in range(I.shape[1]): np.add.at(D,(np.arange(len(Q)),I[q[:,a],b]),A[q[:,a],b]*w[:,a])
        return s.r.top(D)
    return f
def straps_new(s,path,w,col,dark,buck=(.36,),hug=.0060,**k):
    "新衣服上的背包带：直接贴着新衣身走，权重和衣服同一套，动起来不会互相咬"
    straps(s,path,w,col,dark,np.zeros(len(s.cen),bool),buck=buck,floor=s.coat,W=onto(s,'coat',wb(s)),drop=0.,hug=hug,sink=(.016,.013,.009,.005,.002),**k)
def oudi2():
    s=Fix('oudi'); s.opt['spread']=5; x0=s.x0; nz=s.r.j['Neck'][2]; P=s.cen; c=s.col; X=P[:,0]-x0; ax_=lambda P:np.abs(P[:,0]-x0); grn=lambda c:(c[...,1]>c[...,0]*1.15)&(c[...,1]>c[...,2]*1.3)
    # 头发（和之前一样）：额前碎片、耳后串色、后脑翻面补齐
    s.eyekill(2.0,.03); dz_=P[:,2]-s.f.at(P[:,0],P[:,1],s.f.Zs); s.kill((np.abs(dz_)<.0045)&(s.lab!=CLO)&(np.abs(X)<.074)&(P[:,1]>1.030)&(P[:,1]<1.084)&(P[:,2]>.095)); s.kill((s.lab==SKN)&(P[:,1]>1.034)&(P[:,1]<1.078)&(P[:,2]>.105)&(P[:,0]>-.012)&(P[:,0]<.062)); s.kill((s.lab==HAIR)&(P[:,2]>.10)&(P[:,1]>1.030)&(P[:,1]<1.067)&(P[:,0]>.056)&(P[:,0]<.068)&(s.fn[:,0]<-.2)); s.kill((s.lab==HAIR)&(P[:,2]>.10)&(P[:,2]<.1285)&(P[:,1]>1.034)&(P[:,1]<1.056)&(P[:,0]>-.040)&(P[:,0]<-.018))
    s.kill((s.lab==HAIR)&(P[:,2]>.108)&(P[:,1]<1.106)&(P[:,1]>1.025)&(P[:,0]<.0405)&(P[:,0]>np.interp(P[:,1],[1.03,1.045,1.06,1.08,1.10],[-.004,-.001,.003,.009,.017]))); r_,A_=s.comps(s.lab==HAIR); s.kill((r_>=0)&(A_[np.maximum(r_,0)]<1.3e-3)&(P[:,1]>1.02)&(P[:,1]<1.085)&(P[:,2]>.05))
    s.kill((P[:,1]>.866)&(P[:,1]<.95)&(X>.05)&(X<.15)&(P[:,2]>-.06)&(P[:,2]<.06)&(s.lab!=SKN)&(~ishair(c)|(c[:,1]>c[:,0]*.80)|(c[:,2]>c[:,0]*.55))); s.kill((s.lab!=SKN)&(~ishair(c))&(P[:,1]>.879)&((sat(c)>.22)|(luma(c)>.5)|(c[:,2]>c[:,0]*.98)|(c[:,1]>c[:,0]*1.02)))
    s.kill((P[:,1]>.866)&(s.rr<.072)&(s.lab!=SKN)&(s.lab!=HAIR)&(P[:,2]<.05)); r_,A_=s.comps(s.lab==HAIR); s.lab[(r_>=0)&(A_[r_]<4e-4)&(P[:,1]<.905)]=CLO
    hn_=(s.lab!=SKN)&s.keep&~grn(c)&(P[:,1]>.845)&(P[:,1]<.955)&(P[:,2]<.004)&(s.rr>.02); gm_=(s.lab==HAIR)&s.keep&(P[:,1]>.845)&(P[:,1]<.990)&(P[:,2]<.004)&(s.rr>.02)&(X<-.010); r_,A_=s.comps(gm_); s.mirror(gm_&(A_[np.maximum(r_,0)]>6e-4)&((P[:,1]<.945)|((s.fn[:,[0,2]]*np.c_[X,P[:,2]+.015]).sum(1)>-.012))&((P[:,1]<.957)|(s.rr<np.percentile(s.rr[gm_&(P[:,1]<.957)&(P[:,1]>.94)],97))),hn_&(X>=.010),name='hairmir')
    k_=S(); k_.ell((0,.955,-.026),(.080,.066,.052)); fil(s,k_,(-.09,.87,-.09),(.09,1.03,.04),.005,300,lambda q:(np.tile(np.array(s.hairm)*.62,(len(q.P),1)),.9),s.r.rigid('Head'),name='nape',ao=.3)
    # 上身旧网格整个拆掉，只留背包
    bag=(P[:,2]<-.042)&~grn(c)&(np.abs(X)<.21)&(P[:,1]>.49)&(P[:,1]<.862)&(s.lab!=HAIR)&(c[:,0]>c[:,2]*1.05); s.kill((s.lab!=SKN)&(s.lab!=HAIR)&(P[:,1]>.5335)&(P[:,1]<.95)&~bag); s.kill((s.lab!=HAIR)&grn(c)&(P[:,1]>.505)&(P[:,1]<.95)); s.kill((s.lab==SKN)&(P[:,1]<.836)&(np.abs(X)<.2)); s.kill((s.lab==HAIR)&(P[:,1]<.862))
    hk_=(s.lab!=SKN)&s.keep&(X>.030)&(P[:,1]>.86)&(P[:,1]<.965)&(P[:,2]>-.075)&(P[:,2]<.03)&(s.rr>.045)&~grn(c); r_,A_=s.comps(hk_); s.kill((r_>=0)&(A_[np.maximum(r_,0)]<1.1e-3)&(P[:,1]<.945)); s.crumbs(A=2.5e-4)
    ih_=ishair(c)&(P[:,1]>.862); s.lab[ih_&(s.lab==CLO)]=HAIR; s.cheeks(); s.snap(); s.refill(lambda P,N,c,L:ih_[s.o.texel(0)[3]]&((c[:,1]>c[:,0]*.80)|(c[:,2]>c[:,0]*.70)),lambda P,N,c,L:(L==HAIR)&ishair(c)&(P[:,1]>.86),h=.012,flat=False); s.matte(); s.smooth_skin()
    addlocks(s,[([(.026,1.128,.096),(.024,1.103,.134),(.014,1.075,.147),(.001,1.053,.148)],.0165,.0095,(.25,.25,1)),([(.034,1.126,.094),(.034,1.098,.131),(.030,1.069,.141),(.018,1.041,.143)],.0125,.0080,(.45,.2,1))],name='banglock',rough=.55)
    g=S(); g.cone((0,.80,nz),(0,.895,nz+.004),.0340,.0355); fil(s,g,(-.07,.80,-.06),(.07,.91,.09),.004,420,lambda q:(s.f.skinm*np.array([.97,.95,.94])*np.ones((len(q.P),1)),.62),s.r.mix(lambda P:dict(Neck=.6+0*P[:,0],Spine2=.4*ss(.86,.82,P[:,1])+1e-3,Head=.6*ss(.85,.90,P[:,1]))),mat='skin',ao=.3); pk=S(); pk.ell((0,.8845,.056),(.043,.0095,.048)); fil(s,pk,(-.06,.86,-.01),(.06,.90,.12),.004,200,lambda q:(np.tile(s.f.skinm*np.array([.945,.90,.885]),(len(q.P),1)),.62),s.r.rigid('Head'),mat='skin',name='chinplug',ao=.2)
    s.paint(lambda P,N,c:(((s.lab[s.o.texel(0)[3]]==SKN)&(P[:,1]>.80)&(P[:,1]<.884)&(s.rad(P)[0]<.088)&(N[:,1]<.35))*ss(.884,.866,P[:,1]),np.tile(s.f.skinm*[.965,.935,.92],(len(c),1))))
    s.refill(lambda P,N,c,L:(P[:,1]>.36)&(P[:,1]<.5335)&(ax_(P)<.2)&(L==CLO)&(grn(c)|(luma(c)>.55)),lambda P,N,c,L:(P[:,1]>.36)&(P[:,1]<.52)&(c[:,0]>c[:,2]*1.7)&(luma(c)<.45),h=.012,flat=False)
    s.refill(lambda P,N,c,L:(ax_(P)>.30)&(P[:,1]>.7)&(L==SKN)&(grn(c)|(c[:,1]>c[:,0]*.80)),lambda P,N,c,L:isskin(c)&(ax_(P)>.34)&(c[:,1]<c[:,0]*.76),h=.012,flat=False)
    relight(s,lambda P,N,c,L:(L==CLO)&(P[:,2]<-.040)&(ax_(P)<.21)&(P[:,1]>.49)&(P[:,1]<.865),lambda P:np.tile(hx('7c4d28'),(len(P),1)),h=.009,lo=.5,knee=.94)
    s.kill((P[:,1]>.49)&(P[:,1]<.5335)&(s.lab==CLO)&(c[:,0]>.55)&(c[:,2]<c[:,0]*.5)&(P[:,2]>.05)); s.kill((P[:,1]>.503)&(s.lab==CLO)&(P[:,2]>.1195)); bi=S(); bi.loft([(.520,0,-.080,.108,.036,3.0),(.60,0,-.078,.120,.036,3.2),(.70,0,-.074,.110,.032,3.0),(.755,0,-.070,.080,.028,2.6),(.785,0,-.066,.056,.020,2.4)],cap=.012); fil(s,bi,(-.13,.49,-.16),(.13,.85,-.02),.007,420,lambda q:(tone(q,hx('74482a'),.05),.9),s.r.rigid('Spine2'),name='bagin',ao=.3)
    # 新上衣
    sec=[(.518,.117,.086,.039),(.545,.120,.089,.040),(.553,.130,.097,.041),(.600,.131,.097,.041),(.660,.123,.091,.039),(.720,.115,.086,.037),(.770,.110,.078,.033),(.803,.093,.060,.028),(.820,.066,.044,.023),(.832,.046,.036,.021)]
    slv=[(.055,.043,.043),(.115,.050,.049),(.165,.046,.047),(.220,.044,.045),(.270,.046,.046),(.296,.044,.044),(.3005,.0375,.038),(.322,.0365,.037),(.326,.0280,.0285)]
    cut=[(-.030,.90),(.030,.90),(.036,.80),(.041,.72),(.050,.62),(.062,.50),(-.062,.50),(-.050,.62),(-.041,.72),(-.036,.80)]
    hd=[(23,.0900,.8070,.0060,.0060,.0930,.7900),(33,.0865,.8230,.0140,.0150,.0950,.7960),(52,.0840,.8430,.0200,.0220,.0980,.8030),(80,.0830,.8570,.0230,.0250,.0980,.8080),(110,.0880,.8670,.0210,.0290,.0960,.8060),(145,.0950,.8745,.0190,.0380,.0930,.7960),(180,.0990,.8795,.0240,.0640,.0900,.7740)]
    hoodie(s,'2f9e26',sec,slv,hd,.548,.300,cut=cut,tee=('f6f6f3',.0085),seed=4); tuck(s,.520,.56,gap=.012)
    ed=lambda y:np.interp(y,[.50,.62,.72,.80,.90],[.062,.050,.041,.036,.030]); s.over=front(s,s.coat); s.overW=onto(s,'coat',wb(s))
    for sg in(1,-1): s.ribbon([(x0+sg*(ed(y)+.0035),y) for y in(.800,.75,.68,.60,.521)],.0115,.0030,zipper('f2b13a',60),dens=1.1)
    s.over=front(s,s.tee); s.decal(ball,circle,x0,.708,.0315,lift=.0036); s.over=None
    s.collar(.836,.858,'fafaf6',r=.0465,h=.014,th=.0058)
    straps_new(s,[(41,.820),(40,.804),(39.5,.782),(41,.752),(44,.728),(50,.702),(61,.678),(77,.656),(95,.638),(114,.622)],.039,'8a5a34','4a3020')
    return s
def tuck(s,yl,yh,gap=.006,sel=None):
    "裤腰往衣服里收：旧网格上高于 yl 的顶点压到新衣身里面，不从下摆顶出来"
    m=s.keep&(s.cen[:,1]>yl-.02)&(s.cen[:,1]<yh)&(np.abs(s.cen[:,0]-s.x0)<.18)&(s.cen[:,2]>-.06)&(s.lab==CLO); m=m if sel is None else m&sel; vs=np.unique(s.o.F[m]); v=s.P[vs]; q,n=s.coat.fit((v-[s.x0,0,0]).astype(np.float32),0); d=s.coat.d((v-[s.x0,0,0]).astype(np.float32)); w=ss(yl-.012,yl+.004,v[:,1]); s.P[vs]=v-unit(n*[1,.0,1])*(np.maximum(d+gap,0)*w)[:,None]; s.o.P=s.P
def neckcone(s,y0,y1,r,dz=.004):
    "脖子里面一根干净的柱子，盖住旧脖子拆掉后的缺口"
    nz=s.r.j['Neck'][2]; g=S(); g.cone((0,y0,nz),(0,y1,nz+dz),r,r*1.03); fil(s,g,(-.08,y0,-.08),(.08,y1,.10),.004,300,lambda q:(np.tile(s.f.skinm*np.array([.97,.95,.94]),(len(q.P),1)),.62),s.r.mix(lambda P:dict(Neck=.6+0*P[:,0],Spine2=.4*ss(s.chin-.02,s.chin-.06,P[:,1])+1e-3,Head=.6*ss(s.chin-.02,s.chin+.03,P[:,1]))),mat='skin',name='neckin2',ao=.3)
def undress(s,names,mask):
    "把补在旧衣服上的零件和旧衣服整个拿掉"
    s.extra=[p for p in s.extra if p['name'] not in names]; s.kill(mask); s.over=None
PATCH=('zip','lining','cowl','shoulder','teedome','strap2','buckle','cord','decal','over','panel','plug2','cuffin','side','plug','hoodgap','waist','ribbon','yoke','strap')
def cords(s,P,col,tip,ty,w=.0076):
    for sg in(-1,1): s.ribbon([(s.x0+sg*a,b) for a,b in P],w,.0046,lambda q:(np.where((q.P[:,1]<ty)[:,None],hx(tip),hx(col)*(1-.07*(np.sin(q.P[:,1]*2400+q.P[:,0]*1800)>0))[:,None]),.8),dens=1.2,name='cord',lift=.0012)
def jiashuo2():
    s=jiashuo(); x0=s.x0; P=s.cen; X=P[:,0]-x0; c=s.col; beige=(c[:,2]>c[:,0]*.45)&(c[:,0]>.4)&(P[:,1]<.440); undress(s,PATCH+('collar',),((s.lab!=SKN)&(s.lab!=HAIR)&(P[:,1]>.388)&(P[:,1]<.76)&~beige)|((c[:,0]>.6)&(c[:,2]<c[:,0]*.36)&(P[:,1]>.335)&(P[:,1]<.80))|((P[:,1]>.60)&(P[:,1]<.735)&(P[:,2]<.02)&(np.hypot(X,P[:,2]-.027)<.13)&((luma(c)>.78)|((c[:,1]>c[:,0]*.80)&(sat(c)>.4))))|((s.lab==SKN)&((P[:,1]<.668)|((P[:,1]<.754)&(P[:,2]<.012)&(P[:,1]>.6)&(s.rr<.078)))&(np.abs(X)<.2))); cc=s.o.fcol(); s.kill((cc[:,0]>.55)&(cc[:,2]<cc[:,0]*.42)&(P[:,1]>.60)&(P[:,1]<.80)&(s.rr<.14)); neckcone(s,.650,.750,.0455)
    pc_=np.median(c[beige&(P[:,1]>.33)],0); p2=S(); p2.loft([(.345,0,.038,.094,.062),(.385,0,.040,.113,.079),(.42,0,.042,.110,.080)],cap=.012); fil(s,p2,(-.12,.33,-.05),(.12,.45,.14),.006,320,lambda q:(pc_*(1+.08*(noise(q.P,300)-.5))[:,None],.9),s.nearW(beige,all_=True),name='waistin',ao=.15)
    sec=[(.390,.124,.090,.045),(.419,.124,.093,.046),(.427,.131,.102,.049),(.470,.129,.103,.049),(.520,.121,.097,.048),(.570,.113,.089,.045),(.612,.104,.078,.040),(.645,.090,.060,.034),(.661,.064,.044,.029),(.672,.046,.036,.027)]
    slv=[(.050,.042,.042),(.110,.048,.047),(.160,.045,.045),(.212,.044,.044),(.264,.046,.046),(.302,.043,.043),(.3065,.0360,.0365),(.3290,.0350,.0355),(.3330,.0265,.0270)]
    hd=[(0,.0790,.6430,.0120,.0140,.0930,.6240),(18,.0810,.6490,.0160,.0170,.0960,.6270),(36,.0830,.6610,.0200,.0210,.0980,.6320),(55,.0840,.6730,.0220,.0230,.1000,.6370),(80,.0850,.6850,.0240,.0260,.1010,.6410),(110,.0900,.6950,.0210,.0290,.0990,.6400),(145,.0970,.7030,.0190,.0380,.0950,.6280),(180,.1010,.7075,.0240,.0640,.0900,.6060)]
    hoodie(s,(.930,.725,.155),sec,slv,hd,.4225,.304,pocket=[(0,.508),(.058,.508),(.094,.462),(.094,.434),(0,.434)],seed=6,sr=.043); tuck(s,.392,.45)
    s.over=front(s,s.coat); s.overW=onto(s,'coat',wb(s)); T1=s.o.texel(0)[3]; s.paint(lambda P,N,c:(ss(.372,.390,P[:,1])*(P[:,1]<.45)*(np.abs(P[:,0]-x0)<.15)*beige[T1],c*.62)); s.decal(bear('8f4f24'),bearshape,x0,.560,.039,lift=.0036); cords(s,[(.0325,.640),(.0340,.618),(.0355,.584)],'fff6e0','b9782a',.5915); s.over=None
    straps_new(s,[(43,.645),(41.5,.633),(40.5,.618),(42,.600),(45,.580),(51,.555),(62,.531),(77,.511),(95,.494),(114,.480)],.038,'34407e','1d2450'); s.collar(.669,.694,'f7f4ee',r=.0525,h=.015,th=.0056); return s
def youyou2():
    s=youyou(); x0=s.x0; P=s.cen; X=P[:,0]-x0; c=s.col; red=(c[:,0]>.42)&(c[:,1]<c[:,0]*.42)&(c[:,2]<c[:,0]*.42); jean=(c[:,2]>c[:,0]*1.0)&(P[:,1]<.56); bag=(P[:,2]<-.022)&~red&(np.abs(X)<.19)&(P[:,1]<.862)&~jean
    undress(s,PATCH,((s.lab!=SKN)&(s.lab!=HAIR)&(P[:,1]>.497)&(P[:,1]<.90)&~bag&~jean)|(red&(P[:,1]>.40)&(P[:,1]<.95)&(s.lab!=HAIR)&(s.lab!=SKN))|((s.lab==SKN)&(P[:,1]<.832)&(np.abs(X)<.2))); s.crumbs(A=2.5e-4)
    jc=np.median(c[jean&(P[:,1]>.42)&(luma(c)<.62)],0); pl=S(); pl.loft([(.470,0,.020,.108,.055),(.500,0,.026,.106,.066)],cap=.010); fil(s,pl,(-.14,.45,-.07),(.14,.56,.13),.006,420,lambda q:(jc*(1+.16*(noise(q.P,520)-.5))[:,None],.9),s.nearW(jean,all_=True),name='waistin',ao=.15)
    bi=S(); bi.loft([(.520,0,-.066,.100,.034,3.0),(.60,0,-.062,.110,.030,3.2),(.68,0,-.058,.096,.026,3.0),(.735,0,-.054,.070,.020,2.6)],cap=.012); fil(s,bi,(-.14,.49,-.13),(.14,.82,.0),.007,420,lambda q:(tone(q,hx('8a6426'),.05),.9),s.r.rigid('Spine2'),name='bagin',ao=.3)
    sec=[(.498,.131,.088,.035),(.528,.130,.091,.037),(.537,.137,.101,.041),(.585,.136,.102,.043),(.640,.126,.095,.041),(.700,.116,.087,.037),(.755,.109,.078,.033),(.798,.094,.061,.028),(.817,.066,.044,.024),(.829,.046,.036,.022)]
    slv=[(.050,.043,.043),(.110,.049,.048),(.160,.046,.046),(.215,.045,.045),(.268,.047,.047),(.299,.044,.044),(.3035,.0365,.0370),(.3265,.0355,.0360),(.3305,.0270,.0275)]
    hd=[(0,.0790,.8080,.0120,.0140,.0940,.7880),(18,.0810,.8145,.0160,.0170,.0970,.7920),(36,.0830,.8275,.0200,.0210,.0990,.7980),(55,.0845,.8405,.0220,.0230,.1010,.8040),(80,.0860,.8535,.0240,.0260,.1020,.8080),(110,.0910,.8645,.0210,.0290,.1000,.8070),(145,.0990,.8730,.0200,.0480,.0960,.7860),(180,.1030,.8775,.0250,.0760,.0910,.7620)]
    s.kill(bag&(P[:,1]>.836)); relight(s,lambda P_,N,c_,L:(L==CLO)&(P_[:,2]<-.024)&(np.abs(P_[:,0]-x0)<.19)&(P_[:,1]>.50)&(P_[:,1]<.86)&~((c_[:,2]>c_[:,0]*.9))&~((luma(c_)<.30)&(sat(c_)<.55)),lambda P_:np.tile(hx('a1762f'),(len(P_),1)),h=.010,lo=.5,knee=.94)
    hoodie(s,(.815,.185,.095),sec,slv,hd,.5325,.301,pocket=[(0,.632),(.062,.632),(.100,.580),(.100,.546),(0,.546)],seed=9); tuck(s,.500,.56,sel=jean)
    s.over=front(s,s.coat); s.overW=onto(s,'coat',wb(s)); s.decal(compass(),circle,x0,.720,.0215,lift=.0036); cords(s,[(.0320,.806),(.0335,.782),(.0350,.740)],'fff1d6','8a5a34',.7485); s.over=None
    straps_new(s,[(42,.815),(40.5,.801),(40,.783),(41.5,.760),(44.5,.735),(50,.710),(61,.686),(77,.664),(95,.646),(114,.630)],.039,'ab7c30','5a4030'); return s
def hprof(chin,rows):
    "帽兜剖面，高度都相对下巴写"
    return [(a,r,chin+y,b,h,rb,chin+yb) for a,r,y,b,h,rb,yb in rows]
HOPEN=[(110,.0905,-.0020,.0215,.0290,.0985,-.0610),(145,.0985,.0060,.0195,.0385,.0955,-.0710),(180,.1025,.0110,.0245,.0650,.0910,-.0920)]
def jiaxun2():
    s=jiaxun(); x0=s.x0; P=s.cen; X=P[:,0]-x0; c=s.col; pants=(luma(c)<.33)&(P[:,1]<.612)&(c[:,1]<c[:,0]*1.12); bag=(P[:,2]<-.050)&(np.abs(X)<.205)&(P[:,1]>.55)&((P[:,1]<.885)|((P[:,1]<.925)&(P[:,2]<-.098)))&~((luma(c)>.62)&(sat(c)<.24)); T0=s.o.texel(0)[3]
    undress(s,PATCH+('collar',),((s.lab!=SKN)&(s.lab!=HAIR)&(P[:,1]>.560)&(P[:,1]<1.06)&~bag&~pants)|((s.lab==HAIR)&(P[:,1]<1.045)&(P[:,1]>.6)&(c[:,1]>c[:,0]*1.05))|((s.lab==SKN)&(P[:,1]<.957)&(np.abs(X)<.372))); s.crumbs(A=2.5e-4)
    pc=np.median(c[pants],0); w=S(); w.loft([(.535,0,.030,.120,.078),(.575,0,.036,.122,.082),(.600,0,.040,.118,.082)],cap=.010); fil(s,w,(-.15,.51,-.07),(.15,.63,.15),.007,420,lambda q:(tone(q,pc,.05),.9),s.nearW(pants,all_=True),name='waistin',ao=.15)
    bi=S(); bi.loft([(.625,0,-.070,.120,.034,3.0),(.72,0,-.070,.136,.034,3.2),(.82,0,-.066,.122,.032,3.0),(.880,0,-.062,.088,.026,2.6)],cap=.012); fil(s,bi,(-.16,.59,-.13),(.16,.92,.0),.008,420,lambda q:(tone(q,hx('3a2c2e'),.05),.9),s.r.rigid('Spine2'),name='bagin',ao=.3)
    sec=[(.606,.138,.098,.046),(.622,.139,.100,.047),(.630,.147,.108,.048),(.690,.147,.108,.048),(.760,.141,.101,.045),(.830,.133,.092,.040),(.885,.125,.082,.034),(.922,.106,.064,.026),(.942,.074,.046,.019),(.955,.050,.037,.014)]
    slv=[(.072,.051,.050),(.135,.058,.057),(.190,.056,.057),(.250,.055,.056),(.310,.055,.054),(.352,.050,.049),(.357,.0425,.0420),(.384,.0405,.0400),(.389,.0310,.0310)]
    cut=[(-.037,1.02),(.037,1.02),(.041,.95),(.044,.86),(.054,.76),(.066,.66),(.073,.59),(-.073,.59),(-.066,.66),(-.054,.76),(-.044,.86),(-.041,.95)]
    hd=hprof(s.chin,[(22,.0920,-.0620,.0060,.0060,.0960,-.0800),(33,.0890,-.0450,.0145,.0155,.0990,-.0720),(52,.0860,-.0235,.0205,.0225,.1020,-.0640),(80,.0850,-.0060,.0235,.0255,.1030,-.0580),(110,.0900,.0050,.0220,.0300,.1010,-.0590),(145,.0980,.0140,.0200,.0400,.0980,-.0700),(180,.1020,.0190,.0250,.0660,.0930,-.0920)])
    hoodie(s,'466c38',sec,slv,hd,.6255,.3545,cut=cut,tee=('f5f1ea',.0095,[(.572,.131,.091,.045),(.598,.133,.093,.046),(.606,.129,.092,.046)]),seed=5,sr=.055,slvc=('efe6d8',.168),lines=[((.088,.742),(.112,.690),.0030,'2c2326')]); tuck(s,.574,.62,gap=.010,sel=pants)
    ed=lambda y:np.interp(y,[.59,.66,.76,.86,.95,1.02],[.073,.066,.054,.044,.041,.037]); s.over=front(s,s.coat); s.overW=onto(s,'coat',wb(s))
    for sg in(1,-1): s.ribbon([(x0+sg*(ed(y)+.0035),y) for y in(.930,.86,.76,.68,.611)],.0125,.0030,zipper('e2a531',70),dens=1.1)
    s.over=front(s,s.tee); s.overW=onto(s,'tee',wb(s)); s.decal(bear('a5632f',clover=True),bearshape,x0,.835,.031,lift=.0036); s.over=None
    s.collar(.962,.988,'f5f1ea',r=.0462,h=.015,th=.0056,W=s.r.mix(lambda P:dict(Neck=.6+0*P[:,0],Spine2=.4*ss(.99,.96,P[:,1])+1e-3)))
    straps_new(s,[(43,.926),(42,.913),(41.5,.894),(42,.866),(45,.836),(51,.806),(62,.777),(77,.750),(95,.728),(114,.710)],.042,'3f3034','d2952c'); return s
def paipai2():
    s=paipai(); x0=s.x0; P=s.cen; X=P[:,0]-x0; c=s.col; pink=(c[:,0]-c[:,1]>.2)&(c[:,2]>c[:,1]*.92); hairy=(c[:,0]>c[:,1]*1.85)&(luma(c)<.36)&~pink; pants=pink&(P[:,1]<.612); bag=(P[:,2]<-.034)&~pink&(np.abs(X)<.205)&(P[:,1]>.48)&((P[:,1]<.862)|((P[:,2]<-.078)&(np.abs(X)<.088)&(P[:,1]<.91)))&~((luma(c)>.66)&(sat(c)<.25))
    undress(s,tuple(q for q in PATCH if q!='cord')+('collar','pull','bagplug'),((s.lab!=SKN)&(s.lab!=HAIR)&(P[:,1]>.5935)&(P[:,1]<1.02)&(np.abs(X)<.42)&~bag&~hairy)|((s.lab==SKN)&(P[:,1]<.936)&(np.abs(X)<.372)&(P[:,1]>.7))|(pink&(P[:,1]>.614)&(s.lab!=HAIR))|((s.lab==HAIR)&~hairy&(P[:,1]>.86)&(P[:,1]<.985)&(s.rr<.135)&(s.cen[:,2]>-.03)&(luma(c)>.36))); neckcone(s,.895,.950,.0390); s.crumbs(A=2.5e-4)
    pc=np.median(c[pants&(P[:,1]>.45)],0)*[.86,.66,.74]; w=S(); w.loft([(.555,0,.030,.116,.080),(.590,0,.034,.118,.084),(.612,0,.038,.114,.082)],cap=.010); fil(s,w,(-.15,.53,-.07),(.15,.64,.15),.007,420,lambda q:(tone(q,pc,.05),.9),s.nearW(pants,all_=True),name='waistin',ao=.15)
    bi=S(); bi.loft([(.600,0,-.066,.110,.030,3.0),(.70,0,-.068,.136,.034,3.2),(.80,0,-.062,.128,.032,3.0),(.860,0,-.058,.090,.024,2.6)],cap=.012); fil(s,bi,(-.16,.57,-.13),(.16,.90,.0),.008,420,lambda q:(tone(q,np.median(c[bag&(luma(c)>.40)],0)*.96,.05),.9),s.r.rigid('Spine2'),name='bagin',ao=.3)
    sec=[(.612,.129,.093,.046),(.628,.131,.096,.047),(.636,.141,.103,.047),(.690,.143,.103,.046),(.750,.139,.099,.045),(.800,.135,.094,.043),(.850,.129,.085,.040),(.884,.113,.069,.036),(.903,.080,.050,.034),(.915,.054,.039,.034)]
    slv=[(.078,.048,.047),(.145,.055,.054),(.200,.054,.054),(.260,.053,.053),(.320,.054,.054),(.357,.050,.050),(.3615,.0430,.0430),(.3870,.0415,.0415),(.3920,.0310,.0310)]
    cut=[(-.034,.98),(.034,.98),(.037,.92),(.040,.86),(.044,.78),(.052,.70),(.065,.60),(-.065,.60),(-.052,.70),(-.044,.78),(-.040,.86),(-.037,.92)]
    hd=hprof(s.chin,[(22,.0930,-.0500,.0060,.0060,.0970,-.0660),(33,.0890,-.0360,.0145,.0155,.0990,-.0590),(52,.0850,-.0175,.0200,.0220,.1010,-.0520),(80,.0830,-.0020,.0225,.0250,.1010,-.0480),(110,.0870,.0070,.0210,.0290,.0990,-.0490),(145,.0940,.0150,.0190,.0380,.0960,-.0590),(180,.0970,.0190,.0235,.0600,.0910,-.0780)])
    hoodie(s,(.905,.480,.535),sec,slv,hd,.6315,.3590,cut=cut,tee=('f6f1e8',.0095,[(.590,.125,.089,.045),(.606,.127,.091,.046),(.612,.123,.089,.046)]),seed=7,sr=.053,pocket=[(.078,.722),(.124,.716),(.126,.655),(.080,.652)]); tuck(s,.592,.63,gap=.010,sel=pants)
    ed=lambda y:np.interp(y,[.60,.70,.78,.86,.92,.98],[.065,.052,.044,.040,.037,.034]); s.over=front(s,s.coat); s.overW=onto(s,'coat',wb(s))
    for sg in(1,-1): s.ribbon([(x0+sg*(ed(y)+.0028),y) for y in(.900,.85,.78,.70,.616)],.0100,.0028,zipper('f5c4cd',62,'fff8f2'),dens=1.1)
    s.over=None; s.collar(.922,.948,'f6f1e8',r=.0490,h=.015,th=.0056)
    straps_new(s,[(42,.908),(40.5,.892),(40.5,.868),(42,.842),(45,.815),(51,.786),(62,.757),(77,.732),(95,.712),(114,.696)],.041,'b18a5c','5a524c'); return s
def hanhan2():
    s=hanhan(); x0=s.x0; P=s.cen; X=P[:,0]-x0; c=s.col; pur=(c[:,2]>c[:,1]*1.5)&(c[:,0]>.4); pants=~pur&(P[:,1]<.752)&(P[:,2]>-.075); bag=(np.abs(X)<.215)&(P[:,1]>.66)&(P[:,1]<1.085)&(((P[:,2]<-.040)&~pur)|((P[:,2]<-.105)&(P[:,1]<1.0)))&((P[:,1]<1.005)|(P[:,2]<-.115))
    undress(s,PATCH+('collar','pull','zip'),((s.lab!=SKN)&(s.lab!=HAIR)&(P[:,1]>.660)&(P[:,1]<1.17)&~bag&~pants)|(pur&(P[:,1]>.66)&(P[:,1]<1.17)&~bag)|((s.lab==SKN)&(P[:,1]<1.088)&(np.abs(X)<.43)&(P[:,1]>.85))|((luma(c)>.6)&(sat(c)<.2)&(P[:,1]>.9)&(P[:,1]<1.125)&(np.abs(X)<.09))); neckcone(s,1.04,1.116,.0390); s.crumbs(A=2.5e-4)
    pc=np.median(c[pants&(P[:,1]>.62)&(P[:,1]<.70)&(P[:,2]>.05)&(luma(c)<.4)],0)*1.04; w=S(); w.loft([(.690,0,.036,.112,.080),(.700,0,.038,.116,.086),(.716,0,.042,.116,.088)],cap=.006); fil(s,w,(-.15,.67,-.07),(.15,.74,.15),.007,420,lambda q:(tone(q,pc,.05),.9),s.nearW(pants,all_=True),name='waistin',ao=.15)
    bi=S(); bi.loft([(.755,0,-.070,.116,.034,3.0),(.84,0,-.070,.142,.036,3.2),(.94,0,-.066,.140,.034,3.0),(1.000,0,-.060,.100,.026,2.6)],cap=.012); fil(s,bi,(-.17,.72,-.13),(.17,1.04,.0),.008,420,lambda q:(tone(q,hx('2f2e38'),.05),.9),s.r.rigid('Spine2'),name='bagin',ao=.3)
    relight(s,lambda P_,N,c_,L:(L==CLO)&(P_[:,2]<-.036)&(np.abs(P_[:,0]-x0)<.215)&(P_[:,1]>.66)&(P_[:,1]<1.09)&~((P_[:,1]>.742)&(P_[:,1]<.832)&(np.abs(P_[:,0]-x0)<.113)&(N[:,2]<-.35)),lambda P_:np.tile(hx('363540'),(len(P_),1)),h=.010,lo=.5,knee=.92)
    sec=[(.712,.128,.094,.048),(.742,.129,.097,.049),(.750,.138,.106,.051),(.800,.137,.106,.052),(.860,.130,.102,.051),(.920,.125,.098,.049),(.970,.120,.091,.045),(1.010,.109,.077,.038),(1.036,.080,.054,.030),(1.052,.054,.040,.024)]
    slv=[(.060,.049,.048),(.115,.056,.054),(.180,.054,.053),(.250,.053,.052),(.320,.054,.054),(.385,.052,.052),(.412,.048,.048),(.4165,.0400,.0405),(.4470,.0385,.0390),(.4520,.0290,.0290)]
    cut=[(-.066,1.14),(.066,1.14),(.050,1.066),(.0015,1.012),(-.0015,1.012),(-.050,1.066)]
    hd=hprof(s.chin,[(7,.1070,-.1060,.0050,.0050,.1080,-.1180),(17,.1050,-.0880,.0125,.0140,.1080,-.1080),(33,.0990,-.0600,.0190,.0210,.1080,-.0900),(54,.0940,-.0360,.0220,.0240,.1080,-.0740),(80,.0920,-.0175,.0240,.0270,.1080,-.0650),(110,.0970,-.0050,.0225,.0300,.1060,-.0660),(145,.1060,.0040,.0205,.0410,.1020,-.0780),(180,.1110,.0090,.0255,.0680,.0970,-.1010)])
    hoodie(s,(.660,.345,.800),sec,slv,hd,.7455,.4145,cut=cut,tee=('f3f1ee',.0095),teew=.068,seed=8,sr=.052,pocket=[(0,.866),(.068,.866),(.110,.812),(.110,.768),(0,.768)],lines=[((0,1.010),(0,.71),.0020,None)])
    tuck(s,.714,.775,gap=.008,sel=pants); s.over=front(s,s.coat); s.overW=onto(s,'coat',wb(s)); s.ribbon([(x0,1.006),(x0,.93),(x0,.82),(x0,.716)],.0115,.0028,zipper('a765c8',56,'eadcf4'),dens=1.2,name='zip')
    p_,n_=s.over(np.array([x0,x0]),np.array([.997,.978]),.0044); B_=S(); B_.box(p_[0]-[x0,0,0],(.0066,.0066,.0032),.0022).box(p_[1]-[x0,-.001,-.0012],(.0044,.0135,.0017),.0015); fil(s,B_,p_.min(0)-.02,p_.max(0)+.02,.0015,260,lambda q:(np.tile(hx('c9c6d2'),(len(q.P),1)),.42),s.overW,name='pull',dens=1.2,ao=.3)
    cords(s,[(.0455,1.022),(.0475,1.000),(.0495,.958)],'f2e6fa','5a5766',.968); s.over=None; s.collar(1.069,1.098,'f3f1ee',r=.0505,h=.015,th=.0056)
    straps_new(s,[(38.5,1.016),(38,1.003),(37.5,.982),(39,.950),(43,.915),(50,.882),(62,.852),(78,.828),(95,.808),(114,.792)],.045,'3f3e4a','25242c',hug=.0088); return s
ALL.update(oudi=oudi2,jiashuo=jiashuo2,youyou=youyou2,jiaxun=jiaxun2,paipai=paipai2,hanhan=hanhan2)
