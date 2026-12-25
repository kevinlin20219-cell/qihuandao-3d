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
def azr(s,P,dz=0.):
    nz=s.r.j['Neck'][2]+dz; X=P[:,0]-s.x0; Z=P[:,2]-nz; return np.degrees(np.arctan2(X,Z)),np.hypot(X,Z)
def graft_ear(s,dst,k,src='tangtuan',csrc=(.135,1.262,.0),box=(.112,1.200,1.314)):
    "整只耳朵换成别人那只完整的（同一画风），颜色对到自己的肤色。dst=(|x|,y,z) 新耳朵中心，k 缩放"
    q=Fix(src); q.cheeks(); q.snap(); q.smooth_skin(); P=q.cen; X=P[:,0]-q.x0; ok,Pt,_,T=q.o.texel(0); ct=q.o.im[0,'map'].reshape(-1,3)[ok]
    for sg in(-1,1):
        m=(q.lab==SKN)&q.keep&(X*sg>box[0])&(P[:,1]>box[1])&(P[:,1]<box[2]); vu,ix=np.unique(q.o.F[m],return_inverse=True); cs=np.array([sg*csrc[0]+q.x0,csrc[1],csrc[2]]); cd=np.array([sg*dst[0]+s.x0,dst[1],dst[2]]); v=(q.P[vu]-cs)*k+cd; e=m[T]&isskin(ct); pt=(Pt[e]-cs)*k+cd; cc=ct[e]; cc=np.clip(cc*(np.asarray(s.f.skinm)*[1.02,.965,.95]/np.median(cc,0)),0,1)
        def pf(Q,pt=pt,cc=cc): a,_=vavg(pt,cc,np.ones(len(pt)),Q.P,.0028,1.6); return a,.62
        s.add(part('ear'+'LR'[sg>0],(v.astype(np.float32),unit(q.N[vu]).astype(np.float32),ix.reshape(-1,3).astype(np.int32)),pf,s.r.rigid('Head'),mat='skin',dens=1.2,ao=.0))
def trimneck(s,names,r=.046,y0=-.05,y1=.05):
    "里衬、帽兜这些新零件伸进脖子里的三角形去掉（不然从领口露出细红片）"
    nz=s.r.j['Neck'][2]
    for p in s.extra:
        if p['name'] in names:
            c=p['v'][p['f']].mean(1); q=p['v'][p['f']]; rr=np.hypot(q[...,0]-s.x0,q[...,2]-nz).min(1); p['f']=p['f'][~((rr<r)&(c[:,1]>s.chin+y0)&(c[:,1]<s.chin+y1))]
def cowl(s,prof,col,W,old=None,tri=2200,open_=False,name='cowl',rough=.88,h=.0035,k=.0022,over=.005,amax=116,rmax=.130):
    "帽兜前半圈整块重做：外褶压在肩上、内褶立在里面，中间一道深褶；闭合的在正前方左压右。prof=[(离正前方多少度, 半径, 高, 粗)]。old：可以拆的旧面（在新帽兜外面又高过它中线的拆掉）"
    nz=s.r.j['Neck'][2]; p=np.asarray(prof,float); a0=np.linspace(p[0,0],p[-1,0],23); I=lambda a,c:np.interp(a,p[:,0],p[:,c]); sm=lambda v:np.convolve(np.pad(v,(2,2),'reflect',reflect_type='even') if not open_ else np.pad(v,2,'edge'),np.ones(5)/5,'valid')
    def pts(sg,dr,dy,kr,cross=0.):
        a=np.linspace(p[0,0]-cross,p[-1,0],23); b=np.maximum(np.abs(a),p[0,0]) if not open_ else a; r,y,t=sm(I(b,1)),sm(I(b,2)),sm(I(b,3)); lift=over*ss(22,-4,a) if cross else 0*a; tp=ss(-cross-1,-cross+12,a) if cross else 1.+0*a; r=r+dr*t+lift; y=y+dy*t-lift*.3; q=np.radians(a)*sg; return np.c_[np.sin(q)*r,y,nz+np.cos(q)*r,t*kr*(.35+.65*tp)]
    g=S(); first=True
    for dr,dy,kr in((.22,-.30,.76),(-.46,.20,.68)):
        for sg in(-1,1): g.tube(pts(sg,dr,dy,kr,0. if open_ or sg<0 else 16.),k=0 if first else k); first=False
    R_=p[:,1].max()+p[:,3].max()+.012; c0=hx(col) if isinstance(col,str) else np.asarray(col); al=np.linspace(p[0,0],p[-1,0],40); rl,yl,tl=I(al,1),I(al,2),I(al,3)
    if old is not None:
        P=s.cen; az,rr=azr(s,P); d=g.d(P-[s.x0,0,0]); yc=np.interp(np.abs(az),al,yl-.25*tl); vy=s.P[s.o.F][:,:,1].max(1); s.kill(old&(np.abs(az)<44)&(np.abs(az)>=(p[0,0]-2 if open_ else -1))&(rr<rmax)&(rr>.040)&(vy>np.interp(np.abs(az),al,yl+.35*tl))&(P[:,1]>np.interp(np.abs(az),al,yl-1.1*tl))&(P[:,1]<s.chin+.016)); s.kill(old&(np.abs(az)<amax)&(np.abs(az)>=(p[0,0] if open_ else -1))&(rr<rmax)&(rr>.040)&(d>-.0025)&(P[:,1]>yc)&(P[:,1]<s.chin+np.where(np.abs(az)<60,.016,.022)))
    def pf(Q):
        az,rr=azr(s,Q.P); aa=np.abs(az); rc=np.interp(aa,al,rl-.12*tl); cr=np.exp(-((rr-rc)/.0042)**2)*(Q.P[:,1]>np.interp(aa,al,yl-.1*tl)); f=noise(np.c_[az*.05,Q.P[:,1]*14,rr*30],1.)-.5; return np.clip(np.tile(c0,(len(rr),1))*(1+.07*f-.22*cr+.05*Q.N[:,1])[:,None],0,1),rough
    fil(s,g,(-R_,p[:,2].min()-p[:,3].max()-.02,nz-R_),(R_,p[:,2].max()+p[:,3].max()+.02,nz+R_),h,tri,pf,W,name=name,dens=1.,ao=.35); return g
def belt(s,P,w,th,col,sel,n=30,off=.0012,name='belt',W=None,rough=.8,edge=.16):
    "一条布带贴着衣服走（投影到 sel 这些旧面的外侧）。P 相对中线的控制点"
    P=cat(np.asarray(P,float),n)+[s.x0,0,0]; i=np.nonzero(sel)[0]; T=cKDTree(s.cen[i]); C0=P.mean(0)
    for it in range(4):
        d,q=T.query(P,k=14); w_=(1/(d+.003))*s.area[i][q]**.5; nn=unit((s.fn[i][q]*w_[...,None]).sum(1)); c_=(s.cen[i][q]*w_[...,None]).sum(1)/w_.sum(1)[:,None]; P=P+nn*(((c_-P)*nn).sum(1))[:,None]; P=np.c_[[np.convolve(np.pad(P[:,k],2,'edge'),np.ones(5)/5,'valid') for k in range(3)]].T; nn=unit(np.c_[[np.convolve(np.pad(nn[:,k],2,'edge'),np.ones(5)/5,'valid') for k in range(3)]].T)
    P=P+nn*off; c0=hx(col) if isinstance(col,str) else np.asarray(col); s.add(part(name,sweep(P,np.array([[-1,-.6],[-1,.5],[-.7,1],[.7,1],[1,.5],[1,-.6]],float),w/2,th,nn),lambda q:(tone(q,c0,.05),rough),W or s.nearW(sel,all_=True),dens=1.,ao=.4,cast=False)); return P,nn
