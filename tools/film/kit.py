"""开场动画工具库（Blender bpy 5.3，Cycles CPU）。场景、材质、植物、地形、散布、人物、出图。"""
import bpy, math, os, sys, time, random, warnings, numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
warnings.filterwarnings('ignore'); FW=os.environ.get('FW','/home/claude/fw'); TX=FW+'/tex/'
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def gpu(s):
    """苹果电脑用显卡渲（云端没有显卡，不走这里）"""
    try:
        P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='METAL'; P.get_devices(); on=[]
        for d in P.devices: d.use=d.type=='METAL'; d.use and on.append(d.name)
        if on: s.cycles.device='GPU'; s.cycles.denoising_use_gpu=True
        print('显卡',on or '没找到，用处理器',flush=True)
    except Exception as e: print('显卡没开起来，用处理器',e,flush=True)
def setup(w=1280,h=720,spp=6,bounces=4,fgi=True,ao_dist=6.):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100
    c.samples=spp; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    c.max_bounces=bounces; c.diffuse_bounces=min(2,bounces); c.glossy_bounces=3; c.transmission_bounces=bounces; c.transparent_max_bounces=12; c.caustics_reflective=c.caustics_refractive=False
    c.use_fast_gi=fgi; c.ao_bounces=c.ao_bounces_render=1; c.sample_clamp_indirect=4; c.sample_clamp_direct=30; c.blur_glossy=.6; s.render.use_persistent_data=True; s.render.film_transparent=False
    s.view_layers[0].use_pass_z=True; s.render.image_settings.media_type='MULTI_LAYER_IMAGE'; s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; s.render.image_settings.exr_codec='ZIP'; s.render.image_settings.color_depth='16'
    if sys.platform=='darwin' and not os.environ.get('NOGPU'): gpu(s)
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera=cam; cam.data.clip_start=.01; cam.data.clip_end=20000; cam.data.sensor_width=36; return s,cam
def look(cam,p,l,fov=55,roll=0,focus=None,f=None):
    p,l=Vector(p),Vector(l); q=(l-p).to_track_quat('-Z','Y'); cam.rotation_mode='QUATERNION'; cam.location=p; cam.rotation_quaternion=q@Quaternion((0,0,1),roll); cam.data.angle=math.radians(fov)
    cam.data.dof.use_dof=f is not None
    if f is not None: cam.data.dof.aperture_fstop=f; cam.data.dof.focus_distance=focus or (l-p).length
# —— 节点小工具 ——
class NT:
    def __init__(s,t): s.t=t
    def n(s,k,_i=None,**a):
        o=s.t.nodes.new(k)
        for q,v in a.items(): setattr(o,q,v)
        for q,v in (_i or {}).items(): s.set(o,q,v)
        return o
    def set(s,o,q,v):
        i=o.inputs[q]
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        elif isinstance(v,bpy.types.Node): s.t.links.new(v.outputs[0],i)
        else: i.default_value=(*v,1) if isinstance(v,(tuple,list)) and len(v)==3 and i.type=='RGBA' else v
    def math(s,op,a,b=0.,c=None,clamp=False): 
        o=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.set(o,0,a); s.set(o,1,b)
        if c is not None: s.set(o,2,c)
        return o.outputs[0]
    def mix(s,t,a,b,mode='MIX'):
        o=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.set(o,0,t); s.set(o,6,a); s.set(o,7,b); return o.outputs[2]
    def ramp(s,v,pts):
        o=s.n('ShaderNodeValToRGB'); s.set(o,0,v); e=o.color_ramp.elements
        while len(e)<len(pts): e.new(.5)
        for q,(p,c) in zip(e,pts): q.position=p; q.color=(*c,1) if len(c)==3 else c
        return o.outputs[0]
    def rng(s,v,a,b,c=0.,d=1.): o=s.n('ShaderNodeMapRange',{0:v,1:a,2:b,3:c,4:d}); return o.outputs[0]
    def attr(s,name): return s.n('ShaderNodeAttribute',attribute_name=name)
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=NT(m.node_tree); t.b=m.node_tree.nodes['Principled BSDF']; t.out=m.node_tree.nodes['Material Output']; return m,t
_im={}
def img(p,data=False):
    if p not in _im: _im[p]=bpy.data.images.load(p); 
    if data: _im[p].colorspace_settings.name='Non-Color'
    return _im[p]
