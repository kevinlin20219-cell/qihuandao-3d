"""章节地图的六座小岛（第七章是底图正中的大树）：每座单独渲成透明底图。python3 sc_isles.py 1-6 [边长] [采样] → $FW/isles/N.png
岛身和片子里天空那场的浮岛同一套；岛上的东西用工具库里的树、花、石头，尺寸：岛半径约 10 米"""
from run import *
from skyparts import clump
import post, cv2; N=int(sys.argv[1]); W=int(sys.argv[2]) if len(sys.argv)>2 else 480; SP=int(sys.argv[3]) if len(sys.argv)>3 else 12
clear(); s,cam=setup(w=W,h=W,spp=SP,bounces=6,ao_dist=8); rg=np.random.default_rng(40+N); s.render.film_transparent=True; s.cycles.film_transparent_glass=False
SUN=unit(np.array((-.62,-.42,.52))); sky(.42,2.2,.17,sun=0.); sunlamp(SUN,5.2,.03,(1,.88,.70)); sunlamp((.75,.55,.30),3.0,.2,(1.,.62,.52)); sunlamp((.55,-.80,.02),2.6,.6,(.80,.80,1.)); sunlamp((-.2,-.7,-.45),1.5,.6,(1.,.86,.84))
NIGHT=N==3; SNOW=N==6
if NIGHT: [setattr(o.data,'energy',o.data.energy*.42) for o in bpy.data.objects if o.type=='LIGHT']
RCK=pbr('岛岩','rock',.16,1.,.35,.85,tint=(2.5,2.15,1.85),moss=0. if SNOW else .95,mossup=.42)
if SNOW:
    t=NT(RCK.node_tree); b=RCK.node_tree.nodes['Principled BSDF']; up=t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; nz=t.n('ShaderNodeTexNoise',{0:t.n('ShaderNodeNewGeometry').outputs['Position'],2:.7,3:5.}).outputs[0]; k=t.rng(t.math('ADD',up,t.math('MULTIPLY',nz,.7)),.72,.86); old=b.inputs[0].links[0].from_socket; t.set(b,0,t.mix(k,old,(.86,.90,.97)))
bark=pbr('皮','bark',.8,1.,.03,.85,tint=(1.5,1.3,1.1),moss=.4,mossup=.6); wood=pbr('木','bark',.9,.6,.02,.7,tint=(2.6,1.9,1.25)); gn=leafmat('叶',(.040,.105,.014),(.17,.25,.035),.5,var=.05); gn2=leafmat('叶黄',(.13,.16,.02),(.34,.30,.05),.5,var=.05); nd=leafmat('针',(.022,.060,.028),(.060,.120,.045),.35,var=.03)
gr=leafmat('草',(.045,.11,.014),(.17,.24,.040),.45,.5,.3); st=leafmat('茎',(.05,.11,.02),(.10,.17,.03),.3); wh=leafmat('白瓣',(.80,.80,.76),(.92,.90,.86),.35,.5,.2,(1,1,1),.0); ye,yt=mat('蕊'); yt.set(yt.b,'Base Color',(.80,.45,.03)); pkf=leafmat('粉瓣',(.80,.32,.42),(.92,.55,.60),.4,.5,.2,(1.1,.9,.95),.0); yl=leafmat('黄瓣',(.85,.55,.03),(.95,.70,.08),.4,.5,.2,(1,1,.8),.0)
GOLD=emis('灯火',(1.,.62,.22),14.)
def flat(name,col,ro=.5,mt=0.): m,t=mat(name); t.set(t.b,'Base Color',col); t.set(t.b,'Roughness',ro); t.set(t.b,'Metallic',mt); return m
def water(name,deep,al=1.):
    m,t=mat(name); t.set(t.b,'Base Color',deep); t.set(t.b,'Roughness',.09); t.set(t.b,'Specular IOR Level',.7); nz=t.n('ShaderNodeTexNoise',{0:t.n('ShaderNodeTexCoord').outputs['Object'],2:2.4,3:4.}).outputs[0]; t.set(t.b,'Normal',t.n('ShaderNodeBump',{'Strength':.35,'Distance':.12,'Height':nz})); return m
