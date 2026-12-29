"""02 追逐一束光（4.0–10.6 秒）：贴水飞 → 森林 → 吊桥 → 峡谷急流 → 瀑布"""
from run import *
F0,F1=80,256; clear(); s,cam=setup(spp=6,bounces=4,ao_dist=8); rg=np.random.default_rng(11)
SUN=np.array((-.62,.42,.62)); SUN/=np.linalg.norm(SUN); sky(.62,math.atan2(SUN[0],SUN[1]),.17,sun=.0,dust=1.6); sunlamp(SUN,9.5,.012,(1,.87,.68)); sunlamp((.35,-.75,.55),2.6,.6,(.80,.92,1.))   # 后一盏：雾拿掉以后两岸太暗，补一点天光
LIP=140.; rc=lambda y:3.2*np.sin(y*.045)*ss(-10,30,y)*(1-ss(105,135,y)); hw=lambda y:34*(1-ss(-28,10,y))+4.2+1.0*np.sin(y*.13)-.6*ss(100,130,y); cy=lambda y:ss(94,116,y)
def H(x,y):
    d=np.abs(x-rc(y))-hw(y)+1.1*(fbm(x*.25,y*.25,3)-.5)*2; bk=ss(-1.2,2.2,d); base=-1.3+bk*(1.75+.9*fbm(x*.12+5,y*.12,3))+ss(3,40,d)*9*fbm(x*.03,y*.03+3,3)*(1-ss(-40,0,-y-30)*.0); sh=ss(-40,6,y); base=np.where(d<0,-1.3+bk*1.2,base)*1.
    wall=(ss(.2,2.6,d-.9*ridged(x*.10,y*.12,4))*13+ss(4.,9.,d)*9+ss(12,30,d)*6)*(.72+.55*ridged(x*.05+3,y*.06,5)); z=base*(1-cy(y)*bk)+cy(y)*bk*(wall+.4); z=z-ss(LIP-.5,LIP+1.2,y)*(0)
    far=ss(30,120,np.abs(x))*30*ridged(x*.008,y*.008+9,5)*sh; z=z+far; drop=ss(LIP+.6,LIP+2.0,y); return z*(1-drop)-40.*drop
gs=pbr('岸','litter',.42,.7,.05,.8,moss=.95,mossup=.62); ck=pbr('岩壁','rock',.13,1.,.35,.82,tint=(1.05,1.,.92),moss=.75,mossup=.72)
g=grid(dense(-150,150,.22,5.,0,40),np.arange(-60,LIP+60,.30),H,[gs]); g.data.materials.append(ck); n=len(g.data.polygons); me=g.data; nz=np.zeros(n*3,np.float32); me.polygons.foreach_get('normal',nz); ce=np.zeros(n*3,np.float32); me.polygons.foreach_get('center',ce); ce=ce.reshape(-1,3); me.polygons.foreach_set('material_index',((nz.reshape(-1,3)[:,2]<.62)|(ce[:,1]>112)).astype(np.int32))
# 水面 + 瀑布
yy=np.concatenate([np.arange(-400,-60,8.),np.arange(-60,LIP+.1,.35)]); xx=np.linspace(-1,1,41); Y,X=np.meshgrid(yy,xx,indexing='ij'); W=np.where(Y<-28,400,hw(Y)+3.5); wx=rc(Y)+X*W; rap=ss(70,112,Y); wz=.16*rap*(fbm(wx*.9,Y*.7,4)-.5)*2+.05*(fbm(wx*.7,Y*.7,3)-.5); foam=rap*(.10+.62*ridged(wx*.22,Y*.07,4)+.35*ss(LIP-9,LIP-1,Y)); wz=wz-.075*np.clip(Y-(LIP-3),0,9)**2; wz=wz-.0
fr=range(F0-1,F1+2); wm=water('河水',(.010,.045,.040),.05,.30,.10,.42,flow=(0,-.055),foam='foam',frames=(F0-1,F1+1)); i=np.arange(Y.size).reshape(Y.shape); mesh('河',np.stack([wx,Y,wz],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),wm,attrs={'foam':foam.ravel()})
def fallmat():
    m,t=mat('瀑布'); mp=t.n('ShaderNodeMapping',{0:t.n('ShaderNodeUVMap',uv_map='uv').outputs[0],3:(1.,1.,1.)}); hs=0
    for f in(F0-1,F1+1): mp.inputs[1].default_value=(0,f*.075,0); mp.inputs[1].keyframe_insert('default_value',frame=f)
    a=t.n('ShaderNodeTexNoise',{0:t.n('ShaderNodeMapping',{0:mp,3:(9,.55,1)}),2:3.,3:7.,4:.62}).outputs[0]; b=t.n('ShaderNodeTexNoise',{0:t.n('ShaderNodeMapping',{0:mp,3:(26,1.6,1)}),2:3.,3:4.}).outputs[0]; k=t.rng(t.math('ADD',a,t.math('MULTIPLY',b,.45)),.52,.92); t.set(t.b,'Base Color',t.mix(k,(.18,.33,.35),(.92,.96,.98))); t.set(t.b,'Roughness',.35); t.set(t.b,'Subsurface Weight',.0); t.set(t.b,'Normal',t.n('ShaderNodeBump',{'Strength':.8,'Distance':.25,'Height':k})); ed=t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeUVMap',uv_map='uv')}); e=t.math('ABSOLUTE',t.math('SUBTRACT',ed.outputs[0],.5)); al=t.rng(t.math('ADD',k,t.rng(e,.34,.5,.9,-.5)),.12,.42); t.set(t.b,'Alpha',al); return m
