"""第五章道具的建模小工具：倒角方块、木条、竹竿、车削、曲面片……每个顶点带颜色、遮蔽、材质编号；贴图坐标是米，纹路顺着长度方向。
材质编号（src/level/ch5_kit.ts 里画）：0 上色 1 木头 2 树皮 3 石头 4 竹子 5 朱漆 6 茅草 7 铜 8 纸 9 毛 10 鼓皮 11 镜子 12 布 13 青苔 14 叶子 15 白瓷"""
import numpy as np, json, struct, ctypes, subprocess, os
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
PLAIN,WOOD,BARK,STONE,BAMB,LACQ,THATCH,BRASS,PAPER,FUR,SKIN,MIRROR,CLOTH,MOSS,LEAF,CHINA=range(16)
def hx(c): return np.array([int(c[i:i+2],16) for i in(1,3,5)],float)/255 if isinstance(c,str) else np.asarray(c,float)
def rot(y=0,x=0,z=0):
  cy,sy,cx,sx,cz,sz=np.cos(y),np.sin(y),np.cos(x),np.sin(x),np.cos(z),np.sin(z); return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
class K:
  def __init__(s,seed=1): s.p=[];s.n=[];s.u=[];s.c=[];s.m=[];s.i=[];s.k=0;s.r=np.random.default_rng(abs(int(seed)))
  def raw(s,p,n,u,i,col,mat,glow=0.,var=None,wind=0.):
    p=np.asarray(p,float); m=len(p); col=hx(col); s.p.append(p); s.n.append(np.broadcast_to(np.asarray(n,float),(m,3)).copy()); s.u.append(np.asarray(u,float)); c=np.ones((m,4)); c[:,:3]=col; s.c.append(c); v=s.r.random() if var is None else var; q=np.empty((m,4)); q[:,0]=mat/255.; q[:,1]=glow; q[:,2]=v; q[:,3]=wind; s.m.append(q); s.i.append(np.asarray(i).reshape(-1,3)+s.k); s.k+=m; return s
  def box(s,c,size,mat,col,R=None,bev=.012,glow=0.,grain=None,wob=0.,wind=0.):
    """倒角方块：24 个点，棱上的法线自然过渡"""
    h=np.asarray(size,float)/2; b=min(bev,h.min()*.45); g=int(np.argmax(size)) if grain is None else grain; o=[q for q in(0,1,2) if q!=g]; P=[];N=[];U=[];idx={}
    for sx in(-1,1):
      for sy in(-1,1):
        for sz in(-1,1):
          S=np.array([sx,sy,sz])
          for a in range(3): q=S*(h-b); q[a]=S[a]*h[a]; n=np.zeros(3); n[a]=S[a]; idx[(sx,sy,sz,a)]=len(P); P.append(q); N.append(n); w=o[0] if a!=o[0] else o[1]; U.append([q[g],q[w]] if a!=g else [q[o[0]]*.3,q[o[1]]])
    I=[]
    def quad(a,b_,c_,d): I.extend([[a,b_,c_],[a,c_,d]])
    for a in range(3):
      u_,v_=[(1,2),(2,0),(0,1)][a]
      for sg in(-1,1):
        f=lambda q,w:(lambda S:idx[(S[0],S[1],S[2],a)])([sg if t==a else q if t==u_ else w for t in range(3)]); L=[f(-1,-1),f(1,-1),f(1,1),f(-1,1)]; quad(*(L if sg>0 else L[::-1]))
    for a in range(3):                       # 十二条棱
      u_,v_=[(1,2),(2,0),(0,1)][a]
      for q in(-1,1):
        for w in(-1,1): g_=lambda t,ax:(lambda S:idx[(S[0],S[1],S[2],ax)])([t if j==a else q if j==u_ else w for j in range(3)]); L=[g_(-1,u_),g_(1,u_),g_(1,v_),g_(-1,v_)]; quad(*(L if q*w<0 else L[::-1]))
    for sx in(-1,1):
      for sy in(-1,1):
        for sz in(-1,1): t=[idx[(sx,sy,sz,a)] for a in range(3)]; I.append(t if sx*sy*sz>0 else t[::-1])
    P=np.array(P); U=np.array(U); 
    if wob: P=P+s.r.normal(0,wob,3)*np.sign(P)
    U=U+s.r.random(2)*4; R=np.eye(3) if R is None else R; I=np.array(I); c0=hx(col)*s.r.uniform(.93,1.07); P=P@R.T+np.asarray(c,float); N=np.array(N)@R.T
    fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); fl=np.sum(fn*N[I[:,0]],1)<0; I[fl]=I[fl][:,::-1]; return s.raw(P,N,U,I,c0,mat,glow,wind=wind)
  def beam(s,a,b,w,h,mat,col,bev=.012,up=(0,1,0),**k):
    a,b=np.asarray(a,float),np.asarray(b,float); z=nz(b-a); x=nz(np.cross(np.asarray(up,float),z)) if abs(z@np.asarray(up,float))<.995 else np.array([1.,0,0]); y=np.cross(z,x); return s.box((a+b)/2,(w,h,np.linalg.norm(b-a)),mat,col,np.stack([x,y,z],1),bev,grain=2,**k)
  def tube(s,pts,rad,mat,col,sides=8,caps=(1,1),glow=0.,wind=None,flat=1.,ref=(.3,.1,1.),capcol=None,capmat=None):
    P=np.asarray(pts,float); m=len(P); R=np.broadcast_to(np.asarray(rad,float),(m,)); T=nz(np.gradient(P,axis=0)); s0=nz(np.cross(T[0],np.array(ref))); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); a=np.arange(sides+1)*6.2831853/sides; V=[];N=[];U=[]; o=s.r.random(2)*4; F=[]
    for k in range(m): s0=nz(s0-T[k]*(s0@T[k])); t0=np.cross(T[k],s0); d=np.cos(a)[:,None]*s0+np.sin(a)[:,None]*t0; d2=d*[1,flat,1]; V.append(P[k]+d2*R[k]); N.append(nz(d*[1,1/flat,1])); U.append(np.stack([np.full(sides+1,L[k]),a/6.2831853*6.28*max(R.mean(),.02)],1)+o); F.append((s0,t0))
    I=[[k*(sides+1)+j,k*(sides+1)+j+1,(k+1)*(sides+1)+j] for k in range(m-1) for j in range(sides)]+[[k*(sides+1)+j+1,(k+1)*(sides+1)+j+1,(k+1)*(sides+1)+j] for k in range(m-1) for j in range(sides)]; V=np.concatenate(V); N=np.concatenate(N); I=np.array(I); fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); fl=np.sum(fn*N[I[:,0]],1)<0; I[fl]=I[fl][:,::-1]; v=s.r.random(); s.raw(V,N,np.concatenate(U),I,hx(col)*s.r.uniform(.95,1.05),mat,glow,v); s.m[-1][:,3]=0 if wind is None else np.repeat(np.broadcast_to(wind,(m,)),sides+1)
    for e,on in((0,caps[0]),(m-1,caps[1])):
      if not on or R[e]<1e-3: continue
      n=T[e]*(-1 if e==0 else 1); q=V[e*(sides+1):(e+1)*(sides+1)-1]; I=[[0,j+1,(j+1)%sides+1] for j in range(sides)]; X=np.vstack([P[e]+n*R[e]*.06,q]); fn=np.cross(X[1]-X[0],X[2]-X[0]); I=np.array(I)[:,::-1] if fn@n<0 else I; s.raw(X,nz(np.vstack([n,nz(q-P[e])*.35+n])),np.vstack([[0,0],np.stack([np.cos(a[:-1])*R[e]*.4,np.sin(a[:-1])*R[e]],1)]),I,hx(capcol if capcol is not None else col)*1.12,mat if capmat is None else capmat,glow,v)
    return s
  def cyl(s,a,b,ra,rb,mat,col,sides=10,**k): return s.tube([a,b],[ra,rb],mat,col,sides,**k)
  def lathe(s,prof,mat,col,sides=20,at=(0,0,0),R=None,glow=0.,sharp=(),star=None,wind=0.):
    """prof：[(半径,高度)…]；star(角度)→半径倍数，用来做花瓣形的口"""
    pr=np.asarray(prof,float); R=np.eye(3) if R is None else R; a=np.arange(sides+1)*6.2831853/sides; o=s.r.random(2)*4; col=np.array([hx(c) for c in col]) if isinstance(col,(list,tuple)) and not isinstance(col[0],(int,float)) else np.tile(hx(col),(len(pr),1)); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]); v=s.r.random()
    st=[0]+sorted(sharp)+[len(pr)-1]; g0=np.diff(pr,axis=0); nn0=np.stack([g0[:,1],-g0[:,0]],1); md=(pr[1:]+pr[:-1])/2; fz=np.sum(nn0*(md-pr.mean(0))); fz=-1. if fz<-1e-9 or (abs(fz)<=1e-9 and np.ptp(pr[:,1])<1e-9 and pr[-1,0]>pr[0,0]) else 1.   # 轮廓写反了就翻过来；一张平盘默认朝上
    for q in range(len(st)-1):
      lo,hi=st[q],st[q+1]; pp=pr[lo:hi+1]; d=np.gradient(pp,axis=0) if len(pp)>1 else pp; nn=nz(np.stack([d[:,1],-d[:,0]],1))*fz; V=[];N=[];U=[];C=[]
      for k in range(len(pp)): f=np.ones_like(a) if star is None else 1+(star(a)-1)*np.clip((lo+k)/(len(pr)-1),0,1); V.append(np.stack([np.cos(a)*pp[k,0]*f,np.full_like(a,pp[k,1]),np.sin(a)*pp[k,0]*f],1)); N.append(np.stack([np.cos(a)*nn[k,0],np.full_like(a,nn[k,1]),np.sin(a)*nn[k,0]],1)); U.append(np.stack([a*max(pp[:,0].mean(),.03),np.full_like(a,L[lo+k])],1)+o); C.append(np.tile(col[lo+k],(sides+1,1)))
      I=[]; [I.extend([[k*(sides+1)+j,k*(sides+1)+j+1,(k+1)*(sides+1)+j],[k*(sides+1)+j+1,(k+1)*(sides+1)+j+1,(k+1)*(sides+1)+j]]) for k in range(len(pp)-1) for j in range(sides)]; V=np.concatenate(V); N=nz(np.concatenate(N)); I=np.array(I); fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); ok=np.linalg.norm(fn,axis=1)>1e-12; I=I[ok]; fn=fn[ok]
      fl=np.sum(fn*N[I].sum(1),1)<0; I[fl]=I[fl][:,::-1]
      s.raw(V@R.T+np.asarray(at,float),N@R.T,np.concatenate(U),I,[1,1,1],mat,glow,v,wind); s.c[-1][:,:3]=np.concatenate(C)
    return s
  def ball(s,c,r,mat,col,sides=14,R=None,**k):
    r=np.broadcast_to(np.asarray(r,float),(3,)); t=np.linspace(-np.pi/2,np.pi/2,max(5,sides//2+1)); K0=K(1); K0.lathe(np.stack([np.cos(t),np.sin(t)],1),mat,col,sides,**k); P=K0.p[0]*r; N=nz(K0.n[0]/r); R=np.eye(3) if R is None else R; s.raw(P@R.T+np.asarray(c,float),N@R.T,K0.u[0],K0.i[0],col,mat,k.get('glow',0.)); return s
  def sheet(s,f,nu,nv,mat,col,two=True,glow=0.,wind=None,size=(1,1)):
    """曲面片：f(u,v)→点（u,v 在 0..1）；two=True 时两面都有"""
    u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv)); P=np.array([f(a,b) for a,b in zip(u.ravel(),v.ravel())],float); G=P.reshape(nv,nu,3); n=nz(np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0))).reshape(-1,3); I=[]
    for j in range(nv-1):
      for i in range(nu-1): a=j*nu+i; I+=[[a,a+1,a+nu],[a+1,a+nu+1,a+nu]]
    I=np.array(I); fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); 
    if np.sum(fn*n[I[:,0]])<0: n=-n
    if not two and n[:,1].mean()<-.5: n=-n; I=I[:,::-1]     # 单面的平片默认朝上
    U=np.stack([u.ravel()*size[0],v.ravel()*size[1]],1); w=np.zeros(len(P)) if wind is None else np.array([wind(a,b) for a,b in zip(u.ravel(),v.ravel())]); va=s.r.random(); s.raw(P,n,U,I,col,mat,glow,va); s.m[-1][:,3]=w
    if two: s.raw(P-n*.004,-n,U,I[:,::-1],col,mat,glow,va); s.m[-1][:,3]=w
    return s
  def poly(s,P,n,mat,col,glow=0.):
    """平面多边形（扇形铺），给贴花用"""
    P=np.asarray(P,float); c=P.mean(0); X=np.vstack([c,P]); m=len(P); I=np.array([[0,j+1,(j+1)%m+1] for j in range(m)]); fn=np.cross(X[1]-X[0],X[2]-X[0]); I=I[:,::-1] if fn@np.asarray(n,float)<0 else I; return s.raw(X,n,X[:,:2]*0+np.stack([X@nz(np.cross(n,[.3,1,.2])),X@nz(np.cross(n,[1,.1,.3]))],1),I,col,mat,glow)
  def put(s,o,at=(0,0,0),R=None,sc=1.):
    R=np.eye(3) if R is None else R
    for p,n,u,c,m,i in zip(o.p,o.n,o.u,o.c,o.m,o.i): s.p.append(p*sc@R.T+np.asarray(at,float)); s.n.append(n@R.T); s.u.append(u*sc); s.c.append(c.copy()); s.m.append(m.copy())
    for i in o.i: s.i.append(i+s.k)
    s.k+=o.k; return s
  def out(s): n=np.concatenate(s.n); n[np.linalg.norm(n,axis=1)<1e-6]=[0,1,0]; return dict(p=np.concatenate(s.p),n=nz(n),u=np.concatenate(s.u),c=np.concatenate(s.c),m=np.concatenate(s.m),i=np.concatenate(s.i))
