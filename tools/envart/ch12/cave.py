"""第二章瀑布后的山洞：用一个「离石头多远」的体积场雕出整个洞（岩层、碎块、石檐、钟乳石、水潭），减面后用 Blender 的 Cycles 把光烘到顶点上。全部是算出来的，没有外来素材。
用法：python3 cave.py mesh 临时目录   → 雕、减面
      python3 cave.py bake 临时目录   → 烘四种光（洞口天光、天窗光柱、右边的灯、左边的灯）
      python3 cave.py pack 临时目录   → 去掉看不见的面，写成 src/level/tex12/cave.wasm
坐标和游戏一样：x 向右，y 向上，z 朝镜头；单位米；原点在洞地面中心。"""
import sys,os,numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__)); W=sys.argv[2]; os.makedirs(W,exist_ok=True)
FLOWS=[(-4.25,-1.45),(-4.05,1.45),(4.15,-.35)]; LAMPS=[(3.45,2.50,-2.75),(2.15,3.42,-3.30),(.05,3.78,-3.50),(-2.05,3.42,-3.30),(-3.4,2.50,-2.75)]
SKY=(-.9,-1.35)   # 顶上的天窗（x,z）
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b+(a-b)*h+k*h*(1-h)
def smin(a,b,k): return -smax(-a,-b,k)
LO=np.array([-7.6,-.62,-6.2]); HI=np.array([7.6,7.2,8.7]); DX=.056
def vn(P,f,seed,oct=3,gain=.5):
    """值噪声 0–1。P = (n,3)，f = 每米几个起伏"""
    f=np.broadcast_to(np.asarray(f,float),(3,)); o=0; a=1; s=0
    for k in range(oct):
        g=np.random.default_rng(seed+k).random((48,48,48)).astype(np.float32); q=(P*f*2**k+seed*3.7).T%48; o=o+a*map_coordinates(g,q,order=1,mode='grid-wrap'); 
        s+=a; a*=gain
    o=o/s; return np.clip((o-.5)*1.5+.5,0,1)
def vor(P,size,seed,rot=.35):
    """碎块：每点离哪块最近；返回 离缝多远、块内相对位置、块的随机数"""
    r=np.random.default_rng(seed); sz=np.asarray(size,float); lo=np.floor(LO/sz)-2; hi=np.ceil(HI/sz)+2; G=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3); C=G+.5+(r.random(G.shape)-.5)*.86; C[:,0]+=.5*(G[:,1]%2); d,i=cKDTree(C).query(P/sz,k=2,workers=2)
    R=r.random((len(C),5)); return d[:,1]-d[:,0],(P/sz-C[i[:,0]]),R[i[:,0]]
def seg(P,a,b,ra,rb):
    a=np.array(a,float); b=np.array(b,float); ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-a-t[:,None]*ab,axis=1)-(ra+(rb-ra)*t),t
def box(P,c,h,yaw=0,r=.12):
    q=P-np.array(c); s,k=np.sin(yaw),np.cos(yaw); q=np.abs(np.stack([q[:,0]*k-q[:,2]*s,q[:,1],q[:,0]*s+q[:,2]*k],1))-np.array(h)+r; return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def ell(P,c,r,yaw=0):
    q=P-np.array(c); s,k=np.sin(yaw),np.cos(yaw); q=np.stack([q[:,0]*k-q[:,2]*s,q[:,1],q[:,0]*s+q[:,2]*k],1); r=np.array(r,float); k0=np.linalg.norm(q/r,axis=1); return k0*(k0-1)/np.maximum(1e-6,np.linalg.norm(q/r**2,axis=1))
def pool(x,z,n):
    w=0*x
    for (a,b),R0,R1 in zip(FLOWS,(.98,1.16,1.72),(.62,.80,1.22)): w=np.maximum(w,S(R0,R1,np.hypot(x-a-np.sign(a)*.25,(z-b)*1.12)+(n-.5)*.42))
    return w
