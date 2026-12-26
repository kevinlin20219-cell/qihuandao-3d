#!/usr/bin/env python3
"""第四章的远景（取自第二章 far.py），离线画好：hills4.png（一圈远山，RGBA）和 cloud4.png（一圈积云，R=受光 G=厚度，格式同公用 cloud.png）。形状在 far.c。"""
import numpy as np, cv2, os, ctypes, subprocess
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w4n'); subprocess.check_call(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o /tmp/far4.so {D}/far4.c -lm',shell=True); L=ctypes.CDLL('/tmp/far4.so')
f32=lambda a:np.ascontiguousarray(a,np.float32); pt=lambda a:a.ctypes.data_as(ctypes.c_void_p); fl=ctypes.c_float; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); u8=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8)
def noise(n,cells,seed,oct=5,gain=.5,ridge=False):
  r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1.; t=0
  for k in range(oct):
    c=cells*2**k+3; g=r.random((c,c)).astype(np.float32); m=cv2.resize(g,(n,n),interpolation=cv2.INTER_CUBIC); m=1-np.abs(m*2-1) if ridge else m; o+=a*m; t+=a; a*=gain
  return o/t
def hills():
  N=1536; S=1500.; ax=(np.arange(N)+.5)/N*S-S/2; X,Z=np.meshgrid(ax,ax); X=X.astype(np.float32); Z=Z.astype(np.float32); cx,cz=12.,8.; R=np.hypot(X-cx,Z-cz); A=np.arctan2(Z-cz,X-cx); rd=noise(N,9,3,6,.5,True); nn=noise(N,7,4,5); 
  H=np.full((N,N),-20.,np.float32); H+=ss(230,330,R)*(24+34*nn+16*rd)   # 中层青山
  H+=ss(330,470,R)*(30+70*noise(N,6,8,5,.5,True)**1.6)*(.55+.45*np.sin(A*3+1.2)**2)
  wx,wz=(noise(N,10,41,4)-.5)*130,(noise(N,10,42,4)-.5)*130; r6=noise(N,14,43,6,.55,True)
  for az,d,h,w in((-38,600,205,330),(-20,650,170,240),(-57,660,196,250),(-84,690,120,220),(-128,640,165,290),(-150,680,150,230),(178,650,150,240),(150,680,185,260),(112,650,205,280),(88,690,150,230),(62,650,170,250),(30,690,130,230),(6,680,120,200)):   # 主峰和副峰：方位（度）、距离、高、底宽
    a=np.radians(az); px,pz=cx+np.cos(a)*d,cz+np.sin(a)*d; q=np.hypot(X+wx-px,Z+wz-pz); w=w*1.45; h=h*.66; e=np.clip(1-q/w,0,1); m=h*(.62*e**1.35+.38*e**3.2)*(.70+.52*r6)+0; H=np.maximum(H,np.where(e>0,m*1.12-10,-20))
  H=cv2.GaussianBlur(H,(0,0),1.5); H=f32(H/1.); k=S/N; h=f32(H/k); L.erode(pt(h),N,420000,ctypes.c_uint(9)); H=f32(cv2.GaussianBlur(h,(0,0),.7)*k); H+=(noise(N,220,12,2)-.5)*2.6
  W,Hh=4096,512; e0,e1=np.radians(-1.2),np.radians(25.); S3=np.array([-.60,.60,-.50]); S3/=np.linalg.norm(S3); o=np.zeros((Hh,W,8),np.float32); L.pano(pt(f32(H)),N,fl(S),fl(cx),fl(4.),fl(cz),fl(e0),fl(e1),pt(f32(S3)),W,Hh,fl(170.),pt(o))
  t,n,y,sh,px,pz=o[...,0],o[...,1:4],o[...,4],o[...,5],o[...,6],o[...,7]; hit=t>0; lin=lambda *c:np.array(c,np.float32); c01=lambda A:np.clip(A,0,1)[...,None]; mix=lambda a,b,k:a*(1-k)+b*k
  smp=lambda M,s=S:cv2.remap(M,((px+S/2)/S*N).astype(np.float32),((pz+S/2)/S*N).astype(np.float32),cv2.INTER_LINEAR); n1,n2,n3=smp(noise(N,60,21,4)),smp(noise(N,200,22,3)),smp(noise(N,18,23,4))
  dif=np.clip((n*S3).sum(-1),0,1)*(.25+.75*sh); amb=.5+.5*n[...,1]; cv=smp(np.clip((H-cv2.GaussianBlur(H,(0,0),9))/9.,-1,1)); cv2_=smp(np.clip((H-cv2.GaussianBlur(H,(0,0),3))/3.,-1,1)); lt=c01(ss(.10,.70,dif*(.72+.45*cv)+(n2-.5)*.16+cv*.22+cv2_*.18))   # 明暗分两大块，边缘清楚一点
  forest=mix(lin(.040,.098,.075),lin(.135,.235,.105),lt)*(.80+.45*n2)[...,None]; mead=mix(lin(.105,.185,.095),lin(.30,.40,.165),lt); rock=mix(lin(.115,.150,.225),lin(.43,.405,.385),lt)*(.82+.36*n1)[...,None]; snow=mix(lin(.30,.44,.78),lin(1.0,.96,.90),lt)
  sl=n[...,1]; c=mix(forest,mead,c01(ss(.52,.68,n3+(sl-.8)*.8)*ss(110,60,y))); c=mix(c,rock,c01(ss(62,96,y+(n3-.5)*60+(.80-sl)*80))); snl=ss(84,114,y+(n1-.5)*46+(n3-.5)*30+(sl-.70)*70)*ss(.27,.38,sl+(n2-.5)*.18); c=mix(c,snow,c01(snl)); c=mix(c,rock*.8,c01(ss(.40,.28,sl+(n1-.5)*.22)*ss(150,110,y)*.7))
  hz=lin(.42,.61,.80); fog=1-np.exp(-np.clip(t-230,0,None)/1150.); fog=np.clip(fog+.46*ss(70,-6,y)*ss(260,440,t),0,.90); c=mix(c,hz,c01(fog)); a=hit.astype(np.float32); c=np.where(hit[...,None],c,0)
  # 抗锯齿、边缘补色
  w=cv2.GaussianBlur(a,(0,0),.7); f=c.copy(); g=a.copy()
  for s in(1,2,4,8): b=cv2.GaussianBlur(c*a[...,None],(0,0),s)/np.maximum(cv2.GaussianBlur(a,(0,0),s),1e-4)[...,None]; m=(g<.5)&(cv2.GaussianBlur(a,(0,0),s)>.02); f[m]=b[m]; g[m]=1
  f=cv2.GaussianBlur(f,(0,0),.45); sr=np.where(f<.0031308,f*12.92,1.055*np.maximum(f,1e-6)**(1/2.4)-.055); im=np.dstack([u8(sr[...,::-1]),u8(np.clip(w*1.35-.18,0,1))]); cv2.imwrite(OUT+'/hills4.png',im); bg=np.array([215,190,150],np.float32); aa=im[...,3:]/255.; cv2.imwrite(OUT+'/hills4_prev.jpg',np.vstack([(im[...,:3]*aa+bg*(1-aa))[:,k:k+2048] for k in(0,2048)]))
