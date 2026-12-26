"""第四章的地面贴图：在 Blender 里真的铺一块泥地（土疙瘩、半埋的石子、碎枝、枯叶）和一块草皮（一万多根草、三叶草、苔），俯拍成左右上下都接得上的贴图。
每张两遍：颜色（Cycles 打柔光）+ 高度（草和泥交界处按高低咬合）。python3 ground.py [soil,turf] → $BL/soil.png、turf.png（RGB 颜色 + A 高度）"""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl4 import *
BL=os.environ.get('BL','/home/claude/w4n/bl'); os.makedirs(BL,exist_ok=True); SEL=set(sys.argv[1].split(',')) if len(sys.argv)>1 else {'soil','turf'}
def noise(n,f,r,o=4,g=.55):
  """四边接得上的噪声，-1..1 左右"""
  z=np.zeros((n,n),np.float32); a=1.
  for k in range(o): m=f*2**k; q=r.random((m,m)).astype(np.float32); q=np.pad(q,3,mode='wrap'); s=n/m; z+=a*cv2.warpAffine(q,np.float32([[s,0,-3*s+s/2],[0,s,-3*s+s/2]]),(n,n),flags=cv2.INTER_CUBIC); a*=g
  return (z-z.mean())/z.std()
class W(M):
  """带四边环绕的攒面：碰到边的东西在对面再放一份"""
  def put(s,m2,x,y,rad):
    P=np.concatenate(m2.p); C=np.concatenate(m2.c)
    for i in(-1,0,1):
      for j in(-1,0,1):
        if -rad<x+i<1+rad and -rad<y+j<1+rad:
          off=0
          for f,p,c in zip(m2.f,m2.p,m2.c): pass
          base=s.n; s.p.append(P+V(x+i,y+j,0)); s.c.append(C); s.n+=len(P); [s.f.append(np.asarray(f)+base) for f in m2.f]
def plane(m,H,C,ext=.04):
  """起伏的底面（多铺一圈边，免得边上漏光）"""
  n=H.shape[0]; e=int(n*ext); H2=np.pad(H,((e,e+1),(e,e+1)),mode='wrap'); C2=np.pad(C,((e,e+1),(e,e+1),(0,0)),mode='wrap'); t=(np.arange(n+2*e+1)-e)/n; X,Y=np.meshgrid(t,t); m.grid(np.stack([X,Y,H2],-1).transpose(1,0,2),C2.transpose(1,0,2))
def rock(r,s,col):
  m=M(); a,b=16,10; th,ph=np.meshgrid(np.linspace(0,np.pi*.62,b),np.linspace(0,2*np.pi,a),indexing='ij'); d=np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)],-1); w=np.array([nz(r.normal(0,1,3)) for _ in range(7)]); cut=np.min(np.stack([(.78+.16*k%.2)/np.maximum(d@w[k],.25) for k in range(7)]),0); k=np.minimum(1.,cut)[...,None]; k[:,-1]=k[:,0]; sc=V(r.uniform(.8,1.2),r.uniform(.65,1.),r.uniform(.45,.7)); A=r.random()*6.28; R=np.array([[np.cos(A),-np.sin(A),0],[np.sin(A),np.cos(A),0],[0,0,1]]); P=(d*k*sc*s)@R.T-V(0,0,s*.16); c=np.clip(np.asarray(col)*(1+.10*d[...,2:]+r.normal(0,.025,d.shape[:2]+(1,))),0,1); m.grid(P,c); return m
def heightpass(name,z0,z1):
  """第二遍：所有东西换成按高度发光的材质"""
  mt=bpy.data.materials.new('h'); mt.use_nodes=True; N=mt.node_tree.nodes; L=mt.node_tree.links; N.clear(); g=N.new('ShaderNodeNewGeometry'); x=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=z0; r.inputs[2].default_value=z1; e=N.new('ShaderNodeEmission'); o=N.new('ShaderNodeOutputMaterial'); L.new(g.outputs['Position'],x.inputs[0]); L.new(x.outputs[2],r.inputs[0]); L.new(r.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0])
  for ob in bpy.context.scene.objects:
    if ob.type=='MESH': ob.data.materials.clear(); ob.data.materials.append(mt)
  s=bpy.context.scene; s.cycles.samples=8; s.view_settings.view_transform='Raw'; return shoot(f'{BL}/{name}_h.png')
def finish(name,m,mt,z0,z1,res=1024,**kw):
  scene((res,res),1.,(.5,.5),transparent=False,**kw); obj(m,mt); c=shoot(f'{BL}/{name}_c.png')[...,:3]; h=heightpass(name,z0,z1)[...,0]; cv2.imwrite(f'{BL}/{name}.png',np.dstack([c,h])); print(name,'面',sum(len(f) for f in m.f),'高',h.min(),h.max(),'平均色',c.reshape(-1,3).mean(0)[::-1].round(),flush=True)
