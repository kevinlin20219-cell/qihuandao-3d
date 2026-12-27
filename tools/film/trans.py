"""五处转场（12-28）：都用画面里本来就有的边界来换场——水珠的边、水面线、灯塔的光、花瓣、镜头下摇。cut.py 调用。
每个函数收两张 BGR uint8（旧场景、新场景）和帧号，返回 BGR uint8"""
import cv2, numpy as np
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,np.float32)-a)/(b-a),0,1)); _c={}
def grid(h,w):
    if ('g',h,w) not in _c: Y,X=np.mgrid[0:h,0:w].astype(np.float32); _c['g',h,w]=(X/w,Y/h)
    return _c['g',h,w]
def noise(seed=3,n=1024,base=4,oct_=6,g=.55):
    if ('n',seed,base,oct_) not in _c:
        r=np.random.default_rng(seed); q=np.zeros((n,n),np.float32)
        for o in range(oct_): m=base*2**o; a=np.pad(r.random((m,m)).astype(np.float32),2,mode='wrap'); u=cv2.resize(a,None,fx=n/m,fy=n/m,interpolation=cv2.INTER_CUBIC); e=int(2*n/m); q+=u[e:e+n,e:e+n]*g**o
        q=(np.argsort(np.argsort(q.ravel())).reshape(n,n)/(n*n)).astype(np.float32); _c['n',seed,base,oct_]=np.pad(q,(0,1),mode='wrap')
    return _c['n',seed,base,oct_]
def samp(q,x,y): return cv2.remap(q,((x%1.)*1024).astype(np.float32),((y%1.)*1024).astype(np.float32),cv2.INTER_LINEAR)
F=lambda a:a.astype(np.float32); U=lambda a:np.clip(a,0,255).astype(np.uint8)
scr=lambda a,b:255-(255-a)*(255-np.clip(b,0,255))/255
# 1 露珠 → 河面（78–96 帧）
RT=((74,.120),(76,.140),(78,.170),(80,.203),(82,.250),(84,.320),(86,.390),(88,.448)) # 露珠半径（占画宽），量出来的；圆心在画高 .47 处
def drop_src(f): # 半径一直匀速放大，不在 3.75 秒刹住
    R=.172*np.exp((f-78)/18*np.log(.66/.172)); fs,rs=zip(*RT); src=float(np.interp(R,rs,fs)); return R,int(round(min(86,src)))
