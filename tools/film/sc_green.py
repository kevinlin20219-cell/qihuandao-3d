"""03b 玻璃温室（13.3–15.9 秒）：嫩芽破土 → 花朵依次盛开 → 钻进一朵粉色大花"""
from run import *
F0,F1=311,384; clear(); s,cam=setup(spp=8,bounces=5,ao_dist=5); s.cycles.transparent_max_bounces=16; rg=np.random.default_rng(8); SUN=np.array((-.62,.40,.68)); SUN/=np.linalg.norm(SUN)
envimg(FW+'/hill_sky.hdr',1.15,-math.pi/2); sunlamp(SUN,13.,.01,(1,.88,.70)); sunlamp((.4,-.7,.6),1.6,.6,(.85,.95,1.))
# 房子：铸铁骨架 + 玻璃
ir,it=mat('铸铁'); it.set(it.b,'Base Color',(.62,.68,.62)); it.set(it.b,'Roughness',.45); it.set(it.b,'Metallic',.15); W2,H1,H2,Y0,Y1=4.6,3.4,6.2,-7.,26.; mb=MB(); T=lambda a,b,r=.035,k=6: tube(mb,np.array([a,(np.array(a)+np.array(b))/2,b]),np.full(3,r),k)
for y in np.arange(Y0,Y1+.1,1.5):
    big=int(round((y-Y0)/1.5))%2==0; r=.05 if big else .025; a=np.linspace(0,math.pi,17); tube(mb,np.stack([-W2*np.cos(a),a*0+y,H1+(H2-H1)*np.sin(a)],1),np.full(17,r),6)
    for sx in(-1,1): T((sx*W2,y,0),(sx*W2,y,H1),r)
for a in np.linspace(0,math.pi,9): T((-W2*math.cos(a),Y0,H1+(H2-H1)*math.sin(a)),(-W2*math.cos(a),Y1,H1+(H2-H1)*math.sin(a)),.024)
for z in(.7,1.6,2.5): 
    for sx in(-1,1): T((sx*W2,Y0,z),(sx*W2,Y1,z),.022)
for x in np.linspace(-W2,W2,9): T((x,Y1,0),(x,Y1,H1+(H2-H1)*math.sqrt(max(0,1-(x/W2)**2))),.03)
for z in(1.2,2.4,3.6,4.8): w_=W2*math.sqrt(max(0,1-max(0,(z-H1)/(H2-H1))**2)); T((-w_,Y1,z),(w_,Y1,z),.025)
mb.obj('骨架',[ir]); gm,gt=mat('玻璃'); fr_=gt.n('ShaderNodeFresnel',{0:1.45}); nz=gt.n('ShaderNodeTexNoise',{2:.8,3:5.}); gl=gt.n('ShaderNodeBsdfGlossy',{0:(1,1,1),1:.03}); mx=gt.n('ShaderNodeMixShader',{0:gt.math('MULTIPLY',fr_,.8),1:gt.n('ShaderNodeBsdfTransparent',{0:gt.mix(gt.rng(nz,.4,.75,0,.35),(.93,.98,.95),(.70,.80,.74))}),2:gl}); gt.set(gt.out,0,mx)
a=np.linspace(0,math.pi,17); pr=[(-W2,0)]+[(-W2*math.cos(q),H1+(H2-H1)*math.sin(q)) for q in a]+[(W2,0)]; V=[];
for x,z in pr: V+=[(x,Y0,z),(x,Y1,z)]
o=mesh('玻璃',V,np.array([(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)]),gm); o.visible_shadow=False
# 地：花床 + 石板
soil=pbr('土','soil',1.3,1.,.035,.95,tint=(.75,.7,.65)); hb=lambda x,y:.10*(fbm(x*2.2,y*2.2,5)-.5)*2+.035*(fbm(x*14,y*14,4)-.5)*2+.10*np.exp(-(x/1.2)**4)-.12*ss(1.55,1.75,np.abs(x)); grid(dense(-2,2,.012,.05,0,.6),np.concatenate([np.arange(-2.6,-.9,.012),np.arange(-.9,22,.05)]),hb,soil,'床'); st=pbr('石板','rock',.8,.7,.02,.7,tint=(1.25,1.2,1.1)); V=[];F=[]
for sx in(-1,1):
    for y in np.arange(Y0,Y1,.62):
        for q in(0,1): o=rock(int(rg.integers(9999)),st,3,.12,.12,cuts=14,link=True); o.scale=(.36,.33,.30); o.location=(sx*(2.15+q*.70),y+rg.normal(0,.02),-.035); o.rotation_euler=(0,0,rg.normal(0,.12))
