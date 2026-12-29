#!/usr/bin/env python3
"""第二章的鹿、小鹿、兔子重做（12-29 夜，裁判说旧的像橡皮泥：身子是圆筒、腿像细管、白斑像贴纸）。
用距离场雕出肩、胸、臀、膝、飞节，再减面；毛色画在一张侧面投影的贴图 beast.webp 上。姿势和 ch2_animals.ts 里的骨架对得上，改了关节位置两边要一起改。
由 hero2.py 接着跑；重复跑结果一样。要装 scikit-image、fast-simplification。"""
import os,sys,numpy as np; H_=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(H_+'/../../..'); sys.path[:0]=[G+'/tools/envart/hero']; import heropack
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter as gf
from PIL import Image; import fast_simplification as fs
D=G+'/site/models/ch2_art_c12/w2/'; r=np.random.default_rng(8); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def E(p,c,rr,rx=0.): q=p-np.array(c); cs,sn=np.cos(rx),np.sin(rx); q=np.stack([q[...,0],q[...,1]*cs+q[...,2]*sn,-q[...,1]*sn+q[...,2]*cs],-1)/np.array(rr); k=np.linalg.norm(q,axis=-1); return (k-1)*min(rr)*np.where(k<1,1,.9)
def C(p,a,b,ra,rb): a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def U(p,L,k): 
    o=None
    for f in L: o=f if o is None else smin(o,f,k)
    return o
def deer(fawn):
    hs=1.22 if fawn else 1.; b=.90 if fawn else 1.; HO=np.array([0,1.34,.56]) if not fawn else np.array([0,1.24,.50]); hd=lambda v:HO+np.array(v)*hs
    def f(p):
        q=p.copy(); q[...,0]=np.abs(q[...,0])
        body=U(p,[E(p,[0,.865,.17],[.138*b,.182*b,.235]),E(p,[0,.900,-.08],[.130*b,.142*b,.30]),E(p,[0,.905,-.315],[.138*b,.158*b,.19])],.09); body=smin(body,E(p,[0,1.005,.20],[.055,.055,.15]),.08); body=smin(body,E(p,[0,.76,.305],[.075*b,.10,.09]),.07)
        neck=C(p,[0,.93,.27],HO+[0,-.03,-.055],.118*b,.060*(1.05 if fawn else 1)); body=smin(body,neck,.075)
        head=U(p,[E(p,hd([0,.030,.0]),np.array([.060,.064,.085])*hs,.25),C(p,hd([0,.012,.05]),hd([0,-.040,.180 if not fawn else .150]),.046*hs,.028*hs),E(p,hd([0,-.030,.045]),np.array([.040,.040,.075])*hs,.4)],.035*hs); head=smin(head,E(q,hd([.034,.050,.045]),np.array([.022,.018,.035])*hs),.018); body=smin(body,head,.045)
        fl=smin(E(q,[.082*b,.800,.205],[.058,.165,.098],-.12),C(q,[.086*b,.72,.205],[.076,.415,.208],.056,.030),.05); fl=smin(fl,E(q,[.076,.398,.212],[.030,.042,.032]),.02); fl=smin(fl,C(q,[.076,.39,.206],[.074,.105,.198],.0225,.0185),.018); fl=smin(fl,E(q,[.074,.100,.196],[.024,.030,.027]),.014); fl=smin(fl,C(q,[.074,.085,.205],[.074,.018,.232],.021,.030),.012)
        hl=smin(E(q,[.086*b,.800,-.315],[.066,.200,.135],.22),C(q,[.092*b,.66,-.285],[.080,.425,-.405],.070,.032),.06); hl=smin(hl,E(q,[.080,.405,-.418],[.028,.050,.036],.3),.02); hl=smin(hl,C(q,[.080,.40,-.412],[.076,.105,-.372],.0245,.0195),.018); hl=smin(hl,E(q,[.076,.100,-.370],[.024,.030,.027]),.014); hl=smin(hl,C(q,[.076,.085,-.362],[.076,.018,-.335],.021,.030),.012)
        o=smin(body,fl,.045); o=smin(o,hl,.050); o=smin(o,E(p,[0,.945,-.500],[.034,.085,.034],-.35),.025); return np.maximum(o,-p[...,1]+.002)
    return f,HO,hd
