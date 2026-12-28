"""01 世界的心跳（0–4 秒）：漆黑里金色脉络亮起 → 拉远是一片光之叶 → 风吹翻转 → 露珠滑落，水滴里映着奇幻岛"""
from run import *
F0,F1=0,97; clear(); s,cam=setup(spp=16,bounces=10,fgi=False); rg=np.random.default_rng(5); import cairocffi as cairo, cv2
# 叶脉图：主脉、侧脉、网状细脉；同时存一张「离叶柄多远」，光沿着它流
N=4096; 
def out(t): return .36*np.sin(np.pi*np.asarray(t)**.78)**.9*(1-.25*np.asarray(t))
def vein():
    from scipy.spatial import Voronoi
    lay=[np.zeros((N,N),np.uint8) for _ in range(3)]; P=lambda x,y:(int((x+.5)*N*16),int((1-y)*N*16)); D=np.full((N//4,N//4),9.,np.float32)
    t=np.linspace(0,1,200); mx=.012*np.sin(t*5)
    for i in range(199): cv2.line(lay[0],P(mx[i],t[i]),P(mx[i+1],t[i+1]),255,int(30*(1-t[i])**.8+7),cv2.LINE_AA,4)
    for k in range(15):
        for sd in(-1,1):
            t0=.03+k*.062+(.02 if sd>0 else 0); 
            if t0>.95: continue
            u=np.linspace(0,1,60); L=.62*(1-t0)**.75+.05; y=t0+L*(.55*u+.22*u**2.2); lim=out(np.clip(y,0,1)); x=sd*np.minimum(lim*(.93-.05*u),u*lim.max()*1.15*(1+.0*u)); 
            for i in range(59): cv2.line(lay[1],P(x[i]+mx[int(min(.99,t0)*199)]*(1-u[i]),y[i]),P(x[i+1]+mx[int(min(.99,t0)*199)]*(1-u[i+1]),y[i+1]),255,max(3,int(17*(1-u[i])**.7*(1-t0*.6)*(1-.75*u[i]**6))),cv2.LINE_AA,4)
    p=rg.random((9000,2)); p[:,0]=(p[:,0]-.5)*.8; v=Voronoi(p)
    for a,b in v.ridge_vertices:
        if a<0 or b<0: continue
        A,B=v.vertices[a],v.vertices[b]
        if max(abs(A[0]),abs(B[0]))<.45 and 0<min(A[1],B[1]) and max(A[1],B[1])<1: cv2.line(lay[2],P(*A),P(*B),255,4,cv2.LINE_AA,4)
    p=rg.random((90000,2)); p[:,0]=(p[:,0]-.5)*.8; v=Voronoi(p); fine=np.zeros((N,N),np.uint8)
    for a,b in v.ridge_vertices:
        if a<0 or b<0: continue
        A,B=v.vertices[a],v.vertices[b]
        if max(abs(A[0]),abs(B[0]))<.45 and 0<min(A[1],B[1]) and max(A[1],B[1])<1: cv2.line(fine,P(*A),P(*B),255,2,cv2.LINE_AA,4)
    g=lambda q,z:cv2.GaussianBlur(q,(0,0),z).astype(np.float32)/255
    m,sd,te,fi=g(lay[0],2.5),g(lay[1],1.8),g(lay[2],1.1),g(fine,.8); cv2.imwrite(TX+'vein_c.png',(np.clip(np.stack([fi*.8+te*.5,te+sd*.4,np.maximum(m,sd)],-1),0,1)*255).astype(np.uint8)) # BGR：R=主侧脉 G=细脉 B=网
    h=np.maximum.reduce([cv2.GaussianBlur(lay[0].astype(np.float32),(0,0),12)/255*1.3,cv2.GaussianBlur(lay[1].astype(np.float32),(0,0),7)/255*.9,te*.35,fi*.12]); cv2.imwrite(TX+'vein_h.png',(np.clip(h/1.3,0,1)*65535).astype(np.uint16))
if not os.path.exists(TX+'vein_h.png'): vein()
# 叶片（长 1，局部 +Y 指叶尖）
nt,nu=400,200; t=np.linspace(0,1,nt); w=out(t); u=np.linspace(-1,1,nu); U,T=np.meshgrid(u,t); Wd=w[:,None]; ser=1+.022*np.abs((T*26+np.abs(U)*2)%1-.5)*2*np.abs(U)**8; X=U*Wd*ser; Z=-.20*(T-.45)**2-.16*np.abs(X)**1.5+.05*np.abs(X)+.010*np.sin(T*31)*np.abs(U)**2.5+.006*np.sin(T*47+U*3)*np.abs(U)**2; hv=cv2.imread(TX+'vein_h.png',-1).astype(np.float32)/65535; Z=Z-.010*cv2.remap(hv,((X+.5)*(N-1)).astype(np.float32),((1-T)*(N-1)).astype(np.float32),cv2.INTER_LINEAR)
i=np.arange(X.size).reshape(X.shape); Fq=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); V=np.stack([X,T-.5,Z],-1).reshape(-1,3); UV=np.stack([X+.5,T],-1).reshape(-1,2)
m,n=mat('叶面'); uv=n.n('ShaderNodeUVMap',uv_map='uv'); ti=n.n('ShaderNodeTexImage',{0:uv}); ti.image=img(TX+'vein_c.png',True); th=n.n('ShaderNodeTexImage',{0:uv}); th.image=img(TX+'vein_h.png',True); ch=n.n('ShaderNodeSeparateColor',{0:ti}); xy=n.n('ShaderNodeSeparateXYZ',{0:uv}); ax=n.math('ABSOLUTE',n.math('SUBTRACT',xy.outputs[0],.5)); dist=n.math('ADD',xy.outputs[1],n.math('MULTIPLY',ax,.9))
wave=n.n('ShaderNodeValue'); wave.name='wave'; flow=n.n('ShaderNodeValue'); flow.name='flow'; lit=n.rng(n.math('SUBTRACT',wave.outputs[0],dist),-.02,.16,0,1); pul=n.math('POWER',n.math('MULTIPLY_ADD',n.math('SINE',n.math('SUBTRACT',flow.outputs[0],n.math('MULTIPLY',dist,16.))),.5,.5),5.)
c1=n.mix(n.rng(n.n('ShaderNodeTexNoise',{0:uv,2:7.,3:6.}).outputs[0],.3,.7),(.035,.075,.012),(.10,.15,.025)); c1=n.mix(ch.outputs[0],c1,(.35,.36,.10)); n.set(n.b,'Base Color',c1); n.set(n.b,'Roughness',.34); n.set(n.b,'Specular IOR Level',.5); n.set(n.b,'Normal',n.n('ShaderNodeBump',{'Strength':.55,'Distance':.006,'Height':n.math('SUBTRACT',0.,n.math('ADD',th.outputs[0],n.math('MULTIPLY',ch.outputs[2],.12)))}))
e=n.math('ADD',n.math('MULTIPLY',ch.outputs[0],n.math('MULTIPLY_ADD',pul,9.,1.3)),n.math('ADD',n.math('MULTIPLY',ch.outputs[1],n.math('MULTIPLY_ADD',pul,.75,.10)),n.math('MULTIPLY',ch.outputs[2],n.math('MULTIPLY_ADD',pul,.12,.012)))); e=n.math('MULTIPLY',e,lit); n.set(n.b,'Emission Color',(1.,.52,.13)); n.set(n.b,'Emission Strength',e)
tr=n.n('ShaderNodeBsdfTranslucent',{0:n.mix(1.,c1,(2.6,2.4,.8),'MULTIPLY')}); n.set(n.out,0,n.n('ShaderNodeMixShader',{0:.38,1:n.b,2:tr})); leaf=mesh('光之叶',V,Fq,m,uv=UV); mb=MB(); q=np.linspace(0,1,14)[:,None]; tube(mb,np.array((0,-.5,Z[0,nu//2]-.004))*(1-q)+np.array((.03,-.74,-.16))*q,np.linspace(.0085,.0105,14),14); st=mb.obj('叶柄',[m]); st.parent=leaf
NW=m.node_tree.nodes
# 露珠
def zat(x,y): return float(-.20*(y+.05)**2-.16*abs(x)**1.5+.05*abs(x))
gm,g=mat('水'); g.set(g.b,'Base Color',(1,1,1)); g.set(g.b,'Roughness',.0); g.set(g.b,'IOR',1.333); g.set(g.b,'Transmission Weight',1.)
def drop(r,sub=5,fl=.62):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=r); me=bpy.data.meshes.new('露'); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(gm); o=bpy.data.objects.new('露',me); s.collection.objects.link(o); return o
for _ in range(46):
    y=rg.uniform(-.42,.40); x=rg.uniform(-.85,.85)*out(y+.5)
    if abs(x)<.03 and y>.1: continue
    r=.003+.012*rg.random()**2.5; o=drop(r,4); o.scale=(1,1,.62); o.location=(x,y,zat(x,y)+r*.50-.001); o.parent=leaf
D=drop(.030,6)
# 光粒：沿脉络飘
ps=[]; em=emis('光粒',(1.,.62,.2),26)
for k in range(70):
    o=bpy.data.objects.new('粒',None); import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=2,radius=.0009+.0022*rg.random()**3); me=bpy.data.meshes.new('粒'); b.to_mesh(me); b.free(); me.materials.append(em); o=bpy.data.objects.new('粒',me); s.collection.objects.link(o); y=rg.uniform(-.45,.42); ps.append((o,np.array((rg.normal(0,.35)*out(y+.5),y,.01)),rg.uniform(.02,.12),rg.random()*6,rg.uniform(-.1,.9)))
# 背景：能透过露珠看见的岛（岛的全景图作环境），开头全黑，后面慢慢亮起黎明
bgp=FW+'/island_env.hdr'
if not os.path.exists(bgp): raise SystemExit('先跑 sc_hill.py pano')
wd,wt=envimg(bgp,1.,-math.pi/2); wn=wd.node_tree.nodes; bg=wn['Background']; key_=sunlamp((-.5,-.35,.75),0.,.15,(1,.80,.55)); rim_=sunlamp((.6,.75,.25),0.,.08,(.62,.78,1.))
TD=2.62 # 露珠离开叶尖
tipw=lambda M:M@Vector((0,.5,float(Z[-1,nu//2])))
def tick(t,f):
    # 叶子：先静，2.0 秒起风翻转
    g_=float(ss(1.75,2.9,t)); leaf.rotation_mode='XYZ'; ro=(.10*math.sin(t*1.3)-.62*g_, .85*g_*math.sin((t-1.7)*2.1), .10*math.sin(t*.9)); lo=(0,.03*math.sin(t*2),.05*math.sin(t*1.6)-.05*g_); key(leaf,f,rotation_euler=ro,location=lo); M=Matrix.Translation(lo)@Euler(ro).to_matrix().to_4x4()
    beat=lambda c:math.exp(-max(0,t-c)*5)*(t>=c); NW['wave'].outputs[0].default_value=-.05+1.75*float(ss(.02,1.5,t)); NW['wave'].outputs[0].keyframe_insert('default_value',frame=f); NW['flow'].outputs[0].default_value=t*7.5; NW['flow'].outputs[0].keyframe_insert('default_value',frame=f)
    k=float(ss(1.0,2.5,t)); bg.inputs[1].default_value=.003+.95*k*k; bg.inputs[1].keyframe_insert('default_value',frame=f); key(key_.data,f,energy=3.4*k); key(rim_.data,f,energy=2.2*k)
    y=-.02+.52*float(ss(1.55,TD,t))**1.7; pl=M@Vector((.0,min(y,.5),zat(0,min(y,.5)))); nn=(M.to_3x3()@Vector((0,0,1))).normalized(); r=.030; 
    if t<TD: q=float(ss(TD-.35,TD,t)); dp=pl+nn*r*.60*(1-q)-Vector((0,0,1))*r*.95*q; sc=(1,1+.10*q,.66+.5*q)
    else: d=t-TD; dp=tipw(Matrix.Translation((0,.03*math.sin(TD*2),.05*math.sin(TD*1.6)-.05*float(ss(1.75,2.9,TD))))@Euler((.10*math.sin(TD*1.3)-.62*float(ss(1.75,2.9,TD)),.85*float(ss(1.75,2.9,TD))*math.sin((TD-1.7)*2.1),.10*math.sin(TD*.9))).to_matrix().to_4x4())-Vector((0,0,r*.95+.25*d+1.6*d*d)); w_=math.exp(-d*3)*math.sin(d*26)*.16; sc=(1-w_*.5,1-w_*.5,1.04+w_)
    key(D,f,location=dp,scale=sc)
    for o,b_,v,ph,t0 in ps: a=max(0,t-t0); p=M@Vector(b_)+Vector((.02*math.sin(t*2+ph),v*a*.5,v*a+.006)); key(o,f,location=p,scale=(max(.001,min(1,a*2)),)*3)
    # 镜头：贴着主脉 → 拉远 → 追露珠
    A=np.array(path([(0,(.10,-.36,.075)),(1.0,(.13,-.20,.12)),(1.9,(.42,-.46,.52)),(2.5,(.62,-.35,.42)),(4,(.62,-.35,.42))],t)); La=np.array(path([(0,(.0,-.20,.0)),(1.0,(0,-.02,-.02)),(1.9,(0,.02,-.03)),(2.5,(0,.22,-.10)),(4,(0,.22,-.10))],t)); 
    if t>2.1:
        q=float(ss(2.1,TD+.10,t)); n_=float(ss(TD+.1,3.75,t)); off=np.array((.26,-.30,.10))*(1-n_)+np.array((.0,-.088,.004))*n_; B=np.array(dp)+off; A=A*(1-q)+B*q; La=La*(1-q)+np.array(dp)*q
    fd=float(np.linalg.norm(np.array(dp)-A)) if t>2.3 else float(np.linalg.norm(La-A)); return dict(p=A,l=La,fov=42,focus=max(.03,fd-(.02 if t>2.7 else 0)),f=2.8 if t<1.8 else 5.6)
if __name__=='__main__': go('leaf',F0,F1,tick,cam,lambda f:dict(ev=.2+.35*float(ss(66,84,f)),bl=.13,vig=.35),blur=.35)