mesh('地',[(-9,-9,-.10),(9,-9,-.10),(9,28,-.10),(-9,28,-.10)],[(0,1,2,3)],soil)
# 植物
lf=leafmat('叶',(.03,.10,.015),(.10,.19,.03),.45); fe=leafmat('蕨',(.03,.10,.014),(.10,.19,.03),.45); big=leafmat('大叶',(.025,.09,.02),(.07,.16,.035),.4,.3,.5)
def broad(seed,n=11,L=.8,w=.34):
    g=np.random.default_rng(seed); mb=MB(); a=np.arange(n)*2.4+g.normal(0,.2,n); e=g.uniform(.5,1.2,n); P=np.stack([np.cos(a)*.05,np.sin(a)*.05,g.uniform(.02,.25,n)],1); D=np.stack([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)],1); S=[P[k]+D[k]*np.linspace(0,.45,6)[:,None]*L for k in range(n)]
    for q in S: tube(mb,q,np.linspace(.010,.006,6),5)
    blades(mb,np.array([q[-1] for q in S]),unit(D+np.array((0,0,-.15))),np.stack([-np.cos(a)*.5,-np.sin(a)*.5,np.ones(n)],1),L*g.uniform(.7,1.1,n),w*g.uniform(.8,1.1,n),g,0,.18,.45,((0,.05),(.06,.45),(.16,.82),(.32,1.),(.55,.92),(.78,.58),(.92,.24),(1,.02))); return mb.obj('大叶',big,link=False)
pl=[fern(k,fe,10,.75) for k in range(3)]+[broad(k) for k in range(3)]; n=230; x=np.sign(rg.random(n)-.5)*rg.uniform(3.35,4.4,n); y=rg.uniform(-3,25,n); scatter('两侧',pl,np.stack([x,y,rg.uniform(-.05,.9,n)],1),np.stack([rg.normal(0,.15,n),rg.normal(0,.15,n),rg.random(n)*6.28],1),rg.uniform(.7,1.5,n)); n=80; scatter('垂藤',pl[:3],np.stack([rg.uniform(-3.6,3.6,n),rg.uniform(3,25,n),rg.uniform(4.0,5.4,n)],1),np.stack([math.pi+rg.normal(0,.3,n),rg.normal(0,.3,n),rg.random(n)*6.28],1),rg.uniform(.8,1.5,n)); n=170; sm=[fern(9,fe,9,.24),fern(10,fe,8,.2),grass(3,lf,20,.12,.04,.005)]; x=rg.uniform(-1.6,1.6,n); y=rg.uniform(1.2,22,n); k=np.abs(x)>.35; scatter('矮叶',sm,np.stack([x[k],y[k],hb(x[k],y[k])],1),np.stack([rg.normal(0,.1,k.sum()),rg.normal(0,.1,k.sum()),rg.random(k.sum())*6.28],1),rg.uniform(.7,1.5,k.sum()))
# 会开的花：三个形状键（花苞 → 半开 → 盛开）
def petalmat(name,a,b,c,tr=.5):
    m,t=mat(name); u=t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeUVMap',uv_map='uv')}); v=u.outputs[1]; fib=t.n('ShaderNodeTexNoise',{0:t.n('ShaderNodeMapping',{0:t.n('ShaderNodeUVMap',uv_map='uv'),3:(26.,1.6,1.)}),2:1.,3:4.}).outputs[0]; k=t.ramp(t.math('ADD',v,t.math('MULTIPLY',t.math('SUBTRACT',fib,.5),.30)),[(0.,c),(.30,a),(1.,b)]); t.set(t.b,'Base Color',k); t.set(t.b,'Roughness',.5); t.set(t.b,'Specular IOR Level',.25); t.set(t.b,'Sheen Weight',.25); t.set(t.b,'Normal',t.n('ShaderNodeBump',{'Strength':.25,'Distance':.004,'Height':fib})); x=t.n('ShaderNodeMixShader',{0:tr,1:t.b,2:t.n('ShaderNodeBsdfTranslucent',{0:t.mix(1.,k,(1.25,1.05,1.05),'MULTIPLY')})}); t.set(t.out,0,x); return m
