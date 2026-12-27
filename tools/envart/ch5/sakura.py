#!/usr/bin/env python3
"""第五章的樱花：花图 sak5.png（bl_sakura.py 拍好的格子拼成一张）、八种樱花树和回声巨树 sak5.bin。
先跑：bl_sakura.py（花）、sak_tex.py（树皮、木纹、落花）。树形在 sak_trees.py，长法在 tree6.py。
每种树近、中、远三档，都从同一副枝条上来：
  近 = 一把一把的花（0.27 米）加几枝整枝的花，细枝都做出来；中 = 一小枝一小枝（0.62 米，顺着枝条放）；远 = 一团（1 米）。
花卡片一张只存 18 字节，读进来再展开成四个点（src/level/ch5_sakura.ts 的 read）；木头一个点 20 字节。"""
import numpy as np, cv2, json, os, struct, sys, time
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/e5'); sys.path.insert(0,D); from sak_trees import *
# ---------------------------------------------------------------- 花图
W=2048; WH=2560; im=np.zeros((WH,W,3),np.float32); al=np.zeros((WH,W),np.float32); CELL=[]; ID={}
def cell(n,x,y,w,h):
  a=cv2.imread(f'{OUT}/bl6/{n}.png',-1).astype(np.float32)/255; k=a[...,3:]; q=cv2.resize(np.dstack([a[...,:3]*k,k]),(w,h),interpolation=cv2.INTER_AREA); A=q[...,3]; C=q[...,:3]/np.maximum(A,1e-3)[...,None]
  m=np.ones((h,w),np.float32); m[:3]=m[-3:]=0; m[:,:3]=m[:,-3:]=0; A=A*cv2.GaussianBlur(m,(0,0),1.2)      # 格子边上留一圈空，缩小时不串到隔壁
  if n[1] in'sc' and n[0]!='z': A[:,:3]=0
  f=C*A[...,None]; o=C.copy(); wt=A.copy(); g=A[...,None]>.35                                              # 透明处填周围花的颜色，远处不出白边黑边
  for s in(3,9,27): b=cv2.GaussianBlur(f,(0,0),s); bw=cv2.GaussianBlur(A,(0,0),s)[...,None]; o=np.where(g,o,b/np.maximum(bw,1e-5)); g=g|(bw>.02)
  o=np.where(g,o,C[A>.9].mean(0)); im[y:y+h,x:x+w]=np.clip(o,0,1); al[y:y+h,x:x+w]=np.clip(A*1.10-.02,0,1); ID[n]=len(CELL); CELL.append([x,y,w,h])
LAY=[[f'sb{i}' for i in range(8)],[f'sb{i}' for i in range(8,12)]+[f'yb{i}' for i in range(4)],['yb4','yb5']+[f'mb{i}' for i in range(6)],[f'zb{i}' for i in range(4)]+['ss0','ss1'],['ss2','ys0','ys1','ms0'],['ms1','zs0','zs1','sc0'],['sc1','yc0','mc0','zc0'],['ss3','ss4','ss5','ss6'],['ls0','ls1','ls2','ls3'],['lc0','lc1','tk0','bb0','bb1']]
def trunk_cell():
  """远处绿树的树干：一条画好的树皮，根在左、梢在右"""
  y,x=np.mgrid[0:512,0:1024].astype(np.float32); u=x/1024; w=(.46-.10*u)*512/2; c=256+0*u; t=(y-c)/w; k=np.clip((1-np.abs(t))*w/2.5,0,1); r=np.random.default_rng(4); n=cv2.resize(r.random((64,40)).astype(np.float32),(1024,512),interpolation=cv2.INTER_CUBIC); v=(.30+.26*n)*(.62+.38*np.sqrt(np.clip(1-t*t,0,1))); q=np.dstack([v*.70,v*.82,v*1.05,k]); cv2.imwrite(OUT+'/bl6/tk0.png',(np.clip(q,0,1)*255).astype(np.uint8))
