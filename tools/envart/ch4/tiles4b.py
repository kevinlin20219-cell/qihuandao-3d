#!/usr/bin/env python3
"""第四章图集补丁（在 tiles4.py 之后跑，改 $OUT/leaf4.png）：云杉枝换成一根根细枝（取自第三章 leaf3.py），粉花换成一簇簇小花堆成的云，木板换成四块手绘木板（取自第二章 veg2.py，颜色收淡一点）"""
import numpy as np, cv2, os
OUT=os.environ.get('OUT','/home/claude/w4n'); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
# ================= 云杉枝 =================
A=cv2.imread(OUT+'/leaf4.png',-1); C=512; S=1024; R=np.random.default_rng(2612); lerp=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
def put(x,y,img): A[y*C:(y+1)*C,x*C:(x+1)*C]=cv2.resize(img,(C,C),interpolation=cv2.INTER_AREA)
def finish(col,al):   # 透明处填邻近颜色，缩小后不出黑边
  m=(al>8).astype(np.uint8); c=col.astype(np.float32)*m[...,None]; w=m.astype(np.float32)
  b=cv2.GaussianBlur(c,(0,0),18)/(cv2.GaussianBlur(w,(0,0),18)[...,None]+1e-3); mean=c.reshape(-1,3).sum(0)/max(1,w.sum()); far=cv2.GaussianBlur(w,(0,0),18)<.02; b[far]=mean; o=np.where(m[...,None]>0,col,b); return np.dstack([np.clip(o,0,255).astype(np.uint8),al])
def line(col,al,p,q,c,w):
  p=(int(p[0]*8),int(p[1]*8)); q=(int(q[0]*8),int(q[1]*8)); cv2.line(col,p,q,[float(v) for v in c],w,cv2.LINE_AA,3); cv2.line(al,p,q,255,w,cv2.LINE_AA,3)
# ---- 云杉枝：根在左、尖在右 ----
col=np.zeros((S,S,3),np.uint8); al=np.zeros((S,S),np.uint8); prof=lambda s: np.interp(s,[0,.10,.28,.55,.85,1],[.30,.72,1.,.80,.36,.10]); T=[]
for k in range(30):
  for sg in(-1,1): s=.02+.95*(k+R.uniform(-.25,.25))/30; T.append((max(.01,s),sg))
T.sort(key=lambda q:q[0]+R.uniform(-.03,.03))
line(col,al,(6,S/2),(S*.95,S/2),(40,58,66),15)
for s,sg in T:
  L=430*prof(s)*R.uniform(.80,1.10); an=np.deg2rad(np.interp(s,[0,1],[52,20])+R.uniform(-9,9)); o=np.array([12+s*(S-90),S/2+sg*3.]); d0=np.array([np.cos(an),sg*np.sin(an)]); n=int(L/8)+3; bend=R.uniform(.10,.30)*sg; pts=[o]; d=d0.copy()
  for j in range(n): th=-bend/n; d=np.array([d[0]*np.cos(th)-d[1]*np.sin(th),d[0]*np.sin(th)+d[1]*np.cos(th)]); pts.append(pts[-1]+d*(L/n))
  P=np.array(pts); tone=R.uniform(-.12,.12)
  sh=np.zeros((S,S),np.uint8); cv2.polylines(sh,[np.round((P+[-5,9])*8).astype(np.int32)],False,255,34,cv2.LINE_AA,3); sh=cv2.GaussianBlur(sh,(0,0),7).astype(np.float32)/255*.26; col[:]=(col*(1-sh[...,None])).astype(np.uint8)      # 枝和枝之间压一道影
  line(col,al,P[0],P[-2],(48,70,70),5)
  for j in range(1,len(P)):
    t=j/(len(P)-1); dd=P[j]-P[j-1]; dd/=np.hypot(*dd)+1e-6
    for q in(-1,1,-1,1):
      a=q*np.deg2rad(R.uniform(22,50)); v=np.array([dd[0]*np.cos(a)-dd[1]*np.sin(a),dd[0]*np.sin(a)+dd[1]*np.cos(a)]); ln=R.uniform(26,42)*(1-.35*t); lit=np.clip(.22+.50*t+.20*(1 if q*sg<0 else -.4)+tone+R.uniform(-.14,.14),0,1); c=lerp((58,88,48),(112,162,96),lit); line(col,al,P[j],P[j]+v*ln,c,7)