def calm(P):
    """挂画的墙面：平一点（正面一大块，两边斜墙各一块）"""
    x,y,z=P.T; a=S(3.55,2.9,np.abs(x))*S(4.2,3.6,y)*S(-2.6,-3.4,z)*S(.12,.40,y); u=(np.abs(x)-4.42)*.73+(z+3.30)*.68; b=S(.98,.74,np.abs(u))*S(2.75,2.4,y)*S(.35,.6,y)*S(3.5,3.8,np.abs(x))*S(-1.9,-2.3,z); return np.maximum(a,b)
def field(P):
    """>0 在石头里，<0 在空气里（大致是距离）"""
    x,y,z=P.T; ax=np.abs(x); yy=np.maximum(y,0); lo=vn(P,.30,11,2); lo2=vn(P,(.7,.9,.7),21,3); K=calm(P)
    # 洞的大形：侧墙往上收成拱顶，后墙，两边斜角
    side=((ax/5.75)**3.0+(yy/5.7)**2.5+1e-9)**(1/2.75)*5.7-5.7; back=-4.42-z-.10*np.maximum(0,y-2.6)**1.5; diag=(ax-4.42)*.68-(z+3.30)*.73-.18
    R=smax(smax(side,back,.8),diag,.35); amp=(1-K)*S(0,.5,y+.15)
    wob=((lo-.5)*1.5+(lo2-.5)*.42)*(.35+.65*S(2.2,3.6,y))
    # 岩层：斜着一层一层，有的凸出来有的缩进去
    s=(y+.10*x+.06*z+(lo2-.5)*.45)/.62; fl=np.floor(s); fr=s-fl; h=lambda n:(np.sin(n*127.1+3.3)*43758.5)%1; edge=S(0,.16,fr)*S(1,.80,fr); lay=(h(fl)-.5)*.42*edge+(edge-1)*.13
    d,q,r=vor(P,(1.25,.72,1.05),5); blk=(r[:,0]-.5)*.40+(q[:,0]*(r[:,1]-.5)+q[:,1]*(r[:,2]-.62)*1.3+q[:,2]*(r[:,3]-.5))*.66-(1-S(0,.10,d))*.17
    d2,q2,r2=vor(P+(lo2[:,None]-.5)*.3,(.44,.30,.40),6); b2=(r2[:,0]-.5)*.085+(q2[:,1]*(r2[:,2]-.6)+q2[:,0]*(r2[:,1]-.5)+q2[:,2]*(r2[:,3]-.5))*.17-(1-S(0,.16,d2))*.045
    R=R-0+wob*amp+(lay*.85+blk)*amp*S(-.1,.6,y)+b2*(1-K*.80)+K*(lo2-.5)*.10
    tone=r[:,4]*.6+r2[:,4]*.4; fd=lambda D:D+(blk*.45+b2)   # 单独的石头也带一点块面
    # 出水的石檐；大水柱后面的墙凹进去
    R=smax(R,-(-ell(P,(5.75,1.9,-.55),(1.05,2.5,1.25))) if False else -9e9*np.ones_like(R),.1) if False else R
    R=smin(R,ell(P,(5.35,1.7,-.45),(1.0,2.55,1.15)),.35)
    for sx,yy0,zz,hx,hy,hz in ((-1,3.46,-1.55,1.35,.25,.62),(-1,2.94,1.36,1.55,.24,.66),(1,4.36,-.52,1.75,.30,1.02)):
        c=(sx*(5.55),yy0,zz); D=-box(P,c,(hx,hy,hz),.12*sx,.13)-(vn(P,(1.5,2.2,1.5),31,2)-.5)*.22; R=smax(R,fd(D),.20); R=smax(R,fd(-box(P,(sx*6.0,yy0-.45,zz-.1),(1.25,.26,hz*.8),-.1*sx,.12)),.16); R=smax(R,fd(-box(P,(sx*5.75,yy0+.52,zz-.15),(1.2,.26,hz*1.1),.2*sx,.12)),.2)
    # 钟乳石、石笋、石柱
    rr=np.random.default_rng(8); near=np.where(y>2.4)[0]; Q=P[near]; T=np.full(len(Q),-9.)
    cl=[(-3.35,-2.1,1.25,.21),(-2.75,-2.75,.80,.15),(-3.85,-2.6,.70,.14),(3.05,-2.2,1.05,.19),(3.65,-1.9,.70,.15),(2.45,-2.6,.55,.12),(-1.9,.9,.85,.17),(-1.45,.45,.50,.12),(-2.3,.5,.45,.11),(1.75,.3,1.05,.19),(2.3,-.1,.62,.14),(1.4,-.25,.40,.10),(.55,-1.9,.55,.13),(.95,-2.3,.35,.10),(-4.25,.35,1.0,.19),(-3.95,2.3,.9,.18),(4.1,1.5,1.0,.19),(3.6,1.9,.6,.14),(4.4,2.4,.8,.16),(-3.4,3.2,.7,.15),(3.2,3.6,.8,.16),(-.3,2.4,.6,.14),(.3,2.0,.4,.10),(.9,3.0,.75,.15),(-4.38,-1.47,.62,.13)]
    for X,Z,L,rad in cl:
        top=5.75*max(0,1-(abs(X)/5.75)**3)**.40+.25
        if (X,Z)==(-4.38,-1.47): top=3.62; 
        D,t=seg(Q,(X,top,Z),(X+rr.normal()*.05,top-.25-L,Z+rr.normal()*.05),rad*1.55,.022); a=np.arctan2(Q[:,2]-Z,Q[:,0]-X); D=D+rad*.16*np.sin(t*22+X*5)*(1-t)+rad*.13*np.sin(a*4+t*6+X)*(1-t); T=smax(T,-D,.10)
    R[near]=smax(R[near],T,.22); low=np.where(y<2.2)[0]; Q=P[low]; T=np.full(len(Q),-9.)
    for X,Z,L,rad in [(-4.95,-2.55,1.05,.24),(-5.05,-2.15,.60,.18),(4.95,-2.35,.95,.24),(5.15,-1.95,.55,.17),(-5.1,.15,.75,.21),(-4.95,-.15,.42,.15),(5.1,1.55,.85,.22),(5.2,2.0,.5,.17),(-5.2,2.9,.95,.24),(5.05,3.3,.7,.2),(-3.62,-3.92,.34,.15),(3.55,-3.95,.42,.16)]:
        D,t=seg(Q,(X,-.15,Z),(X+rr.normal()*.05,L,Z),rad*1.5,.05); a=np.arctan2(Q[:,2]-Z,Q[:,0]-X); D=D+rad*.14*np.sin(t*17+X*5)*(1-t*.6)+rad*.10*np.sin(a*5+X); T=smax(T,-D,.10)
    for X,Z,s in [(-5.15,3.55,.80),(-5.35,.65,.60),(-4.75,-3.05,.42),(5.25,2.75,.85),(5.35,1.0,.55),(4.70,-3.05,.45),(-5.3,-.65,.45),(5.4,-1.55,.45),(-4.55,2.55,.30),(4.65,1.75,.28),(-3.05,-4.10,.24),(2.95,-4.12,.26),(-1.9,-4.22,.17),(1.75,-4.22,.18),(4.75,3.9,.6),(-4.7,4.6,.7)]:
        yaw=rr.random()*3; sh=1+.35*(vn(Q,(1.6/s**.5,)*3,int(40+X*7),2)-.5)*2; c=(X,s*.18,Z); D=ell(Q,c,(s*(.95+.25*rr.random()),s*(.62+.18*rr.random()),s*.85),yaw); T=smax(T,-D+(sh-1)*s*.45,.07)
    R[low]=smax(R[low],T+(blk*.35+b2*.9)[low],.12)
    # 水潭边一圈小石头
    e=np.where(y<.6)[0]; Q=P[e]; T=np.full(len(Q),-9.)
    for k,((a,b),rad) in enumerate(zip(FLOWS,(.92,1.10,1.62))):
        t=rr.random()
        while t<6.283+.3:
            s=.05+.19*rr.random()**2.2; gap=rr.random()<.34; t+=(s*1.5+(.25+.75*rr.random() if gap else .02))/rad; j=.90+.22*rr.random(); X=a+np.sign(a)*.25+np.cos(t)*rad*j; Z=b+np.sin(t)*rad/1.12*j; t+=s*.6/rad
            if abs(X)<4.3: s=min(s,.10)
            T=smax(T,-ell(Q,(X,-.02,Z),(s*1.25,s*.62,s),rr.random()*3),.02)
    R[e]=smax(R[e],T,.03)
    # 地面：石板和踩实的泥，中间不高过 0；水潭挖下去；靠墙慢慢抬起来
    n=vn(P*np.array([1,0,1]),(1.1,1,1.1),51,3); pl=pool(x,z,n); d3,q3,r3=vor(P*np.array([1,0,1])+np.array([0,.3,0])+(lo2[:,None]-.5)*np.array([.25,0,.25]),(.95,9,.80),9); slab=S(.38,.62,vn(P*np.array([1,0,1]),(.42,1,.42),61,2)); fh=-.012-.045*(1-n)-slab*(1-S(0,.10,d3))*.050-slab*r3[:,0]*.022-.17*pl+.30*S(4.7,6.2,ax)**1.4+.16*S(-3.6,-4.5,z); R=smax(R,fh-y,.10*S(4.2,5.0,ax)+.10*S(-3.4,-4.0,z)+.02)
    # 天窗
    D,_=seg(P,(SKY[0],4.4,SKY[1]),(SKY[0]-.35,8.5,SKY[1]-.45),.52,.70); R=smin(R,D+(lo2-.5)*.35+blk*.4,.16)
    return R,tone,K,pl
