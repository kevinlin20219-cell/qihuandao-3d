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
# ---- 12-26 加内容：滚木接力的路、木料堆、实验桌、小小鸟、望远镜旁边，高草和灌木让开（小花、三叶草留着）----
TALL=np.isin(nm,['grass','grassT','fern','hosta','bushA','berry','hydr','lupin','foxg','goldr','pamp','tfern']); LOW=np.isin(nm,['flO','flC'])
seg=lambda x0,z0,x1,z1:(lambda t:np.hypot(P[:,0]-x0-t*(x1-x0),P[:,2]-z0-t*(z1-z0)))(np.clip(((P[:,0]-x0)*(x1-x0)+(P[:,2]-z0)*(z1-z0))/((x1-x0)**2+(z1-z0)**2),0,1))
road=np.minimum(np.minimum(seg(8.7,-42.2,5.6,-42.2),seg(5.6,-42.2,5,-43)),seg(5,-43,5,-46)); jag=.22*np.sin(P[:,0]*7.3+P[:,2]*5.1); cut|=TALL&(road<1.35+jag); cut|=LOW&(road<.95+jag)
for x,z,r in((-6.2,-35.4,1.15),(-3.9,-36.6,1.15),(6.2,-38.5,1.0),(18.2,-5.5,.75),(-26.1,-9.9,.75),(-25.2,-9.4,.6)): cut|=(TALL|LOW)&(np.hypot(P[:,0]-x,P[:,2]-z)<r+jag*.5)
cut|=np.isin(nm,['grass','grassT','fern','hosta','bushA','goldr','tfern','pamp'])&((np.hypot(P[:,0]+6.10,P[:,2]+38.15)<.98)|(np.hypot(P[:,0]+5.20,P[:,2]+39.0)<.98))   # 树洞口：高草、大叶子不从树干里穿出来
k=~cut; H={t:int((k&(nm==t)).sum()) for t in H}; H={t:c for t,c in H.items() if c}; j=json.dumps(H).encode(); j+=b' '*(-len(j)%4); open(F,'wb').write(struct.pack('<I',len(j))+j+a[k].tobytes()); print('点名小修：去掉',int(cut.sum()),'株，剩',int(k.sum()))
