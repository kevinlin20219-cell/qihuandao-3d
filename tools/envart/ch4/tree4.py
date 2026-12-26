"""第四章外面的树：针叶树和阔叶树的四种剪影（取自第二章 veg2.py，只有这一章用这一份）"""
from kit4 import *
def pine2(seed,far=0,tall=1.,lean=0.):
  """针叶树：树干一直收到尖；每层两圈松枝，外圈枝尖往下垂，层与层之间露一点暗"""
  r=np.random.default_rng(seed); b=B(); H=9.8*tall; tp=lambda y:np.array([lean*(y/H)**2*1.2,y,lean*.5*np.sin(y/H*3)*.3])
  if far<2: tube(b,[tp(y)-[0,.35*(y==0),0] for y in((0,1.0,H*.35,H*.7,H*1.0) if not far else (0,H*.5,H*.98))],(.34,.25,.18,.09,.012) if not far else (.28,.14,.01),7 if not far else 4,BARK,ao=(.72,.62,.52,.52,.7) if not far else (.5,.3,.5),flare=.35 if not far else 0)
  W=[15,9,5][far]; u0,v0,u1,v1=PN; vm=(v0+v1)/2
  for w in range(W):
    t=w/(W-1); y=1.35+(H-1.75)*(t**.90); L=2.55*(1-t)**.86*(1+.10*np.sin(w*2.6+seed))+.34; a0=w*.9+r.random()*.5; sp=(H-1.4)/W
    rings=((1.0,.46,1.),(.70,.04,.82)) if not far else ((1.0,.10,1.),)
    for R1,R0,sh in rings:
      if R0>.3 and L<.75: R0=.05
      m=max(4,int(round(([17,8,6][far] if R1==1. else 8)*(L/2.9)**.62+2-far)))
      for k in range(m):
        a=a0+k*6.283/m+r.uniform(-.13,.13)+(.2 if R1<1 else 0); d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); l=L*r.uniform(.86,1.12); wd=max(l*(R1-R0)*(.25 if not far else .44),.15)*r.uniform(.9,1.12)*(1.55 if far==2 else 1.25 if far else 1.); rnd=r.random(); tilt=r.uniform(-.34,.34)*(1 if far else 1.7); dy=r.uniform(-.30,.30)*sp; P=[];U=[];Cc=[]; ts=(0,.55,1.) if not far else (0,1.)
        for q in ts:
          e=R0+(R1-R0)*q; yy=y+dy+sp*.62*(1-e)*min(1,L)-l*(.16*e+.40*e**2.4)*(1-.40*t); c=tp(y)*[1,0,1]+d*l*e+[0,yy,0]
          for j in(-1,0,1): P.append(c+s*wd*j*np.cos(tilt)+[0,wd*j*np.sin(tilt)-abs(j)*wd*.24,0]); U.append((u0+(u1-u0)*q,[v0,vm,v1][j+1])); Cc.append([np.clip((.24+.52*e**1.2+.26*t-(.05 if j else 0))*sh,.12,1),.30*e,rnd,1])
        I=[]
        for j in range(len(ts)-1):
          for q in(0,1): i=j*3+q; I+=[[i,i+1,i+4],[i,i+4,i+3]]
        P=np.array(P); b.add(P,nz((P-tp(y))*[1,0,1]/max(L,.4)*.9+[0,.62,0]),U,Cc,I)
  for k in range(3 if not far else 1):   # 树尖
    a=k*2.09+.3; d=np.array([np.cos(a),0,np.sin(a)]); c=tp(H-.42); s=np.cross(d,[0,1,0]); P=[c-s*.15+d*.04,c+s*.15+d*.04,tp(H)+[0,.42,0]+s*.008,tp(H)+[0,.42,0]-s*.008]; b.add(P,nz(d*.6+[0,.8,0]),[(u0+.02,v0+.05),(u0+.02,v1-.05),(u1,vm+.01),(u1,vm-.01)],[[.7,.3,.5,1]]*2+[[1,.35,.5,1]]*2,[[0,1,2],[0,2,3]])
  return b.out()
