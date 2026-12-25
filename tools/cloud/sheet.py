import sys,glob,os
from PIL import Image,ImageDraw
d,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); names=sys.argv[5].split(',') if len(sys.argv)>5 else None
fs=sorted(glob.glob(d+'/*.jpg')); fs=[f for f in fs if not names or os.path.basename(f)[:-4] in names]
h=w*9//16; rows=-(-len(fs)//cols); W=Image.new('RGB',(cols*w,rows*h))
for i,f in enumerate(fs):
  im=Image.open(f).resize((w,h)); ImageDraw.Draw(im).text((6,4),os.path.basename(f)[:-4],fill=(255,255,0)); W.paste(im,((i%cols)*w,(i//cols)*h))
W.save(out,quality=85)
