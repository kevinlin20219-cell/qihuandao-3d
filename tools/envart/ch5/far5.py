#!/usr/bin/env python3
"""第五章的远山和云：真的走一遍高度图画出来的春山（far5.c），从林子边上一直画到雪山，谷里有薄雾，正北偏右一片带雪的山。→ hills2.png（整圈 360°，仰角 -9°～25°）；云 → cloud2.png（cloud5.c）"""
import numpy as np, cv2, os, ctypes, subprocess, sys
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/e5')
for n in('far5','cloud5'): subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-o',f'{OUT}/{n}.so',f'{D}/{n}.c','-lm'])
if 'cloud' not in sys.argv:
  W,H,S=6144,816,2; a=np.zeros((H*S,W*S,4),np.float32); ctypes.CDLL(OUT+'/far5.so').far(W*S,H*S,ctypes.c_float(np.radians(-9.)),ctypes.c_float(np.radians(25)),a.ctypes.data_as(ctypes.c_void_p))
  a[...,:3]*=a[...,3:]; o=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); al=o[...,3:]; o[...,:3]/=np.maximum(al,1e-3); f=cv2.GaussianBlur(o[...,:3]*al,(0,0),5)/np.maximum(cv2.GaussianBlur(al,(0,0),5)[...,None],1e-3); o[...,:3]=np.where(al<.02,f,o[...,:3])
  b=cv2.GaussianBlur(o[...,:3],(0,0),1.1); k=al>.98; o[...,:3]=np.where(k,o[...,:3]+(o[...,:3]-b)*.55,o[...,:3])          # 稍微锐一点，放大看不糊
  cv2.imwrite(OUT+'/hills2.png',(np.dstack([o[...,2::-1],al]).clip(0,1)*255+.5).astype(np.uint8)); p=(o[...,[2,1,0]]*al+np.array([.90,.80,.66])*(1-al)).clip(0,1)*255; cv2.imwrite(OUT+'/hills2_prev.jpg',np.vstack([cv2.resize(p[180:,W//2:],(1536,318)),cv2.resize(p[180:,:W//2],(1536,318)),p[330:730,int(W*.75)-768:int(W*.75)+768]]).astype(np.uint8))
# ---- 云：一团一团的球堆出来的积云，左上受光、右下在影子里，底是平的 ----
ss0=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); W,H,S=4096,1024,2; r=np.random.default_rng(12); PF=[]; cid=0; ppd=W*S/360.
def cloud(az,el,w,h,tw):
  """az 方位（度，0=正北、往右为正），el 云底仰角，w 半宽、h 高（度），tw 几个鼓包"""
  global cid
  T_=[(c+r.uniform(-.08,.08),r.uniform(.24,.42),r.uniform(.50,.92)) for c in np.linspace(-.62,.62,tw)]; j=int(r.integers(tw//3,tw-tw//3)); T_[j]=(T_[j][0],.40,1.); T_+=[(0.,1.,.36)]
  for c,wd,a in T_:                                    # 每个鼓包一串球：大的在下面和里面，越往上越小
    for k in range(int(26*wd/.35)):
      x=r.uniform(-1,1); t=np.sqrt(max(0,1-x*x)); y=r.random()**.7*t*a; q=h*r.uniform(.15,.30)*(1.1-.45*y)*(.6+.4*t); zq=r.uniform(-.5,1)*h*.22*(1-y*.6); PF.append((az+(c+x*wd)*w,el+y*h*.86+q*.30,zq,q,cid,el,az))
      for j in range(4): b=r.random()*6.283; s_=q*r.uniform(.34,.55); PF.append((az+(c+x*wd)*w+np.cos(b)*q*.80,el+y*h*.86+q*.30+np.sin(b)*q*.72*(1 if np.sin(b)>0 else .3),zq+r.uniform(.1,.7)*q,s_,cid,el,az))
  cid+=1
for c in((-40,5,24,13,6),(22,7,12,6,4),(-82,6,14,8,4),(66,7,17,10,5),(112,5,20,11,5),(158,7,16,9,5),(-150,6,22,12,6),(-114,10,11,5,4),(-8,31,10,3.0,4),(52,27,8,2.4,3),(104,32,11,3.4,4),(-98,29,10,3.2,4),(174,30,11,3.2,4)): cloud(*c)
P=np.array(PF,np.float32); o=np.zeros((H*S,W*S,2),np.float32); ctypes.CDLL(OUT+'/cloud5.so').clouds(W*S,H*S,ctypes.c_float(ppd),ctypes.c_float(H*S/60.),len(P),P.ctypes.data_as(ctypes.c_void_p),o.ctypes.data_as(ctypes.c_void_p))
z=o[...,0]; al=np.clip((o[...,1]-.30)/.40,0,1); al=al*al*(3-2*al); G=lambda a,s:cv2.GaussianBlur(a,(0,0),s); M=(o[...,1]>0).astype(np.float32); nb=lambda a,s:G(a*M,s)/np.maximum(G(M,s),1e-3)
def light(zz,k): gx=cv2.Sobel(zz,cv2.CV_32F,1,0,ksize=3)/8*ppd*k; gy=-cv2.Sobel(zz,cv2.CV_32F,0,1,ksize=3)/8*(H*S/60.)*k; n=1/np.sqrt(1+gx*gx+gy*gy); return (gx*.50-gy*.66+.52)*n
# 明暗以大团为主，小疙瘩只留一点；云底用噪声化开，不是一条硬边
zz=np.where(M>0,z,nb(z,12)); l=.80*light(nb(zz,27),1.05)+.20*light(nb(zz,9),.65); ao=np.clip((nb(zz,5)-nb(zz,44))*.13,-.15,.10); ba=np.zeros((H*S,W*S),np.float32); el_=(H*S-np.arange(H*S)-.5)/(H*S/60.)
for (az,el,w,h) in {(q[6],q[5],0,0) for q in PF}: 
  m=[q for q in PF if q[6]==az and q[5]==el]; hh=max(q[1]+q[3] for q in m)-el; x0,x1=min(q[0]-q[3] for q in m),max(q[0]+q[3] for q in m); i=(np.arange(int((x0+270)*ppd),int((x1+270)*ppd)+1))%(W*S); j0=max(0,int((60-el-hh-1)*(H*S/60.))); j1=min(H*S,int((60-el+2)*(H*S/60.))); ba[j0:j1,i]=np.clip((el_[j0:j1]-el)/hh,0,1)[:,None]
li=np.clip(.20+.44*l+ao*1.1+.22*np.sqrt(ba),0,1); q9=np.random.default_rng(5); ns=sum(cv2.resize(q9.random((int(H*S/k),int(W*S/k/1.8))).astype(np.float32),(W*S,H*S),interpolation=cv2.INTER_CUBIC)*w for k,w in((150,.5),(64,.3),(26,.2))); al=al*ss0(.02,.30,ba+(ns-.5)*.42); al=cv2.resize(al,(W,H),interpolation=cv2.INTER_AREA); li=cv2.resize(li,(W,H),interpolation=cv2.INTER_AREA); ds=cv2.distanceTransform((al>.5).astype(np.uint8),cv2.DIST_L2,5); k4=(ds>9).astype(np.float32); f=G(li*k4,6)/np.maximum(G(k4,6),1e-6); f2=G(li*k4,22)/np.maximum(G(k4,22),1e-9); f3=G(li*(al>.5),12)/np.maximum(G((al>.5).astype(np.float32),12),1e-6); f=np.where(G(k4,6)>.01,f,np.where(G(k4,22)>1e-4,f2,f3)); w4=np.clip((ds-4)/9,0,1); li=li*w4+f*(1-w4)
u8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8); cv2.imwrite(OUT+'/cloud2.png',np.dstack([u8(al),u8(al),u8(li)])); ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); v=ss(.34,.84,li)[...,None]; sky=np.array([.90,.66,.42]); m=ss(.3,.92,al)[...,None]*(np.array([.92,.74,.68])*(1-v)+np.array([1.,1.,1.])*v)+(1-ss(.3,.92,al)[...,None])*sky; m=np.roll(m,W//4+W//8,1); cv2.imwrite(OUT+'/cloud2_prev.jpg',u8(np.vstack([m[300:,:W//2],m[300:,W//2:]])))
print('云',cid,'朵',len(P),'个球','明暗',np.percentile(li[al>.6],[3,25,50,75,97]).round(2))
