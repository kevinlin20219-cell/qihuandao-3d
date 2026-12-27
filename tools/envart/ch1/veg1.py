#!/usr/bin/env python3
"""第一章自己的模型 → $OUT/own_models.bin。用 ../veg.py 里的建模函数（只取函数，不改它），顶点格式一样。
elder：入口和空地两侧的古树（树干位置、粗细和碰撞圆柱一致：1 倍大小时半径约 0.95 米，板根伸到 1.6 米）；elderF 远处用；paver：石板；ivy：石头上垂下来的藤"""
import numpy as np, struct, json, os, sys, re
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w_ch1')
src=open(HERE+'/v1/veg.py').read(); exec(src[:src.index("RS=[(1,.72,.86)")])  # 只执行函数定义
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
_tube=tube
def tube(b,pts,rad,sides,uv,wind=None,ao=None,flare=0,seed=0):
  if tuple(uv)!=tuple(BARK): return _tube(b,pts,rad,sides,uv,wind,ao,flare,seed)
  r_=np.asarray(rad,float); trunk(b,pts,r_,sides,rep=2 if r_.max()>.12 else 1,ao=ao,wind=wind,lobes=.10 if flare else 0.,ph=seed*1.7)
def bole(b,axis,rad,ys,ao,seed,rep=5,spr=6):
  """主干连着板根，一整张网格：截面 5 道棱，到地面张开成 5 条板根；树皮重复 5 次，接缝落在两条根之间的凹槽里。竖向整根一段，不来回翻（翻了会出现「眼睛」和横纹）
  axis(y) 树干中心线，rad(y) 半径。返回每条根的方向和地面半径"""
  r=np.random.default_rng(seed+99); u0,v0,u1,v1=BARK; m=len(ys); q3=r.random()*6; amp=r.uniform(.42,.80,rep); sq=r.uniform(-.10,.10,rep)
  def pos(a,y):
    w=(np.floor(a/6.2831853*rep).astype(int))%rep; f=.10*np.clip(1-(y-.2)/5.5,.18,1); lb=f*(-np.cos(rep*a)*.7+np.cos(a*3+q3)*.35); k=np.clip(-np.cos(rep*a),0,1)**1.6*amp[w]*np.exp(-max(y,-.1)/.62)*(1-np.clip(y/2.6,0,1))
    R_=rad(y)*(1+lb)+k; return axis(y)+np.stack([np.cos(a)*R_,np.zeros_like(a),np.sin(a)*R_],1),lb,k
  for w in range(rep):
    a=(w*spr+np.arange(spr+1))*6.2831853/(rep*spr); a[0]+=1e-4; a[-1]-=1e-4; P=[];Nn=[];U=[];Cc=[]; uu=np.arange(spr+1)/spr; uu=1-uu if r.random()<.5 else uu; fv=r.random()<.5
    for k in range(m):
      y=ys[k]; c,lb,bt=pos(a,y); da=pos(a+.03,y)[0]-pos(a-.03,y)[0]; dy=pos(a,y+.04)[0]-pos(a,y-.04)[0]+np.array([0,.08,0]); n=nz(np.cross(dy,da)); n*=np.sign((n*(c-axis(y))).sum(1))[:,None]
      vv=(y-ys[0])/(ys[-1]-ys[0]); vv=1-vv if fv else vv; P.append(c+[0,y,0]); Nn.append(n); U.append(np.stack([u0+(u1-u0)*uu,np.full(spr+1,v0+(v1-v0)*vv)],1)); Cc.append(np.stack([np.clip(ao[k]*(1+2.4*lb+.22*(bt>.05)-.30*np.exp(-max(y,0)/.8)*(np.cos(rep*a)>.5)),.08,1),np.zeros(spr+1),np.full(spr+1,.5),np.zeros(spr+1)],1))
    I=[]
    for k in range(m-1):
      for j in range(spr): c=k*(spr+1)+j; q=c+spr+1; I+=[[c,q,c+1],[c+1,q,q+1]]
    b.add(np.concatenate(P),np.concatenate(Nn),np.concatenate(U),np.concatenate(Cc),I)
  return [((w+.5)*6.2831853/rep,rad(0)*1.07+amp[w]) for w in range(rep)]
def strand(b,o,L,w,a,r,ao=.42):
  """一挂垂藤，两段，稍微弯"""
  d=np.array([np.cos(a),0,np.sin(a)]); u0,v0,u1,v1=VINE; n=np.array([-d[2],.25,d[0]]); P=[];U=[];Cc=[]; fl=r.random()<.5; f=r.uniform(.55,1.)
  for j,t in enumerate((0,.45,1)): c=np.array(o)+np.array([0,-L*t,0])+n*.12*L*np.sin(t*2.6)*r.uniform(-.5,.5); w_=w*(1. if j<2 else .62); P+=[c-d*w_/2,c+d*w_/2]; q=(u1,u0) if fl else (u0,u1); U+=[(q[0],v0+(v1-v0)*(1-f+t*f)),(q[1],v0+(v1-v0)*(1-f+t*f))]; Cc+=[[ao+.2*t,.10+.8*t,r.random(),1]]*2
  b.add(P,nz(np.array([d[2]*.2,1.,-d[0]*.2])),U,Cc,[[0,2,1],[1,2,3],[2,4,3],[3,4,5]])
OA_=[CELL(0,0),CELL(1,0)]
def crotch(b,bones,keep,res=.085,k=.26,rep=6):
  """树杈：主干顶端和几条粗枝融成一整块光滑的网格（和小动物同一个办法），没有插进去的接口。bones=[(折线点, 半径)]；树皮按最近的那根枝条绕着贴"""
  from skimage.measure import marching_cubes; import fast_simplification as fs
  segs=[]; 
  for n_,(P,R_) in enumerate(bones):
    P=np.asarray(P,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    for i in range(len(P)-1): segs.append((n_,P[i],P[i+1],R_[i],R_[i+1],L[i],L[i+1]))
  A=np.concatenate([np.asarray(q[0]) for q in bones]); mr=max(max(q[1]) for q in bones); lo=A.min(0)-mr-res*2; hi=A.max(0)+mr+res*2
  def F(p):
    d=[None]*len(bones)
    for n_,a,c,r0,r1,_,_ in segs: t=np.clip(((p-a)@(c-a))/((c-a)@(c-a)),0,1); q=np.linalg.norm(p-a-t[...,None]*(c-a),axis=-1)-(r0+(r1-r0)*t); d[n_]=q if d[n_] is None else np.minimum(d[n_],q)
    o=d[0]
    for q in d[1:]: h=np.clip(.5+.5*(q-o)/k,0,1); o=q+(o-q)*h-k*h*(1-h)
    return o
  G=np.stack(np.meshgrid(*[np.arange(l,h_+res,res) for l,h_ in zip(lo,hi)],indexing='ij'),-1); v,f,_,_=marching_cubes(F(G),0.,spacing=(res,)*3); v=v+lo; v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=keep); v=v.astype(float); e=.03; nn=nz(np.stack([F(v+np.eye(3)[i]*e)-F(v-np.eye(3)[i]*e) for i in range(3)],1))
  fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); f=np.where(((fn*nn[f[:,0]]).sum(1)<0)[:,None],f[:,::-1],f); c=v[f].mean(1); best=np.full(len(c),1e9); si=np.zeros(len(c),int)
  for i,(n_,a,d_,r0,r1,_,_) in enumerate(segs): t=np.clip(((c-a)@(d_-a))/((d_-a)@(d_-a)),0,1); q=np.linalg.norm(c-a-t[:,None]*(d_-a),axis=1)-(r0+(r1-r0)*t); m=(q<best)&((n_==0)|(c[:,1]>bones[0][0][-2][1]-.35)); best[m]=q[m]; si[m]=i
  u0,v0,u1,v1=BARK; key={}; P=[];N_=[];U=[];C_=[];I=[]; top=v[:,1].max(); bot=v[:,1].min()
  for t,(q,i) in enumerate(zip(f,si)):
    n_,a,d_,r0,r1,l0,l1=segs[i]; ax=nz(d_-a); s0=nz(np.cross(ax,[.31,.2,.93])); t0=np.cross(ax,s0); row=[]
    for x in q:
      h=(int(x),n_)
      if h not in key:
        w=v[x]-a; an=np.arctan2(w@t0,w@s0)/6.2831853*rep; ln=(l0+(w@ax))/2.6; key[h]=len(P); P.append(v[x]); N_.append(nn[x]); U.append((u0+(u1-u0)*abs((an+20)%2-1),v0+(v1-v0)*abs((ln+20)%2-1))); C_.append([np.clip(.62-.20*(v[x][1]-bot)/(top-bot),.34,.7),.0,.5,0])
      row.append(key[h])
    I.append(row)
  b.add(np.array(P),np.array(N_),np.array(U),np.array(C_),I)
