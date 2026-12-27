"""04 天空之上（19.8–23.4 秒）：冲破云层 → 寂静 → 浮岛和天空树 → 树冠深处一点金光 → 跟着光之叶落下"""
from run import *
F0,F1=474,562; clear(); s,cam=setup(spp=10,bounces=4,ao_dist=60); rg=np.random.default_rng(21); SUN=np.array((-.60,.62,.27)); SUN/=np.linalg.norm(SUN)
w,wt,_=sky(.34,math.atan2(SUN[0],SUN[1]),.20,sun=0.); sunlamp(SUN,13.,.01,(1,.74,.45)); sunlamp((.5,-.8,.5),1.1,.3,(.75,.85,1.))
bark=pbr('古树皮','bark',.035,1.,2.2,.9,tint=(1.5,1.35,1.15),moss=.7,mossup=.55); lf=leafmat('冠叶',(.030,.080,.014),(.13,.17,.030),.45,var=.05); gold=leafmat('金叶',(.30,.22,.03),(.42,.34,.06),.5,var=.05)
from skyparts import *
CL=[clump(k,[lf,lf,lf,gold][k]) for k in range(4)]
# 天空树：局部单位 ×S 米
S=25.; TP=np.array((40.,900.,138.)); mb,tips=branches(np.random.default_rng(int(os.environ.get('SEED','8'))),11.,1.25,spread=1.0,levels=3,first=.30,nb=(14,8,6),ratio=(.86,.55,.5),up=.085,wob=.17,sides=(40,14,8,5),flare=1.55,tuck=True)
P=[];SC=[]
for T,_ in tips:
    for q in(.45,.75,1.): i=min(int(q*(len(T)-1)),len(T)-1); P.append(T[i]+rg.normal(0,.16,3)); SC.append(rg.uniform(.45,1.05))
P=np.array(P)
for k in range(17): # 垂进云雾的根
    a=k*6.283/17+rg.normal(0,.12); t=np.linspace(0,1,22)[:,None]; r=rg.uniform(1.6,3.6); d=np.array((math.cos(a),math.sin(a),0)); q=d*(.75+r*t**.8)+np.array((0,0,1.))*(1.5*(1-t)**3-rg.uniform(5,9)*t**1.5)+np.cumsum(rg.normal(0,.05,(22,3)),0); tube(mb,q,np.linspace(.48,.03,22)*rg.uniform(.7,1.2),14,bumps=.2)
    for j in range(5): i=rg.integers(6,18); u=np.linspace(0,1,10)[:,None]; tube(mb,q[i]+(rg.normal(0,.7,3)*np.array((1,1,0))+np.array((0,0,-rg.uniform(1.5,4))))*u**1.1+np.cumsum(rg.normal(0,.03,(10,3)),0),np.linspace(.09,.012,10),6)
tr=mb.obj('天空树',[bark]); tr.scale=(S,)*3; tr.location=TP; scatter('树冠',CL,P*S+TP,rg.random((len(P),3))*np.array((.5,.5,6.28)),np.array(SC)*1.15,rg.choice(4,len(P),p=[.31,.31,.30,.08]))
tr.data.materials[0].displacement_method='BUMP'
# 浮岛
ir=pbr('岛岩','rock',.022,1.,2.6,.85,tint=(1.15,1.05,.92),moss=.95,mossup=.38)
def isle(seed,r):
    import bmesh; g=np.random.default_rng(seed); b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=6,radius=1); V=np.array([v.co for v in b.verts]); Fc=np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); q=V.copy(); n1=ridged(V[:,0]*1.6+seed,V[:,1]*1.6+V[:,2]*1.1,6); rad=1+.35*(fbm(V[:,0]*1.5+seed,V[:,1]*1.5,3)-.5)*2; low=np.clip(-V[:,2],0,1); rq=g.uniform(.75,1.15); xy=V[:,:2]*rad[:,None]*(1-.60*low**2.2)[:,None]*(1+.55*(n1-.4)*np.clip(1.2-V[:,2],0,1))[:,None]; z=np.where(V[:,2]>0,V[:,2]*.20+.42*(fbm(V[:,0]*1.6+seed*3,V[:,1]*1.6+seed,5)-.35)*np.clip(V[:,2]*2.5,0,1),-low**1.15*rq*(1+1.1*(n1-.4))); o=mesh('浮岛',np.concatenate([xy,z[:,None]],1)*r,Fc,ir); return o,np.concatenate([xy,z[:,None]],1)*r,V