put(3,0,finish(col,al))
_im=A.astype(np.float32)/255; im=_im[...,2::-1].copy(); al=_im[...,3].copy(); A=2048; CLP=512; SH=4; F=16
def clear(x0,y0,w,h): al[y0:y0+h,x0:x0+w]=0
def poly(P,col,a=1.):
  P=np.asarray(P,float); x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(P.max(0)).astype(int)+2,A)
  if x1<=x0 or y1<=y0: return
  m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.round((P-[x0,y0])*F).astype(np.int32)],255,cv2.LINE_AA,SH); m=m.astype(np.float32)/255*a; k=m[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-k)+k*np.asarray(col,np.float32); al[y0:y1,x0:x1]=np.maximum(al[y0:y1,x0:x1],m)
def ell(x,y,rx,ry,a,col,al_=1.,n=14): t=np.arange(n)*6.2832/n; c,s=np.cos(a),np.sin(a); u,v=rx*np.cos(t),ry*np.sin(t); poly(np.stack([x+u*c-v*s,y+u*s+v*c],1),col,al_)
def inside(P,x0,y0,m=5): P=np.asarray(P); return P[...,0].min()>x0+m and P[...,0].max()<x0+CLP-m and P[...,1].min()>y0+m and P[...,1].max()<y0+CLP-m
# —— 樱花：一簇簇小花堆成的云，边缘散、有透光孔，不描边
r=np.random.default_rng(71); ox,oy=2*CLP,3*CLP; clear(ox,oy,CLP,CLP); cl=[]
for k in range(15): a=k*2.4+r.uniform(-.3,.3); q=np.sqrt((k+.3)/15)*158; cl.append((ox+256+np.cos(a)*q,oy+256+np.sin(a)*q*.90,r.uniform(44,66)*(1.12-.35*q/158)))
def blo(x,y,s,c,rot): 
  for k in range(5): a=rot+k*1.2566; ell(x+np.cos(a)*s*.52,y+np.sin(a)*s*.52,s*.54,s*.40,a,c*(1.03 if k%2 else .97),1,9)
for x,y,q in cl: ell(x,y,q*.86,q*.80,0,hexc('#e88fb2'),1,20)
for pas in range(3):
  for x,y,q in sorted(cl,key=lambda c:c[1]+r.normal(0,30),reverse=True):
    for k in range((13,12,9)[pas]):
      a=r.random()*6.283; d=q*np.sqrt(r.random())*(1.12,1.0,.80)[pas]; px,py=x+np.cos(a)*d,y+np.sin(a)*d-(0,3,q*.20)[pas]; s=r.uniform(14.,22.); up=np.clip(.5-(py-y)/q*.5-(py-oy-256)/900,0,1)
      c=[hexc('#e695b6'),hexc('#f6b3cc'),hexc('#ffdce7')][pas]*(1-up*.35)+[hexc('#f3a5c3'),hexc('#ffc7d9'),hexc('#fff0f3')][pas]*up*.35
      if inside([(px-s*1.3,py-s*1.3),(px+s*1.3,py+s*1.3)],ox,oy): ell(px+1.5,py+3.,s*1.12,s*1.12,0,hexc('#cf6f97'),.34 if np.hypot(px-ox-256,py-oy-256)<205 else 0.,12); blo(px,py,s,c,r.random()*6)
      if pas==2 and k%2==0: ell(px,py,3.0,3.0,0,hexc('#f3bf73'))
for k in range(46):   # 边上散开的单朵
  a=r.random()*6.283; d=r.uniform(196,236); px,py=ox+256+np.cos(a)*d,oy+256+np.sin(a)*d*.92; s=r.uniform(7,10)
