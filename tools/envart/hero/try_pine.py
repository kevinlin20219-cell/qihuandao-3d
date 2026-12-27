#!/usr/bin/env python3
"""把针叶树放进第一章、第四章试摆：接在 try_tree.py 后面跑，先打 try_pine.patch。
原来的 pine 按原布点换成 firA / firA_b / pinA；第一章另在几棵大树脚下加 firD 小杉（原来没有）。碰撞不动。"""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import heropack,numpy as np,try_ch1 as C1
S=H+'/../../../site/models/'; T=S+'hero_v1/pines.wasm'
print(len(heropack.take(T,S+'ch1_env/common.wasm',['fir*','pinA*'])),'个拷进第一章',len(heropack.take(T,S+'ch4_env/models.wasm',['fir*','pinA*'])),'个拷进第四章')
# 试看台：近处原来没有针叶树，挑两块开阔地摆几棵，新旧模型站同样的位置（只为拍图，接进章节时不要）
def stage(c,L,old):
  f=S+c+'_env/place.wasm'; P=C1.rd(open(f,'rb').read() if c=='ch1' else C1.git('site/models/ch4_env/place.wasm')); A=np.concatenate([P[k] for k in P]); X=C1.xyz(A)
  for x,z,v,s in L:
    for k in(*(k for k in P if k.startswith(('che','bigc','sak'))),'oak','cherry','birch','broad','young','maple','oakF','pine'):   # 站位两米内的别的树挪开
      if k in P: q=C1.xyz(P[k]); P[k]=P[k][np.hypot(q[:,0]-x,q[:,2]-z)>(6 if c=='ch4' else 3.2)]
  for x,z,v,s in L:
    n=[k for k in P if not k.startswith(('ivy','hang','fall','vine','wall','litter','paver'))]; Y=np.concatenate([C1.xyz(P[k]) for k in n]); d=np.hypot(Y[:,0]-x,Y[:,2]-z); y=float(np.median(Y[np.argsort(d)[:7],1]))
    if v==3 and not old: P['firD']=np.concatenate([P.get('firD',P['pine'][:0]),C1.row(x,y-.05,z,x*3,s)]); continue
    r=next(b for b in range(256) if int(b/256*997)%3==v%3); P['pine']=np.concatenate([P['pine'],C1.row(x,y-.05,z,x*3,s*(.46 if v==3 else 1),(r+.5)/256)])
  C1.wr(f,P); print(c,'试看台',len(L))
old='old' in sys.argv
if 'nostage' not in sys.argv: stage('ch4',[(-18.5,50.5,0,1.),(-24,56,1,1.),(-13.5,54.5,2,1.),(-15.5,47.6,3,1.),(-17.5,55.5,3,.8)],old)
if 'nostage' not in sys.argv: stage('ch1',[(12.27,-75.72,0,1.05),(10.4,-71.6,3,.95),(17.5,-80,1,1.),(20,-73.5,2,1.)],old)
