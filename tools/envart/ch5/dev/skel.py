"""把树的骨架单独画出来，查枝条断没断：python3 skel.py 输出.jpg [树形字母，默认 ABCDEFGH]
每种树两格：左边只有粗枝，右边加上细枝。A–C 染井吉野、D 垂枝、E 八重、F 山樱、G 斜老树、H 几根细干的小树"""
import sys,time; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..'))
from sak_trees import *
import cv2
def rend(M,px=150,W=4.2,H=4.6,yaw=.6,y0=-.3):
    """小图：把木头模型画出来看树杈接得顺不顺"""
    im=np.full((int(H*px),int(W*px),3),225,np.uint8); zb=np.full(im.shape[:2],-9.); c,s=np.cos(yaw),np.sin(yaw); L=nz(np.array([-.5,.7,.5]))
    T=[]
    for m in M:
        p=m['p']; n=m['n']; q=np.stack([p[:,0]*c-p[:,2]*s,p[:,1],p[:,0]*s+p[:,2]*c],1); nn=np.stack([n[:,0]*c-n[:,2]*s,n[:,1],n[:,0]*s+n[:,2]*c],1); f=m['i']; z=q[f][:,:,2].mean(1); sh=np.clip(nn[f].mean(1)@L,0,1)*.7+.25; sh=sh*m['ao'][f].mean(1); T+=[(z[i],q[f[i]],sh[i]) for i in range(len(f))]
    T.sort(key=lambda t:t[0])
    for z,t,s_ in T: P=np.stack([(t[:,0]+W/2)*px,(H+y0-t[:,1])*px],1); cv2.fillConvexPoly(im,np.round(P*8).astype(np.int32),tuple(float(v*s_) for v in(120,140,165)),cv2.LINE_AA,3)
    return im
rows=[]
for k in (sys.argv[2] if len(sys.argv)>2 else 'ABCDEFGH'):
    S=SPEC[k](); m=wood_mesh(S,.045,.036,[3000],k=.07,groove=.018,seed=ord(k),rb=S.r.max()*1.05); rows.append(np.hstack([rend([m[0]],px=130,H=5.2),rend([m[0],tubes(S,.045,.012,lambda r_:4,lambda i:0*i)],px=130,H=5.2)]))
if len(rows)%2: rows.append(np.full_like(rows[0],225))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]),[1,88])
