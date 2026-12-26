"""从 src/level/ch6_layout.ts 直接读坐标，免得两边不一致；再加上美术用的高度场函数"""
import re,json,pathlib,numpy as np
T=(pathlib.Path(__file__).resolve().parents[3]/'src/level/ch6_layout.ts').read_text()
Y1,Y2=1.2,3.
RECTS={m[0]:([float(v) for v in m[1].split(',')]) for m in re.findall(r"id: '(\w+)', xz: \[([-\d., ]+)\]",T)}
def pts(n): return json.loads(re.search(n+r": P3\[\] = (\[\[.*?\]\])",T).group(1))
SLED=pts('SLED'); LOOP1=pts('LOOP1'); DEAD2=pts('DEAD2'); SLED_W=3.6; WALLS=[-32,-41,-50]
STEPS=[[6.5,8,23.5,24.3,.3],[6.5,8,22.7,23.5,.6],[6.5,8.4,21,22.7,.9]]
def crom(p,n):
  """和 three 的 centripetal CatmullRom 一样，取 n+1 个点（先密采样，再按长度均分）"""
  p=np.array([[a,c,b] for a,b,c in p],float); L=len(p); out=[]
  for k in range(L-1):
    p1,p2=p[k],p[k+1]; p0=p[k-1] if k>0 else 2*p[0]-p[1]; p3=p[k+2] if k+2<L else 2*p[-1]-p[-2]; d=[np.sum((b-a)**2)**.25 for a,b in((p0,p1),(p1,p2),(p2,p3))]; d1=d[1] if d[1]>=1e-4 else 1.; d0=d[0] if d[0]>=1e-4 else d1; d2=d[2] if d[2]>=1e-4 else d1
    t1=((p1-p0)/d0-(p2-p0)/(d0+d1)+(p2-p1)/d1)*d1; t2=((p2-p1)/d1-(p3-p1)/(d1+d2)+(p3-p2)/d2)*d1; t=np.linspace(0,1,60,endpoint=k==L-2)[:,None]; out.append(p1+t1*t+(-3*p1+3*p2-2*t1-t2)*t*t+(2*p1-2*p2+t1+t2)*t**3)
  q=np.concatenate(out); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); s=np.linspace(0,l[-1],n+1); return np.stack([np.interp(s,l,q[:,i]) for i in range(3)],1)
ROAD=[crom(SLED,260),crom(LOOP1,90),crom(DEAD2,40)]
def floorY(x,z):
  x,z=np.asarray(x,float),np.asarray(z,float); y=np.where(z>=16,0.,np.where(z>-20,Y1,Y2)); y=np.where((z>11)&(z<16),np.where(np.abs(x)<2.6,(16-z)/5*Y1,0),y); y=np.where((z>-25)&(z<=-20),np.where(np.abs(x)<2.6,Y1+(-20-z)/5*(Y2-Y1),Y2),y); return y
# 所有 XZ 坐标常量（HANDLE、LOCK_U、CALL…）；STONE 和贴图层重名，改叫 NOTE
globals().update({'NOTE' if k=='STONE' else k:tuple(float(x) for x in v.split(',')) for k,v in re.findall(r'(\w+)(?:: XZ)? = \[(-?[\d.]+, ?-?[\d.]+)\]',T)})
