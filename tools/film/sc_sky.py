"""04 天空之上（19.8–23.4 秒）：冲破云层 → 寂静 → 浮岛和天空树 → 树冠深处一点金光 → 跟着光之叶落下"""
from run import *
from edl import SKY as SM; F0,F1=463,576; clear(); s,cam=setup(spp=10,bounces=4,ao_dist=60); rg=np.random.default_rng(21); MAP=os.environ.get('MAP')=='1' # 章节地图的底图：金色的早晨，太阳在左边，树和云都有明暗面
SUN=np.array((-.80,-.12,.40) if MAP else (-.125,.94,.292)); SUN/=np.linalg.norm(SUN)
w,wt,_=sky(.34,math.atan2(SUN[0],SUN[1]),.20,sun=0.); sunlamp(SUN,13.,.01,(1,.74,.45)); sunlamp((.45,-.8,.30),3.4,.3,(.86,.88,1.)); sunlamp((-.72,-.42,.42),13.,.03,(1.,.82,.58))
if MAP:
    for o_ in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o_)
    sunlamp(SUN,9.5,.02,(1,.80,.50)); sunlamp((-.35,-.85,.40),2.6,.3,(1.,.90,.74)); sunlamp((.75,.35,.35),2.2,.3,(.62,.74,1.))
bark=pbr('古树皮','bark',.0135,1.,7.,.9,tint=(5.2,3.9,2.7) if MAP else (1.75,1.5,1.22),moss=.75,mossup=.50); lf=leafmat('冠叶',(.040,.085,.012),(.20,.21,.030),.50,var=.05); gold=leafmat('金叶',(.30,.22,.03),(.42,.34,.06),.5,var=.05)
from skyparts import *
if MAP: lf=leafmat('冠叶',(.075,.135,.018),(.36,.40,.055),.45,var=.05); gold=leafmat('金叶',(.60,.46,.04),(.95,.72,.10),.5,var=.05)
CL=[clump(k,[lf,lf,lf,gold][k]) for k in range(4)]
# 天空树（12-27 用户：不够壮观 → 重做，见 skytree.py）
import skytree; TP=np.array((40.,1760.,95.)); FP_,FS=skytree.build(TP,bark,CL,int(os.environ.get('SEED','4'))); n=len(FP_); scatter('树冠',CL,FP_,rg.random((n,3))*np.array((.5,.5,6.28)),FS,rg.choice(4,n,p=[.28,.28,.28,.16] if MAP else [.31,.31,.31,.07])); bark.displacement_method='BUMP'
BD=skytree.birds(21,(-300,930,398)); BE=skytree.birds(13,(330,980,420),seed=5)
# 浮岛
ir=pbr('岛岩','rock',.022,1.,2.6,.85,tint=(1.15,1.05,.92),moss=.95,mossup=.38)
def isle(seed,r):
    import bmesh; g=np.random.default_rng(seed); b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=6,radius=1); V=np.array([v.co for v in b.verts]); Fc=np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); q=V.copy(); n1=ridged(V[:,0]*1.6+seed,V[:,1]*1.6+V[:,2]*1.1,6); rad=1+.35*(fbm(V[:,0]*1.5+seed,V[:,1]*1.5,3)-.5)*2; low=np.clip(-V[:,2],0,1); rq=g.uniform(.75,1.15); xy=V[:,:2]*rad[:,None]*(1-.60*low**2.2)[:,None]*(1+.55*(n1-.4)*np.clip(1.2-V[:,2],0,1))[:,None]; z=np.where(V[:,2]>0,V[:,2]*.20+.42*(fbm(V[:,0]*1.6+seed*3,V[:,1]*1.6+seed,5)-.35)*np.clip(V[:,2]*2.5,0,1),-low**1.15*rq*(1+1.1*(n1-.4))); o=mesh('浮岛',np.concatenate([xy,z[:,None]],1)*r,Fc,ir); return o,np.concatenate([xy,z[:,None]],1)*r,V
