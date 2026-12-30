#!/usr/bin/env python3
"""只重做滑藤：把 side4.py 里的 svine4（北平台滑藤）、nvine4（瞭望台滑藤）、nest4（瞭望台）换进第四章的模型包，别的模型一个字节都不变。在仓库根目录跑，几秒钟；整套重做（mk4.sh m）也会带上它们。"""
import os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..',H+'/../hero']; os.environ.setdefault('OUT','/home/claude/w4n')
import heropack as h
from models4 import *
import side4 as S4
D=H+'/../../../site/models/ch4_env/models.wasm'; R=h.read(D); raw={k:tuple(np.asarray(v[q]).tobytes() for q in 'pnuci') for k,v in R.items()}; N=('svine4','nvine4','nest4')
pack({k:puffize(getattr(S4,k)().out()) for k in N},'/tmp/vine4.wasm'); Q=h.read('/tmp/vine4.wasm'); same=[k for k in N if k in R and all(np.array_equal(R[k][q],Q[k][q]) for q in 'pnuci')]; R.update(Q)
os.path.exists(D) and os.remove(D); h.write(D,R); Z=h.read(D); assert all(tuple(np.asarray(Z[k][q]).tobytes() for q in 'pnuci')==raw[k] for k in raw if k not in N); print('没变的：',same,'其余模型',len(Z)-len(N),'个逐字节不变；',os.path.getsize(D)//1024,'KB'); bad=h.check({k:Z[k] for k in N}); print(bad or '检查通过')