trunk_cell()
for j,row in enumerate(LAY):
  x=0
  for n in row: w=256 if n[1]=='b' else 512; cell(n,x,j*256,w,256); x+=w
cv2.imwrite(OUT+'/sak5.png',np.clip(np.dstack([im,al])*255+.5,0,255).astype(np.uint8)); cv2.imwrite(OUT+'/sak5_prev.jpg',(np.clip(im*al[...,None]+np.array([.72,.62,.55])*(1-al[...,None]),0,1)*255).astype(np.uint8))
SETS={k:dict(b=[ID[n] for n in ID if n[:2]==k+'b'],s=[ID[n] for n in ID if n[:2]==k+'s'],c=[ID[n] for n in ID if n[:2]==k+'c']) for k in 'symzl'}
# ---------------------------------------------------------------- 装成模型
ML={}; i8=lambda a:np.clip(np.round(np.asarray(a)*127),-127,127).astype(np.int8); u8=lambda a:np.clip(np.round(np.asarray(a)*255),0,255).astype(np.uint8); SZ=2.4; PQ=1/1800.
def cards(name,C,Z,X,kind,cells,nrm,ao,thr,flex,r,deep=False):
  """kind b 一把（永远正对镜头，稍微转一点）；s、c 顺着枝条放"""
  n=len(C); ci=np.asarray(cells)[r.integers(len(cells),size=n)]; zb=np.asarray(SETS['z'][kind])[r.integers(len(SETS['z'][kind]),size=n)]; ax=np.zeros((n,3)) if kind=='b' else X; fl=np.maximum(flex,.008)*(-1 if deep else 1)
  return dict(k='c',n=n,p=np.round(C/PQ).astype('<i2'),a=np.concatenate([i8(nrm),i8(fl)[:,None]],1),x=np.concatenate([i8(ax),np.zeros((n,1),np.int8)],1),c=np.stack([u8(ao),u8(Z/SZ),u8(thr),u8(r.random(n))],1),t=np.stack([ci+64*(r.random(n)<.5)*(kind=='b'),zb],1).astype(np.uint8))
def join(name,L):
  L=[q for q in L if q is not None and q['n']]; ML[name]=dict(k='c',n=sum(q['n'] for q in L),**{f:np.concatenate([q[f] for q in L]) for f in 'paxct'}); print(name,ML[name]['n'],'张')
def wood(name,parts,big=0.):
  """木头：parts = wood_mesh / tubes 的结果"""
  L=[q for q in parts if q is not None]; p=np.concatenate([q['p'] for q in L]); n=np.concatenate([q['n'] for q in L]); x=np.concatenate([q['ax'] for q in L]); ao=np.concatenate([q['ao'] for q in L]); arc=np.concatenate([q['arc'] for q in L]); rad=np.concatenate([q['rad'] for q in L]); fx=np.concatenate([q.get('fx',np.zeros(len(q['p']))) for q in L]); th=np.concatenate([q['th'] for q in L]); I=[];o=0
  for q in L: I.append(q['i']+o); o+=len(q['p'])
  I=np.concatenate(I).astype(int); bad=np.linalg.norm(np.nan_to_num(n),axis=1)<.5; n[bad]=[0,1,0]; print(name,len(I),'面',len(p),'点','补朝向 %d'%bad.sum())
  ML[name]=dict(k='w',n=len(p),i=I,p=np.concatenate([np.round(p/PQ).astype('<i2'),np.round(np.clip(arc,0,30)*1000).astype('<i2')[:,None]],1),a=np.concatenate([i8(n),i8(np.clip(fx,0,1))[:,None]],1),x=np.concatenate([i8(nz(x)),i8(th[:,:1])],1),c=np.stack([u8(ao),u8(np.clip(rad/1.5,0,1)**.5),u8(big+0*ao),u8(th[:,1]*.5+.5)],1))
def bloomorder(C,D,r):
  """开花的先后：外面的先开，里面的后开，夹一点随机"""
  s=D.sky(C,2.,.8); s=(s-s.min())/(np.ptp(s)+1e-6); return np.clip(.10+.78*(.55*r.random(len(C))+.45*(1-s)),0,1)
