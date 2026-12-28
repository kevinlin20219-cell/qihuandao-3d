"""章节地图的六座岛。每座单独渲成透明底图：python3 sc_isles.py 1-7 [边长] [采样] → $FW/isles/N.png
每座岛 = 一个大主角 + 一圈配景 + 几个孩子，标志物照游戏里那一章真有的东西做。岛半径约 10 米；孩子放大到约 2.2 倍，缩小以后才看得见"""
from run import *
import post, cv2; from scipy.spatial import cKDTree
N=int(sys.argv[1]); W=int(sys.argv[2]) if len(sys.argv)>2 else 480; SP=int(sys.argv[3]) if len(sys.argv)>3 else 10
clear(); s,cam=setup(w=W,h=W,spp=SP,bounces=6,ao_dist=7); rg=np.random.default_rng(40+N); s.render.film_transparent=True; s.cycles.film_transparent_glass=False
NIGHT=N==3; SNOW=N==6
# —— 光：左前上方的太阳做主光，右后一盏暖的勾边，天光补亮 ——
if NIGHT: sky(.10,2.2,.05,sun=0.); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.10; sunlamp((-.45,-.55,.75),2.6,.05,(.55,.72,1.)); sunlamp((.7,.5,.4),3.2,.2,(.70,.55,1.)); sunlamp((.4,-.8,.2),.9,.6,(.55,.65,1.))
else: sky(.7,2.2,.17,sun=0.); sunlamp((-.55,-.50,.68),6.4,.02,(1,.93,.80)); sunlamp((.75,.55,.45),4.2,.2,(1.,.84,.62)); sunlamp((.55,-.80,.10),2.0,.6,(.84,.90,1.))
# —— 材质：比片子里鲜亮 ——
RCK=pbr('岛岩','rock',.16,1.,.35,.85,tint=(4.6,4.1,3.5),moss=0. if SNOW else 1.,mossup=.34)
if SNOW:
    t=NT(RCK.node_tree); b=RCK.node_tree.nodes['Principled BSDF']; up=t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; nz=t.n('ShaderNodeTexNoise',{0:t.n('ShaderNodeNewGeometry').outputs['Position'],2:.7,3:5.}).outputs[0]; k=t.rng(t.math('ADD',up,t.math('MULTIPLY',nz,.7)),.46,.66); old=b.inputs[0].links[0].from_socket; t.set(b,0,t.mix(k,old,(.90,.94,1.)))
