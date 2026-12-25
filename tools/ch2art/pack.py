#!/usr/bin/env python3
"""把贴图压成 webp、水面法线、上游水带数据，连同二进制包拷到 site/models/ch2_art_c12/w2/（后缀 .wasm 是为了让 GitHub Pages 压缩）"""
import numpy as np, cv2, json, os, shutil
OUT=os.environ.get('OUT','/home/claude/w'); D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../site/models/ch2_art_c12/w2'); os.makedirs(D,exist_ok=True)
w=lambda n,im,q: cv2.imwrite(f'{D}/{n}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
for n,q in(('nao',92),('splat',88),('tint',92),('det0',82),('det1',86),('leaf',88),('cloud',86)): w(n,cv2.resize(cv2.imread(f'{OUT}/{n}.png',-1),(1024,1024),interpolation=cv2.INTER_AREA) if n=='splat' else cv2.imread(f'{OUT}/{n}.png',-1),q)
h=cv2.imread(OUT+'/det1.png')[...,0].astype(np.float32)/255  # B 通道 = 波面高度
h=.6*h+.4*np.roll(np.rot90(np.tile(h,(3,3))[::3,::3]),(300,70),(0,1)); h=cv2.resize(h,(512,512),interpolation=cv2.INTER_AREA); h=(h-h.mean())/h.std()*.17+.5
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*7; gz=(np.roll(h,-1,0)-np.roll(h,1,0))*7
w('watn',np.clip(np.stack([h,gz+.5,gx+.5],-1)*255+.5,0,255).astype(np.uint8),94)
for a in('terrain','models','place','flow'): shutil.copy(f'{OUT}/{a}.bin',f'{D}/{a}.wasm')
T=np.load(OUT+'/terrain.npz'); H=T['H']; N=H.shape[0]; C=224/N; up=[]
for z in np.arange(-103.5,-58.4,1.5):
  r=H[int((z+104)/C)]; x=-100+(np.arange(N)+.5)*C; m=(r<7.02)&(np.abs(x)<30); 
  if m.any(): up.append([round(float(z),2),round(float(x[m].min())-.7,2),round(float(x[m].max())+.7,2)])
json.dump({'up':up},open(D+'/extra.json','w')); print(up[::6],up[-1]); print({f:os.path.getsize(D+'/'+f)//1024 for f in sorted(os.listdir(D))})
