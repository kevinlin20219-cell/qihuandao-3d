"""把一个人的所有零件合成一张贴图、一个网格。每个零件自带上色函数：按表面三维位置算颜色、粗糙度、凹凸，再乘上算出来的遮蔽。"""
import numpy as np, ctypes, json, os, time, cv2, xatlas, trimesh
from kit import L, fp, ip, unit, ss
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
def noise(P,f):
    P=np.ascontiguousarray(P,np.float32); o=np.zeros(len(P),np.float32); L.noise3(fp(P),ctypes.c_long(len(P)),ctypes.c_float(f),fp(o)); return o
class Q: pass
def part(name,m,paint,W,dens=1.,bump=None,mat='cloth',morph=None,ao=1.,cast=True): return dict(name=name,v=m[0],n=m[1],f=m[2],st=m[3] if len(m)>3 else np.zeros((len(m[0]),2)),paint=paint,W=W,dens=dens,bump=bump,mat=mat,morph=morph,ao=ao,cast=cast)
TINT=dict(skin=(.80,.42,.34),cloth=(.36,.33,.40),hair=(.42,.32,.32),eye=(.62,.56,.62),plain=(.4,.38,.42))
def occl(P,N,scene,rays,far,seed=1):
    r=np.random.default_rng(seed); a=np.where(np.abs(N[:,:1])<.9,np.array([[1.,0,0]]),np.array([[0,1.,0]])); X=unit(np.cross(N,a)); Y=np.cross(N,X); acc=np.zeros(len(P)); n=len(P)
    o=(P+N*.0012).astype(np.float32)
    for i in range(rays):
        u=(i+r.random(n))/rays; ph=2*np.pi*((i*.618034+r.random(n)*.15)%1); s=np.sqrt(u); d=X*(s*np.cos(ph))[:,None]+Y*(s*np.sin(ph))[:,None]+N*np.sqrt(1-u)[:,None]
        t=scene.run(o,d.astype(np.float32),dists=np.full(n,far,np.float32),query='DISTANCE'); acc+=np.where(t<far*.999,1-(np.clip(t/far,0,1))**.6,0)
    return 1-acc/rays
