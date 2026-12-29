#!/usr/bin/env python3
"""第三章的码头、小船、桨、两张实验台和道具、营地帐篷重做（用户 12-30 00:12）。模型和贴图全部由本文件画出来；尺寸、座位、水线、碰撞、坐标都照旧，只换外观。
写进 site/models/ch3_env/：models.wasm 里名字带 n_ 的那几件，贴图 props3.webp（2048×1024：左半木板，右半布料色块）。由 hero3.py 最后接着跑；重复跑结果一样。
帐篷和造型工具借 ch2/camp.py；灯笼借 veg.py（贴图右下角那条色块和 leaf.webp 同一个位置，灯笼、铜、铁的着色照旧认得）。"""
import os,sys,io,contextlib,tempfile,numpy as np; H_=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(H_+'/../../..'); sys.path[:0]=[G+'/tools/envart/hero',H_+'/..']
# veg.py 整个导入要烘焙用的中间文件，这里只取它前半段的造型函数
import types; veg=types.ModuleType('veg'); exec(compile(open(H_+'/../veg.py').read().split("_h=np.load(OUT+'/rocks_hi.npz')")[0].rsplit('\n',1)[0],'veg','exec'),veg.__dict__)
import heropack,try_ch1
src=open(H_+'/../ch2/camp.py').read().split('# ---------------- 野餐毯 ----------------')[0]
tmp=tempfile.mkdtemp()+'/'; src=src.replace("D=G+'/site/models/ch2_art_c12/w2/'","D='%s'"%tmp).replace("hx('#d08a2c')*m","hx('#b8573c')*m"); 
def sub(a,b_):
    global src; assert src.count(a)==1,(src.count(a),a); src=src.replace(a,b_)
sub("ring(b,[s*W/2*.56*.86,y,L/2+.055],[0,1,0],.10,.014)","[ring(b,[s*.612,y+dy,L/2+.062],[0,1,0],.057,.0110) for dy in(-.011,.011)]"); sub("rope(b,P,.009)","rope(b,(P-[s*.50,0,L/2+.165])*[.72,1,1]+[s*.600,0,L/2+.137],.0085)"); sub("[[s*.52,y,L/2+.16],[s*.50,y-.10,L/2+.17],[s*.51,y-.20,L/2+.165]],.008","[[s*.606,y,L/2+.135],[s*.590,y-.08,L/2+.142],[s*.598,y-.16,L/2+.138]],.0075")   # 门帘的绑绳贴着布收紧
sub("-.165*np.sin(np.pi*np.minimum(v*1.02,1))","-.205*np.sin(np.pi*np.minimum(v*1.02,1))"); sub("-.030*np.exp(-((v-.10-1.3","-.034*np.exp(-((v-.10-1.3"); sub("-.022*np.exp(-((v-.98+1.5","-.030*np.exp(-((v-.98+1.5"); sub("np.minimum(u,1-u))/.055)","np.sqrt(u*(1-u)))/.13)"); sub("np.minimum(u,1-u))/.05)","np.sqrt(u*(1-u)))/.12)")   # 篷布多垂一点
sub("(u*2-1)*1.16,np.full(u.shape,.035)+.006*np.sin(u*20)*np.sin(v*17),-L/2+.08+v*(L+.10)","(u*2-1)*1.19,.035+.006*np.sin(u*20)*np.sin(v*17)+.045*ss(.93,1.,np.abs(u*2-1))+.06*ss(.03,0,v),-L/2-.02+v*(L+.20)")   # 地垫铺到边，两侧和后头往上折一点
sub("for x_,y_,w_,k in((.30,.62,.17,(576,512+64,640,640)),(-.38,.36,.14,(640,512,704,576)))","for x_,y_,w_,k in()")   # 后墙的补丁从里面看像白痕
sub(".05+.15*np.maximum(0,1-np.abs(u*2-1)**3.)**.5*(1-.35*ss(.0,.10,1-v)*0)*np.minimum(1,ss(0,.05,v)+.0)*np.minimum(1,ss(0,.06,1-v))",".030+.185*np.maximum(0,1-np.abs(u*2-1)**3.4)**.5*np.minimum(1,ss(0,.05,v))*np.sqrt(np.maximum(0,1-np.maximum(0,(v-.86)/.14)**2.4))")   # 被子鼓一点，边自己往下卷
i_=src.index("puff(b,[.66,.27,.98]"); src=src[:i_]+src[src.index("\n",i_)+1:]   # 背包另做
C2={'__file__':H_+'/../ch2/camp.py'}; exec(compile(src,'camp','exec'),C2)
T2,B2,SW,nz,ss,hx,surf,gf=[C2[k] for k in('T','B','SW','nz','ss','hx','surf','gf')]; Image=C2['Image']; D=G+'/site/models/ch3_env/'; r=np.random.default_rng(31)
# ---------------- 贴图：八条木板，每条 1024×128，木纹横着走 ----------------
SOFT=('#b08d68','#9d7a55'); nse=lambda h,w,s:(lambda a:(a-a.mean())/a.std())(gf(r.normal(0,1,(h,w)),s,mode='wrap'))
def wood(base,dark,light,knots=2,crack=5,wear=.0,paint=None,peel=.0):
    h,w=128,1024; y,x=np.mgrid[0:h,0:w].astype(np.float32); Y=y+nse(h,w,(26,120))*7; K=np.zeros((h,w))
    for _ in range(knots):
        kx,ky=r.uniform(60,w-60),r.uniform(24,h-24); q=np.exp(-((x-kx)/46)**2); Y=Y+np.sign(y-ky)*13*q*np.exp(-np.abs(y-ky)/20); e=np.hypot((x-kx)/1.7,y-ky); K=np.maximum(K,ss(11,5,e)); K=np.maximum(K,.5*np.exp(-((e-12)/2.2)**2))
    n1=gf(r.normal(0,1,1400),1.3); n1/=n1.std(); n2=gf(r.normal(0,1,1400),5); n2/=n2.std(); s=lambda n,k:np.interp(Y*k+300,np.arange(1400),n); g=.60*s(n1,1.1)+.55*s(n2,1.0)+.35*nse(h,w,(.7,34)); g=np.clip(g*(.62 if light in SOFT else .82),-2.2,2.2); a=hx(base)+(hx(light)-hx(base))*np.clip(g,0,2)[...,None]*.5+(hx(dark)-hx(base))*np.clip(-g,0,2)[...,None]*.5
    a=a*(1+.10*nse(h,w,(40,90)))[...,None]; a=a*(1-K[...,None])+hx(dark)*.80*K[...,None]
    c=np.zeros((h,w))
    for _ in range(crack):
        x0,l,y0=r.uniform(0,w*.8),r.uniform(90,380),r.uniform(10,h-10); t=np.clip((x-x0)/l,0,1); yy=y0+3*np.sin(x/60+y0)+2*np.sin(x/23); c=np.maximum(c,np.exp(-((y-yy)/(1.3*np.sin(np.pi*t)+.2))**2)*(t>0)*(t<1))
    a*=(1-.72*c)[...,None]
    if paint is not None:
        m=nse(h,w,(5,22))*.6+nse(h,w,(1.6,9))*.45+.5*g*.5; ed=np.minimum(y,h-1-y); m=ss(peel-.10,peel+.05,m+2.6-1.5*np.exp(-ed/7)); p=hx(paint)*(1+.05*nse(h,w,(12,30))+.035*g)[...,None]; edge=np.clip(m*(1-m)*4,0,1); a=a*(1-m[...,None])+p*m[...,None]; a*=(1-.22*edge)[...,None]
    ed=np.minimum(y,h-1-y); a*=(1-.42*np.exp(-ed/3.5))[...,None]; a=a+(hx(light)-a)*(.20*np.exp(-((ed-8)/3.5)**2)*(.5+.5*np.clip(nse(h,w,(3,16)),-1,1)))[...,None]; return a
