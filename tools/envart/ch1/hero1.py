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
for f in('bramblefix.py','lupinfix.py','hydrfix.py','placefix.py'): subprocess.run([sys.executable,H+'/'+f],check=True)
P=try_ch1.rd(open(F,'rb').read())   # 12-27 夜：路中间那块像揉皱纸的白石板，换成平的、小一点
swap('stepC',1.05,-.36,'stepB',.35,.52,.018)
sys.path.insert(0,H+'/../ch12'); from flat import flat; try_ch1.wr(F,flat(P))   # 小尖石换成平顶的：要在往下坐、写碰撞清单以前换，画面和碰撞才是同一块
import colrock; colrock.chip(); colrock.settle(); colrock.poke(); colrock.skirt(); colrock.collar(); colrock.bank(); colrock.hydrclear()
# 人走得到的地方的大石头 → src/level/ch1_rocks.ts：游戏里照新形状补碰撞；旧石头的碰撞由最后的 colrock.py 拿掉
P=try_ch1.rd(open(F,'rb').read()); L=[]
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
# ---- 通用精修的草、柳树（12-27 夜，接在最后：碰撞和布点都不受影响）----
G1=H+'/../../../site/models/ch1_env/'; print(len(heropack.take(S_+'hero_v1/green.wasm',G1+'models.wasm',['grass','grass_b','grassT','willow*'])),'个草和柳树模型')
M=heropack.read(G1+'models.wasm'); C_=heropack.read(G1+'common.wasm')
def part(m,leaf):   # 只留树叶（顶点色 A > 0.5）或只留树干
  t=(m['c'][m['i']][:,:,3]>127).all(1)==leaf; i=m['i'][t]; u,n=np.unique(i,return_inverse=True); return dict({k:m[k][u] for k in'pnuc'},i=n.reshape(-1,3).astype('<u2'))
def wide(m):   # 第一章的草着色器把贴图坐标当「叶子往哪边宽、宽多少」用（veg1.py 的 grass）：照叶片左右两点换算过去，不然每片都被撑宽
  h=m['u'][:,1]; L=m['u'][:,0]; p=m['p']; u=np.full((len(p),2),.5); k=0
  while k<len(p):
    if L[k]==0 and k+1<len(p) and L[k+1]==65535 and h[k]==h[k+1]: d=(p[k+1]-p[k])[[0,2]]/2*8.4; u[k]-=d; u[k+1]+=d; k+=2
    else: k+=1
  return dict(m,u=np.clip(np.round(u*65535),0,65535).astype('<u2'))
for k in('grass','grass_b','grassT','grassF','grass_bF','grassTF'): M[k]=wide(M[k])
# 挂鸟窝的那棵：树干留旧的（树枝、鸟窝照着它长），树冠换新的；另外五棵整棵换
if 'willowAk' not in M or (M['willow']['c'][:,3]>127).any(): M['willow']=part(M['willow'],False)
M['willowAk'],M['willowAkF']=part(M['willowA'],True),part(M['willowAF'],True); heropack.write(G1+'models.wasm',M)
P=try_ch1.rd(open(F,'rb').read()); q=try_ch1.xyz(P['willow']); nest=np.hypot(q[:,0]-21.35,q[:,2]+2.19)<.2; assert nest.sum()==1; P['willowN']=P['willow'][~nest]; P['willowK']=P['willow'][nest].copy(); P['willow']=P['willow'][nest]
# 鸟窝左后那两棵树挨得太近，粗的那棵被叶团齐齐切断，近看像断桩：前面种三丛高灌木挡住树干中段；坡右石头后面那块小石头，上缘被暗处的叶子切得像破了洞，前面种两小丛（12-28，只加外观，没有碰撞）
for x_,y_,z_,sz,yw in((22.95,.10,-12.25,1.50,30),(23.75,.12,-12.10,1.30,120),(22.25,.08,-13.00,1.35,200),(6.98,1.40,-25.62,.74,70),(6.95,1.40,-26.20,.60,160)): V=P['bushA'][:1].copy(); V['p'][0]=[round(x_*128)+32768,round(y_*128)+32768,round(z_*128)+32768,round(sz*3000)]; V['y']=yw; P['bushA']=np.concatenate([P['bushA'],V])
# 坡路左手那丛绣球花被上面灌木的黑叶子压住半颗，往路边挪 70 厘米（12-29，只有外观）
q=try_ch1.xyz(P['hydr']); j_=int(np.hypot(q[:,0]+7.93,q[:,2]+19.53).argmin()); assert np.hypot(q[j_,0]+7.93,q[j_,2]+19.53)<.1; P['hydr']['p'][j_][:3]=[round(-7.45*128)+32768,round(.12*128)+32768,round(-20.10*128)+32768]
# 峡谷右边崖肩（13_canyonE）：一片草长在斜石面上，根埋在石头里，远看是黑碎叶。拿掉，换三丛矮蕨和灌木盖住（12-29，只有外观）
for k in('grass','grassT'): q=try_ch1.xyz(P[k]); P[k]=P[k][~((q[:,0]>9.9)&(q[:,0]<11.9)&(q[:,2]>-52.6)&(q[:,2]<-51.25)&(q[:,1]>.6))]
for k,x_,y_,z_,sz,yw in(('bushB',10.62,1.22,-51.85,.62,40),('bushB',11.30,1.42,-52.05,.55,150),('fern',10.25,1.02,-52.0,.75,90)): V=P[k][:1].copy(); V['p'][0]=[round(x_*128)+32768,round(y_*128)+32768,round(z_*128)+32768,round(sz*3000)]; V['y']=yw; P[k]=np.concatenate([P[k],V])
try_ch1.wr(F,P)
sys.path.insert(0,H+'/../ch12'); from tuck import tuck; g=G1+'common.wasm'; heropack.write(g,tuck(heropack.read(g)))   # 灌木顶上悬空的叶团往里靠
import subprocess as _sp; _sp.check_call([sys.executable,os.path.dirname(os.path.abspath(__file__))+"/../hero/hew_def.py","put",G1+"common.wasm"])   # 通用精修第七轮：石头换成重切的（README「第七轮」）。这一句必须在最后，不然旧石头会写回来
