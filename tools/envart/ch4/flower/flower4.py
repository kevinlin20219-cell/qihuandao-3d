#!/usr/bin/env python3
"""喷嚏花（第四章的大花）的模型：一瓣一瓣手工定形 → 画图集（paint4.py）→ 烘遮蔽 → 写 site/models/ch4_env/flower4.*
  python3 flower4.py          全部重做（约 1 分钟，要 numba、opencv、scipy）
  python3 flower4.py geo      只改了形状，贴图不动
要改哪一瓣，就改 LOW / UP / COLLAR / GROUND 里那一行；脸的位置和大小在「脸」那一段。改完用 view.py 看，再进游戏看。
坐标：花的大小 = 1；原点在花头中心，地面 y = -0.42；+z 是脸的正面（花会慢慢转向镜头，所以按正面构图：前面的瓣搭到地上，后面的瓣立起来当脸的背景）。"""
import os,sys,json,struct,time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from paint4 import *; from PIL import Image
SITE=os.path.join(HERE,'../../../../site/models/ch4_env'); GY=-.42; WK=os.environ.get('OUT','/home/claude/w4n')
nz=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
PF,PC,LF,BU,SK,GL=255,225,128,96,64,32   # 顶点颜色 A：花瓣、花领、叶、绒毛和眉毛、脸皮、眼珠和舌头
# ---------------------------------------------------------------- 每一瓣
# 瓣形, 方位（0 正前，正数往右，度）, 脊线 [(离中心, 高)…], 横向弯 [(沿瓣 0–1, 弯度：正 = 两边翘，负 = 两边垂)…], 左右镜像, 扭 [(沿瓣, 度)…], 卷边 [(边上的方位：0 瓣尖 ±90 两侧, 宽, 高)…], 侧弯
LOW=[
 ('A',  -7,[(.16,-.250),(.36,-.215),(.58,-.225),(.80,-.290),(.965,-.352),(1.10,-.360)],[(0,2.0),(.35,.4),(.70,-1.3),(1,-.9)], 1,[(0,0),(1,4)],   [(-62,22,.030),(-18,16,.018),(38,20,.040),(84,24,-.020)],.01),
 ('C', -66,[(.16,-.225),(.38,-.165),(.64,-.135),(.88,-.200),(1.03,-.305),(1.12,-.335)],[(0,2.0),(.40,.3),(.75,-1.3),(1,-.5)],   1,[(0,-4),(.5,-13),(1,-20)],  [(-70,24,.050),(-20,18,-.020),(24,16,.022),(75,26,-.012)],-.03),
 ('D',  57,[(.16,-.230),(.38,-.178),(.65,-.155),(.89,-.235),(1.02,-.335),(1.13,-.350)],[(0,2.0),(.40,.4),(.75,-1.5),(1,-.8)],   1,[(0,4),(.5,11),(1,19)],   [(-60,24,-.010),(-12,14,.020),(48,22,.050),(95,22,-.025)],.03),
 ('B',-120,[(.16,-.17),(.38,.010),(.62,.120),(.86,.165),(1.01,.130),(1.09,.070)],[(0,2.0),(.40,.8),(.75,-.2),(1,-.9)],       1,[(0,-8),(.4,-22),(1,-26)],  [(-60,24,.050),(0,20,-.030),(55,24,.045)],.0),
 ('A', 117,[(.16,-.17),(.38,.000),(.63,.100),(.88,.115),(1.04,.050),(1.11,-.010)],[(0,2.0),(.40,.8),(.75,-.3),(1,-.9)],     -1,[(0,-8),(.4,-20),(1,-25)],   [(-65,22,.040),(-15,18,.030),(40,20,.050),(88,24,.035)],.0),
 ('C', 177,[(.15,-.17),(.38,.030),(.58,.225),(.74,.405),(.86,.540),(.95,.620)],[(0,2.0),(.40,.9),(.75,.2),(1,-.3)],           1,[(0,0),(1,5)],   [(-60,22,.045),(0,18,.030),(60,22,.050)],.02)]
UP=[
 ('B', -36,[(.18,-.215),(.38,-.175),(.59,-.170),(.79,-.235),(.92,-.325),(1.01,-.350)],[(0,2.2),(.40,.6),(.75,-1.4),(1,-.6)],   1,[(0,-3),(1,-13)],  [(-68,22,.045),(-22,18,.030),(28,18,.045),(80,24,-.020)],-.02),
 ('C',  26,[(.18,-.215),(.38,-.172),(.61,-.155),(.82,-.210),(.95,-.300),(1.05,-.312)],[(0,2.2),(.40,.6),(.75,-1.3),(1,-.9)],     1,[(0,3),(1,11)],   [(-55,20,.045),(5,16,.035),(55,22,.050),(90,24,.020)],.025),
 ('D', -92,[(.18,-.130),(.38,.020),(.61,.115),(.84,.125),(.98,.055),(1.06,.010)],[(0,2.4),(.40,1.0),(.75,-.4),(1,-.8)],       1,[(0,-10),(.4,-27),(1,-34)], [(-60,22,.050),(-10,18,-.025),(48,22,.050)],-.01),
 ('B',  85,[(.18,-.130),(.38,.015),(.61,.095),(.83,.085),(.97,.000),(1.04,-.060)],[(0,2.4),(.40,1.0),(.75,-.5),(1,-.9)],     -1,[(0,-10),(.4,-26),(1,-33)],   [(-62,22,.045),(0,18,.030),(58,22,.055)],.01),
 ('A',-147,[(.16,-.095),(.32,.100),(.47,.300),(.61,.455),(.73,.555),(.83,.605)],[(0,2.4),(.40,1.2),(.75,.2),(1,-.5)],           1,[(0,-4),(1,-14)],  [(-62,22,.050),(-10,18,.030),(45,20,.045)],.0),
 ('D', 145,[(.16,-.095),(.32,.085),(.48,.270),(.63,.410),(.76,.500),(.87,.545)],[(0,2.4),(.40,1.1),(.75,.1),(1,-.5)],         -1,[(0,-4),(1,-14)],   [(-58,22,.045),(0,18,-.025),(56,22,.055)],.0)]
