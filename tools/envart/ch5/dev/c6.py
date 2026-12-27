import cv2,numpy as np,sys
D='/home/claude/e5/bl6/'; o=[]
for n in sys.argv[1:]:
  a=cv2.imread(D+n+'.png',-1).astype(np.float32)/255; k=a[...,3:]; im=a[...,:3]*k+np.array([.80,.66,.52])*(1-k); h=480; im=cv2.resize(im,(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA); im=(im.clip(0,1)*255).astype(np.uint8).copy(); cv2.putText(im,n+' %.2f'%k.mean(),(8,24),0,.7,(0,0,0),2); o.append(im)
rows=[];cur=[];w=0
for im in o:
  if w+im.shape[1]>1930: rows.append(cur);cur=[];w=0
  cur.append(im);w+=im.shape[1]
rows.append(cur); W=max(sum(i.shape[1] for i in r) for r in rows); R=[]
for r in rows: x=np.hstack(r); R.append(np.hstack([x,np.full((x.shape[0],W-x.shape[1],3),255,np.uint8)]) if x.shape[1]<W else x)
cv2.imwrite('/tmp/z.jpg',np.vstack(R),[1,90])
