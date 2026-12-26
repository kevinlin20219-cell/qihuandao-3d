#!/usr/bin/env python3
"""从共用模型 env_common/models.wasm 里拷出第一章要的石头（雕刻烘焙过的 rock / block / slab、碎石 pebb），并进第一章自己的 common.wasm；
同时把石头的顶点存成 $OUT/rocks.npz，布点时按真实大小摆。其它模型保持第一章原来那一份不动。"""
import struct,json,re,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); S=HERE+'/../../../site/models/'; OUT=os.environ.get('OUT','/home/claude/w_ch1')
def rd(f):
  b=open(f,'rb').read(); n=struct.unpack('<I',b[:4])[0]; H=json.loads(b[4:4+n]); return {k:(nv,ni,b[4+n+o:4+n+o+nv*24+ni*2]) for k,(o,nv,ni) in H.items()}
pat=r'rock\d|block|slab|pebb'; R={k:v for k,v in rd(S+'ch1_env/common.wasm').items() if not re.match(pat,k)}; R|={k:v for k,v in rd(S+'env_common/models.wasm').items() if re.match(pat,k)}
H={}; blob=b''
for k,(nv,ni,b) in R.items(): H[k]=[len(blob),nv,ni]; blob+=b+b'\0'*(-len(b)%4)
h=json.dumps(H).encode(); h+=b' '*(-len(h)%4); open(S+'ch1_env/common.wasm','wb').write(struct.pack('<I',len(h))+h+blob)
q={}
for k,(nv,ni,b) in R.items():
  if re.fullmatch(r'rock\d|block.|slab.',k): p=np.frombuffer(b,'<f4',nv*3).reshape(-1,3); n=np.frombuffer(b,'i1',nv*4,nv*12).reshape(-1,4)[:,:3]/127.; i=k.replace('rock',''); q[i+'_p']=p; q[i+'_n']=n; print(k,p.min(0).round(2),p.max(0).round(2))
np.savez(OUT+'/rocks.npz',**q)
# 石头的烘焙图集缩到 1024²（原来 2048²，显存多 16 MB）：大石头近看的细节来自 rockn.webp，图集只管棱角和大明暗
import cv2; from PIL import Image
_a=cv2.imread(S+'env_common/rockb.webp',-1); _a=cv2.resize(_a,(1024,1024),interpolation=cv2.INTER_AREA); Image.fromarray(cv2.cvtColor(_a,cv2.COLOR_BGRA2RGBA)).save(S+'ch1_env/rockb.webp',quality=88,alpha_quality=88,method=6,exact=True)
