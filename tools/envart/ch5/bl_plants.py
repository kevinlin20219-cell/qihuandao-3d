#!/usr/bin/env python3
"""用 Blender 做真的三维花叶，再正对着拍成贴图格子（每格 512，按 1024 拍再缩小）。
python3 bl_plants.py [格子名…]    输出 $OUT/bl/<名>.png（带透明）。要先 pip install bpy。
花：五瓣（顶上有缺口）、八重（四层）；一簇五六朵从一个点散开，长在细枝上；叶子有中脉。花苞格子和开花格子用同一副枝条。"""
import bpy, numpy as np, math, os, sys, time
from mathutils import Matrix, Vector
OUT=os.environ.get('OUT','/home/claude/e5')+'/bl'; os.makedirs(OUT,exist_ok=True); SPP=int(os.environ.get('SPP','20')); RES=int(os.environ.get('RES','1024'))
lin=lambda h:tuple((lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(1,3,5))
def reset():
  bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=SPP; s.cycles.use_denoising=False; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=4; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='Standard'; s.render.threads_mode='FIXED'; s.render.threads=2
  c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); c.location=(0,-4,0); c.rotation_euler=(math.pi/2,0,0); c.data.type='ORTHO'; c.data.ortho_scale=1.; s.camera=c
  w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1.,.955,.975,1); w.node_tree.nodes['Background'].inputs[1].default_value=.92
  for d,e,col in(((-.35,.55,-.90),1.9,(1,.97,.92)),((.6,-.2,-.5),.5,(.9,.92,1))):   # 主光从左上前方来；格子里的光只管花和花之间的层次，场景里的太阳由游戏再打
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=.5; l.color=col; o=bpy.data.objects.new('s',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
  return s
def mat(name,col,tip=None,trans=.28,rough=.6,vary=.05,gloss=0.):
  """col 根部颜色，tip 尖上颜色（网格的颜色属性 g：0 根 1 尖；a：明暗）；每一朵颜色略有差别"""
  m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; N=T.nodes; N.clear(); L=T.links; o=N.new('ShaderNodeOutputMaterial'); at=N.new('ShaderNodeAttribute'); at.attribute_name='g'; sp=N.new('ShaderNodeSeparateColor'); L.new(at.outputs['Color'],sp.inputs[0])
  mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['A'].default_value=(*lin(col),1); mx.inputs['B'].default_value=(*lin(tip or col),1); L.new(sp.outputs[0],mx.inputs['Factor'])
  oi=N.new('ShaderNodeObjectInfo'); hs=N.new('ShaderNodeHueSaturation'); r1=N.new('ShaderNodeMapRange'); r1.inputs['To Min'].default_value=1-vary*2.2; r1.inputs['To Max'].default_value=1+vary; r2=N.new('ShaderNodeMapRange'); r2.inputs['To Min'].default_value=1-vary*1.8; r2.inputs['To Max'].default_value=1+vary*2.0
  mu=N.new('ShaderNodeMath'); mu.operation='FRACT'; m3=N.new('ShaderNodeMath'); m3.operation='MULTIPLY'; m3.inputs[1].default_value=7.31; L.new(oi.outputs['Random'],m3.inputs[0]); L.new(m3.outputs[0],mu.inputs[0]); L.new(oi.outputs['Random'],r1.inputs[0]); L.new(mu.outputs[0],r2.inputs[0]); L.new(r2.outputs[0],hs.inputs['Saturation'])
  mv=N.new('ShaderNodeMath'); mv.operation='MULTIPLY'; L.new(r1.outputs[0],mv.inputs[0]); L.new(sp.outputs[1],mv.inputs[1]); L.new(mv.outputs[0],hs.inputs['Value']); L.new(mx.outputs['Result'],hs.inputs['Color'])
  d=N.new('ShaderNodeBsdfDiffuse'); t=N.new('ShaderNodeBsdfTranslucent'); a=N.new('ShaderNodeMixShader'); a.inputs[0].default_value=trans; L.new(hs.outputs[0],d.inputs[0]); L.new(hs.outputs[0],t.inputs[0]); L.new(d.outputs[0],a.inputs[1]); L.new(t.outputs[0],a.inputs[2]); out=a
  if gloss: g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rough; b=N.new('ShaderNodeMixShader'); b.inputs[0].default_value=gloss; L.new(a.outputs[0],b.inputs[1]); L.new(g.outputs[0],b.inputs[2]); out=b
  L.new(out.outputs[0],o.inputs[0]); return m
class M:
  def __init__(s): s.v=[];s.f=[];s.c=[];s.m=[];s.n=0
  def grid(s,P,c,mi,wrap=False):
    """P：(行,列,3)；c：(行,列,2) = 根尖、明暗"""
    a,b,_=P.shape; s.v.append(P.reshape(-1,3)); s.c.append(np.asarray(c,float).reshape(-1,2)); k=s.n
    for i in range(a-1):
      for j in range(b if wrap else b-1): j2=(j+1)%b; s.f.append((k+i*b+j,k+i*b+j2,k+(i+1)*b+j2,k+(i+1)*b+j)); s.m.append(mi)
    s.n+=a*b
  def tube(s,pts,rad,mi,sides=5,sh=1.):
    pts=np.asarray(pts,float); d=np.gradient(pts,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; u=np.cross(d,[.31,.77,.55]); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; w=np.cross(d,u); t=np.arange(sides)*2*np.pi/sides; R=np.broadcast_to(np.asarray(rad,float),(len(pts),))
    P=pts[:,None]+R[:,None,None]*(np.cos(t)[None,:,None]*u[:,None]+np.sin(t)[None,:,None]*w[:,None]); s.grid(P,np.full((*P.shape[:2],2),sh)*[.5,1],mi,True)
  def ball(s,c,r,mi,g=.5,sh=1.,seg=6,ring=4,sc=(1,1,1)):
    a=np.linspace(.02,np.pi-.02,ring+1); t=np.arange(seg)*2*np.pi/seg; P=np.stack([np.sin(a)[:,None]*np.cos(t),np.sin(a)[:,None]*np.sin(t),np.cos(a)[:,None]*np.ones(seg)],2)*r*np.asarray(sc)+c; s.grid(P,np.full((*P.shape[:2],2),1.)*[g,sh],mi,True)
  def mesh(s,name,mats):
    me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(s.v).tolist(),[],s.f); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',s.m); me.polygons.foreach_set('use_smooth',[True]*len(s.f)); c=np.concatenate(s.c); at=me.color_attributes.new('g','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.stack([c[:,0],c[:,1],c[:,0]*0,c[:,0]*0+1],1).astype(np.float32).ravel()); me.update(); return me