_ao=None
def ao(M,ground=0.,cell=.04,dist=.9,floor=.30):
  """遮蔽：把模型装进体素，每个顶点往外打 28 条线"""
  global _ao
  if _ao is None:
    d='/tmp/ao5'; os.makedirs(d,exist_ok=True); open(d+'/a.c','w').write(r'''
#include <math.h>
#include <string.h>
void ao(const float*p,const float*n,int nv,const int*f,int nf,unsigned char*g,int X,int Y,int Z,const float*o,float c,float D,float gy,float*out){
 for(int t=0;t<nf;t++){const float*a=p+3*f[3*t],*b=p+3*f[3*t+1],*d=p+3*f[3*t+2];float e1=0,e2=0;for(int k=0;k<3;k++){e1+=(b[k]-a[k])*(b[k]-a[k]);e2+=(d[k]-a[k])*(d[k]-a[k]);}int m=(int)(sqrtf(e1>e2?e1:e2)/c*1.6f)+1;for(int i=0;i<=m;i++)for(int j=0;j<=m-i;j++){float u=(float)i/m,v=(float)j/m;int q[3];for(int k=0;k<3;k++)q[k]=(int)((a[k]+(b[k]-a[k])*u+(d[k]-a[k])*v-o[k])/c);if(q[0]>=0&&q[1]>=0&&q[2]>=0&&q[0]<X&&q[1]<Y&&q[2]<Z)g[(q[0]*Y+q[1])*Z+q[2]]=1;}}
 #pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<nv;i++){const float*P=p+3*i,*N=n+3*i;float s=0,w=0;for(int k=0;k<28;k++){float z=1-(2*k+1)/28.f,r=sqrtf(1-z*z),a=k*2.399963f+i*.7f;float d[3]={r*cosf(a),z,r*sinf(a)};float t=d[0]*N[0]+d[1]*N[1]+d[2]*N[2];if(t<0){t=-t;d[0]=-d[0];d[1]=-d[1];d[2]=-d[2];}t+=.05f;w+=t;float h=0;for(float q=c*1.9f;q<D;q+=c*.8f){float x=P[0]+N[0]*c*.9f+d[0]*q,y=P[1]+N[1]*c*.9f+d[1]*q,zz=P[2]+N[2]*c*.9f+d[2]*q;if(y<gy){h=1-.6f*q/D;break;}int X0=(int)((x-o[0])/c),Y0=(int)((y-o[1])/c),Z0=(int)((zz-o[2])/c);if(X0<0||Y0<0||Z0<0||X0>=X||Y0>=Y||Z0>=Z)continue;if(g[(X0*Y+Y0)*Z+Z0]){h=1-.7f*q/D;break;}}s+=t*(1-h);}out[i]=s/w;}}
'''); subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-o',d+'/a.so',d+'/a.c','-lm']); _ao=ctypes.CDLL(d+'/a.so').ao
  p=M['p'].astype(np.float32); n=M['n'].astype(np.float32); f=M['i'].astype(np.int32); o=(p.min(0)-cell*2).astype(np.float32); S=np.ceil((np.ptp(p,axis=0)+cell*4)/cell).astype(int)+1; g=np.zeros(int(np.prod(S)),np.uint8); a=np.zeros(len(p),np.float32); C=lambda x:x.ctypes.data_as(ctypes.c_void_p); p=np.ascontiguousarray(p); n=np.ascontiguousarray(n); f=np.ascontiguousarray(f)
  _ao(C(p),C(n),len(p),C(f),len(f),C(g),int(S[0]),int(S[1]),int(S[2]),C(o),ctypes.c_float(cell),ctypes.c_float(dist),ctypes.c_float(-1e9 if ground is None else ground),C(a)); M['c'][:,3]=np.clip(floor+(1-floor)*np.clip(a*1.12,0,1),0,1); return M
def save(path,ML):
  hd={};bl=[];off=0
  for k,m in ML.items():
    nv=len(m['p']); assert nv<65536,(k,nv); p=m['p'].astype('<f4').tobytes(); n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((nv,1))],1).astype('i1').tobytes(); u=np.clip(np.round(((m['u']+8)%32)/32*65535),0,65535).astype('<u2').tobytes(); c=np.clip(np.round(m['c']*255),0,255).astype('u1').tobytes(); q=np.clip(np.round(m['m']*255),0,255).astype('u1').tobytes(); i=m['i'].astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4); b=p+n+u+c+q+i; hd[k]=[off,nv,m['i'].size]; bl.append(b); off+=len(b)
  j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(path,'wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print(path,off//1024,'KB',{k:(v[2]//3) for k,v in hd.items()})
