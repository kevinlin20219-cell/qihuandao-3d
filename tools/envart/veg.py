#!/usr/bin/env python3
"""植被和石头模型（numpy 直接建网格）→ models.bin。顶点：pos f32×3、normal i8×4、uv u16×2、col u8×4（R 遮蔽 G 风权重 B 随机/材质 A 预留），索引 u16"""
import numpy as np, struct, json, os
OUT=os.environ.get('OUT','/home/claude/w'); 
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class B:
  def __init__(s): s.p=[];s.n=[];s.u=[];s.c=[];s.i=[];s.k=0
  def add(s,p,n,u,c,i):
    p=np.asarray(p,float); m=len(p); s.p.append(p); s.n.append(np.broadcast_to(np.asarray(n,float),(m,3))); s.u.append(np.asarray(u,float)); s.c.append(np.broadcast_to(np.asarray(c,float),(m,4))); s.i.append(np.asarray(i)+s.k); s.k+=m
  def out(s): return dict(p=np.concatenate(s.p),n=nz(np.concatenate(s.n)),u=np.concatenate(s.u),c=np.concatenate(s.c),i=np.concatenate(s.i).reshape(-1,3))
CELL=lambda x,y,w=1,h=1,m=.004:(x/4+m,y/4+m,(x+w)/4-m,(y+h)/4-m)
def tube(b,pts,rad,sides,uv,wind=None,ao=None,flare=0,seed=0):
  pts=np.asarray(pts,float); rad=np.asarray(rad,float); m=len(pts); tg=nz(np.gradient(pts,axis=0)); r=np.random.default_rng(seed); ref=np.array([.3,.1,1.]); s0=nz(np.cross(tg[0],ref)); u0,v0,u1,v1=uv; P=[];Nn=[];U=[];Cc=[]
  wind=np.zeros(m) if wind is None else wind; ao=np.ones(m) if ao is None else ao; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]); ph=r.random()*6
  for k in range(m):
    s0=nz(s0-tg[k]*(s0@tg[k])); t0=np.cross(tg[k],s0); a=np.arange(sides+1)*6.2832/sides; d=np.cos(a)[:,None]*s0+np.sin(a)[:,None]*t0; f=1+(flare*np.maximum(0,np.cos(a*2.5+ph))**2 if k==0 else 0)+(flare*.35*np.maximum(0,np.cos(a*2.5+ph))**2 if k==1 else 0)
    f=np.broadcast_to(f,a.shape).copy(); f[-1]=f[0]; P.append(pts[k]+d*rad[k]*f[:,None]); Nn.append(d); vv=(k%2) if m>2 else k; U.append(np.stack([u0+(u1-u0)*np.arange(sides+1)/sides,np.full(sides+1,v0+(v1-v0)*vv)],1)); Cc.append(np.tile([ao[k],wind[k],.5,0],(sides+1,1)))
  I=[]
  for k in range(m-1):
    for j in range(sides): a=k*(sides+1)+j; q=a+sides+1; I+=[[a,q,a+1],[a+1,q,q+1]]
  b.add(np.concatenate(P),np.concatenate(Nn),np.concatenate(U),np.concatenate(Cc),I)
def curve(a,c,d,n): t=np.linspace(0,1,n)[:,None]; return (1-t)**2*np.array(a)+2*t*(1-t)*np.array(c)+t*t*np.array(d)
def card(b,c,n,up,w,h,uv,nrm,col,bend=0):
  """一片叶团：中心 c，朝向 n，up 方向；bend 时沿横向折一下（4 面）"""
  n=nz(np.asarray(n,float)); r=nz(np.cross(up,n)); u=np.cross(n,r); u0,v0,u1,v1=uv; c=np.asarray(c,float)
  if bend==0:
    P=[c-r*w/2-u*h/2,c+r*w/2-u*h/2,c+r*w/2+u*h/2,c-r*w/2+u*h/2]; U=[(u0,v1),(u1,v1),(u1,v0),(u0,v0)]; I=[[0,1,2],[0,2,3]]
  else:
    P=[c-r*w/2-u*h/2-n*bend,c+r*w/2-u*h/2-n*bend,c+r*w/2+u*h/2-n*bend,c-r*w/2+u*h/2-n*bend,c]; um,vm=(u0+u1)/2,(v0+v1)/2; U=[(u0,v1),(u1,v1),(u1,v0),(u0,v0),(um,vm)]; I=[[0,1,4],[1,2,4],[2,3,4],[3,0,4]]
  P=np.array(P); N_=nrm(P) if callable(nrm) else nrm; C=col(P) if callable(col) else col; b.add(P,N_,U,C,I)
def crown(b,blobs,cards,uvs,size,cen,R,H0,H1,r,flat=.8,bend=.22,wind=.6,up=.35):
  lf=.7 if uvs is CH else 1.
  """树冠：每个叶团球面上布卡片；法线 = 叶团球 + 整冠球混合；遮蔽按离冠面深度和高度"""
  cen=np.array(cen,float)
  for (bc,br) in blobs:
    bc=np.array(bc,float); m=max(3,int(cards*br*br)); g=np.arange(m)+.5; ph=np.arccos(1-2*g/m); th=np.pi*(1+5**.5)*g+r.random()*6
    D=np.stack([np.cos(th)*np.sin(ph),np.cos(ph)*flat,np.sin(th)*np.sin(ph)],1)
    for d in D:
      if d[1]<-.62 and r.random()<.7: continue
      p=bc+d*br*r.uniform(.62,.95); n=nz(nz(d)+r.normal(0,.38,3)+np.array([0,up,0])); s=size*r.uniform(.8,1.2); uv=uvs[r.integers(len(uvs))]; 
      if r.random()<.5: uv=(uv[2],uv[1],uv[0],uv[3])
      nf=lambda P,bc=bc,br=br:nz(.62*nz(P-bc)+.38*nz((P-cen)*[1,1.25,1])+[0,.12,0])
      rnd=r.random()
      def cf(P,bc=bc,br=br,rnd=rnd):
        dep=np.clip(np.linalg.norm((P-cen)/[R,R*.85,R],axis=1),0,1.1); hh=np.clip((P[:,1]-H0)/(H1-H0),0,1); loc=np.clip(np.linalg.norm(P-bc,axis=1)/br,0,1.2)
        ao=np.clip(.30+.30*dep**1.5+.26*hh+.22*(loc-.5),.18,1); return np.stack([ao,np.full(len(P),wind)*(.5+.5*hh),np.full(len(P),rnd),np.full(len(P),lf)],1)
      card(b,p,n,[0,1,.01],s,s,uv,nf,cf,bend*s)