def bloom_flower(seed,m,mc,R=.13,layers=((9,1.,1.12),(8,.80,.80),(6,.58,.48)),wid=.42,nu=9,nv=13,stem=.42):
    g=np.random.default_rng(seed); u=np.linspace(-1,1,nu); v=np.linspace(0,1,nv); U,Vv=np.meshgrid(u,v); prof=(np.sin(np.pi*np.clip(Vv,0,1)**.62*.93+.07)**.8)*(1-.10*(Vv>.9)*(1-np.abs(U))); S=[]
    def build(o_):
        out=[]
        for li,(n,sc,op) in enumerate(layers):
            for k in range(n):
                q=np.random.default_rng(seed*100+li*20+k); a=2*np.pi*(k+li*.5)/n+q.normal(0,.06); L=R*sc*q.uniform(.92,1.08); t0=.10; t1=op*q.uniform(.88,1.1); th=t0*(1-o_)+t1*o_; cu=(1.05*(1-o_)-.55*o_*op); ang=th-cu*(Vv-.5)*.9; dr=np.cumsum(np.sin(ang),0)/nv*L; dz=np.cumsum(np.cos(ang),0)/nv*L; w=U*prof*L*wid*(1-.25*(1-o_)); cup=(.55*(1-o_)+.16*o_)*np.abs(U)**2*prof*L*wid; r=dr+.012*R/.13-cup*np.cos(ang)*1.; z=dz+cup*np.sin(ang)+.006*np.sin(U*7+k)*Vv*o_*R/.13; x=np.cos(a)*r-np.sin(a)*w*(1 if 1 else 0); y=np.sin(a)*r+np.cos(a)*w; out.append(np.stack([x,y,z],-1).reshape(-1,3))
        return np.concatenate(out)
    nP=sum(l[0] for l in layers); i=np.arange(nu*nv).reshape(nv,nu); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); F=np.concatenate([f+k*nu*nv for k in range(nP)]); uv=np.tile(np.stack([U*.5+.5,Vv],-1).reshape(-1,2),(nP,1)); o=mesh('花',build(0.),F,m,uv=uv); o.shape_key_add(name='b')
    for nm,q in(('h',.5),('o',1.)): kb=o.shape_key_add(name=nm); kb.data.foreach_set('co',build(q).astype(np.float32).ravel())
    mb=MB(); n=70 # 花蕊
    for k in range(n): q=math.sqrt(k/n); a=k*2.39996; d=np.array((math.cos(a)*q*.75,math.sin(a)*q*.75,1.)); d/=np.linalg.norm(d); h=R*.36*g.uniform(.8,1.1); tube(mb,np.array([d*h*t_ for t_ in(0,.5,.93,.95,.975,1.0,1.025,1.05,1.06)]),np.array([.0011,.0011,.0009,.0021,.0029,.0032,.0028,.0018,.0002])*R/.13,14 if R>.5 else 6)
    c=mb.obj('蕊',mc); c.parent=o; mb=MB(); t_=np.linspace(0,1,10)[:,None]; tube(mb,np.array((g.normal(0,.03),g.normal(0,.03),-stem))*t_+np.array((.03,0,0))*np.sin(t_*3),np.full(10,.0045*R/.13),7); blades(mb,np.tile((0,0,-stem*.55),(3,1))+g.normal(0,.05,(3,3)),unit(np.stack([np.cos(np.arange(3)*2.1+seed),np.sin(np.arange(3)*2.1+seed),np.full(3,.5)],1)),np.tile((0,0,1.),(3,1)),.20,.075,g,0,.2,.4); e=mb.obj('茎',lf); e.parent=o; return o
yl,yt=mat('蕊'); yt.set(yt.b,'Base Color',(.85,.52,.06)); PM=[petalmat('粉',(.88,.33,.46),(.95,.66,.72),(.97,.86,.62)),petalmat('白',(.92,.88,.86),(.96,.93,.90),(.85,.80,.35)),petalmat('珊瑚',(.90,.25,.13),(.96,.50,.30),(.95,.75,.30)),petalmat('紫',(.42,.20,.70),(.66,.48,.88),(.90,.85,.70)),petalmat('黄',(.95,.62,.08),(.98,.80,.28),(.90,.45,.05))]
FL=[]; camy=lambda t:path([(14.15,-1.9),(14.6,.3),(15.0,3.2),(15.35,6.2),(15.62,8.3)],t)
for k in range(64):
    y=.2+k*.125+rg.normal(0,.05); x=(1 if k%2 else -1)*(.34+.95*rg.random()**1.1); R=rg.uniform(.10,.17); h=rg.uniform(.32,.62); o=bloom_flower(k,PM[[0,1,2,3,0,4,1][k%7]],yl,R,stem=h); o.location=(x,y,hb(np.array([x]),np.array([y]))[0]+h); o.rotation_euler=(rg.normal(-.30,.15)*0+.45,-.5*np.sign(x)*rg.uniform(.3,.9),rg.random()*.6); FL.append((o,y,rg.uniform(.85,1.1)))
