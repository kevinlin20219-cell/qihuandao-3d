"""地图的图和标题字打包进 site/film：小岛 PNG → webp，底图 → jpg，片名定格 → title.jpg，思源宋体（OFL）只取用到的字 → song.woff2"""
import cv2,os,re,numpy as np,subprocess
from PIL import Image
FW=os.environ.get('FW','/home/claude/fw'); G=os.path.abspath(os.path.dirname(__file__)+'/../..'); O=G+'/site/film/map'; os.makedirs(O,exist_ok=True)
for n in range(1,7):
    Image.open(f'{FW}/isles/{n}.png').resize((760,760),Image.LANCZOS).save(f'{O}/{n}.webp',quality=86,method=6,alpha_quality=92)
m=cv2.imread(f'{FW}/isles/map.jpg'); m=cv2.resize(m,(1920,1080),interpolation=cv2.INTER_CUBIC) if m.shape[1]!=1920 else m; 
f=m.astype(np.float32); hs=cv2.cvtColor(m,cv2.COLOR_BGR2HSV).astype(np.float32); gk=cv2.GaussianBlur(((hs[...,0]>18)&(hs[...,0]<50)&(hs[...,1]>70)).astype(np.float32),(0,0),2)[...,None]; ly=f.mean(2,keepdims=True); tr=np.clip((ly+(f-ly)*1.18)*1.20+6,0,255); f=f*(1-gk)+tr*gk   # 大树提亮
ck=(np.clip((np.arange(1080)-590)/60,0,1)[:,None]*(hs[...,1]<60))[...,None]; ck=cv2.GaussianBlur(ck.astype(np.float32),(0,0),3)[...,None]; f=f*(1-ck)+(255-(255-f)*np.float32((.62,.60,.52)))*ck   # 云提白、带一点暖
Y,X=np.mgrid[0:1080,0:1920]; d=np.hypot(X-250,(Y+60)*1.1); an=np.arctan2(Y+60,X-250); ray=.5+.5*np.sin(an*23+1.)*np.sin(an*9+.4)
g=(np.exp(-(d/620.)**2)*.42+np.exp(-(d/1250.)**2)*ray*.16)[...,None]; f=255-(255-f)*(1-g*np.float32((.62,.86,1.)))   # 左上角洒下来的晨光
cv2.imwrite(O+'/map.jpg',np.clip(f,0,255).astype(np.uint8),[1,84])
cv2.imwrite(G+'/site/film/title.jpg',cv2.resize(cv2.imread(FW+'/last_title.jpg'),(1920,1080)),[1,84])
t=re.sub(r'^\s*//.*$','',open(G+'/src/film/isles_map.ts',encoding='utf8').read(),flags=re.M); ch=''.join(sorted(set(re.findall(r'[\u4e00-\u9fff，。·]',t))))
from fontTools import subset
from fontTools.ttLib import TTCollection
c=TTCollection('/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc') if os.path.exists('/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc') else TTCollection('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'); f=next(x for x in c.fonts if 'SC' in x['name'].getDebugName(1)); o=subset.Options(); o.flavor='woff2'; o.layout_features=[]; o.name_IDs=[0,1,2,13,14]; s=subset.Subsetter(o); s.populate(text=ch+' '); s.subset(f)
for r in f['name'].names:
    if r.nameID==1: r.string='QHD Song'
f.flavor='woff2'; f.save(G+'/site/film/song.woff2'); print(len(ch),'字'); os.system(f'du -sh {G}/site/film/* {O}')
