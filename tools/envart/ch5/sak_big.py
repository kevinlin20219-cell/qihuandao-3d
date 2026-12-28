#!/usr/bin/env python3
"""回声巨树（sakura.py 调用）：六股拧在一起的老树干、贴地的板根；五根大枝各分两叉，再一路分到细梢；树冠一层一层，外圈垂下几帘长花枝。
树根和舞台边三条大根的位置跟碰撞一致，不要挪。"""
import numpy as np
from sak_trees import *
def skeleton(r):
  S=Skel(.42); S.zigm=.012; S.zig=.10; S.rng=r; tr=S.path([[0,-.9,0],[.05,1.5,.05],[-.05,3.4,-.05],[.0,5.0,0]]); nt=len(tr); a0=.95; tips=[]; LB=[]
  for k in range(5):                                       # 五根大枝，出树干的高低不一样，各自再分两叉
    a=a0+k*1.2566+r.uniform(-.12,.12); d=np.array([np.cos(a),0,np.sin(a)]); st=tr[-1-(k*2)%3]; p=S.P[st]; L=r.uniform(3.3,4.1); h=r.uniform(9.5,10.4) if k%2 else r.uniform(10.2,11.0); m=S.path([p,p+d*L*.30+[0,(h-p[1])*.42,0],p+d*L*.72+[0,(h-p[1])*.78,0]+r.normal(0,.18,3),p*[0,0,0]+d*L+[0,h,0]],st); LB.append((*(d*L*1.02+[0,h+1.35,0]),2.25,1.52))
    for sg in(-1,1):
      b=a+sg*r.uniform(.30,.52); g=np.array([np.cos(b),0,np.sin(b)]); i=m[int(len(m)*r.uniform(.52,.80))]; q=S.P[i]; l=r.uniform(3.0,4.4); e=r.uniform(9.7,10.6) if sg<0 else r.uniform(10.6,11.9); tips+=S.path([q,q+g*l*.35+[0,(e-q[1])*.55,0],q+g*l*.72+[0,(e-q[1])*.98,0]+r.normal(0,.2,3),q+g*l+[0,e-q[1]-.35,0]],i); u=1.+.10*np.sin(k*2.1+sg); LB.append((*(q+g*l*1.02)[[0]],e+.35,*(q+g*l*1.02)[[2]],(2.30 if sg<0 else 2.0)*u,(1.48 if sg<0 else 1.34)*u))
  t=S.P[tr[-1]]; S.path([t,t+[.25,2.4,.1],t+[-.1,5.2,-.2],t+[.2,7.4,.1]],tr[-1])
  LB+=[(.2,13.15,.1,2.15,1.35),(1.9,12.45,1.2,1.75,1.15),(-1.8,12.35,-.9,1.85,1.2)]
  for j in range(12):                                      # 伞边上哪儿空就补一团：远看是一把撑满的伞
    a=.2+j*.5236; c=np.array([np.cos(a)*7.2,10.15+.55*np.sin(j*2.3),np.sin(a)*7.2])
    if min(np.linalg.norm((np.array(q[:3])-c)*[1,.8,1]) for q in LB)<1.95: continue
    LB.append((*c,2.05,1.34)); P_=np.array(S.P); k_=int(np.argmin(np.linalg.norm(P_-c*[.55,.86,.55],axis=1))); p=S.P[k_]; S.path([p,(p+c)/2+[0,-.25,0],c-[0,.5,0]],k_)
  S.lobes=np.array(LB,float); print('巨树 花团',len(LB)); A=[]     # 花团：五根大枝头上各一团、十根二枝头上各一团、顶上三团；团和团之间看得见枝和天
  for x,y,z,a,b in LB: n=int(62*a*a); d=nz(r.normal(0,1,(n,3))); A.append(np.array([x,y,z])+d*(r.uniform(.35,.97,n)[:,None]**.7)*[a,b,a])
  A=np.vstack(A)
  S.grow(A,lambda i:i>=nt and S.P[i][1]>8.3 and min(np.linalg.norm((S.P[i]-q[:3])/[q[3],q[4],q[3]]) for q in S.lobes)<1.3,2.6,.74,lambda p:np.array([0,.10,0]) if np.hypot(p[0],p[2])<5.4 else np.array([0,-.12,0]),r,iters=90); n1=len(S.P)
  # 外圈的长花枝：十几帘，每帘几条，长短差两三倍；正南（舞台这边）只留短的
  P=np.array(S.P); par=np.array(S.par); leafs=[i for i in range(n1) if i not in set(par)]; lf=np.array([i for i in leafs if 4.6<np.hypot(P[i][0],P[i][2])<9.6 and P[i][1]<11.]); c=0; hang=set()
  for g in range(15):
    a=g*.4189+r.uniform(-.16,.16)+.35; south=np.clip((np.sin(a)-.35)/.4,0,1); w=np.abs((np.arctan2(P[lf][:,2],P[lf][:,0])-a+np.pi)%(2*np.pi)-np.pi); cand=lf[w<.21]; cand=r.permutation(cand)[:int(r.integers(5,12))]
    for i in cand:
      p=P[i]; l=(.9+3.9*r.random()**2.0)*(1-.70*south); l=min(l,p[1]-2.8)
      if l<.7: continue
      o=nz(p*[1,0,1])*r.uniform(.15,.45); w_=r.normal(0,.07,3)*[1,0,1]; n0=len(S.P); st=S.step; S.step=.34; S.path([p,p+o*.7+[0,-.16,0],p+o+w_+[0,-.16-l*.45,0],p+o*1.1-w_*.7+[0,-l,0]],int(i)); S.step=st; hang|=set(range(n0,len(S.P))); c+=1
  S.taper=.44; S.finish(.0105,1.08,ex=2.3); print('巨树 节',len(S.P),'长花枝',c); return S,hang
