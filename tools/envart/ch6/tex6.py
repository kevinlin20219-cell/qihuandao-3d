"""第六章贴图：10 层、512×512、全部能无缝拼接。albedo.webp = 颜色倍数（0.5 = 不变）+ 粗糙度；normal.webp = 法线 xy + 凹缝 + 高度。竖着排成一长条，进游戏后切成贴图数组。
层：0 雪 1 岩石 2 木纹（沿 u）3 刷漆木板 4 凿过的石块 5 冰 6 针叶/草皮 7 铁 8 毛线 9 细腻表面
用法：python3 bough6.py 以后，python3 tex6.py <输出目录>"""
import numpy as np, cv2, sys
N=512; OUT=sys.argv[1] if len(sys.argv)>1 else '/home/claude/w6'; R=np.random.default_rng(6)
fx=np.fft.fftfreq(N)*N; FX,FY=np.meshgrid(fx,fx); rad=np.hypot(FX,FY); rad[0,0]=1
def spec(lo,hi,p=1.6,ax=1.,ay=1.,seed=0):
  """能拼接的噪声：只留 lo..hi 这一段频率；ax、ay 拉伸方向"""
  r=np.random.default_rng(seed+100); f=np.fft.fft2(r.normal(size=(N,N))); q=np.hypot(FX*ax,FY*ay)+1e-6; w=np.where((q>=lo)&(q<=hi),q**-p,0); v=np.fft.ifft2(f*w).real; v-=v.mean(); return v/(v.std()+1e-9)
def worley(n,seed,k=2,stretch=1.):
  r=np.random.default_rng(seed); P=r.random((n,2))*N; Y,X=np.mgrid[0:N,0:N].astype(np.float32); D=np.full((k,N,N),1e9,np.float32); I=np.zeros((N,N),int)
  for i,(px,py) in enumerate(P):
    dx=np.abs(X-px); dx=np.minimum(dx,N-dx); dy=np.abs(Y-py); dy=np.minimum(dy,N-dy); d=np.hypot(dx,dy*stretch)
    m=d<D[0]; I=np.where(m,i,I); 
    for j in range(k):
      sw=d<D[j]; t=np.where(sw,D[j],d); D[j]=np.where(sw,d,D[j]); d=t
  return D,I
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); n01=lambda v:(v-v.min())/(v.max()-v.min()+1e-9)
L=[]
def layer(h,col,rough,k,cav=None):
  """h 高度（像素），col (N,N,3) 颜色倍数 1=不变，rough 0..1"""
  gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k; n=1/np.sqrt(gx**2+gy**2+1); b=cv2.GaussianBlur(np.tile(h,(3,3)).astype(np.float32),(0,0),6)[N:2*N,N:2*N]; c=np.clip(.62+(h-b)*.10*k if cav is None else cav,0,1)
  L.append((np.dstack([np.clip(col*.5,0,1),np.clip(rough,0,1)]),np.dstack([-gx*n*.5+.5,-gy*n*.5+.5,c,n01(h)])))
one=np.ones((N,N,3)); g3=lambda v:np.repeat(v[...,None],3,2)
# 0 雪：细颗粒 + 很淡的风纹
h=spec(3,14,1.2,1,2.6,1)*1.5+spec(20,90,1.0,seed=2)*.55+spec(90,250,.4,seed=3)*.42; c=1+.014*spec(2,20,1.3,seed=4)+.022*spec(80,255,.2,seed=5); layer(h,g3(c)*[.995,1,1.006],.72+.05*spec(8,60,1,seed=6),.42)
# 1 岩石：像凿出来的——每一块是一个斜面，块和块之间是硬棱或裂缝；颜色照手绘的办法，棱角提亮、裂缝压暗、每块深浅不一
def facets(n,seed,tilt,step,stretch=1.,wob=6.):
  """每个格子一个斜面。返回高度、格子号、到边的距离"""
  r=np.random.default_rng(seed); P=r.random((n,2))*N; T=r.normal(size=(n,2))*tilt; H=r.random(n)*step; Y,X=np.mgrid[0:N,0:N].astype(np.float32); wx=spec(2,14,1.3,seed=seed+1)*wob; wy=spec(2,14,1.3,seed=seed+2)*wob; X=X+wx; Y=Y+wy; b=np.full((N,N),1e9); c=b.copy(); I=np.zeros((N,N),int); h=np.zeros((N,N))
  for i,(px,py) in enumerate(P):
    dx=(X-px+N/2)%N-N/2; dy=(Y-py+N/2)%N-N/2; d=np.hypot(dx,dy*stretch); m=d<b; c=np.where(m,b,np.minimum(c,d)); b=np.where(m,d,b); I=np.where(m,i,I); h=np.where(m,H[i]+dx*T[i,0]+dy*T[i,1],h)
  return h,I,c-b
