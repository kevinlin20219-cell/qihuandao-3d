#!/usr/bin/env python3
"""用 Blender 做近看的大石头（通用精修）：rocks_def.py 里摆好的凸块 → 每块单独切出硬棱、磕掉几个角 → 块和块之间留真的缝，缝后面垫一块芯子 → 并成一整块 → 减面。
为什么不走距离场那一套：两厘米一格，棱边天生发圆，深缝只能靠贴图画，一米七十几个点，走近了是一条糊的黑带。这里棱和缝都是模型本身，走多近都是硬的。
bake(r, …) 返回 (点, 面, 每个角的法线, 距离场)；距离场只用来算颜色、青苔、遮蔽，照着同一块模型量出来的。"""
import numpy as np, bpy, bmesh
bpy.utils.expose_bundled_modules()
from scipy.spatial import HalfspaceIntersection, ConvexHull
from scipy.optimize import linprog
nz=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def verts(n,h):
  q=linprog([0,0,0,-1],A_ub=np.c_[n,np.ones(len(n))],b_ub=h,bounds=[(None,None)]*3+[(0,None)],method='highs')
  if q.status or q.x[3]<.015: return None
  v=HalfspaceIntersection(np.c_[n,-h],q.x[:3]).intersections; v=v[np.isfinite(v).all(1)]; return v[np.unique(np.round(v/.004),axis=0,return_index=True)[1]]
def noise3(p,f,seed):
  r=np.random.default_rng(seed); o=np.zeros(len(p))
  for _ in range(9): w=nz(r.normal(size=3))*f*r.uniform(.6,1.5); o+=np.sin(p@w+r.uniform(0,6.28))
  return o/3.
def mk(nm,V,F):
  V=np.asarray(V,'f4'); m=bpy.data.meshes.new(nm)
  if isinstance(F,np.ndarray): m.vertices.add(len(V)); m.vertices.foreach_set('co',V.ravel()); m.loops.add(len(F)*3); m.loops.foreach_set('vertex_index',F.astype('i4').ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype='i4')); m.update(calc_edges=True)
  else: m.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F]); m.update()
  o=bpy.data.objects.new(nm,m); bpy.context.scene.collection.objects.link(o); return o
def get(o):
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=bpy.data.meshes.new_from_object(e); m.calc_loop_triangles(); V=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',V); F=np.empty(len(m.loop_triangles)*3,'i4'); m.loop_triangles.foreach_get('vertices',F); return V.reshape(-1,3).astype(float),F.reshape(-1,3)
def lump(n,h,q,chip,bev,step,seed):
  """一块凸石头：磕掉几个角 → 倒一道窄棱 → 细分 → 整体微微起伏、棱线有点不齐"""
  v=verts(n,h)
  if v is None: return None
  sz=np.ptp(v,axis=0).max()
  for k in q.permutation(len(v))[:q.poisson(chip*min(1.,sz/1.2))]:
    on=n[np.abs(n@v[k]-h)<.01]
    if len(on)<3: continue
    m=nz(on.sum(0)+q.normal(0,.55,3)); d=q.uniform(.05,.24)*min(1.,sz/1.2)+.02; n2,h2=np.r_[n,[m]],np.r_[h,m@v[k]-d]; w=verts(n2,h2)
    if w is not None: n,h=n2,h2
  v=verts(n,h); b=bmesh.new(); [b.verts.new(p) for p in v]; g=bmesh.ops.convex_hull(b,input=b.verts); x=[e for e in g['geom_interior'] if isinstance(e,bmesh.types.BMVert)]; bmesh.ops.delete(b,geom=x,context='VERTS') if x else 0
  bmesh.ops.dissolve_limit(b,angle_limit=.03,verts=b.verts,edges=b.edges); E=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.30]
  bmesh.ops.bevel(b,geom=E,offset=bev*min(1.,sz/.9),offset_type='OFFSET',segments=1,profile=.5,affect='EDGES',clamp_overlap=True); bmesh.ops.triangulate(b,faces=b.faces)
  for _ in range(6):
    L=[e for e in b.edges if e.calc_length()>step]
    if not L: break
    bmesh.ops.subdivide_edges(b,edges=L,cuts=1); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3],quad_method='SHORT_EDGE',ngon_method='BEAUTY')
  b.normal_update(); P=np.array([x.co[:] for x in b.verts]); N=np.array([x.normal[:] for x in b.verts]); F=[[x.index for x in f.verts] for f in b.faces] if not b.verts.index_update() else 0; b.free()
  P=P+N*(noise3(P,1.5,seed)*.020+noise3(P,7.5,seed+5)*.004)[:,None]*min(1.,sz/.8)+np.stack([noise3(P,3.4,seed+k) for k in(21,22,23)],1)*.026*min(1.,sz/.8); return P,F   # 棱线歪一点：石缝不是一条用尺子画的直线