# 花领：贴着脸的一圈小瓣，前面的放平，不挡下巴
COLLAR=[('E',a,sp,[(0,2.),(1,-1.2)],m,[(0,0),(1,t)],[(-50,24,.035),(20,20,-.020),(70,24,.035)],0.) for a,sp,m,t in[
 (5,[(.35,-.215),(.46,-.170),(.57,-.180),(.650,-.232)],1,5),(-31,[(.35,-.195),(.47,-.122),(.58,-.118),(.665,-.168)],-1,-8),(40,[(.35,-.195),(.47,-.115),(.59,-.100),(.680,-.142)],1,9),
 (-66,[(.36,-.160),(.47,-.060),(.58,-.030),(.670,-.066)],1,-14),(74,[(.36,-.160),(.47,-.052),(.58,-.018),(.675,-.050)],-1,-16),(-101,[(.37,-.110),(.47,.030),(.56,.115),(.645,.140)],-1,18),(108,[(.37,-.110),(.47,.028),(.565,.110),(.650,.130)],1,18),
 (-137,[(.36,-.070),(.43,.110),(.48,.250),(.525,.345)],1,-5),(142,[(.36,-.070),(.43,.105),(.485,.240),(.535,.335)],-1,6),(176,[(.36,-.060),(.43,.110),(.475,.250),(.515,.350)],1,3)]]
for i,c in enumerate(COLLAR):
  if i%3==1: COLLAR[i]=('F',)+c[1:]
SEPAL=[(a,[(.10,-.275),(.32,-.215),(.58,-.190+u),(.80,-.245+u)]) for a,u in((-93,.06),(88,.04),(150,.22),(-152,.24))]
# 贴地的大叶（不跟着花头动）：在瓣和瓣之间伸出来；前面的平贴着地，压在瓣下面
GROUND=[('G', -24,[(.10,-.412),(.55,-.412),(.95,-.412),(1.15,-.402),(1.31,-.388),(1.45,-.406)],[(0,0),(.72,0),(.88,1.0),(1,-.2)],1,[(0,0),(.7,0),(1,-6)],[(-34,18,.016),(22,18,.020)],-.03),
 ('H',  34,[(.10,-.412),(.55,-.412),(.93,-.412),(1.11,-.404),(1.26,-.390),(1.39,-.406)],[(0,0),(.72,0),(.88,1.0),(1,-.2)],1,[(0,0),(.7,0),(1,7)],[(-32,18,.016),(30,18,.020)],.04),
 ('G',  80,[(.10,-.410),(.50,-.408),(.88,-.392),(1.12,-.350),(1.30,-.352),(1.43,-.398)],[(0,0),(.5,.2),(.8,.8),(1,-.4)],-1,[(0,-4),(.5,-10),(1,-24)],[(-40,22,.040),(20,20,-.020),(50,22,.035)],.03),
 ('H',-79,[(.10,-.410),(.50,-.408),(.88,-.390),(1.10,-.348),(1.27,-.348),(1.41,-.398)],[(0,0),(.5,.2),(.8,.8),(1,-.4)],1,[(0,-4),(.5,-10),(1,-24)],[(-40,22,.040),(20,20,.020),(50,22,.035)],-.03),
 ('G', 138,[(.10,-.410),(.38,-.360),(.72,-.290),(1.04,-.290),(1.26,-.355)],[(0,1.0),(.4,.8),(1,-.2)],1,[(0,0),(1,6)],[(-60,28,.050),(50,24,.050)],.0),
 ('H',-136,[(.10,-.410),(.38,-.360),(.72,-.285),(1.04,-.280),(1.24,-.345)],[(0,1.0),(.4,.8),(1,-.2)],1,[(0,0),(1,-6)],[(-60,28,.045),(50,24,.050)],.0)]

class Part:
  def __init__(s): s.P=[];s.N=[];s.U=[];s.C=[];s.I=[];s.A=[];s.O=[];s.k=0
  def add(s,p,n,uv,idx,part,bend=0.,az=0.,shut=None,open_=None):
    """shut 闭眼时的位移（第 4 个数是中途往外鼓多少），open_ 张嘴憋气时的位移"""
    p=np.asarray(p,float).reshape(-1,3); m=len(p); n=np.asarray(n,float).reshape(-1,3); idx=np.asarray(idx).reshape(-1,3); a,b,c=(p[idx[:,j]] for j in range(3)); fn=np.cross(b-a,c-a); keep=np.linalg.norm(fn,axis=1)>1e-10; flip=(fn*(n[idx].sum(1))).sum(1)<0; idx=np.where(flip[:,None],idx[:,::-1],idx)[keep]
    f=lambda v: np.broadcast_to(np.asarray(v,float).ravel() if np.ndim(v) else v,(m,)); s.P.append(p); s.N.append(nz(n)); s.U.append(np.asarray(uv,float).reshape(-1,2)); s.C.append(np.stack([np.ones(m),f(bend),f(az)%1.,np.full(m,part/255)],-1)); s.I.append(idx+s.k)
    s.A.append(np.zeros((m,4)) if shut is None else np.asarray(shut,float).reshape(-1,4)); s.O.append(np.zeros((m,3)) if open_ is None else np.asarray(open_,float).reshape(-1,3)); s.k+=m
  def cat(s): return [np.concatenate(x) for x in(s.P,s.N,s.U,s.C,s.I,s.A,s.O)]
def quad(nv,nu,close=False):
  """nv 行 × nu 列的格子"""
  r=[]; q=nu if close else nu-1
  for i in range(nv-1):
    for j in range(q): a=i*nu+j;b=i*nu+(j+1)%nu; r+=[(a,b,a+nu),(b,b+nu,a+nu)]
  return np.array(r)
def uvt(name,x,y): X,Y,w,h=TILE[name]; return np.stack([(X+np.clip(x,1.2,w-1.2))/AT[0],(Y+np.clip(y,1.2,h-1.2))/AT[1]],-1)
def uvf(name,x,s):   # 平面瓣形 → 图块；大叶横着放
  X,Y,w,h=TILE[name]; q=SC_(name); return uvt(name,s*q+M,x*q+h/2) if name in 'GH' else uvt(name,x*q+w/2,s*q+M)
def coons(o,U,V):
  A,B,D=o.left(V),o.right(V),o.top(U); l0,r0,l1,r1=o.left(0.),o.right(0.),o.left(1.),o.right(1.); u,v=U[...,None],V[...,None]; return (1-u)*A+u*B+(1-v)*((1-u)*l0+u*r0)+v*D-((1-u)*(1-v)*l0+u*(1-v)*r0+(1-u)*v*l1+u*v*r1)