def tex(t,name,scale,vec=None,box=True,obj=False):
    """返回 (颜色, 高度) 两张同一坐标的贴图"""
    v=vec or t.n('ShaderNodeTexCoord').outputs['Object']; mp=t.n('ShaderNodeMapping',{0:v,3:(scale,)*3 if not isinstance(scale,tuple) else scale})
    o=[]
    for s,d in(('_c',0),('_h',1)):
        i=t.n('ShaderNodeTexImage',{0:mp}); i.image=img(TX+name+s+'.png',d)
        if box: i.projection='BOX'; i.projection_blend=.3
        o.append(i.outputs[0])
    return o
def pbr(name,tx,scale,bump=.5,dist=.1,rough=.85,tint=None,vec=None,box=True,spec=.3,moss=0.,mossup=.5,obj_rand=.0):
    """贴图材质；moss>0：朝上的面长苔"""
    m,t=mat(name); c,h=tex(t,tx,scale,vec,box)
    if tint: c=t.mix(1.,c,tint,'MULTIPLY')
    if obj_rand: c=t.n('ShaderNodeHueSaturation',{4:c,2:t.rng(t.n('ShaderNodeObjectInfo').outputs['Random'],0,1,1-obj_rand,1+obj_rand)}).outputs[0]
    ro=rough
    if moss:
        mc,mh=tex(t,'moss',scale*2.2,vec,box); up=t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; nz=t.n('ShaderNodeTexNoise',{2:scale*3,3:4.}).outputs[0]
        k=t.rng(t.math('ADD',up,t.math('MULTIPLY',nz,1.1)),mossup+.45,mossup+.75); k=t.math('MULTIPLY',k,moss,clamp=True); c=t.mix(k,c,t.mix(1.,mc,(1.5,1.5,1.2),'MULTIPLY')); h=t.math('ADD',h,t.math('MULTIPLY',t.math('MULTIPLY',mh,k),.8))
    t.set(t.b,'Base Color',c); t.set(t.b,'Roughness',ro); t.set(t.b,'Specular IOR Level',spec); t.set(t.b,'Normal',t.n('ShaderNodeBump',{'Strength':bump,'Distance':dist,'Height':h})); return m
def leafmat(name,col,col2,trans=.45,rough=.42,spec=.45,tcol=None,var=.06):
    """叶子、花瓣：漫反射 + 透光；每株、每片颜色略有不同"""
    m,t=mat(name); oi=t.n('ShaderNodeObjectInfo').outputs['Random']; a=t.attr('rnd').outputs['Fac']; c=t.mix(t.math('MULTIPLY_ADD',a,.75,t.math('MULTIPLY',oi,.25)),col,col2)
    c=t.n('ShaderNodeHueSaturation',{4:c,0:t.rng(oi,0,1,.5-var/2,.5+var/2),2:t.rng(a,0,1,.75,1.2)}).outputs[0]
    p=t.b; t.set(p,'Base Color',c); t.set(p,'Roughness',rough); t.set(p,'Specular IOR Level',spec); tr=t.n('ShaderNodeBsdfTranslucent',{0:t.mix(1.,c,tcol or (1.6,1.75,.7),'MULTIPLY')}); mx=t.n('ShaderNodeMixShader',{0:trans,1:p,2:tr}); t.set(t.out,0,mx); return m
