"""拼放大图：python3 crop.py 输出 文件:x0,y0,x1,y1 …（每行两格）"""
import cv2,sys,numpy as np
W=960; T=[]
for a in sys.argv[2:]:
    f,b=a.rsplit(':',1); im=cv2.imread(f); x0,y0,x1,y1=map(int,b.split(',')); q=im[y0:y1,x0:x1]; T.append(cv2.resize(q,(W,int(W*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_CUBIC))
R=[]
for i in range(0,len(T),2):
    r=T[i:i+2]; h=max(x.shape[0] for x in r); r=[cv2.copyMakeBorder(x,0,h-x.shape[0],0,0,cv2.BORDER_CONSTANT) for x in r]
    if len(r)<2: r.append(np.zeros_like(r[0]))
    R.append(np.hstack(r))
o=np.vstack(R); s=min(1,1900/o.shape[1],2100/o.shape[0]); cv2.imwrite(sys.argv[1],cv2.resize(o,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[1,90]); print(o.shape,s)
