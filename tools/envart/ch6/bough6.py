"""雪松的枝条贴图：在 Blender 里真的搭一根枝（主枝、小枝、几万根针叶、压在上面的雪团），从正上方（或侧面）拍成四样东西：颜色、法线、暗部、轮廓。
三张：g 平伸的枝（零星几团雪）、c 往下垂的小枝帘子（侧面看）、s 压满雪的枝（远处的树用，近处的雪是真的雪团）。
轮廓存成「到边缘的距离」，走近了针叶尖还是利的，走远了也不会消失。用法：OUT=... python3 bough6.py [边长]   → bough_g.npz bough_c.npz bough_s.npz"""
import sys,os
from kit import *
import bpy,cv2
OUT=os.environ.get('OUT','/home/claude/w6'); N=int(sys.argv[1]) if len(sys.argv)>1 else 1536; R=np.random.default_rng(5)
C_IN,C_MID,C_TIP,C_BARK=hexc(0x1d3a33),hexc(0x3d6b52),hexc(0x86a56c),hexc(0x6a5140)
def curve(p,d,L,bend,sag,n=14):
  """一根小枝的中线：从 p 出发朝 d，长 L，慢慢朝 bend 弯，往下坠 sag"""
  t=np.linspace(0,1,n)[:,None]; return p+d*L*t+bend*L*t**2+V(0,0,-1)*sag*L*t**1.8
class Bough:
  def __init__(s): s.V=[];s.F=[];s.C=[];s.n=0; s.snow=[]
  def tris(s,v,f,c): s.V.append(v); s.F.append(f+s.n); s.C.append(c); s.n+=len(v)
  def stem(s,P,r0,r1):
    k=6; T=nz(np.gradient(P,axis=0)); A=nz(np.cross(T,V(.1,.2,1.))); B=np.cross(T,A); th=np.arange(k)*2*np.pi/k; r=np.linspace(r0,r1,len(P)); v=(P[:,None]+(A[:,None]*np.cos(th)[None,:,None]+B[:,None]*np.sin(th)[None,:,None])*r[:,None,None]).reshape(-1,3); f=[]
    for i in range(len(P)-1):
      for j in range(k): a,b=i*k+j,i*k+(j+1)%k; f+=[(a,b,b+k),(a,b+k,a+k)]
    s.tris(v,np.array(f),np.broadcast_to(C_BARK,(len(v),3))*R.uniform(.8,1.1))
  def needles(s,P,dens,ln,w,age0=0.,age1=1.,side=None):
    """沿中线长针叶：越靠近枝头越嫩、越往前倒"""
    seg=np.linalg.norm(np.diff(P,axis=0),axis=1); L=seg.sum(); n=int(L*dens); u=np.sort(R.random(n))*(len(P)-1); i=np.minimum(u.astype(int),len(P)-2); f=(u-i)[:,None]; p=P[i]*(1-f)+P[i+1]*f; d=nz(P[i+1]-P[i]); t=np.clip(u/(len(P)-1),0,1); a=nz(np.cross(d,V(.13,.21,1.))); b=np.cross(d,a); ph=R.uniform(0,6.283,n); rad=a*np.cos(ph)[:,None]+b*np.sin(ph)[:,None]; rad[:,2]*=.75; al=np.radians(R.normal(52,9,n)-26*t**3)[:,None]; q=nz(d*np.cos(al)+rad*np.sin(al)); l=(ln*R.uniform(.75,1.2,n)*(1-.35*t**4))[:,None]; tip=p+q*l+d*l*.12; sd=nz(np.cross(q,rad+1e-3)); up=np.cross(sd,q); w_=w*R.uniform(.8,1.2,n)[:,None]
    m=p+q*l*.45; v=np.stack([p+sd*w_*.35,p-sd*w_*.35,m+sd*w_*.55+up*w_*.18,m-sd*w_*.55+up*w_*.18,tip],1).reshape(-1,3); k=np.arange(n)[:,None]*5; F=np.concatenate([k+np.array([x]) for x in((0,1,2),(1,3,2),(2,3,4))]); g=np.clip((age0+(age1-age0)*t)+R.normal(size=n)*.10,0,1)[:,None]; c=np.where(g<.55,C_IN+(C_MID-C_IN)*g/.55,C_MID+(C_TIP-C_MID)*np.clip((g-.55)/.45,0,1)**1.5)*(1+R.normal(size=(n,1))*.10); c=np.repeat(c[:,None],5,1); c[:,:2]*=.72; c[:,4]*=1.12; s.tris(v,F,np.clip(c.reshape(-1,3),0,1))
  def blob(s,p,r): s.snow.append((p,r))