def link(me,mx): o=bpy.data.objects.new('i',me); o.matrix_world=mx; bpy.context.scene.collection.objects.link(o); return o
_u=np.linspace(0,1,8); _W=np.interp(_u,[0,.15,.4,.68,.86,1],[.05,.16,.34,.43,.37,.20])
def petal(m,rot,L,cup,r,mi=0,wide=1.,lift=0.,ruf=.02,base=0.):
  """一片花瓣：根细、肩宽、顶上有缺口，中间微微凹下去，边上有点翘"""
  v=np.linspace(-1,1,7); U,V=np.meshgrid(_u,v,indexing='ij'); W=_W[:,None]*wide; x=U-.13*np.clip(U-.72,0,1)*3.4*(1-np.abs(V))**1.6-.06*V*V*U; y=V*W; ph=r.random()*6; z=cup*U**1.7+.16*W*V*V*U+ruf*np.sin(V*7+ph)*U*U+ruf*np.sin(U*8+ph*2)*V; z+=lift*U
  c,s=math.cos(rot),math.sin(rot); X=(x+base)*L; P=np.stack([X*c-y*L*s,X*s+y*L*c,z*L],2); vein=1-.045*(np.sin(V*15)**8)*U; m.grid(P,np.stack([np.clip(U*1.15-.05,0,1)**.8,vein*(.90+.10*U)],2),mi)
