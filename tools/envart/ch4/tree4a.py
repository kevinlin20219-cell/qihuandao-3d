# 换 Blender 之前那一版的树（用户 12-26 选的：叶子一片片的，更自然）。贴图用旧图集 leafo4.webp，格子位置和 leaf4 一样；现在的灌木、松软叶团还在 tree4.py。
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
def crown2(b,blobs,cards,uvs,size,cen,R,H0,H1,r,flat=.8,bend=.22,wind=.6,up=.35): crown(b,blobs,cards,uvs,size,cen,R,H0,H1,r,flat,bend,wind,up)
def tree(seed,kind,far=False,uvs=None,den=None,size=None):
  """阔叶树四种剪影：wide 横展、tall 高瘦、lean 偏冠、tier 一层层的云片；树冠留洞，看得见枝干和天"""
  uvs=uvs or OA; pk=uvs is CH; r=np.random.default_rng(seed); b=B()
  if kind=='wide': top,rr=(np.array([.3,3.2,.1]),[(a,L,h,q) for a,L,h,q in((.2,3.3,4.7,1.45),(1.2,2.7,5.9,1.55),(2.3,3.2,5.0,1.35),(3.3,2.5,6.2,1.5),(4.2,3.4,4.5,1.25),(5.3,2.9,5.5,1.5),(0.7,1.2,7.0,1.6),(3.9,1.3,7.2,1.35))])
  elif kind=='tall': top,rr=(np.array([-.25,4.6,.2]),[(.4,1.7,4.6,1.15),(1.9,1.9,5.6,1.35),(3.2,1.6,4.9,1.05),(4.6,1.9,6.1,1.35),(5.7,1.6,6.9,1.3),(1.2,1.1,7.7,1.35),(3.6,1.2,8.2,1.25),(5.0,.4,9.3,1.15)])
  elif kind=='lean': top,rr=(np.array([1.3,3.7,-.3]),[(.0,2.5,5.2,1.55),(.9,2.3,6.3,1.5),(5.6,2.2,6.0,1.45),(5.0,2.2,4.7,1.1),(1.9,1.8,5.5,1.15),(2.8,2.3,5.8,1.0),(.3,.9,7.3,1.5)])
  else: top,rr=(np.array([.1,3.9,-.2]),[(.5,2.9,4.4,1.25),(2.5,2.6,4.9,1.2),(4.4,3.0,4.6,1.3),(1.5,2.1,6.4,1.25),(3.6,2.0,6.7,1.2),(5.6,2.1,6.5,1.25),(.0,.5,8.1,1.35)])
  j0=r.uniform(-.25,.25); tp=curve([0,-.35,0],np.array([-top[0]*.7,1.7,-top[2]*.8]),top,4 if far else 8); rd=np.linspace(.45,.22,len(tp)); rd[0]=.66; tube(b,tp,rd,5 if far else 9,BARK,ao=np.linspace(.84,.74,len(tp)),flare=0 if far else .8,seed=seed); blobs=[]
  for k,(a,L,h,q) in enumerate(rr):
    e=np.array([np.cos(a+j0)*L,h,np.sin(a+j0)*L])+top*[1,0,1]*.8; ki=len(tp)-1 if far else max(3,len(tp)-1-(k%3)); s=tp[ki]
    if (far and k<3) or (not far and k<6):
      q2=s+(e-s)*[.84,.94,.84]; dv=(q2-s)*[1,0,1]; sd_=np.array([-dv[2],0,dv[0]])*r.uniform(-.16,.16); n_=3 if far else 7; tt=np.linspace(0,1,n_)[:,None]; c=s*(1-tt)**3+3*(s+dv*.10+[0,(q2-s)[1]*.42+.25,0]+sd_)*tt*(1-tt)**2+3*(s+dv*.62+[0,(q2-s)[1]*.72,0]+sd_)*tt**2*(1-tt)+q2*tt**3; c[0]-=[0,.18,0]; r0_=rd[ki]*(.72 if k<3 else .52); tube(b,c,r0_*(1-np.linspace(0,1,n_))**.8+.010,4 if far else 7,BARK,ao=np.linspace(.74,.50,n_),wind=np.linspace(0,.25,n_),seed=k)
      if not far: blobs.append((q2-[0,.10,0],.60))   # 枝梢上包一小团叶子，不露秃尖
    fl=.72 if kind=='tier' else 1.; blobs.append((e+[0,.30,0],q*(1.06 if pk else 1)*r.uniform(.94,1.06)))
    if not far:
      for _ in range(2): a2=r.random()*6.28; blobs.append((e+np.array([np.cos(a2),r.uniform(-.35,.45),np.sin(a2)])*q*.88,q*r.uniform(.40,.56)))   # 大团边上再鼓两小团，轮廓有大有小
  hs=[q[0][1] for q in blobs]; cen=np.array([top[0]*.8,np.mean(hs)-.2,top[2]*.8]); crown(b,blobs,den or (2.9 if far else 10.5),uvs,size or (2.7 if far else 1.18 if pk else 1.62),cen,4.3 if kind!='tall' else 3.4,min(hs)-1.2,max(hs)+1.3,r,flat=.70 if kind=='tier' else .82,wind=.6); return b.out()
