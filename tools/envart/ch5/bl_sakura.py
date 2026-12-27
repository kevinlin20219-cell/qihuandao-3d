#!/usr/bin/env python3
"""樱花贴图格子（Blender 拍真的三维花）。python3 bl_sakura.py [格子名…]  输出 $OUT/bl6/<名>.png（带透明）。
三种格子，花的真实大小一样，所以近、中、远接得上：
  *b0…  一小把（约 0.27 米见方，十几朵，从两三个点散开，中间透空）  —— 近处的树一把一把沿细枝挂
  *s0…  一小枝（长 0.62 米，左边是枝根、右边是枝梢，看得见细枝）      —— 中景顺着枝条放
  *c0…  一团小枝（长 1.0 米）                                        —— 远景
s 染井吉野、y 八重樱、m 山樱、z 花苞。光只有均匀的天光加一点从上往下的柔光：花和花之间的前后层次拍进贴图，太阳由游戏再打。"""
import sys,time,math,os
from bl_plants import *
OUT6=os.environ.get('OUT','/home/claude/e5')+'/bl6'; os.makedirs(OUT6,exist_ok=True)
K6=dict(                                                  # r 花半径（米）、花瓣根和尖的颜色、一处几朵、嫩叶
  s=dict(r=.0285,pet=('#f2b3c6','#fff1f5'),kind='five',n=(4,6),leaf=None),
  y=dict(r=.0330,pet=('#ea86a9','#fbd0de'),kind='yae',n=(3,5),leaf=('#9a7a4a','#c2a368'),lk=.10),
  m=dict(r=.0265,pet=('#f7d6df','#fffdfd'),kind='five',n=(3,5),leaf=('#b98468','#dfb596'),lk=.34),
  z=dict(r=.0285,pet=('#f2b3c6','#fff1f5'),kind='bud',n=(3,5),leaf=None))