fm=fallmat()
for dy,wd,ns in((0,1.,0),(.55,.9,7)):
    u=np.linspace(0,1,49); q=np.linspace(0,1,70); U,Q=np.meshgrid(u,q); w0=hw(LIP)+1.6; fy=LIP-.12+dy*Q*3+3.4*Q**.5+.35*(fbm(U*9+ns,Q*2,3)-.5); fz=-.655-30.*Q**1.25-dy*.15; fx=rc(LIP)+(U-.5)*2*w0*wd*(1+.35*Q)+.5*(fbm(U*5+ns,Q*4,2)-.5); i=np.arange(U.size).reshape(U.shape); mesh('瀑布',np.stack([fx,fy,fz],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),fm,uv=np.stack([U,Q],-1).reshape(-1,2))
X,Y=np.meshgrid(np.concatenate([np.linspace(-900,-40,12),np.linspace(-34,34,140),np.linspace(40,900,12)]),np.concatenate([np.linspace(LIP+1,LIP+60,120),np.linspace(LIP+70,LIP+3000,14)])); r=np.hypot(X,(Y-LIP-5)*1.0); i=np.arange(X.size).reshape(X.shape); pm=water('潭',(.012,.075,.075),.05,.5,.10,.4,flow=(0,.03),foam='foam',frames=(F0-1,F1+1)); mesh('潭',np.stack([X,Y,-30.6+.25*np.exp(-r/6)*np.sin(r*1.7)],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),pm,attrs={'foam':np.clip((1.30-r/17)*(.45+1.25*ridged(X*.16+2,Y*.16,5))+.55*np.clip(1-r/6,0,1)+.62*np.clip(1-r/46,0,1)*np.clip(ridged(X*.085+7+.04*r,Y*.085,5)*1.9-.95,0,1),0,1).ravel()})
# 植物模子
bark2=pbr('皮2','bark',.5,1.,.06,.9,moss=.9,mossup=.45)
lf=leafmat('叶',(.035,.095,.012),(.11,.19,.028),.42); lf2=leafmat('叶2',(.06,.12,.012),(.20,.25,.035),.45); gr=leafmat('草',(.04,.095,.014),(.13,.18,.035),.35,.5,.3); fe=leafmat('蕨',(.03,.085,.012),(.09,.16,.022),.4)
TK=dict(levels=3,nb=(13,7,5),spread=.75,ratio=(.42,.5,.5),first=.42,up=.10,wob=.14); trees=[broadleaf(k,bark2,[lf,lf2][k%2],H=[13,16,11,14][k],R=[.34,.46,.27,.38][k],per=34,L=.19,W=.11,**TK) for k in range(4)]
def place(n,y0,y1,dmin,dmax,sep=0,pw=1.6):
    y=rg.uniform(y0,y1,n); sd=np.where(rg.random(n)<.5,-1,1); d=dmin+(dmax-dmin)*rg.random(n)**pw; x=rc(y)+sd*(hw(y)+d)
    if sep:
        k=[]; 
        for j in range(n):
            if all((x[j]-x[q])**2+(y[j]-y[q])**2>sep**2 for q in k[-400:]): k.append(j)
        x,y=x[k],y[k]
    return np.stack([x,y,H(x,y)],1)
