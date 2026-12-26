#!/usr/bin/env python3
"""Blender 做的大石头：棱面、断口、裂缝都是真的几何，不靠贴图（放多大都不糊，也不多占显存）。
（崖壁石板试过同样的做法，远看像碎玻璃，仍用原来雕刻烘焙的 slab。）
做法：照旧石头的外形包一个凸多面体（所以和碰撞对得上）→ 沿裂缝劈成几块、磕掉几个角 → 体素重建成一整块（没有拼缝、不会漏光）→ 磨圆棱线 → 表面轻轻起伏、崩几处口子 → 减面，法线从细模上取 → 射线算遮蔽。
结果替换 site/models/ch1_env/common.wasm 里的 rock0/1/3（路边小石头），再加上 big0–4（一米二以上的大石头），都带远处粗模，同时更新 $OUT/rocks.npz。改完要重跑 veg1.py（挂藤要贴着石头）和 bake.py。"""
import bpy, bmesh, numpy as np, os, json, struct, sys
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from scipy.spatial import HalfspaceIntersection, ConvexHull
HERE=os.path.dirname(os.path.abspath(__file__)); S=HERE+'/../../../../site/models/ch1_env/common.wasm'; OUT=os.environ.get('OUT','/home/claude/w_ch1'); E=np.load(HERE+'/rock_env.npz'); nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def poly(D,H,c):
  """一堆平面围出来的凸多面体 → bmesh"""
  hs=HalfspaceIntersection(np.c_[D,-H],c); q=np.unique(hs.intersections.round(4),axis=0); bm=bmesh.new(); [bm.verts.new(v) for v in q]; bmesh.ops.convex_hull(bm,input=bm.verts[:]); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.03); bmesh.ops.dissolve_limit(bm,angle_limit=.09,verts=bm.verts[:],edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return bm
def cut(bm,co,no,ov=0.):   # ov：两半各多留一点、互相压住，缝里不会透光
  """一刀劈成两块（各自封口）"""
  R=[]
  for s in(1,-1):
    b=bm.copy(); bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=[c+s*x*ov for c,x in zip(co,no)],plane_no=[s*x for x in no],clear_outer=True); q=np.array([v.co[:] for v in b.verts]); b.free()
    if len(q)<4 or np.linalg.matrix_rank(q-q.mean(0),tol=.02)<3: continue
    b=bmesh.new(); [b.verts.new(v) for v in np.unique(q.round(4),axis=0)]; o=bmesh.ops.convex_hull(b,input=b.verts[:]); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS'); bmesh.ops.dissolve_limit(b,angle_limit=.06,verts=b.verts[:],edges=b.edges[:]); bmesh.ops.recalc_face_normals(b,faces=b.faces[:])   # 切完重新包一遍凸壳：封口不会漏
    if len(b.faces)>3: R.append(b)
  return R
def shave(bm,r,n,amt):
  """磕掉几个角：挑最外面的顶点斜削一刀"""
  for _ in range(n):
    v=np.array([x.co[:] for x in bm.verts]); c=v.mean(0); w=np.linalg.norm(v-c,axis=1); i=r.choice(len(v),p=w**2/(w**2).sum()); d=nz(v[i]-c+r.normal(0,.12,3)*w[i]); h=(v@d).max()-amt*r.uniform(.5,1.2); q=cut(bm,(d*h).tolist(),d.tolist()); 
    if q: bm=q[0]
  return bm