def scene(asp):
  s=reset(); s.camera.data.ortho_scale=1.; s.render.resolution_percentage=100
  for o in list(s.collection.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
  bg=s.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(1.,.985,.99,1); bg.inputs[1].default_value=.80
  for d,e,ang in(((-.10,.62,-.78),1.35,1.1),((.1,.9,.3),.35,1.2)): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=ang; l.color=(1,.985,.97); o=bpy.data.objects.new('s',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
  return s
def shoot6(s,name,w,h): s.render.resolution_x=w; s.render.resolution_y=h; s.render.filepath=f'{OUT6}/{name}.png'; bpy.ops.render.render(write_still=True)
class Cell:
  def __init__(s,k,W,seed,asp=1.):
    s.t0=time.time(); s.s=scene(asp); s.K=K=K6[k]; s.k=k; s.W=W; s.asp=asp; s.r=np.random.default_rng(seed); s.R=K['r']/W; s.T=M(); s.C=[]; s.n=0; s.ph=s.r.random(3)*6.283
    mp=mat('pet',*K['pet'],.42,.6,.030); cen=mat('cen','#d17f92','#e6a3b0',.1); fil=mat('fil','#fae0e8','#fff6f8',.3); ant=mat('ant','#e6bd55','#f6dc8e',0.); s.tw=mat('tw','#5a463d','#7a6154',0.,.85,.05); s.stm=mat('stm','#a99a63','#b7a874',.2); bp=mat('bp','#e88fac','#f7c3d2',.25,.6,.06); cx=mat('cx','#a4605a','#b08a63',.1)
    if K['kind']!='bud': s.FL=[blossom(np.random.default_rng(i+5),K['kind'],[mp,cen,fil,ant]) for i in range(8)]
    s.BD=[budm(np.random.default_rng(i),[bp,cx]) for i in range(3)]
    if K['leaf']: lf=mat('lf',*K['leaf'],.40,.4,.10,.04); s.LF=[leafm(np.random.default_rng(i),[lf,s.tw],s.r.uniform(.26,.34),.35,s.r.uniform(.1,.4),.03) for i in range(4)]
  def inside(s,p,lim,lz):
    """轮廓不规则：花不会排成一条直边"""
    if s.asp==1.: a=math.atan2(p[2],p[0]); return math.hypot(p[0],p[2])<lim*(.90+.07*math.sin(2*a+s.ph[0])+.06*math.sin(3*a+s.ph[1])+.04*math.sin(5*a+s.ph[2]))
    return abs(p[0])<lim and abs(p[2])<lz*(.80+.13*math.sin(p[0]*9+s.ph[0]+(p[2]>0)*2.)+.07*math.sin(p[0]*21+s.ph[1]))
  def umbel(s,c,out,n=None,face=.55,big=1.):
    """一处开四五朵：花梗从一个点散开，花朝外、多半朝着镜头，彼此不穿插"""
    r=s.r; c=np.asarray(c,float); out=np.asarray(out,float); out=out/(np.linalg.norm(out)+1e-9); n=n or int(r.integers(*s.K['n'])+(0 if s.k!='z' else 0)); lim=.5-s.R*1.04; lz=.5*s.asp-s.R*1.04
    for i in range(n):
      for _ in range(14):
        e=out*.55+r.normal(0,.62,3)+np.array([0,-.35,0]); e/=np.linalg.norm(e); L=s.R*r.uniform(1.15,1.9); p=c+e*L
        if s.inside(p,lim,lz) and all(np.linalg.norm((p-q)*[1,.75,1])>s.R*1.02 for q in s.C): break
      else: continue
      s.C.append(p); s.T.tube([c,c+e*L*.55+[0,0,-.06*L],p],[s.R*.045,s.R*.035,s.R*.05],1,4); s.n+=1
      f=e*.75+np.array([0,-face,.12])+r.normal(0,.26,3); f/=np.linalg.norm(f)
      if s.k=='z': link(s.BD[int(r.integers(3))],aim(e+[0,-.1,-.10],r.random()*6,s.R*r.uniform(.62,.84)*big,p))
      elif r.random()<.06: link(s.BD[int(r.integers(3))],aim(e,r.random()*6,s.R*.55,p))
      else: link(s.FL[int(r.integers(8))],aim(f,r.random()*6.28,s.R*r.uniform(.88,1.10)*big,p))
    if s.K['leaf'] and r.random()<s.K['lk']*2:
      for i in range(int(r.integers(1,3))): e=out*.6+r.normal(0,.55,3)+[0,-.2,.2]; e/=np.linalg.norm(e); L=.040/s.W*r.uniform(.8,1.25); link(s.LF[int(r.integers(4))],aimx(e,r.normal(0,.35,3)+[0,-.75,.6],L,c))
  def twig(s,P,r0,r1): s.T.tube(P,np.linspace(r0,r1,len(P))/s.W,0,6)
  def done(s,name,w,h): link(s.T.mesh('tw',[s.tw,s.stm]),Matrix.Identity(4)); shoot6(s.s,name,w,h); print(name,s.n,'朵 %.0f 秒'%(time.time()-s.t0),flush=True)
def bunch(name,k,seed):
  c=Cell(k,.27,seed); r=c.r; m=int(r.integers(4,6)) if k!='z' else 3; a0=r.random()*6.28; P=[np.array([math.cos(a0+j*6.28/m+r.normal(0,.25))*r.uniform(.15,.29),r.uniform(-.02,.10),math.sin(a0+j*6.28/m)*r.uniform(.15,.29)]) for j in range(m)]
  o=np.array([0,.06,0]); [c.twig([o+(p-o)*t+np.array([0,0,-.03*math.sin(t*3.1)]) for t in np.linspace(-.25,1,6)],.0042,.0028) for p in P]
  for p in P: c.umbel(p,p-[0,.12,0])
  c.umbel([r.normal(0,.03),-.03,r.normal(0,.03)],[0,-1,0],3 if k!='z' else 2,.8)
  for j in range(2 if k!='z' else 0): p=P[int(r.integers(m))]*1.25+r.normal(0,.03,3); c.umbel(p,p,2)
  c.done(name,512,512)
def spray(name,k,seed,W=.62,side=4,dens=1.,asp=.5):
  """顺着一根细枝：左边是根、右边是梢，两边岔出短枝，花从枝上一处处开出来"""
  c=Cell(k,W,seed,asp); r=c.r; x=np.linspace(-.52,.40,16); ph=r.random()*6; f=lambda t:np.array([np.interp(t,[0,1],[-.52,.40]),.02*math.sin(t*5+ph),.030*math.sin(t*4.2+ph)*min(1,t*3)]); main=[f(t) for t in np.linspace(0,1,16)]; c.twig(main,.0062 if W<.8 else .0085,.0028)
  node=[]; step=.052/W*1.02
  t=.05
  while t<1.: node.append((f(t),np.array([.30,-.45,r.choice([-1,1])*r.uniform(.5,1.)]),t)); t+=step*r.uniform(.8,1.2)
  for j in range(side):
    t=.10+.78*(j+r.uniform(.2,.8))/side; p=f(t); sg=1 if j%2 else -1; d=np.array([r.uniform(.45,.95),r.uniform(-.45,.35),sg*r.uniform(.7,1.1)]); d/=np.linalg.norm(d); L=min((.5*asp-c.R*1.5)/max(abs(d[2]),.3),r.uniform(.17,.30) if W<.8 else r.uniform(.20,.36)); Q=branch(p,d,L,0,r,6,.13); c.twig(Q,.0040,.0022); m=max(2,int(L/step))
    for q in range(1,m+1): i=q/m*(len(Q)-1); i0=min(int(i),len(Q)-2); node.append((Q[i0]+(Q[i0+1]-Q[i0])*(i-i0),d+np.array([0,-.5,r.choice([-1,1])*.5]),t))
  r.shuffle(node); node=node[:int(len(node)*dens)]
  for p,o,t in node: c.umbel(p,o,None if k!='z' else 2,.45)
  c.done(name,1024,int(1024*asp))
clump=lambda name,k,seed:spray(name,k,seed,1.0,7,1.0)
JOBS6={**{f'sb{i}':(lambda i=i:bunch(f'sb{i}','s',100+i*7)) for i in range(12)},**{f'yb{i}':(lambda i=i:bunch(f'yb{i}','y',200+i*7)) for i in range(6)},**{f'mb{i}':(lambda i=i:bunch(f'mb{i}','m',300+i*7)) for i in range(6)},**{f'zb{i}':(lambda i=i:bunch(f'zb{i}','z',400+i*7)) for i in range(4)},
 **{f'{k}s{i}':(lambda k=k,i=i:spray(f'{k}s{i}',k,500+i*11+ord(k))) for k,n in(('s',7),('y',2),('m',2),('z',2)) for i in range(n)},**{f'{k}c{i}':(lambda k=k,i=i:clump(f'{k}c{i}',k,700+i*11+ord(k))) for k,n in(('s',2),('y',1),('m',1),('z',1)) for i in range(n)}}
if __name__=='__main__':
  for n in(sys.argv[1:] or JOBS6): JOBS6[n]()
