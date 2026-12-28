"""地图的图和标题字打包进 site/film：小岛 PNG → webp，底图 → jpg，片名定格 → title.jpg，思源宋体（OFL）只取用到的字 → song.woff2"""
import cv2,os,re,numpy as np,subprocess
from PIL import Image
FW=os.environ.get('FW','/home/claude/fw'); G=os.path.abspath(os.path.dirname(__file__)+'/../..'); O=G+'/site/film/map'; os.makedirs(O,exist_ok=True)
for n in range(1,7):
    a=Image.open(f'{FW}/isles/{n}.png'); x=np.array(a).astype(np.float32); h=x.shape[0]; x[...,3]*=np.clip((.985-np.arange(h)/h)/.16,0,1)[:,None]**.8  # 瀑布在底下化进云里
    a=Image.fromarray(x.astype(np.uint8)); a.resize((600,600),Image.LANCZOS).save(f'{O}/{n}.webp',quality=84,method=6,alpha_quality=90)
m=cv2.imread(f'{FW}/isles/map.jpg'); m=cv2.resize(m,(1920,1080),interpolation=cv2.INTER_CUBIC) if m.shape[1]!=1920 else m; 
f=m.astype(np.float32); Y,X=np.mgrid[0:1080,0:1920]; sun=np.clip(1.25*np.exp(-((X-732)**2+(Y-68)**2)/230.**2),0,1)   # 顶上压暗好放字，太阳不压
v=np.clip(1-np.arange(1080)/330,0,1)[:,None]*np.ones((1,1920)); v=(v*.42*(1-sun))[...,None]; f=f*(1-v)+np.float32((52,20,30))*v; cv2.imwrite(O+'/map.jpg',np.clip(f,0,255).astype(np.uint8),[1,84])
cv2.imwrite(G+'/site/film/title.jpg',cv2.resize(cv2.imread(FW+'/last_title.jpg'),(1920,1080)),[1,84])
t=re.sub(r'^\s*//.*$','',open(G+'/src/film/isles_map.ts',encoding='utf8').read(),flags=re.M); ch=''.join(sorted(set(re.findall(r'[\u4e00-\u9fff，。·]',t))))
from fontTools import subset
from fontTools.ttLib import TTCollection
c=TTCollection('/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc') if os.path.exists('/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc') else TTCollection('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'); f=next(x for x in c.fonts if 'SC' in x['name'].getDebugName(1)); o=subset.Options(); o.flavor='woff2'; o.layout_features=[]; o.name_IDs=[0,1,2,13,14]; s=subset.Subsetter(o); s.populate(text=ch+' '); s.subset(f)
for r in f['name'].names:
    if r.nameID==1: r.string='QHD Song'
f.flavor='woff2'; f.save(G+'/site/film/song.woff2'); print(len(ch),'字'); os.system(f'du -sh {G}/site/film/* {O}')
