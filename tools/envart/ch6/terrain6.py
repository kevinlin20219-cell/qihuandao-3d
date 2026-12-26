"""第六章地形：走得到的地方和碰撞一样高，外面是风雕过的雪坡、岩壁、云桥两边的深谷、水源池的凹地。
输出 $OUT/terrain.npz：H(x,z) 采样函数用的高度网格、减过面的网格、以及近处的法线图。"""
import numpy as np, cv2, os, sys
from scipy.ndimage import gaussian_filter, map_coordinates
from lay6 import *; from kit import ss, bl_reset, bl_from, mod, bl_eval, nz
OUT=os.environ.get('OUT','/home/claude/w6')
X0,X1,Z0,Z1,ST=-96.,76.,-152.,84.,.25
xs=np.arange(X0,X1+1e-6,ST); zs=np.arange(Z0,Z1+1e-6,ST); X,Z=np.meshgrid(xs,zs)   # [z,x]
def fbm(sc,seed,oct=5,gain=.5,ridge=False,warp=0.,ax=1.,az=1.):
  """用很多张随机格子插值出来的分形噪声（世界坐标，sc=最大起伏的尺寸，米）"""
  r=np.random.default_rng(seed); A=X*ax; B=Z*az
  if warp: q=fbm(sc*1.3,seed+50,3); w=fbm(sc*1.3,seed+51,3); A=A+q*warp; B=B+w*warp
  v=np.zeros_like(X); a=1.; t=0
  for o in range(oct):
    s=sc/2**o; n=64; G=r.normal(size=(n,n)); G=gaussian_filter(G,.8,mode='wrap'); G/=G.std(); u=map_coordinates(G,[(B/s+r.random()*n)%n,(A/s+r.random()*n)%n],order=1 if s<1 else 3,mode='grid-wrap')
    if ridge: u=1-np.abs(u)*1.25
    v+=u*a; t+=a; a*=gain
  return v/t
rect=lambda r:np.hypot(np.maximum(np.maximum(r[0]-X,X-r[1]),0),np.maximum(np.maximum(r[2]-Z,Z-r[3]),0))
# ---- 离路多远、路有多高 ----
D=[];Y=[]
for k,r in RECTS.items():
  if k=='bridge': continue
  D.append(rect(r)); Y.append(floorY(np.clip(X,r[0]+.01,r[1]-.01),np.clip(Z,r[2]+.01,r[3]-.01)))