def mesh(f,lo,hi,h,n):
    ax=[np.arange(a,b_+h,h) for a,b_ in zip(lo,hi)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32); v,t,_,_=marching_cubes(f(P),0.,spacing=(h,)*3); v=v+np.array(lo); v,t=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=n); v=np.asarray(v,float)
    e=2e-3; g=np.stack([f(v+np.eye(3)[i]*e)-f(v-np.eye(3)[i]*e) for i in range(3)],-1); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9; v=v-g*f(v)[:,None]; c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
    if ((c*g[t[:,0]]).sum(1)).mean()<0: t=t[:,::-1]
    ao=np.ones(len(v)); 
    for d in(.02,.05,.10): ao-=np.clip(d-f(v+g*d),0,d)/d*.24
    return v,g,t,np.clip(ao,.35,1)
SZ=1024; T=np.zeros((SZ,SZ,3),np.float32); nse=lambda h,w,s:(lambda a:(a-a.mean())/a.std())(gf(r.normal(0,1,(h,w)),s,mode='wrap'))
class M_:
    def __init__(s): s.q=[]; s.k=0
    def add(s,p,n,uv,ao,i,glow=.5,limb=0.): m=len(p); s.q.append((np.asarray(p,float),np.asarray(n,float),np.asarray(uv,float),np.stack([np.broadcast_to(ao,m),np.zeros(m),np.full(m,glow),np.full(m,limb)],1),np.asarray(i).reshape(-1)+s.k)); s.k+=m
    def out(s): P,N,V,Q,I=[np.concatenate(v) for v in zip(*s.q)]; N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9); return dict(p=P.astype('<f4'),n=np.concatenate([np.round(N*127),np.zeros((len(N),1))],1).astype('i1'),u=np.clip(np.round(V/SZ*65535),0,65535).astype('<u2'),c=np.clip(np.round(Q*255),0,255).astype('u1'),i=I.astype('<u2').reshape(-1,3))
