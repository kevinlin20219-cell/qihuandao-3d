"""头、脸、眼睛、头发。"""
import numpy as np, cairocffi as ca, cv2
from kit import *
from bake import part, noise
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(0,2,4)])
mixc=lambda a,b,t:a+(np.asarray(b)-a)*np.asarray(t)[...,None]
gs=lambda d:np.exp(-d*d)
SKIN=hx('f7c6a5')
class Head:
    def __init__(s,rig,chin,top,hw,cz=None,**o):
        s.rig=rig; s.x0=rig.x0; s.chin,s.top,s.hw=chin,top,hw; s.H=top-chin; s.cz=rig['Head'][2]+.012 if cz is None else cz
        d=dict(ex=.45,ey=.455,re=.335,ew=.90,eu=.84,el=.70,tilt=4,nose=1.,ear=1.,cheek=1.,mouth='smile',mw=.36,my=.185,mc=.05,skin=SKIN,iris='6b3f22',brow=(.0062,'3a261b',.0,.0),lash=1,gaze=(0,0),jaw=1.,freck=0,neck=.043,neckto=None,fz=1.,smirk=0.); d.update(o); s.__dict__.update(d)
        H,hw,cz=s.H,s.hw,s.cz; C=lambda x,y,z:(x*hw,chin+y*H,cz+z*hw)
        s.ec=np.array(C(s.ex,s.ey,0)); a=S()
        a.ell(C(0,.60,-.10),(hw*1.0,.41*H,hw*1.10)).ell(C(0,.355,.16),(hw*.90*s.jaw,.345*H,hw*.90),k=.06).ell(C(.45,.315,.56),(.45*hw*s.jaw,.175*H,.41*hw),k=.05,m=1).ell(C(0,.105,.56),(.40*hw*s.jaw,.098*H,.33*hw),k=.06)
        a.ell(C(0,.63,.62),(.62*hw,.20*H,.36*hw),k=.06) # 额头
        s.face0=S(); s.face0.o=list(a.o)
        zf=s.hit(0,chin+.335*H,s.face0); a.ell((0,chin+.328*H,zf+.0025),(.0135*s.nose,.0105*s.nose,.0125*s.nose),k=.014)
        # 眼窝与眼皮
        s.R=hw*s.re; ez=s.hit(s.ec[0],s.ec[1],s.face0); s.yaw=13; s.ER=euler(0,s.yaw,0); s.ec[2]=ez-s.R*.80
        a.ell(s.ec,(s.R*1.11,s.R*1.09,s.R*1.10),k=.010,m=1)
        s.alm=s.almond(1.); a.ext(s.alm,.05,.001,k=.0028,comb=1,m=1,c=s.ec+s.ER@V(0,0,.05),R=s.ER)
        # 嘴
        s.mou=C(0,s.my,0); mx=s.mw*hw
        if s.mouth=='smile':
            t=np.linspace(-1,1,15); P=[]
            for u in t: x=u*mx; y=s.mou[1]+s.mc*hw*(u*u*1.7-.6)+s.smirk*u*.10*hw; P.append((x,y,s.hit(x,y,a)+.0004,.0022*(1-.35*u*u)))
            s.mline=np.array(P); a.tube(P,k=.004,comb=1); 
            for sg in(-1,1): e=P[0 if sg<0 else -1]; a.ell((e[0]+sg*.002,e[1]+.001,e[2]+.001),(.0035,.005,.003),k=.006,comb=1)
            a.ell((0,s.mou[1]-.0125-s.mc*hw*.6,s.hit(0,s.mou[1]-.012-s.mc*hw*.6,a)-.002),(.014,.0055,.0045),k=.009)
        else:
            s.mpoly=s.mshape(mx,o.get('mh',.52)*mx*2); z=s.hit(0,s.mou[1],a); s.mz=z; a.ext(s.mpoly,.021,.0012,k=.003,comb=1,c=(0,s.mou[1],z-.004))
        s.noear=S(); s.noear.o=list(a.o)
        # 耳朵
        E=S(); q=C(.985,.40,-.10); Rr=euler(0,24,-7); er=s.ear; E.ell(q+V(.012*er,0,-.004),(.0105,.036*er,.0255*er),R=Rr).ell(q+V(.0225*er,.002,.002),(.0085,.0265*er,.0175*er),k=.006,comb=1,R=Rr).ell(q+V(.0135*er,-.004*er,.012*er),(.006,.0105*er,.0065*er),k=.006,R=Rr); s.earc=np.array(q)+V(.012*er,0,-.004); s.earR=Rr
        a.push(); 
        for w in E.o: w.mir=1; a.o.append(w)
        a.pop(k=.010)
        nb=s.neckto if s.neckto is not None else rig['Neck'][1]-.05; a.cone((0,nb,rig['Neck'][2]+.004),(0,chin+.24*H,cz-.10*hw),s.neck*1.12,s.neck*.95,k=.018); s.nb=nb; a.plane((0,-1,0),-nb,comb=2,k=.004)
        s.s=a
    def almond(s,k,n=44):
        t=np.linspace(0,2*np.pi,n,endpoint=False); c,q=np.cos(t),np.sin(t); r=s.R; x=c*s.ew*r; y=np.where(q>0,s.eu*np.abs(q)**.86,-s.el*np.abs(q)**.94)*r; a=np.radians(s.tilt); return np.c_[x*np.cos(a)-y*np.sin(a)*0,y+x*np.tan(a)]*k
    def mshape(s,mx,h):
        # 开口笑：上边微弯，下边大弧，嘴角上翘
        t=np.linspace(0,np.pi,22); up=np.c_[np.cos(t)*mx,(np.cos(t)**2)*.30*mx-.0*h]; b=np.c_[-np.cos(t)*mx,-np.sin(t)**.80*h*.78+(np.cos(t)**2)*.30*mx]; return np.vstack([up,b[1:-1]])+[0,.18*h]
    def hit(s,x,y,g=None,z0=None):
        "从正面看过去，(x,y) 处的表面 z"
        g=g or s.s; x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); sh=x.shape; P=np.stack([x.ravel(),y.ravel(),np.full(x.size,(z0 or s.cz+.35))],1); on=np.ones(len(P),bool)
        for _ in range(160): d=g.d(P); P[:,2]-=np.clip(d*.75,-.004,.03); 
        r=P[:,2].reshape(sh); return float(r) if r.ndim==0 else r
    def eyew(s,p2,k,sd=1):
        "眼睛局部平面坐标（右眼镜像）→ 眼皮表面"
        g=s.noear; o=[]; 
        p2=np.asarray(p2,float); base=s.ec+(s.ER@np.c_[p2,np.full(len(p2),s.R*1.6)].T).T; d=s.ER@V(0,0,-1); P=base.copy()
        # 只打到眼皮外壳：把开口堵上再求交
        h=S(); h.o=[w for w in s.face0.o]; h.ell(s.ec,(s.R*1.11,s.R*1.09,s.R*1.10),k=.010)
        for _ in range(120): P+=d*np.clip(h.d(P)*.8,-.003,.02)[:,None]
        _,N=h.fit(P,0); P=P+N*k; 
        if sd<0: P=P*[-1,1,1]; N=N*[-1,1,1]
        return P,N
    def skinpaint(s):
        H,hw,cz,chin=s.H,s.hw,s.cz,s.chin
        def f(q):
            P=q.P; x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; n=len(P); c=np.tile(s.skin,(n,1)).astype(float); fr=ss(cz+.1*hw,cz+.5*hw,z)
            red=np.array([.97,.50,.42]); c=mixc(c,red,.62*s.cheek*fr*gs(np.hypot((x-.62*hw)/(.34*hw),(y-chin-.275*H)/(.115*H))**1.1)); c=mixc(c,red,.30*fr*gs(np.hypot(x/.015,(y-chin-.33*H)/.012))); c=mixc(c,np.array([.98,.66,.58]),.18*fr*gs(np.hypot(x/.03,(y-chin-.06*H)/.018)))
            er=ss(.99*hw,1.10*hw,x); c=mixc(c,np.array([.96,.54,.44]),.45*er); 
            c=mixc(c,np.array([.90,.60,.47]),.30*ss(chin+.12*H,chin-.05*H,y)*(1-fr*.6)) # 下巴底、脖子略深
            # 眼睛周围：上眼皮淡淡的粉棕，眼线
            l=(s.ER.T@(np.c_[x,y,z]-s.ec).T).T; e=s.edge(l[:,:2],s.alm); near=(l[:,2]>0)&(z>cz)
            c=mixc(c,np.array([.93,.62,.53]),near*.40*gs(np.maximum(e,0)/(.20*s.R))*ss(-.2*s.R,.35*s.R,l[:,1])); c=mixc(c,np.array([.50,.27,.20]),near*ss(.0021,.0003,np.abs(e+.0002))*ss(.1*s.R,-.2*s.R,l[:,1])*.55); c=mixc(c,np.array([.30,.16,.13]),near*ss(.0008,-.0012,e)*ss(-.1*s.R,.25*s.R,l[:,1])*.9)
            if s.lash: c=mixc(c,np.array([.80,.47,.38]),near*.5*ss(.0016,.0004,np.abs(e-.235*s.R))*ss(.42*s.R,.62*s.R,l[:,1])) # 双眼皮
            X=P[:,0]
            if s.mouth=='smile':
                M=s.mline; d=np.hypot(X-np.interp(X,M[:,0],M[:,0]),y-np.interp(X,M[:,0],M[:,1])); d=np.minimum(d,1); c=mixc(c,np.array([.62,.27,.23]),(z>cz)*ss(.0026,.0006,d)*.95); low=M[:,1].min(); c=mixc(c,np.array([.95,.55,.50]),(z>cz)*.42*gs(np.hypot(X/(.42*s.mw*hw*2*.7),(y-low+.0045)/.0062)))
            else:
                d=s.edge(np.c_[X,y-s.mou[1]],s.mpoly); fz=(z>cz+.3*hw); c=mixc(c,np.array([.80,.40,.35]),fz*ss(.0042,.0008,np.abs(d-.0012))*.65); ins=fz*ss(.0002,-.0014,d); c=mixc(c,np.array([.46,.10,.12]),ins); c=mixc(c,np.array([.25,.04,.06]),ins*ss(s.mz-.012,s.mz-.035,z))
            if s.freck:
                r=np.random.default_rng(5)
                for _ in range(s.freck): fx,fy=r.uniform(.30,.80)*hw,chin+r.uniform(.27,.355)*H; sg=r.choice([-1,1]); c=mixc(c,np.array([.80,.50,.36]),(z>cz)*.55*ss(.0022,.0009,np.hypot(X-sg*fx,y-fy)))
            sc=ss(.70,.80,(y-chin)/H)*0; return c,.52+.10*(1-fr)-.0*sc
        return f
    @staticmethod
    def edge(p,poly):
        "到多边形边界的距离，外面为正"
        e=S(); e.ext(poly,9,.0); return e.d(np.c_[p,np.zeros(len(p))])
    def parts(s,tri=5200):
        hw,H=s.hw,s.H; R=s.rig; off=V(s.x0,0,0); out=[]; m=lambda a:(a[0]+off,*a[1:])
        a=s.s.mesh((-hw*1.45,s.nb-.004,s.cz-hw*1.4),(hw*1.45,s.top+.012,s.cz+hw*1.4),.0022,tri=tri); pf=s.skinpaint(); sh=lambda fn:(lambda q:(setattr(q,'P',q.P-off),fn(q))[1])
        nk=lambda P:R.top(np.stack([np.zeros(len(P))]*len(R.names),1)+0)
        def W(P): 
            t=ss(s.chin-.02,s.chin+.03,P[:,1]); return {'Head':t,'Neck':(1-t)*ss(R['Neck'][1]-.03,R['Neck'][1]+.02,P[:,1])+1e-6,'Spine2':(1-t)*(1-ss(R['Neck'][1]-.03,R['Neck'][1]+.02,P[:,1]))}
        out.append(part('skin',m(a),sh(pf),R.mix(W),dens=1.75,mat='skin',ao=.85))
        hd=R.rigid('Head')
        for sd in(1,-1):
            # 眼球
            e=S(); e.ell((0,0,0),(s.R,)*3); v,n,f=e.mesh((-s.R*1.1,-s.R*1.1,-s.R*.05),(s.R*1.1,s.R*1.1,s.R*1.1),.003,tri=420); c=s.ec*[sd,1,1]; RR=euler(0,s.yaw*sd,0); im=eyeimg(s.iris,sd,s.gaze); 
            def ep(q,RR=RR,c=c,im=im): 
                l=(RR.T@(q.P-off-c).T).T/s.R; return samp(im,l[:,0]/2.2+.5,.5-l[:,1]/2.2)[:,:3],.10
            out.append(part('eye',((RR@v.T).T+c+off,(RR@n.T).T,f),ep,hd,dens=2.1,mat='eye',ao=.55))
            # 眼皮（眨眼用）：平时收在上眼皮里，闭眼时翻下来
            th=np.linspace(-1.2,1.2,13); ph=np.linspace(0,1,9); r=s.R*1.045; g=lambda b,t:np.stack([np.sin(th)[None]*np.cos(b[:,None])*r,np.sin(b[:,None])*r+0*th[None],np.cos(th)[None]*np.cos(b[:,None])*r],-1).reshape(-1,3)
            ang=lambda a,b:np.radians(a+(b-a)*ph); op=g(ang(100,62),0)*[1,1,1]; cl=g(ang(100,-40),0); i=np.arange(8)[:,None]*13+np.arange(12)[None]; f=np.concatenate([np.stack([i,i+13,i+14],-1).reshape(-1,3),np.stack([i,i+14,i+1],-1).reshape(-1,3)]).astype(np.int32); nn=unit(cl); f=fixw(cl.astype(np.float32),f,nn); 
            opw=((RR@(op*.93).T).T+c+off); clw=((RR@cl.T).T+c+off); edge=np.repeat(ph,13); st=np.c_[edge,np.tile(th,9)]
            out.append(part('lid',(opw.astype(np.float32),(RR@nn.T).T,f,st),lambda q:(mixc(np.tile(s.skin*[.985,.93,.90],(len(q.P),1)),[.25,.13,.11],ss(.90,.95,q.st[:,0])),.55),hd,dens=.9,mat='skin',ao=0,morph=clw,cast=False))
            # 睫毛
            k=len(s.alm); up=s.alm[1:k//2]*1.035; P,N=s.eyew(up,.0006,sd); u=np.linspace(0,1,len(P)); P=cat(P,16); N=unit(cat(N,16)); u=np.linspace(0,1,16) # u=0 外眼角
            wd=.0021*(1.2-u)**.8*(1.25 if s.lash else .95)*(.35+.65*ss(0,.12,u))*(.4+.6*ss(1,.8,u)); LK=lambda q:(np.tile([.13,.075,.065],(len(q.P),1)),.55)
            out.append(part('lash',m(sweep(P,ring(6),wd*1.25,wd*.9,N)),LK,hd,dens=.8,mat='plain',ao=0,cast=False))
            if s.lash>0:
                for j,(a0,ln,cu) in enumerate(((1,.42,.10),(4,.36,.13),(7,.27,.13))[:int(s.lash*3)]):
                    p0=s.alm[a0+1]*1.02; dr=unit(p0*[1.,1.05]+[.35*s.R,.10*s.R]); q2=np.array([p0+dr*s.R*ln*t+np.array([0,1.])*s.R*cu*t*t*2 for t in np.linspace(0,1,6)]); PP,NN=s.eyew(q2,.0008,sd); PP=PP+NN*(np.linspace(0,1,6)**1.5*.0035)[:,None]; w_=np.linspace(1,.12,6)*.0019; out.append(part('lash',m(sweep(PP,ring(5),w_,w_*.7,NN)),LK,hd,dens=.8,mat='plain',ao=0,cast=False))
            # 眉毛
            bw,bc,bang,bup=s.brow[:4]; blen=s.brow[4] if len(s.brow)>4 else 1.; t=np.linspace(0,1,12); bx=(s.ex*hw)+(t-.46)*s.R*2.05*blen; by=s.ec[1]+s.R*(1.38+bup)+s.R*.26*np.sin(np.pi*(t*.80+.12))-s.R*.10+(t-.5)*bang*s.R+(s.smirk*sd*.10*s.R); bz=s.hit(bx,by,s.face0); P=np.c_[bx,by,bz]; _,N=s.face0.fit(P,0); P=P+N*.0008; 
            if sd<0: P=P*[-1,1,1];N=N*[-1,1,1]
            wd=bw*np.sin(np.pi*np.clip(t*.86+.12,0,1))**.55*(1-.45*t); out.append(part('brow',m(sweep(P,LOCK,wd,.0030,N)),lambda q,bc=bc:(hx(bc)*(1+.10*(noise(q.P,900)-.5))[:,None],.7),hd,dens=.8,mat='hair',ao=.2,cast=False))
        if s.mouth!='smile':
            up=s.mpoly[:22]; inn=np.vstack([up*[.97,1]+[0,.002],(up*[.90,1]+[0,-.0085*(1.25 if s.mouth=='grin' else 1)])[::-1]]); t=S(); t.ext(inn,.0045,.0022,c=(0,s.mou[1],s.mz-.0105)); 
            if s.mouth=='grin': lo=s.mpoly[22:]; 
            T=t.mesh((-.06,s.mou[1]-.06,s.mz-.03),(.06,s.mou[1]+.04,s.mz+.01),.0016,tri=260); out.append(part('teeth',m(T),lambda q:([.985,.965,.93],.28),hd,mat='eye',ao=.35)); 
            tg=S(); yb=s.mpoly[:,1].min(); tg.ell((0,s.mou[1]+yb+.002,s.mz-.012),(s.mw*hw*.62,.0105,.014)); T=tg.mesh((-.06,s.mou[1]+yb-.02,s.mz-.04),(.06,s.mou[1]+yb+.02,s.mz+.01),.002,tri=200)
            if s.mouth=='open': out.append(part('tongue',m(T),lambda q:([.95,.47,.46],.35),hd,mat='skin',ao=.4))
        return out
def samp(im,u,v):
    h,w=im.shape[:2]; n=len(u); W=4096; m=-(-n//W)*W; f=lambda a,k:np.pad((a*k-.5).astype(np.float32),(0,m-n)).reshape(-1,W); r=cv2.remap(im,f(u,w),f(v,h),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return r.reshape(m,-1)[:n]
def surf(w,h,ppm=None):
    s=ca.ImageSurface(ca.FORMAT_ARGB32,w,h); return s,ca.Context(s)
def arr(s): a=np.frombuffer(s.get_data(),np.uint8).reshape(s.get_height(),s.get_stride()//4,4)[:,:s.get_width()].astype(np.float32)/255; al=a[...,3:]; return np.concatenate([a[...,2::-1]/np.maximum(al,1e-4),al],-1).astype(np.float32)
def eyeimg(iris,sd,gaze=(0,0),S_=640):
    "眼球贴图：[-1.1,1.1] 见方，朝外为 z"
    s,c=surf(S_,S_); c.scale(S_/2.2,S_/2.2); c.translate(1.1,1.1); c.set_source_rgb(.985,.98,.975); c.paint()
    b=np.array(hx(iris)); gx,gy=gaze[0]-.10*sd,-gaze[1]+.02; r=.60; c.save(); c.translate(gx,gy)
    g=ca.RadialGradient(0,0,0,0,0,r); g.add_color_stop_rgba(0,*(b*.42),1); g.add_color_stop_rgba(.50,*(b*.62),1); g.add_color_stop_rgba(.84,*(b*.72),1); g.add_color_stop_rgba(.95,*(b*.30),1); g.add_color_stop_rgba(1,*(b*.25),1); c.arc(0,0,r,0,7); c.set_source(g); c.fill()
    # 下半圈透光
    c.arc(0,0,r*.90,0,7); c.clip(); g=ca.RadialGradient(0,r*.62,0,0,r*.55,r*.80); L_=np.clip(b*1.9+[.10,.06,.02],0,1); g.add_color_stop_rgba(0,*L_,.95); g.add_color_stop_rgba(.55,*np.clip(b*1.35,0,1),.55); g.add_color_stop_rgba(1,*b,0); c.set_source(g); c.paint()
    rng=np.random.default_rng(3)
    for i in range(46): a=rng.uniform(0,6.28); c.move_to(np.cos(a)*r*.42,np.sin(a)*r*.42); c.line_to(np.cos(a)*r*.84,np.sin(a)*r*.84); c.set_line_width(.012); c.set_source_rgba(*np.clip(b*2.0,0,1),.16); c.stroke()
    c.arc(0,0,r*.46,0,7); c.set_source_rgb(.055,.035,.035); c.fill(); c.restore()
    # 上眼皮投下的影子
    g=ca.LinearGradient(0,-.95,0,-.15); g.add_color_stop_rgba(0,.20,.13,.18,.62); g.add_color_stop_rgba(.55,.30,.20,.26,.28); g.add_color_stop_rgba(1,.4,.3,.36,0); c.set_source(g); c.paint()
    # 高光：两只眼同一侧
    def blob(x,y,rx,ry,a): c.save(); c.translate(gx+x,gy+y); c.scale(rx,ry); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgba(1,1,1,a); c.fill()
    blob(.21,-.24,.155,.175,.98); blob(-.20,.25,.075,.075,.75); blob(.30,.02,.04,.045,.55)
    return cv2.GaussianBlur(arr(s),(0,0),1.1)
# ---------------- 头发 ----------------
class Hair:
    "绕着发旋（W 方向）往外铺的一层层发束。a=离发旋的角度，psi=绕发旋的角度（0 前，90 角色左侧 +x，180 后）"
    def __init__(s,h,tilt=24,grow=.012,top=0,wx=0,seed=1,rad=None):
        s.h=h; hw,H=h.hw,h.H; s.C=V(0,h.chin+.60*H,h.cz-.10*hw); s.R=V(hw*1.0,.41*H+top,hw*1.10)+grow if rad is None else np.array(rad); t=np.radians(tilt); s.W=unit(V(wx,np.cos(t),-np.sin(t))); s.U=unit(V(0,0,1)-s.W*s.W[2]); s.X=np.cross(s.W,s.U); s.X*=np.sign(s.X[0]); s.r=np.random.default_rng(seed); s.L=[]; s.id=0
    def dir(s,a,p): a,p=np.radians(a),np.radians(p); return np.cos(a)[...,None]*s.W+np.sin(a)[...,None]*(np.cos(p)[...,None]*s.U+np.sin(p)[...,None]*s.X)
    def pt(s,a,p,h=0):
        a,p,h=np.broadcast_arrays(np.asarray(a,float),np.asarray(p,float),np.asarray(h,float)); d=s.dir(a,p); q=s.C+d*s.R; n=unit(d/s.R); return q+n*h[...,None],n
    def lock(s,a,p,h,w,th,n=10,tip=.9,root=.25,prof=LOCK,N=None,P=None,blunt=0.):
        "a,p,h: 控制点（角度、角度、离头皮高度）；P 直接给三维点"
        t=np.linspace(0,1,n); t=.55*t+.45*(1-(1-t)**2); rs=lambda A:np.stack([np.interp(t,np.linspace(0,1,len(A)),A[:,i]) for i in range(A.shape[1])],1) # 尖端多分几段
        if P is None: k=rs(cat(np.c_[a,p,h],48)); P,N0=s.pt(k[:,0],k[:,1],k[:,2])
        else: P=rs(cat(P,48)); N0=None; N=unit(rs(cat(N,48))) if N is not None and np.ndim(N)==2 else N
        if N is None: N=N0 if N0 is not None else unit(P-s.C)
        elif np.ndim(N)==2 and len(N)!=n: N=unit(cat(N,n))
        pw=(root+(1-root)*ss(0,.35,t))*np.maximum(1-ss(blunt,1,t)**1.15*1.0,.0 if not blunt else 0)**tip if blunt else (root+(1-root)*ss(0,.38,t))*np.clip(1-t**2.4,0,1)**tip; pw=np.maximum(pw,.02)
        m=sweep(P,prof,w*pw,th*np.minimum(.35+.65*pw,.06+2.6*pw),N); s.id+=1; m[3][:,1]=m[3][:,1]*.98+s.id; s.L.append(m); return m
    def dome(s,end,h=.0,na=16,np_=56,k=.96,edge=-.006):
        p=np.linspace(0,360,np_,endpoint=False); e=end(p); t=np.linspace(0,1,na); A=t[:,None]*e[None]*k; hh=h+(edge-h)*ss(.80,1,t)[:,None]*np.ones(np_); P,N=s.pt(A,np.broadcast_to(p,A.shape),hh); v=P.reshape(-1,3); i=np.arange(na-1)[:,None]*np_+np.arange(np_)[None]; j=np.arange(na-1)[:,None]*np_+(np.arange(np_)[None]+1)%np_; f=np.concatenate([np.stack([i,j,j+np_],-1).reshape(-1,3),np.stack([i,j+np_,i+np_],-1).reshape(-1,3)]).astype(np.int32); n=N.reshape(-1,3); f=fixw(v,f,n); nn=normals(v,f); ps=np.where(p>180,360-p,p); s.L.append((v.astype(np.float32),nn,f,np.c_[np.repeat(t,np_),np.tile(ps/360*22,na)+.3])); return s
    def part(s,col,W=None,dens=.85,rough=.50,name='hair',tipc=None,L_=None,streak=1.,groove=1.):
        L0=L_ or s.L; v,n,f,st=merge(L0); x=V(s.h.x0,0,0); c0=hx(col); c1=hx(tipc) if tipc else np.clip(c0*1.45+.02,0,1)
        def pf(q):
            t,u=q.st[:,0],q.st[:,1]; i=np.floor(u); sa=noise(np.c_[u*9,t*1.3,i*.37],1.)-.5; sb=noise(np.c_[u*26,t*2.2,i*.7],1.)-.5; r=noise(np.c_[i*1.7,i*.9,i*.3],1.)-.5; c=mixc(np.tile(c0*.86,(len(t),1)),c1,np.clip(ss(0,1,t)*.62+.12+sa*.26*streak+sb*.16*streak+r*.26,0,1)); return c,rough+sb*.15
        def bf(q):
            t,u=q.st[:,0],q.st[:,1]; i=np.floor(u); r=noise(np.c_[u*13,t*.9,i*.7],1.)-.5; f=noise(np.c_[u*34,t*1.6,i*.7],1.)-.5; return (r*.0026+f*.0009)*groove*ss(0,.12,t)*ss(1.02,.86,t)
        return part(name,(v+x,n,f,st),pf,W or s.h.rig.rigid('Head'),dens=dens,mat='hair',bump=bf)
    def ray(s,lon,lat,h=0,g=None):
        "以头心为原点的经纬度（lon 0 正前、+ 角色左侧；lat 0 眉毛上缘、90 头顶）→ 头皮上 h 米"
        lon,lat=np.radians(np.asarray(lon,float)),np.radians(np.asarray(lat,float)); d=np.stack([np.cos(lat)*np.sin(lon),np.sin(lat),np.cos(lat)*np.cos(lon)],-1); r=np.full(len(d),.30); g=g or s.h.face0
        for _ in range(60): r-=np.clip(g.d(s.C+d*r[:,None])*.85,-.01,.05)
        P=s.C+d*r[:,None]; _,N=g.fit(P,0); return P+N*np.asarray(h,float)[...,None],N
    def face(s,P,w,th,n=12,**k):
        "发束：P=[(经度, 纬度, 离皮肤多远米)]"
        q=cat(np.array(P,float)*[1,1,1000],n); P_,N=s.ray(q[:,0],q[:,1],q[:,2]/1000); return s.lock(None,None,None,w,th,n=n,P=P_,N=N,**k)
def ends(tab):
    "psi→角度 的表，周期插值（对称表只写 0..180）"
    a=np.array(tab,float); a=np.vstack([a,np.c_[360-a[::-1][:,0],a[::-1][:,1]]]) if a[-1,0]<=180 else a; a=a[np.unique(a[:,0],return_index=True)[1]]; return lambda p:np.interp(np.asarray(p)%360,a[:,0],a[:,1],period=360)
