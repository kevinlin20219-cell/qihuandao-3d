"""02a 晨光森林（成片 2.75–6.6 秒，12-28 新加）：穿过露珠落进老林 → 贴地拐过巨干 → 钻过树根拱门惊起蝴蝶 → 撞开蕨叶帘，前面就是河
帧号直接用成片的帧号 N"""
from run import *; import cv2
F0,F1=66,158; clear(); s,cam=setup(spp=6,bounces=4,ao_dist=9); rg=np.random.default_rng(41); SUN=np.array((.46,.74,.50)); SUN/=np.linalg.norm(SUN)
sky(.55,math.atan2(SUN[0],SUN[1]),.55,sun=0.,dust=1.8); sunlamp(SUN,17.,.014,(1,.80,.50)); sunlamp((-.3,-.85,.42),5.5,.8,(.95,.95,.78))
# 路线：S 形林间小路，+Y 往前
px=lambda y:3.0*np.sin(np.asarray(y,float)*.085)*ss(-2,8,y)*(1-ss(50,64,y)); pw=lambda y:1.9+.5*np.sin(np.asarray(y,float)*.21)
def H(x,y): d=np.abs(x-px(y))-pw(y); return -.18*(1-ss(-1.6,.6,d))+1.5*ss(0,9,d)*fbm(x*.11+4,y*.11,4)+.10*(fbm(x*.9,y*.9,3)-.5)*ss(-1.2,.5,d)+.05*(fbm(x*1.7+3,y*1.7,3)-.5)+2.6*ss(8,40,d)*fbm(x*.03,y*.03+2,3)
ls=pbr('林地','litter',.55,.9,.05,.9,tint=(2.9,1.95,1.05),moss=.75,mossup=.66); grid(dense(-70,70,.10,2.2,0,9),np.arange(-24,96,.16),H,ls,'林地')
bk=pbr('古干','bark',.34,1.,.09,.9,tint=(1.15,1.0,.80),moss=1.,mossup=.34); bk2=pbr('细干','bark',.7,1.,.05,.9,tint=(.95,.85,.72),moss=.8,mossup=.45)
lf=leafmat('冠',(.045,.11,.012),(.17,.22,.026),.55,tcol=(2.1,2.0,.55)); lf2=leafmat('冠2',(.07,.13,.012),(.26,.27,.03),.55,tcol=(2.2,1.9,.5)); fe=leafmat('蕨',(.050,.105,.010),(.17,.22,.020),.5,tcol=(2.0,2.1,.6)); gr=leafmat('草',(.045,.10,.014),(.15,.19,.03),.42,.5,.3)
# 巨干：少而粗，直径 2–3.6 米
def giant(mb,c,r,h=17.,g=rg,roots=7,lean=(0,0)):
    z=np.linspace(-.8,h,26); t=(z+.8)/(h+.8); q=np.stack([c[0]+lean[0]*t*h+.25*np.sin(z*.5+c[1]),c[1]+lean[1]*t*h+.2*np.cos(z*.45+c[0]),z],1); tube(mb,q,r*(.74+.95*np.exp(-np.clip(z,0,99)/1.15))*(1-.22*t),40,vs=.4,bumps=.17)
    for k in range(roots): # 板根
        a=k*6.283/roots+g.uniform(-.25,.25); d=np.array((math.cos(a),math.sin(a),0)); u=np.linspace(0,1,18)[:,None]; L=r*g.uniform(1.9,3.4); w=c[:2]+0.; e=np.array((*w,0.))+d*(r*.55+L*u**1.05)+np.cumsum(g.normal(0,.05,(18,3)),0)*u*np.array((1,1,.3)); e[:,2]=H(e[:,0],e[:,1])*u[:,0]+1.75*r*(1-u[:,0])**2.3-.12*u[:,0]; tube(mb,e,(.34*r*(1-u[:,0])**.8+.06)*g.uniform(.8,1.15),14,vs=.5,bumps=.16)