class Petal:
  """一片摆好的瓣：平面坐标 (x, s) → 空间位置"""
  def __init__(e,o,a,sp,kap,m=1,tw=((0,0),(1,0)),ruf=(),sway=0.,pleat=1.,wide=1.):
    e.o=o;e.a=math.radians(a);e.m=m;e.kap=np.array(kap,float);e.tw=np.array(tw,float);e.ruf=ruf;e.sway=sway;e.pl=pleat;e.w=wide; e.q,_,ln=smooth(sp,300); e.k=ln/o.Lp; g=np.gradient(e.q,axis=0); e.T=g/np.linalg.norm(g,axis=1,keepdims=True); e.f=np.linspace(0,1,len(e.q))
  def at(e,x,s):
    o=e.o; x=np.asarray(x,float); s=np.asarray(s,float); f=s/o.Lp; g=np.clip(f,0,1); I=lambda A: np.interp(g,e.f,A); r,y,tr,ty=I(e.q[:,0]),I(e.q[:,1]),I(e.T[:,0]),I(e.T[:,1]); ov=(f-g)*o.Lp*e.k; r=r+tr*ov;y=y+ty*ov   # 出了瓣尖按直线延长
    X=x*e.k*e.w; kp=np.interp(g,e.kap[:,0],e.kap[:,1]); kp=np.where(np.abs(kp)<1e-3,1e-3,kp); xl=np.sin(kp*X)/kp; h=(1-np.cos(kp*X))/kp
    ph=o.phi(x,s); h=h-.020*e.pl*np.exp(-(ph/.15)**2)*ss(.02,.2,g)*(1-.8*ss(.55,1,g))+.0085*e.pl*np.cos(ph*8.2)*ss(.08,.35,g)*(1-.5*ss(.6,1,g))
    w=np.clip(1-o.dist(x,s)/.19,0,1.4)**1.5; ps=np.degrees(np.arctan2(x,s-.50*o.Lp))
    for c,b,am in e.ruf: h=h+am*w*np.exp(-((ps-c)/b)**2)
    t=np.radians(np.interp(g,e.tw[:,0],e.tw[:,1])); xl,h=xl*np.cos(t)-h*np.sin(t),xl*np.sin(t)+h*np.cos(t); xl=(xl+e.sway*np.sin(g*np.pi))*e.m; r=r-ty*h; y=y+tr*h; sa,ca=math.sin(e.a),math.cos(e.a); return np.stack([r*sa+xl*ca,y,r*ca-xl*sa],-1)
  def nor(e,x,s,h=.006):
    a=e.at(x+h,s)-e.at(x-h,s); b=e.at(x,s+h)-e.at(x,s-h); return nz(np.cross(b,a)*e.m)
def petal_mesh(M_,e,NU,NV,part=PF,th=.020,bead=True):
  """中间的格子粗一点，外沿一圈加密一倍，再往下翻一道边（厚度）：边是圆顺的，近看没有折线"""
  o=e.o; nm=o.name; ep=.05 if bead else 0.; v0=lambda k: 1-(1-np.linspace(0,1,k+1))**1.12; low=GY+(.026 if part==LF else .052); fl=lambda v: np.concatenate([v[...,:1],np.maximum(v[...,1:2],low),v[...,2:]],-1)
  u,v=ep+(1-2*ep)*np.linspace(0,1,NU+1),v0(NV)*(1-ep); U,V=np.meshgrid(u,v); q=coons(o,U,V); x,s=q[...,0],q[...,1]; p=e.at(x,s); n=e.nor(x,s); g=lambda s_: np.clip(s_/o.Lp,0,1)**1.25; az=e.a/(2*math.pi); M_.add(fl(p),n,uvf(nm,x,s),quad(*x.shape),part,g(s),az)
  if not bead: return
  L=lambda A: np.concatenate([A[:,0],A[-1,1:-1],A[::-1,-1]]); uf,vf=np.linspace(0,1,2*NU+1),v0(2*NV); z=np.concatenate([np.c_[0*vf,vf],np.c_[uf,0*uf+1][1:-1],np.c_[0*vf+1,vf][::-1]]); q=coons(o,z[:,0],z[:,1]); bx,bs=q[:,0],q[:,1]; bp,bn=e.at(bx,bs),e.nor(bx,bs)
  tg=np.gradient(bp,axis=0); out=nz(np.cross(tg,bn)); ce=e.at(np.zeros(1),np.array([.55*o.Lp]))[0]; out*=np.sign(((bp-ce)*out).sum(1).mean()); ip,inn,ix,is_=L(p),L(n),L(x),L(s); m,k=len(ip),len(bp); I=[]
  for a in range(m-1): f=m+2*a; I+=[(a,f,f+1),(a,f+1,a+1),(a+1,f+1,f+2)]
  for a in range(k-1): f=m+a; I+=[(f,f+k,f+1),(f+1,f+k,f+k+1)]
  M_.add(fl(np.concatenate([ip,bp,bp-bn*th-out*th*.25])),np.concatenate([inn,nz(bn*.86+out*.52),nz(out*.9-bn*.35)]),np.concatenate([uvf(nm,ix,is_),np.tile(uvf(nm,bx,bs),(2,1))]),np.array(I),part,np.concatenate([g(is_),np.tile(g(bs),2)]),az)
# ---------------------------------------------------------------- 脸
HC=np.array([0,.030,0]); RX,RZ,RT,RB,PW=.455,.425,.300,.270,2.6; RA=.42   # 头：圆面包；RA 把离开某点的距离换成角度
dirv=lambda a,e: np.stack(np.broadcast_arrays(np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)),-1)
G=lambda d,c,w: np.exp(-(np.arccos(np.clip(d@c,-1,1))/w)**2)
EYE=[(-.455,.375),(.455,.375)]; EX,EY=.0640,.0850; NOSE=(0,.150); BROW=.690
def headP(d,o=0.):
  """方向 → 头表面；o：憋气的程度（两腮鼓起、下巴往下）"""
  y=d[...,1]; h=np.hypot(d[...,0]/RX,d[...,2]/RZ); r=(h**PW+(np.abs(y)/np.where(y>0,RT,RB))**PW)**(-1/PW)
  r=r+(.020+.050*o)*(G(d,dirv(-.70,-.10),.36)+G(d,dirv(.70,-.10),.36))-.016*(G(d,dirv(*EYE[0]),.19)+G(d,dirv(*EYE[1]),.19))+.012*(G(d,dirv(-.42,.74),.24)+G(d,dirv(.42,.74),.24))-.100*G(d,np.array([0,1.,0]),.44)+.014*G(d,dirv(0,-.55),.30)-.006*G(d,dirv(0,-.06),.10)
  p=HC+d*r[...,None]; return p+np.stack([0*y,-.030*o*ss(.05,-.5,y)*ss(-.2,.5,d[...,2]),.014*o*ss(.1,-.5,y)*0],-1)
def headN(d,o=0.,h=.012):
  t=nz(np.cross(d,np.broadcast_to([.02,1.,.03],d.shape))); u=np.cross(d,t); return nz(np.cross(headP(nz(d+u*h),o)-headP(nz(d-u*h),o),headP(nz(d+t*h),o)-headP(nz(d-t*h),o)))*1.
