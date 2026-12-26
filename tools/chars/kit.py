"""造型工具箱：形状 → 网格；长条（头发、带子、绳）→ 网格；自动骨骼权重。单位米，Y 向上，脸朝 +Z，T 字姿势。"""
import ctypes, numpy as np, json, os
from skimage.measure import marching_cubes
import fast_simplification as fs
HERE=os.path.dirname(os.path.abspath(__file__)); NP=96
if not os.path.exists('/home/claude/sdf.so'): os.system(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC {HERE}/sdf.c -o /home/claude/sdf.so -lm')
L=ctypes.CDLL('/home/claude/sdf.so')
class Op(ctypes.Structure): _fields_=[('type',ctypes.c_int),('comb',ctypes.c_int),('mir',ctypes.c_int),('n',ctypes.c_int),('k',ctypes.c_float),('T',ctypes.c_float*12),('a',ctypes.c_float*NP)]
fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); ip=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_int))
V=lambda *a:np.array(a,float)
def rot(ax,deg):
    a=np.radians(deg); c,s=np.cos(a),np.sin(a); return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
def euler(rx=0,ry=0,rz=0): return rot('y',ry)@rot('x',rx)@rot('z',rz)
def look(y,z=(0,0,1)):
    "以 y 为竖轴、z 大致朝向的旋转"
    y=np.array(y,float); y/=np.linalg.norm(y); z=np.array(z,float); x=np.cross(y,z); x/=np.linalg.norm(x)+1e-12; return np.stack([x,y,np.cross(x,y)],1)
def unit(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cat(P,n):
    "过点的平滑曲线，P 可以带半径等附加列"
    P=np.asarray(P,float); 
    if len(P)==2: return P[0]+(P[1]-P[0])*np.linspace(0,1,n)[:,None]
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1)+1e-9)]; u=np.linspace(0,d[-1],n); i=np.clip(np.searchsorted(d,u,'right')-1,0,len(P)-2); t=((u-d[i])/(d[i+1]-d[i]))[:,None]
    a,b,c,e=Q[i],Q[i+1],Q[i+2],Q[i+3]; return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-e)*t**2+(-a+3*b-3*c+e)*t**3)
class S:
    "一组形状。k=混合半径；comb: 0 加 1 减 2 交；m=左右对称"
    def __init__(s): s.o=[]
    def _(s,t,a,k=0,comb=0,m=0,c=(0,0,0),R=None,n=0):
        o=Op(); o.type,o.comb,o.mir,o.n,o.k=t,comb,int(m),n,k; R=np.eye(3) if R is None else np.asarray(R,float); T=np.c_[R.T,-R.T@np.asarray(c,float)]; o.T[:]=T.ravel().tolist(); a=np.asarray(a,float).ravel(); assert len(a)<=NP,len(a); o.a[:len(a)]=a.tolist(); s.o.append(o); return s
    def ell(s,c,r,k=0,R=None,**q): return s._(0,r if np.ndim(r) else [r]*3,k,c=c,R=R,**q)
    def cone(s,a,b,r1,r2=None,k=0,**q): return s._(1,[*a,*b,r1,r1 if r2 is None else r2],k,**q)
    def box(s,c,h,r,k=0,R=None,**q): return s._(2,[*h,r],k,c=c,R=R,**q)
    def cyl(s,c,r,h,rd,k=0,R=None,**q): return s._(3,[r,h,rd],k,c=c,R=R,**q)
    def tor(s,c,R_,r,k=0,R=None,sq=1,**q): return s._(4,[R_,r,sq],k,c=c,R=R,**q)
    def plane(s,n,d,k=0,**q): return s._(5,[*unit(n),d],k,**q)
    def loft(s,sec,k=0,cap=.01,c=(0,0,0),R=None,**q):
        "sec: [(y, cx, cz, rx, rz[, 方度])]"
        sec=[(*x,2.0)[:6] if len(x)==5 else x for x in sec]; sec=sorted(sec,key=lambda x:x[0]); return s._(6,[cap]+[v for x in sec for v in x],k,c=c,R=R,n=len(sec),**q)
    def tube(s,P,k=0,n=0,**q):
        "P: [(x,y,z,r)]"
        P=np.asarray(P,float); P=cat(P,n) if n else P; return s._(7,P,k,n=len(P),**q)
    def ext(s,poly,h,rd,k=0,c=(0,0,0),R=None,**q):
        poly=np.asarray(poly,float); return s._(8,np.r_[h,rd,poly.ravel()],k,c=c,R=R,n=len(poly),**q)
    def fold(s,amp,c,r,f,m=0,seed=0):
        "布料皱褶：在椭球范围 c,r 里起伏 amp；f=每米几道（三个方向）"
        o=s._(20,[amp,*c,*(r if np.ndim(r) else [r]*3)],0,m=m); T=np.diag(np.asarray(f,float)); o.o[-1].T[:]=np.c_[T,np.full(3,seed*7.3+40)].ravel().tolist(); return s
    def push(s): return s._(30,[0])
    def pop(s,k=0,comb=0): return s._(31,[0],k,comb)
    def off(s,r): return s._(32,[r])
    def shell(s,r): return s._(33,[r])
    def arr(s): return (Op*len(s.o))(*s.o)
    def d(s,P):
        P=np.ascontiguousarray(P,np.float32); o=np.zeros(len(P),np.float32); L.sdf_pts(s.arr(),len(s.o),fp(P),ctypes.c_long(len(P)),fp(o)); return o
    def fit(s,P,it=3):
        P=np.array(P,np.float32,order='C'); G=np.zeros_like(P); L.sdf_fit(s.arr(),len(s.o),fp(P),fp(G),ctypes.c_long(len(P)),it); return P,G
    def mesh(s,lo,hi,h,tri=None,it=4):
        lo,hi=np.asarray(lo,float),np.asarray(hi,float); N=np.ceil((hi-lo)/h).astype(np.int32)+1; g=np.zeros(N,np.float32); L.sdf_grid(s.arr(),len(s.o),fp(lo.astype(np.float32)),ctypes.c_float(h),ip(N),fp(g))
        v,f,_,_=marching_cubes(g,0); v=(v*h+lo).astype(np.float32); f=f.astype(np.int32)[:,::-1]; v,_g=s.fit(v,2)
        if tri and tri<len(f): v,f=fs.simplify(v.astype(np.float32),f,target_reduction=1-tri/len(f),agg=3); f=np.asarray(f,np.int32)
        v,n=s.fit(v,it); f=fixw(v,f,n); return v.astype(np.float32),n,f
