#!/usr/bin/env python3
"""第二章峭壁：整面墙雕成一块，再减面、展 UV，把法线和明暗烘到一张图。先跑 ch2/terrain.py。
输出：cliff.bin（每段：低模 位置/法线/UV/顶点色）、cliffn.png（RGB=世界法线，A=画好的明暗）、cliff_top.npz（给 bake.py 摆草木、压低地形用）。形状在 cliff.c。"""
import numpy as np, cv2, os, ctypes, subprocess, struct, json, time, sys
import xatlas, fast_simplification
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter as gf, label, map_coordinates
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w'); QUICK='quick' in sys.argv
subprocess.check_call(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o /tmp/cliff.so {D}/cliff.c -lm',shell=True); L=ctypes.CDLL('/tmp/cliff.so')
f32=lambda a:np.ascontiguousarray(a,np.float32); pt=lambda a:a.ctypes.data_as(ctypes.c_void_p); fl=ctypes.c_float; nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
T=np.load(OUT+'/terrain.npz'); H=f32(T['H']); N=H.shape[0]; X0,Z0,S=-100.,-104.,224.; C=S/N; XX,ZZ=np.meshgrid(X0+(np.arange(N)+.5)*C,Z0+(np.arange(N)+.5)*C)
RP=[(-3.2,6),(0,11),(0,26),(6,33),(12,37),(22,42),(27,45),(30.4,45.4)]
def segd(ax,az,bx,bz): t=np.clip(((XX-ax)*(bx-ax)+(ZZ-az)*(bz-az))/((bx-ax)**2+(bz-az)**2),0,1); return np.hypot(XX-ax-t*(bx-ax),ZZ-az-t*(bz-az))
rd=np.min([segd(*a,*b) for a,b in zip(RP[:-1],RP[1:])],axis=0)
box=lambda x0,x1,z0,z1,f:np.clip(np.minimum(np.minimum(XX-x0,x1-XX),np.minimum(ZZ-z0,z1-ZZ))/f,0,1)
from scipy.ndimage import distance_transform_edt as edt
_ok=(T['sd']>-.38)|(H>.3); _ok&=~((np.abs(XX-2.55)<2.35-.25*np.clip(-57.6-ZZ,0,4))&(ZZ>-58.35)&(ZZ<-50))   # 瀑布的水道留空
WM=f32(gf(np.where(_ok,-edt(_ok),edt(~_ok))*C,1.2))
_wd=edt(~((np.hypot(*np.gradient(gf(H,4),C))>1.0)&(gf(H,4)>.4)&(ZZ<-44)))*C   # 离瀑布那圈陡壁多远
# 每面墙：范围、网格、雕刻参数、不能占的地方（镜头和航线）、面数
lane=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,2.55,-1.) for a,b in zip(RP[2:-1],RP[3:]) for t in np.linspace(0,1,7)]
WALLS=[
 dict(n='north',b=(12.2,-1.5,24.5,36.5,9.6,39.5),h=.075,par=[6.0,1.35,2.35,.42,1.25,.075,.12,3,.12,.04,1.15,.06,.7,.40,7],ex=[(13.6,31.5,1.7,.6)],tri=5600,mask=lambda:box(12.6,30.5,24.8,39.2,2.6)),
 dict(n='south',b=(-8.5,-1.5,30.5,24.5,9.4,51.5),h=.075,par=[6.0,1.35,2.35,.42,1.25,.075,.12,3,.12,.04,1.15,.06,.7,.40,7],ex=[(3.6,36.6,.8,.2)],tri=8200,mask=lambda:box(-8.2,24.2,30.8,51.2,2.2)),
 dict(n='falls',b=(-42.,-1.5,-66.,46.,12.5,-44.),h=.10,par=[6.5,1.5,2.9,.5,1.75,.09,.20,8,.55,.05,1.35,.06,1.5,.55,3],ex=[(x_,z_,1.0,6.6) for x_ in(1.1,2.6,4.1) for z_ in(-59.,-60.4,-61.8,-63.4)]+[(-6.,-51.4,2.0,6.9)],tri=9500,mask=lambda:box(-41.5,45.5,-65.5,-44.4,2.5)*np.clip((3.6-_wd)/1.2,0,1)),
]
BM=f32(np.where(H>-.3,gf(H,2.2),H)-ss(.9,.0,H)*1.6)
def build(w):
  t0=time.time(); x0,y0,z0,x1,y1,z1=w['b']; h=w['h']*(1.6 if QUICK else 1); m=w['mask'](); Hm=gf(H,3).astype(np.float32); Hm=np.where(m<1,Hm-(1-m)**1.5*3.2,Hm); Hm=np.where((T['sd']<-.3)&(H<-.3),np.minimum(Hm,-1.2),Hm); Hm=f32(Hm-ss(.95,.35,gf(H,4))*(1-ss(.5,1.1,np.hypot(*np.gradient(gf(H,5),C))))*1.6)   # 水里和矮滩不起岩，留给滩地和散石   # 边上往地里沉，和草坡接上
  par=f32(w['par']); ex=f32(np.array(lane+list(w['ex']))); wm=f32(np.maximum(WM,np.where(m<.42,(.30-m)*2.2,-9))); w['WM']=wm; w['keep']=(Hm,par,ex); L.setup(pt(Hm),pt(wm),pt(BM),N,fl(X0),fl(Z0),fl(C),pt(par),pt(ex),len(ex))
  L.region(fl(x0),fl(x1),fl(z0),fl(z1)); nx,ny,nz_=[int((b-a)/h)+1 for a,b in((x0,x1),(y0,y1),(z0,z1))]; F=np.zeros((nx,ny,nz_),np.float32); L.grid(fl(x0),fl(y0),fl(z0),fl(h),nx,ny,nz_,pt(F)); print(w['n'],F.shape,'网格',round(time.time()-t0,1),'s',flush=True)
  # 悬空的碎块去掉
  lb,k=label(F<0); cnt=np.bincount(lb.ravel()); cnt[0]=0; F[(F<0)&(lb!=cnt.argmax())]=.05; w['F']=F; w['h_']=h
  inside=F<0; top=np.where(inside.any(1),y0+(ny-1-np.argmax(inside[:,::-1],1))*h,-9).astype(np.float32)   # 每一列最高的石面 (x,z)
  G=gf(F,.7); G[[0,-1]]=1; G[:,[-1]]=1; G[:,:,[0,-1]]=1; v,f,_,_=marching_cubes(G,0.,spacing=(h,)*3); v=v+[x0,y0,z0]; a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; cen=(a+b+c)/3
  # 埋在草坡下面、朝下埋死、围墙边上、深水里的面不要
  hv=map_coordinates(H,[(cen[:,2]-Z0)/C-.5,(cen[:,0]-X0)/C-.5],order=1); mk=map_coordinates(m,[(cen[:,2]-Z0)/C-.5,(cen[:,0]-X0)/C-.5],order=1); tp=map_coordinates(top,[(cen[:,0]-x0)/h,(cen[:,2]-z0)/h],order=0,mode='nearest')
  keep=(cen[:,1]>np.where(mk<.98,hv-np.where(mk>.2,1.5,.35),-9))&(cen[:,1]>-1.0)&~((cen[:,1]<-.24)&(np.abs(nz(np.cross(b-a,c-a))[:,1])>.55))&(mk>.02); f=f[keep]; print('  高模',len(f),flush=True)
  from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
  k,lab=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(len(v),)*2),directed=False); cn=np.bincount(lab[f[:,0]],minlength=k); f=f[cn[lab[f[:,0]]]>900/(h/.075)**2]
  u,ix=np.unique(f,return_inverse=True); v2,f2=v[u].astype(np.float32),ix.reshape(-1,3).astype(np.int32)
  for ag in(3,4,5,6,7,8): v2,f2=fast_simplification.simplify(v2,f2,target_count=w['tri'],agg=ag) if len(f2)>w['tri']*1.04 else (v2,f2)
  print('  低模',len(f2),round(time.time()-t0,1),'s',flush=True); top=np.full(top.shape,-9,np.float32)   # 按最后留下来的面重新算每一处的石面高度：别处据此压低、删掉地形，差一点就会漏出洞
  for tr in v2[f2]:
    q=(tr[:,[0,2]]-[x0,z0])/h; (ax,az),(bx,bz),(cx,cz)=q; dn=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz)
    if abs(dn)<1e-4: continue
    i0,j0=np.maximum(np.ceil(q.min(0)).astype(int),0); i1,j1=np.minimum(np.floor(q.max(0)).astype(int),np.array(top.shape)-1)
    if i1<i0 or j1<j0: continue
    I,J=np.mgrid[i0:i1+1,j0:j1+1]; l0=((bz-cz)*(I-cx)+(cx-bx)*(J-cz))/dn; l1=((cz-az)*(I-cx)+(ax-cx)*(J-cz))/dn; l2=1-l0-l1; k=(l0>=0)&(l1>=0)&(l2>=0); Y=l0*tr[0,1]+l1*tr[1,1]+l2*tr[2,1]; s_=top[i0:i1+1,j0:j1+1]; s_[k]=np.maximum(s_[k],Y[k])
  k_=lambda y:(F[:,int((y-y0)/h)]<0); w['low']=(k_(.05)&k_(.35)&k_(.7)).astype(np.float32); w['top']=top; return v2,f2   # low：从地面起就是实心的，底下的地形才能删