STN=pbr('石头','rock',.4,1.,.12,.8,tint=(3.1,2.95,2.7),moss=0. if SNOW else .9,mossup=.55); BLK=pbr('砌石','rock',.55,.9,.05,.8,tint=(3.4,2.9,2.2),moss=.35,mossup=.8)
bark=pbr('皮','bark',.8,1.,.03,.85,tint=(2.3,1.8,1.4),moss=.2,mossup=.8); wood=pbr('木','bark',.9,.6,.02,.7,tint=(4.2,2.7,1.55)); wood2=pbr('深木','bark',.9,.6,.02,.7,tint=(2.4,1.45,.85))
G1=leafmat('叶',(.055,.16,.012),(.26,.42,.035),.45,var=.05); G2=leafmat('叶黄',(.16,.24,.015),(.50,.52,.05),.45,var=.05); G3=leafmat('叶深',(.02,.10,.03),(.10,.26,.07),.4,var=.04); ND=leafmat('针',(.018,.085,.035),(.07,.20,.07),.35,var=.03)
gr=leafmat('草',(.07,.18,.012),(.30,.46,.040),.45,.5,.3); st=leafmat('茎',(.05,.14,.02),(.12,.24,.03),.3); wh=leafmat('白瓣',(.86,.86,.82),(.96,.95,.92),.35,.5,.2,(1,1,1),.0); pkf=leafmat('粉瓣',(.90,.28,.42),(.98,.52,.60),.4,.5,.2,(1.1,.9,.95),.0); yl=leafmat('黄瓣',(.95,.58,.02),(1.,.76,.08),.4,.5,.2,(1,1,.8),.0); vi=leafmat('紫瓣',(.38,.20,.78),(.62,.42,.95),.4,.5,.2,(1,1,1.1),.0); orf=leafmat('橙瓣',(.95,.26,.02),(1.,.46,.06),.4,.5,.2,(1.1,.9,.8),.0); PK=leafmat('樱瓣',(.95,.42,.58),(1.,.80,.88),.6,.6,.15,(1.12,1.,1.04),.02)
def flat(name,col,ro=.5,mt=0.): m,t=mat(name); t.set(t.b,'Base Color',col); t.set(t.b,'Roughness',ro); t.set(t.b,'Metallic',mt); return m
ye=flat('蕊',(.90,.50,.03)); GOLD=emis('灯火',(1.,.62,.22),14.); RED=flat('红',(.72,.05,.03),.5); CRM=flat('米白',(.92,.86,.72),.6); SNW=flat('雪',(.92,.95,1.),.6); ROPE=flat('绳',(.62,.44,.22),.9)
def water(name,deep,foam=.0):
    m,t=mat(name); nz=t.n('ShaderNodeTexNoise',{0:t.n('ShaderNodeTexCoord').outputs['Object'],2:1.7,3:4.}).outputs[0]; t.set(t.b,'Base Color',t.mix(t.rng(nz,.50,.62),deep,tuple(min(1,c*1.7+.06) for c in deep))); t.set(t.b,'Roughness',.12); t.set(t.b,'Specular IOR Level',.6); t.set(t.b,'Normal',t.n('ShaderNodeBump',{'Strength':.35,'Distance':.12,'Height':nz})); return m
wf,wt=mat('瀑水'); wt.set(wt.b,'Base Color',(.90,.97,1.)); wt.set(wt.b,'Roughness',.5); wt.set(wt.b,'Emission Color',(.75,.92,1.)); wt.set(wt.b,'Emission Strength',.18); nz_=wt.n('ShaderNodeTexNoise',{0:wt.n('ShaderNodeMapping',{0:wt.n('ShaderNodeTexCoord').outputs['Object'],3:(2.2,2.2,.18)}),2:1.,3:5.}); wt.set(wt.b,'Alpha',wt.rng(nz_,.28,.55,.45,1.))
FOAM=flat('沫',(.94,.98,1.),.7)
# —— 岛身 ——
TOP=[]
def isle(seed,r,cut,deep=1.05,top=.10):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=7,radius=1); V=np.array([v.co for v in b.verts]); Fc=np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
    n1=ridged(V[:,0]*1.7+seed,V[:,1]*1.7+V[:,2]*1.2,6); rad=1+.18*(fbm(V[:,0]*1.6+seed,V[:,1]*1.6,3)-.5)*2; low=np.clip(-V[:,2],0,1); xy=V[:,:2]*rad[:,None]*(1-.58*low**2.0)[:,None]*(1+.45*(n1-.4)*np.clip(1.1-V[:,2],0,1)*np.clip(1-V[:,2]*4,0,1))[:,None]
    deep*=.62; up=np.clip(V[:,2],0,1); z=np.where(V[:,2]>0,up**.6*top+.08*(fbm(xy[:,0]*2.2+seed*3,xy[:,1]*2.2+seed,4)-.5)*np.clip(up*4,0,1),-low**1.1*deep*(1+1.0*(n1-.4))); P=np.concatenate([xy,z[:,None]],1)*r; k=V[:,2]>0; P[k,2]=cut(P[k,0],P[k,1],P[k,2]); P[~k,2]=np.minimum(P[~k,2],cut(P[~k,0],P[~k,1],P[~k,2]*0+.4))
    mesh('岛',P,Fc,RCK); q=V[:,2]>.02; TOP.append(P[V[:,2]>.045]); T=cKDTree(P[q,:2]); Z=P[q,2]
    for j in range(16): e=P[rg.choice(np.where(V[:,2]<-.30)[0])]; u=np.linspace(0,1,8)[:,None]; m2=MB(); tube(m2,e+np.array((rg.normal(0,.06)*r,rg.normal(0,.06)*r,-r*rg.uniform(.15,.40)))*u,np.linspace(r*.012,r*.002,8),5); m2.obj('垂根',[bark])
    ed=P[(np.abs(V[:,2])<.12)&(V[:,1]<.35)] # 沿岛边垂下来的藤
    if not SNOW: mb=MB(); [puffs(mb,[ed[i]+np.array((0,-.1,-.4*j)) for j in range(rg.integers(1,5))],[.42]*4,60,.26,rg,0) for i in rg.choice(len(ed),46)]; mb.obj('边藤',[G1])
    return lambda x,y:np.array([Z[i].mean() for i in T.query(np.stack([np.atleast_1d(x),np.atleast_1d(y)],1),k=3)[1]])
