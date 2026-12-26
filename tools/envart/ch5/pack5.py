#!/usr/bin/env python3
"""把第五章的素材装进 site/models/ch5_env/（二进制用 .wasm 后缀，网站才会压缩）。先跑 terrain、plants5、sakura、bake。"""
import cv2, json, os, shutil, numpy as np
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/e5'); S=os.path.join(D,'../../../site/models/ch5_env'); os.makedirs(S,exist_ok=True)
def w(n,q,size=None,src=None):
  im=cv2.imread(f'{OUT}/{src or n}.png',-1); im=cv2.resize(im,size,interpolation=cv2.INTER_AREA) if size else im; cv2.imwrite(f'{S}/{n}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
w('nao',90); w('splat',86,(1024,1024)); w('tint',90); w('leaf5',80); w('det0b',80); w('sak5',84); w('mat5',80); w('petal5',93,(768,768)); w('bark5',84); w('hills2',80); w('cloud2',88)
for a in('terrain','place','flow'): shutil.copy(f'{OUT}/{a}.bin',f'{S}/{a}.wasm')
shutil.copy(OUT+'/own5.bin',S+'/models.wasm'); shutil.copy(OUT+'/sak5.bin',S+'/sak5.wasm')
if os.path.exists(OUT+'/props5.bin'): shutil.copy(OUT+'/props5.bin',S+'/props5.wasm')
T=json.load(open(D+'/trees5.json')); json.dump({'trees':[[t[0],t[1],t[2],t[3],0] for t in T]+[[0,-77,1,8,1]]},open(S+'/extra.json','w'),separators=(',',':'))
Z={f:os.path.getsize(S+'/'+f)//1024 for f in sorted(os.listdir(S))}; print(Z,'共',sum(Z.values()),'KB')