_s=np.sign((headN(dirv(np.array([0.]),np.array([0.])))*dirv(np.array([0.]),np.array([0.]))).sum()); _hN=headN; headN=lambda d,o=0.: _hN(d,o)*_s
def off(c,X,Y,roll=0.):
  """从方向 c 出发，沿表面往右 X、往上 Y → 新方向"""
  c=np.asarray(c,float); r=nz(np.cross([0,1.,0],c)); u=np.cross(c,r); X,Y=X*np.cos(roll)-Y*np.sin(roll),X*np.sin(roll)+Y*np.cos(roll); t=np.hypot(X,Y)/RA; k=np.where(t>1e-6,np.sin(t)/np.maximum(t*RA,1e-9),1/RA); return nz(np.cos(t)[...,None]*c+(k*X)[...,None]*r+(k*Y)[...,None]*u)
def on(c,X,Y,h,o=0.,roll=0.): d=off(c,X,Y,roll); return headP(d,o)+headN(d,o)*np.asarray(h)[...,None],headN(d,o),d
SC=dirv(0,.12); SMAX,SPW=2.3,.74
def uvs(d):
  """脸皮贴图：以脸中间为圆心摊开，中间像素最密"""
  r=nz(np.cross([0,1.,0],SC)); u=np.cross(SC,r); t=np.arccos(np.clip(d@SC,-1,1)); a=np.arctan2(d@u,d@r); R=250*(np.minimum(t,SMAX)/SMAX)**SPW; return uvt('skin',256+R*np.cos(a),256-R*np.sin(a))
MO=[dict(c=dirv(0,-.170),w=.082,h=.040,sm=.024),dict(c=dirv(0,-.215),w=.092,h=.098,sm=.0)]   # 嘴：平时 / 张开
def mouth_ring(f,psi,o,R=None,b=0.):
  """嘴边的一圈：f 是嘴形的倍数；R、b：越往外越变成圆"""
  m=MO[o]; q=np.abs(np.cos(psi))**.9*np.sign(np.cos(psi)); X=m['w']*f*q; Y=m['h']*f*np.sin(psi)*(1-.18*(np.sin(psi)>0)*(1-o))+m['sm']*np.cos(psi)**2*min(1.,f)**1.
  if R is not None: X=X*(1-b)+R*np.cos(psi)*b; Y=Y*(1-b)+R*np.sin(psi)*b
  return off(m['c'],X,Y)