mb=MB(); G_=[((-4.9,5.5),1.25),((5.7,12.5),1.75),((-3.6,20.5),1.55),((7.6,24.),1.2),((-9.5,15.),1.3),((-8.2,31.),1.45),((8.2,37.),1.6),((-4.4,47.),1.3),((5.2,52.),1.35),((12.5,18.),1.4),((13.,46.),1.5),((-13.,42.),1.4),((-11.,3.),1.2),((9.4,2.),1.2),((-14.,24.),1.2),((16.,31.),1.4),((-9.,58.),1.3),((10.5,62.),1.3)]
for (x,y),r in G_: giant(mb,np.array((x+float(px(y)) if abs(x)<8.5 else x,y,0.)),r,lean=(rg.normal(0,.012),rg.normal(0,.012)))
# 树根拱门：两条巨根从左边的大树跨过小路
AY=34.; ax_=float(px(AY))
for k,(dy,hh,rr,sg) in enumerate(((0,3.0,.50,1),(1.5,2.55,.34,1),(-1.0,3.5,.30,-1),(3.0,3.2,.40,-1),(4.3,2.7,.26,1))):
    u=np.linspace(0,1,30)[:,None]; a=np.array((ax_-5.6*sg,AY+dy-1.2*sg,-.4)); b=np.array((ax_+4.1*sg,AY+dy+1.3*sg,-.5)); q=a*(1-u)+b*u+np.array((0,0,1.))*(np.sin(np.pi*u**.86)**.72)*(hh+.35)+np.cumsum(rg.normal(0,.045,(30,3)),0)*np.sin(np.pi*u); tube(mb,q,rr*(1.25-.55*u[:,0]),18,vs=.5,bumps=.18)
    for j in range(5): i=rg.integers(8,24); v=np.linspace(0,1,10)[:,None]; L=rg.uniform(.35,1.3); tube(mb,q[i]+np.array((rg.normal(0,.1),rg.normal(0,.1),-L))*v+np.cumsum(rg.normal(0,.02,(10,3)),0)*v,np.linspace(.03,.006,10),5)
g=np.concatenate([np.array([(x+float(px(y)) if abs(x)<8.5 else x,y)]) for (x,y),r in G_])
mb.obj('巨干',[bk])
# 高处的枝叶（封顶）：叶团铺在 9–16 米，留几条缝让光下来
CL=[clump_ for clump_ in []]
from skyparts import clump
CP=[clump(k,[lf,lf2,lf][k],420,1.5,.17) if False else broadleaf(k+30,bk2,[lf,lf2][k%2],H=[9,11,8][k],R=[.16,.2,.14][k],per=40,L=.24,W=.14,levels=3,nb=(12,7,5),spread=.85,ratio=(.55,.5,.5),first=.25,up=.05,wob=.16) for k in range(3)]
n=520; P=np.stack([rg.uniform(-34,34,n),rg.uniform(-16,88,n),rg.uniform(7.2,12.5,n)],1); hole=fbm(P[:,0]*.16+9,P[:,1]*.16,3); P=P[hole>.40]; n=len(P); st=[scatter('树冠',CP,P,np.stack([rg.uniform(1.0,2.3,n),rg.normal(0,.5,n),rg.random(n)*6.28],1),rg.uniform(.7,1.15,n))]
x=rg.uniform(-32,32,260); y=rg.uniform(-14,90,260); k=np.abs(x-px(y))>4.2; x,y=x[k],y[k]; n=len(x); st.append(scatter('小树',CP,np.stack([x,y,H(x,y)-.1],1),np.stack([rg.normal(0,.06,n),rg.normal(0,.06,n),rg.random(n)*6.28],1),rg.uniform(.35,1.0,n)))
# 林下：蕨、灌木、草、落叶、石头、蘑菇
fs=[fern(k,fe,n=11,L=[.95,.75,1.15][k]) for k in range(3)]; gg=[grass(k,gr,26,.22,.08,.006) for k in range(3)]
def side(n,a,b,pw_=1.5,y0=-14,y1=80): y=rg.uniform(y0,y1,n); sd=np.where(rg.random(n)<.5,-1,1); d=a+(b-a)*rg.random(n)**pw_; x=px(y)+sd*(pw(y)+d); return np.stack([x,y,H(x,y)],1)
Q=side(5200,-.5,17,1.35); n=len(Q); st.append(scatter('蕨',fs,Q,np.stack([rg.normal(0,.14,n),rg.normal(0,.14,n),rg.random(n)*6.28],1),rg.uniform(.45,1.35,n)))
Q=side(17000,-1.7,12,1.2); Q=Q[fbm(Q[:,0]*.5,Q[:,1]*.5,3)>.46]; n=len(Q); st.append(scatter('草',gg,Q,np.stack([rg.normal(0,.14,n),rg.normal(0,.14,n),rg.random(n)*6.28],1),rg.uniform(.5,1.4,n)))
rk=pbr('石','rock',.6,1.,.08,.8,moss=1.,mossup=.42); Q=side(150,-.3,9,1.3); st.append(scatter('石',[rock(k,rk,flat=.65) for k in range(3)],Q-(0,0,.08),rg.random((150,3))*np.array((.4,.4,6.28)),rg.uniform(.15,.8,150)**1.2))
cm,ct=mat('菇帽'); ct.set(ct.b,'Base Color',(.62,.14,.05)); ct.set(ct.b,'Roughness',.35); sm,st_=mat('菇柄'); st_.set(st_.b,'Base Color',(.8,.74,.62))
mb=MB(); a=np.linspace(0,1,8); tube(mb,np.array([(0,0,z) for z in(0,.05,.10,.13)]),np.array([.022,.016,.015,.016]),10); tube(mb,np.array([(0,0,.115+.06*math.sin(q*1.571)) for q in a]),.075*np.cos(a*1.50)+.002,18,mi=1); mu=mb.obj('菇',[sm,cm]); proto([mu]); Q=side(260,-.4,2.6,1.2); n=len(Q); st.append(scatter('菇',[mu],Q,np.stack([rg.normal(0,.15,n),rg.normal(0,.15,n),rg.random(n)*6.28],1),rg.uniform(.7,1.9,n)))
# 出口的蕨叶帘
n=230; x=float(px(62))+rg.normal(0,1.7,n); y=63.+rg.normal(0,1.3,n); st.append(scatter('蕨帘',fs,np.stack([x,y,np.where(rg.random(n)<.5,rg.uniform(-.1,.7,n),rg.uniform(1.5,3.2,n))],1),np.stack([rg.normal(0,.6,n),rg.normal(0,.6,n),rg.random(n)*6.28],1),rg.uniform(.7,1.5,n)))
for o in st[0][:2]: o.visible_shadow=False # 只留三分之一的树冠挡光，地上才有大块光斑
for L in st:
    for o in L: o.cycles.use_motion_blur=False
