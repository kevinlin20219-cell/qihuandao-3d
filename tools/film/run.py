"""场景出图的公共流程。各场景脚本末尾调用 go(名字, 起帧, 止帧, tick)：
python3 sc_xx.py still 120,150 [宽] [采样] → 单帧小样 jpg；python3 sc_xx.py all [宽] [采样] [起-止] → 逐帧 EXR + 显影 PNG（已有的跳过，可断点续渲）"""
import sys, os, time, inspect, numpy as np
from kit import *; import post
FPS=24; OUT=FW+'/'+os.environ.get('OUTD','frames')
def lerp(a,b,t): return np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def path(keys,t):
    """keys: [(时间, 向量)]，Catmull-Rom 平滑"""
    T=[k[0] for k in keys]; V=[np.atleast_1d(np.asarray(k[1],float)) for k in keys]; t=min(max(t,T[0]),T[-1]); i=max(0,min(len(T)-2,int(np.searchsorted(T,t,side='right')-1))); u=(t-T[i])/(T[i+1]-T[i]); m=lambda j:(V[min(j+1,len(V)-1)]-V[max(j-1,0)])/(T[min(j+1,len(T)-1)]-T[max(j-1,0)])*(T[i+1]-T[i]); a=u*u*u; b=u*u; r=(2*a-3*b+1)*V[i]+(a-2*b+u)*m(i)+(-2*a+3*b)*V[i+1]+(a-b)*m(i+1); return r if len(r)>1 else float(r[0])
def key(o,f,**k):
    for p,v in k.items(): setattr(o,p,v); o.keyframe_insert(p,frame=f)
def still_blur(objs):
    for o in objs: o.cycles.use_motion_blur=False
def bake(f0,f1,tick,cam,cuts=()):
    """tick(t, f) 返回 dict(p,l,fov,roll,focus,f)；镜头逐帧打关键帧（线性）"""
    lq=None
    for f in range(f0-1,f1+2):
        c=tick(f/FPS,f); look(cam,c['p'],c['l'],c.get('fov',55),c.get('roll',0),c.get('focus'),c.get('f')); q=cam.rotation_quaternion
        if lq is not None and lq.dot(q)<0: cam.rotation_quaternion=-q
        lq=cam.rotation_quaternion.copy(); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f); cam.data.keyframe_insert('lens',frame=f)
        if c.get('f'): cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
    for ob in list(bpy.data.objects)+list(bpy.data.cameras): pass
    for a in bpy.data.actions:
        for l in a.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if a.name.startswith(('cam','cam')) or True:
                            for kp in fc.keyframe_points: kp.interpolation='CONSTANT' if int(round(kp.co[0])) in cuts else 'LINEAR'