def mk_head(M_,seg=30,lod=0):
  psi=np.arange(seg)/seg*2*np.pi; P={}
  def rings(R,uv,part,cap=None):
    A=[]
    for o in(0,1): D=np.stack([mouth_ring(f,psi,o,RR,b) for f,h,RR,b in R]); A.append((headP(D,o*1.)+headN(D,o*1.)*np.array([h for _,h,_,_ in R])[:,None,None],headN(D,o*1.),D))
    p,n,D=A[0];
    if part==GL: n=np.gradient(p,axis=0); n=nz(np.cross(np.roll(p,-1,1)-np.roll(p,1,1),n)); n*=np.sign((n*nz(p.mean((0,1))-p)).sum(-1).mean())
    M_.add(p,n,uv(D),quad(len(R),seg,True),part,open_=A[1][0]-p)
  rs=[(1.0,-.010,None,0.),(1.07,.012,None,0.),(1.24,.015,None,0.),(1.44,.003,None,0.),(1.6,.0,.130,.45),(1.6,.0,.170,.80),(1.,.0,.215,1.),(1.,.0,.270,1.),(1.,.0,.335,1.),(1.,.0,.41,1.),(1.,.0,.50,1.),(1.,.0,.62,1.),(1.,.0,.78,1.),(1.,.0,.97,1.)]
  if lod: rs=[rs[i] for i in(0,2,5,7,9,11,13)]
  rings(rs,uvs,SK); X,Y,w,h=TILE['mouth']; iv=[0.,.10,.30,.62,1.]; ir=[(1.0,-.010),(.95,-.040),(.84,-.078),(.52,-.100),(.02,-.106)]
  if lod: ir=[ir[0],ir[2],ir[4]]; iv=[0,.3,1.]
  rings([(a,b,None,0.) for a,b in ir],lambda D: np.stack([uvt('mouth',np.abs(psi/np.pi-1)*(w-6)+3,np.full(seg,v*(h-6)+3)) for v in iv]),GL)
  if not lod:   # 舌头：一小团，趴在嘴底
    ns,A=12,[]; a=np.arange(ns)/ns*2*np.pi
    for o in(0,1):
      m=MO[o]; rr=np.array([0,.45,.80,1.])[:,None]; X_=m['w']*.62*rr*np.cos(a); Y_=-m['h']*(.46-.12*(1-o))+m['h']*.50*rr*np.sin(a); H=-.034-.050*rr**2.4+0*a; p,n,_=on(m['c'],X_,Y_,H,o*1.); A.append((p,n))
    M_.add(A[0][0],A[0][1],np.stack([uvt('tong',80+76*r*np.cos(a),51-48*r*np.sin(a)) for r in(0,.45,.80,1.)]),quad(4,ns,True),GL,open_=A[1][0]-A[0][0])
  # 眼睛：眼珠 + 上下眼皮 + 睫毛线
  for g,(a,e) in zip((-1,1),EYE):
    c=dirv(a,e); ro=g*-.10; ns=10 if lod else 18; t=np.arange(ns)/ns*2*np.pi; rr=np.array([0,1.] if lod else [0,.40,.70,.89,1.])[:,None]; X_,Y_=EX*rr*np.cos(t),EY*rr*np.sin(t); H=.016*np.maximum(0,1-rr**2)**.62-.004*(rr>.95)+.004+0*t; q=[on(c,X_,Y_,H,o*1.,ro) for o in(0,1)]; p,n,_=q[0]
    n=nz(n+ (np.cos(t)*rr)[...,None]*.5*nz(np.cross([0,1.,0],c))+(np.sin(t)*rr)[...,None]*.5*np.array([0,1.,0])); M_.add(p,n,uvt('eye',80+75*rr*np.cos(t),100-94*rr*np.sin(t)),quad(len(rr),ns,True),GL,open_=q[1][0]-p)
    if lod: continue
    h=np.sin(np.linspace(-1,1,12)*np.pi/2); cv=np.sqrt(np.maximum(0,1-h*h)); wide=EX*1.14*h; top=1.13*EY*cv; bot=-1.10*EY*cv; cl=-.18*EY+.44*EY*(1-h*h)   # 闭上时是一道往上拱的弯
    dome=lambda x,y,ex: np.maximum(0,1-(x/(EX*1.20))**2-(y/(EY*1.20))**2)**.95*.028+ex-.002
    def lid(K,rim,ed,low,uvn):
      """一片眼皮：外沿 rim 不动，里沿从眼珠边（睁）移到那道弯（闭）"""
      R=[]
      for z in(0,1):
        xe,ye=(EX*.955*h,ed*EY*cv) if z==0 else (wide,cl+low); X_=np.stack([wide+(xe-wide)*k for k in K]); Y_=np.stack([rim+(ye-rim)*k for k in K]); H=np.array([-.004]+[1.]*(len(K)-1))[:,None]*(dome(X_,Y_,.0085+.0015*(low==0)) if z else .0045+0*X_); R.append((X_,Y_,H))
      p0,n0,d0=on(c,*R[0],0.,ro); p1=on(c,*R[1],0.,ro)[0]; p2=on(c,*R[0],1.,ro)[0]; dl=p1-p0; M_.add(p0,n0,uvn(d0),quad(len(K),len(h)),SK,shut=np.concatenate([dl,np.linalg.norm(dl,axis=-1,keepdims=True)*.06],-1),open_=p2-p0)
    lid((0,.36,.72,1.),top,.945,0.,uvs); lid((0,.33,.70,1.),bot,-.950,.005,uvs)
    # 睫毛线：睁眼时就是眼珠上沿一道粗边，闭眼时变成那道弯
    pr=[(0,1.),(1.,.0),(0,-1.),(-1.,.0)]; wd=.0100*(1-.70*np.abs(h)**3)+.0006; L=[]
    for z,o in((0,0.),(1,0.),(0,1.)):
      xx,yy=(EX*.955*h,.945*EY*cv) if z==0 else (wide*.97,cl-.002*np.abs(h)**6); hh=(.0085+0*xx) if z==0 else dome(xx,yy,.0195); L.append(np.stack([on(c,xx,yy+b*wd,hh+a_*wd*.8,o,ro)[0] for a_,b in pr+[(0,1.)]]))
    nn=on(c,EX*.955*h,.945*EY*cv,0*h,0.,ro)[1]; r_=nz(np.cross([0,1.,0],c)); u_=np.cross(c,r_); N_=np.stack([nz(nn*(a_+.35)+u_*b) for a_,b in pr+[(0,1.)]]); dl=L[1]-L[0]; M_.add(L[0],N_,np.stack([uvt('brow',np.full(len(h),8+k*13.),20+(h+1)*100) for k in range(5)]),quad(5,len(h)),GL,shut=np.concatenate([dl,0*dl[...,:1]],-1),open_=L[2]-L[0])   # 细线不往外鼓：各面法线不同，一鼓就撑成一大片
  # 眉毛：两撮毛茸茸的短眉；憋气时里头抬高，成「八」字
  for g in(-1,1):
    nk=5 if lod else 9; u=np.linspace(-1,1,nk); ns=4 if lod else 6; a=np.arange(ns)/ns*2*np.pi; wd=np.interp(u*g,[-1,-.6,.1,.7,1],[.007,.0135,.015,.011,.002])*(1+.05*np.cos(np.arange(nk)*np.pi)*(np.abs(u)<.95)); R=[]
    for o in(0,1): c=dirv(g*(.470-.03*o),BROW+.070*o); X_=.066*u; Y_=(.014-.026*u*u)*(1-.5*o)-g*u*(.030*o+.012); R.append(on(c,X_+np.cos(a)[:,None]*0,Y_+np.sin(a)[:,None]*wd,.014+np.cos(a)[:,None]*wd*.85,o*1.))
    p,n,_=R[0]; c=dirv(g*.470,BROW); r_=nz(np.cross([0,1.,0],c)); u_=np.cross(c,r_); N_=nz(np.cos(a)[:,None,None]*n+np.sin(a)[:,None,None]*u_); M_.add(p,N_,np.stack([uvt('brow',np.full(nk,6+k*60/ns),10+(u+1)*118) for k in range(ns)]),quad(ns,nk) if 0 else np.concatenate([quad(ns,nk),np.array([(((ns-1)*nk)+j,((ns-1)*nk)+j+1,j) for j in range(nk-1)]+[(((ns-1)*nk)+j+1,j+1,j) for j in range(nk-1)])]),BU,open_=R[1][0]-p)
  # 鼻头：下边略宽，两个鼻孔凹进去；憋气时鼓大、往上翘
  nu,nv=(9,6) if lod else (18,12); c=dirv(*NOSE); th=np.linspace(0,np.pi*.80,nv+1)[:,None]; a=np.arange(nu)/nu*2*np.pi; d=np.stack([np.sin(th)*np.cos(a),np.sin(th)*np.sin(a),np.cos(th)+0*a],-1); r_=nz(np.cross([0,1.,0],c)); u_=np.cross(c,r_)
  def nose(o):
    q=d*np.array([.092,.078,.082])*(1+.17*o); q[...,0]*=1-.16*q[...,1]/.083;
    for g in(-1,1): q=q-d*(.020*np.exp(-(((d[...,0]-g*.36)/.17)**2+((d[...,1]+.53)/.15)**2)))[...,None]*(1+.5*o)
    w=.16*o; y,z=q[...,1]*math.cos(w)+q[...,2]*math.sin(w),-q[...,1]*math.sin(w)+q[...,2]*math.cos(w); b=headP(off(c,np.array(0.),np.array(.012*o)),o*1.)-headN(off(c,np.array(0.),np.array(.0)),0.)*.012; return b+q[...,:1]*r_+y[...,None]*u_+z[...,None]*c
  p0,p1=nose(0),nose(1); N_=nz(d[...,:1]/.098*r_+d[...,1:2]/.083*u_+d[...,2:]/.088*c); M_.add(p0,N_,uvt('nose',128+128/1.08*d[...,0],128-128/1.08*d[...,1]),quad(nv+1,nu,True),BU+4,open_=p1-p0)
