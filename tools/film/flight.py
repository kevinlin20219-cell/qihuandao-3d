"""穿云的飞行路线：雪山那场的结尾和天空树那场的开头共用同一条路、同一片云（用户 12-27 17:15：切到大树太突然）"""
from run import *
CK=[(19.0,(190,-1240,-60)),(19.4,(150,-985,-62)),(19.75,(120,-770,-40)),(20.1,(95,-585,6)),(20.4,(74,-450,84)),(20.7,(58,-350,166)),(21.1,(42,-255,220)),(21.7,(24,-160,240)),(22.6,(10,-98,236)),(23.05,(0,-72,214)),(23.35,(-6,-60,172)),(23.6,(-8,-56,60))]
tw=lambda t:t-.20*(1-float(ss(20.5,21.95,t)))   # 整段推后 0.2 秒，出云正好落在音乐骤停的那一帧，到 21.95 秒追平
P=lambda t:np.array(path(CK,tw(t)))
def par(t): # 先是看得见一团一团的厚云（进得去、看得透几十米），冲出云顶以后变回原来那片云海
    a=float(ss(20.55,21.15,tw(t))); return dict(cover=.70+.02*a,dens=.012+.038*a,ds=60.+45.*a,da=.74-.24*a,scale=560.+260.*a)
EV=lambda t:-.85*float(ss(19.25,19.6,t))*(1-float(ss(19.95,20.65,t)))   # 云里先暗一点，再越来越亮
SUNC=dict(suncol=(4.2,2.7,1.45),top=(.20,.28,.48),bot=(.10,.13,.24),steps=170,wind=5.)
def subs(t): # 飞得快的时候取几个中间位置平均 = 动态模糊
    v=np.linalg.norm(P(t+.04)-P(t))/.04; n=1 if v<120 else 4; return [P(t+.42/24*(i/n)) for i in range(n)]
_n=[]
def wisps(im,t,c=(.5,.44)):
    """从画面中心往四周掠过的云絮：三层，近的快、远的慢，带放射状拖影"""
    a0=float(ss(19.14,19.48,t))*(1-float(ss(20.35,20.95,t)))
    if a0<=0: return im
    import cv2
    if not _n:
        g=np.random.default_rng(5); q=np.zeros((1024,1024),np.float32)
        for o in range(6): m=4*2**o; r=g.random((m,m)).astype(np.float32); r=np.pad(r,2,mode='wrap'); u=cv2.resize(r,None,fx=1024/m,fy=1024/m,interpolation=cv2.INTER_CUBIC); e=int(2*1024/m); q+=u[e:e+1024,e:e+1024]*.55**o
        q=(np.argsort(np.argsort(q.ravel())).reshape(q.shape)/q.size).astype(np.float32); _n.append(np.pad(q,(0,1),mode='wrap'))   # 拉平成 0–1 均匀分布，阈值就等于"盖住多少"
    h,w=im.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); X=(X/w-c[0])*1.778; Y=Y/h-c[1]; r=np.sqrt(X*X+Y*Y); base=cv2.GaussianBlur(im[...,:3].astype(np.float32),(0,0),w/10)
    for L,(sp,fr,cov,op,lit) in enumerate(((1.0,1.25,.42,.72,.40),(1.5,.95,.36,.72,1.55),(2.1,.70,.36,.72,.42),(2.7,.52,.30,.70,1.8))): # 每层：速度、疏密、盖住多少、浓淡、明暗
        A=np.zeros((h,w),np.float32)
        for j in range(2): # 两拨轮流：从小放大，淡入淡出，接得上
            u=t*sp+j*.5+L*.23; ph=u%1.; k=int(u); wt=math.sin(math.pi*ph)**2; ox,oy=(k*.37+j*.53+L*.19)%1.,(k*.61+j*.29+L*.41)%1.
            for b in range(8):
                z=fr*2.2*math.exp(-1.9*(ph+b*.010*sp)); n_=cv2.remap(_n[0],((X*z+ox)%1.)*1024,((Y*z+oy)%1.)*1024,cv2.INTER_LINEAR); e=np.clip((n_-(1-cov))/.30,0,1); A+=wt/8*e*e*(3-2*e)*np.clip((r+.25*(n_-.6)-.10-.03*L)/.45,0,1)
        A=A*op*a0
        im=im*(1-A[...,None])+(base*lit*np.array((1.02,1.,.98) if lit>1 else (.94,.97,1.08),np.float32))*A[...,None]
    return im.astype(np.float32)
def curtain(im,t,c=(.5,.40)):
    """出云：云幕从中间撕开一个毛边的洞，约 20 帧里慢慢扩到全屏；洞里先是剪影，再变清楚"""
    if t>=21.15: return im
    import cv2; wisps(np.zeros((8,8,3),np.float32),19.6); h,w=im.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); X=(X/w-c[0])*1.778; Y=Y/h-c[1]; r=np.sqrt(X*X+Y*Y*1.25)
    u=float(np.clip((t-19.80)/1.18,0,1)); z1=.62*math.exp(-1.3*u); n1=sum(cv2.remap(_n[0],((X*z1*s+.31*s)%1.)*1024,((Y*z1*s+.17*s)%1.)*1024,cv2.INTER_LINEAR)*a for s,a in((1.,.62),(2.3,.38)))
    hole=-.42+2.15*u**1.45; e=np.clip((r+.62*(n1-.5)-hole+.30)/.34,0,1); e=e*e*(3-2*e)   # 1 = 还被云挡着
    lit=np.array((1.05,.775,.55),np.float32)*2.**(-EV(t))*(.82+.42*(1-np.clip(r/1.0,0,1)))[...,None]*(.80+.42*n1)[...,None]; lit=lit*(1+.35*np.exp(-((e-.5)/.24)**2))[...,None]*(.92+.25*u) # 洞边被太阳照亮
    v=np.maximum(e*(1.-0*u),.78*(1-float(ss(20.10,20.85,t))))*float(ss(19.80,20.05,t)); return (im*(1-v[...,None])+lit*v[...,None]).astype(np.float32)
def dive(im,t):
    """跟着叶子落进云里：23.2 秒前云盖满画面，草坡在云后面散开（cut.py 里按云的形状化开）"""
    k=float(ss(23.02,23.27,t))
    if k<=0: return im
    import cv2; wisps(np.zeros((8,8,3),np.float32),19.6); h,w=im.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); X=X/w*1.778; Y=Y/h; o=(t*1.6)%1.; n=sum(cv2.remap(_n[0],((X*s*.42+.3*s)%1.)*1024,((Y*s*.42+o*s*.5)%1.)*1024,cv2.INTER_LINEAR)*a for s,a in((1.,.6),(2.2,.4)))
    a=np.clip(k*1.9-.9+.9*(n-.0)*k,0,1)[...,None]; a=np.minimum(a,.90); return (im*(1-a)+np.array((1.22,1.12,1.06),np.float32)*(.62+.62*n)[...,None]*a).astype(np.float32)