def drop(leaf,river,f):
    h,w=leaf.shape[:2]; R,src=drop_src(f); fs,rs=zip(*RT); r0=float(np.interp(src,fs,rs)); s=R/r0; X,Y=grid(h,w); a=leaf
    if s>1.001: a=cv2.remap(leaf,(((X-.5)/s+.5)*w).astype(np.float32),(((Y-.47)/s+.47)*h).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    dx=(X-.5); dy=(Y-.47)*h/w; r=np.sqrt(dx*dx+dy*dy)/R; q=float(ss(.24,.60,R)); m=(1-q)*(.5/R)*(.62+.42*r*r)+q; b=cv2.remap(river,((dx*m+.5)*w).astype(np.float32),((dy*m*w/h+.47)*h).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    al=(1-ss(.80,.975,r))*float(ss(78.5,87,f)); lum=F(a).max(-1); hl=ss(205,250,lum)*(r<1)*(1-q); al=(al*(1-.8*hl))[...,None]; rim=np.exp(-((r-.97)/.03)**2)[...,None]*26*(1-q); return U(F(a)*(1-al)+F(b)*al+rim)
# 2 瀑布 → 水下（246–251 帧）：水面从下往上漫过镜头
def dive(river,uw,f):
    h,w=river.shape[:2]; X,Y=grid(h,w); k=(f-245.)/6.5; y0=1.16-1.42*k**1.15; n=samp(noise(5),X*.55+.13*f,X*0+.21*f); n2=samp(noise(6,base=8),X*1.1+.2*f,Y*.8+.35*f); d=Y-(y0+.16*(n-.5)+.10*(n2-.5)-.10*np.cos((X-.5)*3.)+.06); m=ss(-.015,.035,d)[...,None]; wd=.050+.05*n2; foam=(np.exp(-(np.clip(d,0,9)/(wd*2.2))**1.4)*(d>0)+np.exp(-(d/wd)**2)*(d<=0)); foam=foam*(.45+.75*samp(noise(7,base=16),X*1.6+.1*f,Y*1.4+.5*f)); foam=np.clip(foam,0,1)[...,None]
    j=(.010*np.exp(-np.clip(d,0,9)/.12)*np.sin(X*60+f)).astype(np.float32); b=cv2.remap(uw,((X+j)*w).astype(np.float32),((Y+j)*h).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); o=F(river)*(1-m)+F(b)*m; return U(o*(1-foam*.92)+np.array((252,248,240),np.float32)*foam*.92)
# 3 水下 → 星夜（263–270 帧）：水面线从上往下划过镜头
def dusk(uw,f):
    """254–265 帧：水里的日光慢慢沉成月光，金叶不变色"""
    k=float(ss(253,264.5,f))
    if k<=0: return uw
    a=F(uw); wm=cv2.GaussianBlur(ss(-30,60,a[...,2]-a[...,0]*.86),(0,0),16)[...,None]; l=a.mean(-1,keepdims=True)/255; g=np.array((.70,.44,.26),np.float32)*(.62+.62*l); return U(a*(1-k)+k*(a*g*(1-wm)+a*np.array((.56,.84,1.04),np.float32)*wm))
def rise(uw,night,f):
    uw=dusk(uw,f)
    h,w=uw.shape[:2]; X,Y=grid(h,w); k=(f-262.)/8.; y0=-.14+1.42*float(ss(-.15,1.28,k)); n=samp(noise(5),X*.40+.05*f,X*0+.09*f); L=y0+.050*np.sin(X*5.2+f*.55)+.022*np.sin(X*13.+f*.9+1.)+.07*(n-.5)+.05*(X-.5); d=Y-L   # d<0 在水面以上
    m=ss(-.004,.006,d)[...,None]; e=np.exp(-np.clip(d,0,9)/.10); b=cv2.remap(uw,((X+.018*e*np.sin(Y*70+f))*w).astype(np.float32),((Y+.10*e)*h).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    g=float(np.exp(-(f-263.)*.16)); wob=(.010*g*np.exp(np.clip(d,-9,0)/.35)*np.sin(X*34+Y*9+f*.7)).astype(np.float32); a=cv2.remap(night,((X+wob)*w).astype(np.float32),((Y+wob*1.6)*h).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    o=F(a)*(1-m)+F(b)*(1-.35*e[...,None])*m; ln=(np.exp(-(d/.0055)**2)*1.0+np.exp(-((d-.022)/.016)**2)*.42+np.exp(-(np.clip(-d,0,9)/.05))*(d<0)*.16)*(.55+.6*samp(noise(6,base=8),X*1.3+.1*f,X*0+.3)); return U(scr(o,ln[...,None]*np.array((255,246,214),np.float32)))
# 4 灯塔 → 温室（313–324 帧）：光柱扫过去，扫过的地方就是温室
GLASS=None
def beam(night,green,f):
    h,w=night.shape[:2]; X,Y=grid(h,w); k=(f-312.5)/11.; x0=1.30-1.72*float(ss(-.12,1.10,k)); d=X+.20*(Y-.5)-x0; wd=.055+.035*(1-Y); m=ss(-.03,.05,d)[...,None]; pk=float(np.sin(np.pi*np.clip(k,.02,.98))**.5)
    core=np.exp(-(d/wd)**2); halo=np.exp(-np.where(d<0,(d/.17)**2,(d/.30)**2)); dust=.86+.28*samp(noise(8,base=6),X*.8-.06*f,Y*1.5); L=(core*1.0+halo*.50)*dust*pk; gn=F(green)
    if GLASS is not None: # 光柱扫过的地方先映出玻璃顶和枝叶，再落到泥土上
        z=1.10-.05*k; gl=cv2.warpAffine(F(GLASS),np.float32([[z,0,w*(1-z)/2],[0,z,h*(1-z)*.3]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); gl=cv2.GaussianBlur(gl,(0,0),1+w/520*float(ss(.35,1.35,k))); q=(1-ss(.10,.62,d))*float(1-ss(.72,1.55,k))*.92; q=(q*(1-ss(.62,.98,Y)))[...,None]; gn=gn*(1-q)+gl*q
    o=F(night)*(1-m)+gn*(1+.55*np.exp(-np.clip(d,0,9)/.28)[...,None]*pk)*m; return U(scr(o,L[...,None]*np.array((196,232,255),np.float32)))
# 5 花 → 樱花（376–385 帧）：穿过一圈圈花瓣，花瓣从镜头两边掠过
def petal_sprites(N=6,S=384):
    """几片花瓣贴图（预乘 BGR＋不透明度）：尖朝上，有弧面明暗、细脉、卷边"""
    if 'pet' in _c: return _c['pet']
    out=[]; Y,X=np.mgrid[0:S,0:S].astype(np.float32); x=(X/S-.5)*2; y=1-Y/S # y：0 根 1 尖
    for i in range(N):
        r=np.random.default_rng(40+i); a,b=r.uniform(-.10,.10,2); xc=x-a*np.sin(y*3.1)-b*y*y*.6; yy=np.clip((y-.03)/.94,0,1); wd=.80*np.clip(np.sin(np.pi*yy**.80),0,1)**.62*(1+.05*np.sin(yy*17+i)+.04*np.sin(yy*31+i*2)); nt=.05*np.exp(-(xc/.10)**2)*(1 if i%2 else .3); e=xc/np.maximum(wd,1e-3); al=(1-ss(.955,1.0,np.abs(e)))*(1-ss(.955-nt,.975-nt,y))*ss(.03,.05,y)
        ve=samp(noise(12,base=16),e*.55+i*.17,yy*.045+i*.3); ve2=samp(noise(9,base=4),e*.3+i*.2,yy*.4); cup=np.clip(1-.62*np.abs(e+r.uniform(-.25,.25))**1.7,0,1); lit=.42+.44*cup+.16*yy+.10*(ve-.5)+.24*(ve2-.5); rim=np.exp(-((np.abs(e)-.95)/.05)**2)*.16+np.exp(-((y-.95+nt)/.035)**2)*.18*(np.abs(e)<1); lit=np.clip(lit+rim,0,1.15)
        out.append((lit.astype(np.float32),al.astype(np.float32),yy.astype(np.float32)))
    _c['pet']=out; return out
def petals(green,cherry,f):
    """一圈圈花瓣从花心往外翻开；瓣尖朝里，最里一圈的缝里露出樱花林"""
    h,w=green.shape[:2]; hh,ww=h//2,w//2; sp=petal_sprites(); S=sp[0][0].shape[0]; X,Y=grid(hh,ww); dx=(X-.5)*w/h; dy=Y-.5; r=np.sqrt(dx*dx+dy*dy); NR=6; o=cv2.resize(F(green),(ww,hh),interpolation=cv2.INTER_AREA); bg=cv2.resize(F(cherry),(ww,hh),interpolation=cv2.INTER_AREA); hole=np.zeros((hh,ww),np.float32); cov=np.zeros((hh,ww),np.float32); lay=np.zeros((hh,ww,3),np.float32); SUB=5 if f<380 else 10
    gr=lambda t:.022*np.exp(np.clip(t,-9,20)*.56)
    ti=f-376.-(NR-1)*.42; Ri=gr(ti) if ti>0 else 0. # 最里一圈的口子
    if Ri>0: hole=1-ss(Ri*1.9,Ri*2.6,r) # 口子里先铺樱花林，花瓣再压在上面
    g_=cv2.resize(F(green),(ww,hh),interpolation=cv2.INTER_AREA); stm=cv2.GaussianBlur(ss(18,60,g_[...,1]-g_[...,0])*float(1-ss(378.4,380.6,f)),(0,0),1.5); kb=float(ss(376.5,380,f)); u0=cv2.GaussianBlur(np.dstack([(1-ss(gr(f-376.)*2.2,gr(f-376.)*3.6,r))*(1-stm)]*3),(0,0),3)*kb; rose=np.array((74,52,142),np.float32)*(.8+.5*samp(noise(9,base=4),X*.7,Y*.7+f*.02))[...,None]; dkm=(1-ss(14,95,cv2.GaussianBlur(o,(0,0),3).max(-1)))[...,None]*kb; u0=1-(1-u0)*(1-dkm); o=o*(1-u0)+rose*u0 # 花瓣后面、花蕊后面的黑都换成花心的暗玫红
    lay=bg*hole[...,None]; cov=hole.copy()
    for j in range(NR-1,-1,-1): # 从最里（最远）画到最外（最近）
        t0=f-376.-j*.42; q=np.random.default_rng(70+j); n=7+j%2; c1=np.array((136,116,212),np.float32)*(1-j/(NR-1))+np.array((206,194,244),np.float32)*(j/(NR-1)); c0=np.array((70,46,140),np.float32)*(1-j/(NR-1))+np.array((142,112,208),np.float32)*(j/(NR-1))
        if gr(t0)<.02 and t0<=0: continue
        for p in q.permutation(n):
            an=(p+q.uniform(-.24,.24))*6.2832/n+j*.9; k=int(q.integers(len(sp))); lj=q.uniform(.85,1.18); wj=q.uniform(.95,1.25); tw=q.uniform(-.22,.22); br=q.uniform(.80,1.12); lit,al,yy=sp[k]; aa=np.zeros((hh,ww),np.float32); cc=np.zeros((hh,ww,3),np.float32); src=np.dstack([lit*al,al,yy*al]); R1=0
            for b in range(SUB):
                R=gr(t0+.42*b/(SUB-1))*lj
                L=R*1.75*hh; W=R*1.55*wj*hh; ca,sa=np.cos(an+tw*.0),np.sin(an+tw*.0); ex=np.array((ca,sa)); ey=np.array((-sa,ca)); ct,st=np.cos(tw),np.sin(tw); ax=ex*ct+ey*st; ay=-ex*st+ey*ct; tip=np.array((ww/2,hh/2))+ex*R*hh*.92 # 瓣尖在口子边上，根在外
                # 贴图坐标 → 画面：u 横向，v 从尖(0)到根(S)
                M=np.float32([[ay[0]*W/S,ax[0]*L/S,tip[0]-ay[0]*W/2],[ay[1]*W/S,ax[1]*L/S,tip[1]-ay[1]*W/2]]); z=cv2.warpAffine(src,M,(ww,hh),flags=cv2.INTER_AREA if W<S else cv2.INTER_LINEAR); li=z[...,0]; al_=z[...,1]; yy_=z[...,2]; aa+=al_/SUB; mix=np.clip(li*br,0,1.2)[...,None]; cc+=(c0*(al_[...,None]-np.minimum(mix,al_[...,None]))+c1*mix+np.array((34,34,30),np.float32)*(np.clip(yy_-.80*al_,0,1)*4*al_)[...,None]*(.25+.35*j/(NR-1)))/SUB; R1=R
            bl=max(.6,(R1*hh)*(.012+.006*(NR-1-j))); aa=cv2.GaussianBlur(aa,(0,0),bl); cc=cv2.GaussianBlur(cc,(0,0),bl)
            sd=cv2.GaussianBlur(aa,(0,0),max(1,R1*hh*.10)) if R1*hh<400 else aa; m_=(1-.34*np.clip(sd,0,1)*(cov>.02))[...,None]; lay=lay*m_*(1-aa[...,None])+cc; cov=cov+aa*(1-cov)
    dim=.55+.45*float(ss(376,380.5,f)); lay=lay*((1-stm)*dim)[...,None]; cov=cov*(1-stm) # 花蕊还在前面，花瓣从缝里先露出来
    up=lambda q:cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC); cov=np.clip(up(cov),0,1)[...,None]; o=up(o)*(1-cov)+up(lay)
    if Ri>0: hm=up(hole*0+(1-ss(Ri*.62,Ri*.9,r)))[...,None]; o=o*(1-hm)+F(cherry)*hm if Ri>.5 else o
    return U(o)
# 6 花瓣 → 雪（427–437 帧）：镜头从仰望往下摇，雪林从下面升上来；飞着的花瓣接着当雪花
def below(im,vp=(.49,.06),z=2.25,hh=1.35):
    """把画面往下接长：接的那截是同一张图以灭点为中心放大，花瓣的飞行方向不变，只是更近更大"""
    h,w=im.shape[:2]; H=int(h*(1+hh)); Y,X=np.mgrid[0:H,0:w].astype(np.float32); big=cv2.remap(im,(vp[0]*w+(X-vp[0]*w)/z).astype(np.float32),(vp[1]*h+(Y-vp[1]*h)/z).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); m=ss(h*.80,h*.985,Y)[...,None]; o=F(big); o[:h]=F(im)*(1-m[:h])+o[:h]*m[:h]; return o
def tilt(cherry,snow,f):
    h,w=cherry.shape[:2]; k=(f-426.5)/10.5; s=float(ss(0,1,k)); s1=float(ss(0,1,(f+.45-426.5)/10.5)); D=1.02
    def sh(im,o0,o1,n=9,bd=cv2.BORDER_REPLICATE):
        a=np.zeros(im.shape,np.float32)
        for i in range(n): o=o0+(o1-o0)*i/(n-1); a+=cv2.warpAffine(im,np.float32([[1,0,0],[0,1,o*h]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=bd)
        return a/n
    ex=below(cherry); a=np.zeros(cherry.shape,np.float32)
    for i in range(9): a+=cv2.warpAffine(ex,np.float32([[1,0,0],[0,1,(-s*D+(s-s1)*D*i/8)*h]]),(w,h),flags=cv2.INTER_LINEAR)/9
    b=sh(snow,(1-s)*D,(1-s1)*D); X,Y=grid(h,w); y0=(1-s)*D; m=ss(-.04,.30,Y-y0)[...,None]; o=a*(1-m)+b*m; return U(flakes(o,cherry,.9*(1-.3*s),-s*D*.25))
def flakes(o,cherry,k,dy=0.):
    """把花瓣（已经白了）里的小亮片单独挑出来，叠在雪林上"""
    h,w=cherry.shape[:2]; e=below(cherry)[:int(h*(1.02-dy))]; g=e.min(-1); hp=np.clip(g-cv2.GaussianBlur(g,(0,0),w/110)-26,0,255)*1.7; hp=cv2.warpAffine(hp,np.float32([[1,0,0],[0,1,dy*h]]),(w,h),borderMode=cv2.BORDER_CONSTANT); return scr(F(o),hp[...,None]*np.array((1.,.98,.95),np.float32)*k)