def build(id,parts,out,tex=2048,rays=40,far=.16,log=True,occ=None):
    t0=time.time(); os.makedirs(out,exist_ok=True); at=xatlas.Atlas()
    for p in parts: at.add_mesh((p['v']*p['dens']*10).astype(np.float32),p['f'].astype(np.uint32),p['n'].astype(np.float32))
    co=xatlas.ChartOptions(); co.max_iterations=2; co.normal_deviation_weight=1.2; co.max_cost=3.; po=xatlas.PackOptions(); po.resolution=tex; po.padding=3; po.bilinear=True; po.create_image=False
    lo,hi=None,None; at.generate(co,po)
    if at.atlas_count>1 or at.width>tex: # 放不下就按比例缩
        d=at.texels_per_unit
        while True:
            d*=.94; po.texels_per_unit=d; po.resolution=tex; at.generate(co,po)
            if at.atlas_count==1: break
    VV=[];NN=[];FF=[];UV=[];ST=[];PI=[];b=0; ji=[];jw=[];src=[]
    for i,p in enumerate(parts):
        vm,ix,uv=at[i]; VV.append(p['v'][vm]);NN.append(p['n'][vm]);ST.append(p['st'][vm]);FF.append(ix.astype(np.int64)+b);UV.append(uv);PI.append(np.full(len(ix),i)); a,w=p['W'](p['v'][vm]) if callable(p['W']) else p['W']; ji.append(a);jw.append(w);src.append(vm);b+=len(vm)
    v,n,f,uv,st,pi=np.vstack(VV),np.vstack(NN),np.vstack(FF).astype(np.int32),np.vstack(UV).astype(np.float32),np.vstack(ST),np.concatenate(PI); uv=np.ascontiguousarray(uv); f=np.ascontiguousarray(f)
    tri=np.zeros(tex*tex,np.int32); bc=np.zeros((tex*tex,3),np.float32); L.raster(fp(uv),ip(f),ctypes.c_long(len(f)),tex,ip(tri),fp(bc)); ok=np.nonzero(tri>=0)[0]; T=tri[ok]; B=bc[ok][:,:,None]; ff=f[T]
    P=(v[ff]*B).sum(1); N=unit((n[ff]*B).sum(1)); S=(st[ff]*B).sum(1); K=pi[T]
    # 切线（和 three 按 uv 导数算的一致）
    e1,e2=v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]; d1,d2=uv[f[:,1]]-uv[f[:,0]],uv[f[:,2]]-uv[f[:,0]]; r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; r=np.where(np.abs(r)<1e-12,1e-12,r)[:,None]; tu=((e1*d2[:,1:]-e2*d1[:,1:])/r)[T]; tv=((e2*d1[:,:1]-e1*d2[:,:1])/r)[T]; tu=unit(tu-N*(tu*N).sum(1,keepdims=True)); tv=-unit(tv-N*(tv*N).sum(1,keepdims=True))
    # st 沿表面每米变化多少（头发的发丝凹槽要用）
    nn_=np.cross(e1,e2); ar=(nn_**2).sum(1)[:,None]+1e-20; s1,s2=st[f[:,1]]-st[f[:,0]],st[f[:,2]]-st[f[:,0]]; g1=np.cross(e2,nn_)/ar; g2=np.cross(nn_,e1)/ar; GS=(g1[:,:,None]*s1[:,None,:]+g2[:,:,None]*s2[:,None,:])[T]
    if log: print(id,'verts',len(v),'tris',len(f),'uv',round(time.time()-t0,1),'s  fill',round(len(ok)/tex/tex,2))
    # 遮蔽：半分辨率抽样再放大
    cast=np.array([p['cast'] for p in parts])[pi]; sc=rtcs.EmbreeScene(); TriangleMesh(sc,np.ascontiguousarray(v[f[cast]].astype(np.float32))); occ is not None and TriangleMesh(sc,np.ascontiguousarray(occ.astype(np.float32))); g=np.vstack([[[-9,-.002,-9],[-9,-.002,9],[9,-.002,9]],[[-9,-.002,-9],[9,-.002,9],[9,-.002,-9]]]).reshape(2,3,3).astype(np.float32); TriangleMesh(sc,g)
    yy,xx=ok//tex,ok%tex; m=(yy%2==0)&(xx%2==0); a=np.zeros((tex//2,tex//2),np.float32); w=np.zeros_like(a); a[yy[m]//2,xx[m]//2]=occl(P[m],N[m],sc,rays,far); w[yy[m]//2,xx[m]//2]=1
    q=cv2.GaussianBlur(a,(0,0),.9)/np.maximum(cv2.GaussianBlur(w,(0,0),.9),1e-3); q=np.where(w>0,q,cv2.GaussianBlur(a,(0,0),3)/np.maximum(cv2.GaussianBlur(w,(0,0),3),1e-3)); ao=cv2.resize(q,(tex,tex),interpolation=cv2.INTER_LINEAR).ravel()[ok]; ao=np.clip(ao,0,1)
    C=np.zeros((len(ok),3));Rg=np.ones(len(ok))*.8;Mt=np.zeros(len(ok));nm=np.zeros((len(ok),2)); eps=.0006
    for i,p in enumerate(parts):
        k=np.nonzero(K==i)[0]
        if not len(k): continue
        z=Q(); z.P,z.N,z.st,z.ao=P[k],N[k],S[k],ao[k]; c=p['paint'](z); c=c if isinstance(c,tuple) else (c,.82); rgb=np.broadcast_to(c[0],(len(k),3)); g=np.clip((ao[k]*1.12)**1.15,0,1)[:,None]; g=1-(1-g)*p['ao']; tint=np.array(TINT[p['mat']])
        C[k]=rgb*(tint+(1-tint)*g); Rg[k]=c[1]; Mt[k]=c[2] if len(c)>2 else 0
        if p['bump']:
            def h(D): z2=Q(); z2.P,z2.N,z2.st,z2.ao=P[k]+D,N[k],S[k]+np.einsum('ij,ijk->ik',D,GS[k]),ao[k]; return p['bump'](z2)
            nm[k,0]=-(h(tu[k]*eps)-h(-tu[k]*eps))/(2*eps); nm[k,1]=-(h(tv[k]*eps)-h(-tv[k]*eps))/(2*eps)
    def img(x,bg):
        im=np.zeros((tex*tex,3),np.float32); im[:]=bg; im[ok]=x; im=im.reshape(tex,tex,3); mk=np.zeros(tex*tex,np.float32); mk[ok]=1; mk=mk.reshape(tex,tex)
        big=im.copy(); filled=mk.copy()
        for sg in(1.5,4,14): bl=cv2.GaussianBlur(im*mk[...,None],(0,0),sg); wb=cv2.GaussianBlur(mk,(0,0),sg); u=(filled<.5)&(wb>.004); big[u]=(bl/np.maximum(wb,1e-4)[...,None])[u]; filled[u]=1
        return big
    col=img(np.clip(C,0,1),C.mean(0)); nn=unit(np.c_[np.clip(nm,-1.6,1.6),np.ones(len(ok))]); nor=img(nn*.5+.5,(.5,.5,1)); orm=img(np.c_[np.ones(len(ok)),np.clip(Rg,.05,1),np.clip(Mt,0,1)],(1,.8,0))
    w8=lambda n_,im,s=None: cv2.imwrite(f'{out}/{n_}.png',(np.clip(im if s is None else cv2.resize(im,(s,s),interpolation=cv2.INTER_AREA),0,1)[...,::-1]*255+.5).astype(np.uint8))
    w8('color',col); w8('normal',nor,tex//2); w8('orm',orm,tex//2)
    ji,jw=np.vstack(ji).astype(np.uint16),np.vstack(jw).astype(np.float32); meta=dict(id=id,verts=len(v),tris=len(f)); mesh=[]
    def dump(name,sel,morph=None):
        fs_=f[sel]; u,inv=np.unique(fs_,return_inverse=True); q=dict(name=name,nv=len(u),nf=len(fs_)); 
        for a_,x,t in(('pos',v[u],np.float32),('nor',n[u],np.float32),('uv',uv[u],np.float32),('ji',ji[u],np.uint16),('jw',jw[u],np.float32),('idx',inv.reshape(-1),np.uint32)): np.ascontiguousarray(x.astype(t)).tofile(f'{out}/{name}_{a_}.bin')
        if morph is not None: np.ascontiguousarray((morph[u]).astype(np.float32)).tofile(f'{out}/{name}_m0.bin'); q['morph']='blink'
        mesh.append(q)
    isM=np.array([p['morph'] is not None for p in parts])[pi]; dump('body',~isM)
    if isM.any():
        D=np.zeros_like(v); b=0
        for i,p in enumerate(parts):
            if p['morph'] is not None: D[b:b+len(src[i])]=(p['morph']-p['v'])[src[i]]
            b+=len(src[i])
        dump('lids',isM,D)
    meta['mesh']=mesh; json.dump(meta,open(out+'/meta.json','w')); 
    if log: print('  total',round(time.time()-t0,1),'s')
