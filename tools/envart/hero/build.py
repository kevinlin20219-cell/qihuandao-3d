#!/usr/bin/env python3
"""把 rocks_def.py 里定义的石头做成游戏能用的东西：雕 → 网格 → 减面 → 展开 → 画进图集 → 写进 hero.wasm。
  python3 build.py            全部重做（每件约半分钟）
  python3 build.py rockA      只重做这几件，图集里别的格子不动
图集 hero_rock_c.webp（颜色）和 hero_rock_n.webp（模型空间法线）每件占一格，格子在 SLOT 里。"""
import sys,os,time,numpy as np,cv2; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sculpt import *; from sculpt import _ao; from paint import *; import rocks_def, heropack
SITE=os.path.join(HERE,'../../../site/models/hero_v1'); W=os.environ.get('HERO_OUT','/home/claude/w_hero'); os.makedirs(W,exist_ok=True); os.makedirs(SITE,exist_ok=True)
AT=(2048,1024)   # 图集 宽 高
# 名字: (图集格子 x y w h, 近模面数, 远模面数, 雕刻格子大小)
SLOT={'rockA':((0,0,1024,1024),2600,300,.022),'wallA':((1024,0,512,1024),2600,320,.045),'wallB':((1536,0,512,1024),2600,320,.045)}
@njit(**J)
def raster(uv,F,w,h):
  I=np.full((h,w),-1,np.int32); B=np.zeros((h,w,3),np.float32)
  for t in range(len(F)):
    a,b,c=uv[F[t,0]],uv[F[t,1]],uv[F[t,2]]; x0=max(0,int(min(a[0],b[0],c[0])-1.5)); x1=min(w-1,int(max(a[0],b[0],c[0])+1.5)); y0=max(0,int(min(a[1],b[1],c[1])-1.5)); y1=min(h-1,int(max(a[1],b[1],c[1])+1.5)); D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(D)<1e-9: continue
    m=1./math.sqrt(abs(D))*.9
    for y in range(y0,y1+1):
      for x in range(x0,x1+1):
        px,py=x+.5,y+.5; v=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/D; q=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/D; u=1-v-q; lo=min(u,v,q)
        if lo>=0 or (lo>-m and I[y,x]<0): I[y,x]=t; B[y,x,0]=u;B[y,x,1]=v;B[y,x,2]=q
  return I,B
def clean(p,f):
  k=np.unique(f); o=np.full(len(p),-1); o[k]=np.arange(len(k)); return p[k],o[f]
def parts(p,f,least):
  """丢掉飘着的碎渣（草皮、裂缝里会冒出一些）"""
  import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; e=np.r_[f[:,[0,1]],f[:,[1,2]]]; _,lb=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(p),len(p))),False); n=np.bincount(lb[f[:,0]]); return clean(p,f[n[lb[f[:,0]]]>least])
def simp(p,f,n):
  import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('r'); me.vertices.add(len(p)); me.vertices.foreach_set('co',p.astype('f4').ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4')); me.update(calc_edges=True)
  o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o); w=o.modifiers.new('w','WELD'); w.merge_threshold=.004; d=o.modifiers.new('d','DECIMATE'); d.ratio=n/len(f); bpy.context.view_layer.update(); e=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); e.calc_loop_triangles(); return parts(np.array([v.co[:] for v in e.vertices]),np.array([x.vertices[:] for x in e.loop_triangles]),6)
def unwrap(p,n,f,w,h,pad):
  import xatlas
  A=xatlas.Atlas(); A.add_mesh(p.astype(np.float32),f.astype(np.uint32),n.astype(np.float32)); co=xatlas.ChartOptions(); co.max_cost=9.; co.normal_deviation_weight=1.; co.max_iterations=4; po=xatlas.PackOptions(); po.padding=pad; po.bruteForce=False; po.rotate_charts=True
  # 找一个刚好放得下的密度
  lo,hi=4.,900.
  for _ in range(11):
    m=(lo*hi)**.5; po.texels_per_unit=m; po.resolution=0; A.generate(co,po)
    if A.width<=w and A.height<=h and A.atlas_count==1: lo=m
    else: hi=m
  po.texels_per_unit=lo; A.generate(co,po); v,i,uv=A[0]; print('  展开：每米',round(lo),'像素，用到',A.width,'×',A.height,'块数',A.chart_count,'利用率',round(A.utilization,2)); return v,i.astype(int),uv*[A.width,A.height]