def blossom(r,kind,mats):
  """朝 +Z 开，半径 1"""
  m=M(); a0=r.random()*6.28
  if kind=='yae':
    for lay,(n,L,cup,lift) in enumerate(((6,1.,.10,.05),(6,.88,.22,.22),(6,.70,.38,.50),(5,.48,.45,.95))):
      for k in range(n): petal(m,a0+lay*.5+k*6.283/n+r.normal(0,.12),L*r.uniform(.92,1.06),cup,r,0,r.uniform(.95,1.15),lift+r.normal(0,.05),.05)
  else:
    cup=r.uniform(.12,.34)
    for k in range(5): petal(m,a0+k*1.2566+r.normal(0,.05),r.uniform(.94,1.04),cup+r.normal(0,.05),r,0,r.uniform(1.0,1.14),r.uniform(-.02,.08),.018)
  m.ball((0,0,.03),.105,1,.5,.9)
  for k in range(9 if kind=='yae' else 13):                # 花蕊：细丝加黄色小头
    a=k*2.4+r.normal(0,.2); q=r.uniform(.12,.40); e=np.array([math.cos(a)*q,math.sin(a)*q,r.uniform(.26,.40)]); m.tube([[0,0,.04],e*[.45,.45,.6],e],[.013,.010,.008],2,3); m.ball(e,.036,3,.5,1,4,3)
  m.tube([[0,0,-.30],[0,0,-.02]],[.10,.075],1,6)            # 花萼
  return m.mesh('fl',mats)
def budm(r,mats,op=0.):
  """花苞：水滴形，尖上露一点粉"""
  m=M(); a=np.linspace(0,np.pi,8); t=np.arange(8)*np.pi/4; rr=np.sin(a)**.8*.36*(1-.12*np.cos(a)); P=np.stack([rr[:,None]*np.cos(t),rr[:,None]*np.sin(t),(.5-.62*np.cos(a))[:,None]*np.ones(8)],2); m.grid(P,np.stack([np.clip(1-a/3.2,0,1)[:,None]*np.ones(8),.90+.10*np.cos(t*2.5)[None]*np.ones((8,1))],2),0,True)
  for k in range(5): q=k*1.2566; petal(m,q,.40,1.2,r,1,.8,.5,0.,.0)
  m.tube([[0,0,-.36],[0,0,-.08]],[.09,.15],1,6); return m.mesh('bd',mats)
def leafm(r,mats,w=.42,fold=.35,curl=.25,saw=.0):
  """叶子：中间一道脉，两半往上折，尖往下弯。沿 +X，长 1"""
  m=M(); u=np.linspace(0,1,11); v=np.linspace(-1,1,7); U,V=np.meshgrid(u,v,indexing='ij'); W=w*np.sin(np.pi*np.clip(U*.95+.03,0,1))**.75*(1.12-.45*U)*(1+saw*np.sin(U*60)*np.abs(V)); P=np.stack([U,V*W,fold*np.abs(V)*W-curl*U*U+.02*np.sin(U*24)*np.abs(V)],2); mid=1-.30*np.exp(-(V*7)**2); side=1-.12*(np.sin((U*9-np.abs(V)*1.8)*6.283)**6)*(np.abs(V)>.08); m.grid(P,np.stack([U*.6+.4*np.abs(V),np.where(V<0,.93,1.05)*side*(2-mid)*.86],2),0); m.tube([[-.18,0,.02],[.0,0,0.]],[.03,.035],1,4); return m.mesh('lf',mats)
def aim(d,roll,s,p):
  """把 +Z 转到 d，缩放 s，放到 p"""
  q=Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4(); return Matrix.Translation(Vector(p))@q@Matrix.Rotation(roll,4,'Z')@Matrix.Scale(s,4)
def aimx(d,up,s,p):
  x=Vector(d).normalized(); u=Vector(up); y=u.cross(x).normalized(); z=x.cross(y); m=Matrix((x,y,z)).transposed().to_4x4(); return Matrix.Translation(Vector(p))@m@Matrix.Scale(s,4)
def branch(p0,d,L,w,r,n=7,wob=.16):
  p=np.array(p0,float); d=np.array(d,float); P=[p.copy()]
  for k in range(n): d+=r.normal(0,wob,3)*[1,.6,1]; d/=np.linalg.norm(d); p=p+d*L/n; P.append(p.copy())
  return np.array(P)
