"""第四章的一圈远山：Blender 里真的堆出三层山，种上六万多棵树，Cycles 用全景镜头拍一圈（4096×512，仰角 -1.2°..25°）→ $OUT/hills4.png。
方位和 far4.py 一样：图的左边 = +x 方向，往右 = 往 +z 转。Blender 里 X=x、Y=-z、Z=y。"""
import sys, os, ctypes, subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl4 import *
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w4n'); Q=float(os.environ.get('Q','1'))
subprocess.check_call(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o /tmp/far4.so {HERE}/../far4.c -lm',shell=True); L=ctypes.CDLL('/tmp/far4.so'); f32=lambda a:np.ascontiguousarray(a,np.float32); pt=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def noise(n,cells,seed,oct=5,gain=.5,ridge=False):
  r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1.; t=0
  for k in range(oct): c=cells*2**k+3; g=r.random((c,c)).astype(np.float32); m=cv2.resize(g,(n,n),interpolation=cv2.INTER_CUBIC); m=1-np.abs(m*2-1) if ridge else m; o+=a*m; t+=a; a*=gain
  return np.clip(o/t,0,1)
N=1100; S=2300.; ax=(np.arange(N)+.5)/N*S-S/2; X,Z=np.meshgrid(ax,ax); cx,cz=12.,8.; R=np.hypot(X-cx,Z-cz); A=np.arctan2(Z-cz,X-cx)
wx,wz=(noise(N,9,41,4)-.5)*170,(noise(N,9,42,4)-.5)*170; r1=noise(N,8,43,5,.5,True); r2=noise(N,15,44,5,.52,True); n1=noise(N,9,45,4); n2=noise(N,5,46,3)
H=np.full((N,N),-16.,np.float32)
H=np.maximum(H,-16+ss(215,330,R+wx*.35)*(16+66*n1*ss(.30,.75,n1+n2*.5)+14*r2))                       # 近的圆丘
H=np.maximum(H,-16+ss(400,640,R+wx*.5)*(34+150*r1**1.7*(.45+.75*n2)+26*r2))                          # 中间一道长岭
PK=((-38,900,330,430),(-22,980,270,330),(-57,960,300,350),(-84,1000,200,320),(-128,930,275,420),(-148,1000,240,330),(178,960,235,340),(151,1000,300,380),(112,930,330,410),(92,1010,240,300),(62,960,260,360),(30,1000,210,330),(6,960,190,300))
for az,d,h,w in PK:
  a=np.radians(az); px,pz=cx+np.cos(a)*d,cz+np.sin(a)*d; q=np.hypot(X+wx*.8-px,Z+wz*.8-pz); th=np.arctan2(Z-pz,X-px); w2=w*(1+.16*np.sin(th*3+az)+.10*np.sin(th*7+az*2)); e=np.clip(1-q/w2,0,1); H=np.maximum(H,-30+h*(.50*e**1.15+.50*e**2.6)*(.72+.42*r1)+h*.10*(r2-.5)*e+h*.34*e*(1-e)*2.2*((1-np.abs(np.sin(th*2.5+az+(wx+wz)*.012)))**1.5+.55*(1-np.abs(np.sin(th*6+az*3+wz*.03)))-.62))   # 从山尖往下分出几道山脊
H=cv2.GaussianBlur(H,(0,0),1.2); k=S/N; h=f32(H/k); L.erode(pt(h),N,130000,ctypes.c_uint(9)); H=cv2.GaussianBlur(h,(0,0),.75)*k
gy,gx=np.gradient(H,k); nr=np.stack([-gx,np.ones_like(H),-gy],-1); nr/=np.linalg.norm(nr,axis=-1,keepdims=True); sl=nr[...,1]
nf,ng,nh=noise(N,40,51,4),noise(N,120,52,3),noise(N,14,53,4); y=H; c01=lambda a:np.clip(a,0,1)[...,None]; mix=lambda a,b,t:a*(1-t)+b*t
grass=mix(hexc('#66874a'),hexc('#90a65e'),c01(ss(.35,.65,nh))); wood=mix(hexc('#3c6438'),hexc('#4e7a40'),c01(ss(.3,.7,nf))); rock=mix(hexc('#77736f'),hexc('#a39a8c'),c01(ss(.3,.7,nf*.6+ng*.4))); rock*=(1-.16*ss(.80,1.,np.sin(y*.42+nh*9)))[...,None]; snow=hexc('#f4f6fb')
fr=ss(.44,.54,nh+(nf-.5)*.35)*ss(190,130,y+(nf-.5)*60)*ss(.62,.78,sl)                                  # 林子的范围：不上雪线、不上陡壁
C=mix(grass,wood,c01(fr)); C=mix(C,rock,c01(np.maximum(ss(.66,.52,sl+(nf-.5)*.16)*ss(20,70,y+(nh-.5)*60),ss(118,170,y+(nf-.5)*70)))); C=mix(C,snow,c01(ss(150,196,y+(nf-.5)*60+(sl-.6)*70)*ss(.30,.46,sl+(ng-.5)*.18)))
reset(); m=M(); step=1; i0=R<205; G=np.stack([X,-Z,H],-1); idx=np.arange(N*N).reshape(N,N); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1); keep=~(i0[:-1,:-1]|(R[:-1,:-1]>1140)); m.add(G.reshape(-1,3),np.clip(C,0,1).reshape(-1,3),q[keep])
# 树：两种低模（圆冠、尖塔），直接并进一张大网
r=np.random.default_rng(7); T=M()
def proto(kind,rs):
  if kind==0:
    P=[];F=[]; 
    for j,(y0,y1,w) in enumerate(((.10,.52,.30),(.34,.76,.235),(.58,1.04,.155))):
      a=np.arange(7)*2*np.pi/7+j*.4; b=len(P); P+= [(np.cos(t)*w*rs.uniform(.88,1.12),np.sin(t)*w*rs.uniform(.88,1.12),y0) for t in a]+[(0,0,y1)]; F+=[[b+q,b+(q+1)%7,b+7] for q in range(7)]
    return np.array(P),np.array(F)
  P=[];F=[]
  for (x,yy,z,s) in((0,0,.52,.36),(.18,.08,.42,.26),(-.17,.10,.46,.27),(.02,-.18,.40,.25),(.03,.05,.74,.25)):
    a=6; b=len(P)
    for i,(zz,rr) in enumerate(((-.62,.72),(.10,1.),(.72,.66))): P+=[(x+np.cos(t*2*np.pi/a+i*.5)*rr*s*rs.uniform(.9,1.1),yy+np.sin(t*2*np.pi/a+i*.5)*rr*s*rs.uniform(.9,1.1),z+zz*s*.85) for t in range(a)]
    P+=[(x,yy,z+s*.95)]; F+=[f for i in(0,1) for t in range(a) for f in([b+i*a+t,b+i*a+(t+1)%a,b+(i+1)*a+t],[b+i*a+(t+1)%a,b+(i+1)*a+(t+1)%a,b+(i+1)*a+t])]+[[b+2*a+t,b+2*a+(t+1)%a,b+3*a] for t in range(a)]
  return np.array(P),np.array(F)