TOP=[]
def isle(seed,r,top=.10,deep=1.25,cut=None):
    """浮岛：上面平缓、下面收成尖。cut(x,y,z)->z 改顶面高低"""
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=7,radius=1); V=np.array([v.co for v in b.verts]); Fc=np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
    n1=ridged(V[:,0]*1.7+seed,V[:,1]*1.7+V[:,2]*1.2,6); rad=1+.22*(fbm(V[:,0]*1.6+seed,V[:,1]*1.6,3)-.5)*2; low=np.clip(-V[:,2],0,1); xy=V[:,:2]*rad[:,None]*(1-.62*low**2.0)[:,None]*(1+.50*(n1-.4)*np.clip(1.1-V[:,2],0,1)*np.clip(1-V[:,2]*4,0,1))[:,None]
    deep*=.62; up=np.clip(V[:,2],0,1); z=np.where(V[:,2]>0,up**.6*top+.10*(fbm(xy[:,0]*2.2+seed*3,xy[:,1]*2.2+seed,4)-.5)*np.clip(up*4,0,1),-low**1.1*deep*(1+1.0*(n1-.4))); P=np.concatenate([xy,z[:,None]],1)*r
    if cut is not None: k=V[:,2]>0; P[k,2]=cut(P[k,0],P[k,1],P[k,2])
    o=mesh('岛',P,Fc,RCK); q=V[:,2]>.02; TOP.append(P[V[:,2]>.045]); from scipy.spatial import cKDTree; T=cKDTree(P[q,:2]); Z=P[q,2]; R_=np.hypot(P[:,0],P[:,1])[np.abs(V[:,2])<.03].min()
    for j in range(16): e=P[rg.choice(np.where(V[:,2]<-.30)[0])]; u=np.linspace(0,1,8)[:,None]; m2=MB(); tube(m2,e+np.array((rg.normal(0,.06)*r,rg.normal(0,.06)*r,-r*rg.uniform(.15,.45)))*u,np.linspace(r*.010,r*.002,8),5); m2.obj('垂根',[bark])
    H=lambda x,y:np.array([Z[i].mean() for i in T.query(np.stack([np.atleast_1d(x),np.atleast_1d(y)],1),k=3)[1]]); return H,R_
def pts(n,r0,r1,avoid=lambda x,y:x*0>1): 
    a=rg.random(n*4)*6.283; r=np.sqrt(rg.uniform(r0*r0,r1*r1,n*4)); x,y=r*np.cos(a),r*np.sin(a); k=~avoid(x,y); return x[k][:n],y[k][:n]
def cover(H,R,avoid=lambda x,y:x*0>1,flowers=(wh,pkf,yl),dens=1.):
    if SNOW: return
    Q=TOP[0]; Q=Q[~avoid(Q[:,0],Q[:,1])]; ed=np.hypot(Q[:,0],Q[:,1]); pk=lambda n:Q[rg.choice(len(Q),n,p=ed/ed.sum())][:,:2]+rg.normal(0,.12,(n,2)); x,y=pk(int(15000*dens)).T; n=len(x); scatter('草',[grass(k,gr,30,.42,.16,.014) for k in range(4)],np.stack([x,y,H(x,y)-.02],1),np.stack([rg.normal(0,.15,n),rg.normal(0,.15,n),rg.random(n)*6.28],1),rg.uniform(.7,1.5,n)); x,y=pk(int(330*dens)).T; n=len(x); D=[daisy(k,[st,f,ye],.46,.075,8,n=3) for k,f in enumerate(flowers)]; scatter('花',D,np.stack([x,y,H(x,y)],1),np.stack([rg.normal(0,.1,n),rg.normal(0,.1,n),rg.random(n)*6.28],1),rg.uniform(.8,1.5,n))
def put(o,x,y,z,rz=0.,sc=1.,rx=0.,ry=0.): o.location=(x,y,z); o.rotation_euler=(rx,ry,rz); o.scale=(sc,)*3 if np.isscalar(sc) else sc; return o
def box(name,c,d,m,rz=0.):
    c=np.array(c,float); d=np.array(d,float)/2; V=np.array([[sx*d[0],sy*d[1],sz*d[2]] for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]); F=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]); o=mesh(name,V,F,m,smooth=False); o.location=c; o.rotation_euler=(0,0,rz); b=o.modifiers.new('b','BEVEL'); b.width=min(d)*.35; b.segments=2; return o
