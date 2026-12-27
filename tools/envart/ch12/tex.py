"""第一、二章新加道具的贴图（带凹凸的法线图）。全部用噪声算出来，没有外来素材。
用法：python3 tex.py 输出目录（默认 src/level/tex12/）。出四张：props（木板、树皮、石头、年轮、苔藓、绳子、铁、白）、props_n、logs（四种漂木的树皮）、logs_n"""
import sys,os,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
O=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../src/level/tex12/'); os.makedirs(O,exist_ok=True)
R=np.random.default_rng(12)
def noise(h,w,fy,fx,octv=4,seed=0,gain=.5):
    """能无缝接的噪声：fy、fx 是一格里有几个起伏"""
    r=np.random.default_rng(seed); o=np.zeros((h,w)); a=1; s=0
    for k in range(octv):
        ny,nx=max(1,int(fy*2**k)),max(1,int(fx*2**k)); g=r.random((ny,nx)); y=(np.arange(h)+.5)/h*ny; x=(np.arange(w)+.5)/w*nx
        Y,X=np.meshgrid(y,x,indexing='ij'); o+=a*map_coordinates(g,[Y-.5,X-.5],order=3,mode='grid-wrap'); s+=a; a*=gain
    o/=s; return (o-o.min())/(o.max()-o.min())
def cells(h,w,ny,nx,jit=.85,seed=0,wx=None,wy=None):
    """无缝的碎块：返回离块边多远（0=缝里）、每块自己的随机数"""
    r=np.random.default_rng(seed); gy,gx=np.meshgrid(np.arange(ny),np.arange(nx),indexing='ij'); off=(gy%2)*.5
    P=np.stack([(gy+.5+(r.random(gy.shape)-.5)*jit).ravel(),(gx+.5+off+(r.random(gy.shape)-.5)*jit).ravel()],1); V=r.random(len(P)); A=[];VV=[]
    for a in(-1,0,1):
        for b in(-1,0,1): A.append(P+[a*ny,b*nx]); VV.append(V)
    T=cKDTree(np.concatenate(A)); VV=np.concatenate(VV); Y,X=np.meshgrid((np.arange(h)+.5)/h*ny,(np.arange(w)+.5)/w*nx,indexing='ij')
    if wx is not None: X=X+wx; Y=Y+wy
    d,i=T.query(np.stack([Y.ravel(),X.ravel()],1),k=2); return (d[:,1]-d[:,0]).reshape(h,w),VV[i[:,0]].reshape(h,w)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
hexc=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)])
def ramp(t,*st):
    t=np.clip(t,0,1)[...,None]; o=np.broadcast_to(hexc(st[0][1]),t.shape[:2]+(3,)).copy()
    for (a,_),(b,c) in zip(st,st[1:]): o=o+(hexc(c)-o)*S(a,b,t)
    return o
