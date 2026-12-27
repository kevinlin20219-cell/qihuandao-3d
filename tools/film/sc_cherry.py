"""03c 樱花（15.85–18.1 秒）：花瓣迎面扑来 → 樱花林 → 卷成粉色旋涡，盘旋升空 → 花瓣渐渐变成雪花"""
from run import *
F0,F1=379,436; clear(); s,cam=setup(spp=7,bounces=4,ao_dist=8); rg=np.random.default_rng(17); SUN=np.array((-.58,.66,.40)); SUN/=np.linalg.norm(SUN)
skyenv(FW+'/cherry_sky.hdr',SUN,(1.0,.66,.42),(.06,.19,.55),(2.4,1.15,.38),.5,mode=1,z0=560.,z1=1000.,scale=950.,cover=.27,dens=.022,ds=130.,da=.48,suncol=(4.6,3.1,1.8),top=(.27,.36,.56),bot=(.20,.23,.32),far=16000.,steps=110); sunlamp(SUN,10.,.012,(1,.84,.66)); sunlamp((.5,-.75,.45),3.6,.5,(1.,.93,.92))
bark=pbr('樱皮','bark',.8,1.,.03,.7,tint=(.75,.62,.62)); pk=leafmat('樱瓣',(.82,.48,.58),(.96,.80,.85),.52,.5,.25,(1.08,.96,1.02),.02); tr=[cherry(k+1,bark,pk,H=[6.4,7.2,5.8][k],R=[.27,.33,.24][k],per=56,r=.050,nb=(10,7,6)) for k in range(3)]; print([len(t.data.polygons) for t in tr])
G=lambda x,y:.35*(fbm(x*.10,y*.10,3)-.5)*2+.12*np.clip(np.abs(x)-2.5,0,4)+.04*(fbm(x*.7,y*.7,3)-.5)
C=(0.,9.) # 旋涡中心
P=[];S=[]
for k in range(13):
    for sx in(-1,1): y=-7+k*3.6+rg.normal(0,.6); x=sx*(4.3+rg.random()*1.3); P.append((x,y)); S.append(rg.uniform(.9,1.15))
for k in range(46):
    x,y=rg.uniform(-32,32),rg.uniform(-6,60)
    if abs(x)>9.5 or y>42: P.append((x,y)); S.append(rg.uniform(.85,1.25))