def T3(k,H,sc,seeds=(1,2,3),leaf=None): return [broadleaf(q,bark,leaf or gn,H=H*f,R=.34,per=34,L=.42,W=.26) for q,f in zip(seeds,(1.,1.15,.85))]
def fall(p,h,w,m,out=1.2,d=(0,-1,0)): u=np.linspace(0,1,24)[:,None]; mb=MB(); tube(mb,np.array(p)+np.array(d)*out*u**.5+np.array((0,0,-h))*u**1.4,np.linspace(w*.5,w*.75,24),12); o=mb.obj('瀑',[m]); o.visible_shadow=False; return o
wf,wt=mat('瀑水'); wt.set(wt.b,'Base Color',(.88,.94,.97)); wt.set(wt.b,'Roughness',.5); nz_=wt.n('ShaderNodeTexNoise',{0:wt.n('ShaderNodeMapping',{0:wt.n('ShaderNodeTexCoord').outputs['Object'],3:(2.6,2.6,.22)}),2:1.,3:5.}); wt.set(wt.b,'Alpha',wt.rng(nz_,.30,.60,.25,1.))
def sheet(x,y,z,w,h,out=1.5,n=30,m=21):
    u=np.linspace(0,1,n); v=np.linspace(-1,1,m); U,Vv=np.meshgrid(u,v,indexing='ij'); g=.10*np.sin(Vv*9+U*3)+.06*np.sin(Vv*23+U*7); V=np.stack([x+Vv*w/2*(1-.12*U),y-out*np.sqrt(np.clip(U*1.6,0,1))-g*U*1.5,z-h*np.clip(U-.10,0,1)**1.35*1.15],-1).reshape(-1,3); i=np.arange(n*m).reshape(n,m); o=mesh('水帘',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),wf); o.visible_shadow=False; return o
if N==1: # 森林吊桥：两块崖，中间一座绳桥
    gap=lambda x,y:np.abs(x+.25*np.sin(y*.5))<2.3; H,R=isle(3,10,.12,1.2,cut=lambda x,y,z:z+1.6-4.3*(1-ss(1.7,2.9,np.abs(x+.25*np.sin(y*.5))))); cover(H,R,gap); C=[conifer(k,bark,nd,H=9,R=.24,L0=2.4) for k in range(2)]; B=T3(0,6.5,1)
    x=np.array([-7.6,-6.0,-7.2,-4.3,6.3,7.8,5.0,7.0]);y=np.array([1.5,5.2,-3.0,3.6,3.8,-.8,6.4,-4.0]); scatter('林',C+B,np.stack([x,y,H(x,y)-.1],1),np.stack([x*0,x*0,rg.random(8)*6],1),rg.uniform(.75,1.05,8),np.array([0,1,2,3,1,4,0,2]))
    zA,zB=float(H(-3.1,-1.2)[0]),float(H(3.1,-1.2)[0]); n=17
    for i in range(n): u=(i+.5)/n; put(box('板',(0,0,0),(.36,1.7,.10),wood),-3.3+6.6*u,-1.2,zA+(zB-zA)*u+.12-1.05*math.sin(math.pi*u),rg.normal(0,.03),1.,rg.normal(0,.03),-math.cos(math.pi*u)*.42)
    rp=flat('绳',(.42,.30,.16),.9); u=np.linspace(0,1,24)
    for sy in(-.85,.85):
        for dz,rr in((.05,.05),(1.05,.05)): mb=MB(); tube(mb,np.stack([-3.4+6.8*u,u*0-1.2+sy,zA+(zB-zA)*u+dz+.12-1.05*np.sin(np.pi*u)*(1 if dz<.5 else .85)],1),np.full(24,rr),6); mb.obj('绳',[rp])
        for i in range(0,18,2): u_=(i+.5)/18; z0=zA+(zB-zA)*u_+.12-1.05*math.sin(math.pi*u_); mb=MB(); tube(mb,np.array([(-3.4+6.8*u_,-1.2+sy,z0),(-3.4+6.8*u_,-1.2+sy,z0+1.05+.12*math.sin(math.pi*u_))]),np.full(2,.028),5); mb.obj('绳',[rp])
        for sx,zz in((-1,zA),(1,zB)): mb=MB(); tube(mb,np.array([(sx*3.45,-1.2+sy,zz-.4),(sx*3.45,-1.2+sy,zz+.8),(sx*3.45,-1.2+sy,zz+1.5)]),np.array([.17,.15,.13]),10); mb.obj('桩',[wood])
    W_=water('涧',(.10,.42,.46)); l=bpy.data.lights.new('谷','POINT'); l.energy=420; l.color=(.75,.95,1.); l.shadow_soft_size=2.; o=bpy.data.objects.new('谷',l); s.collection.objects.link(o); o.location=(0,-6.5,1.5); u=np.linspace(-9.5,9,40); xs=np.linspace(-1,1,9); X,Y=np.meshgrid(xs,u); V=np.stack([-.25*np.sin(Y*.5)+X*2.3,Y,-.95+.06*np.sin(Y*3+X*4)],-1).reshape(-1,3); i=np.arange(len(V)).reshape(40,9); mesh('溪',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),W_); sheet(.2,-9.3,-1.05,3.7,8.5,1.7)