BARK=CELL(3,2,.5,1); WB=CELL(3.5,2,.5,1); OA=[CELL(0,0),CELL(1,0)]; BI=[CELL(2,0)]; PN=CELL(3,0,1,1); WI=CELL(0,1,1,2); BU=[CELL(1,1)]; FE=CELL(2,1); FB=[CELL(3,1),CELL(3,1),CELL(1,1)]; LILY=CELL(2,2); LOT=CELL(1,2)
sw=lambda k:((1536+(k%16)*32+16)/2048,(2048-16-32*(k//16))/2048)
WOOD=CELL(1,3); CH=[CELL(2,3)]
def oak(seed,far=False,OA=OA):
  r=np.random.default_rng(seed); b=B(); lean=np.array([r.uniform(-.5,.5),0,r.uniform(-.5,.5)]); top=np.array([0,3.6,0])+lean
  tp=curve([0,-.35,0],[.25*lean[0]*-2,1.6,-.4*lean[2]],top,4 if far else 7); rd=np.linspace(.46,.24,len(tp)); rd[0]=.66; tube(b,tp,rd,5 if far else 8,BARK,ao=np.linspace(.62,.5,len(tp)),flare=0 if far else .75,seed=seed)
  blobs=[]; nb=5 if far else 8; a0=r.random()*6
  for k in range(nb):
    a=a0+k*6.283/nb+r.uniform(-.25,.25); L=r.uniform(2.1,2.9); h=r.uniform(4.2,6.2); e=np.array([np.cos(a)*L,h,np.sin(a)*L])+lean; s=tp[-1]*r.uniform(.72,1.) if k%2 else tp[-1]
    if not far or k<3: q=curve(s,s+(e-s)*[.35,.75,.35],e,3 if far else 4); tube(b,q,np.linspace(.17,.05,len(q)),4 if far else 5,BARK,ao=np.full(len(q),.42),wind=np.linspace(0,.25,len(q)),seed=k)
    blobs.append((e+[0,.35,0],r.uniform(1.25,1.65)))
  blobs.append((np.array([0,7.0,0])+lean,1.9)); blobs.append((np.array([.4,5.6,-.3])+lean,1.9))
  crown(b,blobs,3.2 if far else 13.5,OA,3.1 if far else 1.75,np.array([0,5.3,0])+lean,4.2,3.2,8.8,r); return b.out()
def birch(seed):
  r=np.random.default_rng(seed); b=B(); 
  for q in range(r.integers(1,3)):
    o=np.array([q*.55,0,q*.2]); lean=np.array([r.uniform(-.5,.5)+q*.7,0,r.uniform(-.5,.5)]); H=7.6-q*1.2; tp=curve(o+[0,-.3,0],o+[0,H*.5,0]+lean*.1,o+[0,H,0]+lean,7); tube(b,tp,np.linspace(.15,.03,7),6,WB,ao=np.linspace(.8,.6,7),wind=np.linspace(0,.4,7)**2,flare=.3,seed=q); blobs=[]
    for k in range(9-q*2):
      t=.36+.6*k/8; c=tp[int(t*6)]; a=k*2.4+r.random(); R_=1.35*(1-abs(t-.55)*.9); e=c+[np.cos(a)*R_,.55,np.sin(a)*R_]; tube(b,[c-[0,.3,0],(c+e)/2+[0,.1,0],e],[.045,.03,.012],4,WB,ao=np.full(3,.55),wind=np.array([.1,.25,.4])); blobs.append((e,r.uniform(.72,1.0)))
    blobs.append((tp[-1]+[0,.1,0],.75)); crown(b,blobs,17,BI,1.18,tp[4],2.3,2.2,H+.8,r,wind=1.,bend=.18)
  return b.out()
def pine(seed,far=False,wm=None):
  """松树：一层层往下垂的枝裙，每层错开角度，越往上越小"""
  r=np.random.default_rng(seed); b=B(); H=9.6; tube(b,[[0,-.4,0],[0,1.2,0],[0,H*.55,0],[0,H*.95,0]] if not far else [[0,-.4,0],[0,H*.5,0]],[.34,.25,.14,.03] if not far else [.3,.15],6 if not far else 3,BARK,ao=[.6,.42,.25,.3] if not far else [.5,.3],flare=.35 if not far else 0); W=10 if not far else 6; W=wm[0] if wm else W; sp_=(H-1.75)/(W-1); u0,v0,u1,v1=PN; vm=(v0+v1)/2
  for w in range(W):
    t=w/(W-1); y=1.75+(H-1.75)*(t**.92); L=2.75*(1-t)**.80+.42; m=max(4,int(round((9 if not far else (wm[1] if wm else 6))*(1-t*.5)))); a0=w*.7+r.random()*.4
    for k in range(m):
      a=a0+k*6.283/m+r.uniform(-.1,.1); d=np.array([np.cos(a),0,np.sin(a)]); l=L*r.uniform(.9,1.1); side=np.cross(d,[0,1,0]); wd=max(l*np.pi/m*1.18,.28); rnd=r.random(); dr=.46*(1-t*.35)
      f=lambda s,q:d*l*s*(1 if q==0 or s<.9 else .86)+[0,y+sp_*1.15*(1-s)**1.3*min(1,L)-dr*l*.62*s+.09*l*max(0,s-.7)*2,0]+side*wd*q*(.28+.72*s if s<.9 else .74)-np.array([0,abs(q)*.13*l*s,0])
      ss_=[.0,.5,1.] if not far else [0,1.]; P=[];U=[];Cc=[]
      for s in ss_:
        for q in(-1,0,1): P.append(f(s,q)); U.append((u0+(u1-u0)*s,[v0,vm,v1][q+1])); Cc.append([np.clip(.34+.42*s+.26*t-(.08 if q else 0),.15,1),.30*s,rnd,1])
      I=[]
      for j in range(len(ss_)-1):
        for q in(0,1): i=j*3+q; I+=[[i,i+1,i+4],[i,i+4,i+3]]
      P=np.array(P); b.add(P,nz(P*[1,0,1]*.9+[0,.55*L,0]),U,Cc,I)
  for k in range(2):
    d=np.array([[1.,0,0],[0,0,1.]][k]); P=[np.array([0,H-1.15,0])-d*.60,np.array([0,H-1.15,0])+d*.60,[0,H+.45,0]]; b.add(P,nz(np.array([-d*.8+[0,.5,0],d*.8+[0,.5,0],[0,1,0]])),[(u0+.05,v0+.03),(u0+.05,v1-.03),(u1,vm)],[[.7,.2,.5,1]]*2+[[1,.35,.5,1]],[[0,1,2]])
  return b.out()
def willow(seed):
  r=np.random.default_rng(seed); b=B(); lean=np.array([.7,0,.2]); tp=curve([0,-.35,0],[-.3,1.6,0],[.35,3.1,.1],6); tube(b,tp,[.6,.42,.36,.32,.29,.26],8,BARK,ao=np.linspace(.6,.45,6),flare=.8,seed=seed); ends=[]
  for k in range(7):
    a=k*6.283/7+r.uniform(-.2,.2); e=np.array([.35+np.cos(a)*2.3,5.2+r.uniform(-.3,.5),np.sin(a)*2.3]); q=curve(tp[-1],tp[-1]+(e-tp[-1])*[.3,.8,.3],e,4); tube(b,q,np.linspace(.17,.04,4),5,BARK,ao=np.full(4,.4),wind=np.linspace(0,.2,4)); ends.append(e)
  ends.append(np.array([.35,6.1,0])); cen=np.array([.35,4.6,0]); crown(b,[(e,1.25) for e in ends],8,[CELL(2,0)],1.7,cen,3.6,2.4,7,r,wind=.5,up=.6)
  for ring,(rad,yt,n,ln) in enumerate([(3.35,5.1,26,3.9),(2.6,5.9,17,3.6),(1.6,6.2,8,2.7)]):
    bund=r.uniform(.55,1.15,9)
    for k in range(n):
      if ring==0 and k%26 in(4,11,18,23): continue  # 帘子分束，束间透光
      a=(k+ring*.5)*6.283/n+r.uniform(-.12,.12); d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); R_=rad*r.uniform(.9,1.1); w=.62*r.uniform(.85,1.2); L=ln*r.uniform(.85,1.1)*bund[int(k/n*9)%9]; L=min(L,yt-.5); u0,v0,u1,v1=WI
      P=[];U=[];Cc=[]
      for j,t in enumerate((0,.18,.55,1)): c=cen*[1,0,1]+d*(R_*(.72+.34*min(1,t*4)-.05*t))+[0,yt+(.18 if j==1 else 0)-L*t,0]; P+=[c-s*w*(1-.2*t),c+s*w*(1-.2*t)]; U+=[(u0,v0+(v1-v0)*t),(u1,v0+(v1-v0)*t)]; g=.52+.3*(ring==0)+.12*(1-t); Cc+=[[g,.25+.9*t,(k*.37)%1,1]]*2
      I=[];[I.extend([[2*j,2*j+2,2*j+1],[2*j+1,2*j+2,2*j+3]]) for j in range(3)]; b.add(P,nz(np.array(P)-cen+[0,1.2,0]),U,Cc,I)
  return b.out()
def bush(seed,uvs,m=30,h=.62):
  r=np.random.default_rng(seed); b=B(); crown(b,[([0,.42,0],.62),([.42,.34,.16],.45),([-.36,.32,-.22],.46),([.05,.3,-.45],.4),([-.1,.32,.42],.42)],m,uvs,.62,[0,.25,0],.95,-.1,1.05,r,flat=.9,bend=.2,wind=.45); return b.out()
def fern(seed):
  r=np.random.default_rng(seed); b=B(); n=11
  for k in range(n):
    a=k*6.283/n+r.uniform(-.2,.2); d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); L=r.uniform(.62,.86); w=.17*L/.7; up=r.uniform(.75,1.15); P=[];U=[];Cc=[]; u0,v0,u1,v1=FE
    for t in(0,.35,.7,1): x=L*(t*.92); y=up*L*.95*t*(1-.62*t); c=d*x+[0,y,0]; P+=[c-s*w,c+[0,-.012,0],c+s*w]; vv=v1+(v0-v1)*t; U+=[(u0+.02,vv),((u0+u1)/2,vv),(u1-.02,vv)]; Cc+=[[.45+.55*t,.15+.6*t,r.random(),1]]*3
    I=[];[I.extend([[3*j,3*j+3,3*j+1],[3*j+1,3*j+3,3*j+4],[3*j+1,3*j+4,3*j+2],[3*j+2,3*j+4,3*j+5]]) for j in range(3)]; b.add(P,nz(np.array(P)*[.7,0,.7]+[0,.6,0]),U,Cc,I)
  return b.out()
def blade(b,o,d,L,w,lean,segs,uv,ao0,ao1,rnd,wind=1.,tipw=.0):
  s=np.array([-d[2],0,d[0]]); P=[];U=[];Cc=[]
  for j in range(segs+1):
    t=j/segs; c=np.array(o)+d*L*lean*t*t+[0,L*(t-.28*lean*t*t),0]; ww=w*(1-t)**.7+tipw*t; col=[ao0+(ao1-ao0)*t,wind*t*t,rnd,t]
    if j<segs or tipw: P+=[c-s*ww/2,c+s*ww/2]; U+=[uv,uv]; Cc+=[col,col]
    else: P+=[c]; U+=[uv]; Cc+=[col]
  I=[]
  for j in range(segs):
    a=2*j
    if j<segs-1 or tipw: I+=[[a,a+1,a+3],[a,a+3,a+2]]
    else: I+=[[a,a+1,a+2]]
  b.add(P,nz(np.array([d[0]*.35,1,d[2]*.35])),U,Cc,I)
def grass(seed,n,L,w,rad,segs=2):
  r=np.random.default_rng(seed); b=B()
  for k in range(n): a=r.random()*6.283; q=rad*np.sqrt(r.random()); d=np.array([np.cos(a),0,np.sin(a)]); o=[np.cos(a*1.7+k)*q,-.02,np.sin(a*1.7+k)*q]; blade(b,o,d,L*r.uniform(.6,1.15),w*r.uniform(.8,1.2),r.uniform(.25,.8),segs,(0,0),.3,1,r.random())
  return b.out()
def reed(seed,tops=3):
  r=np.random.default_rng(seed); b=B()
  for k in range(11): a=r.random()*6.283; d=np.array([np.cos(a),0,np.sin(a)]); blade(b,[r.normal(0,.13),-.55,r.normal(0,.13)],d,r.uniform(1.25,2.1),.045,r.uniform(.12,.5),3,sw(3 if k%3 else 5),.45,1.1,r.random(),wind=.8)
  for k in range(tops):
    o=np.array([r.normal(0,.12),-.5,r.normal(0,.12)]); h=r.uniform(1.7,2.2); l=np.array([r.uniform(-.15,.15),0,r.uniform(-.15,.15)]); u,v=sw(3); tube(b,[o,o+[0,h*.6,0]+l*.4,o+[0,h,0]+l],[.012,.01,.006],3,(u,v,u,v),wind=np.array([0,.3,.7])); u,v=sw(14); q=o+[0,h*.88,0]+l*.8; tube(b,[q-[0,.095,0],q-[0,.08,0],q+[0,.07,0],q+[0,.095,0]],[.007,.023,.022,.005],5,(u,v,u,v),wind=np.full(4,.6))
  return b.out()
def lily(seed):
  r=np.random.default_rng(seed); b=B()
  for k,(x,z,s) in enumerate([(0,0,.36),(.52,.2,.27),(-.3,.45,.23),(.16,-.5,.2)]):
    a=r.random()*6.28; u=np.array([np.cos(a),0,np.sin(a)]); w=np.array([-u[2],0,u[0]]); c=np.array([x,.012+k*.003,z]); u0,v0,u1,v1=LILY; b.add([c-u*s-w*s,c+u*s-w*s,c+u*s+w*s,c-u*s+w*s],[0,1,0],[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],[1,0,r.random(),1],[[0,2,1],[0,3,2]])
  if seed%2:
    for q in range(3): a=q*1.05; d=np.array([np.cos(a),0,np.sin(a)]); card(b,[.02,.15,.03],d,[0,1,0],.3,.3,LOT,[0,1,0],[1,.05,.5,1])
    card(b,[.02,.1,.03],[0,1,0],[1,0,.01],.32,.32,LOT,[0,1,0],[.9,.05,.5,1])
  return b.out()
def flower(seed,cx,h,s,n,flat=.35):
  r=np.random.default_rng(seed); b=B()
  for k in range(n):
    a=r.random()*6.283; q=.17*np.sqrt(r.random()); o=np.array([np.cos(a)*q,0,np.sin(a)*q]); H=h*r.uniform(.65,1.15); l=np.array([r.normal(0,.05),0,r.normal(0,.05)]); d=np.array([np.cos(a),0,np.sin(a)]); u=sw(3); blade(b,o,nz(l+[1e-3,0,0]),H,.014,.2,1,u,.5,.9,r.random(),wind=.7,tipw=.01); tip=o+[0,H*.98,0]+nz(l+[1e-3,0,0])*H*.18
    nrm=nz(np.array([d[0]*flat+r.normal(0,.2),1,d[2]*flat+r.normal(0,.2)])); ss_=s*r.uniform(.8,1.2); card(b,tip,nrm,nz(np.array([r.random()-.5,.02,r.random()-.5])),ss_,ss_,CELL((cx%2)*.5,3+(cx//2)*.5,.5,.5,.003),nz(nrm*.5+[0,.8,0]),[1,.7,r.random(),1],-ss_*.12)
    blade(b,o,-d,H*.6,.05,.7,2,sw(3),.45,.9,r.random(),wind=.4)
  return b.out()
def mush(seed):
  r=np.random.default_rng(seed); b=B()
  for k,(x,z,s) in enumerate([(0,0,1),(.13,.07,.65),(-.09,.11,.5)]):
    u,v=sw(1); H=.15*s; tube(b,[[x,-.02,z],[x,H,z]],[.026*s,.018*s],5,(u,v,u,v),ao=[.6,.8]); u,v=sw(0); y=H; prof=[(.004,-.012),(.085,-.008),(.08,.03),(.045,.062),(.0,.072)]
    P=[];Nn=[];I=[];m=8
    for i,(q,h) in enumerate(prof):
      for j in range(m): a=j*6.283/m; P.append([x+q*s*np.cos(a),y+h*s,z+q*s*np.sin(a)]); Nn.append([np.cos(a)*(1 if i else 0),[-1,.1,.6,1,1][i],np.sin(a)*(1 if i else 0)])
    for i in range(4):
      for j in range(m): a=i*m+j; c=i*m+(j+1)%m; I+=[[a,a+m,c],[c,a+m,c+m]]
    b.add(P,Nn,np.tile([u,v],(len(P),1)),[1,0,.5,0],I); u,v=sw(1)
    for j in range(5): a=j*1.256+.3; q=.055*s; c=np.array([x+q*np.cos(a),y+.057*s,z+q*np.sin(a)]); card(b,c,nz(np.array([np.cos(a),1.2,np.sin(a)])),[0,.1,1],.024*s,.024*s,(u,v,u,v),[0,1,0],[1,0,.5,0])
  return b.out()
# ---------- 石头：细分球 + 平面切削（切面感）+ 噪声，按角度分裂法线 ----------
def ico(s):
  t=(1+5**.5)/2; v=nz(np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],float)); f=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
  for _ in range(s):
    d={};V=list(v)
    def mid(a,b):
      k=(min(a,b),max(a,b))
      if k not in d: d[k]=len(V); V.append(nz(V[a]+V[b]))
      return d[k]
    F=[]
    for a,b,c in f: x,y,z=mid(a,b),mid(b,c),mid(c,a); F+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
    v=np.array(V); f=np.array(F)
  return v,f
def rock(seed,sub=3,sc=(1,.72,.86),cuts=15,hard=.93):
  r=np.random.default_rng(seed); v,f=ico(sub); 
  for _ in range(cuts): n=nz(r.normal(0,1,3)*[1,.75,1]); d=r.uniform(.60,.88); e=v@n-d; v=v-np.where(e>0,e,0)[:,None]*n*hard
  ph=r.random((6,3))*6; 
  for k in range(3): w=r.normal(0,1,(3,3))*(1.6*2**k); v=v+nz(v)*(np.sin(v@w[0]+ph[k,0])*np.sin(v@w[1]+ph[k,1]))[:,None]*.05/2**k
  v=v*sc; v[:,1]-=v[:,1].min()*1+.0; v[:,1]-=.12
  fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); fu=nz(fn); # 角平滑
  inc=[[] for _ in v]; [inc[a].append(k) for k,t in enumerate(f) for a in t]; P=[];Nn=[];idx={};I=[]
  for k,t in enumerate(f):
    q=[]
    for a in t:
      g=[j for j in inc[a] if fu[j]@fu[k]>.80]; n=nz(fn[g].sum(0)); key=(a,tuple(np.round(n,2)))
      if key not in idx: idx[key]=len(P); P.append(v[a]); Nn.append(n)
      q.append(idx[key])
    I.append(q)
  P=np.array(P);Nn=np.array(Nn); ao=np.clip(.55+.6*P[:,1]/max(P[:,1].max(),.1),.4,1)*(.8+.2*np.clip(Nn[:,1]+.5,0,1)); return dict(p=P,n=Nn,u=np.zeros((len(P),2)),c=np.stack([ao,np.zeros(len(P)),np.full(len(P),r.random()),np.zeros(len(P))],1),i=np.array(I))
def block(seed,sc=(1.15,.80,.70)):
  """岩壁上的石块：一个歪一点的长方体，棱都切掉，面是平的。原点在中心，朝外的面是 +z"""
  from scipy.spatial import HalfspaceIntersection,ConvexHull
  r=np.random.default_rng(seed); N_=[]; D=[]
  for a in range(3):
    for s_ in(-1,1): n=np.zeros(3); n[a]=s_; N_.append(nz(n+r.normal(0,.13,3))); D.append(1.)
  for a,b in((0,1),(1,2),(0,2)):
    for s1 in(-1,1):
      for s2 in(-1,1): n=np.zeros(3); n[a]=s1; n[b]=s2; N_.append(nz(n+r.normal(0,.10,3))); D.append(r.uniform(1.18,1.31))
  for _ in range(6): N_.append(nz(r.choice([-1,1],3)+r.normal(0,.25,3))); D.append(r.uniform(1.15,1.40))
  h=HalfspaceIntersection(np.c_[np.array(N_),-np.array(D)],np.zeros(3)); v=np.unique(np.round(h.intersections,4),axis=0); P=[];n_=[];I=[];C_=[]
  done=[]
  for n,d in zip(N_,D):
    done.append(1); q=v[np.abs(v@n-d)<2e-3]
    if len(q)<3: continue
    c=q.mean(0); s1=nz(np.cross(n,[.31,.87,.2])); s2=np.cross(n,s1); q=q[np.argsort(np.arctan2((q-c)@s2,(q-c)@s1))]*sc; m=nz(n/np.array(sc)); k=len(P); P+=list(q); bev=len(done)>6; mains=[(nz(N_[e]/np.array(sc)),e) for e in range(6)]; n_+=[m if not bev else nz(.35*m+sum(((N_[e]@(y/np.array(sc))>D[e]-.02)*1.*w for w,e in mains),np.zeros(3))) for y in q]; C_+=[[np.clip((.72+.20*(y/sc[1])+.10*m[1])*(1.24 if len(done)>6 else 1),.42,1),0,0,0] for y in q[:,1]]; I+=[[k,k+a,k+a+1] for a in range(1,len(q)-1)]
  return dict(p=np.array(P),n=np.array(n_),u=np.zeros((len(P),2)),c=np.array(C_),i=np.array(I))
def blob(b,c,r,sw_,rx=0.,ry=0.,rz=0.,ao=1.,wind=0.,sub=1,under=.72):
  """椭球（小动物的身体零件）：底面暗一点"""
  v,f=ico(sub); r=np.array(r if np.ndim(r) else [r]*3,float); cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz); M=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
  p=(v*r)@M.T+c; n=nz(v/r)@M.T; col=np.stack([ao*(under+(1-under)*np.clip(n[:,1]*.5+.55,0,1)),np.full(len(p),wind),np.full(len(p),.5),np.zeros(len(p))],1); b.add(p,n,np.tile(sw(sw_),(len(p),1)),col,f)