IS=[(-640,960,238,40),(470,1010,262,50),(900,1700,400,84),(-800,1950,560,120),(345,880,214,12),(-330,1250,300,14),(-1350,2500,470,190),(1330,2700,430,200),(-1050,3700,620,95),(1500,4300,760,120),(620,3900,470,70),(-1900,4600,900,130),(150,190,176,15),(-190,330,292,19)]
if MAP: IS=[(-1110,1700,745,105),(1330,2000,905,100),(1180,3500,1700,110),(-560,2700,1420,80),(-330,1050,452,44),(330,1350,470,56),(700,2940,600,62),(-790,2740,520,58)]
tm=[]; TP2=[];TS=[]
if MAP: # 云海尽头的雪山，左右高、中间低，给树让位
    x_=np.linspace(-9000,9000,520); y_=np.linspace(6400,10500,150); X_,Y_=np.meshgrid(x_,y_); rd=ridged(X_*.00042+3.1,Y_*.00050+1.7,8); hm=(620+1650*np.clip(np.abs(X_)/4200,0,1)**1.1)*np.exp(-((Y_-8000)/1500)**2); Z_=-300+hm*(.35+1.25*rd)+700*rd*np.exp(-((Y_-8000)/1500)**2)
    mm,mt=mat('雪山'); up=mt.n('ShaderNodeSeparateXYZ',{0:mt.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; pz=mt.n('ShaderNodeSeparateXYZ',{0:mt.n('ShaderNodeNewGeometry').outputs['Position']}).outputs[2]; nz=mt.n('ShaderNodeTexNoise',{0:mt.n('ShaderNodeNewGeometry').outputs['Position'],2:.006,3:6.}).outputs[0]; k_=mt.math('MULTIPLY',mt.rng(mt.math('ADD',up,mt.math('MULTIPLY',nz,.5)),.80,1.0),mt.rng(pz,100.,500.)); mt.set(mt.b,'Base Color',mt.mix(k_,(.10,.13,.22),(.92,.94,1.))); mt.set(mt.b,'Roughness',.9)
    i_=np.arange(X_.size).reshape(X_.shape); mesh('雪山',np.stack([X_,Y_,Z_],-1).reshape(-1,3),np.stack([i_[:-1,:-1],i_[:-1,1:],i_[1:,1:],i_[1:,:-1]],-1).reshape(-1,4),mm)
    for n_,c_,sd_ in((15,(-640,900,770),3),(9,(560,1000,1010),7),(7,(-300,600,360),9)): skytree.birds(n_,c_,seed=sd_)
wf,wn_=mat('细瀑'); wn_.set(wn_.b,'Base Color',(.9,.93,.96)); nz_=wn_.n('ShaderNodeTexNoise',{0:wn_.n('ShaderNodeMapping',{0:wn_.n('ShaderNodeTexCoord').outputs['Object'],3:(.5,.5,.03)}),2:1.,3:5.}); wn_.set(wn_.b,'Alpha',wn_.rng(nz_,.42,.68,0,.8))
for k,(x,y,z,r) in enumerate(IS):
    o,Vv,U=isle(k+3,r); o.location=(x,y,z); o.rotation_euler=(0,0,k*1.7); top=np.where((U[:,2]>.25))[0]; n=min(len(top),int(40+r*1.3)); ii=rg.choice(top,n,False); M=np.array(Euler((0,0,k*1.7)).to_matrix()); TP2.append(Vv[ii]@M.T+(x,y,z+r*.03)); TS.append(rg.uniform(.35,.8,n)*(r/90)**.55*(1.5 if MAP else .95))
    for j in range(7): # 岛底垂根
        q=Vv[rg.choice(np.where(U[:,2]<-.35)[0])]@M.T+(x,y,z); u=np.linspace(0,1,8)[:,None]; m2=MB(); tube(m2,q+np.array((rg.normal(0,.1)*r,rg.normal(0,.1)*r,-r*rg.uniform(.3,.8)))*u,np.linspace(r*.012,r*.002,8),5); m2.obj('垂根',[bark])
    if MAP or k in(0,1,2,3,6,7): m2=MB(); u=np.linspace(0,1,24)[:,None]; e=Vv[np.argmin(np.abs(U[:,2]-.05)+np.abs(U[:,1]+.95)*2)]@M.T+(x,y,z+r*.04); tube(m2,e+np.array((0,-r*.10,-r*2.2))*np.concatenate([u*0,u**.5,u**1.3],1)*np.array((1,1,1)),np.linspace(r*.010,r*.038,24),8); q=m2.obj('细瀑',[wf]); q.visible_shadow=False
TP2=np.concatenate(TP2); scatter('岛树',CL[:3],TP2+np.array((0,0,2.)),rg.random((len(TP2),3))*np.array((.4,.4,6.28)),np.concatenate(TS))
# 树冠深处的金光
gp=TP+np.array((-30.,-160.,770.)); gl=bpy.data.lights.new('心',type='POINT'); gl.color=(1,.62,.2); gl.shadow_soft_size=26; go_=bpy.data.objects.new('心',gl); s.collection.objects.link(go_); go_.location=gp; L=light_leaf(1.,42.); L.location=gp+np.array((0,-60,0)); L.rotation_euler=(1.3,.5,.4); hm=L.data.materials[0]; es=hm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; hm.node_tree.links.remove(es.links[0])
FL=light_leaf(18.,.9); FL2=light_leaf(6.5,.5); FD=[]
import flight
if MAP: flight.SUNC.update(suncol=(4.4,2.95,1.65),top=(.17,.26,.58),bot=(.085,.14,.40))
from flight import CK,par,SUNC,subs,EV,tw,wisps,curtain,dive,P as FP
pulse=lambda t:sum(a*math.exp(-((t-c)/.13)**2) for c,a in((22.12,.8),(22.36,1.)))
Lf=lambda t:np.array(path(CK,min(t,23.6)))+np.array((1.6*math.sin(t*2.6)+.5,14-5.*ss(22.5,23.2,t),6.2-12*(t-22.45)))
def lead(t): # 光之叶在云里一路领着镜头，出了云继续往前飞进树冠深处（随后那里的金光闪一下）
    a=FP(t)+np.array((-1.6+1.3*math.sin(t*3.),13.,2.4+.9*math.sin(t*4.))); q=float(ss(20.30,21.75,t))**1.25; return a*(1-q)+(gp+np.array((0,-60,0)))*q
def tick(t,f):
    p=np.array((40.,-760.,470.)) if MAP else FP(t); k=pulse(t); key(gl,f,energy=5.5e7*k+6e5); es.default_value=22*k; es.keyframe_insert('default_value',frame=f); away=np.array((0,-9000.,0)); [key(o,f,location=q,rotation_euler=(.6+.5*math.sin(t*4),.8*math.sin(t*3.3),t*2.2)) for o,q in((FL,away if t>22.3 else lead(t)),(FL2,Lf(t) if t>22.3 else away))]; key(FL,f,rotation_euler=(.6+.5*math.sin(t*4),.8*math.sin(t*3.3),t*2.2))
    [key(o,f,location=(30*(t-20.5),11*(t-20.5),3.2*(t-20.5))) for o in(BD,BE)]
    if MAP: return dict(p=p,l=np.array((40.,1760.,560.)),fov=58.,roll=0.)
    l=np.array(path([(19.2,(150,-600,-20)),(19.75,(110,-300,70)),(20.1,(80,100,190)),(20.45,(60,1760,560)),(20.9,(48,1760,600)),(21.5,(40,1760,670)),(22.7,(34,1760,690)),(23.1,(18,1700,170)),(23.4,(5,1100,-60))],tw(t))); return dict(p=p,l=l,fov=float(64+13*ss(20.6,22.2,tw(t))),roll=float(-.10*(1-ss(19.6,20.7,tw(t)))+.045*math.sin((t-20.7)*1.1)*ss(20.7,21.2,t)))
def shafts(im,al,p,R,fov,k):
    """太阳从树冠缝里漏出来的光束（屏幕上朝太阳方向做放射模糊）"""
    import cv2; h,w=im.shape[:2]; q=R.T@SUN; tn=math.tan(math.radians(fov)/2)
    if q[2]<.2 or k<=0: return im
    sx,sy=(q[0]/q[2]/tn+1)/2*w/4,(1-q[1]/q[2]/tn*w/h)/2*h/4; sx,sy=float(sx),float(sy); a=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA); o=cv2.resize(al,(w//4,h//4),interpolation=cv2.INTER_AREA); Y,X=np.mgrid[0:h//4,0:w//4].astype(np.float32); d=np.sqrt((X-sx)**2+(Y-sy)**2)/(w/4); m=(np.minimum(a.mean(-1),3.)*(1-o)*np.exp(-(d/.16)**2)).astype(np.float32); acc=np.zeros_like(m); n=48
    for i in range(n): s_=1-.92*i/n; acc+=cv2.remap(m,sx+(X-sx)*s_,sy+(Y-sy)*s_,cv2.INTER_LINEAR)*(1-i/n)**.6
    acc=cv2.GaussianBlur(acc/n,(0,0),1.6)*np.exp(-d*1.7); return im+cv2.resize(acc,(w,h),interpolation=cv2.INTER_CUBIC)[...,None]*np.array((1.,.72,.42),np.float32)*k
def comp(im,z,f,cam):
    from cloud import clouds; f_=f; f=SM(f); t=f/24.; p,R,fov=cam_basis(cam); h,w=z.shape; D,n=rays(R,fov,w,h); bg=skybg(D,SUN,(1.10,.74,.46),(.035,.20,.66),(1.9,1.05,.45),.42,(2,2,2),soft=True) if MAP else skybg(D,SUN,(1.10,.62,.30),(.045,.16,.52),(2.6,1.15,.30),.20,(26,17,9),soft=True); al=im[...,3].copy(); d=np.where(al>.02,z*n,1e9).astype(np.float32); o=with_clouds(im,z,p,R,fov,bg,((.62,.60,.72) if MAP else (.55,.40,.34)),1/15000. if MAP else 1/11000.,sub=subs(t),sun=tuple(SUN),t=20.8 if f<500 else t,seed=f_,**{**SUNC,'steps':170 if t<22.35 else 380,'suncol':tuple(np.array(SUNC['suncol'])*.48)},**par(t))
    if t>20.2: # 绕着树身的云带：只留 1250 米以外的，近处的会挡镜头
        T=np.ones((h,w,1),np.float32); C=np.zeros((h,w,3),np.float32)
        for z0,z1,sc,cv,dn in(((1250.,1900.,1700.,.30,.0040),) if MAP else ((452.,486.,1050.,.50,.0041),(604.,626.,820.,.45,.0036))): # 两层薄云，平着看过去就是一条条长云带；树身要露得出来
            q=dict(sun=tuple(SUN),t=t,seed=11,**(dict(suncol=(4.2,2.9,1.8),top=(.26,.34,.62),bot=(.17,.23,.48)) if MAP else dict(suncol=(1.9,1.25,.75),top=(.22,.28,.42),bot=(.13,.15,.22))),steps=190,wind=5.,z0=z0,z1=z1,scale=sc,cover=cv,dens=dn,ds=60.,da=.34,far=15000. if MAP else 4200.); cn=clouds(w,h,p,R,fov,np.minimum(d,float(np.hypot(*(TP-p)[:2]))+780.),**q); cf=clouds(w,h,p,R,fov,d,**q); T1=np.clip(cf[...,3:]/np.maximum(cn[...,3:],.02),0,1); C1=np.maximum(cf[...,:3]-cn[...,:3],0)/np.maximum(cn[...,3:],.05); C=C*T1+C1; T=T*T1
        k=float(ss(20.25,20.6,t)); o=o*(1-k+k*T)+k*C
    o=dive(o,t)
    return wisps(curtain(shafts(o,al,p,R,fov,.75*float(ss(20.3,20.9,t))),t),t)
go('sky3',F0,F1,lambda t,f:tick(SM(f)/24.,f),cam,lambda f:dict(ev=(-.05 if MAP else 0)+EV(SM(f)/24.)+.10*float(ss(20.3,20.8,SM(f)/24.)),bl=.14,vig=0. if MAP else .25,sat=1.42 if MAP else 1.28,look='AgX - High Contrast'),blur=0.,comp=comp)