if N==2: # 急流：河从后面流过来，在前面跌下去；一只木筏
    cx=lambda y:1.7*np.sin(y*.34)-.4; riv=lambda x,y:np.abs(x-cx(y))<2.9; H,R=isle(8,10,.11,1.2,cut=lambda x,y,z:z+1.-1.95*(1-ss(1.9,3.1,np.abs(x-cx(y))))); cover(H,R,riv); W_=water('河',(.035,.30,.36))
    y=np.linspace(-9.6,9.2,60); xs=np.linspace(-1,1,17); X,Y=np.meshgrid(xs,y); w=2.75; zz=1.02+.045*Y+.07*np.sin(Y*2.1+X*2)+.05*np.sin(Y*4.3-X*5); V=np.stack([cx(Y)+X*w,Y,zz],-1).reshape(-1,3); i=np.arange(len(V)).reshape(60,17); mesh('河面',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),W_)
    fm=pbr('石','rock',.5,1.,.1,.7,moss=.4); xk=[-1.6,1.3,.2,-2.6,2.5,-.6,2.0];yk=[2.4,4.2,-5.0,-1.6,-3.2,6.6,1.2]
    for k,(a,b) in enumerate(zip(xk,yk)): put(rock(k+3,fm,5,.4,.7,link=True),cx(b)+a,b,.98+.045*b,k,rg.uniform(.45,.95)); mb=MB(); t_=np.linspace(0,2*np.pi,20); tube(mb,np.stack([cx(b)+a+.95*np.cos(t_),b+1.1*np.sin(t_)-.25,t_*0+1.06+.045*b],1),np.full(20,.05),6); mb.obj('沫',[wf])
    sheet(cx(-9.4),-9.45,.62,5.4,9,1.6)
    lg=[]; rf=bpy.data.objects.new('筏',None); s.collection.objects.link(rf)
    for k in range(6): mb=MB(); tube(mb,np.array([(-.95+.38*k,-1.6+rg.normal(0,.08),0),(-.95+.38*k,0,.02),(-.95+.38*k,1.6+rg.normal(0,.08),0)]),np.full(3,.20),12); o=mb.obj('木',[wood]); o.parent=rf
    for q in(-.9,.9): mb=MB(); tube(mb,np.array([(-1.2,q,.2),(1.2,q,.2)]),np.full(2,.07),6); o=mb.obj('横',[flat('绳2',(.45,.33,.18),.9)]); o.parent=rf
    mb=MB(); tube(mb,np.array([(0,.3,0),(0,.3,1.6),(0,.3,3.0)]),np.array([.07,.06,.05]),8); o=mb.obj('杆',[wood]); o.parent=rf; V=np.array([(0,.3,2.9),(1.5,.45,2.55),(0,.3,1.95)]); o=mesh('旗',V,np.array([[0,1,2]]),flat('旗布',(.85,.22,.08),.7),smooth=False); o.parent=rf; put(rf,cx(-1.2)+.1,-1.4,1.2,-.25,1.12,.05,.04)
    B=T3(0,6,1); x=np.array([-7.2,-6.4,-7.6,6.6,7.6,6.2,-5.4]);y=np.array([-1.2,3.4,1.2,1.6,-1.4,5.0,6.2]); scatter('林',B,np.stack([x,y,H(x,y)-.1],1),np.stack([x*0,x*0,rg.random(7)*6],1),rg.uniform(.7,1.0,7))
