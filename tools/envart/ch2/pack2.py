#!/usr/bin/env python3
"""第二章打包：先跑公用的 pack.py ch2，再装本章自己的东西（峭壁、叶片图集、地面图、远山、云、自有模型）。
顺序：terrain → cliff → veg2 → far → bake → holes（查洞）→ pack2。环境变量 OUT = 中间产物目录，KTX = 装了 ktx2-encoder 的目录。"""
import os, sys, shutil, subprocess, hashlib, cv2
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w'); D=os.path.abspath(H+'/../../../site/models/ch2_art_c12/w2')
subprocess.check_call([sys.executable,H+'/../pack.py','ch2'],stdout=subprocess.DEVNULL)
rgba=lambda n:cv2.cvtColor(cv2.imread(f'{OUT}/{n}.png',-1),cv2.COLOR_BGRA2RGBA); w=lambda n,q:cv2.imwrite(f'{D}/{n}.webp',cv2.imread(f'{OUT}/{n}.png',-1),[cv2.IMWRITE_WEBP_QUALITY,q])
def ktx(src,dst,*mode):
  """显卡压缩格式；原图没变就用上次压好的"""
  h=hashlib.md5(open(f'{OUT}/{src}.png','rb').read()).hexdigest()[:12]; c=f'{OUT}/{dst}_{h}.ktx2'
  if not os.path.exists(c): i=rgba(src); i.tofile('/tmp/k.rgba'); subprocess.check_call(['node',H+'/ktx.mjs','/tmp/k.rgba',str(i.shape[1]),str(i.shape[0]),c,*mode],stdout=subprocess.DEVNULL)
  shutil.copy(c,f'{D}/{dst}.wasm')
shutil.copy(OUT+'/own_models.bin',D+'/models.wasm'); shutil.copy(OUT+'/cliff.bin',D+'/cliff.wasm')
Image.fromarray(rgba('cliffn')).save(D+'/cliffn.webp',quality=82,alpha_quality=85,method=6,exact=True); ktx('cliffn','cliffk','uastc')
w('leaf2',88); ktx('leaf2','leafk','etc1s','srgb'); w('det0b',84)
Image.fromarray(cv2.resize(rgba('hills2'),(3072,384),interpolation=cv2.INTER_AREA)).save(D+'/hills2.webp',quality=84,alpha_quality=90,method=6); w('cloud2',90)
print({f:os.path.getsize(D+'/'+f)//1024 for f in sorted(os.listdir(D))})