P=place(420,2,98,1.4,46,5.0,1.2); far=place(300,-26,0,3,60,4.6,1.); P=np.concatenate([P,far]); top=place(420,98,LIP-3,9,60,3.4,1.2); P=np.concatenate([P,top]); m=len(P); st=[scatter('树',trees,P-np.array((0,0,.25)),np.stack([rg.normal(0,.04,m),rg.normal(0,.04,m),rg.random(m)*6.28],1),rg.uniform(.75,1.25,m),rng=rg)]
gg=[grass(k,gr,30,.34,.09,.007) for k in range(3)]+[fern(k,fe,L=.8) for k in range(2)]; Q=place(26000,-22,100,.0,16,0,1.5); Q=Q[Q[:,2]>-.05]; m=len(Q); st.append(scatter('草',gg,Q,np.stack([rg.normal(0,.12,m),rg.normal(0,.12,m),rg.random(m)*6.28],1),rg.uniform(.6,1.5,m),rg.choice(5,m,p=[.28,.28,.28,.08,.08])))
rk=pbr('石','rock',.42,1.,.12,.8,moss=.85,mossup=.55,obj_rand=.2); wet=pbr('湿石','rock',.42,1.,.12,.35,tint=(.55,.55,.55),moss=.3,mossup=.8,spec=.6); rs=[rock(k,rk,flat=[.7,.55,.8][k%3]) for k in range(4)]; rw=[rock(k+9,wet) for k in range(3)]
Q=place(420,0,100,-.8,7,0,1.4); m=len(Q); st.append(scatter('石',rs,Q-np.array((0,0,.1)),rg.random((m,3))*np.array((.4,.4,6.28)),rg.uniform(.15,.85,m)**1.3))
y=np.concatenate([rg.uniform(72,LIP-2,120)]); m=len(y); x=rc(y)+rg.uniform(-1,1,m)*(hw(y)); keep=np.abs(x-rc(y))>1.7; x,y=x[keep],y[keep]; m=len(x); st.append(scatter('湿石',rw,np.stack([x,y,np.full(m,-.15)],1),rg.random((m,3))*np.array((.4,.4,6.28)),rg.uniform(.25,.8,m)))
# 峡谷崖壁：嵌进去的大石块 + 垂下来的蕨
m=150; y=rg.uniform(99,LIP,m); sd=np.where(rg.random(m)<.5,-1,1); z=rg.uniform(-.5,15,m); x=rc(y)+sd*(hw(y)+1.3+z*.10+rg.random(m)*.8); rb=[rock(k+20,ck,6,.8,.75,cuts=13) for k in range(4)]; st.append(scatter('崖石',rb,np.stack([x,y,z],1),rg.random((m,3))*6.28,np.stack([rg.uniform(.9,1.8,m),rg.uniform(1.4,3.2,m),rg.uniform(.7,1.7,m)],1)))
m=700; y=rg.uniform(97,LIP-1,m); sd=np.where(rg.random(m)<.5,-1,1); z=rg.uniform(.3,13,m)**1.0; x=rc(y)+sd*(hw(y)+.7+z*.10+rg.random(m)*.5); st.append(scatter('崖蕨',gg[2:],np.stack([x,y,z],1),np.stack([np.zeros(m),-sd*rg.uniform(.5,1.1,m),rg.random(m)*6.28],1),rg.uniform(.7,1.7,m)))
# 大树根：横跨水面
mb=MB(); 
for by,sd,k in((38,-1,5),(56,1,6)):
    c=np.array((rc(by)+sd*(hw(by)+3.4),by,.6)); tube(mb,np.array([c+(0,0,z) for z in np.linspace(-1,15,10)])+rg.normal(0,.12,(10,3)),np.linspace(1.75,1.0,10)*(1+.9*np.exp(-np.linspace(0,9,10))),22,vs=.5,bumps=.16)
    for j in range(k):
        a=(j/(k-1)-.5)*2.3; e=c+np.array((-sd*math.cos(a)*rg.uniform(6.5,10.5),math.sin(a)*7,-1.7)); t=np.linspace(0,1,16)[:,None]; q=(c+(0,0,1.3+rg.random()*2.4))*(1-t)+e*t+np.array((0,0,1.))*np.sin(np.pi*t**.7)*rg.uniform(1.2,2.7)+np.cumsum(rg.normal(0,.07,(16,3)),0)*t; tube(mb,q,np.linspace(.52,.10,16)*rg.uniform(.7,1.1),12,vs=.7,bumps=.14)