def fixw(v,f,n):
    a=np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),n[f].sum(1)); 
    if (a<0).mean()>.5: f=f[:,::-1]
    A=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); return np.ascontiguousarray(f[A>1e-10])
def normals(v,f,w=None):
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n=np.zeros_like(v); 
    for i in range(3): np.add.at(n,f[:,i],fn)
    return unit(n)
def frame(T,up):
    "沿曲线传递的横向：尽量贴着 up，翘起来的地方也不打转"
    c=np.cross(up,T); X=np.zeros_like(T); X[0]=unit(c[0])
    for i in range(1,len(T)):
        a=unit(X[i-1]-T[i]*(X[i-1]@T[i])); w=min(1,(c[i]@c[i])*.6); b=unit(c[i]); b=b if b@a>-.2 else a; X[i]=unit(a*(1-w)+b*w)
    return X
def sweep(P,prof,wid,thk,up,n=12,cap=(1,1),smooth=False):
    """沿曲线 P(n×3) 扫一个截面。prof: (m,2) 截面点（闭合）；wid/thk 各环的宽、厚；up: 每环「朝外」方向。返回 v,n,f,(s,t)"""
    P=np.asarray(P,float); m=len(prof); N=len(P); T=unit(np.gradient(P,axis=0)); up=np.broadcast_to(np.asarray(up,float),P.shape); X=frame(T,up); U=np.cross(T,X)
    wid=np.broadcast_to(wid,N)[:,None,None]; thk=np.broadcast_to(thk,N)[:,None,None]; pr=np.asarray(prof,float); v=P[:,None]+X[:,None]*pr[None,:,:1]*wid+U[:,None]*pr[None,:,1:]*thk
    v=v.reshape(-1,3); i=np.arange(N-1)[:,None]*m+np.arange(m)[None]; j=np.arange(N-1)[:,None]*m+(np.arange(m)[None]+1)%m; f=np.concatenate([np.stack([i,j,j+m],-1).reshape(-1,3),np.stack([i,j+m,i+m],-1).reshape(-1,3)]); st=np.stack(np.meshgrid(np.linspace(0,1,N),np.arange(m)/m,indexing='ij'),-1).reshape(-1,2)
    ex=[];ef=[];es=[]
    for e,c in((0,cap[0]),(1,cap[1])):
        if not c: continue
        r=0 if e==0 else N-1; q=len(v)+len(ex); ex.append(P[r]); es.append((e,.5)); a=r*m+np.arange(m); b=r*m+(np.arange(m)+1)%m; ef.append(np.stack([np.full(m,q),b,a],-1) if e==0 else np.stack([np.full(m,q),a,b],-1))
    if ex: v=np.vstack([v,ex]); f=np.vstack([f,*ef]); st=np.vstack([st,es])
    f=f.astype(np.int32); n=normals(v,f); c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); 
    if np.einsum('ij,ij->i',n[:N*m],v[:N*m]-np.repeat(P,m,0)).mean()<0: f=f[:,::-1].copy(); n=-n
    return v.astype(np.float32),n.astype(np.float32),f,st
ring=lambda m,e=2.0,ph=0:(lambda a:np.c_[np.sign(np.cos(a))*np.abs(np.cos(a))**(2/e),np.sign(np.sin(a))*np.abs(np.sin(a))**(2/e)])(np.arange(m)/m*2*np.pi+ph)
LOCK=np.array([[-1,-.18],[-.62,.42],[0,1.0],[.62,.42],[1,-.18],[.5,-.5],[-.5,-.5]],float)  # 发束截面：中间有脊，亮部成一条
def merge(L_):
    v=[];n=[];f=[];s=[];b=0
    for a in L_: v.append(a[0]);n.append(a[1]);f.append(a[2]+b);s.append(a[3] if len(a)>3 else np.zeros((len(a[0]),2)));b+=len(a[0])
    return np.vstack(v),np.vstack(n),np.vstack(f),np.vstack(s)
def flip(a): # 左右镜像
    v,n,f,*s=a; q=np.array([-1,1,1]); return (v*q,n*q,f[:,::-1].copy(),*s)