PR=[[proto(k,np.random.default_rng(100+k*10+j)) for j in range(4)] for k in(0,1)]; NT=int(os.environ.get("NT","30000")); pr=(fr*np.where(R<420,1.4,1.)*(R>212)*(R<900)*np.clip(260/np.maximum(R,1),.22,1.2)).ravel(); pr=np.maximum(pr,.010*((R>212)&(R<380)&(sl>.75)).ravel()); pr=pr*(ss(620,520,R+(nf-.5)*160)*ss(92,64,H+(nf-.5)*46)).ravel();   # 高处和远处的山上不种树：树一上去，大山就显得像小土包
cs=np.cumsum(pr); pk=np.searchsorted(cs,r.random(NT)*cs[-1]); BP=[[[],[],[]] for _ in range(1)]
cnt=0; Ps=[];Cs=[];Fs=[]
for t in range(NT):
  i,j=divmod(int(pk[t]),N); x=X[i,j]+r.uniform(-1,1)*k*.5; z=Z[i,j]+r.uniform(-1,1)*k*.5; kind=0 if r.random()<np.clip(.30+(H[i,j]-40)/110,.25,1.) else 1; P,F=PR[kind][int(r.integers(4))]; hgt=(r.uniform(8.,13.) if kind==0 else r.uniform(6.2,9.6))*(1-.22*(R[i,j]>400)); a=r.random()*6.28; ca,sa=np.cos(a),np.sin(a); w=hgt*(1. if kind==0 else 1.05)
  p=np.stack([(P[:,0]*ca-P[:,1]*sa)*w+x,(P[:,0]*sa+P[:,1]*ca)*w-z,P[:,2]*hgt+H[i,j]-.6],1); base=hexc(['#3f6448','#4a7250','#385841'][t%3] if kind==0 else ['#557f46','#6b9450','#48724a','#829a58'][t%4])*r.uniform(.86,1.14); cc=base[None]*(.62+.55*P[:,2:3]); Ps.append(p); Cs.append(cc); Fs.append(F+cnt); cnt+=len(P)
