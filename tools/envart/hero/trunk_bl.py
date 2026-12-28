#!/usr/bin/env python3
"""用 Blender 雕树干（通用精修）：trees_def.py 里的骨架 → 树干、主枝、板根各做成实心管子 → 体素重建接成一整块、抹顺接口
→ 雕板根棱、树瘤、断枝疤 → 减面 → 按管子方向展开树皮、逐点算遮蔽。结果存 trunks/名字.npz，trees_def.py 拼树时直接用。
用法：python3 trunk_bl.py [名字…]        一棵约 10 秒"""
import os,sys,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import trees_def as td
OUT=H+'/trunks/'; os.makedirs(OUT,exist_ok=True); nz=td.nz
FACES={'A':1300,'C':1950,'D':640}; VOX={'A':.034,'C':.052,'D':.020}
def resample(P,R,step):
  """折线 → 圆滑的密点（Catmull-Rom）"""
  P,R=np.asarray(P,float),np.asarray(R,float); Q=np.c_[P,R]; E=np.vstack([2*Q[0]-Q[1],Q,2*Q[-1]-Q[-2]]); o=[]
  for i in range(1,len(E)-2):
    a,b,c,d=E[i-1:i+3]; n=max(2,int(np.linalg.norm(c[:3]-b[:3])/step)); t=np.linspace(0,1,n,endpoint=False)[:,None]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
  Q=np.vstack(o+[E[-2][None]]); return Q[:,:3],np.maximum(Q[:,3],.012)
class Tube:
  def __init__(s,P,R,step,kind,wind=0.):
    s.P,s.R=resample(P,R,step); s.kind=kind; s.wind=wind; T=nz(np.gradient(s.P,axis=0)); ref=np.array([1.,0,0]) if abs(T[0][0])<.8 else np.array([0,0,1.]); X=nz(np.cross(np.cross(T[0],ref),T[0])); s.X=np.zeros_like(s.P)
    for k in range(len(T)): X=nz(X-T[k]*(X@T[k])); s.X[k]=X
    s.T=T; s.Y=np.cross(T,s.X); s.L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=1))]
  def mesh(s,f=None,n=26):
    a=np.linspace(0,2*np.pi,n,endpoint=False); K=len(s.P); r=s.R[:,None]*(f(a[None],s) if f else 1.)*np.ones((K,n)); V=s.P[:,None]+r[...,None]*(np.cos(a)[None,:,None]*s.X[:,None]+np.sin(a)[None,:,None]*s.Y[:,None]); V=V.reshape(-1,3); F=[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for k in range(K-1) for j in range(n)]; c=len(V); V=np.vstack([V,s.P[0]-s.T[0]*s.R[0]*.3,s.P[-1]+s.T[-1]*s.R[-1]*.5]); F+=[(c,(j+1)%n,j) for j in range(n)]+[(c+1,(K-1)*n+j,(K-1)*n+(j+1)%n) for j in range(n)]; return V,F
  def local(s,q):
    """点 → 离轴线多远、绕着的角度、沿着走了多长、那里多粗"""
    d=np.linalg.norm(q[:,None]-s.P[None],axis=2); k=d.argmin(1); o=q-s.P[k]; al=(o*s.T[k]).sum(1); th=np.arctan2((o*s.Y[k]).sum(1),(o*s.X[k]).sum(1)); return d[np.arange(len(q)),k],th,s.L[k]+al,s.R[k]
def noise3(p,f,seed):
  r=np.random.default_rng(seed); o=np.zeros(len(p))
  for _ in range(7): w=nz(r.normal(size=3))*f*r.uniform(.6,1.5); o+=np.sin(p@w+r.uniform(0,6.28))
  return o/7**.5/1.0
def obj(nm,V,F): m=bpy.data.meshes.new(nm); m.from_pydata(V.tolist(),[],F); o=bpy.data.objects.new(nm,m); bpy.context.scene.collection.objects.link(o); return o
def ev(o):
  g=bpy.context.evaluated_depsgraph_get(); m=o.evaluated_get(g).to_mesh(); m.calc_loop_triangles(); V=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',V); F=np.empty(len(m.loop_triangles)*3,'i4'); m.loop_triangles.foreach_get('vertices',F); return V.reshape(-1,3).astype(float),F.reshape(-1,3)