HL=lambda a: np.interp(np.abs(a),[0,.35,.62,.85,1.02,1.20,1.6,3.2],[.985,.955,.87,.64,.28,-.10,-.26,-.10])
def mk_hair(M_,n=285,seg=5,lod=0,sd=3):
  """一撮一撮的花粉绒毛当头发：根朝外长、梢往后倒；靠脸的一圈最长，像小狮子的鬃毛；头顶的短而伏，好站人"""
  r=np.random.default_rng(sd); i=np.arange(n); y=1-(i+.5)/n*2; t=i*2.39996; d=np.stack([np.sqrt(1-y*y)*np.cos(t),y,np.sqrt(1-y*y)*np.sin(t)],-1); a,e=np.arctan2(d[:,0],d[:,2]),np.arcsin(y); d=d[e>HL(a)]; a,e=np.arctan2(d[:,0],d[:,2]),np.arcsin(d[:,1]); P,Nn=headP(d),headN(d); fc=dirv(0,.10)
  T=np.array([0,.38,.76]) if not lod else np.array([0,.55]); W=np.array([.86,1.0,.56]) if not lod else np.array([.95,1.]); nt=len(T); th=np.arange(seg)/seg*2*np.pi
  for k in range(len(d)):
    ed=math.exp(-((HL(a[k])-e[k])/.17)**2)*(abs(a[k])<1.5); top=float(ss(1.0,1.40,e[k])); n0=Nn[k]; fl=d[k]-fc*.95+np.array([0,.10,-.12]); fl=nz(fl-n0*(fl@n0)); sw=r.uniform(-.55,.55); fl=nz(fl*math.cos(sw)+np.cross(n0,fl)*math.sin(sw))
    ln=(.112+(.030+.026*ss(.35,.9,abs(a[k])))*ed-.056*top)*r.uniform(.82,1.22)*(1.25 if lod else 1); w=(.0365+.002*ed+.008*top)*r.uniform(.88,1.14)*(1.3 if lod else 1); a0=nz(n0*(1-.50*top)+fl*(.42+.25*top)); cv=lambda q: P[k]-n0*.018+a0*ln*q+(fl*.40-n0*.10)*ln*q*q*(1+.4*r.random()*0)
    g=lambda q: nz(a0+(fl*.40-n0*.10)*2*q); s1=nz(np.cross(a0,[.3,.2,.9])); p=[];m_=[]
    for q,v,b in zip(T,W,(-.10,.15,.70)): ax=g(q); u1=nz(s1-ax*(s1@ax)); u2=np.cross(ax,u1); ra=np.cos(th)[:,None]*u1+np.sin(th)[:,None]*u2; p.append(cv(q)+ra*w*v); m_.append(nz(ra+ax*b))
    p=np.concatenate(p+[cv(1.0)[None]]); m_=np.concatenate(m_+[g(1.)[None]]); m=len(p)-1; f=[*map(tuple,quad(nt,seg,True))]+[((nt-1)*seg+j,(nt-1)*seg+(j+1)%seg,m) for j in range(seg)]
    uo=r.uniform(0,1); lo=.10*(1-ed)+.06*r.random(); uu=np.concatenate([np.stack([np.abs(((th/(2*np.pi)+uo)%1)*2-1)*122+3,np.full(seg,(q*(1-lo))*240+8)],-1) for q in T]+[[[64.,(1-lo)*246]]]); M_.add(p,m_,uvt('bud',uu[:,0],uu[:,1]),np.array(f),BU)

def skin(seed=51):
  """脸皮：金黄的绒面。上面亮、下巴和发际线深；两腮一片红晕加三道斜的笔触；眼窝、鼻子底下、嘴边压暗"""
  _,_,W,H=TILE['skin']; x,y=np.meshgrid((np.arange(W*2)+.5)/2-256,256-(np.arange(H*2)+.5)/2); R=np.hypot(x,y); t=SMAX*(np.minimum(R,250)/250)**(1/SPW); a=np.arctan2(y,x); r_=nz(np.cross([0,1.,0],SC)); u_=np.cross(SC,r_); d=np.cos(t)[...,None]*SC+np.sin(t)[...,None]*(np.cos(a)[...,None]*r_+np.sin(a)[...,None]*u_)
  p=headP(d); n=headN(d); az,el=np.arctan2(d[...,0],d[...,2]),np.arcsin(np.clip(d[...,1],-1,1)); F=lambda c: np.linalg.norm(p-headP(np.asarray(c,float)),axis=-1); NN=lambda f,k,o=3: N(p[...,0]+p[...,2]*.7+3,p[...,1]+p[...,2]*.4+5,f,f,seed+k,o)
  v=.640+.12*n[...,1]-.135*ss(.04,-.22,p[...,1])-.07*ss(.60,1.15,np.abs(az))+.055*dab(NN(6.5,1),.05)+.045*dab(NN(14.,2,2),.05)+.04*NN(3.,3,2)
  v-=.30*ss(-.15,.03,el-HL(az))
  r=np.random.default_rng(seed); st=[np.zeros(v.shape,np.uint8),np.zeros(v.shape,np.uint8)]
  for i in range(2600):
    R0=r.uniform(4,215)*r.uniform(.5,1); a0=r.uniform(0,2*np.pi); q0=np.array([R0*np.cos(a0),R0*np.sin(a0)]); dr=np.array([np.cos(a0),np.sin(a0)-.35]); dr=dr/np.linalg.norm(dr); an=r.normal(0,.35); dr=np.array([dr[0]*np.cos(an)-dr[1]*np.sin(an),dr[0]*np.sin(an)+dr[1]*np.cos(an)]); q1=q0+dr*r.uniform(5,12); c0,c1=((np.array([256+z[0],256-z[1]])*2*16).round().astype(int) for z in(q0,q1)); cv2.line(st[i&1],tuple(map(int,c0)),tuple(map(int,c1)),int(r.uniform(110,255)),int(r.integers(2,5)),cv2.LINE_AA,4)
  st=[B(z.astype(np.float32)/255,1.1) for z in st]; v+=.100*st[0]-.062*st[1]
  for g,(ea,ee) in zip((-1,1),EYE):
    q=F(dirv(ea,ee)); up_=ss(-.01,.07,p[...,1]-headP(dirv(ea,ee))[1]); v-=.035*np.exp(-((q-.104)/.020)**2)*up_+.035*np.exp(-(q/.085)**2); v+=.060*np.exp(-((q-.118)/.024)**2)*(1-up_)
  q=F(dirv(*NOSE)); below=ss(.02,-.03,p[...,1]-headP(dirv(*NOSE))[1]); v-=.19*np.exp(-((q-.090)/.030)**2)*(.35+.65*below)
  m=MO[0]; mc=m['c']; r2=nz(np.cross([0,1.,0],mc)); u2=np.cross(mc,r2); tt=np.arccos(np.clip(d@mc,-1,1))*RA; aa=np.arctan2(d@u2,d@r2); mx,my=tt*np.cos(aa),tt*np.sin(aa); my=my-m['sm']*np.clip(mx/m['w'],-1.3,1.3)**2; e=np.hypot(mx/m['w'],my/m['h']); lip=np.exp(-((e-1.03)/.13)**2); v-=.30*lip; v+=.080*np.exp(-((e-1.30)/.12)**2); v-=.10*np.exp(-((e-1.62)/.22)**2)*(my<0)
  for g in(-1,1): c=headP(off(mc,np.array(g*.098),np.array(.020))); q=np.linalg.norm(p-c,axis=-1); v-=.13*np.exp(-(q/.016)**2)   # 嘴角小窝
  dots=ss(.26,.42,NN(44.,7,1)); v+=.070*dots-.030*ss(.26,.42,-NN(44.,7,1)); c=ramp(np.clip(v,0,1),GOLD)
  for g in(-1,1):
    k=dirv(g*.655,.03); q=off; w=headP(k); rr=nz(np.cross([0,1.,0],k)); uu=np.cross(k,rr); X_,Y_=(p-w)@rr,(p-w)@uu; bl=np.exp(-((X_/.088)**2+(Y_/.062)**2)**1.4); hat=0
    for j in(-1,0,1): hat=np.maximum(hat,np.exp(-(((X_-j*.030)-(Y_*.45))/.0070)**2)*ss(.036,.022,np.abs(Y_+.004*j)))
    c=c*(1-.74*bl[...,None])+.74*bl[...,None]*np.array([.93,.215,.085]); c=c*(1-.55*hat[...,None])+.55*hat[...,None]*np.array([.80,.115,.055])
  h=.0008*dots+.0012*NN(26.,8,2)-.0030*lip+.0022*(st[0]-st[1]); return half(c.astype(np.float32)),half(nrm(h.astype(np.float32),2*250/1.4,1.))

