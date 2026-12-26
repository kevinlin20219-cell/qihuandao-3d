#!/usr/bin/env python3
"""第三章自己的枝叶图集和地面细节（在共用的 leaf.png / det0.png 上改几格）→ site/models/ch3_env/leaf.webp、det0.webp。
改动：云杉枝（一根根细枝、细针簇，不再是羽毛）、羽状蕨、睡莲叶脉、樱花花心、阔叶降反差；土面去掉蚯蚓细线、石子有明暗；岩面去掉等粗黑线。先跑 tiles.py（给 $OUT/leaf.png、det0.png）。"""
import numpy as np, cv2, os
OUT=os.environ.get('OUT','/home/claude/w3'); D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/models/ch3_env'); R=np.random.default_rng(2612)
A=cv2.imread(OUT+'/leaf.png',-1); C=512; S=1024
lerp=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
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
  L=430*prof(s)*R.uniform(.80,1.10); an=np.deg2rad(np.interp(s,[0,1],[66,26])+R.uniform(-6,6)); o=np.array([12+s*(S-90),S/2+sg*3.]); d0=np.array([np.cos(an),sg*np.sin(an)]); n=int(L/8)+3; bend=R.uniform(.10,.30)*sg; pts=[o]; d=d0.copy()
  for j in range(n): th=-bend/n; d=np.array([d[0]*np.cos(th)-d[1]*np.sin(th),d[0]*np.sin(th)+d[1]*np.cos(th)]); pts.append(pts[-1]+d*(L/n))
  P=np.array(pts); tone=R.uniform(-.12,.12)
  sh=np.zeros((S,S),np.uint8); cv2.polylines(sh,[np.round((P+[-5,9])*8).astype(np.int32)],False,255,34,cv2.LINE_AA,3); sh=cv2.GaussianBlur(sh,(0,0),7).astype(np.float32)/255*.46; col[:]=(col*(1-sh[...,None])).astype(np.uint8)      # 枝和枝之间压一道影
  line(col,al,P[0],P[-2],(48,70,70),5)
  for j in range(1,len(P)):
    t=j/(len(P)-1); dd=P[j]-P[j-1]; dd/=np.hypot(*dd)+1e-6
    for q in(-1,1,-1,1):
      a=q*np.deg2rad(R.uniform(22,50)); v=np.array([dd[0]*np.cos(a)-dd[1]*np.sin(a),dd[0]*np.sin(a)+dd[1]*np.cos(a)]); ln=R.uniform(26,42)*(1-.35*t); lit=np.clip(.22+.50*t+.20*(1 if q*sg<0 else -.4)+tone+R.uniform(-.14,.14),0,1); c=lerp((52,86,42),(140,196,120),lit); line(col,al,P[j],P[j]+v*ln,c,7)
put(3,0,finish(col,al))
# ---- 羽状蕨：小叶一片片分开，尖在上 ----
col=np.zeros((S,S,3),np.uint8); al=np.zeros((S,S),np.uint8); np_=19
for k in range(np_-1,-1,-1):
  s=.10+.88*k/(np_-1)
  for sg in(-1,1):
    y0=S-30-s*(S-70); L=300*np.interp(s,[.1,.35,.7,1.],[.62,1.,.66,.08])*R.uniform(.9,1.08); an=np.deg2rad(np.interp(s,[0,1],[14,52])+R.uniform(-4,4)); d=np.array([sg*np.cos(an),-np.sin(an)]); nr=np.array([-d[1],d[0]]); m=max(3,int(L/17)); tone=R.uniform(-.1,.1); line(col,al,(S/2,y0),(S/2+d[0]*L*.94,y0+d[1]*L*.94+.03*L),(52,96,72),4)
    for j in range(m):
      t=(j+.6)/m; c0=np.array([S/2,y0])+d*L*t+[0,.03*L*t*t]; ll=36*(1-.62*t)*np.interp(s,[0,.5,1],[1.,1.,.55])
      for q in(-1,1):
        a2=np.arctan2(*(d*.55+nr*q)[::-1]); e=c0+np.array([np.cos(a2),np.sin(a2)])*ll*.52; lit=np.clip(.30+.40*t+.16*(1 if q*sg<0 else -1)+tone+R.uniform(-.1,.1),0,1); c=[float(v) for v in lerp((38,88,54),(108,190,132),lit)]; ax=(max(3,int(ll*.60*8)),max(2,int(ll*.23*8)))
        cv2.ellipse(col,(int(e[0]*8),int(e[1]*8)),ax,np.degrees(a2),0,360,c,-1,cv2.LINE_AA,3); cv2.ellipse(al,(int(e[0]*8),int(e[1]*8)),ax,np.degrees(a2),0,360,255,-1,cv2.LINE_AA,3)