if N==3: # 星光湖：夜里，湖心灯塔、小船、萤火
    lake=lambda x,y:np.hypot(x*.95,y)<6.9; H,R=isle(12,10,.10,1.2,cut=lambda x,y,z:z+.9-1.9*(1-ss(5.6,7.6,np.hypot(x*.95,y)))); cover(H,R,lake,(wh,)); a=np.linspace(0,2*np.pi,65)[:-1]; V=np.concatenate([[(0,0,.45)],np.stack([7.4*np.cos(a),7.4*np.sin(a),a*0+.45],1)]); mesh('湖',V,np.array([[0,1+i,1+(i+1)%64] for i in range(64)]),water('湖水',(.012,.055,.13)))
    rk=pbr('礁','rock',.5,1.,.1,.8,moss=.5); put(rock(4,rk,6,.5,.5,link=True),.9,1.4,.3,0,(2.5,2.2,1.6)); wl=flat('塔白',(.86,.84,.80),.6); rd=flat('塔红',(.50,.05,.03),.5); z=np.linspace(0,7.2,10); mb=MB(); tube(mb,np.stack([z*0,z*0,z],1),np.linspace(1.05,.62,10),28)
    for z0 in(1.5,3.6,5.7): u=np.array((0.,.45,.9)); tube(mb,np.stack([u*0,u*0,z0+u],1),1.05-(z0+u)/7.2*.43+.025,28,mi=1)
    tube(mb,np.array([(0,0,7.2),(0,0,7.3),(0,0,7.45),(0,0,7.5)]),np.array([.7,.98,.98,.7]),28,mi=1); tube(mb,np.array([(0,0,8.5),(0,0,8.55),(0,0,9.1),(0,0,9.35)]),np.array([.55,.72,.25,.02]),24,mi=1); o=mb.obj('灯塔',[wl,rd]); o.location=(.9,1.4,1.1); mb=MB(); tube(mb,np.array([(0,0,7.5),(0,0,7.9),(0,0,8.5)]),np.array([.42,.46,.42]),20); o=mb.obj('灯',[emis('塔灯',(1.,.74,.36),18.)]); o.location=(.9,1.4,1.1)
    pl=bpy.data.lights.new('灯','POINT'); pl.energy=2600; pl.color=(1,.70,.36); pl.shadow_soft_size=.4; o=bpy.data.objects.new('灯',pl); s.collection.objects.link(o); o.location=(.4,.4,9.4)
    for a_,r_,q in((-2.2,5.0,.5),(-.9,5.4,-.4)): # 小船
        u=np.linspace(-1,1,13); v=np.linspace(0,np.pi,9); U,Vv=np.meshgrid(u,v,indexing='ij'); wd=.62*(1-U**2)**.55; V=np.stack([U*1.35,np.cos(Vv)*wd,-np.sin(Vv)*.52*(1-U**4*.5)+.30*U**2+.3],-1).reshape(-1,3); i=np.arange(len(V)).reshape(13,9); o=mesh('船',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),wood); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.07; put(o,r_*math.cos(a_),r_*math.sin(a_),.55,q)
        l=bpy.data.lights.new('船灯','POINT'); l.energy=60; l.color=(1,.6,.25); l.shadow_soft_size=.1; o=bpy.data.objects.new('船灯',l); s.collection.objects.link(o); o.location=(r_*math.cos(a_),r_*math.sin(a_)-.2,1.5); put(rock(60,GOLD,3,.1,1.,link=True),r_*math.cos(a_),r_*math.sin(a_),1.05,0,.13)
    C=[conifer(k,bark,nd,H=7.5,R=.22,L0=2.1) for k in range(3)]; a=np.array([.35,.75,1.2,1.65,2.1,2.55,2.95,3.4]); r=rg.uniform(7.7,8.7,8); x,y=r*np.cos(a),r*np.sin(a); scatter('松',C,np.stack([x,y,H(x,y)-.1],1),np.stack([x*0,x*0,rg.random(8)*6],1),rg.uniform(.7,1.05,8)); x,y=pts(70,2,9); n=70; scatter('萤',[rock(61,emis('萤火',(.80,1.,.35),9.),2,.1,1.)],np.stack([x,y,rg.uniform(1.2,5.5,n)],1),None,rg.uniform(.025,.045,n))
