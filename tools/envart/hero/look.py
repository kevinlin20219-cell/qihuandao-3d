#!/usr/bin/env python3
"""快看：不进游戏，按第一章的太阳和环境光直接画距离场。look.view(g, 相机位置, 看哪, 输出)，几秒一张。"""
import numpy as np, cv2
from sculpt import *; from paint import *
SUN=nz((-33,19,-19)).astype(np.float32); SC=np.array([1,.62,.34])*1.35; AS=np.array([.272,.362,.505])*1.25; AG=np.array([.195,.182,.140])*1.4
@njit(parallel=True,**J)
def march(D,lo,vox,o,d,tm):
  t=np.empty(len(d),np.float32); iv=1/vox; hi=(lo[0]+(D.shape[0]-1)*vox,lo[1]+(D.shape[1]-1)*vox,lo[2]+(D.shape[2]-1)*vox)
  for i in prange(len(d)):
    a=0.;b=tm
    for k in range(3):
      q=d[i,k] if abs(d[i,k])>1e-7 else 1e-7; u=(lo[k]-o[i,k])/q; v=(hi[k]-o[i,k])/q; a=max(a,min(u,v)); b=min(b,max(u,v))
    r=-1.
    if a<b:
      s=a+vox*.5
      while s<b:
        h=tri(D,lo,iv,o[i,0]+d[i,0]*s,o[i,1]+d[i,1]*s,o[i,2]+d[i,2]*s)
        if h<vox*.08: r=s; break
        s+=max(h*.8,vox*.25)
    t[i]=r
  return t
def view(g,cam,at,out,w=1000,h=640,fov=50.,sd=0.,ground=0.,foot=0.,flat=False,key=(-.55,.35,.6),tint=(.94,.885,.78),fade=None):
  cam=np.asarray(cam,float); f=nz(np.asarray(at,float)-cam); r=nz(np.cross(f,[0,1,0])); u=np.cross(r,f); k=np.tan(np.radians(fov)/2); X,Y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); d=f+X[...,None]*r*k*w/h+Y[...,None]*u*k; d=(d/np.linalg.norm(d,axis=-1,keepdims=True)).reshape(-1,3).astype(np.float32); o=np.repeat(cam[None].astype(np.float32),len(d),0)
  t=march(g.d,g.lo,g.v,o,d,99.); H=t>0; im=np.tile(np.array([.42,.55,.50]),(len(d),1))
  gd=(d[:,1]<-1e-3)&(ground>-5); tg=np.where(gd,(ground-cam[1])/np.where(gd,d[:,1],-1),1e9); gm=gd&(~H|(tg<t)); pg=o[gm]+d[gm]*tg[gm,None]; im[gm]=np.array([.12,.17,.05]); H&=~gm
  p=snap(g,o[H]+d[H]*t[H][:,None]); c,n,ao,mk=shade(g,p,sd,ground if ground>-5 else -99,foot=foot,key=key,tint=tint,fade=fade); c=mossy(c,n,ao,mk,p,sd)
  if flat: c=np.full_like(c,.4)
  sh=(march(g.d,g.lo,g.v,(p+n*g.v*3).astype(np.float32),np.repeat(SUN[None],len(p),0),30.)<0)*1.
  nl=np.clip(n@SUN,0,1)*sh; wrap=(n@SUN*.5+.5)**2; L=nl[:,None]*SC+(AG+(AS-AG)*(n[:,1:2]*.5+.5))*(ao*(.70+.55*wrap))[:,None]; im[H]=c*L
  im=im*1.0; im=(im*(2.51*im+.03))/(im*(2.43*im+.59)+.14); im=np.clip(im,0,1)**(1/2.2); cv2.imwrite(out,(im.reshape(h,w,3)[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,90])
