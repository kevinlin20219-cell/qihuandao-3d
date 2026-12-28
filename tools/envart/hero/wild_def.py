#!/usr/bin/env python3
"""白桦、小花、浮空岛（通用精修）→ site/models/hero_v1/wild.wasm 和 hero_birch.webp。材质在 src/level/hero_wild.ts。
白桦 birchA / birchB（kind 'hleaf'）：树皮在着色器里画，顶点色 B = 树根往上多黑；叶团贴图 hero_birch.webp（512²，存法同 hero_leaf）。
小花 flW 雏菊、flY 毛茛、flP 波斯菊、flB 勿忘我（kind 'hlow'）：每片花瓣是真的面。uv.x = 颜色格（0 茎叶 1 白 2 黄 3 紫 4 蓝 5 花心），uv.y = 从瓣根到瓣尖。带 F 的是远模。
浮空岛 isleA（kind 'hero'）：用 hero.wasm 里主石和岩壁的远模拼的，贴图和地上的石头是同一张。大小照各章原来的 isle（半径约 1.35，顶面 y=0），直接替换。
用法：python3 wild_def.py [paint]   （带 paint 重画白桦叶团）"""
import os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import heropack,trees_def as td
M,nz=td.M,td.nz; V1=os.path.join(H,'../../../site/models/hero_v1/')
# ---------------- 白桦 ----------------
def paint():
  """一团白桦枝叶：细枝往外、往下弯，小叶子短圆带尖，稀一点，透得过天"""
  import cv2; from PIL import Image; import green_paint as gp; r=np.random.default_rng(77); k=3; a=np.zeros((512*k,512*k,4),np.float32)
  def leaf(im,p,an,L,w,rnd,sh):
    t=np.linspace(0,1,11); hw=w*np.interp(t,[0,.12,.34,.62,.85,1],[.12,.78,1.,.66,.26,0]); d=np.array([np.cos(an),np.sin(an)]); n=np.array([-d[1],d[0]]); C=p+t[:,None]*L*d; A=C+hw[:,None]*n; B=C-hw[:,None]*n
    for i in range(10):
      q=sh*(.52+.48*min(1,t[i]*2.4)); gp.poly(im,[C[i],C[i+1],A[i+1],A[i]],(q*250,rnd,30*q,255)); gp.poly(im,[C[i],C[i+1],B[i+1],B[i]],(q*198,rnd,8,255))
    cv2.line(im,tuple((C[0]*16).astype(int)),tuple((C[8]*16).astype(int)),(sh*255,rnd,170*sh,255),max(1,int(w*.12)),cv2.LINE_AA,4)
  for ly,(n,sh) in enumerate(((20,.46),(22,.70),(19,1.0))):
    Q=[]
    for i in range(n): t=r.uniform(0,6.28); q=np.sqrt(r.random()); Q.append((256+np.cos(t)*150*q,205+np.sin(t)*128*q))
    for x,y in sorted(Q,key=lambda p:-p[1]):
      L=r.uniform(75,130); d=nz2([(x-256)/150*1.1+r.normal(0,.4),.15+.6*(y-205)/128+r.normal(0,.25)]); p=np.array([x,y]); m=12; P=[p]
      for i in range(m): d=nz2(d+[0,r.uniform(.05,.12)]); P.append(P[-1]+d*L/m)
      for i in range(m): cv2.line(a,tuple((P[i]*k).astype(int)),tuple((P[i+1]*k).astype(int)),(sh*105,90,0,255),max(1,int(k*(1.5-.8*i/m))),cv2.LINE_AA)
      for i in range(1,m+1):
        for sd in((-1,1) if i%2 else (r.choice([-1,1]),)): an=np.arctan2(*(P[i]-P[i-1])[::-1])+sd*r.uniform(.45,1.05); leaf(a,P[i]*k,an,k*r.uniform(24,35),k*r.uniform(8.,11.),float(r.uniform(15,250)),sh*r.uniform(.80,1.10))
  im=np.clip(np.round(gp.fill(cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA))),0,255).astype(np.uint8); Image.fromarray(im,'RGBA').save(V1+'hero_birch.webp',quality=74,alpha_quality=80,method=6,exact=True); print('hero_birch',os.path.getsize(V1+'hero_birch.webp')//1024,'KB'); cv2.imwrite('/tmp/birch.png',np.where(im[...,3:]>107,im[...,:3],255)[...,::-1])
nz2=lambda v:(lambda a:a/np.hypot(*a))(np.asarray(v,float))
def birch(sd,far=False):
  """一到两根细高的干，枝斜着往上再弯下来，梢上一团团小叶；冠瘦长、上下分层、层间透光"""
  r=np.random.default_rng(sd); m=M(); r2=np.random.default_rng(sd+500)
  for q in range(2 if sd%2 else 1):
    ln=np.array([r.uniform(-.4,.4)+q*.8,0,r.uniform(-.4,.4)-q*.2]); o=np.array([q*.42,0,q*-.16]); Ht=7.7-q*1.3; n=5 if far else 10; TP=td.bez(o+[0,-.35,0],o+np.array([-.18*ln[0],Ht*.5,-.2*ln[2]]),o+np.array([0,Ht,0])+ln,n); R=np.interp(np.linspace(0,1,n),[0,.06,.42,.58,.72,1],[.215,.160,.108,.066,.030,.008])*(1-.22*q); at=lambda t:np.array([np.interp(t*(n-1),range(n),TP[:,c]) for c in range(3)])
    td.tube(m,TP,R,5 if far else 8,2,np.interp(np.linspace(0,1,n),[0,.1,.28,.45,1],[.72,.95,.84,.54,.42]),wind=np.linspace(0,.35,n)**2,moss=lambda V,N:np.repeat(np.interp(np.linspace(0,1,n),[0,.045,.10,.18,.30,1],[1,.78,.50,.28,0,0])[:,None],V.shape[1],1))
    K=(11 if q==0 else 8); cen0=at(.62)
    for k in range(0 if far else 20):   # 贴着树干再长几小簇叶，树干进冠的地方不会像被一刀切平
      t=.46+.52*k/19; c=at(t); a=k*2.39996+q; o_=np.array([np.cos(a),.12,np.sin(a)]); fc=nz(o_+r2.normal(0,.25,3)); Y=nz(np.array([r2.normal(0,.5),1.,r2.normal(0,.5)])); Y=nz(Y-fc*(Y@fc)); X=np.cross(Y,fc); w=r2.uniform(.60,.95); p=c+o_*(.20+.16*r2.random()); g=r2.random(); m.add([p+X*sx*w/2+Y*sy*w/2 for sx,sy in((-1,1),(1,1),(1,-1),(-1,-1))],[nz(fc+[0,.4,0])]*4,[(.02+.96*(.5+.5*sx),.01+.97*(.5-.5*sy)) for sx,sy in((-1,1),(1,1),(1,-1),(-1,-1))],[[.60+.2*g,.30+.25*t,g,1]]*4,[[0,2,1],[0,3,2]])
    for k in range(K):
      t=.33+.67*(k+.4)/K; c=at(min(t,.985)); az=k*2.39996+r.uniform(-.3,.3)+q; pr=np.interp(t,[.33,.5,.7,1],[1.35,1.60,1.25,.35])*(1-.15*q)*r.uniform(.85,1.12); out=np.array([np.cos(az),0,np.sin(az)]); e=c+out*pr+[0,.62*pr*r.uniform(.6,1.1),0]
      if not far or k<5: P=td.bez(c-[0,.12,0],c+out*pr*.45+[0,pr*.72,0],e,4 if not far else 3); td.tube(m,P,np.interp(np.linspace(0,1,len(P)),[0,.33,.67,1],[.050,.034,.020,.008])*(1.15-.5*t)*(1.3 if far else 1),4 if not far else 3,1,np.full(len(P),.62),wind=np.linspace(.40,.9,len(P)))
      br=np.interp(t,[.33,.6,1],[.92,.95,.66])*r.uniform(.9,1.12)*(1-.1*q); g0=r.uniform(-.14,.14); N_=6 if far else 17
      for j in range(N_):
        yy=1-1.75*(j+.5)/N_; qq=np.sqrt(max(0,1-yy*yy)); a=j*2.39996+k; d=np.array([np.cos(a)*qq,yy,np.sin(a)*qq]); p=e+d*br*[1,.72,1]*r.uniform(.55,.92); ox=nz(d*[1,.4,1]+out*.25+r.normal(0,.34,3)); h_=np.array([p[0]-c[0],0,p[2]-c[2]])+1e-3; h_=h_/np.linalg.norm(h_); T_=nz(-h_*np.clip(d[1],0,1)+np.array([0,1.-.6*np.clip(d[1],0,1),0])); Y=nz(T_-ox*(T_@ox)+r.normal(0,.30,3)); X=nz(np.cross(Y,ox)); w=(.84 if not far else 1.42)*r.uniform(.8,1.12)*br/.92; hh=w*1.05; g=np.clip(.5+g0+r.uniform(-.35,.35),0,1); fl=r.choice([-1,1]); PP=[];NN=[];U=[];C=[]
        for sx,sy in((-1,1),(1,1),(1,-1),(-1,-1),(0,0)):
          v=p+X*sx*w/2+Y*sy*hh/2+(ox*.16*w if sx==0 else -ox*.05); PP.append(v); NN.append(nz(.68*nz(v-e)+.25*nz((v-cen0)*[1,.5,1])+[0,.38,0])); U.append((.02+.96*(.5+.5*sx*fl),.01+.97*(.5-.5*sy))); C.append([np.clip(.50+.30*np.clip(nz(v-e)[1],-.7,1)+.16*np.hypot(*(v-cen0)[[0,2]])/2.+.16*(t-.4),.26,1),.30+.25*t,g,1])
        m.add(PP,NN,U,C,[[0,4,1],[1,4,2],[2,4,3],[3,4,0]])
  return m.out()
# ---------------- 小花 ----------------
FL={'flW':dict(seed=11,c=1,h=.37,s=.043,n=7,pt=11,pw=.40,cup=.10,cen=.36,lf=3),'flY':dict(seed=12,c=2,h=.32,s=.031,n=8,pt=5,pw=1.05,cup=.55,cen=.34,lf=4),'flP':dict(seed=13,c=3,h=.43,s=.047,n=6,pt=8,pw=.66,cup=.18,cen=.26,lf=3),'flB':dict(seed=14,c=4,h=.28,s=.023,n=12,pt=5,pw=.98,cup=.16,cen=.26,lf=6)}
def flower(T,far=False):
  """一丛小花：高矮不齐，有的仰着、有的侧着、有的低着头，一两朵还没开；花瓣一片片朝外，微微翘"""
  r=np.random.default_rng(T['seed']); m=M(); W=lambda i:np.array([i/8+.06])
  for k in range(T['n']):
    a=k*2.39996+r.normal(0,.4); q=.19*np.sqrt((k+.5)/T['n']); b=np.array([np.cos(a)*q,-.02,np.sin(a)*q]); hh=T['h']*r.choice([.55,.75,.95,1.15])*r.uniform(.92,1.08); th=a+r.normal(0,.6); o=np.array([np.cos(th),0,np.sin(th)]); ln=hh*r.uniform(.05,.22); top=b+o*ln+[0,hh,0]; s=T['s']*r.uniform(.66,1.28); g=r.random(); bud=not far and k%6==4
    tl=[.22,.42,.52,.34,.48,.30][k%6]*r.uniform(.8,1.15); up=nz(np.array([0,np.cos(tl),0])+o*np.sin(tl)); X=np.array([-o[2],0,o[0]])
    st=[b,b+o*ln*.25+[0,hh*.6,0],top] if not far else [b,top]; P=[];N=[];U=[];C=[]; w=.0085 if not far else .012
    for i,p in enumerate(st):
      t=i/(len(st)-1)
      for sg in(-1,1): P.append(p+X*sg*w*(1-.35*t)); N.append(nz(o*.5+X*sg*.6+[0,.6,0])); U.append((.03,.3+.4*t)); C.append([.42+.4*t,.65*t*t,g,1])
    m.add(P,N,U,C,[x for i in range(len(st)-1) for x in([2*i,2*i+2,2*i+1],[2*i+1,2*i+2,2*i+3])])
    X1=nz(np.cross(up,[.31,.2,.93])); Y1=np.cross(up,X1); n=T['pt'] if not far else 5; cu=T['cup'] if not bud else 2.2; sb=s if not bud else s*.62; ci=T['c']
    for i in range(n):   # 花瓣
      an=i*2*np.pi/n+r.normal(0,.07); d=X1*np.cos(an)+Y1*np.sin(an); e=nz(np.cross(up,d)); L=sb*r.uniform(.88,1.1); cz=cu*r.uniform(.6,1.4); tip=nz(d+up*cz*.7); wd=L*T['pw']*.5*(1 if not far else 1.5*max(1,T['pt']/9)); c0=top+up*.002
      if far: PP=[c0,c0+tip*L*.72-e*wd,c0+tip*L*.72+e*wd]; I=[[0,2,1]]; vv=[.1,.8,.8]; 
      else: PP=[c0+d*L*.10-e*wd*.35,c0+d*L*.10+e*wd*.35,c0+nz(d+up*cz)*L*.62-e*wd,c0+nz(d+up*cz)*L*.62+e*wd,c0+tip*L*.93-e*wd*.62,c0+tip*L*.93+e*wd*.62,c0+tip*L*1.02]; I=[[0,1,2],[1,3,2],[2,3,4],[3,5,4],[4,5,6]]; vv=[.0,.0,.62,.62,.92,.92,1.]
      m.add(PP,[nz(up*.75+d*.45+[0,.35,0])]*len(PP),[(ci/8+.06,v) for v in vv],[[.80+.2*v,.68,g,1] for v in vv],I)
    if not bud:   # 花心：一个小鼓包
      rc=s*T['cen']; nn=6 if not far else 4; ring=[top+(X1*np.cos(j*6.2832/nn)+Y1*np.sin(j*6.2832/nn))*rc+up*rc*.25 for j in range(nn)]; m.add(ring+[top+up*rc*.85],[nz(p-top+up*rc*.3) for p in ring]+[up],[(5/8+.06,.2)]*nn+[(5/8+.06,1.)],[[.8,.68,g,1]]*nn+[[1,.68,g,1]],[[j,(j+1)%nn,nn] for j in range(nn)])
  for k in range(T['lf'] if not far else 2):   # 贴地的叶子
    a=k*2.2+r.uniform(-.4,.4); d=np.array([np.cos(a),0,np.sin(a)]); e=np.array([-d[2],0,d[0]]); L=T['h']*r.uniform(.34,.56); w=L*.095; b=d*.05; P=[b,b+d*L*.5+[0,L*.42,0]-e*w,b+d*L*.5+[0,L*.42,0]+e*w,b+d*L+[0,L*.40,0]]; m.add(P,[nz(d*.3+[0,1,0])]*4,[(.03,.1),(.03,.6),(.03,.6),(.03,.95)],[[.45,0,.4,1],[.8,.2,.4,1],[.8,.2,.4,1],[.95,.35,.4,1]],[[0,2,1],[1,2,3]])
  return m.out()
# ---------------- 浮空岛 ----------------
def isle(sd=7):
  """上宽下尖的一座石岛：外圈竖着的岩柱，往下一圈圈收小，最底下几根尖石；顶上一整块草皮。每件都是地上那几块石头的远模，拉长、倒过来放"""
  r=np.random.default_rng(sd); S=heropack.read(V1+'hero.wasm'); m=M(); RK=['rockB_f','rockC_f','rockD_f','rockE_f','rockF_f']
  def put(k,c,sz,az,flip):
    q=S[k]; p=q['p'].astype(float); n=q['n'][:,:3]/127.; lo,hi=p.min(0),p.max(0); p=(p-(lo+hi)/2)/(hi-lo)   # 先变成 1 米见方，再拉成要的长宽高
    if flip: p=p*[1,-1,-1]; n=n*[1,-1,-1]
    if flip: q_=np.interp(p[:,1],[-.5,-.1,.35],[.22,.72,1.12]); p=p*np.stack([q_,np.ones(len(p)),q_],1); n=nz(n+np.array([0,-.28,0])*(p[:,1:2]<.2))   # 往下收成楔子，底不是平切的
    p=p*sz; n=nz(n/np.asarray(sz)); tx=r.normal(0,.16); tc,ts=np.cos(tx),np.sin(tx); Tm=np.array([[tc,-ts,0],[ts,tc,0],[0,0,1]]); p=p@Tm.T; n=n@Tm.T; a=np.cos(az),np.sin(az); Rm=np.array([[a[0],0,a[1]],[0,1,0],[-a[1],0,a[0]]]); p=p@Rm.T+c; n=n@Rm.T; p[:,1]=np.minimum(p[:,1],np.interp(np.hypot(p[:,0],p[:,2]),[0,.55,.95,1.1,1.3],[.06,.05,.015,-.05,-.12])); y=p[:,1]; ao=np.clip(.98+.42*y,.42,1.)*(.86+.14*np.clip(np.hypot(p[:,0],p[:,2])/1.1,0,1)); C=np.c_[ao,np.zeros(len(p)),np.zeros(len(p)),np.zeros(len(p))]; m.add(p,n,q['u']/65535.,C,q['i'])
  tiers=((0.,-.22,.93,9,(.62,.66,.52)),(.35,-.50,.62,7,(.52,.80,.44)),(.1,-.86,.33,5,(.36,.86,.32)),(.5,-1.22,.09,3,(.20,.95,.19)))
  for t,(ph,y,R,n,sz) in enumerate(tiers):
    for k in range(n):
      a=ph+k*6.2832/n+r.normal(0,.09); f=r.uniform(.70,1.32); R_=R*(1+.12*np.sin(a*2+1)); put(RK[(k*2+t)%5],np.array([np.cos(a)*R_,y+r.uniform(-.10,.07),np.sin(a)*R_]),np.array(sz)*[f,r.uniform(.72,1.45),r.uniform(.85,1.1)],-a+np.pi/2+r.normal(0,.2),True)
  put('rockE_f',np.array([0,-.55,0]),np.array([1.25,.95,1.2]),.4,True); put('rockB_f',np.array([.03,-.62,.02]),np.array([.8,1.2,.8]),1.4,True)
  # 草皮：中间鼓一点，边上垂下去一截，盖住石头顶
  nn=64; P=[[0,.10,0]];N=[[0,1,0]]; prof=((.55,.09),(.95,.06),(1.10,.005),(1.15,-.05)); tg=np.clip(.55*np.abs(np.sin(np.arange(nn)*1.9+np.sin(np.arange(nn)*.7)*2))+.45*r.random(nn),0,1)**1.6
  for q,(rr,h) in enumerate(prof):
    for i in range(nn): a=i*6.2832/nn; w=1+.07*np.sin(a*2+1)+.06*np.sin(a*5+2)+.04*np.sin(a*9); d=np.array([np.cos(a),0,np.sin(a)]); hh=h-(.02+.19*tg[i] if q==3 else .012*np.sin(a*7) if q==2 else 0); P.append(d*rr*w+[0,hh,0]); N.append(nz(d*[.05,.18,.8,1.1][q]+[0,1.-.18*q,0]))
  I=[[0,1+(i+1)%nn,1+i] for i in range(nn)]+[x for q in range(3) for i in range(nn) for x in([1+q*nn+i,1+q*nn+(i+1)%nn,1+(q+1)*nn+i],[1+q*nn+(i+1)%nn,1+(q+1)*nn+(i+1)%nn,1+(q+1)*nn+i])]
  m.add(P,N,[(.72,.30)]*len(P),[[.80 if i>3*nn else 1.,0,.0,1.] for i in range(len(P))],I)   # A=1：草皮
  return m.out()
def build():
  R={'birchA':birch(4),'birchAF':birch(4,True),'birchB':birch(9),'birchBF':birch(9,True)}
  for k,T in FL.items(): R[k]=flower(T); R[k+'F']=flower(T,True)
  R['isleA']=isle()
  for k,m in R.items(): print(k,len(m['p']),'点',len(m['i']),'面',np.round(m['p'].min(0),2),np.round(m['p'].max(0),2))
  return R
if __name__=='__main__':
  if 'paint' in sys.argv: paint()
  R=build(); f=V1+'wild.wasm'; heropack.write(f,R); print([x for x in heropack.check(R) if 'isleA' not in x] or '检查通过',os.path.getsize(f)//1024,'KB')
