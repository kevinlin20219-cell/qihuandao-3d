#!/usr/bin/env python3
"""树叶贴图（通用精修）：Blender 里摆真的立体叶片，从正面拍下来 → site/models/hero_v1/hero_leaf.webp（1024²）。
图里不存颜色，只存三样：R 明暗、G 每片叶子的随机数、B 叶脉；A 是透明。颜色在着色器里给，绿树、秋树、夜里、樱花用同一套叶子换色。
排版：左上 512² 密叶簇 | 右上 512² 疏叶簇 | 左下 512² 带枝的叶梢 | 右下：树皮 256×512、满铺叶面 256²、垂叶梢 256²
用法：python3 leaf_bl.py        全部重做（约一分钟）
      python3 leaf_bl.py spray droop …   只重做这几格
      python3 leaf_bl.py pack   只重画树皮、重新拼图"""
import os,sys,math,numpy as np,cv2
OUT=os.environ.get('HERO_OUT','/home/claude/w_hero')+'/leaf/'; HERE=os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT,exist_ok=True)
def blender(run=None):   # run：别的贴图脚本（pine_bl.py）借这里的相机、灯和材质
  import bpy
  from mathutils import Vector,Matrix,Euler
  def leaf(nm,L,W,fold,curl,seg=8):
    """一片叶子，沿 +Y 长：叶身圆胖，叶尖一点尖，沿中脉对折，叶尖往下弯"""
    V=[];F=[]
    for i in range(seg+1):
      t=i/seg; w=W*(math.sin(math.pi*t**.78)**.72)*(1-.30*t) if 0<t<1 else .003; y=L*t; z=-curl*L*t*t
      for s in(-1,-.5,0,.5,1): V.append((s*w,y,z+abs(s)*w*fold))
    for i in range(seg):
      for j in range(4): a=i*5+j; F.append((a,a+1,a+6,a+5))
    m=bpy.data.meshes.new(nm); m.from_pydata(V,[],F); u=m.uv_layers.new(name='u')
    for p in m.polygons:
      p.use_smooth=True
      for li in p.loop_indices: v=m.vertices[m.loops[li].vertex_index].co; u.data[li].uv=(v.x/W*.5+.5,v.y/L)
    return m
  def mats():
    A=bpy.data.materials.new('lit'); A.use_nodes=True; N=A.node_tree.nodes; K=A.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.8,.8,.8,1); t=N.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(.8,.8,.8,1); m=N.new('ShaderNodeMixShader'); m.inputs[0].default_value=.22; K.new(d.outputs[0],m.inputs[1]); K.new(t.outputs[0],m.inputs[2]); K.new(m.outputs[0],o.inputs[0])
    B=bpy.data.materials.new('id'); B.use_nodes=True; N=B.node_tree.nodes; K=B.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); oi=N.new('ShaderNodeObjectInfo'); uv=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); cb=N.new('ShaderNodeCombineColor')
    def ma(op,a,b=None):
      n=N.new('ShaderNodeMath'); n.operation=op
      for k,x in enumerate((a,b)):
        if x is None: continue
        if hasattr(x,'links'): K.new(x,n.inputs[k])
        else: n.inputs[k].default_value=x
      return n.outputs[0]
    K.new(uv.outputs[0],sp.inputs[0]); ax=ma('ABSOLUTE',ma('SUBTRACT',sp.outputs[0],.5)); mid=ma('LESS_THAN',ax,.035); sv=ma('SINE',ma('MULTIPLY',ma('SUBTRACT',sp.outputs[1],ma('MULTIPLY',ax,.6)),40.)); sv=ma('MULTIPLY',ma('GREATER_THAN',sv,.93),.45)
    K.new(oi.outputs['Random'],cb.inputs[1]); K.new(ma('MAXIMUM',mid,sv),cb.inputs[2]); K.new(cb.outputs[0],e.inputs[0]); K.new(e.outputs[0],o.inputs[0]); return A,B
  def shot(nm,build,res=1024):
    if ONLY and nm not in ONLY: return
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=40; S.cycles.use_denoising=True; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=res; S.view_settings.view_transform='Raw'; S.display_settings.display_device='sRGB'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.color_depth='8'
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.70; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.; co=bpy.data.objects.new('c',c); S.collection.objects.link(co); co.location=(0,0,6); S.camera=co
    l=bpy.data.lights.new('s','SUN'); l.energy=1.1; l.angle=1.2; lo=bpy.data.objects.new('s',l); S.collection.objects.link(lo); lo.rotation_euler=Vector((-.06,-.22,-1.)).to_track_quat('-Z','Y').to_euler()
    A,B=mats(); build(S,A); S.render.filepath=OUT+nm+'_a.png'; bpy.ops.render.render(write_still=True)
    S.cycles.samples=24; S.cycles.use_denoising=False; w.node_tree.nodes['Background'].inputs[1].default_value=0; lo.hide_render=True
    for m in bpy.data.meshes:
      for k in range(len(m.materials)): m.materials[k]=B
    S.render.filepath=OUT+nm+'_b.png'; bpy.ops.render.render(write_still=True); print(nm)
  def put(S,me,p,q,s): o=bpy.data.objects.new('l',me); o.matrix_world=Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Scale(s,4); S.collection.objects.link(o)
  def twig(S,A,pts,r):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for k,p in enumerate(pts): sp.points[k].co=(*p,1); sp.points[k].radius=1-.7*k/(len(pts)-1)
    cu.materials.append(A); S.collection.objects.link(bpy.data.objects.new('t',cu))
  def cluster(seed,n,L,W,R,gap,lobes=.16):
    """一簇叶子：叶尖都朝外，外圈在下、中间在上，一层层盖过来。轮廓是一片片叶尖，不是圆"""
    def b(S,A):
      r=np.random.default_rng(seed); me=[leaf('a',L,W,.26,.30),leaf('b',L*1.12,W*.95,.34,.46),leaf('c',L*.86,W,.20,.18)]; [m.materials.append(A) for m in me]; o=r.uniform(0,6.28,3); P=[]
      for k in range(n*60):
        if len(P)>=n: break
        a=r.uniform(0,6.283); q=math.sqrt(r.random()) if k>24 else r.uniform(0,.35); e=(R*(1+lobes*math.cos(3*a+o[0])+lobes*.7*math.cos(5*a+o[1]))-L*.78)*q; x,y=e*math.cos(a),e*math.sin(a)
        if any((x-u)**2+(y-v)**2<(L*gap)**2 for u,v,_,_ in P): continue
        P.append((x,y,q,a))
      P.sort(key=lambda t:-t[2])
      for x,y,q,a in P:
        for j in range(3):
          yaw=a-math.pi/2+(j-1)*r.uniform(.60,1.0)+r.normal(0,.18) if q>.24 else r.uniform(0,6.283); z=.55*(1-q*q)+j*.03+r.uniform(0,.05); pit=.22-(.10+.75*q)*r.uniform(.4,1.)+r.normal(0,.14); put(S,me[r.integers(3)],Vector((x,y,z)),Euler((0,0,yaw)).to_quaternion()@Euler((pit,r.normal(0,.28),0)).to_quaternion(),r.uniform(.82,1.14))
    return b
  def spray(seed,droop=0.,n=13,L=.34,W=.115,side=.95):
    """带枝的叶梢：一根小枝从下往上长，叶子左右互生，梢头一片正的"""
    def b(S,A):
      r=np.random.default_rng(seed); me=[leaf('a',L,W,.26,.30),leaf('b',L*1.1,W*.95,.34,.46)]; [m.materials.append(A) for m in me]
      def run(p0,yaw,ln,m,z0,sc):
        P=[]; p=np.array(p0[:2],float); y=yaw
        for k in range(m+1): P.append((p[0],p[1],z0+.10*k/m)); p=p+np.array([-math.sin(y),math.cos(y)])*ln/m; y+=r.normal(0,.07)+droop*.03
        twig(S,A,P,.014*sc)
        for k in range(1,m+1):
          for s in((-1,1) if k<m else(0,)):
            put(S,me[r.integers(2)],Vector((P[k][0],P[k][1],P[k][2]+r.uniform(.0,.05))),Euler((0,0,yaw+s*side*(1.05-.35*k/m)+r.normal(0,.12))).to_quaternion()@Euler((.15+r.normal(0,.14),r.normal(0,.25),0)).to_quaternion(),sc*r.uniform(.85,1.12)*(1.08-.28*k/m))
      run((0,-.96,0),0.,1.50,n//2,.25,1.)
      for s,y0,ln in((-1,-.62,.86),(1,-.48,.92),(-1,-.12,.70),(1,.06,.62)): run((0,y0,0),-s*.92,ln,4,.08,.88)
    return b
  def carpet(S,A):   # 满铺：给叶团里面的实心芯子用，不透光
    r=np.random.default_rng(5); me=[leaf('a',.36,.13,.26,.30),leaf('b',.40,.12,.34,.46)]; [m.materials.append(A) for m in me]
    for k in range(420): put(S,me[r.integers(2)],Vector((r.uniform(-1.3,1.3),r.uniform(-1.3,1.3),r.uniform(0,.5))),Euler((0,0,r.uniform(0,6.28))).to_quaternion()@Euler((r.normal(-.1,.25),r.normal(0,.3),0)).to_quaternion(),r.uniform(.85,1.15))
  if run: return run(shot,put,twig)
  shot('dense',cluster(3,46,.31,.118,.90,.40,.10)); shot('loose',cluster(12,26,.34,.122,.90,.50,.17)); shot('spray',spray(7)); shot('droop',spray(19,1.,11,.36,.100,.62),512); shot('carpet',carpet,512)
def bark(h=512,w=256,seed=4):
  """树皮：竖着的长条厚皮互相咬合，条沿亮、缝里暗，像手刻的。上下左右都能接"""
  r=np.random.default_rng(seed); y,x=np.mgrid[0:h,0:w].astype(np.float32); u=x/w; v=y/h
  wr=lambda f,g,p: np.sin(6.2832*(f*v+p))*np.cos(6.2832*(g*u+p*1.7))
  uu=u+.030*wr(1,1,.1)+.016*wr(3,2,.6)+.008*wr(7,3,.3); N=26; px,py=r.random(N),r.random(N); d1=np.full((h,w),9.,np.float32); d2=d1.copy(); idx=np.zeros((h,w),int)
  for k in range(N):
    for a in(-1,0,1):
      for b in(-1,0,1):
        d=np.hypot((uu-px[k]-a)*1.,(v-py[k]-b)*.20*(1+.3*np.sin(k*2.1))); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); idx=np.where(m,k,idx); d1=np.where(m,d,d1)
  e=d2-d1; g=np.clip(e/.055,0,1); H=g**.55; H+=.10*np.sin(6.2832*(uu*9+.25*np.sin(6.2832*v*3)))*g; H=cv2.GaussianBlur(np.tile(H,(3,3)),(0,0),1.1)[h:2*h,w:2*w]
  gx=np.roll(H,-1,1)-np.roll(H,1,1); gy=np.roll(H,-1,0)-np.roll(H,1,0); R=.16+.50*H+.9*np.clip(-gx*.75-gy*.35,-.18,.22)+.10*(r.random(N)[idx]-.5); G=r.random(N)[idx]*.7+.15; B=np.clip(1-g*1.6,0,1)
  return np.dstack([np.clip(R,0,1),G,B,np.ones_like(R)])