def pine3(seed,far=0,tall=1.,lean=0.):
  """针叶树：六层伞一样的枝裙，一层压住下一层的三分之一。每层是十来根从树干伸出来、往下垂的大枝（松针连着长，裙边就是一个个下垂的尖角），里面垫一只深绿的碗，不漏缝、底下不是平板；树尖短而粗"""
  r=np.random.default_rng(seed); b=B(); H=9.2*tall; tp=lambda y:np.array([lean*(y/H)**2*1.2,0,lean*.5*np.sin(y/H*3)*.3]); u0,v0,u1,v1=PN; vm=(v0+v1)/2; hv=(v1-v0)/2; cu=(1868/2048,332/2048); n=5 if far else 7; m=8 if far else 14
  tube(b,[[0,-.35,0],[0,1.2,0],tp(H*.5)+[0,H*.5,0]],(.36,.27,.10),5 if far else 8,BARK,ao=(.72,.55,.4),flare=0 if far else .35)
  for i in range(n):
    t=i/(n-1); y0=1.25+(H-3.0)*(i/(n-1))**.96; hT=(H*.30)*(1-.42*t); Rb=(2.75*(1-t)**.86+.62)*r.uniform(.94,1.06); ph=r.random()*6.28; c0=tp(y0); br=.60+.36*t; k_=max(5,int(round((8 if far else 12)*(.55+.45*Rb/3.3)))); th=np.arange(m)*2*np.pi/m+ph
    prof=((.03,.98,.62),(.44,.48,.62),(.80,.12,.55),(.62,.16,.34),(.10,.40,.22)); P=[];N_=[];C=[];I=[]      # 里面的碗：外壁跟着枝裙，到边上往里收
    for q,h,ao in prof:
      for a in th: P.append(c0+[np.cos(a)*Rb*q,y0+hT*h,np.sin(a)*Rb*q]); N_.append([np.cos(a)*.78,.62,np.sin(a)*.78]); C.append([ao*(.70+.36*t),.15*q,.5,1])
    for g in range(len(prof)-1):
      for j in range(m): x=g*m+j; y=g*m+(j+1)%m; I+=[[x,y,y+m],[x,y+m,x+m]]
    b.add(P,nz(np.array(N_,float)),np.tile(cu,(len(P),1)),C,I)
    ts=(0,.55,1.) if far else (0,.36,.70,1.); hz=lambda e:np.interp(e,[0,.36,.70,1.],[1.,.50,.15,-.13])
    for j in range(k_):
      a=j*2*np.pi/k_+ph+r.normal(0,.05); d=np.array([np.cos(a),0,np.sin(a)]); sd=np.array([-d[2],0,d[0]]); L=Rb*r.uniform(.94,1.16); wm=np.pi*Rb/k_*1.30; dy=r.uniform(-.05,.05); rn=r.random(); lf=.05*(j%2); P=[];U=[];C=[];N_=[]
      for e in ts:
        w=wm*np.interp(e,[0,.36,.70,1.],[.10,.62,1.,.86]); c=c0+d*L*(e+.0)+[0,y0+hT*hz(e)+dy+.05+lf,0]
        for q in(-1,0,1): P.append(c+sd*w*q-[0,abs(q)*w*.20,0]); U.append((u0+(u1-u0)*(.04+.96*e),vm+hv*q*np.interp(e,[0,.36,.70,1.],[.16,.66,1.,1.]))); C.append([np.clip((.52+.62*e-.10*abs(q))*br*r.uniform(.95,1.05),.1,1),.08+.28*e,rn,1]); N_.append(d*.74+sd*q*.30+[0,.62,0])
      I=[]
      for g in range(len(ts)-1):
        for q in(0,1): x=g*3+q; I+=[[x,x+1,x+4],[x,x+4,x+3]]
      b.add(P,nz(np.array(N_)),U,C,I)
  c=tp(H*.88)+[0,H*.88,0]; th=np.arange(6)*2*np.pi/6; P=[c+[np.cos(a)*.26,-.15,np.sin(a)*.26] for a in th]+[c+[0,H*.085,0]]; b.add(P,nz(np.array([[np.cos(a),.5,np.sin(a)] for a in th]+[[0,1,0]])),np.tile(cu,(7,1)),[[.80,.3,.5,1]]*6+[[1,.35,.5,1]],[[k,(k+1)%6,6] for k in range(6)])
  return b.out()
