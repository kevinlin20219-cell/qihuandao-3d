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
        ao=np.clip(.30+.30*dep**1.5+.26*hh+.22*(loc-.5),.18,1); return np.stack([ao,np.full(len(P),wind)*(.5+.5*hh),np.full(len(P),rnd),np.ones(len(P))],1)
      card(b,p,n,[0,1,.01],s,s,uv,nf,cf,bend*s)
BARK=CELL(3,2,.5,1); WB=CELL(3.5,2,.5,1); OA=[CELL(0,0),CELL(1,0)]; BI=[CELL(2,0)]; PN=CELL(3,0,1,1); WI=CELL(0,1,1,2); BU=[CELL(1,1)]; FE=CELL(2,1); FB=[CELL(3,1),CELL(3,1),CELL(1,1)]; LILY=CELL(2,2); LOT=CELL(1,2)
sw=lambda k:((k*32+16)/2048,(2048-16)/2048)
def oak(seed,far=False):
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
def pine(seed,far=False):
  """松树：一层层往下垂的枝裙，每层错开角度，越往上越小"""
  r=np.random.default_rng(seed); b=B(); H=9.6; tube(b,[[0,-.4,0],[0,1.2,0],[0,H*.55,0],[0,H*.95,0]] if not far else [[0,-.4,0],[0,H*.5,0]],[.34,.25,.14,.03] if not far else [.3,.15],6 if not far else 3,BARK,ao=[.6,.42,.25,.3] if not far else [.5,.3],flare=.35 if not far else 0); W=10 if not far else 6; sp_=(H-1.75)/(W-1); u0,v0,u1,v1=PN; vm=(v0+v1)/2
  for w in range(W):
    t=w/(W-1); y=1.75+(H-1.75)*(t**.92); L=2.75*(1-t)**.80+.42; m=max(4,int(round((9 if not far else 6)*(1-t*.5)))); a0=w*.7+r.random()*.4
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
  for ring,(rad,yt,n,ln) in enumerate([(3.35,5.1,20,3.6),(2.6,5.9,15,3.5),(1.6,6.2,8,2.7)]):
    for k in range(n):
      a=(k+ring*.5)*6.283/n+r.uniform(-.12,.12); d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); R_=rad*r.uniform(.9,1.1); w=.72*r.uniform(.85,1.2); L=ln*r.uniform(.7,1.12); L=min(L,yt-.5); u0,v0,u1,v1=WI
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
def reed(seed):
  r=np.random.default_rng(seed); b=B()
  for k in range(11): a=r.random()*6.283; d=np.array([np.cos(a),0,np.sin(a)]); blade(b,[r.normal(0,.13),-.55,r.normal(0,.13)],d,r.uniform(1.25,2.1),.045,r.uniform(.12,.5),3,sw(3 if k%3 else 5),.45,1.1,r.random(),wind=.8)
  for k in range(3):
    o=np.array([r.normal(0,.12),-.5,r.normal(0,.12)]); h=r.uniform(1.7,2.2); l=np.array([r.uniform(-.15,.15),0,r.uniform(-.15,.15)]); u,v=sw(3); tube(b,[o,o+[0,h*.6,0]+l*.4,o+[0,h,0]+l],[.012,.01,.006],3,(u,v,u,v),wind=np.array([0,.3,.7])); u,v=sw(2); q=o+[0,h*.86,0]+l*.8; tube(b,[q-[0,.13,0],q-[0,.11,0],q+[0,.1,0],q+[0,.13,0]],[.008,.034,.032,.006],5,(u,v,u,v),wind=np.full(4,.6))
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
    nrm=nz(np.array([d[0]*flat+r.normal(0,.2),1,d[2]*flat+r.normal(0,.2)])); ss_=s*r.uniform(.8,1.2); card(b,tip,nrm,nz(np.array([r.random()-.5,.02,r.random()-.5])),ss_,ss_,CELL(cx,3,1,1,.006 if cx else .006),nz(nrm*.5+[0,.8,0]),[1,.7,r.random(),1],-ss_*.12)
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
def isle(seed):
  """浮空岛：顶平（石头着色器会自动长草）、底下倒锥"""
  m=rock(seed,3,sc=(1,1,1),cuts=20,hard=.8); p=m['p']; y=p[:,1]-(p[:,1].max()+p[:,1].min())/2; y=y/np.abs(y).max(); r=np.hypot(p[:,0],p[:,2]); r=r/r.max(); th=np.arctan2(p[:,2],p[:,0]); up=y>.0
  R_=np.where(up,r,r*(1-.55*np.clip(-y,0,1))); Y=np.where(up,y*.16,-(np.clip(-y,0,1)**.8)*1.05); p2=np.stack([np.cos(th)*R_,Y,np.sin(th)*R_],1); f=m['i']; fn=np.cross(p2[f[:,1]]-p2[f[:,0]],p2[f[:,2]]-p2[f[:,0]]); n=np.zeros_like(p2); 
  for k in range(3): np.add.at(n,f[:,k],fn)
  c=m['c'].copy(); c[:,0]=np.where(up,1,.45+.5*(1+Y)); return dict(p=p2,n=nz(n),u=m['u'],c=c,i=f)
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
  lathe(b,[(2.17,14.42),(2.27,14.42),(2.27,14.52),(2.17,14.52)],20,2); lathe(b,[(1.15,13.5),(1.15,14.1)],12,0); lathe(b,[(1.1,14.1),(1.1,15.9)],12,8); 
  for j in range(6): a=j*6.283/6; box(b,[1.13*np.cos(a),15.0,1.13*np.sin(a)],[.09,1.8,.09],2,-a)
  lathe(b,[(1.6,15.85),(1.5,16.05),(.75,17.1),(.12,17.6),(.12,18.1),(.24,18.25),(0,18.5)],16,0)
  for h,a in((3.4,2.4),(6.8,2.7),(10.2,2.2)): box(b,[rr(h)*np.cos(a),h,rr(h)*np.sin(a)],[.3,.95,.6],2,-a); box(b,[(rr(h)+.06)*np.cos(a),h,(rr(h)+.06)*np.sin(a)],[.3,.65,.36],8,-a)
  o=np.array([-5.2,0,1.6]); box(b,o+[0,1.1,0],[4.2,3.6,3.4],1); u,v=sw(0); P=[[-2.4,2.7,-2.1],[2.4,2.7,-2.1],[2.4,4.5,0],[-2.4,4.5,0],[-2.4,2.7,2.1],[2.4,2.7,2.1]]; P=np.array(P)+o
  for q,n in(([0,3,2,1],[0,.75,-.65]),([4,5,2,3],[0,.75,.65])): b.add(P[q],n,np.tile([u,v],(4,1)),[1,0,.5,0],[[0,1,2],[0,2,3]])
  for s_ in(-1,1): b.add(np.array([[s_*2.1,2.7,-1.8],[s_*2.1,2.7,1.8],[s_*2.1,4.3,0]])+o,[s_,0,0],np.tile(sw(1),(3,1)),[.9,0,.5,0],[[0,1,2]])
  box(b,o+[-.9,1.3,1.72],[1.,2.,.1],2); box(b,o+[1.1,1.6,1.72],[.9,.9,.1],8); box(b,o+[1.2,4.6,-.6],[.6,1.6,.6],4); return b.out()
