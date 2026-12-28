"""开场动画贴图（全部代码生成，可无缝平铺）：python3 tex.py 输出目录 → rock/bark/litter/soil/moss 的底色和高度图"""
import numpy as np, cv2, sys, os
O=sys.argv[1]; os.makedirs(O,exist_ok=True); N=2048; rg=np.random.default_rng(7)
def nz(beta,sx=1.,sy=1.,n=N,lo=1):   # 频谱噪声，天然无缝
    fx=np.fft.fftfreq(n)*n*sx; fy=np.fft.fftfreq(n)[:,None]*n*sy; f=np.sqrt(fx**2+fy**2); a=np.where(f<lo,0,1/np.maximum(f,1)**beta)
    v=np.fft.ifft2(np.fft.fft2(rg.standard_normal((n,n)))*a).real; v-=v.mean(); return (v/v.std()).astype(np.float32)
def n01(v,k=2.2): return np.clip(v/(2*k)+.5,0,1)
def wr(name,rgb): cv2.imwrite(f'{O}/{name}.png',(np.clip(rgb,0,1)*255).astype(np.uint8)[...,::-1] if rgb.ndim==3 else (np.clip(rgb,0,1)*65535).astype(np.uint16))
def lerp(a,b,t): t=t[...,None]; return np.array(a)*(1-t)+np.array(b)*t
def voro(k,jit=1.,n=N):   # 周期性细胞噪声 F1,F2
    g=int(np.sqrt(k)); c=n/g; pts=[]; P=(np.stack(np.meshgrid(np.arange(g),np.arange(g)),-1)+.5+(rg.random((g,g,2))-.5)*jit)*c
    from scipy.spatial import cKDTree; P=P.reshape(-1,2); A=np.concatenate([P+np.array([i,j])*n for i in(-1,0,1) for j in(-1,0,1)]); t=cKDTree(A)
    wx,wy=nz(1.6)*10,nz(1.6)*10; Y,X=np.mgrid[0:n,0:n]; d,i=t.query(np.stack([X+wx,Y+wy],-1).reshape(-1,2),k=2,workers=2); return (d[:,0]/c).reshape(n,n).astype(np.float32),(d[:,1]/c).reshape(n,n).astype(np.float32),(i[:,0]%len(P)).reshape(n,n)
# 岩石：断面 + 山脊噪声 + 层理 + 颗粒（不用细胞噪声，免得像铺路石）
def ridge_(b,sx=1.,sy=1.,lo=2,o=3):
    v=0; 
    for k in range(o): v=v+(1-np.minimum(np.abs(nz(b,sx,sy,lo=lo*2**k)),1.6)/1.6)**2.2*.55**k
    return v/v.max()