def leg(b,p0,p1,r0,r1,sw_,ao=.9): u,v=sw(sw_); tube(b,[p0,p1],[r0,r1],5,(u,v,u,v),ao=[ao,ao*.8])
def deer(seed,horn=True):
  """小鹿：臀、背、胸、颈连成一体，大头大眼睛，腿上粗下细，朝 +z，头转向一边"""
  b=B(); F=19; u,v=sw(F); W=.12; tube(b,[[0,.66,-.40],[0,.69,-.345],[0,.71,-.22],[0,.70,-.02],[0,.72,.16],[0,.78,.28],[.01,.90,.36],[.03,1.03,.41],[.04,1.14,.43]],[.02,.115,.168,.158,.166,.140,.100,.080,.07],10,(u,v,u,v),wind=np.array([0,0,0,0,0,0,.03,.08,W]),ao=np.array([.8,.9,1,1,1,1,1,1,.95]))
  blob(b,[0,.640,.00],[.118,.112,.285],20,sub=2); blob(b,[0,.76,.262],[.085,.12,.075],20,rx=-.5)
  h=np.array([.06,1.235,.475]); RY=np.array([[np.cos(.35),0,-np.sin(.35)],[0,1,0],[np.sin(.35),0,np.cos(.35)]]); blob(b,h,[.108,.110,.135],F,ry=.35,wind=W,sub=2); q=lambda x,y,z:h+np.array([x,y,z])@RY
  blob(b,q(0,-.045,.120),[.066,.058,.082],20,ry=.35,wind=W,sub=2); blob(b,q(0,-.022,.196),[.030,.022,.020],9,wind=W)
  for s_ in(-1,1):
    blob(b,q(s_*.086,.018,.074),[.026,.036,.030],9,ry=.35,wind=W); blob(b,q(s_*.100,.034,.092),.010,7,sub=0,wind=W); blob(b,q(s_*.150,.085,-.045),[.092,.046,.018],F,rz=s_*.45,ry=.35,wind=W); blob(b,q(s_*.150,.083,-.034),[.066,.028,.012],13,rz=s_*.45,ry=.35,wind=W)
    if horn: u9=sw(16); [tube(b,P,R_,5,(*u9,*u9),wind=np.full(len(P),W)) for P,R_ in(([q(s_*.045,.095,-.01),q(s_*.10,.22,-.05),q(s_*.12,.34,-.02)],[.018,.014,.006]),([q(s_*.092,.20,-.045),q(s_*.17,.27,.02)],[.012,.005]))]
    for z in(.215,-.265):
      k=.012 if z>0 else -.05; tube(b,[[s_*.082,.72,z],[s_*.088,.54,z],[s_*.088,.33,z+k],[s_*.088,.07,z+.01]],[.082 if z<0 else .070,.062,.034,.026],7,(u,v,u,v),ao=np.array([.95,.9,.85,.8])); leg(b,[s_*.088,.085,z+.01],[s_*.088,-.03,z+.016],.030,.036,9)
  blob(b,[0,.775,-.405],[.045,.080,.036],7,rx=-.45); r=np.random.default_rng(seed)
  for k in range(12): a=r.uniform(.30,1.05)*(1 if k%2 else -1); z=-.27+k*.038; blob(b,[np.sin(a)*.166,.708+np.cos(a)*.164,z],[.017,.009,.019],7,rz=-a,sub=0)
  return b.out()