def go(name,f0,f1,tick,cam,grade=None,blur=.42,comp=None,cuts=()):
    blur*=float(os.environ.get('SHUT','1'))
    s=bpy.context.scene; s.render.fps=FPS; bake(f0,f1,tick,cam,cuts); s.render.use_motion_blur=blur>0; s.render.motion_blur_position='START'; s.render.motion_blur_shutter=blur; s.view_layers[0].use_pass_z=comp is not None; s.render.film_transparent=comp is not None; a=sys.argv[1:] or ['all']; D_=f'{OUT}/{name}'; os.makedirs(D_,exist_ok=True); grade=grade or (lambda f:{})
    W=int(a[2 if a[0]=='still' else 1]) if len(a)>(2 if a[0]=='still' else 1) else (960 if a[0]=='still' else 1280); sp=int(a[3 if a[0]=='still' else 2]) if len(a)>(3 if a[0]=='still' else 2) else s.cycles.samples
    s.render.resolution_x=W; s.render.resolution_y=int(round(W*9/16/2)*2); s.cycles.samples=sp
    if a[0]=='still': fr=[int(x) for x in a[1].split(',')]
    else: r=a[3].split('-') if len(a)>3 else (f0,f1); fr=[f for f in range(int(r[0]),int(r[1])+1)]
    if os.environ.get('FSK') and not cam.data.animation_data: cam.data.dof.aperture_fstop*=float(os.environ['FSK'])   # 景深放宽
    if os.environ.get('CLIP'): cam.data.clip_start=float(os.environ['CLIP'])   # 去掉贴着镜头的东西
    if os.environ.get('LIST') and a[0]!='still': import json; fr=[f for f in json.load(open(os.environ['LIST']))[os.environ.get('LKEY',name)] if fr[0]<=f<=fr[-1]]   # 只渲成片真正用到的帧（used.py 列的）
    print(name,'三角面(模子)',sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
    for f in fr:
        out=f'{D_}/{f:04d}.png' if a[0]!='still' else f'{FW}/still_{f:04d}.jpg'
        if a[0]!='still' and os.path.exists(out): continue
        s.frame_set(f); s.cycles.seed=f; s.render.motion_blur_position='END' if f in cuts else 'START'; # 剪辑点前一帧往回取模糊，免得突然变清楚
        ex=f'{FW}/tmp_{name}.exr'; old=f'{D_}_exr/{f:04d}.exr'; re_=os.environ.get('REEXR') and os.path.exists(old); dt=0. if re_ else render(ex); ex=old if re_ else ex; not re_ and os.environ.get('KEEPEXR') and a[0]!='still' and (os.makedirs(D_+'_exr',exist_ok=True),__import__('shutil').copy(ex,f'{D_}_exr/{f:04d}.exr')); im,z_=post.read(ex,comp is not None); g=dict(grade(f)); im=comp(im,z_,f,cam) if comp else im; im=g.pop('fx',lambda x:x)(im); d=post.dev(im,seed=f,**g); d=g.get('post',lambda x:x)(d)
        import cv2; cv2.imwrite(out+('.tmp.png' if out.endswith('png') else ''),d[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93]) if not out.endswith('png') else (cv2.imwrite(out[:-4]+'_t.png',d[...,::-1]),os.replace(out[:-4]+'_t.png',out)); print(name,f,'%.1fs'%dt,flush=True)
def cam_basis(cam):
    m=np.array(cam.matrix_world); return m[:3,3].copy(),np.stack([m[:3,0],m[:3,1],-m[:3,2]],1),math.degrees(cam.data.angle)
def rays(R,fov,w,h):
    X,Y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); tn=math.tan(math.radians(fov)/2); D=R[:,2]+R[:,0]*(X*tn)[...,None]+R[:,1]*(Y*tn*h/w)[...,None]; n=np.linalg.norm(D,axis=-1); return (D/n[...,None]).astype(np.float32),n.astype(np.float32)
def skybg(D,sun,hor=(.80,.62,.50),zen=(.07,.20,.62),glow=(1.6,1.,.5),k=.55,disc=(30,24,16),soft=False):
    e=np.clip(D[...,2],0,1)[...,None]; s=np.array(sun,float); s/=np.linalg.norm(s); c=np.clip(D@s.astype(np.float32),0,1)[...,None]; return (np.array(hor)*(1-e)**7+np.array(zen)*(1-(1-e)**7)*(1-.45*e)+np.array(glow)*(c**9 if not soft else ((1+np.clip(D@s.astype(np.float32),-1,1)[...,None])/2)**7*.62)*k+np.array(glow)*c**160*k*2+np.array(disc)*(c>.99985)).astype(np.float32)
def with_clouds(im,z,pos,R,fov,bg,haze=None,hk=0.,sub=None,**k):
    """im: 预乘 RGBA；z: 平面深度。云按景深插在物体前后"""
    from cloud import clouds; h,w=z.shape; D,n=rays(R,fov,w,h); a=im[...,3:]; d=np.where(a[...,0]>.02,z*n,1e9).astype(np.float32); sub=sub or [pos]; c1=sum(clouds(w,h,q,R,fov,d,**k) for q in sub)/len(sub); c2=sum(clouds(w,h,q,R,fov,None,**k) for q in sub)/len(sub); rgb=im[...,:3]
    if haze is not None: q=np.exp(-np.minimum(d,1e6)*hk)[...,None]; rgb=rgb*q+a*np.array(haze,np.float32)*(1-q)
    return (rgb*c1[...,3:]+a*c1[...,:3]+(1-a)*(bg*c2[...,3:]+c2[...,:3])).astype(np.float32)
def skyenv(path,sun,hor,zen,glow,k,w=6144,pos=(0,0,2),**cl):
    """把天空 + 体积云画成一张全景 HDR 当环境（云不动、没有噪点）"""
    import cv2
    if not os.path.exists(path):
        from cloud import clouds; h=w//2; a=((np.arange(w)+.5)/w-.5)*2*np.pi; e=(.5-(np.arange(h)+.5)/h)*np.pi; A,E=np.meshgrid(a,e); D=np.stack([np.sin(A)*np.cos(E),np.cos(A)*np.cos(E),np.sin(E)],-1).astype(np.float32); bg=skybg(D,sun,hor,zen,glow,k,(0,0,0)); c=clouds(w,h,pos,equi=True,half=False,sun=tuple(sun),**cl); im=bg*c[...,3:]+c[...,:3]; im=np.where(D[...,2:]<-.004,np.array(hor,np.float32)*.55,im) if pos[2]<50 else im; cv2.imwrite(path,im[...,::-1].astype(np.float32))
    return envimg(path,1.,-math.pi/2)