T.add(np.concatenate(Ps),np.clip(np.concatenate(Cs),0,1),np.concatenate(Fs)); print('树',NT,'三角面',len(T.f[0]),'地面',int(keep.sum())*2,flush=True)
def hazemat():
  mt=material(trans=0,rough=.95,spec=.05,name='far'); Nn=mt.node_tree.nodes; Lk=mt.node_tree.links; out=[n for n in Nn if n.type=='OUTPUT_MATERIAL'][0]; sh=out.inputs[0].links[0].from_socket; cd=Nn.new('ShaderNodeCameraData'); mr=Nn.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=190; mr.inputs[2].default_value=1120; mr.inputs[3].default_value=.16; mr.inputs[4].default_value=.74; Lk.new(cd.outputs['View Distance'],mr.inputs[0])
  g=Nn.new('ShaderNodeNewGeometry'); sx=Nn.new('ShaderNodeSeparateXYZ'); Lk.new(g.outputs['Position'],sx.inputs[0]); lo=Nn.new('ShaderNodeMapRange'); lo.interpolation_type='SMOOTHSTEP'; lo.inputs[1].default_value=105; lo.inputs[2].default_value=0; lo.inputs[3].default_value=0; lo.inputs[4].default_value=1; Lk.new(sx.outputs[2],lo.inputs[0]); fd=Nn.new('ShaderNodeMapRange'); fd.interpolation_type='SMOOTHSTEP'; fd.inputs[1].default_value=380; fd.inputs[2].default_value=620; fd.inputs[3].default_value=0; fd.inputs[4].default_value=.55; Lk.new(cd.outputs['View Distance'],fd.inputs[0]); mu=Nn.new('ShaderNodeMath'); mu.operation='MULTIPLY'; Lk.new(lo.outputs[0],mu.inputs[0]); Lk.new(fd.outputs[0],mu.inputs[1]); ad=Nn.new('ShaderNodeMath'); ad.operation='MAXIMUM'; Lk.new(mu.outputs[0],ad.inputs[0]); Lk.new(mr.outputs[0],ad.inputs[1])   # 山脚谷地里一层薄雾
  em=Nn.new('ShaderNodeEmission'); em.inputs[0].default_value=(*lin(hexc('#a9c6dc')),1); mx=Nn.new('ShaderNodeMixShader'); Lk.new(ad.outputs[0],mx.inputs[0]); Lk.new(sh,mx.inputs[1]); Lk.new(em.outputs[0],mx.inputs[2]); Lk.new(mx.outputs[0],out.inputs[0]); return mt
mt=hazemat(); obj(m,mt,'ground'); obj(T,mt,'trees',smooth=False)
s=scene((4096,512),1.,(0,0),sun=3.6,amb=.62,ang=2.,dirv=(-24,-14,24),samples=int(30*Q)+6,warm=(1.,.93,.80),sky=(.62,.78,1.)); s.render.pixel_aspect_x=1; c=s.camera; c.data.type='PANO'; P=c.data if hasattr(c.data,'panorama_type') else c.data.cycles; P.panorama_type='EQUIRECTANGULAR'; P.latitude_min,P.latitude_max=math.radians(-1.2),math.radians(25.); P.longitude_min,P.longitude_max=-math.pi,math.pi; c.location=(cx,-cz,4.); c.rotation_euler=(math.pi/2,0,math.pi/2); c.data.clip_end=5000
if Q<1: s.render.resolution_percentage=50
im=shoot(OUT+'/hills4_bl.png').astype(np.float32); a=im[...,3]/255; f=im[...,:3].copy(); g=(a>.6).astype(np.float32)
for sg in(1,2,4,8): b=cv2.GaussianBlur(im[...,:3]*g[...,None],(0,0),sg)/np.maximum(cv2.GaussianBlur(g,(0,0),sg),1e-4)[...,None]; q=(a<=.6)&(cv2.GaussianBlur(g,(0,0),sg)>.02); f=np.where((q&(g<.5))[...,None],b,f)
o=np.dstack([f,np.clip(a*1.1-.05,0,1)*255]); cv2.imwrite(OUT+'/hills4.png' if Q>=1 else OUT+'/hills4_q.png',np.clip(o+.5,0,255).astype(np.uint8)); k=a[...,None]; pv=im[...,:3]*k+(1-k)*np.array([225,205,180]); w=pv.shape[1]//2; cv2.imwrite('/tmp/far.jpg',cv2.resize(np.vstack([pv[:,:w],pv[:,w:]]),(1700,int(1700*2*pv.shape[0]/w))))