BF=bloom_flower(500,petalmat('大粉',(.86,.24,.40),(.95,.60,.70),(.99,.90,.66),.55),yl,.95,((9,1.,1.05),(9,.86,.80),(8,.66,.52)),.40,17,25,stem=1.2); BF.location=(0,10.0,1.22); BF.rotation_euler=(1.22,0,0)
o=pl[3].copy(); s.collection.objects.link(o); o.location=(0,10.35,-.05); o.scale=(1.5,1.5,1.25); o=pl[4].copy(); s.collection.objects.link(o); o.location=(.3,10.6,-.05); o.scale=(1.7,1.7,1.1)
# 嫩芽
def sprout(g_): # g_ 0..1。弯着脖子顶出土、慢慢伸直；土里还有一截竖直的根，叶柄插进茎里
    mb=MB(); n=22; h=.006+.133*g_; hk=1-float(ss(.30,.85,g_)); t=np.linspace(0,1,n); th=.16*np.sin(t*4.2)*(.4+.6*g_)+hk*1.75*ss(.45,1.,t); st=np.stack([np.sin(th),0*t,np.cos(th)],1)*h/(n-1); q=np.concatenate([[(0,0,0)],np.cumsum(st[1:],0)]); rt=np.stack([np.zeros(6),np.zeros(6),np.linspace(-.12,-.006,6)],1); P=np.concatenate([rt,q])+np.array((0,-1.62,0)); k_=.62+.38*g_
    R0=np.concatenate([np.full(6,.0044),np.linspace(.0044,.0031,n)]); R0[-3:]*=np.array((.95,.78,.42)); tube(mb,P,R0*k_,14); e=P[-1]; an0=float(th[-1]); T_=np.array((np.sin(an0),0,np.cos(an0))); R_=np.array([[np.cos(an0),0,np.sin(an0)],[0,1,0],[-np.sin(an0),0,np.cos(an0)]]); op=float(ss(.45,1.,g_))*1.15+.05; sz=.020+.064*float(ss(.25,1.,g_))
    for sg in(-1,1):
        u=np.linspace(-1,1,9); v=np.linspace(0,1,18); U,Vv=np.meshgrid(u,v); w=np.sin(np.pi*np.clip((Vv-.10)/.90,0,1)**.8)**.75*.36*sz; w=np.maximum(w,.0021*k_*(1-ss(.80,1.,Vv))); an=op*ss(.02,.35,Vv)*(1-.12*Vv); r=np.cumsum(np.sin(an)*np.ones_like(U),0)/18*sz; z=np.cumsum(np.cos(an)*np.ones_like(U),0)/18*sz; X=sg*(r+.0006); Y=U*w; Z=z+.22*np.abs(U)**1.6*w; V=np.stack([X,Y,Z],-1).reshape(-1,3)@R_.T; V=V+e-T_*.0045; i=np.arange(V.shape[0]).reshape(18,9); mb.add(V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),np.stack([U*.5+.5,Vv],-1).reshape(-1,2),np.full(len(V),.6))
    return mb