@njit(parallel=True,fastmath=True,cache=True)
def _occ(P,Nn,T,D,far):
  """每个顶点往外打一把射线，看多少被挡住（地面算挡一半）"""
  r=np.ones(len(P),np.float32); m=len(T); K=len(D)
  for i in prange(len(P)):
    n=Nn[i]; s=0.;w=0.; ax=1. if abs(n[0])<.8 else 0.; t0=ax-n[0]*(n[0]*ax+n[1]*(1-ax)); t1=(1-ax)-n[1]*(n[0]*ax+n[1]*(1-ax)); t2=-n[2]*(n[0]*ax+n[1]*(1-ax)); l=math.sqrt(t0*t0+t1*t1+t2*t2); t0/=l;t1/=l;t2/=l; b0=n[1]*t2-n[2]*t1;b1=n[2]*t0-n[0]*t2;b2=n[0]*t1-n[1]*t0
    for k in range(K):
      dx=D[k,0]*t0+D[k,1]*b0+D[k,2]*n[0];dy=D[k,0]*t1+D[k,1]*b1+D[k,2]*n[1];dz=D[k,0]*t2+D[k,1]*b2+D[k,2]*n[2]; ox=P[i,0]+n[0]*.006+dx*.004;oy=P[i,1]+n[1]*.006+dy*.004;oz=P[i,2]+n[2]*.006+dz*.004; best=far
      for q in range(m):
        e=T[q]; px=dy*e[8]-dz*e[7];py=dz*e[6]-dx*e[8];pz=dx*e[7]-dy*e[6]; det=e[3]*px+e[4]*py+e[5]*pz
        if abs(det)<1e-12: continue
        iv=1/det; tx=ox-e[0];ty=oy-e[1];tz=oz-e[2]; u=(tx*px+ty*py+tz*pz)*iv
        if u<0 or u>1: continue
        qx=ty*e[5]-tz*e[4];qy=tz*e[3]-tx*e[5];qz=tx*e[4]-ty*e[3]; v=(dx*qx+dy*qy+dz*qz)*iv
        if v<0 or u+v>1: continue
        t=(e[6]*qx+e[7]*qy+e[8]*qz)*iv
        if t>1e-4 and t<best: best=t
      o=1-best/far if best<far else 0.
      if dy<-1e-3: g=(-.42-oy)/dy; o=max(o,.55*(1-g/far) if g<far and g>0 else 0.)
      s+=o; w+=1.
    r[i]=1-s/w
  return r
def bake(parts,blk):
  """遮蔽：所有零件摆在一起算（平时的样子）"""
  T=np.concatenate([np.concatenate([b['p'][b['i'][:,0]],b['p'][b['i'][:,1]]-b['p'][b['i'][:,0]],b['p'][b['i'][:,2]]-b['p'][b['i'][:,0]]],1) for b in blk]).astype(np.float64); k=np.arange(52)+.5; z=np.sqrt(1-k/52); a=k*2.39996; D=np.stack([np.sqrt(k/52)*np.cos(a),np.sqrt(k/52)*np.sin(a),z],-1)
  for b in parts: b['c'][:,0]=_occ(b['p'].astype(np.float64),b['n'].astype(np.float64),T,D,.85)
def part(f):
  M_=Part(); f(M_); p,n,u,c,i,a,o=M_.cat(); return dict(p=p,n=n,u=u,c=c,i=i,a=a,o=o)
def bloom(M_,nu=10,nv=11,lod=0):
  for sp in LOW+UP: t,a,s,k,m,tw,ru,sw=sp; petal_mesh(M_,Petal(PET[t],a,s,k,m,tw,ru,sw),nu,nv,PF,bead=not lod)
  for sp in COLLAR: t,a,s,k,m,tw,ru,sw=sp; petal_mesh(M_,Petal(PET[t],a,s,k,m,tw,ru,sw,.6),2 if lod else 5,3 if lod else 5,PC,.015,bead=not lod)
  if not lod:
    for a,s in SEPAL: petal_mesh(M_,Petal(SEP,a,s,[(0,2.),(1,2.)],1,pleat=0.),3,5,LF,.012,bead=False)
  mk_hair(M_,130 if lod else 285,3 if lod else 5,lod)
  # 花托
  a=np.arange(10)/10*2*np.pi; Y=np.array([-.36,-.27,-.19,-.13]); R=np.array([.115,.120,.170,.260]); M_.add(np.stack([np.stack([r*np.cos(a),y+0*a,r*np.sin(a)],-1) for y,r in zip(Y,R)]),np.stack([nz(np.stack([np.cos(a),-.5*k+0*a,np.sin(a)],-1)) for k in(0,.4,1.2,1.6)]),np.stack([uvt('sep',44+30*np.cos(a),np.full(10,60+k*30)) for k in range(4)]),quad(4,10,True),LF)
def ground(M_,nu=7,nv=10,lod=0):
  for sp in GROUND: t,a,s,k,m,tw,ru,sw=sp; petal_mesh(M_,Petal(LEAF[t],a,s,k,m,tw,ru,sw,.8),nu,nv,LF,.013,bead=not lod)
  a=np.arange(9)/9*2*np.pi; Y=np.array([-.45,-.38,-.30,-.24]); R=np.array([.215,.165,.130,.125]); M_.add(np.stack([np.stack([r*np.cos(a),y+0*a,r*np.sin(a)],-1) for y,r in zip(Y,R)]),np.stack([nz(np.stack([np.cos(a),.2+0*a,np.sin(a)],-1))]*4),np.stack([uvt('sep',44+30*np.cos(a),np.full(9,40+k*34)) for k in range(4)]),quad(4,9,True),LF)