def spray(sn,kind):
  """平伸的一枝：x 从 0（靠树干）到 1（枝头），小枝两边交替，中间宽、枝头尖"""
  b=Bough(); ax=curve(V(.012,0,0),V(1,0,0),.885,V(0,.012,0),.05,24); b.stem(ax,.0125,.004); b.needles(ax[2:],420,.046,.0072,.30,1.); at=lambda t:ax[min(int(t*23),22)]+(ax[min(int(t*23)+1,23)]-ax[min(int(t*23),22)])*(t*23-min(int(t*23),22)); K=13; TW=[]
  for i in range(K):
    for sd in(-1,1):
      t=.045+(i+.5*(sd>0)+R.uniform(-.16,.16))*.90/K; w=np.sin(np.pi*np.clip(t*.80+.17,0,1))**.75; L=(.60 if t<.80 else .46)*w*R.uniform(.86,1.10); an=np.radians(R.normal(60-17*t,4)); d=V(np.cos(an),sd*np.sin(an),0.); L=min(L,max(.10,(.955-.10*R.random()-at(t)[0])/(np.cos(an)+.13)),(.455-.05*R.random())/np.sin(an)); P=curve(at(t),d,L,V(.13,-sd*.05,0)*R.uniform(.6,1.2),R.uniform(.08,.26),14); TW.append((P,L,t)); b.stem(P,.0062,.0024); b.needles(P,520,.043,.0070,.22+.30*t,.95)
      for j in range(int(L/.055)):         # 小枝上再分的短枝
        u=.16+j*.055/L*R.uniform(.9,1.1)
        if u>.86: break
        q=P[int(u*13)]; s2=1 if j%2 else -1; e=nz(P[min(int(u*13)+1,13)]-q); a2=np.radians(R.normal(46,6))*s2; d2=V(e[0]*np.cos(a2)-e[1]*np.sin(a2),e[0]*np.sin(a2)+e[1]*np.cos(a2),e[2]-.05); l2=.135*(1-.55*u)*R.uniform(.75,1.25); P2=curve(q,d2,l2,e*.25,.2,7); b.needles(P2,560,.038,.0066,.40,1.); b.stem(P2,.0032,.0018)
  # 雪：顺着每根小枝压一条，枝根宽、枝头窄，两条之间露出针叶；sn=0 只有三成小枝有雪，sn=1 大半都有
  f=noise3(31+kind,3)
  for P,L,t in [(ax,.93,.5)]+TW:
    main=P is ax; 
    if not main and R.random()>(.34,.86)[sn]: continue
    u0=.10+.22*R.random() if not main else .06; u1=(R.uniform(.42,.68),R.uniform(.62,.90))[sn] if not main else (.62,.84)[sn]; m=max(4,int(L*(u1-u0)/.0085)); wv=R.uniform(.8,1.25)*(1.25 if main else 1)
    for u in np.linspace(u0,u1,m):
      q=(u-u0)/(u1-u0); i=min(int(u*(len(P)-1)),len(P)-2); p=P[i]+(P[i+1]-P[i])*(u*(len(P)-1)-i); g=float(f(p[None]*V(17,17,0)+t*31)[0])
      if g<(-.12,-.34)[sn] and .12<q<.95: continue
      r=(.0125,.0165)[sn]*wv*(np.sin(np.pi*np.clip(.16+.80*q,0,1))**.55)*(1+.55*g); b.blob(p+V(*(R.normal(size=2)*.0035),.012+r*.35),r)
      if R.random()<(.10,.26)[sn]: b.blob(p+V(*(R.normal(size=2)*.020),.010),r*.62)
  return b