def rabbit(seed):
  b=B(); F=12 if seed%2 else 20; blob(b,[0,.12,-.02],[.085,.10,.125],F,sub=2); blob(b,[0,.23,.10],[.062,.060,.070],F); blob(b,[0,.105,-.145],.038,7)
  for s_ in(-1,1):
    blob(b,[s_*.026,.345,.075],[.019,.078,.011],F,rx=-.18,rz=-s_*.12,wind=.10); blob(b,[s_*.026,.345,.083],[.010,.060,.008],13,rx=-.18,rz=-s_*.12,wind=.10,sub=0); blob(b,[s_*.052,.242,.125],.011,9,sub=0); blob(b,[s_*.062,.045,-.03],[.030,.042,.070],F); blob(b,[s_*.036,.025,.105],[.020,.028,.034],F,sub=0)
  blob(b,[0,.222,.170],[.012,.009,.008],13,sub=0); return b.out()
def squir(seed):
  b=B(); F=6; blob(b,[0,.11,0],[.055,.085,.060],F,rx=-.15); blob(b,[0,.105,.022],[.036,.066,.045],1); blob(b,[0,.215,.035],[.045,.042,.052],F); u,v=sw(2); tube(b,[[0,.05,-.05],[0,.09,-.13],[0,.20,-.155],[0,.30,-.115],[0,.33,-.05]],[.022,.050,.062,.056,.018],7,(u,v,u,v),wind=np.array([0,.02,.06,.1,.12]))
  for s_ in(-1,1): blob(b,[s_*.026,.262,.020],[.011,.022,.009],F,sub=0); blob(b,[s_*.034,.224,.066],.008,9,sub=0); blob(b,[s_*.042,.035,.03],[.020,.030,.040],F,sub=0); leg(b,[s_*.04,.145,.03],[s_*.014,.135,.080],.012,.010,F)
  blob(b,[0,.140,.092],[.016,.018,.016],2,sub=0); blob(b,[0,.210,.088],.007,9,sub=0); return b.out()
def frog(seed):
  b=B(); blob(b,[0,.055,0],[.062,.045,.075],3,rx=-.25); blob(b,[0,.045,.012],[.050,.034,.062],8,rx=-.25)
  for s_ in(-1,1): blob(b,[s_*.032,.098,.035],.020,3,sub=1); blob(b,[s_*.036,.103,.048],.012,9,sub=0); blob(b,[s_*.062,.030,-.03],[.022,.026,.048],3,ry=s_*.4); blob(b,[s_*.066,.010,.025],[.018,.008,.030],5,ry=s_*.5,sub=0); blob(b,[s_*.045,.020,.055],[.011,.022,.014],3,sub=0)
  return b.out()
def duck(small):
  """鸭子：浮在水上，水线在 y=0，朝 +z"""
  b=B(); A_,B2,Hd=(8,8,8) if small else(16,1,5); blob(b,[0,.055,0],[.115,.085,.185],A_,sub=2); blob(b,[0,.10,-.17],[.05,.03,.07],B2,rx=.6); blob(b,[0,.14,.115],[.045,.075,.045],1 if not small else 8,rx=.25); blob(b,[0,.225,.140],[.058,.054,.062],Hd); blob(b,[0,.212,.212],[.026,.012,.040],10)
  for s_ in(-1,1): blob(b,[s_*.098,.085,-.02],[.026,.052,.125],2 if not small else 10,rx=-.10); blob(b,[s_*.046,.242,.172],.010,9,sub=0)
  if not small: ring(b,[0,.178,.125],.045,.010,sw_=7,m=8)
  return b.out()
def pot():
  """篝火上的吊锅：三脚架 + 小铁锅 + 汤勺"""
  b=B()
  for k in range(3): a=k*2.0944+.5; log(b,[np.cos(a)*.72,-.06,np.sin(a)*.72],[-np.cos(a)*.07,1.46,-np.sin(a)*.07],.028,.022,6)
  ring(b,[0,1.36,0],.05,.016); rope(b,[0,1.34,0],[0,.92,0],0,.009); lathe(b,[(.03,.52),(.13,.53),(.185,.60),(.20,.70),(.180,.79),(.195,.815)],12,9); lathe(b,[(.175,.785),(0,.785)],12,10,ao=.9); a=np.linspace(0,np.pi,9); P=np.stack([np.cos(a)*.185,.80+np.sin(a)*.14,0*a],1); u,v=sw(9); tube(b,P,np.full(9,.008),4,(u,v,u,v)); log(b,[.05,.72,.05],[.17,1.02,.12],.010,.012,5); return b.out()
def rug():
  """野餐毯：条纹、四边流苏，上面一个藤篮和两只杯子"""
  b=B(); r=np.random.default_rng(3)
  for k in range(9): z=(k-4)*.17; box(b,[0,.018+.004*(k%2),z],[1.25+r.normal(0,.01),.014,.172],[0,1,0,1,15,1,0,1,0][k])
  for s_ in(-1,1):
    for k in range(16): box(b,[s_*.66,.016,(k-7.5)*.095],[.075,.008,.022],1)
  lathe(b,[(.12,.03),(.16,.06),(.17,.16),(.185,.20),(.15,.205)],12,12,o=[-.28,0,-.35]); lathe(b,[(.15,.19),(0,.215)],12,0,o=[-.28,0,-.35]); a=np.linspace(0,np.pi,8); u,v=sw(16); tube(b,np.stack([-.28+np.cos(a)*.17,.19+np.sin(a)*.17,np.full(8,-.35)],1),np.full(8,.012),4,(u,v,u,v))
  for x,z,c in((.22,.18,0),(.05,.33,15)): lathe(b,[(.034,.026),(.040,.11),(.032,.108),(0,.09)],9,c,o=[x,0,z])
  return b.out()
def kfish():
  """瀑布潭边一根旧木桩，桩头停一只翠鸟"""
  b=B(); log(b,[0,0,0],[.05,1.75,.02],.10,.085,9,seg=3); log(b,[.30,.1,.16],[.33,1.25,.14],.075,.06,8); ring(b,[.045,1.45,.02],.098,.016,m=10); o=np.array([.05,1.75,.02])
  blob(b,o+[0,.115,0],[.058,.085,.070],22,rx=-.35,sub=2); blob(b,o+[0,.105,.030],[.046,.072,.052],10,rx=-.35); blob(b,o+[0,.215,.030],[.052,.048,.058],22); blob(b,o+[0,.200,.052],[.034,.026,.040],10); u,v=sw(9); tube(b,[o+[0,.212,.075],o+[0,.205,.185]],[.013,.003],5,(u,v,u,v))
  for s_ in(-1,1): blob(b,o+[s_*.034,.228,.062],.009,9,sub=0); blob(b,o+[s_*.047,.208,.040],[.010,.014,.018],7,sub=0); blob(b,o+[s_*.050,.115,-.018],[.018,.070,.050],23,rx=-.30)
  blob(b,o+[0,.035,-.075],[.022,.055,.018],23,rx=.55); return b.out()
def leafgate():
  """出口的双开木门（一扇）：竖拼板、上缘带弧、Z 形横档、铁铰链和门环。原点在门扇中间的地面，+x 是两扇合拢的一边"""
  r=np.random.default_rng(29); b=B(); n=8; W=2.02
  for k in range(n): x=(k-(n-1)/2)*W/n; h=.98+.34*((k+.5)/n)**.8; beam(b,[x,.09,r.normal(0,.004)],[x,h+r.normal(0,.008),r.normal(0,.004)],.050,W/n-.012,k=int(r.integers(4)),ao=r.uniform(.78,1.08),roll=np.pi/2)
  for y in(.27,.86): 
    for s_ in(-1,1): beam(b,[-W/2+.02,y,s_*.048],[W/2-.02,y,s_*.048],.045,.13,k=1,ao=1.02)
  for s_ in(-1,1): beam(b,[-W/2+.12,.31,s_*.044],[W/2-.12,.82,s_*.044],.036,.11,k=2,ao=.96); [box(b,[x,y,s_*.076],[.030,.030,.014],9) for x in(-.85,-.3,.3,.85) for y in(.27,.86)]
  log(b,[-W/2-.02,-.35,0],[-W/2-.02,1.18,0],.085,.075,8); lathe(b,[(.10,1.17),(.085,1.24),(0,1.27)],8,2,o=[-W/2-.02,0,0])
  a=np.linspace(0,6.283,11); u,v=sw(9)
  for s_ in(-1,1): tube(b,np.stack([W/2-.14+np.cos(a)*.055,.58+np.sin(a)*.055,np.full(11,s_*.066)],1),np.full(11,.010),4,(u,v,u,v))
  return b.out()
def endcap():
  """木块两头的年轮"""
  b=B()
  for s_ in(-1,1):
    for k,(q,cw) in enumerate(((.082,18),(.070,16),(.052,17),(.042,16),(.024,17),(.014,16))): a=np.arange(14)*6.2832/14; z=s_*(.2515+.0012*k); P=np.concatenate([[[0,0,z]],np.stack([np.cos(a)*q*1.45,np.sin(a)*q*.92,np.full(14,z)],1)]); b.add(P,[0,0,s_],np.tile(sw(cw),(15,1)),[1,0,.5,0],[[0,1+j,1+(j+1)%14] if s_>0 else [0,1+(j+1)%14,1+j] for j in range(14)])
  return b.out()