def write(f,R):
  """和别的模型包同一种写法，多两段：a 闭眼位移（i16×4，单位 0.25/32767）、o 张嘴位移（同）"""
  H={};out=[];z=0
  for k,m in R.items():
    d=[m['p'].astype('<f4'),np.c_[np.round(m['n']*127),np.zeros(len(m['p']))].astype('i1'),np.round(np.clip(m['u'],0,1)*65535).astype('<u2'),np.round(np.clip(m['c'],0,1)*255).astype('u1')]; mo=k=='face'
    if mo: q=lambda v: np.round(np.clip(v/.25,-1,1)*32767).astype('<i2'); d+=[q(m['a']),q(np.c_[m['o'],np.zeros(len(m['p']))])]
    d+=[m['i'].astype('<u2')]; b=b''.join(x.tobytes() for x in d); b+=b'\0'*(-len(b)%4); H[k]=[z,len(m['p']),int(m['i'].size),int(mo)]; out.append(b); z+=len(b)
  h=json.dumps(H).encode(); h+=b' '*(-len(h)%4); open(f,'wb').write(struct.pack('<I',len(h))+h+b''.join(out))

def paint():
  C=np.zeros((AT[1],AT[0],3),np.float32)+.2; Q=np.zeros((AT[1],AT[0],3),np.float32)+np.array([0,0,1.],np.float32)
  def put(n,c,nr,m=None):
    X,Y,w,h=TILE[n]
    if m is not None:   # 外形以外用最近的颜色填满，缩小时不渗边
      from scipy.ndimage import distance_transform_edt as edt; ix=edt(m<.5,return_distances=False,return_indices=True); c=c[ix[0],ix[1]]
    C[Y:Y+h,X:X+w]=c
    if nr is not None: Q[Y:Y+h,X:X+w]=nr
  for i,(n,k) in enumerate((('A',dict(frk=30)),('B',dict(frk=24,flame=1.15)),('C',dict(frk=34,flame=.85)),('D',dict(frk=22,flame=1.05)),('E',dict(frk=9,deep=.10)),('F',dict(frk=8,deep=.10)))):
    v,s,nr,m=petal(PET[n],100+i*7,**k); put(n,np.stack([np.clip(v+s*.25,0,1),v,np.clip(v-s*.25,0,1)],-1),nr,m)
  for n,sd,nn in(('G',61,8),('H',67,7)):   # 大叶横着放：转 90 度
    X,Y,w,h=TILE[n]; c,nr,m=leaf(LEAF[n],sd,h,w,nn); nr=np.stack([nr[...,1],nr[...,0],nr[...,2]],-1).transpose(1,0,2); put(n,c.transpose(1,0,2),nr,m.T)
  for n,f in(('bud',bud),('brow',brow),('nose',nose),('eye',eye),('mouth',mouth),('tong',tongue)): put(n,*f(*TILE[n][2:]))
  c,nr=sepal(*TILE['sep'][2:]); put('sep',c,nr); put('skin',*skin()); a=np.clip(C,0,1); c=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055); I=(c*255+.5).astype(np.uint8)
  Q=cv2.resize(Q,(AT[0]//2,AT[1]//2),interpolation=cv2.INTER_AREA); Q/=np.linalg.norm(Q,axis=-1,keepdims=True); Image.fromarray(I).save(SITE+'/flower4.webp',quality=90,method=5); Image.fromarray(((Q*.5+.5)*255+.5).astype(np.uint8)).save(SITE+'/flower4n.webp',quality=86,method=5); Image.fromarray(I).save(WK+'/flower4.png'); Image.fromarray(((Q*.5+.5)*255+.5).astype(np.uint8)).save(WK+'/flower4n.png')
def overlap():
  """查哪片瓣从上面那层里穿出来：按 (x, z) 比高度，下层不许比上层高"""
  P=[('下%d'%i,PET[q[0]],q) for i,q in enumerate(LOW)]+[('上%d'%i,PET[q[0]],q) for i,q in enumerate(UP)]+[('领%d'%i,PET[q[0]],q) for i,q in enumerate(COLLAR)]; Z=[]; K=220
  for n,o,(t,a,sp,k,m,tw,ru,sw) in P:
    e=Petal(o,a,sp,k,m,tw,ru,sw,.6 if n[0]=='领' else 1.); U,V=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,90)); q=coons(o,U,V); p=e.at(q[...,0],q[...,1]).reshape(-1,3); h=np.full((560,560),-9.,np.float32); ix=((p[:,[0,2]]+1.25)*K).astype(int); np.maximum.at(h,(ix[:,1],ix[:,0]),p[:,1]); h=cv2.dilate(h,np.ones((5,5),np.uint8)); Z.append(h)
  r=np.hypot(*np.meshgrid((np.arange(560)+.5)/K-1.25,(np.arange(560)+.5)/K-1.25)); lay=lambda n: '下上领'.index(n[0])
  for i in range(len(P)):
    for j in range(len(P)):
      if lay(P[i][0])<lay(P[j][0]):
        d=np.where((Z[i]>-5)&(Z[j]>-5)&(r>.44),Z[i]-Z[j],-9); mx=d.max()
        if mx>.012: y,x=np.unravel_index(d.argmax(),d.shape); print('  %s（%d°）穿到 %s（%d°）上面：高出 %.3f，%d 处，在 x %.2f z %.2f'%(P[i][0],P[i][2][1],P[j][0],P[j][2][1],mx,(d>.012).sum(),(x+.5)/K-1.25,(y+.5)/K-1.25))
def build():
  t=time.time(); R=dict(bloom=part(bloom),face=part(mk_head),base=part(ground)); far=part(lambda m: (bloom(m,4,6,1),mk_head(m,14,1),ground(m,4,6,1))); bake(R.values(),R.values()); bake([far],R.values()); R['far']=far
  write(SITE+'/flower4.wasm',R)
  for k,m in R.items(): print(k,len(m['i']),'面',len(m['p']),'点',m['p'].min(0).round(2),m['p'].max(0).round(2),'遮蔽 %.2f'%m['c'][:,0].mean())
  print('%.0f 秒'%(time.time()-t),{f:os.path.getsize(SITE+'/'+f)//1024 for f in('flower4.wasm','flower4.webp','flower4n.webp') if os.path.exists(SITE+'/'+f)},'KB')
if __name__=='__main__':
  if sys.argv[1:]==['check']: overlap(); sys.exit()
  if 'geo' not in sys.argv[1:]: t=time.time(); paint(); print('画图 %.0f 秒'%(time.time()-t))
  if 'tex' not in sys.argv[1:]: build()