def _bake(r,lo,hi,vox,n_near,chip=9.,bev=.05,step=.16,depth=9):
  """r：rocks_def 里的 Rock（只用它摆好的凸块）。gap 已经留在凸块里了"""
  bpy.ops.wm.read_factory_settings(use_empty=True); q=np.random.default_rng(r.seed*13+5); PL=np.array(r.pl,float); O=[]
  for b in range(len(r.off)-1):
    a=PL[r.off[b]:r.off[b+1]]; c=r.core[b]; z=lump(a[:,:3],a[:,3],q,0 if c else chip,.004 if c else bev,step*(2 if c else 1),b*7+1)
    if z is not None: O.append(mk(f'p{b}',*z))
  o=O[0]; co=bpy.data.collections.new('rest'); bpy.context.scene.collection.children.link(co)
  for x in O[1:]: co.objects.link(x)
  m=o.modifiers.new('u','BOOLEAN'); m.operation='UNION'; m.operand_type='COLLECTION'; m.collection=co; m.solver='MANIFOLD'
  V,F=get(o); k=mk('all',V,F); d=k.modifiers.new('w','WELD'); d.merge_threshold=.003
  if len(r.cut):   # 缺口：小块反过来挖掉
    cc=bpy.data.collections.new('cut'); bpy.context.scene.collection.children.link(cc)
    for j,(n,h) in enumerate(r.cut): v=verts(n,h); u=ConvexHull(v); f=[t if np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]])@e[:3]>0 else t[::-1] for t,e in zip(u.simplices,u.equations)]; cc.objects.link(mk(f'c{j}',v,f))
    d=k.modifiers.new('c','BOOLEAN'); d.operation='DIFFERENCE'; d.operand_type='COLLECTION'; d.collection=cc; d.solver='EXACT'
  VH,FH=get(k); lo_=np.asarray(lo,float); hi_=np.asarray(hi,float)
  d=k.modifiers.new('r','REMESH'); d.mode='SHARP'; d.octree_depth=depth; d.scale=.98; d.sharpness=1.; d.use_remove_disconnected=False; V2,F2=get(k)
  c=V2[F2].mean(1); F2=F2[(c[:,1]>-.42)]; V2,F2=seen(V2,F2,VH,FH); bpy.data.objects.remove(k); k2=mk('fine',V2,F2); d=k2.modifiers.new('d','DECIMATE'); d.ratio=min(1.,n_near/len(F2)); V,F=get(k2); print('  Blender：',len(O),'块，并成',len(FH),'面，重铺',len(F2),'面 → ',len(F))
  return VH,FH,V,F
def bake(r,lo,hi,vox,n_near,**k):
  """放到单独的进程里跑：重铺那一步要三四个 G 的内存，跑完就还回去。参数和本文件都没变就用上次的结果"""
  import hashlib,os,pickle,subprocess,sys; W=os.environ.get('HERO_OUT','/home/claude/w_hero'); a=dict(pl=r.pl,off=r.off,core=r.core,cut=r.cut,seed=r.seed,lo=list(map(float,lo)),hi=list(map(float,hi)),n=n_near,k=k)
  h=hashlib.md5(pickle.dumps((repr(a),open(__file__).read()))).hexdigest()[:12]; f=f'{W}/bl_{h}.npz'
  if not os.path.exists(f): pickle.dump(a,open(f[:-3]+'pkl','wb')); subprocess.run([sys.executable,__file__,f],check=True)
  z=np.load(f); return z['VH'],z['FH'],z['V'],z['F']