def clouds():
  W,H=2048,512; lum=np.zeros((H,W),np.float32); al=np.zeros((H,W),np.float32); r=np.random.default_rng(31); LS=np.array([-.50,-.72,-.42]); LS/=np.linalg.norm(LS); LS=f32(LS)
  # 中心 x（像素）、底边 y、半宽、高：贴天边几大堆，上面几小朵
  bank=[(60,470,190,120),(330,484,120,72),(560,466,210,150),(830,482,130,80),(1075,472,170,110),(1330,486,110,62),(1570,468,200,138),(1850,482,140,84),(215,366,96,46),(705,348,118,60),(965,376,66,30),(1225,338,104,52),(1715,352,116,56),(1950,382,74,32),(440,262,66,28),(1050,240,52,22),(1480,252,80,34),(1885,232,54,22),(20,212,46,18)]
  for bx,by,hw,hh in sorted(bank,key=lambda q:q[1]):
    B=[]; n=max(5,int(hw/11))
    for k in range(n): u=np.clip(r.normal(0,.42),-1,1); p=(1-abs(u)**1.8)*(.62+.38*np.sin(u*4.2+bx)); rad=hh*r.uniform(.26,.46)*(1-.35*abs(u)); B.append((u*hw,-max(0,p*hh*r.random()**.6-rad*.5)-rad*.35,r.uniform(-.55,.55)*hh,rad))
    for k in range(int(n*.9)): u=np.clip(r.normal(0,.55),-1.02,1.02); rad=hh*r.uniform(.12,.22); B.append((u*hw,-rad*.6-hh*.10*r.random(),r.uniform(-.5,.3)*hh,rad))
    m=30; x0,x1=int(-hw-hh*.5-m),int(hw+hh*.5+m); y0,y1=int(-hh*1.35-m),m; b=f32(np.array(B)); b[:,0]+=4000; b[:,1]+=4000; o=np.zeros((y1-y0,x1-x0,2),np.float32); L.cloud(pt(b),len(b),fl(4000.),4000+x0,4000+x1,4000+y0,4000+y1,fl(hh*1.25),pt(LS),pt(o)); a,l=o[...,1],o[...,0]; yy=np.arange(y0,y1)[:,None]; a=a*ss(m*.8,-hh*.22,yy)   # 底边散进雾里
    for i in range(x1-x0):
      X=int(bx+x0+i)%W; Y0,Y1=by+y0,by+y1; s0=max(0,-Y0); e=min(H,Y1)-Y0
      if e<=s0: continue
      A_=a[s0:e,i]; lum[Y0+s0:Y0+e,X]=lum[Y0+s0:Y0+e,X]*(1-A_)+l[s0:e,i]*A_; al[Y0+s0:Y0+e,X]=np.maximum(al[Y0+s0:Y0+e,X],A_)*1
  li=np.where(al>.01,lum/np.maximum(al,.01),.75); li=np.clip(li,0,1); w=(al>.05).astype(np.float32)
  for s in(2,6,16): b=cv2.GaussianBlur(li*w,(0,0),s)/np.maximum(cv2.GaussianBlur(w,(0,0),s),1e-3); li=np.where(w>.5,li,np.where(cv2.GaussianBlur(w,(0,0),s)>.02,b,li)); 
  print('云 明暗范围',np.percentile(li[al>.5],[2,25,50,75,98]).round(2)); cv2.imwrite(OUT+'/cloud4.png',np.dstack([u8(al),u8(al),u8(li)])); sky=np.array([.75,.52,.25]); v=li[...,None]; cv2.imwrite(OUT+'/cloud4_prev.jpg',u8((al[...,None]*(np.array([.86,.74,.62])*(1-v)+v))+(1-al[...,None])*sky))
clouds()   # 远山改由 Blender 渲染：bl/far.py（成品 bl/out/hills4.webp）
