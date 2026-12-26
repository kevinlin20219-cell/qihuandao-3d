import cv2,glob,numpy as np,sys
F=sorted(glob.glob(sys.argv[1]+'/*.jpg'))
for nm,S in(('/tmp/ra.jpg',F[:9]),('/tmp/rb.jpg',F[9:18])):
  T=[cv2.resize(cv2.imread(f),(800,500),interpolation=cv2.INTER_AREA) for f in S]; cv2.imwrite(nm,np.vstack([np.hstack(T[i:i+3]) for i in(0,3,6)]),[1,88])
