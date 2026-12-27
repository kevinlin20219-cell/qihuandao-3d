#!/usr/bin/env python3
"""第五章的绿树（sakura.py 调用）：和樱花树同一套长法——先长枝条，再顺着枝条放一小枝一小枝的叶子（bl_leaf6.py 拍的）。
K 榉树：枝条像倒着的扫帚往上撑开；M 圆冠阔叶树；N 大树，叶子分成一团团、层次分明。
近（1 米一枝）、中（1.5 米一团）、远（2.3 米一团，连树干都画成一片）。叶子的「开花先后」写成 255 做记号：永远长着，用绿叶的光照。"""
import numpy as np
from sak_trees import *
def keyaki(seed):
  r=np.random.default_rng(seed); S=Skel(.30); S.rng=r; H=8.6; R=3.5; tr=S.path([[0,-.7,0],[.05,.7,.02],[-.04,1.6,-.04],[.03,2.3,.03]]); nt=len(tr); a0=r.random()*6
  for k in range(7): a=a0+k*.898+r.uniform(-.2,.2); d=np.array([np.cos(a),0,np.sin(a)]); L=R*r.uniform(.50,.82); h=H*r.uniform(.66,.84); p=S.P[tr[-1-k%3]]; S.path([p,p+d*L*.22+[0,(h-p[1])*.36,0],p+d*L*.58+[0,(h-p[1])*.74,0]+r.normal(0,.12,3),p+d*L+[0,h-p[1],0]],tr[-1-k%3])
  f=S.P[tr[-1]]; S.path([f,f+[.1,2.2,-.1],f+[-.1,4.7,.1]],tr[-1])
  A=crown(r,2700,R,lambda q:H-2.1*q**2.4,lambda q:3.35-.35*q+(1-ss(0,.45,q))*1.6,lobes=.12,void=9,shell=.55,vr=(.50,1.0)); S.grow(A,lambda i:i>=nt and np.linalg.norm(S.P[i]-f)>1.0,2.1,.66,lambda p:np.array([0,.18,0]),r); return S.finish(.0095,.31)
def maru(seed):
  r=np.random.default_rng(seed); S=Skel(.28); S.rng=r; H=6.7; R=3.55; tr=S.path([[0,-.7,0],[-.08,.5,.03],[.06,1.1,-.04],[.02,1.7,0]]); nt=len(tr); a0=r.random()*6
  for k in range(6): limb(S,tr[-1-k%3],a0+k*1.047+r.uniform(-.2,.2),R*r.uniform(.60,.84),r.uniform(3.7,5.0),r,.48,.86,.12)
  f=S.P[tr[-1]]; S.path([f,f+[.15,1.7,.1],f+[.1,3.6,-.15]],tr[-1])
  A=crown(r,2600,R,lambda q:H-2.5*q**2.2,lambda q:2.55-.35*q+(1-ss(0,.4,q))*1.2,lobes=.15,void=8,shell=.6,vr=(.50,.95)); S.grow(A,lambda i:i>=nt and np.linalg.norm(S.P[i]-f)>.9,2.0,.62,lambda p:np.array([0,.12,0]),r); return S.finish(.0095,.33)
def tama(seed):
  """叶子一团一团：几根大枝各顶着自己的一团，中间看得见枝条和天"""
  r=np.random.default_rng(seed); S=Skel(.30); S.rng=r; tr=S.path([[-.10,-.7,0],[.02,.6,.05],[.16,1.4,-.03],[.08,2.2,.02]]); nt=len(tr); A=[]
  for a,L,h,R in((.3,2.5,4.6,1.55),(1.6,2.1,5.9,1.50),(2.9,2.6,4.9,1.60),(4.1,1.9,6.4,1.45),(5.3,2.4,5.2,1.55),(2.2,.5,7.9,1.75)):
    a+=r.uniform(-.2,.2); m=limb(S,tr[-1-int(r.integers(3))],a,L,h,r,.50,.88,.12); c=S.P[m[-1]]+[0,.25,0]; n=0
    while n<430:
      v=r.uniform(-1,1,3); q=np.linalg.norm(v*[1,1,1])
      if q>1 or v[1]<-.62 or r.random()>.30+.70*q: continue
      A.append(c+v*np.array([R,R*.80,R])*(1+.12*np.sin(v[0]*5+a))); n+=1
  S.grow(np.array(A),lambda i:i>=nt,1.9,.60,lambda p:np.array([0,.14,0]),r); return S.finish(.0095,.36)
GREEN=dict(K=lambda:keyaki(31),M=lambda:maru(37),N=lambda:tama(41))
def build(G):
  cards,join,wood,shade,SETS,roots=[G[k] for k in('cards','join','wood','shade','SETS','roots')]; st=SETS['l']; tk=G['ID']['tk0']
  for k,f in GREEN.items():
    S=f(); r=np.random.default_rng(ord(k)*11); fx=flexof(S,.8); rm=.030; one=lambda n:np.ones(n)
    C,Z,X,K=sprays(S,r,rm,.50,1.02,.0); D=Dens(C,Z*.8,h=.22,sig=.62); cen=C.mean(0)*[1,.84,1]; kw=dict(lo=.06,hi=.62)
    b=D.at(D.B,C); a,n=shade(D,C,cen,**kw); up=np.array([0,.18,0]); X=nz(X+up)
    Cf,Zf,Xf,Kf=clumps(C,Z,X,K,r,.70,1.22,np.median(Z**2)*1.4); af,nf=shade(D,Cf,cen,**kw); bi=D.at(D.B,Cf); q=bi>np.quantile(bi,.62)      # 里头垫一层暗的
    join('g'+k,[cards(k,C,Z,X,'s',st['s'],n,a,one(len(C)),fx[K],r),cards(k,(Cf-nf*.30)[q],Zf[q]*.9,Xf[q],'c',st['c'],nf[q],af[q]*.72,one(q.sum()),fx[Kf][q]*.6,r)])
    Xo=nz(Xf+nz(Cf-cen)*.6); join('g'+k+'M',[cards(k,Cf,Zf*1.04,Xo,'c',st['c'],nf,af,one(len(Cf)),fx[Kf]*.6,r)])
    Cu,Zu,Xu,Ku=clumps(C,Z,X,K,r,1.12,1.80,np.median(Z**2)*4.); au,nu=shade(D,Cu,cen,**kw); Xu=nz(Xu*.6+nz(Cu-cen)+np.random.default_rng(3).normal(0,.3,Cu.shape)); T=np.array([[0,.85,0],[0,2.75,0.],[.05,4.35,0]])
    join('g'+k+'F',[cards(k,Cu,np.minimum(Zu,2.38),Xu,'c',st['c'],nu,au,one(len(Cu)),fx[Ku]*.3,r),cards(k,T,np.array([2.38,2.0,1.8]),np.array([[0,1.,0]]*3),'s',[tk],np.array([[0,.3,1.]]*3),np.array([.62,.40,.34]),one(3),np.zeros(3),r)])
    base=S.r.max(); cut=.085; m=wood_mesh(S,cut,.055,[1500,420],k=.14,extra=roots(r,6,base*2.5,base*1.2,base*.44),groove=.012,seed=ord(k),rb=base*1.05); g=lambda i:fx[i]
    wood('gt'+k,[m[0],tubes(S,cut,.0125,lambda r_:6 if r_>.05 else 4 if r_>.028 else 3,g,tol=.04)],.2); wood('gt'+k+'M',[m[1],tubes(S,cut,.032,lambda r_:4 if r_>.05 else 3,g,tol=.09,minlen=.4)],.2)