def puffs(mb,C,R,n,L,g,mi=0,sq=.8):
    for c,r in zip(C,R):
        d=unit(g.normal(0,1,(n,3))); P=np.asarray(c)+d*(r*(.55+.45*g.random(n)**.4)*(1+.5*(fbm(d[:,0]*2+c[0],d[:,1]*2+d[:,2]*2+c[1],3)-.5)))[:,None]*np.array((1,1,sq)); blades(mb,P,unit(d*.5+g.normal(0,.7,(n,3))+np.array((0,0,-.25))),unit(d+g.normal(0,.35,(n,3))+np.array((0,0,.35))),L*g.uniform(.7,1.3,n),L*.72,g,mi)
def tree(seed,leaf,H=6.5,wd=2.6,tk=None,n=420,L=.42):
    """圆冠大树：弯一点的树干，一团团的叶子"""
    g=np.random.default_rng(seed); mb=MB(); u=np.linspace(0,1,9); bend=g.normal(0,.55,2); ax=np.stack([bend[0]*u**2,bend[1]*u**2,-.3+u*H*.62],1); tube(mb,ax,(.10+.045*H*(1-u*.55))*(1+.8*np.exp(-u*9)),12,bumps=.10); C=[ax[-1]+np.array((0,0,H*.20))]; R=[wd*.62]
    for j in range(7): a=j*2.4+g.random(); q=ax[5+j%3]; e=q+np.array((math.cos(a)*wd*.62,math.sin(a)*wd*.62,H*g.uniform(.02,.26))); tube(mb,q+(e-q)*u[:,None]+np.array((0,0,.25))*np.sin(u*3.1)[:,None],.035*H*(1-u*.8)*.8,6); C.append(e+np.array((0,0,.2))); R.append(wd*g.uniform(.40,.52))
    puffs(mb,C,R,n,L,g,1); return mb.obj('树',[tk or bark,leaf],link=False)
def bush(seed,leaf,fl=None): g=np.random.default_rng(seed); mb=MB(); C=[(g.normal(0,.45),g.normal(0,.3),.35+g.random()*.3) for _ in range(4)]; puffs(mb,C,[.62]*4,170,.26,g,0); return bloomy(mb,C,g,leaf,fl)
def bloomy(mb,C,g,leaf,fl):
    if fl is None: return mb.obj('丛',[leaf],link=False)
    d=unit(g.normal(0,1,(26,3))*np.array((1,1,.7))+np.array((0,-.3,.5))); P=np.array(C)[g.integers(0,len(C),26)]+d*.60; flower_tris(mb,P,d,.15,g,1); return mb.obj('花丛',[leaf,fl],link=False)
