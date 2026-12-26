"""远山（12-26 重做）：先按构图摆好山头，再模拟水流冲刷，山脊、扶壁和雪沟自己长出来；明暗、雪石分界、细褶子存成两张绕一圈的贴图（farn、farm），
网格只管轮廓。玩家在哪儿都看不见的面删掉。结果：OUT/mount.npz、OUT/farn.webp、OUT/farm.webp。山脚的林带也在这里撒。
用法：OUT=... python3 mount6.py [留下多少三角面] [look=只看图]"""
import sys,os,math,time,ctypes,numpy as np,cv2
from scipy.ndimage import map_coordinates
OUT=os.environ.get('OUT','/home/claude/w6'); HERE=os.path.dirname(os.path.abspath(__file__)); SO=OUT+'/mount6.so'
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(HERE+'/mount6.c'): assert os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC {HERE}/mount6.c -o {SO} -lm')==0
C=ctypes.CDLL(SO); fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); bp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)); f_=ctypes.c_float
V=lambda *a:np.array(a,float); nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def G(a,s): return cv2.GaussianBlur(a.astype(np.float32),(0,0),s,borderType=cv2.BORDER_REPLICATE)
SUN=nz(V(-21,16,9)); CX,CZ=0.,-30.                       # 场地的中心
N0,S0=1000,.9; R0,R1=98.,425.                             # 粗格 0.9 米；山从 98 米外开始
PEAKS=(  # 方位（从正北往东）、离中心多远、多高、多宽。有主有次：几座大的，中间是连着的矮脊
 (.08,238,118,80),(.32,228,80,60),(-.20,214,54,68),(-.46,206,90,58),(-.80,200,58,72),(-1.10,206,112,76),(-1.42,200,58,66),(-1.75,206,94,60),(.62,208,52,70),(.92,204,106,72),(1.24,198,64,62),(1.58,204,88,66),(1.95,208,56,68),(2.30,214,96,72),(2.65,222,60,72),(3.0,232,84,78),(-2.1,208,66,68),(-2.45,214,96,72),(-2.8,226,58,74),
 (-.30,352,150,104),(.46,352,126,100),(-1.0,350,142,104),(1.3,354,130,100),(1.9,356,138,100),(-1.7,354,124,100),(2.7,358,134,104),(-2.5,356,142,104))
_OLD=(
 (.06,236,158,60),(-.30,212,80,56),(.40,216,92,54),(-.72,196,104,62),(.86,200,84,56),(1.32,194,98,62),(-1.18,208,94,66),(1.9,204,76,66),(-1.75,204,102,62),(2.5,218,92,70),(-2.4,212,84,70),(3.1,232,70,76),
 (-.10,350,132,104),(.72,352,146,100),(-.98,350,150,104),(1.75,356,130,100),(-2.05,354,138,100),(2.75,358,130,104))
def noise(n,cell,seed,ox=0,oz=0,octv=1):
  o=np.zeros((n,n),np.float32); a=1.; t=0; ax=np.arange(n,dtype=np.float32)
  for k in range(octv):
    q=np.random.default_rng(seed*31+k).normal(size=(128,128)).astype(np.float32); q=np.pad(q,2,mode='wrap'); u=(ax/cell*2**k+ox)%128; v=(ax/cell*2**k+oz)%128; o+=a*cv2.remap(q,np.tile(u+2,(n,1)).astype(np.float32),np.tile((v+2)[:,None],(1,n)).astype(np.float32),cv2.INTER_CUBIC); t+=a*a; a*=.5
  return o/math.sqrt(t)