def elder(seed,far=False):
  """古树：板根、粗干、五六米处分叉，伞形大冠，枝下挂藤"""
  r=np.random.default_rng(seed); b=B(); lean=np.array([r.uniform(-.35,.35),0,r.uniform(-.35,.35)]); fork=np.array([0,5.2,0])+lean; ph=r.random()*6
  ax_=lambda y:np.array([np.interp(y,[0,2.4,5.2],[0,-.35*lean[0],lean[0]]),0,np.interp(y,[0,2.4,5.2],[0,-.3*lean[2],lean[2]])]); rad_=lambda y:float(np.interp(y,[-.5,0,.45,1.1,2.2,3.6,5.2],[1.02,.98,.93,.86,.75,.66,.60]))
  ys=np.array([-.35,0,.2,.48,.9,1.5,2.4,3.8,5.2]) if not far else np.array([-.5,1.,5.2]); P=np.array([ax_(y)+[0,y,0] for y in ys]); ao_=np.interp(ys,[-.5,0,.5,2,5],[.50,.60,.76,.82,.60])
  if far: trunk(b,P,np.array([1.3,.88,.66]),7,rep=2,ao=ao_)
  else:
    bole(b,ax_,rad_,ys,ao_,seed)
    top=P[-1]
  blobs=[]; nb=7; a0=r.random()*6; tips=[]; bones=[([ax_(3.2)+[0,3.2,0],ax_(4.2)+[0,4.2,0],ax_(4.9)+[0,4.9,0],P[-1]+[0,.15,0],P[-1]+[lean[0]*.3,.8,lean[2]*.3]],[.56,.655,.665,.62,.34])]
  for k in range(nb):
    a=a0+k*6.283/nb+r.uniform(-.2,.2); L=r.uniform(3.6,5.2); h=r.uniform(7.2,9.4); e=np.array([np.cos(a)*L,h,np.sin(a)*L])+lean; s=P[-1]-[0,r.uniform(-.3,.9),0]-np.array([np.cos(a),0,np.sin(a)])*.12; q=curve(s,s+(e-s)*[.34,.62,.34],e,3 if far else 6); 
    rl_=.40*(1-np.linspace(0,1,len(q)))**1.15+.075
    if far and k%2==0: trunk(b,q,rl_,4,rep=2,ao=np.linspace(.56,.42,len(q)))
    if not far: q3_=curve(s,s+(e-s)*[.34,.62,.34],e,11); r3_=.40*(1-np.linspace(0,1,11))**1.15+.075; bones.append((q3_[:6],r3_[:6])); trunk(b,q3_[[5,6,7,8]],r3_[[5,6,7,8]]*[.96,1,.92,.45],6,rep=2,ao=[.62,.66,.66,.66],wind=[.03,.05,.09,.12])   # 根部那一半融进树杈，外面一半接着原来的细枝
    blobs.append((e+[0,.3,0],r.uniform(1.9,2.4))); tips.append((s,e))
    if not far:  # 二级枝 + 压低的一团叶
      a2=a+r.choice([-1,1])*r.uniform(.45,.7); e2=np.array([np.cos(a2)*L*1.08,h-r.uniform(.7,1.5),np.sin(a2)*L*1.08])+lean; m=q[3]; q2=curve(m,m+(e2-m)*[.5,.8,.5]*.7,m+(e2-m)*.70,4); trunk(b,q2,np.linspace(.15,.04,4),5,rep=1,ao=np.full(4,.68),wind=np.linspace(.04,.2,4)); blobs.append((e2+[0,.15,0],r.uniform(1.15,1.5))); tips.append((m,e2))
  for q,br in(((0,10.6,0),2.6),((1.4,9.6,-1.1),2.3),((-1.3,9.4,1.2),2.3)): blobs.append((np.array(q)+lean,br))
  if not far:
    crotch(b,bones,600)
    for k in range(24):   # 一条常春藤从树杈绕着树干斜斜挂下来，越往下越细，正好压住接缝
      t=k/23; a=.4+6.6*t+r.normal(0,.10); d=np.array([np.cos(a),0,np.sin(a)]); y=5.15-1.15*t-1.5*max(0,t-.72)/.28+r.normal(0,.10); z=(.66-.34*t)*r.uniform(.85,1.2); card(b,ax_(y)+d*(rad_(y)+.05)+[0,y,0],nz(d+[0,.22,0]+r.normal(0,.12,3)),nz(np.array([r.normal(0,.3),1.,r.normal(0,.3)])),z,z,BU[0],nz(d+[0,.6,0]),[r.uniform(.46,.66),.05,r.random(),1],.07)
  crown(b,blobs,1.35 if far else 7.6,OA,4.7 if far else 1.72,np.array([0,8.2,0])+lean,6.6,4.8,13.,r,flat=.72,bend=.2,wind=.45)
  if not far:
    for k in range(8):
      s,e=tips[r.integers(len(tips))]; t=r.uniform(.45,1.); o=s+(e-s)*t+[0,(1-t)*t*1.2,0]; strand(b,o+r.normal(0,.2,3)*[1,0,1],r.uniform(1.3,2.9),r.uniform(.55,.95),r.random()*6.28,r)
  return b.out()
def paver(seed,asp,m=20,deep=False):
  """石板：圆角不规则四边形，顶面微鼓、边缘倒角；长边 1 米（x 方向），顶在 y=0"""
  r=np.random.default_rng(seed); a=np.arange(m)*6.2831853/m; p=2.5 if deep else 3.4; q=1/(np.abs(np.cos(a))**p+np.abs(np.sin(a))**p)**(1/p); w=1+.05*np.sin(2*a+r.random()*6)+.05*np.sin(3*a+r.random()*6)+.03*np.sin(5*a+r.random()*6)+r.normal(0,.012,m); sk=r.uniform(-.12,.12); P=[];I=[]
  for h,s in(((.012,.0),(.0,.5),(-.022,.80),(-.062,.95),(-.13,1.03),(-.5,1.12)) if deep else ((.008,.0),(.006,.55),(-.006,.82),(-.028,.93),(-.062,.99),(-.18,1.05))):
    for j in range(m): x=np.cos(a[j])*q[j]*w[j]*s*.5; z=np.sin(a[j])*q[j]*w[j]*s*.5*asp; P.append([x+sk*z,h+(r.normal(0,.003) if 0<s<.9 else 0),z])
  for i in range(5):
    for j in range(m): c=i*m+j; d=i*m+(j+1)%m; I+=[[c,c+m,d],[d,c+m,d+m]] if i else [[c,c+m,d+m]]
  P=np.array(P); f=np.array(I); fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); 
  if fn[:m,1].mean()<0: f=f[:,::-1]; fn=-fn
  n=np.zeros_like(P); [np.add.at(n,f[:,j],fn) for j in range(3)]; n[:m]=[0,1,0]; c=np.zeros((len(P),4)); c[:,0]=np.clip(1.+P[:,1]*(3.2 if deep else 9),.25,1); c[:,2]=.06; c[:,3]=.012; return dict(p=P,n=nz(n),u=np.zeros((len(P),2)),c=c,i=f)
def ivy(seed):
  """一片垂藤（挂在石门背面），宽约 1.5 米，长短不齐，顶在 y=0，朝 +z"""
  r=np.random.default_rng(seed); b=B()
  for x,L,w in((-.62,1.1,.42),(-.28,2.1,.5),(.05,.8,.38),(.36,1.6,.46),(.70,.6,.36)): strand(b,[x+r.normal(0,.04),r.uniform(-.1,.08),r.uniform(0,.06)],L*r.uniform(.85,1.15),w,r.uniform(-.2,.2),r,ao=.55)
  for k in range(7): card(b,[r.uniform(-.75,.75),r.uniform(-.25,.12),r.uniform(-.04,.08)],nz(np.array([r.normal(0,.3),.6,1.])),[0,1,.01],r.uniform(.35,.55),.45,BU[0],nz(np.array([0,.6,1.])),[.8,.08,r.random(),1],.05)
  return b.out()