def big(seed,ms,h=.9,r=.26,p=8,n=3): return daisy(seed,ms,h,r,p,n=n)
def put(o,x,y,z,rz=0.,sc=1.,rx=0.,ry=0.): o.location=(x,y,z); o.rotation_euler=(rx,ry,rz); o.scale=(sc,)*3 if np.isscalar(sc) else sc; return o
def box(name,c,d,m,rz=0.,bv=.18,par=None,rx=0.,ry=0.):
    d=np.array(d,float)/2; V=np.array([[sx*d[0],sy*d[1],sz*d[2]] for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]); F=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]); o=mesh(name,V,F,m,smooth=False); o.location=c; o.rotation_euler=(rx,ry,rz); b=o.modifiers.new('b','BEVEL'); b.width=min(d)*2*bv; b.segments=2; o.parent=par; return o
def pole(P,R,m,sides=10,par=None): P=np.asarray(P,float); u=np.linspace(0,1,8)[:,None]; q=P[0]+(P[1]-P[0])*u; mb=MB(); tube(mb,q,np.linspace(R if np.isscalar(R) else R[0],R if np.isscalar(R) else R[1],8),sides); o=mb.obj('杆',[m]); o.parent=par; return o
def ball(c,r,m,sq=(1,1,1),par=None,sub=4):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1); V=np.array([v.co for v in b.verts]); F=np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); o=mesh('球',V*r*np.array(sq),F,m); o.location=c; o.parent=par; return o
def lathe(prof,m,c=(0,0,0),sides=28,par=None): z=np.array([p[1] for p in prof],float); r=np.array([p[0] for p in prof],float); mb=MB(); a=np.linspace(0,2*np.pi,sides+1); V=np.stack([np.outer(r,np.cos(a)),np.outer(r,np.sin(a)),np.outer(z,np.ones(sides+1))],-1).reshape(-1,3); i=np.arange(len(V)).reshape(len(z),sides+1); mb.add(V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)); o=mb.obj('车件',[m]); o.location=c; o.parent=par; return o
def empty(x,y,z,rz=0.,sc=1.): e=bpy.data.objects.new('组',None); s.collection.objects.link(e); return put(e,x,y,z,rz,sc)
def lamp(p,k,col=(1,.66,.30),r=.3): l=bpy.data.lights.new('灯','POINT'); l.energy=k; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('灯',l); s.collection.objects.link(o); o.location=p; return o
def lantern(x,y,z,h=2.0,k=60): pole([(x,y,z-.2),(x,y,z+h)],(.11,.08),wood2); pole([(x,y,z+h-.12),(x+.55,y,z+h)],.05,wood2); box('灯芯',(x+.55,y,z+h-.45),(.34,.34,.46),GOLD); box('灯帽',(x+.55,y,z+h-.17),(.52,.52,.12),wood2); lamp((x+.55,y-.4,z+h-.5),k)
def flags(a,b,n=9,sag=.6):
    a,b=np.array(a,float),np.array(b,float); u=np.linspace(0,1,30)[:,None]; L=a+(b-a)*u-np.array((0,0,1.))*sag*4*u*(1-u); mb=MB(); tube(mb,L,np.full(30,.025),4); mb.obj('旗绳',[ROPE]); C=[RED,yl,CRM,flat('蓝旗',(.08,.40,.72)),flat('绿旗',(.12,.50,.16))]
    for i in range(n): q=L[int((i+.7)/(n+.4)*29)]; d=unit(b-a)*.24; mesh('旗',np.array([q-d,q+d,q-np.array((0,.05,.55))]),np.array([[0,1,2]]),C[i%5],smooth=False)