KIND=dict(                                                # 花瓣根、尖；花朵半径；一簇几朵；叶子颜色、几成的枝节长叶子
  somei=dict(pet=('#f0a6bd','#fdeef3'),r=.047,n=(4,7),leaf=('#a9b765','#c9c77a'),lk=.0,kind='five'),
  yama=dict(pet=('#f6c9d4','#fffafa'),r=.043,n=(3,5),leaf=('#c79a86','#e6c0a6'),lk=.30,kind='five'),
  yae=dict(pet=('#ec86a8','#fdd3e0'),r=.066,n=(4,6),leaf=('#8f7a3c','#b9a04c'),lk=.30,kind='yae'),
  shida=dict(pet=('#eda3b9','#fddbe5'),r=.041,n=(5,8),leaf=('#a9b765','#c9c77a'),lk=.0,kind='five'))
def cell(name,K,shape,seed,open_=True,fr=1.):
  t0=time.time(); s=reset(); k=KIND[K]; r=np.random.default_rng(seed); rb=np.random.default_rng(seed+99)
  mp=mat('pet',k['pet'][0],k['pet'][1],.30,.6,.045); cen=mat('cen','#b7485f','#d8788a',.1); fil=mat('fil','#f7c9d4','#fdf2f2',.2); ant=mat('ant','#e9b23c','#ffe08a',.0); tw=mat('tw','#4d372e' if open_ else '#7a5a4c','#6a4c40' if open_ else '#9a7666',.0,.8,.08); lf=mat('lf',k['leaf'][0],k['leaf'][1],.35,.4,.10,.06); stm=mat('stm','#93a055','#a8b064',.2); bp=mat('bp','#ea94ae','#f9cdd9',.2,.6,.06); cx=mat('cx','#a5605a','#9a8a50',.1)
  FL=[blossom(np.random.default_rng(i+5),k['kind'],[mp,cen,fil,ant]) for i in range(7)]; BD=[budm(np.random.default_rng(i),[bp,cx]) for i in range(3)]; LF=[leafm(np.random.default_rng(i),[lf,tw],r.uniform(.28,.36),.35,r.uniform(.1,.4),.03) for i in range(4)]
  T=M(); nodes=[]                                         # 枝节：位置、往外的方向、是不是边上
  if shape=='strand':
    n=15; ys=np.linspace(-.62,.62,40); f=lambda y:np.array([.035*math.sin((y+.5)*6.283),.02*math.cos((y+.5)*6.283),y]); T.tube([f(y) for y in ys],.0065 if open_ else .0085,0,6)
    for q in(-1,0,1):
      rr=np.random.default_rng(seed)
      for i in range(n):
        y=-.5+(i+rr.uniform(.2,.8))/n; a=rr.random()*6.283; nodes.append((f(y)+[0,0,q],np.array([math.cos(a),math.sin(a)*.8-.35,-.45]),i%3==0,rr.integers(1<<30)))
  elif shape=='beads':                                    # 垂枝：花一小簇一小簇，簇和簇之间细下去但不断开，枝条看得见
    n=46; ys=np.linspace(-.62,.62,60); f=lambda y:np.array([.012*math.sin((y+.5)*6.283),.02*math.cos((y+.5)*6.283),y]); T.tube([f(y) for y in ys],.0052,0,6); rr=np.random.default_rng(seed); ng=4; wg=rr.uniform(.80,1.25,ng)
    ND=[]
    for i in range(n):
      u=(i+rr.uniform(.2,.8))/n; g=u*ng; bump=(.5-.5*math.cos(g*6.283))**.8*wg[int(g)%ng]; a=rr.random()*6.283
      if rr.random()>.40+.85*bump: continue
      ND.append((u-.5,a,.16+1.25*bump,rr.integers(1<<30)))
    for q in(-1,0,1):
      for y,a,w5,sd5 in ND: nodes.append((f(y)+[0,0,q],np.array([math.cos(a),math.sin(a)*.8-.35,-.45]),w5,sd5))
  elif shape=='drop':
    f=lambda y:np.array([.012*math.sin(y*7+seed),.03,y]); T.tube([f(y) for y in np.linspace(-.52,.52,20)],.0085,0,6)
    for i in range(13): z=.40-.80*(i+r.uniform(.1,.9))/13; wz=1-.55*abs(z-.08)/.45; a=r.random()*6.283; nodes.append((f(z)+[math.cos(a)*.055*wz,-.03,0],np.array([math.cos(a),-.55,-.35]),wz,int(r.integers(1<<30))))
  elif shape in('cloud','wisp'):                                    # 一小片花云：七八个大小不一的小丘挤在一起，轮廓不规则，边上零零散散，中间透两三个小洞
    o5=r.random(3)*6.283; wi=shape=='wisp'; A5=(.20,.20,.13) if wi else (.12,.11,.08); Rf=lambda t:(.325 if wi else .345)*(1+A5[0]*math.sin(2*t+o5[0])+A5[1]*math.sin(3*t+o5[1])+A5[2]*math.sin(5*t+o5[2])); LP=[(0.,0.,.19)]
    for b in range(9): a=b*.698+r.uniform(-.25,.25); q=Rf(a)*r.uniform(.52,.74); LP.append((math.cos(a)*q,math.sin(a)*q*.92,r.uniform(.105,.165)))
    HL=[(math.cos(a)*q,math.sin(a)*q,h5) for a,q,h5 in[(r.random()*6.283,r.uniform(.17,.29),r.uniform(.022,.042)) for _ in range(6 if wi else 3)]]
    for b in range(7): a=b*.8976+r.uniform(-.3,.3); P=branch([0,.05,-.03],np.array([math.cos(a),r.uniform(-.2,.2),math.sin(a)*.95+.05]),Rf(a)*r.uniform(.85,1.02),.01,r); T.tube(P,np.linspace(.010,.003,len(P)),0,6)
    pts=[]
    for _ in range(9000):                                  # 泊松散点：簇和簇隔开差不多远
      x,z=r.uniform(-.47,.47,2); a=math.atan2(z,x); q=math.hypot(x,z)/Rf(a)
      if q>1.34 or (q>.94 and r.random()>.20*(1.4-q)/.4) or any((x-hx)**2+(z-hz)**2<h5*h5 for hx,hz,h5 in HL): continue
      dm=.030 if q<.9 else .044
      if all((x-c)**2+(z-e)**2>dm*dm for c,e in pts): pts.append((x,z))
    for x,z in pts:
      h5=max([math.sqrt(max(0.,l*l-(x-lx)**2-(z-lz)**2))*.95 for lx,lz,l in LP]); g=min(LP,key=lambda l:((x-l[0])**2+(z-l[1])**2)/l[2]**2); nodes.append((np.array([x,.02-h5,z]),np.array([(x-g[0])/g[2],-.55,(z-g[1])/g[2]+.15]),math.hypot(x,z)/Rf(math.atan2(z,x))>.86,int(r.integers(1<<30))))
  else:
    nb=dict(puff=8,spray=7)[shape]; full=shape=='puff'
    for b in range(nb):
      a=b*6.283/nb+r.uniform(-.25,.25); d=np.array([math.cos(a),r.uniform(-.5,.25),math.sin(a)*.95+.08]); P=branch([0,.02,-.03],d,r.uniform(.27,.35) if full else r.uniform(.34,.43),.01,r); T.tube(P,np.linspace(.0125,.004,len(P)),0,6)
      for j in range(2,len(P)): nodes.append((P[j],P[j]-P[j-1],j>=len(P)-2,r.integers(1<<30)))
      for j in(2,3,4,5):
        if r.random()<(.95 if full else .75): e=d*.35+r.normal(0,.75,3); e/=np.linalg.norm(e); Q=branch(P[j],e,r.uniform(.12,.20) if full else r.uniform(.14,.24),.006,r,4,.2); T.tube(Q,np.linspace(.0065,.0026,len(Q)),0,5); [nodes.append((Q[h],Q[h]-Q[h-1],h==len(Q)-1,r.integers(1<<30))) for h in range(1,len(Q))]
    for i in range(9 if not full else 5): a=i*2.4; q=.018*math.sqrt(i); nodes.append((np.array([math.cos(a)*q,-.05,math.sin(a)*q]),np.array([math.cos(a)*.6,-1.,math.sin(a)*.6]),False,int(r.integers(1<<30)) if open_ else 7+i))   # 正中间枝条汇合的地方也开满，不露出黑点
    if full:                                               # 中间填实一点
      for i in range(26): a=r.random()*6.283; q=math.sqrt(r.random())*.30; nodes.append((np.array([math.cos(a)*q,r.uniform(-.10,.06),math.sin(a)*q*.92]),np.array([math.cos(a),-.6,math.sin(a)]),False,r.integers(1<<30)))
  R=k['r']*fr*(1 if shape!='strand' else 1.06); cnt=0; lim=.488-R*.55; st5=shape in('strand','beads','drop')
  for p,d,end,sd in nodes:
    q=np.random.default_rng(int(sd)); d=np.asarray(d,float); d/=np.linalg.norm(d)+1e-9; w_=.245 if st5 else .49
    if abs(p[0])>lim or (not st5 and abs(p[2])>lim): continue
    lk=q.random()<k['lk']*(.16 if shape in('cloud','wisp') else 1.) if open_ else q.random()<.22
    if shape=='spray' and not end and q.random()<.22 and open_: continue
    wd5=1.
    if shape in('beads','drop'): wd5=float(end); end=False
    nn=int(q.integers(*k['n'])) if open_ else int(q.integers(2,5)); a0=q.random()*6.283
    for i in range(nn):                                    # 一簇：从一个点散开，多半朝着镜头和外面
      a=a0+i*6.283/nn+q.normal(0,.25); up=np.array([math.cos(a),-.30-.75*q.random(),math.sin(a)]); e=up*.8+d*(.55 if end else .25)+[0,-.25,.12 if not st5 else -.35]; e/=np.linalg.norm(e); L=R*q.uniform(.9,1.5)*(wd5 if not(shape in('cloud','wisp')) else .75) if open_ else R*q.uniform(.7,1.3); c=p+e*L
      if abs(c[0])>w_-R*(.92 if open_ else .4) or (not st5 and abs(c[2])>w_-R*(.92 if open_ else .4)): continue
      T.tube([p,p+e*L*.5+[0,0,-.1*L],c],[.0026,.0022,.0028] if open_ else [.0034,.003,.0038],1,4); cnt+=1
      if open_ and q.random()>.07: f=e*.75+[0,-.55,.12]+q.normal(0,.22,3); link(FL[int(q.integers(7))],aim(f,q.random()*6.3,R*q.uniform(.86,1.10),c+e*R*.15))
      else: link(BD[int(q.integers(3))],aim(e+[0,-.1,-.15],q.random()*6,R*(.62 if open_ else q.uniform(.72,1.0)),c))
    if lk:
      for i in range(int(q.integers(2,4))):
        a=q.random()*6.283; e=np.array([math.cos(a),-.35-.4*q.random(),math.sin(a)*.8+.25])+d*.5; e/=np.linalg.norm(e); Lf=(.085 if K!='somei' and open_ else .055)*q.uniform(.8,1.25)*(.72 if shape in('cloud','wisp') else 1.); tip=p+e*Lf*1.05
        if abs(tip[0])<w_ and (st5 or abs(tip[2])<w_): link(LF[int(q.integers(4))],aimx(e,q.normal(0,.35,3)+[0,-.75,.6],Lf,p-np.array([0,.012,0])))
  link(T.mesh('tw',[tw,stm]),Matrix.Identity(4)); shoot(s,name); print(name,cnt,'朵',round(time.time()-t0),'秒',flush=True)