def shade(w,p,n0):
  """贴图上每个点：投到雕刻面上，取法线、遮蔽、棱边、裂缝、层色"""
  Hm,par,ex=w['keep']; L.setup(pt(Hm),pt(w['WM']),pt(BM),N,fl(X0),fl(Z0),fl(C),pt(par),pt(ex),len(ex)); m=len(p)
  def sd(q,full): o=np.zeros((len(q),4),np.float32); q=f32(q); L.sdf(pt(q),len(q),full,pt(o)); return o
  def grad(q,h,full): k=np.array([[1,-1,-1],[-1,-1,1],[-1,1,-1],[1,1,1]],np.float32); return nz(sum(k[i]*sd(q+k[i]*h,full)[:,:1] for i in range(4)))
  x0,y0,z0=w['b'][:3]; F=w['F']; L.region(fl(w['b'][0]),fl(w['b'][3]),fl(w['b'][2]),fl(w['b'][5])); L.useGrid(pt(F),*F.shape,fl(x0),fl(y0),fl(z0),fl(w['h_']))
  def gsa(q): q=f32(q); o=np.zeros(len(q),np.float32); L.gsamp(pt(q),len(q),pt(o)); return o
  K=np.array([[1,-1,-1],[-1,-1,1],[-1,1,-1],[1,1,1]],np.float32); ggr=lambda q,h: nz(sum(k*gsa(q+k*h)[:,None] for k in K)); six=np.concatenate([np.eye(3),-np.eye(3)]).astype(np.float32)
  As=np.zeros(m,np.float32); L.ao(pt(f32(p+n0*.07)),pt(f32(n0)),m,pt(As)); p=p.copy()   # As：最后看得见的那层表面上的遮蔽
  for q in range(4): d=np.clip(sd(p,1)[:,0],-.10,.10); p=p-(n0 if q<1 else nz(.5*n0+.5*ggr(p,.06)))*d[:,None]*.85
  nf=grad(p,.012,1); nb=ggr(p,.10); o=sd(p,1); bad=(nf*n0).sum(-1)<.05; nf[bad]=n0[bad]; A=np.zeros(m,np.float32); L.ao(pt(f32(p)),pt(f32(nz(nf*.35+nb*.65))),m,pt(A))
  ow=ss(.03,.085,np.abs(o[:,0])).astype(np.float32); A=np.minimum(A,As+.20); A=A*(1-ow)+As*ow; o[:,1]*=1-ow; o[:,2]=o[:,2]*(1-ow)+.5*ow; nf=nz(nf*(1-ow[:,None])+n0*ow[:,None]); nb=nz(nb*(1-ow[:,None])+n0*ow[:,None])   # 低模把小坑抹平的地方贴不到雕刻面上：明暗用看得见的那层表面算，不留黑块也不留亮斑
  g0=gsa(p); cur=np.mean([gsa(p+dv*.11) for dv in six],0)-g0; cur2=np.mean([sd(p+dv*.03,1)[:,0] for dv in six],0)-o[:,0]
  cur*=1-ow; cur2*=1-ow
  # 草从台面往下挂：离上沿多近（沿立面往上、往里探，第一次探到空气的高度），挂多长随噪声变
  nh=nz(nb*[1,0,1]); hb=np.full(m,9.,np.float32)
  for u in(1.5,1.15,.85,.62,.46,.36,.27,.19,.12,.06): hb=np.where(gsa(p+np.array([0,u,0],np.float32)-nh*.13)>.02,u,hb)
  vn2=lambda f,s: map_coordinates(np.random.default_rng(s).random((64,64)),[(p[:,0]*nh[:,2]-p[:,2]*nh[:,0])*f%64,(p[:,1]*.3*f+(p[:,0]+p[:,2])*.07)%64],order=1,mode='grid-wrap')
  ln=.03+.40*np.clip(vn2(1.1,1)*1.5-.45,0,1)*(.5+vn2(5.,2)); flat=ss(.60,.86,nb[:,1]*.75+nf[:,1]*.25); moss=np.maximum(flat,(1-ss(ln*.75,ln*1.15+.01,hb))*ss(-.1,.25,nb[:,1]+.2))
  col=vn2(2.6,5); drip=ss(1.5,.15,hb)*ss(.50,.74,col*.75+vn2(7.,6)*.25)*ss(.55,.2,np.abs(nb[:,1]))
  moss=np.clip(moss*(.86+.42*vn2(3.1,7)),0,1)
  return p,nf,nb,A,cur,cur2,o,moss,drip