LOBE=[None]
def shade(D,C,cen,lo=.10,hi=.72):
  a=np.clip((D.sky(C)-lo)/(hi-lo),0,1); a=.16+.84*a**.9; n=D.normal(C,cen)
  if LOBE[0] is not None:                                  # 分团的树：每团自己上浅下深，团和团之间一道暗缝
    m,q,t,q2=lobe_of(LOBE[0],C); n1=nz(m*.82+n*.18); a1=(.30+.70*a)*(.46+.54*ss(-1.05,.70,t))*(.45+.55*ss(.50,.98,q))*(.60+.40*ss(1.0,1.50,q2)); a1=np.clip(a1*1.06,.05,1); w=ss(1.55,1.15,q); a=a1*w+a*(1-w); n=nz(n1*w[:,None]+n*(1-w[:,None]))   # 垂下来的长枝不在团上，照旧
  return a,n
def roots(r,n,R,h,rr):
  """树根：贴着地往外爬，越远越细，钻进土里"""
  o=[]
  for k in range(n):
    a=k*6.283/n+r.uniform(-.25,.25); L=R*r.uniform(.75,1.25); q=[np.array([np.cos(a+.25*t*np.sin(k*3))*L*t,h*(1-t)**2.2-.16*t,np.sin(a+.25*t*np.sin(k*3))*L*t]) for t in np.linspace(0,1,6)]; w=rr*r.uniform(.8,1.15)*(1-np.linspace(0,1,6)*.72); o+=[(q[i],q[i+1],w[i],w[i+1],.17,'r') for i in range(5)]
  return o
def fill(k,D,C,Z,X,K,r,cell,size,cc,cen,fx,far=0.):
  """树冠厚的地方，里头垫一层暗一点的花团：从缝里看进去还是花，不是一个个小黑洞"""
  Ci,Zi,Xi,Ki=clumps(C,Z,X,K,r,cell,size,np.median(Z**2)*6.); b=D.at(D.B,Ci); m=b>np.quantile(b,.38); Ci,Zi,Xi,Ki=Ci[m],Zi[m],Xi[m],Ki[m]; Ci=Ci-D.normal(Ci,cen)*size*.16; a,n=shade(D,Ci,cen); return cards(k,Ci,Zi*.92,Xi,'c',cc,n,a*.80,bloomorder(Ci,D,r),fx[Ki]*.7,r)
