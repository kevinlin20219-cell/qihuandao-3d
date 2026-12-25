#!/usr/bin/env python3
"""主角石头：先做「雕刻」高模（距离场：切面 + 岩层台阶 + 裂缝 + 崩角），再减面、展 UV，把法线和明暗烘到一张图集。
输出 rocks_hi.npz（低模，veg.py 读）和 rockb.png（RGB=石头自己坐标里的法线，A=画好的明暗：缝里暗、棱边亮、一层层深浅）。
12 种：0–5 岩壁石块 blockA–F，6–10 地上石头 rock0–4，11 河中礁石 reef。图集 4×3 格，每格 512。"""
import numpy as np, cv2, os, xatlas, fast_simplification
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates, gaussian_filter
OUT=os.environ.get('OUT','/home/claude/w'); CL=512; W,H=4*CL,4*CL; nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); G=120
SPEC=[('blockA',3,'b',(1.18,.80,.72)),('blockB',8,'b',(.86,1.06,.72)),('blockC',14,'b',(1.45,.62,.76)),('blockD',21,'b',(1.02,.72,.80)),('blockE',27,'b',(1.30,.92,.74)),('blockF',35,'b',(.92,.58,.78)),
 ('rock0',41,'r',(1.0,.70,.88)),('rock1',52,'r',(1.12,.60,.82)),('rock2',66,'r',(.98,.66,.86)),('rock3',74,'r',(1.05,.54,1.0)),('rock4',85,'r',(.92,.80,1.08)),('reef',118,'r',(1.12,.74,.92)),
 ('slabA',131,'w',(2.3,1.75,.62)),('slabB',142,'w',(1.75,2.05,.66)),('slabC',153,'w',(2.7,1.35,.62)),('slabD',164,'w',(2.0,1.6,.70))]   # slab：盖岩壁用的大板，往后仰 18 度
def vnoise(p,f,seed):
  """三维值噪声 -1..1"""
  r=np.random.default_rng(seed); T=r.random((32,32,32)).astype(np.float32)*2-1; q=(p*f+100.); i=np.floor(q).astype(int); t=q-i; t=t*t*(3-2*t); o=0
  for a in(0,1):
    for b in(0,1):
      for c in(0,1): o=o+T[(i[...,0]+a)&31,(i[...,1]+b)&31,(i[...,2]+c)&31]*(t[...,0] if a else 1-t[...,0])*(t[...,1] if b else 1-t[...,1])*(t[...,2] if c else 1-t[...,2])
  return o
