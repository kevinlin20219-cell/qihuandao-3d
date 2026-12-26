#!/usr/bin/env python3
"""布点完成以后的点名小修（12-26 精修）：直接改 site/models/ch1_env/place.wasm，别的花草一株都不动。
重跑 bake.py + pack.py 以后要再跑一次（mk1.sh、dev/regen.sh 已经接上）；重复跑没有关系。"""
import numpy as np, struct, json, os
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/models/ch1_env/place.wasm'); DT=[('p','<u2',3),('s','<u2'),('y','u1'),('r','u1')]
b=open(F,'rb').read(); n=struct.unpack('<I',b[:4])[0]; H=json.loads(b[4:4+n]); a=np.frombuffer(b[4+n:],DT).copy(); nm=np.repeat(list(H),list(H.values())); P=a['p']/128.-256.; cut=np.zeros(len(a),bool)
near=lambda t,x,z,r=.6:(nm==t)&(np.hypot(P[:,0]-x,P[:,2]-z)<r)
gorge=(P[:,2]<-48)&(P[:,2]>-76)
cut|=(nm=='fall')&gorge&(P[:,1]<1)          # 落叶不贴在崖壁上
cut|=(nm=='hosta')&gorge&(P[:,1]<.6)        # 玉簪不从陡壁上横着伸出来
a['s'][near('vfl',-8.51,-70.98)]=round(1.12*3000)   # 对岸这丛藤花收短：最下面一朵原来露在石头外面，看着没有茎
a['s'][near('maple',-32.3,10.2,1.)]=round(.76*3000) # 柳树后面那棵橙树收矮，不再顶在柳树头上
k=~cut; H={t:int((k&(nm==t)).sum()) for t in H}; H={t:c for t,c in H.items() if c}; j=json.dumps(H).encode(); j+=b' '*(-len(j)%4); open(F,'wb').write(struct.pack('<I',len(j))+j+a[k].tobytes()); print('点名小修：去掉',int(cut.sum()),'株，剩',int(k.sum()))