if N==4: # 玻璃温室
    house=lambda x,y:(np.abs(x)<4.4)&(np.abs(y-1)<3.6); H,R=isle(21,10,.09,1.2,cut=lambda x,y,z:z*(1-(1-ss(4.5,6.5,np.hypot(x,(y-1)*1.2)))*.9)+.8); cover(H,R,house); Z0=.95
    gl,gt=mat('玻璃'); gt.set(gt.b,'Base Color',(.72,.90,.88)); gt.set(gt.b,'Roughness',.05); gt.set(gt.b,'Alpha',.11); gt.set(gt.b,'Specular IOR Level',.8); ir=flat('铁',(.86,.88,.82),.4,.1); sl=pbr('基','rock',.6,.8,.06,.8,tint=(1.4,1.3,1.2)); box('基座',(0,1,Z0-.1),(9.0,7.2,.7),sl)
    y0,y1=-2.4,4.4; a=np.linspace(0,np.pi,17); X=-4.1*np.cos(a); Zz=Z0+.3+1.6*np.clip(np.sin(a)*6,0,1)+3.6*np.sin(a); mb=MB()
    V=np.concatenate([np.stack([X,X*0+y_,Zz],1) for y_ in(y0,y1)]); o=mesh('玻',V,np.array([[i,i+1,i+18,i+17] for i in range(16)]),gl); o.visible_shadow=False
    for y_ in(y0,y1): V=np.concatenate([[(0,y_,Z0+.3)],np.stack([X,X*0+y_,Zz],1)]); o=mesh('山墙',V,np.array([[0,i+1,i+2] for i in range(16)]),gl,smooth=False); o.visible_shadow=False
    for y_ in np.linspace(y0,y1,7): tube(mb,np.stack([X,X*0+y_,Zz],1),np.full(17,.085 if y_ in(y0,y1) else .055),6)
    for i in range(0,17,2): tube(mb,np.array([(X[i],y0,Zz[i]),(X[i],y1,Zz[i])]),np.full(2,.05),6)
    for x_ in(-2.4,-1.,1.,2.4): i=np.interp(x_,X,Zz); tube(mb,np.array([(x_,y0,Z0+.3),(x_,y0,i)]),np.full(2,.06),6)
    tube(mb,np.array([(-4.1,y0,Z0+2.0),(4.1,y0,Z0+2.0)]),np.full(2,.07),6); mb.obj('骨架',[ir]); box('门',(0,y0-.06,Z0+1.35),(1.7,.12,2.2),flat('门绿',(.035,.16,.09),.5)); put(rock(60,GOLD,3,.1,1.,link=True),0,-3.0,Z0+3.1,0,.22); l=bpy.data.lights.new('屋灯','POINT'); l.energy=520; l.color=(1,.80,.46); l.shadow_soft_size=1.; o=bpy.data.objects.new('屋灯',l); s.collection.objects.link(o); o.location=(0,1,Z0+3.6)
    B=[broadleaf(k,bark,gn,H=3.4,R=.13,per=60,L=.30,W=.20) for k in(4,5)]+[fern(k,gr,11,1.7) for k in(1,2)]; x=np.array([-2.6,2.4,-.6,-3.2,3.1,1.2,-1.8,.3]);y=np.array([2.2,2.6,3.2,-.6,-.4,-1.0,-1.2,1.0]); scatter('室内',B,np.stack([x,y,x*0+Z0+.25],1),np.stack([x*0,x*0,rg.random(8)*6],1),rg.uniform(.85,1.2,8),np.array([0,1,0,2,3,2,3,2])); FF=[daisy(k,[st,f,ye],.85,.16,9,n=4) for k,f in enumerate((pkf,yl,wh))]; x,y=rg.uniform(-3.5,3.5,40),rg.uniform(-2.,4,40); scatter('室花',FF,np.stack([x,y,x*0+Z0+.25],1),None,rg.uniform(.8,1.3,40)); x=np.concatenate([rg.uniform(-5.6,-4.7,9),rg.uniform(4.7,5.6,9),rg.uniform(-4,-1.2,6),rg.uniform(1.2,4,6)]); y=np.concatenate([rg.uniform(-2.6,4,18),rg.uniform(-4.1,-3.2,12)]); scatter('墙花',FF,np.stack([x,y,H(x,y)],1),None,rg.uniform(.6,.9,30)); T=T3(0,5.6,1); x=np.array([-7.4,7.3,-6.4,6.6]);y=np.array([1.4,1.8,5.0,5.2]); scatter('树',T,np.stack([x,y,H(x,y)-.1],1),np.stack([x*0,x*0,rg.random(4)*6],1),rg.uniform(.8,1.05,4))
