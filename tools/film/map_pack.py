"""地图的图和标题字打包进 site/film：小岛 PNG → webp，底图 → jpg，片名定格 → title.jpg，思源宋体（OFL）只取用到的字 → song.woff2"""
import cv2,os,re,numpy as np,subprocess
from PIL import Image
FW=os.environ.get('FW','/home/claude/fw'); G=os.path.abspath(os.path.dirname(__file__)+'/../..'); O=G+'/site/film/map'; os.makedirs(O,exist_ok=True)
for n in range(1,8):
    a=Image.open(f'{FW}/isles/{n}.png'); w_=1240 if n==7 else 760; a.resize((w_,round(w_*a.height/a.width)),Image.LANCZOS).save(f'{O}/{n}.webp',quality=86,method=6,alpha_quality=92)
m=cv2.imread(f'{FW}/isles/map.jpg'); m=cv2.resize(m,(1920,1080),interpolation=cv2.INTER_CUBIC) if m.shape[1]!=1920 else m; 
f=m.astype(np.float32)/255; Y,X=np.mgrid[0:1080,0:1920]
# 山谷底图：亮一点点；去一点雾，近处草地往下压暗，好放字
f=1-(1-f)**1.26; l=f.mean(2,keepdims=True); f=np.clip((l+(f-l)*1.10-.5)*1.07+.5,0,1); k=np.clip((Y-820)/260,0,1)[...,None]; f=f*(1-k*np.float32((.56,.42,.38)))*255
cv2.imwrite(O+'/map.jpg',np.clip(f,0,255).astype(np.uint8),[1,84])
cv2.imwrite(G+'/site/film/title.jpg',cv2.resize(cv2.imread(FW+'/last_title.jpg'),(1920,1080)),[1,84])
t=re.sub(r'^\s*//.*$','',open(G+'/src/film/isles_map.ts',encoding='utf8').read(),flags=re.M); ch=''.join(sorted(set(re.findall(r'[\u4e00-\u9fff，。·]',t))))
from fontTools import subset
from fontTools.ttLib import TTCollection
c=TTCollection('/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc') if os.path.exists('/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc') else TTCollection('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'); f=next(x for x in c.fonts if 'SC' in x['name'].getDebugName(1)); o=subset.Options(); o.flavor='woff2'; o.layout_features=[]; o.name_IDs=[0,1,2,13,14]; s=subset.Subsetter(o); s.populate(text=ch+' '); s.subset(f)
for r in f['name'].names:
    if r.nameID==1: r.string='QHD Song'
f.flavor='woff2'; f.save(G+'/site/film/song.woff2'); print(len(ch),'字')
from fontTools.ttLib import TTFont   # 正文用霞鹜文楷（OFL）：https://github.com/lxgw/LxgwWenKai
f=TTFont(FW+'/font/kaim.ttf'); s=subset.Subsetter(o); s.populate(text=ch+' 0123456789·'); s.subset(f)
for r in f['name'].names:
    if r.nameID==1: r.string='QHD Kai'
f.flavor='woff2'; f.save(G+'/site/film/kai.woff2'); os.system(f'du -sh {G}/site/film/* {O}')