def house(x,y,z,rz,m,roof,w=3.2,d=2.8,h=2.2,sc=1.,door=wood2):
    e=empty(x,y,z,rz,sc); box('屋',(0,0,h/2),(w,d,h),m,par=e,bv=.02); g=1.35
    for k in range(1,6): box('板缝',(0,-d/2-.02,h*k/6),(w+.04,.03,.05),wood2,par=e)
    V=np.array([(-w/2,-d/2,h),(w/2,-d/2,h),(0,-d/2,h+g),(-w/2,d/2,h),(w/2,d/2,h),(0,d/2,h+g)]); o=mesh('山墙',V,np.array([[0,1,2],[3,5,4]]),m,smooth=False); o.parent=e; a=math.atan2(g,w/2); l=math.hypot(g,w/2)+.45
    for sg in(-1,1): box('顶',(sg*(w/4+.12),0,h+g/2+.02),(l,d+.8,.20),roof,par=e,ry=sg*a)
    box('门',(-.45,-d/2-.06,.80),(.95,.12,1.6),door,par=e); box('窗',(.85,-d/2-.05,1.25),(.72,.10,.70),GOLD,par=e); [box('窗框',(.85,-d/2-.11,1.25),q,CRM,par=e) for q in((.08,.06,.78),(.80,.06,.08))]; [box('窗边',(.85+a_,-d/2-.10,1.25+b_),q,CRM,par=e) for a_,b_,q in((0,.38,(.86,.10,.09)),(0,-.38,(.86,.10,.09)),(-.39,0,(.09,.10,.8)),(.39,0,(.09,.10,.8)))]
    box('烟囱',(w*.27,.5,h+g*.95),(.46,.46,1.0),BLK,par=e); return e
def shroom(x,y,z,k=1.,m=RED): lathe([(.20,0),(.15,.3),(.13,.55)],CRM,(x,y,z)).scale=(k,)*3; o=lathe([(.03,.50),(.50,.52),(.52,.62),(.40,.86),(.20,.98),(.001,1.02)],m,(x,y,z)); o.scale=(k,)*3; [ball((x+k*.40*math.cos(a)*q,y+k*.40*math.sin(a)*q,z+k*(1.0-.32*q)),.07*k,wh,sub=2) for a,q in((-1.2,.8),(-2.3,.7),(-.2,.75),(-1.7,.25),(.9,.6))]
def path_(P,H,k=.5): # 踏脚石小路
    P=np.array(P,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=int(L[-1]/.85)
    for i in range(n+1): q=np.array([np.interp(L[-1]*i/n,L,P[:,j]) for j in(0,1)])+rg.normal(0,.10,2); put(rock(100+i,CPB,3,.15,.35,link=True),q[0],q[1],float(H(*q)[0])+.03,rg.random()*6,k*rg.uniform(.8,1.15))
CPB=pbr('路石','rock',.6,.6,.04,.8,tint=(3.8,3.4,2.8))
def sheet(x,y,z,w,h,out=1.5,n=34,m=25,rz=0.,m_=None):
    u=np.linspace(0,1,n); v=np.linspace(-1,1,m); U,Vv=np.meshgrid(u,v,indexing='ij'); g=.10*np.sin(Vv*9+U*3)+.06*np.sin(Vv*23+U*7); V=np.stack([Vv*w/2*(1-.10*U),-out*np.sqrt(np.clip(U*1.6,0,1))-g*U*1.5,-h*np.clip(U-.10,0,1)**1.35*1.15],-1).reshape(-1,3); i=np.arange(n*m).reshape(n,m); o=mesh('水帘',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),m_ or wf); o.visible_shadow=False; put(o,x,y,z,rz); return o
def ribbon(xs,ys,zs,w,m,nw=13):
    y=np.asarray(ys,float); q=np.linspace(-1,1,nw); X,Y=np.meshgrid(q,y); V=np.stack([np.asarray(xs)[:,None]+X*np.asarray(w)[:,None],Y,np.asarray(zs)[:,None]+.05*np.sin(Y*2.4+X*3)+.03*np.sin(Y*5-X*5)],-1).reshape(-1,3); i=np.arange(len(V)).reshape(len(y),nw); return mesh('河面',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),m)
