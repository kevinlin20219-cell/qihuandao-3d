#!/usr/bin/env python3
"""把通用精修的模型拷进第四章的包（mk4.sh 最后会跑；重新打包会冲掉它们）。藤不拿：要贴实心墙，第四章是玻璃墙。"""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../hero'); import heropack as h
S=H+'/../../../site/models/'; D=S+'ch4_env/models.wasm'; n=0
for f,k in(('trees',['treeA','treeA_b','treeA_c']),('hero',['rockB','rockC','rockD','rockE','rockF']),('pines',['firA','firA_b','pinA']),('shrub',['shrD','shrD_b']),('low',['fernA','fernA_b'])): n+=len(h.take(S+f'hero_v1/{f}.wasm',D,k))
print('通用精修：拷进',n,'个，models.wasm',os.path.getsize(D)//1024,'KB')
