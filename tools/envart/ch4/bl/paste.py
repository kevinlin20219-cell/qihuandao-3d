"""把 Blender 渲染的一格格植物贴进 $OUT/leaf4.png（位置和原来一样，模型的 uv 不用改）。成品也存一份在 bl/out/，没装 Blender 也能重新拼。"""
import cv2, numpy as np, os, glob
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w4n'); BL=os.environ.get('BL',OUT+'/bl'); SRC=HERE+'/out'; os.makedirs(SRC,exist_ok=True)
CELL={'oak0':(0,0,512,512),'oak1':(512,0,512,512),'croton':(1024,0,512,512),'spruce':(1536,0,512,512),'vine':(0,512,512,1024),'bush':(512,512,512,512),'fern':(1024,512,512,512),'fbush':(1536,512,512,512),'mons':(512,1024,512,512),'banana':(1024,1024,192,512),'palm':(1216,1024,192,512),
 **{f'h{k}':(1408,1024+128*k,128,128) for k in range(4)},**{f'w{k}':((k%2)*256,1536+(k//2)*256,256,256) for k in range(4)},'cherry':(1024,1536,512,512)}
GAIN={'cherry':1.08,'fbush':1.04,'oak0':1.12,'oak1':1.12,'bush':1.08,'spruce':1.10}
A=cv2.imread(OUT+'/leaf4.png',-1).astype(np.float32)
for n,(x,y,w,h) in CELL.items():
  p=f'{BL}/{n}.png'; q=f'{SRC}/{n}.webp'
  if os.path.exists(p) and (not os.path.exists(q) or os.path.getmtime(p)>os.path.getmtime(q)): cv2.imwrite(q,cv2.resize(cv2.imread(p,-1),(w,h),interpolation=cv2.INTER_AREA) if False else cv2.imread(p,-1),[cv2.IMWRITE_WEBP_QUALITY,92])
  if not os.path.exists(q): print('缺',n); continue
  s=cv2.imread(q,-1).astype(np.float32); a=s[...,3:]/255; c=cv2.resize(s[...,:3]*a,(w,h),interpolation=cv2.INTER_AREA); al=cv2.resize(a[...,0],(w,h),interpolation=cv2.INTER_AREA); c=c/np.maximum(al,1e-3)[...,None]
  o=A[y:y+h,x:x+w]; ao=o[...,3]>200; an=al>.8; mo=o[...,:3][ao].mean(0); mn=c[an].mean(0); k=np.clip((mo/mn)**(.35 if n in('cherry','fbush','croton') or n[0] in'hw' else .75),.62,1.35)*GAIN.get(n,1.); c=np.clip(c*k,0,255)
  al=np.clip((al-.10)/.80,0,1); so=(al>.9).astype(np.float32); f=c.copy(); done=so[...,None]
  for sg in(1,2,4,8,16,40): wt=cv2.GaussianBlur(so,(0,0),sg)[...,None]+1e-5; b=cv2.GaussianBlur(c*so[...,None],(0,0),sg)/wt; f=np.where(done>.5,f,b); done=np.maximum(done,(wt>.02)*1.)
  A[y:y+h,x:x+w]=np.dstack([f,al*255]); print(n,'亮度',np.round(k,2),end='；')
cv2.imwrite(OUT+'/leaf4.png',np.clip(A+.5,0,255).astype(np.uint8)); print()
# 地面两张：颜色除以自己的平均色（线性空间，平均 = 0.25），着色器里乘回这一章的泥色、草色；A = 高度，拉到 0..1、平均 0.5
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
for n in('soil','turf'):
  p=f'{BL}/{n}.png'; q=f'{SRC}/{n}.webp'
  if os.path.exists(p) and (not os.path.exists(q) or os.path.getmtime(p)>os.path.getmtime(q)): cv2.imwrite(q,cv2.imread(p,-1),[cv2.IMWRITE_WEBP_QUALITY,94])
  if not os.path.exists(q): print('缺',n); continue
  s=cv2.imread(q,-1).astype(np.float32)/255; c=lin(s[...,:3]); big=np.stack([cv2.GaussianBlur(np.tile(c[...,k],(3,3)),(0,0),110)[1024:2048,1024:2048] for k in range(3)],-1); c=c/(big*.6+c.mean((0,1))*.4); c=c/c.mean((0,1))*.25   # 大块明暗抹平六成：平铺时看不出一格一格
  h=s[...,3]; r=np.argsort(np.argsort(h.ravel()[::17])); lo,hi=np.percentile(h,[2,98]); h=np.clip((h-lo)/(hi-lo),0,1); h=h**(np.log(.5)/np.log(np.clip(np.median(h),.05,.95))); o=np.dstack([np.clip(srgb(np.clip(c,0,1)),0,1),h]); cv2.imwrite(f'{OUT}/{n}4.png',(o*255+.5).astype(np.uint8)); print(n,'最亮倍数',round(float(np.percentile(c*4,99.5)),2))
p=f'{OUT}/hills4.png'; q=f'{SRC}/hills4.webp'                               # 远山：bl/far.py 直接写 $OUT/hills4.png
if os.path.exists(OUT+'/hills4_bl.png') and (not os.path.exists(q) or os.path.getmtime(OUT+'/hills4_bl.png')>os.path.getmtime(q)): cv2.imwrite(q,cv2.imread(p,-1),[cv2.IMWRITE_WEBP_QUALITY,92])
elif os.path.exists(q): cv2.imwrite(p,cv2.imread(q,-1))