mix=lambda a,b,k:a+(b-a)*k[...,None]
def nor(H,k):
    """高度 → 法线；k = 凹凸多深（像素）"""
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*.5*k; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*.5*k; n=np.stack([-gx,gy,np.ones_like(H)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)*.5+.5
def cav(H,s=5): return np.clip(1+(H-gaussian_filter(H,s,mode='wrap'))*1.5,.45,1.25)   # 凹处暗、凸处亮

def bark(h,w,seed,ny=9,nx=4,cols=(('0','#241810'),('.35','#5a4430'),('.7','#86694b'),('1','#a98f6e')),plate=1.,lichen=.5):
    """沿 x 方向长的粗树皮：长条的块、深缝、细纤维"""
    wx=(noise(h,w,6,3,3,seed+1)-.5)*1.2; wy=(noise(h,w,3,5,3,seed+2)-.5)*.75; d,v=cells(h,w,ny,nx,.9,seed,wx,wy); d2,v2=cells(h,w,ny*3,nx*2,.9,seed+3,wx*2.6,wy*2.6)
    fib=noise(h,w,64,5,3,seed+4,.6); lump=noise(h,w,5,3,3,seed+5)
    H=S(.02,.38,d)*.62*plate+S(.0,.30,d2)*.16+fib*.20+lump*.18+(v-.5)*.16; H=(H-H.min())/(H.max()-H.min())
    c=ramp(H*.82+fib*.18,*[(float(a),b) for a,b in cols]); c=c*(1+(v-.5)[...,None]*.22)*(1+(noise(h,w,3,2,3,seed+6)-.5)[...,None]*.30)*cav(H)[...,None]
    if lichen: L=S(.62,.80,noise(h,w,7,6,4,seed+7))*S(.45,.7,H)*lichen; c=mix(c,np.broadcast_to(hexc('#8d9a6a'),c.shape)*(.8+.4*fib[...,None]),L)
    return np.clip(c,0,1),H
def plankw(h,w,seed):
    """刨过又晒旧的木板：顺着 x 的木纹、几个节疤、细裂口"""
    Y,X=np.meshgrid(np.arange(h)/h,np.arange(w)/w,indexing='ij'); warp=(noise(h,w,3,2,3,seed)-.5)*.16; dy=np.zeros((h,w)); kn=np.zeros((h,w)); r=np.random.default_rng(seed)
    for _ in range(6):
        cx,cy,s=r.random(),r.random(),.016+.018*r.random(); ax=(X-cx+.5)%1-.5; ay=(Y-cy+.5)%1-.5; q=np.sqrt((ax/2.4)**2+ay**2); dy+=np.sign(ay)*s*1.5*np.exp(-(q/(s*2.2))**2); kn=np.maximum(kn,S(s*1.15,s*.55,q))
    t=(Y+warp+dy)*17; ring=.5+.5*np.sin(t*2*np.pi); ring=ring**2.2; fine=noise(h,w,90,9,3,seed+2,.6); mid=noise(h,w,34,2,3,seed+3)
    H=1-(ring*.20+(1-fine)*.18+(1-mid)*.12)-kn*.16; crack=S(.80,.90,noise(h,w,44,2,2,seed+4))*S(.55,.75,noise(h,w,5,3,3,seed+5)); H-=crack*.26; H=(H-H.min())/(H.max()-H.min())
    c=ramp(H,(0,'#74573d'),(.30,'#8f7151'),(.65,'#a88a67'),(1,'#bb9d78')); c=c*(1+(noise(h,w,4,2,3,seed+6)-.5)[...,None]*.34); c=mix(c,np.broadcast_to(hexc('#6e4d30'),c.shape),kn*.62); c=mix(c,np.broadcast_to(hexc('#a59a88'),c.shape)*(.7+.5*fine[...,None]),S(.55,.85,noise(h,w,6,3,4,seed+7))*.35); c=c*cav(H,4)[...,None]; m=gaussian_filter(c,(26,26,0),mode='wrap')
    return np.clip(m+(c-m)*.66,0,1),H   # 12-27：年轮纹拉开、细条纹收掉，近看不再是一片拉长的糊条
def ring(n,seed):
    """锯开的断面：一圈圈年轮、放射的裂口、锯痕，最外面一圈树皮"""
    y,x=np.mgrid[0:n,0:n]/(n-1)*2-1; a=np.arctan2(y,x); r=np.hypot(x,y); q=np.random.default_rng(seed); wob=sum(q.random()*.030/k*np.sin(a*k+q.random()*6) for k in range(2,8)); r=r*(1+wob); t=(r**.86)*13+.25*noise(n,n,5,5,3,seed)
    rg=(.5+.5*np.cos(t*2*np.pi))**1.6; saw=noise(n,n,70,3,2,seed+1); H=.62-rg*.22+saw*.12
    for k in range(9):
        b=q.random()*6.283; l=.45+q.random()*.5; da=np.abs(np.angle(np.exp(1j*(a-b-.12*np.sin(r*9+k))))); H-=S(.030,.0,da*r/np.maximum(.25,r)*1.0)*S(1-l,1-l+.25,r)*.42
    bk=S(.900,.925,r); H=H*(1-bk)+bk*(.35+.5*noise(n,n,26,26,3,seed+2)); H-=S(.022,.0,np.abs(r-.905))*.35
    c=ramp(np.clip(H,0,1),(0,'#3a2413'),(.35,'#a4773f'),(.62,'#d3a767'),(1,'#e9c98e')); c*=(1-.20*S(.5,.0,r))[...,None]; c=mix(c,ramp(H,(0,'#1f140c'),(.5,'#59422e'),(1,'#8b6e50')),bk); return np.clip(c,0,1),H
def stone(h,w,seed):
    H=noise(h,w,4,6,6,seed,.55)*.62; d,v=cells(h,w,3,5,.95,seed+1,(noise(h,w,6,8,4,seed+2)-.5)*1.4,(noise(h,w,5,9,4,seed+3)-.5)*1.4); H+=S(0,.07,d)*.10+v*.10; pit=S(.74,.90,noise(h,w,46,70,2,seed+4)); H-=pit*.10; H=(H-H.min())/(H.max()-H.min())
    c=ramp(H,(0,'#77736b'),(.4,'#a39e93'),(.8,'#bfb9ad'),(1,'#d0cabd')); c*=(1+(noise(h,w,3,5,3,seed+5)-.5)[...,None]*.26); c=mix(c,np.broadcast_to(hexc('#8f8a62'),c.shape),S(.62,.85,noise(h,w,5,8,4,seed+6))*.30); return np.clip(c*cav(H,6)[...,None],0,1),H
def moss(n,seed):
    w1=(noise(n,n,30,30,3,seed+5)-.5)*2.2; w2=(noise(n,n,30,30,3,seed+6)-.5)*2.2; d,v=cells(n,n,11,11,1.,seed,w1,w2); H=S(0,.9,d)*.38+noise(n,n,60,60,3,seed+1,.7)*.62; H=gaussian_filter(H,.7,mode='wrap'); H=(H-H.min())/(H.max()-H.min()); c=ramp(H,(0,'#26330f'),(.45,'#4f6a24'),(.8,'#7f9a3e'),(1,'#a6bb5c')); return np.clip(c*(1+(v-.5)[...,None]*.3),0,1),H
def rope(h,w,seed,n=6):
    """三股拧成的绳子：斜的一股股，中间鼓、边上凹"""
    Y,X=np.meshgrid(np.arange(h)/h,np.arange(w)/w,indexing='ij'); t=(X*n+Y*1.0)%1; p=np.sqrt(np.clip(1-(t*2-1)**2,0,1)); fb=noise(h,w,5,40,3,seed); f2=.5+.5*np.sin((X*n*7-Y*9)*2*np.pi); H=p*.78+f2*.12*p+fb*.14
    return np.clip(ramp(H,(0,'#3b2a16'),(.45,'#93713f'),(.8,'#c4a067'),(1,'#dcc08c')),0,1),H
def iron(h,w,seed):
    H=noise(h,w,6,10,5,seed)*.5+.4; sc=S(.78,.9,noise(h,w,60,3,2,seed+1)); H-=sc*.2; c=ramp(H,(0,'#595f63'),(.5,'#8d959a'),(1,'#b9c0c3')); return np.clip(mix(c,np.broadcast_to(hexc('#7a5a40'),c.shape),S(.62,.85,noise(h,w,5,7,4,seed+2))*.5),0,1),H

A=np.ones((1024,1024,3)); N=np.zeros((1024,1024,3)); N[:]=[.5,.5,1]
def put(y,x,ch,k): c,H=ch; h,w=H.shape; A[y:y+h,x:x+w]=c; N[y:y+h,x:x+w]=nor(H,k)
put(0,0,plankw(512,512,31),4); put(0,512,bark(512,512,7,12,2,(('0','#4a3524'),('.3','#5f4732'),('.65','#836a4d'),('1','#a68d6d')),.72,.5),10); put(512,0,stone(256,512,51),8); put(512,512,ring(256,5),7); put(512,768,moss(256,9),9); put(768,0,rope(128,256,3),12); put(768,256,iron(128,256,4),4)
sv=lambda a,n,q:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(O+'/'+n,quality=q,method=6)
sv(A,'props.webp',86); sv(N,'props_n.webp',90)

# ---- 四根漂木：横 = 绕树干一圈，竖 = 顺着树干；朝上的一面在左右两边 ----
H0,W0=1024,512; L=np.ones((H0,W0*4,3)); LN=np.zeros((H0,W0*4,3)); LN[:]=[.5,.5,1]
def lay(k,c,H,dep): L[:,k*W0:(k+1)*W0]=c; LN[:,k*W0:(k+1)*W0]=nor(H,dep)
T=lambda c,H:(np.swapaxes(c,0,1),H.T)
up=np.abs((np.arange(W0)+.5)/W0*2-1)[None,:]*np.ones((H0,1))       # 1 = 正朝上，0 = 正朝下
# 青苔木：深色树皮 + 一整片青苔，边缘参差，垂下几处
c,H=T(*bark(W0,H0,71,9,7,(('0','#1d150c'),('.35','#463624'),('.7','#6b5539'),('1','#8b7452')),1.,0)); edge=up+(noise(H0,W0,16,8,5,81,.6)-.5)*.62; m=S(.42,.52,edge); d,v=cells(H0,W0,40,20,1.,82,(noise(H0,W0,90,45,3,85)-.5)*2.4,(noise(H0,W0,90,45,3,86)-.5)*2.4); mh=S(0,.9,d)*.32+noise(H0,W0,190,95,3,83,.75)*.62+noise(H0,W0,14,7,3,84)*.36; mh=gaussian_filter(mh,.8,mode='wrap')
mc=ramp(mh/1.3,(0,'#1f2d0c'),(.4,'#456120'),(.75,'#6f8f33'),(1,'#9ab552'))*(1+(v-.5)[...,None]*.25); c=mix(c*(1-.45*S(.30,.45,edge)*(1-m))[...,None],mc,m); H=H*.55*(1-m)+m*(.45+mh*.55); lay(0,c,H,17)
# 红皮木（12-27 晚改）：红褐色的裂块，顺着树干拉长、长短错开（12-27 夜：块太圆，像长颈鹿花纹）
c,H=T(*bark(W0,H0,91,10,5,(('0','#38231a'),('.28','#553327'),('.62','#77503d'),('1','#a08069')),1.0,.22)); lay(1,c,H,10)
# 白桦：白里带灰粉的薄皮，横着的黑皮孔长短不一，几处卷起来的皮、几个黑眼睛
b=noise(H0,W0,10,5,5,101,.55); pe=noise(H0,W0,40,3,3,102); c=ramp(b*.6+pe*.4,(0,'#a89c88'),(.4,'#d3cab7'),(.8,'#e8e1d1'),(1,'#f3eee2')); H=b*.35+pe*.25+.4; r=np.random.default_rng(103); Y,X=np.mgrid[0:H0,0:W0].astype(float); dk=np.zeros((H0,W0))
for i in range(150):
    cx,cy,w,h=r.random()*W0,r.random()*H0,10+r.random()**2*70,1.2+r.random()**2*4.5; x0=(X-cx+W0/2)%W0-W0/2; y0=(Y-cy+H0/2)%H0-H0/2; y1=y0+3*np.sin(x0/17+i)+(noise(8,8,2,2,1,i)[0,0]-.5)*x0*.12; q=(x0/w)**2+(y1/h)**2
    if np.any(q<3): dk=np.maximum(dk,S(1.6,.25,q)*(.6+.4*r.random()))
for i in range(5):
    cx,cy=r.random()*W0,r.random()*H0; x0=(X-cx+W0/2)%W0-W0/2; y0=(Y-cy+H0/2)%H0-H0/2; dk=np.maximum(dk,S(1.3,.5,(x0/27)**2+((y0+x0*x0*.006)/10)**2)*.9)
dk*=.55+.45*noise(H0,W0,60,60,2,104); c=mix(c,np.broadcast_to(hexc('#2c2621'),c.shape)*(.8+.6*b[...,None]),dk); H=H-dk*.5; g=S(.60,.85,noise(H0,W0,8,4,4,105))*S(.7,.2,up)*.45; c=mix(c,np.broadcast_to(hexc('#7e8562'),c.shape),g); lay(2,np.clip(c*cav(H,4)[...,None],0,1),H,9)
# 大枯木：没了皮的灰白木头，长长的裂纹、扭着的纹路、几个节疤
def dead():
    h,w=H0,W0; tw=(noise(h,w,3,2,3,111)-.5)*.14; yy,xx=np.mgrid[0:h,0:w]; kx=np.zeros((h,w)); kn=np.zeros((h,w)); rg=np.zeros((h,w)); r=np.random.default_rng(112)
    for _ in range(9):
        cx,cy,s=r.random()*w,r.random()*h,13+r.random()*15; ax=(xx-cx+w/2)%w-w/2; ay=(yy-cy+h/2)%h-h/2; q=np.hypot(ax,ay/2.2); kx+=np.sign(ax)*s*.8*np.exp(-(q/(s*1.6))**2); kn=np.maximum(kn,S(s*1.1,s*.6,q)); rg=np.maximum(rg,S(s*1.7,s*.9,q)*(.5+.5*np.cos(q/s*14)))
    X2=((xx+kx)/w+tw*.25)%1; f=noise(h,w,3,120,4,113,.6); f=map_coordinates(f,[yy,(X2*w)%w],order=1,mode='grid-wrap'); ck=map_coordinates(S(.66,.80,noise(h,w,3,26,3,114)),[yy,(X2*w)%w],order=1,mode='grid-wrap')*S(.35,.6,noise(h,w,6,4,3,115)); H=.75*f+.25-ck*.7-kn*.35-rg*.12; H=(H-H.min())/(H.max()-H.min())
    c=ramp(H,(0,'#2e261f'),(.35,'#75695b'),(.7,'#a39787'),(1,'#c4bAA9')); c=mix(c,np.broadcast_to(hexc('#5c4a39'),c.shape),kn*.6); return np.clip(c*cav(H,5)[...,None],0,1),H
c,H=dead(); c=gaussian_filter(c,(3,.45,0),mode='wrap')*.82+gaussian_filter(c,(26,8,0),mode='wrap')*.18; lay(3,c,H,8)
im=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).resize((1536,768),Image.LANCZOS)
im(L).save(O+'/logs.webp',quality=84,method=6); im(LN).save(O+'/logs_n.webp',quality=86,method=6)
for f in sorted(os.listdir(O)): print(f,os.path.getsize(O+'/'+f))
