#!/usr/bin/env python3
"""第一章自己的模型 → $OUT/own_models.bin。用 ../veg.py 里的建模函数（只取函数，不改它），顶点格式一样。
elder：入口和空地两侧的古树（树干位置、粗细和碰撞圆柱一致：1 倍大小时半径约 0.95 米，板根伸到 1.6 米）；elderF 远处用；paver：石板；ivy：石头上垂下来的藤"""
import numpy as np, struct, json, os, sys, re
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w_ch1')
src=open(HERE+'/../veg.py').read(); exec(src[:src.index("RS=[(1,.72,.86)")])  # 只执行函数定义
VINE=WI; bu0,bv0,bu1,bv1=BARK
def trunk(b,pts,rad,sides,rep=4,ao=None,wind=None,lobes=0.,ph=0.,buv=BARK):
  """粗树干：树皮横向镜像重复 rep 次、竖向整根一段（不来回翻，不会压出横纹）；lobes = 树干截面起伏"""
  u0,v0,u1,v1=buv; pts=np.asarray(pts,float); m=len(pts); tg=nz(np.gradient(pts,axis=0)); s0=nz(np.cross(tg[0],[.3,.1,1.])); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]); ao=np.ones(m) if ao is None else ao; wind=np.zeros(m) if wind is None else wind
  a=np.arange(sides+1)*6.2831853/sides; P=[];Nn=[];U=[];Cc=[]
  for k in range(m):
    s0=nz(s0-tg[k]*(s0@tg[k])); t0=np.cross(tg[k],s0); d=np.cos(a)[:,None]*s0+np.sin(a)[:,None]*t0; lb=lobes*max(0,1-L[k]/6)*(np.cos(a*5+ph)*.6+np.cos(a*3+ph*2)*.4); P.append(pts[k]+d*(rad[k]*(1+lb))[:,None]); gr=-lobes*max(0,1-L[k]/6)*(-np.sin(a*5+ph)*3.-np.sin(a*3+ph*2)*1.2); Nn.append(nz(d+gr[:,None]*(-np.sin(a)[:,None]*s0+np.cos(a)[:,None]*t0)))
    q=np.arange(sides+1)/sides*rep; q=np.abs((q+1)%2-1); vv=L[k]/max(L[-1],2.4); U.append(np.stack([u0+(u1-u0)*q,np.full(sides+1,v0+(v1-v0)*vv)],1)); Cc.append(np.stack([np.clip(ao[k]*(1+1.6*lb),.1,1),np.full(sides+1,wind[k]),np.full(sides+1,.5),np.zeros(sides+1)],1))
  I=[]
  for k in range(m-1):
    for j in range(sides): c=k*(sides+1)+j; q=c+sides+1; I+=[[c,q,c+1],[c+1,q,q+1]]
  b.add(np.concatenate(P),np.concatenate(Nn),np.concatenate(U),np.concatenate(Cc),I)
def bole(b,pts,rad,ys,ao,lobes,seed,rep=5,spr=4):
  """主干：截面 5 道棱，树皮重复 5 次，接缝正好落在凹槽里（不用镜像，免得树皮上出现对称的「脸」）；竖向每 2.4 米一段，相邻两道错开半段"""
  r=np.random.default_rng(seed+99); u0,v0,u1,v1=BARK; m=len(ys); s0=np.array([1.,0,0]); t0=np.array([0,0,1.]); fl=r.random(rep)<.5; q3=r.random()*6
  for w in range(rep):
    a=(w*spr+np.arange(spr+1))*6.2831853/(rep*spr); P=[];Nn=[];U=[];Cc=[]; uu=np.arange(spr+1)/spr; uu=1-uu if fl[w] else uu
    for k in range(m):
      f=lobes*np.clip(1-(ys[k]-.2)/5.5,.18,1); lb=f*(-np.cos(5*a)*.7+np.cos(a*3+q3)*.35); d=np.cos(a)[:,None]*s0+np.sin(a)[:,None]*t0; tt=-np.sin(a)[:,None]*s0+np.cos(a)[:,None]*t0; g=f*(np.sin(5*a)*3.5-np.sin(a*3+q3)*1.05)
      P.append(pts[k]+d*(rad[k]*(1+lb))[:,None]); Nn.append(nz(d-g[:,None]*tt)); vv=(ys[k]+(4.8 if w%2 else 6.))/2.4; vv=np.abs((vv+1)%2-1); U.append(np.stack([u0+(u1-u0)*uu,np.full(spr+1,v0+(v1-v0)*vv)],1)); Cc.append(np.stack([np.clip(ao[k]*(1+2.6*lb),.08,1),np.zeros(spr+1),np.full(spr+1,.5),np.zeros(spr+1)],1))
    I=[]
    for k in range(m-1):
      for j in range(spr): c=k*(spr+1)+j; q=c+spr+1; I+=[[c,q,c+1],[c+1,q,q+1]]
    b.add(np.concatenate(P),np.concatenate(Nn),np.concatenate(U),np.concatenate(Cc),I)