wblur=lambda v,s_:cv2.GaussianBlur(np.tile(v,(3,3)).astype(np.float32),(0,0),s_)[N:2*N,N:2*N]
h1,I1,e1=facets(15,11,.17,13.,.70,3.2); h2,I2,e2=facets(58,12,.24,4.6,.80,2.); h3,_,e3=facets(210,13,.20,1.4,.85,1.)
cr=ss(5.,0,e1)*ss(-.3,.7,spec(2,9,1.2,seed=20)); cr2=ss(2.6,0,e2)*ss(.1,1.1,spec(3,14,1.1,seed=21)); h=h1+h2*.9+h3*.75-cr*2.6-cr2*1.1; h=wblur(h,.9)+spec(24,200,1.0,seed=14)*.38+spec(4,60,1.2,1,.4,seed=22)*.7
cv=np.clip((h-wblur(h,3.5))/2.6,-1.6,1.6); cv2b=np.clip((h-wblur(h,14.))/6.,-1.4,1.4); r=np.random.default_rng(3).random(400); c=1+.13*(r[I1]-.5)+.11*(r[I2+100]-.5)+.13*np.maximum(cv,0)+.15*np.minimum(cv,0)+.10*cv2b-.10*cr-.06*cr2+.035*spec(3,40,1.3,seed=15)+.02*spec(60,250,.4,seed=16); t=r[I1+50]-.5
layer(h,np.dstack([c*(1+.03*t),c,c*(1-.028*t)]),.84+.05*spec(10,90,1,seed=17),.42,np.clip(.72+.22*np.minimum(cv,.6)+.16*np.minimum(cv2b,.5)-.20*cr-.12*cr2,0,1))
# 2 木纹：沿 u 走
w=spec(2,9,1.4,1,.12,21); y=np.mgrid[0:N,0:N][0]/N; g=np.sin((y*22+w*.55+spec(1,4,1.5,1,.2,22)*.6)*2*np.pi); fib=spec(20,255,.7,1,.03,23); h=g*1.1+fib*1.25+spec(1,5,1.2,1,.3,24)*.8; kn=np.zeros((N,N))
for px,py in((120,150),(390,360)):
  Y,X=np.mgrid[0:N,0:N]; d=np.hypot((X-px)/1.9,Y-py); kn=np.maximum(kn,np.exp(-(d/13)**2)); h+=np.cos(d*.55)*np.exp(-(d/34)**2)*1.7