def make(nm,seed,kind,sc):
  r=np.random.default_rng(seed); sc=np.array(sc); N_=[];D_=[]
  if kind in 'bw':
    for a in range(3):
      for s in(-1,1): n=np.zeros(3); n[a]=s; N_.append(nz(n+r.normal(0,.13,3))); D_.append(1.)
    for _ in range(9 if kind=='b' else 13): n=nz(r.choice([-1,1],3)*np.array([1,1,1])*(r.random(3)>.28)+r.normal(0,.18,3)); N_.append(n); D_.append(r.uniform(1.06,1.34))
  else:
    N_.append(np.array([0,-1.,0])); D_.append(.75); N_.append(nz(np.array([r.normal(0,.22),1,r.normal(0,.22)]))); D_.append(r.uniform(.80,.95))
    for k in range(15): a=k*2.39996+r.uniform(-.3,.3); y=r.uniform(-.35,.85); q=np.sqrt(max(0,1-y*y)); N_.append(np.array([np.cos(a)*q,y,np.sin(a)*q])); D_.append(r.uniform(.72,.98))
  N_=np.array(N_); D_=np.array(D_); M=N_/sc; L=np.linalg.norm(M,axis=1); PN=M/L[:,None]; PD=D_/L   # 缩放后的平面
  tilt=nz(np.array([r.normal(0,.24),1,r.normal(0,.16)])); hs=np.sort(r.uniform(-.75,.75,3))*sc[1]; kk=[s[0] for s in SPEC].index(nm); ins=r.uniform(0,.085 if kind!='w' else .17,4)*(1,.0,.55,1)[kk%4 if kind!='w' else 0]; tone=r.uniform(-1,1,4)
  fr=[(nz(np.array([r.normal(),r.normal(0,.55),r.normal()])),r.uniform(-.45,.45),r.uniform(.028,.060),r.uniform(-.035,.035),int(r.integers(1e6))) for _ in range((1,2,0,1)[kk%4] if kind!='w' else 4)]
  k_=34 if kind=='b' else 26 if kind=='w' else 20
  def sdf(p,full=True):
    e=p@PN.T.astype(np.float32)-PD.astype(np.float32); m=e.max(-1,keepdims=True); d=(m[...,0]+np.log(np.exp(np.clip((e-m)*k_,-30,0)).sum(-1))/k_)
    w=vnoise(p,2.2,seed+1)*.05; t=p@tilt+w; lay=np.zeros_like(d); tn=np.full_like(d,tone[0]); lay=lay+ins[0]
    for i,h in enumerate(hs): s=np.clip((t-h)/.030+.5,0,1); s=s*s*(3-2*s); lay=lay*(1-s)+ins[i+1]*s; tn=tn*(1-s)+tone[i+1]*s
    d=d+lay*(1. if kind in 'bw' else .55); cr=np.zeros_like(d)
    if full is None: return d
    for n,o,dp,sh,sd in fr:
      q=p@n-o+vnoise(p,3.1,sd)*.055; msk=np.clip(vnoise(p,1.9,sd+7)*2.6+.35,0,1); g=np.exp(-(q/.022)**2)*msk; d=d+g*dp; cr=np.maximum(cr,g); d=d+np.clip(q/.02,-1,1)*sh*.5*msk
    d=d+vnoise(p,3.4,seed+2)*.022+(vnoise(p,1.15,seed+5)*.10+np.abs(vnoise(p,1.9,seed+6))*.09 if kind=='w' else 0)+vnoise(p,7.,seed+3)*.010; e2=np.sort(e,-1); em=e2[...,-1]-e2[...,-2]; c_=np.clip(vnoise(p,3.6,seed+4)*1.6-.25,0,1); d=d+np.clip(1-em/.16,0,1)*c_*c_*(3-2*c_)*.055   # 棱边上的崩角
    return (d,tn,cr) if full else d
  # 高模（网格上的距离场）
  R_=sc*1.32+.12; ax=[np.linspace(-R_[k],R_[k],G,dtype=np.float32) for k in range(3)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); F=np.concatenate([sdf(P[i:i+20],False) for i in range(0,G,20)]).astype(np.float32); sp=[a[1]-a[0] for a in ax]
  G2=72 if kind!='w' else 84; ax2=[np.linspace(-R_[k],R_[k],G2,dtype=np.float32) for k in range(3)]; P2=np.stack(np.meshgrid(*ax2,indexing='ij'),-1); F2=sdf(P2,None)+(vnoise(P2,1.15,seed+5)*.10+np.abs(vnoise(P2,1.9,seed+6))*.09 if kind=='w' else 0); F2=gaussian_filter(F2,1.0)-.012; v,f,_,_=marching_cubes(F2,0.,spacing=[a[1]-a[0] for a in ax2]); v=v-R_   # 低模从没有细节的形体来：面平、棱直 
  # 减面
  tgt={'b':210,'r':330,'w':520}[kind]; v2,f2=v.astype(np.float32),f.astype(np.int32)
  for ag in(4,6,8,9): v2,f2=fast_simplification.simplify(v2,f2,target_count=tgt,agg=ag) if len(f2)>tgt*1.05 else (v2,f2)
  a,b,c=v2[f2[:,0]],v2[f2[:,1]],v2[f2[:,2]]; fn=np.cross(b-a,c-a); cen=v2.mean(0)
  if ((a+b+c)/3-cen)[None].reshape(-1,3).__mul__(fn).sum()<0: f2=f2[:,::-1]; fn=-fn
  fu=nz(fn); inc=[[] for _ in v2]; [inc[i].append(k) for k,t in enumerate(f2) for i in t]; Ns=np.zeros_like(v2); np.add.at(Ns,f2.reshape(-1),np.repeat(fn,3,0)); Ns=nz(Ns)
  vm,ix,uv=xatlas.parametrize(v2.astype(np.float32),f2.astype(np.uint32),Ns.astype(np.float32)) if False else (None,)*3
  at=xatlas.Atlas(); at.add_mesh(v2.astype(np.float32),f2.astype(np.uint32),Ns.astype(np.float32)); po=xatlas.PackOptions(); po.resolution=CL-8; po.padding=5; po.bilinear=True; co=xatlas.ChartOptions(); co.max_cost=4.; at.generate(co,po); vm,ix,uv=at[0]; uv=np.clip(uv*np.array([at.width,at.height])/max(at.width,at.height),0,1)
  Pv,Nv=v2[vm],Ns[vm]
  # 每个贴图像素 → 低模表面位置 → 投到高模表面
  S=CL; pos=np.zeros((S,S,3),np.float32); nn=np.zeros((S,S,3),np.float32); msk=np.zeros((S,S),bool); U=uv*(S-8)+4
  for t in ix:
    q=U[t]; x0,y0=np.floor(q.min(0)).astype(int)-2; x1,y1=np.ceil(q.max(0)).astype(int)+3; x0,y0=max(0,x0),max(0,y0); x1,y1=min(S,x1),min(S,y1); yy,xx=np.mgrid[y0:y1,x0:x1]; X=xx+.5; Y=yy+.5; (ax_,ay),(bx,by),(cx,cy)=q; dn=(by-cy)*(ax_-cx)+(cx-bx)*(ay-cy)
    if abs(dn)<1e-6: continue
    l0=((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/dn; l1=((cy-ay)*(X-cx)+(ax_-cx)*(Y-cy))/dn; l2=1-l0-l1; e=1.6/np.sqrt(abs(dn)); m=(l0>-e)&(l1>-e)&(l2>-e); ins_=(l0>=-1e-4)&(l1>=-1e-4)&(l2>=-1e-4); m&=(~msk[y0:y1,x0:x1])|ins_; w=np.stack([l0,l1,l2],-1)[m]
    pos[y0:y1,x0:x1][m]=w@Pv[t]; nn[y0:y1,x0:x1][m]=nz(w@Nv[t]); msk[y0:y1,x0:x1]|=m
  p=pos[msk].copy(); n0=nn[msk]; samp=lambda A,q:map_coordinates(A,((q+R_)/np.array(sp)).T,order=1,mode='nearest'); 
  def grad(q,h): o=np.stack([sdf(q+np.eye(3,dtype=np.float32)[k]*h,False)-sdf(q-np.eye(3,dtype=np.float32)[k]*h,False) for k in range(3)],-1); return nz(o)
  for q_ in range(9): p=p-(n0 if q_<2 else nz(.4*n0+.6*grad(p,.04)))*np.clip(sdf(p,False),-.07,.07)[:,None]*.85   # 沿法线再沿梯度贴到高模表面；减面后偏得远的地方也能收回来
  n1=grad(p,.010); n2=grad(p,.035); d,tn,cr=sdf(p); ao=np.zeros(len(p)); rg=np.random.default_rng(1); K=28; ph=np.arange(K)*2.39996; ct=np.sqrt(1-(np.arange(K)+.5)/K); st_=np.sqrt(1-ct**2)
  tx=nz(np.cross(n2,np.array([.31,.87,.21]))); ty=np.cross(n2,tx)
  for j in range(K):
    dr=n2*ct[j]+(tx*np.cos(ph[j])+ty*np.sin(ph[j]))*st_[j]; o=np.zeros(len(p))
    for s in(.03,.07,.14,.26): o=np.maximum(o,np.clip(1-samp(F,p+dr*s)/(s*.55),0,1)*(1-s*1.4))
    ao+=o/K
  ao=np.minimum(ao,.62)
  cur=np.mean([samp(F,p+dv*.045) for dv in np.concatenate([np.eye(3),-np.eye(3)])],0); cur-=np.median(cur)   # >0 = 棱边
  ed=np.clip(cur*42,0,1)**.8; cav=np.clip(-cur*40,0,1); br=vnoise(p*[1,2.6,1],3.2,seed+11)*.5+vnoise(p,9.,seed+12)*.25
  y=(p[:,1]-p[:,1].min())/np.ptp(p[:,1]); A=.56*(1-.60*np.clip(ao*1.2-.08,0,1))+.30*ed-.14*cav-.13*np.clip(cr,0,1)+.075*tn+.040*br+(.10*(y-.5))
  im=np.zeros((S,S,4),np.float32); im[msk,:3]=n1*.5+.5; bad=(n1*n0).sum(-1)<.15; n1[bad]=n0[bad]; im[msk,:3]=n1*.5+.5; im[msk,3]=.25+.75*np.clip(np.where(bad,.52,A),.15,1); w=msk.astype(np.float32)
  for s in(1,2,4,8,24): b=cv2.GaussianBlur(w,(0,0),s)[...,None]+1e-6; im=np.where(msk[...,None],im,np.where((b>.02)&(im.sum(-1,keepdims=True)==0),cv2.GaussianBlur(im*w[...,None],(0,0),s)/b,im))
  im[...,3][im[...,3]==0]=.6
  v3,f3=v2,f2
  for ag in(5,7,9): v3,f3=fast_simplification.simplify(v3,f3,target_count={'b':64,'r':84,'w':150}[kind],agg=ag) if len(f3)>{'b':90,'r':90,'w':170}[kind] else (v3,f3)
  a,b,c=v3[f3[:,0]],v3[f3[:,1]],v3[f3[:,2]]; fn=np.cross(b-a,c-a); fu=nz(fn); inc=[[] for _ in v3]; [inc[i].append(k) for k,t in enumerate(f3) for i in t]; FP=v3[f3].reshape(-1,3); FN=np.array([nz(fn[[g for g in inc[i] if fu[g]@fu[k]>.72]].sum(0)) for k,t in enumerate(f3) for i in t])   # 远处用的粗模：不贴图，硬棱
  return Pv,Nv,U/S,ix,im,FP,FN
if __name__=='__main__':
  A=np.zeros((H,W,4),np.float32); D={}
  for k,(nm,seed,kind,sc) in enumerate(SPEC):
    P,N_,uv,ix,im,FP,FN=make(nm,seed,kind,sc); cx,cy=k%4,k//4; A[cy*CL:(cy+1)*CL,cx*CL:(cx+1)*CL]=im; uv=(uv+[cx,cy])/np.array([4,4])
    if kind=='r': dy=np.array([0,P[:,1].min()+.12,0]); P=P-dy; FP=FP-dy
    if kind=='w':   # 往后仰，贴着斜坡
      a_=np.radians(18); Rx=np.array([[1,0,0],[0,np.cos(a_),np.sin(a_)],[0,-np.sin(a_),np.cos(a_)]]); P,N_,FP,FN=[v@Rx for v in(P,N_,FP,FN)]; im=A[cy*CL:(cy+1)*CL,cx*CL:(cx+1)*CL]; im[...,:3]=(im[...,:3]*2-1)@Rx.astype(np.float32)*.5+.5
    D[nm+'_fp']=FP; D[nm+'_fn']=FN
    print(nm,len(ix),'tris',len(P),'verts',P.min(0).round(2),P.max(0).round(2)); D[nm+'_p']=P; D[nm+'_n']=N_; D[nm+'_u']=uv; D[nm+'_i']=ix
  np.savez(OUT+'/rocks_hi.npz',**D); a=(np.clip(A,0,1)*255+.5).astype(np.uint8); cv2.imwrite(OUT+'/rockb.png',a[...,[2,1,0,3]]); cv2.imwrite(OUT+'/rockb_prev.jpg',cv2.resize(np.repeat(a[...,3:],3,2),(1400,1050),interpolation=cv2.INTER_AREA))
