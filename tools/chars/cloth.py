"""身体、手、衣服、裤子、鞋、背包、小物件。所有东西先按左右对称、中线 x=0 做，最后整体挪到骨架中线。"""
import numpy as np, cairocffi as ca, cv2
from kit import *
from bake import part, noise
from head import hx, mixc, gs, surf, arr, samp, SKIN
class Sheet:
    "一张贴在身体前面 / 后面的画：米为单位画图，x 向右（画面里角色的左手边）、y 向上。c=颜色，h=高低（灰度 1=凸 1 毫米×amp）"
    def __init__(s,x0,x1,y0,y1,ppm=2600):
        s.b=(x0,x1,y0,y1); s.w,s.H=int((x1-x0)*ppm),int((y1-y0)*ppm); s.ppm=ppm; s.sc,s.c=surf(s.w,s.H); s.sh,s.h=surf(s.w,s.H)
        for c in(s.c,s.h): c.scale(ppm,-ppm); c.translate(-x0,-y1); c.set_line_cap(ca.LINE_CAP_ROUND); c.set_line_join(ca.LINE_JOIN_ROUND)
        s.im=None
    def path(s,c,P,close=False,smooth=False):
        P=np.asarray(P,float); P=cat(np.c_[P,np.zeros(len(P))],len(P)*10)[:,:2] if smooth else P
        c.new_path(); c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]
        if close: c.close_path()
    def fill(s,P,col,a=1,smooth=False,h=None): s.path(s.c,P,True,smooth); s.c.set_source_rgba(*(hx(col) if isinstance(col,str) else col),a); s.c.fill(); h is not None and s.hfill(P,h,smooth)
    def hfill(s,P,h,smooth=False): s.path(s.h,P,True,smooth); s.h.set_source_rgba(1,1,1,1) if h>0 else s.h.set_source_rgba(0,0,0,1); s.h.push_group(); s.h.set_source_rgba(*([1]*3 if h>0 else [0]*3),abs(h)); s.h.fill(); s.h.pop_group_to_source(); s.h.paint()
    def line(s,P,col,w,a=1,dash=None,smooth=False,close=False,h=None):
        s.path(s.c,P,close,smooth); s.c.set_line_width(w); s.c.set_dash(dash or []); s.c.set_source_rgba(*(hx(col) if isinstance(col,str) else col),a); s.c.stroke(); s.c.set_dash([])
        if h: s.path(s.h,P,close,smooth); s.h.set_line_width(w*1.15); v=1 if h>0 else 0; s.h.set_source_rgba(v,v,v,abs(h)); s.h.stroke()
    def seam(s,P,smooth=False,dark=.32,stitch='ffffff',off=.0035,close=False,sa=.35):
        "缝：一道凹线，旁边一排针脚"
        s.line(P,(0.1,.06,.08),.0018,dark,smooth=smooth,close=close,h=-1); P=np.asarray(P,float); Q=cat(np.c_[P,np.zeros(len(P))],max(30,len(P)*10))[:,:2] if smooth else P
        if stitch: 
            t=np.gradient(Q,axis=0); n=np.c_[-t[:,1],t[:,0]]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; s.line(Q+n*off,stitch,.0011,sa,dash=[.0035,.0026])
    def circ(s,x,y,r,col,a=1,h=None): t=np.linspace(0,6.283,26)[:-1]; s.fill(np.c_[x+r*np.cos(t),y+r*np.sin(t)],col,a,h=h)
    def get(s):
        if s.im is None: s.im=arr(s.sc); g=arr(s.sh); s.hi=cv2.GaussianBlur((g[...,0]-.0)*g[...,3]-(1-g[...,0])*g[...,3],(0,0),s.ppm*.0006)[...,None]
        return s.im,s.hi
    def on(s,P,c,mask=1.):
        im,_=s.get(); x0,x1,y0,y1=s.b; u,v=(P[:,0]-x0)/(x1-x0),(y1-P[:,1])/(y1-y0); r=samp(im,u,v); ok=(u>0)&(u<1)&(v>0)&(v<1); return mixc(c,r[:,:3],r[:,3]*ok*mask)
    def z(s,P,mask=1.):
        _,h=s.get(); x0,x1,y0,y1=s.b; u,v=(P[:,0]-x0)/(x1-x0),(y1-P[:,1])/(y1-y0); return samp(h,u,v)[:,0]*((u>0)&(u<1)&(v>0)&(v<1))*mask