wx,wy=(nz(1.8)*34).astype(np.float32),(nz(1.8)*34).astype(np.float32); Y,X=np.mgrid[0:N,0:N].astype(np.float32)
W=lambda v: cv2.remap(v.astype(np.float32),(X+wx)%N,(Y+wy)%N,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
fac=np.round(n01(nz(1.7,.8,.5))*11)/11; fac=W(cv2.GaussianBlur(fac,(0,0),2.2)); strat=W(n01(nz(1.0,1.9,.2,lo=3))); rid=ridge_(1.35,lo=3); crk=W(np.clip(1-ridge_(1.6,.9,.45,lo=4,o=2)**6*3.2,0,1)); mid=n01(nz(1.0,lo=8)); fine=n01(nz(.4,lo=90))
h=(.40*fac+.20*strat+.18*rid+.14*mid+.08*fine)*(.55+.45*crk); h=(h-h.min())/(h.max()-h.min()); wr('rock_h',h)
cav=np.clip((h-cv2.GaussianBlur(h,(0,0),18))*4+.5,0,1); c=lerp((.20,.185,.165),(.52,.49,.44),np.clip(.45*n01(nz(1.4))+.25*fac+.2*fine+.1*strat,0,1)); c=c*(.42+.75*cav[...,None])*(.7+.3*crk[...,None])
li=np.clip((nz(1.0,lo=6)-1.0)*1.5,0,1)*fine; c=c*(1-li[...,None]*.55)+np.array((.50,.50,.37))*li[...,None]*.55; ru=np.clip(nz(1.6)-.6,0,1)*strat; c=c*(1-ru[...,None]*.4)+np.array((.40,.28,.17))*ru[...,None]*.4; wr('rock_c',c)
# 树皮：竖向裂纹
r=nz(1.05,.36,2.9); r2=nz(.8,.4,2.6,lo=20); ridge=1-np.abs(r)/1.6; ridge=np.clip(ridge,0,1); h=np.clip(.62*ridge**1.4+.2*n01(r2)+.18*n01(nz(.5,lo=80)),0,1); wr('bark_h',h)
c=lerp((.055,.04,.03),(.30,.235,.175),np.clip(h*1.1,0,1)); m=np.clip(nz(1.4)*.8-.1,0,1)*n01(nz(.6,lo=30)); c=c*(1-m[...,None]*.7)+np.array((.16,.21,.07))*m[...,None]*.7; wr('bark_c',c)
# 落叶层：一片片画上去
img=np.zeros((N,N,3),np.float32); img[:]=(.06,.045,.03); hh=np.zeros((N,N),np.float32)
pal=np.array([(.36,.21,.09),(.27,.15,.07),(.45,.29,.12),(.20,.12,.06),(.40,.33,.14),(.24,.26,.09),(.52,.36,.16)])
for k in range(5200):
    x,y=rg.random(2)*N; L=rg.uniform(22,70); w=L*rg.uniform(.2,.36); a=rg.random()*6.28; t=np.linspace(0,1,9); prof=np.sin(np.pi*t**.8)*w; bend=rg.uniform(-.3,.3)*L*(t-.5)**2*4
    p=np.concatenate([np.stack([(t-.5)*L*2,prof+bend],1),np.stack([(t-.5)*L*2,-prof+bend],1)[::-1]]); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); q=p@R.T+(x,y); col=pal[rg.integers(len(pal))]*rg.uniform(.6,1.25); z=k/5200
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            Q=(q+(ox,oy)); 
            if Q[:,0].max()<0 or Q[:,1].max()<0 or Q[:,0].min()>N or Q[:,1].min()>N: continue
            Qi=np.round(Q*8).astype(np.int32); sh=Qi+np.array([24,32]); ov=img.copy() if 0 else None
            cv2.fillPoly(img,[sh],tuple(float(v)*.35 for v in col),cv2.LINE_AA,3); cv2.fillPoly(img,[Qi],tuple(map(float,col)),cv2.LINE_AA,3); cv2.fillPoly(hh,[Qi],float(.25+.75*z*rg.uniform(.7,1)),cv2.LINE_AA,3)
            mid_=np.round((np.stack([(t-.5)*L*2,bend],1)@R.T+(x+ox,y+oy))*8).astype(np.int32); cv2.polylines(img,[mid_],False,tuple(float(v)*.6 for v in col),1,cv2.LINE_AA,3)
img*=(.7+.6*n01(nz(.6,lo=20)))[...,None]; wr('litter_c',img); wr('litter_h',cv2.GaussianBlur(hh,(0,0),1.2))
# 泥土 / 苔
h=n01(nz(.9))*.6+.4*n01(nz(.3,lo=100)); wr('soil_h',h); wr('soil_c',lerp((.07,.05,.032),(.26,.19,.12),h))
h=n01(nz(.55,lo=40))*.7+.3*n01(nz(1.3)); wr('moss_h',h); wr('moss_c',lerp((.035,.06,.012),(.22,.30,.06),np.clip(h*1.2-.15,0,1)))
# 水面法线用的高度
h=sum(nz(1.9,lo=6)*w for w in(1,)); wr('water_h',n01(h,3)); wr('noise',n01(nz(1.2)))
print('ok')