RS=[(1,.72,.86),(1.15,.6,.8),(.8,1.0,.78),(1,.55,1),(.9,.8,1.1)]
ML={'oak':oak(1),'oak_b':oak(4),'oakF':oak(2,True),'birch':birch(3),'birch_b':birch(8),'pine':pine(1),'pineF':pine(2,True),'willow':willow(1),'bushA':bush(1,BU),'bushB':bush(2,FB),'fern':fern(1),'reed':reed(1),'reed_b':reed(5),'lily':lily(1),'lily_b':lily(2),
 'flW':flower(1,0,.30,.115,6),'flY':flower(2,1,.26,.10,6),'flP':flower(3,2,.36,.10,7),'flB':flower(4,3,.24,.085,7),'mush':mush(1),'grass':grass(1,12,.36,.036,.20),'grass_b':grass(2,12,.40,.032,.23),'grassT':grass(3,13,.78,.032,.17,3),
 'isle':isle(21),'light':lighthouse(),
 **{f'rock{k}{suf}':rock(k+1,sub,sc=RS[k]) for k in range(5) for suf,sub in(('',3),('_m',2),('_f',1))}}
hd={};bl=[];off=0
for k,m in ML.items():
  p=m['p'].astype('<f4').tobytes(); n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes(); u=np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes(); c=np.clip(np.round(m['c']*255*[.9,1,1,1]),0,255).astype('u1').tobytes(); i=m['i'].astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4)
  hd[k]=[off,len(m['p']),len(m['i'])*3]; b=p+n+u+c+i; bl.append(b); off+=len(b); print(k,len(m['i']),'tris',len(m['p']),'verts',np.round(m['p'].min(0),2),np.round(m['p'].max(0),2))
j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(OUT+'/models.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('models.bin',off)