mb.obj('树根',[bark2])
# 吊桥
wd=pbr('旧木','bark',1.4,.7,.02,.8,tint=(1.5,1.35,1.15)); BY=84; bx=rc(BY); hx=hw(BY)+4.6; mb=MB(); cat_=lambda u,a,s:a+s*(u**2)
for j in range(58):
    u=(j/57-.5)*2; z=6.1+1.15*u*u; w=.13; p=np.array((bx+u*hx,BY,z)); ang=rg.normal(0,.03); q=np.array([[sx*w*.8,sy*1.0+rg.normal(0,.03),sz*.035] for sz in(-1,1) for sy in(-1,1) for sx in(-1,1)]); q[:,2]+=q[:,0]*ang; mb.add(p+q,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],np.tile((.3,j*.37),(8,1)))
rp=[]; u=np.linspace(-1,1,40)
for sy in(-1,1):
    for zz in(0,1.15): tube(mb,np.stack([bx+u*hx,np.full(40,BY+sy*1.02),6.1+zz+1.15*u*u+.02],1),np.full(40,.045 if zz else .06),7,vs=6)
    for j in range(24): v=(j/23-.5)*2; tube(mb,np.array([(bx+v*hx,BY+sy*1.02,6.1+1.15*v*v+q) for q in(0,.6,1.15)]),np.full(3,.018),5,vs=6)
    for sx in(-1,1): px=bx+sx*(hx+.1); tube(mb,np.array([(px,BY+sy*1.05,z) for z in(H(np.array([px]),np.array([BY]))[0]-1,4,9.0)]),np.full(3,.17),9,vs=2)
mb.obj('吊桥',[wd])
# 雾气：水边一层薄光（贴片很软，便宜）
def puff(name,P,S,k,col=(1,.93,.82)):
    m,t=mat(name); r=t.n('ShaderNodeVectorMath',operation='LENGTH'); t.set(r,0,t.n('ShaderNodeVectorMath',{0:t.n('ShaderNodeTexCoord').outputs['UV'],1:(.5,.5,0)},operation='SUBTRACT').outputs[0]); f=t.rng(r.outputs['Value'],.05,.5,1,0); nz=t.n('ShaderNodeTexNoise',{0:t.n('ShaderNodeTexCoord').outputs['Object'],2:1.6,3:5.}).outputs[0]; a=t.math('MULTIPLY',t.math('POWER',f,1.6),t.math('MULTIPLY',t.rng(nz,.3,.75),t.math('MULTIPLY',t.rng(t.n('ShaderNodeCameraData').outputs['View Distance'],3.,20.,0.,1.),k))); mx=t.n('ShaderNodeMixShader',{0:a,1:t.n('ShaderNodeBsdfTransparent'),2:t.n('ShaderNodeEmission',{0:col,1:1.})}); t.set(t.out,0,mx)
    for p,sz in zip(P,S): o=mesh(name,[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],m); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); o.location=p; o.scale=(sz[0],1,sz[1]); o.visible_shadow=False; o.visible_glossy=False; o.visible_diffuse=False