def rockivy(m,scale,yaw,arc,n,seed,ytop):
  """贴着某一块石头的石面往下挂的藤：m = 石头网格，scale、yaw = 它摆放时的大小和朝向，arc = 世界方位角范围（弧度，x 轴起、朝 +z），坐标和石头模型同一套（一起缩放旋转）"""
  r=np.random.default_rng(seed); b=B(); A,E1,E2=m['p'][m['i'][:,0]],m['p'][m['i'][:,1]]-m['p'][m['i'][:,0]],m['p'][m['i'][:,2]]-m['p'][m['i'][:,0]]
  def hit(d,y):
    o=np.array([0,y,0]); h=np.cross(d,E2); q=(E1*h).sum(1); q=np.where(np.abs(q)<1e-9,1e-9,q); f=1/q; s_=o-A; u=f*(s_*h).sum(1); g=np.cross(s_,E1); v=f*(g@d); t=f*(E2*g).sum(1); k=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(t>0); return t[k].max() if k.any() else 0.
  c,s1=np.cos(yaw),np.sin(yaw); W=1/scale; ym=m['p'][:,1].max(); cl=np.sort(r.uniform(arc[0],arc[1],max(3,n//4)))
  for k in range(n):
    ph=np.clip(cl[k%len(cl)]+r.normal(0,.13),*arc); w_=np.array([np.cos(ph),0,np.sin(ph)]); d=np.array([w_[0]*c-w_[2]*s1,0,w_[0]*s1+w_[2]*c]); tg=np.cross([0,1,0],d); y0=ym*r.uniform(*ytop); L=(r.uniform(.6,1.1) if r.random()<.5 else r.uniform(1.4,2.7))*W; w=r.uniform(.30,.60)*W
    while hit(d,y0)<=0 and y0>ym*.55: y0-=.03*ym   # 石头顶不圆：从顶上往下找到石面再挂
    if hit(d,y0)<=0: continue
    P=[];U=[];Cc=[]; rr=0; u0,v0,u1,v1=VINE; h0=u0+(u1-u0)*r.choice([0,.5]); h1=h0+(u1-u0)*.5; v00=v0+(v1-v0)*r.uniform(0,.25); nseg=5
    for j in range(nseg+1):
      t=j/nseg; y=y0-L*t; q=hit(d,max(y,m['p'][:,1].min()+.02)); rr=max(q,rr-.05*W*2) if j else q; o=d*(rr+.085*W)+[0,y,0]+tg*np.sin(t*3+k)*.05*W; ww=w*(1-.35*t); P+=[o-tg*ww/2,o+tg*ww/2]; f_=min(.80,L/W/2.5); vv=v1-(v1-v0)*f_*(1-t); U+=[(h0,vv),(h1,vv)]; Cc+=[[.52+.22*(1-t),.02+.30*t*t,(k*.37)%1,1]]*2
    b.add(P,nz(d+[0,.55,0]),U,Cc,sum([[[2*j,2*j+2,2*j+1],[2*j+1,2*j+2,2*j+3]] for j in range(nseg)],[]))
    for _ in range(3): yy=y0-r.uniform(-.06,.09)*L; a=r.normal(0,.10); dd=nz(d+tg*a); q=hit(dd,yy); card(b,dd*(q+.03*W)+[0,yy,0],nz(dd+[0,.45,0]+r.normal(0,.15,3)),[0,1,.01],r.uniform(.32,.55)*W,r.uniform(.32,.5)*W,BU[0],nz(dd+[0,.6,0]),[.8,.05,r.random(),1],.04*W)
  return b.out()
def arch(seed):
  """藤门上方的横枝：一条弯过去的老树干，从西边大石头搭到东边；两头垂着长藤把缝挡住，中间只有短的（藤门开了以后不挡路）。原点在门中央地面"""
  r=np.random.default_rng(seed); b=B(); K=np.array([[-5.9,.9,.7],[-5.0,2.3,.5],[-4.1,3.6,.2],[-2.6,4.55,.05],[-.6,4.95,-.05],[1.5,4.85,.0],[3.1,4.2,.1],[4.1,3.0,.2],[4.7,1.4,.35],[5.0,-.1,.45]]); q=[]
  Q=np.vstack([2*K[0]-K[1],K,2*K[-1]-K[-2]])
  for i in range(1,len(Q)-2):
    for t in np.linspace(0,1,3,endpoint=False): q.append(.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
  q.append(Q[-2]); q=np.array(q); n=len(q); t=np.linspace(0,1,n); fl_=np.zeros(n)
  from scipy.spatial import Delaunay,cKDTree; r_=np.random.default_rng(404)
  for m_,sc,yw_,of,step in((R0,3.3,2.2,(-5.75,-.3,1.2),-1),(R4,1.72,1.1,(4.85,-.22,1.4),1)):
    c_,s_=np.cos(yw_),np.sin(yw_); V=m_['p']; Vw=np.stack([V[:,0]*c_+V[:,2]*s_,V[:,1],-V[:,0]*s_+V[:,2]*c_],1)*sc+np.array(of); F=np.asarray(m_['i']); A=Vw[F]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); k_=r_.choice(len(F),24000,p=ar/ar.sum()); uu,vv=r_.random(24000),r_.random(24000); fl=uu+vv>1; uu[fl],vv[fl]=1-uu[fl],1-vv[fl]; S=A[k_,0]+(A[k_,1]-A[k_,0])*uu[:,None]+(A[k_,2]-A[k_,0])*vv[:,None]; fn=nz(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]))[k_]; fn*=np.sign((fn*(S-Vw.mean(0))).sum(1))[:,None]; T_=cKDTree(S); D_=Delaunay(Vw)
    rg=range(n//2,-1,-1) if step<0 else range(n//2,n); ic=next((i for i in rg if D_.find_simplex(q[i])>=0),None)
    if ic is None: continue
    a_,b_=q[ic-step],q[ic]
    for _ in range(14): md=(a_+b_)/2; a_,b_=(a_,md) if D_.find_simplex(md)>=0 else (md,b_)
    fl_+=.42*np.exp(-(np.linalg.norm(q-b_,axis=1)/.55)**2); ax=nz(b_-q[ic-2*step]); e1=nz(np.cross(ax,[.2,1.,.1])); e2=np.cross(ax,e1)
    for k in range(7):
      a=k*.898+r_.normal(0,.16); rd=e1*np.cos(a)+e2*np.sin(a); L_=r_.uniform(.75,1.5)*(1.15 if sc>2 else .7); bend=r_.uniform(-.5,.5); P_=[b_-ax*.42+rd*.20]
      for s1 in(.14,.32,.55,.78,1.): g_=b_+rd*(.30+L_*s1)+np.cross(ax,rd)*bend*L_*s1*s1*.6-np.array([0,.55*L_*s1,0]); j_=T_.query(g_,k=8)[1]; P_.append(S[j_].mean(0)+nz(fn[j_].mean(0))*.045*(1.2-s1))
      trunk(b,np.array(P_),np.array([.17,.15,.115,.080,.050,.018])*(1. if sc>2 else .8),6,rep=1,ao=np.full(6,.66))
  trunk(b,q,(.27+.20*np.abs(t-.5)*2+.03*np.sin(t*23))*(1+fl_),11,rep=2,ao=np.full(n,.72))
  q2=q+np.stack([np.zeros(n),np.sin(t*15)*.36,np.cos(t*15)*.36],1); trunk(b,q2[1:-1],np.interp(t[1:-1],[0,.5,1],[.13,.08,.12]),6,rep=1,ao=np.full(n-2,.62))
  for x0,a1 in((-2.6,(-.9,5.6)),(1.9,(.6,5.9))):  # 往上翘的两根小枝，带叶
    s0=q[np.argmin(np.abs(q[:,0]-x0))]; e=s0+np.array([a1[0]*.9,1.0,.3]); trunk(b,[s0,(s0+e)/2+[0,.12,0],e],[.09,.06,.03],5,rep=1,ao=[.6,.55,.5]); crown(b,[(e+[0,.1,0],.75),(e+[.5*np.sign(a1[0]),-.25,.1],.55)],16,OA,.95,e,1.3,e[1]-.8,e[1]+.9,r,wind=.4,up=.5)
  at_=lambda x:q[np.argmin(np.abs(q[:,0]-x))]
  for x in np.concatenate([np.linspace(-3.7,-2.15,7),np.linspace(2.15,3.7,7)]): o=at_(x); strand(b,[x+r.normal(0,.06),o[1]-.05,o[2]+r.uniform(-.25,.25)],r.uniform(1.7,3.3)*min(1,(o[1]-.3)/3.2),r.uniform(.5,.75),r.uniform(-.35,.35),r,ao=.45)
  for x in np.linspace(-1.9,1.9,10): o=at_(x); strand(b,[x+r.normal(0,.08),o[1]-.08,o[2]+r.uniform(-.2,.2)],r.uniform(.45,1.15),r.uniform(.4,.6),r.uniform(-.3,.3),r,ao=.45)
  bl_=[(at_(x)+[0,.55+.28*(abs(x)<1.7)+r.uniform(-.05,.12),r.uniform(-.1,.1)],r.uniform(.72,.98)*(1. if abs(x)<2 else .8)) for x in np.linspace(-2.8,2.9,8)]; crown(b,bl_,9.5,OA,1.08,[0,5.0,0],3.2,4.4,6.2,r,wind=.35,up=.55)  # 拱顶一层叶子，盖住藤门模型冒出来的藤茬
  for k in range(34): i=r.integers(1,n-1); card(b,q[i]+[r.normal(0,.12),.27,r.normal(0,.16)],nz(np.array([r.normal(0,.25),1,r.normal(0,.3)])),[1,0,.01],r.uniform(.4,.62),.5,BU[0],nz(np.array([0,1.,.2])),[.85,.06,r.random(),1],.07)
  return b.out()
def bramble(seed):
  """东边死路的荆棘墙：几根粗老藤顺着弯拱起来、从粗到细，细藤从老藤上绕着长出去，叶子和红果挂在藤上。宽约 4.6 米（x 方向），高 2.4 米"""
  from scipy.interpolate import CubicSpline
  r=np.random.default_rng(seed); b=B(); red=sw(0); th=sw(16); v1,f1=ico(0)
  def cane(K,n,r0,r1,sides,knots=0.,ao=(.40,.80)):
    K=np.asarray(K,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]); t=np.linspace(0,1,n); q=CubicSpline(L/L[-1],K)(t); R_=(r0+(r1-r0)*t**.75)*(1+knots*np.sin(t*23+r.random()*6)); R_[0]*=1.35; trunk(b,q,R_,sides,rep=1,ao=np.clip(ao[0]+(ao[1]-ao[0])*np.clip(q[:,1]/1.7,0,1),.1,1),wind=np.linspace(0,.06,n)); return q
  def thorn(q,R_,n,L_):
    for m_ in range(n):
      i=r.integers(1,len(q)-2); g=nz(q[i+1]-q[i]); n_=nz(np.cross(g,r.normal(0,1,3))); s_=np.cross(g,n_); w=.016; c=q[i]+n_*R_*.7; P=[c+g*w*1.7,c-g*w+s_*w,c-g*w-s_*w,c+n_*L_*r.uniform(.7,1.2)-g*L_*.45]; b.add(P,n_,np.tile(th,(4,1)),[.80,0,.5,0],[[0,1,3],[1,2,3],[2,0,3]])
  def leaf(c,z,ao): card(b,c,nz(r.normal(0,.45,3)+[0,.75,.45]),[0,1,.01],z,z,BU[0],nz(np.array([0,1.,.3])),[ao,.12,r.random(),1],.05)
  M=[]
  for k in range(9):
    x=-2.05+k*.50+r.uniform(-.18,.18); z=r.normal(0,.30); s_=r.choice([-1,1]); S_=r.uniform(1.0,1.9); H_=r.uniform(1.25,2.35); dz=r.normal(0,.35); u=r.uniform(.30,.46)
    K=[[x,-.30,z],[x+s_*S_*.05,H_*.42,z+dz*.2],[x+s_*S_*u*.75,H_*.86,z+dz*.55],[x+s_*S_*(u+.18),H_,z+dz],[x+s_*S_*.86,H_*.74,z+dz*1.1],[x+s_*S_*1.04,H_*.36,z+dz*.9],[x+s_*S_*1.18,H_*.16,z+dz*.7+r.normal(0,.1)]]
    q=cane(K,15,r.uniform(.060,.088),.016,6,.07); M.append(q); thorn(q,.05,8,.075)
  for k in range(15):   # 细藤：绕着老藤走一段再甩出去
    q0=M[k%9]; i=r.integers(3,9); p=q0[i]; d=nz(np.array([r.normal(0,1),r.uniform(.1,.9),r.normal(0,.6)])); s_=nz(np.cross(d,[.2,1,.4])); L_=r.uniform(.7,1.3); K=[p,p+d*L_*.28+s_*.10,p+d*L_*.62+s_*.02+[0,.10,0],p+d*L_*.92-s_*.14+[0,-.02,0],p+d*L_*1.05-s_*.22+[0,-.24,0]]; K=np.array(K); K[:,1]=np.maximum(K[:,1],.12); q=cane(K,9,.024,.006,4,.04,(.50,.92)); thorn(q,.015,3,.05)
    for m_ in (3,5,7): leaf(q[m_]+r.normal(0,.05,3),r.uniform(.30,.44),.70)
    leaf(q[-1],.34,.86)
    if k%2==0:
      for m_ in range(3): b.add(v1*.034+q[-2]+[r.normal(0,.05),-.045-.042*m_,r.normal(0,.05)],v1,np.tile(red,(len(v1),1)),[.95,.08,.5,0],f1)
  for k in range(12):   # 贴地的一层：横着乱爬的细藤，把脚下的空档堵上，一看就过不去
    x=r.uniform(-2.2,1.2); s_=r.choice([-1,1]); x=x if s_>0 else x+1; z=r.normal(0,.42); L_=r.uniform(1.0,1.7); h=r.uniform(.35,.95); K=[[x,-.22,z],[x+s_*L_*.16,h*.75,z+r.normal(0,.12)],[x+s_*L_*.48,h,z+r.normal(0,.2)],[x+s_*L_*.82,h*.55,z+r.normal(0,.2)],[x+s_*L_,-.15,z+r.normal(0,.2)]]; q=cane(K,9,.034,.018,4,.05,(.36,.62)); thorn(q,.03,3,.06)
    for m_ in range(4): i=r.integers(1,8); leaf(q[i]+r.normal(0,.10,3)*[1,.5,1],r.uniform(.40,.60),.40+.16*q[i][1])
  for k,q in enumerate(M):
    for m_ in range(5): i=r.integers(1,13); leaf(q[i]+r.normal(0,.09,3)*[1,.6,1],r.uniform(.34,.54),.48+.2*min(1,q[i][1]/1.6))
    if k%2:
      for m_ in range(3): i=r.integers(7,11); b.add(v1*.038+q[i]+[r.normal(0,.035),-.075-.045*m_,r.normal(0,.035)],v1,np.tile(red,(len(v1),1)),[.95,.08,.5,0],f1)
  return b.out()
def wm(name):
  b=open(HERE+'/../../../site/models/ch1_env/common.wasm','rb').read(); n=struct.unpack('<I',b[:4])[0]; o,nv,ni=json.loads(b[4:4+n])[name]; o+=4+n
  return dict(p=np.frombuffer(b,'<f4',nv*3,o).reshape(-1,3).astype(float),i=np.frombuffer(b,'<u2',ni,o+nv*24).reshape(-1,3).astype(int))
R0,R4=wm('big0'),wm('big4')  # 藤门两边那两块石头的真实网格（common1.py 拷进来的）
def young(seed):
  """小树：细高的树干，往上收的三四根枝，蛋形的树冠——大中小叶团叠在一起，下大上尖，边上挑出几小簇；和圆冠的大树一眼分得开"""
  r=np.random.default_rng(seed*31+7); b=B(); H_=7.4+r.uniform(-.3,.5); lean=np.array([r.uniform(-.4,.4),0,r.uniform(-.4,.4)]); tp=curve([0,-.3,0],np.array([-.4*lean[0],H_*.36,-.4*lean[2]]),np.array([0,H_*.80,0])+lean,8); trunk(b,tp,np.interp(np.linspace(0,1,8),[0,.1,.6,1],[.24,.165,.10,.035]),8,rep=2,ao=np.linspace(.84,.70,8),wind=np.linspace(0,.35,8)**2,lobes=.10,ph=seed)
  cen=np.array([0,H_*.60,0])+lean*.7; blobs=[]; a0=r.random()*6
  for t,rad,n,br in((.40,.95,4,1.05),(.58,.98,4,1.12),(.76,.62,3,.95)):
    for k in range(n):
      a=a0+t*9+k*6.283/n+r.normal(0,.22); c=tp[int(np.clip(t/.80*7,0,7))]; e=np.array([c[0]+np.cos(a)*rad*r.uniform(.8,1.15),H_*t+r.uniform(-.25,.30),c[2]+np.sin(a)*rad*r.uniform(.8,1.15)]); blobs.append((e,br*r.uniform(.84,1.10)))
      if k%2==0 and t<.7: s_=tp[int(np.clip(t/.80*7-2,1,6))]; trunk(b,curve(s_,(s_+e)/2+[0,.05,0],s_+(e-s_)*.72,4),np.array([.06,.045,.03,.018]),5,rep=1,ao=np.full(4,.66),wind=np.linspace(.05,.25,4))
  blobs+=[(np.array([0,H_*.93,0])+lean*1.05,.74),(np.array([.12,H_*1.04,-.08])+lean*1.1,.42)]
  for k in range(5): a=r.random()*6.28; t=r.uniform(.36,.80); q=np.interp(t,[.36,.58,.80],[1.75,1.85,1.15]); blobs.append((np.array([np.cos(a)*q,H_*t,np.sin(a)*q])+lean*.7,r.uniform(.34,.50)))
  crown(b,blobs,13.5,OA,1.22,cen,2.3,H_*.3,H_*1.06,r,flat=.92,bend=.2,wind=.8,up=.42); return b.out()
OA_=[CELL(0,0),CELL(1,0)]
def HO(seed,lean):   # 每棵大树三道透光的缝：看得到枝干和后面的天
  q=np.random.default_rng(seed*13+5); a0=q.random()*3.1416; L=[]
  for k in range(3): a=a0+k*1.05+q.normal(0,.15); d=np.array([np.cos(a),q.uniform(-.10,.22),np.sin(a)]); s=np.array([-np.sin(a),0,np.cos(a)])*q.choice([-1,1])*q.uniform(1.1,2.2); L.append((np.array([0,q.uniform(4.6,6.6),0])+lean*.7+s,d,q.uniform(1.05,1.35)))
  return L
def oak(seed,far=False,OA=OA_):
  r=np.random.default_rng(seed*7+3); b=B(); lean=np.array([r.uniform(-.7,.7),0,r.uniform(-.7,.7)]); top=np.array([0,5.6,0])+lean; tp=curve([0,-.35,0],np.array([-.5*lean[0],2.4,-.5*lean[2]]),top,4 if far else 8); rd=np.interp(np.linspace(0,1,len(tp)),[0,.145,.55,1],[.90,.47,.33,.12]); trunk(b,tp,rd,5 if far else 8,rep=2,ao=np.linspace(.66,.42,len(tp)),lobes=.12,ph=seed)
  blobs=[]; n=5 if far else 7; a0=r.random()*6
  for k in range(n):
    a=a0+k*2.4+r.uniform(-.3,.3); u=k/(n-1); L=(2.9-1.5*u)*r.uniform(.85,1.12); h=3.5+3.4*u+r.uniform(-.25,.35); e=np.array([np.cos(a)*L,h,np.sin(a)*L])+lean*.8; s_=tp[int(np.interp(h-1.6,[0,5.6],[1,len(tp)-1]))]
    if not far or k<3: e_=s_+(e-[0,.25,0]-s_)*(1-min(.45,.85/np.linalg.norm(e-s_))); q=curve(s_,s_+(e_-s_)*[.55,.10,.55],e_,3 if far else 5); trunk(b,q,.21*(1-np.linspace(0,1,len(q)))**1.2+.03,3 if far else 5,rep=1,ao=np.full(len(q),.70),wind=np.linspace(0,.2,len(q)))
    R1=r.uniform(1.15,1.5)*(1.1-.22*u); blobs+=[(e+[0,.2,0],R1)]
    if not far: a2=a+r.choice([-1,1])*r.uniform(.7,1.); blobs.append((e+[np.cos(a2)*R1*.95,r.uniform(-.35,.30),np.sin(a2)*R1*.95],R1*.66))
  blobs+=[(top+[0,1.0,0],1.35),(top+[.5*np.sign(lean[0]+.01),.35,-.5],1.05),(tp[-2]+[0,.1,0],.95)]
  if not far:   # 大叶团之间的缝里塞几小簇、往外挑一点：外轮廓碎一些，不是一颗颗分明的球
    B0=[(np.array(c,float),q) for c,q in blobs]
    for k in range(7): i,j=r.choice(len(B0),2,replace=False); (c1,q1),(c2,q2)=B0[i],B0[j]; m_=(c1+c2)/2; d_=nz((m_-np.array([0,5.2,0])-lean*.7)*[1,.8,1]); dist=np.linalg.norm(c1-c2); blobs.append((m_+d_*min(1.1,.30*dist+.25),r.uniform(.42,.66)))
  crown(b,blobs,3.0 if far else 10.4,OA,2.7 if far else 1.62,np.array([0,5.2,0])+lean*.7,4.2,2.8,8.4,r,flat=.60,bend=.2,wind=.6,up=.5,holes=() if far else HO(seed,lean)); return b.out()
# ---------- 12-25 新增的草木（贴图在 leaf1.png，见 tiles1.py）----------
Q=lambda x,y,w,h,m=.003:((x+m*2048)/2048,(y+m*2048)/2048,(x+w-m*2048)/2048,(y+h-m*2048)/2048)
SPK=[Q(512+128*k,1024,128,512) for k in range(4)]; HOST=Q(1024,1024,256,256); BERY=Q(1280,1024,256,256); HYDR=Q(1024,1280,256,256,.006); CLOV=Q(1280,1280,256,256); GOLD=CELL(1,3); POPP=Q(1536,1792,192,192); COSM=Q(1728,1792,192,192); VFLW=Q(1920,1792,128,192)
def spike(b,o,h,w,uv,yaw,lean,r,ao=(.55,1.)):
  """一支花穗：两片十字交叉的卡片，跟着弯一点"""
  l=np.array([np.cos(lean[1]),0,np.sin(lean[1])])*lean[0]; u0,v0,u1,v1=uv; rnd=r.random()
  for a in(yaw,yaw+1.571):
    s=np.array([np.cos(a),0,np.sin(a)]); P=[];U=[];Cc=[]
    for t in(0,.5,1.): c=np.array(o)+[0,h*t,0]+l*h*t*t; P+=[c-s*w/2,c+s*w/2]; U+=[(u0,v1+(v0-v1)*t),(u1,v1+(v0-v1)*t)]; Cc+=[[ao[0]+(ao[1]-ao[0])*t,.15+.85*t*t,rnd,.7]]*2
    b.add(P,nz(np.array([0,1.,.15])),U,Cc,[[0,1,3],[0,3,2],[2,3,5],[2,5,4]])
def frond(b,o,a,L,w,up,uv,rnd,segs=5,droop=.62,ao=(.45,1.),wind=.7,fold=.02):
  """一片拱起来的长叶（蕨、玉簪都用）：中脉低一点"""
  d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); u0,v0,u1,v1=uv; P=[];U=[];Cc=[]
  for j in range(segs+1):
    t=j/segs; c=np.array(o)+d*L*t*.92+[0,up*L*.95*t*(1-droop*t),0]; vv=v1+(v0-v1)*t; P+=[c-s*w,c-[0,fold,0],c+s*w]; U+=[(u0,vv),((u0+u1)/2,vv),(u1,vv)]; Cc+=[[ao[0]+(ao[1]-ao[0])*t,.10+wind*t*t,rnd,1]]*3
  b.add(P,nz(np.array(P)*[.7,0,.7]-np.array(o)*[.7,0,.7]+[0,.6,0]),U,Cc,sum([[[3*j,3*j+3,3*j+1],[3*j+1,3*j+3,3*j+4],[3*j+1,3*j+4,3*j+2],[3*j+2,3*j+4,3*j+5]] for j in range(segs)],[]))