def seen(V,F,VB,FB):
  """从外面怎么都看不到的面（缝的最里头、块和块的夹层）去掉，面数留给看得见的"""
  from mathutils.bvhtree import BVHTree; from mathutils import Vector
  B=BVHTree.FromPolygons(VB.tolist(),FB.tolist()); n=nz(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])); C=V[F].mean(1); g=(np.arange(110)+.5)/110; D=np.stack([np.cos(2.39996*np.arange(110))*np.sqrt(1-(1-1.15*g)**2),1-1.15*g,np.sin(2.39996*np.arange(110))*np.sqrt(1-(1-1.15*g)**2)],1)
  G=np.floor(C/.05).astype(int); G-=G.min(0)-1; S=G.max(0)+2; id_=np.ravel_multi_index(G.T,S); r=np.random.default_rng(1); o=r.permutation(len(F)); _,a=np.unique(id_[o],return_index=True); ok=np.zeros(S,bool)
  first=[o[a]]+[(lambda q:q[np.unique(id_[q],return_index=True)[1]])(r.permutation(len(F))) for _ in range(3)]   # 每一小格试四个面
  for t in np.unique(np.concatenate(first)):
    if ok.flat[id_[t]]: continue
    p=C[t]+n[t]*.02
    for d in D:
      if d@n[t]>.02 and B.ray_cast(Vector(p),Vector(d),9.)[0] is None: ok.flat[id_[t]]=True; break
  from scipy.ndimage import binary_dilation as bd; ok=bd(ok,np.ones((3,3,3),bool))   # 看得见的地方再往里多留一圈：不然石面上会缺一小块，看穿过去
  f=F[ok.flat[id_]]; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; e=np.r_[f[:,[0,1]],f[:,[1,2]]]; lb=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2),False)[1][f[:,0]]; f=f[np.bincount(lb)[lb]>600]; u,i=np.unique(f,return_inverse=True); return V[u],i.reshape(-1,3)
def field(V,F,lo,hi,vox,band=.42):
  """模型 → 距离场（外正里负）"""
  import openvdb as vdb; g=vdb.FloatGrid.createLevelSetFromPolygons(V.astype(np.float32)-np.asarray(lo,np.float32),triangles=F.astype(np.uint32),transform=vdb.createLinearTransform(voxelSize=vox),halfWidth=band/vox); N=np.ceil((np.asarray(hi)-lo)/vox).astype(int)+1; a=np.empty(N,np.float32); g.copyToArray(a); return a
def edges(V,F,ang=28.):
  """硬棱：朝外的（磕碰发亮）和朝里的（积灰发暗），各撒一串点，画贴图时量离它多远"""
  n=nz(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])); C=V[F].mean(1); d={}; o=([],[])
  for t in range(len(F)):
    for k in range(3): a,b=int(F[t,k]),int(F[t,(k+1)%3]); d.setdefault((min(a,b),max(a,b)),[]).append(t)
  for (a,b),t in d.items():
    if len(t)==2 and n[t[0]]@n[t[1]]<np.cos(np.radians(ang)): l=V[b]-V[a]; k=max(2,int(np.linalg.norm(l)/.012)); o[int((C[t[1]]-C[t[0]])@n[t[0]]>0)].append(V[a]+l*np.linspace(0,1,k)[:,None])
  return [np.concatenate(x) for x in o]
def corner(V,F,ang=26.):
  """折过 ang 度的地方是硬棱：两边各用各的法线；不到的抹顺（按面积和夹角加权）"""
  e1,e2=V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]; f=np.cross(e1,e2); A=np.linalg.norm(f,axis=1); n=nz(f); w=[[] for _ in V]
  for t in range(len(F)):
    for k in range(3): w[F[t,k]].append(t)
  c=np.cos(np.radians(ang)); C=np.zeros((len(F),3,3))
  for t in range(len(F)):
    for k in range(3): s=np.array(w[F[t,k]]); s=s[n[s]@n[t]>c]; C[t,k]=(n[s]*A[s][:,None]).sum(0)
  b=np.linalg.norm(C,axis=2)<1e-9; C[b]=[0,1,0]; return nz(C)
if __name__=='__main__':
  import sys,pickle,types; f=sys.argv[1]; a=pickle.load(open(f[:-3]+'pkl','rb')); r=types.SimpleNamespace(**{k:a[k] for k in('pl','off','core','cut','seed')}); VH,FH,V,F=_bake(r,a['lo'],a['hi'],0,a['n'],**a['k']); np.savez(f,VH=VH,FH=FH,V=V,F=F)