def ball(m,c,rr,uv,ao=1.,n=10):
    u,v=np.meshgrid(np.linspace(0,2*np.pi,n+1),np.linspace(0,np.pi,n//2+1),indexing='ij'); d=np.stack([np.sin(v)*np.cos(u),np.cos(v),np.sin(v)*np.sin(u)],-1).reshape(-1,3); k=np.arange(len(d)).reshape(n+1,-1); A,B,C_,D_=k[:-1,:-1],k[1:,:-1],k[:-1,1:],k[1:,1:]; m.add(np.array(c)+d*np.array(rr),d/np.array(rr),np.tile(uv,(len(d),1)),ao,np.stack([A,B,C_,B,D_,C_],-1))
def tube(m,P,R,uv,k=6,ao=1.):
    P=np.array(P,float); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); s=np.cross(t[0],[.2,.1,.97]); s/=np.linalg.norm(s); p=[];n=[]
    for j in range(len(P)): s=s-t[j]*(s@t[j]); s/=np.linalg.norm(s); g=np.cross(t[j],s); a=np.linspace(0,2*np.pi,k+1); d=np.cos(a)[:,None]*s+np.sin(a)[:,None]*g; p.append(P[j]+d*R[j]); n.append(d)
    q=np.arange(len(P)*(k+1)).reshape(len(P),k+1); A,B,C_,D_=q[:-1,:-1],q[1:,:-1],q[:-1,1:],q[1:,1:]; m.add(np.concatenate(p),np.concatenate(n),np.tile(uv,(len(P)*(k+1),1)),ao,np.stack([A,C_,B,B,C_,D_],-1))
def ear(m,base,d,up,L,W,uo,ui,ao=1.):
    """耳朵：尖叶形，往里凹；外面毛色、里面粉"""
    d=np.array(d,float); d/=np.linalg.norm(d); up=np.array(up,float); up-=d*(up@d); up/=np.linalg.norm(up); e=np.cross(d,up); nu,nv=6,4; P=[]
    for i in range(nu+1):
        t=i/nu; w=W*np.sin(np.pi*(.16+.84*t)**.85)**.9*(1 if t<1 else 0)
        for j in range(nv+1): x=j/nv*2-1; P.append(np.array(base)+d*L*t+e*w*x-up*w*.55*(1-x*x)+up*.10*L*t*t)
    P=np.array(P); k=np.arange(len(P)).reshape(nu+1,nv+1); A,B,C_,D_=k[:-1,:-1],k[1:,:-1],k[:-1,1:],k[1:,1:]; x=np.tile(np.linspace(-1,1,nv+1),nu+1)[:,None]
    m.add(P,-up+e*x*.6,np.tile(uo,(len(P),1)),ao,np.stack([A,C_,B,B,C_,D_],-1)); m.add(P+up*.004,up-e*x*.5,np.tile(ui,(len(P),1)),ao*.9,np.stack([A,B,C_,B,D_,C_],-1))
# 色块（右下角）
SW={}
for i,(k,c) in enumerate(dict(fur='#95643d',pink='#d9a58c',eye='#1d1512',shine='#fff6e6',antler='#a98a5e',grey='#a98762',wpink='#dcaaa0').items()): x0=i*48+560; T[960:1008,x0:x0+48]=hx(c); SW[k]=np.array([x0+24,984.])
def coat(kind,X,Y,w,h,z0,y0,s):
    """侧面投影的毛色：画布 (X,Y,w,h)，左下角对应 (z0,y0)，每米 s 像素"""
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); z=z0+xx/s; y=y0+(h-1-yy)/s; f=nse(h,w,(1.2,2.6))*.5+nse(h,w,(2.6,4.5))*.5; bl=nse(h,w,(22,30)); zj=z+f*.006; yj=y+f*.007+bl*.006
    mixc=lambda c,d,m:c+(hx(d)-c)*np.clip(m,0,1)[...,None]
    if kind in('deer','fawn'):
        fw=kind=='fawn'; HO=(1.24,.50) if fw else (1.34,.56); k=1.22 if fw else 1.; hz,hy=(zj-HO[1])/k,(yj-HO[0])/k; c=np.ones((h,w,3),np.float32)*hx('#a9754a' if fw else '#97663e')
        body=(y>.62)&(y<1.1); c=mixc(c,'#6f4729',ss(.93,1.05,yj)*ss(.40,.22,zj)*.80); c=mixc(c,'#b98a5c',ss(.92,.80,yj)*ss(.62,.72,yj)*.55); c=mixc(c,'#eedfc4',ss(.80,.735,yj+.03*np.sin(zj*9))*ss(.60,.66,yj)*ss(-.24,-.16,zj)*ss(.16,.08,zj))   # 肚皮
        nk=ss(1.0,1.08,yj)*ss(.24,.32,zj); fr=(zj-.27)-(yj-.93)*(.29/.42 if not fw else .24/.32); c=mixc(c,'#e4d6bc',ss(.040,.085,fr)*ss(.74,.82,yj)*ss(HO[0]-.02,HO[0]-.09,yj)*.92)                                                         # 脖子前面、胸口
        c=mixc(c,'#f3e8d2',ss(-.455,-.505,zj+(yj-.9)*.12)*ss(.70,.78,yj)*ss(1.04,.98,yj)); c=mixc(c,'#6d3b1b',np.exp(-((zj+.445-(.9-yj)*.10)/.014)**2)*ss(.74,.80,yj)*ss(1.03,.96,yj)*.55)                                                 # 臀斑和深色镶边
        lg=ss(.60,.44,yj); c=mixc(c,'#84583a',lg*.55); c=mixc(c,'#d9b283',lg*ss(.0,.022,np.where(zj>0,.196-zj,-.425-zj+(.40-yj)*-.13))*.75); c=mixc(c,'#2c211b',ss(.062,.050,yj)); c=mixc(c,'#5d3a22',np.exp(-((yj-.10)/.02)**2)*.5)
        c=mixc(c,'#7a421d',np.exp(-(((zj-.10)-(yj-.8)*-.18)/.020)**2)*ss(.70,.76,yj)*ss(.95,.88,yj)*.42); c=mixc(c,'#7a421d',np.exp(-(((zj+.195)-(yj-.8)*.22)/.022)**2)*ss(.68,.75,yj)*ss(.96,.88,yj)*.40)                                             # 肩、大腿的轮廓
        n=62 if fw else 54; rr=np.random.default_rng(3+fw); done=[]
        while len(done)<n:                                                                                                                                                                                                        # 白斑：小、散、边是毛的
            a,b=rr.uniform(-.43,.30),rr.uniform(.79,1.035)
            if any(np.hypot(a-u,b-v)<.050 for u,v in done): continue
            done.append((a,b)); R=rr.uniform(.0095,.0165)*(1.12 if fw else 1); c=mixc(c,'#f0dfc0',ss(R*1.35,R*.55,np.hypot((zj-a)*.85,yj-b))*rr.uniform(.62,.92))
        c=mixc(c,'#7d4722',ss(.055,.085,hy)*ss(.09,.0,hz)*.45); c=mixc(c,'#5b3420',ss(.095,.135,hz)*ss(-.055,-.015,hy)*.45); c=mixc(c,'#f1e4cb',ss(-.022,-.050,hy+.0*hz)*ss(.0,.05,hz)*ss(.185,.150,hz)*(yj>HO[0]-.16)); c=mixc(c,'#f1e4cb',np.exp(-((np.hypot((hz-.043),(hy-.040)*1.25)-.027)/.008)**2)*.38); c=mixc(c,'#241a17',ss((.166 if fw else .196),(.176 if fw else .206),hz-hy*.0)*ss(-.075,-.055,hy))
    else:
        wht=kind=='rabbit'; c=np.ones((h,w,3),np.float32)*hx('#d8d0c2' if wht else '#a9845c'); c=mixc(c,'#bdb3a3' if wht else '#7d5c3c',ss(.135,.20,yj)*ss(.08,.0,zj)*.85); c=mixc(c,'#efe9de' if wht else '#e8d8bd',ss(.075,.035,yj)*.85*np.maximum(ss(-.075,-.02,zj),.12)); c=mixc(c,'#efe9de' if wht else '#eadcc4',ss(.150,.170,zj)*ss(.18,.20,yj)*ss(.262,.235,yj)*.8); c=mixc(c,'#efe9de' if wht else '#f0e6d2',ss(-.165,-.185,zj)*ss(.06,.08,yj)*ss(.18,.15,yj)); c=mixc(c,'#9b8f7e' if wht else '#6e4e33',np.exp(-((np.hypot((zj+.062)/1.1,yj-.092)-.070)/.009)**2)*ss(.04,.07,yj)*.45); c=mixc(c,'#c98a82',ss(.194,.200,zj)*ss(.21,.216,yj)*ss(.242,.236,yj)); c=mixc(c,'#e9dcc4',np.exp(-((np.hypot(zj-.135,yj-.258)-.017)/.006)**2)*.6)
    c*=(1+.045*np.clip(f,-2,2)+.05*np.clip(bl,-2,2))[...,None]; T[Y:Y+h,X:X+w]=c; return lambda p:np.stack([X+(p[:,2]-z0)*s,Y+h-1-(p[:,1]-y0)*s],1)