def curtain():
  """垂下来的小枝：主枝横着，小枝一根根往下挂，长短不一，像梳子"""
  b=Bough(); ax=curve(V(.0,0,.90),V(1,0,0),1.,V(0,0,0),0.,24); b.stem(ax,.012,.012); K=17
  for i in range(K):
    t=(i+.5+R.uniform(-.25,.25))/K; L=R.choice([.42,.60,.78],p=[.3,.4,.3])*R.uniform(.85,1.1); L=min(L,.83); P=curve(ax[int(t*23)],nz(V(R.normal()*.16+.08,R.normal()*.10,-1)),L,V(R.normal()*.10,0,0),0,16); b.stem(P,.0062,.0022); b.needles(P,520,.046,.0074,.15,1.)
    for j in range(int(L/.075)):
      u=.14+j*.075/L; 
      if u>.88: break
      s2=1 if j%2 else -1; l2=.135*(1-.6*u)*R.uniform(.7,1.2); P2=curve(P[int(u*15)],nz(V(s2*.62,R.normal()*.3,-.80)),l2,V(0,0,-.2),.1,7); b.needles(P2,560,.040,.0068,.35,1.); b.stem(P2,.0032,.0018)
  b.needles(ax,300,.046,.0072,.2,.5); f=noise3(9,3)
  for k in range(150):
    p=V(R.random(),R.normal()*.02,.90); 
    if np.sin(p[0]*6.2832*3)+np.sin(p[0]*6.2832*7+1)*.6>-.35: r=R.uniform(.012,.022); b.blob(p+V(0,0,.010+r*.3),r)
  for d in(-1,1): b.snow+=[(p+V(d,0,0),r) for p,r in b.snow[:]if -.1<p[0]+d<1.1]      # 左右各补一份，横着接得上
  Vv,Ff,Cc=b.V[:],b.F[:],b.C[:]; n=b.n
  for d in(-1,1): b.V+=[v+V(d,0,0) for v in Vv]; b.F+=[f+n*(1 if d<0 else 2) for f in Ff]; b.C+=Cc
  return b