def spikes(seed,k,n,h,w,rad,leafy=5):
  r=np.random.default_rng(seed); b=B()
  for i in range(n): a=i*2.4+r.random(); q=rad*np.sqrt((i+.3)/n); spike(b,[np.cos(a)*q,-.03,np.sin(a)*q],h*r.uniform(.52,1.12),w*r.uniform(.85,1.15),SPK[k],r.random()*3,(r.uniform(.04,.26),a),r)
  for i in range(leafy): a=i*6.283/leafy+r.random()*.6; card(b,[np.cos(a)*rad*.8,.10,np.sin(a)*rad*.8],nz(np.array([np.cos(a)*.6,1,np.sin(a)*.6])),[0,.1,1],.34,.34,BU[0],[0,1,0],[.62,.10,r.random(),1],.05)
  return b.out()
def pampas(seed):
  """芒草：一大丛细长叶，上面挑着几支亮穗"""
  r=np.random.default_rng(seed); b=B()
  for k in range(26): a=r.random()*6.283; blade(b,[r.normal(0,.10),-.03,r.normal(0,.10)],np.array([np.cos(a),0,np.sin(a)]),r.uniform(.8,1.3),.026,r.uniform(.45,1.05),4,sw(3 if k%3 else 12),.35,1.05,r.random(),wind=.9)
  for k in range(6): a=k*1.05+r.random()*.6; spike(b,[np.cos(a)*.06,-.02,np.sin(a)*.06],r.uniform(1.0,1.85),r.uniform(.15,.20),SPK[3],r.random()*3,(r.uniform(.16,.44),a),r,(.40,.78))
  return b.out()