def env(V,D,k): return (V@D.T).max(0)*k
def solid(parts,vox,it,size,seed,amp,far_tris,tris):
  """几块石头并成一整块：体素重建 → 磨圆 → 起伏和崩口 → 减面；法线取自细模，棱线是圆的、没有接缝"""
  P=[];F=[];k=0
  for b in parts: b.verts.index_update(); P+=[v.co[:] for v in b.verts]; F+=[[v.index+k for v in f.verts] for f in b.faces]; k=len(P)
  me=bpy.data.meshes.new('r'); me.from_pydata(P,[],F); me.update(); o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o)
  m=o.modifiers.new('v','REMESH'); m.mode='VOXEL'; m.voxel_size=vox*size; m.adaptivity=0; q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=it
  def ev(): bpy.context.view_layer.update(); return bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  hi=ev(); n=len(hi.vertices); V=np.empty(n*3,'f4'); N=np.empty(n*3,'f4'); hi.vertices.foreach_get('co',V); hi.vertex_normals.foreach_get('vector',N); V=V.reshape(-1,3).astype(float); N=N.reshape(-1,3); off=Vector((seed*1.7,-seed*.9,seed*2.3)); d=np.empty(n)
  for i in range(n):
    c=Vector(V[i]/size); a_=noise.noise(c*3.1+off)*.45+noise.noise(c*7.3+off)*.22; r_=noise.noise(c*2.3-off)+.35*noise.noise(c*6.1-off); d[i]=a_*amp-max(0.,min(1.,(r_-.30)/.10))*.030   # 大面轻轻起伏；几处浅浅的崩口，口沿是清楚的
  V=V+N*(d*size)[:,None]; V=V+np.array([noise.noise_vector(Vector(v/size)*1.5+off)*.055+noise.noise_vector(Vector(v/size)*4.2-off)*.018 for v in V])*size*np.clip((V[:,1:2]+.2)/.4,0,1)   # 整体推歪一点：裂缝和棱线不是笔直的
  hi.vertices.foreach_set('co',V.astype('f4').ravel()); hi.update(); o.modifiers.clear(); o.data=hi; q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=1; h2=ev(); n=len(h2.vertices); V=np.empty(n*3,'f4'); N=np.empty(n*3,'f4'); h2.vertices.foreach_get('co',V); h2.vertex_normals.foreach_get('vector',N); V=V.reshape(-1,3); N=N.reshape(-1,3)
  from scipy.spatial import cKDTree
  T=cKDTree(V); R=[]; o.modifiers.clear(); o.data=h2; de=o.modifiers.new('d','DECIMATE'); h2.calc_loop_triangles(); nt=len(h2.loop_triangles)
  for t in(tris,far_tris):
    de.ratio=min(1,t/nt); e=ev(); e.calc_loop_triangles(); p=np.array([v.co[:] for v in e.vertices]); I=np.array([x.vertices[:] for x in e.loop_triangles]); w,j=T.query(p,k=4); nn=nz((N[j]*(1/(w+.004*size))[...,None]).sum(1)); R.append((p,nn,I))
  bpy.data.objects.remove(o); return R
def bake_ao(p,n,I,ground,lo=.56):
  T=BVHTree.FromPolygons([tuple(q) for q in p],I.tolist()); size=np.ptp(p,axis=0).max(); K=64; g=np.arange(K)+.5; ph=np.arccos(1-g/K); th=np.pi*(1+5**.5)*g; HM=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1); ao=[]
  for co,n_ in zip(p,n):
    a=nz(np.cross(n_,[.31,.2,.93])); t=np.cross(n_,a); D=HM[:,:1]*a+HM[:,1:2]*n_+HM[:,2:]*t; o=Vector(co+n_*.016*size); h=0
    for d in D:
      hit=T.ray_cast(o,Vector(d),size*.45)
      if hit[0] is not None: h+=1-hit[3]/(size*.45)*.55
      elif d[1]<-.05: t_=(o.y-ground)/-d[1]; h+=max(0,1-t_/(size*.30))*.8 if t_>=0 else 1
    a_=1-h/K*1.15; a_=min(a_,.60) if co[1]<ground else a_; ao.append(np.clip(a_,lo,1)*.90)
  c=np.zeros((len(p),4)); c[:,0]=np.clip(ao,.08,1); c[:,3]=.2; return dict(p=p,n=n,u=np.zeros((len(p),2)),c=c,i=I)