from scipy.spatial import cKDTree
R=np.concatenate(ROAD); dd,ii=cKDTree(R[:,[0,2]]).query(np.stack([X.ravel(),Z.ravel()],1),workers=2); dr=dd.reshape(X.shape); yr=gaussian_filter(R[ii,1].reshape(X.shape),2.); wr=SLED_W/2+.15; D.append(np.maximum(0,dr-wr)); Y.append(yr)
D=np.array(D); Y=np.array(Y); d=D.min(0); W=1/(D**2.6+.02); W=np.where(D<=1e-6,1e9,W); yb=(W*Y).sum(0)/W.sum(0); yb=np.where(d<=1e-6,Y[D.argmin(0),np.arange(X.shape[0])[:,None],np.arange(X.shape[1])[None]],yb)
# ---- 外面的雪坡 ----
n1=fbm(26,1,5); n2=fbm(9,2,4); n3=fbm(3.2,3,3); rg=fbm(34,4,5,.48,True,7.); wind=fbm(5.5,5,3,.5,False,1.2,1.,2.7)
sw_=np.clip(1.45+1.15*fbm(5.5,61,2)+.45*fbm(2.1,62,2),.62,3.4); dw=np.maximum(0,d/sw_); berm=ss(0,.95,dw)*(.42+.20*n2+.10*n3)*np.clip(.80+.75*fbm(6.5,63,2),.22,1.35)*(1-.55*ss(1.6,3.4,dw)); road=ss(.6,2.2,D[-1])         # 路边一道圆圆的雪棱
rise=np.maximum(0,dw-3.1); hill=9.5*(1-np.exp(-rise*.052))*(1+.38*n1)+ss(4,26,d)*(3.0*rg+1.1*n2)+ss(3,9,d)*.34*wind+ss(16,60,d)*7*np.maximum(rg,0)**1.5
H=yb+berm+hill
# 大石门两边的山肩：把云桥夹成一道山口
ax=np.abs(X-.5); sh=ss(12.6,18.5,ax)*ss(-49,-60,Z)*ss(-101,-84,Z)*ss(60,30,ax); wall_=ss(13.0,15.2,ax+n3*.5)*ss(-55.5,-59.5,Z+n2*.9)*ss(-84,-77,Z); lee=np.where(X>0,1.,.36); H=H+(sh*(6.2+3.4*n1+2.6*rg)+wall_*(1.7+.7*n2))*lee
# 台阶状的岩层：陡的地方削成一层层
def terrace(h,step,k,seed): q=h/step+.35*fbm(14,seed,3); f=np.floor(q); t=q-f; return h+(f+ss(.30,.78,t)-q)*step*k
gx,gz=np.gradient(gaussian_filter(H,3),ST)[::-1]; sl=np.hypot(gx,gz); cl=ss(.62,1.1,sl)*ss(2.6,5,d); H=H*(1-cl)+terrace(H,2.3,.62,9)*cl
# 云桥下面的深谷：谷口两边是碎裂的岩壁
ea=ss(7,30,X); e1=-25.3+.55*fbm(4.5,21,4)-ea*(5+4*fbm(26,25,3)); e2=-56.8+.6*fbm(4.5,22,4)-ea*(3+7*fbm(30,26,3)); inx=np.where(X>0,1.,ss(27,16,ax+n2*2.2)); g1=ss(0,3.3,e1-Z); g2=ss(0,3.3,Z-e2); go=np.minimum(g1,g2)*inx; near=np.minimum(e1-Z,Z-e2)
deep=-19+4*n2; fall=H*(1-go)+deep*go; st=terrace(fall,2.6,.9,23); H=np.where(go>0,st*(go*(1-go)*4).clip(0,1)+fall*(1-(go*(1-go)*4).clip(0,1)),H)+go*(1-go)*3.2*fbm(3.0,24,4)
# 南边：岛的边缘落进云海
ed=57.5+3.2*fbm(15,31,3)+1.6*n2; s=ss(0,7,Z-ed); H=H*(1-s)+(-17+3*n2)*s+s*(1-s)*2.6*fbm(3,32,4)
we=ss(40,58,X+4*n1)*.0; H=H-we
# 水源池：一汪碗，北边留一个山口看得见远山
pz=(Z+93.5)/11.0; px=X/13.2; rr=np.hypot(px,pz)+.05*n2; pool=ss(1.30,.93,rr)*ss(-82.15,-83.6,Z); H=H*(1-pool)+(Y2-1.9)*pool; rim=np.exp(-((rr-1.30)/.16)**2)*ss(-83,-85,Z); H=H+rim*(.35+.3*n3)
v=ss(44,22,np.abs(X))*ss(-101,-110,Z); H=H*(1-v)+(Y2+.6+1.1*n2+.35*n3+1.2*ss(-112,-150,Z)*np.maximum(rg,0))*v
# 走得到的地方：贴着碰撞面，只有一两厘米的起伏；踩出来的小路再低一点
TR=[[(0,50),(.2,44),(0,36),(1.2,30),(.4,22),(0,16),(0,11)],[(-.4,43.6),(-3.2,41.6)],[(1.2,30),(4.4,29.2),(9.6,25.6),(12.9,24.2),(13,21.6)],[(5,28),(5.6,25.4),(3.4,22.6)],[(.8,26),(-4.6,26.2),(-8.8,23.4)],[(2.2,0),(1.2,-3),(0,-6),(0,-20),(0,-25)],[(0,-6),(-6,-6.6),(-13.4,-6.6)],[(0,-9),(3,-11.8)],[(0,-6),(7,-5.6),(13.2,-6)],[(0,-57),(0,-68.6)],[(0,-66),(-4,-70.6),(-7.4,-71.6)],[(0,-66),(5,-70.2),(8.2,-72.4)],[(0,-68),(1.8,-73),(0,-76),(0,-81)],[(-13,-61),(-6,-62),(0,-63)]]
def poly(ps):
  b=np.full(X.shape,99.)
  for (a,c),(e,f) in zip(ps,ps[1:]): L=(e-a)**2+(f-c)**2; t=np.clip(((X-a)*(e-a)+(Z-c)*(f-c))/L,0,1); b=np.minimum(b,np.hypot(X-a-t*(e-a),Z-c-t*(f-c)))
  return b
