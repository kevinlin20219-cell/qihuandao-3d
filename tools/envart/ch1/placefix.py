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
cut|=(nm=='bushA')&(np.hypot(P[:,0]-5.16,P[:,2]+38.70)<.1)   # 桌脚边那团硬叶子，换成蕨
cut|=((nm=='tstone')|np.char.startswith(nm,'step'))&(np.hypot(P[:,0]-7.02,P[:,2]+39.18)<.2)   # 实验桌边那块白石板，悬在坡上
a['p'][:,1][(nm=='flC')&(P[:,1]>1.49)&(P[:,1]<1.53)&(np.hypot(P[:,0]-6,P[:,2]+37)<1.6)]=round((1.44+256)*128)   # 花茎插进土里
PEB=np.char.startswith(nm,'peb'); cut|=PEB&((road<1.05)|(np.hypot(P[:,0]-6.2,P[:,2]+38.5)<1.0)|(np.hypot(P[:,0]+6.2,P[:,2]+35.4)<.95)|(np.hypot(P[:,0]+3.9,P[:,2]+36.6)<.95)|(np.hypot(P[:,0]+6.6,P[:,2]+37.9)<.8))   # 滚木的路、木料堆、桌子、树洞口：不留小石子
k=~cut; a,nm,P=a[k],nm[k],P[k]
# 补种：鸟窝背后、荆棘墙前面的矮灌木和蕨（从窝那边看，不再是一片乱枝）；已经有了就不重复种
ADD=[('bushA',24.05,-.20,-6.05,1.75,.3),('bushA',24.85,-.24,-6.05,1.6,1.7),('bushA',23.45,-.18,-5.30,1.6,2.9),('fern',23.0,.03,-6.0,1.25,.9),('fern',24.3,.03,-6.85,1.3,4.1),('bushA',25.6,-.22,-6.35,1.5,5.0),('hydr',24.35,-.24,-5.45,1.30,2.2),('bushA',23.85,-.20,-6.45,1.35,4.6),
  ('fern',-7.82,1.70,-35.55,1.3,1.2),('fern',-7.72,1.51,-36.02,1.15,2.6),('bushA',-7.80,1.42,-35.25,1.0,.7),('hosta',-7.45,1.51,-35.72,.85,3.3),('fern',-8.02,2.30,-35.85,1.0,5.1),
  ('clov',-6.95,1.52,-37.42,1.1,.4),('clov',-7.32,1.52,-37.95,1.0,2.0),('clov',-6.35,1.52,-37.12,1.2,3.6),('clov',-5.85,1.52,-37.42,.9,5.2),('fern',-7.90,2.12,-35.42,1.2,.2),('fern',-7.90,1.98,-35.98,1.1,1.9),('hosta',-7.92,2.32,-35.66,1.0,4.2),('clov',7.12,1.52,-39.12,1.1,.9),('clov',6.62,1.52,-39.35,1.0,2.7),('clov',7.25,1.52,-38.35,.9,4.4),('flC',7.0,1.51,-39.45,.9,3.1),('fern',5.22,1.51,-38.82,.62,3.9),('clov',5.02,1.52,-38.45,.7,1.5),('fern',5.55,1.51,-36.75,.95,.6),('fern',5.98,1.51,-37.08,.5,2.4),('fern',5.45,1.51,-36.2,.75,1.2),('fern',-27.35,.03,-9.15,.75,2.2)]   # 圆木堆后面那道黑坎，用蕨和灌木盖住
n_add=0
for t,x,y,z,sz,yaw in ADD:
    if ((nm==t)&(np.hypot(P[:,0]-x,P[:,2]-z)<.05)).any(): continue
    e=np.zeros(1,DT); e['p'][0]=[round((v+256)*128) for v in(x,y,z)]; e['s']=round(sz*3000); e['y']=int(yaw/6.2832*256); e['r']=int(abs(x*37.7+z*11.3))%256; i=int(np.flatnonzero(nm==t)[-1])+1; a=np.insert(a,i,e); nm=np.insert(nm,i,t); P=a['p']/128.-256.; n_add+=1
H={t:int((nm==t).sum()) for t in H}; H={t:c for t,c in H.items() if c}; j=json.dumps(H).encode(); j+=b' '*(-len(j)%4); open(F,'wb').write(struct.pack('<I',len(j))+j+a.tobytes()); print('点名小修：去掉',int(cut.sum()),'株，补种',n_add,'株，剩',len(a))