ym=leafmat('芽',(.16,.30,.03),(.30,.42,.06),.5,.35,.45); ST=np.linspace(0,1,9); m0=sprout(0.); SP=mesh('芽',np.concatenate(m0.V),np.concatenate(m0.F),ym,attrs={'rnd':np.concatenate(m0.A)},uv=np.concatenate(m0.U)); SP.shape_key_add(name='b'); SK=[]
for q in ST[1:]: kb=SP.shape_key_add(name=f'{q:.2f}'); kb.data.foreach_set('co',np.concatenate(sprout(q).V).astype(np.float32).ravel()); SK.append(kb)
SP.location=(0,0,float(hb(np.array([0.]),np.array([-1.62]))[0])-.004)
cr=[rock(k+70,soil,3,.6,.7) for k in range(3)]; n=46; a=rg.random(n)*6.28; d=.008+.03*rg.random(n)**1.4; CP=np.stack([np.cos(a)*d,-1.62+np.sin(a)*d,np.full(n,SP.location[2]+.003)],1); CO=[]
for q,a_,d_ in zip(CP,a,d): o=bpy.data.objects.new('土块',cr[rg.integers(3)].data); s.collection.objects.link(o); CO.append((o,q,a_,rg.uniform(.0016,.0052),rg.random()))
dust('花粉',np.stack([rg.uniform(-2.6,2.6,1500),rg.uniform(-2,16,1500),rg.uniform(.1,3.4,1500)],1),rg.uniform(.0006,.0019,1500),7,(1,.86,.55)); dust('近粉',np.stack([rg.normal(0,.35,160),-1.62+rg.normal(0,.35,160),rg.uniform(.02,.5,160)],1),rg.uniform(.0002,.0006,160),9,(1,.86,.55))
LV=light_leaf(2.2,.038); SPz=float(SP.location[2]); PLt=bpy.data.lights.new('叶光','POINT'); PLt.color=(1.,.62,.22); PLt.shadow_soft_size=.01; PLo=bpy.data.objects.new('叶光',PLt); s.collection.objects.link(PLo); MD=rock(91,soil,4,.35,.5,link=True); MD.location=(.002,-1.618,SPz-.007) # 被顶起来的一小堆土，遮住芽根
def tick(t,f):
    a_=min(1.,max(0.,(t-12.9)/.86)); fd=1-float(ss(13.70,13.92,t)); key(LV,f,location=(.010+.075*(1-a_)*math.cos(a_*7.5+.6),-1.625+.060*(1-a_)*math.sin(a_*7.5),SPz+.016+.150*(1-a_)**1.15),rotation_euler=(.5+1.0*(1-a_)*math.sin(t*5),.8*(1-a_)*math.sin(t*4.1),a_*5.),scale=(max(.001,fd),)*3); key(PLo,f,location=(.010+.075*(1-a_)*math.cos(a_*7.5+.6),-1.655+.060*(1-a_)*math.sin(a_*7.5),SPz+.034+.150*(1-a_)**1.15)); key(PLt,f,energy=.035*fd+.05*math.exp(-((t-13.80)/.10)**2))
    g_=float(ss(13.62,14.46,t))**.9; key(SP,f,location=(.002,0,SPz-.013-.075*(1-float(ss(.0,.16,g_))))); mk=float(ss(13.58,13.86,t)); key(MD,f,scale=(.019+.004*mk,.017+.003*mk,.003+.011*mk))
    for q,kb in zip(ST[1:],SK): kb.value=max(0.,1-abs(g_-q)*8); kb.keyframe_insert('value',frame=f)
    for o,q,a_,sz,rr in CO: k=float(ss(13.62,13.95,t-.05*rr)); key(o,f,location=(q[0]+math.cos(a_)*.013*k,q[1]+math.sin(a_)*.013*k,q[2]+.010*math.sin(k*3.14)*rr),scale=(sz,sz,sz*.8),rotation_euler=(k*2*rr,k*rr*3,a_))
    cy=camy(t)
    for o,y,v in FL+[(BF,None,1)]:
        q=float(ss(0,1,(cy-(y-2.5))/1.7*v)) if y is not None else float(ss(14.75,15.62,t)); K_=o.data.shape_keys.key_blocks; K_['h'].value=max(0,1-abs(q-.5)*2); K_['o'].value=max(0,q*2-1); [K_[n_].keyframe_insert('value',frame=f) for n_ in('h','o')]
    p=np.array(path([(13.2,(.115,-1.86,.150)),(13.9,(.075,-1.88,.185)),(14.25,(.05,-1.97,.27)),(14.6,(.03,-.6,.62)),(15.0,(.02,2.6,.98)),(15.35,(0,5.9,1.18)),(15.62,(0,8.35,1.30)),(15.85,(0,9.72,1.27)),(16.0,(0,9.98,1.23))],t)); l=np.array(path([(12.9,(0,-1.62,.105)),(13.35,(0,-1.62,.066)),(13.72,(0,-1.62,.055)),(13.90,(0,-1.62,.098)),(14.08,(0,-1.62,.128)),(14.28,(0,-1.46,.195)),(14.6,(.0,1.3,.50)),(15.0,(0,5.2,.86)),(15.35,(0,8.6,1.16)),(15.62,(0,10.,1.24)),(16.,(0,10.4,1.18))],t)); near=t<14.3; return dict(p=p,l=l,fov=float(36+20*ss(14.2,14.8,t)),focus=float(np.linalg.norm(p-l)) if near else float(1.7+1.2*ss(14.4,15.2,t)) if t<15.5 else max(.25,10.-p[1]),f=11. if near else 2.2 if t<15.5 else 5.)
def fx(im,f):
    t=f/24.; return im.astype(np.float32)
go('green',F0,F1,tick,cam,lambda f:dict(fx=lambda im:fx(im,f),ev=.38+.42*(1-float(ss(338,350,f))),bl=.12,vig=.2,sat=1.12),blur=.4)