if sys.argv[1]=='mesh':
    from skimage.measure import marching_cubes
    n=np.round((HI-LO)/DX).astype(int)+1; A=[LO[k]+np.arange(n[k])*DX for k in range(3)]; V=np.empty(n,np.float32); C=[np.empty(n,np.float32) for _ in range(3)]
    for i in range(0,n[0],24):
        g=np.stack(np.meshgrid(A[0][i:i+24],A[1],A[2],indexing='ij'),-1); sh=g.shape[:3]; o=field(g.reshape(-1,3)); V[i:i+24]=o[0].reshape(sh)
        for k in range(3): C[k][i:i+24]=o[k+1].reshape(sh)
    V=np.clip(V,-1,1); v,f,nn,_=marching_cubes(V,0,spacing=(DX,)*3); print('面',len(f),flush=True); cur=gaussian_filter(V,2.2)-V; cur2=gaussian_filter(V,6)-V
    np.savez(W+'/hi.npz',v=v+LO,f=f); np.savez(W+'/vol.npz',V=V,cur=cur,cur2=cur2,tone=C[0],K=C[1],pl=C[2])
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); m=bpy.data.meshes.new('c'); vb=v+LO; m.vertices.add(len(vb)); m.vertices.foreach_set('co',np.stack([vb[:,0],-vb[:,2],vb[:,1]],1).astype(np.float32).ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32)); m.update(calc_edges=True); m.validate(); o=bpy.data.objects.new('c',m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o
    d=o.modifiers.new('d','DECIMATE'); d.ratio=float(os.environ.get('TRIS','150000'))/len(f); d.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d'); m=o.data; co=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',co); co=co.reshape(-1,3); vi=np.empty(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',vi); P=np.stack([co[:,0],co[:,2],-co[:,1]],1); F=vi.reshape(-1,3); print('减面后',len(P),len(F)); np.savez(W+'/lo.npz',v=P,f=F)
if sys.argv[1]=='bake':
    import bpy,math
    from mathutils import Vector
    d=np.load(W+'/lo.npz'); v,f=d['v'],d['f'][:,::-1]; B=lambda x,y,z:(x,-z,y); SPP=int(os.environ.get('SPP','192'))
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=SPP; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=5; s.cycles.sample_clamp_indirect=0; s.render.threads_mode='AUTO'
    m=bpy.data.meshes.new('c'); m.from_pydata(np.stack([v[:,0],-v[:,2],v[:,1]],1).tolist(),[],f.tolist()); m.shade_smooth(); o=bpy.data.objects.new('c',m); s.collection.objects.link(o); mt=bpy.data.materials.new('m'); mt.use_nodes=True; b=mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.42,.42,.42,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; m.materials.append(mt); at=m.color_attributes.new('b','FLOAT_COLOR','CORNER'); m.color_attributes.active_color=at; bpy.context.view_layer.objects.active=o; o.select_set(True)
    def L(t,p,e,aim=None,**k):
        l=bpy.data.lights.new('l',t); l.energy=e
        for a,c in k.items(): setattr(l,a,c)
        q=bpy.data.objects.new('l',l); q.location=B(*p); s.collection.objects.link(q)
        if aim: q.rotation_euler=(Vector(B(*aim))-q.location).to_track_quat('-Z','Y').to_euler()
        return q
    lamp=lambda i,e:L('POINT',LAMPS[i],e,shadow_soft_size=.17)
    SETS=[lambda:[L('AREA',(0,3.0,8.35),260,(0,1.6,0),size=7.)],lambda:[L('SPOT',(SKY[0]-.40,8.3,SKY[1]-.52),60000,(-.45,0,-.62),spot_size=.235,spot_blend=.55,shadow_soft_size=.12)],lambda:[lamp(0,110),lamp(1,110),lamp(2,55)],lambda:[lamp(4,110),lamp(3,110),lamp(2,55)]]
    vi=f.ravel(); out=np.zeros((len(v),4)); E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); E=np.concatenate([E,E[:,::-1]]); nm=np.empty(len(v)*3,np.float32); m.vertices.foreach_get('normal',nm); nm=nm.reshape(-1,3)
    ONLY=os.environ.get('ONLY'); out=np.load(W+'/light.npy') if ONLY else out
    for k,mk in enumerate(SETS):
        if ONLY and str(k)!=ONLY: continue
        ls=mk(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'INDIRECT'} if k==1 else {'DIRECT','INDIRECT'},target='VERTEX_COLORS'); a=np.empty(len(vi)*4,np.float32); m.color_attributes['b'].data.foreach_get('color',a); a=a.reshape(-1,4)[:,:3].mean(1); q=np.bincount(vi,a,len(v))/np.maximum(1,np.bincount(vi,minlength=len(v)))
        for _ in range(2):   # 去噪：只和朝向差不多的邻居平均
            w=np.clip((nm[E[:,0]]*nm[E[:,1]]).sum(1),0,1)**6; q=(q+np.bincount(E[:,0],w*q[E[:,1]],len(v))*.5)/(1+np.bincount(E[:,0],w,len(v))*.5)
        out[:,k]=q; print(k,'光',np.percentile(q,[5,50,95,99.5]).round(3),flush=True); [bpy.data.objects.remove(l) for l in ls]
    np.save(W+'/light.npy',out)
