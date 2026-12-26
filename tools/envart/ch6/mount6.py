"""远山：先在细方格上堆出山形（台阶、扶壁、雪沟），再按圈取样；玩家在哪儿都看不见的面删掉，剩下的减面。结果存到 OUT/mount.npz
用法：python3 mount6.py [留下多少三角面]"""
import sys,os,math,numpy as np
from kit import *
from scipy.ndimage import map_coordinates,gaussian_filter
import bpy
from mathutils.bvhtree import BVHTree
OUT=os.environ.get('OUT','/home/claude/w6')
def mountains(keep=64000):
  G_=1500; ax=np.linspace(-450,450,G_); XX,ZZ=np.meshgrid(ax,ax-30); st=ax[1]-ax[0]
  def vn(sc,seed,X=None,Z=None):
    q=np.random.default_rng(seed).normal(size=(64,64)); q/=np.abs(q).max(); return map_coordinates(np.pad(q,3,mode='wrap'),[((ZZ if Z is None else Z)*sc)%64+3,((XX if X is None else X)*sc)%64+3],order=3)
  wx=vn(.012,1)*16+vn(.03,3)*5; wz=vn(.012,2)*16+vn(.03,4)*5
  vw=lambda sc,seed:vn(sc,seed,XX+wx,ZZ+wz)*1.6
  dx=dz=0.; det=0.; sc=.0135; amp=1.
  for o in range(6):
    q=np.random.default_rng(20+o).normal(size=(64,64))/2.2; n=map_coordinates(np.pad(q,3,mode='wrap'),[((ZZ+wz)*sc)%64+3,((XX+wx)*sc)%64+3],order=3); n=1-np.abs(n)*1.5 if o<3 else n; gz,gx=np.gradient(n,st); dx=dx+gx*amp*34; dz=dz+gz*amp*34; det=det+amp*n/(1+.55*(dx**2+dz**2)); amp*=.50; sc*=2.03
  env=0.
  for az,rad,hh,w in((.06,228,150,62),(-.30,205,74,60),(.42,212,84,58),(-.72,190,96,66),(.86,196,78,60),(1.32,190,92,66),(-1.18,205,88,70),(1.9,200,70,70),(-1.75,200,96,66),(2.5,215,86,74),(-2.4,210,78,74),(3.1,230,64,80),(-.05,330,120,90),(.75,340,130,90),(-.95,330,140,90)): px,pz=math.sin(az)*rad,-30-math.cos(az)*rad; D=np.hypot(XX-px,(ZZ-pz))/w; env=np.maximum(env,hh*(.84*np.exp(-D**2*1.0)+.16*np.clip(1-D*.95,0,1)))
  R_=np.hypot(XX,ZZ+30); sd=ss(.30,.75,np.abs(XX)/np.maximum(R_,1)); q=(R_+26*vw(.0125,51)+10*vw(.033,52)-98)/(60+62*sd); q=np.clip(q,0,1); q=q*q*(3-2*q)*(1-.45*sd)+q*.45*sd; H=-26+q*(14+env*(.64+.44*det)*(1-.10*sd)+17*det)   # 两侧的山壁往后仰，台阶才站得住; H=gaussian_filter(H,1.6/.6)
  gz,gx=np.gradient(H,st); sl=np.hypot(gx,gz); steep=ss(.6,1.3,sl)
  # 竖着的扶壁和雪沟：大小三级，歪歪扭扭，不等距；越陡的地方推得越多（按水平距离算才看得见）
  k_=np.clip(gaussian_filter(sl,4),.8,3.2); b1=1-np.abs(vw(.021,61))*2.0; b2=1-np.abs(vw(.057,62))*2.0; b3=1-np.abs(vw(.13,60))*2.; gul=np.exp(-(vw(.030,66)/.10)**2)*np.clip(.15+vw(.011,67)*1.9,0,1); H=H+steep*k_*(b1*5.0+b2*3.3+b3*1.5-gul*3.2)
  # 层台：岩层是斜的，每片山斜的方向不同；厚薄不一，有的地方干脆没有
  tilt=vw(.0065,63)*52+vw(.017,64)*15+b2*2.5; m1=np.clip(.46+2.3*vw(.017,65),0,1); near=ss(250,205,R_); m1=np.maximum(m1,near*np.clip(.72+.9*vw(.03,71),.25,1))
  def terr(H,T,amt,lo,hi,sd): q=(H+tilt)/T+vw(.006,sd)*.8; fl=np.floor(q); tt=q-fl; return H+(fl+ss(lo,hi,tt)-q)*T*amt
  gz,gx=np.gradient(gaussian_filter(H,1.2),st); s2=ss(.65,1.35,np.hypot(gx,gz)); H=terr(H,17.,.80*m1*s2,.26,.80,68); H=terr(H,7.5,.60*np.clip(.9-m1,.15,1)*s2*np.clip(.35+.35*near+1.6*vw(.024,70),0,1),.22,.84,69); H=gaussian_filter(H,1.35)
  w=np.exp(-((XX+157)**2+(ZZ+164)**2)/(2*17.**2)); r_=np.hypot(XX+159,ZZ+166); H=H*(1-w)+(gaussian_filter(H,26)+np.maximum(0,17*(1-r_/24))+3*b2)*w      # 这里原来凹出一个方块，填成小尖峰
  na=820; rr=np.concatenate([np.linspace(100,205,86),np.linspace(206.5,300,44)[1:],np.linspace(306,425,16)]); nr=len(rr); th=np.arange(na+1)*2*np.pi/na; A,Rr=np.meshgrid(th,rr,indexing='ij'); X,Z=np.sin(A)*Rr,-30-np.cos(A)*Rr
  smp=lambda M,x,z:map_coordinates(M,[(z+30-ax[0])/st,(x-ax[0])/st],order=1); h=smp(H,X,Z); P=np.stack([X,h,Z],-1).reshape(-1,3); i=np.arange((na+1)*nr).reshape(na+1,nr); i[-1]=i[0]; q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); F=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
  fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F=F[:,::-1] if fn[:,1].mean()<0 else F; gz,gx=np.gradient(gaussian_filter(H,1.5),st); nrm=lambda p:nz(np.stack([-smp(gx,p[:,0],p[:,2]),np.ones(len(p)),-smp(gz,p[:,0],p[:,2])],-1)); BV=BVHTree.FromPolygons(P.tolist(),F.tolist())
  # 看不见的面不要
  VP=np.array([(0,4,52),(0,3,40),(-12,3,30),(13,3,21),(0,6,5),(-14,6,-7),(14,6,-7),(0,9,-25),(0,9,-57),(0,9,-68),(-11,10,-74),(11,10,-74),(0,9,-80),(0,22,-60),(-14,24,66),(-29,6,20),(-28,6,-4),(0,30,20),(0,14,-30)],float); Nn=nrm(P); vis=np.zeros(len(P),bool); O=P+Nn*.6
  for v in VP:
    d=v-O; L=np.linalg.norm(d,axis=1); d/=L[:,None]; c=np.nonzero(~vis&((Nn*d).sum(1)>-.05))[0]; tv=tuple(v)
    for j in c.tolist():
      if BV.ray_cast(tuple(O[j]),tuple(d[j]),L[j])[0] is None: vis[j]=True
  f=vis[F].any(1); v2=np.zeros(len(P),bool); v2[F[f].ravel()]=True; f=v2[F].any(1); F2=F[f]; print('山：全部',len(F),'看得见',len(F2),flush=True)
  u,inv=np.unique(F2,return_inverse=True); bl_reset(); o=bl_from(P[u],inv.reshape(-1,3)); mod(o,'DECIMATE',ratio=min(1,keep/len(F2))); Q,_,G=bl_eval(o); Q=np.asarray(Q); G=np.asarray(G); fn=np.cross(Q[G[:,1]]-Q[G[:,0]],Q[G[:,2]]-Q[G[:,0]]); G=np.where((fn[:,1]<0)[:,None],G[:,::-1],G); Nn=nrm(Q)
  sl=np.hypot(smp(gx,Q[:,0],Q[:,2]),smp(gz,Q[:,0],Q[:,2])); gl=smp(gul*steep,Q[:,0],Q[:,2]); rk=ss(.80,1.58,sl)*(1-.85*ss(.35,.8,gl)); SUN=nz(V(-21,16,9)); sv=np.array([BV.ray_cast(tuple(p),tuple(SUN),500.)[0] is None for p in (Q+Nn*1.2)],float)
  r2=np.random.default_rng(3); D=nz(r2.normal(size=(18,3))); D[:,1]=np.abs(D[:,1]); D=nz(D); hit=np.zeros(len(Q)); wt=np.zeros(len(Q)); O=(Q+Nn*.7).tolist()
  for d_ in D: c_=np.clip(Nn@d_,0,1); wt+=c_; tl=tuple(d_.tolist()); hit+=c_*np.array([1. if c<=0 else (BV.ray_cast(p,tl,40.)[0] is None) for p,c in zip(O,c_.tolist())])
  sk=np.clip(.12+.88*(hit/np.maximum(wt,1e-3)),0,1); return Q,Nn,G,rk,sv,sk
if __name__=='__main__':
  import time; t=time.time(); Q=mountains(int(sys.argv[1]) if len(sys.argv)>1 else 64000); np.savez(OUT+'/mount.npz',**dict(zip(('P','N','F','rk','sv','sk'),Q))); print('远山',len(Q[2]),'%.0fs'%(time.time()-t))