def rock(key,seed,nd=15,splits=2,soft=False,tris=1500,far_tris=190,dp=.052):   # soft：路边的小石头，更圆、不劈开
  V=E[key+'_p'].astype(float); r=np.random.default_rng(seed); g=np.arange(nd)+.5; y=np.maximum(-.02,np.linspace(-.12,.80 if not soft else .72,nd)+r.normal(0,.06,nd)); a=np.arange(nd)*2.39996+r.normal(0,.22,nd); q=np.sqrt(np.maximum(0,1-y*y)); D=np.r_[np.stack([np.cos(a)*q,y,np.sin(a)*q],1),nz(np.array([[r.normal(0,.16),1,r.normal(0,.16)],[0,-1.,0]]))]
  H=env(V,D,1)*np.r_[r.uniform(.93,1.02,nd),.90 if soft else .96,1.]; H[-1]+=.30 if soft else .55; bm=poly(D,H,V.mean(0)); ext=np.ptp(V,axis=0); S_=ext.mean(); core=poly(D,H-dp*S_,V.mean(0))
  parts=[bm]
  for s_ in range(splits):   # 裂缝：斜着劈开，两半之间留一道窄沟，沟底是里面那块整石头
    i=int(np.argmax([b.calc_volume() for b in parts])); b=parts.pop(i); v=np.array([x.co[:] for x in b.verts]); c=v.mean(0)+r.normal(0,.10,3)*ext; n=nz(np.array([r.normal(0,1),r.normal(0,.35) if s_==0 else r.normal(1.2,.4),r.normal(0,1)])); two=cut(b,c.tolist(),n.tolist(),-.021*S_)
    for j,t in enumerate(two):
      sh=np.array([r.normal(0,.030),r.uniform(-.055,.0),r.normal(0,.030)])*j*S_; sh=sh-n*(sh@n); bmesh.ops.translate(t,verts=t.verts[:],vec=sh.tolist()); parts.append(t)
  parts=[shave(b,r,1 if soft else 6,(.10 if soft else .062)*S_) for b in parts]
  R=solid(parts+([core] if splits else []),.019 if not soft else .030,3 if not soft else 9,S_,seed,.022 if not soft else .030,far_tris,tris); return [bake_ao(*x,0.) for x in R]
def pack(m):
  p=m['p'].astype('<f4'); n=np.c_[np.clip(m['n']*127,-127,127).round().astype('i1'),np.zeros(len(p),'i1')]; u=(np.clip(m['u'],0,1)*65535).astype('<u2'); c=(np.clip(m['c'],0,1)*255+.5).astype('u1'); i=m['i'].astype('<u2').reshape(-1); return len(p),len(i),p.tobytes()+n.tobytes()+u.tobytes()+c.tobytes()+i.tobytes()
if __name__=='__main__':
  bpy.ops.wm.read_factory_settings(use_empty=True); M={}
  for k,(s,nd,sp) in enumerate([(5,19,1),(12,18,1),(23,19,1),(31,17,1),(44,20,2)]): M[f'big{k}'],M[f'big{k}_f']=rock(str(k),s,nd,sp,dp=.085 if k==0 else .060)   # 门边那块主石的裂缝深一点，别的只留浅沟
  for k,s in((0,107),(1,118),(3,131)): M[f'rock{k}'],M[f'rock{k}_f']=rock(str(k),s,12,0,True,330,84)
  b=open(S,'rb').read(); n=struct.unpack('<I',b[:4])[0]; H=json.loads(b[4:4+n]); R={k:(nv,ni,b[4+n+o:4+n+o+nv*24+ni*2]) for k,(o,nv,ni) in H.items() if not (k.startswith('rock') and k.endswith('_m'))}
  for k,m in M.items():
    R[k]=pack(m); print(k,len(m['p']),'点',len(m['i']),'面',m['p'].min(0).round(2),m['p'].max(0).round(2),'遮蔽',m['c'][:,0].mean().round(2))
  H={};blob=b''
  for k,(nv,ni,d) in R.items(): H[k]=[len(blob),nv,ni]; blob+=d+b'\0'*(-len(d)%4)
  h=json.dumps(H).encode(); h+=b' '*(-len(h)%4); open(S,'wb').write(struct.pack('<I',len(h))+h+blob)
  Q=dict(E); Q.update({k.replace('big','').replace('rock','s')+'_'+a:M[k][a] for k in M if not k.endswith('_f') for a in 'pn'}); np.savez(OUT+'/rocks.npz',**Q); np.savez('/tmp/rk.npz',**{k+'_'+a:M[k][a] for k in M for a in 'pnci'})