OUT={}
for kind,(X,Y) in dict(deer=(0,0),fawn=(512,0)).items():
    fw=kind=='fawn'; f,HO,hd=deer(fw); uv=coat(kind,X,Y,512,560,-.62,-.02,360. if not fw else 380.); v,n,t,ao=mesh(f,(-.24,0.,-.62),(.24,1.52,.86),.0095,5200 if not fw else 4400); m=M_(); m.add(v,n,uv(v),ao,t); hs=1.22 if fw else 1.
    for s in(-1,1):
        ball(m,hd([s*.050,.040,.043]),np.array([.014,.0205,.0230])*hs,SW['eye']); ball(m,hd([s*.0605,.048,.050]),np.array([.0035,.0048,.0048])*hs,SW['shine'],1.,6); ear(m,hd([s*.040,.075,-.025]),[s*.86,.50,-.20],[s*.1,.25,.95],.135*hs,.040*hs,SW['fur'],SW['pink'])
        if not fw:
            A=lambda *q:[hd([s*a,b,c]) for a,b,c in q]; tube(m,A((.026,.085,-.01),(.045,.150,-.045),(.090,.220,-.080),(.135,.300,-.070),(.140,.385,-.025),(.120,.445,.02)),[.0155,.0135,.0120,.0105,.0080,.0025],SW['antler']); tube(m,A((.052,.160,-.050),(.060,.200,.0),(.068,.250,.035)),[.0110,.0085,.0022],SW['antler']); tube(m,A((.122,.275,-.076),(.165,.330,-.105),(.180,.390,-.100)),[.0098,.0075,.0022],SW['antler'])
            tube(m,A((.026,.078,-.008),(.029,.092,-.014)),[.020,.019],SW['fur'],8)
    OUT[kind]=m.out()
