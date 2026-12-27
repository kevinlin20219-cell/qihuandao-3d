"""第五章羊皮书：① 羊皮纸底图 src/level/ch5_parchment.webp（破边、烧痕、水渍、折痕，程序生成）；② 手写字体子集 src/level/ch5_ink.woff2。
字体：La Belle Aurore（Kimberly Geswein，SIL OFL 1.1），npm 包 @fontsource/la-belle-aurore；子集改名 QHD Ink，授权见 src/level/ch5_ink_OFL.txt。
用法：python3 tools/envart/ch5/parchment.py <la-belle-aurore 包目录>；最后打印每个字的宽度表，贴进 ch5_gate.ts 的 ADV。"""
import sys,glob,json,os,shutil,numpy as np,cv2
R=os.path.abspath(os.path.dirname(__file__)+'/../../..')+'/src/level/'; W,H=1280,720; rng=np.random.default_rng(7)
def noise(cell,seed,oct=4):
    r=np.random.default_rng(seed); o=np.zeros((H,W),np.float32); a=1.; s=0.
    for k in range(oct):
        c=max(2,cell>>k); g=r.random((H//c+3,W//c+3)).astype(np.float32); o+=a*cv2.resize(g,(W+2*c,H+2*c),interpolation=cv2.INTER_CUBIC)[c:c+H,c:c+W]; s+=a; a*=.55
    return o/s
y,x=np.mgrid[0:H,0:W].astype(np.float32)
edge=np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y)); tear=edge-(noise(90,1)*46+noise(14,2,3)*16-14)         # 撕破的边
for cx,cy,r in [(1262,110,60),(20,560,46),(720,716,38),(1190,700,64)]: tear=np.minimum(tear,np.hypot(x-cx,y-cy)-r-noise(24,5)*26)   # 缺角
al=np.clip(tear/1.6,0,1); base=np.array([150,196,226],np.float32); im=np.repeat(base[None,None],H,0).repeat(W,1)               # BGR
m=noise(260,3)-.5; f=noise(9,4,2)-.5; fib=cv2.GaussianBlur(np.random.default_rng(9).random((H,W)).astype(np.float32),(0,0),sigmaX=9,sigmaY=.7); fib=(fib-fib.mean())/fib.std()
im*=(1+m*.42+f*.07+fib*.018)[...,None]; im*=1-np.array([.42,.27,.15],np.float32)*np.exp(-np.clip(tear,0,None)/46)[...,None]*.95   # 靠边发黄发暗
im*=1-np.array([.62,.56,.46],np.float32)*np.exp(-np.clip(tear,0,None)/7)[...,None]                                                # 边缘焦痕
for cx,cy,r,k in [(1040,560,120,.16),(230,120,86,.12),(610,300,58,.07)]:                                                          # 水渍：里面淡，边上一圈深
    d=np.hypot(x-cx,(y-cy)*1.1)-r-(noise(60,int(cx))-.5)*60; ring=np.exp(-(d/5)**2)*k*1.3+(d<0)*k*.35; im*=1-ring[...,None]*np.array([1,.8,.6],np.float32)
for px in (430,858): d=x-px-(noise(120,px)-.5)*7; im*=1-(np.exp(-(d/2.2)**2)*.2)[...,None]; im*=1+(np.exp(-((d-5)/3.5)**2)*.07)[...,None]   # 折痕
d=y-352-(noise(120,77)-.5)*7; im*=1-(np.exp(-(d/2.2)**2)*.18)[...,None]; im*=1+(np.exp(-((d-5)/3.5)**2)*.06)[...,None]
sp=np.zeros((H,W),np.float32)
for _ in range(46): cv2.circle(sp,(int(rng.integers(40,W-40)),int(rng.integers(40,H-40))),int(rng.choice([1,1,2,2,3])),float(rng.uniform(.15,.5)),-1,cv2.LINE_AA)
im*=1-cv2.GaussianBlur(sp,(0,0),.7)[...,None]*.7; out=np.dstack([np.clip(im,0,255),al*255]).astype(np.uint8); cv2.imwrite(R+'ch5_parchment.webp',out,[cv2.IMWRITE_WEBP_QUALITY,80]); print('羊皮纸',os.path.getsize(R+'ch5_parchment.webp')//1024,'KB')
from fontTools import subset; from fontTools.ttLib import TTFont
P=sys.argv[1]; t=TTFont(glob.glob(P+'/files/*latin-400-normal.woff2')[0]); o=subset.Options(); o.flavor='woff2'; o.layout_features=[]; s=subset.Subsetter(o); s.populate(text=''.join(chr(c) for c in range(32,127))+'—’'); s.subset(t)
for n in t['name'].names:
    if n.nameID in (1,4,6,16): n.string='QHDInk' if n.nameID==6 else 'QHD Ink'
t.flavor='woff2'; t.save(R+'ch5_ink.woff2'); shutil.copy(P+'/LICENSE',R+'ch5_ink_OFL.txt'); u=t['head'].unitsPerEm; hm=t['hmtx']; cm=t.getBestCmap(); print('字体',os.path.getsize(R+'ch5_ink.woff2')//1024,'KB'); print(json.dumps({chr(c):round(hm[g][0]/u,3) for c,g in cm.items() if chr(c).isalpha() or chr(c) in ' ,.:—'},ensure_ascii=False,separators=(',',':')))