def samp(kind):
  """试验槽的三块样品（三块一样大 0.30×0.18×0.50）：0 干木 1 泡水木 2 石块"""
  r=np.random.default_rng(40+kind); b=B()
  if kind==2:
    m=block(26,(.150,.090,.250)); m['c'][:,2]=.45; m['c'][:,0]=np.clip(m['c'][:,0]+.12,0,1); return m
  c1,c2=((6,12),(14,18))[kind]
  for k in range(3): x=(k-1)*.1; box(b,[x,r.normal(0,.0015),0],[.0975,.176+r.uniform(0,.004),.494],c1 if k!=1 else (16 if kind==0 else 18),ao=[1.12,1.0][kind]*r.uniform(.94,1.06))
  for k in range(3):   # 顶面、侧面几道长木纹
    for q in range(3): x=(k-1)*.1+r.uniform(-.034,.034); L=r.uniform(.12,.34); box(b,[x,.0905,r.uniform(-.08,.08)],[.006,.003,L],2 if kind==0 else 9)
  for s_ in(-1,1):
    for q in range(4): box(b,[s_*.1505,r.uniform(-.06,.06),r.uniform(-.08,.08)],[.003,.006,r.uniform(.14,.34)],2 if kind==0 else 9)
  for s_ in(-1,1):
    for k,(q,cw) in enumerate(((.074,18),(.062,16),(.046,17),(.036,16),(.020,17),(.011,16))): a=np.arange(14)*6.2832/14; z=s_*(.2485+.0012*k); P=np.concatenate([[[0,0,z]],np.stack([np.cos(a)*q*1.5,np.sin(a)*q*1.05,np.full(14,z)],1)]); b.add(P,[0,0,s_],np.tile(sw(cw),(15,1)),[1. if kind==0 else .55,0,.5,0],[[0,1+j,1+(j+1)%14] if s_>0 else [0,1+(j+1)%14,1+j] for j in range(14)])
  if kind==0:
    for x,z in((-.06,.10),(.09,-.13)): lathe(b,[(.026,.090),(.016,.0925),(0,.093)],9,14,o=[x,0,z])   # 木节
  else:
    for z in(-.16,.16): box(b,[0,0,z],[.312,.190,.030],9); [box(b,[x,.097,z],[.020,.010,.020],11) for x in(-.10,.10)]
    for x,z,q in((-.10,.02,.045),(.05,.06,.035),(.12,-.05,.030)): blob(b,[x,.088,z],[q,.010,q*.8],5,sub=0)
  return b.out()
def isle(seed):
  """浮空岛：顶平（石头着色器会自动长草）、底下三层岩台越收越小，挂几根石锥"""
  m=rock(seed,3,sc=(1,1,1),cuts=20,hard=.8); p=m['p']; y=p[:,1]-(p[:,1].max()+p[:,1].min())/2; y=y/np.abs(y).max(); r=np.hypot(p[:,0],p[:,2]); r=r/r.max(); th=np.arctan2(p[:,2],p[:,0]); up=y>.0; rg=np.random.default_rng(seed)
  d=np.clip(-y,0,1); st=np.floor(d*3.2)/3.2; fr=d*3.2%1; dd=(st+np.clip(fr*2.2-.6,0,1)/3.2); wob=1+.10*np.sin(th*3+1)+.07*np.sin(th*7+2)
  R_=np.where(up,r*wob,r*wob*(1-.62*dd**.8)); Y=np.where(up,y*.16+.02*np.sin(th*4),-(d**.85)*(.82+.16*np.sin(th*2+.6)))
  P=[np.stack([np.cos(th)*R_,Y,np.sin(th)*R_],1)]; F=[m['i']]; C_=[m['c'].copy()]; C_[0][:,0]=np.where(up,1,.38+.55*(1+Y)); k0=len(p); v1,f1=ico(1)
  for k in range(7): a=rg.random()*6.28; q=rg.uniform(.05,.55); h=rg.uniform(.25,.6)*(1.1-q); w=rg.uniform(.08,.17); pp=v1*[w,h,w]*np.where(v1[:,1:2]<0,[1-.7*0,1,1],1); pp[:,[0,2]]*=np.where(v1[:,1:2]<0,(1+v1[:,1:2])*.9+.1,1); pp=pp+[np.cos(a)*q,-.55-(.5-q)*.55,np.sin(a)*q]; P.append(pp); F.append(f1+k0); k0+=len(pp); C_.append(np.tile([.45,0,0,1],(len(pp),1)))
  P=np.concatenate(P); f=np.concatenate(F); c=np.concatenate(C_); fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); # 平面着色：每个面自己的法线
  pf=P[f].reshape(-1,3); n=np.repeat(nz(fn),3,0); vn=np.zeros_like(P); [np.add.at(vn,f[:,k],fn) for k in range(3)]; n=nz(.55*n+.45*nz(vn)[f].reshape(-1,3)); return dict(p=pf,n=n,u=np.zeros((len(pf),2)),c=c[f].reshape(-1,4),i=np.arange(len(pf)).reshape(-1,3))
def isleV(seed):
  """岛边一圈垂藤和灌木 + 一条细瀑布"""
  r=np.random.default_rng(seed); b=B(); u0,v0,u1,v1_=WI
  for k in range(22):
    a=k*6.283/22+r.uniform(-.1,.1); d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); R_=.93*(1+.10*np.sin(a*3+1)+.07*np.sin(a*7+2)); L=r.uniform(.12,.42); w=.10; P=[d*R_-s*w+[0,.06,0],d*R_+s*w+[0,.06,0],d*(R_*.99)+s*w-[0,L,0],d*(R_*.99)-s*w-[0,L,0]]; b.add(P,nz(d+[0,.5,0]),[(u0,v0),(u1,v0),(u1,v0+(v1_-v0)*.6),(u0,v0+(v1_-v0)*.6)],[[.9,0,.4,1],[.9,0,.4,1],[.55,0,.4,1],[.55,0,.4,1]],[[0,2,1],[0,3,2]])
    if k%2: card(b,d*R_*.92+[0,.09,0],nz(d+[0,.7,0]),[0,1,.01],.26,.26,BU[0],nz(d+[0,1.2,0]),[.85,0,r.random(),1],.03)
  for a,w0,L in((2.2,.030,.95),(2.28,.018,.62),(2.11,.014,.50)):
    d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); u=sw(15); P=[];C_=[]; ts=(0,.08,.3,.55,.8,1)
    for t in ts: w=w0*(1-t)**.6*(1+.25*np.sin(t*21)); o=d*(.96+.12*min(1,t*4)); P+=[o-s*w+[0,.05-L*t,0],o+s*w+[0,.05-L*t,0]]; C_+=[[1,0,.5,0]]*2
    b.add(P,d,np.tile(u,(12,1)),C_,sum([[[2*j,2*j+1,2*j+3],[2*j,2*j+3,2*j+2]] for j in range(5)],[]))
  pass
  return b.out()
def step(seed):
  """踏石：粗石柱，顶面平（直径约 0.8 米）、水线处最宽、一直插到水底，顶在 y=0"""
  r=np.random.default_rng(seed); m=22; ph=r.random(4)*6.28; H=[0,0,-.02,-.07,-.17,-.34,-.55,-.80,-1.1,-1.75]; R=[0,.24,.365,.410,.430,.455,.492,.520,.545,.60]; lv=r.normal(0,.030,(len(H),m)); lv=(lv+np.roll(lv,1,1)+np.roll(lv,-1,1))/1.7; q2=r.random()*6.28; P=[];I=[]
  for i,(h,q) in enumerate(zip(H,R)):
    for j in range(m):
      a=j*6.2832/m; k=1+.055*np.sin(2*a+ph[0])+.045*np.sin(3*a+ph[1])+.022*np.sin(5*a+ph[2])+(.03*np.sin(7*a+ph[3]+h*5)+.05*np.sin(2*a+q2+h*2.6) if i>3 else 0)+(lv[i,j] if i>2 else lv[i,j]*.4); P.append([np.cos(a)*q*k,h+(.008*np.sin(a*2+ph[1]) if 0<i<4 else 0)+(r.normal(0,.012) if i>3 else 0),np.sin(a)*q*k*.95])
  for i in range(len(H)-1):
    for j in range(m): a=i*m+j; c=i*m+(j+1)%m; I+=[[a,c,a+m],[c,c+m,a+m]] if i else [[a,c+m,a+m]]
  P=np.array(P); f=np.array(I); fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); 
  if fn[f[:,0]<m][:,1].mean()<0: f=f[:,::-1]; fn=-fn
  n=np.zeros_like(P); [np.add.at(n,f[:,j],fn) for j in range(3)]; n[:m]=[0,1,0]; c=np.zeros((len(P),4)); c[:,0]=np.clip(1.02+P[:,1]*.55,.35,1); c[:,3]=.03; return dict(p=P,n=nz(n),u=np.zeros((len(P),2)),c=c,i=f)
def pebb(seed):
  r=np.random.default_rng(seed); P=[];N_=[];C_=[];F=[];k0=0; v1,f1=ico(0)
  for k in range(6):
    s=r.uniform(.05,.13)*(1.5 if k==0 else 1); a=r.random()*6.28; d=0 if k==0 else r.uniform(.15,.5); q=v1*(1+.12*np.sin(v1@r.normal(0,2.5,(3,1))))*[s,s*.62,s*r.uniform(.7,1)]; P.append(q+[np.cos(a)*d,s*.12,np.sin(a)*d]); N_.append(v1); C_.append(np.tile([.95,0,.45,0],(len(v1),1))); F.append(f1+k0); k0+=len(v1)
  P=np.concatenate(P); return dict(p=P,n=np.concatenate(N_),u=np.zeros((len(P),2)),c=np.concatenate(C_),i=np.concatenate(F))
def petals(seed):
  r=np.random.default_rng(seed); b=B(); u=sw(13)
  for k in range(26): a=r.random()*6.28; d=.9*np.sqrt(r.random()); y=r.random()*6.28; c=np.array([np.cos(a)*d,.02+.012*r.random(),np.sin(a)*d]); e=np.array([np.cos(y),.12,np.sin(y)])*.045; f=np.array([-np.sin(y),0,np.cos(y)])*.03; b.add([c-e,c+f,c+e,c-f],[0,1,0],np.tile(u,(4,1)),[1,0,.5,0],[[0,1,2],[0,2,3]])
  return b.out()
def shelf():
  """试水槽旁边放样品的小木架，台面高 0.86"""
  b=B(); 
  for k,x in enumerate((-.14,.14)): beam(b,[x,.835,-1.15],[x,.835,1.15],.26,.05,k=k)
  for z in(-1.0,1.0):
    for s_ in(-1,1): log(b,[s_*.17,-.05,z],[s_*.13,.82,z*.97],.035,.032,6)
    log(b,[-.17,.36,z],[.17,.36,z],.022,.022,5)
  log(b,[0,.36,-1.0],[0,.36,1.0],.022,.022,5); return b.out()
def lathe(b,prof,m,sw_,o=(0,0,0),ao=1.):
  u,v=sw(sw_); P=[];Nn=[];I=[]; prof=np.array(prof,float); tg=np.gradient(prof,axis=0); nn=nz(np.stack([tg[:,1],-tg[:,0]],1))
  for i,(q,h) in enumerate(prof):
    for j in range(m+1): a=j*6.2832/m; P.append([o[0]+q*np.cos(a),o[1]+h,o[2]+q*np.sin(a)]); Nn.append([np.cos(a)*nn[i,0],nn[i,1],np.sin(a)*nn[i,0]])
  for i in range(len(prof)-1):
    for j in range(m): a=i*(m+1)+j; I+=[[a,a+m+1,a+1],[a+1,a+m+1,a+m+2]]
  b.add(P,Nn,np.tile([u,v],(len(P),1)),[ao,0,.5,0],I)
