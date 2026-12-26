"""地形脚本的共用工具（三章通用）。用法：from lib_terrain import *; g=Grid(x0,z0,span); noise,catmull,sdline,X,Z = g.noise,catmull,g.sdline,g.X,g.Z"""
import numpy as np, cv2
from scipy.spatial import cKDTree
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def catmull(P,step=.15):
  """过点的平滑曲线；每个点可以带第三个数（宽度、高度……）一起插值"""
  P=np.array(P,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
  for i in range(1,len(P)-2):
    n=max(2,int(np.linalg.norm(P[i+1]-P[i])/step)); t=np.linspace(0,1,n,endpoint=False)[:,None]
    o.append(.5*((2*P[i])+(-P[i-1]+P[i+1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t**2+(-P[i-1]+3*P[i]-3*P[i+1]+P[i+2])*t**3))
  o.append(P[-2:-1]); return np.vstack(o)
class Grid:
  """N×N 高度场网格，覆盖 [x0,x0+span]×[z0,z0+span]（各章局部坐标，y 向上）"""
  def __init__(s,x0,z0,span,N=2048):
    s.X0,s.Z0,s.S,s.N,s.C=x0,z0,span,N,span/N
    s.xs=x0+(np.arange(N)+.5)*s.C; s.zs=z0+(np.arange(N)+.5)*s.C; X,Z=np.meshgrid(s.xs,s.zs); s.X=X.astype(np.float32); s.Z=Z.astype(np.float32)
  def noise(s,scale,seed,oct=4,gain=.5):
    """值噪声 fbm，scale = 最大特征尺寸（米），约 -1..1"""
    r=np.random.default_rng(seed); out=np.zeros((s.N,s.N),np.float32); a=1.;t=0
    for o in range(oct):
      n=max(2,int(round(s.S/scale*2**o))+3); g=r.random((n,n)).astype(np.float32)*2-1
      m=cv2.resize(g,(s.N,s.N),interpolation=cv2.INTER_CUBIC); out+=a*m; t+=a; a*=gain
    return out/t*1.6
  def sdline(s,P):
    """到折线的距离图、最近点编号图"""
    k=cKDTree(P[:,:2]); d,i=k.query(np.stack([s.X.ravel(),s.Z.ravel()],1),workers=-1); return d.reshape(s.N,s.N).astype(np.float32),i.reshape(s.N,s.N)