if __name__=='__main__':
  TEX=2048; pack=xatlas.Atlas(); ms=[]
  for w in WALLS:
    v,f=build(w); a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; fn=np.cross(b-a,c-a); Hm,par,ex=w['keep']; e=np.zeros((len(f),4),np.float32); q=f32((a+b+c)/3+nz(fn)*.08); L.sdf(pt(q),len(q),0,pt(e)); q2=f32((a+b+c)/3-nz(fn)*.08); e2=np.zeros_like(e); L.sdf(pt(q2),len(q2),0,pt(e2))
    if (e[:,0]>e2[:,0]).mean()<.5: f=f[:,::-1].copy(); fn=-fn
    vn=np.zeros_like(v); np.add.at(vn,f.reshape(-1),np.repeat(fn,3,0)); w['m']=(v,f,nz(vn).astype(np.float32),nz(fn)); w['top_f']=nz(fn)[:,1]>.80
    for sel,k in((~w['top_f'],1.),(w['top_f'],.42)): u,j=np.unique(f[sel],return_inverse=True); w.setdefault('sub',[]).append(u); pack.add_mesh((v[u]*k).astype(np.float32),j.reshape(-1,3).astype(np.uint32),w['m'][2][u])   # 朝上的面长草，看不出细节：贴图只给四成
  t=time.time(); co=xatlas.ChartOptions(); co.max_cost=3.; co.normal_deviation_weight=2.; co.max_iterations=1; po=xatlas.PackOptions(); po.resolution=TEX; po.padding=5; po.bilinear=True; po.create_image=False
  area=[(np.linalg.norm(np.cross(w['m'][0][w['m'][1][:,1]]-w['m'][0][w['m'][1][:,0]],w['m'][0][w['m'][1][:,2]]-w['m'][0][w['m'][1][:,0]]),axis=1)*np.where(w['top_f'],.18,1)).sum()/2 for w in WALLS]; po.texels_per_unit=float(np.sqrt(TEX*TEX*.60/sum(area)))
  while True:
    pack.generate(co,po); print('图集',pack.width,pack.height,'页',pack.atlas_count,'每米像素',round(po.texels_per_unit,1),'面积',[round(a) for a in area],round(time.time()-t,1),'s',flush=True)
    if pack.atlas_count==1 and pack.width<=TEX and pack.height<=TEX: break
    po.texels_per_unit*=.96
  R=1024 if QUICK else TEX; im=np.zeros((R,R,4),np.float32); msk=np.zeros((R,R),bool); hd=[]; blob=b''
  for wi,w in enumerate(WALLS):
    v,f,vn,fn=w['m']; vm=[];ix=[];uv=[];k0=0
    for q in(0,1): a_,b_,c_=pack[wi*2+q]; vm.append(w['sub'][q][a_]); ix.append(b_.astype(np.int64)+k0); uv.append(c_); k0+=len(a_)
    vm,ix,uv=np.concatenate(vm),np.concatenate(ix),np.concatenate(uv); uv=uv*np.array([pack.width,pack.height])/TEX; Pv,Nv=v[vm],vn[vm]; U=uv*R; pos=np.zeros((R,R,3),np.float32); nn=np.zeros((R,R,3),np.float32); mk=np.zeros((R,R),bool)
    for t_ in ix:
      q=U[t_]; x0,y0=np.floor(q.min(0)).astype(int)-1; x1,y1=np.ceil(q.max(0)).astype(int)+2; x0,y0=max(0,x0),max(0,y0); x1,y1=min(R,x1),min(R,y1); (ax,ay),(bx,by),(cx,cy)=q; dn=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
      if abs(dn)<1e-7 or x1<=x0 or y1<=y0: continue
      yy,xx=np.mgrid[y0:y1,x0:x1]; X=xx+.5; Y=yy+.5; l0=((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/dn; l1=((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/dn; l2=1-l0-l1; e=.9/np.sqrt(abs(dn)); s_=mk[y0:y1,x0:x1]; ins=(l0>=-1e-4)&(l1>=-1e-4)&(l2>=-1e-4); k=(l0>-e)&(l1>-e)&(l2>-e)&(~s_|ins); W=np.clip(np.stack([l0,l1,l2],-1)[k],0,None); W/=W.sum(-1,keepdims=True); pos[y0:y1,x0:x1][k]=W@Pv[t_]; nn[y0:y1,x0:x1][k]=nz(W@Nv[t_]); s_|=k
    t=time.time(); p,nf,nb,A,cur,cur2,o,moss,drip=shade(w,pos[mk],nn[mk]); print(w['n'],'烘焙',len(p),round(time.time()-t,1),'s',flush=True)
    crack,tone,warm=o[:,1],o[:,2],o[:,3]; r=np.random.default_rng(1)
    A=np.clip(A,0,1); ed=np.clip(cur*26,0,1)**.75*.6+np.clip(cur2*48,0,1)*.4; cav=np.clip(-cur*22,0,1)*.6+np.clip(-cur2*40,0,1)*.4; up=nf[:,1]
    G=(1-.64*ss(.06,.88,A)); val=.60*G+.21*ed*ss(.75,.25,A)-.12*cav-.10*crack+.15*(tone-.5)+.07*np.clip(up,-.6,.8)-.15*drip   # 0.5 左右是干净的石面
    im[mk,:3]=np.stack([nf[:,0]*.5+.5,nf[:,2]*.5+.5,moss],1); im[mk,3]=np.clip(val+.03,.06,1); msk|=mk
    # 顶点色：R 层的冷暖 G 草（顶面） B 离水面高度 A 大块明暗
    vo=np.zeros((len(Pv),4),np.float32); pv=f32(Pv-Nv*.10); L.sdf(pt(pv),len(pv),1,pt(vo)); w['out']=(Pv,Nv,uv,np.stack([vo[:,3],np.clip(vo[:,2],0,1),np.zeros(len(Pv)),np.zeros(len(Pv))],1),ix)
  _i=edt(~msk,return_distances=False,return_indices=True); im=im[_i[0],_i[1]]   # 空隙填最近一块自己的颜色，拼缝处不再冒白点
  im[im.sum(-1)==0]=(.5,.8,.5,.6); a=(np.clip(im,0,1)*255+.5).astype(np.uint8); cv2.imwrite(OUT+'/cliffn.png',a[...,[2,1,0,3]]); cv2.imwrite(OUT+'/cliff_prev.jpg',np.hstack([cv2.resize(a[...,[2,1,0]],(1000,1000),interpolation=cv2.INTER_AREA),cv2.resize(np.repeat(a[...,3:],3,2),(1000,1000),interpolation=cv2.INTER_AREA)]))
  # 按 12 米格分段，方便只画看得见的
  hd=[];B=b''
  for w in WALLS:
    P,Nn,uv,c,ix=w['out']; cen=P[ix].mean(1); cs=13. if w['n']!='falls' else 22.; key=np.floor(cen[:,0]/cs).astype(int)*100+np.floor(cen[:,2]/cs).astype(int)*(w['n']!='falls')
    for k in np.unique(key):
      t=ix[key==k]; u,j=np.unique(t,return_inverse=True); j=j.reshape(-1).astype(np.uint16); p=P[u].astype(np.float32); n=np.c_[np.clip(np.round(Nn[u]*127),-127,127),np.zeros(len(u))].astype(np.int8); q=np.clip(np.round(uv[u]*65535),0,65535).astype(np.uint16); cc=np.clip(np.round(c[u]*255),0,255).astype(np.uint8)
      if len(j)%2: j=np.r_[j,j[-1:]]   # 对齐到 4 字节（多一个索引不成面，画的时候不算）
      hd.append([w['n'],len(B),len(u),len(t)*3]); B+=p.tobytes()+n.tobytes()+q.tobytes()+cc.tobytes()+j.tobytes()
  j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(OUT+'/cliff.bin','wb').write(struct.pack('<I',len(j))+j+B); print('段',len(hd),'总面',sum(h[3] for h in hd)//3,'文件',len(B)//1024,'KB')
  np.savez(OUT+'/cliff_top.npz',**{w['n']+'_top':w['top'] for w in WALLS},**{w['n']+'_low':w['low'] for w in WALLS},**{w['n']+'_b':np.array([w['b'][0],w['b'][2],w['h_']]) for w in WALLS},**{w['n']+'_m':w['mask']().astype(np.float32) for w in WALLS})