T=np.zeros((1024,2048,3),np.float32); ST=[('#7c6a56','#4c3d30','#a8957c',1,5),('#6d5e4e','#43372c','#978672',1,5),('#86705a','#54422f','#b29c80',2,4),('#74675a','#473c32','#9f9282',1,6),('#93704f','#6d4e35','#b08d68',1,2),('#80603f','#5c4129','#9d7a55',0,2)]
for k,(a,d,l,n,c) in enumerate(ST): T[k*128:k*128+128,:1024]=wood(a,d,l,n,c)
T[768:896,:1024]=wood('#8a7158','#4d3b2b','#b39a7c',1,3,paint='#2f7177',peel=1.25); T[896:1024,:1024]=wood('#8a7158','#4d3b2b','#b39a7c',1,3,paint='#d9ccae',peel=1.35)
T[:,1024:]=T2; X=np.array(Image.open(D+'leaf.webp').convert('RGB')).astype(np.float32); T[992:1024,1536:]=X[1984:2048:2,1536:]; assert X.shape[1]==2048
# 右下角色块再往上空着的地方：小本子的纸页、星星木牌的漆面
Image.fromarray(np.clip(T,0,255).astype('u1')).save(D+'props3.webp',quality=90,method=6)
# ---------------- 造型工具 ----------------
class B(B2):
    """贴图坐标用像素：camp.py 的工具画在右半边（自动 +1024），木板用 raw=True"""
    def add(s,p,n,u,c,i,raw=False): u=np.array(u,float).reshape(-1,2); B2.add(s,p,n,u if raw else u+[1024,0],c,i)
    def old(s,f,*a,off=(0,0,0),**k):
        b=veg.B(); f(b,*a,**k); m=b.out() if hasattr(b,'out') else b; P=np.concatenate(b.p) if hasattr(b,'p') else m['p']; N=np.concatenate(b.n); U=np.concatenate(b.uv if hasattr(b,'uv') else b.u); Cc=np.concatenate(b.c); I=np.concatenate([np.asarray(q).reshape(-1) for q in b.i]); w=(U[:,0]>.75)&(U[:,1]>.968); U=U*[2048,1024]; U[~w]=[600,700]; Cc=np.concatenate([Cc,np.zeros((len(Cc),4-Cc.shape[1]))],1) if Cc.shape[1]<4 else Cc; B2.add(s,P+np.array(off),N,U,Cc,I)
    def out(s): P,N,U,C,I=[np.concatenate(v) for v in zip(*s.q)]; assert len(P)<65536; return dict(p=P.astype('<f4'),n=np.concatenate([np.clip(np.round(N*127),-127,127),np.zeros((len(N),1))],1).astype('i1'),u=np.clip(np.round(U/[2048,1024]*65535),0,65535).astype('<u2'),c=np.clip(np.round(C*255),0,255).astype('u1'),i=I.astype('<u2'))