def puff(b,blobs,den,uvs,size,cen,H0,H1,r,pink=False,flat=.86,wind=.6,core=True,lo=.24):
  """蓬松的叶团：每片叶丛只存中心、大小和朝外的方向，画的时候由着色器转向镜头（ch4_envbase.ts 的 GL_PUFF），到轮廓上也不会被拉成长条。
  顶点色 A 记大小：见 kit4.pz；存成平躺的方片，投影子用。每一团自己亮顶暗底"""
  cen=np.array(cen,float)
  for bi,(bc,br) in enumerate(blobs):
    bc=np.array(bc,float); m=max(4,int(den*br*br)); g=np.arange(m)+.5; ph=np.arccos(1-2*g/m); th=np.pi*(1+5**.5)*g+r.random()*6; D=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1)
    it=[(d,r.uniform(.56,.86),size*r.uniform(.80,1.18)*min(1.,.55+br*.42),1.) for d in D if not(d[1]<-.70 and r.random()<.6)]
    if core and br>.7: it+=[(V(0,-.1,0),1.,br*1.55,.92 if pink else .55),(V(.2,.35,.1),1.,br*1.35,.96 if pink else .70)]+([(V(.25,.30,.45),.9,br*1.15,1.25),(V(-.45,.28,-.1),.9,br*1.15,1.25),(V(.2,.3,-.45),.9,br*1.1,1.25)] if pink else [])          # 里面垫两片大的深色叶丛：看不穿、不漏白洞
    for d,k,s,dk in it:
      p=bc+d*V(1,flat,1)*br*k; q=float(pq(pink,s)); s=float(pz(pink,q)); fl=float(pa(pink,q))
      n=nz(.80*nz(d)+.20*nz((p-cen)*V(1,1.2,1))+V(0,.10,0)); hh=np.clip((p[1]-H0)/(H1-H0),0,1); loc=np.clip(d[1]*.5+.5,0,1); ao=np.clip((lo+.46*loc**1.15+.34*hh)*dk,.12,1); uv=uvs[r.integers(len(uvs))]
      um,vm=(uv[0]+uv[2])/2,(uv[1]+uv[3])/2; P=[p+V(x*s/2,0,y*s/2) for x,y in((-1,1),(1,1),(1,-1),(-1,-1))]; U=[(uv[2] if x>0 else uv[0],uv[3] if y>0 else uv[1]) for x,y in((-1,1),(1,1),(1,-1),(-1,-1))]; b.add(P,n,U,[ao,wind*(.4+.6*hh)*.8,r.random(),fl],[[0,1,2],[0,2,3]])
def bush4(seed,uvs,s=1.,den=26,size=.56):
  """灌木：一大四小五个叶团，挨着地长"""
  uvs=[OA[1] if u is BU[0] else u for u in uvs]+[OA[0]]; r=np.random.default_rng(seed); b=B(); puff(b,[(V(0,.40,0)*s,.60*s),(V(.44,.30,.16)*s,.42*s),(V(-.38,.28,-.24)*s,.44*s),(V(.06,.26,-.46)*s,.38*s),(V(-.12,.28,.44)*s,.40*s)],den/s/s,uvs,size*s,V(0,.2,0),-.05,1.0*s,r,flat=.84,wind=.35,lo=.16); return b
