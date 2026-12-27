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
# 人走得到的地方的大石头 → src/level/ch1_rocks.ts：游戏里照新形状补碰撞（旧碰撞是照旧石头做的，还留着）
import numpy as np; P=try_ch1.rd(open(try_ch1.G+'/site/models/ch1_env/place.wasm','rb').read()); L=[]
for k in P:
  if k.startswith('rock'):
    for (x,y,z),v in zip(try_ch1.xyz(P[k]),P[k]):
      if (abs(x)<30 and -48<z<24) or (abs(x)<17 and -100<z<-73): L.append([k,*np.round([x,y,z,v['y']/255*2*np.pi,v['p'][3]/3000],3).tolist()])
open(try_ch1.G+'/src/level/ch1_rocks.ts','w').write('// tools/envart/ch1/hero1.py 生成，不要手改：人走得到的大石头 [模型, x, y, z, 朝向, 大小]\nexport const ROCKS: [string, number, number, number, number, number][] = '+__import__('json').dumps(L)+';\n'); print('要补碰撞的石头',len(L))
# 换下来的旧模型不再用，从包里去掉（省约 1 MB 下载）
import re; U=set(P)
for f in('common','models'):
  g=H+f'/../../../site/models/ch1_env/{f}.wasm'; M=heropack.read(g); D=[k for k in M if re.fullmatch(r'(rock[0-4]|big[0-4]|block[AC-F]|slab[A-D]|tstone\d|paver\d)(_f)?|oak(_b|F)?|maple(_b|F)?|broad|young(_b)?|elder(_b|F)?',k)]; [M.pop(k) for k in D]; heropack.write(g,M); print(f,'去掉旧模型',len(D),'个，剩',os.path.getsize(g)//1024,'KB')