tube,lathe,puff,ring=[C2[k] for k in('tube','lathe','puff','ring')]
SID=lambda k:(512+(k%16)*32+16,1024-16*(k//16)-8)   # veg.py 的色块：5 绿漆铁、9 黑铁、10 铜
for k,n in((9,'iron'),(10,'copper')): SW[n]=SID(k)
RG=np.random.default_rng(77)
def plank(b,p0,p1,w,h,k,ao=1.,up=None,seg=5,warp=.006,u0=None,L=4.0,chip=True,edge=.80):
    """一块真的木板：倒角、微微翘、两头参差；k = 贴图第几条；沿 p0→p1"""
    p0,p1=np.array(p0,float),np.array(p1,float); l=np.linalg.norm(p1-p0); d=(p1-p0)/l; up=np.array([0,1.,0]) if up is None else np.array(up,float); up=nz(up-d*(up@d)); s=np.cross(d,up); c=min(.014,h*.30,w*.2); hw,hh=w/2,h/2
    S=[(-hw,-hh+c),(-hw,hh-c),(-hw+c,hh),(0,hh),(hw-c,hh),(hw,hh-c),(hw,-hh+c),(hw-c,-hh),(-hw+c,-hh)]; vv=[.03,.10,.16,.5,.84,.90,.97,.80,.20]; nn=[(-1,-.2),(-1,.5),(-.35,1),(0,1),(.35,1),(1,.5),(1,-.2),(.2,-1),(-.2,-1)]; aa=[edge*.62,edge*.92,1,1.,1,edge*.92,edge*.62,.42,.42]
    L=max(L,l*1.02); t=np.linspace(0,1,seg+1); u0=RG.uniform(0,max(1e-6,1000-l/L*1000)) if u0 is None else u0; a,ph,tw=RG.uniform(-warp,warp),RG.random()*6,RG.uniform(-1,1)*warp/max(w,.05)*1.2; P=[];N=[];U=[];C=[]
    for q in t:
        o=p0+d*l*q+up*(a*np.sin(np.pi*q)+warp*.4*np.sin(q*7+ph)); th=tw*(q-.5)*2; e=1-(.05 if q in(0,1) else 0)
        for (x,y),v,(nx,ny),g in zip(S,vv,nn,aa): x*=e; P.append(o+s*(x*np.cos(th)-y*np.sin(th))+up*(y*e+x*np.sin(th)-(.0035*(1-(abs(x)/hw)**2) if y>0 and abs(x)<hw*.5 else 0))+d*(RG.uniform(-.004,.004) if q in(0,1) else 0)); N.append(s*nx+up*ny); U.append((12+u0+l*q/L*1000,k*128+4+v*120)); C.append([ao*g*(.88 if q in(0,1) else 1),0,.5,0])
    m=9; I=[]
    for i in range(seg):
        for j in range(m): x0,x1=i*m+j,i*m+(j+1)%m; I+=[[x0,x1,x0+m],[x1,x1+m,x0+m]]
    b.add(P,N,U,C,I,raw=True); P=np.array(P)
    for e,sg in((0,-1),(seg,1)): R=P[e*m:e*m+m]; o=R.mean(0); b.add(np.concatenate([[o],R]),d*sg,np.concatenate([[(12+u0,k*128+60)],[(12+u0+(j%3)*3,k*128+20+j*9) for j in range(m)]]),[ao*.62,0,.5,0],[[0,1+j,1+(j+1)%m] for j in range(m)],raw=True)
def pole(b,P,R,k,m=10,ao=1.,cap=(1,1),L=4.,rough=.0,seg=None,wet=None):
    """圆木：贴图绕着走、木纹顺着长度；端面有年轮；wet = 这个高度以下发黑（泡水）"""
    P=np.asarray(P,float); n=len(P); R=np.broadcast_to(np.asarray(R,float),(n,)); t=nz(np.gradient(P,axis=0)); s0=nz(np.cross(t[0],[.31,.17,.93])); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L=max(L,l[-1]*1.02); u0=RG.uniform(0,max(1,990-l[-1]/L*1000)); a=np.linspace(0,2*np.pi,m+1); f=1+rough*np.sin(a*2+RG.random()*6)+rough*.7*np.sin(a*5+RG.random()*6); f[-1]=f[0]; V=[];N=[];U=[];C=[]; F=[]
    for i in range(n):
        s0=nz(s0-t[i]*(s0@t[i])); q=np.cross(t[i],s0); dd=np.cos(a)[:,None]*s0+np.sin(a)[:,None]*q; F.append(P[i]+dd*(R[i]*f)[:,None]); V.append(F[-1]); N.append(dd); U.append(np.stack([np.full(m+1,12+u0+l[i]/L*1000),k*128+4+120*np.abs(((np.arange(m+1)/m)*2+.3)%2-1)],1)); w=ao*(1 if wet is None else .30+.70*float(ss(wet-.05,wet+.22,P[i][1]))); C.append(np.tile([w,0,.5,0],(m+1,1)))
    i=np.arange((n-1)*(m+1)).reshape(n-1,m+1)[:,:-1].reshape(-1); b.add(np.concatenate(V),np.concatenate(N),np.concatenate(U),np.concatenate(C),np.concatenate([np.stack([i,i+m+1,i+1],1),np.stack([i+1,i+m+1,i+m+2],1)]),raw=True)
    for e,sg,on in((0,-1,cap[0]),(n-1,1,cap[1])):
        if not on: continue
        for q0,q1,cc,h0,h1 in((1.,.86,'brown',0,.45),(.86,.80,'crumb',.45,.5),(.80,.52,'bread',.5,.52),(.52,.46,'peg',.52,.52),(.46,.22,'bread',.52,.53),(.22,.0,'peg',.53,.53)) if R[e]>.07 else ((1.,0,'bread',0,.3),):
            R0,R1=[P[e]+(F[e][:-1]-P[e])*q+t[e]*sg*h*R[e]*.30 for q,h in((q0,h0),(q1,h1))]; b.add(np.concatenate([R0,R1]),nz(t[e]*sg+.0*R0[0]),np.tile(SW[cc],(2*m,1)),[ao*(.80 if q0==1 else .95),0,.5,0],[x for j in range(m) for x in([j,(j+1)%m,m+j],[(j+1)%m,m+(j+1)%m,m+j])])
def cord(b,P,R=.02,m=6,ao=1.):
    """拧股的绳子：一小段一小段铺贴图，不拉长"""
    P=np.asarray(P,float); t=nz(np.gradient(P,axis=0)); s0=nz(np.cross(t[0],[.31,.17,.93])); a=np.linspace(0,2*np.pi,m+1); F=[];D_=[]; x=RG.uniform(0,200); V=[];N=[];U=[];I=[];k=0
    for i in range(len(P)): s0=nz(s0-t[i]*(s0@t[i])); q=np.cross(t[i],s0); dd=np.cos(a)[:,None]*s0+np.sin(a)[:,None]*q; D_.append(dd); F.append(P[i]+dd*R)
    for i in range(len(P)-1):
        l=np.linalg.norm(P[i+1]-P[i])/R*7.; x=x if x+l<500 else x%24; l=min(l,480)
        for e,xx in((i,x),(i+1,x+l)): V.append(F[e]); N.append(D_[e]); U.append(np.stack([np.full(m+1,6+xx),964+np.linspace(0,56,m+1)],1))
        for j in range(m): I+=[[k+j,k+m+1+j,k+j+1],[k+j+1,k+m+1+j,k+m+2+j]]
        k+=2*(m+1); x+=l
    b.add(np.concatenate(V),np.concatenate(N),np.concatenate(U),[ao,0,.5,0],I)
sagc=lambda p,q,s,n=13:(lambda t:np.array(p,float)+(np.array(q,float)-np.array(p,float))*t-np.array([0,1,0])*s*4*t*(1-t))(np.linspace(0,1,n)[:,None])
def wrap(b,x,y,z,R,rr=.021,turns=3.2,tail=True):
    a=np.linspace(0,2*np.pi*turns,int(14*turns)); rad=R+rr*.75; P=np.stack([x+np.cos(a)*rad,y+rr*1.95*(a/(2*np.pi)-turns/2),z+np.sin(a)*rad],1); cord(b,P,rr)
    if tail: e=P[-1]; o=nz(np.array([np.cos(a[-1]),0,np.sin(a[-1])])); cord(b,[e,e+o*.03+[0,-.03,0],e+o*.035+[0,-.13,0],e+o*.02+[0,-.22,0]],rr*.85); puff(b,e+o*.025+[0,-.24,0],.022,.030,.022,'rope',0,1.,2.,4)
def nail(b,x,y,z,s=1.): puff(b,(x,y,z),.014*s,.006*s,.014*s,'iron',0,1.,2.,2)
def deck(b,x0,x1,z0,z1,skip=None,joist=(-1.1,1.1),pw=.30):
    """台面：木板一块一个宽窄、长短、深浅；两排铁钉；有两块是后补的新木头"""
    n=int(round((z1-z0)/pw)); w=RG.uniform(.82,1.18,n); z=z0+np.r_[0,np.cumsum(w/w.sum())]*(z1-z0); last=-1
    if skip: E=[z0,skip[0],skip[1],z1]; z=np.concatenate([np.linspace(E[i],E[i+1],int(round((E[i+1]-E[i])/pw))+1)+np.r_[0,RG.uniform(-.03,.03,int(round((E[i+1]-E[i])/pw))-1),0] for i in(0,2)])
    for a,c in zip(z,z[1:]):
        m=(a+c)/2
        if skip and skip[0]-.01<m<skip[1]+.01: continue
        k=int(RG.integers(4)); k=(k+1)%4 if k==last else k; last=k; new=RG.random()<.07; y=RG.uniform(-.006,.006); e0,e1=RG.uniform(-.07,.05,2); plank(b,[x0+e0,.012+y,m],[x1+e1,.012+y,m+RG.uniform(-.008,.008)],(c-a)-.016,.075,4 if new else k,RG.uniform(.62,.72) if new else RG.uniform(.74,1.0),seg=6,warp=.007)
        for x in joist:
            for q in(-.27,.27): nail(b,x+RG.uniform(-.02,.02),.052+y,m+q*(c-a),RG.uniform(.85,1.15))
def moss(b,o,sx,sz):
    for k in range(3): q=RG.uniform(-1,1,2); puff(b,(o[0]+q[0]*sx,o[1],o[2]+q[1]*sz*.3),sx*RG.uniform(.35,.6),.010,sz*RG.uniform(.5,.9),'rind',RG.random()*3,RG.uniform(.55,.8),2.2,4)
def post(b,x,z,h,R=.125,cap='rope'):
    t=np.linspace(0,1,9); lx,lz=RG.uniform(-.025,.025,2); Y=-2.4+(h+2.4)*t**.75; P=np.stack([x+lx*t,Y,z+lz*t],1); pole(b,P,np.r_[np.linspace(R*1.04,R*.92,8),R*.80],int(RG.integers(4)),12,1.,(0,1),3.4,.035,wet=-.25)
    wrap(b,x+lx*.95,h-.17,z+lz*.95,R*.93,.021,RG.uniform(2.6,3.6)); ring(b,(x+lx*.8,-.30,z+lz*.8),(0,1,0),R*.99,.012,'rind',12,4,.5)
def sill(b,z):
    pole(b,[[-1.66,-.115,z+.03],[0,-.10,z+.05],[1.66,-.108,z+.06]],[.125,.122,.115],1,11,.8)
    for x,w_,d_,a in((-.95,.33,.21,.10),(-.12,.40,.25,-.06),(.82,.34,.22,.14)): puff(b,(x,-.055,z+.36+.05*np.sin(x*7)),w_,.062,d_,'metal',a,.62,3.0,10)
def bracket(b,x,y,z,dx,lan,s):
    """挂灯的立柱：斜撑、铁钩、小链子"""
    t=np.linspace(0,1,7); P=np.stack([np.full(7,x)+.02*np.sin(t*5),.55+(y+.16-.55)*t,np.full(7,z)],1); pole(b,P,np.linspace(.060,.048,7),2,9,1.,(0,1),3.,.03); e=np.array([lan[0],y,lan[2]]); o=np.array([x+.03*np.sign(x-lan[0]),y-.02,z]); pole(b,[o,(o+e)/2+[0,.02,0],e+(e-o)*.12],[.034,.031,.027],0,7); pole(b,[[x,y-.30,z],(np.array([x,y-.30,z])+e*[1,1,1])/2+[-.02*np.sign(dx),-.05,0],o+(e-o)*.62],[.022,.021,.020],3,6); wrap(b,x,y-.02,z,.050,.012,2.4,False)
    c=np.array(lan,float); top=c[1]+.33*s; tube(b,[[e[0],e[1],e[2]],[c[0],top-.01,c[2]]],.007,'iron',5); ring(b,(c[0],top-.012,c[2]),(1,0,0),.020*s,.005*s,'iron',10,4); b.old(veg.lantern,c,s)
def pierB():
    b=B(); deck(b,-1.5,1.5,-3,3); sill(b,3.0)
    for x in(-1.1,1.1): pole(b,[[x,-.13,-3.08],[x+.01,-.14,0],[x,-.13,3.2]],.098,1,9,.6)
    for x in(-1.52,1.52): plank(b,[x,-.055,-3.02],[x,-.055,2.98],.15,.045,int(RG.integers(4)),.72,(np.sign(x),0,0),seg=8)
    for z in(-2.85,1.7): pole(b,[[-1.55,-.27,z+.14],[1.55,-.26,z+.14]],.07,3,8,.5)
    for z,h in((-2.85,.80),(-.6,.62),(1.7,.64)):
        for x in(-1.42,1.42): post(b,x,z,h)
    for x in(-1.42,1.42): cord(b,sagc([x,.63,-2.85],[x,.46,-.6],.17),.021); cord(b,sagc([x,.46,-.6],[x,.47,1.7],.17),.021)
    bracket(b,1.42,2.02,-2.85,-1,(1.0,1.84-.10,-2.78),.84); return coil(b,(-1.05,.055,-2.35),.17)
def coil(b,o,R,n=4,rr=.019):
    """盘在一边的缆绳"""
    a=np.linspace(0,2*np.pi*n,n*18); q=a/(2*np.pi); rad=R-(q%1)*.0-.012*np.sin(a*1.7)-.030*(np.floor(q)%2); P=np.stack([o[0]+np.cos(a)*rad,o[1]+rr+q*rr*1.05,o[2]+np.sin(a)*rad],1); e=P[0]; cord(b,np.concatenate([[e+[.05,-.004,-.42],e+[.10,-.004,-.26],e+[.06,-.002,-.12]],P]),rr); return b
def pierR():
    b=B(); deck(b,-1.5,1.5,-3.5,3.5,(-1.7,-.5))
    for x in(-1.1,1.1): pole(b,[[x,-.13,-3.55],[x,-.13,-1.62]],.097,1,9,.6); pole(b,[[x,-.13,-.58],[x,-.13,3.6]],.097,2,9,.6)
    for x in(-1.52,1.52):
        for z0,z1 in((-3.5,-1.72),(-.48,3.45)): plank(b,[x,-.055,z0],[x,-.055,z1],.15,.045,int(RG.integers(4)),.72,(np.sign(x),0,0),seg=6)
    for z,h in((-3.35,.78),(-1.78,.62),(-.42,.62),(1.4,.66)):
        for x in(-1.42,1.42): post(b,x,z,h)
    for x in(-1.42,1.42): cord(b,sagc([x,.46,-.42],[x,.49,1.4],.15),.021); cord(b,sagc([x,.60,-3.35],[x,.45,-1.78],.13),.021)
    cord(b,sagc([-1.42,.45,-1.78],[-1.42,.45,-.42],.30),.018); sill(b,3.5); bracket(b,1.42,1.80,1.4,-1,(1.08,1.58-.13,1.32),1.); return b
def plat():
    b=B(); deck(b,-1.5,1.5,-1.5,1.5,joist=(-1.,1.))
    for x in(-1.,1.): pole(b,[[x,-.13,-1.58],[x,-.13,1.58]],.092,1,9,.6)
    for x in(-1.42,1.42):
        for z in(-1.35,1.35): post(b,x,z,.95)
        pole(b,[[x,.80,-1.55],[x,.785,0],[x,.80,1.55]],[.047,.045,.046],2,8); cord(b,sagc([x,.46,-1.35],[x,.46,1.35],.11),.019)
    bracket(b,-1.42,1.84,-1.35,1,(-1.1,1.62-.14,-1.28),1.); return b
def plankL():
    b=B(); plank(b,[0,0,-.62],[.02,0,.62],.56,.085,2,.95,seg=5)
    for z in(-.48,.48):
        for x in(-.16,.14): nail(b,x,.046,z,1.5)
    return b
# ---------------- 小船：搭接的船板，外面刷了漆，掉漆露木头；船头朝 -z ----------------
MASK={}
def boat3(lan=True):
    b=B(); L=4.3; Zs=np.linspace(-L/2,L/2,23)
    def sec(z): t=z/(L/2); return .98*(1-max(0,-t)**2.6*.98)*(1-max(0,t)**3*.34),.50+.34*max(0,-t)**2.2+.10*max(0,t)**2,-.30+.20*max(0,-t)**3
    def hull(z,q,off=0.):
        """q∈[-1,1]：左船帮→龙骨→右船帮；off = 往里收"""
        w,h,k=sec(z); a=q*np.pi/2; s=np.sin(a); y=k+(h-k)*(1-np.cos(a)**.62); x=w*np.sign(s)*abs(s)**.62; n=np.array([x*(h-k)/max(w,.05)*1.15,(y-h)*.55,0]); n=n/max(np.linalg.norm(n),1e-6) if np.linalg.norm(n)>1e-6 else np.array([0,-1.,0]); p=np.array([x,y,z-.16*max(0,-z/(L/2))**2*(y+.3)]); return p-n*min(off,w*.5),n
    NS=5; edges=np.linspace(0,1,NS+1)**.92
    for sd in(-1,1):
        for j in range(NS):   # 从龙骨往上第 j 列板：下沿压在下一列外面，露出一道台阶
            q0,q1=edges[j],edges[j+1]+(.018 if j<NS-1 else 0); k=6 if j<NS-1 else 7
            for side in(0,1):   # 外、里
                P=[];N=[];U=[];C=[]; fr=(0.,.12,.5,.88,1.)
                for iz,z in enumerate(Zs):
                    for f in fr: p,n=hull(z,sd*(q0+(q1-q0)*f),(-.020*(1-f) if j else 0.)+(0. if side==0 else .034)); P.append(p); N.append(n if side==0 else -n); U.append((14+iz/(len(Zs)-1)*990,(k if side==0 else 4+(j+(sd>0))%2)*128+6+f*116)); C.append([(1.-.30*(1-f)**6*(j>0)-.10*(j==0)-(.18 if f>.98 and j<NS-1 else 0)) if side==0 else (.40+.44*(j+f)/NS),0,.5,0])
                m=len(fr); I=[x for a in range(len(Zs)-1) for c in range(m-1) for x in([a*m+c,a*m+c+1,a*m+m+c],[a*m+c+1,a*m+m+c+1,a*m+m+c])]; b.add(P,N,U,C,I,raw=True)
                if side==0 and j: # 台阶的下棱：一条细暗边
                    E=np.array([hull(z,sd*q0,-.020)[0] for z in Zs]); F=np.array([hull(z,sd*q0,.0)[0] for z in Zs]); m=len(Zs); b.add(np.concatenate([E,F]),[0,-1,0],np.tile(SW['dark'],(2*m,1)),[.55,0,.5,0],[x for a in range(m-1) for x in([a,a+1,a+m],[a+1,a+m+1,a+m])])
    for sd in(-1,1):   # 船帮：厚厚一条上过油的压条，里外各一道
        E=np.array([hull(z,sd*1.)[0]+[0,.022,0] for z in Zs]); pole(b,E,.044,4,8,1.,(1,1),4.6); E2=np.array([hull(z,sd*.90,-.022)[0] for z in Zs]); pole(b,E2,.020,5,6,.9,(1,1),4.6)
    # 船尾板：四块横板，刷白边；船头柱
    zt=L/2; 
    for z_,sg in((zt+.005,1),(zt-.030,-1)):
        ys=np.linspace(-.29,.585,6)
        for a,c in zip(ys,ys[1:]):
            def xw(y): return max([abs(hull(zt,q)[0][0]) for q in np.linspace(0,1,60) if hull(zt,q)[0][1]<=y+.001] or [0.])
            P=[[-xw(a),a,z_],[xw(a),a,z_],[xw(c),c,z_],[-xw(c),c,z_]]; k=(7 if a>.35 else 6) if sg>0 else 4; b.add(P,[0,0,sg],[(200+p[0]*240,k*128+(120 if i<2 else 8)) for i,p in enumerate(P)],[[.80,0,.5,0]]*2+[[1,0,.5,0]]*2 if sg>0 else [.62,0,.5,0],[[0,1,2],[0,2,3]],raw=True)
    pole(b,[[-.64,.60,zt],[0,.625,zt],[.64,.60,zt]],.034,4,8); S=[hull(-L/2,0)[0]*[0,1,1]+[0,-.02,-.02]]+[np.array([0,y,-L/2-.16*(y+.3)-.030]) for y in(.1,.35,.6,.84,.95)]; pole(b,S,[.034,.040,.042,.042,.044,.040],4,8,1.,(0,1)); K=[np.array([0,sec(z)[2]-.03,z]) for z in np.linspace(-1.9,L/2,8)]; pole(b,K,.030,5,6,.6)
    for z in np.linspace(-1.35,1.75,7):   # 肋骨：贴着船壳弯上去
        P=np.array([hull(z,q,.036)[0] for q in np.linspace(-.955,.955,21)]); pole(b,P,.027,5,7,.80,(0,0),5.)
    # 舱底先铺一整片深色木头，板缝里、船头尖里都不会再看见湖水
    def xat(z,y): return max([abs(hull(z,q)[0][0]) for q in np.linspace(0,1,120) if hull(z,q)[0][1]<=y] or [0.])
    ys=[-.012+.27*abs(f)**1.4 for f in(-1,-.66,-.33,0,.33,.66,1)]; mz=np.linspace(-1.95,L/2-.03,16); MASK['m']=(np.array([[(f*max(0,xat(z,y)-.004)),y,z-.16*max(0,-z/(L/2))**2*(y+.3)] for z in mz for f,y in zip((-1,-.66,-.33,0,.33,.66,1),ys)]),[x for a in range(15) for c in range(6) for x in([a*7+c,a*7+c+1,a*7+c+7],[a*7+c+1,a*7+c+8,a*7+c+7])])   # 船舱里的「挡板」：只写深度，船歪了湖水也不会画进船里
    zz=np.linspace(-L/2,L/2,31); E=np.array([xat(z,-.050) for z in zz])+.006; zs=zz-.16*np.maximum(0,-zz/(L/2))**2*.25; m=len(zz); b.add(np.concatenate([np.stack([s*E,np.full(m,-.052),zs],1) for s in(-1,1)]),[0,1,0],np.concatenate([np.stack([np.linspace(20,980,m),np.full(m,3*128+q)],1) for q in(10,118)]),[.42,0,.5,0],[x for a in range(m-1) for x in([a,a+1,a+m],[a+1,a+m+1,a+m])],raw=True)
    for q,z in enumerate((-1.70,-1.52,-1.35)): x=min(xat(z-.115,.0),xat(z+.055,.0))-.012; plank(b,[-x,.020,z-.03],[x,.020,z-.03],.168,.040,4+q%2,.90,seg=2,warp=.002)   # 船头的小平台，灯柱立在上面
    for q,z in enumerate(np.linspace(-1.2,1.98,11)):   # 舱底板：高出外面的水面，一直铺到船壳
        w,h,k=sec(z); f=min(1.,max(0.,(-.045-k)/(h-k))); x=w*np.sin(np.arccos(max(0.,(1-f))**(1/.62)))**.62-.012; plank(b,[-x,-.045,z],[x,-.045,z],.306,.045,q%4,.62,seg=2,warp=.003)
    for z in(-1.25,1.02):   # 前后横座：两块拼板，圆棱
        w=min(xat(z-.21,.15),xat(z+.21,.15))-.006
        for dz in(-.108,.108): plank(b,[-w,.17,z+dz],[w,.17,z+dz],.205,.058,4+(dz>0),1.,seg=5,warp=.004)
        for x in(-w*.55,w*.55): pole(b,[[x,-.04,z],[x,.145,z]],.030,5,7,.7,(0,0))
    for x in(-.62,.62):
        s_=np.sign(x)   # 中间两个座位：顺着船帮的长凳，三条腿
        for dx,k,zz_ in((-.095,4,.56),(.095,5,.52)): plank(b,[s_*(.62+dx),.17,-zz_],[s_*(.62+dx),.17,zz_],.180,.058,k,1.,seg=4,warp=.003)
        for z in(-.42,0,.42): pole(b,[[s_*.60,-.04,z],[s_*.60,.145,z]],.027,5,7,.7,(0,0)); plank(b,[s_*.50,.130,z],[s_*.76,.130,z],.05,.030,5,.6,seg=1,warp=0.)
    for s_ in(-1,1):   # 铁桨架、挂在外面的绳垫
        ring(b,(s_*.99,.56,.70),(0,0,1),.050,.012,'iron',12,5); tube(b,[[s_*.97,.47,.70],[s_*.985,.52,.70]],.014,'iron',6)
        for z in(-.55,1.35): p,n=hull(z,s_*.80,-.055); q_,_=hull(z,s_*1.); cord(b,[q_+[0,.06,0],q_+[s_*.045,.02,0],p+[s_*.02,.09,0]],.012,5); puff(b,p+[s_*.015,-.03,0],.052,.125,.052,'rope',0,1.,2.4,8); [ring(b,p+[s_*.015,-.03+dy,0],(0,1,0),.053,.008,'brown',10,4) for dy in(-.05,.05)]
    # 船头：缆绳盘、铁环；后舱：木水桶
    coil(b,(.0,.0,-1.62) if False else (.02,-.02,-.72),.135,3,.016); ring(b,(0,.60,-L/2-.19),(1,0,0),.045,.010,'iron',12,5); c=np.array([.34,-.02,1.52])
    for k in range(11): a=k*2*np.pi/11; o=np.array([np.cos(a),0,np.sin(a)]); plank(b,c+o*.088,c+o*.112+[0,.21,0],.060,.014,4+k%2,.9,o,seg=1,warp=0.)
    for h_,rr in((.05,.103),(.16,.116)): ring(b,c+[0,h_,0],(0,1,0),rr,.007,'iron',16,4)
    lathe(b,[(0,.02),(.085,.02)],'dark',c,12,.4); a=np.linspace(0,np.pi,9); tube(b,np.stack([c[0]+np.cos(a)*.115,c[1]+.20+np.sin(a)*.10,np.full(9,c[2])],1),.006,'iron',5)
    if lan:
        pole(b,[[0,.50,-1.98],[.012,1.0,-2.03],[0,1.55,-2.10]],[.042,.038,.034],4,9,1.,(0,1)); pole(b,[[0,1.47,-2.07],[0,1.50,-2.26],[0,1.52,-2.46]],[.025,.023,.020],5,7); wrap(b,0,1.47,-2.09,.036,.010,2.3,False); wrap(b,0,.62,-1.995,.042,.012,2.4,False); tube(b,[[0,1.51,-2.40],[0,1.575-.02,-2.40]],.006,'iron',5); b.old(veg.lantern,[0,1.27-.09,-2.40],1.05); tube(b,[[0,1.51,-2.40],[0,1.50,-2.40]],.006,'iron',5)
    return b
def oar3():
    b=B(); A,E=np.array([-.62,.10,0]),np.array([1.05,-.40,0]); d=nz(E-A); t=np.linspace(0,1,8); pole(b,A+(E-A)*t[:,None],[.024,.027,.028,.027,.026,.024,.022,.021],4,8); pole(b,[A,A+d*.10,A+d*.20],[.020,.026,.022],5,8); [ring(b,A+d*q,d,.030,.007,'rope',10,4) for q in(.62,.65,.68)]
    up=nz(np.cross([0,0,1.],d)); n=9; P=[];N=[];U=[];C=[];I=[]   # 桨叶：中间一道脊，叶尖刷白
    for sg in(1,-1):
        o=len(P)
        for i in range(n):
            q=i/(n-1); w=.022+.066*ss(0,.42,q)*(1-.35*ss(.86,1.,q)**2); c=E-d*.10+d*.66*q
            for j,x in enumerate((-1,-.5,0,.5,1)): th=(.016*(1-abs(x))+.006)*(1-.5*q); P.append(c+up*th*sg+np.array([0,0,1.])*w*x); N.append(up*sg+np.array([0,0,1.])*x*.5); U.append((40+q*170,(7 if q>.62 else 4)*128+64+x*52)); C.append([1. if sg>0 else .7,0,.5,0])
        for i in range(n-1):
            for j in range(4): a=o+i*5+j; I+=[[a,a+1,a+5],[a+1,a+6,a+5]]
    b.add(P,N,U,C,I,raw=True); return b
# ---------------- 实验台 ----------------
def leg(b,x,z,h=.71,R=.052):   # 车出来的桌腿
    t=np.array([-.08,.04,.10,.16,.20,.40,.56,.60,.64,.71]); R_=np.array([.8,.95,1.15,.80,1.02,.92,.80,1.12,.95,1.1])*R; pole(b,np.stack([x*(1+.03*(1-t/h)),t*h/.71,z*(1+.05*(1-t/h))],1),R_,5,10,1.,(0,0),3.)
def book(b,o,yaw,s=1.,cover='jam'):
    c,sn=np.cos(yaw),np.sin(yaw); R=np.array([[c,0,sn],[0,1,0],[-sn,0,c]]); o=np.array(o,float)
    for d_ in(-1,1):
        surf(b,lambda u,v:np.stack([d_*u*.112,.010+.020*np.sin(np.pi*np.clip(u,0,1))**.8*(1-.3*u),(v-.5)*.165],-1)*s@R.T+o,8,2,'paper',lambda u,v,p:.72+.28*ss(0,.25,u)); surf(b,lambda u,v:np.stack([d_*u*.120,np.full(u.shape,.004),(v-.5)*.180],-1)*s@R.T+o,1,1,cover,.8); surf(b,lambda u,v:np.stack([np.full(u.shape,d_*.112),.002+u*.012,(v-.5)*.165],-1)*s@R.T+o,1,1,'lite',.7)
        for k in range(5): z_=-.058+k*.025; tube(b,(np.array([[d_*.024,.0300,z_],[d_*(.095-.02*(k%3==2)),.0262,z_]])*s@R.T)+o,.0018*s,'blue' if d_<0 else 'metal',3)
    a=np.linspace(0,2*np.pi,13); tube(b,(np.stack([.062+np.cos(a)*.020,np.full(13,.0305),.045+np.sin(a)*.012],1)*s@R.T)+o,.0018*s,'red',3)
def pencil(b,o,yaw,k='must'): d=np.array([np.cos(yaw),0,np.sin(yaw)]); o=np.array(o,float); tube(b,[o,o+d*.13],.0055,k,6); tube(b,[o+d*.13,o+d*.150],[.0055,.0012],'crumb',6); tube(b,[o-d*.012,o],.0058,'pink',6)
def basin(b_):
    b=B(); basin0(b); [B2.add(b_,p*[.88,1,.88],n,u,c,i-i.min()) for p,n,u,c,i in b.q]
def basin0(b):
    """铜水盆：锤出来的盆身、卷边、一圈铆钉、两只提环"""
    lathe(b,[(.33,.772),(.40,.776),(.50,.806),(.560,.862)],'brown',m=36,ao=lambda u,v,p:.45+.50*v); tube(b,np.stack([np.cos(np.linspace(0,2*np.pi,37))*.562,np.full(37,.864),np.sin(np.linspace(0,2*np.pi,37))*.562],1),.009,'copper',6,.8); lathe(b,[(.560,.862),(.585,.905),(.600,.945),(.606,.962)],'copper',m=36,ao=lambda u,v,p:.38+.62*v**.8+.09*np.sin(u*2*np.pi*18)*np.sin(v*14)); a=np.linspace(0,2*np.pi,37); tube(b,np.stack([np.cos(a)*.608,np.full(37,.972),np.sin(a)*.608],1),.0165,'copper',8); lathe(b,[(.598,.972),(.575,.955),(.555,.92)],'copper',m=36,ao=.70); lathe(b,[(0,.925),(.56,.925)],'dark',m=24,ao=.6); tube(b,np.stack([np.cos(a)*.405,np.full(37,.782),np.sin(a)*.405],1),.013,'copper',6,.8)
    for k in range(24): q=k*2*np.pi/24; puff(b,(np.cos(q)*.594,.925,np.sin(q)*.594),.011,.011,.011,'copper',0,1.,2.,2)
    for s_ in(-1,1):
        q=s_*.62+(np.pi if s_<0 else 0); q=.55 if s_>0 else .55+np.pi; o=np.array([np.cos(q)*.612,.905,np.sin(q)*.612]); tang=np.array([-np.sin(q),0,np.cos(q)]); out=np.array([np.cos(q),0,np.sin(q)]); puff(b,o,.020,.028,.020,'copper',0,1.,2.2,4); a2=np.linspace(0,2*np.pi,17); tube(b,o+out*.018+np.outer(np.sin(a2)*.040,tang)+np.outer(-.034+np.cos(a2)*.036,[0,1,0]),.0070,'copper',6)
def doll(b,o,k,s=1.):   # 小木人：船上四个座位的配重
    lathe(b,[(0,.0),(.020*s,.0),(.024*s,.012*s),(.021*s,.040*s),(.012*s,.058*s)],k,o,12); puff(b,np.array(o)+[0,.072*s,0],.0165*s,.0175*s,.0165*s,'crumb',0,1.,2.,6); lathe(b,[(.017*s,.074*s),(.0165*s,.084*s),(.010*s,.092*s),(0,.094*s)],k,o,10)
def face(b,o,yaw,s,k):
    d=np.array([np.sin(yaw),0,np.cos(yaw)]); e=np.array([np.cos(yaw),0,-np.sin(yaw)]); o=np.array(o,float)
    for q in(-1,1): puff(b,o+[0,.074*s,0]+d*.0150*s+e*q*.0062*s,.0021*s,.0030*s,.0021*s,'dark',yaw,1.,2.,3); puff(b,o+[0,.0675*s,0]+d*.0142*s+e*q*.0100*s,.0024*s,.0016*s,.0018*s,'pink',yaw,1.,2.,3)
    tube(b,[o+[0,(.0672-.0022*np.cos(t*1.2))*s,0]+d*.0163*s+e*np.sin(t)*.0045*s for t in np.linspace(-.9,.9,6)],.0007*s,'jam',3); ring(b,o+[0,.030*s,0],(0,1,0),.0222*s,.0030*s,k,14,4); ring(b,o+[0,.057*s,0],(0,1,0),.0125*s,.0035*s,k,12,4)
def table3():
    b=B(); RG.bit_generator.state=np.random.default_rng(9).bit_generator.state
    for k in range(4): z=(k-1.5)*.262; plank(b,[-.82,.742,z],[.82,.742+RG.normal(0,.002),z],.257,.056,4+k%2,1.,seg=4,warp=.003)
    for s_ in(-1,1): plank(b,[s_*.872,.742,-.535],[s_*.872,.742,.535],.100,.060,5,.95,seg=3,warp=.002); [nail(b,s_*.872,.774,z,1.1) for z in((-.39,-.13,.13,.39) if s_<0 else (-.10,.16))]
    for z in(-.40,.40): plank(b,[-.74,.655,z*1.06],[.74,.655,z*1.06],.10,.035,5,.72,(0,0,np.sign(z)),seg=3,warp=.002)
    for x in(-.76,.76): plank(b,[x*1.03,.655,-.38],[x*1.03,.655,.38],.10,.035,4,.70,(np.sign(x),0,0),seg=2,warp=.002); [leg(b,x,z) for z in(-.42,.42)]; pole(b,[[x*1.015,.20,-.42],[x*1.015,.20,.42]],.026,5,8,.85)
    pole(b,[[-.77,.20,0],[.77,.20,0]],.026,5,8,.85); basin(b)
    # 前左角：四个小木人和两颗小石子；右后：翻开的笔记本；右前：搭在桌边的布；后左：玻璃瓶里一截蜡烛
    for (x,z,k) in((-.79,.36,'red'),(-.72,.435,'blue'),(-.63,.465,'must'),(-.83,.27,'teal')): doll(b,(x,.771,z),k,1.45); face(b,(x,.771,z),-.55,1.45,{'red':'lite','blue':'must','must':'jam','teal':'lite'}[k])
    puff(b,(-.80,.785,.475),.026,.017,.021,'metal',.4,.9,2.2,6); puff(b,(-.862,.782,.445),.018,.012,.016,'rind' if False else 'metal',1.2,.75,2.2,6)
    book(b,(.755,.772,-.395),-1.32+np.pi/2,1.0); pencil(b,(.70,.779,-.245),.35)
    f=lambda u,v:np.stack([.66+u*.21+.006*np.sin(v*9),np.where(v<.45,.778+.004*np.sin(u*17+v*8),.778-(v-.45)*.36)+0*u,.36+np.minimum(v,.45)*.42+np.where(v>.45,.016+.020*np.sin(u*13)*(v-.45)*1.6,0)],-1); surf(b,f,12,12,(516,4,1020,508),lambda u,v,p:.92-.10*np.cos(u*13)*(v>.45))
    c=(-.80,.772,-.43); lathe(b,[(0,.0),(.040,.0),(.046,.010),(.046,.085),(.032,.105),(.034,.118)],'glass',c,16,glow=.98,ao=.34); tube(b,[[c[0],.775,c[2]],[c[0],.832,c[2]]],.017,'lite',8); puff(b,(c[0],.856,c[2]),.008,.020,.008,'glass',0,1.1,2.,5); lathe(b,[(.036,.114),(.036,.124),(.030,.124)],'iron',c,14); return b
def mirror(b,c,R_,tl,k):
    """带木架的圆镜：底座、两根立柱、铜框，镜面映着一点灯光"""
    yaw=-.35+k*.25; n0=np.array([np.sin(yaw),0,np.cos(yaw)]); e=np.array([np.cos(yaw),0,-np.sin(yaw)]); n=nz(n0*np.cos(tl)+[0,np.sin(tl),0]); g=np.cross(n,e); g=g if g[1]>0 else -g; a=np.linspace(0,2*np.pi,25); f0=np.array([c[0],.772,c[2]]); w=R_+.024
    plank(b,f0+[0,.012,0]-e*(R_+.045),f0+[0,.012,0]+e*(R_+.045),.095,.024,5,.85,seg=1,warp=0.)
    for q in(-1,1): pole(b,[f0+e*q*w+[0,.02,0],(f0+c)/2+e*q*(w+.002),c+e*q*w+[0,.018,0]],[.011,.008,.0095],4,7); puff(b,c+e*q*w+[0,.026,0],.012,.012,.012,'copper',0,1.,2.,4); tube(b,[c+e*q*(R_-.004),c+e*q*(w+.002)],.006,'copper',6)
    circ=lambda q:c+n*.005+R_*q*(np.cos(a)[:,None]*e+np.sin(a)[:,None]*g)
    for q0,q1,cc,a0,a1 in((0,.52,'blue',.86,.95),(.52,.97,'blue',.95,.62)): w_=np.clip(np.concatenate([a0+.12*np.sin(a+2.4),a1+.30*np.sin(a+2.4)]),.2,1); b.add(np.concatenate([circ(q0),circ(q1)]),n,np.tile(SW[cc],(50,1)),np.stack([w_,w_*0,w_*0+.5,w_*0],1),[x for j in range(24) for x in([j,j+1,25+j],[j+1,26+j,25+j])])
    tube(b,[c+n*.0065+R_*(-.62*e+.30*g),c+n*.0065+R_*(-.18*e+.70*g)],.030*R_,'glass',5); tube(b,[c+n*.0065+R_*(-.50*e+.10*g),c+n*.0065+R_*(.08*e+.62*g)],.013*R_,'lite',4)
    tube(b,circ(1.)-n*.005,.0115,'copper',8); P=c-n*.006; b.add(np.concatenate([[P],P+R_*.98*(np.cos(a)[:,None]*e+np.sin(a)[:,None]*g)]),-n,np.tile(SW['brown'],(26,1)),[.7,0,.5,0],[[0,1+j,2+j] for j in range(24)])
def pack(b,o,yaw):
    """小背包：鼓鼓的包身、翻盖、前袋、两根皮带和扣子、背带、顶上卷着的垫子"""
    c,s=np.cos(yaw),np.sin(yaw); R=np.array([[c,0,s],[0,1,0],[-s,0,c]]); o=np.array(o,float); w=lambda *v:R@np.array(v,float)+o; X=R@np.array([1.,0,0]); Q=C2['QUI']
    puff(b,w(0,.215,0),.185,.215,.125,'green',yaw,.92,2.5,16); puff(b,w(0,.130,.108),.130,.092,.060,'green',yaw,1.,2.5,12); puff(b,w(0,.335,.012),.194,.105,.142,'rind',yaw,1.,2.5,16); puff(b,w(0,.212,.128),.134,.030,.045,'rind',yaw,1.,2.6,10)
    for q in(-1,1):
        tube(b,[w(q*.085,.425,.06),w(q*.088,.375,.137),w(q*.088,.30,.158),w(q*.088,.235,.160)],.0100,'brown',6); ring(b,w(q*.088,.262,.166),R@np.array([0,0,1.]),.017,.0040,'copper',10,4); puff(b,w(q*.192,.150,.01),.045,.085,.070,'green',yaw,.92,2.4,8); tube(b,[w(q*(.11+.02*np.sin(x)),.40-.33*x/np.pi,-.115-.075*np.sin(x)) for x in np.linspace(0,np.pi,9)],.014,'brown',6)
        ring(b,w(q*.09,.468,-.01),X,.060,.0075,'brown',16,4); [ring(b,w(q*.166,.468,-.01),X,r_,.006,'lite',12,4) for r_ in(.018,.038)]
    puff(b,w(0,.165,.165),.018,.012,.006,'copper',yaw,1.,2.4,5); tube(b,[w(-.165,.468,-.01),w(.165,.468,-.01)],.058,Q,16,.95)
def bench3():
    b=B(); RG.bit_generator.state=np.random.default_rng(10).bit_generator.state
    for k in range(3): z=(k-1)*.283; plank(b,[-2.42,.742,z],[2.42,.742,z],.278,.056,4+k%2,1.,seg=9,warp=.004,L=5.2,u0=0)
    for s_ in(-1,1): plank(b,[s_*2.455,.742,-.432],[s_*2.455,.742,.432],.095,.060,5,.95,seg=3,warp=.002)
    for z in(-.34,.34): plank(b,[-2.3,.655,z*1.05],[2.3,.655,z*1.05],.10,.034,5,.70,(0,0,np.sign(z)),seg=6,warp=.002,L=5.2,u0=0)
    for x in(-2.2,0,2.2): [leg(b,x,z,.71,.054) for z in(-.34,.34)]; pole(b,[[x,.215,-.34],[x,.215,.34]],.028,5,8,.85)
    for k in(-1,0,1): plank(b,[-2.25,.235,k*.18],[2.25,.235,k*.18],.165,.030,k+2,.60,seg=6,warp=.004,L=5.2,u0=0)   # 下层搁板
    # 台面前沿：嵌一条黄铜尺，三个站位各一颗圆铆钉、一圈红漆；木牌的插槽
    y=.772; f=lambda u,v:np.stack([-2.02+u*3.95,np.full(u.shape,y+.003),.335+v*.055],-1); plank(b,[-2.03,y+.004,.3625],[1.94,y+.004,.3625],.066,.018,5,.75,seg=4,warp=0.); f=lambda u,v:np.stack([-2.02+u*3.95,np.full(u.shape,y+.0145),.336+v*.053],-1); surf(b,f,2,1,'must',.9); [tube(b,[[-2.02,y+.0145,z_],[1.93,y+.0145,z_]],.0030,'bread',4) for z_ in(.336,.389)]
    for k in range(40): x=-2.0+k*.1; h_=.044 if k%5==0 else .020; tube(b,[[x,y+.0155,.338],[x,y+.0155,.338+h_]],.0026 if k%5==0 else .0016,'dark',3)
    for i,x in enumerate((-1.1,.3,1.7)): puff(b,(x,y+.016,.363),.024,.007,.024,'red',0,1.,2.,6); puff(b,(x,y+.021,.363),.011,.006,.011,'lite',0,1.,2.,4); [plank(b,[x+dx,y+.013,-.27],[x+dx,y+.013,.27],.022,.030,4,.95,seg=1,warp=0.) for dx in(-.042,.042)]
    # 左头：灯的底座；几面备用的镜子；右头：笔记本、铅笔、布；下层：木箱、卷起来的图纸、灯油壶
    for w_,yy,hh_ in((.34,.014,.028),(.27,.039,.024)): plank(b,[-2.0-w_/2,y+yy,0],[-2.0+w_/2,y+yy,0],w_,hh_,5,.85,seg=1,warp=0.)   # 灯座：两层方木
    [nail(b,-2.0+a_*.145,y+.029,c_*.145,1.1) for a_ in(-1,1) for c_ in(-1,1)]
    for k,(R_,tl) in enumerate(((.105,.20),(.080,.30))): mirror(b,np.array([-1.66+k*.27,y+R_*np.cos(tl)+.050,-.23+k*.06]),R_,tl,k)
    book(b,(2.20,y,.05),.25,1.25,'teal'); pencil(b,(2.02,y+.007,.20),1.2,'red'); pencil(b,(2.33,y+.007,-.24),.4,'teal')
    c=(2.33,y,-.30); lathe(b,[(0,.0),(.034,.0),(.037,.010),(.037,.085),(.034,.085),(.032,.02)],'blue',c,14); [tube(b,[[c[0],y+.02,c[2]],[c[0]+dx,y+.15,c[2]+dz]],.0055,k,5) for dx,dz,k in((.03,.01,'must'),(-.02,.025,'red'),(.0,-.03,'peg'))]
    c=np.array([-1.35,.25,0.])   # 木箱
    for h_ in(.045,.125,.205): [plank(b,c+[-.24,h_,z],c+[.24,h_,z],.070,.018,2,.72,(0,0,np.sign(z)),seg=1,warp=0.) for z in(-.16,.16)]; [plank(b,c+[x,h_,-.16],c+[x,h_,.16],.070,.018,1,.66,(np.sign(x),0,0),seg=1,warp=0.) for x in(-.24,.24)]
    for i,(x,z,k) in enumerate(((-.12,-.05,'copper'),(.05,.05,'teal'),(.14,-.05,'copper'))): lathe(b,[(0,.20),(.05,.21),(.075,.25),(.078,.262)],k,c+[x,0,z],14,.8)
    for k,(z,dy) in enumerate(((-.10,0),(.0,0),(-.05,.075))): q=np.array([[.62,.295+dy,z],[1.18,.295+dy,z+.03]]); tube(b,q,.042,'paper',12,.72); [ring(b,q[0]+(q[1]-q[0])*s_,(1,0,.05),.043,.006,('jam','teal','must')[k],12,4) for s_ in(.3,.7)]
    c=(-.55,.25,.02); lathe(b,[(0,.0),(.095,.0),(.105,.02),(.105,.13),(.075,.165),(.030,.19),(.026,.225)],'copper',c,20,.7); tube(b,[[c[0]+.09,.33,c[2]],[c[0]+.17,.42,c[2]],[c[0]+.21,.445,c[2]]],[.018,.012,.009],'copper',7,.8); a=np.linspace(0,np.pi,9); tube(b,np.stack([c[0]-.10-np.sin(a)*.05,.31+a/np.pi*.13,np.full(9,c[2])],1),.009,'iron',6)
    return b
def board3():
    """星星木牌：三块竖拼的漆板加边框；牌面朝 -x；原点在牌底"""
    b=B()
    for k in(-1,0,1): plank(b,[0,.045,k*.148],[0,.525,k*.148],.146,.022,6,1.,(-1,0,0),seg=2,warp=.001,u0=200+k*180)
    for z in(-.243,.243): plank(b,[-.004,.0,z],[-.004,.560,z],.040,.040,5,1.,(-1,0,0),seg=2,warp=.001)
    for y in(.030,.545): plank(b,[-.004,y,-.243],[-.004,y,.243],.040,.038,5,1.,(-1,0,0),seg=2,warp=.001)
    for y in(.030,.545): [puff(b,(-.028,y,z),.005,.010,.010,'copper',0,1.,2.,3) for z in(-.243,.243)]
    pole(b,[[.0,-.004,-.25],[.0,-.004,.25]],.024,4,7); return b
# ---------------- 帐篷：借第二章的，布换成砖红条；里面亮着一盏小灯，布透出一点暖光 ----------------
def tent3():
    t=C2['TENT']; b=B(); pp,uu=t['p'].astype(float),t['u'].astype(float)/65535*1024; F=t['i'].reshape(-1,3); hem=((np.abs(uu-SW['orange']).max(1)<2)|(np.abs(uu-SW['lite']).max(1)<2))&(pp[:,2]>1.44)&(pp[:,2]<1.68)&(pp[:,1]>.12); t=dict(t,i=F[~hem[F].any(1)].reshape(-1))   # 门边的扇形花边从门帘后面露出来，这里不要
    lin=(uu[:,0]>770)&(uu[:,1]>514)&(uu[:,1]<766)&(np.abs(pp[:,0])<.32)&(pp[:,1]>1.45)&(np.abs(pp[:,2])<1.49); t['p']=t['p'].copy(); t['p'][lin,1]-=.085   # 里衬在屋脊下面，不从外面露出亮边
    p,u,c=t['p'].astype(float),t['u'].astype(float)/65535*1024,t['c'].astype(float)/255; can=(u[:,0]>770)&(u[:,1]>514)&(u[:,1]<766); ins=can&(np.abs(p[:,0])<1.24)&(p[:,2]<1.46); d=np.sqrt((p[:,0]/1.3)**2+((p[:,1]-1.15)/1.2)**2+((p[:,2]-.2)/2.1)**2); c=c.copy(); c[ins,2]=.96; c[ins,0]=np.clip(.62*np.exp(-(d[ins]/.95)**2)+.17,0,1)*np.clip(c[ins,0]*1.5,.6,1); b.add(p,t['n'][:,:3]/127.,u,c,t['i'])
    pack(b,(.64,.045,1.08),-.30)
    o=np.array([0,1.42,.15]); tube(b,[[0,1.95,.15],o+[0,.15,0]],.006,'rope',5); lathe(b,[(0,-.085),(.060,-.085),(.066,-.070)],'dark',o,14); lathe(b,[(.048,-.068),(.060,-.02),(.056,.04),(.040,.070)],'glass',o,14,glow=1.); lathe(b,[(.066,.066),(.058,.088),(.020,.130),(0,.135)],'dark',o,14)
    ring(b,o+[0,.142,0],(1,0,0),.018,.004,'dark',10,4)
    # 门口：两双小雨靴、一只水壶
    for x,z,k,yw in((-.075,1.20,'must',.25),(.055,1.24,'must',-.05)):
        for q in range(1): R=np.array([[np.cos(yw),0,np.sin(yw)],[0,1,0],[-np.sin(yw),0,np.cos(yw)]]); lathe(b,[(0,.0),(.042,.0),(.044,.03),(.040,.09),(.045,.17),(.040,.172),(.034,.12)],k,(x,.04,z),14); puff(b,np.array([x,.072,z])+R@[0,0,.055],.042,.036,.070,k,yw,.95,2.4,8); puff(b,np.array([x,.046,z])+R@[0,0,.045],.047,.012,.088,'brown',yw,.8,2.6,6)
    return b
def main():
    M=heropack.read(D+'models.wasm'); o={}
    for i,(n,f) in enumerate(dict(n_pierB=pierB,n_pierR=pierR,n_plat=plat,n_plankL=plankL,n_boat3=boat3,n_oar3=oar3,n_table3=table3,n_bench3=bench3,n_board3=board3,n_tent=tent3).items()): RG.bit_generator.state=np.random.default_rng(100+i).bit_generator.state; m=f().out(); M[n]=m; M.update({'n_mask3':(lambda q:dict(p=q[0].astype('<f4'),n=np.tile(np.array([[0,127,0,0]],'i1'),(len(q[0]),1)),u=np.zeros((len(q[0]),2),'<u2'),c=np.full((len(q[0]),4),255,'u1'),i=np.array(q[1]).reshape(-1).astype('<u2')))(MASK['m'])} if n=='n_boat3' else {}); o[n]=len(m['i'])//3
    # 顶点索引要两维以外的检查交给 heropack
    heropack.write(D+'models.wasm',M); print('重做的道具（面数）',o,'贴图',os.path.getsize(D+'props3.webp')//1024,'KB')
    P=try_ch1.rd(open(D+'place.wasm','rb').read()); n=0; cx,cz,yw=-7.9,42.4,1.1; co,si=np.cos(yw),np.sin(yw)
    for k in list(P):   # 帐篷里不长草
        if not k.startswith(('grass','fl','weed','clov','litt','fern','lup','sedg','mead')): continue
        q=try_ch1.xyz(P[k]); X,Z=q[:,0]-cx,q[:,2]-cz; m=(np.abs(X*co-Z*si)<1.50)&(X*si+Z*co>-1.86)&(X*si+Z*co<1.95); n+=int(m.sum()); P[k]=P[k][~m]
    try_ch1.wr(D+'place.wasm',P); print('帐篷里拿掉的草',n)
if __name__=='__main__': main()
