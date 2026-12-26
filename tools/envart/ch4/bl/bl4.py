"""第四章的 Blender 工具箱（bpy 5.3，pip install bpy）：用 numpy 拼出一大堆叶片/花瓣/针叶的真网格，放进 Blender，用 Cycles 打光俯拍成贴图。
坐标：贴图平面 = XY（0..1），朝镜头 = +Z。颜色写在顶点色 Col 里（按 sRGB 写，进去前转线性）。"""
import bpy, numpy as np, cv2, math
V=lambda *a:np.array(a,float)
nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)/255
lin=lambda c:np.where(np.asarray(c)<=.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
class M:
  """攒三角面：p 顶点、c 颜色、f 面"""
  def __init__(s): s.p=[];s.c=[];s.f=[];s.n=0
  def add(s,P,C,F): P=np.asarray(P,float); C=np.asarray(C,float); C=np.broadcast_to(C,(len(P),3)) if C.ndim==1 else C; s.p.append(P); s.c.append(C); s.f.append(np.asarray(F,int)+s.n); s.n+=len(P)
  def grid(s,P,C):
    """P: (a,b,3) 的格子"""
    a,b=P.shape[:2]; i=np.arange(a*b).reshape(a,b); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); s.add(P.reshape(-1,3),np.asarray(C).reshape(-1,3),q)
def leaf(m,o,d,n,L,W,col,rib=None,prof=None,fold=.25,curl=.25,vein=6,vk=.10,na=13,nb=9,tip=None,wave=0.,edge=None,rs=None):
  """一片叶子：o 叶柄、d 叶尖方向、n 朝上的法线。中脉亮、侧脉淡淡一道道，沿中脉对折、叶尖下弯"""
  d=nz(d); n=nz(n-d*np.dot(n,d)); q=np.cross(n,d); t=np.linspace(0,1,na); u=np.linspace(-1,1,nb); w=(prof(t) if prof else np.sin(np.pi*np.clip(t*.94+.03,0,1)**.80)**.90)*W/2
  T,U=np.meshgrid(t,u,indexing='ij'); w2=w[:,None]*np.abs(U); ph=0 if rs is None else rs.random()*6.28
  P=o+d*(L*T)[...,None]+q*(w[:,None]*U)[...,None]+n*((fold*w2-curl*L*T**2+wave*W*np.sin(T*9+ph)*np.abs(U)**1.5))[...,None]
  c=np.broadcast_to(np.asarray(col,float),(na,nb,3)).copy()
  if tip is not None: c=c*(1-(T**1.5)[...,None])+np.asarray(tip)*(T**1.5)[...,None]
  v=ss(.62,.98,np.cos((T*vein-np.abs(U)*1.1)*2*np.pi)*.5+.5)*vk*(np.abs(U)>.08); c=c*(1+v[...,None]*1.6); c=c*(1-.10*np.abs(U)[...,None])
  r=np.asarray(rib if rib is not None else np.clip(np.asarray(col)*1.35+.05,0,1)); k=(np.abs(U)<.12)[...,None]*(1-.6*T[...,None]); c=c*(1-k)+r*k
  if edge is not None: k=ss(.72,.95,np.abs(U))[...,None]; c=c*(1-k)+np.asarray(edge)*k
  m.grid(P,np.clip(c,0,1))
def stick(m,P,R,col,k=6):
  """沿折线的一根细枝"""
  P=np.asarray(P,float); T=nz(np.gradient(P,axis=0)); a=np.cross(T,V(.3,.2,1)); a=nz(a); b=np.cross(T,a); th=np.arange(k+1)*2*np.pi/k; R=np.broadcast_to(R,len(P))
  G=P[:,None]+(a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None])*R[:,None,None]; m.grid(G,np.broadcast_to(np.asarray(col,float),G.shape))
def ball(m,o,r,col,a=10,b=6,sz=1.):
  th,ph=np.meshgrid(np.linspace(0,np.pi,b),np.linspace(0,2*np.pi,a),indexing='ij'); G=np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)*sz],-1)*r+o; m.grid(G,np.broadcast_to(np.asarray(col,float),G.shape))
def reset():
  bpy.ops.wm.read_factory_settings(use_empty=True)
def material(trans=.22,rough=.62,spec=.25,name='leaf'):
  mt=bpy.data.materials.new(name); mt.use_nodes=True; N=mt.node_tree.nodes; L=mt.node_tree.links; N.clear(); out=N.new('ShaderNodeOutputMaterial'); a=N.new('ShaderNodeAttribute'); a.attribute_name='Col'; p=N.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=rough
  for k in('Specular IOR Level','Specular'):
    if k in p.inputs: p.inputs[k].default_value=spec; break
  L.new(a.outputs['Color'],p.inputs['Base Color'])
  if trans>0: t=N.new('ShaderNodeBsdfTranslucent'); L.new(a.outputs['Color'],t.inputs['Color']); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=trans; L.new(p.outputs[0],mx.inputs[1]); L.new(t.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
  else: L.new(p.outputs[0],out.inputs[0])
  return mt
def obj(m,mt,name='o',smooth=True):
  P=np.concatenate(m.p); C=np.concatenate(m.c); me=bpy.data.meshes.new(name); F=[f for q in m.f for f in q.tolist()]; me.from_pydata(P.tolist(),[],F); ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.concatenate([lin(C),np.ones((len(C),1))],1).astype(np.float32).ravel())
  if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
  me.materials.append(mt); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def scene(res=(1024,1024),scale=1.,center=(.5,.5),sun=2.6,amb=.85,ang=38,dirv=(-.42,.62,1.),samples=64,transparent=True,warm=(1.,.95,.86),sky=(.86,.94,1.)):
  s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=6
  s.render.resolution_x,s.render.resolution_y=res; s.render.film_transparent=transparent; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='8'; s.cycles.filter_width=1.2
  c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=scale; co=bpy.data.objects.new('c',c); co.location=(center[0],center[1],10); c.clip_end=50; s.collection.objects.link(co); s.camera=co
  l=bpy.data.lights.new('sun','SUN'); l.energy=sun; l.angle=math.radians(ang); l.color=warm; lo=bpy.data.objects.new('sun',l); import mathutils; lo.rotation_euler=mathutils.Vector(dirv).to_track_quat('Z','Y').to_euler(); s.collection.objects.link(lo)
  w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(*sky,1); b.inputs[1].default_value=amb
  if not b.outputs[0].links: o=w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0],o.inputs[0])
  return s
def shoot(path): s=bpy.context.scene; s.render.filepath=path; bpy.ops.render.render(write_still=True); return cv2.imread(path,-1)