def vnorm(V,F): f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],f) for k in range(3)]; return nz(N)
def edges(F):
  """挨着的面，两两一对"""
  e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); o=np.lexsort((e[:,1],e[:,0])); s=(e[o][1:]==e[o][:-1]).all(1); f=np.tile(np.arange(len(F)),3)[o]; return np.c_[f[:-1][s],f[1:][s]]
def smooth(F,D,k=3):
  """归属的分数和邻居平均几遍：交界线顺滑，不犬牙交错"""
  E=edges(F)
  for _ in range(k): A=D.copy(); w=np.ones(len(D)); np.add.at(A,E[:,0],D[E[:,1]]); np.add.at(A,E[:,1],D[E[:,0]]); np.add.at(w,E[:,0],1); np.add.at(w,E[:,1],1); D=A/w[:,None]
  return D
def flat(V,N,vi,tt,uv,I):
  """贴图被拉成横条、挤成一团的面：一片一片改成顺着面平铺（竖着还是竖着）"""
  P=V[vi]; a=P[I[:,1]]-P[I[:,0]]; b=P[I[:,2]]-P[I[:,0]]; ua=(uv[I[:,1]]-uv[I[:,0]])*[1,2]; ub=(uv[I[:,2]]-uv[I[:,0]])*[1,2]; x=nz(a); n=nz(np.cross(a,b)); y=np.cross(n,x); A=np.stack([np.stack([(a*x).sum(1),(b*x).sum(1)],1),np.stack([(a*y).sum(1),(b*y).sum(1)],1)],1); ok=np.abs(np.linalg.det(A))>1e-8; J=np.zeros((len(I),2,2)); J[ok]=np.stack([ua,ub],2)[ok]@np.linalg.inv(A[ok]); s=np.linalg.svd(J,compute_uv=False); bad=ok&((s[:,1]<.34)|(s[:,0]>3.2))
  if not bad.any(): return vi,tt,uv,I
  import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; E0=edges(vi[I]); E=E0[bad[E0].all(1)]; EB=E0[bad[E0].sum(1)==1]; EB=np.where(bad[EB[:,:1]],EB,EB[:,::-1])   # 左 = 要重铺的面，右 = 挨着的好面
  gv=np.zeros((len(I),3)); q_=np.zeros((len(I),2)); Ji=np.zeros_like(J); g_=ok&~bad; Ji[g_]=np.linalg.inv(J[g_]); gv[g_]=nz(Ji[g_][:,0,1,None]*x[g_]+Ji[g_][:,1,1,None]*y[g_])   # 好面上树皮往哪边长
  sg=np.sign(np.linalg.det(np.where(ok[:,None,None],J,np.eye(2)))); lb=cc(sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(I),)*2),False)[1]; I0=I.copy(); I=I.copy(); q=[]; ar=np.linalg.norm(np.cross(a,b),axis=1); k=len(vi)
  for c in np.unique(lb[bad]):
    f=np.nonzero((lb==c)&bad)[0]; m=nz((n[f]*ar[f][:,None]).sum(0)); up=np.array([0,1.,0]); up=nz(up-m*(up@m)) if abs(m[1])<.9 else nz(np.cross(m,[1.,0,0])); nb=EB[lb[EB[:,0]]==c]; gd=(gv[nb[:,1]]).sum(0) if len(nb) else np.zeros(3); gd=gd-m*(gd@m)
    if np.linalg.norm(gd)>.3: up=-nz(gd)
    X=np.cross(up,m)*(1 if not len(nb) or sg[nb[:,1]].sum()*np.sign(np.linalg.det(np.array([[np.cross(up,m)@x[f[0]],np.cross(up,m)@y[f[0]]],[-up@x[f[0]],-up@y[f[0]]]])))>=0 else -1); w,j=np.unique(I[f],return_inverse=True); p=V[vi[w]]; u=np.c_[p@X,-(p@up)/2.]; o=uv[w].mean(0)-u.mean(0)
    if len(nb):   # 和旁边好面共用的点：贴图坐标尽量对上（横着差整数格不算差）
      dl=[uv[I0[h_][list(vi[I0[h_]]).index(v_)]]-u[list(vi[w]).index(v_)] for g1,h_ in nb for v_ in set(vi[I0[g1]])&set(vi[I0[h_]])]; dl=np.array(dl); an=np.angle(np.exp(2j*np.pi*dl).sum(0))/(2*np.pi); o=an+np.round(np.median(dl-an,0))
    q.append((vi[w],tt[w],u+o)); I[f]=j.reshape(-1,3)+k; k+=len(w)
  print('  重铺',int(bad.sum()),'面，',len(q),'片'); return np.r_[vi,np.concatenate([a for a,_,_ in q])],np.r_[tt,np.concatenate([b for _,b,_ in q])],np.r_[uv,np.concatenate([c for _,_,c in q])],I