def terrain(log=print):
  t0=time.time(); n=N0; ax=(np.arange(n)-(n-1)/2)*S0; X,Z=np.meshgrid(ax,ax+CZ); X=X.astype(np.float32); Z=Z.astype(np.float32)
  wx=noise(n,60,1)*9+noise(n,24,2)*3; wz=noise(n,60,3)*9+noise(n,24,4)*3; env=np.zeros((n,n),np.float32)
  for i,(az,rad,h,w) in enumerate(PEAKS):
    px,pz=CX+math.sin(az)*rad,CZ-math.cos(az)*rad; dx,dz=X+wx-px,Z+wz-pz; r=np.random.default_rng(40+i); a=r.uniform(0,np.pi); ca,sa=math.cos(a),math.sin(a); e=r.uniform(1.0,1.45); D=np.hypot((dx*ca+dz*sa)/e,(-dx*sa+dz*ca)*e)/w; env=np.maximum(env,h*(.62*np.exp(-D*D*.9)+.38*np.clip(1-D*.8,0,1)**1.2))
  R=np.hypot(X-CX,Z-CZ); edge=R0+14*noise(n,38,5)+5*noise(n,14,6); fix=((R<edge)|(np.abs(X)>ax[-1]-1)|(np.abs(Z-CZ)>ax[-1]-1)).astype(np.uint8)
  tgt=np.maximum(1.16*env*ss(edge-4,edge+62,R),6); U=(tgt/90)**1.25
  tan=.86+.24*noise(n,34,7)+.44*ss(50,120,tgt); hb=noise(n,46,8); tan=np.clip(tan*(1+.55*ss(.2,.6,hb)),.46,1.9).astype(np.float32)
  h=(tgt*.25+noise(n,16,9,octv=3)*2.5).astype(np.float32); h[fix>0]=0; h=np.ascontiguousarray(h); U=np.ascontiguousarray(U.astype(np.float32))
  C.carve(n,f_(S0),fp(h),fp(U),fp(tan),bp(fix),220,f_(1.),f_(.055),f_(.46)); log('冲刷 %.0fs 最高 %.0f'%(time.time()-t0,h.max()))
  k=np.clip(G(tgt,26)/np.maximum(G(h,26),1.),.5,1.8); h=h*G(k,18); h=G(h,.7)
  # 岩层：坡陡的地方一级一级的，斜着走
  n2=1800; s2=S0*(n0m:=(N0-1))/(n2-1); H=cv2.resize(h,(n2,n2),interpolation=cv2.INTER_CUBIC); a2=(np.arange(n2)-(n2-1)/2)*s2; X2,Z2=np.meshgrid(a2.astype(np.float32),(a2+CZ).astype(np.float32)); gz,gx=np.gradient(G(H,3.),s2); sl=np.hypot(gx,gz); st=ss(.75,1.35,sl)
  tilt=noise(n2,150,10)*26+X2*.10; m1=np.clip(.10+.62*noise(n2,80,11),0,.75)
  def terr(H,T,amt,lo,hi,sd): q=(H+tilt)/T+noise(n2,170,sd)*.7; fl=np.floor(q); tt=q-fl; return H+(fl+ss(lo,hi,tt)-q)*T*amt
  H=terr(H,13.*(1+.0),.52*m1*st,.22,.82,12); H=terr(H,6.2,.60*st*np.clip(.55+.6*noise(n2,60,13),0,1),.30,.80,14); H=terr(H,2.7,.45*st*np.clip(.4+.7*noise(n2,40,19),0,1),.25,.85,20)
  rg=1-np.abs(noise(n2,16,15,octv=2))*1.2; H=H+st*(rg*2.1+(1-np.abs(noise(n2,6.5,16)))*.75+noise(n2,3.,17)*.16)+(1-st)*noise(n2,22,18)*.5; H=G(H,.7)-26.; r2=np.hypot(X2-CX,Z2-CZ); H=np.ascontiguousarray(H.astype(np.float32)); log('细节 %.0fs'%(time.time()-t0)); return H,s2,X2,Z2,r2