# —— 木板：四块手绘木板（顺着木纹流动的长线、节疤、磨亮的边），代替原来条形码一样的细纹
r=np.random.default_rng(73); ox,oy=CLP,3*CLP; yy_,xx_=np.mgrid[0:512,0:128].astype(np.float32)
def wn(sx,sy,seed,o=3):
  q=np.random.default_rng(seed); a=np.zeros((512,128),np.float32); g=1.; s=0
  for k in range(o): m=q.random((max(3,int(512/sy*2**k))+2,max(3,int(128/sx*2**k))+2)).astype(np.float32); a+=g*cv2.resize(m,(128,512),interpolation=cv2.INTER_CUBIC); s+=g; g*=.5
  return a/s
for k in range(4):
  base=hexc(['#9a7450','#b38c60','#86664a','#a98056'][k]); kn=[(r.uniform(30,98),r.uniform(60,450),r.uniform(7,12)) for _ in range([1,2,1,1][k])]; wx=xx_+16*(wn(90,260,k+1,2)-.5)
  for x,y,q in kn: d2=((xx_-x)/2.0)**2+((yy_-y)/5.2)**2; wx=wx+(xx_-x)*1.5*np.exp(-d2/(q*q*.8))   # 木纹绕着节疤走
  ph=wx/27.+.9*wn(70,300,k+9,2); g1=np.abs(((ph%1)+1)%1-.5)*2; ln=ss(.84,.98,g1)*(.15+.75*wn(50,170,k+20,2)); g2=np.abs(((ph*2.7+.3)%1)-.5)*2; tone=.90+.22*(wn(50,200,k+30,3)-.5)*2*.6
  c=base*np.ones((512,128,3),np.float32)*tone[...,None]; c*=(1-.30*ln-.03*ss(.8,1,g2))[...,None]
  for x,y,q in kn: d=np.hypot((xx_-x),(yy_-y)*.72)/q; c*=(1-.42*ss(1.15,.55,d)+.10*ss(.25,.0,np.abs(d-1.35)))[...,None]
  e=np.minimum(xx_,127-xx_)+2.5*(wn(20,26,k+40,2)-.5)*2; c=c*(1+.24*(ss(9,5,e)*ss(1.5,4.,e)))[...,None]; c*=(1-.55*ss(3.2,.6,e))[...,None]; c*=(1-.16*ss(40,0,np.minimum(yy_,511-yy_)))[...,None]
  im[oy:oy+512,ox+k*128:ox+k*128+128]=np.clip(c,0,1)
al[oy:oy+512,ox:ox+512]=1
# 透明处补上邻近的颜色，缩小以后不出黑边（只补粉花这一格）
g=np.s_[3*CLP:4*CLP,2*CLP:3*CLP]; a=al[g]; so=(a>.9).astype(np.float32); f=im[g].copy(); done=so[...,None]
for s in(1,2,4,8,16,40): w=cv2.GaussianBlur(so,(0,0),s)[...,None]+1e-5; b=cv2.GaussianBlur(im[g]*so[...,None],(0,0),s)/w; f=np.where(done>.5,f,b); done=np.maximum(done,(w>.02)*1.)
im[g]=f; cv2.imwrite(OUT+'/leaf4.png',(np.concatenate([np.clip(im,0,1)[...,::-1],al[...,None]],-1)*255+.5).astype(np.uint8))
prev=np.clip(im*al[...,None]+(1-al[...,None])*np.array([.55,.6,.65]),0,1)[...,::-1]*255; cv2.imwrite(OUT+'/leaf4b_prev.jpg',cv2.resize(np.hstack([prev[:512,1536:],prev[1536:,1024:1536],prev[1536:,512:1024]]),(1500,500)))
def noise(n,f,o=4):
  z=np.zeros((n,n),np.float32); a=1;t=0
  for k in range(o): m=f*2**k; g=R.random((m,m)).astype(np.float32); g=np.pad(g,2,mode='wrap'); z+=a*cv2.warpAffine(g,np.float32([[n/m,0,-2*n/m+n/m/2],[0,n/m,-2*n/m+n/m/2]]),(n,n),flags=cv2.INTER_CUBIC); t+=a; a*=.55
  return z/t
