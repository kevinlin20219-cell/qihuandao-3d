#!/usr/bin/env python3
"""把灌木、蕨、藤放进第一章、第四章试摆：接在 try_pine.py 后面跑，先打 try_low.patch。只拷模型，位置、大小用原来的布点。"""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import heropack
S=H+'/../../../site/models/'
for n,g in(('shrub',['shr*']),('low',['shr*','fern*','vine*'])): T=S+f'hero_v1/{n}.wasm'; print(n,len(heropack.take(T,S+'ch1_env/common.wasm',g)),len(heropack.take(T,S+'ch4_env/models.wasm',g)))