def splash(x,y,z,w,n=26,k=.28): [ball((x+rg.uniform(-w/2,w/2),y+rg.normal(0,.22),z+rg.uniform(-.05,.18)),k*rg.uniform(.5,1.2),FOAM,(1,1,.7),sub=2) for _ in range(n)]
def cover(H,avoid=lambda x,y:x*0>1,fl=(wh,pkf,yl),dens=1.,g=gr,nf=150):
    if SNOW: return
    Q=TOP[0]; Q=Q[~avoid(Q[:,0],Q[:,1])]; ed=np.hypot(Q[:,0],Q[:,1])+2; pk=lambda n:Q[rg.choice(len(Q),n,p=ed/ed.sum())][:,:2]+rg.normal(0,.12,(n,2)); x,y=pk(int(9500*dens)).T; n=len(x); scatter('草',[grass(k,g,24,.52,.20,.036) for k in range(4)],np.stack([x,y,H(x,y)-.02],1),np.stack([rg.normal(0,.15,n),rg.normal(0,.15,n),rg.random(n)*6.28],1),rg.uniform(.6,1.25,n))
    x,y=pk(int(nf*dens)).T; n=len(x); D=[big(k,[st,f,ye],.75,.21,7) for k,f in enumerate(fl)]; scatter('花',D,np.stack([x,y,H(x,y)],1),np.stack([rg.normal(0,.1,n),rg.normal(0,.1,n),rg.random(n)*6.28],1),rg.uniform(.7,1.3,n))
def plant(name,O,X,Y,S,H,I=None,dz=-.1): X,Y,S=np.array(X,float),np.array(Y,float),np.array(S,float); n=len(X); scatter(name,O,np.stack([X,Y,H(X,Y)+dz],1),np.stack([X*0,X*0,rg.random(n)*6.28],1),S,np.array(I) if I is not None else rg.integers(0,len(O),n))
KC={}
def child(k,act,ph,x,y,z,rz=0.,sc=2.45):
    a,ms,ac,R=kid(k); ac={q.split('.')[0]:v for q,v in ac.items()}
    if os.path.exists(f'{FW}/clean_{k}.png'):
        for q_ in ms[0].data.materials[0].node_tree.nodes:
            if q_.type=='TEX_IMAGE' and q_.image.name.endswith('_color'): im_=bpy.data.images.load(f'{FW}/clean_{k}.png'); im_.colorspace_settings.name=q_.image.colorspace_settings.name; q_.image=im_
    KC.update({q:v for q,v in ac.items() if q not in KC}); A=ac.get(act) or KC[act]; a.animation_data_clear(); r=A.frame_range; a.pose.apply_pose_from_action(A,evaluation_time=r[0]+ph*(r[1]-r[0])); put(R,x,y,z,rz,sc); return R