def treefern(seed):
  """树蕨：毛茸茸的矮树干，顶上一圈大羽叶"""
  r=np.random.default_rng(seed); b=B(); H=2.3; l=np.array([r.uniform(-.3,.3),0,r.uniform(-.3,.3)]); q=curve([0,-.3,0],[0,H*.5,0]-l*.4,[0,H,0]+l,7); trunk(b,q,[.30,.22,.19,.18,.18,.20,.17],8,rep=2,ao=[.45,.6,.62,.6,.55,.42,.35],lobes=.05)
  for k in range(14): t=r.uniform(.1,.95); a=r.random()*6.283; c=q[int(t*6)]; card(b,c+[np.cos(a)*.2,0,np.sin(a)*.2],nz(np.array([np.cos(a),.5,np.sin(a)])),[0,1,.01],.30,.30,BU[0],nz(np.array([np.cos(a),.8,np.sin(a)])),[.5,.03,r.random(),1],.04)
  for ring,(n,up,L) in enumerate(((11,.62,2.1),(8,1.05,1.8),(5,1.6,1.2))):
    for k in range(n): a=(k+ring*.4)*6.283/n+r.uniform(-.12,.12); frond(b,q[-1]+[0,-.05+.05*ring,0],a,L*r.uniform(.88,1.1),.30*L/2,up*r.uniform(.9,1.1),FE,r.random(),6,.95 if ring<2 else .6,(.42,1.),.55,.05)
  return b.out()
def hosta(seed):
  r=np.random.default_rng(seed); b=B()
  for ring,(n,up,L) in enumerate(((8,.95,.52),(6,1.7,.46),(3,2.8,.36))):
    for k in range(n): a=(k+ring*.5)*6.283/n+r.uniform(-.15,.15); frond(b,[0,.0,0],a,L*r.uniform(.88,1.12),.155*L/.5,up,HOST,r.random(),3,.72,(.38,1.),.30,.022)
  return b.out()
def hydrangea(seed):
  """绣球：深绿叶丛上顶着一颗颗花球"""
  r=np.random.default_rng(seed); b=B(); crown(b,[([0,.36,0],.55),([.36,.30,.14],.42),([-.32,.28,-.2],.42),([.02,.26,-.40],.36),([-.08,.28,.38],.38)],20,BU,.55,[0,.2,0],.9,-.1,.95,r,flat=.9,bend=.2,wind=.35); fib=lambda n,o=0.:(lambda y,a:np.stack([np.cos(a)*np.sqrt(1-y*y),y,np.sin(a)*np.sqrt(1-y*y)],1))(1-2*(np.arange(n)+.5)/n,np.arange(n)*2.39996+o)
  from scipy.spatial import ConvexHull
  v=fib(110); f=ConvexHull(v).simplices; w_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); q_=(w_*v[f].mean(1)).sum(1)<0; f=np.where(q_[:,None],f[:,::-1],f); u0,v0,u1,v1=HYDR
  for k in range(9):
    a=k*2.4+.4; e=.35+.55*((k*5)%9)/9; d=nz(np.array([np.cos(a)*np.cos(e),np.sin(e)+.15,np.sin(a)*np.cos(e)])); c=np.array([0,.30,0])+d*[.74,.62,.74]; s=r.uniform(.15,.20); ax=nz(np.cross(d,[.2,.3,1.])); ay=np.cross(d,ax); lb=(v@fib(15,k*.9).T).max(1); lb=np.clip((lb-.86)/.13,0,1); lb=lb*lb*(3-2*lb); P=c+v*(s*(.92+.17*lb))[:,None]*[1,.92,1]   # 球面捏出一团团鼓包，凹处压暗
    th_=np.arccos(np.clip(v@d,-1,1)); q_=np.sin(np.minimum(th_,np.pi-th_)/2)/np.sin(np.pi/4)/np.maximum(np.sin(th_),1e-3); U=np.stack([(u0+u1)/2+(v@ax)*q_*(u1-u0)*.41,(v0+v1)/2+(v@ay)*q_*(v1-v0)*.41],1); b.add(P,nz(v*.8+d*.3+[0,.25,0]),U,np.stack([np.clip((.70+.36*(v@d)+.12*v[:,1])*(.66+.40*lb),.25,1.),np.full(len(v),.30),np.full(len(v),r.random()),np.full(len(v),.7)],1),f)
  return b.out()