def shoot(b,name,side=False):
  bpy=bl_reset(); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=N; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'; sc.cycles.pixel_filter_type='BOX' if hasattr(sc.cycles,'pixel_filter_type') else 'GAUSSIAN'
  Vv,Ff,Cc=np.concatenate(b.V),np.concatenate(b.F),np.concatenate(b.C); O=[]
  def mk(P,F,C,nm):
    me=bpy.data.meshes.new(nm); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype=np.int32)*3); me.polygons.foreach_set('loop_total',np.full(len(F),3,np.int32)); me.update(calc_edges=True); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1))],1).astype(np.float32).ravel()); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); O.append(o); return o
  mk(Vv,Ff,Cc,'leaf'); print(name,'三角面',len(Ff),'雪团',len(b.snow),flush=True)
  if b.snow:       # 雪团并成一整块，再揉软
    u_,w_=np.meshgrid(np.arange(10)*2*np.pi/10,np.linspace(-1,1,7)[1:-1]*np.pi/2); S0=np.concatenate([np.stack([np.cos(w_)*np.cos(u_),np.cos(w_)*np.sin(u_),np.sin(w_)],-1).reshape(-1,3),[[0,0,-1],[0,0,1]]]); FS=[(i*10+j,i*10+(j+1)%10,(i+1)*10+(j+1)%10,(i+1)*10+j) for i in range(4) for j in range(10)]; T3=[t_ for q in FS for t_ in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]+[(50,(j+1)%10,j) for j in range(10)]+[(51,40+j,40+(j+1)%10) for j in range(10)]
    P=np.concatenate([S0*V(1.30,1.25,.80)*r_*1.25+p_ for p_,r_ in b.snow]); F=np.concatenate([np.array(T3)+i*52 for i in range(len(b.snow))]); mo=bl_from(P,F,'s'); mod(mo,'REMESH',mode='VOXEL',voxel_size=.0036); mod(mo,'SMOOTH',factor=.5,iterations=5); P,Nn,F=bl_eval(mo); bpy.data.objects.remove(mo); f=noise3(77,3); P=P+Nn*(f(P*24)*.005+f(P*70)*.0025)[:,None]; so=mk(P,F,np.full((len(P),3),.86),'snow'); so.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
  cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=1.0; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
  if side: co.location=(.5,-3,.5); co.rotation_euler=(np.pi/2,0,0)
  else: co.location=(.5,0,3); co.rotation_euler=(0,0,0)
  sc.world=bpy.data.worlds.new('w'); im={}
  def pas(nm,build,spp):
    m=bpy.data.materials.new(nm); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); t.links.new(e.outputs[0],o.inputs[0]); build(t,e)
    for q in O: q.data.materials.clear(); q.data.materials.append(m)
    sc.cycles.samples=spp; sc.cycles.max_bounces=0; sc.render.filepath=f'/tmp/bg_{name}_{nm}.png'; bpy.ops.render.render(write_still=True); a=cv2.imread(sc.render.filepath,-1).astype(np.float32)/65535; im[nm]=a[...,[2,1,0,3]]
  def col(t,e): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; t.links.new(a.outputs['Color'],e.inputs[0])
  def ao(t,e): a=t.nodes.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value=.10; a.samples=4; t.links.new(a.outputs['AO'],e.inputs[0])
  def nr(t,e): g=t.nodes.new('ShaderNodeNewGeometry'); m=t.nodes.new('ShaderNodeVectorMath'); m.operation='MULTIPLY_ADD'; m.inputs[1].default_value=(.5,.5,.5); m.inputs[2].default_value=(.5,.5,.5); t.links.new(g.outputs['Normal'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0])
  pas('col',col,32); pas('ao',ao,32); pas('nr',nr,24)
  if b.snow: O[0].data.materials.clear(); [setattr(o,'is_holdout',o.name=='leaf') for o in O]; pas('sn',lambda t,e:None,16); [setattr(o,'is_holdout',False) for o in O]; sn=im['sn'][...,3]
  else: sn=np.zeros((N,N),np.float32)
  a=im['col'][...,3]; ok=np.maximum(a,1e-4)[...,None]; c=im['col'][...,:3]/ok; q=im['ao'][...,0]/ok[...,0]; n=im['nr'][...,:3]/ok*2-1; n=np.stack([n[...,0],-n[...,2] if side else -n[...,1]],-1)
  # 空的地方填上旁边的颜色，缩小时边缘不发黑
  def fill(x):
    w=a.copy(); y=(x*w[...,None]).astype(np.float32); o=y.copy(); W=w.copy()
    for s_ in(2,5,12,30,80): g=cv2.GaussianBlur(y,(0,0),s_).reshape(y.shape); gw=cv2.GaussianBlur(w,(0,0),s_); k=np.clip(1-W,0,1)*np.minimum(gw*40,1); o+=g/np.maximum(gw,1e-5)[...,None]*k[...,None]; W=W+k
    return o/np.maximum(W,1e-4)[...,None]
  c=fill(c); n=fill(n); q=fill(q[...,None])[...,0]; sn=fill((sn/ok[...,0])[...,None])[...,0]
  M=512; k=N/M; h=(a>.5).astype(np.uint8); d=cv2.distanceTransform(h,cv2.DIST_L2,5)-cv2.distanceTransform(1-h,cv2.DIST_L2,5); d=d/k; sd=np.clip(.5+d/12,0,1); ds=lambda x:cv2.resize(x.astype(np.float32),(M,M),interpolation=cv2.INTER_AREA)
  np.savez(f'{OUT}/bough_{name}.npz',c=ds(np.clip(c,0,1)),n=ds(n),ao=ds(np.clip(q,0,1)),sd=ds(sd),sn=ds(np.clip(sn,0,1)),a=ds(a)); pv=np.clip(ds(np.clip(c,0,1))*(.35+.65*ds(np.clip(q,0,1)))[...,None],0,1)**.4545; A=ds(a)[...,None]; pv=pv*A+(1-A)*np.array([.62,.74,.88]); cv2.imwrite(f'{OUT}/bough_{name}.jpg',(pv[...,::-1]*255).astype(np.uint8)); print(name,'盖住',round(float(a.mean()),3),'雪',round(float((ds(sn)*ds(a)).sum()/ds(a).sum()),3),flush=True)
which=sys.argv[2] if len(sys.argv)>2 else 'gcs'
if 'g' in which: R=np.random.default_rng(5); shoot(spray(0,0),'g')
if 'c' in which: R=np.random.default_rng(8); shoot(curtain(),'c',True)
if 's' in which: R=np.random.default_rng(5); shoot(spray(1,0),'s')