ROCK=60     # 看得见的山上，百分之几是雪
def maps(H,s,log=print):
  n=len(H); t0=time.time(); gz,gx=np.gradient(H,s); N=nz(np.dstack([-gx,np.ones_like(H),-gz])).astype(np.float32); sv=np.zeros((n,n),np.float32); C.sun(n,f_(s),fp(H),fp(SUN.astype(np.float32)),f_(.045),f_(float(H.max())),fp(sv)); sk=np.zeros((n,n),np.float32); C.sky(n,f_(s),fp(H),14,f_(160.),fp(sk)); log('影子天光 %.0fs'%(time.time()-t0))
  g3=G(H,3.); gz3,gx3=np.gradient(g3,s); s3=np.hypot(gx3,gz3); s1=np.hypot(G(gx,1.),G(gz,1.)); cv=np.clip((g3-G(H,9.))/2.2,-1.5,1.5); cv2_=np.clip((G(H,1.2)-G(H,4.))/.8,-1.5,1.5)
  fl=np.zeros((n,n),np.float32); C.flow(n,fp(np.ascontiguousarray(G(H,.8))),fp(fl)); f1=G(fl,1.1); f3=G(fl,2.6); ch=.5*np.clip((f1-G(fl,9.))/1.0,-1.2,2.2)+1.15*np.clip((G(fl,3.4)-G(fl,20.))/.8,-1.2,2.)*np.clip(.8+.7*noise(n,40,23),.1,1.6)          # 沟
  s2=np.hypot(*np.gradient(G(H,2.4),s)); s6=np.hypot(*np.gradient(G(H,6.),s)); big=np.clip((G(fl,4.5)-G(fl,24.))/.75,-1.2,2.)*np.clip(.9+.5*noise(n,40,23),.3,1.5)      # 只认大坡度、大沟
  q=.52*np.minimum(s2,2.2)+.34*np.minimum(s6,1.9)+.12*cv-.20*big+.05*noise(n,60,21)-.30*ss(18,85,H)-.22*ss(.1,.8,N[...,0]*.8+N[...,2]*.6)      # 陡的、鼓的地方露石头；沟里、台阶上、背风面和高处积雪
  R=np.hypot(*np.meshgrid((np.arange(n)-(n-1)/2)*s,(np.arange(n)-(n-1)/2)*s)); lv=np.percentile(q[(R>130)&(R<330)&(H>-8)],ROCK); q=G(q.astype(np.float32),1.4)-lv
  for sg,amin in((1,70.),(-1,45.),(1,70.)):                                              # 孤零零的小石块、小雪块并进周围，免得像豹纹
    c,lab,st,_=cv2.connectedComponentsWithStats(((q*sg)>0).astype(np.uint8),connectivity=4); sm_=st[:,4]*s*s<amin; sm_[0]=False; w=G(sm_[lab].astype(np.float32),1.2); q=q*(1-np.minimum(1,w*1.6))-sg*.10*np.minimum(1,w*1.6)
  rk=.5+q*1.05
  return N,np.clip(rk,0,1).astype(np.float32),sv,sk