if N==5: # 樱花林和石头琴
    H,R=isle(31,10,.12,1.2,cut=lambda x,y,z:z+.9); cover(H,R,lambda x,y:x*0>1,(wh,pkf)); sb=pbr('樱皮','bark',.8,1.,.03,.7,tint=(2.6,1.9,1.6)); pk=leafmat('樱瓣',(.88,.50,.62),(.98,.82,.88),.6,.6,.15,(1.12,1.,1.04),.02); C=[cherry(k+1,sb,pk,H=[9.0,6.6,6.0][k],R=[.42,.33,.30][k],per=64,r=.105,nb=(10,7,6)) for k in range(3)]; x=np.array([-1.6,5.4,-6.2,1.8,-4.6]);y=np.array([3.0,3.4,1.0,6.4,6.0]); scatter('樱',C,np.stack([x,y,H(x,y)-.15],1),np.stack([x*0,x*0,np.array([.4,2.,3.3,1.,5.])],1),np.array([1.12,1.05,1.,.95,.85]),np.array([0,1,2,2,1]))
    sl=pbr('琴石','rock',.55,.9,.06,.7,tint=(1.5,1.45,1.4),moss=.25)
    for k in range(6): h=1.0+.34*k; a=-2.55+.40*k; x_,y_=5.0*math.cos(a)+.6,5.0*math.sin(a)+.4; o=box('琴板',(x_,y_,float(H(x_,y_)[0])+h/2-.1),(.95,.30,h),sl,a+math.pi/2); mb=MB(); t_=np.linspace(0,2*np.pi,16); tube(mb,np.stack([.17*np.cos(t_),t_*0-.17,.17*np.sin(t_)+h*.18],1),np.full(16,.028),5); q=mb.obj('刻',[GOLD]); q.location=o.location; q.rotation_euler=o.rotation_euler
    pt=[]; q=rng_=rg; n=420; x,y=pts(n,0,R*.98); scatter('落瓣',[petal_ for petal_ in [cherry(9,sb,pk,H=.01,R=.001,per=8,r=.1,nb=(1,1,1))]],np.stack([x,y,H(x,y)+.25],1),rg.random((n,3))*6.28,rg.uniform(.8,1.3,n))