def straps(s,path,w,col,dark,sel,sides=(-1,1),mir=False,buck=(.36,),zc=.02,th=.0034,drop=.004,W=None,floor=None,cap=False,hug=False,sink=(),name='strap2'):
    "背包带整条重做：从帽兜下面出来，经过胸前、绕到腋下接回背包。path=[(绕身角度, 高[, 半径])]；半径取衣服表面最外一层，旧肩带的凸起压平到带子下面。buck：扣子在全长的什么位置"
    c0,c1=hx(col),hx(dark); i=np.nonzero(sel)[0]; Q=s.cen[i]; W=W or s.nearW(sel,all_=True); pr=np.array([[-1,-.8],[-1,.35],[-.80,1],[.80,1],[1,.35],[1,-.8]],float); pa=np.array([(*p,0)[:3] for p in path],float); n=48
    for sg in sides:
        A=cat(np.c_[pa[:,0]*.0021,pa[:,1],np.zeros(len(pa))],n)[:,:2]/[.0021,1]; fr=np.interp(A[:,1],pa[::-1][:,1],(pa[::-1][:,2]>0)*1.); fv=np.interp(A[:,1],pa[::-1][:,1],pa[::-1][:,2]); an=np.degrees(np.arctan2((Q[:,0]-s.x0)*sg,Q[:,2]-zc)); rr=np.hypot(Q[:,0]-s.x0,Q[:,2]-zc); r=np.full(n,np.nan)
        for k,(a,y) in enumerate(A):
            m=(np.abs(an-a)*.0021<w*.42)&(np.abs(Q[:,1]-y)<.010); q=np.radians(a)*sg
            if fr[k]>.98: r[k]=fv[k]; continue
            if m.sum()>3: r[k]=np.percentile(rr[m],85)-drop
            if floor is not None:
                t=np.linspace(.20,.07,131); d=floor.d(np.c_[np.sin(q)*t,0*t+y,zc+np.cos(q)*t]); h=np.nonzero(d<0)[0]; r[k]=np.nanmax([r[k],t[h[0]]+(.0060 if hug else .0015) if len(h) else np.nan,.08])
        g=~np.isnan(r); r=np.interp(np.arange(n),np.nonzero(g)[0],r[g]); hi=np.convolve(np.pad(r,4,'edge'),np.ones(9)/9,'valid'); r=np.where(fr>.5,r,np.maximum(r,hi))+.0035*ss(A[0,1]-.075,A[0,1]-.030,A[:,1])*(1-ss(A[0,1]-.016,A[0,1]-.002,A[:,1])); r=np.convolve(np.pad(r,5,'reflect',reflect_type='odd'),np.ones(11)/11,'valid'); r=r+.0100*ss(42,54,A[:,0])*ss(96,74,A[:,0]); r[:len(sink)]-=np.array(sink); q=np.radians(A[:,0])*sg; P=np.c_[s.x0+np.sin(q)*r,A[:,1],zc+np.cos(q)*r]; N=np.c_[np.sin(q),0*q+.12,np.cos(q)]
        N[fr>.5]=N[fr>.5]+[0,.5,0]; T=cKDTree(P); ps=[]; w0=W(P); Wc=W if hug else lambda Q_,T=T,w0=w0:(lambda k:(w0[0][k],w0[1][k]))(T.query(np.asarray(Q_,float))[1])
        def rew(JI,JW,ids,v,w_,names,flip=False): # 带子底下的衣服跟带子走同一套权重，转肩膀时不会从带子边上咬出来
            sw=lambda n:n.replace('Left','#').replace('Right','Left').replace('#','Right'); ix={n:i for i,n in enumerate(names)}; q=v.copy(); 
            if flip: q[:,0]=2*s.x0-q[:,0]
            a,b=Wc(q); mp=np.array([ix.get(sw(n) if flip else n,-1) for n in s.r.names]); a=mp[a]; ok=(w_>.35)&(((a>=0)|(b<1e-4)).all(1)); JI[ids[ok],:4]=np.maximum(a[ok],0); JW[ids[ok],:4]=b[ok]
        def press(v,flip=False):
            u=v.copy(); 
            if flip: u[:,0]=2*s.x0-u[:,0]
            d,k=T.query(u); a_=np.arctan2(u[:,0]-s.x0,u[:,2]-zc); rv=np.hypot(u[:,0]-s.x0,u[:,2]-zc); lim=r[k]-.0065; w_=ss(w*.5+.022,w*.5+.011,np.abs(d))*(k<n-1)*(ss(A[0,1]-.006,A[0,1]-.018,u[:,1]) if cap else 1); m=(rv>lim)&(w_>0)&(rv-lim<.028); rn=rv+(lim-rv)*w_; u[m]=np.c_[s.x0+np.sin(a_)*rn,u[:,1],zc+np.cos(a_)*rn][m]
            if flip: u[:,0]=2*s.x0-u[:,0]
            v[m]=u[m]; return w_
        if len(i): vs=np.unique(s.o.F[s.keep&(s.lab==CLO)&((s.cen[:,0]-s.x0)*sg<.150)]); v=s.P[vs].copy(); w_=press(v); rew(s.JI,s.JW,vs,v,w_*(np.hypot(v[:,0]-s.x0,v[:,2]-zc)>.06),s.o.names); s.P[vs]=v; s.o.P=s.P
        if mir: [rew(m_[6],m_[7],np.arange(len(m_[1])),m_[1],press(m_[1],True)*(np.hypot(m_[1][:,0]-s.x0,m_[1][:,2]-zc)>.06),m_[5],True) for m_ in getattr(s,'mir',[]) if len(m_[1])]
        def pf(b): e=np.minimum(b.st[:,1],.8334-b.st[:,1]); return np.tile(c0,(len(b.P),1))*(1-.20*ss(.24,.17,e)+.06*(noise(b.P,420)-.5)*2)[:,None],.86
        ps.append(part(name,sweep(P,pr,w/2,th,N),pf,Wc,dens=1.1,ao=.45,cast=False)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        for b in buck: # 日字扣：一块深色平片，中间压一道
            for ln,wd,t_,cc in((.021,1.20,th+.0040,c1),(.0085,.78,th+.0058,c1*1.25+.05)):
                l=np.linspace(b*L[-1]-ln/2,b*L[-1]+ln/2,7); I=lambda V_:np.c_[[np.interp(l,L,V_[:,j]) for j in range(3)]].T; tp=np.array([.86,.96,1,1,1,.96,.86]); pp=I(P); pp=pp[0]+(pp[-1]-pp[0])*np.linspace(0,1,7)[:,None]; nn=np.repeat(I(N).mean(0,keepdims=True),7,0); ps.append(part('buckle',sweep(pp,pr,w/2*wd*tp,t_*tp**2,nn),lambda q,cc=cc:(tone(q,cc,.04),.55),Wc,dens=1.2,ao=.4,cast=False))
        s.add(*ps)
        if mir: s.add(*[flipx(s,p) for p in ps])
def blendW(s,t):
    "两套权重按高度平滑过渡：t(P)=1 用后一套"
    def mk(Wa,Wb):
        def W(Q):
            Q=np.asarray(Q,float); u=t(Q); D=np.zeros((len(Q),len(s.r.names)))
            for (i_,w_),k in((Wa(Q),1-u),(Wb(Q),u)):
                for b in range(i_.shape[1]): np.add.at(D,(np.arange(len(Q)),i_[:,b]),w_[:,b]*k)
            return s.r.top(D)
        return W
    return mk
def flipx(s,p):
    "零件左右翻一份"
    q=dict(p); W0=p['W']; sw=np.array([s.r.ix[n_.replace('Left','#').replace('Right','Left').replace('#','Right')] for n_ in s.r.names]); fl=lambda A:np.c_[2*s.x0-A[:,0],A[:,1:]].astype(np.float32); q['v']=fl(p['v']); q['n']=(p['n']*np.array([-1,1,1])).astype(np.float32); q['f']=p['f'][:,::-1].copy(); q['W']=lambda P_:(lambda a:(sw[a[0]],a[1]))(W0(fl(P_))); return q
def lining(s,hood,col,yc,rc=.047,a0=38,a1=26,rmin=.066,rmax=.150,ylo=None,yhi=None,sag=.012,sym=False,sel=None,nape=False,folds=0.,name='lining'):
    "旧帽兜外面留着，帽口卷一圈边盖住锯齿，里面换一片干净的里子接到领口。yc(角度)→领口高度"
    x0=s.x0; o=s.o; ylo=ylo or s.chin-.075; yhi=yhi or s.chin+.03; k=np.nonzero(s.keep&(True if sel is None else sel)&hood(s.col)&(s.lab!=HAIR)&(s.cen[:,1]>ylo-.02)&(s.cen[:,1]<yhi+.02)&(s.rr<.19)&(s.area>1e-7))[0]; rg=np.random.default_rng(1); V_=s.P[o.F[k]]; nS=np.clip((s.area[k]/1.2e-6).astype(int),3,60); i=np.repeat(np.arange(len(k)),nS); b=rg.random((len(i),2)); b=np.where(b.sum(1,keepdims=True)>1,1-b,b); q=V_[i,0]+(V_[i,1]-V_[i,0])*b[:,:1]+(V_[i,2]-V_[i,0])*b[:,1:]; r,d=s.rad(q); az=np.degrees(np.arctan2(d[:,0],d[:,1])); 
    if sym: q=np.r_[q,q*[-1,1,1]+[2*x0,0,0]]; r=np.r_[r,r]; az=np.r_[az,-az]
    G=np.arange(-180,180,5.); Y=np.arange(ylo,yhi,.002); Ro=np.zeros((len(G),len(Y))); gi=np.round((az+180)/5).astype(int)%72; yi=np.floor((q[:,1]-ylo)/.002).astype(int); m=(yi>=0)&(yi<len(Y))&(r<rmax); np.maximum.at(Ro,(gi[m],yi[m]),r[m]); Ro=np.maximum(Ro,np.maximum(np.roll(Ro,1,0),np.roll(Ro,-1,0))*.97)
    ry,rr=np.zeros(72),np.zeros(72)
    for g in range(72):
        ok=np.nonzero(Ro[g]>rmin)[0]
        if len(ok)==0: ry[g]=np.nan; rr[g]=np.nan; continue
        t=ok[-1]; ry[g]=Y[t]; rr[g]=np.max(Ro[g,max(0,t-3):t+1])
    from scipy.ndimage import median_filter,gaussian_filter1d
    na=np.isnan(ry); ix=np.arange(72); f_=lambda A:gaussian_filter1d(median_filter(np.interp(ix,ix[~na],A[~na],period=72),11,mode='wrap'),3.,mode='wrap'); ry,rr=f_(ry),f_(rr)
    if sym: fl=np.arange(72)[::-1]; fl=np.roll(fl,1); ry,rr=(ry+ry[fl])/2,(rr+rr[fl])/2
    print('  帽口',s.id,[(int(G[j]),round(ry[j],3),round(rr[j],3)) for j in range(0,72,6)],flush=True)
    A=np.linspace(a0,360-a0,64); per=lambda T:np.interp((A+180)%360-180,np.r_[G,180],np.r_[T,T[0]]); RY,RR=per(ry),per(rr); A2=(A+180)%360-180; yn=np.array([yc(abs(a)) for a in A2]); w=ss(a0,a0+a1,np.abs(A2)); rows=[]
    prof=[(.0004,-.0150),(.0026,-.0090),(.0030,-.0020),(.0008,.0022),(-.0032,.0026),(-.0066,-.0004),(-.0084,-.0070)]
    RR=RR-.007*(1-w); RY=RY-.008*(1-w)
    for dr,dy in prof: rows.append((RR+dr*(.4+.6*w),RY+dy*(.4+.6*w)))
    r1,y1=rows[-1]
    for t in np.linspace(.12,1,9): u=t*(.12+.88*w); rows.append((r1+(rc-r1)*u**1.25,y1+(yn-y1)*u**.8-sag*np.sin(np.pi*t)*w-.004*t*(1-w)+folds*np.sin(np.radians(A2)*11+2.2*t)*np.sin(np.pi*t)**1.5*w))
    a=np.radians(A2); Gd=np.array([np.c_[x0+np.sin(a)*rq,yq,np.asarray(s.neck(yq)[1])+np.cos(a)*rq] for rq,yq in rows]); v,n,f,st=grid_mesh(Gd,False); 
    mid=len(rows)//2*64+32; 
    if n[mid,1]<0: n=-n; f=f[:,::-1].copy()
    if col is None: ok,P_,N_,T_=o.texel(0); m_=np.isin(T_,k)&(P_[:,1]>s.chin-.03)&(P_[:,1]<s.chin+.01); col=np.median(o.im[0,'map'].reshape(-1,3)[ok[m_]],0)
    c0=hx(col) if isinstance(col,str) else np.asarray(col); Lr=lambda q:np.clip(c0*(1+.05*(noise(q.P,220)-.5)-.16*ss(.30,.75,q.st[:,0]))[:,None],0,1)
    # 里子上方、帽口以内的旧碎片都拆掉
    c_=s.cen; rz,dz=s.rad(c_); az_=np.degrees(np.arctan2(dz[:,0],dz[:,1])); gg=lambda T:np.interp(az_,np.r_[G,180],np.r_[T,T[0]]); R1,Y1=gg(rr),gg(ry); yl=np.array([yc(180.)]*len(c_)); t_=np.clip((R1-rz)/np.maximum(R1-rc,.01),0,1); lin=Y1+(yl-Y1)*t_**.75-sag-.006; r_,Ar=s.comps(s.keep&(s.lab==HAIR)); big=(r_>=0)&(Ar[np.maximum(r_,0)]>1.5e-3)
    kl=(np.abs(az_)>a0-6)&(rz<R1-.005)&(rz>np.where((s.lab==SKN)|(np.abs(az_)<70),.0405,.031))&(t_<ss(a0,a0+a1,np.abs(az_))+.06)&(c_[:,1]>lin)&(c_[:,1]<s.chin+.03)&(~big|((np.abs(az_)>75)&(c_[:,1]<s.chin+.017)&(rz>.045)&nape))&((s.lab!=SKN)|(c_[:,1]<s.chin-.004)); up=(np.abs(az_)>a0)&(c_[:,1]>Y1+.003)&(c_[:,1]<Y1+.05)&(rz<R1+.02)&(rz>.045)&(s.lab==CLO); s.kill(kl|up); print('  里子上面的碎片',s.id,int((kl|up).sum()),flush=True)
    W0=s.nearW(np.isin(np.arange(len(s.cen)),k)&((s.rr<R1+.004)|(np.abs(s.cen[:,1]-Y1)<.02)),all_=True)
    if sym:
        sw=np.array([s.r.ix[n_.replace('Left','#').replace('Right','Left').replace('#','Right')] for n_ in s.r.names]); gs=np.sign(np.median(s.cen[k,0]-x0))
        def W(P): bad=(P[:,0]-x0)*gs<0; Q=np.where(bad[:,None],P*[-1,1,1]+[2*x0,0,0],P); i_,w_=W0(Q); return np.where(bad[:,None],sw[i_],i_),w_
    else: W=W0
    s.add(part(name,(v,n,f,st),lambda q:(Lr(q),.88),W,dens=.9,ao=.22))
def relight(s,mask,colf,h=.010,lo=.55,knee=.80,hi=1.10,mi=0,mix_=1.):
    "整块布换成干净的颜色 / 花纹，只留下原来缝线、褶子的暗处：mask(P,N,c,L)→0..1；colf(P)→颜色。knee=1 时明暗全留"
    o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; m=np.asarray(mask(P,N,c,s.lab[T]),float)*mix_; q=np.nonzero(m>.003)[0]; l=luma(c[q]); L,_=vavg(P[q],np.tile(l[:,None],(1,3)),np.ones(len(q)),P[q],h,1.6); k=np.clip(l/np.maximum(L[:,0],.02)/knee,lo,hi if knee>=1 else 1.); c[q]=c[q]*(1-m[q])[:,None]+np.clip(colf(P[q])*(k*(1+.07*N[q,1]+.05*(noise(P[q],420)-.5)))[:,None],0,1)*m[q][:,None]; im[ok]=c
def addlocks(s,L,col=None,name='lock2',rough=.62,seed=5,dens=1.2,tipc=None):
    "补几缕干净的头发：L=[(控制点, 宽, 厚, 朝外方向)]"
    H=__import__('head').Hair(type('h',(),dict(hw=.115,H=.29,chin=s.chin,cz=0,rig=s.r,x0=s.x0,face0=None))(),tilt=14,rad=(.1,.1,.1),seed=seed)
    for P_,w,t,N_ in L: Q=cat(np.asarray(P_,float),14); H.lock(None,None,None,w,t,n=14,P=Q,N=[tuple(N_)]*len(Q),root=.45,blunt=.12,tip=1.)
    col=np.array(s.hairm) if col is None else np.asarray(col); s.add(H.part(tohex(col),tipc=tohex(np.clip(col*1.15,0,1)) if tipc is None else tipc,dens=dens,rough=rough,name=name))
def strap(s,P,w,th,col,sides=(-1,1),edge=None,rough=.82,**k):
    "肩带重做：贴着旧肩带盖一条干净的。P=[(离中线, 高)]"
    c0=hx(col); c1=hx(edge) if edge else c0*.72
    def pf(q): u=q.st[:,1]*6; a=np.abs(((q.st[:,1])%1)-.5); return np.tile(c0,(len(q.P),1))*(1+.05*(noise(q.P,500)-.5))[:,None],rough
    for sg in sides: s.ribbon([(s.x0+sg*a,b) for a,b in P],w,th,pf,dens=1.,name='strap',**k)
line=lambda z,x0=0.:(lambda y:np.interp(y,[p[1] for p in z[::-1]],[p[0] for p in z[::-1]])+x0)
def tangtuan():
    s=Fix('tangtuan'); o=s.o; x0=s.x0; P,c=s.cen,s.col; s.kill(o.prim>=2); s.lab[(luma(c)<.45)&(P[:,1]>1.15)&(P[:,1]<1.235)&(P[:,2]>.0)&(np.abs(P[:,0]-x0)<.128)&(s.rr>.05)&(c[:,0]>c[:,1])]=SKN
    grn=lambda c:(c[...,1]>c[...,0]*.90)&(luma(c)<.66); s.lab[(P[:,1]<1.19)&grn(c)&(P[:,1]>1.04)]=CLO; s.browkill(); s.crumbs(); s.kill(np.linalg.norm(P-[-.170,1.050,-.058],axis=1)<.008); s.armfix(.188,.985,1.13,-.0565,.09); s.armfix(.163,.985,1.13,-.047,.07); arm_=np.array([('Arm' in k) or ('Hand' in k) for k in o.names]); wv=(s.JW*arm_[s.JI]).sum(1)[o.F]; s.kill((np.ptp(wv,axis=1)>.45)&(P[:,2]<-.018)&(P[:,1]>.97)&(P[:,1]<1.14)&(np.abs(P[:,0]-x0)>.14)&(np.abs(P[:,0]-x0)<.27)); s.snap(); s.neckfix(1.114,1.140,lambda c:(c[...,1]>c[...,0]*.78)&(luma(c)<.62)&(c[...,2]<c[...,1]*.78),None,ylow=.09,rn=.0765); s.collar(1.119,1.142,'6a6b46',h=.015,th=.0056); sk0_=isskin(s.col)&(P[:,1]>1.172)&(s.fn[:,1]<.35); near_=cKDTree(s.cen[grn(s.col)&(s.cen[:,1]<1.24)&(s.cen[:,1]>1.05)]); s.refill(lambda P,N,c,L:isskin(c)&(P[:,1]>s.chin-.02)&(P[:,1]<s.chin+np.where(P[:,2]<-.01,.085,.055))&(P[:,2]<.055)&(s.rad(P)[0]>np.where(P[:,2]<-.01,.062,.071))&(near_.query(P)[0]<.016)&~sk0_[s.o.texel(0)[3]]&(np.abs(P[:,0]-x0)<.13),lambda P,N,c,L:grn(c)&(P[:,1]<1.22)&(P[:,1]>1.08),h=.012,flat=False); s.refill(lambda P,N,c,L:isskin(c)&(L!=HAIR)&(P[:,1]<s.chin-.004)&(P[:,1]>s.chin-.11)&(s.rad(P)[0]>.0785)&(np.abs(P[:,0]-x0)<.2)&(N[:,1]>-.4),lambda P,N,c,L:grn(c)&(P[:,1]<1.17)&(P[:,1]>1.02),h=.012,flat=False); ct_=~sk0_&(P[:,1]>1.143)&(P[:,1]<1.186)&(P[:,2]<.045)&(P[:,2]>-.05)&(s.rr>.050)&(s.rr<.085)&(np.abs(P[:,0]-x0)<.09)&(s.fn[:,1]>.12); gt_=(s.col[:,1]>s.col[:,0]*.76)&(s.col[:,2]<s.col[:,1]*.80)&(luma(s.col)<.62)&(s.lab==CLO)&(s.cen[:,1]>1.05)&(s.cen[:,1]<1.24); bb_=(P[:,1]>.690)&(P[:,1]<.775)&(P[:,2]<-.045)&(np.abs(P[:,0]-x0)<.20)&(luma(c)<.36)&(s.fn[:,1]<-.2); vb=np.unique(o.F[bb_]); vr=np.unique(o.F[(P[:,1]>.80)&(P[:,1]<.88)&(P[:,2]<-.12)&(np.abs(P[:,0]-x0)<.17)]); q_=cKDTree(o.P[vr]*[1,.2,1]).query(o.P[vb]*[1,.2,1])[1]; s.JI[vb]=s.JI[vr[q_]]; s.JW[vb]=s.JW[vr[q_]]; v3=np.nonzero((np.abs(o.P[:,0]-x0)>.165)&(np.abs(o.P[:,0]-x0)<.30)&(o.P[:,1]>.74)&(o.P[:,1]<.96)&(o.P[:,2]<-.055))[0]; q_=cKDTree(o.P[vr]).query(o.P[v3])[1]; s.JI[v3]=s.JI[vr[q_]]; s.JW[v3]=s.JW[vr[q_]]; ch_=np.zeros(len(o.P),bool); ch_[vb]=1; hv_=ch_[o.F]; s.kill(hv_.any(1)&~hv_.all(1)&(np.ptp((s.JW*np.isin(s.JI,[i for i,n_ in enumerate(o.names) if 'Leg' in n_ or n_=='Hips'])).sum(1)[o.F],axis=1)>.25)&(P[:,2]<-.02)); s.refill(lambda P,N,c,L:(gt_|ct_)[s.o.texel(0)[3]]&((c[:,0]>c[:,1]*1.22)&(luma(c)>.37)),lambda P,N,c,L:gt_[s.o.texel(0)[3]]&(c[:,0]<c[:,1]*1.25)&(luma(c)<.5),h=.012,flat=False); s.matte(cloth=.84); s.smooth_skin(); K=['5d6a39','3b4626','93855a','5b422e']
    g=S(); g.loft([(.742,0,.030,.150,.085,2.4),(.80,0,.030,.152,.088,2.4),(.90,0,.028,.153,.086,2.4),(1.0,0,.022,.150,.078,2.4),(1.075,0,.012,.120,.060,2.2)],cap=.02); pk=S(); pk.ell((0,s.chin+.0095,.100),(.029,.0110,.034)); nk=S(); nk.ell((0,1.140,-.010),(.046,.034,.034)).ell((.050,1.150,-.034),(.022,.018,.010)).ell((-.050,1.150,-.034),(.022,.018,.010)); fil(s,nk,(-.08,1.09,-.06),(.08,1.19,.04),.004,240,plain('4e4a2c',.9),s.r.mix(lambda P:dict(Neck=1+0*P[:,0])),name='neckin',ao=.2); fil(s,pk,(-.06,1.12,.03),(.06,1.18,.16),.005,160,lambda q:(np.tile(s.f.skinm*.93,(len(q.P),1)),.62),s.r.mix(lambda P:dict(Head=1+0*P[:,0])),mat='skin',ao=.2); fil(s,g,(-.17,.73,-.07),(.17,1.09,.13),.006,700,lambda q:(tone(q,camo(q.P,K)),.86))
    for sg in(-1,1): cr=S(); cr.box((sg*.107,1.124,-.055),(.030,.012,.028),.010).box((sg*.110,1.106,-.072),(.030,.024,.014),.010,k=.012); fil(s,cr,(min(sg*.06,sg*.16),1.07,-.12),(max(sg*.06,sg*.16),1.17,.0),.004,220,lambda q:(hx('5f583a')*(1+.10*(noise(q.P,240)-.5))[:,None],.88),s.r.rigid('Spine2'),name='corner',dens=.8,ao=.4)
    # 背包里面填实，不再露空
    tp=S(); tp.box((0,1.122,-.112),(.132,.030,.046),.022).box((0,1.132,-.062),(.060,.018,.018),.012,k=.012); fil(s,tp,(-.16,1.06,-.19),(.16,1.18,.0),.006,320,lambda q:(hx('55502f')*(1+.10*(noise(q.P,240)-.5))[:,None],.88),s.r.rigid('Spine2'),name='packtop',dens=.5,ao=.4)
    b=S(); b.box((0,.93,-.125),(.152,.190,.070),.05).box((0,1.075,-.080),(.130,.045,.045),.03,k=.03).box((0,.80,-.120),(.135,.060,.062),.04,k=.03); fil(s,b,(-.18,.70,-.22),(.18,1.14,-.03),.008,420,plain('5a5e3a',.88),s.r.rigid('Spine2'),name='packin',dens=.35)
    s.kill((P[:,2]<-.03)&(P[:,2]>-.24)&(P[:,1]>.66)&(P[:,1]<.738)&(np.abs(P[:,0]-x0)<.2)&(s.fn[:,1]>-.2)&(np.abs(s.fn[:,2])<.35)&(s.area<2e-5)&(c[:,1]<.2))
    pou=lambda P:(P[:,2]>.1655)&(np.abs(P[:,0]-x0)<.115)&(P[:,1]>.795)&(P[:,1]<.938); flap=lambda P:ss(.0014,-.0014,np.maximum(np.abs(np.minimum.reduce([np.abs(P[:,0]-x0-q) for q in(-.0745,0.,.076)]))-.0365,-(P[:,1]-.8585-.006*np.cos(np.clip(np.minimum.reduce([np.abs(P[:,0]-x0-q) for q in(-.0745,0.,.076)])/.0365,0,1)*1.57*-1)+.006)))
    s.paint(lambda P,N,c:((pou(P)*flap(P)),shade(P,N,c,pou(P),'a8702f')[1]))
    s.paint(lambda P,N,c:(ss(.157,.152,P[:,2])*ss(.04,.07,P[:,2])*ss(.160,.150,np.abs(P[:,0]-x0))*ss(.795,.803,P[:,1])*ss(1.050,1.036,P[:,1])*(luma(c)>.18),np.clip(c*[1.34,1.25,1.09]+.026,0,1)))
    s.paint(lambda P,N,c:(((P[:,2]<-.03)&(P[:,1]>.55)&(P[:,1]<.79)&(luma(c)<.17)).astype(float)*.8,np.tile(hx('363a22'),(len(c),1))*(.8+1.2*luma(c))[:,None])); s.paint(lambda P,N,c:(((s.lab[o.texel(0)[3]]==HAIR)&(P[:,1]>1.345)&(P[:,1]<1.42)&(np.abs(P[:,0]-x0-.02)<.07)&(P[:,1]<1.40)).astype(float)*ss(.020,.008,np.abs(P[:,2]-s.f.at(P[:,0],P[:,1],s.f.Zs))),np.tile(s.f.skinm*[.985,.965,.95],(len(c),1))))
    kn=s.r.j['LeftLeg']; pad=lambda P:np.maximum(np.abs(np.abs(P[:,0]-x0)-.133)-.047,np.abs(P[:,1]-.407)-.062)
    s.paint(lambda P,N,c:(ss(.001,-.002,pad(P))*ss(.112,.118,P[:,2])*(luma(c)>.2),shade(P,N,c,(pad(P)<-.01)&(P[:,2]>.12),'a07a3c')[1]))
    ax_=lambda P:np.abs(P[:,0]-x0); K2=['5f693b','3d4829','8f8453','58452e']; dark=lambda c:ss(.20,.15,luma(c))
    vest=lambda P:(P[:,2]>.035)&(ax_(P)<.166)&(P[:,1]>.735)&(P[:,1]<np.interp(ax_(P),[0,.045,.07,.10,.14],[1.040,1.040,1.052,1.075,1.10]))
    pack=lambda P:(P[:,2]<-.052)&(ax_(P)<.215)&(P[:,1]>.655)&(P[:,1]<1.19)&~((ax_(P)>.150)&(P[:,2]>-.075)&(P[:,1]>.95))
    og0=s.col; T0=o.texel(0)[3]; clo=lambda L:(L==CLO)
    relight(s,lambda P,N,c,L:(L!=SKN)&((L!=HAIR)|((P[:,2]<-.118)&(P[:,1]<1.178)))&pack(P)&(luma(c)>.10),lambda P:np.tile(hx('676b3e'),(len(P),1)),h=.009,lo=.50,knee=.92)
    camz=lambda P,c,L:(L!=SKN)&(L!=HAIR)&~vest(P)&~pack(P)&~((ax_(P)>.318)&((luma(c)>.50)|isskin(c)))&~((luma(c)<.13)&(P[:,1]>.735)&(P[:,1]<1.0))&~((P[:,1]>1.10)&isskin(c))
    relight(s,lambda P,N,c,L:(camz(P,c,L)&(((P[:,1]<.735)&(P[:,1]>.235)&(P[:,2]>-.2)&~((pad(P)<.004)&(P[:,2]>.10)))|((ax_(P)>.150)&(ax_(P)<.395)&(P[:,1]>.92))|((P[:,1]>1.038)&(P[:,1]<1.19)&(P[:,2]>-.05)&(ax_(P)<.150))))*1.,lambda P:camo(P,K2,.62),h=.008,lo=.55,knee=.74)
    relight(s,lambda P,N,c,L:clo(L)&(ax_(P)>.150)&(ax_(P)<.24)&(P[:,2]<-.035)&(P[:,2]>-.21)&(P[:,1]>.70)&(P[:,1]<.935)&(luma(c)>.17)&~pack(P)&(c[:,1]>c[:,2]*1.12),lambda P:np.tile(hx('7b7140'),(len(P),1)),h=.008,lo=.55,knee=.90)
    relight(s,lambda P,N,c,L:(clo(L)&(P[:,2]>.10)&(ax_(P)<.072)&(P[:,1]>.942)&(P[:,1]<1.030))*ss(.072,.066,ax_(P))*ss(.942,.947,P[:,1])*ss(1.030,1.024,P[:,1]),lambda P:np.tile(hx('7a7440'),(len(P),1)),h=.005,lo=.62,knee=.90)
    s.paint(lambda P,N,c:((((s.lab[T0]==SKN)|(isskin(c)&(s.rad(P)[0]<.080)))&(P[:,1]<s.chin-.004)&(P[:,1]>s.chin-.075)&(s.rad(P)[0]<.095))*ss(s.chin-.002,s.chin-.014,P[:,1]),np.tile(s.f.skinm*[.945,.90,.88],(len(c),1))))
    for x,d,sh in((-.0745,compass(),circle),(.000,star,starshape),(.076,knot,circle)): s.decal(d,sh,x0+x,.900,.0180,lift=.0014)
    return s
tohex=lambda c:''.join('%02x'%int(round(float(np.clip(q,0,1))*255)) for q in c)
def ponytail(s):
    "马尾：原来是一堆铁丝一样的碎发 → 照原来的轮廓重做成一根粗芯加几股大波浪"
    from head import Hair
    P,c=s.cen,s.col; x0=s.x0; y=P[:,1]; Cx=lambda y:np.interp(y,[.80,.90,1.0,1.1,1.2,1.3,1.4,1.5],[-.170,-.178,-.182,-.180,-.160,-.142,-.128,-.085]); Cz=lambda y:np.interp(y,[.8,1.0,1.2,1.4,1.5],[-.150,-.142,-.138,-.135,-.105]); d=np.hypot(P[:,0]-Cx(y),P[:,2]-Cz(y))
    brown=(c[:,0]>c[:,2]*1.22)&(c[:,1]<c[:,0]*.86); pale=(sat(c)<.30)&(luma(c)>.28)&(y>1.10); pur=(c[:,2]>c[:,1]*1.4)&(c[:,2]>c[:,0]*.9)
    head=np.linalg.norm((P-[x0,1.285,.012])/[.150,.150,.150],axis=1)<1.0; t_=(d<.135)&(P[:,2]<.0)&(P[:,0]<x0-.015)&(y>.775)&~pur&~head&(brown|(s.lab==HAIR)|pale)&~((y<1.115)&(P[:,2]>-.040)); s.kill(t_)
    r,A=s.comps(s.keep&brown&(y>.78)&(y<1.36)&(P[:,2]<-.05)&(P[:,0]<x0-.10)); s.kill((r>=0)&(A[r]<.004))
    s.kill((s.lab==HAIR)&(y>1.436)&(P[:,2]<.03)); bg=lambda P,c:(P[:,2]<-.03)&(P[:,1]>.66)&(P[:,1]<1.10); s.refill(lambda P,N,c,L:bg(P,c)&(c[:,0]>c[:,2]*1.10)&(luma(c)<.48)&~isskin(c),lambda P,N,c,L:bg(P,c)&(luma(c)<.30)&(c[:,0]<c[:,2]*1.05),h=.02,flat=False)
    sc=S(); sc.ell((0,1.287,.004),(.131,.131,.123)); sc.plane((0,-.55,1),(-.55*1.287+.012)/np.hypot(.55,1),comb=2,k=.006); hm0=np.array(s.hairm); fil(s,sc,(-.15,1.13,-.14),(.15,1.44,.12),.006,420,lambda q:(hm0*.92*(1+.5*(noise(np.c_[np.arctan2(q.P[:,0]-x0,-q.P[:,2])*9,q.P[:,1]*6,0*q.P[:,0]],1.)-.5))[:,None],.62),s.r.rigid('Head'),name='scalp',ao=.3)
    TW=s.r.mix(lambda P:dict(Spine2=.80*ss(1.34,1.0,P[:,1])+1e-4,Head=1-.80*ss(1.34,1.0,P[:,1])))
    H=Hair(type('h',(),dict(hw=.12,H=.29,chin=s.chin,cz=.0,rig=s.r,x0=x0,face0=None))(),tilt=14,rad=(.15,.15,.15),seed=5); H.C=V(-.10,1.2,-.12); B=V(-.052,1.418,-.070)
    def st(ph,r0,wv,k,w,th,bot,amp=.019,n=30,tip=1.,top=1.488,p0=.0):
        "ph：绕马尾中轴的角度；从发圈出来、拱到最高点、再垂下来"
        a=np.radians(ph); ca_,sa=np.cos(a),np.sin(a); Y=np.r_[top-.004,np.linspace(top-.045,bot,11)]; t=np.linspace(0,1,12); rr=r0*np.interp(t,[0,.10,.28,.60,.85,1.],[.45,.72,1.,1.08,.92,.62]); q=np.sin(t*2*np.pi*wv+k)*amp*ss(.10,.5,t); q2=np.cos(t*2*np.pi*wv+k)*amp*.6*ss(.10,.5,t)
        X=Cx(Y)+ca_*(rr*1.18+q2)-sa*q; Z=Cz(Y)+sa*(rr*1.0+q2)+ca_*q; L_=np.c_[X,Y,Z]; L_=np.r_[[B+V(ca_*.012,.004,sa*.012)],[B*.5+L_[0]*.5+V(0,.016,0)],L_]; N=np.r_[[[ca_*.4,1.,sa*.4]],[[ca_*.5,1.,sa*.5]],[[ca_,.8,sa]],np.tile([ca_,.12,sa],(11,1))]; H.lock(None,None,None,w,th,n=n,P=L_,N=N,root=.42,blunt=.55,tip=tip)
    # 里面的粗芯，保证不透
    sec=[(yy,Cx(yy),Cz(yy),r_*1.05,r_*.88) for yy,r_ in((.90,.012),(.97,.036),(1.06,.054),(1.16,.060),(1.27,.058),(1.37,.052),(1.44,.040),(1.475,.022))]; g=S(); g.loft(sec,cap=.02); hm=np.array(s.hairm); fil(s,g,(-.29,.86,-.25),(-.03,1.50,.0),.007,520,lambda q:(hm*.72*(1+.5*(noise(np.c_[np.arctan2(q.P[:,2]+.14,q.P[:,0]+.16)*9,q.P[:,1]*4,0*q.P[:,0]],1.)-.5))[:,None],.62),TW,name='tailcore',ao=.5)
    for i,(ph,w,bot,wv,k) in enumerate(((-90,.040,.860,1.25,.2),(-45,.036,.905,1.35,1.5),(-140,.042,.822,1.20,2.6),(180,.040,.880,1.30,.9),(135,.036,.930,1.4,3.6),(90,.040,.900,1.25,5.0),(40,.034,.955,1.3,4.2),(0,.036,.930,1.2,2.2))): st(ph,.050,wv,k,w,.019,bot)
    for ph,w,bot,wv,k,r0 in((-115,.026,.838,1.5,1.0,.062),(-20,.020,.880,1.6,3.0,.060),(160,.024,.862,1.5,4.4,.064),(65,.019,.915,1.6,.4,.060),(-68,.019,.866,1.7,5.4,.064)): st(ph,r0,wv,k,w,.012,bot,amp=.024)
    s.add(H.part(tohex(hm*1.02),W=TW,tipc=tohex(np.clip(hm*1.45+.01,0,1)),dens=.62,rough=.60,groove=.8,streak=1.))
def hanhan():
    s=Fix('hanhan'); c=s.col; m=(s.lab!=SKN)&(s.cen[:,1]>1.0)&(sat(c)<.12)&(luma(c)>.45)&~((np.abs(s.cen[:,0]-s.x0)<.09)&(s.cen[:,2]>-.02)&(s.cen[:,1]<1.15)); s.lab[m]=HAIR; s.eyekill(1.62,.024); s.kill((s.lab==SKN)&(s.cen[:,0]<-.1405)&(s.cen[:,1]>1.220)&(s.cen[:,1]<1.248)); s.kill((np.abs(s.cen[:,0]-.0915)<.007)&(s.cen[:,1]>1.250)&(s.cen[:,1]<1.283)&(s.cen[:,2]>.099)&(s.lab==HAIR)); s.crumbs(); ponytail_=1; s.snap(); ponytail(s); s.matte(cloth=.88,hair=.66); pur=lambda c:(c[:,2]>c[:,1]*1.5)&(c[:,0]>.45); s.neckfix(1.0715,1.10,pur,'f3f1ee',ylow=.106,vee=(1.028,.035)); s.refill(lambda P,N,c,L:(np.abs(P[:,0]-s.x0)>.20)&(np.abs(P[:,0]-s.x0)<.44)&(P[:,1]>.95)&(P[:,1]<1.16)&(P[:,2]>-.055)&(P[:,2]<.09)&(L!=HAIR)&(luma(c)<.40)&~pur(c)&(np.abs(P[:,1]-s.r.j['LeftForeArm'][1])<.075),lambda P,N,c,L:pur(c)&(np.abs(P[:,0]-s.x0)>.18),h=.012,flat=False); s.collar(1.071,1.103,'f3f1ee'); s.smooth_skin()
    tail=lambda P,N,c,L:(P[:,1]>.80)&(P[:,2]<.02)&(np.abs(P[:,0]-s.x0)>.0)&(L!=SKN)&(luma(c)>.36)&(sat(c)<.30)&(P[:,1]>1.0); s.refill(tail,lambda P,N,c,L:(L==HAIR)&ishair(c)&(luma(c)<.3),h=.02,flat=False)
    s.regroup(['34333f','a452cf'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.68)&(P[:,1]<1.16)&(P[:,2]<-.045),h=.0034)
    red_=lambda P,N,c,L:(L!=HAIR)&(L!=SKN)&(c[:,0]>c[:,2]*1.12)&(sat(c)>.07)&(luma(c)<.50)&(P[:,1]>.93)&(P[:,1]<1.135)&((P[:,1]>1.062)|(P[:,2]<.012))&~((np.abs(P[:,0]-s.x0)>.085)&(P[:,1]>1.10))&~((P[:,2]<-.10)&(P[:,1]<1.07)); s.refill(red_,lambda P,N,c,L:pur(c)&(P[:,1]>.93),h=.012,flat=False)
    x0=s.x0; sb=lambda P,N,c,T:(np.abs(P[:,0]-x0)>.055)&(np.abs(P[:,0]-x0)<.165)&(P[:,1]>.80)&(P[:,1]<1.115)&(P[:,2]>.012)&(s.lab[T]==CLO); og=s.col; s.duo(sb,lambda P,N,c,T:(luma(c)<.36)|(~pur(c)&(luma(c)<.62)&(luma(og)[T]<.42)),'3a3944',lambda P,N,c,T:pur(c)&(c[:,0]>.55),h=.0032,keepl=.8,flat=.35)
    ax_=lambda P:np.abs(P[:,0]-x0); PU=lambda P,N,c,L:pur(c)&(P[:,2]>.05)&(P[:,1]>.75)&(c[:,0]>.5)
    s.refill(lambda P,N,c,L:(ax_(P)>.058)&(ax_(P)<.160)&(P[:,2]>.012)&(P[:,1]>.80)&(P[:,1]<1.10)&(L!=SKN)&(sat(c)<.24)&(luma(c)>.30),lambda P,N,c,L:(ax_(P)>.055)&(ax_(P)<.165)&(P[:,2]>.0)&(luma(c)<.28),h=.012,flat=False)
    pn_=lambda P,N:(P[:,1]>.742)&(P[:,1]<.832)&(ax_(P)<.112)&(N[:,2]<-.35); s.refill(lambda P,N,c,L:(L==CLO)&((P[:,2]<-.088)|((P[:,2]<-.058)&(ax_(P)>.108)&(P[:,1]<1.02)))&(P[:,1]>.68)&(P[:,1]<np.where(P[:,2]<-.13,1.020,.985))&(ax_(P)<.20)&(c[:,2]>c[:,1]*1.22)&~pn_(P,N),lambda P,N,c,L:(L==CLO)&(P[:,2]<-.08)&(P[:,1]>.68)&(P[:,1]<1.09)&(luma(c)<.30)&(sat(c)<.25),h=.016,flat=False)
    lc_=[(-.0465,1.040),(-.0525,1.005),(-.0585,.966)]; rc_=[(.0485,1.040),(.0535,1.005),(.0560,.968)]; zx=.0052
    s.refill(lambda P,N,c,L:(P[:,2]>.06)&(P[:,1]>.945)&(P[:,1]<1.045)&(L==CLO)&(np.minimum(np.abs(P[:,0]-line(lc_)(P[:,1])),np.abs(P[:,0]-line(rc_)(P[:,1])))<.0115)&(ax_(P)<.0685)&((c[:,1]>c[:,2]*.66)|(luma(c)<.42)|(luma(c)>.62)),PU,h=.012); s.iron(zx,.985,.021); s.refill(lambda P,N,c,L:(P[:,2]>.05)&(P[:,1]>1.004)&(P[:,1]<1.034)&(np.abs(P[:,0]-zx)<.024)&~pur(c)&~((luma(c)>.86)&(P[:,1]>1.026)),PU,h=.012); s.refill(lambda P,N,c,L:(P[:,2]>.06)&(P[:,1]>.70)&(P[:,1]<1.013)&(np.abs(P[:,0]-zx)<np.where(P[:,1]>.945,.020,.0125)),PU,h=.012)
    s.ribbon([(zx,1.020),(zx,.95),(zx+.001,.85),(zx+.001,.735)],.0125,.0026,zipper('b873d6',56,'eadcf4'),dens=1.2,name='zip'); f_=s.topo((zx-.03,zx+.03),(.95,1.03),'F',1500,up=.002); p_,n_=f_(np.array([zx,zx]),np.array([1.000,.976]),.004); B_=S(); B_.box(p_[0],(.0062,.0062,.0030),.0022).box(p_[1]+[0,.002,.0010],(.0042,.0130,.0016),.0014); fil(s,B_,p_.min(0)-.02,p_.max(0)+.02,.0015,260,lambda q:(np.tile(hx('c9c6d2'),(len(q.P),1)),.42),s.nearW((np.abs(s.cen[:,0]-zx)<.03)&(s.cen[:,1]>.96)&(s.cen[:,1]<1.02)&(s.cen[:,2]>.06)),name='pull',dens=1.2,ao=.3)
    for Lp in(lc_,rc_): s.ribbon(Lp,.0076,.0046,lambda q:(np.where((q.P[:,1]<.977)[:,None],hx('5a5766'),hx('f2e6fa')*(1-.07*(np.sin(q.P[:,1]*2400+q.P[:,0]*1800)>0))[:,None]),.8),dens=1.2,name='cord',lift=.0010)
    addlocks(s,[([(x0+sg*.108,1.270,.092),(x0+sg*.126,1.262,.070),(x0+sg*.140,1.253,.040),(x0+sg*.150,1.243,.008),(x0+sg*.146,1.226,-.022)],.0135,.0075,(sg*.85,.35,.25)) for sg in(-1,1)],name='earlock'); return s
def bowl(s):
    "蘑菇头：外轮廓照原来的椭球，刘海有弧度和长短，后面顺着收到后颈"
    from head import Hair
    H=Hair(type('h',(),dict(hw=.115,H=.29,chin=1.018,cz=.02,rig=s.r,x0=s.x0,face0=None))(),tilt=14,rad=(.170,.157,.167),seed=3); H.C=V(0,1.186,.002); rn=np.random.default_rng(4)
    def aend(p,y): # 绕到 y 高度时离发旋多少度
        A=np.linspace(20,150,261); P,_=H.pt(A,np.full(261,p),0); k=np.nonzero(P[:,1]<y)[0]; return A[k[0]] if len(k) else 150.
    yb=lambda p:(lambda q:np.interp(q,[0,18,40,58,75,100,135,180],[1.166,1.160,1.153,1.142,1.134,1.128,1.106,1.090]))(min(p%360,360-p%360))
    p_=np.arange(0,360,5.); e_=np.array([aend(p,yb(p)+(.012+.007*ss(95,60,min(p%360,360-p%360)))) for p in p_]); H.dome(lambda p:np.interp(np.asarray(p)%360,p_,e_,period=360),h=.002,k=.985,edge=-.008)
    def lk(p,dy,w,th,sw,h0,h1,a0=6): 
        ae=aend(p+sw,yb(p+sw)+dy); q=min((p+sw)%360,360-(p+sw)%360); tuck=-.020*ss(95,165,q); H.lock([a0,ae*.30,ae*.62,ae*.86,ae],[p-sw*.6,p-sw*.2,p+sw*.35,p+sw*.8,p+sw],[h0*.5,h0,h1,h1*.8+tuck*.4,-.001+tuck],w,th,n=15,root=.16,blunt=.74,tip=.62)
    ps=np.cumsum([23,17,26,19,24,16,27,20,25,18,24,21,17,26,19,20,18]); ps=ps*360/ps[-1]-6
    for k,p in enumerate(ps): fr=min(p%360,360-p%360)<62; lk(p,rn.uniform(.001,.012) if fr else rn.uniform(.0,.013),(.0375,.0270,.0335,.0235)[k%4],.0135,12,(.0060,.0110,.0070,.0125)[k%4],(.0070,.0135,.0085,.0155)[k%4],a0=8)
    for k,p in enumerate((-34,16,52,118,166,214,262,302)): lk(p,rn.uniform(.004,.018),.0105+.003*(k%2),.0085,14,.017,.0215,a0=18)
    for p,a,l in((20,8,.034),(75,10,.026)): # 头顶两根小呆毛
        b,N=H.pt(a,p,.004); d=unit(np.array([np.sin(np.radians(p))*.5,.9,np.cos(np.radians(p))*.4])); b=np.asarray(b).reshape(3); H.lock(None,None,None,.0075,.0055,n=9,P=[b,b+d*l*.5,b+d*l*.9+[.006,-.002,.006],b+d*l+[.016,-.008,.010]],N=[(0,.3,1.)]*9,root=.8,tip=.8)
    h=H.part('321e17',tipc='5b392b',dens=.80,rough=.58,groove=.8,streak=1.); s.add(h)
def scalp(s,yb,col,skin='f1a688',top=1.182,ylo=1.084,zc=.002,na=73,ny=14):
    "蘑菇头底下的一层：先垫一片皮肤补洞，再盖一圈短发，发际线由 yb(角度) 决定"
    x0=s.x0; P=s.cen; X=P[:,0]-x0; Z=P[:,2]-zc; az=np.degrees(np.arctan2(X,Z)); r=np.hypot(X,Z); a_=np.abs(az); e=np.linalg.norm((P-[x0,1.186,.002])/[.189,.167,.182],axis=1)
    use=(P[:,1]>1.06)&(P[:,1]<1.19)&(((s.lab==HAIR)&(e<.84)&(r<.156))|((s.lab==SKN)&((a_<68)|((a_<80)&(r<.122))))); ar=s.ar if hasattr(s,'ar') else np.ones(len(P)); A,R_,Y,w=az[use],r[use],P[use,1],ar[use]
    G=np.linspace(-180,180,na); T=np.linspace(0,1,ny); lo=np.minimum(yb(np.abs(G)),top-.004); rad=lambda a,y: (lambda k:(k*R_).sum(1)/np.maximum(k.sum(1),1e-12))(np.exp(-.5*(((A-a[:,None]+180)%360-180)/11)**2-.5*((Y-y[:,None])/.009)**2)*w+1e-9*np.exp(-.5*((Y-y[:,None])/.03)**2))
    def band(lo,lift,edge,name,pf,mat,G=G,wrap=True):
        na=len(G); a=np.repeat(G[None],ny,0); y=top+(lo-top)[None]*T[:,None]; q=rad(a.ravel(),y.ravel()).reshape(a.shape)+lift+(edge-lift)*ss(.90,1.,T)[:,None]; q=np.minimum(q,.152); q=cv2.GaussianBlur((np.concatenate([q[:,-13:-1],q,q[:,1:13]],1) if wrap else np.pad(q,((0,0),(12,12)),mode='edge')).astype(np.float32),(0,0),1.6)[:,12:-12]; q[:,-1]=q[:,0] if wrap else q[:,-1]
        p=np.stack([x0+np.sin(np.radians(a))*q,y,zc+np.cos(np.radians(a))*q],-1); v,n,f,st=grid_mesh(p,False); 
        if ((v-[x0,1.13,zc])*n).sum(1).mean()<0: n=-n; f=f[:,::-1].copy()
        s.add(part(name,(v,n,f,st),pf,s.r.rigid('Head'),dens=.9,mat=mat,ao=.6))
    sk=hx(skin); hc=hx(col)
    for g in(-1,1): G_=np.linspace(min(g*46,g*103),max(g*46,g*103),22); band(np.full(22,ylo),-.0018,-.005,'scalpskin',lambda q:(np.tile(sk,(len(q.P),1)),.62),'skin',G_,False)
    ny=9; T=np.linspace(0,1,ny); G2=np.linspace(38,322,231); lo=np.minimum(yb(np.minimum(G2,360-G2)),top-.004); band(lo,.0032,-.0015,'scalphair',lambda q:(np.tile(hc,(len(q.P),1))*(1+(noise(np.c_[np.arctan2(q.P[:,0]-x0,q.P[:,2])*26,q.P[:,1]*14,0*q.P[:,0]],1.)-.5)[:,None]*.34),.6),'hair',G2,False)
JX_YB=np.convolve(np.pad(np.interp(np.arange(0,181,2.),[0,33,40,46,52,58,63,68,72,75,79,84,93,100,107,114,122,150,180],[1.178,1.178,1.160,1.140,1.121,1.106,1.096,1.090,1.094,1.108,1.136,1.162,1.166,1.150,1.112,1.098,1.098,1.100,1.098]),2,'edge'),[.1,.2,.4,.2,.1],'valid')
def jiaxun():
    s=Fix('jiaxun'); x0=s.x0; o=s.o; s.cheeks(); s.crumbs(); e_=np.linalg.norm((s.cen-[x0,1.186,.002])/[.189,.167,.182],axis=1); s.kill((s.lab==HAIR)&(s.cen[:,1]>1.10)&~((e_<.86)&(s.cen[:,1]<1.165))); s.kill((s.lab==SKN)&(s.cen[:,1]>1.18)); a_=np.abs(np.degrees(np.arctan2(s.cen[:,0]-x0,s.cen[:,2]-.002))); scalp(s,lambda a:np.interp(a,np.arange(0,181,2.),JX_YB),'44291f'); s.kill(((s.lab==HAIR)|((s.lab==SKN)&(luma(s.col)<.33)))&(a_<99)&(s.cen[:,1]>1.080)&(a_>38)); s.kill((s.lab!=CLO)&(a_>34)&(s.cen[:,1]>np.where(np.abs(s.cen[:,0]-x0)>.128,1.1405,1.150))); s.kill((s.lab==SKN)&(s.cen[:,1]>.968)&(s.cen[:,1]<1.013)&(s.rr<.064)&(s.cen[:,2]<.09)); s.kill((s.lab==SKN)&(a_>98)&(a_<140)&(s.cen[:,1]>1.105)&(np.hypot(s.cen[:,0]-x0,s.cen[:,2]-.002)<.127)&(np.abs(s.cen[:,0]-x0)<.121)); s.kill((s.lab==SKN)&(np.abs(s.cen[:,0]-x0)>.1165)&(s.cen[:,1]>1.052)&(s.cen[:,1]<1.17)&(s.cen[:,2]<.052)); bowl(s); s.snap(); s.matte(); s.smooth_skin(); v_=np.unique(o.F[(s.lab==SKN)&s.keep]); q_=s.P[v_]; q_=v_[(np.abs(q_[:,0]-x0)>.08)&(np.abs(q_[:,0]-x0)<.1175)&(q_[:,2]>.008)&(q_[:,2]<.075)&(q_[:,1]>1.055)&(q_[:,1]<1.150)]; s.N[q_]=unit(unit((s.P[q_]-[x0,1.11,-.012])*[1.,.55,1.])*.9+s.N[q_]*.1); zl=[(-.044,.955),(-.045,.86),(-.055,.76),(-.066,.66),(-.071,.612)]; zr=[(.042,.955),(.045,.86),(.053,.76),(.066,.66),(.073,.612)]; XL,XR=line(zl),line(zr)
    graft_ear(s,(.1275,1.108,.009),.93)
    white=lambda c:(luma(c)>.62)&(sat(c)<.24); grn=lambda c:(c[:,1]>c[:,0]*1.12)&(c[:,1]>c[:,2]*1.12); tee=lambda P:(P[:,2]>.0)&(P[:,0]>XL(P[:,1])+.004)&(P[:,0]<XR(P[:,1])-.004)&(P[:,1]>.612)&(P[:,1]<.975)
    s.regroup(['3d6b35','e0a030','3a2a2c','f1e8dc'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.60)&(P[:,1]<1.02)&(np.abs(P[:,0]-x0)<.21),h=.0028); s.regroup(['3b3438','e0a030'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.16)&(P[:,1]<.60),h=.0030)
    s.refill(lambda P,N,c,L:tee(P)&(~white(c)),lambda P,N,c,L:white(c)&(P[:,1]<.99)&(P[:,1]>.6)&(P[:,2]>0),h=.012); split(s,XL,XR,.612,.955,white,grn); s.neckfix(.976,1.0,grn,'f5f1ea',ylow=.066,txw=.043,ribw=.010); T_=o.texel(0)[3]; og=grn(s.col)[T_]; dk=(luma(s.col)<.30)[T_]
    box_=lambda P:(P[:,1]>.905)&(P[:,1]<1.005)&(np.abs(P[:,0]-x0)<.115)&(P[:,2]>-.05)
    wy=lambda y_:np.interp(y_,[.90,.925,.955,.970,.985,1.0],[.044,.0445,.0465,.0500,.0530,.0530]); wz=lambda y_:np.interp(y_,[.90,.925,.950,.962,.972,1.0],[.044,.0445,.0455,.0425,.034,.026])
    s.refill(lambda P,N,c,L:box_(P)&~dk&(L!=HAIR)&(np.abs(P[:,0]-x0)>wy(P[:,1])-.0015)&~grn(c)&(s.rad(P)[0]>.050)&(P[:,1]>.925),lambda P,N,c,L:og&grn(c)&(P[:,1]>.88),h=.012); s.paint(lambda P,N,c:((tee(P)|((P[:,2]>.0)&(P[:,1]>.90)&(P[:,1]<.985)&(np.abs(P[:,0]-x0)<.05)))*white(c)*.75,np.tile(hx('f5f1ea'),(len(c),1))*np.clip(luma(c)/np.median(luma(c[tee(P)&white(c)])),.86,1.03)[:,None])); s.kill((s.rr>.034)&(s.rr<.066)&(s.cen[:,1]>.970)&(s.cen[:,1]<1.004)&~grn(s.col)&(s.lab!=HAIR)&(np.abs(s.fn[:,1])>.25)&(s.cen[:,2]<.075)); nz=s.r.j['Neck'][2]; WN_=s.r.mix(lambda P:dict(Neck=.6+0*P[:,0],Spine2=.4*ss(.99,.96,P[:,1])+1e-3,Head=.6*ss(.99,1.03,P[:,1]))); g=S(); g.cone((0,.94,nz-.002),(0,1.045,nz+.004),.0405,.0405).cone((0,1.016,nz+.010),(0,1.046,nz+.022),.034,.053,k=.014); s.kill((s.lab==SKN)&(s.cen[:,1]<1.041)&(s.cen[:,1]>.99)&(np.hypot(s.cen[:,0]-x0,s.cen[:,2]-nz-.008)<.0505)); fil(s,g,(-.075,.94,-.075),(.075,1.05,.085),.004,340,lambda q:(np.tile(s.f.skinm*[.975,.955,.945],(len(q.P),1)),.62),s.r.mix(lambda P:dict(Neck=.6+0*P[:,0],Spine2=.4*ss(.99,.96,P[:,1])+1e-3,Head=.6*ss(.99,1.03,P[:,1]))),mat='skin',ao=.25); s.collar(.979,1.003,'f5f1ea',r=.0455,h=.013,th=.0050,W=WN_)
    for z in(zl,zr): s.ribbon(z,.0125,.0030,zipper('e2a531',70),dens=1.1)
    s.refill(lambda P,N,c,L:(np.abs(P[:,0]-x0)>.165)&(np.abs(P[:,0]-x0)<.392)&(P[:,1]>.82)&~white(c)&~grn(c)&(luma(c)>.55),lambda P,N,c,L:(np.abs(P[:,0]-x0)>.16)&(np.abs(P[:,0]-x0)<.40)&(P[:,1]>.8)&white(c),h=.016,flat=False,var=.03);     f_=s.topo((x0-.075,x0+.075),(.90,1.0),'F',1500,(s.cen[:,2]>-.01)&(s.cen[:,1]<1.004)&(s.lab!=HAIR),up=.0030); nu,nv_=21,11; u_=np.linspace(-1,1,nu); G=[] # T 恤领口一片：盖住帽兜和 T 恤犬牙交错的地方
    for t in np.linspace(0,1,nv_): y0_=.910+t*(.977-.910); X_=u_*wz(y0_+.006*t); Y_=y0_-t*.004*np.clip(np.abs(X_)/.046,0,1.25)**2; p_,_=f_(X_+x0,Y_,.0011*(1-np.abs(u_)**8)+.0002); G.append(p_)
    v,nv,f,st=grid_mesh(np.array(G),False); f=fixw(v,f,np.tile([0,.2,1.],(len(v),1))) if False else f; sgn=np.sign(np.median(nv[:,2])); f=f if sgn>0 else f[:,::-1].copy(); nv=nv*sgn; s.add(part('yoke',(v,nv,f,st),lambda q:(np.tile(hx('f5f1ea'),(len(q.P),1))*(1-.05*ss(.9,1.,np.abs(q.st[:,1]*2-1)))[:,None],.88),s.nearW((s.cen[:,1]<1.0)&(s.lab!=HAIR)&(s.cen[:,1]>.90)&(s.cen[:,2]>0)),dens=1.1,ao=.35,cast=False))
    dm=S(); dm.ell((0,.954,nz+.004),(.060,.026,.056)); fil(s,dm,(-.09,.92,-.08),(.09,.99,.10),.004,600,lambda q:(np.tile(hx('f5f1ea'),(len(q.P),1)),.88),s.r.rigid('Spine2'),name='teedome',ao=.35)
    s.iron(x0+.003,.797,.024); s.iron(.090,.318,.028); s.refill(lambda P,N,c,L:grn(c)&(P[:,1]>.596)&(P[:,1]<.634)&(np.abs(P[:,0]-x0)<.115)&(P[:,2]>.03)&white(s.col)[s.o.texel(0)[3]],lambda P,N,c,L:white(c)&(P[:,1]>.59)&(P[:,1]<.66),h=.012)
    s.kill(white(s.col)&(s.lab!=HAIR)&(s.lab!=SKN)&(s.cen[:,1]>.955)&(s.cen[:,1]<1.02)&(s.rr>.047)&(s.rr<.098)&(np.abs(azr(s,s.cen)[0])>30)); s.kill((s.lab==CLO)&(s.rr>.045)&(s.rr<.080)&(s.cen[:,1]>.948)&(s.cen[:,1]<.986)&(np.abs(azr(s,s.cen)[0])>30)&(np.abs(azr(s,s.cen)[0])<84)); 
    hg=grn(s.col)&(s.lab==CLO)&(s.cen[:,1]>.95)&(s.cen[:,1]<1.02)&(s.rr<.14); cowl(s,[(20,.0960,.9470,.0060),(27,.0890,.9610,.0105),(39,.0800,.9800,.0130),(51,.0745,.9930,.0135),(63,.0705,1.0010,.0130),(80,.0690,1.0100,.0120),(100,.0690,1.0170,.0110),(120,.0720,1.0260,.0100),(145,.0770,1.0320,.0085),(180,.0790,1.0340,.0080)],np.median(s.col[hg],0)*1.02,s.nearW(hg,all_=True),open_=True,tri=1300)
    s.decal(bear('a5632f',clover=True),bearshape,x0-.002,.835,.031,lift=.0013,keep=tee(s.cen)&(s.fn[:,2]>.2)); return s
def paipai():
    s=Fix('paipai'); x0=s.x0; P,c=s.cen,s.col; s.kill((P[:,0]-x0<-.140)&(P[:,1]>.49)&(P[:,1]<.725)&(P[:,2]<-.045)&~((c[:,0]>c[:,2]*1.35)&(luma(c)<.62))); s.kill((P[:,0]-x0<-.108)&(P[:,1]>.48)&(P[:,1]<.75)&(P[:,2]<-.02)&(luma(c)>.60)&(c[:,2]>c[:,0]*.72)&(P[:,0]-x0>-.24)); s.eyekill(1.5,.02); s.crumbs(); s.lab[(s.lab==HAIR)&(np.abs(P[:,0]-x0)>.128)&(P[:,1]>1.10)&(P[:,1]<1.30)&(luma(c)>.30)&(c[:,0]<c[:,1]*1.55)]=CLO; tan_=(P[:,1]>1.09)&(c[:,0]>c[:,1]*1.60); s.lab[tan_&(s.lab==CLO)]=HAIR; tp_=(s.lab!=SKN)&(np.abs(P[:,0]-x0)>.066)&(np.abs(P[:,0]-x0)<.138)&(P[:,1]>.915)&(P[:,1]<.962)&(P[:,2]>-.012)&(s.fn[:,1]>.45); s.snap(); tp_&=(c[:,2]<c[:,1]*.93)&(c[:,1]>.20); hr_=(P[:,1]>1.09)&(c[:,0]>c[:,1]*1.60)&(luma(c)<.42); s.refill(lambda P,N,c,L:(((np.abs(P[:,0]-x0)>.128)&(L==CLO))|((np.abs(P[:,0]-x0)>.150)&(P[:,1]>1.140)))&~hr_[s.o.texel(0)[3]]&(P[:,1]>1.10)&(P[:,1]<1.30)&(luma(c)<.56)&(c[:,0]>c[:,1]),lambda P,N,c,L:(P[:,1]>1.10)&(P[:,1]<1.30)&(L==CLO)&(luma(c)>.5),h=.02,flat=False); s.matte(); s.smooth_skin(); s.opt['dropCharm']=True
    pink=lambda c:(c[:,0]>.6)&(c[:,0]-c[:,1]>.2)&(c[:,2]>c[:,1]*.92); white=lambda c:(luma(c)>.70)&(sat(c)<.20); zl=[(-.037,.925),(-.041,.86),(-.045,.78),(-.052,.70),(-.064,.625)]; zr=[(.032,.925),(.037,.86),(.041,.78),(.050,.70),(.066,.625)]; XL,XR=line(zl),line(zr)
    s.regroup(['ee8ca0','a27a52','4a4642','f3eee6'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.60)&(P[:,1]<.975)&(np.abs(P[:,0]-x0)<.33),h=.0028); split(s,XL,XR,.615,.930,white,pink); s.neckfix(.914,.945,pink,'f6f1e8',ylow=.050,lining=False,txw=.030,ribw=.009); s.collar(.918,.949,'f6f1e8'); s.refill(lambda P,N,c,L:isskin(c)&(np.abs(P[:,0]-x0)<.046)&(P[:,1]<np.where(np.abs(P[:,0]-x0)>.020,.922,.9135))&(P[:,1]>.86)&(P[:,2]>.0),lambda P,N,c,L:white(c)&(P[:,1]>.7)&(P[:,1]<.92)&(P[:,2]>0),h=.012); s.refill(lambda P,N,c,L:(np.abs(P[:,0]-x0)>.072)&(np.abs(P[:,0]-x0)<.150)&(P[:,1]>.885)&(P[:,1]<.975)&(luma(c)>.66)&(c[:,0]-c[:,2]>.13)&~pink(c),lambda P,N,c,L:(np.abs(P[:,0]-x0)>.072)&(P[:,1]>.80)&(luma(c)<.62)&(luma(c)>.40)&(c[:,0]>c[:,2]*1.3)&~pink(c),h=.012,flat=False)
    s.paint(lambda P,N,c:((pink(c)&(P[:,1]<.612)&(P[:,1]>.12)).astype(float)*.9,np.clip(c*[.84,.60,.70],0,1)))
    for z in(zl,zr): s.ribbon(z,.0095,.0026,zipper('f5c4cd',62,'fff8f2'),dens=1.)
    og=s.col; ax_=lambda P:np.abs(P[:,0]-x0); dk_=(luma(og)<.44)&(sat(og)<.17); sb=lambda P,N,c,T:(ax_(P)>.066)&(ax_(P)<.155)&(P[:,1]>.70)&(P[:,1]<.955)&(P[:,2]>.0)&(s.lab[T]==CLO)
    s.duo(sb,lambda P,N,c,T:~pink(c),'a87e56',lambda P,N,c,T:pink(c)&(c[:,0]>.8)); s.duo(lambda P,N,c,T:sb(P,N,c,T)&(P[:,1]>.845)&(P[:,1]<.910)&~pink(c),lambda P,N,c,T:dk_[T]&(P[:,1]>.846)&(P[:,1]<.891),'5a524c',h=.0026,sg=1.3)
    s.refill(lambda P,N,c,L:tp_[s.o.texel(0)[3]],lambda P,N,c,L:(ax_(P)>.066)&(ax_(P)<.155)&(P[:,1]>.86)&(P[:,1]<.96)&(P[:,2]>.0)&(c[:,0]>c[:,2]*1.25)&(c[:,2]<c[:,1]*.90)&(luma(c)>.40)&(luma(c)<.70),h=.014,flat=False)
    bx_=(P[:,0]>-.155)&(P[:,0]<-.108)&(P[:,1]>.762)&(P[:,1]<.830)&(P[:,2]<-.094)&(P[:,2]>-.135); bc_=np.median(c[bx_&(luma(c)>.45)],0); s.kill(bx_&(luma(c)<.47)); s.crumbs(A=4e-4); s.refill(lambda P,N,c,L:bx_[s.o.texel(0)[3]]&(luma(c)<.44),lambda P,N,c,L:(P[:,0]<-.09)&(P[:,1]>.74)&(P[:,1]<.85)&(P[:,2]<-.08)&(luma(c)>.46)&~pink(c),h=.014,flat=False); pg=S(); pg.ell((-.1060,.797,-.0825),(.022,.032,.010),R=rot('y',-48)); fil(s,pg,(-.17,.74,-.14),(-.08,.86,-.05),.004,200,lambda q:(np.tile(bc_,(len(q.P),1)),.88),s.r.rigid('Spine2'),name='bagplug',ao=.2); s.iron(-.148,.658,.020); s.kill((P[:,0]>.057)&(P[:,0]<.088)&(P[:,1]>.545)&(P[:,1]<.624)&(P[:,2]>.120)&~pink(c)&((P[:,1]<.606)|(P[:,2]>.140))); bx=S(); bx.box((.0668,.612,.1465),(.0052,.0055,.0028),.002).box((.0675,.5945,.1480),(.0042,.0130,.0016),.0014); fil(s,bx,(.05,.57,.13),(.085,.63,.16),.0015,260,lambda q:(np.tile(hx('e9d3b0'),(len(q.P),1)),.5),s.nearW((np.abs(P[:,0]-.066)<.02)&(np.abs(P[:,1]-.625)<.02)&(P[:,2]>.08)),name='pull',dens=1.2,ao=.3)
    pk_=lambda P:(P[:,0]-x0>.055)&(P[:,0]-x0<.175)&(P[:,1]>.585)&(P[:,1]<.70)&(P[:,2]>.075); s.refill(lambda P,N,c,L:pk_(P)&(c[:,1]>c[:,2]*.985)&(c[:,0]>c[:,1]*1.27),lambda P,N,c,L:pk_(P)&(c[:,2]>c[:,1]*1.0)&pink(c)&(c[:,0]>.85),h=.012,flat=False)
    g=S(); C=np.array([-.158,.600,-.118]); cp=S(); cp.ell(C+[0,.018,0],(.036,.030,.034),k=0); cp.plane((0,-1,0),-(C[1]+.010),comb=2,k=.008); bd=S(); bd.ell(C+[0,-.012,0],(.0235,.028,.0225)); W=s.r.rigid('Spine2')
    def cap(q): p=q.P-C-[s.x0,0,0]; r=np.tile(hx('f26d7e'),(len(p),1)); dots=[(-.034,.026,.006),(-.012,.046,.006),(-.018,.030,.030),(-.018,.030,-.022),(.012,.044,-.004),(.024,.028,.018),(.022,.030,-.020),(.004,.030,.032)]; d=np.min([np.linalg.norm(p-np.array(a),axis=1)/w for a,w in zip(dots,(.0085,.0075,.0075,.0075,.008,.007,.007,.0075))],0); r=mixc(r,hx('fff6ea'),ss(1.05,.95,d)); return mixc(r,hx('ffe3cf'),ss(.0125,.0105,p[:,1])),.62
    def bod(q):
        p=q.P-C-[s.x0,0,0]; r=np.tile(hx('fff1dd'),(len(p),1)); u,v=p[:,2],p[:,1]; f=p[:,0]<0
        for a in(-.009,.009): r=mixc(r,hx('2e1c18'),f*ss(.0036,.0028,np.hypot(u-a,v+.010))); r=mixc(r,hx('f59a92'),f*.7*ss(.0040,.0022,np.hypot(u-a*1.65,v+.0165)))
        sm=np.abs(v+.0165+np.sqrt(np.maximum(.0045**2-u**2,0))*.6); return mixc(r,hx('2e1c18'),f*(np.abs(u)<.0045)*ss(.0011,.0006,sm)),.62
    for q,pp,t in((cp,cap,420),(bd,bod,320)): v,n,f=q.mesh(C-.05,C+.06,.003,tri=t); s.add(part('charm',((v+[s.x0,0,0]).astype(np.float32),n,f),pp,W,dens=1.2,mat='plain'))
    r=[(C[0]+.002,C[1]+.046,C[2]),(C[0]+.010,C[1]+.066,C[2]+.002),(C[0]+.026,C[1]+.084,C[2]+.004)]; Q=cat(np.array(r),8)+[s.x0,0,0]; s.add(part('cord',sweep(Q,ring(6),.0024,.0024,(0,0,1)),plain('b98a4a',.5),W,dens=.5)); return s
def youyou():
    s=Fix('youyou'); s.opt['spread']=7; x0=s.x0; c=s.col; P=s.cen; r=s.rr; red=lambda c:(c[...,0]>.42)&(c[...,1]<c[...,0]*.42)&(c[...,2]<c[...,0]*.42)
    st=(P[:,1]>.848)&(P[:,1]<.905)&(r>.095)&~red(c)&(np.abs(P[:,0]-x0)>.09); tan=(~red(c))&(c[:,0]>c[:,1])&(c[:,1]>c[:,2])&(P[:,1]>.848)&(r>.082)&(c[:,0]<.74)&~isskin(c); s.lab[st|tan]=HAIR
    # 帽兜里面、后颈的碎片全拆，换成一整片里衬 + 往下延的后脑头发
    s.kill((s.lab!=SKN)&(P[:,2]<.040)&(P[:,1]>.812)&(P[:,1]<.893)&(r<.098)&((s.out<.15)|(r<.075)|(P[:,1]>.868))&((s.lab!=HAIR)|(r<.080))); s.kill((s.lab!=SKN)&(s.lab!=HAIR)&(P[:,1]>.874)&(P[:,2]<.06)); s.crumbs();  s.snap(); s.refill(lambda P,N,c,L:(L==HAIR)&(P[:,1]<.93)&(P[:,1]>.80)&(np.abs(P[:,0]-x0)>.085)&(luma(c)>.27),lambda P,N,c,L:(L==HAIR)&(P[:,1]>.90)&(luma(c)<.27)&(luma(c)>.12),h=.02,flat=False); s.matte(); s.neckfix(.820,.85,red,'f7f4ee',ylow=.07,rn=.050); s.collar(.826,.850,'f7f4ee',h=.016,th=.0056); s.refill(lambda P,N,c,L:(P[:,2]>.02)&(P[:,1]>.775)&(P[:,1]<.826)&(np.abs(P[:,0]-x0)<.058)&(s.rad(P)[0]>.050)&~red(c),lambda P,N,c,L:red(c)&(P[:,2]>.0)&(c[:,0]>.6),h=.012,flat=False); s.smooth_skin()
    R=lambda P,N,c,L:red(c)&(P[:,1]>.7)&(c[:,0]>.75)
    s.refill(lambda P,N,c,L:(P[:,2]>0)&((np.hypot(P[:,0]-x0,P[:,1]-.768)<.031)|(np.hypot(np.abs(P[:,0]-x0)-.054,(P[:,1]-.768))<.021)),R,h=.012); s.refill(lambda P,N,c,L:(P[:,2]<0)&(np.hypot(np.abs(P[:,0]-x0)-.031,P[:,1]-.806)<.021),R,h=.012)
    s.hidden(-.085,.090,.57,.785,red); must=lambda c:(c[:,0]>c[:,1]*1.15)&(c[:,1]>c[:,2]*1.7)&(c[:,1]>.30); s.refill(lambda P,N,c,L:(P[:,2]<-.06)&(P[:,1]>.55)&(P[:,1]<.80)&(np.abs(P[:,0]-x0)<.13)&red(c)&(P[:,1]<.775),lambda P,N,c,L:must(c)&(P[:,2]<-.05),h=.012)
    nz=s.r.j['Neck'][2]; g=S(); g.cone((0,.79,nz+.002),(0,.915,nz+.004),.036,.036); fil(s,g,(-.06,.79,-.05),(.06,.92,.09),.004,260,lambda q:(np.tile(s.f.skinm,(len(q.P),1)),.62),s.r.mix(lambda P:dict(Neck=.6+0*P[:,0],Spine2=.4*ss(.86,.82,P[:,1])+1e-3,Head=.6*ss(.85,.90,P[:,1]))),mat='skin',ao=.3)
    s.kill((P[:,1]>.690)&(P[:,1]<.742)&(np.abs(P[:,0]-x0)<.055)&(P[:,2]>.122)&~red(s.col)&(luma(s.col)<.55))
    blu=(c[:,2]>c[:,0]*1.05)&(P[:,1]>.42)&(P[:,1]<.56); jc=np.median(s.col[blu&(luma(c)<.62)],0); pl=S(); pl.loft([(.488,0,.018,.120,.050),(.505,0,.020,.122,.058),(.525,0,.026,.118,.070),(.558,0,.030,.112,.076)],cap=.012); fil(s,pl,(-.14,.47,-.07),(.14,.57,.13),.006,520,lambda q:(jc*(1+.16*(noise(q.P,520)-.5)+.10*(noise(q.P,90)-.5))[:,None],.9),s.nearW(blu,all_=True),name='plug',ao=.15); p2=S(); p2.loft([(.568,0,.022,.104,.076),(.60,0,.026,.104,.078),(.64,0,.030,.096,.076)],cap=.015); fil(s,p2,(-.13,.55,-.09),(.13,.66,.13),.006,260,lambda q:(np.tile(hx('b52a1a'),(len(q.P),1)),.9),name='plug2',ao=.2)
    hw=s.nearW(red(c)&(P[:,1]>.80)&(P[:,1]<.87)&(s.lab==CLO),all_=True); lining(s,red,None,lambda a:.832,rmax=.150,rc=.040,a0=94,a1=14,nape=True)
    cowl(s,[(0,.068,.808,.0195),(15,.072,.813,.0205),(30,.080,.8245,.0225),(45,.0845,.832,.0240),(60,.0875,.838,.0245),(75,.0895,.842,.0245),(90,.089,.845,.0225),(105,.0895,.853,.018),(118,.0945,.862,.014),(130,.099,.867,.0105),(145,.106,.871,.008),(162,.109,.874,.007),(180,.109,.875,.007)],'df3e27',hw,old=(s.lab!=SKN)&~(ishair(c)&(luma(c)<.24)&(P[:,1]>.845)))
    trimneck(s,('lining','cowl'),.050)
    k=S(); k.ell((0,.900,-.036),(.086,.052,.064)).ell((0,.872,-.050),(.060,.030,.040),k=.03); 
    def nap(q): a=np.arctan2(q.P[:,0]-x0,-(q.P[:,2]+.0)); st_=noise(np.c_[a*16,q.P[:,1]*6,0*a],1.)-.5; return s.hairm*(1.0+.34*st_)[:,None],.60
    fil(s,k,(-.1,.82,-.13),(.1,.96,.04),.005,300,nap,s.r.rigid('Head'),name='nape',ao=.6)
    H=__import__('head').Hair(type('h',(),dict(hw=.115,H=.29,chin=s.chin,cz=0,rig=s.r,x0=x0,face0=None))(),tilt=14,rad=(.1,.1,.1),seed=3); H.C=V(0,.90,-.02)
    hb=np.nonzero((s.lab==HAIR)&s.keep&(P[:,2]<.0)&(P[:,1]>.900)&(P[:,1]<1.03)&(np.abs(P[:,0]-x0)<.14))[0]; aa=np.arctan2(P[hb,0]-x0,-(P[hb,2]+.02)); rb=np.hypot(P[hb,0]-x0,P[hb,2]+.02)
    def rh(a,y): m=(np.abs(aa-a)<.28)&(np.abs(P[hb,1]-y)<.012); return np.percentile(rb[m],80) if m.sum()>3 else np.nan
    rn_=np.random.default_rng(8)
    for j,a_ in enumerate(np.linspace(-88,88,19)): # 从后脑的头发里顺下来，长短错开，盖住接缝
        a=np.radians(a_); y0=.985+rn_.uniform(-.018,.018); y1=(.866,.884,.858,.876)[j%4]+.012*abs(np.sin(a)); Y=np.linspace(y0,y1,9); r1=np.array([rh(a,y) if y>.915 else np.nan for y in Y]); el=np.hypot(np.sin(a)*.088,np.cos(a)*.066+.016)*np.sqrt(np.clip(1-((Y-.900)/.060)**2,.15,1)); r1=np.where(np.isnan(r1),el,np.maximum(r1,el*.9)); r1=np.convolve(np.pad(r1,2,'edge'),np.ones(5)/5,'valid')+np.r_[-.006,-.001,.0015,.002,.002,.002,.002,.001,.0]; sw=rn_.uniform(-.09,.09)*np.linspace(0,1,9)**1.5; an=a+sw; P_=np.c_[np.sin(an)*r1,Y,-.02-np.cos(an)*r1]; H.lock(None,None,None,rn_.uniform(.0115,.0185),.0070,n=14,P=P_,N=[(np.sin(a),.10,-np.cos(a))]*9,root=.30,blunt=.45,tip=.9)
    s.add(H.part(tohex(np.array(s.hairm)*.98),tipc=tohex(np.clip(np.array(s.hairm)*1.12,0,1)),dens=.7,rough=.72,name='napelock'))
    s.refill(lambda P,N,c,L:(np.abs(P[:,0]-x0)>.255)&(np.abs(P[:,0]-x0)<.345)&~red(c)&(luma(c)>.55)&(L!=SKN)&(sat(c)<.42),lambda P,N,c,L:red(c)&(np.abs(P[:,0]-x0)>.24),h=.012,flat=False)
    s.kill(~red(c)&(np.abs(P[:,0]-x0)>.108)&(P[:,1]<.650)&(P[:,1]>.50)&(P[:,2]>.0)&(c[:,1]>c[:,0]*.50)&(luma(c)<.55)&(c[:,0]>c[:,2]*1.3)&(np.abs(P[:,0]-x0)<.2)); s.refill(lambda P,N,c,L:(np.abs(P[:,0]-x0)>.085)&(np.abs(P[:,0]-x0)<.165)&(P[:,1]>.50)&(P[:,1]<.655)&(P[:,2]>.0)&~red(c)&(L==CLO)&(c[:,0]>c[:,2]*1.1),lambda P,N,c,L:red(c)&(P[:,1]>.5)&(c[:,0]>.7),h=.012,flat=False); s.over=s.panel((-.066,.066),(.662,.812),loose=.010,fit=red(c)&(np.abs(np.abs(P[:,0]-x0)-.034)>.010),skip=(np.abs(P[:,0]-x0)>.040)&~red(c)&(c[:,1]>c[:,0]*.5)&(sat(c)>.12))
    ax0=np.abs(P[:,0]-x0); dz0=P[:,2]-s.over(P[:,0],P[:,1],0.)[0][:,2]; s.kill((ax0<.0640)&(P[:,1]>.703)&(P[:,1]<.808)&(np.abs(dz0)<.022)&(P[:,2]>.05)&~((c[:,2]<c[:,0]*.45)&(c[:,1]>c[:,0]*.5))&(luma(c)>.36)&(s.lab!=HAIR)); sk_=s.keep&red(c)&(ax0>.042)&(ax0<.082)&(P[:,1]>.692)&(P[:,1]<.822)&(P[:,2]>.05)&(s.lab==CLO); vs=np.setdiff1d(np.unique(s.o.F[sk_]),np.unique(s.o.F[s.keep&~sk_&~red(c)])); q_=s.P[vs]; pf_,nf_=s.over(q_[:,0],q_[:,1],0.); dz_=q_[:,2]-pf_[:,2]; w_=(ss(.020,.012,np.abs(dz_))*ss(.086,.074,np.abs(q_[:,0]-x0))*ss(.830,.816,q_[:,1])*ss(.684,.694,q_[:,1]))[:,None]; w_*=((dz_>-.0165)|(np.abs(q_[:,0]-x0)<.064))[:,None]; s.P[vs]=q_*(1-w_)+(pf_-nf_*.0022)*w_; s.N[vs]=unit(s.N[vs]*(1-w_)+nf_*w_); s.o.P=s.P
    for sg in(-1,1):
        jh,jf=s.r.j['LeftHand' if sg>0 else 'RightHand'],s.r.j['LeftForeArm' if sg>0 else 'RightForeArm']; ra_=lambda P:(lambda t:np.hypot(P[:,1]-(jf[1]+(jh[1]-jf[1])*t),P[:,2]-(jf[2]+(jh[2]-jf[2])*t)))((P[:,0]-jf[0])/(jh[0]-jf[0])); ed=.3285 if sg>0 else .3325
        s.refill(lambda P,N,c,L:((P[:,0]-x0)*sg>.290)&((P[:,0]-x0)*sg<ed)&(ra_(P)>.0194)&~red(c),lambda P,N,c,L:red(c)&((P[:,0]-x0)*sg>.26)&(c[:,0]>.6),h=.010,flat=False)
        cf_=red(c)&((P[:,0]-x0)*sg>.300)&((P[:,0]-x0)*sg<.334); at=lambda x_:(lambda t:(x_,jf[1]+(jh[1]-jf[1])*t,jf[2]+(jh[2]-jf[2])*t))((x_-jf[0])/(jh[0]-jf[0])); cu=S(); cu.cyl(at(sg*(ed-.0115)),.0238,.0105,.0030,R=rot('z',90)); fil(s,cu,(min(at(sg*.28)[0],at(sg*.35)[0]),jh[1]-.04,jh[2]-.04),(max(at(sg*.28)[0],at(sg*.35)[0]),jh[1]+.04,jh[2]+.04),.0025,220,lambda q:(np.tile(hx('a82a1c'),(len(q.P),1)),.9),s.nearW(cf_,all_=True),name='cuffin',ao=.1)
        s.iron(x0+sg*.054,.768,.024); s.iron(x0+sg*.029,.796,.023,'B')
        s.refill(lambda P,N,c,L:(P[:,2]>.03)&(P[:,1]>.712)&(P[:,1]<.826)&(np.abs(P[:,0]-x0-sg*np.interp(P[:,1],[.72,.80],[.030,.037]))<.0135),lambda P,N,c,L:R(P,N,c,L)&(P[:,2]>.03),h=.012)
        Lp=[(a-.0024+x0*0,b) for a,b in ((sg*.0300,.812),(sg*.0318,.790),(sg*.0338,.770),(sg*.0345,.752))]; s.ribbon(Lp,.0072,.0044,lambda q:(lambda t:(mixc(np.tile(hx('fff1d6'),(len(t),1))*(1-.08*(np.sin(q.P[:,1]*2400+q.P[:,0]*1800)>0))[:,None],hx('8a5a34'),ss(.7620,.7605,q.P[:,1])),.8))(q.P),dens=1.2,name='cord',lift=.0016)
    og=s.col; ax_=lambda P:np.abs(P[:,0]-x0); sb=lambda P,N,c,T:(ax_(P)>.046)&(ax_(P)<.155)&(P[:,1]>.60)&(P[:,1]<.850)&(P[:,2]>np.where(ax_(P)>.10,.012,-.03))&(s.lab[T]==CLO)&(s.rr[T]>.05); ro=(og[:,0]>og[:,1]*1.9)&(og[:,0]>.42); s.duo(sb,lambda P,N,c,T:(np.abs(ax_(P)-np.interp(P[:,1],[.70,.72,.74,.76,.78,.80,.83],[.106,.100,.092,.087,.081,.077,.074]))<.0120)&(P[:,2]>.105)&(P[:,1]>.735)&(P[:,1]<.79),'a3752b',lambda P,N,c,T:red(c)&(c[:,0]>.6),h=.0034); 
    s.refill(lambda P,N,c,L:(ax_(P)>.030)&(ax_(P)<.095)&(P[:,1]>.800)&(P[:,1]<.835)&(P[:,2]>.075)&(L==CLO)&~red(c)&~((c[:,2]<c[:,0]*.45)&(c[:,1]>c[:,0]*.5)),lambda P,N,c,L:red(c)&(P[:,1]>.78)&(c[:,0]>.7),h=.010,flat=False)
    X_=P[:,0]-x0; tn_=(og[:,0]>og[:,1]*1.1)&(og[:,1]>og[:,2]*1.5)&(og[:,1]>.22)&~ro; s.kill(tn_&(P[:,1]>.625)&(P[:,1]<.700)&(np.abs(X_)>.080)&(np.abs(X_)<.135)&(P[:,2]>.0)&(s.lab==CLO)); straps(s,[(41,.806,.092),(40,.794,.113),(39.5,.782),(40.5,.768),(43,.744),(48,.720),(58,.698),(74,.676),(94,.658),(114,.642)],.041,'ab7c30','5a4030',s.keep&(s.lab==CLO)&(np.abs(X_)<.150)&(P[:,2]>-.06)&(P[:,1]>.61)&(np.abs(X_)<.124))
    s.decal(compass(),circle,x0-.001,.752,.0205,lift=.0016,keep=red(s.col)|((s.cen[:,1]>.735)&(np.hypot(s.cen[:,0]-x0,s.cen[:,1]-.768)<.026))); s.over=None; return s
def cuff(s,sg,ed,r,skr,col,iscol):
    "袖口里塞一个同色的底：挡住袖子里面的碎边。ed 袖口边的 |x|，r 半径，skr 手腕半径"
    x0=s.x0; jh,jf=s.r.j['LeftHand' if sg>0 else 'RightHand'],s.r.j['LeftForeArm' if sg>0 else 'RightForeArm']; at=lambda x_:(lambda t:np.array([x_,jf[1]+(jh[1]-jf[1])*t,jf[2]+(jh[2]-jf[2])*t]))((x_-jf[0])/(jh[0]-jf[0])); ra=lambda P:(lambda t:np.hypot(P[:,1]-(jf[1]+(jh[1]-jf[1])*t),P[:,2]-(jf[2]+(jh[2]-jf[2])*t)))((P[:,0]-jf[0])/(jh[0]-jf[0]))
    s.refill(lambda P,N,c,L:((P[:,0]-x0)*sg>ed-.035)&((P[:,0]-x0)*sg<ed)&(ra(P)>skr)&~iscol(c),lambda P,N,c,L:iscol(c)&((P[:,0]-x0)*sg>ed-.06)&((P[:,0]-x0)*sg<ed+.01),h=.010,flat=False)
    q=(s.cen[:,0]-x0)*sg; m=iscol(s.col)&(q>ed-.03)&(q<ed+.006); C=at(x0+sg*(ed-.0115)); cu=S(); cu.cyl(C,r,.0105,.0030,R=rot('z',90)); fil(s,cu,C-.045,C+.045,.0025,220,lambda q:(np.tile(hx(col),(len(q.P),1)),.9),s.nearW(m,all_=True),name='cuffin',ao=.1)
def oudi():
    s=Fix('oudi'); s.opt['spread']=5; x0=s.x0; nz_=s.r.j['Neck'][2]; P=s.cen; c=s.col; grn=lambda c:(c[...,1]>c[...,0]*1.15)&(c[...,1]>c[...,2]*1.3); X=P[:,0]-x0
    s.eyekill(2.0,.03); dz_=P[:,2]-s.f.at(P[:,0],P[:,1],s.f.Zs); s.kill((np.abs(dz_)<.0045)&(s.lab!=CLO)&(np.abs(X)<.074)&(P[:,1]>1.030)&(P[:,1]<1.084)&(P[:,2]>.095)); s.kill((s.lab==SKN)&(P[:,1]>1.034)&(P[:,1]<1.078)&(P[:,2]>.105)&(P[:,0]>-.012)&(P[:,0]<.062)); s.kill((s.lab==HAIR)&(P[:,2]>.10)&(P[:,1]>1.030)&(P[:,1]<1.067)&(P[:,0]>.056)&(P[:,0]<.068)&(s.fn[:,0]<-.2)); s.kill((s.lab==HAIR)&(P[:,2]>.10)&(P[:,2]<.1285)&(P[:,1]>1.034)&(P[:,1]<1.056)&(P[:,0]>-.040)&(P[:,0]<-.018)); s.kill((s.lab==HAIR)&(P[:,2]>.108)&(P[:,1]<1.106)&(P[:,1]>1.025)&(P[:,0]<.0405)&(P[:,0]>np.interp(P[:,1],[1.03,1.045,1.06,1.08,1.10],[-.004,-.001,.003,.009,.017]))); r_,A_=s.comps(s.lab==HAIR); s.kill((r_>=0)&(A_[np.maximum(r_,0)]<1.3e-3)&(P[:,1]>1.02)&(P[:,1]<1.085)&(P[:,2]>.05));  s.kill((P[:,1]>.866)&(P[:,1]<.95)&(X>.05)&(X<.15)&(P[:,2]>-.06)&(P[:,2]<.06)&(s.lab!=SKN)&(~ishair(c)|(c[:,1]>c[:,0]*.80)|(c[:,2]>c[:,0]*.55))); s.kill((s.lab!=SKN)&(~ishair(c))&(P[:,1]>.879)&((sat(c)>.22)|(luma(c)>.5)|(c[:,2]>c[:,0]*.98)|(c[:,1]>c[:,0]*1.02)))
    # 上身整个右半边用左半边翻过来：碎叶、尖刺一次清掉
    up=(P[:,1]>.522)&(P[:,1]<.905)&(s.lab!=SKN)&(s.lab!=HAIR)&(np.abs(X)<.345)&~((c[:,0]>c[:,1]*1.25)&(P[:,1]<.56)&(P[:,2]>-.045)&(luma(c)<.5)); L0=np.interp(P[:,1],[.535,.60,.68,.76,.825],[.068,.056,.047,.042,.038])+.004; hd=((P[:,1]>.832)|((P[:,1]>.782)&(P[:,2]<-.03)&grn(c)&(s.fn[:,2]<.2)))&(s.rr<.130); L0=np.where(hd,.03,L0); coat=up&((P[:,2]>-.045)|hd); s.kill((P[:,1]>.866)&(s.rr<.072)&(s.lab!=SKN)&(s.lab!=HAIR)&(P[:,2]<.05)); r_,A_=s.comps(s.lab==HAIR); s.lab[(r_>=0)&(A_[r_]<4e-4)&(P[:,1]<.905)]=CLO;  az_=np.degrees(np.arctan2(np.abs(X),P[:,2]-s.r.j['Neck'][2])); s.kill(grn(c)&(P[:,1]>.834)&(s.rr<.089)&(az_>18)&(az_<62)); hn_=(s.lab!=SKN)&s.keep&~grn(c)&(P[:,1]>.845)&(P[:,1]<.955)&(P[:,2]<.004)&(s.rr>.02); gm_=(s.lab==HAIR)&s.keep&(P[:,1]>.845)&(P[:,1]<.990)&(P[:,2]<.004)&(s.rr>.02)&(X<-.010); r_,A_=s.comps(gm_); s.mirror(gm_&(A_[np.maximum(r_,0)]>6e-4)&((P[:,1]<.945)|((s.fn[:,[0,2]]*np.c_[X,P[:,2]+.015]).sum(1)>-.012))&((P[:,1]<.957)|(s.rr<np.percentile(s.rr[gm_&(P[:,1]<.957)&(P[:,1]>.94)],97))),hn_&(X>=.010),name='hairmir'); k_=S(); k_.ell((0,.955,-.026),(.080,.066,.052)); fil(s,k_,(-.09,.87,-.09),(.09,1.03,.04),.005,300,lambda q:(np.tile(np.array(s.hairm)*.62,(len(q.P),1)),.9),s.r.rigid('Head'),name='nape',ao=.3); k_=S(); k_.ell((0,.788,-.058),(.062,.028,.024)); fil(s,k_,(-.08,.75,-.10),(.08,.83,-.02),.004,200,lambda q:(np.tile(hx('23861c'),(len(q.P),1)),.9),s.r.rigid('Spine2'),name='hoodgap',ao=.2); hw=s.nearW(grn(c)&(P[:,1]>.80)&(P[:,1]<.87)&(s.lab==CLO)&(X<0),all_=True); lining(s,grn,None,lambda a:.848,rc=.036,a0=94,a1=14,sag=.026,folds=.0032,sym=True,sel=X<-.02,rmax=.150); s.kill((np.abs(X)>.028)&(np.abs(X)<.050)&(P[:,1]>.830)&(P[:,1]<.848)&(P[:,2]>.006)&(P[:,2]<.050)&(s.lab==SKN)); s.kill((s.lab==SKN)&(P[:,1]>.842)&(P[:,1]<.868)&(np.abs(X)>.022)&(np.abs(X)<.042)&(P[:,2]>.015)&(P[:,2]<.055)&(np.abs(s.fn[:,1])<.45)); s.kill(grn(c)&(np.abs(s.fn[:,0])>.85)&(np.abs(X)>.030)&(np.abs(X)<.049)&(P[:,1]>.812)&(P[:,1]<.846)&(P[:,2]>.030)&(P[:,2]<.080)); s.kill(grn(c)&(s.fn[:,0]*np.sign(-X)>.35)&(np.abs(X)>.036)&(np.abs(X)<.053)&(P[:,1]>.822)&(P[:,1]<.842)&(P[:,2]>.068)&(P[:,2]<.088)); az_,r_=azr(s,P); s.kill((s.lab!=HAIR)&(np.abs(X)>.0335)&(np.abs(X)<.052)&(P[:,1]>.812)&(P[:,2]>.03)&(P[:,1]<.86))
    cowl(s,[(19,.0900,.796,.0095),(25,.0890,.803,.0150),(33,.0870,.813,.0205),(45,.0865,.826,.0240),(60,.0875,.836,.0250),(75,.0890,.842,.0245),(90,.089,.846,.0225),(105,.0905,.854,.019),(118,.0945,.862,.014),(130,.098,.868,.0105),(145,.100,.873,.008),(162,.101,.876,.007),(180,.101,.877,.007)],'2fae24',hw,open_=True,old=(s.lab!=SKN)&(s.lab!=HAIR))
    s.kill((s.lab!=SKN)&(s.lab!=HAIR)&~grn(c)&(np.abs(az_)>70)&(np.abs(az_)<150)&(r_>.05)&(r_<.135)&(P[:,1]>.812)&(P[:,1]<.90)); s.kill((s.lab!=SKN)&(s.lab!=HAIR)&(np.abs(X)>.092)&(np.abs(X)<.125)&(P[:,1]>.834)&(P[:,1]<.90)&(np.abs(az_)>62)&(np.abs(az_)<128)&(r_>.092)); sd=S(); [sd.ell((sg*.071,.808,nz_-.018),(.043,.027,.052),k=0 if sg>0 else .001) for sg in(1,-1)]; fil(s,sd,(-.13,.76,-.10),(.13,.84,.08),.004,500,lambda q:(np.tile(hx('2c9f22'),(len(q.P),1)),.88),s.nearW(grn(c)&(P[:,1]>.77)&(P[:,1]<.83)&(np.abs(X)<.15),all_=True),name='shoulder',ao=.25)
    s.kill((s.lab!=SKN)&(s.lab!=HAIR)&(r_<.080)&(np.abs(az_)<64)&(P[:,1]>.804)&(P[:,1]<.862)); dm=S(); dm.ell((0,.806,nz_+.012),(.060,.033,.060)); fil(s,dm,(-.07,.765,-.07),(.07,.85,.10),.004,500,lambda q:(np.tile(hx('f6f6f3'),(len(q.P),1)),.88),s.r.rigid('Spine2'),name='teedome',ao=.3)
    s.mirror(coat&(X<-L0+.013)&s.keep,coat&(X>=L0)); s.crumbs(A=2.5e-4)
    s.kill((P[:,1]>.862)&(c[:,2]>c[:,0]*.86)&(luma(c)<.70)&(s.lab!=SKN)); s.kill((s.lab!=SKN)&(X>.040)&(P[:,1]>.86)&(P[:,1]<.920)&(P[:,2]>-.060)&(P[:,2]<.03)&(s.rr>.045)&~grn(c)); hk_=(s.lab!=SKN)&s.keep&(X>.030)&(P[:,1]>.86)&(P[:,1]<.965)&(P[:,2]>-.075)&(P[:,2]<.03)&(s.rr>.045)&~grn(c); r_,A_=s.comps(hk_); s.kill((r_>=0)&(A_[np.maximum(r_,0)]<1.1e-3)&(P[:,1]<.945)); s.kill((P[:,1]>.845)&(P[:,1]<.882)&(s.rr>.031)&(s.rr<.075)&(P[:,2]<.02)&(s.lab!=SKN)); nz=s.r.j['Neck'][2]; g=S(); g.cone((0,.81,nz),(0,.905,nz+.004),.0345,.0360); fil(s,g,(-.06,.81,-.06),(.06,.91,.07),.004,260,lambda q:(np.where((q.P[:,1]<.8425)[:,None],hx('2f9a26'),s.f.skinm*[.97,.95,.94]),.7),s.r.mix(lambda P:dict(Neck=.6+0*P[:,0],Spine2=.4*ss(.86,.82,P[:,1])+1e-3,Head=.6*ss(.85,.90,P[:,1]))),mat='skin',ao=.3)
    ih_=ishair(c)&(P[:,1]>.862); s.lab[ih_&(s.lab==CLO)]=HAIR; s.cheeks(); s.snap(); addlocks(s,[([(.026,1.128,.096),(.024,1.103,.134),(.014,1.075,.147),(.001,1.053,.148)],.0165,.0095,(.25,.25,1)),([(.034,1.126,.094),(.034,1.098,.131),(.030,1.069,.141),(.018,1.041,.143)],.0125,.0080,(.45,.2,1))],name='banglock',rough=.55); s.refill(lambda P,N,c,L:ih_[s.o.texel(0)[3]]&((c[:,1]>c[:,0]*.80)|(c[:,2]>c[:,0]*.70)),lambda P,N,c,L:(L==HAIR)&ishair(c)&(P[:,1]>.86),h=.012,flat=False); s.matte(); s.smooth_skin(); zl=[(-.038,.825),(-.042,.76),(-.047,.68),(-.056,.60),(-.068,.535)]; zr=[(-a,b) for a,b in zl]; XL,XR=line(zl,x0),line(zr,x0); wh=lambda c:(luma(c)>.78)&(sat(c)<.12); tee=lambda P:(P[:,2]>0)&(P[:,0]>XL(P[:,1])+.004)&(P[:,0]<XR(P[:,1])-.004)&(P[:,1]>.533)&(P[:,1]<.822)
    s.refill(lambda P,N,c,L:tee(P)&~wh(c),lambda P,N,c,L:wh(c)&(P[:,2]>0)&(P[:,1]>.5)&(P[:,1]<.83),h=.014); coat=lambda P,c:(P[:,1]>.53)&(P[:,1]<.885)&(P[:,2]>-.05)&(np.abs(P[:,0]-x0)<.34)
    s.refill(lambda P,N,c,L:(L==CLO)&coat(P,c)&~tee(P)&~grn(c)&(((c[:,0]>.55)&(c[:,2]<.45)&(c[:,1]>.33))|(luma(c)>.62)),lambda P,N,c,L:grn(c)&(P[:,1]>.53),h=.010)
    s.refill(lambda P,N,c,L:(P[:,2]>0)&(P[:,0]>XL(P[:,1])-.0)&(P[:,0]<XR(P[:,1])+.010)&(P[:,1]>.541)&(P[:,1]<.80)&~wh(c)&~grn(c),lambda P,N,c,L:wh(c)&(P[:,2]>0)&(P[:,1]>.5)&(P[:,1]<.83),h=.014); s.refill(lambda P,N,c,L:(np.abs(P[:,0]-x0)>.33)&grn(c)&(luma(c)>.2),lambda P,N,c,L:isskin(c)&(np.abs(P[:,0]-x0)>.34),h=.012,flat=False); s.refill(lambda P,N,c,L:(P[:,1]>.36)&(P[:,1]<.518)&(np.abs(P[:,0]-x0)<.2)&(grn(c)|(luma(c)>.62)),lambda P,N,c,L:(P[:,1]>.36)&(P[:,1]<.53)&(c[:,0]>c[:,2]*1.7)&(luma(c)<.45),h=.012,flat=False); s.regroup(['34a025','6a4228','4a4348','fafaf6'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.53)&(P[:,1]<.885)&(P[:,2]>-.03),h=.0030); split(s,XL,XR,.533,.825,wh,grn); s.neckfix(.838,.862,grn,'fafaf6',ylow=.052,rib='35a428',txw=.036,ribw=.012); s.refill(lambda P,N,c,L:(L!=SKN)&~grn(c)&(((P[:,2]<.035)&(P[:,1]>.52)&(P[:,1]<.90)&(luma(c)>.60))|((P[:,1]>.846)&(P[:,1]<.905)&(P[:,2]<.045)&(L==CLO)&(s.rad(P)[0]>.056))),lambda P,N,c,L:grn(c)&(P[:,1]>.6),h=.012,flat=False); s.collar(.842,.866,'35a428')
    wt_=s.keep&(np.abs(X)<.078)&(P[:,1]>.517)&(P[:,1]<.5385)&(P[:,2]<np.where(np.abs(X)<.03,.1185,.1125))&(P[:,2]>.09)&(s.fn[:,2]>.3)&~wh(s.col); vu,ix=np.unique(s.o.F[wt_],return_inverse=True); s.kill(wt_); s.add(part('waist',(s.P[vu].astype(np.float32),s.N[vu].astype(np.float32),ix.reshape(-1,3).astype(np.int32)),plain('70451f',.88),s.nearW(wt_,all_=True),dens=1.,ao=.0,cast=False)) # 裤腰几片的贴图被拉成白线，换成干净的一色
    for m_ in(False,True): s.ribbon([(x+x0,y) for x,y in [(-.0390,.812)]+zl[1:]],.0115,.0030,zipper('f2b13a',60),dens=1.1,mir=m_)
    ax_=lambda P:np.abs(P[:,0]-x0); lm_=lambda P:np.interp(P[:,1],[.62,.75,.785,.82,.84],[.20,.150,.112,.092,.088]); br_=~grn(c)&(luma(c)<.50)&~isskin(c)&~((P[:,1]<.665)&(P[:,2]>.075)); xc_=lambda P:np.interp(P[:,1],[.70,.74,.76,.78,.80,.83],[.101,.0875,.0820,.0775,.0735,.0720]); straps(s,[(41,.800,.092),(39.5,.787,.110),(39,.774),(40,.760),(43,.735),(47,.708),(58,.680),(75,.657),(94,.638),(114,.622)],.040,'8a5a34','4a3020',s.keep&(s.lab==CLO)&(X<0)&(np.abs(X)<.150)&(P[:,2]>-.06)&(P[:,1]>.59)&(np.abs(X)<.122),sides=(-1,),mir=True); s.duo(lambda P,N,c,T:(ax_(P)>.050)&(ax_(P)<.150)&(P[:,1]>.52)&(P[:,1]<.850)&(P[:,2]>-.035)&(ax_(P)>np.where(P[:,1]<.68,.082,.05))&(s.lab[T]==CLO)&(s.rr[T]>.05),lambda P,N,c,T:(np.abs(ax_(P)-xc_(P))<.0120)&(P[:,2]>.10)&(P[:,1]>.73)&(P[:,1]<.785),'80522f',lambda P,N,c,T:grn(c)&(c[:,1]>.45),h=.0034)
    s.refill(lambda P,N,c,L:(ax_(P)<.041)&(P[:,2]>.045)&(P[:,1]>.795)&(P[:,1]<.850)&(L!=SKN)&~wh(c),lambda P,N,c,L:wh(c)&(P[:,2]>0)&(P[:,1]>.6)&(P[:,1]<.83),h=.014)
    [cuff(s,sg,.3235,.0300,.0258,'1f7d18',grn) for sg in(1,-1)]
    s.refill(lambda P,N,c,L:(isskin(c)|((c[:,0]>c[:,1]*1.15)&(ax_(P)>.108)&(P[:,1]>.79)&~br_[s.o.texel(0)[3]]))&(s.rad(P)[0]>.049)&(s.rad(P)[0]<.17)&(P[:,1]>.79)&(P[:,1]<.862)&(L!=HAIR)&(P[:,2]>-.03),lambda P,N,c,L:grn(c)&(P[:,1]>.77),h=.012,flat=False); s.refill(lambda P,N,c,L:(ax_(P)>.080)&(ax_(P)<.16)&(P[:,1]>.55)&(P[:,1]<.665)&(P[:,2]>.070)&~grn(c)&~isskin(c),lambda P,N,c,L:grn(c)&(P[:,1]>.55)&(P[:,2]>0),h=.012,flat=False); s.refill(lambda P,N,c,L:(ax_(P)<.0585)&(P[:,1]>.527)&(P[:,1]<.550)&(P[:,2]>.105)&~wh(c)&~((c[:,0]<.55)&(P[:,1]<.531)),lambda P,N,c,L:wh(c)&(P[:,2]>0)&(P[:,1]>.5),h=.012); s.refill(lambda P,N,c,L:isskin(s.col)[s.o.texel(0)[3]]&(ax_(P)>.30)&(c[:,1]>c[:,0]*.80),lambda P,N,c,L:isskin(c)&(ax_(P)>.34)&(c[:,1]<c[:,0]*.76),h=.012,flat=False); s.refill(lambda P,N,c,L:(ax_(P)>.069)&(ax_(P)<.092)&(P[:,1]>.531)&(P[:,1]<.548)&(P[:,2]>.10)&~grn(c),lambda P,N,c,L:grn(c)&(P[:,1]>.51)&(P[:,2]>.05),h=.012); s.refill(lambda P,N,c,L:(ax_(P)>.325)&(c[:,1]>c[:,0]*.86)&(luma(c)>.35)&(L!=HAIR),lambda P,N,c,L:isskin(c)&(ax_(P)>.34)&(c[:,1]<c[:,0]*.78),h=.012,flat=False); s.refill(lambda P,N,c,L:(ax_(P)>.085)&(P[:,2]<.04)&(P[:,1]>.53)&(P[:,1]<.72)&(ax_(P)<.2)&(c[:,2]>c[:,0]*.80)&(luma(c)<.42)&~grn(c),lambda P,N,c,L:(P[:,2]<.04)&(P[:,1]>.5)&(P[:,1]<.75)&(c[:,0]>c[:,1]*1.3)&(c[:,1]>c[:,2]*1.4),h=.014,flat=False); [s.solid((a_,b_,.529,.543,.118,.2),'e2a12c') for a_,b_ in((-.0765,-.0600),(.0600,.0765))]; s.refill(lambda P,N,c,L:(ax_(P)>lm_(P)-.001)&(ax_(P)<.2)&(P[:,1]>.76)&(P[:,1]<.90)&(P[:,2]>.0)&~(grn(c)&(c[:,1]>c[:,0]*1.9))&~isskin(c),lambda P,N,c,L:grn(c)&(c[:,1]>c[:,0]*2.1)&(P[:,1]>.7),h=.012,flat=False); s.refill(lambda P,N,c,L:(L==CLO)&(ax_(P)>.056)&(ax_(P)<.175)&(P[:,1]>.585)&(P[:,1]<.86)&(P[:,2]>-.035)&~(c[:,1]>c[:,0]*1.75)&~isskin(c),lambda P,N,c,L:(L==CLO)&(P[:,1]>.56)&(P[:,2]>-.03)&(c[:,1]>c[:,0]*2.0)&(c[:,1]>c[:,2]*1.6),h=.014,flat=False); og_=(s.col[:,0]>s.col[:,1]*1.3); s.refill(lambda P,N,c,L:grn(c)&og_[s.o.texel(0)[3]]&(P[:,1]>.45)&(P[:,1]<.532)&(P[:,2]>-.04),lambda P,N,c,L:(P[:,1]>.40)&(P[:,1]<.52)&(P[:,2]>-.03)&(c[:,0]>c[:,1]*1.35)&(luma(c)<.45),h=.012,flat=False); relight(s,lambda P,N,c,L:(L==CLO)&(P[:,2]<-.052)&(ax_(P)<.20)&(P[:,1]>.505)&(P[:,1]<.835)&~grn(c)&(c[:,0]>c[:,2]*1.15),lambda P:np.tile(hx('7c4d28'),(len(P),1)),h=.009,lo=.5,knee=.94); s.decal(ball,circle,x0,.715,.0315,lift=.0014,keep=tee(s.cen)&(s.fn[:,2]>.2)); return s
def jiashuo():
    s=Fix('jiashuo'); x0=s.x0; P=s.cen; c=s.col; X=P[:,0]-x0; og=s.col.copy(); s.cheeks(); s.crumbs(); s.snap(); s.matte(); s.smooth_skin(); yel=lambda c:(c[:,0]>.72)&(c[:,1]>.5)&(c[:,2]<.45); navy=lambda c:(c[:,2]>c[:,0]*1.15)&(luma(c)<.35); nz=s.r.j['Neck'][2]; W=s.r.mix(lambda P:dict(Spine=.35+0*P[:,0],Spine1=.35+0*P[:,0],Spine2=.30+0*P[:,0]))
    # 背包整只重做（旧的边缘是锯齿、挂件和破口糊在一起）：先拆干净，再放新的
    old=(P[:,1]>.355)&(P[:,1]<.70)&(np.abs(X)<.225)&(((P[:,2]<-.026)&~yel(c)&~((P[:,1]<.41)&(c[:,0]>c[:,2]*1.12)))|((X>.128)&(P[:,2]<.035)&(P[:,1]>.40)&(P[:,1]<.60)&(P[:,2]>-.19)&~((s.fn[:,0]>.2)&(X<.140)&yel(c)))|((P[:,2]<-.060)&(P[:,1]<.655))); s.kill(old|((P[:,1]<.425)&(P[:,1]>.36)&(P[:,2]<.012)&(np.abs(X)<.2)&(c[:,2]>c[:,0]*.9)&(luma(c)<.4))); B_=S(); NV,NL='2d346e','3b4488'
    B_.loft([(.386,0,-.094,.118,.050,3.2),(.405,0,-.095,.140,.064,3.6),(.46,0,-.096,.151,.072,4.),(.54,0,-.094,.147,.071,4.),(.60,0,-.090,.131,.066,3.6),(.640,0,-.084,.104,.058,3.2),(.664,0,-.078,.066,.046,2.8)],cap=.010); B_.box((0,.462,-.165),(.101,.060,.020),.016,k=.004); B_.box((-.152,.446,-.092),(.014,.040,.046),.012,k=.003); B_.box((.153,.436,-.088),(.016,.032,.050),.012,k=.003)
    def bg(q):
        p=q.P-[x0,0,0]; r=np.tile(hx(NV),(len(p),1))*(1+.10*(noise(q.P,260)-.5))[:,None]; ax,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; e=np.abs(np.hypot(np.maximum(ax-.086,0),np.maximum(y-.560,0)*1.)-.036); sm=(z<-.150)&(y>.528); r=r*(1-.30*sm*ss(.0022,.0008,np.where(y>.560,e,np.abs(ax-.122))))[:,None]; pk=(z<-.178)&(ax<.100); r=r*(1-.28*pk*ss(.0020,.0008,np.abs(np.maximum(ax-.088,np.abs(y-.462)-.048))))[:,None]; return r,.80
    fil(s,B_,(-.20,.36,-.21),(.20,.69,.0),.0055,1900,bg,W,name='bag',dens=.8,ao=.55); fl=S(); fl.box((0,.512,-.181),(.107,.019,.0085),.0075); fl.box((-.162,.488,-.092),(.0085,.014,.050),.0065); fil(s,fl,(-.19,.46,-.21),(.13,.55,.0),.0035,420,plain(NL,.8),W,name='flap',dens=.9,ao=.4); tg=S(); tg.box((0,.490,-.190),(.0085,.012,.004),.003); fil(s,tg,(-.02,.47,-.20),(.02,.51,-.18),.0018,120,plain('f0b429',.55),W,name='tag',dens=1.)
    hl=cat(np.array([(-.030,.655,-.088),(-.026,.680,-.092),(0,.690,-.094),(.026,.680,-.092),(.030,.655,-.088)],float),18)+[x0,0,0]; s.add(part('handle',sweep(hl,ring(8),.0060,.0040,(0,0,-1)),plain(NL,.8),W,dens=.6))
    # 小熊坐在左侧口袋里，脸朝外偏前，正面也看得到
    C=np.array([.166+x0,.500,-.070]); RB=rot('y',62); b=S(); b.ell((-.027,-.031,.020),(.0110,.0095,.0095)).ell((.027,-.031,.020),(.0110,.0095,.0095)).ell((0,0,0),(.040,.036,.026),k=.002).ell((.029,.030,-.002),(.0145,.0145,.010),k=.004).ell((-.029,.030,-.002),(.0145,.0145,.010),k=.004).ell((0,-.011,.018),(.0190,.0150,.012),k=.004).ell((0,-.045,-.004),(.026,.030,.018),k=.008)
    def bp(q):
        p=(q.P-C)@RB; r=np.tile(hx('f2b93a'),(len(p),1)); u,v,f=p[:,0],p[:,1],p[:,2]>0; r=mixc(r,hx('fff3e0'),f*ss(.0205,.0190,np.hypot(u,(v+.011)*1.2)))
        for a in(-.029,.029): r=mixc(r,hx('f7a99a'),f*ss(.0092,.0078,np.hypot(u-a,v-.031)))
        for a in(-.0165,.0165): r=mixc(r,hx('2a1a14'),f*ss(.0050,.0041,np.hypot(u-a,v-.007))); r=mixc(r,hx('ffffff'),f*ss(.0018,.0012,np.hypot(u-a+.0015,v-.0088)))
        r=mixc(r,hx('2a1a14'),f*ss(.0066,.0056,np.hypot(u,(v+.004)*1.4))); return r,.75
    v,n,f=b.mesh((-.06,-.09,-.05),(.06,.06,.05),.0032,tri=760); s.add(part('charm',((v@RB.T+C).astype(np.float32),(n@RB.T).astype(np.float32),f),bp,W,dens=1.,mat='plain'))
    s.kill((P[:,2]<.012)&(P[:,2]>-.032)&(P[:,1]>.36)&(P[:,1]<.415)&(np.abs(X)<.12)&(s.fn[:,2]<-.2)&(s.area<4e-5)); pl=S(); pl.loft([(.440,0,.044,.094,.068),(.50,0,.044,.089,.069),(.56,0,.044,.083,.064),(.61,0,.042,.070,.055)],cap=.02); fil(s,pl,(-.13,.42,-.05),(.13,.64,.15),.006,300,lambda q:(np.tile(hx('e6b631'),(len(q.P),1)),.9),name='plug',ao=.15); pn=(c[:,0]>.5)&(c[:,2]>c[:,0]*.45)&(c[:,2]<c[:,0]*.8)&(P[:,1]>.33)&(P[:,1]<.43)&(np.abs(X)<.16); p2=S(); p2.loft([(.345,0,.038,.094,.062),(.39,0,.040,.098,.070),(.44,0,.042,.096,.074),(.462,0,.044,.090,.070)],cap=.015); pc_=np.median(c[pn],0); fil(s,p2,(-.12,.33,-.05),(.12,.48,.14),.006,320,lambda q:(pc_*(1+.08*(noise(q.P,300)-.5))[:,None],.9),s.nearW(pn,all_=True),name='plug2',ao=.15)
    side=(np.abs(X)>.096)&(np.abs(X)<.150)&(P[:,1]>.458)&(P[:,1]<.532)&(P[:,2]<.088)&(P[:,2]>-.05)&(s.lab!=SKN)&(s.lab!=HAIR); wj=s.nearW(yel(og)&(np.abs(X)<.13)&(P[:,1]>.42)&(P[:,1]<.57)&(P[:,2]>-.02)&(P[:,2]<.12)&(np.abs(s.fn[:,1])<.5),all_=True); s.kill(side|((np.abs(X)>.055)&(np.abs(X)<.150)&(P[:,1]>.425)&(P[:,1]<.548)&(P[:,2]<.012)&(P[:,2]>-.05)&(s.lab!=SKN)&(s.lab!=HAIR))|((np.abs(X)>.045)&(np.abs(X)<.110)&(P[:,1]>.388)&(P[:,1]<.430)&(P[:,2]<-.008)&(P[:,2]>-.05)&(s.lab!=SKN)))
    s.kill((s.fn[:,2]>.6)&(P[:,2]<.015)&(P[:,2]>-.05)&(np.abs(X)>.06)&(np.abs(X)<.15)&(P[:,1]>.385)&(P[:,1]<.470)&(s.lab!=SKN))
    bt=S(); bt.loft([(.396,0,.044,.098,.076,2.3),(.436,0,.048,.1065,.082,2.3),(.47,0,.049,.1115,.085,2.3),(.505,0,.049,.1110,.085,2.3),(.552,0,.046,.1045,.074,2.3),(.600,0,.040,.094,.054,2.2)],cap=.012); fil(s,bt,(-.14,.37,-.06),(.14,.62,.16),.0045,900,lambda q:(np.tile(hx('f3ba27'),(len(q.P),1))*(1+.05*(noise(q.P,240)-.5))[:,None],.88),wj,name='side',ao=.0)
    s.kill((P[:,1]>.362)&(P[:,1]<.432)&(P[:,2]<.004)&(np.abs(X)<.128)&(luma(og)<.22)&(s.lab!=SKN))
    # 肩带、侧带：统一成一种藏青
    ax_=lambda P:np.abs(P[:,0]-x0); s.kill((X<-.106)&(X>-.16)&(P[:,1]>.452)&(P[:,1]<.540)&(P[:,2]>-.05)&(P[:,2]<.100)&(luma(og)<.32)&(og[:,2]>og[:,0]*.85)); s.kill((P[:,2]<-.016)&(P[:,2]>-.05)&(s.fn[:,2]>.75)&(np.abs(X)<.135)&(P[:,1]>.40)&(P[:,1]<.64)&(s.lab!=SKN)); s.kill(navy(og)&(np.abs(X)>.118)&(P[:,2]<-.006)&(P[:,1]>.42)&(P[:,1]<.56)); dk_=(navy(og)|((luma(og)<.30)&(og[:,0]<og[:,2]*1.6))|((og[:,2]>og[:,0]*.80)&(luma(og)<.45))); s.duo(lambda P,N,c,T:(ax_(P)>.040)&(ax_(P)<.165)&(P[:,1]>.549)&(P[:,1]<.672)&(P[:,2]>-.035)&(s.lab[T]!=SKN)&(s.rr[T]>.05),lambda P,N,c,T:(np.abs(ax_(P)-np.interp(P[:,1],[.55,.57,.59,.61,.63,.65,.67],[.105,.101,.098,.094,.090,.082,.075]))<.0120)&(P[:,2]>.10)&(P[:,1]>.580)&(P[:,1]<.645),NV,lambda P,N,c,T:yel(c)&(c[:,0]>.8),h=.0036,keepl=.35)
    s.refill(lambda P,N,c,L:(ax_(P)>.050)&(ax_(P)<.17)&(((P[:,1]>.40)&(P[:,1]<.551))|((P[:,1]>.668)&(P[:,1]<.705)&(s.rad(P)[0]>.07)))&(P[:,2]>-.06)&(L!=HAIR)&(L!=SKN)&((~yel(c)&(c[:,2]>c[:,0]*.30))|(dk_[s.o.texel(0)[3]]&(P[:,1]<.551))|(luma(c)<.45)),lambda P,N,c,L:yel(c)&(P[:,1]>.40)&(c[:,2]<c[:,0]*.30)&(luma(c)>.55),h=.014,var=.02)
    s.neckfix(.664,.69,yel,'f7f4ee',ylow=.05,rn=.060,txw=.040); s.collar(.670,.694,'f7f4ee',h=.016,th=.0056); s.refill(lambda P,N,c,L:(P[:,2]>.02)&(P[:,1]>.625)&(P[:,1]<.672)&(ax_(P)<.062)&(s.rad(P)[0]>.052)&~yel(c)&~navy(c),lambda P,N,c,L:yel(c)&(P[:,2]>.0)&(P[:,1]>.6),h=.012,flat=False); T_=s.o.texel(0)[3]
    s.refill(lambda P,N,c,L:~isskin(c)&(L!=HAIR)&(s.rad(P)[0]<.060)&(P[:,1]>.662)&(P[:,1]<.745)&(P[:,2]<.02),lambda P,N,c,L:isskin(c)&(s.rad(P)[0]<.075)&(P[:,1]>.66)&(P[:,1]<.78),h=.014,flat=False)
    s.refill(lambda P,N,c,L:(L!=HAIR)&~navy(c)&(c[:,2]>c[:,0]*.32)&(luma(c)>.42)&(s.hoodfar[T_]<.012)&((s.rad(P)[0]>.064)|((s.rad(P)[0]>.046)&(s.out[T_]<.25)&(L==CLO)))&(s.rad(P)[0]<.16)&(P[:,1]>s.chin-.05)&(P[:,1]<s.chin+.046)&(P[:,2]<nz+.035),lambda P,N,c,L:yel(c)&(P[:,1]>.62)&(c[:,2]<c[:,0]*.45),h=.012,flat=False)
    s.refill(lambda P,N,c,L:(L!=HAIR)&~navy(c)&(c[:,2]>c[:,0]*.27)&(luma(c)>.40)&(s.rad(P)[0]>.054)&(s.rad(P)[0]<.15)&(P[:,1]>.664)&(P[:,1]<.746)&(P[:,2]<.050)&~((L==SKN)&((s.rad(P)[0]<.064)|(P[:,1]>.722))),lambda P,N,c,L:yel(c)&(P[:,1]>.62)&(c[:,2]<c[:,0]*.25),h=.012,flat=False); s.refill(lambda P,N,c,L:~yel(c)&(ax_(P)<.062)&(P[:,2]<nz-.012)&(P[:,2]>-.06)&(P[:,1]>.686)&(P[:,1]<.738)&((N[:,1]>.12)|(s.fn[T_][:,1]>.12)),lambda P,N,c,L:yel(c)&(P[:,1]>.62),h=.014)
    s.iron(x0,.578,.047); [s.iron(x0+sg*.036,.640,.018) for sg in(-1,1)]; [s.ribbon([(x0+sg*.0335,.664),(x0+sg*.0342,.649),(x0+sg*.0350,.626)],.0074,.0044,lambda q:(np.where((q.P[:,1]<.6325)[:,None],hx('b9782a'),hx('fff6e0')*(1-.07*(np.sin(q.P[:,1]*2400+q.P[:,0]*1800)>0))[:,None]),.8),dens=1.2,name='cord',lift=.0016) for sg in(-1,1)]
    s.refill(lambda P,N,c,L:(P[:,2]>0)&(np.hypot((P[:,0]-x0),(P[:,1]-.578))<.046)&~yel(c),lambda P,N,c,L:yel(c)&(P[:,2]>0),h=.012); s.decal(bear('8f4f24'),bearshape,x0,.578,.040,lift=.0034); straps(s,[(43,.664,.098),(42,.653,.119),(41.5,.641),(42.5,.630),(43.5,.608),(45,.586),(48,.560),(57,.535),(73,.514),(93,.497),(114,.483)],.040,'34407e','1d2450',s.keep&(s.lab==CLO)&(np.abs(X)<.150)&(P[:,2]>-.05)&(P[:,1]>.455)&(np.abs(X)<.120),buck=(.36,),floor=bt,cap=True,W=blendW(s,lambda Q_:ss(.530,.585,Q_[:,1]))(wj,s.nearW(s.keep&(s.lab==CLO)&(np.abs(X)<.120)&(P[:,2]>-.02)&(P[:,1]>.55),all_=True)))
    s.refill(lambda P,N,c,L:(P[:,1]>.10)&(P[:,1]<.17)&(c[:,2]>c[:,0]*1.12),lambda P,N,c,L:(P[:,1]>.10)&(P[:,1]<.17)&(luma(c)>.8)&(sat(c)<.15),h=.008); return s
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
    hb_=hair&(y>1.030)&(y<1.175)&(z>.045)&(np.abs(x)<.125); q_=np.nonzero(hb_&(s.fn[:,2]>.35)&(np.abs(x)<.105)&(y>1.045))[0]; Bf=lambda a,b_:np.stack([1+0*a,(a/.1)**2,(a/.1)**4,(b_-1.1)/.06,((b_-1.1)/.06)**2,(a/.1)**2*(b_-1.1)/.06],1); w_=np.sqrt(s.area)
    for it in range(6): cf=np.linalg.lstsq(Bf(x[q_],y[q_])*w_[q_,None],z[q_]*w_[q_],rcond=None)[0]; rs=z[q_]-Bf(x[q_],y[q_])@cf; q_=q_[np.abs(rs)<max(.006,.02*.7**it)] if it<5 else q_
    def fb(X,Y,hh=0.):
        X,Y=np.asarray(X,float)-x0,np.asarray(Y,float); e=1e-4; zf=lambda a,b_:Bf(a,b_)@cf; n=unit(np.c_[-(zf(X+e,Y)-zf(X-e,Y))/(2*e),-(zf(X,Y+e)-zf(X,Y-e))/(2*e),np.ones(len(X))]); return np.c_[X+x0,Y,zf(X,Y)]+n*np.broadcast_to(hh,X.shape)[:,None],n
    print('  刘海弧面',np.round(cf,3),len(q_),flush=True); keephair&=False
    # 兔子头上多出来的第三片耳朵
    s.keep&=(piano|bunny|(head&~hair&(s.lab!=CLO))|beret|((y>1.06)&~hair)|legs|shoes|hands|keephair); s.kill((s.lab==CLO)&(y>.86)&(y<1.02)&~keephair&~sk)
    hw_=[]
    for sg in(-1,1): q_=hands&(x*sg>.358)&(x*sg<.374); a_=P[q_]; ce=np.r_[0,np.median(a_[:,1]),np.median(a_[:,2])]; hw_.append((sg,ce,np.percentile(np.hypot(a_[:,1]-ce[1],a_[:,2]-ce[2]),60),np.median(c[q_],0)))
    for sg,ce,r_,co in hw_: # 手掌根外翻的一圈收回来
        vh=np.unique(o.F[hands&(x*sg>.352)&(x*sg<.40)]); q=s.P[vh]-[x0,0,0]; ax_=q[:,0]*sg; d=q[:,1:]-ce[1:]; rr_=np.hypot(d[:,0],d[:,1]); lim=np.percentile(rr_[(ax_>.374)&(ax_<.390)],70) if ((ax_>.374)&(ax_<.390)).sum()>5 else r_; k_=np.clip(np.minimum(rr_,lim*np.interp(ax_,[.360,.372,.392],[.93,.97,1.25]))/np.maximum(rr_,1e-5),.6,1); s.P[vh]=np.c_[q[:,0],ce[1:]+d*k_[:,None]]+[x0,0,0]
    o.P[:]=np.where(np.abs(o.P-s.P).max(1)[:,None]>0,s.P,o.P)
    s.kill(hands&(np.abs(x)<.3645)); s.kill((y>1.0)&(luma(c)<.34)&(c[:,0]>c[:,2]*.92)&(np.hypot(x,z)>.105)&(y>1.03+.62*z-.03)); s.kill(sk&(y>.86)&(np.abs(x)<.13)&((y<.917)|((y<.936)&(s.rr<.063))|((y<.953)&(z<.050))|((y<.985)&(np.abs(x)>.098)&(z<.06)))); s.kill((np.abs(x)<.14)&(y>.84)&(y<.935)&(z>.05)&~sk); inr=(c[:,2]>c[:,0]*1.02)&(y>1.04)&((y<1.108+.62*z)|((np.hypot(x,z)<.1435)&(y<1.128+.62*z)&(s.fn[:,1]>.3)))&(s.fn[:,1]>.15)&(np.hypot(x,z)<.147)&(z>-.02); s.lab[inr]=HAIR; s.snap(); s.refill(lambda P,N,c,L:(L==HAIR)&(P[:,1]>1.02)&~ishair(c),lambda P,N,c,L:(L==HAIR)&(P[:,1]>1.02)&ishair(c),h=.012,flat=False); s.refill(lambda P,N,c,L:(P[:,1]>1.05)&(luma(c)>.72)&(sat(c)<.17)&(s.col[s.o.texel(0)[3]][:,2]>s.col[s.o.texel(0)[3]][:,0]*1.12),lambda P,N,c,L:(P[:,1]>1.05)&(c[:,2]>c[:,0]*1.2),h=.012,flat=False); fy=(c[:,0]>.75)&(c[:,1]>.62)&(c[:,2]<c[:,0]*.66)&(y>1.10)&(x>.05); fc=np.average(P[fy],axis=0,weights=s.area[fy]); print('  花心',fc.round(3),flush=True); bt_=(c[:,2]>c[:,0]*1.10)&(y>1.0)&(np.linalg.norm(P-fc,axis=1)>.030); T0=s.o.texel(0)[3]; s.refill(lambda P_,N,c_,L:(bt_[T0]&((luma(c_)<.43)|(c_[:,0]>c_[:,2]*.93)))|((P_[:,1]>1.05)&(np.linalg.norm(P_-fc,axis=1)>.0335)&(np.linalg.norm(P_-fc,axis=1)<.085)&(luma(c_)>.66)&(sat(c_)<.30)&(L!=HAIR)&(L!=SKN)),lambda P_,N,c_,L:(P_[:,1]>1.03)&(c_[:,2]>c_[:,0]*1.35)&(luma(c_)>.45),h=.012,flat=False); s.matte(cloth=.88)
    for m in(1,): 
        if (m,'map') in o.im and (m,'roughnessMap') in o.im: print('  金属度',m,o.im[m,'roughnessMap'][...,2].mean().round(3),flush=True); s.matte(m,cloth=.86)
    s.smooth_skin(); b=Body(s.r); W=s.r.body(); add=lambda name,g,lo,hi,h,tri,pf,Wt=None,**k:s.add(part(name,(lambda q:((q[0]+[x0,0,0]).astype(np.float32),q[1],q[2]))(g.mesh(lo,hi,h,tri=tri)),(lambda f:(lambda q:(setattr(q,'P',q.P-[x0,0,0]),f(q))[1]))(pf),Wt or W,**k))
    sy,sz=b.sh[1],b.sh[2]; nz=s.r.j['Neck'][2]
    # 脖子和内搭
    g=S(); g.cone((0,.835,nz+.006),(0,.965,nz+.012),.040,.038).ell((0,.946,nz+.022),(.047,.007,.044),k=.012).ell((0,.978,.034),(.080,.036,.066),k=.010); s.opt['spread']=6; s.opt['spreadL']=16; add('neck',g,(-.10,.83,-.06),(.10,.975,.12),.004,420,lambda q:(np.tile(s.f.skinm*.97,(len(q.P),1)),.62),s.r.mix(lambda P:dict(Neck=.7+0*P[:,0],Head=.7*ss(.90,.95,P[:,1]),Spine2=.7*ss(.88,.85,P[:,1])+1e-3)),mat='skin',ao=.5)
    for sg,ce,r_,co in hw_: # 手腕：照着手掌根部的截面接出来，藏进袖口
        f_=np.nonzero(hands&(x*sg>.352)&(x*sg<.392))[0]; b_=np.random.default_rng(3).dirichlet([1,1,1],(len(f_),200)); q=np.einsum('fsk,fkc->fsc',b_,o.P[o.F[f_]]).reshape(-1,3)-[x0,0,0]; ax_=q[:,0]*sg; an=np.arctan2(q[:,1]-ce[1],q[:,2]-ce[2]); rr_=np.hypot(q[:,1]-ce[1],q[:,2]-ce[2]); n_=28; th_=np.arange(n_)/n_*2*np.pi
        def rw(x_): m_=np.abs(ax_-x_)<.005; r=np.array([np.percentile(rr_[m_&(np.abs((an-u+np.pi)%(2*np.pi)-np.pi)<.30)],93) if (m_&(np.abs((an-u+np.pi)%(2*np.pi)-np.pi)<.30)).sum()>6 else np.nan for u in th_]); r=np.where(np.isnan(r),np.nanmedian(r),r); r=np.minimum(r,np.median(r)*1.35); return np.convolve(np.r_[r[-3:],r,r[:3]],np.ones(7)/7,'valid')
        r1,r2=rw(.369),rw(.380); r1,r2=np.minimum(r1,.0290),np.minimum(r2,.0300); s.kill(hands&(x*sg>0)&(x*sg<.3725)); rows=[np.c_[np.full(n_,sg*x_),ce[1]+np.sin(th_)*rv,ce[2]+np.cos(th_)*rv] for x_,rv in((.300,r1*.86),(.330,r1*.90),(.348,r1*.95),(.360,r1*.985),(.369,np.minimum(r1,r2+.001)*.985),(.376,r2*.97),(.383,r2*.93),(.391,r2*.86))]; v,nv,f,st=grid_mesh(np.array(rows),True)
        if ((v-[0,ce[1],ce[2]])*nv*[0,1,1]).sum()<0: f=f[:,::-1].copy(); nv=-nv
        mi_=int(np.bincount(o.mat[f_]).argmax()); ok_,P_,N_,T_=o.texel(mi_); cc=o.im[mi_,'map'].reshape(-1,3)[ok_]; m_=((P_[:,0]-x0)*sg>.366)&((P_[:,0]-x0)*sg<.400)&(P_[:,1]>.78)&isskin(cc); Pw,cw=P_[m_],cc[m_]
        s.add(part('wrist',((v+[x0,0,0]).astype(np.float32),nv,f,st),lambda q,Pw=Pw,cw=cw,sg=sg:(vavg(Pw,cw,np.ones(len(Pw)),np.c_[np.where((q.P[:,0]-x0)*sg<.374,x0+sg*.374,q.P[:,0]),q.P[:,1:]],.008,1.6)[0],.62),W,dens=1.,mat='skin',ao=.15))
    # 开衫
    sec=[(.632,.108,.092,.056),(.70,.103,.088,.056),(.78,.099,.080,.052),(.835,.088,.066,.044),(.872,.060,.050,.034),(.892,.047,.045,.031)]; slv=[(.055,.044,.043),(.115,.042,.041),(.20,.039,.039),(.235,.037,.039),(.30,.038,.039),(.335,.0365,.0385),(.374,.0350,.0415),(.387,.0290,.0350)]
    g=b.top(sec,slv,k=.035); b.sleeve_folds(g,.13,.32,.0026,6,5,.038); b.body_folds(g,[[(.095,.74,.0),(.085,.72,.09),(.06,.71,.12)],[(.07,.83,.09),(.085,.80,.08),(.09,.77,.05)]],.0022); full=S(); full.o=list(g.o)
    op=np.array([(-.026,.93),(.026,.93),(.030,.80),(.038,.70),(.046,.60),(-.046,.60),(-.038,.70),(-.030,.80)]); g.ext(op,.10,.004,k=.006,comb=1,c=(0,0,.165))
    kn=lambda P:np.sin(P[:,0]*900)*np.sin(P[:,1]*900)*.00018
    def card(q):
        r=tone(q,hx(BL),.04); P=q.P; e=np.abs(np.abs(P[:,0])-np.interp(P[:,1],[.60,.70,.80,.93],[.046,.038,.030,.026])); f=(P[:,2]>.05)&(np.abs(P[:,0])<.09); r=mixc(r,hx('a9c0f7'),f*ss(.0125,.0115,e)); r=mixc(r,[.25,.33,.62],f*.35*ss(.0012,.0004,np.abs(e-.0125))); r=mixc(r,hx('a9c0f7'),ss(.650,.6485,P[:,1])); r=mixc(r,[.25,.33,.62],.3*ss(.0014,.0004,np.abs(P[:,1]-.650))); ax=np.abs(P[:,0]); r=mixc(r,hx('a9c0f7'),ss(.352,.3535,ax)); r=mixc(r,[.25,.33,.62],.3*ss(.0014,.0004,np.abs(ax-.352)))
        pk=(P[:,2]>.05); u=np.maximum(np.abs(ax-.070)/.019,np.abs(P[:,1]-.690)/.017); r=mixc(r,[.25,.33,.62],pk*.30*ss(.09,.03,np.abs(u-1))); return r,.9
    def cb(q): P=q.P; rib=((P[:,1]<.650)|(np.abs(P[:,0])>.352)); a=np.where(np.abs(P[:,0])>.3,np.arctan2(P[:,1]-sy,P[:,2]-sz)*18,np.arctan2(P[:,0],P[:,2]-.05)*46); return np.where(rib,np.sin(a)*.0006,kn(P))
    add('card',g,(-.40,.615,-.06),(.40,.91,.17),.0042,3000,card,dens=.85,bump=cb,ao=.28)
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
    ml=int(np.bincount(o.mat[legs]).argmax()); ok_,P_,N_,T_=o.texel(ml); cc=o.im[ml,'map'].reshape(-1,3)[ok_]; m_=legs[T_]&(P_[:,1]>.33)&(P_[:,1]<.40)&isskin(cc); kc=np.median(cc[m_],0); s.paint(lambda P,N,c:((ss(.300,.372,P[:,1])*(P[:,1]<.46)*(np.abs(P[:,0]-x0)<.135)*legs[T_]),np.tile(kc,(len(c),1))),ml,rough=.62,flat=True)
    rl=np.random.default_rng(5)
    for sg in(-1,1):
        f_=np.nonzero(sk&(y>.375)&(y<.455)&(x*sg>.004)&(x*sg<.125))[0]; b_=rl.dirichlet([1,1,1],(len(f_),160)); q=np.einsum('fsk,fkc->fsc',b_,o.P[o.F[f_]]).reshape(-1,3)-[x0,0,0]; q=q[(q[:,1]>.398)&(q[:,1]<.432)]; cx,cz=(np.percentile(q[:,0],2)+np.percentile(q[:,0],98))/2,(np.percentile(q[:,2],2)+np.percentile(q[:,2],98))/2; n_=36; th_=np.arange(n_)/n_*2*np.pi; an=np.arctan2(q[:,0]-cx,q[:,2]-cz); rr_=np.hypot(q[:,0]-cx,q[:,2]-cz)
        def rad_(yy): m_=np.abs(q[:,1]-yy)<.007; r_=np.array([np.percentile(rr_[m_&(np.abs((an-t+np.pi)%(2*np.pi)-np.pi)<.22)],85) if (m_&(np.abs((an-t+np.pi)%(2*np.pi)-np.pi)<.22)).sum()>4 else np.nan for t in th_]); r_=np.where(np.isnan(r_),np.nanmedian(r_),r_); return np.convolve(np.r_[r_[-3:],r_,r_[:3]],np.ones(7)/7,'valid')
        r1,r2=rad_(.405),rad_(.425); rows=[]; s.kill(legs&(y>.427)&(x*sg>0)); vl=np.unique(o.F[legs&(y>.30)&(x*sg>0)]); tl=ss(.32,.392,s.P[vl,1])[:,None]; rd_=unit((s.P[vl]-[x0+cx,0,cz])*[1,0,1]+[0,-.005,0]); s.N[vl]=unit(s.N[vl]*(1-tl*.85)+rd_*tl*.85)
        for yy,rv in((.402,r1-.004),(.406,r1+.0002),(.412,r1*.65+r2*.35+.0011),(.425,r2+.0014),(.440,r2+.0020),(.470,r2*1.035),(.520,r2*1.08)): rows.append(np.c_[cx+np.sin(th_)*rv,np.full(n_,yy),cz+np.cos(th_)*rv])
        v,nv,f,st=grid_mesh(np.array(rows),True)
        if ((v-[cx,.45,cz])*nv*[1,0,1]).sum()<0: f=f[:,::-1].copy(); nv=-nv
        nv=nv.copy(); nv[:n_*3]=np.tile(nv[n_*4:n_*5],(3,1)); Wn=s.nearW(sk&(y>.33)&(y<.45)&(x*sg>0)&(np.abs(x)<.13),all_=True); s.add(part('thigh',((v+[x0,0,0]).astype(np.float32),nv,f,st),lambda q:(np.tile(kc,(len(q.P),1)),.62),lambda P,W=Wn:W(np.c_[P[:,0],np.minimum(P[:,1],.432),P[:,2]]),mat='skin',ao=0.,cast=False,dens=.6))
    # 口风琴和小兔子往身前挪一点，走路时袖子不再穿过小兔子
    vb=np.unique(o.F[piano|bunny]); RT=rot('y',-20); vq=np.setdiff1d(np.unique(o.F[bunny]),np.unique(o.F[piano])); cq=np.array([x0+.148,.665,.112]); s.P[vq]=((s.P[vq]-cq)*.86+cq).astype(s.P.dtype); s.P[vb]=((s.P[vb]-[x0,0,0])@RT.T+[x0,0,0]).astype(s.P.dtype); s.N[vb]=(s.N[vb]@RT.T).astype(s.N.dtype)
    # 口风琴背带：从右肩斜挎到左腰
    ps=[(-.052,.872,.035),(-.040,.855,.085),(-.015,.80,.133),(.030,.735,.145),(.040,.695,.160),(.0536,.668,.1685)]; bk=[(-.052,.872,.035),(-.045,.86,-.005),(-.01,.80,-.036),(.05,.72,-.036),(.098,.68,.01),(.0801,.664,.125),(.0647,.662,.1672)]
    outer=S(); outer.o=list(full.o)
    for q_ in(ps,bk): Q_,N2=drape(outer,q_,.0045,22); s.add(part('strap',(lambda m:((m[0]+[x0,0,0]).astype(np.float32),*m[1:]))(sweep(Q_,np.array([[-1,-.5],[-1,.3],[-.8,.5],[.8,.5],[1,.3],[1,-.5]],float),.0085,.0045,N2)),plain('4a6fc4',.75),W,dens=.6))
    # 头发：帽子下面垂下来的大波浪
    H=Hair(s.f and type('h',(),dict(hw=.115,H=.29,chin=.925,cz=.045,rig=s.r,x0=x0,face0=None))(),seed=7); rn=np.random.default_rng(11)
    def tail(ang,bot,r0,r1,w,th_,amp,ph,n=26,wn=1.55,flick=.022,tip=1.05):
        zt=.020-np.cos(np.radians(ang))*r0*.92; top=1.122+.62*zt; r0=r0*.88; a=np.radians(ang); m_=13; t=np.linspace(0,1,m_); wv=np.sin(t*2*np.pi*wn+ph)*amp*ss(.10,.55,t); dp=np.cos(t*2*np.pi*wn+ph)*amp*.55*ss(.15,.6,t); rr=r0+(r1-r0)*ss(0,.55,t)+dp+flick*ss(.80,1,t); ca_,sa=np.cos(a),np.sin(a); X=sa*rr*1.20+ca_*wv; Z=.020-ca_*rr*.92+sa*wv*.7; Y=top+(bot-top)*t+.012*ss(.86,1,t); L_=np.c_[X,Y,Z]; N=np.c_[sa*np.ones(m_),np.full(m_,.10),-ca_*np.ones(m_)]; return H.lock(None,None,None,w,th_,n=n,P=L_,N=N,root=.86 if abs(ang)<78 else .30,tip=tip)
    # 里面一层打底，盖住缝；外面大波浪，粗细拉开
    bs=S(); bs.loft([(.712,0,-.048,.082,.026,2.0),(.76,0,-.044,.112,.040,2.2),(.82,0,-.036,.126,.050,2.2),(.92,0,-.022,.118,.054,2.2),(1.02,0,-.004,.108,.070,2.1),(1.10,0,.004,.100,.082,2.0),(1.16,0,.010,.076,.068,2.0)],cap=.02); bs.ext([(-.2,.55),(.2,.55),(.2,1.075),(-.2,1.075)],.10,.01,comb=1,k=.02,c=(0,0,.105))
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
    # 刘海：一缕一缕，发尾收圆，长短错开；两侧各两缕长一点的鬓发
    yb=lambda u:1.0475-.012*np.clip((np.abs(u)-.045)/.05,0,1)**1.5; HB=Hair(type('h',(),dict(hw=.115,H=.29,chin=.925,cz=.045,rig=s.r,x0=x0,face0=None))(),seed=5)
    def bl(u0,u1,y1,w,th_,l0,l1,tip=.62,blunt=.72,y0=1.180): y0=1.091+.62*fb(np.array([u0*.92+x0]),np.array([1.15]),-.010)[0][0,2]; t=np.linspace(0,1,8); X=u0+(u1-u0)*t**1.3; Y=y0+(y1-y0)*t; p,nn=fb(X+x0,Y,l0+(l1-l0)*np.sin(np.pi*t*.8)-.003*t**3-.016*ss(.24,.0,t)); nn=unit(nn*[1,.4,1]); return HB.lock(None,None,None,w,th_,n=14,P=p-[x0,0,0],N=nn,root=.70,blunt=blunt,tip=tip)
    us=[-.0905,-.069,-.0475,-.024,-.001,.0215,.0455,.068,.0900]; ws=[.0285,.0265,.0300,.0275,.0300,.0265,.0310,.0275,.0285]
    for k,(u,w) in enumerate(zip(us,ws)): bl(u*.80,u+(.003 if k%2 else -.002),yb(u)+(.004,.0,.0065,.002)[k%4],w,.0105,-.0015 if k%2 else .0015,.0005 if k%2 else .0045)
    for u,w,dy in((-.058,.012,.003),(-.012,.0105,.0035),(.034,.012,.001),(.079,.011,.004)): bl(u*.84,u+.002,yb(u)+dy,w,.0085,.006,.0085,tip=.9,blunt=.6)
    ng=21; ug=np.linspace(-.113,.113,ng); yt=1.088+.62*fb(np.clip(ug,-.1,.1)+x0,0*ug+1.14,-.012)[0][:,2]; ye=np.interp(np.abs(ug),[0,.070,.092,.104,.113],[1.0660,1.0640,1.048,1.050,1.075]); G=[]
    for t_ in np.linspace(0,1,9): p,nn=fb(ug+x0,yt+(ye-yt)*t_,-.0045-.004*t_**4-.012*ss(.25,0,t_)); G.append(p)
    v,nv,f,st=grid_mesh(np.array(G),False)
    if nv[:,2].mean()<0: nv=-nv; f=f[:,::-1].copy()
    s.add(part('bangback',(v,nv,f,st),lambda q:(np.tile(hx('24150e'),(len(q.P),1)),.65),s.r.rigid('Head'),dens=.6,mat='hair',ao=.4))
    for sg in(-1,1):
        for x_a,x_b,y1,w,th_,dz_ in((.080,.1035,.944,.023,.0115,-.001),(.090,.1100,.925,.025,.0120,-.007),(.098,.1165,.900,.022,.0115,-.016)):
            Y=np.array([1.136,1.112,1.080,1.045,1.005,(1.005+y1)/2,y1]); X=np.array([x_a-.004,x_a+(x_b-x_a)*.55,x_b-.002,x_b+.001,x_b,x_b-.001,x_b-.003]); xc=np.minimum(X,.094); z0=fb(x0+sg*xc,np.maximum(Y,1.045),0)[0][:,2]-1.0*(X-xc)+dz_; z0[0]-=.012; z0[4:]-=np.array([.002,.005,.007]); HB.lock(None,None,None,w,th_,n=18,P=np.c_[sg*X,Y,z0],N=[(sg*.75,.1,.65)]*7,root=.62,blunt=.24,tip=1.15)
    s.add(HB.part('2c1b13',W=s.r.rigid('Head'),tipc='573524',dens=.85,rough=.60,groove=.8,name='bangs'))
    ax_=np.abs(s.cen[:,0]-x0); s.kill((s.lab==SKN)&(ax_>.108)&(s.cen[:,1]>.94)&(s.cen[:,1]<1.03)&(s.cen[:,2]<.060)); tm_=(s.lab==SKN)&(s.fn[:,2]<.55)&(ax_>.094)&(s.cen[:,1]>1.006)&(s.cen[:,1]<1.07)&(s.cen[:,2]>.050)&(s.cen[:,2]<.118)
    s.paint(lambda P,N,c:(tm_[o.texel(0)[3]]*np.where(s.fn[o.texel(0)[3],2]<.35,ss(.997,1.001,P[:,1]),ss(1.007,1.011,P[:,1])),np.tile(hx('2a1a13'),(len(c),1))),rough=.65)
    # 帽子上的小白花：花瓣里的蓝斑补白，花后面印在帽子上的白影改蓝
    Q=s.cen-[x0,0,0]; oc=s.col; fw_=(Q[:,0]>.085)&(Q[:,0]<.170)&(Q[:,1]>1.115)&(Q[:,1]<1.215)&(Q[:,2]>.03)&(luma(oc)>.70)&(sat(oc)<.25); gh_=fw_&(Q[:,0]<.122)&(Q[:,1]>1.150)&(Q[:,0]*.5+Q[:,2]*.866<.1355); bl_=lambda c:c[:,2]>c[:,0]*1.45
    s.refill(lambda P,N,c,L:gh_[o.texel(0)[3]]|((P[:,0]-x0>.085)&(P[:,0]-x0<.120)&(P[:,1]>1.158)&((P[:,0]-x0)*.5+P[:,2]*.866<.1355)&(P[:,2]>.06)&~bl_(c)&(luma(c)>.5)),lambda P,N,c,L:bl_(c)&(P[:,1]>1.08)&(luma(c)>.45),h=.012); T_f=o.texel(0)[3]; pt_=fw_&~gh_
    s.paint(lambda P,N,c:((pt_[T_f]&(c[:,2]>c[:,0]*1.09)).astype(float),np.tile(hx('efecee'),(len(c),1))))
    hp=H.part('2c1b13',W=hw_,tipc='573524',dens=.62,rough=.60,groove=.8); hp['v']=hp['v']; s.add(hp); return s
ALL['beibei']=beibei