def fog(m,col=(.62,.52,.48),k=1/5200.,mx=.92):
    """空气透视：离镜头越远越淡"""
    t=NT(m.node_tree); out=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'); sh=out.inputs[0].links[0].from_socket; d=t.n('ShaderNodeCameraData').outputs['View Distance']; f=t.math('MULTIPLY',t.math('SUBTRACT',1.,t.math('POWER',2.71828,t.math('MULTIPLY',d,-k))),mx); f=t.math('MULTIPLY',f,t.n('ShaderNodeLightPath').outputs['Is Camera Ray']); g=t.math('SUBTRACT',1.,f)
    for n in list(m.node_tree.nodes):
        if n.type in('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):
            i=n.inputs[0]; v=i.links[0].from_socket if i.links else tuple(i.default_value)[:3]; cg=t.n('ShaderNodeCombineColor',{0:g,1:g,2:g}); t.set(n,0,t.mix(1.,v,cg.outputs[0],'MULTIPLY'))
    t.set(out,0,t.n('ShaderNodeAddShader',{0:sh,1:t.n('ShaderNodeEmission',{0:col,1:f})})); return m
def emis(name,col,k):
    m,t=mat(name); t.set(t.out,0,t.n('ShaderNodeEmission',{0:col,1:k})); return m
# —— 网格 ——
def mesh(name,V,F,m=None,smooth=True,link=True,attrs=None,uv=None,mi=None):
    """V: (n,3) 数组；F: (k,4) 或 (k,3) 数组或两者的列表"""
    me=bpy.data.meshes.new(name); V=np.asarray(V,np.float32); F=[np.asarray(F,np.int32)] if not isinstance(F,list) else ([np.asarray(f,np.int32) for f in F] if np.ndim(F[0])==2 else [np.array([f for f in F if len(f)==q],np.int32) for q in sorted({len(f) for f in F})]); Fs=[f for f in F if len(f)]
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); L=np.concatenate([f.ravel() for f in Fs]); tot=np.concatenate([np.full(len(f),f.shape[1],np.int32) for f in Fs]); st=np.concatenate([[0],np.cumsum(tot)[:-1]]).astype(np.int32)
    me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start',st)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    for k,v in(attrs or {}).items(): v=np.asarray(v,np.float32); a=me.attributes.new(k,'FLOAT' if v.ndim==1 else 'FLOAT_VECTOR','POINT'); a.data.foreach_set('value' if v.ndim==1 else 'vector',v.ravel())
    if uv is not None: u=me.uv_layers.new(name='uv'); u.data.foreach_set('uv',np.asarray(uv,np.float32)[L].ravel())
    for x in(m if isinstance(m,(list,tuple)) else [m]) if m else []: me.materials.append(x)
    o=bpy.data.objects.new(name,me)
    if link: bpy.context.scene.collection.objects.link(o)
    return o
def proto(objs):   # 只当模子用，不直接出现
    for o in objs:
        for c in list(o.users_collection): c.objects.unlink(o)
    return objs
def scatter(name,objs,P,R=None,S=None,I=None,rng=None):
    """把模子撒到点上。P(n,3) R(n,3)欧拉角 S(n,)或(n,3) I(n,)选哪个模子。每个模子一套"""
    rng=rng or np.random.default_rng(1); P=np.asarray(P,np.float32); n=len(P); R=np.zeros((n,3)) if R is None else np.asarray(R); S=np.ones(n) if S is None else np.asarray(S); S=np.repeat(S[:,None],3,1) if S.ndim==1 else S; I=rng.integers(0,len(objs),n) if I is None else np.asarray(I); out=[]
    for k,o in enumerate(objs):
        q=I==k
        if not q.any(): continue
        me=bpy.data.meshes.new(name); p=P[q]; me.vertices.add(len(p)); me.vertices.foreach_set('co',p.ravel())
        for nm,v in(('rot',R[q]),('scl',S[q])): a=me.attributes.new(nm,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(v,np.float32).ravel())
        ob=bpy.data.objects.new(f'{name}_{k}',me); bpy.context.scene.collection.objects.link(ob); ng=bpy.data.node_groups.new(name,'GeometryNodeTree')
        for io in('INPUT','OUTPUT'): ng.interface.new_socket('Geometry',in_out=io,socket_type='NodeSocketGeometry')
        t=NT(ng); gi=t.n('NodeGroupInput'); m2=t.n('GeometryNodeMeshToPoints',{0:gi.outputs[0]}); oi=t.n('GeometryNodeObjectInfo',{'Object':o,'As Instance':True}); at=lambda s:t.n('GeometryNodeInputNamedAttribute',{'Name':s},data_type='FLOAT_VECTOR').outputs[0]
        ip=t.n('GeometryNodeInstanceOnPoints'); t.set(ip,'Points',m2.outputs[0]); t.set(ip,'Instance',oi.outputs['Geometry']); t.set(ip,'Rotation',at('rot')); t.set(ip,'Scale',at('scl')); go=t.n('NodeGroupOutput'); t.set(go,0,ip.outputs[0]); ob.modifiers.new('i','NODES').node_group=ng; out.append(ob)
    return out
