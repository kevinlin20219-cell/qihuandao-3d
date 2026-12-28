#!/usr/bin/env python3
"""把通用资源的贴图压小（12-27，整套上限 12 MB）。重画了某张贴图以后跑一次：squeeze.py 名字 …；不写名字就全跑。已经压过的（比表里的大小还小）自动跳过，不会反复压。
只收表里这几张：压完和压之前信噪比都在 38 分贝以上（法线图本来就受色度抽样影响，压前压后差 0.4）。樱花、树叶、灌木、柳树不压，边缘会毛。透明通道一点都不压（alpha_quality=100）：里面存的是高低，压了只剩五十几级，走近了土路上会出一圈圈木纹。"""
import io,os,sys; from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/models/hero_v1/')
T={'hero_rock_c':(82,915),'hero_rock_n':(78,660),'hero_rock_d':(80,480),'hero_turf':(80,555),'hero_grav':(80,470),'hero_path':(80,225),'hero_brick':(78,265),'hero_plank':(78,236)}   # 名字: (质量, 不超过这么多 KB 就算压过了)
for k in sys.argv[1:] or T:
  q,mx=T[k]; f=D+k+'.webp'; a=os.path.getsize(f)
  if a<=mx*1024: print(k,'压过了',a//1024,'KB'); continue
  im=Image.open(f); im.load(); b=io.BytesIO(); im.save(b,'WEBP',quality=q,alpha_quality=100,method=6,exact=True); open(f,'wb').write(b.getvalue()); print(k,a//1024,'→',b.tell()//1024,'KB')
