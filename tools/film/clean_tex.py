"""清掉佑佑、甲溯卫衣贴图上的杂色斑（只给片子用，游戏里的模型不动）。返回清理后的 PNG 路径"""
import cv2, numpy as np, os
def clean(name,src,out):
    a=cv2.imread(src); h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV); H,S,V=[h[...,i].astype(int) for i in range(3)]
    cl=((H>=18)&(H<=32)&(S>135)&(V>120)) if name=='jiashuo' else (((H<=7)|(H>=174))&(S>170)&(V>165)); cl[2010:]=False; cl=cv2.morphologyEx(cl.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(51,51)); hull=cv2.morphologyEx(cl,cv2.MORPH_CLOSE,k); hole=((hull>0)&(cl==0)).astype(np.uint8); hole[2010:]=0; n,L,st,_=cv2.connectedComponentsWithStats(hole,connectivity=4); m=np.zeros(cl.shape,np.uint8); ex=[(1065,1454),(972,1815),(1880,1324),(611,287),(1982,500)] if name=='jiashuo' else [(1403,1753)]
    for i in range(1,n):
        x,y,w,hh,ar=st[i]; 
        if ar<12 or ar>2600 or any(abs(x+w/2-q[0])<105 and abs(y+hh/2-q[1])<105 for q in ex): continue
        c=(L[y:y+hh,x:x+w]==i).astype(np.uint8); c=cv2.copyMakeBorder(c,4,4,4,4,cv2.BORDER_CONSTANT); r=cv2.dilate(c,np.ones((7,7),np.uint8))-c; y0,x0=y-4,x-4; Y,X=np.nonzero(r); ok=(Y+y0>=0)&(X+x0>=0)&(Y+y0<cl.shape[0])&(X+x0<cl.shape[1]); f=cl[Y[ok]+y0,X[ok]+x0].mean() if ok.any() else 0
        if f>.86: m[L==i]=1
    for sx,sy,r_ in ([(1392,288,62)] if name=='jiashuo' else [(1877,709,52)]): # 用 sc_hill.py uv 从画面反查出来的
        c=np.zeros(cl.shape,np.uint8); cv2.circle(c,(sx,sy),r_,1,-1); m[(c>0)&(cl==0)]=1
    m=cv2.dilate(m,np.ones((9,9),np.uint8)); b=cv2.inpaint(a,m,7,cv2.INPAINT_TELEA); cv2.imwrite(out,b); print(name,'清掉',int(m.sum()),'像素'); return a,b,m
if __name__=='__main__':
    o=[]
    for k in('jiashuo','youyou'): a,b,m=clean(k,f'/tmp/tex_{k}_{k}_all_color.png',f'/home/claude/fw/clean_{k}.png'); q=a.copy(); q[m>0]=(255,0,255); o+=[q[:2010],b[:2010]]
    cv2.imwrite('/tmp/c.jpg',np.vstack([np.hstack([cv2.resize(x,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA) for x in o[i:i+2]]) for i in(0,2)]))