def shifted(p,off):
    "零件整体挪位（上色仍按原坐标）"
    q=dict(p); q['v']=(p['v']+off).astype(np.float32); f=p['paint']; b=p['bump']
    def w(fn): 
        def g(z): z.P=z.P-off; return fn(z)
        return g
    q['paint']=w(f); q['bump']=w(b) if b else None
    if p['morph'] is not None: q['morph']=p['morph']+off
    return q
def mirrored(p,W=None):
    q=dict(p); m=np.array([-1.,1,1]); q['v']=(p['v']*m).astype(np.float32); q['n']=(p['n']*m).astype(np.float32); q['f']=p['f'][:,::-1].copy(); f=p['paint']; b=p['bump']
    def w(fn):
        def g(z): z.P=z.P*m; z.N=z.N*m; return fn(z)
        return g
    q['paint']=w(f); q['bump']=w(b) if b else None; q['W']=W or p['W']; return q
def weave(P,s=1.): return (noise(P,900)-.5)*.00022*s+(noise(P,260)-.5)*.00035*s
def tone(q,c,var=.05): "布料：大面积轻微深浅 + 朝上的面略亮"; c=np.broadcast_to(np.asarray(c,float),(len(q.P),3)); return c*(1+var*(noise(q.P,22)-.5)*2+.05*(noise(q.P,420)-.5)+.05*q.N[:,1])[:,None]
def drape(g,P,off,n=None,it=60):
    "把一条线贴到形状表面外 off 米"
    P=np.asarray(P,float); P=cat(P,n) if n else P; h=S(); h.o=list(g.o); h.off(off); Q,N=h.fit(P,it); return Q.astype(float),N.astype(float)
STRAP=np.array([[-1,-.5],[-1,.3],[-.8,.5],[.8,.5],[1,.3],[1,-.5]],float)
def flat(q,c,r=.7,m=0): return c,r,m
def plain(c,r=.7,m=0,var=.04): c=hx(c) if isinstance(c,str) else np.asarray(c,float); return lambda q:(tone(q,c,var),r,m)
def strap(g,P,w,th,W,col,off=.001,n=26,name='strap',edge=None,dens=.6,rough=.75):
    Q,N=drape(g,P,off+th*.4,n); m=sweep(Q,STRAP,w/2,th,N); c=hx(col); e=hx(edge) if edge else c*.72
    def pf(q): s=q.st[:,1]*6; x=np.abs((q.st[:,1]*6-3)/1.2); return tone(q,mixc(np.tile(c,(len(s),1)),e,ss(.66,.80,x)*(q.st[:,1]>.3)*.8),.05),rough
    return part(name,m,pf,W,dens=dens),Q,N
def buckle(P,N,T,w,h,col,W,d=.006,name='buckle',rough=.35,metal=0.,inner=True):
    "小扣子：圆角方框"
    R=look(T,N); a=S(); a.box((0,0,0),(w/2,h/2,d/2),.0022)
    if inner: a.box((0,0,d*.5),(w/2-.0045,h/2-.0045,d*.35),.001,comb=1,k=.001)
    v,n,f=a.mesh((-w,-h,-d*2),(w,h,d*2),.0016,tri=150); return part(name,((R@v.T).T+P,(R@n.T).T,f),plain(col,rough,metal),W,dens=.55,mat='plain')
