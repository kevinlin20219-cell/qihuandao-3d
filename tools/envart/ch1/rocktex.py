#!/usr/bin/env python3
"""第一章自己的岩石贴图 rockn.webp（12-26 严格评审第 3 轮以后重画）：凿出来似的大小石面、少数几道深裂缝、棱上磕亮的小缺口、清楚的石粒。
原来那张是一圈圈发亮的软网纹，近看像皮肤皱褶、像大理石。1024²，四边可平铺；R 横向坡度、G 竖向坡度、B 明暗（平均约 .63，着色器按这个数调的）。"""
import numpy as np, cv2, os
K=1024; HERE=os.path.dirname(os.path.abspath(__file__)); MX,MY=9.,7.2
def pn(per,seed,oct=4,g=.55,n=K):
  r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); a=1;t=0
  for k in range(oct):
    m=per*2**k; q=r.random((m,m)).astype(np.float32)*2-1; q=np.pad(q,3,mode='wrap'); s=n/m
    o+=a*cv2.warpAffine(q,np.float32([[s,0,-3*s+s/2],[0,s,-3*s+s/2]]),(n,n),flags=cv2.INTER_CUBIC); t+=a; a*=g
  return o/t*1.5
blur=lambda a,s:cv2.GaussianBlur(np.tile(a.astype(np.float32),(3,3)),(0,0),s)[K:2*K,K:2*K]
yy,xx=np.mgrid[0:K,0:K].astype(np.float32)/K
U=(xx+pn(4,11,4)*.020)%1; V=(yy+pn(4,12,4)*.024)%1
def facets(n,seed,tilt,asp,up,q_=.045):   # 许多歪着的平面取最低的那个：面与面之间是一道道实在的棱，不是一圈软边
  q=np.random.default_rng(seed); H=np.full((K,K),9e9,np.float32); S=np.full((K,K),9e9,np.float32); L=np.zeros((K,K),np.int32)
  P=[]
  while len(P)<n:
    c=q.random(2)
    if all(np.hypot((c[0]-a+.5)%1-.5,(c[1]-b+.5)%1-.5)>.62/np.sqrt(n) for a,b in P): P.append(tuple(c))
  for i,(a,b) in enumerate(P):
    du=((U-a+.5)%1-.5)*MX/asp; dv=((V-b+.5)%1-.5)*MY*asp; th=q.uniform(0,6.283); ax,ay=np.cos(th)*tilt*q.uniform(.4,1.),np.sin(th)*tilt*q.uniform(.4,1.)+up
    h=(du*du+dv*dv)*q_+np.maximum(np.abs(du),np.abs(dv))*(.05+q_*.3)+ax*du+ay*dv+q.uniform(-.06,.06)
    c=h<H; S=np.where(c,H,np.minimum(S,h)); H=np.where(c,h,H); L[c]=i
  return H,S-H,L
def ridge(n,seed,tilt,asp,up,q_=.045):
  H,gap,L=facets(n,seed,tilt,asp,up,q_); q=np.random.default_rng(seed+7); t=q.normal(0,1,n)[L]; T=np.tile(L,(3,3)); e=((T!=np.roll(T,1,0))|(T!=np.roll(T,1,1))).astype(np.uint8); return H,t,cv2.distanceTransform(1-e,cv2.DIST_L2,5)[K:2*K,K:2*K]*(MX/K)
h1,t1,d1=ridge(12,403,.42,1.30,-.06); h2,t2,d2=ridge(44,404,.34,1.2,-.04,.10); h3,t3,d3=ridge(150,405,.30,1.1,0,.3); m2=np.clip(pn(3,61,2)*2.2+.45,0,1); m3=np.clip(pn(4,62,2)*2.6-.15,0,1)
H=blur(h1,2.4)*1.75+blur(h2,1.8)*.75*m2+blur(h3,1.2)*.34*m3   # 大面套小面；小面只出现在一部分地方，留出安静的平面
# 裂缝：只挑大石面交界里的一两成，有粗有细、断断续续；其余交界只是一道折线
k1=np.clip(pn(3,55,3)*3.2-.75,0,1); w1=.014+.030*np.clip(pn(6,56,2)+.35,0,1); crk=np.clip(1-d1/w1,0,1)*k1
k2=np.clip(pn(5,57,2)*3.0-1.35,0,1); crk=np.maximum(crk,np.clip(1-d2/.016,0,1)*k2*.8); H-=.060*blur(crk,1.2)
# 棱上的磕口：靠近折线、噪声挑出来的一小片往里削
chp=np.clip(1-d1/.20,0,1)*np.clip(pn(22,58,2)*3-1.0,0,1); H-=.026*blur(chp,1.6)
grain=pn(64,71,4,.72); med=pn(18,72,3,.6); pits=np.clip(pn(90,73,2)-.72,0,1)*1.8
H+=.014*med+.0040*grain-.010*blur(pits,.8)
W=np.pad(H,1,mode='wrap'); gu=(W[1:-1,2:]-W[1:-1,:-2])/2*K/MX; gv=(W[2:,1:-1]-W[:-2,1:-1])/2*K/MY; gu,gv=[.62*np.tanh(g/.62) for g in(gu,gv)]
cav=np.clip((blur(H,5)-H)*3.0,0,1)*.4+np.clip((blur(H,24)-H)*1.6,0,1)*.5; edge=np.clip(1-d1/.045,0,1)*(1-np.clip(k1*2,0,1))*np.clip(pn(16,59,2)*1.6+.25,0,1)
B=.635+.030*t1+.016*t2*m2-.24*cav-.26*blur(crk,.9)+.070*blur(edge,1.2)+.060*grain*.9+.055*med-.10*blur(pits,.7)+.045*pn(3,74,3); B=np.clip(B+.63-B.mean(),.22,1)
u8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8); im=np.stack([u8(B),u8(np.clip(gv*.42,-1,1)*.5+.5),u8(np.clip(gu*.42,-1,1)*.5+.5)],-1)
cv2.imwrite(HERE+'/../../../site/models/ch1_env/rockn.webp',im,[cv2.IMWRITE_WEBP_QUALITY,90])
nz=1/np.sqrt(1+gu**2+gv**2); l=np.array([.55,.50,.67]); li=np.clip((-gu*l[0]-gv*l[1]+l[2])*nz,0,1); cv2.imwrite('/tmp/rockn_prev.jpg',np.tile((np.clip(B*(.30+.95*li),0,1)*255).astype(np.uint8)[::-1],(1,2))); print('坡度',np.percentile(np.abs(gu),[50,95]).round(2),'亮度',B.mean().round(3),B.std().round(3))
