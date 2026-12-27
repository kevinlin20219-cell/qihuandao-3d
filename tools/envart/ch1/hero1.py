#!/usr/bin/env python3
"""第一章换上通用精修的石头、岩壁、阔叶树（用户 12-27 15:48 要的）。从固定的旧布点（BASE）开始，重复跑结果一样：
  换石头和岩壁（../hero/try_ch1.py、try_wall.py，不改它们）→ 拷树模型 → 重做荆棘（bramblefix.py）→ 本章点名小修和补种（placefix.py）
重新布点（bake.py + pack.py）以后，把新的四个文件提交一次，再把 BASE 换成那个提交号，重跑本文件。"""
import os,sys,subprocess; H=os.path.dirname(os.path.abspath(__file__)); E=os.path.abspath(H+'/../hero'); sys.path[:0]=[E,H]
BASE='c097719'; co=subprocess.check_output
subprocess.check_output=lambda a,*k,**w: co([x.replace('origin/dev:',BASE+':') if isinstance(x,str) else x for x in a],*k,**w)   # 样品脚本写死读 origin/dev；合并以后那里就是新布点了，所以钉住旧的
import try_ch1,heropack; try_ch1.main(False)
import numpy as np; F=try_ch1.G+'/site/models/ch1_env/place.wasm'; P=try_ch1.rd(open(F,'rb').read())   # 本章自己挑的几块
def swap(a,x,z,b,yaw,s=None,dy=0.):
  v=P[a]; q=try_ch1.xyz(v); m=np.hypot(q[:,0]-x,q[:,2]-z)<.2; assert m.any(),(a,x,z); w=v[m].copy(); w['y']=round(yaw/6.2832*255); w['p'][:,1]+=round(dy*128) if dy>=0 else 0
  if dy<0: w['p'][:,1]-=round(-dy*128)
  if s: w['p'][:,3]=round(s*3000)
  P[a]=v[~m]; P[b]=np.concatenate([P[b],w]) if b in P else w
swap('rockB',6.75,-35.7,'rockE',.6,1.12)   # 实验桌右前方：原来那块直上直下，像锯平的树桩（rockC 的上半截发黑，也不合适）
try_ch1.wr(F,P)
print(len(heropack.take(E+'/../../../site/models/hero_v1/trees.wasm',H+'/../../../site/models/ch1_env/common.wasm',['tree*','treeA=treeG','treeA_b=treeG_b'])),'个树模型')
S_=E+'/../../../site/models/'; print(sum(len(heropack.take(S_+f'hero_v1/{n}.wasm',S_+'ch1_env/common.wasm',g)) for n,g in(('pines',['fir*','pinA*']),('shrub',['shr*']),('low',['shr*','fern*','vine*']))),'个针叶树、灌木、蕨、藤')   # 12-27 晚：位置、大小用原来的布点
for f in('bramblefix.py','lupinfix.py','placefix.py'): subprocess.run([sys.executable,H+'/'+f],check=True)
P=try_ch1.rd(open(F,'rb').read())   # 12-27 夜：路中间那块像揉皱纸的白石板，换成平的、小一点
swap('stepC',1.05,-.36,'stepB',.35,.52,.018); try_ch1.wr(F,P)
import colrock; colrock.settle()
# 人走得到的地方的大石头 → src/level/ch1_rocks.ts：游戏里照新形状补碰撞；旧石头的碰撞由最后的 colrock.py 拿掉
P=try_ch1.rd(open(try_ch1.G+'/site/models/ch1_env/place.wasm','rb').read()); L=[]
for k in P:
  if k.startswith(('rock','peb')):
    for (x,y,z),v in zip(try_ch1.xyz(P[k]),P[k]):
      if (k[0]=='r' or v['p'][3]/3000>.36) and ((abs(x)<30 and -51.5<z<38) or (abs(x)<17 and -100<z<-70.5)): L.append([k,*np.round([x,y,z,v['y']/255*2*np.pi,v['p'][3]/3000],3).tolist()])
open(try_ch1.G+'/src/level/ch1_rocks.ts','w').write('// tools/envart/ch1/hero1.py 生成，不要手改：人走得到的大石头 [模型, x, y, z, 朝向, 大小]\nexport const ROCKS: [string, number, number, number, number, number][] = '+__import__('json').dumps(L)+';\n'); print('要补碰撞的石头',len(L))
# 换下来的旧模型不再用，从包里去掉（省约 1 MB 下载）
import re; U=set(P)
for f in('common','models'):
  g=H+f'/../../../site/models/ch1_env/{f}.wasm'; M=heropack.read(g); D=[k for k in M if re.fullmatch(r'(rock[0-4]|big[0-4]|block[AC-F]|slab[A-D]|tstone\d|paver\d)(_f)?|oak(_b|F)?|maple(_b|F)?|broad|young(_b)?|elder(_b|F)?',k)]; [M.pop(k) for k in D]; heropack.write(g,M); print(f,'去掉旧模型',len(D),'个，剩',os.path.getsize(g)//1024,'KB')
colrock.main(BASE)   # 旧石头的碰撞从 col.wasm 里拿掉
# 换下来的旧针叶树、灌木、蕨、藤：碰撞算完才能拿掉（colrock 要靠它们的形状），这样碰撞和以前一字不差
for f in('common','models'):
  g=H+f'/../../../site/models/ch1_env/{f}.wasm'; M=heropack.read(g); D=[k for k in M if re.fullmatch(r'pineF?|fern|ivy|bush[AB]|firD.*|shrD.*',k)]; [M.pop(k) for k in D]; heropack.write(g,M); print(f,'去掉旧模型',D,'剩',os.path.getsize(g)//1024,'KB')