def one(k):
  t0=time.time(); (X,Y,w,h),nn,nf,vx=SLOT[k]; info=getattr(rocks_def,k).__dict__; g=prep(getattr(rocks_def,k)(vx),info.get('k',1.)); ground=info.get('ground',0.); foot=info.get('foot',0.); sd=info.get('sd',0.)
  from scipy.ndimage import gaussian_filter
  p,f=g.mesh(2,info.get('soft',.085*g.k)); f=f[info['keep'](p[f].mean(1))]; p,f=parts(p,f,400); print(k,'细模',len(f),'面 %.0fs'%(time.time()-t0))
  M={};out=np.zeros((h,w,3),np.float32);on=np.zeros((h,w,3),np.float32);cov=np.zeros((h,w),bool); fh=h//8
  for sfx,n_,box in(('',nn,(0,0,w,h-fh)),('_f',nf,(0,h-fh,w,fh))):
    q,i=simp(p,f,n_); nr=grad(g.b1,g.lo,g.v,q.astype(np.float32),g.v*2); v,i,uv=unwrap(q,nr,i,box[2],box[3],3 if not sfx else 2); q,nr=q[v],nr[v]; uv=uv+[box[0],box[1]]
    I,B=raster(uv.astype(np.float64),i,w,h); m=I>=0; tr=i[I[m]]; b=B[m][...,None]; P0=(q[tr]*b).sum(1); N0=(nr[tr]*b).sum(1); N0/=np.maximum(np.linalg.norm(N0,axis=1,keepdims=True),1e-6); P=P0.astype(np.float32)
    for _ in range(4): P=P-(np.clip(sample(g.d,g.lo,g.v,P),-.12*g.k,.12*g.k)[:,None]*N0).astype(np.float32)*.8
    P=snap(g,P,2,.05); c,n2,ao,mk=shade(g,P,sd,ground,foot=foot,key=info.get('key',(-.55,.35,.6)),tint=info.get('tint',(.88,.84,.76))); out[m]=c;on[m]=n2;cov|=m
    va=_ao(g.b1,g.lo,g.v,q.astype(np.float32),nr,2.6*g.k,48,ground); vc=np.zeros((len(q),4)); vc[:,0]=np.clip(.30+va*1.05,.2,1)*255; U=np.c_[(uv[:,0]+X)/AT[0],(uv[:,1]+Y)/AT[1]]
    M[k+sfx]=dict(p=q.astype('<f4'),n=np.c_[np.round(nr*127),np.zeros(len(q))].astype('i1'),u=np.round(np.clip(U,0,1)*65535).astype('<u2'),c=vc.astype('u1'),i=i.astype('<u2')); print('  ',k+sfx,len(i),'面',len(q),'点',q.min(0).round(2),q.max(0).round(2),'%.0fs'%(time.time()-t0))
  # 边上的空白用最近的颜色填满：缩小的时候不会渗黑边
  from scipy.ndimage import distance_transform_edt as edt; ix=edt(~cov,return_distances=False,return_indices=True); out=out[ix[0],ix[1]]; on=on[ix[0],ix[1]]; C=np.where(out<=.0031308,out*12.92,1.055*np.maximum(out,1e-6)**(1/2.4)-.055); np.savez_compressed(f'{W}/{k}.npz',c=(np.clip(C,0,1)*255+.5).astype(np.uint8),n=(np.clip(on*.5+.5,0,1)*255+.5).astype(np.uint8)); import pickle; pickle.dump(M,open(f'{W}/{k}.pkl','wb')); print('  画完 %.0fs'%(time.time()-t0))
def pack():
  import pickle; C=np.full((AT[1],AT[0],3),110,np.uint8);N=np.full((AT[1],AT[0],3),128,np.uint8);R={}
  for k,((x,y,w,h),*_) in SLOT.items():
    if os.path.exists(f'{W}/{k}.npz'): z=np.load(f'{W}/{k}.npz'); C[y:y+h,x:x+w]=z['c'];N[y:y+h,x:x+w]=z['n']; R.update(pickle.load(open(f'{W}/{k}.pkl','rb')))
  cv2.imwrite(SITE+'/hero_rock_c.webp',C[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite(SITE+'/hero_rock_n.webp',N[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88]); heropack.write(SITE+'/hero.wasm',R); print(heropack.check(R) or '检查通过',{f:os.path.getsize(SITE+'/'+f)//1024 for f in os.listdir(SITE)},'KB')
if __name__=='__main__':
  for k in sys.argv[1:] or SLOT: one(k)
  pack()