line(col,al,(S/2,S-8),(S/2,60),(60,112,92),9); put(2,1,finish(col,al))
# ---- 睡莲叶：深浅斑、细叶脉、边上一点红褐 ----
q=A[2*C:3*C,2*C:3*C]; al=cv2.resize(q[...,3],(S,S),interpolation=cv2.INTER_LINEAR); yy,xx=np.mgrid[0:S,0:S].astype(np.float32); cx=cy=S/2; r=np.hypot(xx-cx,yy-cy)/(S*.46)
def noise(n,f,o=4):
  z=np.zeros((n,n),np.float32); a=1;t=0
  for k in range(o): m=f*2**k; g=R.random((m,m)).astype(np.float32); g=np.pad(g,2,mode='wrap'); z+=a*cv2.warpAffine(g,np.float32([[n/m,0,-2*n/m+n/m/2],[0,n/m,-2*n/m+n/m/2]]),(n,n),flags=cv2.INTER_CUBIC); t+=a; a*=.55
  return z/t
n1,n2=noise(S,5),noise(S,22,3); ba=(np.array((58,118,72),np.float32)*(1-np.clip(r,0,1)[...,None])+np.array((86,158,104),np.float32)*np.clip(r,0,1)[...,None])*(.74+.55*n1[...,None])*(.90+.20*n2[...,None]); rim=np.clip((r+.10*(n1-.5)-.90)/.10,0,1)[...,None]; col=ba*(1-rim*.55)+np.array((62,84,128),np.float32)*rim*.55; v=np.zeros((S,S),np.uint8)
for k in range(17):
  a=k*6.2832/17+.21+R.uniform(-.06,.06); p=np.array([cx,cy]); d=np.array([np.cos(a),np.sin(a)]); e=p+d*S*.42
  cv2.line(v,(int(p[0]*8),int(p[1]*8)),(int(e[0]*8),int(e[1]*8)),150,4,cv2.LINE_AA,3)
  for u in(.45,.66,.84):
    for sg in(-1,1): a2=a+sg*.40; g=p+d*S*.42*u; h=g+np.array([np.cos(a2),np.sin(a2)])*S*.15*(1.1-u*.5); cv2.line(v,(int(g[0]*8),int(g[1]*8)),(int(h[0]*8),int(h[1]*8)),105,3,cv2.LINE_AA,3)
v=cv2.GaussianBlur(v,(0,0),1.6).astype(np.float32)[...,None]/255; col=col*(1-v*.55)+np.array((128,196,150),np.float32)*v*.55; put(2,2,finish(col.clip(0,255).astype(np.uint8),al))
# ---- 樱花：花心原来是黄色，夜里乘上蓝光变成黑点；改成浅粉 ----
q=A[3*C:4*C,2*C:3*C].astype(np.float32); b,g,r_=q[...,0],q[...,1],q[...,2]; ye=np.clip((np.minimum(g,r_)-b-6)/30,0,1)[...,None]; ye=cv2.GaussianBlur(cv2.dilate(ye,np.ones((3,3))),(0,0),1.)[...,None]; q[...,:3]=q[...,:3]*(1-ye)+np.array((226,206,250),np.float32)*ye
lu=q[...,:3].mean(-1,keepdims=True); q[...,:3]=np.where(lu<165,q[...,:3]*(165/np.maximum(lu,40))**.8,q[...,:3]).clip(0,255); A[3*C:4*C,2*C:3*C]=q.astype(np.uint8)
# ---- 阔叶、灌木：降反差，不再是一团拉花 ----
for x,y,k in((0,0,.46),(1,0,.46),(2,0,.40),(1,1,.10)):
  q=A[y*C:(y+1)*C,x*C:(x+1)*C].astype(np.float32); w=q[...,3:]/255; bl=cv2.GaussianBlur(q[...,:3]*w,(0,0),17)/(cv2.GaussianBlur(w,(0,0),17)[...,None]+1e-3); q[...,:3]=np.where(w>.02,q[...,:3]*(1-k)+bl*k,q[...,:3]); yy=np.linspace(1.10,.86,C)[:,None,None]; q[...,:3]=(q[...,:3]*yy).clip(0,255); A[y*C:(y+1)*C,x*C:(x+1)*C]=q.astype(np.uint8)