def shade(H,s,N,rk,sv,sk,eye,look,w=960,h=540,fov=55,tone='day'):
  """粗略看图：跟游戏里的上色差不多"""
  n=len(H); o=np.zeros((h,w,3),np.float32); e=V(*eye); f=nz(V(*look)-e); r=nz(np.cross(f,V(0,1,0))); u=np.cross(r,f); g=lambda p:np.array([(p[0]-CX)/s+(n-1)/2,p[1]/s,(p[2]-CZ)/s+(n-1)/2],np.float32); C.view(n,f_(s),fp(H),fp(g(e)),fp(np.concatenate([r,u,f]).astype(np.float32)),w,h,f_(h/2/math.tan(math.radians(fov/2))),f_(float(H.max())/s),fp(o))
  mx,my=o[...,0],o[...,1]; S=lambda a:cv2.remap(a,mx,my,cv2.INTER_LINEAR); nn=nz(S(N)); k=ss(.44,.56,S(rk)); l=np.clip(nn@SUN,0,1)*S(sv); a=(.20+S(sk)*.86); al=V(.84,.885,.95)*(1-k[...,None])+V(.20,.215,.24)*k[...,None]; hi,lo=V(.17,.30,.55),V(.22,.27,.36); c=al*(l[...,None]*V(1,.84,.62)*.9*1.6+(a*(.5+.5*nn[...,1]))[...,None]*hi*1.7+a[...,None]*lo*.5); d=o[...,2]; fg=ss(48,420,d)*.62; hor=V(.48,.69,.85); c=c*(1-fg[...,None])+hor*fg[...,None]; c=np.where((d<0)[...,None],np.linspace(0,1,h)[:,None,None]*hor+(1-np.linspace(0,1,h)[:,None,None])*V(.05,.2,.5),c); return (np.clip(c/(1+c*.18),0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1]
VIEWS=[((.5,2.4,37.4),(.8,10,0)),((-2,2.2,33),(-16,7,26)),((6,2.1,40),(20,9,30)),((-14,24,66),(0,10,18)),((-1.4,3.7,-1.2),(-14,8,-14)),((.7,5.3,-75.9),(0,9.6,-96))]
def wrap(M,W=3072,Hh=768):
  """绕一圈摊开：横着是方位，竖着是离中心多远（对数，哪儿都一样细）"""
  n=len(M); a=(np.arange(W)+.5)/W*2*np.pi; r=R0*(R1/R0)**((np.arange(Hh)+.5)/Hh); A,Rr=np.meshgrid(a,r); s=_S; return cv2.remap(M,((np.sin(A)*Rr)/s+(n-1)/2).astype(np.float32),((-np.cos(A)*Rr)/s+(n-1)/2).astype(np.float32),cv2.INTER_LINEAR)
VP=((0,4,52),(0,3,40),(-12,3,30),(13,3,21),(0,6,5),(-14,6,-7),(14,6,-7),(0,9,-25),(0,9,-57),(0,9,-68),(-11,10,-74),(11,10,-74),(0,9,-80),(0,22,-60),(-14,24,66),(-29,6,20),(-28,6,-4),(0,30,20),(0,14,-30))
def grid(H,keep):
  from kit import bl_reset,bl_from,bl_eval,mod
  n=len(H); vis=np.zeros((n,n),np.uint8); v=np.array([((x-CX)/_S+(n-1)/2,y,(z-CZ)/_S+(n-1)/2) for x,y,z in VP],np.float32); C.seen(n,f_(_S),fp(H),len(v),fp(v),bp(vis)); na=1000; rr=np.concatenate([np.geomspace(R0,300,170),np.geomspace(303,R1,36)]); nr=len(rr); th=np.arange(na+1)*2*np.pi/na; A,Rr=np.meshgrid(th,rr,indexing='ij'); X,Z=np.sin(A)*Rr+CX,-np.cos(A)*Rr+CZ; mx,my=((X-CX)/_S+(n-1)/2).astype(np.float32),((Z-CZ)/_S+(n-1)/2).astype(np.float32)
  h=cv2.remap(H,mx,my,cv2.INTER_LINEAR); vz=cv2.remap(cv2.dilate(vis,np.ones((5,5),np.uint8)),mx,my,cv2.INTER_NEAREST).ravel()>0; P=np.stack([X,h,Z],-1).reshape(-1,3); i=np.arange((na+1)*nr).reshape(na+1,nr); i[-1]=i[0]; q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); d=np.abs(h[:-1,:-1]-h[1:,1:]).ravel()<np.abs(h[1:,:-1]-h[:-1,1:]).ravel(); F=np.concatenate([q[d][:,[0,1,2]],q[d][:,[0,2,3]],q[~d][:,[0,1,3]],q[~d][:,[1,2,3]]])
  f=vz[F].any(1); v2=np.zeros(len(P),bool); v2[F[f].ravel()]=True; F=F[v2[F].any(1)]; F=F[(P[F][...,1].max(1)>-16)]; u,inv=np.unique(F,return_inverse=True); bl_reset(); o=bl_from(P[u],inv.reshape(-1,3)); mod(o,'DECIMATE',ratio=min(1,keep/len(F))); Q,_,g=bl_eval(o); Q=np.asarray(Q); g=np.asarray(g); fn=np.cross(Q[g[:,1]]-Q[g[:,0]],Q[g[:,2]]-Q[g[:,0]]); print('看得见的面',len(F),'减到',len(g)); return Q,np.where((fn[:,1]<0)[:,None],g[:,::-1],g),vis