def sculpt(nm,T):
  kd=nm[4]; vox=VOX[kd]; r=np.random.default_rng(T['seed']+900); td.REC=[]; td.tree(T); rec=td.REC; td.REC=None; r0=T['r']; tr=next(x for x in rec if x['trunk']); br=[x for x in rec if not x['trunk'] and not x['twig']]
  # 树干：轴线带一点弯扭，顶上收尖，融进中间那根主枝
  P=tr['P'].copy(); R=tr['R'].copy(); y=P[:,1]; g=np.clip(y/T['h'],0,1); P[:,0]+=r0*.20*np.sin(y*1.7/r0**.4+r.uniform(0,6))*g; P[:,2]+=r0*.20*np.sin(y*1.4/r0**.4+r.uniform(0,6))*g; R=R*np.interp(y,[-.45,0,.35,1.],[.58,.66,.84,1.]); d=nz(P[-1]-P[-2]); P=np.vstack([P,P[-1]+d*r0*1.3,P[-1]+d*r0*2.6,P[-1]+d*r0*3.6]); R=np.r_[R,R[-1]*.66,R[-1]*.34,.04]   # 主干一路收尖到冠里，不留锯断的桩
  K=T['roots']; ph=[6.2832*k/K+r.normal(0,.20) for k in range(K)]; wt=r.uniform(.65,1.25,K); tw=r.choice([-1,1])*r.uniform(.25,.5)
  def lobes(a,s):   # 板根的棱顺着树干往上扭，越高越淡
    yy=s.P[:,1][:,None]; f=np.interp(yy,[-.3,.3,1.2*r0**.3+.2,3.6*r0**.5],[1.,.90,.52,.12]); o=np.zeros((len(s.P),a.shape[1]))
    for b,w in zip(ph,wt): q=np.abs((a-b-tw*yy+np.pi)%(2*np.pi)-np.pi); o=np.maximum(o,np.exp(-(q/.30)**2)*w)
    return 1+f*(.62*o-.17)+.045*np.sin(2*a+yy*1.3+ph[0])+.03*np.sin(3*a-yy*2.1)
  trunk=Tube(P,R,vox*1.5,'trunk'); tubes=[trunk]; parts=[trunk.mesh(lobes,64)]
  for b,w in zip(ph,wt):   # 板根：贴着地爬出去，头钻进土里
    L=r0*r.uniform(2.05,2.75)*w**.4; a=b+r.normal(0,.10); u=lambda a_,q,h:np.array([np.cos(a_)*q,h,np.sin(a_)*q]); X0=trunk.X[0]; b2=np.arctan2(*(np.cos(a)*X0+np.sin(a)*trunk.Y[0])[[2,0]]); sw=r.normal(0,.30); Q=np.array([u(b2,r0*.35,r0*1.35),u(b2+sw*.15,r0*.98,r0*.66),u(b2+sw*.5,L*.68,r0*.22),u(b2+sw,L,-r0*.06),u(b2+sw*1.2,L*1.18,-r0*.50)])+[P[0][0]*.0,0,0]; t=Tube(Q,np.array([.34,.33,.25,.16,.07])*r0*w**.5,vox*1.5,'root'); tubes.append(t); parts.append(t.mesh(None,20))
  for x in br:   # 主枝：根上鼓一圈（枝领），中段有肘弯
    Q,Rr=x['P'].copy(),x['R'].copy(); n=len(Q); j=np.arange(n)/(n-1.); d=nz(Q[-1]-Q[0]); s1=nz(np.cross(d,[0,1,0])); s2=np.cross(d,s1); ln=np.linalg.norm(Q[-1]-Q[0]); k=.034*ln*np.sin(np.pi*j)[:,None]; Q=Q+k*(s1*np.sin(j*7.+r.uniform(0,6))[:,None]+s2*np.sin(j*8.5+r.uniform(0,6))[:,None]*.7); Rr=Rr*(1+.42*np.exp(-(j/.12)**2))*(1+.10*np.sin(j*11+r.uniform(0,6))); Rr=np.maximum(Rr,vox*1.25); t=Tube(Q,Rr,vox*1.5,'branch',.16); tubes.append(t); parts.append(t.mesh(None,18))
  bpy.ops.wm.read_factory_settings(use_empty=True); V=[];F=[];k=0
  for v,f in parts: V.append(v); F+=[tuple(i+k for i in q) for q in f]; k+=len(v)
  o=obj('raw',np.vstack(V),F); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.use_smooth_shade=True; s=o.modifiers.new('s','LAPLACIANSMOOTH' if False else 'SMOOTH'); s.factor=.5; s.iterations=7; HV,HF=ev(o); N=vnorm(HV,HF)
  # 归属：每个点算在哪根管子上（离轴线 ÷ 粗细 最小的那根）
  def owner(q): D=np.stack([t.local(q)[0]/np.maximum(t.local(q)[3],.02) for t in tubes],1); return D
  # 雕：树瘤、断枝疤、起伏
  th,sl,Rl=trunk.local(HV)[1:]; own=owner(HV); on=own.argmin(1)==0; dz=np.zeros(len(HV)); top=T.get('fork',2.1 if kd=='A' else 1.8)
  for _ in range({'A':3,'C':5,'D':1,'W':3}[kd]):
    a=r.uniform(-3.1,3.1); h=r.uniform(.8,top*.92)+.45; w=r0*r.uniform(.24,.38); d=np.hypot(np.abs((th-a+np.pi)%(2*np.pi)-np.pi)*Rl,(sl-h)*.72); dz+=on*(w*.75*np.exp(-(d/w)**2)-w*1.0*np.exp(-(d/(w*.42))**2)*(r.random()<.65))
  dz+=noise3(HV,3.2/r0**.5,T['seed'])*.018*r0**.5*np.clip(own.min(1),0,1); HV=HV+N*dz[:,None]; hi=obj('hi',HV,HF.tolist()); N=vnorm(HV,HF); tree=BVHTree.FromPolygons(HV.tolist(),HF.tolist())
  # 减面：地下的先切掉
  keep=(HV[HF][:,:,1]>-.42).any(1); lo=obj('lo',HV,HF[keep].tolist()); d=lo.modifiers.new('d','DECIMATE'); d.ratio=FACES[kd]/keep.sum(); LV,LF=ev(lo); used=np.unique(LF); mp=np.full(len(LV),-1); mp[used]=np.arange(len(used)); LV=LV[used]; LF=mp[LF]
  LN=np.array([N[HF[tree.find_nearest(Vector(p))[2]]].mean(0) for p in LV]); LN=nz(LN)
  # 遮蔽：自己挡自己，真的打射线
  D=td.FIB(72); ao=np.zeros(len(LV))
  for i,(p,n) in enumerate(zip(LV,LN)):
    q=p+n*vox*.9; c=0.; w=0.
    for d in D:
      k=d@n
      if k<=.05: continue
      h=tree.ray_cast(Vector(q),Vector(d),r0*4); w+=k; c+=k*(1. if h[0] is None and d[1]>-.15 else .35 if h[0] is None else min(1.,h[3]/(r0*4))*.6)
    ao[i]=c/w
  # 展开：每个面归一根管子，角度 → 横着铺，长度 → 竖着铺
  ct=LV[LF].mean(1); dd=owner(ct)*np.array([1.65 if t.kind=='root' else 1.42 if t.kind=='branch' else 1. for t in tubes]); dd[:,0]=np.where(dd[:,0]>1.30,1.30+(dd[:,0]-1.30)*3.2,dd[:,0]); dd=smooth(LF,dd); fo=dd.argmin(1)   # 鼓出树干的地方尽早归主枝，分叉处树皮才不打旋；板根那几根让一让：树皮从树干一直铺到根背上，接缝落在根梢、草里
  fo=np.asarray(fo); P_=[];key={};I=[];loc=[t.local(LV) for t in tubes]
  for f,t in zip(LF,fo):
    _,th,sl,_=loc[t]; rep=max(1,round(2*np.pi*(r0*1.05 if t==0 else tubes[t].R[:max(3,len(tubes[t].R)//2)].mean())/1.)); a=th[f].copy(); a=a[0]+((a-a[0]+np.pi)%(2*np.pi)-np.pi); a+=2*np.pi*(np.ceil(-a.min()/(2*np.pi)+.0) if a.min()<0 else 0)
    for v,q in zip(f,a):
      u=q/(2*np.pi)*rep; k=(int(v),int(t),round(u,3))
      if k not in key: key[k]=len(P_); P_.append((v,t,u,sl[v]/2.))
      I.append(key[k])
  # 换管子的地方：两边的点一起压暗，看着是一道自然的凹沟，不是树皮齐刷刷换了方向
  I=np.array(I).reshape(-1,3); vi=np.array([p[0] for p in P_]); tt=np.array([p[1] for p in P_]); mn=np.full(len(LV),99); mx=np.full(len(LV),-1); np.minimum.at(mn,vi,tt); np.maximum.at(mx,vi,tt); seam=mn!=mx; ao=np.where(seam&(LV[:,1]>-.2),ao*np.where(LV[:,1]<1.2,.80,.66),ao)
  uv=np.array([[p[2]+.37*(p[1]%5),p[3]+.21*(p[1]%4)] for p in P_]); vi,tt,uv,I=flat(LV,LN,vi,tt,uv,I); uv[:,1]-=min(0,np.floor(uv[:,1].min())); L01=np.array([np.clip(loc[t][2][v]/tubes[t].L[-1],0,1) for v,t in zip(vi,tt)]); isb=np.array([tubes[t].kind=='branch' for t in tt])
  # 接缝：同一个点有两套对不上的贴图坐标。记下来，着色器在这里把树皮纹路淡掉
  z0=np.exp(2j*np.pi*uv); lo_=np.full((len(LV),2),9.); hi_=-lo_; c0=np.zeros((len(LV),2),complex); np.add.at(c0,vi,z0); cnt=np.bincount(vi,minlength=len(LV)); sm=np.clip((1-(np.abs(c0)/np.maximum(cnt,1)[:,None]).min(1))/.02,0,1)[vi]
  np.savez_compressed(OUT+nm+'.npz',s=sm.astype('f4'),p=LV[vi].astype('f4'),n=LN[vi].astype('f4'),uv=uv.astype('f4'),ao=ao[vi].astype('f4'),l=L01.astype('f4'),b=isb,i=I.astype('i4')); print(nm,'雕 %d 点 → %d 面 %d 点'%(len(HV),len(LF),len(vi)),'遮蔽',np.percentile(ao,[5,50,95]).round(2),'贴图',uv.min(0).round(1),uv.max(0).round(1))
  return HV,HF
if __name__=='__main__':
  for k in sys.argv[1:] or td.JOB: sculpt(k,td.JOB[k])
