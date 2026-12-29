"""转场（12-28）：都用画面里本来就有的边界来换场——水珠的边、水面线、灯塔的光、花瓣、镜头下摇。cut.py 调用。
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
def leafspr(S=420):
    """金叶贴图：叶形、主脉侧脉、边上亮（预乘 RGB＋不透明度）"""
    if 'leaf' in _c: return _c['leaf']
    Y,X=np.mgrid[0:S,0:S].astype(np.float32); x=(X/S-.5)*2; y=1-Y/S; yy=np.clip((y-.08)/.86,0,1); wd=.50*np.clip(np.sin(np.pi*yy**.80),0,1)**.9; e=x/np.maximum(wd,1e-3); al=(1-ss(.93,1.02,np.abs(e)))*ss(0,.02,yy)*(1-ss(.985,1.,yy)); st=(np.abs(x)<.018)*ss(.0,.01,y)*(1-ss(.10,.14,y)); al=np.maximum(al,st)
    mid=np.exp(-(x/.030)**2); fr=(yy*8.5-np.abs(e)*1.7)%1.; side=np.exp(-((fr-.5)/.09)**2)*.7*(1-np.abs(e)*.4); v=np.maximum(mid,side)[...,None]; c=np.array((64,178,255),np.float32)*(1-v)+np.array((206,244,255),np.float32)*v; c=c*(.92+.25*np.clip(-e,-1,1))[...,None]; _c['leaf']=np.dstack([np.clip(c,0,255)*al[...,None],al*255]).astype(np.float32); return _c['leaf']
FL={}
def falls(im,f):
    """第六版 219–237 帧：瀑布口的直边用水沫打碎，白水有一缕一缕的水纹，潭水上浅下深、有雾；金叶画回叶子的样子"""
    if not 221<=f<=237: return im
    ED={221:(.255,.175),222:(.215,.175),223:(.205,.195),224:(.290,.290),225:(.520,.520),226:(.935,.935)}.get(f) # 瀑布口的边在画面哪里（左、右），量出来的
    h,w=im.shape[:2]; X,Y=grid(h,w); a=F(im); b_,g_,r_=a[...,0],a[...,1],a[...,2]; mn=a.min(-1)
    # 先把那根橙色短棒找出来抹掉
    wm=((r_-b_>22)&(r_>205)&(g_>165)).astype(np.uint8); wm[:, :int(w*.30)]=0; wm[:, int(w*.70):]=0; cx=cy=None
    if f>=226 and wm.sum()>60:
        n_,lb,stt,cc=cv2.connectedComponentsWithStats(wm); k=1+int(np.argmax(stt[1:,4])); cx,cy=cc[k]; mk=cv2.GaussianBlur(cv2.dilate((lb==k).astype(np.uint8),np.ones((3,3),np.uint8),iterations=max(6,w//110)).astype(np.float32),(0,0),w/260)[...,None]; bg=F(cv2.inpaint(cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA),cv2.resize((mk[...,0]>.15).astype(np.uint8),(w//4,h//4),interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_TELEA)); bg=cv2.resize(bg,(w,h),interpolation=cv2.INTER_CUBIC); a=a*(1-np.clip(mk*1.4,0,1))+bg*np.clip(mk*1.4,0,1)
    # 潭水：远处（上面）蒙着雾、浅，近处深；带一层拉开的水纹
    ln=(ED[0]+(ED[1]-ED[0])*X+.030*(samp(noise(59,base=8),X*1.2+f*.13,X*0+f*.37)-.42)+.012*(samp(noise(60,base=32),X*1.4+f*.2,X*0+f*.5)-.5)) if ED else X*0+9.; above=ss(.012,-.012,Y-ln); pool=ss(10,50,b_-r_)*(1-ss(150,215,mn))*above; z=1.35**(f-226); dx=(X-.5)/z; dy=(Y-.72)/z; rp=samp(noise(51,base=8),dx*1.6+.3,dy*3.2+.1)*.6+samp(noise(52,base=16),dx*2.4,dy*5.)*.4; la=cv2.GaussianBlur(np.exp(-((rp-.52)/.060)**2),(0,0),w/420)*ss(.35,.75,samp(noise(58,base=8),dx*1.1+.6,dy*2.2)); a=a*(1+pool*(.30*(rp-.5)+.26*la-.04))[...,None]; a=a+(pool*(.50*(1-ss(0,.62,Y))))[...,None]*(np.array((226,216,196),np.float32)-a)*.80
    # 白水：顺着往下冲的方向拉出一缕缕深浅
    wh=ss(95,165,mn)*(1-above)*ss(0,.06,Y-ln) if f<=225 else 0*mn
    if f<=226: ang=np.arctan2(X-.5,np.maximum(Y+.35,.05)); rr=np.hypot((X-.5)*1.78,Y+.35); st=samp(noise(53,base=32),ang*1.9+.2,rr*.16-f*.21)*.62+samp(noise(54,base=8),ang*1.1,rr*.35-f*.33)*.38; a=a*(1-wh*np.clip(.50*(1-st)-.06,0,.5)*(1-.45*ss(20,70,b_-r_)))[...,None]+(wh*(1-st))[...,None]*np.array((40,26,8),np.float32)
    # 瀑布口的边：找每一列从潭水变白水的高度，往上撒一层高低不齐的水沫
    if ED:
        d=ln-Y; k_=.7+.9*float(ss(221,225,f)); hi=(.030+.115*samp(noise(55,base=8),X*1.6+f*.07,X*0+f*.31)**1.5)*k_; sp=samp(noise(56,base=32),X*2.0+f*.09,Y*2.0+f*.23)*.55+samp(noise(57,base=8),X*1.6,Y*1.6+f*.17)*.45; m=np.clip((sp-.22-.58*np.clip(d/hi,0,2.2))/.30,0,1)*(d>0); under=np.exp(-np.clip(-d,0,9)/(.035*k_))*(d<=0)*(.35+.65*sp); m=np.maximum(m,under); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),w/520)*(.90 if f<226 else .55)*ss(0,40,mn); mist=np.exp(-(np.clip(d,0,9)/(.13*k_))**1.3)*(d>0)*.42; a=a+(np.array((236,230,216),np.float32)-a)*mist[...,None]; a=a*(1-m[...,None])+np.array((250,246,238),np.float32)*m[...,None]
    if f>=226: # 金叶
        FL.setdefault(f,(cx,cy) if cx is not None else None); q=FL[f]
        if q is None: q=(w*.515,h*(.02+.13*(f-226)) if f<=229 else h*.80)
        S=420; L=leafspr(); sz=w*.062*(1.-.020*(f-226)); an=-.75+.42*(f-226); lay=np.zeros((h,w,4),np.float32)
        for b in range(5): c_,s_=np.cos(an+.05*b),np.sin(an+.05*b); sx=sz/S*(.72+.28*abs(np.cos(f*.9))); sy=sz/S*1.25; ox=q[0]; oy=q[1]+h*.006*(b-2); lay+=cv2.warpAffine(L,np.float32([[c_*sx,-s_*sy,ox-(c_*sx-s_*sy)*S/2],[s_*sx,c_*sy,oy-(s_*sx+c_*sy)*S/2]]),(w,h),flags=cv2.INTER_AREA)/5
        gl=cv2.resize(cv2.GaussianBlur(cv2.resize(lay,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),w/4*.011),(w,h)); hot=float(ss(227,234,f)); g2=cv2.resize(cv2.GaussianBlur(cv2.resize(lay,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),w/4*.020),(w,h)); a=scr(a,gl[...,:3]*(1.25+1.1*hot)+g2[...,:3]*2.0*hot); al=lay[...,3:]/255; a=a*(1-al)+lay[...,:3]+(255*al-lay[...,:3])*np.array((.30,.42,.2),np.float32)*hot
    return U(a)
def dive(river,uw,f):
    h,w=river.shape[:2]; X,Y=grid(h,w); k=(f-245.)/6.5; y0=1.16-1.42*k**1.15; n=samp(noise(5),X*.55+.13*f,X*0+.21*f); n2=samp(noise(6,base=8),X*1.1+.2*f,Y*.8+.35*f); d=Y-(y0+.16*(n-.5)+.10*(n2-.5)-.10*np.cos((X-.5)*3.)+.06); m=ss(-.015,.035,d)[...,None]; wd=.050+.05*n2; foam=(np.exp(-(np.clip(d,0,9)/(wd*2.2))**1.4)*(d>0)+np.exp(-(d/wd)**2)*(d<=0)); foam=foam*(.45+.75*samp(noise(7,base=16),X*1.6+.1*f,Y*1.4+.5*f)); foam=np.clip(foam,0,1)[...,None]
    j=(.010*np.exp(-np.clip(d,0,9)/.12)*np.sin(X*60+f)).astype(np.float32); b=cv2.remap(uw,((X+j)*w).astype(np.float32),((Y+j)*h).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); o=F(river)*(1-m)+F(b)*m; return U(o*(1-foam*.92)+np.array((252,248,240),np.float32)*foam*.92)
# 3 水下 → 星夜（263–270 帧）：水面线从上往下划过镜头
def dusk(uw,f):
    """254–265 帧：水里的日光慢慢沉成月光，金叶不变色"""
    k=float(ss(253,264.5,f))
    if k<=0: return uw
    a=F(uw); wm=cv2.GaussianBlur(ss(-30,60,a[...,2]-a[...,0]*.86),(0,0),16)[...,None]; l=a.mean(-1,keepdims=True)/255; g=np.array((.70,.44,.26),np.float32)*(.62+.62*l); return U(a*(1-k)+k*(a*g*(1-wm)+a*np.array((.56,.84,1.04),np.float32)*wm))
def n1(seed,x,t):
    """一维流动噪声（−.5–.5），x 一格＝一个波长"""
    x=np.asarray(x,np.float32); q=x[None] if x.ndim==1 else x; o=samp(noise(seed,base=8,oct_=2,g=.3),q/8.,q*0+t*.11)-.5; return o.reshape(x.shape)
def waterline(w,h,f):
    """水面线：四层波叠在一起，长波慢、短波快，稍微歪一点。返回每一列的高度（占画高）和水带厚度"""
    x=np.arange(w,dtype=np.float32)*1920./w; k=float(np.clip((f-251.4)/6.4,0,1.15)); y0=-.16+1.42*k**1.35; g=1080.
    L=y0+(125*n1(31,x/1400+f*.018,f*.10)+52*n1(32,x/500-f*.045,f*.22)+17*n1(33,x/160+f*.11,f*.4)+6*n1(34,x/52-f*.2,f*.7))/g+.075*(x/1920-.5)
    th=(74+105*n1(35,x/620+f*.03,f*.18)+44*n1(36,x/210-f*.06,f*.3))/g; return L.astype(np.float32),np.maximum(th,.020).astype(np.float32)
def rise(uw,night,f):
    """镜头冲出水面：先看见水面的底侧压过来，再是一条厚薄不匀的水带从上往下划过去。水带里是压扁、倒过来的星空，亮光是断续的"""
    uw=dusk(uw,f+10); h,w=uw.shape[:2]; X,Y=grid(h,w); L,th=waterline(w,h,f); d=Y-L[None]; T=th[None]*np.ones((h,1),np.float32); near=float(ss(247.,252.,f))
    # 水下：离水面越近，越看得见水面底侧的碎波（近大远小、横着拉长），像会动的镜子
    u=np.clip(d-T,0,9); dep=u+.062; pu=(X-.5)*.42/dep+.5; pv=.050/dep+f*.030; r1=samp(noise(37,base=8,oct_=3),pu*.30+f*.004,pv*1.15); r2=samp(noise(38,base=16,oct_=3),pu*.42-f*.006,pv*1.6); rip=(r1*.65+r2*.35-.5)*np.exp(-u/.20)*near; sx=.030*rip; sy=.085*rip; b=cv2.remap(uw,((X+sx)*w).astype(np.float32),((Y+sy)*h).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); b=F(b)*(1+(.9*rip+.16*np.exp(-u/.16)*near)[...,None]); b=b+np.clip(rip-.13,0,1)[...,None]*np.array((190,150,84),np.float32)*1.1
    a=F(night)
    # 水带：取线上方的星空，上下翻转、压扁 2.6 倍、带错位；上缘靛蓝，下缘青蓝
    v=np.clip(d/T,0,1); wob=(n1(39,X*9+v*1.5,f*.35)*.030).astype(np.float32); my=(L[None]-.015-d*2.6*3.0+wob).astype(np.float32); m=cv2.remap(night,((X+wob*1.4)*w).astype(np.float32),(my*h).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); tint=np.array((96,46,22),np.float32)*(1-v[...,None])+np.array((104,74,20),np.float32)*v[...,None]; band=F(m)*np.array((.86,.80,.70),np.float32)*(.92-.35*v[...,None])+tint*(.50+.45*v[...,None]); band=band*(.72+.75*samp(noise(37,base=8),X*1.1+f*.02,v*.25+f*.03))[...,None]
    bl=cv2.GaussianBlur(band,(0,0),h/300); e0=ss(-.0030,.0045,d)[...,None]; e1=ss(-.40,.45,(d-T)/np.maximum(T,.02))[...,None]; o=a*(1-e0)+(bl*(1-e1)+b*e1)*e0
    # 碎高光：只占水面线的两成，沿着短波的迎光面，宽窄不一；水带中间还有几道细的
    sp=ss(.60,.80,samp(noise(40,base=16),X*.9+f*.035,X*0+f*.05))*(.35+.65*samp(noise(41,base=32),X*1.7-f*.05,X*0+.4)); w0=.0022+.0045*samp(noise(42,base=8),X*1.3+f*.02,X*0+.7); hl=np.exp(-((d-.004)/w0)**2)*sp; sp2=ss(.66,.84,samp(noise(43,base=16),X*.8-f*.05,v*.30+f*.04)); hl2=np.exp(-((v-.55-.5*n1(44,X*6,f*.3))/.13)**2)*sp2*.45*(d>0)*(v<1)
    o=scr(o,(hl+hl2)[...,None]*np.array((232,205,168),np.float32)); return U(o)
_dr=[]
def wet(im,f):
    """出水以后镜头上的水：先是一层水膜晃一下就退，再留十几颗水珠往下滑，不到一秒没了"""
    if not 252<=f<=279: return im
    h,w=im.shape[:2]; X,Y=grid(h,w); g=float(np.exp(-max(0,f-254)*.42))*float(ss(251,254,f)); o=im; L,th=waterline(w,h,f) if f<=259 else (np.full(w,9.,np.float32),None); up=ss(.02,-.05,Y-L[None]) # 只有露出水面的部分有水珠
    if g>.03: q=samp(noise(45,base=4),X*.8,Y*.35-f*.055)-.5; q2=samp(noise(46,base=8),X*1.2,Y*.4-f*.08)-.5; o=cv2.remap(o,((X+.030*g*q*up)*w).astype(np.float32),((Y+.045*g*(q*.6+q2*.6)*up)*h).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if not _dr:
        r=np.random.default_rng(77)
        for k in range(8): _dr.append((r.uniform(.05,.95),r.uniform(.04,.80),r.uniform(.006,.021)*(1 if k%3 else 1.35),r.uniform(.004,.016),253.5+r.uniform(0,3.5),r.uniform(12,22),r.uniform(1.05,1.5),r.random()*6))
        for k in range(14): _dr.append((r.uniform(.0,1.),r.uniform(.0,.7),-r.uniform(.004,.016),r.uniform(.03,.07),252.5+r.uniform(0,4.),r.uniform(3,6),1.,r.random()*6))
    o=F(o); sm=cv2.GaussianBlur(cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),3); asp=w/h
    for x,y,R,v,t0,life,el,ph in _dr:
        a=f-t0
        if a<0 or a>life: continue
        fade=min(1.,a/1.5)*(1-(a/life)**3); rr=abs(R); yy=y+v*a*(.35+.65*(a/life) if R>0 else 1.) ; xx=x+.003*np.sin(a*.7+ph); x0,x1=int((xx-rr*1.6)*w),int((xx+rr*1.6)*w); y0,y1=int((yy-rr*asp*(4.5 if R>0 else 2))*h),int((yy+rr*asp*2)*h); x0,y0=max(0,x0),max(0,y0); x1,y1=min(w,x1),min(h,y1)
        if x1-x0<4 or y1-y0<4: continue
        P,Q=np.meshgrid(np.arange(x0,x1)/w-xx,np.arange(y0,y1)/h-yy); P=P/rr; Q=Q/(rr*asp*el); wd=1+.55*np.clip(-Q,0,1)**1.3*(R>0); q=np.sqrt((P*(1+.35*np.clip(-Q,0,1)))**2+Q*Q)*wd; q=q*(1+.05*np.sin(np.arctan2(Q,P)*3+ph)); upm=up[y0:y1,x0:x1]
        if R<0: m=ss(1.15,.25,q)*fade*.30*upm; o[y0:y1,x0:x1]+=(m[...,None]*np.array((210,185,150),np.float32)); continue
        m=ss(1.04,.80,q)*fade*upm*.80; tr=np.exp(-(P/.30)**2)*np.clip(-Q*.55,0,1)*ss(-3.2,-1.0,Q)*(Q<-.4)*fade*upm*.22; o[y0:y1,x0:x1]+=(tr[...,None]*np.array((120,104,84),np.float32)); iv=cv2.remap(sm,((xx-P*rr*4.5)*w/4).astype(np.float32),((yy*.75+.12-Q*rr*asp*6.)*h/4).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32); edge=np.clip((q-.62)/.38,0,1)**2; iv=iv*(1.10-.30*edge)[...,None]+(np.exp(-(((P+.38)/.16)**2+((Q+.42)/.13)**2))*105+np.exp(-((q-.86)/.08)**2)*np.clip(Q,0,1)*34)[...,None]*np.array((1.,.93,.82),np.float32); o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-m[...,None])+iv*m[...,None]
    return U(o)
# 3b 森林 → 河面（149–155 帧）：撞进蕨叶帘，叶缝从中间散开，前面是河
def gate(wood,river,f):
    """wood 固定用钻进叶子里的那一帧；一圈圈失焦的暗绿大叶尖朝里，往外弹开，中间是河"""
    h,w=wood.shape[:2]; hh,ww=h//2,w//2; sp=petal_sprites(); S=sp[0][0].shape[0]; X,Y=grid(hh,ww); dx=(X-.53)*w/h; dy=Y-.50; r=np.sqrt(dx*dx+dy*dy); half=lambda q:cv2.resize(F(q),(ww,hh),interpolation=cv2.INTER_AREA); gr=lambda t:.055*np.exp(.66*np.clip(t,-4,9)); t=f-149.; R0=gr(t+.25)
    o=half(wood)*.9+np.array((10,24,14),np.float32); m=(1-ss(R0*1.35,R0*1.9,r)*1.)[...,None]; o=o*(1-m)+half(river)*m
    for ring in range(4): # 远的先画，近的后画、更大更糊更暗
        q=np.random.default_rng(90+ring); n=9+ring%2; aa=np.zeros((hh,ww),np.float32); cc=np.zeros((hh,ww),np.float32)
        for p in range(n):
            an=(p+q.uniform(-.3,.3))*6.2832/n+ring*.8; lit,al,yy=sp[int(q.integers(len(sp)))]; src=np.dstack([lit*al,al]); lj=q.uniform(.8,1.25)*(1+.42*ring); tw=q.uniform(-.35,.35); br=q.uniform(.55,1.15)
            a1=np.zeros((hh,ww),np.float32); c1=a1.copy()
            for b in range(6):
                R=gr(t+.45*b/5)*lj; L=R*2.6*hh; W=R*1.15*hh; ex=np.array((np.cos(an),np.sin(an))); ey=np.array((-ex[1],ex[0])); ct,st=np.cos(tw),np.sin(tw); ax=ex*ct+ey*st; ay=-ex*st+ey*ct; tip=np.array((ww*.53,hh*.50))+ex*R*hh; z=cv2.warpAffine(src,np.float32([[ay[0]*W/S,ax[0]*L/S,tip[0]-ay[0]*W/2],[ay[1]*W/S,ax[1]*L/S,tip[1]-ay[1]*W/2]]),(ww,hh),flags=cv2.INTER_LINEAR); a1+=z[...,1]/6; c1+=z[...,0]*br/6
            cc=cc*(1-a1)+c1; aa=aa+a1*(1-aa)
        bl=hh*(.006+.010*ring); aa=cv2.GaussianBlur(aa,(0,0),bl)[...,None]; cc=cv2.GaussianBlur(cc,(0,0),bl)[...,None]; dk=(.95,.75,.50,.30)[ring]; o=o*(1-aa)+(cc*np.array((34,118,84),np.float32)*dk+aa*np.array((8,20,11),np.float32))
    o=cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC); mm=cv2.resize((1-ss(R0*.75,R0*.98,r)).astype(np.float32),(w,h))[...,None]*float(R0>.12); return U(o*(1-mm)+F(river)*mm)
# 第八版（12-28 晚，评审提的几处合成）
SEAM=((264,693),(266,589),(268,525),(270,475),(272,436),(276,369),(280,330),(286,312),(292,316),(300,318)) # 天空贴图接缝在画面左边的高度（1280 宽），斜率 1.16
def seam(im,g):
    """星夜左下：天空贴图首尾相接的那条斜缝，两边各让一半，过渡开"""
    if not 264<=g<=300: return im
    h,w=im.shape[:2]; z=w/1280; y0=float(np.interp(g,*zip(*SEAM)))*z; sl=1.16; gm=cv2.medianBlur(im[:, :int(130*z)],9).astype(np.float32).sum(-1); bs=(-1,)
    for s_ in np.arange(1.06,1.30,.02): # 在估计位置附近自动对准
        for q_ in np.arange(-16*z,16*z,1.):
            x_=np.arange(4,int(105*z),4); y_=y0+q_+s_*x_; k_=(y_<h-14*z)&(y_>8)
            if k_.sum()<6: continue
            x_,y_=x_[k_],y_[k_]; v=gm[np.clip(y_+4*z,0,h-1).astype(int),x_]-gm[np.clip(y_-4*z,0,h-1).astype(int),x_]; v=float(np.median(v)-.3*np.abs(v-np.median(v)).mean()); bs=max(bs,(v,y0+q_,s_))
    if bs[0]>6: y0,sl=bs[1],bs[2]
    N=int(300*z); X=np.arange(N,dtype=np.float32); q=np.hypot(1,sl); nx,ny=sl/q,-1/q; tx,ty=1/q,sl/q
    r=cv2.medianBlur(cv2.resize(im[:, :N*2],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),13); L=np.arange(0,int(420*z),2,dtype=np.float32); px,py=L*tx,y0+L*ty
    P=lambda d:cv2.remap(r,((px+nx*d)/2)[None].astype(np.float32),((py+ny*d)/2)[None].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0].astype(np.float32)
    a,b=P(-13*z),P(13*z); ok=((a.max(-1)>62)&(b.max(-1)>62)&(py<h-16)&(np.abs(b-a).max(-1)<64)).astype(np.float32); ok=np.minimum.accumulate(ok); D=(b-a)*ok[:,None]; D=np.stack([cv2.GaussianBlur(D[:,c:c+1],(1,31),9)[:,0] for c in range(3)],1); W=cv2.GaussianBlur(ok[:,None],(1,31),9)[:,0]
    XX,YY=np.meshgrid(np.arange(N,dtype=np.float32),np.arange(h,dtype=np.float32)); dx,dy=XX,YY-y0; d=dx*nx+dy*ny; l=dx*tx+dy*ty; li=(l/2).astype(np.float32); F_=np.dstack([cv2.remap(D[:,c:c+1].astype(np.float32).T,li,np.zeros_like(li),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for c in range(3)]); wl=cv2.remap(W[None].astype(np.float32),li,np.zeros_like(li),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*ss(-40*z,0,l)
    o=F(im[:,:N]); sky=ss(50,78,cv2.GaussianBlur(im[:,:N],(0,0),2).max(-1)); amt=(np.where(d<0,.5,-.5)*np.exp(-np.abs(d)/(120*z))*wl*sky*ss(N,N-60*z,XX))[...,None]; u=o+F_*amt; bl=cv2.GaussianBlur(u,(0,0),4*z); m=(np.exp(-(d/(3.2*z))**2)*wl*sky)[...,None]; o=u*(1-m)+bl*m; im=im.copy(); im[:,:N]=U(o); return im
def ember(im,f):
    """水下的金叶：压掉白芯，露出金色和叶脉；刚入水那几帧最明显，之后慢慢亮回来。f 第六版帧号"""
    if not 232<=f<=258: return im
    h,w=im.shape[:2]; a=F(im); s=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA).astype(np.float32); m=((s[...,2]-s[...,0]>14)&(s[...,2]>150)).astype(np.uint8); m[:int(h/4*.02)]=0; n,l,st,c=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)))
    if n<2: return im
    k=1+int(np.argmax(st[1:,4]))
    if st[k,4]<40: return im
    cx,cy=c[k]*4+2; R=int(w*.05); x0,x1,y0,y1=max(0,int(cx)-R),min(w,int(cx)+R),max(0,int(cy)-R),min(h,int(cy)+R); p=a[y0:y1,x0:x1]; mn=p.min(-1); core=cv2.GaussianBlur(ss(150,215,mn),(0,0),1.2); ys,xs=np.nonzero(core>.6)
    if len(xs)<30: return im
    C=np.stack([xs-xs.mean(),ys-ys.mean()]); ev,V=np.linalg.eigh(np.cov(C)); ax=V[:,1]; ln=4.2*np.sqrt(ev[1]); wd=4.2*np.sqrt(max(ev[0],1.)); S=420; q=leafspr(); an=np.arctan2(ax[1],ax[0])+np.pi/2; sx,sy=wd/S*1.12,ln/S*1.10; c_,s_=np.cos(an),np.sin(an); ox,oy=xs.mean(),ys.mean(); lay=cv2.warpAffine(q,np.float32([[c_*sx,-s_*sy,ox-(c_*sx-s_*sy)*S/2],[s_*sx,c_*sy,oy-(s_*sx+c_*sy)*S/2]]),(x1-x0,y1-y0),flags=cv2.INTER_AREA); K=float(1-.45*ss(238,252,f)); al=lay[...,3:]/255*K
    gold=np.array((.62,.90,1.),np.float32); p=p*(1-core[...,None]*K)+p*gold*core[...,None]*K; p=p*(1-al*.80)+(lay[...,:3]*1.02+np.array((34,30,20),np.float32)*lay[...,3:]/255)*K*.80; a[y0:y1,x0:x1]=p; return U(a)
HL=((588,368,98),(590,398,80),(594,443,59),(600,477,39),(605,486,19),(609,484,12),(616,454,7),(624,395,17)) # hillB 里金叶原来的位置（1280 宽）
def clouds(im,g):
    """七个孩子回头那镜：云洞边的碎锯齿虚掉；顶边那半片淡叶子换成完整、亮一点的金叶。g 是 hillB 的帧号"""
    h,w=im.shape[:2]; z=w/1280; H_=int(h*.46); X,Y=grid(h,w); a=F(im[:H_]); T=a.copy(); r,gg,b=a[...,2],a[...,1],a[...,0]; mx,mnn=a.max(-1),a.min(-1)
    gk,gx,gy=zip(*HL); x=float(np.interp(g,gk,gx))*z; y=float(np.interp(g,gk,gy))*z
    if g>=587: # 抹掉旧叶子
        k=np.exp(-(((X[:H_]*w-x)/(40*z))**2+((Y[:H_]*h-y)/(34*z))**2)**2)[...,None]; bg=cv2.inpaint(cv2.resize(im[:H_],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),cv2.resize((k[...,0]>.25).astype(np.uint8),(w//4,int(round(H_*.25))),interpolation=cv2.INTER_NEAREST),4,cv2.INPAINT_TELEA); bg=F(cv2.resize(bg,(w,H_),interpolation=cv2.INTER_CUBIC)); a=a*(1-k)+bg*k
    solid=((mx<118)|((r-b>58))|((r-gg>34)&(b-gg>18))).astype(np.uint8); solid[:int(h*.17)]=0; solid=cv2.dilate(solid,np.ones((3,3),np.uint8),iterations=max(4,int(9*z))); s=1-cv2.GaussianBlur(solid.astype(np.float32),(0,0),6*z); m=(s*ss(.44,.36,Y[:H_]))[...,None]; bl=cv2.GaussianBlur(a,(0,0),4.6*z); a=a*(1-m)+bl*m
    if g>=589:
        ny=y+46*z*float(ss(592,600,g))+(6*np.sin(g*.23))*z; S=420; L=leafspr(); sz=w*.034; an=-.9+.055*(g-589); lay=np.zeros((H_,w,4),np.float32); c_,s_=np.cos(an),np.sin(an); sx=sz/S*(.66+.30*abs(np.cos(g*.16))); sy=sz/S*1.22; lay=cv2.warpAffine(L,np.float32([[c_*sx,-s_*sy,x-(c_*sx-s_*sy)*S/2],[s_*sx,c_*sy,ny-(s_*sx+c_*sy)*S/2]]),(w,H_),flags=cv2.INTER_AREA); lay=cv2.GaussianBlur(lay,(0,0),1.1*z); fd=float(ss(588,591,g)); gl=cv2.resize(cv2.GaussianBlur(cv2.resize(lay,(w//4,H_//4),interpolation=cv2.INTER_AREA),(0,0),6*z),(w,H_)); a=scr(a,gl[...,:3]*.9*fd); al=lay[...,3:]/255*fd; a=a*(1-al)+(lay[...,:3]*np.array((.80,.93,1.),np.float32))*fd
    o=im.copy(); o[:H_]=U(a); return o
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
    h,w=cherry.shape[:2]; k=(f-422.5)/17.; s=float(ss(0,1,k)); s1=float(ss(0,1,(f+.16-422.5)/17.)); D=1.02   # 12-29 晚：下摇从 11 帧放慢到 17 帧，拖影减到三分之一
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
