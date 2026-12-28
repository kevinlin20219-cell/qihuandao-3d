#!/usr/bin/env python3
"""第五章换上通用精修的石头、阔叶树、针叶树、灌木、蕨（用户 12-28 09:52 要的）。接在 pack5.py 后面跑，重复跑结果一样。樱花不换。
  1. 模型：从 hero_v1 拷进 models.wasm，换下来的旧模型拿掉
  2. 布点：从固定的旧布点（BASE）开始，位置和朝向不动，只改名字和大小；重新布点以后把新的 place.wasm 提交一次，再把 BASE 换成那个提交号
     绿树 gK/gM/gN（叶、干各一份）→ oak 一份；石头小于 .52 的 → peb（方的岩块缩小了像砖头）"""
import os,re,subprocess,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); E=H+'/../hero'; sys.path[:0]=[E,H]; import heropack as h, try_ch1 as t
BASE='fb9d03c'; S=H+'/../../../site/models/'; D=S+'ch5_env/'; V=S+'hero_v1/'; G=os.path.abspath(H+'/../../..')
old=lambda f:subprocess.check_output(['git','show',f'{BASE}:site/models/ch5_env/{f}'],cwd=G)
P=t.rd(old('place.wasm')); n0=sum(map(len,P.values()))
def scale(v,k): v=v.copy(); v['p'][:,3]=np.clip(np.round(v['p'][:,3]*k),1,65535); return v
def put(k,v): P[k]=np.concatenate([P[k],v]) if k in P else v
for a,k in(('gK',.93),('gM',.92),('gN',.93)): put('oak',scale(P.pop(a),k)); P.pop('gt'+a[1])
for i in range(5):
    v=P['rock%d'%i]; s=v['p'][:,3]/3000; P['rock%d'%i]=v[s>=.52]; put('peb',scale(v[s<.52],.80))
v=P['rock2']; s=v['p'][:,3]/3000; q=np.concatenate([P['peb'],P['pebb']]); X=v['p'][:,None,[0,2]].astype(float)-q['p'][None,:,[0,2]]; m=(s<1)&~(np.hypot(X[...,0],X[...,1])<s[:,None]*.8*128).any(1); P['rock2']=v[~m]; put('rockg',v[m]); print('rockG',m.sum(),'块，里面埋着卵石、照旧的',((s<1)&~m).sum())      # 小块用劈平了的 rockG；它矮一截，里面埋着卵石的会露出来，照旧
v=P['fern']; m=(np.arange(len(v))*7)%11<6; put('fernA',scale(v[m],.95)); P['fern']=v[~m]      # 原来树下全是玉簪：一半多换成蕨，两样混着长
def add(k,x,y,z,s,r=0,c=128):      # 添一件：章节坐标、大小、朝向（0–255）
    v=np.zeros(1,P[k].dtype); v['p'][0]=[round((q+256)*128) for q in(x,y,z)]+[round(s*3000)]; v['y']=r; v['r']=c; P[k]=np.concatenate([P[k],v])
p=P['peb']['p']; w=p[:,:3]/128-256; m=np.hypot(w[:,0]-13.54,w[:,2]+35.02)<.05; assert m.sum()==1; p[m,1]-=round(.15*128)      # 镜子岛（评审 10 右下）那块岸石：外侧的岸往下斜，石底悬出来一截，往下埋
for x,y,z,s,r in((13.90,-.60,-35.22,.30,40),(13.86,-.58,-34.72,.24,170)): add('peb',x,y,z,s,r)      # 外侧垒两块半没在水里的
t.wr(D+'place.wasm',P)
open('/tmp/m5.wasm','wb').write(old('models.wasm')); M=h.read('/tmp/m5.wasm'); h.write(D+'models.wasm',M)
n=0
for f,k in(('trees',['treeA','treeA_b','treeA_c','treeD','treeD_b']),('hero',['rockB','rockC','rockE','rockF','rockG','pebA','pebB','pebC']),('pines',['firA','firA_b','pinA']),('shrub',['shrA','shrA_b','shrC','shrD','shrD_b']),('low',['fernA','fernA_b','shrB','shrBf','shrB_b'])): n+=len(h.take(V+f+'.wasm',D+'models.wasm',k))
M=h.read(D+'models.wasm')
def fit(ks,q):      # 缩到和旧的一样大，不挤到路上
    for k in ks:
        for f in(k,k+'F'): M[f]['p']=M[f]['p']*q
fit(['shrA'],[.58,.58,.72]); fit(['shrA_b'],[.59,.58,.65]); fit(['shrD'],[.74,.81,.71]); fit(['shrD_b'],[.71,.78,.76]); fit(['shrB'],[.86,.76,.85]); fit(['shrBf'],[.71,.74,.79]); fit(['shrB_b'],[.78,.79,.82]); fit(['shrC'],[.52,.34,.52]); fit(['fernA','fernA_b'],[.86,1.12,.86])
for k in[k for k in M if re.fullmatch(r'oak(_[bcd])?|oakF(_b)?|pine(_b)?|pineF(_b)?|fern|bush[ABC]',k)]: M.pop(k)
# 竹子：换成五种丛（bamboo5.py），叶子两格贴进 leaf5.webp
import bamboo5,cv2; [M.pop(k,None) for k in('bamboo','bamboo_b','bambF')]; M.update(bamboo5.build())
im=cv2.imdecode(np.frombuffer(old('leaf5.webp'),np.uint8),-1); cv2.imwrite(D+'leaf5.webp',bamboo5.paste(im,H+'/bl_out'),[cv2.IMWRITE_WEBP_QUALITY,88])
h.write(D+'models.wasm',M); print({k:len(v['i']) for k,v in M.items() if k[:3]=='bam'},'leaf5',os.path.getsize(D+'leaf5.webp')//1024,'KB'); print('通用精修：拷进',n,'个；布点',n0,'→',sum(map(len,P.values())),{k:len(P[k]) for k in('oak','peb','rock0','rock1','pine','pineF')},'models.wasm',os.path.getsize(D+'models.wasm')//1024,'KB')
