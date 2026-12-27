#!/usr/bin/env python3
"""针叶贴图（通用精修）：Blender 里摆真的针叶小枝拍下来 → site/models/hero_v1/hero_pine.webp（1024²）。
存法和 hero_leaf 一样：R 明暗、G 每根小枝的随机数、B 嫩梢（枝尖亮一点），A 透明；颜色在着色器里给。
排版：左上 512² 松针枝梢（根在底边） | 右上 512² 云杉大枝（宽） | 左下 512² 云杉大枝（窄长） | 右下：空 | 满铺针叶 256² | 垂下的小枝 256²
用法：python3 pine_bl.py [格子名…|pack]"""
import os,sys,math,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import leaf_bl as L
def run(shot,put,twig):
  import bpy
  from mathutils import Vector,Euler
  def sprig(nm,seed,ln=1.,n=26,NL=.20,W=.030,ang=.85,tuft=False):
    """一根小枝：沿 +Y 长，两边和上面都是胖胖的短针，越到梢越短；tuft = 松针，全从梢头散开"""
    r=np.random.default_rng(seed); V=[];F=[];U=[]
    def needle(o,d,l,w,tip):
      d=d.normalized(); s=d.cross(Vector((0,0,1))); s=s.normalized() if s.length>.05 else Vector((1,0,0)); u=s.cross(d); k=len(V); u0=(.5,0.) if tip else (0.,0.)
      for t,ww in((0,.45),(.35,1.),(.75,.72)):
        c=o+d*l*t; V.extend([c-s*w*ww,c+u*w*.55*ww,c+s*w*ww])
      V.append(o+d*l); U.extend([u0]*10)
      for q in range(2):
        for j in(0,1): F.append((k+q*3+j,k+q*3+j+1,k+q*3+j+4,k+q*3+j+3))
      F.extend([(k+6,k+7,k+9),(k+7,k+8,k+9)])
    for i in range(n):
      t=(i+.5)/n; y=ln*t if not tuft else ln*(.35+.6*t); o=Vector((0,y,0)); q=.72+.28*math.sin(math.pi*min(1,t*1.15+.1)); tip=t>.80
      for s in(-1,1):
        a=ang*(1-.55*t**2)+r.normal(0,.09) if not tuft else r.uniform(.1,1.35); needle(o,Vector((s*math.sin(a),math.cos(a),r.uniform(-.12,.25))),NL*q*r.uniform(.85,1.12),W,tip)
      a=r.uniform(-.55,.55); needle(o,Vector((math.sin(a),math.cos(a),.55)),NL*q*.85,W,tip)
    needle(Vector((0,ln*.97,0)),Vector((0,1,.05)),NL*.7,W,True)
    m=bpy.data.meshes.new(nm); m.from_pydata(V,[],F); u=m.uv_layers.new(name='u')
    for p in m.polygons:
      p.use_smooth=True
      for li in p.loop_indices: u.data[li].uv=U[m.loops[li].vertex_index]
    return m
  def rot(yaw,pit=0,rol=0): return Euler((0,0,yaw)).to_quaternion()@Euler((pit,rol,0)).to_quaternion()
  def bough(seed,wide,nside,droop):
    """一整根大枝，俯看：主枝从下往上，两边小枝一对对往前伸，中段最长；小枝上再分岔，叠两层，边上是一根根枝尖"""
    def b(S,A):
      r=np.random.default_rng(seed); me=[sprig('s%d'%k,seed*10+k,1.,34,.235,.021) for k in range(4)]; [m.materials.append(A) for m in me]
      twig(S,A,[(0,-.98,0),(.02,-.3,.05),(0,.5,.04),(0,.8,0)],.022)
      for k in range(nside):
        t=(k+.4)/nside; y=-.92+1.62*t; l=wide*(math.sin(math.pi*min(1.,(t*.86+.16)))**.8)*(1-.25*t)
        for s in(-1,1):
          ll=l*r.uniform(.82,1.14); yaw=-s*(1.12-.55*t+r.normal(0,.07)); z=.10+.10*t+r.uniform(-.05,.05); o=Vector((0,y+s*.02,z)); put(S,me[r.integers(4)],o,rot(yaw,-droop+r.normal(0,.06),r.normal(0,.2)),ll)
          d=Vector((-math.sin(yaw),math.cos(yaw),0))
          if ll>.34:
            for f,q in((.38,1),(.62,-1)): put(S,me[r.integers(4)],o+d*ll*f+Vector((0,0,.03)),rot(yaw+q*.62+r.normal(0,.08),-droop+.05,0),ll*(.60-.25*f))
      for k in range(6): put(S,me[r.integers(4)],Vector((0,-.85+.27*k,.24)),rot(r.normal(0,.22),.02,0),.38)   # 主枝上面盖一排，不露光棍
      put(S,me[0],Vector((0,.52,.12)),rot(0,-droop*.6),.42)
    return b
  def tuft(S,A):
    """松针枝梢，侧着看：一根小枝分几个叉，每个叉头一把往外散开的长针，拼成一朵半圆的云；根在底边中间"""
    r=np.random.default_rng(31); me=[sprig('t%d'%k,90+k,.34,22,.46,.019,tuft=True) for k in range(4)]; [m.materials.append(A) for m in me]
    for x,y,z in((-.60,-.52,0),(.60,-.50,0),(-.44,-.18,.1),(.45,-.15,.1),(-.17,.08,.15),(.20,.10,.15),(-.30,-.55,.3),(.32,-.55,.3),(0,-.25,.35),(-.12,-.70,.45),(.14,-.72,.45)): twig(S,A,[(0,-.98,0),(x*.5,-.75+.4*(y+.75),z*.5),(x,y,z)],.014); put(S,me[r.integers(4)],Vector((x,y-.12,z)),rot(-x*1.45+r.normal(0,.08),r.normal(.1,.08)),r.uniform(.92,1.08))
  def droop(S,A):
    r=np.random.default_rng(8); me=[sprig('d%d'%k,60+k,1.,30,.25,.026) for k in range(3)]; [m.materials.append(A) for m in me]
    for x,y,yaw,l in((0,-.95,0,1.55),(-.05,-.75,.62,1.0),(.05,-.60,-.62,1.0),(-.03,-.25,.5,.75),(.03,-.1,-.5,.7)): put(S,me[r.integers(3)],Vector((x,y,r.uniform(0,.15))),rot(yaw+r.normal(0,.05)),l)
  def carpet(S,A):
    r=np.random.default_rng(5); me=[sprig('c%d'%k,70+k,.7,24,.24,.024) for k in range(3)]; [m.materials.append(A) for m in me]
    for k in range(230): put(S,me[r.integers(3)],Vector((r.uniform(-1.4,1.4),r.uniform(-1.4,1.4),r.uniform(0,.4))),rot(r.normal(0,.75),r.normal(0,.15)),r.uniform(.8,1.15))
  shot('p_tuft',tuft); shot('p_wide',bough(4,.92,8,.10)); shot('p_long',bough(9,.78,10,.16)); shot('p_droop',droop,512); shot('p_carpet',carpet,512)
def pack():
  from PIL import Image
  T=np.zeros((1024,1024,4),np.float32); c=L.cell; T[:512,:512]=c('p_tuft',512); T[:512,512:]=c('p_wide',512); T[512:,:512]=c('p_long',512); T[512:768,768:]=c('p_carpet',256); T[512:768,768:,3]=1; T[768:,768:]=c('p_droop',256)
  I=(np.clip(T,0,1)*255+.5).astype(np.uint8); I=np.where(I[...,3:]<8,np.dstack([I[...,:3],np.zeros_like(I[...,3])]),I); f=os.path.join(L.HERE,'../../../site/models/hero_v1/hero_pine.webp'); Image.fromarray(I,'RGBA').save(f,quality=84,method=6,exact=True,alpha_quality=90); print('hero_pine.webp',os.path.getsize(f)//1024,'KB')
  cv2.imwrite('/tmp/pine.png',np.dstack([I[...,2],I[...,0],I[...,1]//2])*(I[...,3:]>100)+(I[...,3:]<=100)*np.uint8(60))
if __name__=='__main__':
  if 'pack' not in sys.argv: L.blender(run)
  pack()