def bloomf(seed,uv,h,s,n,rad=.2):
  """小花丛，花头朝上略偏"""
  r=np.random.default_rng(seed); b=B()
  for k in range(n):
    a=r.random()*6.283; q=rad*np.sqrt(r.random()); o=np.array([np.cos(a)*q,0,np.sin(a)*q]); H=h*r.uniform(.65,1.15); d=np.array([np.cos(a),0,np.sin(a)]); blade(b,o,d,H,.022,.2,1,sw(3),.55,.95,r.random(),wind=.7,tipw=.015); tip=o+[0,H*.97,0]+d*H*.18
    nn=nz(np.array([d[0]*.45+r.normal(0,.22),1,d[2]*.45+r.normal(0,.22)])); z=s*r.uniform(.8,1.2); card(b,tip,nn,nz(np.array([r.random()-.5,.02,r.random()-.5])),z,z,uv,nz(nn*.5+[0,.8,0]),[1,.7,r.random(),.7],-z*.16)
    for j in range(2): blade(b,o,-d if j else np.array([-d[2],0,d[0]]),H*.55,.03,.8,2,sw(3),.45,.9,r.random(),wind=.4)
  return b.out()
def clover(seed):
  r=np.random.default_rng(seed); b=B()
  for k in range(8): a=k*2.4; q=.25*np.sqrt(k/8); z=r.uniform(.22,.30); card(b,[np.cos(a)*q,.13-1.25*q*q+.012*(k%3),np.sin(a)*q],nz(np.array([np.cos(a)*q*4.4+r.normal(0,.16),1,np.sin(a)*q*4.4+r.normal(0,.16)])),nz(np.array([np.cos(k*1.3),.01,np.sin(k*1.3)])),z,z,CLOV,[0,1,0],   # 小叶片拢成一个小鼓包：外圈往外倾，斜着看也是叶子的正面，不会拉成一条条
   [.50+.08*(k%3),.05,.3*r.random(),1],-.02)
  return b.out()
def cap(b,o,R_,H_,top,rim,stem_h,stem_r,tilt,r,m=12):
  """一朵伞菌：柄 + 圆顶伞盖 + 浅色菌褶"""
  u,v=sw(1); o=np.array(o,float); c=o+[tilt[0],stem_h,tilt[1]]; tube(b,[o-[0,.03,0],(o+c)/2+[tilt[0]*.2,0,tilt[1]*.2],c],[stem_r*1.35,stem_r,stem_r*.85],6,(u,v,u,v),ao=[.55,.75,.6]); P=[];Nn=[];U=[];C_=[]; prof=[(0,.98,0),(.45,.86,.45),(.80,.52,.80),(1.,.10,1.),(.97,-.04,1.),(.55,.10,-1),(.12,.16,-1)]
  for i,(q,h,k) in enumerate(prof):
    for j in range(m+1): a=j*6.283/m; P.append(c+[np.cos(a)*q*R_,h*H_,np.sin(a)*q*R_]); Nn.append([np.cos(a)*(k if k>0 else .1),1-.8*max(k,0) if k>=0 else -1,np.sin(a)*(k if k>0 else .1)]); U.append(sw(top if i<4 else rim)); C_.append([[1.,.98,.88,.74,.62,.5,.4][i],.02,.5,0])
  b.add(P,nz(np.array(Nn)+1e-6),U,C_,sum([[[i*(m+1)+j,(i+1)*(m+1)+j,i*(m+1)+j+1],[i*(m+1)+j+1,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1]] for i in range(6) for j in range(m)],[]))
def caps(seed):
  """一簇橙褐色伞菌，高矮不齐"""
  r=np.random.default_rng(seed); b=B()
  for x,z,s in((0,0,1.),(.17,.05,.72),(-.13,.12,.62),(.05,-.16,.52),(-.16,-.08,.40),(.20,-.10,.34)): cap(b,[x,0,z],.135*s,.105*s,10 if s>.45 else 12,8,.27*s,.026*s,(x*.25,z*.25),r)
  return b.out()
def shelfungus(seed):
  """树干上的层菌：一片片半圆架子，朝 +z 伸出；原点贴着树皮"""
  r=np.random.default_rng(seed); b=B(); m=10
  for k,(x,y,s) in enumerate([(0,0,1.),(.10,.17,.78),(-.10,.30,.88),(.03,.45,.58),(-.17,-.13,.55)]):
    P=[];Nn=[];U=[];C_=[]
    for i,(q,h,w_) in enumerate(((0,.105,2),(.40,.098,6),(.68,.078,16),(.86,.050,6),(1.,.012,12),(.90,-.030,12),(0,-.085,2))):
      for j in range(m+1): a=np.pi*j/m; e=1+.05*np.sin(a*5+k); P.append([x+np.cos(a)*q*.175*s*e,y+h*s*1.25,-.13+np.sin(a)*q*.23*s*e]); Nn.append([np.cos(a)*q*.4,1. if i<4 else (.2 if i==4 else -1),np.sin(a)*q*.5+.15]); U.append(sw(w_)); C_.append([[.55,.80,.90,.96,.92,.5,.35][i],0,.5,0])
    b.add(P,nz(np.array(Nn)),U,C_,sum([[[i*(m+1)+j,(i+1)*(m+1)+j,i*(m+1)+j+1],[i*(m+1)+j+1,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1]] for i in range(6) for j in range(m)],[]))
  return b.out()
def flowervine(seed):
  """开花的垂藤：和 ivy 同样大小；花长在藤条上（按同一条弯曲线放），大小、朝向、朵数都打散"""
  r=np.random.default_rng(seed); b=B(); u0,v0,u1,v1=VINE; f0,g0_,f1,g1=VFLW; gm=(g0_+g1)/2
  for x,L,w in((-.58,1.3,.44),(-.20,2.2,.5),(.15,1.0,.4),(.47,1.75,.46)):
    o=np.array([x+r.normal(0,.04),r.uniform(-.1,.08),r.uniform(0,.06)]); L*=r.uniform(.85,1.15); k1,k2=r.uniform(-.10,.10,2); fl=r.random()<.5; f=r.uniform(.6,1.); cx=lambda t:o+np.array([k1*np.sin(t*2.6),-L*t,.05+k2*np.sin(t*2.2)]); P=[];U=[];Cc=[]
    for t in(0,.33,.66,1): c=cx(t); q=(u1,u0) if fl else (u0,u1); w_=w*(1. if t<.9 else .62); P+=[c-[w_/2,0,0],c+[w_/2,0,0]]; U+=[(q[0],v0+(v1-v0)*(1-f+t*f)),(q[1],v0+(v1-v0)*(1-f+t*f))]; Cc+=[[.55+.2*t,.10+.8*t,.5*r.random(),1]]*2
    b.add(P,[0,.8,.6],U,Cc,sum([[[2*k,2*k+2,2*k+1],[2*k+1,2*k+2,2*k+3]] for k in range(3)],[]))
    n=int(3+L*2.2); ts=np.sort(r.uniform(.05,.74,n)); rnd=r.random()
    for t in ts:
      uv=[(f0,g0_,f1,g1),(f0,g0_,f1,gm),(f0,gm+.004,f1,g1),(f1,g0_,f0,g1),(f1,g0_,f0,gm)][r.integers(5)]; h=.22*r.uniform(.6,1.2)*(1.1-.35*t); asp=.67 if abs(uv[3]-uv[1])>.06 else 1.33; hh=h if asp<1 else h*.62; c=cx(t)+[r.uniform(-.13,.13)*w,0,.03]
      card(b,c,nz(np.array([r.normal(0,.45),.25,1.])),nz(np.array([r.normal(0,.25),1,.01])),hh*asp,hh,uv,nz(np.array([0,.6,1.])),[r.uniform(.78,1.),.10+.7*t,.5*rnd,.7],-.02)
  for k in range(7): card(b,[r.uniform(-.7,.7),r.uniform(-.25,.12),r.uniform(-.04,.08)],nz(np.array([r.normal(0,.3),.6,1.])),[0,1,.01],r.uniform(.35,.55),.45,BU[0],nz(np.array([0,.6,1.])),[.8,.08,r.random(),1],.05)
  return b.out()
def skirt(m,seed,rad=.80,n=13,uv=None):
  """给灌木加一圈贴地的叶子：底边不再露出锯齿和空洞"""
  r=np.random.default_rng(seed); b=B()
  for k in range(n):
    a=k*6.283/n+r.uniform(-.2,.2); d=np.array([np.cos(a),0,np.sin(a)]); q=rad*r.uniform(.74,1.0); z=r.uniform(.46,.62); card(b,d*q+[0,.10+r.uniform(-.03,.05),0],nz(d*.75+[0,.9,0]+r.normal(0,.12,3)),nz(d*-.4+[0,1,0]),z*1.15,z,(uv or BU)[0],nz(d*.6+[0,.8,0]),lambda P:np.stack([np.clip(.42+1.1*P[:,1],.34,.85),np.full(len(P),.06),np.full(len(P),.5),np.ones(len(P))],1),.05)
  e=b.out(); o=len(m['p']); return dict(p=np.concatenate([m['p'],e['p']]),n=np.concatenate([m['n'],e['n']]),u=np.concatenate([m['u'],e['u']]),c=np.concatenate([m['c'],e['c']]),i=np.concatenate([m['i'],e['i']+o]))
