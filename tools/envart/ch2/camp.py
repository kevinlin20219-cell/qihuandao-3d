#!/usr/bin/env python3
"""营地的帐篷和野餐毯重做（用户 12-29 23:43「这堆东西太简陋，需要美化」）。模型和贴图全部由本文件画出来，位置、朝向、碰撞不动。
写进 site/models/ch2_art_c12/w2/：models.wasm 里的 campTent、campPic，贴图 camp.webp。由 hero2.py 最后接着跑；重复跑结果一样。
顺手把毯子和帐篷里戳出来的草拿掉（place.wasm）。"""
import os,sys,numpy as np; H_=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(H_+'/../../..'); sys.path.insert(0,G+'/tools/envart/hero'); import heropack,try_ch1
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as gf
D=G+'/site/models/ch2_art_c12/w2/'; r=np.random.default_rng(22); nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---------------- 贴图 1024 ----------------
T=np.zeros((1024,1024,3),np.float32); hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32); nse=lambda h,w,s,k=1:(lambda a:(a-a.mean())/a.std())(gf(r.normal(0,1,(h,w)),s,mode='wrap'))*k
def cloth(h,w): y,x=np.mgrid[0:h,0:w]; return 1+.035*np.sin(x*np.pi/1.5)*np.sin(y*np.pi/1.5)+nse(h,w,(14,14),.028)+nse(h,w,(1.2,5),.018)
def stitch(a,x0,y0,x1,y1,c,step=9,ln=5):
    n=int(np.hypot(x1-x0,y1-y0)); im=Image.fromarray(np.clip(a,0,255).astype('u1')); d=ImageDraw.Draw(im)
    for t in range(0,n,step): p,q=t/n,min(1,(t+ln)/n); d.line([(x0+(x1-x0)*p,y0+(y1-y0)*p),(x0+(x1-x0)*q,y0+(y1-y0)*q)],fill=tuple(int(v) for v in c),width=2)
    return np.array(im).astype(np.float32)