class Body:
    def __init__(s,rig):
        s.r=rig; J=rig.j; s.x0=rig.x0; f=lambda k:(J['Left'+k]*[1,1,1]-[s.x0,0,0]); s.sh,s.el,s.wr=f('Arm'),f('ForeArm'),f('Hand'); s.hp,s.kn,s.an,s.to,s.te=f('UpLeg'),f('Leg'),f('Foot'),f('ToeBase'),f('Toe_End'); s.ny=J['Neck'][1]; s.sz=J['Spine2'][2]; s.hz=J['Hips'][2]; s.off=V(s.x0,0,0); s.P=[]
    def add(s,*p,mir=False,Wr=None):
        for q in p: 
            s.P.append(shifted(q,s.off))
            if mir: s.P.append(shifted(mirrored(q,Wr),s.off))
    # ---------- 手 ----------
    def hands(s,skin=SKIN,fat=1.,r=.0088,pal=.0165,glove=None,cuffx=None,big=1.):
        for sd in('Left','Right'):
            J=s.r.j; g=S(); h=J[sd+'Hand']; sg=1 if sd=='Left' else -1; e=J[sd+'ForeArm']; F=['Index','Middle','Ring','Pinky']; m1=[J[f'{sd}Hand{f}1'] for f in F]; cen=(m1[0]+m1[3])/2
            a=np.array([sg,0,0.]); fr=.031*fat; g.tube([(*(e+(h-e)*.15),fr*1.05),(*(e+(h-e)*.5),fr*1.0),(*(h-a*.01),fr*.80)])
            for i,m in enumerate(m1): b=h+(m-h)*.18+(m-cen)*.15; g.cone(b,h+(m-h)*.86,pal*fat*.95,pal*fat*(.86 if i<3 else .78),k=.016)
            for i,f in enumerate(F):
                q=[J[f'{sd}Hand{f}{k}'] for k in(1,2,3,4)]; rr=r*fat*(1,1.03,1,.90)[i]; g.push(); g.tube([(*q[0],rr*1.10),(*q[1],rr*1.04),(*q[2],rr*.98),(*(q[3]-(q[3]-q[2])*.15),rr*.90)]); g.pop(k=.0045)
            t=[J[f'{sd}HandThumb{k}'] for k in(1,2,3,4)]; g.push(); g.tube([(*(t[0]*.7+h*.3),pal*.75*fat),(*t[1],r*1.32*fat),(*t[2],r*1.18*fat),(*(t[3]-(t[3]-t[2])*.15),r*1.0*fat)]); g.pop(k=.012)
            lo=np.minimum(h,np.min([J[k] for k in J if k.startswith(sd+'Hand')],0))-.05; hi=np.maximum(h,np.max([J[k] for k in J if k.startswith(sd+'Hand')],0))+.05
            lo[0],hi[0]=(e[0]+.02,hi[0]) if sg>0 else (lo[0],e[0]-.02); a=g.mesh(lo,hi,.0024,tri=2300)
            tips=[J[f'{sd}Hand{f}{k}'] for f in F for k in(1,2)]+[t[2]]; te=[J[f'{sd}Hand{f}4'] for f in F]+[t[3]]
            def pf(q,tips=tips,te=te,skin=skin):
                c=np.tile(skin,(len(q.P),1)).astype(float); 
                for p in tips: c=mixc(c,[.95,.55,.45],.24*gs(np.linalg.norm(q.P-p,axis=1)/.011)*(q.N[:,1]>-.2))
                for p in te: c=mixc(c,[.96,.52,.44],.38*gs(np.linalg.norm(q.P-p,axis=1)/.013))
                return c,.56
            W=s.r.hand(sd); s.P.append(part('hand',a,pf,W,dens=.95,mat='skin',ao=.8))
            s.hand=getattr(s,'hand',{}); s.hand[sd]=(g,m1,h,a)
            if glove: glove(s,sd,g,m1,h,q0=J)
    # ---------- 上衣 ----------
    def top(s,sec,slv,k=.03,folds=1.,neck=None):
        "sec 躯干截面 (y, 半宽, 半厚, 中心z[, 方度])；slv 袖子 (x, 半高, 半厚)"
        g=S(); g.loft([(y,0,cz,rx,rz,(e[0] if e else 2.3)) for y,rx,rz,cz,*e in sec],cap=.012)
        R=look((1,0,0),(0,0,1)); sy,sz=s.sh[1],s.sh[2] # 局部 y=+x；局部 x = 世界 -y…
        X=R[:,0]; f=lambda x:np.interp(x,[s.sh[0],s.el[0],s.wr[0]],[0,s.el[1]-sy,s.wr[1]-sy]); fz=lambda x:np.interp(x,[s.sh[0],s.el[0],s.wr[0]],[sz,s.el[2],s.wr[2]])
        g.push(); g.loft([(x,X[1]*(sy+f(x)),fz(x),ry,rz,2.1) for x,ry,rz in slv],cap=.006,R=R,m=1); g.pop(k=k); return g
    def sleeve_folds(s,g,x0,x1,amp=.004,n=5,seed=1,r=.05):
        "袖子上堆起来的褶：一道道斜着绕手臂的鼓包"
        rn=np.random.default_rng(seed); sy,sz=s.sh[1],s.sh[2]
        for i in range(n):
            x=x0+(x1-x0)*(i+.5)/n; ph=rn.uniform(0,6.28); tilt=rn.uniform(-.28,.28)*r; ln=rn.uniform(1.6,3.2); y=np.interp(x,[s.sh[0],s.el[0],s.wr[0]],[s.sh[1],s.el[1],s.wr[1]]); z=np.interp(x,[s.sh[0],s.el[0],s.wr[0]],[s.sh[2],s.el[2],s.wr[2]])
            t=np.linspace(-ln/2,ln/2,9)+ph; P=np.c_[x+tilt*np.sin(t-ph),y+r*np.cos(t),z+r*np.sin(t)]; h=S(); h.o=list(g.o); Q,_=h.fit(P,14); rr=amp*2.0*np.cos(np.linspace(-1.35,1.35,9))**.7; g.tube(np.c_[Q,np.maximum(rr,.0006)],k=amp*3.2,m=1)
        return g
    def body_folds(s,g,P,amp=.004,m=1):
        "P：几条折痕 [(x,y,z)...]，贴到表面后鼓起来"
        for q in P: 
            h=S(); h.o=list(g.o); q=cat(np.asarray(q,float),9); Q,_=h.fit(q,30); g.tube(np.c_[Q,np.maximum(amp*2*np.cos(np.linspace(-1.3,1.3,9))**.7,.0006)],k=amp*3.2,m=m)
        return g
    def hood(s,y,z,w=.085,r=.026,back=.075,drop=.02,front=.055,op=.022):
        "放下来的帽兜：绕脖子一圈的厚边 + 背后的兜"
        g=S(); t=np.linspace(-np.pi*.93,np.pi*.93,17); P=[]
        for a in t: c=np.cos(a); P.append((np.sin(a)*w*(1+.06*c),y+drop*c-(1-c)*.5*front,z-c*back*.95+(1-c)*.0,r*(1.12+.14*c-.30*ss(.70,1,abs(a)/np.pi))))
        g.tube(P,k=0); g.ell((0,y-.018,z-back*.95),(w*1.02,r*2.1,r*1.55),k=.02); g.ell((0,y+drop+.022,z-back*.55),(w*.70,r*1.5,back*.72),k=.012,comb=1); return g
    # ---------- 裤子 ----------
    def pants(s,waist,legs,k=.022,crotch=None,hole=None):
        "waist: 腰臀截面 (y,半宽,半厚,中心z)；legs: 裤腿截面 (y,cx,cz,rx,rz[,方度])"
        g=S(); g.loft([(y,0,cz,rx,rz,2.35) for y,rx,rz,cz in waist],cap=.008); g.push(); g.loft([(y,cx,cz,rx,rz,(e[0] if e else 2.15)) for y,cx,cz,rx,rz,*e in legs],cap=.006,m=1); g.pop(k=k)
        if hole: y,cx,cz,rx,rz=min(legs,key=lambda q:q[0])[:5]; g.loft([(y-.01,cx,cz,rx-hole,rz-hole),(y+.03,cx,cz,rx-hole,rz-hole),(y+.045,cx,cz,(rx-hole)*.8,(rz-hole)*.8)],m=1,comb=1,k=.003,cap=.004)
        return g
    def leg(s,secs,skin=SKIN,knee=True,lo=None,hi=None,tri=900):
        g=S(); g.loft([(y,cx,cz,rx,rz,2.) for y,cx,cz,rx,rz in secs],cap=.004)
        if knee: g.ell((s.kn[0],s.kn[1]-.002,s.kn[2]+secs_r(secs,s.kn[1])*.72),(.020,.021,.012),k=.018)
        ys=[q[0] for q in secs]; a=g.mesh((s.kn[0]-.12,min(ys)-.005,s.kn[2]-.12),(s.kn[0]+.12,max(ys)+.005,s.kn[2]+.12),.0035,tri=tri)
        def pf(q): c=np.tile(skin,(len(q.P),1)).astype(float); return mixc(c,[.95,.54,.44],.42*gs(np.linalg.norm((q.P-s.kn-V(0,0,.03))*[1,1,.7],axis=1)/.026)),.56
        s.add(part('leg',a,pf,s.r.body(),dens=.8,mat='skin',ao=.85),mir=True); return g
    def sock(s,y0,y1,r,col,stripes=(),tri=520,cx=None,cz=None):
        g=S(); f=lambda y:(np.interp(y,[s.an[1],s.kn[1]],[s.an[0],s.kn[0]]),np.interp(y,[s.an[1],s.kn[1]],[s.an[2],s.kn[2]])+.004); q=[]
        for y,k in((y0,.98),(y0+(y1-y0)*.5,1.),(y1-.012,1.03),(y1,1.0)): c=f(y); q.append((y,c[0],c[1],r*k,r*k*1.04))
        g.loft(q,cap=.004); g.tor((*f(y1-.008)[:1],y1-.008,f(y1-.008)[1]),r*.99,.0042,k=.004); a=g.mesh((s.an[0]-.1,y0-.004,s.an[2]-.1),(s.an[0]+.12,y1+.01,s.an[2]+.12),.0032,tri=tri); c0=hx(col)
        def pf(q):
            c=tone(q,c0); y=q.P[:,1]
            for a_,b_,cc in stripes: c=mixc(c,hx(cc),ss(a_-.0007,a_+.0007,y)*ss(b_+.0007,b_-.0007,y))
            return c,.85
        def bf(q): a=np.arctan2(q.P[:,2]-s.an[2],q.P[:,0]-s.an[0]); return np.sin(a*26)*.0005+weave(q.P)
        s.add(part('sock',a,pf,s.r.body(),dens=.8,bump=bf),mir=True)
    # ---------- 鞋 ----------
    def shoe(s,L=None,w=.047,hs=.030,col='6f3fae',c2='4a2a7a',sole='f6f2ea',tread='3a3a40',cap=None,tongue=None,lace='f3efe6',high=.112,puff=1.,stripe=None,emblem=None,tri=2700,boot=False,ph=1.,mid=None):
        a,t,te=s.an,s.to,s.te; yaw=np.degrees(np.arctan2(te[0]-a[0],te[2]-a[2])); R=euler(0,yaw,0); hl=-.062; tl=np.hypot(te[0]-a[0],te[2]-a[2])+.034 if L is None else L+hl; L=tl-hl; o=V(a[0],0,a[2]); loc=lambda P:(R.T@(P-o).T).T; wor=lambda P:(R@np.asarray(P,float).T).T+o
        u=np.linspace(0,1,15); W_=w*np.array([.0,.52,.72,.80,.80,.79,.80,.86,.95,1.0,1.0,.94,.80,.52,.0]); zz=hl+L*(1-np.cos(np.pi*u))/2; ol=np.vstack([np.c_[W_,zz],np.c_[-W_[1:-1],zz[1:-1]][::-1]]); Rx=np.stack([V(1,0,0),V(0,0,1),V(0,-1,0)],1) # 局部 x=x, y=前后, z=-上下
        so=S(); so.ext(ol*[1.06,1.02],hs/2,.007,c=(0,hs/2,0),R=Rx); so.plane((0,-1,.42),.42/np.hypot(1,.42)*(tl-.055)-0*hs,comb=2,k=.012) # 鞋头微翘
        n=9
        for i in range(n): so.box((0,-.001,hl+L*(i+.5)/n),(w*1.4,.0048,L/n*.20),.0015,comb=1,k=.002)
        h0=hs*.6; H=high; U=S(); zl=lambda q:hl+L*q
        upp=lambda g:g.loft([(zl(.012),0,-(h0+.020),w*.55,.022),(zl(.12),0,-(h0+.030),w*.80,.040),(zl(.36),0,-(h0+.026),w*.82,.044*ph),(zl(.58),0,-(h0+.016),w*.93,.038*ph),(zl(.76),0,-(h0+.010),w*.99,.031*puff*ph),(zl(.90),0,-(h0+.007),w*.82,.026*puff*ph),(zl(.985),0,-(h0+.004),w*.40,.014)],cap=.010,R=Rx)
        ank=lambda g,k=.022:g.loft([(h0+.012,0,-.004,w*.72,.046),(H*.72,0,-.006,w*.72,.045),(H,0,-.012,w*.76,.048)],k=k,cap=.010)
        upp(U); ank(U); U.plane((0,-1,0),-h0,comb=2,k=.002); base=S(); base.o=list(U.o)
        U.cyl((0,H+.004,-.010),w*.56,.022,.008,k=.006,comb=1); U.tor((0,H-.006,-.011),w*.66,.0085*(1.2 if not boot else 1.),k=.006) # 鞋口软边
        toe,heel=zl(.74),zl(.16)
        def ov(z0,sg,dy,k=.0014,off=.0026): # 鞋头、后跟包片
            U.push(); upp(U); ank(U); U.off(off); U.plane((0,-1,0),-h0,comb=2); U.plane((0,sg*.55,-sg),(-sg*z0+sg*.55*dy)/np.hypot(1,.55),comb=2,k=.002); U.pop(k=k)
        ov(toe,1,h0+.01); ov(heel,-1,h0+.03)
        hitY=lambda x,z,g=base:g_down(g,x,z)
        z0t,z1t=zl(.60),.030; yt=hitY(0,z1t); T=S(); T.box((0,H*.90+.012,.040),(w*.46,.030,.0065),.006,R=euler(-26,0,0)); 
        lo,hi=(-w*1.35,-.004,hl-.02),(w*1.35,H+.06,tl+.02); parts=[]; Wf=s.r.foot('Left'); Wr=s.r.foot('Right'); c0,cc2,cs,ct=hx(col),hx(c2),hx(sole),hx(tread); cp=hx(cap or c2); md=hx(mid) if mid else None
        world=lambda m:(wor(m[0]).astype(np.float32),(R@m[1].T).T.astype(np.float32),m[2],*m[3:]); Wl=lambda W:W
        def pu(q):
            p=loc(q.P); x,y,z=p[:,0],p[:,1],p[:,2]; c=tone(q,c0); D=lambda z0,sg,dy:((z-z0)*sg-.55*sg*sg*(y-dy)*1.0)/np.hypot(1,.55); a1=((z-toe)-.55*(y-h0-.01))/1.14; a2=-((z-heel)-.55*(y-h0-.03))/1.14; e=lambda d:ss(-.0008,.0008,d)
            pan=ss(-.0008,.0008,(y-h0-.016)-.32*(zl(.60)-z)*0-.030*np.sin(np.clip((z-heel)/(toe-heel),0,1)*np.pi)); 
            if md is not None: c=mixc(c,md,(1-pan))
            if stripe: 
                for k_ in(0,1): d=np.abs((z-zl(.40)-k_*.017)-.5*(y-h0-.02)); c=mixc(c,hx(stripe),ss(.0046,.0036,d)*ss(h0+.004,h0+.007,y)*ss(h0+.052,h0+.048,y))
            c=mixc(c,cp,e(a1)); c=mixc(c,cc2,e(a2)); ed=np.minimum(np.abs(a1),np.abs(a2)); c=c*(1-.28*ss(.0016,.0003,ed))[:,None]; st=np.minimum(np.abs(a1-.0042),np.abs(a2-.0042)); c=mixc(c,[1,1,1],.30*ss(.0009,.0004,st)*(np.sin((x+y*.5)*1500)>-.2)); ins=(y>H-.028)&(np.hypot(x/(w*.58),(z+.010)/(w*.58))<1.0)&(q.N[:,1]*0+1>0); c=np.where((ins&((q.N[:,0]*x+0)<0))[:,None],hx(tongue or c2)*.8,c); 
            return c,np.where(a1>0,.55,.72)
        parts.append(part('shoe',world(U.mesh(lo,hi,.0028,tri=int(tri*.62))),pu,Wl(Wf),dens=.95,bump=lambda q:weave(q.P)))
        def ps(q): p=loc(q.P); y=p[:,1]; c=np.tile(cs,(len(y),1)); c=mixc(c,ct,ss(hs*.36,hs*.32,y)); c=mixc(c,cs*.86,ss(.0012,.0004,np.abs(y-hs*.62))); return c,.62
        parts.append(part('sole',world(so.mesh(lo,hi,.003,tri=int(tri*.24))),ps,Wl(Wf),dens=.7,mat='plain'))
        tg=hx(tongue or col); parts.append(part('tongue_',world(T.mesh((-w,H*.5,-.02),(w,H+.07,.09),.0026,tri=170)),lambda q:(emb(q,tone(q,tg),loc,emblem,H),.75),Wl(Wf),dens=1.1))
        # 鞋带
        lc=plain(lace,.8); xs=[.040,.054,.069,.084][:4 if L>.17 else 3]; lw=w*.40
        for i,z in enumerate(xs):
            zz_=.030+(z-.036)*L/.20; tt=np.linspace(-1,1,7); Q=np.array([(x*lw,hitY(x*lw,zz_+.010*np.sign(x)*0-.004*abs(x)),zz_-.004*abs(x)) for x in tt]); Q[:,1]+=.0035-.0025*np.abs(tt)**3; parts.append(part('lace',world(sweep(Q,ring(5),.0036,.0024,(0,1,.5))),lc,Wl(Wf),dens=.7,mat='plain'))
        zt=.030; yt=hitY(0,zt+.002)+.006
        for sg in(-1,1): 
            Q=cat([(0,yt,zt),(sg*.016,yt+.011,zt+.005),(sg*.031,yt+.002,zt+.012),(sg*.020,yt-.003,zt+.013),(0,yt+.001,zt+.002)],11); parts.append(part('lace',world(sweep(Q,ring(5),.0028,.0022,(0,1,.4))),lc,Wl(Wf),dens=.6,mat='plain'))
            Q=cat([(0,yt,zt),(sg*.010,yt+.002,zt+.014),(sg*.021,yt-.010,zt+.026)],6); parts.append(part('lace',world(sweep(Q,ring(5),.0026,.0022,(0,1,.4))),lc,Wl(Wf),dens=.6,mat='plain'))
        for p in parts: s.add(p,mir=True,Wr=Wl0(Wr,s))
        for p in s.P[-2*len(parts):]: pass
        return parts
    # ---------- 背包 ----------
    def bag(s,c,h,col,c2,style='round',tri=2200,flap=True,pocket=True,side=True,W=None,buck='caa04a',tilt=-4,extra=None,trim=None):
        "c 中心；h 半尺寸 (宽,高,厚)"
        R=euler(tilt,0,0); g=S(); hw,hh,hd=h; g.box(c,(hw,hh,hd),min(hd*.85,.045),R=R); g.ell(np.array(c)+R@V(0,-hh*.25,-hd*.25),(hw*1.04,hh*.80,hd*1.02),k=.03,R=R); L_=lambda p:np.array(c)+R@np.asarray(p,float); base=S(); base.o=list(g.o)
        W=W or s.r.rigid('Spine2'); c0,cc=hx(col),hx(c2); tr=hx(trim or c2); loc=lambda P:(R.T@(P-np.array(c)).T).T; bx=[]
        if pocket: g.push(); g.box(L_((0,-hh*.44,-hd*1.02)),(hw*.70,hh*.40,hd*.34),.018,R=R); g.pop(k=.004)
        if side: g.push(); g.box(L_((hw*1.04,-hh*.46,-hd*.05)),(hw*.17,hh*.36,hd*.62),.014,R=R,m=1); g.pop(k=.004)
        if flap: g.push(); [g.o.append(o) for o in base.o]; g.off(.0055); g.box(L_((0,hh*.80,-.01)),(hw*1.3,hh*.48,hd*1.7),.012,R=R,comb=2,k=.004); g.pop(k=.0015)
        lo=np.array(c)-[hw*1.45,hh*1.3,hd*1.8]; hi=np.array(c)+[hw*1.45,hh*1.3,hd*1.6]
        def pf(q):
            p=loc(q.P); c_=tone(q,c0,.07); fl=(p[:,1]>hh*.318)&flap; pk=pocket&(p[:,2]<-hd*1.08)&(np.abs(p[:,0])<hw*.74)&(p[:,1]<0); c_=np.where(fl[:,None],tone(q,cc,.07),c_); sd=side&(np.abs(p[:,0])>hw*1.05)&(p[:,1]<-.05*hh); c_=np.where((pk|sd)[:,None],c_*.93,c_)
            e=np.abs(p[:,1]-hh*.340); c_=mixc(c_,tr*.7,flap*ss(.0045,.003,e)*.8); e2=np.abs(p[:,1]-hh*.40); c_=mixc(c_,[1,1,1],flap*.28*ss(.0009,.0004,e2)*(np.sin(p[:,0]*1100)>-.2)); 
            if pocket: a_=np.abs(np.maximum(np.abs(p[:,0])/(hw*.60),np.abs(p[:,1]+hh*.44)/(hh*.31))-1); c_=mixc(c_,[1,1,1],pk*.26*ss(.03,.012,a_)*(np.sin((p[:,0]+p[:,1])*1000)>-.2)); zz=np.abs(p[:,1]+hh*.22); c_=mixc(c_,tr*.62,pk*(np.abs(p[:,0])<hw*.56)*ss(.0028,.0018,zz))
            return c_,.78
        s.add(part('bag',g.mesh(lo,hi,.0045,tri=tri),pf,Wl0(W,s),dens=.55,bump=lambda q:weave(q.P,1.5)))
        t=np.linspace(-1,1,9); H_=np.array([L_((x*hw*.26,hh*.98+.030*(1-abs(x)**3)*1.0,hd*.25)) for x in t]); s.add(part('handle',sweep(H_,STRAP,.0075,.006,R@V(0,0,1.)),plain(c2,.7),Wl0(W,s),dens=.5))
        if flap and buck:
            for x in((-.42,.42) if hw>.09 else (0,)):
                Q=np.array([L_((x*hw,y,0)) for y in np.linspace(hh*.75,-hh*.10,8)])-[0,0,hd*2.2]; Q2=[]
                for p in Q: 
                    z=p.copy(); 
                    for _ in range(60): z[2]+=np.clip(g.d(z[None])[0]*.8,-.004,.03)
                    Q2.append(z)
                Q2=np.array(Q2); _,N=g.fit(Q2,0); s.add(part('bstrap',sweep(Q2+N*.0015,STRAP,.0085,.004,N),plain(trim or c2,.7),Wl0(W,s),dens=.5)); i=5; s.add(buckle(Q2[i]+N[i]*.005,N[i],Q2[i-1]-Q2[i+1],.026,.022,buck,Wl0(W,s),metal=.6,rough=.38))
        s.bagg=g; return g,L_,R
    def straps(s,g,c,h,col,w=.026,edge=None,y0=None,xt=None,yb=None,front=None,buck=None):
        "肩带：从包顶翻过肩膀、沿胸前下来、从腋下绕回包底"
        hw,hh,hd=h; xt=xt or s.sh[0]*.62; y0=y0 or s.sh[1]; yb=yb if yb is not None else c[1]-hh*.6; f=front or .12; m=(y0+yb)/2
        P=[(xt*.85,y0+.02,c[2]+hd*.6),(xt*.95,y0+.085,s.sz-.03),(xt*1.0,y0+.08,s.sz+.03),(xt*1.05,y0+.02,s.sz+f*.9),(xt*1.12,m+.02,s.sz+f*1.15),(xt*1.45,yb+.03,s.sz+f*.75),(xt*1.9,yb+.01,s.sz-.0),(hw*.95,yb,c[2]+hd*.7)]
        p,Q,N=strap(g,P,w,.008,Wl0(s.r.body(arm=.35),s),col,n=34,edge=edge); s.add(p,mir=True,Wr=Wl0(s.r.body(arm=.35),s))
        if buck: 
            for i in buck[1]: s.add(buckle(Q[i]+N[i]*.006,N[i],Q[i-1]-Q[i+1],w*1.16,w*.85,buck[0],Wl0(s.r.body(arm=.35),s)),mir=True)
        return Q,N
def Wl0(W,s): return W if getattr(W,'_w',0) else W
def secs_r(q,y): q=sorted(q); return np.interp(y,[a[0] for a in q],[a[4] for a in q])
def g_down(g,x,z):
    P=np.array([[x,.25,z]],np.float32)
    for _ in range(90): P[0,1]-=np.clip(g.d(P)[0]*.8,-.003,.03)
    return float(P[0,1])
def emb(q,c,loc,e,H):
    if not e: return c
    p=loc(q.P); im,sz=e; u=p[:,0]/sz+.5; v=.5-(p[:,1]-(H+.012))/sz; r=samp(im,u,v); ok=(u>0)&(u<1)&(v>0)&(v<1)&(q.N[:,2]>-2)&(p[:,2]>.02); return mixc(c,r[:,:3],r[:,3]*ok)
def icon(draw,S_=256):
    s,c=surf(S_,S_); c.scale(S_/2,-S_/2); c.translate(1,-1); draw(c); return arr(s)