def build(G):
  cards,join,wood,shade,bloomorder,SETS,fill=[G[k] for k in('cards','join','wood','shade','bloomorder','SETS','fill')]; r=np.random.default_rng(77); S,hang=skeleton(r); G['LOBE'][0]=S; hg=np.zeros(len(S.P),bool); hg[list(hang)]=True; st=SETS['s']
  fx=np.clip(.16*np.exp(-S.r/.03),0,1); fx[hg]=np.clip(.12+.75*(1-S.tip[hg]/3.2),.1,.95)
  # ---- 树干：六股老干、板根、舞台边三条大根、树瘤（位置照旧）----
  X=[]; rr=np.random.default_rng(77); line=lambda P,R_,k,*m:[X.append((P[j],P[j+1],R_[j],R_[j+1],k,*m)) for j in range(len(P)-1)]
  for k in range(6): t=np.linspace(0,1,12); a=k*1.047+.3+t*1.15; q=(1.28*(1-t)**1.25+.50)*(1+.10*np.sin(t*7+k)); line(np.stack([np.cos(a)*q,-.9+t*7.0,np.sin(a)*q],1),np.linspace(1.02,.30,12)*(1+.12*np.sin(t*9+k*2)),.42)
  for k in range(10):
    a=k*.6283+rr.uniform(-.14,.14); L=rr.uniform(3.0,4.6); t=np.linspace(0,1,10); wb=a+.32*np.sin(t*4+k)*t; q=1.0+L*t; y=1.35*(1-t)**2.6-.28*t; P=np.stack([np.cos(wb)*q,y,np.sin(wb)*q],1); line(P,np.linspace(.62,.13,10),.5,'r')
    if k%2==0: a2=wb[5]+.5; line(np.stack([P[5,0]+np.cos(a2)*t*1.6,P[5,1]*(1-t)-.22*t,P[5,2]+np.sin(a2)*t*1.6],1),np.linspace(.26,.09,10),.25,'r')
  for x_,z_ in((-6.2,3.8),(0,5.1),(6.2,3.8)): t=np.linspace(0,1.16,14); e=np.array([x_,0,z_]); L_=np.linalg.norm(e); d=e/L_; w_=np.cross([0,1,0],d); q=1.2+(L_-1.2+.35)*t; P=np.outer(q,d)+np.outer(.16*np.sin(t*7+x_),w_); P[:,1]=.95*np.clip(1-t,0,1)**2.2+.06-.10*t**3+.05*np.sin(t*9+x_); sk=ss(.80,1.16,t); P[:,1]-=.34*sk; line(P,(.60-.20*t-.08*np.minimum(t,1)**4)*(1-.80*sk),.45,'r')           # 根梢收尖，钻进土里
  for a,y,q,s in((.4,2.6,1.7,.55),(2.2,3.6,1.45,.48),(3.5,1.9,1.9,.6),(4.6,4.4,1.3,.42),(5.6,3.1,1.6,.5)): c_=np.array([np.cos(a)*q,y,np.sin(a)*q]); X.append((c_,c_+[.05,.1,0],s,s*.8,.35))
  m=wood_mesh(S,.17,.105,[13000,3600],k=.34,extra=X,groove=.045,seed=3,pad=1.2,cut=-.75,rb=1.75); f=lambda i:fx[i]
  wood('bigT',[m[0],tubes(S,.17,0.,lambda r_:10 if r_>.10 else 7 if r_>.05 else 5 if r_>.022 else 3,f,tol=.03)],1.); wood('bigTF',[m[1],tubes(S,.17,.030,lambda r_:6 if r_>.08 else 4,f,keep=1,minlen=.8,tol=.10)],1.)
  # ---- 花 ----
  thin=~hg; rm=.040; Sx=S; old=S.r.copy(); S.r=np.where(hg,9.,old); C,Z,Xb,K=bunches(S,r,rm,.30,(.32,.46),.13); Cs,Zs,Xs,Ks=sprays(S,r,rm,.36,.86); S.r=np.where(hg,old,9.); Ch,Zh,Xh,Kh=bunches(S,r,.05,.13,(.19,.29),.04); Cv,Zv,Xv,Kv=sprays(S,r,.05,.44,.62,.06); S.r=old; Zv=Zv*np.clip(.56+.50*np.clip(S.tip[Kv]/2.0,0,1),.5,1.06); Zv=Zv*(.62+.72*np.modf(np.abs(np.sin(np.round(Cv[:,0]*2.2)*12.9+np.round(Cv[:,2]*2.2)*78.2)*43.7))[0])   # 有粗有细，不像一根根绳子
  tq=S.tip[Kh]; Zh=Zh*np.clip(.48+.60*np.clip(tq/2.0,0,1),.45,1.08); m=r.random(len(Kh))<np.clip(.10+.40*np.clip(tq/1.8,0,1),0,1); Ch,Zh,Xh,Kh=Ch[m],Zh[m],Xh[m],Kh[m]; D=Dens(np.vstack([C,Cs,Ch,Cv]),np.concatenate([Z,Zs*.7,Zh,Zv*.6]),h=.30,sig=.95); cen=np.array([0,9.6,0.]); kw=dict(lo=.08,hi=.70)
  mk=r.random(len(C))<.50; C,Z,Xb,K=C[mk],Z[mk],Xb[mk],K[mk]; mk=r.random(len(Cs))<.55; Cs,Zs,Xs,Ks=Cs[mk],Zs[mk],Xs[mk],Ks[mk]; Tq=cKDTree(S.P); C5,Z5k,X5=skin(S,r,.64,(1.04,1.34)); K5=Tq.query(C5)[1]; C6,Z6,X6=skin(S,r,1.02,(1.75,2.15)); K6=Tq.query(C6)[1]   # 花团表面铺一层整团的花
  # 大枝伸进花团的那一段：顺着枝条长一簇簇花，越往上越密，把枝条包住——不然枝条像齐齐断在花团下面
  ng=np.array([i for i in range(len(S.P)) if not hg[i] and .045<S.r[i]<.60 and 8.2<S.P[i][1]<12. and S.par[i]>=0]); C7=[];Z7=[];X7=[];K7=[]
  for i in ng:
    p=np.array(S.P[i]); q=np.array(S.P[S.par[i]]); t_=nz(p-q); u0=nz(np.cross(t_,[.3,.1,1.])); v0=np.cross(t_,u0); w_=ss(8.2,9.3,p[1]); m_=int(round((3+10*w_)*(.6+1.6*min(S.r[i],.30)/.30)*.8))
    for j in range(m_):
      if r.random()>.05+1.1*w_: continue
      a=r.uniform(0,6.283); d=u0*np.cos(a)+v0*np.sin(a); C7.append(p+(q-p)*r.random()+d*(S.r[i]*.92+r.uniform(.02,.16+.22*w_))); Z7.append(r.uniform(.42,.62)+.30*w_*r.random()); X7.append(nz(d*.8+t_*.7+[0,-.25,0])); K7.append(i)
  for i in range(len(S.P)):                                 # 再往下一段：枝条边上零星几小簇，花和枝的交界参差不齐，不是一刀切
    p=np.array(S.P[i])
    if hg[i] or S.par[i]<0 or not(.05<S.r[i]<.55 and 6.9<p[1]<8.5): continue
    q=np.array(S.P[S.par[i]]); t_=nz(p-q); u0=nz(np.cross(t_,[.3,.1,1.])); v0=np.cross(t_,u0)
    for j in range(3):
      if r.random()>.10+.42*ss(6.9,8.3,p[1]): continue
      a=r.uniform(0,6.283); d=u0*np.cos(a)+v0*np.sin(a); C7.append(p+(q-p)*r.random()+d*(S.r[i]*.80+.03)); Z7.append(r.uniform(.22,.36)); X7.append(nz(d*.8+t_*.7)); K7.append(i)
  C7=np.array(C7); Z7=np.array(Z7); X7=np.array(X7); K7=np.array(K7); print('枝上的花簇',len(C7))
  D0=D.sky; D.sky=lambda p,reach=6.,k=.42:sum(D0(p+o,reach,k) for o in([0,0,0],[.2,.1,-.2]))/2
  L=[]
  for q,z,x,k_,kd in((C,Z,Xb,K,'b'),(Cs,Zs,Xs,Ks,'s'),(Ch,Zh,Xh,Kh,'b'),(Cv,Zv,Xv,Kv,'s'),(C5,Z5k,X5,K5,'c'),(C7,Z7,X7,K7,'b')): a,n=shade(D,q,cen,**kw); a=np.maximum(a,.62) if q is Ch or q is Cv else a; L.append(cards('big',q,z,x,kd,st[kd],n,a,bloomorder(q,D,r),fx[k_],r))
  Z5=np.concatenate([Z,Zs*.8]); L.append(fill('big',D,np.vstack([C,Cs]),Z5,np.vstack([Xb,Xs]),np.concatenate([K,Ks]),r,1.0,1.55,st['c'],cen,fx)); join('bigC',L); Cf,Zf,Xf,Kf=clumps(np.vstack([C,Cs]),np.concatenate([Z,Zs*.8]),np.vstack([Xb,Xs]),np.concatenate([K,Ks]),r,1.05,1.75,np.median(Z**2)*6.); a,n=shade(D,Cf,cen,**kw); Xf=nz(Xf+nz(Cf-cen)*.5); Cg,Zg,Xg,Kg=clumps(Cv,Zv,Xv,Kv,r,.55,.80,np.median(Zv**2)*1.6); a2,n2=shade(D,Cg,cen,**kw)
  a6,n6=shade(D,C6,cen,**kw); a7,n7=shade(D,C7,cen,**kw); join('bigCF',[cards('big',C7[::3],Z7[::3]*1.5,X7[::3],'c',st['c'],n7[::3],a7[::3],bloomorder(C7[::3],D,r),fx[K7[::3]],r),cards('big',C6,Z6,X6,'c',st['c'],n6,a6,bloomorder(C6,D,r),fx[K6],r),cards('big',Cf[::2],Zf[::2],Xf[::2],'c',st['c'],n[::2],a[::2],bloomorder(Cf[::2],D,r),fx[Kf[::2]],r),cards('big',Cg,Zg*.8,np.tile([0,-1.,0],(len(Cg),1)),'s',st['s'],n2,np.maximum(a2,.62),bloomorder(Cg,D,r),fx[Kg],r)])