# —— 几个场景都要用的 ——
def leaf_shape(n=24,w=.36): # 光之叶的外形：半宽
    t=np.linspace(0,1,n); return t,w*np.sin(np.pi*t**.78)**.9*(1-.25*t)
def light_leaf(k=6.,size=.16,glow=True):
    """金色的光之叶（小）。返回对象，局部 +Y 是叶尖"""
    t,w=leaf_shape(); u=np.linspace(-1,1,9); V=np.array([[a*wi,ti-.5,-.10*a*a*wi-.18*(ti-.5)**2+abs(a)*wi*.12] for ti,wi in zip(t,w) for a in u])*size; i=np.arange(len(t)*9).reshape(len(t),9); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); uv=np.array([[a*.5+.5,ti] for ti in t for a in u])
    m,n=mat('光之叶'); x=n.n('ShaderNodeSeparateXYZ',{0:n.n('ShaderNodeUVMap',uv_map='uv')}); ax=n.math('ABSOLUTE',n.math('SUBTRACT',x.outputs[0],.5)); mid=n.rng(ax,.0,.045,1,0); st=n.math('FRACT',n.math('SUBTRACT',n.math('MULTIPLY',x.outputs[1],8.),n.math('MULTIPLY',ax,5.))); vein=n.math('MULTIPLY',n.rng(n.math('ABSOLUTE',n.math('SUBTRACT',st,.5)),0,.10,1,0),.7); v=n.math('MAXIMUM',mid,vein)
    c=n.mix(v,(1.,.42,.06),(1.,.80,.36)); n.set(n.b,'Base Color',(.95,.55,.12)); n.set(n.b,'Roughness',.35); n.set(n.b,'Emission Color',c); n.set(n.b,'Emission Strength',n.math('MULTIPLY_ADD',v,k*1.6,k*.55)); return mesh('光之叶',V,F,m,uv=uv)
def dust(name,P,size,k=30.,col=(1,.72,.30)): # 静止的金色光粒
    import bmesh; me=bpy.data.meshes.new('d'); b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=1,radius=1); b.to_mesh(me); b.free(); me.materials.append(emis('粒',col,k)); o=bpy.data.objects.new('d',me); return scatter(name,[o],P,S=size)
def water(name,deep=(.006,.03,.03),rough=.04,bump=.35,s1=.12,s2=.45,flow=(0,-.05),foam=None,frames=None,dist=.06):
    """水面：深色底 + 真实菲涅尔反射 + 两层流动的波；foam=(属性名) 处起白沫"""
    m,t=mat(name); co=t.n('ShaderNodeTexCoord').outputs['Object']; hs=[]
    for s,sp in((s1,.6),(s2,1.)):
        mp=t.n('ShaderNodeMapping',{0:co,3:(s,s,s)}); i=t.n('ShaderNodeTexImage',{0:mp}); i.image=img(TX+'water_h.png',True); hs.append(i.outputs[0])
        if frames: # 贴图随时间流动
            for f in frames: mp.inputs[1].default_value=(flow[0]*f*sp*s,flow[1]*f*sp*s,0); mp.inputs[1].keyframe_insert('default_value',frame=f)
    h=t.math('ADD',hs[0],t.math('MULTIPLY',hs[1],.35)); c=deep; r=rough
    if foam:
        fa=t.attr(foam).outputs['Fac']; nz=t.n('ShaderNodeTexNoise',{0:mp,2:6.,3:6.,4:.65}).outputs[0]; k=t.rng(t.math('ADD',nz,t.math('MULTIPLY_ADD',fa,1.1,-.62)),.38,.62); c=t.mix(k,deep,(.82,.88,.90)); r=t.math('MULTIPLY_ADD',k,.6,rough); h=t.math('ADD',h,t.math('MULTIPLY',k,.25))
    t.set(t.b,'Base Color',c); t.set(t.b,'Roughness',r); t.set(t.b,'IOR',1.333); t.set(t.b,'Specular IOR Level',.55); t.set(t.b,'Normal',t.n('ShaderNodeBump',{'Strength':bump,'Distance':dist,'Height':h})); return m
