"""主界面动态画面的遮罩 → site/film/map/m0–m7.webp、6w.webp、wheel.webp，水车的位置写进 src/film/isles_wheel.ts。先跑 MASK=1 的 sc_isles.py（1–7）和 sc_hill.py，再跑 WHEEL=0、WHEEL=1 的 sc_isles.py 6
每张四格灰度上下叠：岛 = 摆动 / 水流（瀑布 255、溪 160、湖 80）/ 灯火 / 水车前面的东西；底图 = 云 / 水 / 草 / 空"""
import cv2,os,numpy as np; from PIL import Image
FW=os.environ.get('FW','/home/claude/fw'); G=os.path.abspath(os.path.dirname(__file__)+'/../..'); O=G+'/site/film/map'
def save(n,B,w,h,q=74): Image.fromarray(np.vstack([cv2.resize(np.clip(b,0,255).astype(np.uint8),(w,h),interpolation=cv2.INTER_AREA) for b in B])).convert('L').save(f'{O}/{n}.webp',quality=q,method=6)
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s); dil=lambda a,k:cv2.dilate(a.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
m=np.load(FW+'/isles/mmap.npz'); mi=m['mi']; H,W=mi.shape; sky=(m['z']>1e8).astype(np.float32); y=np.arange(H)[:,None]
near=np.clip(1-blur(1-cv2.erode(sky,np.ones((25,25))),16)*1.0,0,1); cl=near*sky; wt=blur(cv2.erode((mi==1).astype(np.float32),np.ones((3,3))),1.2); gs=blur(((mi==2)&(m['z']<120)).astype(np.float32),2.); tr=blur(np.isin(mi,(3,)).astype(np.float32),2)*.35
save('m0',[cl*255,wt*255,np.maximum(gs,tr)*255,cl*0],960,540)
for n in range(1,8):
    z=np.load(f'{FW}/isles/m{n}.npz'); mi=z['mi']; h,w=mi.shape; k=w/1000
    sw=np.zeros((h,w),np.float32); [sw.__setitem__(mi==a,b) for a,b in((1,.85),(6,.42),(5,.16),(8,1.))]; sw=blur(dil(sw,int(9*k)|1),3.*k)
    wa=np.zeros((h,w),np.float32); [wa.__setitem__(mi==a,b) for a,b in((2,1.),(3,.63),(4,.31))]; wa=cv2.medianBlur((wa*255).astype(np.uint8),5).astype(np.float32)/255; wa=blur(wa,.7*k)
    gl=blur((mi==7).astype(np.float32),1.4*k); oc=np.zeros((h,w),np.float32)
    if n==6: a1=cv2.imread(FW+'/isles/6w1.png',-1)[...,3]>128; oc=blur((dil((a1&(z['oi']!=9)).astype(np.float32),3)>0).astype(np.float32),.8)
    s_=.40; save(f'm{n}',[sw*255,wa*255,gl*255,oc*255],int(w*s_/(1.12 if n==7 else 1.)),int(h*s_/(1.12 if n==7 else 1.)))
for a,b in(('6w0','6w'),('6w1','wheel')): Image.open(f'{FW}/isles/{a}.png').resize((1000,1000),Image.LANCZOS).save(f'{O}/{b}.webp',quality=86,method=6,alpha_quality=92)
C,X,Z=np.load(FW+'/isles/m6.npz')['wheel']; M=np.linalg.inv(np.stack([X-C,Z-C],1)); v=[*C,M[0,0],M[1,0],M[0,1],M[1,1]]; open(G+'/src/film/isles_wheel.ts','w',encoding='utf8').write('// 水车在第六座岛图里的位置和倾斜（tools/film/map_live_pack.py 写的）\nexport const WHEEL = ['+', '.join('%.4f'%q for q in v)+'];\n'); print(v); os.system(f'ls -la {O}')
