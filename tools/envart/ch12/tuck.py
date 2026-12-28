#!/usr/bin/env python3
"""把悬空的叶团往里靠（前三章的 hero1.py、hero2.py、hero3.py 拷完灌木以后调用）。
第四轮的灌木 shrA_b 顶上有一团叶子离下面 29 厘米，看着像浮在半空。这里只挪离得超过 gap 的叶团，挪到只差 5 厘米；通用精修修好以后这一步自然什么都不做。"""
import numpy as np
def tuck(M,names=('shrA_b','shrA_bF'),gap=.22):
  for k in names:
    if k not in M: continue
    m=M[k]; p=m['p'].copy(); par=list(range(len(p)))
    def fd(a):
      while par[a]!=a: par[a]=par[par[a]]; a=par[a]
      return a
    for a,b,c in m['i']: par[fd(a)]=fd(b); par[fd(b)]=fd(c)
    g=np.array([fd(i) for i in range(len(p))]); C=[np.where(g==q)[0] for q in np.unique(g)]; C=[c for c in C if len(c)>=4]
    S=lambda c: np.concatenate([p[c].mean(0)+(p[c]-p[c].mean(0))*s for s in(0,.35,.7)])   # 叶子不满格，四角是空的，只看靠里的点
    n=0
    for c in C:
      if p[c][:,1].mean()<.6: continue   # 贴着地的不用管
      a=S(c); o=np.concatenate([S(d) for d in C if d is not c]); D=a[:,None]-o[None]; d=np.sqrt((D**2).sum(-1)); i,j=np.unravel_index(d.argmin(),d.shape)
      if d[i,j]>gap: p[c]-=(D[i,j]*(1-.05/d[i,j])).astype(p.dtype); n+=1
    M[k]=dict(m,p=p)
    if n: print(k,'往里靠了',n,'团叶子')
  return M
