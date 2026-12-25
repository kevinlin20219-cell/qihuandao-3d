#!/usr/bin/env python3
"""把生成结果装进网站目录（二进制用 .wasm 后缀，GitHub Pages 才会压缩）。
  python3 pack.py common          共用贴图和模型 → site/models/env_common/（会影响每一章，改之前先说）
  python3 pack.py ch2 [目标目录]   本章的地形、布点、流向、贴图 → site/models/ch2_art_c12/w2/ 或 site/models/<章>_env/"""
import numpy as np, cv2, json, os, shutil, sys
WHAT=sys.argv[1] if len(sys.argv)>1 else 'ch2'; OUT=os.environ.get('OUT','/home/claude/w'); SITE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../site/models')
D=os.path.join(SITE,'env_common' if WHAT=='common' else sys.argv[2] if len(sys.argv)>2 else 'ch2_art_c12/w2' if WHAT=='ch2' else WHAT+'_env'); os.makedirs(D,exist_ok=True)
w=lambda n,im,q: cv2.imwrite(f'{D}/{n}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
def ktx(src,dst,*mode):
  """显卡压缩格式（环境变量 KTX 指到装了 ktx2-encoder 的目录）；原图没变就用上次压好的"""
  import subprocess,hashlib; f=OUT+'/'+src+'.png'; h=hashlib.md5(open(f,'rb').read()).hexdigest()[:12]; c=f'{OUT}/{dst}_{h}.ktx2'
  if not os.path.exists(c):
    i=cv2.cvtColor(cv2.imread(f,-1),cv2.COLOR_BGRA2RGBA); i.tofile('/tmp/k.rgba'); subprocess.check_call(['node',os.path.dirname(os.path.abspath(__file__))+'/ktx.mjs','/tmp/k.rgba',str(i.shape[1]),str(i.shape[0]),c,*mode],stdout=subprocess.DEVNULL)
  shutil.copy(c,D+'/'+dst+'.wasm')
if WHAT=='common':
  for n,q in(('det0',82),('det1',86),('leaf',88),('cloud',90),('rockn',90)): w(n,cv2.imread(f'{OUT}/{n}.png',-1),q)
  from PIL import Image; Image.fromarray(cv2.cvtColor(cv2.imread(OUT+'/rockb.png',-1),cv2.COLOR_BGRA2RGBA)).save(D+'/rockb.webp',quality=74,alpha_quality=72,method=6,exact=True)
  h=cv2.imread(OUT+'/det1.png')[...,0].astype(np.float32)/255  # B 通道 = 波面高度 → 水面法线
  h=.6*h+.4*np.roll(np.rot90(np.tile(h,(3,3))[::3,::3]),(300,70),(0,1)); h=cv2.resize(h,(512,512),interpolation=cv2.INTER_AREA); h=(h-h.mean())/h.std()*.17+.5
  gx=(np.roll(h,-1,1)-np.roll(h,1,1))*7; gz=(np.roll(h,-1,0)-np.roll(h,1,0))*7
  w('watn',np.clip(np.stack([h,gz+.5,gx+.5],-1)*255+.5,0,255).astype(np.uint8),94); shutil.copy(OUT+'/models.bin',D+'/models.wasm')
else:
  for n,q in(('nao',92),('splat',88),('tint',92)): w(n,cv2.resize(cv2.imread(f'{OUT}/{n}.png',-1),(1024,1024),interpolation=cv2.INTER_AREA) if n=='splat' else cv2.imread(f'{OUT}/{n}.png',-1),q)
  for a in('terrain','place','flow'):
    if os.path.exists(f'{OUT}/{a}.bin'): shutil.copy(f'{OUT}/{a}.bin',f'{D}/{a}.wasm')
  if os.path.exists(OUT+'/own_models.bin'): shutil.copy(OUT+'/own_models.bin',D+'/models.wasm')  # 本章自己的模型（EnvCfg.models=true）
  ex={}
  if os.path.exists(OUT+'/cliff.bin'):   # 整面雕刻的峭壁（cliff.py）
    from PIL import Image; shutil.copy(OUT+'/cliff.bin',D+'/cliff.wasm'); Image.fromarray(cv2.cvtColor(cv2.imread(OUT+'/cliffn.png',-1),cv2.COLOR_BGRA2RGBA)).save(D+'/cliffn.webp',quality=82,alpha_quality=85,method=6,exact=True); ktx('cliffn','cliffk','uastc')
  if os.path.exists(OUT+'/leaf2.png'): w('leaf2',cv2.imread(OUT+'/leaf2.png',-1),88); ktx('leaf2','leafk','etc1s','srgb'); w('det0b',cv2.imread(OUT+'/det0b.png'),84)   # 本章自己的叶片图集（veg2.py）
  if os.path.exists(OUT+'/hills2.png'):   # 离线画好的远山和云（far.py）
    from PIL import Image; Image.fromarray(cv2.cvtColor(cv2.resize(cv2.imread(OUT+'/hills2.png',-1),(3072,384),interpolation=cv2.INTER_AREA),cv2.COLOR_BGRA2RGBA)).save(D+'/hills2.webp',quality=84,alpha_quality=90,method=6); w('cloud2',cv2.imread(OUT+'/cloud2.png'),90)
  if WHAT=='ch2':  # 崖顶上游小河的左右岸
    H=np.load(OUT+'/terrain.npz')['H']; N=H.shape[0]; C=224/N; up=[]
    for z in np.arange(-103.5,-58.4,1.5):
      r=H[int((z+104)/C)]; x=-100+(np.arange(N)+.5)*C; m=(r<7.02)&(np.abs(x)<30)
      if m.any(): up.append([round(float(z),2),round(float(x[m].min())-.7,2),round(float(x[m].max())+.7,2)])
    ex['up']=up
  json.dump(ex,open(D+'/extra.json','w'))
print({f:os.path.getsize(D+'/'+f)//1024 for f in sorted(os.listdir(D))})