def tree(seed,kind,far=False,uvs=None,den=None,size=None):
  """阔叶树四种剪影：wide 横展、tall 高瘦、lean 偏冠、tier 一层层的云片；树冠留洞，看得见枝干和天"""
  uvs=uvs or OA[:1]; pk=uvs is CH; r=np.random.default_rng(seed); b=B()
  if kind=='wide': top,rr=(np.array([.3,3.2,.1]),[(a,L,h,q) for a,L,h,q in((.2,3.3,4.7,1.45),(1.2,2.7,5.9,1.55),(2.3,3.2,5.0,1.35),(3.3,2.5,6.2,1.5),(4.2,3.4,4.5,1.25),(5.3,2.9,5.5,1.5),(0.7,1.2,7.0,1.6),(3.9,1.3,7.2,1.35))])
  elif kind=='tall': top,rr=(np.array([-.25,4.6,.2]),[(.4,1.7,4.6,1.15),(1.9,1.9,5.6,1.35),(3.2,1.6,4.9,1.05),(4.6,1.9,6.1,1.35),(5.7,1.6,6.9,1.3),(1.2,1.1,7.7,1.35),(3.6,1.2,8.2,1.25),(5.0,.4,9.3,1.15)])
  elif kind=='lean': top,rr=(np.array([1.3,3.7,-.3]),[(.0,2.5,5.2,1.55),(.9,2.3,6.3,1.5),(5.6,2.2,6.0,1.45),(5.0,2.2,4.7,1.1),(1.9,1.8,5.5,1.15),(2.8,2.3,5.8,1.0),(.3,.9,7.3,1.5)])
  else: top,rr=(np.array([.1,3.9,-.2]),[(.5,2.9,4.5,1.50),(2.5,2.7,5.1,1.02),(4.4,3.1,4.7,1.62),(1.5,2.0,6.3,1.34),(3.6,2.2,6.6,.92),(5.6,2.0,6.7,1.48),(.0,.5,8.0,1.20),(3.4,1.5,5.7,.80),(.9,1.0,7.3,.72)])
  j0=r.uniform(-.25,.25); tp=curve([0,-.35,0],np.array([-top[0]*.7,1.7,-top[2]*.8]),top,4 if far else 8); rd=np.linspace(.45,.22,len(tp)); rd[0]=.66; tp=np.vstack([tp,top+[top[0]*.10,1.0,top[2]*.10],top+[top[0]*.2,1.9,top[2]*.2]]); rd=np.append(rd,[.13,.02]); tube(b,tp,rd,5 if far else 9,BARK,ao=np.linspace(.84,.74,len(tp)),flare=0 if far else .8,seed=seed); blobs=[(top+[top[0]*.1,1.35,top[2]*.1],1.70)] if far else []   # 远处的粗模不画枝杈：主干直直伸进树冠，分叉的地方包一大团叶子
  for k,(a,L,h,q) in enumerate(rr):
    e=np.array([np.cos(a+j0)*L,h,np.sin(a+j0)*L])+top*[1,0,1]*.8; ki=len(tp)-3 if far else max(3,len(tp)-3-(k%3)); s=tp[ki]
    if not far and k<6:
      q2=s+(e-s)*[.84,.94,.84]; dv=(q2-s)*[1,0,1]; sd_=np.array([-dv[2],0,dv[0]])*r.uniform(-.16,.16); n_=3 if far else 7; tt=np.linspace(0,1,n_)[:,None]; c=s*(1-tt)**3+3*(s+dv*.10+[0,(q2-s)[1]*.42+.25,0]+sd_)*tt*(1-tt)**2+3*(s+dv*.62+[0,(q2-s)[1]*.72,0]+sd_)*tt**2*(1-tt)+q2*tt**3; c[0]-=[0,.18,0]; r0_=rd[ki]*(.72 if k<3 else .52); tube(b,c,r0_*(1-np.linspace(0,1,n_))**.8+.010,4 if far else 7,BARK,ao=np.linspace(.74,.50,n_),wind=np.linspace(0,.25,n_),seed=k)
      if not far: blobs.append((q2-[0,.10,0],.60))   # 枝梢上包一小团叶子，不露秃尖
    fl=.72 if kind=='tier' else 1.; blobs.append((e+[0,.30,0],q*(1.06 if pk else 1)*r.uniform(.94,1.06)))
    if not far:
      for _ in range(2): a2=r.random()*6.28; blobs.append((e+np.array([np.cos(a2),r.uniform(-.35,.45),np.sin(a2)])*q*.88,q*r.uniform(.40,.56)))   # 大团边上再鼓两小团，轮廓有大有小
  hs=[q[0][1] for q in blobs]; cen=np.array([top[0]*.8,np.mean(hs)-.2,top[2]*.8]); puff(b,blobs,den or (4.2 if far else 9.5),uvs,size or (2.5 if far else 1.30 if pk else 1.62),cen,min(hs)-1.2,max(hs)+1.3,r,pk,flat=.62 if kind=='tier' else .86); return b.out()
