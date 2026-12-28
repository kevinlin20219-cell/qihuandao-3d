#!/usr/bin/env python3
"""主石 G「劈平」：把主石 D 顶上那条尖棱劈掉，留一个斜斜的平顶和两处崩角。缩小摆在岸边也像石头，不像碎瓷片。
只改模型，贴图借 D 的（图集已经满了）：四周沿用原来的贴图坐标，新劈出来的面贴在 D 背面那块干净的石面上。旧的 rockD 一点没动。
用法：python3 rock_g.py   → 往 hero.wasm 里加 rockG、rockG_f（可以重复跑）"""
import os,sys,numpy as np,bpy,bmesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import heropack; from rock_bl import corner,nz,noise3
F_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/models/hero_v1/hero.wasm')
# 每一刀：面朝哪边、经过哪一点（D 的坐标，米）
CUT=[((.20,1.,.10),(0,.70,0)),((-.70,.70,.10),(-.58,.60,0)),((.10,.62,.78),(-.10,.50,.66)),((.62,.60,-.50),(.52,.50,-.52))]
def make(m,near):
  P=np.asarray(m['p']).astype(float); T=np.asarray(m['i']).reshape(-1,3).astype(int); U=np.asarray(m['u'])/65535.; A=np.asarray(m['c'])[:,0]/255.
  q,g=np.unique(np.round(P,4),axis=0,return_inverse=True); g=g.ravel(); b=bmesh.new(); V=[b.verts.new(p) for p in q]; uv=b.loops.layers.uv.new('u'); ao=b.loops.layers.float.new('a'); tag=b.loops.layers.float.new('t')
  for t in T:
    if len(set(g[t]))<3: continue
    try: f=b.faces.new([V[g[k]] for k in t])
    except ValueError: continue
    for l,k in zip(f.loops,t): l[uv].uv=U[k]; l[ao]=A[k]
  # 借贴图的地方：D 上最大的一整块朝侧面、没长苔、没有石缝的面
  from PIL import Image; I=np.asarray(Image.open(os.path.dirname(F_)+'/hero_rock_c.webp').convert('RGBA')).astype(float)/255; H,W=I.shape[:2]; x0,y0,w,h=BOX; a=I[y0:y0+h,x0:x0+w]; lum=a[...,:3]@[.3,.55,.15]
  import cv2; bad=((a[...,3]>.10)|(np.abs(lum-np.median(lum))>.13)).astype(np.float32); s=SZ; k=cv2.boxFilter(bad,-1,(s,s)); k[:s//2+2]=9; k[-s//2-2:]=9; k[:,:s//2+2]=9; k[:,-s//2-2:]=9; cy,cx=np.unravel_index(k.argmin(),k.shape); near and print('  借的石面',(x0+cx,y0+cy),'不干净的占 %.2f'%k.min())
  a2=I[2048:2514,682:1364,3]; k2=cv2.boxFilter(a2.astype(np.float32),-1,(170,170)); z_=np.full_like(k2,9.); z_[87:-87,87:-87]=np.abs(k2[87:-87,87:-87]-.72); my,mx=np.unravel_index(z_.argmin(),z_.shape); near and print('  平顶借 E 台面的青苔',(682+mx,2048+my),'苔 %.2f'%k2[my,mx])
  for j,(n,o) in enumerate(CUT):
    X0,Y0,Z=(682+mx,2048+my,170) if j==0 else (x0+cx,y0+cy,s)   # 第一刀是平顶：长一片苔，露一点石头；两边的崩角是干净石面
    n=nz(np.array(n,float)); r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=o,plane_no=n,clear_outer=True,dist=1e-4); e=[x for x in b.edges if len(x.link_faces)==1 and all(abs((np.array(v.co)-o)@n)<2e-3 for v in x.verts)]
    if len(e)<3: print('  第',j,'刀没碰到'); continue
    z=bmesh.ops.triangle_fill(b,edges=e,use_beauty=True,normal=n)['geom']; z=[f for f in z if isinstance(f,bmesh.types.BMFace)]; X=nz(np.cross(n,[0,0,1.])); Y=np.cross(n,X); c=np.mean([np.array(v.co) for f in z for v in f.verts],0)
    for f in z:
      f.normal_update()
      if np.array(f.normal)@n<0: f.normal_flip()
      for l in f.loops: d=np.array(l.vert.co)-c; l[uv].uv=((X0+np.clip(d@X*PX,-Z/2,Z/2))/W,(Y0+np.clip(d@Y*PX,-Z/2,Z/2))/H); l[ao]=1.; l[tag]=1.
  bmesh.ops.triangulate(b,faces=b.faces); cap=lambda: [f for f in b.faces if all(l[tag]>.5 for l in f.loops)]
  for _ in range(4 if near else 1):   # 劈出来的面切细一点，再推得高低不平：真石头劈开不会像锯过一样平
    L=list({e for f in cap() for e in f.edges if e.calc_length()>(.27 if near else .5)})
    if not L: break
    bmesh.ops.subdivide_edges(b,edges=L,cuts=1); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3])
  z=list({v for f in cap() for v in f.verts}); p=np.array([v.co[:] for v in z]); d=np.stack([noise3(p,3.6,k) for k in(31,32,33)],1)*.017+np.stack([noise3(p,9.,k) for k in(34,35,36)],1)*.006
  for v,e in zip(z,d*(1 if near else .6)): v.co=v.co+__import__('mathutils').Vector(e)
  b.verts.index_update(); Q=np.array([v.co[:] for v in b.verts]); f=np.array([[l.vert.index for l in x.loops] for x in b.faces]); u=np.array([[l[uv].uv[:] for l in x.loops] for x in b.faces]); a_=np.array([[l[ao] for l in x.loops] for x in b.faces]); b.free()
  N=corner(Q,f,24. if near else 40.); K=np.c_[f.ravel(),np.round(N.reshape(-1,3)*24),np.round(u.reshape(-1,2)*8192)]; _,i,v=np.unique(K,axis=0,return_index=True,return_inverse=True); c=np.zeros((len(i),4)); c[:,0]=a_.ravel()[i]*255; c[:,2]=30 if near else 0
  return dict(p=(Q[f.ravel()[i]]+[0,LIFT,0]).astype('<f4'),n=np.c_[np.round(N.reshape(-1,3)[i]*127),np.zeros(len(i))].astype('i1'),u=np.round(np.clip(u.reshape(-1,2)[i],0,1)*65535).astype('<u2'),c=np.clip(c,0,255).astype('u1'),i=v.reshape(-1,3).astype('<u2'))
BOX=(0,2048,682,466); SZ=96; PX=100.; LIFT=.10   # D 那一格（不含远模那一条）；借的方块多大；一米几个像素；整块抬高一点：顶矮了，照旧布点会埋太深
if __name__=='__main__':
  R=heropack.read(F_); [print(k,len(R['rockD'+x]['i'])) for k,x in(('rockD',''),)]
  for x in('','_f'): R['rockG'+x]=make(R['rockD'+x],not x); m=R['rockG'+x]; print('rockG'+x,len(m['i']),'面',len(m['p']),'点',m['p'].min(0).round(2),m['p'].max(0).round(2))
  heropack.write(F_,R); print(heropack.check(R) or '检查通过',os.path.getsize(F_)//1024,'KB')