def rab(p):   # 身子、头、前爪；后腿单独做，才能真的蹬出去
    q=p.copy(); q[...,0]=np.abs(q[...,0]); d=U(p,[E(p,[0,.112,-.075],[.072,.092,.100]),E(p,[0,.132,.035],[.056,.070,.080])],.05); d=smin(d,E(q,[.040,.118,.062],[.026,.050,.034],-.2),.022); d=smin(d,E(p,[0,.195,-.045],[.030,.026,.075],.15),.05); d=smin(d,E(p,[0,.150,.092],[.040,.055,.036]),.03); hd=U(p,[E(p,[0,.248,.105],[.052,.052,.062]),E(p,[0,.228,.158],[.032,.028,.034])],.028); hd=smin(hd,E(q,[.024,.220,.140],[.022,.020,.026]),.02); d=smin(d,hd,.024); d=smin(d,C(q,[.034,.100,.070],[.033,.024,.088],.021,.013),.018); d=smin(d,E(q,[.032,.013,.100],[.015,.013,.026]),.01); d=smin(d,E(p,[0,.118,-.182],[.032,.034,.028]),.008); return np.maximum(d,-p[...,1]+.001)
thigh=lambda p:smin(E(p,[.056,.092,-.062],[.031,.060,.066],.35),C(p,[.060,.060,-.080],[.060,.026,-.092],.022,.0145),.02)
foot=lambda p:np.maximum(smin(smin(C(p*[1,1.25,1],[.060,.030,-.094],[.062,.022,.020],.0185,.0225),E(p,[.060,.034,-.092],[.021,.024,.024]),.014),E(p,[.062,.017,.032],[.026,.017,.028]),.012),-p[...,1]+.001)
LG=[]
for k,f_,lo,hi,cnt in((.1,thigh,(.0,.0,-.17),(.12,.18,.04),420),(.2,foot,(.02,0.,-.14),(.11,.06,.08),260)):
    v,n,t,ao=mesh(f_,lo,hi,.0045,cnt); LG.append((k,v,n,t,np.clip(ao*(.80+.2*np.clip((v[:,0]-.045)/.03,0,1)),.35,1)))
v,n,t,ao=mesh(rab,(-.13,0.,-.25),(.13,.34,.23),.0055,2300)
for kind,(X,Y) in dict(rabbit=(0,600),rabbit_b=(270,600)).items():
    uv=coat(kind,X,Y,262,190,-.24,-.01,520.); m=M_(); m.add(v,n,uv(v),np.clip(ao,.66,1),t); w=kind=='rabbit'
    for k,lv,ln,lt,la in LG:
        for sd in(1,-1): m.add(lv*[sd,1,1],ln*[sd,1,1],uv(lv),la,lt[:,::sd],limb=k)

    for s in(-1,1): ball(m,[s*.043,.258,.132],[.0075,.0125,.0130],SW['eye']); ball(m,[s*.049,.264,.137],[.0022,.0032,.0032],SW['shine'],1.,6); ear(m,[s*.018,.290,.082],[s*.20,1.,-.22],[s*.35,.15,.95],.150,.026,uv(np.array([[0,.20,-.02]]))[0],SW['wpink' if w else 'pink'])
    OUT[kind]=m.out()
Image.fromarray(np.clip(T,0,255).astype('u1')).save(D+'beast.webp',quality=90,method=6); M=heropack.read(D+'models.wasm'); M.update(OUT); heropack.write(D+'models.wasm',M)
print('动物',{k:(len(m['i'])//3,len(m['p'])) for k,m in OUT.items()},'贴图',os.path.getsize(D+'beast.webp')//1024,'KB',heropack.check(OUT))
