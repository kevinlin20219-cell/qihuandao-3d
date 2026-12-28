#!/usr/bin/env python3
"""把通用精修的模型拷进第四章的包（mk4.sh 最后会跑；重新打包会冲掉它们）。藤不拿：要贴实心墙，第四章是玻璃墙。"""
import os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../hero'); import heropack as h
S=H+'/../../../site/models/'; D=S+'ch4_env/models.wasm'; n=0
for f,k in(('trees',['treeA','treeA_b','treeA_c']),('hero',['rockB','rockC','rockE','rockF','rockG']),('pines',['firA','firA_b','pinA']),('shrub',['shrD','shrD_b']),('low',['fernA','fernA_b'])): n+=len(h.take(S+f'hero_v1/{f}.wasm',D,k))
R=h.read(D)  # 灌木缩到和原来的 bushA 一样宽，不挤到路和木台上
for k in('rockD','rockD_f'): R.pop(k,None)      # 换成劈平了的 rockG：这一章的石头都小，尖棱像碎瓷片
for k in('shrD','shrD_b','shrDF','shrD_bF'): R[k]['p']=R[k]['p']*([.72,.80,.76] if '_b' in k else [.76,.82,.72])
for k in('treeAF','treeA_bF','treeA_cF'): c=R[k]['c'].copy(); l=c[:,3]>229; c[l,0]=np.round(c[l,0]*.80); R[k]['c']=c      # 远树的叶子压暗：这一章颜色浅，照原样会发白
for k in('pinA','pinAF'): c=R[k]['c'].copy(); w=c[:,3]<=229; c[w,0]=np.maximum(c[w,0],205); R[k]['c']=c      # 松树露在树冠外的树干别压成黑的
for k in('dvine','wvine'): c=R[k]['c'].copy(); c[c[:,3]==0,1]=128; R[k]['c']=c      # 玻璃上爬藤的茎：做个记号，着色器里画成青褐色；原来深褐色的一截截像断枝
h.write(D,R); print('通用精修：拷进',n,'个，models.wasm',os.path.getsize(D)//1024,'KB')