def golden(seed,far=False):
  """金枫：骨架同橡树，叶子换成金橙色（颜色类型 .7：不走绿叶那套染色）"""
  m=oak(seed,far,OA=[GOLD]); m['c'][:,3]=np.where(m['c'][:,3]>.5,.7,m['c'][:,3]); return m
def soft(m):  # 白花：不走逆光透亮那套，大太阳下不发白
  m['c'][:,3]=np.where(m['c'][:,3]>.9,.7,m['c'][:,3]); m['c'][:,0]*=np.where(m['c'][:,3]>.5,.84,1.); return m
def tuft(seed,n,L,w,rad,segs,tip=0.):   # tip：叶尖留一点宽度，远处不会细到不足一个像素、断成一串点
  r=np.random.default_rng(seed); b=B(); a0=r.random()*6.283
  for k in range(n): a=a0+r.normal(0,1.25); q=rad*np.sqrt(r.random()); t=r.random()*6.283; blade(b,[np.cos(t)*q,-.03,np.sin(t)*q],np.array([np.cos(a),0,np.sin(a)]),L*r.uniform(.42,1.28),w*r.uniform(.7,1.2),r.uniform(.10,.55),segs,(0,0),.25,1,r.random(),tipw=tip)
  return b.out()
def root(m):
  """草根收尖：贴地的两个点往中间并，再沉下去一点，路边看不到一排平切的草茬"""
  P=m['p'].copy(); I=np.asarray(m['i']); lo=np.where(P[:,1]<-.02)[0]; adj={}
  for t in I:
    for x in t:
      for y in t:
        if x!=y: adj.setdefault(int(x),set()).add(int(y))
  S=set(map(int,lo))
  for x in lo:
    for y in adj.get(int(x),()):
      if y in S and y>x: c=(P[x]+P[y])/2; P[x]=c+(P[x]-c)*.16; P[y]=c+(P[y]-c)*.16
  P[lo,1]-=.05; return blw({**m,'p':P})
BW=.12
def blw(m):
  """每片草叶左右两个点相对叶子中线的偏移写进 uv：着色器按距离把太细的叶片撑到半个像素以上，不会断成一串点"""
  P=m['p']; u=np.full((len(P),2),.5); a=np.arange(0,len(P)-1,2); d=(P[a+1]-P[a])[:,[0,2]]/2; u[a]=.5-d/BW; u[a+1]=.5+d/BW; return {**m,'u':np.clip(u,0,1)}
def fall(seed):
  r=np.random.default_rng(seed); b=B()
  for k in range(13):
    q=.50*r.random()**.62; a=r.random()*6.283; i=r.integers(12); z=r.uniform(.105,.175); t=r.random()*6.283; card(b,[np.cos(a)*q,.016+.005*(k%4)+.02*r.random(),np.sin(a)*q],nz(np.array([r.normal(0,.20),1,r.normal(0,.20)])),nz(np.array([np.cos(t),.01,np.sin(t)])),z,z,Q(1632+32*i,1984,32,32,.0004),[0,1,0],[r.uniform(.62,.92),0,r.random()*.8,.3])
  return b.out()
def bould(seed):
  """能滚的巨石：球面上凿出十几个大小断面，磕掉三个角，一道主裂缝斜穿正面；整体仍然贴着球，滚起来不颠"""
  import fast_simplification as fs
  r=np.random.default_rng(seed); t=(1+5**.5)/2; v=nz(np.array([[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]])); f=np.array([[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]])
  for _ in range(6):
    e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); u,iv=np.unique(e,axis=0,return_inverse=True); iv=iv.reshape(-1); n=len(f); a,b_,c_=[len(v)+iv[k*n:(k+1)*n] for k in range(3)]; v=np.r_[v,nz(v[u[:,0]]+v[u[:,1]])]; f=np.r_[np.stack([f[:,0],a,c_],1),np.stack([a,f[:,1],b_],1),np.stack([c_,b_,f[:,2]],1),np.stack([a,b_,c_],1)]
  k=np.arange(15)+.5; ph=np.arccos(1-2*k/15); th=np.pi*(1+5**.5)*k; N_=nz(np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1)+r.normal(0,.26,(15,3))); h=r.uniform(.885,.985,15)
  C=nz(np.array([[.62,.50,.62],[-.70,-.05,.70],[.15,-.78,.62],[-.4,.7,-.6],[.8,-.3,-.5]])); m0=nz(np.array([.62,-.52,.42])); wv=r.uniform(0,6.28,6)
  def R_(d):
    x=np.concatenate([h/np.maximum(d@N_.T,.05),np.ones((len(d),1))*1.0],1); q=-np.log(np.exp(-46*x).sum(1))/46
    for c,w,dp in zip(C,(.30,.26,.24,.28,.26),(.085,.075,.0,.08,.07)): a=np.arccos(np.clip(d@c,-1,1)); q=q-dp*np.clip(1-a/w,0,1)**.6
    s=d@m0+.045*np.sin(d[:,0]*7+wv[0])+.030*np.sin(d[:,1]*13+wv[1])+.016*np.sin((d[:,2]-d[:,0])*25+wv[2]); on=np.clip((d[:,2]+.35)*2.2,0,1); ck=np.exp(-(s/.034)**2)*on
    s2=d@nz(np.array([-.5,-.35,.25]))-.10+.04*np.sin(d[:,1]*11+wv[3])+.02*np.sin(d[:,0]*23+wv[4]); ck2=np.exp(-(s2/.024)**2)*np.clip((d@nz(np.array([-.5,.45,.7]))-.45)*4,0,1)
    return q-.070*ck-.038*ck2,np.maximum(ck,ck2*.8)
  q,ck=R_(v); p=v*q[:,None]; mu=q.mean(); p,f=fs.simplify((p/mu).astype(np.float32),f.astype(np.int32),target_count=6200); p=p.astype(float); d=nz(p); _,ck=R_(d)
  t1=nz(np.cross(d,[.31,.2,.93])); t2=np.cross(d,t1); e=.012; g=lambda t_:(lambda a,b_:a[0][:,None]*nz(d+t_*e)-b_[0][:,None]*nz(d-t_*e))(R_(nz(d+t_*e)),R_(nz(d-t_*e))); n=nz(np.cross(g(t2),g(t1))); n=np.where(((n*d).sum(1)<0)[:,None],-n,n)
  fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); f=np.where(((fn*d[f[:,0]]).sum(1)<0)[:,None],f[:,::-1],f); c=np.zeros((len(p),4)); c[:,0]=np.clip(.92-.72*ck-.9*np.clip(np.linalg.norm(p,axis=1).mean()-np.linalg.norm(p,axis=1),0,.1),.12,1); c[:,3]=.2
  print('巨石',len(f),'面，半径',np.linalg.norm(p,axis=1).min().round(3),np.linalg.norm(p,axis=1).max().round(3)); return dict(p=p,n=n,u=np.zeros((len(p),2)),c=c,i=f)