# 帐篷布：米白和橘黄宽条，条边手绘一点不齐；缝线；下摆脏一点
h=w=512; y,x=np.mgrid[0:h,0:w].astype(np.float32); wob=nse(h,w,(40,6),1.2); k=((x+wob)/w*7)%2; m=ss(.98,1.02,k)-ss(1.98,2.0,k)-ss(.02,.0,k)*0; a=hx('#dccfae')*(1-m)[...,None]+hx('#d08a2c')*m[...,None]
for i in range(1,7): e=np.abs(x+wob-i*w/7); a*=(1-.16*np.exp(-(e/3.)**2))[...,None]
a*=cloth(h,w)[...,None]; a*=(1-.20*ss(.80,1.,y/h)*(.6+.4*np.clip(nse(h,w,(9,14)),-1,1)))[...,None]; a=a*(1-.10*np.exp(-((y-18)/5)**2))[...,None]; a=stitch(a,0,12,512,12,hx('#a9895a')); a=stitch(a,0,24,512,24,hx('#a9895a')); a=stitch(a,0,498,512,498,hx('#9c7f55'))
for i in range(1,7): a=stitch(a,i*w/7-5,30,i*w/7-5,490,hx('#b79a68'),11,6)
T[:512,:512]=a
# 野餐毯：红白格，格子交叉处深一档，边上一道深红滚边
gx=lambda q:ss(.0,.04,(q/64)%1)*(1-ss(.5,.54,(q/64)%1)); u=gx(x+nse(h,w,(50,50),1.)); v=gx(y+nse(h,w,(50,50),1.)); a=hx('#e2d7c0')*(1-np.maximum(u,v))[...,None]+hx('#cf6a58')*(np.maximum(u,v)-np.minimum(u,v))[...,None]+hx('#ad3430')*np.minimum(u,v)[...,None]
a*=(cloth(h,w)+.03*np.sin((x+y)*np.pi/2))[...,None]; b=np.minimum(np.minimum(x,511-x),np.minimum(y,511-y)); m=(b<20)[...,None]; a=np.where(m,hx('#a5322f')*cloth(h,w)[...,None],a); a*=(1-.25*np.exp(-((b-21)/2.5)**2))[...,None]
for q in(10,): a=stitch(a,q,q,511-q,q,hx('#e6d2ae')); a=stitch(a,q,511-q,511-q,511-q,hx('#e6d2ae')); a=stitch(a,q,q,q,511-q,hx('#e6d2ae')); a=stitch(a,511-q,q,511-q,511-q,hx('#e6d2ae'))
T[:512,512:]=a
# 藤编、木头、拼布、素帆布
h=w=256; y,x=np.mgrid[0:h,0:w].astype(np.float32); c=np.floor(x/32); f=np.abs(np.sin((y/16+c%2*.5)*np.pi)); g_=np.abs(np.sin(x/32*np.pi)); a=hx('#c0914e')[None,None]*(.42+.62*f**.7*(.55+.45*g_))[...,None]; a*=(1+nse(h,w,(1.2,7),.07))[...,None]; a*=(1-.35*np.exp(-((x%32-0)/2.5)**2)-.35*np.exp(-((x%32-32)/2.5)**2))[...,None]; T[512:768,:256]=a
a=hx('#8a6038')*(1+.16*np.clip(nse(h,w,(26,1.6)),-2,2)+.07*nse(h,w,(5,1)))[...,None]; T[512:768,256:512]=a
a=np.zeros((h,w,3),np.float32); cs=['#5f8f8a','#dcc9a0','#c86f4a','#7fa05e','#e0b04e','#6f86ae','#d8c8b0','#b0555a','#93b0a6']
for j in range(4):
    for i in range(4):
        c_=hx(cs[(i*2+j*5+i*j)%9]); yy,xx=y[j*64:j*64+64,i*64:i*64+64]-j*64,x[j*64:j*64+64,i*64:i*64+64]-i*64; p=np.ones((64,64)); t=(i+j*3)%4
        if t==0: p=1-.20*(np.hypot(xx%16-8,yy%16-8)<3.4)
        if t==1: p=1-.16*((xx//8)%2)
        if t==2: p=1-.14*(((xx//8)+(yy//8))%2)
        e=np.minimum(np.minimum(xx,63-xx),np.minimum(yy,63-yy)); a[j*64:j*64+64,i*64:i*64+64]=c_*(p*(.72+.32*ss(0,9,e)))[...,None]
T[512:768,512:768]=a*cloth(h,w)[...,None]; T[512:768,768:]=hx('#d6c8a6')*(cloth(h,w)+.04*nse(h,w,(20,20)))[...,None]
# 色块：每格 64，带一点手绘深浅
PAL=dict(red='#b23a34',blue='#4f7fa8',cream='#ddd2ba',green='#6f9450',brown='#7a5232',must='#d6a340',dark='#3b342e',orange='#d2842e',bread='#c98d4a',crumb='#e6d1a2',teal='#5c918c',metal='#8d9092',rind='#4d7d3c',melon='#d4574a',lite='#e9dcc0',jam='#8e2436',glass='#ffd98a',pink='#d99a96',paper='#e4dcc6',choc='#5a3a26',lettuce='#8bb04e',ham='#d98f84',rope='#b79a66',peg='#93693c'); KEY=list(PAL); SW={}
for i,k in enumerate(KEY): X,Y=(i%16)*64,768+(i//16)*64; T[Y:Y+64,X:X+64]=hx(PAL[k])*(1+.05*np.clip(nse(64,64,(6,6)),-1.5,1.5))[...,None]; SW[k]=(X+32,Y+32)
y,x=np.mgrid[0:64,0:512].astype(np.float32); T[960:1024,:512]=hx('#b79a66')*(.62+.42*np.abs(np.sin((x/12+y/22)*np.pi)))[...,None]
Image.fromarray(np.clip(T,0,255).astype('u1')).save(D+'camp.webp',quality=90,method=6)
# ---------------- 造型工具 ----------------
class B:
    def __init__(s): s.q=[]; s.k=0
    def add(s,p,n,u,c,i): p=np.asarray(p,float).reshape(-1,3); m=len(p); c=np.broadcast_to(np.asarray(c,float),(m,4)); s.q.append((p,nz(np.broadcast_to(np.asarray(n,float),(m,3))),np.asarray(u,float).reshape(-1,2),c,np.asarray(i).reshape(-1)+s.k)); s.k+=m
    def out(s): P,N,U,C,I=[np.concatenate(v) for v in zip(*s.q)]; return dict(p=P.astype('<f4'),n=np.concatenate([np.clip(np.round(N*127),-127,127),np.zeros((len(N),1))],1).astype('i1'),u=np.clip(np.round(U/1024*65535),0,65535).astype('<u2'),c=np.clip(np.round(C*255),0,255).astype('u1'),i=I.astype('<u2'))
def surf(b,f,nu,nv,uv,ao=1.,flip=False,wind=0.,glow=.5,soft=None):
    """f(u,v)->[...,3]；uv = 贴图矩形 (x0,y0,x1,y1) 或色块名"""
    u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='ij'); p=f(u,v); e=1e-3; n=np.cross(f(np.clip(u+e,0,1),v)-f(np.clip(u-e,0,1),v),f(u,np.clip(v+e,0,1))-f(u,np.clip(v-e,0,1))); n=nz(n)*(-1 if flip else 1); bad=np.linalg.norm(n,axis=-1)<.5; n[bad]=[0,1,0]
    if soft is not None: n=nz(n*.55+np.array(soft))   # 薄布透光：背着太阳的一面也不发灰
    U=np.full(u.shape+(2,),0.)+np.array(SW[uv]) if isinstance(uv,str) else np.stack([uv[0]+(uv[2]-uv[0])*u,uv[1]+(uv[3]-uv[1])*v],-1); a=ao(u,v,p) if callable(ao) else np.full(u.shape,ao); w=wind(u,v) if callable(wind) else np.full(u.shape,wind); c=np.stack([a,w,np.full(u.shape,glow),np.zeros(u.shape)],-1)
    k=np.arange((nu+1)*(nv+1)).reshape(nu+1,nv+1); A,B_,C_,D_=k[:-1,:-1],k[1:,:-1],k[:-1,1:],k[1:,1:]; I=np.stack([A,B_,C_,B_,D_,C_],-1) if not flip else np.stack([A,C_,B_,B_,C_,D_],-1); b.add(p,n.reshape(-1,3),U,c.reshape(-1,4),I)
def tube(b,P,R,uv,m=8,ao=1.,rep=1,glow=.5):
    P=np.asarray(P,float); n=len(P); R=np.broadcast_to(R,(n,)).astype(float); t=nz(np.gradient(P,axis=0)); s0=nz(np.cross(t[0],[.31,.17,.93])); F=[]
    for k in range(n): s0=nz(s0-t[k]*(s0@t[k])); F.append((s0,np.cross(t[k],s0)))
    a=np.linspace(0,2*np.pi,m+1); d=np.array([[np.cos(q)*f[0]+np.sin(q)*f[1] for q in a] for f in F]); p=P[:,None]+d*R[:,None,None]
    U=np.full((n,m+1,2),0.)+np.array(SW[uv]) if isinstance(uv,str) else np.stack(np.meshgrid(np.linspace(uv[1],uv[3],n),np.linspace(uv[0],uv[2],m+1),indexing='ij')[::-1],-1)
    k=np.arange(n*(m+1)).reshape(n,m+1); A,B_,C_,D_=k[:-1,:-1],k[1:,:-1],k[:-1,1:],k[1:,1:]; b.add(p,d.reshape(-1,3),U,[ao,0,glow,0],np.stack([A,C_,B_,B_,C_,D_],-1))
    for e,sg in((0,-1),(n-1,1)):   # 端面
        q=np.concatenate([P[e][None],p[e,:-1]]); I=[[0,1+(j+1)%m,1+j] if sg<0 else [0,1+j,1+(j+1)%m] for j in range(m)]; b.add(q,t[e]*sg,np.tile(U[e,0],(m+1,1)),[ao*.9,0,glow,0],I)
ROPE=(4,964,508,1020)
def rope(b,P,R=.011,ao=1.): P=np.asarray(P,float); tube(b,P,R,(964,4,1020,min(508,4+504*.5)),5,ao) if False else tube(b,P,R,'rope',5,ao)
def lathe(b,pr,uv,o=(0,0,0),m=18,ao=1.,sq=(1,1),glow=.5,rot=None):
    pr=np.array(pr,float); o=np.array(o,float); f=lambda u,v:(lambda rr,yy,a:np.stack([np.cos(a)*rr*sq[0],yy,np.sin(a)*rr*sq[1]],-1))(np.interp(v,np.linspace(0,1,len(pr)),pr[:,0]),np.interp(v,np.linspace(0,1,len(pr)),pr[:,1]),-u*2*np.pi)
    g=f if rot is None else (lambda u,v:f(u,v)@rot.T); surf(b,lambda u,v:g(u,v)+o,m,(len(pr)-1)*(1 if len(pr)>6 else 2),uv,ao,False,glow=glow)
def puff(b,o,sx,sy,sz,uv,yaw=0.,ao=1.,pw=3.2,n=12,tilt=0.):
    """鼓鼓的枕头、垫子、面包片：超椭球，上下各一半"""
    c,s=np.cos(yaw),np.sin(yaw); ct,st=np.cos(tilt),np.sin(tilt); R=np.array([[c,0,s],[0,1,0],[-s,0,c]])@np.array([[1,0,0],[0,ct,-st],[0,st,ct]])
    for sg in(1,-1):
        def f(u,v): X,Z=u*2-1,v*2-1; k=np.maximum(np.abs(X),np.abs(Z)); q=np.maximum((np.abs(X)**pw+np.abs(Z)**pw)**(1/pw),1e-6); X,Z=X*np.where(k>0,k/q,1),Z*np.where(k>0,k/q,1); y=sg*np.maximum(0,1-(np.abs(X)**pw+np.abs(Z)**pw))**.5; return np.stack([X*sx,y*sy,Z*sz],-1)@R.T+np.array(o)
        surf(b,f,n,n,uv,ao if sg>0 else ao*.75,sg>0)
def ring(b,o,ax,R,rr,uv='rope',m=14,k=5,ao=1.): ax=nz(np.array(ax,float)); e=nz(np.cross(ax,[.3,.2,.9])); g=np.cross(ax,e); a=np.linspace(0,2*np.pi,m+1); tube(b,np.array(o)+R*(np.cos(a)[:,None]*e+np.sin(a)[:,None]*g),rr,uv,k,ao)
WOOD=(262,518,506,762); CAN=(774,518,1018,762); QUI=(514,514,766,766); WIC=(0,514,256,766)
# ---------------- 帐篷：门朝 +z ----------------
b=B(); L,W,Hh=3.0,2.6,1.98
def side(s,off=0.):
    def f(u,v):
        z=-L/2+L*u; sg=np.sin(np.pi*u); y=Hh*(1-v)-.055*sg*(1-v)-.165*np.sin(np.pi*np.minimum(v*1.02,1))*(.45+.55*sg)-.030*np.exp(-((v-.10-1.3*np.minimum(u,1-u))/.055)**2)*sg-.022*np.exp(-((v-.98+1.5*np.minimum(u,1-u))/.05)**2)*sg-.016*np.sin(u*np.pi*7)**2*np.sin(np.pi*v)+.012*np.sin(u*44+v*3)*v*(1-v)*3; x=(W/2*v**1.03+.06*ss(.86,1.,v)+.022*np.sin(u*2*np.pi*6)*v**3); y=y+.02+.012*np.sin(u*2*np.pi*6+1)*v**4; return np.stack([s*(x-off*.83),y-off*.55,z+0*u],-1)
    return f
for s in(-1,1):
    surf(b,side(s),42,12,(2,4,510,508),lambda u,v,p:.86+.14*np.sin(np.pi*v)+.05*np.sin(u*2*np.pi*6)*v**2,s>0,lambda u,v:.05*np.sin(np.pi*v)*np.sin(np.pi*u))
    surf(b,side(s,.05),42,12,CAN,lambda u,v,p:.60+.14*u,s<0)
    # 檐口的扇形花边：沿前后两条斜边垂下来
    for ze,dz in((L/2+.012,1),):
        N_=9
        for i in range(N_):
            v0,v1=i/N_*.96+.02,(i+1)/N_*.96+.02; t=np.linspace(0,1,7); v=v0+(v1-v0)*t; p=side(s)(np.full(7,1. if dz>0 else 0.),v); p[:,2]=ze+.012*np.sin(t*np.pi); dn=np.array([-s*.30,-.95,0])*.135; q=p+dn*(.35+.65*np.sin(np.pi*t)**.6)[:,None]; q[:,2]+=dz*.02; P=np.concatenate([p,q]); k='orange' if i%2==0 else 'lite'
            b.add(P,[0,.1,dz],np.tile(SW[k],(14,1)),np.concatenate([np.tile([.82,.02,.5,0],(7,1)),np.tile([1.,.05,.5,0],(7,1))]),[[j,j+7,j+1] if (s>0)==(dz>0) else [j,j+1,j+7] for j in range(6)]+[[j+1,j+7,j+8] if (s>0)==(dz>0) else [j+1,j+8,j+7] for j in range(6)])
    # 门帘：往两边收，拿绳子束住，底下散开
    def flap(u,v):
        y=(Hh-.10)*(1-v)+.03; xo=W/2*np.maximum(v,1e-6)**1.03*.95-.03*v; tie=np.exp(-((v-.56)/.17)**2); xi=xo*(1-(.40*ss(0,.25,v)+.12*ss(.6,1,v))*(1-.62*tie)); xx=xo+(xi-xo)*u; return np.stack([s*xx,y,L/2+.03+(.050*np.sin(u*np.pi*5)*(1-.72*tie)+.05*u)*ss(0,.18,v)+.05*ss(.75,1,v)*u],-1)
    surf(b,flap,16,14,CAN,lambda u,v,p:.80+.20*np.sin(u*np.pi*5+.9)*.8+.02,s<0,lambda u,v:.03*u*v,soft=(0,.55,-.55))
    y=(Hh-.10)*.44+.03; ring(b,[s*W/2*.56*.86,y,L/2+.055],[0,1,0],.10,.014); 
    for k in(-1,1): a=np.linspace(0,np.pi,7); P=np.stack([s*(.50+k*.0)+np.cos(a)*.0+k*.055*np.sin(a),y+.05*np.sin(a*2)*.6-.01,np.full(7,L/2+.165)],1); rope(b,P,.009)
    rope(b,[[s*.52,y,L/2+.16],[s*.50,y-.10,L/2+.17],[s*.51,y-.20,L/2+.165]],.008)
# 后墙：帆布，补了两块布
surf(b,lambda u,v:np.stack([(u*2-1)*W/2*v*.95,(Hh-.09)*(1-v)+.02,np.full(u.shape,-L/2-.005)-.05*np.sin(np.pi*u)*np.sin(np.pi*v)],-1),12,10,CAN,.85,True); surf(b,lambda u,v:np.stack([(u*2-1)*W/2*v*.94,(Hh-.12)*(1-v)+.02,np.full(u.shape,-L/2+.02)],-1),6,6,CAN,lambda u,v,p:.52+.1*v)
for x_,y_,w_,k in((.30,.62,.17,(576,512+64,640,640)),(-.38,.36,.14,(640,512,704,576))): surf(b,lambda u,v:np.stack([x_+(u-.5)*w_*2,y_+(.5-v)*w_*2,np.full(u.shape,-L/2-.075)],-1),1,1,(k[0]+3,k[1]+3,k[2]-3,k[3]-3),.95,True)
# 立杆、横梁、绑绳
top=np.array([0,Hh+.05,0])
for z in(-L/2-.09,L/2+.13):
    for s in(-1,1):
        t=np.linspace(0,1,9); P=np.stack([s*(W/2+.10)*(1-t)-s*.16*t+s*.02*np.sin(t*7),-.12+(Hh+.46)*t,np.full(9,z+s*.03)],1); tube(b,P,.046-.010*t,WOOD,9)
        tube(b,P[-1]+np.outer([-.002,.004],nz(P[-1]-P[-2])),.033,'crumb',9)
    for k in range(5): ring(b,[0,Hh+.02+k*.022,z],[.25*(-1)**k,1,0],.072,.011)
P=np.stack([.012*np.sin(np.linspace(0,6,10)),Hh+.045-.05*np.sin(np.linspace(0,np.pi,10)),np.linspace(-L/2-.34,L/2+.42,10)],1); tube(b,P,.036,WOOD,9)
for z in(-L/2-.345,L/2+.425): tube(b,[[0,Hh+.045,z],[0,Hh+.045,z+np.sign(z)*.006]],.034,'crumb',9)
# 拉绳、木桩；前面两根挂小旗
FL=['red','must','teal','cream','orange','blue']
for sz in(-1,1):
    for s in(-1,1):
        A_,C_=np.array([0,Hh+.03,sz*(L/2+.22)]),np.array([s*2.18,.10,sz*(L/2+.30)]); t=np.linspace(0,1,14); P=A_+(C_-A_)*t[:,None]; P[:,1]-=.10*np.sin(np.pi*t); rope(b,P,.010); tube(b,[C_+[s*.05,-.16,0],C_+[-s*.035,.09,0]],[.012,.026],'peg',7); ring(b,C_+[-s*.01,.03,0],[-s*.3,1,0],.030,.009)
        if sz>0:
            for k in range(6):
                q0,q1=.12+k*.115,.12+k*.115+.085; g=lambda q:np.array([np.interp(q,t,P[:,i]) for i in range(3)]); a0,a1=g(q0),g(q1); c_=(a0+a1)/2+[0,-.175,.015+.02*np.sin(k*2.)]
                for d_ in(1,-1): b.add([a0,a1,c_],[0,.15,d_],np.tile(SW[FL[k%6]],(3,1)),[[.9,.01,.5,0],[.9,.01,.5,0],[1,.10,.5,0]],[[0,1,2]] if (d_>0)==(s<0) else [[0,2,1]])
# 门口的提灯
o=np.array([0,Hh-.40,L/2+.30]); rope(b,[[0,Hh+.03,L/2+.30],[0,Hh-.13,L/2+.30]],.008); a=np.linspace(0,np.pi,9); tube(b,np.stack([np.cos(a)*.062,o[1]+.155+np.sin(a)*.10,np.full(9,o[2])],1),.006,'dark',5)
lathe(b,[(0,-.105),(.082,-.105),(.088,-.085),(.070,-.070)],'dark',o,14); lathe(b,[(.060,-.075),(.072,-.02),(.066,.05),(.050,.08)],'glass',o,14,glow=1.); lathe(b,[(.078,.075),(.074,.098),(.040,.135),(.022,.16),(0,.165)],'dark',o,14)
for k in range(4): q=k*np.pi/2+.4; tube(b,[o+[np.cos(q)*.080,-.08,np.sin(q)*.080],o+[np.cos(q)*.080,.08,np.sin(q)*.080]],.006,'dark',5)
# 里面：地垫、两个睡铺、枕头、卷好的毯子、小背包
surf(b,lambda u,v:np.stack([(u*2-1)*1.16,np.full(u.shape,.035)+.006*np.sin(u*20)*np.sin(v*17),-L/2+.08+v*(L+.10)],-1),12,14,(774,640,1018,762),lambda u,v,p:.48+.40*v**1.5,True)
for s,uv,pc in((-1,QUI,'cream'),(1,(516,520,762,700),'pink')):
    f=lambda u,v,s=s:np.stack([s*.52+(u*2-1)*.40,.05+.15*np.maximum(0,1-np.abs(u*2-1)**3.)**.5*(1-.35*ss(.0,.10,1-v)*0)*np.minimum(1,ss(0,.05,v)+.0)*np.minimum(1,ss(0,.06,1-v))+.014*np.sin(v*15+u*4)*np.sin(np.pi*u),-1.18+v*2.05],-1)
    surf(b,f,14,18,uv,lambda u,v,p:.52+.40*v+.08*np.sin(np.pi*u),True); surf(b,lambda u,v,s=s:np.stack([s*.52+(u*2-1)*.41,.205*np.maximum(0,1-np.abs(u*2-1)**3.)**.5+.052+.012*np.sin(np.pi*v),-.62+v*.24],-1),14,3,'lite',.66,True)
    puff(b,[s*.52,.16,-.98],.30,.10,.19,pc,.08*s,.62,n=10)
a=np.linspace(0,1,2); tube(b,[[-.98+.30,.17,1.12],[-.98+.86,.17,1.06]],.125,QUI,14,.92)
for q in(.18,.38): ring(b,[-.98+.30+q,.17,1.12-.06*q/.56],[1,0,-.1],.129,.011,'brown',16)
puff(b,[.66,.27,.98],.19,.25,.13,'green',.35,.92,2.8); puff(b,[.60,.19,1.12],.12,.11,.05,'must',.35,.95,2.8); puff(b,[.67,.47,.99],.17,.07,.12,'brown',.35,.95,2.6)
TENT=b.out()
# ---------------- 野餐毯 ----------------
b=B(); S=.80
def blanket(u,v):
    X,Z=(u*2-1)*S*1.05,(v*2-1)*S; hh=.022+.018*np.sin(X*6+Z*3.)*np.cos(Z*5-X*2)+.010*np.maximum(0,np.sin(X*13-Z*9))**3; e=np.maximum(np.abs(u*2-1),np.abs(v*2-1)); hh=np.where((np.abs(X)<.60)&(np.abs(Z)<.60),0,0)+hh*(1-.62*ss(.78,.55,np.maximum(np.abs(X)*.95,np.abs(Z))))*(1-.35*ss(.93,1,e))+.004; X=X+.018*np.sin(Z*9)*ss(.8,1,np.abs(u*2-1)); Z=Z+.018*np.sin(X*8+1)*ss(.8,1,np.abs(v*2-1))
    d=(u+v)-9.; m=d>0; q=np.where(m,d,0)*S; c=np.where(m,1.,0.)*q; X=X-c*1.05*1.55; Z=Z-c*1.55; hh=hh+np.where(m,.045*np.sin(np.minimum(1,q/.14)*np.pi*.72)+.004,0); return np.stack([X,hh,Z],-1)   # 一个角翻过来
surf(b,blanket,40,40,(514,2,1022,510),lambda u,v,p:.74+.09*np.clip((p[...,1]-.012)*50,-1,1),True); tube(b,np.concatenate([[blanket(np.array(t),np.array(0.)) for t in np.linspace(0,1,20)],[blanket(np.array(1.),np.array(t)) for t in np.linspace(.0,1.,20)]])+[0,.002,0],.008,'red',5); tube(b,np.concatenate([[blanket(np.array(0.),np.array(t)) for t in np.linspace(0,1,20)],[blanket(np.array(t),np.array(1.)) for t in np.linspace(.0,1.,20)]])+[0,.002,0],.008,'red',5)
for e in(0,1):
    for k in range(27):
        t=(k+.5)/27
        if False: continue
        p=blanket(np.array(float(e)),np.array(t)); o_=1 if e else -1; tube(b,[p,p+[o_*.035,-.004,.006*np.sin(k*3)],p+[o_*.072,-.012,.012*np.sin(k*5)]],[.007,.006,.010],'lite',4)
# 藤篮：编花、滚边、提梁，里头一块蓝格布、长面包、苹果
o=np.array([-.36,.02,-.36]); lathe(b,[(.0,.004),(.150,.004),(.165,.03),(.186,.12),(.200,.205)],WIC,o,24,lambda u,v,p:.62+.38*v,(1.18,.86)); lathe(b,[(.193,.205),(.176,.12),(.0,.11)],'brown',o,20,.55,(1.18,.86))
a=np.linspace(0,2*np.pi,25); tube(b,o+np.stack([np.cos(a)*.202*1.18,.208+.006*np.sin(a*12),np.sin(a)*.202*.86],1),.017,WIC,7); tube(b,o+np.stack([np.cos(a)*.170*1.18,np.full(25,.022),np.sin(a)*.170*.86],1),.012,WIC,6)
a=np.linspace(-.06,np.pi+.06,17)
tube(b,o+np.stack([np.cos(a)*.222,.20+np.sin(a)*.235,np.zeros(17)],1),.0155,'peg',8)
for q_ in np.linspace(.35,np.pi-.35,9): ring(b,o+[np.cos(q_)*.222,.20+np.sin(q_)*.235,0],[-np.sin(q_),np.cos(q_),0],.0165,.0045,'must',10,4)
def spill(u,v):   # 盖在篮口上的布：里面微微塌下去，过了篮沿往外垂
    X,Z=(u-.5)*.50,.022+v*.205; q=np.hypot(X/.238,Z/.174); y=np.where(q<1,.226+.012*q**2-.03*np.exp(-(q/.5)**2),.238-.17*np.maximum(q-1,0)**1.1*(1+.25*np.sin(np.arctan2(Z,X)*5)))+.006*np.sin(X*38+Z*25)*ss(.2,.8,q); X=np.where(q>1,X*(1-.20*(q-1)),X); return np.stack([o[0]+X*1.03,o[1]+y,o[2]+Z*1.04],-1)
tube(b,[spill(np.array(t_),np.array(0.)) for t_ in np.linspace(0,1,14)],.010,'lite',6,.8); surf(b,spill,22,12,(774,518,1018,640),lambda u,v,p:.80+.08*np.sin(u*13+v*8),True)
t=np.linspace(0,1,12); P=np.stack([o[0]-.13+.36*t,o[1]+.135+.235*t+.012*np.sin(t*3),o[2]-.085-.02*t],1); tube(b,P,.043*np.sin(np.pi*np.clip(t*.90+.05,0,1))**.42,'bread',10)
for k in range(5): q=.18+k*.15; c_=np.array([np.interp(q,t,P[:,i]) for i in range(3)]); tube(b,[c_+[-.022,.038,-.018],c_+[.0,.045,0],c_+[.022,.040,.018]],[.004,.008,.004],'crumb',4)
def apple(o,rr,k='red'): lathe(b,[(0,.10*rr),(.35*rr,.0),(.80*rr,.22*rr),(1.*rr,.85*rr),(.86*rr,1.45*rr),(.45*rr,1.72*rr),(.0,1.55*rr)],k,o,14); tube(b,[np.array(o)+[0,1.5*rr,0],np.array(o)+[.10*rr,2.05*rr,0]],.005,'brown',5); surf(b,lambda u,v:np.array(o)+np.stack([(.1+u*.75)*rr,(1.9+.35*np.sin(u*3))*rr,(v-.5)*.5*np.sin(np.pi*np.clip(u,.02,.98))*rr],-1),4,2,'rind',1.,True)
apple(o+[.09,.235,.06],.046); apple(o+[-.02,.235,.09],.044,'lettuce'); apple([.10,.022,-.50],.047)
# 盘子和三角三明治
def plate(x,z,R,rim): lathe(b,[(0,.006),(R*.62,.006),(R*.95,.020),(R,.026),(R*.93,.027),(R*.64,.014),(0,.013)],'cream',(x,.030,z),24,.74); a=np.linspace(0,2*np.pi,25); tube(b,np.stack([x+np.cos(a)*R,np.full(25,.049),z+np.sin(a)*R],1),.0045,rim,5)
def tri(o,s,yaw,ls,tilt=0.):
    y=0; c,s_=np.cos(yaw),np.sin(yaw); R=np.array([[c,0,s_],[0,1,0],[-s_,0,c]])@np.array([[1,0,0],[0,np.cos(tilt),-np.sin(tilt)],[0,np.sin(tilt),np.cos(tilt)]])
    for k,hh,gr in ls:
        q=np.array([[-1,0,-.58],[1,0,-.58],[0,0,.82]])*s*gr; lo=q+[0,y,0]; hi=q+[0,y+hh,0]; b.add((hi@R.T)+o,R@[0,1,0],np.tile(SW[k],(3,1)),[.82,0,.5,0],[[0,2,1]])
        for j in range(3): i2=(j+1)%3; n=np.cross(hi[i2]-hi[j],[0,-1,0]); kk='bread' if k=='crumb' and j==0 else k; b.add((np.array([lo[j],lo[i2],hi[j],hi[i2]])@R.T)+o,R@nz(n),np.tile(SW[kk],(4,1)),[.92,0,.5,0],[[0,2,1],[1,2,3]])
        y+=hh
SAN=[('crumb',.020,1.),('lettuce',.007,1.12),('ham',.008,1.04),('must',.005,1.05),('crumb',.020,1.)]
plate(.12,-.06,.165,'blue'); tri(np.array([.07,.036,-.08]),.082,.5,SAN); tri(np.array([.185,.036,-.03]),.082,2.7,SAN); tri(np.array([.115,.096,-.055]),.080,1.5,SAN,.12)
# 西瓜、搪瓷杯、果酱、保温壶、书、两个坐垫
plate(-.30,.24,.150,'red')
for k,(dx,dz,yw) in enumerate(((-.045,-.03,.4),(.05,.02,.75),(.0,.075,.15))):
    c,s=np.cos(yw),np.sin(yw); R=np.array([[c,0,s],[0,1,0],[-s,0,c]]); a=np.linspace(0,np.pi,13); R=R@np.array([[1,0,0],[0,np.cos(1.18),-np.sin(1.18)],[0,np.sin(1.18),np.cos(1.18)]]); oo=np.array([-.30+dx,.070+.012*k,.20+dz])
    for R0,R1,kk in((0,.082,'melon'),(.082,.091,'lite'),(.091,.100,'rind')):
        for d_ in(-1,1):
            f=lambda u,v:np.stack([np.cos(u*np.pi)*(R0+(R1-R0)*v),-np.sin(u*np.pi)*(R0+(R1-R0)*v),np.full(u.shape,d_*.016)],-1)@R.T+oo
            surf(b,f,12,1,kk,1.,d_<0)
    surf(b,lambda u,v:np.stack([np.cos(u*np.pi)*.100,-np.sin(u*np.pi)*.100,(v-.5)*.032],-1)@R.T+oo,12,1,'rind',.9,True); surf(b,lambda u,v:np.stack([(u-.5)*.164,np.zeros(u.shape)+.001,(v-.5)*.032],-1)@R.T+oo,2,1,'melon',1.,True)
    for q,rr in((.5,.45),(1.1,.6),(1.7,.42),(2.4,.62),(2.8,.35),(.9,.28)):
        for d_ in(-1,1): puff(b,(R@np.array([np.cos(q)*rr*.082,-np.sin(q)*rr*.082,d_*.0165]))+oo,.0042,.0070,.002,'dark',yw,1.,2.,2)
def mug(x,z,k,yaw):
    o=(x,.022,z); lathe(b,[(0,.003),(.040,.003),(.046,.012),(.046,.088),(.049,.094),(.044,.094),(.042,.074),(0,.072)],k,o,18); a=np.linspace(0,2*np.pi,19); tube(b,np.stack([x+np.cos(a)*.0475,np.full(19,.117),z+np.sin(a)*.0475],1),.0036,'lite',5); a=np.linspace(-1.35,1.35,9); d_=np.array([np.cos(yaw),0,np.sin(yaw)]); tube(b,np.array([x,.073,z])+d_*.040+np.cos(a)[:,None]*d_*.036+np.sin(a)[:,None]*np.array([0,.030,0]),.0062,k,6); lathe(b,[(.041,.074),(0,.0745)],'choc',o,14)
mug(.40,-.20,'blue',.3); mug(.34,.20,'red',1.9)
o=(.02,.022,.22); lathe(b,[(0,.002),(.036,.002),(.041,.012),(.041,.066),(.034,.080)],'jam',o,16); lathe(b,[(.039,.079),(.041,.082),(.041,.098),(.036,.102),(0,.103)],'must',o,16); lathe(b,[(.0420,.026),(.0420,.054)],'lite',o,16)
o=(.52,.022,-.46); zz=.80; lathe=(lambda L_:lambda b,pr,uv,o,m:L_(b,[(x_*zz,y_*zz) for x_,y_ in pr],uv,o,m))(lathe); lathe(b,[(0,.0),(.050,.0),(.054,.012),(.054,.205),(.048,.225)],'teal',o,18); lathe(b,[(.055,.055),(.0555,.075)],'metal',o,18); lathe(b,[(.055,.165),(.0555,.185)],'metal',o,18); lathe(b,[(.046,.222),(.047,.285),(.040,.295),(0,.297)],'metal',o,18)
c,s=np.cos(.6),np.sin(.6); R=np.array([[c,0,s],[0,1,0],[-s,0,c]])
for d_ in(-1,1):
    surf(b,lambda u,v:np.stack([d_*(u*.125),.012+.022*np.sin(np.pi*np.clip(u,0,1))**.8*(1-.3*u)+.002,(v-.5)*.19],-1)@R.T+np.array([.10,.02,.52]),8,1,'paper',lambda u,v,p:.72+.28*ss(0,.25,u),d_>0); surf(b,lambda u,v:np.stack([d_*(u*.134),np.full(u.shape,.006),(v-.5)*.206],-1)@R.T+np.array([.10,.018,.52]),1,1,'brown',.8,d_>0)
    for k in range(6): z_=-.068+k*.026; tube(b,(np.array([[d_*.028,.0375,z_],[d_*(.105-.02*(k%3==2)),.028,z_]])@R.T)+np.array([.10,.02,.52]),.0022,'metal',3)
puff(b,[.56,.085,.42],.20,.070,.20,(516,516,636,636),.35,1.,3.4,14); puff(b,[-.60,.085,.52],.20,.070,.20,'must',-.3,1.,3.4,14)
for o,k in(([.56,.153,.42],'cream'),([-.60,.153,.52],'orange')): puff(b,o,.016,.007,.016,k,0,1.,2.,4)
PIC=b.out()
M=heropack.read(D+'models.wasm'); M['campTent']=TENT; M['campPic']=PIC; heropack.write(D+'models.wasm',M)
# 毯子、帐篷里不长草
P=try_ch1.rd(open(D+'place.wasm','rb').read()); n=0
for k in('grass','grassT','flW','flY','flP','flB','fern','pebb'):
    q=try_ch1.xyz(P[k]); m=np.zeros(len(q),bool)
    for (cx,cz,yw),hx_,hz_ in(((-19.4,26.9,1.72),1.24,1.75),((-16.7,26.9,.18),1.10,1.02)): c,s=np.cos(yw),np.sin(yw); X,Z=q[:,0]-cx,q[:,2]-cz; m|=(np.abs(X*c-Z*s)<hx_)&(np.abs(X*s+Z*c)<hz_)
    P[k]=P[k][~m]; n+=int(m.sum())
try_ch1.wr(D+'place.wasm',P); print('营地：帐篷',len(TENT['i'])//3,'面，野餐毯',len(PIC['i'])//3,'面，贴图',os.path.getsize(D+'camp.webp')//1024,'KB，拿掉毯子和帐篷里的草',n)