def strand(b,o,L,w,a,r,ao=.42):
  """一挂垂藤，两段，稍微弯"""
  d=np.array([np.cos(a),0,np.sin(a)]); u0,v0,u1,v1=VINE; n=np.array([-d[2],.25,d[0]]); P=[];U=[];Cc=[]; fl=r.random()<.5; f=r.uniform(.55,1.)
  for j,t in enumerate((0,.45,1)): c=np.array(o)+np.array([0,-L*t,0])+n*.12*L*np.sin(t*2.6)*r.uniform(-.5,.5); P+=[c-d*w/2,c+d*w/2]; q=(u1,u0) if fl else (u0,u1); U+=[(q[0],v0+(v1-v0)*t*f),(q[1],v0+(v1-v0)*t*f)]; Cc+=[[ao+.2*t,.10+.8*t,r.random(),1]]*2
  b.add(P,nz(np.array([d[2]*.2,1.,-d[0]*.2])),U,Cc,[[0,2,1],[1,2,3],[2,4,3],[3,4,5]])
def elder(seed,far=False):
  """古树：板根、粗干、五六米处分叉，伞形大冠，枝下挂藤"""
  r=np.random.default_rng(seed); b=B(); lean=np.array([r.uniform(-.35,.35),0,r.uniform(-.35,.35)]); fork=np.array([0,5.2,0])+lean; ph=r.random()*6
  ys=np.array([-.4,0,.6,1.2,2.4,3.6,4.8,5.2]) if not far else np.array([-.5,1.,5.2]); P=np.stack([np.interp(ys,[0,2.4,5.2],[0,-.35*lean[0],lean[0]]),ys,np.interp(ys,[0,2.4,5.2],[0,-.3*lean[2],lean[2]])],1); R_=np.interp(ys,[-.5,0,.45,1.1,2.2,3.6,5.2],[1.22,1.10,.97,.88,.78,.70,.66])
  ao_=np.interp(ys,[-.5,0,.5,2,5],[.42,.55,.74,.82,.60])
  if far: trunk(b,P,R_,7,rep=2,ao=ao_)
  else: bole(b,P,R_,ys,ao_,.10,seed)
  if not far:
    for k in range(7):  # 板根
      a=ph+k*6.283/7+r.uniform(-.22,.22); d=np.array([np.cos(a),0,np.sin(a)]); L=r.uniform(1.45,2.05); s=np.cross(d,[0,1,0])*r.uniform(-.28,.28); q=[d*.42+[0,1.55,0],d*.84+[0,.66,0],d*1.16+s*.4+[0,.24,0],d*L+s-[0,.02,0],d*(L+.45)+s*1.5-[0,.22,0]]; trunk(b,q,[.10,.29,.24,.15,.06],7,rep=2,ao=[.7,.72,.66,.6,.5])
    for k in range(16):  # 根脚的苔藓叶团
      a=r.random()*6.283; y=r.uniform(.04,.42); d=np.array([np.cos(a),0,np.sin(a)]); q=np.interp(y,[0,.5],[1.42,1.05]); card(b,d*q+[0,y,0],nz(d+r.normal(0,.2,3)+[0,.5,0]),[0,1,.01],.5,.5,BU[0],nz(d+[0,.8,0]),[.62,.05,r.random(),1],.06)
  blobs=[]; nb=7; a0=r.random()*6; tips=[]
  for k in range(nb):
    a=a0+k*6.283/nb+r.uniform(-.2,.2); L=r.uniform(3.6,5.0); h=r.uniform(7.0,9.2); e=np.array([np.cos(a)*L,h,np.sin(a)*L])+lean; s=P[-1]-[0,r.uniform(0,1.1),0]; q=curve(s,s+(e-s)*[.42,.55,.42],e,3 if far else 6); 
    if not far or k%2==0: trunk(b,q,np.linspace(.36,.08,len(q)),4 if far else 7,rep=2,ao=np.linspace(.62,.42,len(q)),wind=np.linspace(0,.12,len(q)))
    blobs.append((e+[0,.3,0],r.uniform(1.9,2.4))); tips.append((s,e))
    if not far:  # 二级枝 + 压低的一团叶
      a2=a+r.choice([-1,1])*r.uniform(.45,.7); e2=np.array([np.cos(a2)*L*1.08,h-r.uniform(1.2,2.1),np.sin(a2)*L*1.08])+lean; m=q[3]; q2=curve(m,m+(e2-m)*[.5,.8,.5],e2,4); trunk(b,q2,np.linspace(.15,.04,4),5,rep=1,ao=np.full(4,.45),wind=np.linspace(.04,.2,4)); blobs.append((e2+[0,.15,0],r.uniform(1.15,1.5))); tips.append((m,e2))
  for q,br in(((0,10.6,0),2.6),((1.4,9.6,-1.1),2.3),((-1.3,9.4,1.2),2.3)): blobs.append((np.array(q)+lean,br))
  crown(b,blobs,1.35 if far else 7.6,OA,4.7 if far else 1.95,np.array([0,8.2,0])+lean,6.6,4.8,13.,r,flat=.72,bend=.2,wind=.45)
  if not far:
    for k in range(16):
      s,e=tips[r.integers(len(tips))]; t=r.uniform(.45,1.); o=s+(e-s)*t+[0,(1-t)*t*1.2,0]; strand(b,o+r.normal(0,.2,3)*[1,0,1],r.uniform(1.3,2.9),r.uniform(.55,.95),r.random()*6.28,r)
  return b.out()