def shoot(s,name,res=None): s.render.resolution_x=s.render.resolution_y=res or RES; s.render.filepath=f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
def bush(name,col,seed,flower=None,n=230,Lf=.105,w=.40):
  """灌木叶团：叶子一圈圈往外长，外面亮里面暗；flower = 上面开的花"""
  t0=time.time(); s=reset(); r=np.random.default_rng(seed); lf=mat('lf',col[0],col[1],.30,.45,.07,.045); tw=mat('tw','#5b4634',None,0); LF=[leafm(np.random.default_rng(i),[lf,tw],w*r.uniform(.85,1.1),.35,r.uniform(.15,.5)) for i in range(5)]
  for i in range(n):
    g=(i+.5)/n; a=i*2.39996; rf=(1+.16*math.sin(2*a+seed)+.13*math.sin(3*a+seed*2)+.09*math.sin(5*a+seed*3)) if flower is None else 1.; q=math.sqrt(g)*(.355 if flower is None else .40)*rf; p=np.array([math.cos(a)*q,-.24*math.sqrt(max(0,1-(q/(.42*rf))**2))+r.normal(0,.02),math.sin(a)*q*.94]); d=np.array([math.cos(a),-.25-.6*r.random(),math.sin(a)+.35])+r.normal(0,.45,3); d/=np.linalg.norm(d); L=Lf*r.uniform(.75,1.25); e=p+d*L
    if max(abs(e[0]),abs(e[2]))>.485: continue
    link(LF[int(r.integers(5))],aimx(d,np.array([0,-1,.7])+r.normal(0,.3,3),L,p))
  if flower:
    mp=mat('pet',*flower[:2],.30,.6,.04); cen=mat('cen','#c9d07a','#dfe08a',.1); fil=mat('fil','#ffffff','#ffffff',.2); ant=mat('ant','#d9a53c','#f1c860',0.); FL=[blossom(np.random.default_rng(i+5),'five',[mp,cen,fil,ant]) for i in range(5)]
    for i in range(flower[3]):
      a=r.random()*6.283; q=math.sqrt(r.random())*.38; c=np.array([math.cos(a)*q,-.30*math.sqrt(max(0,1-(q/.43)**2)),math.sin(a)*q*.92+.02])
      for j in range(int(r.integers(4,8))):
        b=j*1.1+r.normal(0,.3); o=c+np.array([math.cos(b)*1.25,-.5-.4*(j==0),math.sin(b)*1.2])*flower[2]*(j>0); f=np.array([math.cos(b)*.45*(j>0),-1,math.sin(b)*.4*(j>0)+.35])+r.normal(0,.12,3)
        if max(abs(o[0]),abs(o[2]))<.485-flower[2]: link(FL[int(r.integers(5))],aim(f,r.random()*6,flower[2]*r.uniform(.88,1.1),o))
  shoot(s,name); print(name,round(time.time()-t0),'秒',flush=True)
