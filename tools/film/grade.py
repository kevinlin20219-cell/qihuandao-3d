"""调色（12-28 按评审的色调曲线）：金色火种 → 渐冷 → 星夜最冷 → 回暖 → 云中留白 → 暖金。
每帧先量出原来的亮度、彩度、冷暖（python3 grade.py 量一遍，存 FW/grade.npz），再往目标曲线推；推的幅度有上限。片名那段不动"""
import cv2, numpy as np, os
FW=os.environ.get('FW','/home/claude/fw'); NP=FW+'/grade.npz'
# (成片帧号, 亮度 L, 彩度 C, 冷暖 b*, 暗部底线, 力度)
KEY=[(0,0,20,18,0,0.),(44,34,20,18,6,0.),(58,38,25,20,7,.8),(76,39,28,21,6,.8),(92,44,29,24,5,.9),(140,44,29,23,5,.9),(150,39,24,14,6,.9),(162,40,18,0,8,.9),(212,42,18,-4,8,.9),(224,52,18,-9,8,.8),(236,48,23,-16,8,.6),(248,37,25,-20,7,.7),(262,34,22,-20,6,.6),(300,35,22,-19,6,.6),(314,48,20,8,10,.8),(330,46,23,14,9,1),(345,54,24,12,8,1),(358,48,28,8,10,.5),(370,58,22,4,12,.8),(396,61,22,2,12,.9),(412,60,20,-2,12,.7),(426,55,14,-9,12,.9),(440,58,14,-6,12,.9),(456,68,11,3,12,.7),(470,80,8,5,12,.9),(484,78,8,5,12,.9),(500,62,17,6,7,.8),(550,59,20,7,7,.8),(566,74,9,6,10,.5),(580,52,24,16,10,.6),(600,55,24,16,7,.7),(634,56,26,19,7,.7),(635,44,32,25,5,.95),(650,43,33,26.5,5,.95),(663,42,35,30.5,5,.95),(664,56,28,21,7,.7),(708,57,27,24,9,.7),(716,56,27,25,8,0.),(900,56,27,25,8,0.)]
_g={}
def tgt(f): F=[k[0] for k in KEY]; return [float(np.interp(f,F,[k[i] for k in KEY])) for i in range(1,6)]
def load():
    if 'p' in _g: return _g['p']
    if not os.path.exists(NP): _g['p']=None; return None
    from scipy.ndimage import gaussian_filter1d as G
    z=np.load(NP); H,b,c=z['H'],z['b'],z['c']; n=len(b); sm=np.where((np.arange(n)>=156)&(np.arange(n)<=228),1.2,4.)
    def S(x):
        a,q=G(x,1.2,axis=0,mode='nearest'),G(x,4.,axis=0,mode='nearest'); w=(sm==1.2).astype(float); w=G(w,3.); w=w[:,None] if x.ndim>1 else w; return a*w+q*(1-w)
    Q=(0,596,635,664,712,n); S1=S; S=lambda x:(lambda y:[y.__setitem__(slice(u,v),G(x[u:v],4.,axis=0,mode='nearest')) for u,v in zip(Q[1:-2],Q[2:-1])] and y)(S1(x)) # 草坡几镜各平各的，不跨剪辑点
    H,b,c=S(H),S(b),S(c); P=[]; x=np.arange(101)/100.
    for f in range(n):
        L,C,B,fl,k=tgt(f); h=H[f]/H[f].sum(); y=lift(x,fl*k/100.); g=1.
        lo,hi=.55,1.8
        for _ in range(20): g=(lo+hi)/2; m=float((h*y**g).sum())*100; lo,hi=(g,hi) if m>L else (lo,g)
        m0=float((h*y).sum())*100; g=g**k; cs=np.clip(C/max(c[f],4.),.72,1.45)**k; P.append((fl*k/100.,g,cs,float(np.clip((B-b[f]*cs)*k*.75,-(12 if 635<=f<=663 else 7),7))))
    _g['p']=np.array(P); return _g['p']
def lift(x,f): return x+f*np.clip(1-x/max(3.2*f,1e-4),0,1)**2 if f>0 else x
def apply(im,f):
    P=load()
    if P is None: return im
    fl,g,cs,db=P[min(f,len(P)-1)]
    if abs(g-1)<1e-3 and abs(cs-1)<1e-3 and abs(db)<.02 and fl<1e-4: return im
    q=cv2.cvtColor(im.astype(np.float32)/255.,cv2.COLOR_BGR2LAB); L=q[...,0]/100.; y=lift(np.clip(L,0,1),fl)**g; k=float(np.clip(fl*10,0,1)); q[...,0]=y*100
    hi=np.clip(1.25-.9*np.maximum(L-.55,0)/.45,.35,1)   # 高光少染色，保持奶白
    q[...,1]=q[...,1]*cs; q[...,2]=q[...,2]*cs+db*hi*np.clip(y*4,0,1)-2.2*k*(1-y)**4+1.0*k*y**3
    r=cv2.cvtColor(q,cv2.COLOR_LAB2BGR)*255.; r+=np.random.default_rng(f).normal(0,.55,r.shape[:2]).astype(np.float32)[...,None]; return np.clip(r,0,255).astype(np.uint8)
if __name__=='__main__':
    import cut, edl; cut.calm=lambda n,f,R=2:cut.raw(n,f); cut.grade=None; H=[];b=[];c=[]; Z=[]
    for f in range(823):
        try: a=cv2.resize(cut.pick(f),(240,135),interpolation=cv2.INTER_AREA)
        except Exception as e: print('缺',f,str(e)[:60]); a=Z[-1]
        Z.append(a); q=cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_BGR2LAB); H.append(np.histogram(q[...,0],101,(0,100.01))[0].astype(float)); b.append(q[...,2].mean()); c.append(np.hypot(q[...,1],q[...,2]).mean())
    np.savez(NP,H=np.array(H),b=np.array(b),c=np.array(c))
