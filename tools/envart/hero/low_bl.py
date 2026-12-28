#!/usr/bin/env python3
"""矮植物贴图（通用精修）：Blender 里摆真叶子拍下来 → site/models/hero_v1/hero_low.webp（1024²）。
存法同 hero_leaf：R 明暗、G 每片叶子的随机数、B 叶脉，A 透明；颜色在着色器里给。
排版（像素）：蕨叶 0,0 320×1024 | 藤条 320,0 192×1024 | 圆叶团 512,0 512×512 | 爬藤片 512,512 384×384 | 小花 896,512 128×128（颜色另给）| 满铺圆叶 896,640 128×128
用法：python3 low_bl.py [格子名…|pack]"""
import os,sys,math,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import leaf_bl as L
def run(shot,put,twig):
  import bpy
  from mathutils import Vector,Euler
  rot=lambda yaw,pit=0,rol=0: Euler((0,0,yaw)).to_quaternion()@Euler((pit,rol,0)).to_quaternion()
  def blade(nm,prof,ln,fold=.25,curl=.3,flat_uv=None):
    """按轮廓做一片叶子：prof(t)=半宽；沿 +Y 长"""
    V=[];F=[];U=[]; n=len(prof)
    for i,w in enumerate(prof):
      t=i/(n-1)
      for s in(-1,-.5,0,.5,1): V.append((s*w,ln*t,abs(s)*w*fold-curl*ln*t*t)); U.append(flat_uv or (s*.5+.5,t))
    for i in range(n-1):
      for j in range(4): a=i*5+j; F.append((a,a+1,a+6,a+5))
    m=bpy.data.meshes.new(nm); m.from_pydata(V,[],F); u=m.uv_layers.new(name='u')
    for p in m.polygons:
      p.use_smooth=True
      for li in p.loop_indices: u.data[li].uv=U[m.loops[li].vertex_index]
    return m
  def fan(nm,R,fold=.12,flat_uv=None,cup=0.):
    """掌形叶 / 花：从叶柄处放射的轮廓。R=[(角度°,半径)…]，0° 朝 +Y"""
    V=[(0,0,0)];U=[flat_uv or (.5,.1)];F=[]; n=len(R)
    for k,(a,r) in enumerate(R):
      a=math.radians(a); x,y=math.sin(a)*r,math.cos(a)*r
      V.append((x*.5,y*.5,abs(x)*fold*.5+cup*.3*r)); V.append((x,y,abs(x)*fold-.10*r+cup*r)); q=.5 if abs(k%4)==0 else .5+.5*math.sin(a); U+=[flat_uv or (q,.4),flat_uv or (q,.9)]
    for k in range(n-1): a=1+k*2; F+=[(0,a+2,a),(a,a+2,a+3,a+1)]
    m=bpy.data.meshes.new(nm); m.from_pydata(V,[],F); u=m.uv_layers.new(name='u')
    for p in m.polygons:
      p.use_smooth=True
      for li in p.loop_indices: u.data[li].uv=U[m.loops[li].vertex_index]
    return m
  mat=lambda me,A:[m.materials.append(A) for m in me] and me
  IVY=[(-150,.45),(-118,.62),(-88,.50),(-70,.52),(-52,.80),(-28,.52),(-14,.70),(0,1.02),(14,.70),(28,.52),(52,.80),(70,.52),(88,.50),(118,.62),(150,.45)]
  def frond(S,A):
    """蕨叶：一根叶轴，两边一对对羽片，每片羽片又有一排圆齿；下三分之一最宽，往梢越来越短"""
    r=np.random.default_rng(3)
    def pinna(k,n=30):   # 一整片羽片，只有边上是圆齿，中间一条脉。不能拆成一粒粒小叶：近看像针织布
      V=[];F=[];U=[]
      for i in range(n+1):
        t=i/n; e=.150*(1-t)**.62*min(1,.45+t*6)*(1.-.30*(1-abs(math.sin(math.pi*t*9.5)))**1.6); sk=.05*abs(math.sin(math.pi*t*9.5))
        for q in(-1,-.55,0,.55,1): V.append((q*e,t+(sk if abs(q)==1 else 0)*(1-t),.035*(1-q*q)*(1-t)-.10*t*t)); U.append((.5+q*.46,.25+.02*t))
      for i in range(n):
        for j in range(4): a=i*5+j; F.append((a,a+1,a+6,a+5))
      m=bpy.data.meshes.new('p%d'%k); m.from_pydata(V,[],F); u=m.uv_layers.new(name='u')
      for p in m.polygons:
        p.use_smooth=True
        for li in p.loop_indices: u.data[li].uv=U[m.loops[li].vertex_index]
      return m
    me=mat([pinna(k) for k in range(3)],A); twig(S,A,[(0,-.98,.06),(0,-.3,.08),(0,.5,.07),(0,.96,.05)],.012); N=25
    for i in range(N):
      t=(i+.6)/N; y=-.86+1.80*t; l=.30*(min(1,(t+.10)/.30)**.7)*(1-t)**.62*1.12+.012
      for s in(-1,1): put(S,me[r.integers(3)],Vector((0,y+s*.012,.05+r.uniform(0,.03))),rot(-s*(1.33-.55*t+r.normal(0,.035)),r.normal(.02,.06),r.normal(0,.12)),min(l,.302)*r.uniform(.93,1.05))
  def strand(S,A):
    """垂下来的藤条：细茎弯弯地往下，叶子有大有小、尖朝下，越到梢越小"""
    r=np.random.default_rng(14); me=mat([fan('i%d'%k,[(a,q*r.uniform(.92,1.08)) for a,q in IVY]) for k in range(3)],A); P=[(.035*math.sin(6*t+.5),.97-1.93*t,.05) for t in np.linspace(0,1,12)]; twig(S,A,P,.010)
    for i in range(34):
      t=(i+.4)/34; x=.035*math.sin(6*t+.5); y=.95-1.86*t; s=1 if i%2 else -1; sz=(.105 if i%3 else .128)*(1-.50*t)*r.uniform(.85,1.12); put(S,me[r.integers(3)],Vector((x+s*sz*.42,y,.05+.05*r.random()+(.05 if i%3==0 else 0))),rot(math.pi+s*r.uniform(.25,.75),r.normal(.15,.12),r.normal(0,.2)),sz)
  def mat_(S,A):
    """贴墙的爬藤：叶子像瓦片一样一片压一片，尖都朝下，边上零零散散"""
    r=np.random.default_rng(21); me=mat([fan('i%d'%k,[(a,q*r.uniform(.92,1.08)) for a,q in IVY]) for k in range(3)],A); P=[]
    for k in range(4000):
      if len(P)>=54: break
      a=r.uniform(0,6.283); q=math.sqrt(r.random()); R=.72*(1+.13*math.sin(3*a+1)+.08*math.sin(5*a)); x,y=q*R*math.cos(a),q*R*math.sin(a)
      if any((x-u)**2+(y-v)**2<.021 for u,v,_ in P): continue
      P.append((x,y,q))
    for x,y,q in sorted(P,key=lambda t:t[1]): put(S,me[r.integers(3)],Vector((x,y+.07,.25-.18*q+.10*(1-y)*.5+r.uniform(0,.05))),rot(math.pi+r.normal(0,.42),r.normal(.22,.10),r.normal(0,.18)),r.uniform(.27,.36)*(1-.18*q))
  OB=[.012,.045,.075,.095,.100,.085,.050,.004]
  def rosette(S,me,r,p,s,yaw0,tilt):
    for k,(n,pit,q) in enumerate(((5,-.10,1.),(4,.42,.80),(3,.85,.55))):
      for j in range(n): put(S,me[r.integers(len(me))],Vector(p)+Vector((0,0,.03*k)),Euler((tilt[0],tilt[1],0)).to_quaternion()@rot(yaw0+j*6.283/n+k*.6+r.normal(0,.1),pit+r.normal(0,.08),r.normal(0,.12)),s*q)
  def round_(S,A):
    """圆叶灌木的一簇：一个个莲座挤在一起，叶子圆头、厚。莲座要大、要少：小了几米以外糊成一团线，像毛线球；边上伸出几根带叶的嫩枝，轮廓不圆"""
    r=np.random.default_rng(6); me=mat([blade('o%d'%k,[w*r.uniform(.95,1.08) for w in OB],.30,.30,.18) for k in range(3)],A); P=[]
    for k in range(3000):
      if len(P)>=15: break
      a=r.uniform(0,6.283); q=math.sqrt(r.random()); R=.60*(1+.20*math.sin(3*a+.6)+.12*math.sin(5*a)); x,y=q*R*math.cos(a),q*R*math.sin(a)
      if any((x-u)**2+(y-v)**2<.070 for u,v,_ in P): continue
      P.append((x,y,q))
    for x,y,q in sorted(P,key=lambda t:-t[2]): rosette(S,me,r,(x,y,.6*(1-q*q)),r.uniform(1.15,1.50),r.uniform(0,6.28),(-y*.55,x*.55))
    for a,l in((.35,.95),(1.25,.98),(2.3,.94),(3.6,.90),(5.3,.92)):   # 嫩枝
      d=Vector((math.cos(a),math.sin(a),0))
      for k in range(5):
        t=.52+.11*k; s=1 if k%2 else -1; put(S,me[r.integers(3)],d*(l*t)+Vector((0,0,.10)),rot(a-math.pi/2+s*(.75-.11*k),.18+r.normal(0,.08),r.normal(0,.15)),1.10-.13*k)
  def carp(S,A):
    r=np.random.default_rng(9); me=mat([blade('o%d'%k,OB,.30,.30,.18) for k in range(2)],A)
    for x in np.arange(-1.2,1.3,.42):
      for y in np.arange(-1.2,1.3,.42): rosette(S,me,r,(x+r.normal(0,.08),y+r.normal(0,.08),r.uniform(0,.15)),r.uniform(1.4,1.75),r.uniform(0,6.28),(r.normal(0,.2),r.normal(0,.2)))
  def bloom(S,A):
    r=np.random.default_rng(2); pe=mat([blade('b',[.05,.16,.27,.33,.30,.17,.02],.78,-.12,-.10,(.30,.3))],A); ce=mat([fan('c',[(a,.17) for a in range(0,361,30)],0,(.5,.5),.3)],A)
    for j in range(5): put(S,pe[0],Vector((0,0,.02*(j%2))),rot(j*6.283/5+r.normal(0,.05),.06),1.12)
    put(S,ce[0],Vector((0,0,.12)),rot(0),1.)
  shot('l_frond',frond); shot('l_strand',strand); shot('l_round',round_); shot('l_ivy',mat_); shot('l_bloom',bloom,256); shot('l_carp',carp,512)
