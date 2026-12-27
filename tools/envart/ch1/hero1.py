#!/usr/bin/env python3
"""第一章换上通用精修的石头、岩壁、阔叶树（用户 12-27 15:48 要的）。从固定的旧布点（BASE）开始，重复跑结果一样：
  换石头和岩壁（../hero/try_ch1.py、try_wall.py，不改它们）→ 拷树模型 → 重做荆棘（bramblefix.py）→ 本章点名小修和补种（placefix.py）
重新布点（bake.py + pack.py）以后，把新的四个文件提交一次，再把 BASE 换成那个提交号，重跑本文件。"""
import os,sys,subprocess; H=os.path.dirname(os.path.abspath(__file__)); E=os.path.abspath(H+'/../hero'); sys.path.insert(0,E)
BASE='c097719'; co=subprocess.check_output
subprocess.check_output=lambda a,*k,**w: co([x.replace('origin/dev:',BASE+':') if isinstance(x,str) else x for x in a],*k,**w)   # 样品脚本写死读 origin/dev；合并以后那里就是新布点了，所以钉住旧的
import try_ch1,heropack; try_ch1.main(False)
print(len(heropack.take(E+'/../../../site/models/hero_v1/trees.wasm',H+'/../../../site/models/ch1_env/common.wasm',['tree*','treeA=treeG','treeA_b=treeG_b'])),'个树模型')
for f in('bramblefix.py','placefix.py'): subprocess.run([sys.executable,H+'/'+f],check=True)