# 镜头：秒 → 位置（从树冠下 25° 俯冲，0.6 秒后贴地拉平，逐渐加速）
CK=[(2.6,(.5,-15.5,7.2)),(3.0,(.4,-10.2,5.6)),(3.4,(.25,-4.6,3.3)),(3.75,(float(px(0)),0.,1.55)),(4.1,(float(px(5.5))+.2,5.5,.95)),(4.5,(float(px(13))-.5,13.,.92)),(4.9,(float(px(22)),22.,.98)),(5.25,(float(px(31)),31.,1.12)),(5.55,(float(px(39.5)),39.5,1.05)),(5.9,(float(px(50.5)),50.5,1.10)),(6.2,(float(px(60.5)),60.5,1.25)),(6.6,(float(px(75)),75.,1.5))]
LV=light_leaf(6.,.26); fr=range(F0-1,F1+2); Lp=lambda t:np.array(path(CK,t+.13))+np.array((.42*math.sin(t*3.0)+.25,.6,.20+.16*math.sin(t*4.4)-1.0*(1-float(ss(3.0,3.9,t)))))
for f in fr: t=f/FPS; key(LV,f,location=Lp(t),rotation_euler=(.7+.45*math.sin(t*4.4),.8*math.sin(t*3.6),t*2.4))
D=[];SZ=[]
for t in np.arange(2.7,6.7,.0030): D.append(Lp(t)+rg.normal(0,.12,3)*(1,2,1)); SZ.append(.0008+.0016*rg.random()**4)
dust('光尘',np.array(D),np.array(SZ),45); n=2600; y=rg.uniform(-8,66,n); dust('浮尘',np.stack([px(y)+np.sign(rg.random(n)-.5)*(.9+np.abs(rg.normal(0,2.4,n))),y,rg.uniform(.2,4.5,n)],1),.0010+.0022*rg.random(n)**3,9,(1,.86,.55))
# 蝴蝶：钻拱门的时候惊起来
bm=leafmat('蝶',(.05,.25,.70),(.12,.50,.95),.4,.35,.5,(1,1.2,1.4),.12); bm2=leafmat('蝶2',(.90,.45,.05),(.98,.68,.12),.4,.35,.4,(1.2,1,.7))
for k in range(20):
    a=np.array((ax_+rg.uniform(-1.9,1.9),AY+rg.uniform(-6.5,6.),rg.uniform(.15,1.2))); v=np.array((rg.uniform(-1.5,1.5),rg.uniform(3.,11.),rg.uniform(.5,2.2))); t0=(a[1]-31.)/25.+4.93+rg.uniform(-.12,.05); w=[]; pw_=np.array([(0,-.012,0),(.0,.015,0),(.045,.05,0),(.062,.03,0),(.05,0,0),(.055,-.03,0),(.03,-.05,0),(.008,-.025,0)])*rg.uniform(1.1,1.8)
    for sd in(-1,1): o=mesh('翅',pw_*np.array((sd,1,1)),[tuple(range(4)),(0,3,4,5),(0,5,6,7)],[bm,bm2][k%3==0]); w.append((o,sd))
    ph=rg.random()*6
    for f in fr:
        t=f/FPS; d=max(0,t-t0); q=a+v*d+np.array((.25*math.sin(t*6+ph)*min(1,d*3),0,.18*math.sin(t*9+ph)*min(1,d*3))); fl=math.sin(t*46+ph)*.95+.25 if d>0 else 1.1+.2*math.sin(t*3+ph)
        for o,sd in w: key(o,f,location=q,rotation_euler=(.35,-sd*fl,ph))