dt=np.min([poly(p) for p in TR],0)+.22*n3+.12*fbm(.9,41,2); trail=ss(.95,.35,dt); walk=ss(.5,0,d); H=H+walk*(.018+.012*n3+.010*n2)-walk*trail*.036+walk*np.exp(-((dt-1.16)/.24)**2)*.040*(1-ss(.35,.0,np.min([rect(RECTS[k]) for k in('court','ramp1','ramp2','bridge')],0))*0)
court=ss(.02,.0,rect(RECTS['court'])); H=np.where(court>.5,Y1-.10,H); yard=rect(RECTS['yard'])
for q in STEPS: H=np.where((X>q[0]-.02)&(X<q[1]+.02)&(Z>q[2]-.02)&(Z<q[3]+.02),-.08,H)
# 大圆坑：雪地真的陷下去（模型在上面盖一层坑壁）
PIT=[(-13,34.5),(-10.7,31.5),(-8.3,28.5),(-5.75,26.05),(-4.,23.),(-2.,20.5),(0,18.)]
for a_,c_ in PIT: q_=np.hypot(X-a_,Z-c_)*(1+.05*n3); H=H-.42*ss(1.30,1.02,q_)*(H>-.12)
ex=ss(60,73,X+4*n2)+ss(-81,-93,X+4*n2)+ss(-137,-149,Z+3*n2); ex=np.clip(ex,0,1); H=H*(1-ex)+(-17+3*n3)*ex+ex*(1-ex)*3.*fbm(4,44,4)
# 云桥：桥头前后，地面藏到桥板底下
br=(np.abs(X)<2.75)&(Z>-57)&(Z<-25); H=np.where(br,np.minimum(H,Y2-.55),H)
rail=ss(.34,.16,np.abs(dr-.62))*ss(2.2,1.2,dr); H=H-.05*rail*ss(.4,0,D[-1])                       # 雪橇道上两道浅槽
# ---- 岩石露出来的地方 ----
gx,gz=np.gradient(gaussian_filter(H,1.2),ST)[::-1]; sl=np.hypot(gx,gz); rock=ss(1.12,1.62,sl+.30*n3+.16*fbm(1.3,42,3))*ss(.3,1.2,d+99*(go>0)); rock=np.maximum(rock,ss(.9,1.4,sl)*(go>.02)); ground=np.zeros_like(H)
for a_,c_ in PIT: rock=rock*ss(1.5,2.2,np.hypot(X-a_,Z-c_))
# ---- 网格：先建全分辨率，再在 Blender 里减面 ----
k=2; h=gaussian_filter(H,.6)[::k,::k]; h=np.where(d[::k,::k]<.7,H[::k,::k],h); Xk,Zk=X[::k,::k],Z[::k,::k]; a,b=h.shape; P=np.stack([Xk,h,Zk],-1).reshape(-1,3); i=np.arange(a*b).reshape(a,b); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
bpy=bl_reset(); o=bl_from(P,q); vg=o.vertex_groups.new(name='w'); wt=np.clip(ss(46,5,d[::k,::k])*.75+.25,0,1).ravel()
for lv in np.unique(np.round(wt,1)): vg.add(np.nonzero(np.round(wt,1)==lv)[0].tolist(),float(lv),'REPLACE')
mod(o,'DECIMATE',ratio=float(sys.argv[1]) if len(sys.argv)>1 else .26,vertex_group='w',vertex_group_factor=1.6); Q,_,F=bl_eval(o)
smp=lambda M,p:map_coordinates(M,[(p[:,2]-Z0)/ST,(p[:,0]-X0)/ST],order=1,mode='nearest')
fn=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]]); F=np.where((fn[:,1]<0)[:,None],F[:,::-1],F)
Hs=gaussian_filter(H,1.0); nx,nz_=-np.gradient(Hs,ST,axis=1),-np.gradient(Hs,ST,axis=0); N=nz(np.stack([smp(nx,Q),np.ones(len(Q)),smp(nz_,Q)],1))
# ---- 近处的法线图：雪波、脚窝、小路边 ----
BX,BZ=(-48.,28.),(-112.,56.); TW,TH=1024,2048; u=(np.arange(TW)+.5)/TW*(BX[1]-BX[0])+BX[0]; w=(np.arange(TH)+.5)/TH*(BZ[1]-BZ[0])+BZ[0]; UX,UZ=np.meshgrid(u,w); S=lambda M,o=1:map_coordinates(M,[(UZ-Z0)/ST,(UX-X0)/ST],order=o,mode='nearest')
base=S(gaussian_filter(H,1.),3); t=S(trail)*S(walk); r=np.random.default_rng(8); ph=UX*.75+UZ*.62+1.1*S(n2)+.55*S(n3); rip=(np.sin(ph*5.6+.8*S(n3))*.5+.5)**1.7*.030*(1-t)*np.clip(1.3*S(n1)+.9*S(n2)-.10,0,1.)*(1-S(rock)); lum=np.zeros((TH,TW),np.float32)
tt=np.argwhere(t>.45); 
for j in r.choice(len(tt),2600): cy,cx=tt[j]; a=r.uniform(0,180); cv2.ellipse(lum,(int(cx),int(cy)),(int(r.integers(1,3)),int(r.integers(2,4))),a,0,360,float(-r.uniform(.4,1)),-1)
lum=gaussian_filter(lum,.75)*.034; h2=base+rip+lum; sx=(BX[1]-BX[0])/TW; sz=(BZ[1]-BZ[0])/TH; gx=np.gradient(h2,sx,axis=1); gz=np.gradient(h2,sz,axis=0); bx=np.gradient(base,sx,axis=1); bz=np.gradient(base,sz,axis=0)
np.savez_compressed(OUT+'/terrain.npz',P=Q,N=N,F=F,rock=smp(rock,Q),trail=smp(trail*walk,Q),H=H.astype(np.float32),X0=X0,Z0=Z0,ST=ST,d=d.astype(np.float32),rockm=rock.astype(np.float32),dnx=(gx-bx).astype(np.float32),dnz=(gz-bz).astype(np.float32),tmap=t.astype(np.float32),rmap=S(rock).astype(np.float32),BX=BX,BZ=BZ,go=go.astype(np.float32))
print('地形三角面',len(F),'高度',H.min().round(1),H.max().round(1))
if '-p' in sys.argv or 1:
  l=np.clip((nx*-.55+.62+nz_*.25)/np.sqrt(nx**2+nz_**2+1),0,1); im=np.dstack([l*255]*3).astype(np.uint8); im[...,2]=(im[...,2]*(1-.35*rock)).astype(np.uint8); im[...,1]=(im[...,1]*(1-.15*trail*walk)).astype(np.uint8); im=im[::2,::2]
  cv2.imwrite(OUT+'/terr.jpg',im)