JOBS={
 'somA':lambda:cell('somA','somei','cloud',3,fr=.58),'somB':lambda:cell('somB','somei','cloud',8,fr=.58),'somS':lambda:cell('somS','somei','wisp',15,fr=.60),'somT':lambda:cell('somT','somei','strand',2),'somU':lambda:cell('somU','somei','strand',5),
 'yaeA':lambda:cell('yaeA','yae','cloud',21,fr=.60),'yaeS':lambda:cell('yaeS','yae','wisp',22,fr=.58),'yamA':lambda:cell('yamA','yama','cloud',31,fr=.66),'yamS':lambda:cell('yamS','yama','wisp',33,fr=.64),'shiT':lambda:cell('shiT','shida','drop',41,fr=1.45),'shiU':lambda:cell('shiU','shida','drop',45,fr=1.45),
 'b_som':lambda:cell('b_som','somei','puff',3,False),'b_somS':lambda:cell('b_somS','somei','spray',15,False),'b_yae':lambda:cell('b_yae','yae','spray',22,False),'b_yam':lambda:cell('b_yam','yama','spray',33,False),'b_T':lambda:cell('b_T','shida','strand',41,False),'b_U':lambda:cell('b_U','shida','strand',45,False),
 'azal':lambda:bush('azal',('#3f7a2e','#7fb04a'),4,('#f7dfe6','#fffdfb',.040,30),210,.085,.42),'azalP':lambda:bush('azalP',('#3f7a2e','#7fb04a'),14,('#e86f9c','#f8b3cb',.043,28),210,.085,.42),
 'bushA':lambda:bush('bushA',('#2f6d2a','#86b94e'),5,None,250,.142,.36),'bushB':lambda:bush('bushB',('#4f8a2c','#b2cf5a'),6,None,250,.128,.40)}
if __name__=='__main__':
  for n in(sys.argv[1:] or JOBS): JOBS[n]()