def cell(nm,s):
  a=cv2.imread(OUT+nm+'_a.png',-1).astype(np.float32)/255; b=cv2.imread(OUT+nm+'_b.png',-1).astype(np.float32)/255; A=a[...,3]; un=lambda c:np.where(A>.02,c/np.maximum(A,.02),0)
  L=np.power(np.clip(un(a[...,1]),0,1),1/1.6); m=A>.6
  # 整簇上下左右不许有大明暗：叶簇在树上朝向是乱的，半边亮半边黑会拼成迷彩。只留每片叶子自己的深浅
  q=(A>.5).astype(np.float32); sg=A.shape[0]*.11; Lf=cv2.GaussianBlur(L*q,(0,0),sg)/np.maximum(cv2.GaussianBlur(q,(0,0),sg),1e-3); L=L-(Lf-L[m].mean())*.85
  lo,hi=np.percentile(L[m],[3,97]); L=np.clip((L-lo)/(hi-lo),0,1)*.84+.08; o=np.dstack([L,un(b[...,1]),un(b[...,0]),A]).astype(np.float32); o[A<.35,:3]=0
  # 往透明处铺开边缘的颜色，缩小以后不发黑
  c=o[...,:3]*(A[...,None]>.35); w=(A>.35).astype(np.float32); C,W=c.copy(),w.copy()
  for k in(3,9,27,81): C2=cv2.GaussianBlur(c,(0,0),k); W2=cv2.GaussianBlur(w,(0,0),k); t=(W<.05)&(W2>1e-4); C[t]=C2[t]/W2[t][:,None]; W[t]=1
  o[...,:3]=C; return cv2.resize(o,(s,s),interpolation=cv2.INTER_AREA)
def pack():
  T=np.zeros((1024,1024,4),np.float32); T[:512,:512]=cell('dense',512); T[:512,512:]=cell('loose',512); T[512:,:512]=cell('spray',512); T[512:,512:768]=bark(); T[512:768,768:]=cell('carpet',256); T[512:768,768:,3]=1; T[768:,768:]=cell('droop',256)
  from PIL import Image
  I=(np.clip(T,0,1)*255+.5).astype(np.uint8); I=np.where(I[...,3:]<8,np.dstack([I[...,:3],np.zeros_like(I[...,3])]),I); f=os.path.join(HERE,'../../../site/models/hero_v1/hero_leaf.webp'); Image.fromarray(I,'RGBA').save(f,quality=84,method=6,exact=True,alpha_quality=90); print('hero_leaf.webp',os.path.getsize(f)//1024,'KB'); cv2.imwrite('/tmp/leaf.png',np.dstack([I[...,2],I[...,1],I[...,0]])*(I[...,3:]>100)+(I[...,3:]<=100)*np.uint8(40))
ONLY=[a for a in sys.argv[1:] if a!='pack']
if __name__=='__main__':
  if 'pack' not in sys.argv: blender()
  pack()