a_=np.linspace(0,2*np.pi,49); mesh('天幕',np.concatenate([np.stack([90*np.cos(a_),30+110*np.sin(a_),np.full(49,q_)],1) for q_ in(-5,60)]+[[(0,30,60)]]),[tuple((k,k+1,k+50,k+49)) for k in range(48)]+[(49+k,50+k,98) for k in range(48)],emis('天幕',(.95,1.,.80),1.5)); o_=bpy.data.objects['天幕']; o_.visible_diffuse=o_.visible_shadow=o_.visible_glossy=False
cl_=bpy.data.lights.new('随身','POINT'); cl_.energy=70.; cl_.color=(1.,.86,.62); cl_.shadow_soft_size=.8; clo=bpy.data.objects.new('随身',cl_); s.collection.objects.link(clo)
def tick(t,f):
    p=np.array(path(CK,t)); l=np.array(path(CK,t+.34)); l=l+np.array((0,1.5,.0)); e=float(ss(3.2,3.95,t)); l[2]=l[2]*e+(p[2]-2.6-.4*p[2])*(1-e)+.18*e; d=path(CK,t+.28)[0]-path(CK,t-.1)[0]; key(clo,f,location=p+np.array((-.5,-.6,.9))); return dict(p=p,l=l,fov=60+7*float(ss(4.8,6.2,t)),roll=float(-.085*d))
FOGD=float(os.environ.get('FOGD','130')); SHK=float(os.environ.get('SHK','.045'))
def shafts(im,z,f):
    """穿过树冠的晨光：几条宽窄不一的斜光，按景深一层层叠，近处的树干挡得住"""
    p,R,fov=cam_basis(cam); h,w=im.shape[:2]; a=4; hh,ww=h//a,w//a; D,n=rays(R,fov,ww,hh); d=cv2.resize(z,(ww,hh),interpolation=cv2.INTER_AREA)*n; acc=np.zeros((hh,ww),np.float32); u=np.array(unit(np.cross(SUN,(0,0,1.)))); v=np.cross(SUN,u); N_=30; far=46.
    for i in range(N_):
        q=(i+.5+.5*((f*7+i*3)%5)/5.)/N_; dd=far*q**1.4; P=p+D*dd; X=P@u; Y=P@v; g=np.clip((fbm(X*.42+3.,Y*.42,3)-.53)/.10,0,1)*np.clip(P[...,2]/1.2,0,1); acc+=(g*(d>dd)*(far*1.4*q**.4/N_)*math.exp(-dd/34.)).astype(np.float32)
    ph=(.35+1.0*np.clip(D@SUN.astype(np.float32),0,1)**3); acc=cv2.GaussianBlur(acc*ph,(0,0),1.6); return cv2.resize(acc,(w,h),interpolation=cv2.INTER_CUBIC)[...,None]
def thin(f): # 12-29 晚：雾随镜头往林子外面走越来越淡（用户要的）：深处 1，过了树根拱门开始收，到林边只剩不到两成
    return 1-.84*float(ss(100,141,f))
def comp(im,z,f,cam):
    K=thin(f)
    p,R,fov=cam_basis(cam); h,w=z.shape; D,n=rays(R,fov,w,h); z=cv2.GaussianBlur(cv2.medianBlur(np.minimum(z,300).astype(np.float32),5),(0,0),1.5); d=(z*n)[...,None]; ph=np.clip(D@SUN.astype(np.float32),0,1)[...,None]; q=np.exp(-np.maximum(d-5,0)/FOGD*K); hz=np.array((.60,.50,.19),np.float32)*(.30+1.4*ph**4)+np.array((.06,.12,.06),np.float32); return (im[...,:3]*q+hz*(1-q)+shafts(im,z,f)*(np.array((1.,.76,.40),np.float32)*K+np.array((1.,.93,.80),np.float32)*(1-K))*SHK*K).astype(np.float32)
if __name__=='__main__': go('wood',F0,F1,tick,cam,lambda f:dict(ev=.35+.46*(1-thin(f)),bl=.16,vig=.26,sat=1.12),blur=.26,comp=comp)