NEW={'bould':bould(9),'fall':fall(5),'grass':root(tuft(1,9,.38,.040,.23,2,.007)),'grassT':root(tuft(3,8,.72,.042,.19,3,.008)),'oak':oak(1),'oak_b':oak(4),'oakF':oak(2,True),'bushA':skirt(bush(1,BU),21),'bushB':skirt(bush(2,FB),22),'flW':soft(flower(1,0,.30,.115,6)),'flY':soft(flower(2,1,.26,.10,6)),'flP':soft(flower(3,2,.36,.10,7)),'flB':soft(flower(4,3,.24,.085,7)),'maple':golden(12),'maple_b':golden(17),'mapleF':golden(12,True),'tfern':treefern(3),'berry':skirt(bush(9,[BERY,BERY,BU[0]],34),23),'hydr':skirt(hydrangea(4),24,.72),'hosta':hosta(2),'lupin':spikes(5,0,6,.82,.20,.20),'foxg':spikes(6,1,4,1.12,.24,.17),'goldr':spikes(7,2,6,.88,.21,.19,4),'pamp':pampas(8),'flO':bloomf(9,POPP,.42,.118,7),'flC':bloomf(10,COSM,.46,.120,7),'clov':clover(11),'caps':caps(12),'fung':shelfungus(13),'vfl':flowervine(14)}
def flag(seed,asp,sides=7,flat=.86,soil=True):
  """铺地石：圆钝的多边形，顶面放平、微微起伏，边缘一圈磨圆的倒角带几个小缺口，往下直插进土里。长边 1 米，顶在 y=0（A=.012：着色器认的「石板」）"""
  r=np.random.default_rng(seed); a=np.sort((np.arange(sides)+r.uniform(-.26,.26,sides))*6.2831853/sides); q=np.stack([np.cos(a)*r.uniform(.86,1.04,sides),np.sin(a)*r.uniform(.86,1.04,sides)],1)
  for _ in range(2): q=np.stack([.86*q+.14*np.roll(q,-1,0),.14*q+.86*np.roll(q,-1,0)],1).reshape(-1,2)
  q-=(q.max(0)+q.min(0))/2; q/=(q.max(0)-q.min(0)); q[:,1]*=asp; m=len(q); chip=np.clip(np.interp(np.arange(m),np.arange(0,m+4,4),r.random(m//4+2)[:len(np.arange(0,m+4,4))])-.62,0,1)*2.2
  P=[[0,.006,0]]; I=[]; rings=[(.50,.004,0),(.915,.000,.2),(.965,-.007,.7),(.990,-.021,1.),(1.0,-.045,.8),(1.012,-.10,.3),(1.05,-.28,0)]
  for k,(sc,y,c_) in enumerate(rings):
    for t in range(m): w=sc-chip[t]*.045*c_; P.append([q[t,0]*w,y-chip[t]*.022*c_+(r.normal(0,.0016) if k<2 else 0),q[t,1]*w])
  for t in range(m): I.append([0,1+(t+1)%m,1+t])
  for k in range(len(rings)-1):
    for t in range(m): c=1+k*m+t; d=1+k*m+(t+1)%m; I+=[[c,d,c+m],[d,d+m,c+m]]
  P=np.array(P); f=np.array(I); fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); 
  if fn[:m,1].mean()<0: f=f[:,::-1]; fn=-fn
  n=np.zeros_like(P); [np.add.at(n,f[:,j],fn) for j in range(3)]; n[:1+m]=[0,1,0]; rr=np.r_[0,np.repeat(np.arange(len(rings)),m)]; c=np.zeros((len(P),4)); c[:,0]=np.array([1.,1.,1.,1.,.94,.80,.55,.34])[rr]; c[:,2]=.06; c[:,3]=.012; return dict(p=P,n=nz(n),u=np.zeros((len(P),2)),c=c,i=f)
def willow1(seed):
  """垂柳：柳条分束，长的快到地、短的只有一半，束间留空，下摆参差"""
  r=np.random.default_rng(seed); b=B(); tp=curve([0,-.35,0],[-.3,1.6,0],[.35,3.1,.1],6); trunk(b,tp,[.6,.42,.36,.32,.29,.26],8,rep=2,ao=np.linspace(.75,.6,6),lobes=.14,ph=seed); ends=[]
  for k in range(7):
    a=k*6.283/7+r.uniform(-.25,.25); L_=r.uniform(1.9,2.8); e=np.array([.35+np.cos(a)*L_,5.2+r.uniform(-.5,.8),np.sin(a)*L_]); q=curve(tp[-1],tp[-1]+(e-tp[-1])*[.3,.8,.3],e,5); trunk(b,q,np.linspace(.17,.03,5),5,rep=1,ao=np.full(5,.62),wind=np.linspace(0,.2,5)); ends.append(e)
  ends+=[np.array([.35,6.2,0]),np.array([1.1,5.7,.8]),np.array([-.5,5.8,-.7])]; cen=np.array([.35,4.6,0]); crown(b,[(e,r.uniform(.95,1.45)) for e in ends],8.5,[CELL(2,0)],1.45,cen,3.6,2.4,7.2,r,wind=.5,up=.6)
  for ring,(rad,yt,n,ln) in enumerate([(3.4,5.0,34,3.7),(2.6,5.8,20,3.3),(1.5,6.1,9,2.6)]):
    nb=8; bund=r.uniform(.42,1.18,nb); ph=r.random()*6.28
    for k in range(n):
      a=ph+(k+r.uniform(-.35,.35))*6.283/n; z=(a-ph)/6.283*nb; fz=z-np.floor(z)
      if ring<2 and (fz<.16 or fz>.90) and r.random()<.85: continue
      d=np.array([np.cos(a),0,np.sin(a)]); s_=np.cross(d,[0,1,0]); R_=rad*r.uniform(.84,1.12)*(1+.10*np.sin(a*3+seed)); w=.46*r.uniform(.7,1.25); L=min(ln*r.uniform(.70,1.18)*bund[int(z)%nb],yt-.35); u0,v0,u1,v1=WI; hu=(u1-u0)*.5; uo=u0+hu*r.integers(2); P=[];U=[];Cc=[]
      for j,t in enumerate((0,.18,.55,1)): c=cen*[1,0,1]+d*(R_*(.70+.36*min(1,t*4)-.08*t))+[0,yt+r.uniform(-.1,.1)*(j==0)+(.18 if j==1 else 0)-L*t,0]; w_=w*(.16 if j==0 else 1-.45*t); P+=[c-s_*w_*.6,c+s_*w_*.6]; vv=v1-(v1-v0)*min(1,L/3.2)*(1-t); U+=[(uo,vv),(uo+hu,vv)]; g=.56+.28*(ring==0)+.12*(1-t); Cc+=[[g,.25+.9*t,(k*.37)%1,1]]*2
      I=[];[I.extend([[2*j,2*j+2,2*j+1],[2*j+1,2*j+2,2*j+3]]) for j in range(3)]; b.add(P,nz(np.array(P)-cen+[0,1.2,0]),U,Cc,I)
  return b.out()
def pine1(seed,far=False):
  """松树：枝层更密、长短不齐、每枝下垂不同，树尖收细；不再像一把把撑开的纸伞"""
  r=np.random.default_rng(seed); b=B(); H=9.8; pts=[[0,-.4,0],[0,1.2,0],[0,H*.55,0],[0,H*.95,0]] if not far else [[0,-.4,0],[0,H*.97,0]]; tube(b,pts,[.34,.25,.14,.03] if not far else [.3,.05],6 if not far else 3,BARK,ao=[.7,.5,.4,.4] if not far else [.5,.3],flare=.35 if not far else 0); W=13 if not far else 11; u0,v0,u1,v1=PN; vm=(v0+v1)/2
  for w in range(W):
    t=w/(W-1); y=1.5+(H-1.5)*(t**.94); L=2.55*(1-t)**.86+.36; m=max(4,int(round((8 if not far else 6)*(1-t*.45)))); a0=w*2.4+r.random()*.8
    for k in range(m):
      a=a0+k*6.283/m+r.uniform(-.30,.30); d=np.array([np.cos(a),0,np.sin(a)]); l=L*r.uniform(.66,1.18); side=np.cross(d,[0,1,0]); wd=max(l*np.pi/m*.98,.24)*r.uniform(.8,1.1); rnd=r.random(); dr=r.uniform(.30,.62)*(1-t*.35); y_=y+r.uniform(-.22,.22)*(1-t); tw=r.uniform(-.25,.25)
      f=lambda s,q:d*l*s*(1 if q==0 or s<.9 else .84)+[0,y_+.55*(1-s)**1.3*min(1,L)-dr*l*.72*s+.16*l*max(0,s-.62)*2,0]+side*wd*q*(.26+.74*s if s<.9 else .60)-np.array([0,(abs(q)*.20+q*tw*.5)*l*s,0]); ss_=[.0,.5,1.] if not far else [0,1.]; P=[];U=[];Cc=[]
      for s in ss_:
        for q in(-1,0,1): P.append(f(s,q)); U.append((u0+(u1-u0)*s,[v0,vm,v1][q+1])); Cc.append([np.clip(.36+.44*s+.24*t-(.08 if q else 0),.15,1),.30*s,rnd,1])
      I=[]
      for j in range(len(ss_)-1):
        for q in(0,1): i=j*3+q; I+=[[i,i+1,i+4],[i,i+4,i+3]]
      P=np.array(P); b.add(P,nz(P*[1,0,1]*.9+[0,.55*L,0]),U,Cc,I)
  for k in range(2):
    d=np.array([[1.,0,0],[0,0,1.]][k]); P=[np.array([0,H-1.05,0])-d*.46,np.array([0,H-1.05,0])+d*.46,[0,H+.5,0]]; b.add(P,nz(np.array([-d*.8+[0,.5,0],d*.8+[0,.5,0],[0,1,0]])),[(u0+.05,v0+.03),(u0+.05,v1-.03),(u1,vm)],[[.7,.2,.5,1]]*2+[[1,.35,.5,1]],[[0,1,2]])
  return b.out()
ML={**NEW,'willow':willow1(1),'pine':pine1(1),'pineF':pine1(2,True),'broad':oak(7),'young':young(3),'young_b':young(8),'elder':elder(11),'elder_b':elder(23),'elderF':elder(11,True),'ivy':ivy(3),'ivyW':rockivy(R0,3.30,2.2,(.15,2.0),18,5,(.90,1.0)),'ivyE':rockivy(R4,1.72,1.1,(.8,2.8),13,8,(.90,1.0)),'arch':arch(4),'bramble':bramble(6),**{f'tstone{k}':flag(70+k,a,n_) for k,(a,n_) in enumerate(((.80,7),(.70,6),(.88,8)))},**{f'paver{k}':flag(40+k,a,n_,.88,False) for k,(a,n_) in enumerate(((.56,7),(.68,6),(.84,7)))}}
hd={};bl=[];off=0
for k,m in ML.items():
  assert len(m['p'])<65536; p=m['p'].astype('<f4').tobytes(); n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes(); u=np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes(); c=np.clip(np.round(m['c']*255*[.9,1,1,1]),0,255).astype('u1').tobytes(); i=m['i'].astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4)
  hd[k]=[off,len(m['p']),len(m['i'])*3]; q=p+n+u+c+i; bl.append(q); off+=len(q); print(k,len(m['i']),'面',len(m['p']),'点',np.round(m['p'].min(0),2),np.round(m['p'].max(0),2))
j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(OUT+'/own_models.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('own_models.bin',off)