_=[rg.normal(0,3) for _ in range(4)] # 12-29 晚：原来这里有四片暖黄的雾，横在两岸像贴了块板子，用户说像森林的光雾没收干净，拿掉了（随机数照样取，后面的水花才不变）
# 换成贴着水面的薄水汽：冷白、很低、一小团一小团，越近瀑布口越浓
s.cycles.transparent_max_bounces=64; r2=np.random.default_rng(77); _y=np.concatenate([r2.uniform(20,95,int(os.environ.get('MN','12'))),r2.uniform(100,139,14)]); _n=len(_y); puff('水汽',[(rc(q)+r2.normal(0,1)*(hw(q)*.45),q,.25+.35*r2.random()) for q in _y],[(r2.uniform(2.2,4.6),r2.uniform(.45,.95)) for _ in _y],float(os.environ.get('MO','.13')),(.86,.94,1.)); puff('峡雾',[(0,q,3.0) for q in(118,128,138)],[(9,3.1)]*3,.26,(.90,.95,1.)); puff('潭雾',[(rg.normal(0,4),LIP+rg.uniform(5,13),-26+rg.random()*9) for _ in range(12)],[(11,8)]*12,.20,(.85,.93,1.))
# 水花：高低不齐的水柱、往外抛的水滴、一团细雾（12-28 重做，原来像白毛球）
def ballist(name,ob,P,V,S,T0,g=9.8):
    """每颗按抛物线飞：T0 起跳时刻，落回水面就缩没"""
    me=bpy.data.meshes.new(name); n=len(P); me.vertices.add(n); me.vertices.foreach_set('co',P.astype(np.float32).ravel())
    a=me.attributes.new('vel','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',V.astype(np.float32).ravel())
    for nm,v in(('s',S),('t0',T0)): a=me.attributes.new(nm,'FLOAT','POINT'); a.data.foreach_set('value',v.astype(np.float32))
    o=bpy.data.objects.new(name,me); s.collection.objects.link(o); ng=bpy.data.node_groups.new(name,'GeometryNodeTree')
    for io in('INPUT','OUTPUT'): ng.interface.new_socket('Geometry',in_out=io,socket_type='NodeSocketGeometry')
    t=NT(ng); gi=t.n('NodeGroupInput'); at=lambda q,k:t.n('GeometryNodeInputNamedAttribute',{'Name':q},data_type=k).outputs[0]; dt=t.math('SUBTRACT',t.n('GeometryNodeInputSceneTime').outputs['Seconds'],at('t0','FLOAT')); life=1.15; tm=t.math('MULTIPLY',t.math('FRACT',t.math('DIVIDE',dt,life)),life); vm=lambda op,**k:t.n('ShaderNodeVectorMath',k.get('i'),operation=op).outputs[0]
    mv=vm('ADD',i={0:vm('SCALE',i={0:at('vel','FLOAT_VECTOR'),3:tm}),1:t.n('ShaderNodeCombineXYZ',{2:t.math('MULTIPLY',t.math('MULTIPLY',tm,tm),-g/2)}).outputs[0]}); sp=t.n('GeometryNodeSetPosition',{0:gi.outputs[0],'Offset':mv}); mp=t.n('GeometryNodeMeshToPoints',{0:sp.outputs[0]}); oi=t.n('GeometryNodeObjectInfo',{'Object':ob,'As Instance':True}); sc=t.math('MULTIPLY',at('s','FLOAT'),t.rng(tm,0,.10,.2,1.)); ip=t.n('GeometryNodeInstanceOnPoints',{'Points':mp.outputs[0],'Instance':oi.outputs['Geometry'],'Scale':t.n('ShaderNodeCombineXYZ',{0:sc,1:sc,2:sc}).outputs[0]}); t.n('NodeGroupOutput',{0:ip.outputs[0]}); o.modifiers.new('i','NODES').node_group=ng; return o