def pack():
  from PIL import Image
  T=np.zeros((1024,1024,4),np.float32); c=L.cell; f=c('l_frond',1024); T[:,:320]=f[:,352:672]; f=c('l_strand',1024); T[:,320:512]=f[:,416:608]; T[:512,512:]=c('l_round',512); T[512:896,512:896]=c('l_ivy',384); T[512:640,896:]=c('l_bloom',128); T[640:768,896:]=c('l_carp',128); T[640:768,896:,3]=1
  I=(np.clip(T,0,1)*255+.5).astype(np.uint8); I=np.where(I[...,3:]<8,np.dstack([I[...,:3],np.zeros_like(I[...,3])]),I); f=os.path.join(L.HERE,'../../../site/models/hero_v1/hero_low.webp'); import green_paint; green_paint.put(I,green_paint.pad(),896,768); assert (I[768:896,896:,3]>99).mean()>.5,'睡莲叶没画上'; Image.fromarray(I,'RGBA').save(f,quality=84,method=6,exact=True,alpha_quality=90);   # 睡莲叶归 green_paint.py 画，借住在 896,768 那一格：这里整张重存，漏了它睡莲就只剩水影
  print('hero_low.webp',os.path.getsize(f)//1024,'KB')
  cv2.imwrite('/tmp/low.png',np.dstack([I[...,2]//3,I[...,0],I[...,1]//2])*(I[...,3:]>100)+(I[...,3:]<=100)*np.uint8(60))
if __name__=='__main__':
  if 'pack' not in sys.argv: L.blender(run)
  pack()