def woods(H,M,vis,num=2300):
  """山脚的林带：缓坡上一片一片的，越高越稀，远处显得山大"""
  n=len(H); r=np.random.default_rng(9); N,rk,sv,sk=M; den=noise(n,60,31,octv=2); s8=np.hypot(*np.gradient(G(H,3.),_S)); out=[]; g=np.zeros((n,n),np.uint8)
  for _ in range(900000):
    if len(out)>=num: break
    x,y=r.integers(4,n-4,2); h=H[y,x]; R=math.hypot(x-(n-1)/2,y-(n-1)/2)*_S
    if not(R0+6<R<262) or not vis[y,x] or not(-11<h<40) or s8[y,x]>1.45: continue
    p=ss(-.55,.55,den[y,x])*ss(1.45,.75,s8[y,x])*ss(38,12,h-den[y,x]*9)
    if r.random()>p or g[y,x]: continue
    k=r.uniform(.75,1.25)*(1.-.3*ss(5,34,h)); cv2.circle(g,(int(x),int(y)),max(1,int(1.15*k/_S)),1,-1); out.append((x*_S-(n-1)/2*_S+CX,h-.5,y*_S-(n-1)/2*_S+CZ,r.uniform(0,6.28),k,r.uniform(.8,1.15),1.,np.clip(.30+.62*sk[y,x]*(.45+.55*sv[y,x]),.3,1)))
  print('远林',len(out)); return np.array(out,np.float32)
if __name__=='__main__':
  if 'use' in sys.argv: q=np.load(OUT+'/mraw.npz'); H,_S,M=q['H'],float(q['s']),(q['N'],q['rk'],q['sv'],q['sk']); q=None
  else:
    H,_S,X,Z,R=terrain(); M=maps(H,_S); np.savez(OUT+'/mraw.npz',H=H,s=_S,N=M[0],rk=M[1],sv=M[2],sk=M[3]); I=[shade(H,_S,*M,*v) for v in VIEWS]; cv2.imwrite(OUT+'/a.jpg',np.vstack([np.hstack(I[i:i+2]) for i in(0,2,4)]),[1,86])
  if 'look' in sys.argv: sys.exit()
  n=len(H); N,rk,sv,sk=M; W=lambda f,a,q:cv2.imwrite(f'{OUT}/{f}.webp',(np.clip(a[...,::-1],0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q]); tone=np.clip(.5+.20*noise(n,26,41,octv=3)+.16*(cv2.resize(noise(n,7,42)[:n//6],(n,n),interpolation=cv2.INTER_CUBIC)),0,1)
  W('farn',np.dstack([wrap(N[...,0])*.5+.5,wrap(N[...,2])*.5+.5,wrap(rk)]),88); W('farm',np.dstack([wrap(sk),wrap(sv),wrap(tone.astype(np.float32))]),84)
  k=[int(a) for a in sys.argv[1:] if a.isdigit()]; P,F,vis=grid(H,k[0] if k else 46000); sm=lambda a:map_coordinates(a,[(P[:,2]-CZ)/_S+(n-1)/2,(P[:,0]-CX)/_S+(n-1)/2],order=1,mode='nearest'); np.savez(OUT+'/mount.npz',P=P,N=np.stack([sm(N[...,i]) for i in range(3)],-1),F=F,rk=sm(rk),sv=sm(sv),sk=sm(sk),wood=woods(H,M,vis)); print({f:os.path.getsize(f'{OUT}/{f}.webp')//1024 for f in('farn','farm')})