def box(b,c,s,sw_,ry=0,ao=1.):
  u,v=sw(sw_); co,si=np.cos(ry),np.sin(ry)
  for ax in range(3):
    for sg in(-1,1):
      n=np.zeros(3); n[ax]=sg; a=np.roll([1.,0,0],ax+1); q=np.cross(n,a); P=[(n+a*i+q*j)*np.array(s)/2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; rot=lambda w:np.array([w[0]*co+w[2]*si,w[1],-w[0]*si+w[2]*co]); b.add([rot(x)+c for x in P],rot(n),np.tile([u,v],(4,1)),[ao,0,.5,0],[[0,1,2],[0,2,3]])
def lighthouse():
  """灯塔（下一章目标）：红白条塔身、环廊、玻璃灯室、红顶、守塔小屋"""
  b=B(); r0,r1,H=2.5,1.55,13.; rr=lambda h:r0+(r1-r0)*(h/H)**.85
  lathe(b,[(3.5,-2),(3.5,.5),(3.1,.55),(3.1,.9),(rr(0),.95)],20,4)
  for k in range(6): a,c=1+k*2,3+k*2; lathe(b,[(rr(a),a),(rr((a+c)/2),(a+c)/2),(rr(c),c)],20,1 if k%2 else 0)
  lathe(b,[(1.6,12.9),(2.35,13.3),(2.35,13.55),(1.2,13.56)],20,1)
  for j in range(12): a=j*6.283/12; box(b,[2.2*np.cos(a),14.0,2.2*np.sin(a)],[.08,.9,.08],2,-a)
  lathe(b,[(2.17,14.42),(2.27,14.42),(2.27,14.52),(2.17,14.52)],20,2); lathe(b,[(1.15,13.5),(1.15,14.1)],12,0); lathe(b,[(1.1,14.1),(1.1,15.9)],12,8); b.c[-1]=np.tile([1,0,1.,0],(len(b.c[-1]),1)); 
  for j in range(6): a=j*6.283/6; box(b,[1.13*np.cos(a),15.0,1.13*np.sin(a)],[.09,1.8,.09],2,-a)
  lathe(b,[(1.6,15.85),(1.5,16.05),(.75,17.1),(.12,17.6),(.12,18.1),(.24,18.25),(0,18.5)],16,0)
  for h,a in((3.4,2.4),(6.8,2.7),(10.2,2.2)): box(b,[rr(h)*np.cos(a),h,rr(h)*np.sin(a)],[.3,.95,.6],2,-a); box(b,[(rr(h)+.06)*np.cos(a),h,(rr(h)+.06)*np.sin(a)],[.3,.65,.36],8,-a)
  o=np.array([-5.2,0,1.6]); box(b,o+[0,1.1,0],[4.2,3.6,3.4],1); u,v=sw(0); P=[[-2.4,2.7,-2.1],[2.4,2.7,-2.1],[2.4,4.5,0],[-2.4,4.5,0],[-2.4,2.7,2.1],[2.4,2.7,2.1]]; P=np.array(P)+o
  for q,n in(([0,3,2,1],[0,.75,-.65]),([4,5,2,3],[0,.75,.65])): b.add(P[q],n,np.tile([u,v],(4,1)),[1,0,.5,0],[[0,1,2],[0,2,3]])
  for s_ in(-1,1): b.add(np.array([[s_*2.1,2.7,-1.8],[s_*2.1,2.7,1.8],[s_*2.1,4.3,0]])+o,[s_,0,0],np.tile(sw(1),(3,1)),[.9,0,.5,0],[[0,1,2]])
  box(b,o+[-.9,1.3,1.72],[1.,2.,.1],2); box(b,o+[1.1,1.6,1.72],[.9,.9,.1],8); box(b,o+[1.2,4.6,-.6],[.6,1.6,.6],4); return b.out()
def beam(b,p0,p1,w,h,ao=1.,cell=None,k=0,roll=0.):
  """方木：沿 p0→p1，木纹顺着长度"""
  u0,v0,u1,v1=cell or WOOD; p0,p1=np.array(p0,float),np.array(p1,float); L=np.linalg.norm(p1-p0); d=(p1-p0)/L; s=np.cross(d,[0,1,0]) if abs(d[1])<.95 else np.cross(d,[0,0,1.]); s=nz(s); t=np.cross(s,d); s,t=s*np.cos(roll)+t*np.sin(roll),t*np.cos(roll)-s*np.sin(roll)
  uw=(u1-u0)/4; ua=u0+(k%4)*uw+.004; ub=ua+uw-.008; vb=v0+min(1,L/4.2)*(v1-v0); du=.01
  for n,a_,q in((s,t,w),(-s,t,w),(t,s,h),(-t,s,h)):
    o=n*(w if n is s or np.allclose(abs(n@s),1) else h)/2; e=a_*(h if abs(n@s)>.9 else w)/2; P=[p0+o-e,p0+o+e,p1+o+e,p1+o-e]; b.add(P,n,[(ua,v0),(ub,v0),(ub,vb),(ua,vb)],[ao,0,.5,0],[[0,1,2],[0,2,3]])
  for p,n in((p0,-d),(p1,d)): P=[p+s*i*w/2+t*j*h/2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; b.add(P,n,[(ua,v0),(ub,v0),(ub,v0+.02),(ua,v0+.02)],[ao*.9,0,.5,0],[[0,1,2],[0,2,3]])
def log(b,p0,p1,r0,r1,m=8,ao=1.,cap=12,bow=0.,seg=2):
  p0,p1=np.array(p0,float),np.array(p1,float); t=np.linspace(0,1,seg+1)[:,None]; P=p0+(p1-p0)*t+np.array([0,1,0])*bow*4*t*(1-t); tube(b,P,np.linspace(r0,r1,seg+1),m,BARK,ao=np.full(seg+1,ao)); d=nz(p1-p0); u,v=sw(cap)
  for p,n,r in((p0,-d,r0),(p1,d,r1)):
    s=nz(np.cross(n,[.3,.1,1.])); q=np.cross(n,s); a=np.arange(m)*6.2832/m; R=p+(np.cos(a)[:,None]*s+np.sin(a)[:,None]*q)*r; 
    for k_,(sc,cw) in enumerate(((1,18),(.88,16),(.66,17),(.60,16),(.36,17),(.29,16)) if r>=.11 else ((1,cap),)): u,v=sw(cw if cap==12 and r>=.11 else cap); b.add(np.concatenate([[p+n*(.004+.0025*k_)],p+n*.0025*k_+(R-p)*sc]),n,np.tile([u,v],(m+1,1)),np.concatenate([[[1,0,.5,0]],np.tile([.86*ao,0,.5,0],(m,1))]),[[0,1+j,1+(j+1)%m] for j in range(m)])
def rope(b,p0,p1,sag,r=.022): p0,p1=np.array(p0,float),np.array(p1,float); t=np.linspace(0,1,7)[:,None]; P=p0+(p1-p0)*t-np.array([0,1,0])*sag*4*t*(1-t); u,v=sw(12); tube(b,P,np.full(7,r),4,(u,v,u,v)); return P
def lantern(b,c,s=1.):
  """灯笼：四面纸窗（中间亮、四周暗）、十字窗棂、出檐顶"""
  c=np.array(c,float); u=sw(8); w=.088*s; h=.125*s
  for f in range(4):
    a=f*np.pi/2; n=np.array([np.cos(a),0,np.sin(a)]); t=np.array([-n[2],0,n[0]]); P=[];C_=[]
    for j in range(5):
      for i in range(5): x,y=i/2-1,j/2-1; P.append(c+n*w+t*w*x+[0,h*y,0]); g=max(0,1-.62*np.hypot(x,y*.9)); C_.append([.42+.62*g,0,1.,0])
    b.add(P,n,np.tile(u,(25,1)),C_,sum([[[j*5+i,j*5+i+1,j*5+i+6],[j*5+i,j*5+i+6,j*5+i+5]] for j in range(4) for i in range(4)],[]))
    box(b,c+n*(w+.004*s),[.014*s if abs(n[0])>.5 else .012*s,.25*s,.014*s if abs(n[2])>.5 else .012*s],9); q=np.abs(t)*.17*s+np.abs(n)*.012*s; box(b,c+n*(w+.004*s)+[0,.03*s,0],[q[0],.012*s,q[2]],9)
  for i in(-1,1):
    for j in(-1,1): box(b,c+np.array([i*.093,0,j*.093])*s,[.026*s,.28*s,.026*s],9)
  box(b,c-[0,.145*s,0],[.235*s,.035*s,.235*s],9); box(b,c-[0,.17*s,0],[.15*s,.025*s,.15*s],9); lathe(b,[(.235*s,.118*s),(.215*s,.135*s),(.13*s,.185*s),(.045*s,.25*s),(.04*s,.275*s),(0,.28*s)],8,9,o=c); lathe(b,[(.12*s,.118*s),(.235*s,.116*s)],8,2,o=c,ao=.6); ring(b,c+[0,.30*s,0],.026*s,.007*s,m=8,sw_=9)
def sidebd():
  """撑杆顶着的闸门侧板：竖拼厚木板 + 两道横档 + 铁钉。原点在板中心，板面朝 -x，宽 1.4（z）高 1.6"""
  r=np.random.default_rng(19); b=B()
  for k in range(6): z=(k-2.5)*.234; beam(b,[r.normal(0,.006),-.8,z],[r.normal(0,.006),.8+r.normal(0,.022),z],.075,.224,k=int(r.integers(4)),ao=r.uniform(.74,1.06))
  for y in(-.05,.58): 
    beam(b,[-.058,y,-.70],[-.058,y,.70],.13,.05,k=1,ao=.95,roll=np.pi/2)
    for k in range(6): box(b,[-.088,y,(k-2.5)*.234],[.014,.03,.03],9)
  return b.out()
def door():
  """船屋门：七块粗木板 + Z 形横档 + 铁铰链 + 铁环。原点在门中心，门面朝 +z，宽 1.76 高 2.0"""
  r=np.random.default_rng(16); b=B()
  for k in range(7): x=(k-3)*.251; beam(b,[x+r.normal(0,.003),-1.0+r.uniform(0,.03),r.normal(0,.006)],[x,1.0-r.uniform(0,.025),r.normal(0,.006)],.241,.055,k=int(r.integers(4)),ao=r.uniform(.72,.95))
  for y in(-.68,.68): beam(b,[-.84,y,.048],[.84,y,.048],.045,.17,k=1,ao=.95)
  beam(b,[-.74,-.58,.044],[.74,.58,.044],.038,.14,k=2,ao=.9)
  beam(b,[-.89,.995,.012],[.89,.995,.012],.090,.075,k=3,ao=.88)   # 门顶压一根横木：盖住木板参差的上沿和门缝里漏出的亮边
  for y in(-.68,.68): box(b,[.46,y,.078],[.78,.055,.014],9); [box(b,[x,y,.09],[.028,.028,.012],9) for x in(.16,.42,.70)]; log(b,[.875,y-.09,.05],[.875,y+.09,.05],.024,.024,8,cap=9)
  a=np.linspace(0,6.283,13); P=np.stack([-.60+np.cos(a)*.075,-.02+np.sin(a)*.075,np.full(13,.085)],1); u,v_=sw(9); tube(b,P,np.full(13,.013),5,(u,v_,u,v_)); box(b,[-.60,.065,.07],[.05,.05,.03],9); return b.out()
def vine(b,P,r,w=.5,every=1):
  for p in P[::every]: a=r.random()*6.28; n=nz(np.array([np.cos(a),.5,np.sin(a)])); card(b,np.array(p)+r.normal(0,.05,3),n,[0,1,.01],w*r.uniform(.8,1.3),w*r.uniform(.8,1.3),(FB if r.random()<.45 else BU)[0],nz(n+[0,.6,0]),[.85,.35,r.random(),1],.08)
def gate():
  """出口花门：原木门柱、微弯横梁、爬藤、灯笼、小三角旗。原点在门中心"""
  r=np.random.default_rng(5); b=B(); 
  for s_ in(-1,1):
    x=2.4*s_; log(b,[x,-.3,0],[x*.985,3.55,0],.21,.17,10,seg=3); log(b,[x+.02*s_,-.3,.42],[x*.99,1.7,.12],.10,.08,6); log(b,[x+.02*s_,-.3,-.42],[x*.99,1.7,-.12],.10,.08,6); log(b,[x*.99,2.35,0],[x*.99-s_*.95,3.32,0],.075,.07,6)
    lantern(b,[x*.62,2.62,.0],1.15); rope(b,[x*.62,3.3,0],[x*.62,2.84,0],0,.014); vine(b,[[x+r.normal(0,.12),h,r.normal(0,.12)] for h in np.linspace(.2,3.4,9)],r,.5)
  log(b,[-3.15,3.34,0],[3.15,3.34,0],.17,.17,10,bow=.28,seg=6); log(b,[-2.75,3.0,.0],[2.75,3.0,0],.08,.08,6,bow=.22,seg=4); P=[[x,3.42+.28*(1-(x/3.15)**2),0] for x in np.linspace(-3.1,3.1,17)]; vine(b,P,r,.62)
  Q=rope(b,[-2.3,2.75,.2],[2.3,2.75,.2],.34,.012); 
  for k in range(11):
    t=(k+.5)/11; c=np.array([-2.3+4.6*t,2.75-.34*4*t*(1-t),.2]); u=sw([0,10,1,3][k%4]); 
    for n in(1,-1): b.add([c+[-.13,0,n*.004],c+[.13,0,n*.004],c+[0,-.27,n*.03]],[0,.2,n],np.tile(u,(3,1)),[[1,.0,.5,0],[1,.0,.5,0],[1,.6,.5,0]],[[0,2,1]] if n>0 else [[0,1,2]])
  return b.out()
def fence(seed):
  r=np.random.default_rng(seed); b=B()
  for x in(-1.5,0): h=r.uniform(.92,1.05); log(b,[x+r.normal(0,.03),-.35,r.normal(0,.03)],[x+r.normal(0,.05),h,r.normal(0,.05)],.085,.07,7)
  for h in(.42,.78):
    for s_ in(0,1): log(b,[-1.58+1.5*s_,h+r.normal(0,.03),.075],[.08+1.5*s_,h+r.normal(0,.03),.075],.05,.042,6)
  return b.out()
def signpost():
  b=B(); log(b,[0,-.4,0],[.03,2.1,0],.075,.06,8); 
  for h,a,L,c in((1.72,.25,.95,0),(1.32,3.6,.8,2)):
    d=np.array([np.cos(a),0,np.sin(a)]); beam(b,np.array([0,h,0])-d*.2,np.array([0,h,0])+d*L*.8,.05,.26,k=c); e=np.array([0,h,0])+d*L*.8; s_=np.cross(d,[0,1,0])*.025; u=sw(12)
    for n in(1,-1): b.add([e+s_*n+[0,-.17,0],e+s_*n+[0,.17,0],e+s_*n+d*.24],s_*n,np.tile(u,(3,1)),[1,0,.5,0],[[0,1,2]])
    b.add([e+s_+[0,.17,0],e-s_+[0,.17,0],e+d*.24+s_,e+d*.24-s_],[0,1,0],np.tile(u,(4,1)),[1,0,.5,0],[[0,1,2],[1,3,2]])
  lathe(b,[(.13,2.08),(.02,2.26),(0,2.27)],6,0); return b.out()
def lamp():
  b=B(); log(b,[0,-.4,0],[0,2.15,0],.075,.055,8); log(b,[-.06,1.98,0],[.62,2.12,0],.04,.035,6); log(b,[0,1.6,0],[.36,2.04,0],.03,.03,5); rope(b,[.52,2.1,0],[.52,1.93,0],0,.01); lantern(b,[.52,1.72,0],1.25); return b.out()
def tent():
  """营地帐篷：橙白条纹帆布，门朝 +z"""
  b=B(); L,W,H=3.0,2.6,1.95; N_=6
  for s_ in(-1,1):
    n=nz(np.array([s_*H,W/2,0]))
    for k in range(N_):
      z0,z1=-L/2+L*k/N_,-L/2+L*(k+1)/N_; u=sw(10 if k%2 else 1); P=[];Nn=[]
      for z in(z0,z1): 
        for t in(0,.5,1): P.append([s_*(W/2*t),H*(1-t)-.10*np.sin(np.pi*t)-(.05*np.sin(np.pi*(z+L/2)/L) if t==0 else 0)+.02,z]); Nn.append(n)
      I=[[0,1,4],[0,4,3],[1,2,5],[1,5,4]]; b.add(P,Nn,np.tile(u,(6,1)),[[1,.03,.5,0],[.92,.05,.5,0],[.72,0,.5,0]]*2,I); b.add(np.array(P)-n*.03,-n,np.tile(sw(12),(6,1)),[.35,0,.5,0],[i[::-1] for i in I])
    f=[[0,H-.02,L/2],[s_*W/2,.02,L/2],[s_*W*.34,.02,L/2+.28]]; u=sw(1); b.add(f,[s_*.3,.1,1],np.tile(u,(3,1)),[[.95,0,.5,0],[.8,.1,.5,0],[.9,.2,.5,0]],[[0,1,2]])
  b.add([[0,H,-L/2],[-W/2,0,-L/2],[W/2,0,-L/2]],[0,0,-1],np.tile(sw(1),(3,1)),[.75,0,.5,0],[[0,2,1]]); b.add([[0,H,-L/2+.03],[-W/2,0,-L/2+.03],[W/2,0,-L/2+.03]],[0,0,1],np.tile(sw(12),(3,1)),[.3,0,.5,0],[[0,1,2]])
  for z in(-L/2-.02,L/2+.02):
    for s_ in(-1,1): log(b,[s_*W*.53,-.1,z],[-s_*.12,H+.3,z],.04,.035,6)
  log(b,[0,H+.06,-L/2-.25],[0,H+.06,L/2+.25],.035,.035,6)
  for s_ in(-1,1):
    for z in(-L/2,L/2): rope(b,[s_*W*.3,H*.42,z],[s_*W*.85,.02,z*1.18],.0,.01); log(b,[s_*W*.85,-.1,z*1.18],[s_*W*.88,.16,z*1.2],.03,.025,5)
  box(b,[0,.05,-.1],[1.0,.09,2.2],3); box(b,[0,.14,-.95],[.7,.12,.34],1); return b.out()
def bench():
  b=B(); log(b,[-.85,.30,0],[.85,.32,0],.19,.17,9,seg=2); log(b,[-.55,.08,-.26],[-.55,.08,.26],.10,.10,6); log(b,[.55,.08,-.26],[.55,.08,.26],.10,.10,6); return b.out()
def stump(seed):
  r=np.random.default_rng(seed); b=B(); tube(b,[[0,-.2,0],[0,.18,0],[0,.46,0]],[.52,.36,.33],11,BARK,ao=[.55,.8,1.],flare=.55,seed=seed); u=sw(12); u2=sw(6); m=11
  for rr,uu,h in((.33,u,.465),(.24,u2,.468),(.215,u,.471),(.12,u2,.474),(.10,u,.477)): a=np.arange(m)*6.2832/m; b.add(np.concatenate([[[0,h,0]],np.stack([np.cos(a)*rr,np.full(m,h),np.sin(a)*rr],1)]),[0,1,0],np.tile(uu,(m+1,1)),[1,0,.5,0],[[0,1+(j+1)%m,1+j] for j in range(m)])
  return b.out()
def mosslog(seed):
  r=np.random.default_rng(seed); b=B(); P=[[-1.7,.24,0],[-.6,.27,.05],[.6,.25,-.03],[1.6,.2,.04]]; tube(b,P,[.33,.31,.28,.24],10,BARK,ao=[.8,.9,.9,.8]); log(b,[1.55,.2,.04],[1.62,.2,.04],.24,.24,10); log(b,[-1.72,.24,0],[-1.64,.24,0],.33,.33,10); log(b,[.3,.4,0],[.55,.95,.2],.08,.05,6)
  for k in range(15): x=r.uniform(-1.5,1.4); a=r.uniform(-.8,.8); n=np.array([0,np.cos(a),np.sin(a)]); card(b,np.array([x,.25,0])+n*.31,nz(n+r.normal(0,.12,3)),[1,0,.01],.46,.46,BU[0],nz(n+[0,.5,0]),[.8,.05,r.random(),1],.05)
  return b.out()
def ring(b,c,R,r,ax=1,m=14,sw_=12,sq=(1,1)):
  """绳圈 / 铁箍：绕 y 轴（ax=1）的一圈管子"""
  a=np.linspace(0,2*np.pi,m+1); P=np.stack([np.cos(a)*R*sq[0],np.zeros(m+1),np.sin(a)*R*sq[1]],1); u,v_=sw(sw_); tube(b,np.array(c)+P,np.full(m+1,r),5,(u,v_,u,v_))
def dock():
  """小码头：台面贴地（高 5 厘米）、从岸边一直伸到水面上，原木桩、缠绳、一盏小灯。原点在上筏口 (-7,6)，+x 朝河"""
  r=np.random.default_rng(12); b=B(); X=np.arange(-1.15,2.2,.293)
  for k,x in enumerate(X):
    e0,e1=r.uniform(-.07,.07,2); y=.005+r.normal(0,.009); new=k in(3,7,8); w=.246+r.normal(0,.008); 
    beam(b,[x+r.normal(0,.010),y,-1.42+e0],[x+r.normal(0,.014),y,1.42+e1],w,.075,k=2 if new else int(r.integers(4)),ao=1.16 if new else r.uniform(.72,1.02)); box(b,[x,y-.028,0],[.30,.012,2.7],14,ao=.35)
    for z in(-1.05,1.05):
      for d in(-.06,.06): box(b,[x+d,y+.040,z+r.normal(0,.012)],[.020,.010,.020],9)
  for z in(-1.05,1.05): log(b,[-1.2,-.12,z],[2.15,-.12,z],.09,.085,7,ao=.7)
  for x,h in((.62,.60),(2.0,.76)):
    for z in(-1.36,1.36): log(b,[x,-2.2,z],[x+r.normal(0,.03),h+r.normal(0,.05),z+r.normal(0,.03)],.115,.10,9,seg=3); ring(b,[x,h-.17,z],.122,.022); ring(b,[x,h-.125,z],.12,.022); ring(b,[x,h-.215,z],.123,.022)
  for z in(-1.36,1.36): rope(b,[.62,.42,z],[2.0,.58,z],.16,.022)
  for s_ in(-1,1): log(b,[.62,-.75,1.36*s_],[2.0,-.45,1.36*s_],.05,.05,6)
  log(b,[2.0,.7,1.36],[2.0,1.62,1.36],.045,.04,6); log(b,[1.97,1.55,1.36],[1.67,1.58,1.2],.028,.025,5); lantern(b,[1.69,1.38,1.21],.95); return b.out()
def crate():
  """木箱：竖板 + 上下横档 + 斜撑 + 铁角，箱盖微微翘"""
  r=np.random.default_rng(13); b=B(); s=.47
  for f in range(4):
    a=f*np.pi/2; n=np.array([np.cos(a),0,np.sin(a)]); t=np.array([-n[2],0,n[0]])
    for k in range(5): u=(k-2)*.182; beam(b,n*(s-.02)+t*u+[0,.03,0],n*(s-.02)+t*u+[0,.70+r.normal(0,.006),0],.172,.045,k=int(r.integers(4)),ao=r.uniform(.72,.95),roll=0 if f%2 else np.pi/2)
    for h in(.09,.63): beam(b,n*(s+.022)-t*(s+.02)+[0,h,0],n*(s+.022)+t*(s+.02)+[0,h,0],.045,.10,k=int(r.integers(4)))
    beam(b,n*(s+.016)-t*.38+[0,.14,0],n*(s+.016)+t*.38+[0,.58,0],.036,.085,k=2)
  for x in(-1,1):
    for z in(-1,1): 
      for h in(.09,.63): box(b,[x*(s+.034),h,z*(s+.034)],[.05,.12,.05],9)
  for k in range(5): u=(k-2)*.206; beam(b,[-.54,.745+r.normal(0,.006),u],[.54,.745+r.normal(0,.008),u],.198,.05,k=int(r.integers(4)),ao=r.uniform(.92,1.08))
  for x in(-.36,.36): beam(b,[x,.785,-.5],[x,.785,.5],.09,.035,k=1)
  for s_ in(-1,1): P=rope(b,[-.14,.46,s_*.535],[.14,.46,s_*.535],.07,.016)
  return b.out()
def trough():
  """试水槽：三层横板围成长方槽，四角原木立柱，两道铁箍；槽口 0.65，内空 1.12×2.42"""
  r=np.random.default_rng(14); b=B(); 
  for j,h in enumerate((.115,.33,.545)):
    for s_ in(-1,1): beam(b,[s_*.61,h,-1.29],[s_*.61,h,1.29],.075,.205,k=(j+(s_>0)*2)%4,ao=[.72,.88,1.][j]*r.uniform(.95,1.05)); beam(b,[-.6,h,s_*1.255],[.6,h,s_*1.255],.075,.205,k=(j*3+1)%4,ao=[.72,.88,1.][j])
  for x in(-1,1):
    for z in(-1,1): log(b,[x*.665,-.12,z*1.315],[x*.665,.75,z*1.315],.075,.068,8)
  for z in(-.62,.62):
    for s_ in(-1,1): box(b,[s_*.655,.335,z],[.016,.62,.055],9)
  b.add([[-.57,.05,-1.22],[.57,.05,-1.22],[.57,.05,1.22],[-.57,.05,1.22]],[0,1,0],np.tile(sw(2),(4,1)),[.45,0,.5,0],[[0,2,1],[0,3,2]])
  for x in(-.36,.36): log(b,[x,-.02,-1.42],[x,-.02,1.42],.07,.07,6,ao=.7)
  return b.out()
def mats():
  """木料堆：几块搭着的木板、一卷麻绳、一把木槌"""
  r=np.random.default_rng(15); b=B()
  for k,(x,y,z,a) in enumerate([(-.22,.03,0,.04),(.04,.03,.02,-.03),(.29,.03,-.02,.06),(-.08,.09,.03,.22),(.16,.09,-.04,.12)]): d=np.array([np.sin(a),0,np.cos(a)])*.72; beam(b,np.array([x,y,z])-d,np.array([x,y,z])+d,.215,.052,k=k%4,ao=1 if y>.05 else .85)
  for k in range(4): ring(b,[.02,.135+k*.033,-.28],.17-.012*(k%2),.02)
  log(b,[.12,.15,.30],[-.22,.16,.52],.018,.018,6); log(b,[-.13,.165,.40],[-.27,.165,.62],.052,.052,8); return b.out()
RS=[(1,.72,.86),(1.15,.6,.8),(.8,1.0,.78),(1,.55,1),(.9,.8,1.1)]
ML0={'kfish':kfish(),'sampA':samp(0),'sampB':samp(1),'sampC':samp(2),'leafgate':leafgate(),'endcap':endcap(),'deer':deer(3),'fawn':deer(5,False),'rabbit':rabbit(1),'rabbit_b':rabbit(2),'squir':squir(1),'frog':frog(1),'duck':duck(False),'duckS':duck(True),'pot':pot(),'rug':rug(),'blockA':block(3),'blockB':block(8,(.85,1.05,.70)),'blockC':block(14,(1.45,.62,.75))}
ML={'oak':oak(1),'oak_b':oak(4),'oakF':oak(2,True),'birch':birch(3),'birch_b':birch(8),'pine':pine(1),'pineF':pine(2,True),'willow':willow(1),'bushA':bush(1,BU),'bushB':bush(2,FB),'fern':fern(1),'reed':reed(1,2),'reed_b':reed(5,0),'reed_c':reed(9,3),'lily':lily(1),'lily_b':lily(2),
 'flW':flower(1,0,.30,.115,6),'flY':flower(2,1,.26,.10,6),'flP':flower(3,2,.36,.10,7),'flB':flower(4,3,.24,.085,7),'mush':mush(1),'grass':grass(1,12,.36,.036,.20),'grass_b':grass(2,12,.40,.032,.23),'grassT':grass(3,13,.78,.032,.17,3),
 'cherry':oak(6,OA=CH),'gate':gate(),'fence':fence(1),'fence_b':fence(2),'sign':signpost(),'lamp':lamp(),'tent':tent(),'bench':bench(),'stump':stump(3),'mlog':mosslog(4),'reef':dict(rock(9,3,sc=(1.,1.0,.8),cuts=17,hard=.96),dark=1),
 'isle':isle(21),'isleV':isleV(5),'step':step(31),'step_b':step(37),'pebb':pebb(1),'petal':petals(2),'shelf':shelf(),'dock':dock(),'crate':crate(),'trough':trough(),'mats':mats(),'door':door(),'sidebd':sidebd(),'pineH':pine(9,True,(4,5)),'light':lighthouse(),
 **{f'rock{k}{suf}':rock(k+1,sub,sc=RS[k]) for k in range(5) for suf,sub in(('',3),('_m',2),('_f',1))}}
hd={};bl=[];off=0
ML.update(ML0)
_h=np.load(OUT+'/rocks_hi.npz')   # 雕刻烘焙过的石头（rocks_hi.py）：近处贴图集，远处粗模；A=.4 是着色器认的「烘焙过」记号
for k_ in [f'block{q}' for q in 'ABCDEF']+[f'rock{q}' for q in range(5)]+['reef']+['slab'+q for q in 'ABCD']:
  n_=len(_h[k_+'_p']); ML[k_]=dict(p=_h[k_+'_p'],n=_h[k_+'_n'],u=_h[k_+'_u'],c=np.tile([1.,0,0,.4],(n_,1)),i=_h[k_+'_i']); fp=_h[k_+'_fp']; y_=(fp[:,1]-fp[:,1].min())/np.ptp(fp[:,1]); ML[k_+'_f']=dict(p=fp,n=_h[k_+'_fn'],u=np.zeros((len(fp),2)),c=np.stack([.62+.30*y_,0*y_,0*y_,0*y_],1),i=np.arange(len(fp)).reshape(-1,3)); ML.pop(k_+'_m',None)
ML['isle']['c'][:,3]=1  # 大块：贴图按 1/8 密度
ML['reef']['c'][:,2]=1; ML['reef_f']['c'][:,2]=1
for k in ML:
  if k.startswith('rock') or k=='isle' or k[:4]=='step': ML[k]['c'][:,2]=0
  if k[:5]=='block' : ML[k]['c'][:,2]=.12  # 着色器认这个值：石块面上的纹理压淡
for k,m in ML.items():
  p=m['p'].astype('<f4').tobytes(); n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes(); u=np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes(); c=np.clip(np.round(m['c']*255*[.9,1,1,1]),0,255).astype('u1').tobytes(); i=m['i'].astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4)
  hd[k]=[off,len(m['p']),len(m['i'])*3]; b=p+n+u+c+i; bl.append(b); off+=len(b); print(k,len(m['i']),'tris',len(m['p']),'verts',np.round(m['p'].min(0),2),np.round(m['p'].max(0),2))
np.savez(OUT+'/rocks.npz',**{f'{a}_{q}':ML[f'rock{a}'][q] for a in range(5) for q in('p','n')})
j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(OUT+'/models.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('models.bin',off)