cv2.imwrite(OUT+'/leaf3.png',A); cv2.imwrite(D+'/leaf.webp',A,[cv2.IMWRITE_WEBP_QUALITY,86])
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
gr=np.full((K,K),112,np.uint8); gr=cv2.add(gr,(n(4,4)*9).astype(np.int8),dtype=cv2.CV_8U)                                                       # 草地底子：一笔一笔的短草，后画的压在先画的上面，根暗尖亮
for _ in range(5200):
  cx,cy=R.random(2)*K; l_=R.uniform(26,64); th=R.normal(-1.57,.75); bd=R.uniform(-.5,.5); w=int(R.integers(3,8)); v=R.uniform(-1,1); P_=np.array([[cx+np.cos(th+bd*t)*l_*t,cy+np.sin(th+bd*t)*l_*t] for t in(0,.35,.7,1)])
  for a,b in((0,0),(K,0),(-K,0),(0,K),(0,-K)):
    Q_=P_+[a,b]
    if Q_.max(0)[0]<-9 or Q_.min(0)[0]>K+9 or Q_.max(0)[1]<-9 or Q_.min(0)[1]>K+9: continue
    q8=np.round(Q_*8).astype(np.int32); cv2.polylines(gr,[q8+[10,14]],False,float(70),w+2,cv2.LINE_AA,3); cv2.line(gr,tuple(map(int,q8[0])),tuple(map(int,q8[1])),float(98+16*v),w,cv2.LINE_AA,3); cv2.line(gr,tuple(map(int,q8[1])),tuple(map(int,q8[2])),float(128+20*v),max(2,w-1),cv2.LINE_AA,3); cv2.line(gr,tuple(map(int,q8[2])),tuple(map(int,q8[3])),float(162+24*v),max(1,w-3),cv2.LINE_AA,3)
d[...,2]=cv2.GaussianBlur(gr,(0,0),.8)
soil=np.clip(soil,.12,.92); B=d[...,0].astype(np.float32); bl=cv2.medianBlur(d[...,0],31).astype(np.float32); ln=np.clip((bl-B-6)/16,0,1); B2=bl*.72+B*.28+n(60,3)*5                     # 岩面：等粗的黑线抹掉八成
d[...,1]=(soil*255).astype(np.uint8); d[...,0]=cv2.GaussianBlur(B2,(0,0),.8).clip(0,255).astype(np.uint8); cv2.imwrite(OUT+'/det3.png',d); cv2.imwrite(D+'/det0.webp',d,[cv2.IMWRITE_WEBP_QUALITY,80])
bg=np.full(A.shape[:2]+(3,),(90,60,40),np.uint8); w=A[...,3:]/255.; o=(A[...,:3]*w+bg*(1-w)).astype(np.uint8); cv2.imwrite(OUT+'/leaf3_prev.jpg',np.hstack([cv2.resize(o,(1100,1100),interpolation=cv2.INTER_AREA),np.vstack([cv2.cvtColor(cv2.resize(d[...,1],(550,550)),cv2.COLOR_GRAY2BGR),cv2.cvtColor(cv2.resize(d[...,0],(550,550)),cv2.COLOR_GRAY2BGR)])]))
print('leaf',os.path.getsize(D+'/leaf.webp')//1024,'det0',os.path.getsize(D+'/det0.webp')//1024)