import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=2,radius=1); me=bpy.data.meshes.new('滴'); b.to_mesh(me); b.free(); me.shade_smooth(); dm,dt_=mat('水滴'); dt_.set(dt_.b,'Base Color',(.90,.96,1.)); dt_.set(dt_.b,'Roughness',.12); dt_.set(dt_.b,'Subsurface Weight',.0); dt_.set(dt_.b,'Emission Color',(.75,.92,1.)); dt_.set(dt_.b,'Emission Strength',.22); me.materials.append(dm); drp=bpy.data.objects.new('滴',me)
nj=34; ja=rg.random(nj)*6.28; jr=2.0+7.5*rg.random(nj)**.8; jh=rg.uniform(4.5,15.5,nj)*(1.12-jr/14); q=rg.integers(0,nj,15000); PJ=np.stack([np.cos(ja[q])*jr[q],LIP+6+np.sin(ja[q])*jr[q]*.75,np.full(len(q),-30.5)],1)+rg.normal(0,.28,(len(q),3)); u_=rg.random(len(q))**.55; VJ=np.stack([np.cos(ja[q])*(1.2+2.2*rg.random(len(q))),np.sin(ja[q])*(1.2+2.2*rg.random(len(q))),jh[q]*u_],1)+rg.normal(0,.55,(len(q),3)); ballist('水柱',drp,PJ,VJ,.018+.075*rg.random(len(q))**3,8.+rg.random(len(q))*1.15)
nf=5200; ballist('坠线',drp,np.stack([rg.normal(0,5.5,nf),LIP+3.5+rg.gamma(2.2,2.6,nf),rg.uniform(-26,4,nf)],1),np.stack([rg.normal(0,.3,nf),rg.uniform(.5,2.2,nf),-rg.uniform(8,15,nf)],1),.010+.040*rg.random(nf)**3,8.+rg.random(nf)*1.15)
puff('水花雾',[(rg.normal(0,5.),LIP+6+rg.normal(0,3.5),-29.2+3.4*rg.random()) for _ in range(16)],[(rg.uniform(3.5,8),rg.uniform(2.,4.5)) for _ in range(16)],.30,(.90,.97,1.))
# 镜头：秒 → 位置
cx=lambda y:float(rc(np.float64(y))); CK=[(3.2,(-.6,-68,2.6)),(3.8,(0,-58,1.6)),(4.5,(.5,-44,.55)),(5.1,(-.4,-24,.42)),(5.7,(0,-4,.62)),(6.3,(cx(16)+.3,16,1.0)),(6.9,(cx(36)+.8,36,1.25)),(7.5,(cx(55)-.8,55,1.15)),(8.1,(cx(74),74,1.7)),(8.6,(cx(91),91,1.3)),(9.1,(cx(108)+.5,108,1.05)),(9.55,(cx(124)-.4,124,1.25)),(9.90,(0,137.0,1.9)),(10.12,(0,144.5,-3.2)),(10.32,(0,149.8,-14.5)),(10.46,(0,152.4,-27.0)),(10.60,(0,153.6,-34)),(11.,(0,154,-44))]
LK=lambda t:path(CK,t+.42)
L=light_leaf(9.,.34); Lp=lambda t:np.array(path(CK,t+.10+.02*math.sin(t*2)))+np.array((.55*math.sin(t*3.1)+.35,1.1,.18+.22*math.sin(t*4.3+1)))
for f in fr: t=f/FPS; key(L,f,location=Lp(t),rotation_euler=(.5+.5*math.sin(t*5),.9*math.sin(t*4.1),t*3.2))
D=[];SZ=[]
for t in np.arange(3.25,10.5,.0022): D.append(Lp(t)+rg.normal(0,.16,3)*(1,2,1)-np.array((0,0,.02))); SZ.append(.0009+.0030*rg.random()**4)
dust('光尘',np.array(D),np.array(SZ),60)
# 蝴蝶：从路边飞起
bm=leafmat('蝶',(.05,.22,.62),(.10,.45,.85),.35,.35,.5,(1,1.2,1.4),.12); bm2=leafmat('蝶2',(.85,.42,.05),(.95,.65,.12),.4,.35,.4,(1.2,1,.7))
for k in range(26):
    a=np.array((cx(44)+rg.uniform(-3.,3.4),rg.uniform(33,62),rg.uniform(.2,1.6))); v=np.array((rg.uniform(-1.6,1.6),rg.uniform(2.5,8),rg.uniform(1.0,3.0))); w=[]; pw=np.array([(0,-.012,0),(.0,.015,0),(.045,.05,0),(.062,.03,0),(.05,0,0),(.055,-.03,0),(.03,-.05,0),(.008,-.025,0)])*rg.uniform(.9,1.5)
    for sd in(-1,1): o=mesh('翅',pw*np.array((sd,1,1)),[tuple(range(4)),(0,3,4,5),(0,5,6,7)],[bm,bm2][k%3==0]); w.append((o,sd))
    ph=rg.random()*6
    for f in fr:
        t=f/FPS-6.6; q=a+v*max(0,t+.25)+np.array((.25*math.sin(t*6+ph),0,.18*math.sin(t*9+ph))); fl=math.sin(t*46+ph)*.95+.25
        for o,sd in w: key(o,f,location=q,rotation_euler=(.35,-sd*fl,ph))
for S_ in st:
    for L_ in S_: L_.cycles.use_motion_blur=False
def tick(t,f):
    p=np.array(path(CK,t)); l=np.array(LK(t)); q=ss(9.75,10.15,t); l=l*(1-q)+(p+np.array((0,3.2-2.4*ss(10.2,10.6,t),-3.)))*q; l[2]+=.25*(1-q); d=(path(CK,t+.3)[0]-path(CK,t-.1)[0]); return dict(p=p,l=l,fov=62+8*ss(8.6,9.6,t),roll=-.10*d*(1-q))
go('river',F0,F1,tick,cam,lambda f:dict(ev=.62+.22*float(ss(190,206,f))))