ck=ss(1.25,2.3,spec(3,46,1.0,1,.045,26))*ss(-.6,.8,spec(1,6,1.2,seed=27)); gr=ss(.35,1.,g); h=h*1.15-ck*5.2-gr*.9
c=1+.075*g+.085*fib+.045*spec(1,6,1.2,1,.3,25)-.42*kn-.46*ck-.10*gr; layer(h,np.dstack([c*(1.03+.03*g),c,c*(.955-.02*g)]),np.clip(.74+.07*fib+.16*ck,0,1),.95,np.clip(.80+.06*fib-.10*gr-.62*ck-.2*kn,0,1))
# 3 刷漆木板：刷痕 + 磨掉一点点
f=spec(10,255,.8,1,.02,31); wr=ss(1.45,1.75,spec(4,70,1.0,1,.22,32)); ck=ss(1.6,2.5,spec(3,50,1.0,1,.045,35)); h=f*.95+np.sin((np.mgrid[0:N,0:N][0]/N*15+spec(1,4,1.5,1,.2,36)*.5)*2*np.pi)*.55+spec(2,8,1.2,1,.2,33)*.8-wr*2.2-ck*4.; c=1+.075*f+.10*spec(1,7,1.2,1,.3,34)-.40*ck; col=np.dstack([c,c,c]); col=col*(1-wr[...,None]*.5)+wr[...,None]*.5*np.array([1.18,1.24,1.26]); layer(h,col,.56+.08*f+.28*wr+.2*ck,.80,np.clip(.80+.07*f-.60*ck-.10*wr,0,1))
# 4 凿过的石块：小坑和凿痕
D,_=worley(300,41,1); pit=ss(9,2,D[0]); h=spec(3,30,1.5,seed=42)*2.1+spec(40,250,.8,seed=43)*.9-pit*2.2+spec(8,60,1.1,.3,1,44)*.9; c=1+.075*spec(2,18,1.3,seed=45)+.05*spec(50,250,.4,seed=46)-.12*pit; layer(h,np.dstack([c*1.01,c,c*.99]),.85+.04*spec(5,50,1,seed=47),.5)
# 5 冰：裂纹和气泡
D,I=worley(16,51,2); e=ss(3.2,.2,D[1]-D[0]); D2,_=worley(60,52,2); e2=ss(2.,.1,D2[1]-D2[0]); b=ss(4,1.4,worley(150,53,1)[0][0]); h=spec(1,8,1.4,seed=54)*2.4+e*1.5+e2*.6; c=1+.06*spec(1,9,1.3,seed=55)+.30*e*.8+.12*e2+.22*b; layer(h,np.dstack([c*.985,c,c*1.02]),.22+.30*e+.2*b+.05*spec(4,40,1,seed=56),.34)
# 6 针叶 / 草皮：一簇簇短纤维
v=np.zeros((N,N),np.float32); hh=np.zeros((N,N),np.float32); r=np.random.default_rng(61)
for i in range(5200):
  x,y0=r.random(2)*N; a=np.pi/2+r.normal()*.55; l=r.uniform(13,30); s=float(r.uniform(.55,1.45)); z=i/5200
  for ox in(-N,0,N):
    for oy in(-N,0,N):
      p=(int(x+ox),int(y0+oy)); q=(int(x+ox+np.cos(a)*l),int(y0+oy+np.sin(a)*l))
      if max(p[0],q[0])<0 or min(p[0],q[0])>N or max(p[1],q[1])<0 or min(p[1],q[1])>N: continue
      cv2.line(v,p,q,s,2,cv2.LINE_AA); cv2.line(hh,p,q,z*8,2,cv2.LINE_AA)
