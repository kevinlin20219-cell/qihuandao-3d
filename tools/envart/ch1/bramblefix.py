#!/usr/bin/env python3
"""只重做荆棘这一件，直接换进 site/models/ch1_env/models.wasm，别的模型一个字节不动。做法写在 veg1.py 的 bramble()；整套重跑（mk1.sh）时用不着它。"""
import numpy as np, struct, json, os
HERE=os.path.dirname(os.path.abspath(__file__)); F=HERE+'/../../../site/models/ch1_env/models.wasm'; src=open(HERE+'/veg1.py').read(); __file__=HERE+'/veg1.py'; exec(src[:src.index("\nNEW={")])
b_=open(F,'rb').read(); n_=struct.unpack('<I',b_[:4])[0]; H=json.loads(b_[4:4+n_]); size=lambda q:q[1]*24+(q[2]*2+3)//4*4; D={k:b_[4+n_+q[0]:4+n_+q[0]+size(q)] for k,q in H.items()}
m=bramble(6); D['bramble']=m['p'].astype('<f4').tobytes()+np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes()+np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes()+np.clip(np.round(m['c']*255*[.9,1,1,1]),0,255).astype('u1').tobytes()+(lambda i:i+b'\0'*(-len(i)%4))(m['i'].astype('<u2').tobytes()); H['bramble'][1:]=[len(m['p']),len(m['i'])*3]
off=0
for k in H: H[k][0]=off; off+=len(D[k])
j=json.dumps(H).encode(); j+=b' '*(-len(j)%4); open(F,'wb').write(struct.pack('<I',len(j))+j+b''.join(D[k] for k in H)); print('荆棘',len(m['i']),'面',len(m['p']),'点',m['p'].min(0).round(2),m['p'].max(0).round(2))