# ================= 地面 =================
d=cv2.imread(OUT+'/det0.png'); K=1024; n=lambda f,o=4:(lambda z:(z-z.mean())/z.std())(noise(K,f,o))
soil=.50+.070*n(3,5)+.046*n(17,4)+.030*n(90,2)
def wrap(cx,cy,rad): return [(cx+i*K,cy+j*K) for i in(-1,0,1) for j in(-1,0,1) if -rad<cx+i*K<K+rad and -rad<cy+j*K<K+rad]
H=np.zeros((K,K),np.float32)                                                 # 土疙瘩：低矮的小鼓包，统一从左上受光
for _ in range(900):
  r_=R.uniform(4,17); cx,cy=R.random(2)*K; h=R.uniform(.25,1.)*(-1 if R.random()<.35 else 1)
  for a,b in wrap(cx,cy,r_*3):
    x0,x1,y0,y1=int(max(0,a-3*r_)),int(min(K,a+3*r_)),int(max(0,b-3*r_)),int(min(K,b+3*r_)); yy,xx=np.mgrid[y0:y1,x0:x1]; H[y0:y1,x0:x1]+=h*r_*.16*np.exp(-((xx-a)**2+((yy-b)*R.uniform(.9,1.3))**2)/r_**2)
gx=np.roll(H,-1,1)-np.roll(H,1,1); gy=np.roll(H,-1,0)-np.roll(H,1,0); soil+=np.clip(-(gx+gy)*.27,-.18,.18)
for _ in range(250):                                                          # 石子：一半埋在土里，左上亮、右下暗，外面一小圈影
  a_=R.choice([R.uniform(3,7),R.uniform(7,15)],p=[.66,.34]); b_=a_*R.uniform(.58,.9); th=R.random()*3.14; cx,cy=R.random(2)*K; ba=R.uniform(.52,.76)
  for a,b in wrap(cx,cy,a_*3):
    x0,x1,y0,y1=int(max(0,a-3*a_)),int(min(K,a+3*a_)),int(max(0,b-3*a_)),int(min(K,b+3*a_)); yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); u=(xx-a)*np.cos(th)+(yy-b)*np.sin(th); w=(yy-b)*np.cos(th)-(xx-a)*np.sin(th); q=np.hypot(u/a_,w/b_)
    su=(xx-a-a_*.28)*np.cos(th)+(yy-b-a_*.34)*np.sin(th); sw=(yy-b-a_*.34)*np.cos(th)-(xx-a-a_*.28)*np.sin(th); s_=np.clip(1.45-np.hypot(su/a_,sw/b_),0,1); soil[y0:y1,x0:x1]*=1-.42*np.clip(s_*1.6,0,1); m=np.clip((1.02-q)*a_*.7,0,1); lit=ba+.17*np.clip(-((xx-a)+(yy-b))/(a_*1.5),-1,1)-.05*q; soil[y0:y1,x0:x1]=soil[y0:y1,x0:x1]*(1-m)+lit*m
for _ in range(46):                                                           # 几片枯叶、几根草梗，很淡
  cx,cy=R.random(2)*K; th=R.random()*3.14; l_=R.uniform(6,12)
  for a,b in wrap(cx,cy,14): t=np.zeros((K,K),np.uint8) if False else None; cv2.ellipse(soil,(int(a),int(b)),(int(l_),max(2,int(l_*.36))),np.degrees(th),0,360,float(R.uniform(.36,.44)),-1,cv2.LINE_AA)
soil=np.clip(soil,.12,.92); B=d[...,0].astype(np.float32); bl=cv2.medianBlur(d[...,0],31).astype(np.float32); ln=np.clip((bl-B-6)/16,0,1); B2=bl*.72+B*.28+n(60,3)*5                     # 岩面：等粗的黑线抹掉八成
d[...,1]=(soil*255).astype(np.uint8); d[...,0]=cv2.GaussianBlur(B2,(0,0),.8).clip(0,255).astype(np.uint8); cv2.imwrite(OUT+'/det4.png',d)