IS=[(-430,760,235,92),(392,590,196,62),(-330,1900,470,170),(640,1350,370,125),(-980,1600,330,150),(150,190,176,17),(-190,330,292,22)]
tm=[]; TP2=[];TS=[]
wf,wn_=mat('细瀑'); wn_.set(wn_.b,'Base Color',(.9,.93,.96)); nz_=wn_.n('ShaderNodeTexNoise',{0:wn_.n('ShaderNodeMapping',{0:wn_.n('ShaderNodeTexCoord').outputs['Object'],3:(.5,.5,.03)}),2:1.,3:5.}); wn_.set(wn_.b,'Alpha',wn_.rng(nz_,.42,.68,0,.8))
for k,(x,y,z,r) in enumerate(IS):
    o,Vv,U=isle(k+3,r); o.location=(x,y,z); o.rotation_euler=(0,0,k*1.7); top=np.where((U[:,2]>.25))[0]; n=min(len(top),int(40+r*1.3)); ii=rg.choice(top,n,False); M=np.array(Euler((0,0,k*1.7)).to_matrix()); TP2.append(Vv[ii]@M.T+(x,y,z+r*.03)); TS.append(rg.uniform(.35,.8,n)*(r/90)**.55*.95)
    for j in range(7): # 岛底垂根
        q=Vv[rg.choice(np.where(U[:,2]<-.35)[0])]@M.T+(x,y,z); u=np.linspace(0,1,8)[:,None]; m2=MB(); tube(m2,q+np.array((rg.normal(0,.1)*r,rg.normal(0,.1)*r,-r*rg.uniform(.3,.8)))*u,np.linspace(r*.012,r*.002,8),5); m2.obj('垂根',[bark])
    if k in(0,3,1): m2=MB(); u=np.linspace(0,1,24)[:,None]; e=Vv[np.argmin(np.abs(U[:,2]-.05)+np.abs(U[:,1]+.95)*2)]@M.T+(x,y,z+r*.04); tube(m2,e+np.array((0,-r*.10,-r*2.2))*np.concatenate([u*0,u**.5,u**1.3],1)*np.array((1,1,1)),np.linspace(r*.010,r*.038,24),8); q=m2.obj('细瀑',[wf]); q.visible_shadow=False
TP2=np.concatenate(TP2); scatter('岛树',CL[:3],TP2+np.array((0,0,2.)),rg.random((len(TP2),3))*np.array((.4,.4,6.28)),np.concatenate(TS))
# 树冠深处的金光
gp=TP+np.array((-1.0,-3.2,8.6))*S; gl=bpy.data.lights.new('心',type='POINT'); gl.color=(1,.62,.2); gl.shadow_soft_size=8; go_=bpy.data.objects.new('心',gl); s.collection.objects.link(go_); go_.location=gp; L=light_leaf(1.,14.); L.location=gp+np.array((0,-26,0)); L.rotation_euler=(1.3,.5,.4); hm=L.data.materials[0]; es=hm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; hm.node_tree.links.remove(es.links[0])
FL=light_leaf(9.,.9); FD=[]
CK=[(19.7,(60,-420,-40)),(20.1,(50,-330,60)),(20.42,(40,-262,132)),(20.80,(36,-212,222)),(21.4,(30,-170,262)),(22.6,(10,-95,276)),(23.05,(0,-72,252)),(23.35,(-6,-70,170)),(23.6,(-8,-60,60))]
pulse=lambda t:sum(a*math.exp(-((t-c)/.13)**2) for c,a in((22.12,.8),(22.36,1.)))
Lf=lambda t:np.array(path(CK,min(t,23.6)))+np.array((1.6*math.sin(t*2.6)+.5,14-5.*ss(22.5,23.2,t),6.2-12*(t-22.45)))
def tick(t,f):
    p=np.array(path(CK,t)); k=pulse(t); key(gl,f,energy=3.2e6*k+4e4); es.default_value=22*k; es.keyframe_insert('default_value',frame=f); key(FL,f,location=Lf(t) if t>22.3 else (0,-900,0),rotation_euler=(.6+.5*math.sin(t*4),.8*math.sin(t*3.3),t*2.2))
    l=np.array(path([(19.7,(50,300,330)),(20.6,(40,700,420)),(21.2,(34,900,335)),(22.7,(26,900,310)),(23.1,(18,700,120)),(23.4,(5,30,-60))],t)); return dict(p=p,l=l,fov=float(56-3*ss(20.9,22.8,t)),roll=.05*math.sin(t*1.3))
def comp(im,z,f,cam):
    p,R,fov=cam_basis(cam); h,w=z.shape; D,_=rays(R,fov,w,h); bg=skybg(D,SUN,(1.10,.62,.30),(.045,.16,.52),(2.6,1.15,.30),.42,(60,40,20)); return with_clouds(im,z,p,R,fov,bg,(.80,.50,.30),1/9000.,sun=tuple(SUN),t=f/24.,wind=5.,seed=f,cover=.72,steps=160,suncol=(4.2,2.7,1.45),top=(.20,.28,.48),bot=(.10,.13,.24))
go('sky',F0,F1,tick,cam,lambda f:dict(ev=.0,bl=.14,vig=.25,sat=1.28,look='AgX - High Contrast'),blur=0.,comp=comp)