sp=lambda x,y,x0,y0,r:np.hypot(x-x0,y-y0)<r
exec(open(os.path.dirname(os.path.abspath(__file__))+f'/isles/{N}.py',encoding='utf8').read())
HR=globals().get('HR',W); s.render.resolution_y=HR; CAM=globals().get('CAM',((0,-34,13.),(0,0,1.6),40)); look(cam,CAM[0],CAM[1],CAM[2]); bpy.context.view_layer.update()
WHL=[o for o in bpy.data.objects if o.parent and o.parent.name.startswith('组') and o.name.startswith(('轮','斗'))] if N==6 else []
if os.environ.get('MASK'): # 动态遮罩：每样东西怎么动，写在材质编号里 → $FW/isles/mN.npz
    KID={m for o in bpy.data.objects if o.type=='MESH' and o.find_armature() for m in o.data.materials}
    def kind(m):
        n=m.name
        if m in KID: return 5
        if n.startswith(('瀑水','沫','冰瀑')): return 2 if n.startswith('瀑水') else 0
        if n.startswith(('河','涧','渠','溪','冰水')): return 3
        if n.startswith(('湖水','池')): return 4
        if n.startswith(('叶','樱','针','雪针','夜','紫叶','冠','金叶','竹叶')): return 1
        if n.startswith(('草','花瓣草','茎')) or '瓣' in n or n.startswith('蕊'): return 6
        if n.startswith(('灯火','塔灯','星','萤火','石灯','光之叶','光粒','雪光','光束')): return 7
        if n.startswith(('旗','蓝旗','绿旗')) : return 8
        return 0
    for m in bpy.data.materials: m.pass_index=kind(m)
    for o in bpy.data.objects:
        if o.name.startswith('旗') and o.type=='MESH' and '绳' not in o.name:
            for i_,m in enumerate(o.data.materials): q=m.copy(); q.pass_index=8; o.data.materials[i_]=q
    for o in WHL: o.pass_index=9
    s.view_layers[0].use_pass_material_index=True; s.view_layers[0].use_pass_object_index=True; s.view_layers[0].use_pass_z=True; s.cycles.samples=1; s.cycles.use_denoising=False; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01; s.render.image_settings.color_depth='32'
    ex=f'{FW}/tmp_mask{N}.exr'; render(ex); import OpenEXR
    with OpenEXR.File(ex) as f:
        D={n:c.pixels for p_ in f.parts for n,c in p_.channels.items()}
    get=lambda k:next((lambda v:v if v.ndim==2 else v[...,0])(D[n]) for n in D if k in n); out=dict(mi=np.rint(get('Material Index')).astype(np.uint8),oi=np.rint(get('Object Index')).astype(np.uint8),z=get('Depth').astype(np.float32))
    if WHL:
        from bpy_extras.object_utils import world_to_camera_view as wc; M_=WHL[0].parent.matrix_world; out['wheel']=np.array([[(v:=wc(s,cam,M_@Vector(q)))[0],1-v[1]] for q in((0,0,0),(1,0,0),(0,0,1))])
    np.savez_compressed(f'{FW}/isles/m{N}.npz',**out); print('遮罩',N,np.bincount(out['mi'].ravel(),minlength=9)); sys.exit()
if os.environ.get('WHEEL')=='0': [setattr(o,'hide_render',True) for o in WHL]      # 雪山岛：没有水车的底
if os.environ.get('WHEEL')=='1':                                                    # 只有水车
    for o in bpy.data.objects:
        if o not in WHL and o.type=='MESH': o.hide_render=True  # 埋在土里那截也要受光
SFX=os.environ.get('WHEEL',''); SFX=SFX and 'w'+SFX
ex=f'{FW}/tmp_isle{N}.exr'; dt=render(ex); im,z=post.read(ex,True); a=np.clip(im[...,3],0,1); rgb=im[...,:3]/np.maximum(a,.02)[...,None]*(a>.004)[...,None]
def tone(x,ev,sat=1.12): # 不用 AgX：它会把鲜亮的红绿冲淡。这里只压高光，颜色留住
    x=post.bloom(x*2**ev,.03 if NIGHT else .012,1.); l=(x@np.array((.2126,.7152,.0722),np.float32))[...,None]; x=np.maximum(l+(x-l)*sat,0); y=1-np.exp(-x*1.05-.12*x*x); y=np.where(y<=.0031308,y*12.92,1.055*np.maximum(y,1e-6)**(1/2.4)-.055); return (np.clip(y+.10*(y-.5)*(1-np.abs(2*y-1)),0,1)*255+.5).astype(np.uint8)
d=tone(rgb,globals().get('EV',.12)); a=a*np.clip((HR*.995-np.arange(HR))/(HR*.20),0,1)[:,None]**1.2; os.makedirs(FW+'/isles',exist_ok=True); cv2.imwrite(f'{FW}/isles/{N}{SFX}.png',np.dstack([d[...,::-1],(a*255).astype(np.uint8)])); print('岛',N,'%.0fs'%dt)