# —— 噪声（numpy，任意点）——
_g=np.random.default_rng(3).random((256,256)).astype(np.float32)
def vn(x,y):
    xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); fx=x-xi; fy=y-yi; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); g=lambda a,b:_g[(yi+b)&255,(xi+a)&255]; return (g(0,0)*(1-fx)+g(1,0)*fx)*(1-fy)+(g(0,1)*(1-fx)+g(1,1)*fx)*fy
def fbm(x,y,o=5,g=.5,l=2.03):
    v=0.;a=1.;s=0.
    for k in range(o): v=v+a*vn(x+k*17.3,y+k*9.1); s+=a; a*=g; x=x*l; y=y*l
    return v/s
def ridged(x,y,o=6,g=.52,l=2.07):
    v=0.;a=1.;s=0.;w=1.
    for k in range(o): r=(1-np.abs(2*vn(x+k*13.7,y+k*5.3)-1))**2*w; v=v+a*r; s+=a; w=np.clip(r*1.6,0,1); a*=g; x,y=(.8*x-.6*y)*l,(.6*x+.8*y)*l
    return v/s
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def grid(xs,ys,h,m,name='ground',attrs=None):
    X,Y=np.meshgrid(xs,ys); Z=h(X,Y); nx,ny=len(xs),len(ys); i=np.arange(nx*ny).reshape(ny,nx); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); return mesh(name,np.stack([X,Y,Z],-1).reshape(-1,3),F,m,attrs={k:f(X,Y,Z).ravel() for k,f in(attrs or {}).items()})
def dense(a,b,near,far,c,w): # 中间密、两边疏的坐标
    o=[c]; 
    while o[-1]<b: o.append(o[-1]+near+(far-near)*min(1,abs(o[-1]-c)/w)**1.5)
    p=[c]
    while p[-1]>a: p.append(p[-1]-near-(far-near)*min(1,abs(p[-1]-c)/w)**1.5)
    return np.array(p[:0:-1]+o)
# —— 植物 ——
class MB: # 拼网格
    def __init__(s): s.V=[];s.F=[];s.U=[];s.A=[];s.M=[];s.n=0
    def add(s,V,F,U=None,A=None,mi=0): s.V.append(V); s.F.append(np.asarray(F)+s.n); s.U.append(U if U is not None else np.zeros((len(V),2))); s.A.append(A if A is not None else np.zeros(len(V))); s.M.append(np.full(len(F),mi)); s.n+=len(V)
    def obj(s,name,m,**k): return mesh(name,np.concatenate(s.V),np.concatenate(s.F),m,uv=np.concatenate(s.U),attrs={'rnd':np.concatenate(s.A)},mi=np.concatenate(s.M),**k)
def tube(mb,P,R,sides=8,mi=0,vs=1.,bumps=0.,rng=None):
    P=np.asarray(P,float); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; u=np.cross(T[0],(0,0,1) if abs(T[0][2])<.9 else (1,0,0)); u/=np.linalg.norm(u); a=np.linspace(0,2*np.pi,sides+1); V=[];U=[]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    for i in range(n):
        u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u)+1e-9; v=np.cross(T[i],u); r=R[i]*(1+(bumps*np.sin(a*3+i*.5)+bumps*.7*np.sin(a*5-i*.8) if bumps else 0)); V.append(P[i]+(np.cos(a)*r)[:,None]*u+(np.sin(a)*r)[:,None]*v); U.append(np.stack([a/(2*np.pi)*max(1,round(R[0]*4)),np.full(sides+1,L[i]*vs*.35)],1))
    i=np.arange(n*(sides+1)).reshape(n,sides+1); mb.add(np.concatenate(V),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),np.concatenate(U),mi=mi)