PIPE={}
def species(k):
  t0=time.time(); S=SPEC[k](); r=np.random.default_rng(ord(k)*7); hang=k=='D'; fam=dict(E='y',F='m').get(k,'s'); st=SETS[fam]; fx=flexof(S,2.6 if hang else 1.)
  if hang: fx=np.clip(fx*np.clip((3.9-S.P[:,1])/2.2,.15,1),0,1)
  # 花把：近处。老一点的短枝上零星几朵
  rm=.0125 if hang else .017; C,Z,X,K=bunches(S,r,rm,.105 if hang else .135,(.14,.21) if hang else dict(E=(.27,.35),F=(.24,.31)).get(k,(.25,.33)),.03 if hang else .06)
  if hang: tq=S.tip[K]; m=(r.random(len(K))<np.clip(.42+.34*np.clip(tq/1.4,0,1),0,1))&(np.sin(tq*8.6+S.P[K][:,0]*17+S.P[K][:,2]*11)>-.45); C=C+r.normal(0,.030,C.shape)*[1,.4,1]; C,Z,X,K=C[m],(Z*np.clip(.66+.42*np.clip(tq/1.3,0,1),.6,1.05))[m],X[m],K[m]
  Cs,Zs,Xs,Ks=sprays(S,r,rm,.62 if not hang else .42,.60 if not hang else .33,.45 if not hang else .48)
  if hang: Zs=Zs*np.clip(.60+.46*np.clip(S.tip[Ks]/1.5,0,1),.55,1.05)
  if hang:                                                 # 往上拱的那几根枝上也开满短枝花，不露一截光杆
    Cq,Zq,Xq,Kq=sprays(S,r,.050,.26,.50,.12); mq=S.r[Kq]>rm*.9; Cs,Zs,Xs,Ks=np.vstack([Cs,Cq[mq]+[0,.03,0]]),np.r_[Zs,Zq[mq]],np.vstack([Xs,Xq[mq]]),np.r_[Ks,Kq[mq]]
  LOBE[0]=S if hasattr(S,'lobes') else None; sk=None
  if LOBE[0]:
    from scipy.spatial import cKDTree
    m=r.random(len(C))<(.55 if not hang else .80); C,Z,X,K=C[m],Z[m],X[m],K[m]; Ck,Zk,Xk=skin(S,r,.215,(.29,.40)); Kk=cKDTree(S.P).query(Ck)[1]; sk=len(C); C,Z,X,K=np.vstack([C,Ck]),np.r_[Z,Zk],np.vstack([X,Xk]),np.r_[K,Kk]
  D=Dens(np.vstack([C,Cs]),np.concatenate([Z,Zs*.7])); cen=C.mean(0)*[1,.86,1]; L=[]
  a,n=shade(D,C,cen); L.append(cards(k,C,Z,X,'b',st['b'],n,a,bloomorder(C,D,r),fx[K],r,hang))
  if len(Cs): a,n=shade(D,Cs,cen); L.append(cards(k,Cs,Zs,Xs,'s',st['s'],n,a,bloomorder(Cs,D,r),fx[Ks],r,hang))
  tk=np.where((S.r>.030)&(S.r<.13)&(S.P[:,1]>1.0)&(np.array(S.par)>=0))[0]; tk=tk[r.random(len(tk))<.24]                   # 老枝上直接冒出来的一小撮
  if len(tk) and not hang: Ct=S.P[tk]+nz(r.normal(0,1,(len(tk),3)))*(S.r[tk]+.035)[:,None]; a,n=shade(D,Ct,cen); L.append(cards(k,Ct,r.uniform(.15,.21,len(tk)),Ct,'b',st['b'],n,a,bloomorder(Ct,D,r),fx[tk]*0,r))
  if not hang: L.append(fill(k,D,C,Z,X,K,r,.60,.98,st['c'],cen,fx))
  join('sk'+k,L)
  Cm,Zm,Xm,Km=sprays(S,r,rm*1.1,.33 if not hang else .36,.64 if not hang else .33,0. if not hang else .42); Zm=Zm*(np.clip(.60+.44*np.clip(S.tip[Km]/1.5,0,1),.55,1.04) if hang else 1.);
  if hang: Cm,Zm,Xm,Km=np.vstack([Cm,Cq[mq]+[0,.03,0]]),np.r_[Zm,Zq[mq]*1.1],np.vstack([Xm,Xq[mq]]),np.r_[Km,Kq[mq]]
  a,n=shade(D,Cm,cen); extra=None
  if sk is not None:                                       # 中景：团的表面换成大一点的整团花
    Ck2,Zk2,Xk2=skin(S,r,.40 if not hang else .50,(.66,.86) if not hang else (.74,.94)); a2,n2=shade(D,Ck2,cen); extra=cards(k,Ck2,Zk2,Xk2,'c',st['c'],n2,a2,bloomorder(Ck2,D,r),fx[cKDTree(S.P).query(Ck2)[1]],r); m=r.random(len(Cm))<(.45 if not hang else .68); Cm,Zm,Xm,Km,a,n=Cm[m],Zm[m],Xm[m],Km[m],a[m],n[m]
  join('sk'+k+'M',[extra,None if hang else fill(k,D,C,Z,X,K,r,.95,1.30,st['c'],cen,fx),cards(k,Cm,Zm,Xm,'s',st['s'],n,a,bloomorder(Cm,D,r),fx[Km],r,hang),cards(k,C[::3],Z[::3]*1.15,X[::3],'b',st['b'],*shade(D,C[::3],cen)[::-1],bloomorder(C[::3],D,r),fx[K[::3]],r,hang) if hang else fill(k,D,C,Z,X,K,r,.66,1.05,st['c'],cen,fx)])
  Cf,Zf,Xf,Kf=clumps(np.vstack([C,Cs]),np.concatenate([Z,Zs*.8]),np.vstack([X,Xs]),np.concatenate([K,Ks]),r,.62 if not hang else .46,1.05 if not hang else .62,np.median(Z**2)*6.); a,n=shade(D,Cf,cen); Xf=nz(Xf+nz(Cf-cen)*.5); join('sk'+k+'F',[None if hang else fill(k,D,C,Z,X,K,r,.95,1.35,st['c'],cen,fx),cards(k,Cf,Zf,Xf,'c',st['c'],n,a,bloomorder(Cf,D,r),fx[Kf]*.6,r,hang)])
  # 木头：树干主枝一整块，细枝接管子
  base=S.r.max(); rt=roots(r,6 if k!='H' else 5,base*2.6,base*1.25,base*.46) if sk is None else roots(r,7,base*3.1,base*1.05,base*.50)+(braid(S,base,r) if k not in 'DH' else []); cut=.045 if k!='H' else .030; m=wood_mesh(S,cut,(.036 if k!='G' else .042) if sk is None else .028,[(4600 if k!='H' else 1900) if sk is not None else 3000,700,210],k=.07,extra=rt,groove=.018 if k!='H' else .006,seed=ord(k),rb=base*1.05,fz=1.15 if sk is None else .50); f=lambda i:fx[i]
  wood('skt'+k,[m[0],tubes(S,cut,0. if sk is None else .012,lambda r_:6 if r_>.030 else 4 if r_>.018 else 3,f,tol=.0125)],0. if sk is None else .05); wood('skt'+k+'M',[m[1],tubes(S,cut,.0085 if not hang else .0046,lambda r_:5 if r_>.022 else 3,f,keep=1,minlen=.3,tol=.030)],0. if sk is None else .05); wood('skt'+k+'F',[m[2],tubes(S,cut,.019,lambda r_:3,f,keep=1,minlen=.5,tol=.06)])
  if hasattr(S,'pl'):                                      # 挂竹管的横枝：红绳系在哪、枝有多粗
    x=dict(A=.95/1.45,B=.90/1.45,C=.9657/1.4)[k]; q=np.array(S.pl); q=q[S.P[q][:,1]>2.2]; o=np.argsort(S.P[q][:,0]); X=S.P[q][o]; PIPE[k]=[round(x,4),*[round(float(np.interp(x,X[:,0],v)),4) for v in(X[:,1],X[:,2],S.r[q][o])]]     # 竹管正上方那一点：x、高、偏、半径
  print(k,'%.1f 秒'%(time.time()-t0),flush=True)
if __name__=='__main__':
  for k in SPEC: species(k)
  import sak_big; sak_big.build(globals())
  import sak_green; sak_green.build(globals())
  json.dump(PIPE,open(OUT+'/pipe_limb.json','w')); print('横枝',PIPE)
  hd={'cell':CELL,'pq':PQ,'sz':SZ,'wh':[W,WH]}; bl=[]; off=0
  for n,m in ML.items():
    q=b''.join(m[f].tobytes() for f in ('pact'if 0 else 'p'))
    q+=b'\0'*(-len(q)%4); q+=m['a'].tobytes()+m['x'].tobytes()+m['c'].tobytes()
    if m['k']=='c': q+=m['t'].tobytes(); hd[n]=['c',off,m['n']]
    else: assert m['n']<65536; q+=m['i'].astype('<u2').tobytes(); hd[n]=['w',off,m['n'],m['i'].size]
    q+=b'\0'*(-len(q)%4); bl.append(q); off+=len(q)
  j=json.dumps(hd,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(OUT+'/sak5.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('sak5.bin',off//1024,'KB')