if sys.argv[1]=='pack':
    import bpy
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    d=np.load(W+'/lo.npz'); v,f=d['v'],d['f']; A=np.load(W+'/light.npy'); vol=np.load(W+'/vol.npz'); q=((v-LO)/DX).T; at=lambda a:map_coordinates(a,q,order=1,mode='nearest'); V=vol['V']; g=np.stack([map_coordinates(V,q+np.eye(3)[k][:,None]*.6,order=1,mode='nearest')-map_coordinates(V,q-np.eye(3)[k][:,None]*.6,order=1,mode='nearest') for k in range(3)],1); N=-g/np.maximum(1e-6,np.linalg.norm(g,axis=1))[:,None]
    Kn=S(.3,.9,at(vol['K']))[:,None]; g2=np.stack([map_coordinates(V,q+np.eye(3)[k][:,None]*4,order=1,mode='nearest')-map_coordinates(V,q-np.eye(3)[k][:,None]*4,order=1,mode='nearest') for k in range(3)],1); N=N*(1-Kn)-g2/np.maximum(1e-6,np.linalg.norm(g2,axis=1))[:,None]*Kn; N/=np.linalg.norm(N,axis=1)[:,None]   # 挂画的墙面，法线抹平一点
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); flip=np.mean((fn*N[f].mean(1)).sum(1)>0)<.5; f=f[:,::-1] if flip else f; fn=-fn if flip else fn; fn/=np.maximum(1e-9,np.linalg.norm(fn,axis=1))[:,None]
    cams=[(x,3.25,7.3) for x in(-1.7,-.8,0,.8,1.7)]+[(1.2,2.2,2.6),(.9,2.3,3.0),(.7,2.2,3.2),(0,1.95,1.9),(0,1.5,.5)]; T=BVHTree.FromPolygons(v.tolist(),f.tolist()); seen=np.zeros(len(f),bool); c=v[f].mean(1); pts=[c+fn*.012]+[v[f[:,k]]*.7+c*.3+fn*.012 for k in range(3)]
    for C in map(np.array,cams):
        for p in pts:
            i=np.where(~seen&(((C-p)*fn).sum(1)>-.02)&(p[:,2]<C[2]+.3))[0]
            for j in i:
                dv=C-p[j]; L=np.linalg.norm(dv); h=T.ray_cast(Vector(p[j]),Vector(dv/L),L-.02)
                if h[0] is None: seen[j]=True
    vs=np.zeros(len(v),bool); vs[f[seen]]=True; seen|=vs[f].any(1); vs[:]=False; vs[f[seen]]=True; keep=vs[f].sum(1)>=2; keep|=seen; f=f[keep]; u,inv=np.unique(f,return_inverse=True); f=inv.reshape(-1,3); v=v[u]; N=N[u]; A=A[u]; q=q[:,u]
    x,y,z=v.T; n=vn(v,1.6,71,3); wet=pool(x,z*1.,n)*S(.25,.0,y)
    for (a,b),r,h in zip(FLOWS,(.55,.75,1.5),(3.2,3.0,4.6)): wet=np.maximum(wet,S(r*1.25,r*.55,np.hypot(x-a-np.sign(a)*.8,z-b)+(n-.5)*.5)*S(h+.3,h-.3,y)*.8)
    moss=S(.25,.75,N[:,1])*S(.40,.66,n*.7+.42*np.clip(wet*1.4,0,1)+.30*S(-1,5,z)+.16*S(4.2,5.2,np.abs(x)))*S(4.3,4.9,np.abs(x)+.5*(z>2.6)+(n-.5)*.7)
    cav=np.clip(.56-at(vol['cur'])*6.5-at(vol['cur2'])*2.4,0,1); tone=at(vol['tone']); KK=S(.3,.9,at(vol['K'])); cav=cav+(np.maximum(cav,.62)-cav)*KK
    o=np.lexsort((x//.8,y//.8,z//.8)); r=np.empty(len(o),int); r[o]=np.arange(len(o)); f=r[f]; f=f[np.argsort(f.min(1))]; v,N,A,wet,moss,cav,tone=v[o],N[o],A[o],wet[o],moss[o],cav[o],tone[o]; assert len(v)<65536
    SC=np.array([1.0,.9,2.6,2.6]); Lq=(np.clip(A/SC,0,1)**.5*255+.5).astype(np.uint8); M=(np.clip(np.stack([wet,moss,cav,tone],1),0,1)*255+.5).astype(np.uint8); P=np.zeros((len(v),4),np.int16); P[:,:3]=np.round(v*3600); Nq=np.zeros((len(v),4),np.int8); Nq[:,:3]=np.round(N*127)
    fp=os.path.join(HERE,'../../../src/level/tex12/cave.wasm'); open(fp,'wb').write(np.array([len(v),f.size],np.uint32).tobytes()+P.tobytes()+Nq.tobytes()+Lq.tobytes()+M.tobytes()+f.astype(np.uint16).tobytes()); print('点',len(v),'面',len(f),os.path.getsize(fp)//1024,'KB')