def blades(mb,P,D,N,L,W,rng,mi=0,fold=.25,droop=.15,shape=((0,.0),(.28,1.),(.68,.72),(1,.0))):
    """一大把叶片：P 起点、D 方向、N 叶面朝向、L 长、W 宽。每片沿中脉折一下，4 段"""
    n=len(P); D=D/(np.linalg.norm(D,axis=1)[:,None]+1e-9); S=np.cross(D,N); S/=np.linalg.norm(S,axis=1)[:,None]+1e-9; N=np.cross(S,D); L=np.broadcast_to(L,(n,))[:,None]; W=np.broadcast_to(W,(n,))[:,None]; k=len(shape); V=np.zeros((n,k,3,3))
    for i,(t,w) in enumerate(shape):
        c=P+D*L*t-N*L*droop*t*t; V[:,i,1]=c; e=np.maximum(w,.02)*W*.5; V[:,i,0]=c-S*e+N*e*fold; V[:,i,2]=c+S*e+N*e*fold
    b=np.arange(n)[:,None,None]*(k*3); F=np.array([[i*3+j,i*3+j+1,i*3+j+4,i*3+j+3] for i in range(k-1) for j in(0,1)])[None]+b.reshape(n,1,1); A=np.repeat(rng.random(n),k*3); U=np.tile(np.array([(j/2,t) for t,_ in shape for j in range(3)]),(n,1)); mb.add(V.reshape(-1,3),F.reshape(-1,4),U,A,mi)
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def branches(rng,H,R,spread=.6,levels=3,first=.35,nb=(9,6,5),ratio=(.55,.5,.45),up=.12,wob=.12,sides=(14,7,5,4),lean=0.,flare=1.7,droop=0.,tuck=False):
    """递归长枝。返回 (木头 MB, 末梢 [(点列, 粗细)])"""
    mb=MB(); tips=[]
    def grow(p,d,L,r,lv):
        n=[12,8,6,5][lv]; P=[p]; q=d.copy(); st=L/n
        for i in range(n): q=unit(q+rng.normal(0,wob*(1 if lv else .45),3)+np.array((0,0,up*(.5 if lv==0 else 1.)-droop*lv*(i/n)))); P.append(P[-1]+q*st)
        P=np.array(P); t=np.linspace(0,1,n+1); rad=r*(1-t*.82)**.9
        if lv==0: rad=rad*(1+(flare-1)*np.exp(-t*n*.9)); rad[0]*=.55 if tuck else 1
        tube(mb,P,rad,sides[lv],bumps=.10 if lv==0 else 0)
        if lv==levels: tips.append((P,rad)); return
        k=nb[lv]
        for j in range(k):
            s=first+(1-first)*(j+rng.random()*.8)/k if lv==0 else .25+.75*(j+rng.random())/k; s=min(s,.99); i=min(int(s*n),n-1); f=s*n-i; c=P[i]*(1-f)+P[i+1]*f; T=unit(P[i+1]-P[i]); a=j*2.4+rng.random()*.9; u=unit(np.cross(T,(.3,.2,1) if abs(T[2])<.9 else (1,0,0))); v=np.cross(T,u); sp=spread*rng.uniform(.75,1.25); nd=unit(T*math.cos(sp)+(u*math.cos(a)+v*math.sin(a))*math.sin(sp)); LL=L*ratio[lv]*rng.uniform(.75,1.2)*(1-.45*(s-first) if lv==0 else 1-.4*s); grow(c,nd,LL,max(.006,rad[i]*.62),lv+1)
        if lv>0: tips.append((P[n//2:],rad))
    grow(np.array((0,0,-.3)),unit(np.array((lean,0,1.))),H,R,0); return mb,tips
def broadleaf(seed,wood,leaf,H=9,R=.26,per=26,L=.13,W=.075,link=False,**k):
    rng=np.random.default_rng(seed); mb,tips=branches(rng,H,R,**k); P=[];D=[]
    for T,_ in tips:
        n=per; s=rng.random(n)*(len(T)-1.001); i=s.astype(int); f=(s-i)[:,None]; P.append(T[i]*(1-f)+T[i+1]*f+rng.normal(0,.03,(n,3))); D.append(unit(unit(T[i+1]-T[i])*.5+rng.normal(0,.7,(n,3))+np.array((0,0,-.12))))
    P=np.concatenate(P);D=np.concatenate(D); N=unit(rng.normal(0,.5,(len(P),3))+np.array((0,0,1.))); q=rng.uniform(.7,1.25,len(P)); blades(mb,P,D,N,L*q,W*q,rng,1); return mb.obj('tree',[wood,leaf],link=link)
def flower_tris(mb,P,N,r,rng,mi=1,petals=5,cup=.35,notch=True,core=2):
    """一朵朵五瓣花"""
    n=len(P); N=unit(N); u=unit(np.cross(N,rng.normal(0,1,(n,3)))); v=np.cross(N,u); A=rng.random(n)
    for k in range(petals):
        a=2*np.pi*k/petals; d=u*math.cos(a)+v*math.sin(a); blades(mb,P,unit(d+N*cup),N,r*np.ones(n),r*.92,rng,mi,.12,.25,((0,.18),(.45,.85),(.8,1.),(1,.45)))
def cherry(seed,wood,petal,H=6.5,R=.24,per=16,r=.045,link=False,**k):
    rng=np.random.default_rng(seed); kk=dict(spread=.85,first=.22,nb=(9,6,5),ratio=(.8,.55,.5),up=.10,wob=.17,droop=.03); kk.update(k); mb,tips=branches(rng,H,R,**kk); P=[]
    for T,_ in tips:
        c=max(3,per//4); s=rng.random(c)*(len(T)-1.001); i=s.astype(int); f=(s-i)[:,None]; q=T[i]*(1-f)+T[i+1]*f; P.append(np.repeat(q,4,0)+rng.normal(0,.055,(c*4,3)))
    P=np.concatenate(P); flower_tris(mb,P,rng.normal(0,1,(len(P),3))+np.array((0,0,-.1)),r*rng.uniform(.8,1.2),rng,1); return mb.obj('cherry',[wood,petal],link=link)
def conifer(seed,wood,needle,H=14,R=.24,whorl=.42,L0=2.9,den=1.,link=False,snow=False):
    """针叶树：一层层垂枝，小枝上长针叶"""
    rng=np.random.default_rng(seed); mb=MB(); z=np.linspace(-.3,H,16); tube(mb,np.stack([np.cumsum(rng.normal(0,.02,16)),np.cumsum(rng.normal(0,.02,16)),z],1),R*(1-z.clip(0)/H*.94)*(1+.6*np.exp(-z.clip(0)*2)),9,bumps=.08); P=[];D=[];N=[];LL=[]
    h=H*.10
    while h<H*.985:
        q=1-h/H; L=L0*(q**.85)*rng.uniform(.85,1.1)+.12; k=rng.integers(5,8); a0=rng.random()*6.28
        for j in range(k):
            a=a0+j*6.283/k+rng.normal(0,.18); l=L*rng.uniform(.72,1.1); d=np.array((math.cos(a),math.sin(a),0)); t=np.linspace(0,1,7); sag=-.34*l*(.35+q); B=d*(t*l)[:,None]+np.array((0,0,1.))*(sag*np.sin(t*1.9)*1.0+.14*l*t**3+.12*l*t)[:,None]+np.array((0,0,h)); tube(mb,B,.028*(1-t*.85)*(.4+l*.35),4)
            nt=int(9*l*den)+3; s=np.sort(rng.random(nt))**.8*.97+.03; i=np.minimum((s*6).astype(int),5); f=(s*6-i)[:,None]; c=B[i]*(1-f)+B[i+1]*f; sd=np.where(np.arange(nt)%2,1,-1)[:,None]; side=np.cross(d,(0,0,1))*sd; tl=(.42*l*(1-s*.75)+.10)*rng.uniform(.7,1.15,nt); td=unit(side+d*.75+np.array((0,0,-.28))+rng.normal(0,.12,(nt,3)))
            for m_ in range(nt): # 小枝上的针叶束
                kn=max(4,int(tl[m_]/.055*den)); w=np.linspace(.05,1,kn)[:,None]; pp=c[m_]+td[m_]*tl[m_]*w-np.array((0,0,1.))*(w**2)*tl[m_]*.18
                for sg in(-1,1): P.append(pp); D.append(unit(td[m_]*.8+np.cross(td[m_],(0,0,1))*sg*.75+rng.normal(0,.16,(kn,3)))); N.append(np.tile((0,0,1.),(kn,1))+rng.normal(0,.35,(kn,3))); LL.append(np.full(kn,.13))
        h+=whorl*(.55+.6*q)
    P=np.concatenate(P);D=np.concatenate(D);N=np.concatenate(N);LL=np.concatenate(LL); blades(mb,P,D,N,LL,.034,rng,1,.5,.1,((0,.5),(.5,1.),(1,.1))); return mb.obj('conifer',[wood,needle],link=link)
def grass(seed,m,n=26,h=.28,r=.07,w=.0055,lean=.45,link=False,name='grass'):
    rng=np.random.default_rng(seed); a=rng.random(n)*6.28; P=np.stack([rng.normal(0,r,n),rng.normal(0,r,n),np.full(n,-.01)],1); D=np.stack([np.cos(a)*lean*rng.random(n),np.sin(a)*lean*rng.random(n),np.ones(n)],1); mb=MB(); blades(mb,P,D,np.stack([np.cos(a),np.sin(a),np.zeros(n)],1)*-1,h*rng.uniform(.5,1.15,n),w*rng.uniform(.8,1.5,n),rng,0,.5,-.35,((0,.7),(.35,1.),(.72,.75),(1,.06))); return mb.obj(name,m,link=link)
def fern(seed,m,n=9,L=.75,link=False):
    rng=np.random.default_rng(seed); mb=MB(); P=[];D=[];LL=[];N=[]
    for k in range(n):
        a=k*6.283/n+rng.normal(0,.2); d=np.array((math.cos(a),math.sin(a),0)); l=L*rng.uniform(.75,1.1); t=np.linspace(.06,1,24)[:,None]; c=d*l*t*.9+np.array((0,0,1.))*(l*(.95*t-.85*t**2.1)); T=unit(np.gradient(c,axis=0)); pl=.30*l*np.sin(np.pi*t[:,0]**.62)+.01
        for sg in(-1,1): P.append(c);D.append(unit(np.cross(T,(0,0,1))*sg+T*.35));LL.append(pl);N.append(unit(np.cross(np.cross(T,(0,0,1)),T)))
    LL=np.concatenate(LL); blades(mb,np.concatenate(P),np.concatenate(D),np.concatenate(N),LL,LL*.26+.004,rng,0,.15,.12); return mb.obj('fern',m,link=link)
def daisy(seed,ms,h=.28,r=.03,petals=14,link=False,n=3):
    """一丛小花：ms=[茎叶,花瓣,花心]"""
    rng=np.random.default_rng(seed); mb=MB()
    for _ in range(n):
        b=np.array((*rng.normal(0,.06,2),0)); t=np.linspace(0,1,6)[:,None]; tip=np.array((*rng.normal(0,.05,2),h*rng.uniform(.7,1.1))); S=b+tip*t+np.array((rng.normal(0,.03),rng.normal(0,.03),0))*np.sin(t*3); tube(mb,S,np.full(6,.0022),5); c=S[-1:]; N=unit(rng.normal(0,.28,(1,3))+np.array((0,0,1.))); flower_tris(mb,c,N,r*rng.uniform(.8,1.15),rng,1,petals,.12)
        g=np.linspace(0,1.45,4); a=np.linspace(0,2*np.pi,9)[:-1]; nn=N[0]; u=unit(np.cross(nn,(1,.2,0))); v=np.cross(nn,u); C=np.array([[c[0]+nn*(r*.18*math.cos(y)+.001)+(u*math.cos(x)+v*math.sin(x))*r*.28*math.sin(y) for x in a] for y in g]).reshape(-1,3); i=np.arange(32).reshape(4,8); mb.add(C,np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4),mi=2)
        k=4; aa=rng.random(k)*6.28; blades(mb,np.repeat(b[None],k,0),np.stack([np.cos(aa),np.sin(aa),np.full(k,.9)],1),np.tile((0,0,1.),(k,1)),.11,.02,rng,0)
    return mb.obj('daisy',ms,link=link)
def rock(seed,m,sub=5,rough=.35,flat=.7,link=False,cuts=9):
    import bmesh; rng=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); V=np.array([v.co for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); d=V.copy(); r=np.ones(len(V))
    for _ in range(cuts): n=unit(rng.normal(0,1,3)); k=rng.uniform(.55,.92); c=d@n; r=np.minimum(r,np.where(c>.05,k/np.maximum(c,.05),9))
    s=rng.random(3)*50; r=r*(1+rough*(ridged(d[:,0]*1.4+d[:,2]+s[0],d[:,1]*1.4-d[:,2]*.7+s[1],5)-.4)*.55+rough*.10*(fbm(d[:,0]*7+s[2],d[:,1]*7+d[:,2]*6,3)-.5)); return mesh('rock',d*r[:,None]*np.array((1,rng.uniform(.7,1),flat)),F,m,link=link)
# —— 天空 / 光 ——
def sky(elev=.4,rot=0.,k=.12,sun=1.,size=.02,turb=None,air=1.,dust=1.,cam=None):
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; t=NT(w.node_tree); n=t.n('ShaderNodeTexSky',sky_type='MULTIPLE_SCATTERING',sun_elevation=elev,sun_rotation=rot,sun_size=size,sun_intensity=sun,air_density=air); 
    try: n.aerosol_density=dust
    except Exception: pass
    bg=w.node_tree.nodes['Background']; t.set(bg,0,n); t.set(bg,1,k); return w,t,n
def sunlamp(d,k=4.,ang=.01,col=(1,.93,.82)):
    l=bpy.data.lights.new('sun','SUN'); l.energy=k; l.angle=ang; l.color=col; o=bpy.data.objects.new('sun',l); bpy.context.scene.collection.objects.link(o); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(d).to_track_quat('Z','Y'); return o
def envimg(path,k=1.,rot=0.):
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; t=NT(w.node_tree); m=t.n('ShaderNodeMapping',{0:t.n('ShaderNodeTexCoord').outputs['Generated'],2:(0,0,rot)}); e=t.n('ShaderNodeTexEnvironment',{0:m}); e.image=bpy.data.images.load(path); t.set(w.node_tree.nodes['Background'],0,e); t.set(w.node_tree.nodes['Background'],1,k); return w,t
# —— 人物 ——
def kid(name,skin_sss=True):
    """导入一个孩子；返回 (骨架, 身体网格, {动作名: action})。动作按 30 帧/秒 导入"""
    before=set(bpy.data.objects),set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f'{FW}/ch/{name}.glb'); new=[o for o in bpy.data.objects if o not in before[0]]; arm=next(o for o in new if o.type=='ARMATURE'); ms=[o for o in new if o.type=='MESH' and o.find_armature()]; acts={a.name.split('_'+arm.name)[0]:a for a in bpy.data.actions if a not in before[1]}
    for o in new:
        if o.type=='MESH' and o not in ms: bpy.data.objects.remove(o)
    for o in ms:
        for m in o.data.materials:
            t=NT(m.node_tree); b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.02,.008,.005); b.inputs['Subsurface Scale'].default_value=1.; b.inputs['Sheen Weight'].default_value=.15; b.inputs['Specular IOR Level'].default_value=.35
            for l in list(m.node_tree.links):
                if l.to_node==b and l.to_socket.name=='Metallic': m.node_tree.links.remove(l)
            b.inputs['Metallic'].default_value=0.
    R=bpy.data.objects.new('根_'+name,None); bpy.context.scene.collection.objects.link(R)
    for o in bpy.data.objects:
        if o not in before[0] and o.parent is None and o!=R: o.parent=R
    return arm,ms,acts,R
# —— 出图 ——
def render(path): 
    s=bpy.context.scene; s.render.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); return time.time()-t
