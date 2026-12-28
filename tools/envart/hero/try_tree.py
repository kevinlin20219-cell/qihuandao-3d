#!/usr/bin/env python3
"""把通用精修的树放进第一章、第四章试摆：先打 try_ch1.patch、跑 try_ch1.py（石头），再打 try_tree.patch、跑本文件。
只把模型拷进 ch1_env/common.wasm 和 ch4_env/models.wasm；种在哪、多大都用原来的布点，不改。橡树、阔叶树 → 绿树；枫树 → 同一棵树换金色（另起名 treeG：实例池按模型名分，两种颜色不能共用一个名字）。"""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import heropack
S=H+'/../../../site/models/'; T=S+'hero_v1/trees.wasm'
print(len(heropack.take(T,S+'ch1_env/common.wasm',['tree*','treeA=treeG','treeA_b=treeG_b'])),'个树模型拷进第一章'); print(len(heropack.take(T,S+'ch4_env/models.wasm',['treeA*'])),'个树模型拷进第四章')
