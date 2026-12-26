"""给第四章的建筑和道具烘焙暗部：放进 Blender，用 Cycles 算每个顶点四周被挡住多少，乘进顶点色的 R。墙角、桌底、梁下、铆钉边都会自然暗下去。
结果存 bl/out/ao.npz（按模型名 + 顶点数对上才用），没装 Blender 也能重新打包。"""
import numpy as np, os, sys, hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); FN=HERE+'/out/ao.npz'
ARCH=['dome4','hall4','walls4','floor4','bridge4','deck4']
SOLO='bot4 tab1 tab2 cage4 nurs4 drawer4 rack4 bench4 lib4 can4 barrow4 sacks4 doorL doorR gateS gateX stone4 bpost4 potA potB potC shade4 dial4 gauge4 lant4 wheel4 step4 pipe4 vstU vstD arm4 bed4 wcan4 crate tray4 tray4a lev4 nook4 idoor4 jarl boil4 tank4b pist4a pist4b bulk4 bellyA bellyB spout4 lid4 citrus basket cactA'.split()
key=lambda m:hashlib.md5(np.round(np.asarray(m['p'],np.float32),3).tobytes()).hexdigest()
def bake(ML,names):
  import bpy
  bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=int(os.environ.get('AOS','96')); w=bpy.data.worlds.new('w'); s.world=w; w.light_settings.distance=1.5; s.render.bake.target='VERTEX_COLORS'; mt=bpy.data.materials.new('m'); mt.use_nodes=True; O={}; out={}
  def mk(n,p,f):
    me=bpy.data.meshes.new(n); me.vertices.add(len(p)); me.vertices.foreach_set('co',np.stack([p[:,0],-p[:,2],p[:,1]],1).astype(np.float32).ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3); me.update(calc_edges=True); me.materials.append(mt); o=bpy.data.objects.new(n,me); s.collection.objects.link(o); return o
  FL=[]
  def run(ns,y0):
    obs=[]
    for n in ns:
      m=ML[n]; p=np.asarray(m['p'],float); f=np.asarray(m['i']).reshape(-1,3); nn=np.asarray(m['n']); fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); ar=np.linalg.norm(fn,axis=1); f=f[ar>1e-9].copy(); fn=fn[ar>1e-9]; fl=(fn*nn[f].mean(1)).sum(1)<0; f[fl]=f[fl][:,::-1]; FL.append((n,round(float(fl.mean()),2)))
      k=np.sort(np.round(p[f],3).view([('',float)]*3).reshape(-1,3) if False else np.round(p[f]*1000).astype(np.int64)@np.array([1,100003,10000600009]),axis=1); _,u,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); keep=np.zeros(len(f),bool); keep[u]=True; dup=f[~keep]          # 正反两面重合的只留一面，不然自己挡自己
      o=mk(n,p,f[keep]); a=o.data.color_attributes.new('AO','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=a; o.data.attributes.active_color_index=0 if hasattr(o.data.attributes,'active_color_index') else 0; obs.append((n,o,len(p),dup,f[u][inv.ravel()[~keep]] if len(dup) else dup))
    if y0 is not None: g=np.array([[-90,y0,-90],[90,y0,-90],[90,y0,90],[-90,y0,90]],float); gp=mk('g',g,np.array([[0,2,1],[0,3,2]]))
    for n,o,c,dup,src in obs:
      bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO'); v=np.zeros(c*4,np.float32); o.data.color_attributes['AO'].data.foreach_get('color',v); v=v.reshape(-1,4)[:,0]
      used=np.zeros(c,bool); used[np.asarray([l.vertex_index for l in o.data.loops])]=True
      P=np.asarray(ML[n]['p'])
      if (~used).any():                                                    # 背面那一份抄正面同一位置的
        d={tuple(q):a for q,a in zip(np.round(P[used],3).tolist(),v[used])}; v[~used]=[d.get(tuple(q),1.) for q in np.round(P[~used],3).tolist()]
      out[n]=v
    for o in list(s.collection.objects): bpy.data.objects.remove(o,do_unlink=True)
  arch=[n for n in ARCH if n in names]
  if arch: run([n for n in ARCH if n in ML],-.02); print('烘焙 房子',{n:round(float(out[n].mean()),2) for n in arch},flush=True)
  for n in names:
    if n in ARCH: continue
    y=float(np.asarray(ML[n]['p'])[:,1].min()); run([n],None if n.startswith(('belly','lant','lid','wheel','jarl','pist','bulk','basket','arm','gauge')) else y-.004); print(n,round(float(out[n].mean()),2),end=' ',flush=True)
  print(); print('朝向反了的比例',FL); return out
def apply(ML,k=.80):
  C=dict(np.load(FN)) if os.path.exists(FN) else {}; need=[n for n in ARCH+SOLO if n in ML and (n+'|'+key(ML[n])) not in C]
  if any(n in ARCH for n in need): need=[n for n in ARCH if n in ML]+[n for n in need if n not in ARCH]
  if need:
    try: import bpy
    except ImportError: print('没有 bpy，这些模型没有烘焙暗部：',need); need=[]
  if need:
    B=bake(ML,need); C={q:v for q,v in C.items() if q.split('|')[0] not in need}; C.update({n+'|'+key(ML[n]):np.round(v*255).clip(0,255).astype(np.uint8) for n,v in B.items()}); np.savez_compressed(FN,**C)
  for n in ARCH+SOLO:                                                       # 竖面挨着地本来就只见半边天（0.5），所以 0.57 以上都算亮；插在别的零件里的顶点（接近 0）不当真，免得整根杆子发黑
    if n in('dome4','hall4') or n not in ML or n+'|'+key(ML[n]) not in C: continue
    a=C[n+'|'+key(ML[n])].astype(np.float32)/255; a=np.where(a<.07,.38,a); a=np.clip(a*1.75,0,1)**1.1; c=np.array(ML[n]['c'],float); m=np.asarray(ML[n]['c'])[:,3]<.5
    if n in('deck4','bridge4'): m=m&(np.asarray(ML[n]['n'])[:,1]<.7)    # 木板面本身不压暗，只压侧面、梁、柱
    if n=='floor4': m=m&~((np.asarray(ML[n]['p'])[:,0]>14.1)&(np.asarray(ML[n]['n'])[:,1]>.7))   # 种子库的木板面也一样：板子挨着板子，板边会被算成挡死
    if n=='walls4': u=np.asarray(ML[n]['u']); m=(u[:,0]>.875)&(u[:,1]>.5)&(u[:,1]<.75)   # 围墙只管砖和石头，细铁条不管
    c[m,0]=c[m,0]*(1-k+k*a[m]); ML[n]['c']=c