if N==6: # 雪山水源：雪峰、水车、小木屋
    def cut(x,y,z): r=np.hypot(x-1.8,y-3.6); m=np.clip(1-r/6.6,0,1); return z+.6+9.6*m**1.15*(.42+1.0*ridged(x*.30+3,y*.30+1,7))
    H,R=isle(43,10,.10,1.2,cut=cut); C=[conifer(k+1,bark,nd,H=6.4,R=.2,L0=1.9) for k in range(2)]
    snm,snt=mat('雪针'); a_=snt.attr('rnd').outputs['Fac']; uz=snt.n('ShaderNodeSeparateXYZ',{0:snt.n('ShaderNodeNewGeometry').outputs['True Normal']}).outputs[2]; no=snt.n('ShaderNodeTexNoise',{0:snt.n('ShaderNodeTexCoord').outputs['Object'],2:1.5,3:4.}).outputs[0]; sn=snt.math('MULTIPLY',snt.rng(snt.math('ADD',snt.math('MULTIPLY',a_,.45),no),.46,.72),.92); snt.set(snt.b,'Base Color',snt.mix(sn,snt.mix(a_,(.030,.066,.044),(.070,.115,.070)),(.86,.91,.98))); CN=[conifer(k+1,bark,snm,H=6.4,R=.2,L0=1.9) for k in range(3)]
    x=np.array([-7.6,-6.4,-8.0,-4.9,7.6,6.8,-6.6,-3.4]);y=np.array([-.6,2.6,1.4,4.8,-2.0,-4.0,-3.4,6.4]); scatter('雪松',CN,np.stack([x,y,H(x,y)-.1],1),np.stack([x*0,x*0,rg.random(8)*6],1),rg.uniform(.7,1.05,8))
    zf=float(H(-1.6,-3.4)[0]); snw=flat('雪',(.90,.94,.99),.6); box('屋',(-3.0,-3.0,zf+1.0),(2.9,2.4,2.0),wood,.25); V=np.array([(-1.9,-1.55,0),(1.9,-1.55,0),(1.9,1.55,0),(-1.9,1.55,0),(-1.9,0,1.55),(1.9,0,1.55)]); o=mesh('顶',V,[np.array([[0,1,5,4],[3,4,5,2]]),np.array([[0,4,3],[1,2,5]])],snw,smooth=False); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.28; put(o,-3.0,-3.0,zf+1.9,.25); box('窗',(-3.0-.30*0+.32,-4.22,zf+1.15),(.7,.10,.75),GOLD,.25); l=bpy.data.lights.new('窗','POINT'); l.energy=90; l.color=(1,.62,.25); l.shadow_soft_size=.3; o=bpy.data.objects.new('窗',l); s.collection.objects.link(o); o.location=(-2.5,-5.0,zf+1.2)
    wh_=bpy.data.objects.new('水车',None); s.collection.objects.link(wh_); mb=MB(); t_=np.linspace(0,2*np.pi,33)
    for q in(-.45,.45): [tube(mb,np.stack([rr*np.cos(t_),t_*0+q,rr*np.sin(t_)],1),np.full(33,.09),6) for rr in(1.75,1.25)]
    for k in range(10): a=k*2*np.pi/10; tube(mb,np.array([(0,-.45,0),(1.75*math.cos(a),-.45,1.75*math.sin(a))]),np.full(2,.06),5); tube(mb,np.array([(0,.45,0),(1.75*math.cos(a),.45,1.75*math.sin(a))]),np.full(2,.06),5)
    o=mb.obj('轮',[wood]); o.parent=wh_
    for k in range(10): a=k*2*np.pi/10+.1; o=box('斗',(1.55*math.cos(a),0,1.55*math.sin(a)),(.62,.95,.09),wood); o.rotation_euler=(0,-a,0); o.parent=wh_
    put(wh_,.9,-4.6,zf+1.7,.12,1.15); mb=MB(); u=np.linspace(0,1,14)[:,None]; tube(mb,np.array((5.2,-1.6,zf+4.6))*(1-u)+np.array((2.2,-4.6,zf+4.05))*u,np.full(14,.20),8); mb.obj('水槽',[wood]); [box('架',(q_,p_,zf+h_/2),(.16,.16,h_),wood) for q_,p_,h_ in((2.7,-4.1,4.0),(4.3,-2.5,4.3))]; fall((2.15,-4.65,zf+4.0),3.7,.42,wf,.35,(-1,-.2,0)); sheet(1.9,-7.0,zf+.12,2.2,8.5,2.4); W_=water('冰水',(.10,.36,.48)); a=np.linspace(0,2*np.pi,33)[:-1]; V=np.concatenate([[(1.8,-5.6,zf+.16)],np.stack([1.8+1.9*np.cos(a),-5.6+1.5*np.sin(a),a*0+zf+.14],1)]); mesh('潭',V,np.array([[0,1+i,1+(i+1)%32] for i in range(32)]),W_)
look(cam,(0,-34,12.5),(0,0,(1.1,1.0,1.1,1.2,2.6,1.2)[N-1]),(39,37.5,38,37,42,38)[N-1]); bpy.context.view_layer.update(); ex=f'{FW}/tmp_isle{N}.exr'; dt=render(ex); im,z=post.read(ex,True); a=np.clip(im[...,3],0,1); rgb=im[...,:3]/np.maximum(a,.02)[...,None]*(a>.004)[...,None]
d=post.dev(rgb,ev=.45 if not NIGHT else .75,bl=.0,vig=0.,sat=1.25,grain=0.); os.makedirs(FW+'/isles',exist_ok=True); cv2.imwrite(f'{FW}/isles/{N}.png',np.dstack([d[...,::-1],(a*np.clip((W-np.arange(W))/(W*.24),0,1)[:,None]**.8*255).astype(np.uint8)])); print('岛',N,'%.0fs'%dt)
