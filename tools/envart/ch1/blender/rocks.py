#!/usr/bin/env python3
"""Blender 做的大石头：棱面、断口、裂缝都是真的几何，不靠贴图（放多大都不糊，也不多占显存）。
（崖壁石板试过同样的做法，远看像碎玻璃，仍用原来雕刻烘焙的 slab。）
做法：照旧石头的外形包一个凸多面体（所以和碰撞对得上）→ 沿裂缝劈成几块、各自错开一点 → 每条棱倒两段圆角 → 朝向加权的法线 → 射线算遮蔽。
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
def rough(parts,amp,seed,size):
  """长棱上加点、整体用同一片噪声推歪：棱线不再笔直，相邻的块还对得上"""
  o=Vector((seed*3.7,seed*1.3,-seed*2.1))
  for b in parts:
    for lim,c in((.50,2),(.24,1)): bmesh.ops.subdivide_edges(b,edges=[e for e in b.edges if e.calc_length()>lim*size and (c==2 or e.calc_length()<=.50*size)],cuts=c,use_grid_fill=False)
    for v in b.verts: v.co+=noise.noise_vector(v.co*(2.6/size)+o)*amp*size+noise.noise_vector(v.co*(7./size)+o)*amp*.38*size
    b.normal_update()
  return parts
def finish(parts,bev,ground=None,back=None,far=False,nobev=False,core=None):   # core：缩小一圈的整块石头垫在里面，裂缝看得到底，不会透光
  """倒角、三角化、法线、遮蔽 → 顶点数组。颜色 R=遮蔽×棱边提亮，A=.2（着色器走「几何石头」那条路）"""
  P=[];N=[];C=[];I=[];k=0
  tv=np.concatenate([np.array([v.co[:] for v in b.verts]) for b in parts])
  K=40; g=np.arange(K)+.5; ph=np.arccos(1-g/K); th=np.pi*(1+5**.5)*g; HM=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1); size=np.ptp(np.array(tv),axis=0).max()
  if core is not None: parts=parts+[core]
  for b in parts:
    mid=set()
    if not far and not nobev and b is not core:
      ed=[e for e in b.edges if e.calc_face_angle(0)>.22]; r=bmesh.ops.bevel(b,geom=ed,offset=bev,offset_type='OFFSET',segments=2,profile=.62,affect='EDGES',clamp_overlap=True); nf=set(r['faces']); mid={v for v in b.verts if v.link_faces and all(f in nf for f in v.link_faces)}
    if back is not None: bmesh.ops.delete(b,geom=[f for f in b.faces if f.normal.dot(Vector(back))>.80 and f.calc_center_median().dot(Vector(back))>-.05],context='FACES')
    bmesh.ops.triangulate(b,faces=b.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY'); b.verts.index_update()
    if far:   # 远处粗模：每面自己一份顶点，硬棱
      for f in b.faces:
        for v in f.verts: P.append(v.co[:]); N.append(f.normal[:]); C.append((v.co,f.normal.copy(),2 if b is core else 0)); 
        I.append([k,k+1,k+2]); k+=3
      continue
    for v in b.verts:
      n=Vector((0,0,0)); 
      for f in v.link_faces: n+=f.normal*(f.calc_area()**1.0+1e-7)*(1 if v not in mid else 1)
      n=n.normalized() if n.length>0 else Vector((0,1,0)); P.append(v.co[:]); N.append(n[:]); C.append((v.co.copy(),n.copy(),2 if b is core else 1 if v in mid else 0))
    I+=[[v.index+k for v in f.verts] for f in b.faces]; k+=len(b.verts)
  T=BVHTree.FromPolygons([tuple(q) for q in P],np.array(I).tolist()); ao=[]; raw=[]   # 用倒完角的成品算遮蔽
  for co,n,m in C:
    n_=np.array(n); a=nz(np.cross(n_,[.31,.2,.93])); t=np.cross(n_,a); D=HM[:,:1]*a+HM[:,1:2]*n_+HM[:,2:]*t; o=co+n*.012*size; h=0
    for d in D:
      hit=T.ray_cast(o,Vector(d),size*.45)
      if hit[0] is not None: h+=1-hit[3]/(size*.45)*.55
      elif ground is not None and d[1]<-.05: t_=(o.y-ground)/-d[1]; h+=max(0,1-t_/(size*.30))*.8 if t_>=0 else 1
    a_=1-h/K*1.15; raw.append(1-h/K if m!=2 else 1)
    if ground is not None and co.y<ground: a_=min(a_,.60)
    ao.append(.60 if m==2 else np.clip(a_,.46,1)*(1.0 if m else .88 if nobev else .85)+(.03 if m and a_>.6 else 0))
  I=np.array(I); 
  if not far:   # 埋在缝里、谁也看不见的面不要
    op=np.array(raw); keep=(op[I].max(1)>.07); I=I[keep]; us=np.unique(I); mp=np.full(len(P),-1); mp[us]=np.arange(len(us)); I=mp[I]; P=[P[j] for j in us]; N=[N[j] for j in us]; ao=[ao[j] for j in us]
  c=np.zeros((len(P),4)); c[:,0]=np.clip(ao,.08,1); c[:,3]=.2; return dict(p=np.array(P),n=nz(np.array(N)),u=np.zeros((len(P),2)),c=c,i=I)
def env(V,D,k): return (V@D.T).max(0)*k
def rock(key,seed,nd=15,splits=2,far=False,soft=False):   # soft：路边的小石头，圆润、不劈开
  V=E[key+'_p'].astype(float); r=np.random.default_rng(seed); g=np.arange(nd)+.5; y=np.maximum(-.02,np.linspace(-.12,.80 if not soft else .42,nd)+r.normal(0,.06,nd)); a=np.arange(nd)*2.39996+r.normal(0,.22,nd); q=np.sqrt(np.maximum(0,1-y*y)); D=np.r_[np.stack([np.cos(a)*q,y,np.sin(a)*q],1),nz(np.array([[r.normal(0,.16),1,r.normal(0,.16)],[0,-1.,0]]))]
  H=env(V,D,1)*np.r_[r.uniform(.93,1.02,nd),.80 if soft else .96,1.]; H[-1]+=.30 if soft else .55; bm=poly(D,H,V.mean(0)); ext=np.ptp(V,axis=0); core=poly(D,H-.135*ext.mean(),V.mean(0))
  parts=[bm]
  for s in range(splits):   # 裂缝：斜着劈开，两半错开几厘米
    i=int(np.argmax([b.calc_volume() for b in parts])); b=parts.pop(i); v=np.array([x.co[:] for x in b.verts]); c=v.mean(0)+r.normal(0,.10,3)*ext; n=nz(np.array([r.normal(0,1),r.normal(0,.35) if s==0 else r.normal(1.2,.4),r.normal(0,1)])); two=cut(b,c.tolist(),n.tolist(),.014*ext.mean())
    for j,t in enumerate(two):
      sh=np.array([r.normal(0,.030),r.uniform(-.055,.0),r.normal(0,.030)])*j*ext.mean(); sh=sh-n*(sh@n)   # 只沿着裂面错开，不拉开缝：缝是两边倒角夹出来的浅 V 槽
      bmesh.ops.translate(t,verts=t.verts[:],vec=sh.tolist()); parts.append(t)
  if soft:   # 小石头：棱磨圆（细分曲面 + 折痕），再减到三百来面，还看得出几个大面
    b=shave(rough([bm],.05,seed,ext.mean())[0],r,1,.10*ext.mean()); me=bpy.data.meshes.new('s'); b.to_mesh(me); at=me.attributes.new('crease_edge','FLOAT','EDGE'); [setattr(x,'value',float(c)) for x,c in zip(at.data,r.uniform(.28,.62,len(me.edges)))]
    o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o); m1=o.modifiers.new('a','SUBSURF'); m1.levels=3; m2=o.modifiers.new('b','DECIMATE'); dg=bpy.context.evaluated_depsgraph_get(); n0_=len(o.evaluated_get(dg).to_mesh().loop_triangles) or len(o.evaluated_get(dg).to_mesh().polygons)*2
    m2.ratio=min(1,(330 if not far else 84)/n0_); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); q=bmesh.new(); q.from_mesh(e); bmesh.ops.triangulate(q,faces=q.faces[:]); bpy.data.objects.remove(o); return finish([q],0,ground=0.,far=far,nobev=True)
  parts=[shave(b,r,1 if soft else 2,.085*ext.mean()) for b in parts]; parts=rough(parts,.034,seed,ext.mean()) if not far else parts; return finish(parts,.058*ext.mean(),ground=0.,far=far,core=core)   # 远处粗模：同一套块，只是不倒角，切换时外形不跳
def pack(m):
  p=m['p'].astype('<f4'); n=np.c_[np.clip(m['n']*127,-127,127).round().astype('i1'),np.zeros(len(p),'i1')]; u=(np.clip(m['u'],0,1)*65535).astype('<u2'); c=(np.clip(m['c'],0,1)*255+.5).astype('u1'); i=m['i'].astype('<u2').reshape(-1); return len(p),len(i),p.tobytes()+n.tobytes()+u.tobytes()+c.tobytes()+i.tobytes()
if __name__=='__main__':
  bpy.ops.wm.read_factory_settings(use_empty=True); M={}
  for k,(s,nd,sp) in enumerate([(5,19,1),(12,18,1),(23,19,1),(31,17,1),(44,20,2)]): M[f'big{k}']=rock(str(k),s,nd,sp); M[f'big{k}_f']=rock(str(k),s,nd,sp,True)
  for k,s in((0,107),(1,118),(3,131)): M[f'rock{k}']=rock(str(k),s,12,0,soft=True); M[f'rock{k}_f']=rock(str(k),s,12,0,True,True)
  b=open(S,'rb').read(); n=struct.unpack('<I',b[:4])[0]; H=json.loads(b[4:4+n]); R={k:(nv,ni,b[4+n+o:4+n+o+nv*24+ni*2]) for k,(o,nv,ni) in H.items() if not (k.startswith('rock') and k.endswith('_m'))}
  for k,m in M.items():
    R[k]=pack(m); print(k,len(m['p']),'点',len(m['i']),'面',m['p'].min(0).round(2),m['p'].max(0).round(2),'遮蔽',m['c'][:,0].mean().round(2))
  H={};blob=b''
  for k,(nv,ni,d) in R.items(): H[k]=[len(blob),nv,ni]; blob+=d+b'\0'*(-len(d)%4)
  h=json.dumps(H).encode(); h+=b' '*(-len(h)%4); open(S,'wb').write(struct.pack('<I',len(h))+h+blob)
  Q=dict(E); Q.update({k.replace('big','').replace('rock','s')+'_'+a:M[k][a] for k in M if not k.endswith('_f') for a in 'pn'}); np.savez(OUT+'/rocks.npz',**Q); np.savez('/tmp/rk.npz',**{k+'_'+a:M[k][a] for k in M for a in 'pnci'})