P=np.array(P); n=len(P); fx_=[scatter('樱',tr,np.stack([P[:,0],P[:,1],G(P[:,0],P[:,1])-.1],1),np.stack([rg.normal(0,.05,n),np.sign(P[:,0])*-.10+rg.normal(0,.04,n),rg.random(n)*6.28],1),S)]
soil=pbr('土','soil',.6,.6,.03,.9,tint=(.9,1.05,.6)); grid(dense(-70,70,.2,2.5,0,14),np.arange(-14,90,.3),G,soil)
gr=leafmat('草',(.04,.10,.015),(.13,.19,.035),.4,.5,.3); gg=[grass(k,gr,30,.15,.09,.005) for k in range(3)]; n=26000; x=np.sign(rg.random(n)-.5)*rg.random(n)**1.4*22; y=rg.uniform(-9,46,n); fx_.append(scatter('草',gg,np.stack([x,y,G(x,y)],1),np.stack([rg.normal(0,.12,n),rg.normal(0,.12,n),rg.random(n)*6.28],1),rg.uniform(.6,1.3,n)))
# 花瓣模子；飘落的会随时间变白、变成六角雪花
def petal():
    u=np.linspace(-1,1,5); v=np.linspace(0,1,7); U,V=np.meshgrid(u,v); w=.40*np.sin(np.pi*V**.75*.9+.12)**.8; x=U*w; y=V-.5-.10*(V>.95)*(1-np.abs(U)); z=.16*U**2*w*2+.22*(V-.4)**2; i=np.arange(35).reshape(7,5); return np.stack([x,y,z],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
m,t_=mat('飞瓣'); wt=t_.n('ShaderNodeValue'); wt.name='white'; rn=t_.n('ShaderNodeObjectInfo').outputs['Random']; q=t_.rng(t_.math('SUBTRACT',t_.math('MULTIPLY',wt.outputs[0],1.6),t_.math('MULTIPLY',rn,.6)),0,1); c=t_.mix(q,t_.mix(rn,(.80,.27,.43),(.93,.52,.64)),(.95,.97,1.)); t_.set(t_.b,'Base Color',c); t_.set(t_.b,'Roughness',.5); t_.set(t_.out,0,t_.n('ShaderNodeMixShader',{0:.5,1:t_.b,2:t_.n('ShaderNodeBsdfTranslucent',{0:c})})); V,F=petal(); po=mesh('瓣',V,F,m,link=False); pg=mesh('落瓣',V,F,pk,link=False)
n=30000; x=rg.normal(0,1,n)*4.2; y=rg.uniform(-9,40,n); fx_.append(scatter('落瓣',[pg],np.stack([x,y,G(x,y)+rg.uniform(.01,.12,n)],1),rg.random((n,3))*np.array((.8,.8,6.28)),rg.uniform(.022,.034,n)))
for L in fx_:
    for o in L: o.cycles.use_motion_blur=False
# 旋涡花瓣：几何节点里按时间算位置（绕轴转 + 上升），有真的动态模糊
def swirl(name,P,W,VV,S,AX,t0,size):
    """P 起点；W 角速度；VV 平移速度；AX 自转"""
    me=bpy.data.meshes.new(name); k=len(P); me.vertices.add(k); me.vertices.foreach_set('co',P.astype(np.float32).ravel())
    for nm,v in(('vel',VV),('spin',AX),('r0',rg.random((k,3))*6.28)): a=me.attributes.new(nm,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',v.astype(np.float32).ravel())
    for nm,v in(('w',W),('s',S)): a=me.attributes.new(nm,'FLOAT','POINT'); a.data.foreach_set('value',v.astype(np.float32))
    o=bpy.data.objects.new(name,me); s.collection.objects.link(o); ng=bpy.data.node_groups.new(name,'GeometryNodeTree')
    for io in('INPUT','OUTPUT'): ng.interface.new_socket('Geometry',in_out=io,socket_type='NodeSocketGeometry')
    t=NT(ng); gi=t.n('NodeGroupInput'); vec=lambda s_:t.n('GeometryNodeInputNamedAttribute',{'Name':s_},data_type='FLOAT_VECTOR').outputs[0]; fl=lambda s_:t.n('GeometryNodeInputNamedAttribute',{'Name':s_},data_type='FLOAT').outputs[0]; tm=t.math('SUBTRACT',t.n('GeometryNodeInputSceneTime').outputs['Seconds'],t0); sc=lambda a,b:t.n('ShaderNodeVectorMath',{0:a,3:b},operation='SCALE').outputs[0]; ad=lambda a,b:t.n('ShaderNodeVectorMath',{0:a,1:b},operation='ADD').outputs[0]
    mv=ad(t.n('GeometryNodeInputPosition').outputs[0],sc(vec('vel'),tm)); ro=t.n('ShaderNodeVectorRotate',{0:mv,1:(C[0],C[1],0),3:t.math('MULTIPLY',fl('w'),tm)},rotation_type='Z_AXIS').outputs[0]; sp=t.n('GeometryNodeSetPosition',{0:gi.outputs[0],'Position':ro}); mp=t.n('GeometryNodeMeshToPoints',{0:sp.outputs[0]}); oi=t.n('GeometryNodeObjectInfo',{'Object':po,'As Instance':True}); ip=t.n('GeometryNodeInstanceOnPoints',{'Points':mp.outputs[0],'Instance':oi.outputs['Geometry'],'Rotation':ad(vec('r0'),sc(vec('spin'),tm)),'Scale':t.n('ShaderNodeCombineXYZ',{0:fl('s'),1:fl('s'),2:fl('s')}).outputs[0]}); go_=t.n('NodeGroupOutput',{0:ip.outputs[0]}); o.modifiers.new('i','NODES').node_group=ng; return o
n=42000; a=rg.random(n)*6.28; r=.45+5.6*rg.random(n)**.9; z=rg.random(n)**.8*46-3; swirl('旋涡',np.stack([C[0]+np.cos(a)*r,C[1]+np.sin(a)*r,z],1),(2.6/(.7+r*.28))*rg.uniform(.8,1.2,n),np.stack([rg.normal(0,.2,n),rg.normal(0,.2,n),rg.uniform(2.,7.,n)],1),rg.uniform(.034,.066,n),rg.normal(0,3.4,(n,3)),16.4,1)
n=11000; swirl('迎面',np.stack([rg.normal(0,1.8,n),rg.uniform(-9,16,n),1.4+rg.normal(0,1.2,n)],1),np.zeros(n),np.stack([rg.normal(0,.5,n),-rg.uniform(1,5.5,n),rg.normal(.1,.5,n)],1),rg.uniform(.026,.046,n),rg.normal(0,4.5,(n,3)),15.9,1)
LV=light_leaf(7.,.20)
def tick(t,f):
    wt.outputs[0].default_value=float(ss(17.2,17.9,t)); wt.outputs[0].keyframe_insert('default_value',frame=f)
    q=float(ss(16.55,18.1,t)); th=-math.pi/2+3.4*q**1.25; r=2.6*(1-.25*q); SPp=np.array((C[0]+r*math.cos(th),C[1]+r*math.sin(th),1.5+31.*q**1.55)); A=np.array(path([(15.8,(0,-8.2,1.35)),(16.3,(0,-2.4,1.45)),(16.75,(0,2.9,1.5)),(17.2,(0,6.4,1.5))],t)); m_=float(ss(16.5,16.95,t)); p=A*(1-m_)+SPp*m_
    key(LV,f,location=(C[0]+.8*math.cos(t*4),C[1]+.8*math.sin(t*4),p[2]+3.4+2.*float(ss(16.8,17.6,t))) if t>16.5 else (.5*math.sin(t*5),p[1]+3.6,1.75+.2*math.sin(t*7)),rotation_euler=(.6+.5*math.sin(t*4),.8*math.sin(t*3.3),t*3.))
    fw=np.array((-math.sin(th),math.cos(th),0.))*.75+np.array((-math.cos(th),-math.sin(th),0.))*.55; up=float(ss(16.6,17.5,t)); l1=p+np.array((0,6.,.55)); l2=p+fw*3*(1-.50*up)+np.array((0,0,.25+2.5*up)); k=float(ss(16.45,16.95,t)); return dict(p=p,l=l1*(1-k)+l2*k,fov=float(58+10*k),roll=-.22*math.sin(math.pi*float(ss(16.5,18.0,t))),focus=4.5,f=3.5+9.*up)
def fx(im,f):
    t=f/24.; k=1-float(ss(15.86,16.08,t)); w=float(ss(17.82,18.10,t)); im=im*(1-k)+np.array((1.05,.46,.58),np.float32)*k; return (im*(1-w)+np.array((.80,.84,.92),np.float32)*w*1.15).astype(np.float32)
go('cherry',F0,F1,tick,cam,lambda f:dict(fx=lambda im:fx(im,f),ev=.45-.45*float(ss(400,412,f)),bl=.10,vig=.2,sat=1.22),blur=.26)