def paver(seed,asp,m=20,deep=False):
  """石板：圆角不规则四边形，顶面微鼓、边缘倒角；长边 1 米（x 方向），顶在 y=0"""
  r=np.random.default_rng(seed); a=np.arange(m)*6.2831853/m; p=2.5 if deep else 3.4; q=1/(np.abs(np.cos(a))**p+np.abs(np.sin(a))**p)**(1/p); w=1+.05*np.sin(2*a+r.random()*6)+.05*np.sin(3*a+r.random()*6)+.03*np.sin(5*a+r.random()*6)+r.normal(0,.012,m); sk=r.uniform(-.12,.12); P=[];I=[]
  for h,s in(((.0,.0),(-.006,.5),(-.03,.8),(-.09,.95),(-.2,1.02),(-.6,1.1)) if deep else ((.004,.0),(.004,.55),(-.004,.86),(-.022,.955),(-.055,1.),(-.16,1.03))):
    for j in range(m): x=np.cos(a[j])*q[j]*w[j]*s*.5; z=np.sin(a[j])*q[j]*w[j]*s*.5*asp; P.append([x+sk*z,h+(r.normal(0,.003) if 0<s<.9 else 0),z])
  for i in range(5):
    for j in range(m): c=i*m+j; d=i*m+(j+1)%m; I+=[[c,c+m,d],[d,c+m,d+m]] if i else [[c,c+m,d+m]]
  P=np.array(P); f=np.array(I); fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); 
  if fn[:m,1].mean()<0: f=f[:,::-1]; fn=-fn
  n=np.zeros_like(P); [np.add.at(n,f[:,j],fn) for j in range(3)]; n[:m]=[0,1,0]; c=np.zeros((len(P),4)); c[:,0]=np.clip(1.+P[:,1]*(1.6 if deep else 5),.4,1); c[:,2]=.06; c[:,3]=.012; return dict(p=P,n=nz(n),u=np.zeros((len(P),2)),c=c,i=f)
def ivy(seed):
  """一小片垂藤（挂在大石头边上），宽约 1.6 米，长 1.2–2.2 米，顶在 y=0，朝 +z"""
  r=np.random.default_rng(seed); b=B()
  for k in range(4): strand(b,[(k-1.5)*.42,0,r.uniform(0,.08)],r.uniform(1.1,2.2),.62,r.uniform(-.25,.25),r,ao=.5)
  for k in range(6): card(b,[r.uniform(-.8,.8),r.uniform(-.08,.14),r.uniform(-.1,.1)],nz(np.array([r.normal(0,.3),1.,.6])),[0,1,.01],.55,.55,BU[0],nz(np.array([0,1,.5])),[.85,.1,r.random(),1],.06)
  return b.out()
ML={'elder':elder(11),'elder_b':elder(23),'elderF':elder(11,True),'ivy':ivy(3),'tstone':paver(60,.8,12,True),**{f'paver{k}':paver(40+k,a) for k,a in enumerate((.52,.66,.82))}}
hd={};bl=[];off=0
for k,m in ML.items():
  assert len(m['p'])<65536; p=m['p'].astype('<f4').tobytes(); n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes(); u=np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes(); c=np.clip(np.round(m['c']*255*[.9,1,1,1]),0,255).astype('u1').tobytes(); i=m['i'].astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4)
  hd[k]=[off,len(m['p']),len(m['i'])*3]; q=p+n+u+c+i; bl.append(q); off+=len(q); print(k,len(m['i']),'面',len(m['p']),'点',np.round(m['p'].min(0),2),np.round(m['p'].max(0),2))
j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(OUT+'/own_models.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('own_models.bin',off)
