import cv2,numpy as np,sys
D=sys.argv[1]+'/'; L=[a.split(':') for a in sys.argv[2].split(';')]; R=[]
import glob
for n,b in L:
  x0,y0,x1,y1=map(int,b.split(',')); f=glob.glob(D+n+'*.jpg')[0]; im=cv2.resize(cv2.imread(f)[y0:y1,x0:x1],(660,440),interpolation=cv2.INTER_CUBIC); cv2.putText(im,n+' '+b,(6,22),0,.55,(0,0,255),2); R.append(im)
while len(R)%3: R.append(np.zeros_like(R[0]))
cv2.imwrite('/tmp/q.jpg',np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]),[1,88])