c=.55+.45*v; layer(hh+v*2,np.dstack([c*.98,c,c*.94]),np.full((N,N),.86),.40)
# 7 铁
h=spec(6,60,1.2,seed=71)*.8+spec(60,255,.5,1,.1,72)*.45; ru=ss(.9,2.,spec(4,50,1.2,seed=73)); c=1+.06*spec(20,250,.5,1,.1,74); col=np.dstack([c,c,c]); col=col*(1-ru[...,None]*.6)+ru[...,None]*.6*np.array([1.5,.95,.62]); layer(h+ru,col,.42+.38*ru,.45)
# 8 毛线：一针一针的 V 形
Y,X=np.mgrid[0:N,0:N].astype(float); k=16; u=(X/N*k)%1; s=np.where(u<.5,u*2,2-u*2); ph=(Y/N*k*1.0+s*.55)%1; h=np.sin(np.pi*s)**.6*2.2+np.sin(np.pi*ph)**.7*3.2; layer(h,g3(.74+.26*n01(h)+.03*spec(60,250,.3,seed=81)),np.full((N,N),.95),.42)
# 9 细腻表面
h=spec(3,40,1.4,seed=91)*.9+spec(60,250,.6,seed=92)*.35; c=1+.03*spec(2,20,1.3,seed=93)+.02*spec(60,250,.4,seed=94); layer(h,g3(c),.78+.04*spec(5,60,1,seed=95),.4)
# 10 松枝：中间一根枝，两边斜着长小枝，小枝上密密的针叶（v=.5 是枝的中线）
def frond():
  r=np.random.default_rng(77); M=N*2; W=M*3; c=np.full((M,W),.46,np.float32); h=np.zeros((M,W),np.float32); S=[]
  for k in range(3):
    if k==0: r0=[(s,(i+.5*(s>0)+r.normal()*.10)*M/9,r.uniform(50,62),r.uniform(.92,1.08),r.uniform(.85,1.12)) for s in(-1,1) for i in range(9)]
    S+=[(s,x+k*M,a,l,b) for s,x,a,l,b in r0]
  def nd(p,ang,l,b,z,w): q=(p[0]+math.cos(ang)*l,p[1]+math.sin(ang)*l); A=tuple(int(v*8) for v in p); B=tuple(int(v*8) for v in q); cv2.line(c,A,B,float(b),w,cv2.LINE_AA,3); cv2.line(h,A,B,float(z),w,cv2.LINE_AA,3)
  import math; seeds=[r.normal(size=(2,90,3)) for _ in range(18)]
  for j in r.permutation(len(S)//3).tolist():
    for k in range(3):
      s,x,a,l,b=S[j+k*18]; an=math.radians(a)*s; L_=M*.55*l/abs(math.sin(an))*.96; n=40
      for i in range(n):
        t=i/n; bend=an*(1-.16*t); p=(x+math.cos(bend)*L_*t,M/2+math.sin(bend)*L_*t); ln=M*.098*(1-.45*t)
        for u in(0,1): e=seeds[j][u,i]; nd(p,bend+(1 if u else -1)*(.72+.16*e[0]),ln*(1+.18*e[1]),b*(.70+.34*t+.09*e[2]),2+3*t,8)
      cv2.line(c,(int(x*8),M*4),(int((x+math.cos(an)*L_*.9)*8),int((M/2+math.sin(an)*L_*.9)*8)),.58,4,cv2.LINE_AA,3)
  for i in range(300): x=i/300*W; e=np.random.default_rng(i%100).normal(size=3); nd((x,M/2+e[2]*4),(.55+.2*e[0])*(1 if i%2 else -1),M*.075,.84+.10*e[1],5.5,8)
  f=lambda v:cv2.resize(v[:,M:2*M],(N,N),interpolation=cv2.INTER_AREA); return f(c),f(h)
c,h=frond(); c=cv2.GaussianBlur(c,(0,0),.8); h=cv2.GaussianBlur(h,(0,0),1.); c=c/c.mean()*.98; layer(h*1.0,np.dstack([c*.98,c*1.02,c*.96]),np.full((N,N),.88),.50,np.clip(.35+h*.16,0,1))
# 11 平伸的枝 12 垂下来的小枝 13 压满雪的枝：bough6.py 拍的。颜色开过方再存（深绿才不会断层），粗糙度那格存雪，高度那格存「到边缘的距离」
for k in 'gcs':
  b=np.load(f'{OUT}/bough_{k}.npz'); L.append((np.dstack([np.sqrt(b['c']),b['sn']]),np.dstack([np.clip(b['n']*.5+.5,0,1),b['ao'],b['sd']])))
A=np.concatenate([a for a,_ in L]); B=np.concatenate([b for _,b in L]); to=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
# 三通道 webp 比带透明的小很多：粗糙度和高度另存一张（R=粗糙度 G=高度 B=凹缝）
cv2.imwrite(OUT+'/alb.webp',to(A[...,2::-1]),[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite(OUT+'/nrm.webp',to(np.dstack([B[...,0]*0+.5,B[...,1],B[...,0]])),[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite(OUT+'/orh.webp',to(np.dstack([B[...,2],B[...,3],A[...,3]])),[cv2.IMWRITE_WEBP_QUALITY,90])
P=np.concatenate([np.concatenate([to(L[i][0][...,2::-1]) for i in range(5)],1),np.concatenate([to(L[i][0][...,2::-1]) for i in range(5,10)],1),np.concatenate([to(np.dstack([np.full((N,N),1.),L[i][1][...,1],L[i][1][...,0]])) for i in range(5)],1)]); cv2.imwrite(OUT+'/tex_preview.jpg',cv2.resize(P,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
import os; print({f:os.path.getsize(OUT+'/'+f)//1024 for f in('alb.webp','nrm.webp','orh.webp')},'KB')