if 'soil' in SEL:                                                          # 一张 = 3.1 米
  reset(); r=np.random.default_rng(301); n=512; m=W(); H=noise(n,3,r,3)*.0085+noise(n,14,r,3)*.0036+noise(n,60,r,2)*.0012
  yy,xx=np.mgrid[0:n,0:n]/n
  for _ in range(560):                                                     # 土疙瘩
    x,y=r.random(2); s=r.uniform(.006,.022); d2=((xx-x+.5)%1-.5)**2+((yy-y+.5)%1-.5)**2; H+=s*.66*np.exp(-(d2/(s*s))**1.6)*(1 if r.random()<.75 else -.7)
  for _ in range(5):                                                       # 几道浅浅的裂缝
    x,y=r.random(2); a=r.random()*6.28
    for k in range(34): a+=r.normal(0,.35); x=(x+np.cos(a)*.011)%1; y=(y+np.sin(a)*.011)%1; d2=((xx-x+.5)%1-.5)**2+((yy-y+.5)%1-.5)**2; H-=.0040*np.exp(-d2/(.0035**2))*(1-k/40)
  t=ss(-1.6,1.6,noise(n,5,r,4)); C=hexc('#5a3d24')*(1-t[...,None])+hexc('#8a6440')*t[...,None]; w=ss(.7,1.7,noise(n,4,r,3)); C=C*(1-.22*w[...,None]); C=C*(1+.05*noise(n,90,r,2)[...,None]); mo=ss(1.1,2.0,noise(n,6,r,4)); C=C*(1-.30*mo[...,None]); plane(m,H,np.clip(C,0,1)); at=lambda x,y:H[int(y*n)%n,int(x*n)%n]
  for k in range(620):                                                     # 石子：大的少、小的多，三分之二埋着
    x,y=r.random(2); s=[r.uniform(.0025,.006),r.uniform(.006,.012),r.uniform(.013,.021)][0 if k<430 else 1 if k<590 else 2]; col=rnd_=np.clip(hexc(['#9a8a72','#7f776c','#a99878','#6e675e','#8c7458'][int(r.integers(5))])*r.uniform(.82,1.1),0,1); q=rock(r,s,col); q.p=[p+V(0,0,at(x,y)) for p in q.p]; m.put(q,x,y,s*2)
  for k in range(30):                                                      # 枯叶、碎枝
    x,y=r.random(2); a=r.random()*6.28; q=M(); z=at(x,y)+.004; leaf(q,V(0,0,z),V(np.cos(a),np.sin(a),.10),V(r.normal(0,.35),r.normal(0,.35),1),r.uniform(.016,.028),r.uniform(.009,.015),hexc(['#a8742e','#8a5426','#b98a3e','#7a5a34'][k%4]),fold=.35,curl=.35,vk=.08); m.put(q,x,y,.05)
  for k in range(46):
    x,y=r.random(2); a=r.random()*6.28; L=r.uniform(.015,.045); q=M(); z=at(x,y)+.002; stick(q,[V(np.cos(a+.3*t)*L*t,np.sin(a+.3*t)*L*t,z) for t in np.linspace(0,1,5)],np.linspace(.0016,.0007,5),hexc(['#6b4a2e','#9c8a58'][k%2]),5); m.put(q,x,y,.06)
  finish('soil',m,material(trans=0,rough=.9,spec=.15),-.03,.035,sun=2.6,amb=.85,ang=18,samples=48)
if 'turf' in SEL:                                                          # 一张 = 2.6 米
  reset(); r=np.random.default_rng(302); n=256; m=W(); H=noise(n,4,r,3)*.004; plane(m,H,np.broadcast_to(hexc('#33421c'),(n,n,3))); dens=noise(n,7,r,3); hue=noise(n,5,r,3); lean=noise(n,3,r,2)*3.
  P=[];C=[];F=[];cnt=0; N=15500
  for k in range(N):
    x,y=r.random(2); iy,ix=int(y*n)%n,int(x*n)%n
    if r.random()<.30*ss(-.2,-1.5,dens[iy,ix]): continue
    a=lean[iy,ix]+r.normal(0,1.1); L=r.uniform(.020,.050)*(1+.18*dens[iy,ix]); w=r.uniform(.0019,.0034); d=V(np.cos(a),np.sin(a),0); q=V(-d[1],d[0],0); up=r.uniform(.5,1.05); c0=hexc(['#3f6a26','#4b7a2c','#578a31','#6a9a38','#3a6428'][int(r.integers(5))]); c0=c0*(1-.16*ss(.3,1.6,hue[iy,ix]))+hexc('#8aa040')*.16*ss(.3,1.6,hue[iy,ix]); c0=np.clip(c0*r.uniform(.84,1.16),0,1); T=(0,.38,.72,1.); p=[]
    for t in T: o=V(x,y,0)+d*L*(t*.55+t*t*.45)+V(0,0,.004+L*up*(t-.52*t*t)); wd=w*(1-t**1.8*.97); p+=[o-q*wd+V(0,0,wd*.6),o+q*wd+V(0,0,wd*.6)]
    p=np.array(p); cc=np.stack([c0*.62,c0*.62,c0*.90,c0*.90,c0*1.08,c0*1.08,c0*1.30,c0*1.30]); f=np.array([[0,1,3,2],[2,3,5,4],[4,5,7,6]])
    for i in(-1,0,1):
      for j in(-1,0,1):
        if -.07<x+i<1.07 and -.07<y+j<1.07: P.append(p+V(i,j,0)); C.append(cc); F.append(f+cnt); cnt+=8
  m.add(np.concatenate(P),np.clip(np.concatenate(C),0,1),np.concatenate(F))
  for k in range(95):                                                      # 三叶草
    x,y=r.random(2); q=M(); z=r.uniform(.026,.040); a=r.random()*6.28; s=r.uniform(.0085,.0135)
    for j in range(3): th=a+j*2.094; leaf(q,V(0,0,z),V(np.cos(th),np.sin(th),.08),V(0,0,1),s,s*.95,hexc('#558f3a')*r.uniform(.9,1.12),prof=lambda t:np.sin(np.pi*np.clip(t*.80+.05,0,1))**.7,fold=.3,curl=.1,na=8,nb=7,vein=0,vk=0,rib=hexc('#a8cf7e'))
    m.put(q,x,y,.03)
  finish('turf',m,material(trans=.25,rough=.7,spec=.12),-.01,.055,sun=2.4,amb=.95,ang=35,samples=48)
