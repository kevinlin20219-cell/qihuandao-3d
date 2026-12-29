#!/usr/bin/env python3
"""第三章自己的道具模型 → $OUT/own_models.bin（格式同 veg.py 的 models.bin）。造型工具全部来自 veg.py；原点都在落脚点，y 向上。"""
import os, sys, io, contextlib
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
with contextlib.redirect_stdout(io.StringIO()): from veg import *
import numpy as np, struct, json
OUT=os.environ.get('OUT','/home/claude/w3'); rr_=np.random.default_rng
_lan=lantern
def lantern(b,c,s=1.): c=np.array(c,float); _lan(b,c,s); log(b,c+[0,.262*s,0],c+[0,.33*s,0],.013*s,.011*s,5,cap=9)   # 顶上的小铁环接上一根短杆，不再浮着
# ---------- 云杉：四种轮廓。同名的会盖掉共用模型（pine / pineF / pineH / grass…）----------
def spruce(seed,H,Rm,W,m0,far=False,lop=0.,bare=0.,top=1.,pw=.86,tuft=False):
  """一根根往下垂、枝尖微翘的枝；高低错开，不排成一层层的伞。lop = 偏向一边，bare = 随机缺枝，top<1 = 断顶"""
  r=np.random.default_rng(seed); b=B(); u0,v0,u1,v1=PN; vm=(v0+v1)/2; Hc=H*top; tube(b,[[0,-.4,0],[.04*lop,H*.35,0],[.10*lop,Hc*.97,0]],[.022*H,.009*H,.002*H if top==1 else .010*H],4 if far else 6,BARK,ao=[.92,.70,.55],flare=0 if far else .3); y0=.13*H
  for w in range(W):
    t=(w+.0)/(W-1); yb=y0+(Hc-.035*H-y0)*t**.78; tt=(yb-y0)/(H-y0); L=Rm*(1-tt)**pw+.040*H; m=max(3,int(round(m0*(1-tt*.52)))); a0=w*2.4+r.random()
    for k in range(m):
      if r.random()<bare: continue
      a=a0+k*6.283/m+r.uniform(-.22,.22); d=np.array([np.cos(a),0,np.sin(a)]); l=L*r.uniform(.78,1.14)*(1+.34*lop*np.cos(a-.8)); s=np.cross(d,[0,1,0]); y=yb+r.uniform(-.42,.42)*(Hc-y0)/(W-1); wd=max(l*(.66 if far else .58),.05*H); dr=r.uniform(.40,.62)*(1-tt*.45); tw=r.uniform(-.25,.25); rnd=r.random()
      if tuft:                                                                # 近看版：一根细枝 + 一簇簇短针（每簇只有原来三分之一长），不再是一整片大羽毛
        ax=lambda q: d*l*q+[0,y+.10*l*np.sin(q*2.2)-dr*l*q*q+.16*l*max(0,q-.72),0]; tube(b,[ax(.0),ax(.5),ax(.95)],[.016,.011,.004],3,BARK,ao=[.7,.6,.6],flare=0); nt=9
        for j in range(nt):
          q=.05+.95*(j+.5)/nt; sg=1 if j%2 else -1; o=ax(q); t_=nz(ax(min(1,q+.08))-ax(q-.08)); an=np.deg2rad(r.uniform(30,56))*sg*(1-.75*(j==nt-1)); tl=l*(.40-.13*q)*r.uniform(.85,1.2); e=nz(t_*np.cos(an)+s*np.sin(an)+[0,r.uniform(-.34,.02),0]); w_=nz(np.cross(e,[0,1,0]))*tl*.36; dn=np.array([0,-.22*tl,0]); a0=np.clip(.26+.46*q+.22*tt,.12,1); r1=r.random()
          b.add(np.array([o,o+e*tl*.55-w_+dn*.5,o+e*tl*.55+[0,.05*tl,0],o+e*tl*.55+w_+dn*.5,o+e*tl+dn]),nz(np.array([d*.4+[0,.9,0],d*.4-w_*.8/tl+[0,.7,0],d*.4+[0,1,0],d*.4+w_*.8/tl+[0,.7,0],d*.8+[0,.6,0]])),[(u0,vm),(u0+(u1-u0)*.5,v0+.02),(u0+(u1-u0)*.5,vm),(u0+(u1-u0)*.5,v1-.02),(u1,vm)],[[a0*.6,.2*q,r1,1],[a0*.92,.28*q,r1,1],[a0*1.05,.28*q,r1,1],[a0*.92,.28*q,r1,1],[min(1,a0*1.25),.3*q,r1,1]],[[0,1,2],[0,2,3],[1,4,2],[2,4,3]])
        continue
      f=lambda q,c_: d*l*q+[0,y+.10*l*np.sin(q*2.2)-dr*l*q*q+.16*l*max(0,q-.72),0]+(s*np.cos(tw)+np.array([0,np.sin(tw),0]))*c_*wd-np.array([0,abs(c_)*.15*l,0])
      Q=[0.,1.] if far else [.0,.52,1.]; P=[];U=[];Cc=[]
      for q in Q:
        for c_ in(-1,0,1): P.append(f(q,c_)); U.append((u0+(u1-u0)*q,[v0,vm,v1][c_+1])); Cc.append([np.clip(.20+.58*q+.24*tt-(.07 if c_ else 0),.12,1),.28*q,rnd,1])
      I=[]
      for j in range(len(Q)-1):
        for c_ in(0,1): i=j*3+c_; I+=[[i,i+1,i+4],[i,i+4,i+3]]
      P=np.array(P); b.add(P,nz(P*[1,0,1]*.8+[0,.50*L+.18*y*0,0]+np.array([0,1.,0])*.35*L),U,Cc,I)
  if top==1:
    for k in range(2): d=np.array([[1.,0,0],[0,0,1.]][k]); o=np.array([.10*lop,0,0]); e=.055*H; b.add([o+[0,Hc-.12*H,0]-d*e,o+[0,Hc-.12*H,0]+d*e,o+[0,Hc+.05*H,0]],nz(np.array([-d*.8+[0,.5,0],d*.8+[0,.5,0],[0,1,0]])),[(u0+.05,v0+.03),(u0+.05,v1-.03),(u1,vm)],[[.7,.2,.5,1]]*2+[[1,.35,.5,1]],[[0,1,2]])
  return b.out()
def weed3(seed,n=4,L=.11,w=.036):
  """三叶草：一小丛细梗，每根顶着三片圆叶。和细长的草叶不是一种形状"""
  r=np.random.default_rng(seed); b=B()
  for k in range(n):
    a=k*2.4+r.uniform(-.3,.3); o=np.array([np.cos(a),0,np.sin(a)])*L*r.uniform(.15,1.)*(k>0); h=r.uniform(.055,.12); rnd=r.random(); a0=r.random()*6.28; tip=o*1.25+[0,h,0]; s_=np.array([-np.sin(a),0,np.cos(a)])*.004
    b.add([o-s_,o+s_,tip],[0,1,0],[(0,0)]*3,[[.36,0,rnd,.1],[.36,0,rnd,.1],[.6,.1,rnd,.5]],[[0,1,2]])
    for q in range(3):
      c=a0+q*2.094; d=np.array([np.cos(c),0,np.sin(c)]); e=np.array([-d[2],0,d[0]]); P=[tip,tip+d*w*.55-e*w*.62+[0,.007,0],tip+d*w*1.35-e*w*.50+[0,.004,0],tip+d*w*1.45+[0,-.004,0],tip+d*w*1.35+e*w*.50+[0,.004,0],tip+d*w*.55+e*w*.62+[0,.007,0],tip+d*w*.85+[0,-.003,0]]
      b.add(P,nz(d*.2+[0,1,0]),[(0,0)]*7,[[.50,.1,rnd,.55]]+[[.80,.12,rnd,.95]]*5+[[.62,.12,rnd,.72]],[[6,j,(j+1)%6] for j in range(6)])
  return b.out()
def litter3(seed):
  """小路上的落叶、细枝和真的小石子"""
  r=np.random.default_rng(seed); b=B()
  for k in range(5):
    p=np.array([r.uniform(-.55,.55),.010,r.uniform(-.55,.55)]); a=r.random()*6.28; d=np.array([np.cos(a),0,np.sin(a)]); s=np.array([-d[2],0,d[0]]); l=r.uniform(.030,.056); w=l*r.uniform(.40,.55); c_=[17,14,4,17,3,16][int(r.integers(6))]; h=r.uniform(.006,.016); ao=r.uniform(.45,.80)
    b.add([p-d*l,p-d*l*.45-s*w*.9+[0,h,0],p+d*l*.35-s*w*.8+[0,h,0],p+d*l+[0,h*.6,0],p+d*l*.35+s*w*.8+[0,h,0],p-d*l*.45+s*w*.9+[0,h,0],p+[0,.003,0]],[0,1,0],np.tile(sw(c_),(7,1)),[[ao*.75,0,.5,0]]+[[ao,0,.5,0]]*5+[[ao*.60,0,.5,0]],[[j,6,(j+1)%6] for j in range(6)])
  a=r.random()*6.28; q=np.array([r.uniform(-.3,.3),.012,r.uniform(-.3,.3)]); rad=.0095
  for k in range(3):                                                          # 枯枝：一节一节拐着长，中间岔出一根小的
    d=np.array([np.cos(a),0,np.sin(a)])*r.uniform(.045,.075); log(b,q,q+d,rad,rad*.78,4)
    if k==1: a2=a+r.choice([-1,1])*r.uniform(.6,1.); log(b,q+d*.4,q+d*.4+np.array([np.cos(a2),.12,np.sin(a2)])*.065,.006,.003,3)
    q=q+d; rad*=.78; a+=r.uniform(-.55,.55)
  return b.out()
def scree(seed):
  """小路上半埋着的真石子：一大两小，用岩石材质，有石纹、有影子"""
  import veg
  r=np.random.default_rng(seed); P=[];N_=[];C_=[];F=[];k0=0
  for k in range(3):
    v1,f1=veg.ico(1 if k==0 else 0); v1=np.asarray(v1,float); s=r.uniform(.060,.095) if k==0 else r.uniform(.022,.045); q=v1.copy()
    for _ in range(7): n=nz(r.normal(0,1,3)); d=r.uniform(.68,.92); e=q@n-d; q=q-np.where(e>0,e,0)[:,None]*n*.9
    a=r.random()*6.28; d=0 if k==0 else r.uniform(.14,.42); P.append(q*[s,s*.62,s*r.uniform(.7,1.)]+[np.cos(a)*d,s*.10,np.sin(a)*d]); N_.append(nz(q)); C_.append(np.tile([r.uniform(.16,.34),0,.16,0],(len(v1),1))); F.append(np.asarray(f1)+k0); k0+=len(v1)
  P=np.concatenate(P); return dict(p=P,n=np.concatenate(N_),u=np.zeros((len(P),2)),c=np.concatenate(C_),i=np.concatenate(F))
def willow3():
  """共用的柳树，树冠顶上那几团压暗，和垂下来的枝条一个颜色"""
  f=willow(1); f=dict(f); c=f['c'].copy(); u0,v0,u1,v1=CELL(2,0); uv=f['uv'] if 'uv' in f else f['u']; m=(uv[:,0]>=u0-1e-4)&(uv[:,0]<=u1+1e-4)&(uv[:,1]>=min(v0,v1)-1e-4)&(uv[:,1]<=max(v0,v1)+1e-4); c[m,0]*=.70; f['c']=c; return f
def sign3():
  """路牌：两块木板上刷着白漆画的小图标（灯塔、小船），不再是空的"""
  b=B(); log(b,[0,-.4,0],[.03,2.1,0],.075,.06,8)
  for h,a,L,c,ic in((1.72,.25,.95,0,0),(1.32,3.6,.8,2,1)):
    d=np.array([np.cos(a),0,np.sin(a)]); beam(b,np.array([0,h,0])-d*.2,np.array([0,h,0])+d*L*.8,.05,.26,k=c); e=np.array([0,h,0])+d*L*.8; s0=np.cross(d,[0,1,0]); s_=s0*.025; u=sw(12)
    for n in(1,-1): b.add([e+s_*n+[0,-.17,0],e+s_*n+[0,.17,0],e+s_*n+d*.24],s_*n,np.tile(u,(3,1)),[.72,0,.5,0],[[0,1,2]])
    b.add([e+s_+[0,.17,0],e-s_+[0,.17,0],e+d*.24+s_,e+d*.24-s_],[0,1,0],np.tile(u,(4,1)),[.8,0,.5,0],[[0,1,2],[1,3,2]])
    for n in(1,-1):
      o=np.array([0,h,0])+d*L*.34+s0*n*.032; Q=lambda pts,cc,ao: b.add([o+d*n*x+[0,y,0] for x,y in pts],s0*n,np.tile(sw(cc),(len(pts),1)),[ao,0,.5,0],[[0,j,j+1] for j in range(1,len(pts)-1)]+[[0,j+1,j] for j in range(1,len(pts)-1)])
      if ic==0: Q([(-.045,-.10),(.045,-.10),(.030,.035),(-.030,.035)],1,.72); Q([(-.040,-.045),(.040,-.045),(.036,-.010),(-.036,-.010)],0,.6); Q([(-.026,.042),(.026,.042),(.026,.070),(-.026,.070)],10,.8); Q([(-.036,.074),(.036,.074),(0,.112)],0,.6); [Q([(sx*.05,.050),(sx*.125,.030),(sx*.125,.080)],1,.6) for sx in(-1,1)]
      else: Q([(-.11,-.035),(-.07,-.090),(.07,-.090),(.11,-.035)],1,.72); Q([(-.006,-.03),(.006,-.03),(.006,.10),(-.006,.10)],1,.72); Q([(.014,-.015),(.085,-.015),(.014,.095)],1,.62)
  lathe(b,[(.13,2.08),(.02,2.26),(0,2.27)],6,0); return b.out()
def vouss(b,c,n,s,q0,q1,w,dp):
  """拱门上的一块楔形石：前面稍微收边，块和块之间留一道深缝"""
  up=np.array([0,1.,0]); g=.018; R0,R1=.42,.42+w*1.25; q=lambda a,r,z,e=0: c+n*z+s*np.cos(a)*(r-e)+up*np.sin(a)*(r-e)*1.30; a0,a1=q0+g,q1-g; F=[q(a0+.03,R0+.02,dp),q(a1-.03,R0+.02,dp),q(a1-.03,R1-.02,dp),q(a0+.03,R1-.02,dp)]; K=[q(a0,R0,dp-.03),q(a1,R0,dp-.03),q(a1,R1,dp-.03),q(a0,R1,dp-.03)]; Z=[q(a0,R0,-.12),q(a1,R0,-.12),q(a1,R1,-.12),q(a0,R1,-.12)]; o=np.mean(K,0)
  uv=np.tile(sw(15),(4,1)); v_=.50+.10*((int(q0*20)%3)-1); b.add(F,n,uv,[v_,0,.5,0],[[0,1,2],[0,2,3]])
  for j in range(4):
    k=(j+1)%4; m=nz((K[j]+K[k])/2-o-n*np.dot((K[j]+K[k])/2-o,n)); b.add([F[j],F[k],K[k],K[j]],nz(m+n),uv,[v_*.92,0,.5,0],[[0,1,2],[0,2,3]]); b.add([K[j],K[k],Z[k],Z[j]],m,uv,[[v_*.7,0,.5,0]]*2+[[.18,0,.5,0]]*2,[[0,1,2],[0,2,3]])
def meadow3(seed,n,L,w,rad,lean=(.25,.8),lite=False):
  """草丛：每片叶子根部稍窄、中段宽、尖头收细，根埋进土里——根上不再是一排平切口"""
  r=np.random.default_rng(seed); b=B()
  for k in range(n):
    a=r.random()*6.283; q=rad*np.sqrt(r.random()); d=np.array([np.cos(a),0,np.sin(a)]); s=np.array([-d[2],0,d[0]]); o=np.array([np.cos(a*1.7+k)*q,-.05,np.sin(a*1.7+k)*q]); l=L*r.uniform(.55,1.18); ww=w*r.uniform(.8,1.25); le=r.uniform(*lean); rnd=r.random(); P=[];C_=[]
    for t,wk in(((0,.30),(.42,1.),(1.,0.)) if lite else ((0,.30),(.32,1.),(.70,.62),(1.,0.))):
      c=o+d*l*le*t*t+[0,l*(t-.30*le*t*t),0]; col=lambda side: [side,t*t,rnd,t]
      if wk: P+=[c-s*ww*wk/2,c+s*ww*wk/2]; C_+=[col(0.),col(1.)]
      else: P+=[c]; C_+=[col(.5)]
    b.add(P,nz(np.array([d[0]*.35,1,d[2]*.35])),[(0,0)]*len(P),C_,[[0,1,3],[0,3,2],[2,3,4]] if lite else [[0,1,3],[0,3,2],[2,3,5],[2,5,4],[4,5,6]])
  return b.out()
def reedF(seed,n=9,heads=3):
  """远处的香蒲：一丛宽叶子、两三根粗棒头。顶点色的第四个数不超过 .45：不当树叶画，不会被远处的蓝雾染成灰白棍子"""
  r=np.random.default_rng(seed); b=B()
  for k in range(n):
    a=r.random()*6.283; d=np.array([np.cos(a),0,np.sin(a)]); s=np.array([-d[2],0,d[0]]); q=.40*np.sqrt(r.random()); o=np.array([np.cos(a*1.7+k)*q,-.45,np.sin(a*1.7+k)*q]); h=r.uniform(1.10,1.95); le=r.uniform(.10,.46); w=r.uniform(.10,.15); rnd=r.uniform(.1,.8); u=sw(3 if k%3 else 5); m=o+d*h*le*.35+[0,h*.62,0]
    b.add([o-s*w*.4,o+s*w*.4,m+s*w*.5,m-s*w*.5,o+d*h*le+[0,h*(1-.25*le),0]],nz(d*.35+[0,1,0]),[u]*5,[[.34,0,rnd,.0]]*2+[[.80,.3,rnd,.3]]*2+[[1.,.7,rnd,.45]],[[0,1,2],[0,2,3],[3,2,4]])
  for k in range(heads):
    a=r.random()*6.283; o=np.array([np.cos(a)*.26,r.uniform(1.25,1.62),np.sin(a)*.26])
    for q in(0,1.5708):
      s=np.array([np.cos(q),0,np.sin(q)]); t=s*.042; b.add([o-t-[0,.12,0],o+t-[0,.12,0],o+t*.9+[0,.12,0],o-t*.9+[0,.12,0]],[0,1,0],[sw(14)]*4,[[.95,.6,.5,.1]]*4,[[0,1,2],[0,2,3]])
    b.add([[o[0]*.8-.012,-.4,o[2]*.8],[o[0]*.8+.012,-.4,o[2]*.8],[o[0],o[1]+.26,o[2]]],[0,1,0],[sw(3)]*3,[[.5,0,.5,0],[.5,0,.5,0],[.9,.6,.5,.3]],[[0,1,2]])
  return b.out()
def disc(b,c,R,sw_,n=(0,1,0),m=16,ao=1.,glow=.5,dome=0.,r_in=0.):
  """圆片（中心可以鼓起来）；glow=1 时自己发暖光"""
  c=np.array(c,float); n=nz(np.array(n,float)); s=nz(np.cross(n,[.3,.1,1.] if abs(n[1])>.9 else [0,1,0])); t=np.cross(n,s); a=np.arange(m)*6.28318/m; P=c+(np.cos(a)[:,None]*s+np.sin(a)[:,None]*t)*R; u,v=sw(sw_)
  b.add(np.concatenate([[c+n*dome],P]),n,np.tile([u,v],(m+1,1)),[ao,0,glow,0],[[0,1+j,1+(j+1)%m] for j in range(m)])
def stones(b,R0,h0,h1,rows,m,sw_=(4,11),seed=1,taper=0.):
  """一圈圈砌起来的石块（错缝、大小不一）"""
  r=rr_(seed); H=(h1-h0)/rows
  for j in range(rows):
    R=R0-taper*(j+.5)/rows; off=(j%2)*.5
    for k in range(m):
      a=(k+off+r.normal(0,.05))*6.2832/m; w=6.2832*R/m*.95; c=[np.cos(a)*(R-.13+r.normal(0,.012)),h0+(j+.5)*H,np.sin(a)*(R-.13)]; box(b,c,[.30,H*.93,w],sw_[int(r.integers(len(sw_)))],-a,ao=r.uniform(.70,1.02)*(.80+.2*(j+1)/rows))
def course(b,R,h0,h1,m,sw_=(11,),seed=1,bev=.016,R1=None):
  """一圈弧面石块：每块三段弧、四边磨圆，进出只差一点点；R1 = 上沿的半径"""
  r=rr_(seed); R1=R if R1 is None else R1; w=r.uniform(.78,1.22,m); e=np.concatenate([[0],np.cumsum(w)/w.sum()])*6.2832+r.uniform(0,6.28); u,v=sw(4); a=np.linspace(0,6.2832,25)
  P=np.array([[np.cos(t)*(q-.035),h,np.sin(t)*(q-.035)] for q,h in((R,h0),(R1,h1-.022)) for t in a]); b.add(P,P*[1,0,1],np.tile([u,v],(50,1)),[.34,0,.5,0],[[j,j+25,j+1] for j in range(24)]+[[j+1,j+25,j+26] for j in range(24)])
  for k in range(m):
    g=.006/R; A0,A1=e[k]+g,e[k+1]-g; d=r.normal(0,.007); u,v=sw(sw_[int(r.integers(len(sw_)))]); ao=r.uniform(.80,1.04); T=np.linspace(A0,A1,5); t2=np.concatenate([[A0+bev*.45/R],T[1:-1],[A1-bev*.45/R]]); pr=[(-.045,h0+.004,T),(-bev*.35,h0+bev*.5,T),(0,h0+bev*1.5,t2),(0,h1-bev*1.5,t2),(-bev*.35,h1-bev*.4,T),(-.80*R,h1-.002,T)]
    hk=lambda h: R+(R1-R)*(h-h0)/(h1-h0); Q=np.array([[[np.cos(t)*(hk(h)+d+q),h,np.sin(t)*(hk(h)+d+q)] for t in TT] for q,h,TT in pr]); du=np.gradient(Q,axis=1); dv=np.gradient(Q,axis=0); N=nz(np.cross(dv,du)); L=[]
    for i in range(5):
      for j in range(4): x=i*5+j; L+=[[x,x+5,x+1],[x+1,x+5,x+6]]
    b.add(Q.reshape(-1,3),N.reshape(-1,3),np.tile([u,v],(30,1)),np.stack([np.repeat(np.array([.45,.72,.95,1.0,1.10,.98])*ao,5),np.zeros(30),np.full(30,.5),np.zeros(30)],1),L)
    for j,s_ in((0,-1),(4,1)): E=Q[:,j]; t=T[j]; I_=E.copy(); I_[:,0]-=np.cos(t)*.05; I_[:,2]-=np.sin(t)*.05; b.add(np.concatenate([E,I_]),[-np.sin(t)*s_,0,np.cos(t)*s_],np.tile([u,v],(12,1)),[.55*ao,0,.5,0],[q for i in range(5) for q in([[i,i+1,i+6],[i+1,i+7,i+6]] if s_<0 else [[i,i+6,i+1],[i+1,i+6,i+7]])])
def deck(b,x0,x1,z0,z1,r,skip=None,y=.0,ax='x'):
  """一块块木板拼的台面（木板横着铺，沿 z 排）；skip=(z0,z1) 这一段空着"""
  n=int(round((z1-z0)/.30)); d=(z1-z0)/n
  for k in range(n):
    z=z0+(k+.5)*d
    if skip and skip[0]<z<skip[1]: continue
    beam(b,[x0+r.normal(0,.035),y+.012+r.normal(0,.006),z],[x1+r.normal(0,.035),y+.012+r.normal(0,.006),z+r.normal(0,.008)],d*.95,.075,k=int(r.integers(4)),ao=.56+(r.uniform(.80,1.05)-.80)*2.05)
def pile(b,x,z,h,r,rp=True):
  log(b,[x+r.normal(0,.02),-2.4,z],[x+r.normal(0,.03),h+r.normal(0,.04),z+r.normal(0,.03)],.125,.108,9,seg=3)
  if rp:
    for q in(-.05,0,.05): ring(b,[x,h-.18+q,z],.13,.022)
def pierR():
  """救援码头 3×7（z -3.5..3.5），中间 z -1.7..-0.5 的板子松了（空着，由程序放会晃的板）"""
  r=rr_(3); b=B(); deck(b,-1.5,1.5,-3.5,3.5,r,skip=(-1.7,-.5)); 
  for x in(-1.1,1.1): log(b,[x,-.13,-3.5],[x,-.13,-1.62],.095,.09,7,ao=.7); log(b,[x,-.13,-.58],[x,-.13,3.6],.095,.09,7,ao=.7)
  for z,h in((-3.35,.78),(-1.78,.62),(-.42,.62),(1.4,.66)):
    for x in(-1.42,1.42): pile(b,x,z,h,r)
  for x in(-1.42,1.42): rope(b,[x,.45,-.42],[x,.48,1.4],.14); rope(b,[x,.58,-3.35],[x,.44,-1.78],.12)
  rope(b,[-1.42,.44,-1.78],[-1.42,.44,-.42],.30,.018); sill(b,3.5,None); log(b,[1.42,.7,1.4],[1.42,1.85,1.4],.05,.045,6); log(b,[1.44,1.76,1.4],[1.06,1.8,1.32],.03,.026,5); lantern(b,[1.08,1.58,1.32],1.0); return b.out()
def sill(b,z,r):
  """码头靠岸那头的枕木和踏脚石"""
  log(b,[-1.62,-.115,z+.03],[1.62,-.105,z+.06],.125,.115,8,ao=.80)
  for x,w_,d_,a in((-.95,.62,.40,.10),(-.12,.78,.46,-.06),(.82,.66,.42,.14)): box(b,[x,-.055,z+.36+.05*np.sin(x*7)],[w_,.11,d_],11,a,ao=.72)
def pierB():
  """小船码头 3×6（z -3..3），头上（z=-3）系船"""
  r=rr_(4); b=B(); deck(b,-1.5,1.5,-3,3,r); sill(b,3.0,None)
  for x in(-1.1,1.1): log(b,[x,-.13,-3.05],[x,-.13,3.2],.095,.09,7,ao=.7)
  for z,h in((-2.85,.80),(-.6,.62),(1.7,.64)):
    for x in(-1.42,1.42): pile(b,x,z,h,r)
  for x in(-1.42,1.42): rope(b,[x,.62,-2.85],[x,.45,-.6],.16); rope(b,[x,.45,-.6],[x,.46,1.7],.16)
  log(b,[1.42,.7,-2.85],[1.42,2.1,-2.85],.055,.048,6); log(b,[1.44,2.0,-2.85],[.98,2.04,-2.78],.03,.026,5); lantern(b,[1.0,1.84,-2.78],.84); return b.out()
def plat():
  """湖中间的小平台 3×3：两边有扶手，前后是口子"""
  r=rr_(5); b=B(); deck(b,-1.5,1.5,-1.5,1.5,r)
  for x in(-1.0,1.0): log(b,[x,-.13,-1.55],[x,-.13,1.55],.09,.085,7,ao=.7)
  for x in(-1.42,1.42):
    for z in(-1.35,1.35): pile(b,x,z,.95,r)
    log(b,[x,.80,-1.5],[x,.80,1.5],.045,.045,6); rope(b,[x,.45,-1.35],[x,.45,1.35],.1)
  log(b,[-1.42,.9,-1.35],[-1.42,1.9,-1.35],.05,.045,6); log(b,[-1.44,1.8,-1.35],[-1.08,1.84,-1.28],.03,.026,5); lantern(b,[-1.1,1.62,-1.28],1.0); return b.out()
def fireW():
  b=B(); 
  for k in range(5): a=k*1.2566; log(b,[np.cos(a)*.42,.05,np.sin(a)*.42],[-np.cos(a)*.03,.34,-np.sin(a)*.03],.062,.05,7,ao=.62)
  for s_ in(-1,1): log(b,[s_*.92,-.1,0],[s_*.80,1.02,0],.035,.03,6); log(b,[s_*.70,-.1,.12],[s_*.84,1.0,0],.03,.028,6)
  log(b,[-.92,1.0,0],[.92,1.0,0],.028,.028,6); log(b,[0,1.03,0],[0,.90,0],.016,.016,5,cap=9); lathe(b,[(.0,.60),(.13,.61),(.19,.67),(.20,.79),(.17,.83)],14,9); ring(b,[0,.83,0],.175,.014,sw_=14)
  for k in range(3): a=k*2.094+.3; rope(b,[0,.95,0],[np.cos(a)*.17,.83,np.sin(a)*.17],0,.010)
  ring(b,[0,.94,0],.03,.010,m=8,sw_=9); return b.out()
def pumpB():
  """手压水泵（两个人轮流压）：石座、绿漆铸铁泵身、铜箍、弯嘴、木架；上面立柱顶着盖子。压杆 pumpA（转轴高 1.12）、盖子 pumpL 单独动"""
  b=B(); stones(b,.72,-.12,.30,2,10,seed=4); disc(b,[0,.292,0],.60,15,m=14,ao=.45); disc(b,[0,.318,0],.36,4,m=12)
  for k in range(9): a=(k+.3)*6.2832/9; box(b,[np.cos(a)*.50,.292,np.sin(a)*.50],[.25,.07,.315],(4,11,4)[k%3],-a,ao=(.95,.80,.88)[k%3])                   # 顶上一圈石板，缝看得清
  lathe(b,[(.33,.30),(.34,.36),(.24,.41),(.20,.46),(.20,.80),(.27,.86),(.28,.94),(.22,.97)],16,5); lathe(b,[(.24,.965),(.20,1.01),(.07,1.04),(.05,1.10)],12,10)
  for h,r_ in((.385,.30),(.50,.215),(.76,.215),(.90,.29)): ring(b,[0,h,0],r_,.024,sw_=10)
  P=curve([0,.70,.18],[0,.80,.62],[0,.50,.74],7); u,v=sw(5); tube(b,P,np.linspace(.080,.062,7),9,(u,v,u,v)); ring(b,[0,.50,.74],.072,.018,sw_=10); ring(b,[0,.70,.20],.09,.018,sw_=10)
  c=np.array([0,.0,1.02]); 
  for k in range(12):                                                        # 接水的小木桶
    a=k*.5236; p=c+[np.cos(a)*.24,0,np.sin(a)*.24]; q_=np.cross([0,1,0],[0,0,1.]); beam(b,p+[0,.0,0],p+[np.cos(a)*.03,.34+.012*(k%3),np.sin(a)*.03],.142,.032,k=k%4,ao=.70+.09*(k%4),roll=np.pi/2+a)
  for h in(.08,.26): ring(b,c+[0,h,0],.268+.03*h,.015,m=16,sw_=9)
  disc(b,c+[0,.12,0],.245,9,m=14,ao=.5)
  for s_ in(-1,1): beam(b,[s_*.30,.28,-.02],[s_*.30,1.27,-.02],.07,.12,k=1)
  log(b,[-.38,1.12,-.02],[.38,1.12,-.02],.032,.032,7,cap=9)
  for s_ in(-1,1): log(b,[s_*.46,-.1,-.42],[s_*.34,2.36,.16],.055,.045,7)
  log(b,[-.40,2.30,.14],[.40,2.30,.14],.045,.045,7); log(b,[-.42,.62,-.24],[.42,.62,-.24],.035,.035,6)
  return b.out()
def pumpA():
  """压杆：原点在转轴，长轴 x"""
  b=B(); beam(b,[-1.62,0,0],[1.62,0,0],.085,.11,k=2); 
  for s_ in(-1,1): log(b,[s_*1.52,.02,-.26],[s_*1.52,.02,.26],.034,.034,7); ring(b,[s_*1.30,0,0],.07,.014,sw_=9)
  log(b,[0,-.42,0],[0,.02,0],.022,.022,6); return b.out()
def pumpL():
  """卡在高处的铁皮盖：红圆靶心，一看就知道往哪踢。原点在盖子中心，正面 +z"""
  b=B(); lathe(b,[(.50,-.07),(.52,0),(.46,.07),(.42,.09),(0,.095)],18,14); P=b.p.pop(); Nn=b.n.pop(); b.p.append(np.stack([P[:,0],-P[:,2],P[:,1]],1)); b.n.append(np.stack([Nn[:,0],-Nn[:,2],Nn[:,1]],1))
  disc(b,[0,0,.098],.40,12,(0,0,1),20,dome=.012,ao=.62); disc(b,[0,0,.114],.29,0,(0,0,1),20,dome=.010,ao=.50); disc(b,[0,0,.128],.185,12,(0,0,1),18,dome=.008,ao=.66); disc(b,[0,0,.140],.085,0,(0,0,1),14,dome=.006,ao=.52); disc(b,[0,0,-.07],.50,9,(0,0,-1),18); return b.out()
def pad(seed,R=.86):
  """能站人的大浮叶：边缘翘起一圈，叶脉、缺口在贴图里"""
  r=rr_(seed); b=B(); u0,v0,u1,v1=LILY; uc,vc=(u0+u1)/2,(v0+v1)/2; m=26; rings=[0,.35,.7,.93,1.0]; hh=[.030,.026,.027,.030,.050]; P=[];U=[];Cc=[]; I=[]
  for k,(q,h) in enumerate(zip(rings,hh)):
    for j in range(m): a=j*6.28318/m; w=1+.025*np.sin(a*5+seed); P.append([np.cos(a)*R*q*w,h+.008*np.sin(a*7+seed)*q+(.013*np.sin(a*4+seed*1.7) if q==1 else 0),np.sin(a)*R*q*w]); e=.455*min(q,.965); U.append([uc+np.cos(a)*(u1-u0)*e,vc+np.sin(a)*(v1-v0)*e]); Cc.append([(.80+.2*q if q<1 else 1.)*(1.,.80,.90)[int(seed)%3],0,.5,0])
  for k in range(len(rings)-1):
    for j in range(m): a,c=k*m+j,k*m+(j+1)%m; I+=[[a,a+m,c],[c,a+m,c+m]]
  P=np.array(P); b.add(P,nz(np.stack([-P[:,0]*.35,np.full(len(P),1.),-P[:,2]*.35],1)),U,Cc,I)
  u,v=sw(5); O=[];I2=[]
  for h,q in((.049,1.0),(.030,.985),(.012,.80)):
    for j in range(m): a=j*6.28318/m; w=1+.025*np.sin(a*5+seed); O.append([np.cos(a)*R*q*w,h+(.013*np.sin(a*4+seed*1.7) if q>.98 else 0),np.sin(a)*R*q*w])
  for k in range(2):
    for j in range(m): a,c=k*m+j,k*m+(j+1)%m; I2+=[[a,c,a+m],[c,c+m,a+m]]
  O=np.array(O); b.add(O,nz(O*[1,0,1]+[0,-.15,0]),np.tile([u,v],(len(O),1)),[.8,0,.5,0],I2)
  if seed%3==1:  # 有的叶子边上开一朵花
    u0,v0,u1,v1=LOT; c=np.array([-.52,.10,.48]); 
    for k in range(3): a=k*1.05; n=[np.cos(a)*.5,.9,np.sin(a)*.5]; card(b,c+[0,.05*k,0],n,[0,1,.01],.34-.05*k,.34-.05*k,LOT,[0,1,0],[1,0,.6,.75],.05)
  return b.out()
def hook():
  """止回扣的木桩；铁钩 hookA 单独转"""
  b=B(); log(b,[0,-.6,0],[0,.92,0],.09,.08,9); ring(b,[0,.80,0],.095,.018,sw_=9); ring(b,[0,.62,0],.10,.018,sw_=9); lathe(b,[(.085,.92),(.0,1.0)],9,0); return b.out()
def hookA(): b=B(); beam(b,[-.06,0,0],[.46,0,0],.05,.07,cell=None,k=1); box(b,[.44,-.06,0],[.06,.16,.07],9); disc(b,[0,.04,0],.075,10,m=10); return b.out()
def plankL():
  b=B(); r=rr_(8); beam(b,[0,0,-.62],[.02,0,.62],.56,.085,k=2,ao=.95)
  for z in(-.48,.48): box(b,[.14,.05,z],[.04,.02,.04],9); box(b,[-.16,.05,z],[.04,.02,.04],9)
  return b.out()
def boat3(lan=True):
  """小木船：船壳放样（十个横截面），船头朝 -z；四个座位对应 ch3_boat.ts 的 SEAT_AT；船头一盏灯"""
  b=B(); L=4.3; n=13; m=11; Z=np.linspace(-L/2,L/2,n); u0,v0,u1,v1=WOOD; P=[];Nn=[];U=[];C_=[]; I=[]
  def sec(z):
    t=z/(L/2); w=.98*(1-max(0,-t)**2.6*.98)*(1-max(0,t)**3*.34); h=.50+.34*max(0,-t)**2.2+.10*max(0,t)**2; k=-.30+.20*max(0,-t)**3; return w,h,k
  for i,z in enumerate(Z):
    w,h,k=sec(z)
    for j in range(m): a=(j/(m-1)-.5)*np.pi; s=np.sin(a); y=k+(h-k)*(1-np.cos(a)**.62); P.append([w*np.sign(s)*abs(s)**.62,y,z+(-.16*max(0,-z/(L/2))**2*(y+.3))]); U.append([u0+.01+(u1-u0-.02)*((j*.37)%1),v0+(v1-v0)*(i/(n-1))]); C_.append([.70+.3*(1-np.cos(a)),0,.5,0])
  P=np.array(P); G=P.reshape(n,m,3); 
  tz=np.gradient(G,axis=0); tx=np.gradient(G,axis=1); N_=nz(np.cross(tz,tx).reshape(-1,3)); N_*=np.sign((N_*(P-[0,.35,0]*np.ones(3))).sum(1,keepdims=True)+1e-9)
  for i in range(n-1):
    for j in range(m-1): a=i*m+j; I+=[[a,a+1,a+m],[a+1,a+m+1,a+m]]
  b.add(P,N_,U,C_,I); b.add(P*[.95,1,.97]+[0,.03,0],-N_,U,[[q[0]*.72,0,.5,0] for q in C_],[i[::-1] for i in I])
  for s_ in(0,m-1):                                                          # 船帮压条
    E=G[:,s_]+[0,.02,0]; u,v=sw(14); tube(b,E,np.full(n,.045),6,(u,v,u,v))
  E=G[-1]; cc=np.array([0,.12,G[-1][0][2]]); Q=np.concatenate([[cc],E]); uvq=np.stack([u0+(u1-u0)*(.5+(Q[:,1]-.1)*.55),v0+(v1-v0)*(.5+Q[:,0]*.42)],1)   # 船尾板：和船身一样的木纹
  for s_ in(1,-1): b.add(Q+[0,0,.012*s_],[0,0,s_],uvq,[.92 if s_>0 else .7,0,.5,0],[[0,1+j,2+j] if s_>0 else [0,2+j,1+j] for j in range(m-1)]+([[0,m,1]] if s_>0 else [[0,1,m]]))
  u,v=sw(9); 
  for q in range(2): tube(b,G[:,[2,m-3][q]]+[.012*(1 if q else -1),.02,0],np.full(n,.022),5,(u,v,u,v))
  for z in np.linspace(-.8,1.55,5): w,h,k=sec(z); beam(b,[-w*.5,k+.12,z],[w*.5,k+.12,z],.07,.05,k=1,ao=.7)
  for q,z in enumerate(np.linspace(-1.2,1.98,11)):                         # 舱底板：高出外面的水面，一直铺到船壳（不然舱里会看见湖水）
    w,h,k=sec(z); f=min(1.,max(0.,(-.045-k)/(h-k))); x=w*np.sin(np.arccos(max(0.,(1-f))**(1/.62)))**.62-.012; beam(b,[-x,-.045,z],[x,-.045,z],.318,.04,k=q%4,ao=.82)
  for z,w in((-1.25,.70),(1.02,.90)): beam(b,[-w,.17,z],[w,.17,z],.42,.06,k=2)
  for x in(-.62,.62): beam(b,[x-.27,.17,0],[x+.27,.17,0],.44,.06,k=0)
  for s_ in(-1,1): ring(b,[s_*.99,.52,.62],.05,.014,sw_=9)
  if lan: log(b,[0,.55,-1.98],[0,1.55,-2.10],.04,.034,7); log(b,[0,1.48,-2.09],[0,1.52,-2.42],.024,.02,5); lantern(b,[0,1.27,-2.40],1.05)
  return b.out()
def oar3():
  """船桨：原点在桨架，+x 是桨叶那头（伸到水里），-x 是把手"""
  b=B(); log(b,[-.62,.10,0],[1.05,-.40,0],.026,.022,7); beam(b,[.95,-.37,0],[1.55,-.55,0],.17,.028,k=3); log(b,[-.62,.10,0],[-.42,.04,0],.032,.032,7,cap=9); ring(b,[0,-.085,0],.05,.012,sw_=9); return b.out()
def table3():
  """小船模型实验桌：木桌、铜水盆"""
  b=B(); r=rr_(9)
  for k in range(4): z=(k-1.5)*.27; beam(b,[-.92,.74,z],[.92,.74+r.normal(0,.004),z],.262,.06,k=k)
  for x in(-.78,.78):
    for z in(-.42,.42): log(b,[x*1.03,-.08,z*1.05],[x,.71,z],.06,.052,7)
    log(b,[x,.24,-.42],[x,.24,.42],.034,.034,6)
  log(b,[-.78,.24,0],[.78,.24,0],.034,.034,6); lathe(b,[(.40,.77),(.52,.80),(.60,.95),(.63,.97),(.60,.99),(.54,.94)],20,6); disc(b,[0,.925,0],.56,5,m=20,ao=.75); return b.out()
def bench3():
  """灯光实验台（原点在台子中间，长 5）：左头一盏小灯，沿台面三道刻度"""
  b=B(); r=rr_(10)
  for k in range(3): z=(k-1)*.29; beam(b,[-2.5,.74,z],[2.5,.74,z],.28,.06,k=k)
  for x in(-2.2,0,2.2):
    for z in(-.34,.34): log(b,[x,-.08,z*1.1],[x,.71,z],.06,.052,7)
    log(b,[x,.24,-.34],[x,.24,.34],.034,.034,6)
  lathe(b,[(.13,.77),(.14,.80),(.05,.83),(.045,.93),(.10,.95),(.02,.96)],12,6,o=(-2.0,0,0)); 
  for x in(-1.1,.3,1.7): box(b,[x,.775,.34],[.05,.012,.14],0)
  return b.out()
def board3():
  """画着星星的木牌（发亮的星另外画）：原点在牌底，牌面朝 -x"""
  b=B(); beam(b,[0,0,0],[0,.56,0],.52,.045,k=1,roll=np.pi/2); log(b,[0,.02,-.22],[0,.02,.22],.03,.03,6); return b.out()
def lamp3():
  """点灯人的石灯台：八角石座、石柱、朝 +z 的红靶开关、铁灯笼罩（灯泡、反光碗、光束由程序放）"""
  b=B(); course(b,.68,-.15,.13,9,seed=12,bev=.022); course(b,.57,.13,.34,8,seed=14,bev=.020); course(b,.455,.34,.50,7,seed=15,R1=.42); disc(b,[0,.49,0],.38,11,m=18,ao=.8)
  for j in range(5): course(b,.335-.010*j,.50+.212*j,.50+.212*(j+1),5 if j%2 else 6,seed=40+j,R1=.325-.010*j)
  course(b,.345,1.56,1.66,7,seed=17,R1=.40); course(b,.45,1.66,1.80,8,seed=18,bev=.020,R1=.445);disc(b,[0,1.804,0],.432,11,m=24)   # 顶面垫一整片：石块之间的细缝原来漏出底下的黑，远看是一圈虚点
 
  for h in(.72,1.36): ring(b,[0,h,0],.318-.05*(h-.5),.014,sw_=9)
  lathe(b,[(.34,-.05),(.36,0),(.30,.045),(0,.06)],18,0); P=b.p.pop(); Nn=b.n.pop(); q=lambda V:np.stack([V[:,0],-V[:,2],V[:,1]],1); b.p.append(q(P)+[0,2.10,.30]); b.n.append(q(Nn)); disc(b,[0,2.10,.246],.355,17,(0,0,-1),20,ao=.5); disc(b,[0,2.10,.238],.345,17,(0,0,-1),28,ao=.95); [box(b,[x,2.10,.237],[.011,2*np.sqrt(.340**2-x*x),.004],9,ao=.35) for x in(-.21,-.07,.07,.21)]; ring(b,[0,0,0],.352,.022,m=28,sw_=9); P=b.p.pop(); b.p.append(q(P)+[0,2.10,.250]); Nn=b.n.pop(); b.n.append(q(Nn)); [beam(b,[-.25,y,.222],[.25,y,.222],.062,.028,k=1,ao=1.1) for y in(1.96,2.24)]   # 靶子背面是木板
  disc(b,[0,2.10,.352],.21,1,(0,0,1),16,dome=.012); disc(b,[0,2.10,.367],.10,0,(0,0,1),14,dome=.01)
  beam(b,[0,1.80,.16],[0,2.32,.16],.10,.09,k=1); beam(b,[0,1.80,-.02],[0,2.34,-.02],.12,.12,k=2)
  lathe(b,[(.0,2.30),(.34,2.31),(.36,2.36),(.30,2.39)],10,9)
  for k in range(4): a=k*1.5708+.785; log(b,[np.cos(a)*.33,2.35,np.sin(a)*.33],[np.cos(a)*.30,3.0,np.sin(a)*.30],.016,.016,5,cap=9)
  lathe(b,[(.44,2.98),(.40,3.05),(.17,3.22),(.05,3.36)],10,5,ao=1.05); lathe(b,[(.05,3.36),(.05,3.42),(.09,3.46),(0,3.52)],10,10); ring(b,[0,2.99,0],.43,.024,sw_=10); [tube(b,np.array([[np.cos(a)*.435,2.99,np.sin(a)*.435],[np.cos(a)*.40,3.06,np.sin(a)*.40],[np.cos(a)*.17,3.23,np.sin(a)*.17],[np.cos(a)*.05,3.37,np.sin(a)*.05]]),np.array([.016,.016,.013,.010]),5,(*sw(10),*sw(10))) for a in np.arange(10)*.62832]; return b.out()
def stone3():
  """点灯人的笔记石：一块立石，刻着一盏小灯"""
  g=rock(41,3,sc=(.92,1.12,.42),cuts=13,hard=.97); g=dict(g); g['p']=np.array(g['p'],float); g['p'][:,[0,2]]*=1+np.clip(.62-g['p'][:,1:2],0,.75)*np.array([[.85,1.5]]); g['p'][:,1]-=np.clip(.30-g['p'][:,1],0,1)*.55; b=B(); b.add(g['p']*[.80,.80,.80]+[0,.02,0],g['n'],np.tile(sw(11),(len(g['p']),1)),np.stack([g['c'][:,0],g['c'][:,0]*0,g['c'][:,0]*0+.5,g['c'][:,0]*0],1),g['i'])
  yy=b.p[-1][:,1]; C_=np.array(b.c[-1]); C_[:,0]=C_[:,0]*np.clip(.45+.75*yy,.45,1.06); b.c[-1]=C_
  zf=lambda y,w=.12: float(np.max((g['p']*[.80,.80,.80]+[0,.02,0])[(abs(g['p'][:,0]*.8)<w)&(abs(g['p'][:,1]*.8+.02-y)<.12)][:,2]))+.012
  for k in range(7): a=k*.898; r_=.17; y=.78+np.sin(a)*r_; disc(b,[np.cos(a)*r_,y,zf(y)],.026,8,(0,0,1),10,glow=1.); b.c[-1]=np.array(b.c[-1],float); b.c[-1][1:,0]=.40          # 边上暗：像刻进去的槽里透出来的光
  q_=rr_(52)
  for k in range(0):                                                       # 一道道凿痕、底下几颗小石头
    x=q_.uniform(-.42,.42); y=q_.uniform(.18,1.45); 
    if abs(x)<.27 and .42<y<1.08: continue
    try: z=zf(y,.5) if abs(x)<.2 else float(np.max((g['p']*.80+[0,.02,0])[(abs(g['p'][:,0]*.8-x)<.13)&(abs(g['p'][:,1]*.8+.02-y)<.13)][:,2]))
    except ValueError: continue
    box(b,[x,y,z-.006],[q_.uniform(.010,.016),q_.uniform(.05,.12),.012],2,ao=.55)
  disc(b,[0,.78,zf(.78)],.086,8,(0,0,1),14,glow=1.); b.c[-1]=np.array(b.c[-1],float); b.c[-1][1:,0]=.40; box(b,[0,.48,zf(.48)],[.03,.20,.02],8); b.c[-1]=np.tile([1,0,1.,0],(len(b.c[-1]),1)); return b.out()
def glass():
  """对岸的旧温室：玻璃穹顶、铁骨架，里面一点绿光（第四章）"""
  b=B(); stones(b,5.2,-.5,.8,2,30,seed=22); lathe(b,[(5.30,-2.6),(5.16,-.42)],30,11,ao=.55); R=5.0; 
  for k in range(12):
    a=k*.5236; t=np.linspace(0,1.5,7); P=np.stack([np.cos(a)*R*np.cos(t),.8+R*.92*np.sin(t),np.sin(a)*R*np.cos(t)],1); u,v=sw(11); tube(b,P,np.full(7,.075),4,(u,v,u,v))
  for t in(0.,.42,.84,1.2): ring(b,[0,.8+R*.92*np.sin(t),0],R*np.cos(t),.06,m=24,sw_=11)
  lathe(b,[(.5,5.35),(.62,5.48),(.40,5.62),(.16,5.78),(.20,5.90),(.13,6.02),(.04,6.12),(.025,6.55),(0,6.6)],12,10)
  for k in range(12):                                                        # 几块还在的玻璃，透着光
    a0,a1=k*.5236+.03,(k+1)*.5236-.03
    for j,(t0,t1) in enumerate(((.03,.40),(.45,.82),(.87,1.18))):
      if k==9 and j==1: continue
      q=lambda a,t:[np.cos(a)*(R-.05)*np.cos(t),.8+(R-.05)*.92*np.sin(t),np.sin(a)*(R-.05)*np.cos(t)]; am=(a0+a1)/2; tm=(t0+t1)/2; P=np.array([q(a0,t0),q(a1,t0),q(a1,t1),q(a0,t1),q(am,tm)]); g_=(.62,.44,.26)[j]*(1.+.12*(((k*5+j)%3)-1)); b.add(P,nz(P-[0,1,0]),np.tile(sw(8),(5,1)),[[g_*.72,0,1.,0]]*2+[[g_*.42,0,1.,0]]*2+[[g_*1.15,0,1.,0]],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]])   # 玻璃：下面亮、上面暗，每一格中间亮四角暗
  return b.out()
def tower3():
  """灯塔（近看版）：大小不一的石砌底座、红白塔身（砖缝和剥落在着色器里画）、铁箍铆钉、爬梯、窗台、木门台阶、亮着的透视窗、矮洞、环廊托架、玻璃灯室。碰撞半径 3"""
  b=B(); r=rr_(33)
  for h0,h1,m_,R_,sd_ in((-.35,.16,17,3.05,31),(.16,.58,22,3.01,32),(.58,.94,27,2.95,33)): stones(b,R_,h0,h1,1,m_,(11,),seed=sd_)
  stones(b,3.03,.94,1.10,1,24,(11,),seed=34); disc(b,[0,1.06,0],2.9,11,m=32,ao=.8); r0,r1,H=2.62,1.62,14.6; rr=lambda h:r0+(r1-r0)*(h/H)**.85
  for a,c,s_ in[(1.0,3.2,1),(3.2,5.4,0),(5.4,7.6,1),(7.6,9.8,0),(9.8,12.0,1),(12.0,14.6,0)]: hs=np.linspace(a,c,4); lathe(b,[(rr(h),h) for h in hs],40,s_)
  for h in(1.10,3.2,5.4,7.6,9.8,12.0):
    ring(b,[0,h,0],rr(h)+.02,.050,m=36,sw_=14)
    for k in range(18): a=(k+.5)*6.2832/18; box(b,[(rr(h)+.075)*np.cos(a),h,(rr(h)+.075)*np.sin(a)],[.035,.05,.05],14,-a,ao=1.05)
  lathe(b,[(1.62,14.3),(1.80,14.5),(2.5,14.75),(2.55,15.0),(1.2,15.02)],32,1)
  for j in range(12):                                                        # 环廊下面的木托架
    a=j*6.2832/12+.1; d=np.array([np.cos(a),0,np.sin(a)]); beam(b,d*(rr(13.5)+.02)+[0,13.45,0],d*2.36+[0,14.62,0],.11,.13,k=j); beam(b,d*(rr(14.4)-.05)+[0,14.60,0],d*2.42+[0,14.66,0],.10,.10,k=j+1)
  for j in range(16): a=j*6.2832/16; box(b,[2.38*np.cos(a),15.45,2.38*np.sin(a)],[.06,.95,.06],9,-a)
  for h in(15.45,15.92): ring(b,[0,h,0],2.38,.035,m=32,sw_=9)
  lathe(b,[(1.25,15.0),(1.25,15.55)],14,0); lathe(b,[(1.18,15.55),(1.18,17.6)],14,15); 
  for j in range(8): a=j*.7854; box(b,[1.22*np.cos(a),16.55,1.22*np.sin(a)],[.09,2.1,.09],9,-a)
  lathe(b,[(1.75,17.55),(1.65,17.78),(.85,18.95),(.14,19.5),(.14,20.0),(.28,20.18),(0,20.45)],18,0); log(b,[0,20.3,0],[0,21.3,0],.070,.050,6,cap=9)
  for h,a in((4.4,2.0),(8.0,1.1),(11.4,2.3),(6.4,-1.2),(10.2,-.5)):          # 小窗：石头窗框、过梁、窗台
    q=rr(h); f=lambda dr,dy,ds: [q*np.cos(a)+dr*np.cos(a)-ds*np.sin(a),h+dy,q*np.sin(a)+dr*np.sin(a)+ds*np.cos(a)]
    box(b,f(.02,0,0),[.16,.86,.50],9,-a,ao=.7)
    for s_ in(-1,1):
      for j in range(3): box(b,f(.05,-.30+j*.30,s_*.33),[.22,.27,.17+.03*((j+(s_>0))%2)],11,-a,ao=r.uniform(.8,1.))
    for j in(-1,0,1): box(b,f(.06,.53+(.03 if j==0 else 0),j*.27),[.24,.22,.25],11,-a,ao=r.uniform(.8,1.))
    box(b,f(.10,-.50,0),[.36,.11,.92],11,-a); box(b,f(.12,0,0),[.03,.82,.04],14,-a); box(b,f(.12,.02,0),[.03,.04,.46],14,-a)
  a=-2.55; d=np.array([np.cos(a),0,np.sin(a)]); s_=np.array([-d[2],0,d[0]]); hs=np.arange(.95,14.0,.42)    # 外墙铁爬梯
  for w in(-1,1):
    for h0,h1 in zip(hs[:-1:4],list(hs[4::4])+[hs[-1]]): log(b,d*(rr(h0)+.17)+s_*w*.22+[0,h0,0],d*(rr(h1)+.17)+s_*w*.22+[0,h1,0],.024,.024,5,cap=9); log(b,d*(rr(h0)-.02)+s_*w*.22+[0,h0,0],d*(rr(h0)+.17)+s_*w*.22+[0,h0,0],.02,.02,4,cap=9)
  for h in hs: log(b,d*(rr(h)+.17)-s_*.22+[0,h,0],d*(rr(h)+.17)+s_*.22+[0,h,0],.017,.017,4,cap=9)
  # 正面（+z）：透视窗（甲寻看图）、左下矮洞（甲溯钻）、右边木门
  z0=2.96; box(b,[0,1.35,z0-.16],[1.62,1.36,.46],4); box(b,[0,1.35,z0+.075],[1.30,1.04,.06],9); 
  for i in(-1,0,1): box(b,[i*.40,1.35,z0+.10],[.35,.92,.05],8); b.c[-6:]=[np.tile([.72,0,1.,0],(4,1)) for _ in range(6)]
  for y in(1.05,1.65): box(b,[0,y,z0+.135],[1.24,.035,.03],9)
  box(b,[0,.62,z0+.12],[1.7,.10,.34],14)
  for i in range(7): x=(i-3)*.27; beam(b,[x,2.555,z0-.80],[x,2.06,z0+.42],.255,.05,k=i%4,ao=.86+.03*(i%3))                                  # 窗上一片木披檐，下面两个木撑
  box(b,[0,1.44,z0-.50],[1.60,1.62,.62],4)                                                                                            # 披檐一直伸进塔墙，底下垫实，不再露一条缝
  for i in range(9): x=(i-4)*.205; q=rr(2.56)+.015; box(b,[x,2.555-.02*abs(i-4)/4,float(np.sqrt(q*q-x*x))],[.215,.10,.075],4,float(np.arctan2(x,np.sqrt(q*q-x*x))),ao=.80+.05*(i%2))   # 披檐靠墙那头压一圈小石条，顺着圆塔弯，不比披檐宽
  for s_ in(-1,1):
    for j,(w_,d_) in enumerate(((.34,.44),(.30,.34),(.26,.24))): box(b,[s_*.62,.50-j*.17,z0-.02+d_/2-.06],[w_,.165,d_],11,ao=.95-.08*j)                    # 窗台下两叠石头牛腿，一级级收进墙里
    for j in range(8):                                                       # 小屋和圆塔接缝：一块长一块短的角石咬进塔身
      y=.74+j*.232; zc=float(np.sqrt((rr(y)+.02)**2-.80**2)); L_=(.34,.22)[j%2]; box(b,[s_*.80,y,zc+L_/2-.10],[.15,.215,L_],(11,4)[j%2],ao=r.uniform(.80,1.02))
    beam(b,[s_*.86,2.02,z0-.05],[s_*.86,2.10,z0+.34],.08,.10,k=2)
  t=np.linspace(0,np.pi,9); c=np.array([-1.6,.0,2.52])*1.052+[0,.10,0]; n=nz(np.array([-1.6,0,2.52])); s=np.array([n[2],0,-n[0]]); A=[c+n*.06+s*np.cos(q)*.42+np.array([0,1,0])*np.sin(q)*.56 for q in t]; A2=[c+n*.062+s*np.cos(q)*.29+np.array([0,1,0])*(np.sin(q)*.40+.015) for q in t]; b.add(A+A2,n,np.tile(sw(11),(18,1)),[[.36,0,.5,0]]*9+[[.05,0,.5,0]]*9,[x for j in range(8) for x in([j,j+1,j+9],[j+1,j+10,j+9])]); b.add([c+n*.063+[0,.10,0]]+A2,n,np.tile(sw(9),(10,1)),[[.30,0,.5,0]]+[[.05,0,.5,0]]*9,[[0,1+j,2+j] for j in range(8)]+[[0,9,1]]); disc(b,c+n*.075+[0,.150,0],.060,8,n,14,ao=.34,glow=1.); b.c[-1]=np.array(b.c[-1],float); b.c[-1][1:,0]=.02
  for q0,q1 in zip(t[:-1],t[1:]): m_=(q0+q1)/2; p=c+n*.06+s*np.cos(m_)*.54+np.array([0,1,0])*np.sin(m_)*.68; vouss(b,c+n*.02,n,s,q0,q1,.24 if abs(m_-np.pi/2)<.2 else .19,.23 if abs(m_-np.pi/2)<.2 else .17)
  for k in(-1,1): box(b,c+n*.02+s*k*.55+[0,-.05,0],[.24,.20,.34],15,np.arctan2(-s[2],s[0]),ao=.48)                                    # 拱脚两块垫石
  box(b,c+n*.10+[0,-.13,0],[1.30,.10,.40],15,np.arctan2(-s[2],s[0]),ao=.46)                                                       # 门槛石
  a=.98; q=3.17; d=np.array([np.cos(a),0,np.sin(a)]); sd_=np.array([-d[2],0,d[0]])
  for k in range(5): p=d*(q-.02)+sd_*(k-2)*.250; beam(b,p+[0,-.04,0],p+[0,2.08,0],.244,.09,k=(1,2,1,3,1)[k],roll=0,ao=.60-.06*(k%2))
  beam(b,d*(q-.10)-sd_*.64+np.array([0,1.02,0]),d*(q-.10)+sd_*.64+np.array([0,1.02,0]),.05,2.1,k=0,ao=.12)                              # 门板后面垫一层黑：门缝是暗的，不透光
  for h in(.45,1.45): beam(b,d*(q+.05)-sd_*.55+[0,h,0],d*(q+.05)+sd_*.55+[0,h,0],.05,.11,k=1)
  for k in(-1,1):                                                             # 石头门垛一块压一块，从塔身里砌出来；上面一整块石过梁
    for j in range(6): wj=(.34,.26)[j%2]; box(b,d*(q-.12)+sd_*k*(.80+wj*.5)+np.array([0,.02+j*.375,0]),[.52,.365,wj],(11,4,11)[j%3],-a,ao=(.86,.72,.80,.92,.70,.84)[j])
  box(b,d*(q-.10)+np.array([0,2.42,0]),[.56,.27,2.30],11,-a,ao=.86)
  disc(b,d*(q+.10)+sd_*.38+np.array([0,1.0,0]),.05,10,d,10); box(b,d*(q+.36)+[0,.02,0],[.56,.18,1.62],11,-a,ao=.95); box(b,d*(q+.16)+[0,.13,0],[.40,.20,1.40],11,-a)   # 门前两级石阶
  for k in(-1,1): beam(b,d*(q+.02)+sd_*k*.70+np.array([0,-.1,0]),d*(q+.02)+sd_*k*.70+np.array([0,2.12,0]),.15,.20,k=1)          # 门框 + 门楣 + 门灯
  beam(b,d*(q+.04)-sd_*.86+np.array([0,2.16,0]),d*(q+.04)+sd_*.86+np.array([0,2.16,0]),.18,.24,k=2)
  g=d*(q+.02)-sd_*.98; log(b,g+[0,2.02,0],g+d*.40+[0,2.12,0],.03,.026,5); lantern(b,g+d*.36+[0,1.80,0],1.35)
  g=np.array([-2.36,0,2.22]); n_=nz(g); s_=np.array([n_[2],0,-n_[0]]); e_=g+n_*.34-s_*.46; box(b,g*.99+[0,1.42,0],[.13,.44,.07],9,np.arctan2(n_[0],n_[2])); log(b,g*.98+[0,1.54,0],e_+[0,1.60,0],.030,.024,6,cap=9); log(b,g*.98+[0,1.30,0],g+n_*.20-s_*.27+[0,1.56,0],.020,.018,5,cap=9); lantern(b,e_+[0,1.25,0],1.05)   # 矮洞上的灯
  return b.out()
def towerL():
  """灯塔上层五扇窗的灯光（灯塔点亮以后才显示），位置和 tower3 的窗一样"""
  b=B(); rr=lambda h:2.62+(1.62-2.62)*(h/14.6)**.85
  for h,a in((4.4,2.0),(8.0,1.1),(11.4,2.3),(6.4,-1.2),(10.2,-.5)): q=rr(h); box(b,[(q+.10)*np.cos(a),h,(q+.10)*np.sin(a)],[.165,.80,.44],8,-a,ao=.55); b.c[-6:]=[np.tile([.66,0,1.,0],(4,1)) for _ in range(6)]
  return b.out()
def clasp():
  """松开的连接扣：两块铁片、一只张开的铁环、一根掉出来的红插销（原点在板面）"""
  b=B(); 
  for s_ in(-1,1): box(b,[s_*.17,.015,0],[.17,.03,.20],9); box(b,[s_*.22,.035,.06],[.03,.02,.03],10); box(b,[s_*.22,.035,-.06],[.03,.02,.03],10)
  ring(b,[-.10,.075,0],.062,.017,sw_=10); ring(b,[.12,.055,.02],.058,.017,sw_=10); log(b,[.02,.03,.20],[.17,.045,.13],.017,.017,7,cap=0); ring(b,[.02,.035,.205],.030,.009,sw_=0); return b.out()
def kit3():
  """空玻璃瓶 + 捕虫网"""
  b=B(); o=(-.26,0,0); lathe(b,[(.0,.0),(.15,.01),(.17,.06),(.17,.26),(.12,.33),(.12,.38),(.135,.39)],14,15,o=o); lathe(b,[(.125,.37),(.125,.42),(0,.43)],12,6,o=o); ring(b,[-.26,.30,0],.155,.012); 
  log(b,[.05,.03,-.75],[.34,.12,.30],.022,.02,6); ring(b,[.40,.16,.52],.24,.016,m=18)
  # 网兜：一根根细线编的，软塌塌歪向一边，看得穿；原来是一整块白布，像顶小帐篷（12-27 夜）
  f=lambda a,k: np.array([.40+np.cos(a)*.235*(1-k**1.7)+.10*k*k,.165+.30*np.sin(k*1.62)*(1-.10*np.cos(a-.8)*k),.52+np.sin(a)*.235*(1-k**1.7)-.07*k*k+.012*np.sin(a*3+k*5)*k*(1-k)*4]); u,v=sw(1); C_=(u,v,u,v)
  for j in range(12):
    for d in(1,-1): tube(b,np.array([f(j*.5236+d*k*1.15,k) for k in np.linspace(0,.985,8)]),np.full(8,.0042),3,C_,ao=np.linspace(.80,1.05,8))
  for k in(.985,): tube(b,np.array([f(t,k) for t in np.linspace(0,6.2832,7)]),np.full(7,.010),4,C_)
  return b.out()
def lan3():
  """手提灯：原点在提手"""
  b=B(); ring(b,[0,-.06,0],.062,.008,sw_=9); b.p[-1]=np.stack([b.p[-1][:,0],b.p[-1][:,2]-.06,b.p[-1][:,1]*0+(b.p[-1][:,1]+.06)],1); lantern(b,[0,-.27,0],.95); return b.out()
def lanH():
  """孩子手里提的小灯：原点在提把正中（木提把沿 x），整盏灯高约 37 厘米，灯身只有 22 厘米"""
  b=B(); log(b,[-.045,0,0],[.045,0,0],.0125,.0125,8,cap=12)
  a=np.linspace(0,np.pi,11); W=np.stack([-np.cos(a)*.060,-.165+np.sin(a)**.8*.165,a*0],1); W[0],W[-1]=[-.060,-.175,0],[.060,-.175,0]; u,v=sw(9); tube(b,W,np.full(11,.0045),5,(u,v,u,v))
  for s_ in(-1,1): ring(b,[s_*.060,-.178,0],.010,.0035,sw_=9)
  lantern(b,[0,-.285,0],.50); return b.out()
def ropeGate(L,n,flags=True):
  """拦路绳：木桩 + 垂下来的麻绳 + 小布条；沿 x，原点在正中"""
  r=rr_(17); b=B(); X=np.linspace(-L/2,L/2,n+1)
  for x in X: log(b,[x+r.normal(0,.03),-.3,0],[x+r.normal(0,.04),.86+r.normal(0,.04),r.normal(0,.03)],.06,.048,7); ring(b,[x,.72,0],.06,.016)
  for k in range(n):
    a,c=X[k],X[k+1]; rope(b,[a,.72,0],[c,.72,0],.20,.022)
    if flags:
      for j in range(1,5):
        t=j/5; x=a+(c-a)*t; y=.72-.20*4*t*(1-t); u,v=sw([0,1,10,1,18][(j+k)%5]); b.add([[x-.075,y,0],[x+.075,y,0],[x+.01,y-.21,.03]],[0,.4,.9],np.tile([u,v],(3,1)),[1,.06,.5,0],[[0,1,2],[0,2,1]])
  return b.out()
def slamp():
  """小路灯：矮矮的石灯笼，四面开窗（灯芯由程序放在 y=.80）"""
  b=B(); r=rr_(33); stones(b,.36,-.15,.10,1,8,(11,),seed=31); disc(b,[0,.10,0],.33,11,m=12,ao=.85)
  lathe(b,[(.20,.10),(.15,.18),(.115,.30),(.115,.50),(.19,.58),(.27,.62),(.27,.67),(0,.675)],8,11,ao=.95)
  for k in range(4): a=k*1.5708+.785; beam(b,[np.cos(a)*.21,.66,np.sin(a)*.21],[np.cos(a)*.21,.97,np.sin(a)*.21],.055,.055,k=3,ao=.9)
  lathe(b,[(0,.955),(.24,.96),(.37,.955),(.385,.99),(.25,1.08),(.10,1.16),(.055,1.19),(.075,1.24),(.05,1.30),(0,1.32)],8,11)
  for k in range(4):                                                         # 窗格：每面两根细木条
    a=k*1.5708; c,s=np.cos(a),np.sin(a); u=np.array([-s,0,c]); q=np.array([c*.150,0,s*.150])
    log(b,list(q-u*.14+[0,.81,0]),list(q+u*.14+[0,.81,0]),.011,.011,5,cap=9); log(b,list(q+[0,.67,0]),list(q+[0,.95,0]),.011,.011,5,cap=9)
  for k in range(8): a=k*.7854; c,s=np.cos(a),np.sin(a); u,v=sw(11); tube(b,np.array([[c*.383,.988,s*.383],[c*.25,1.084,s*.25],[c*.10,1.166,s*.10]]),np.array([.019,.016,.012]),5,(u,v,u,v))      # 顶盖的八条石脊
  for k in range(7): a=k*2.1+.2; q=r.uniform(.17,.30); box(b,[np.cos(a)*q,1.247-.667*q+.002,np.sin(a)*q],[r.uniform(.05,.09),.016,r.uniform(.04,.07)],[2,11][k%2],a,ao=.75)   # 石片剥落的痕迹
  for k in range(9):                                                         # 青苔：底座和顶盖上一块一块的
    a=k*2.4+r.uniform(0,.5); top=k%3==0; R=.27 if top else .33; y=1.045 if top else .112; disc(b,[np.cos(a)*R*(.8 if top else .86),y,np.sin(a)*R*(.8 if top else .86)],r.uniform(.05,.10),[3,5][k%2],nz(np.array([np.cos(a)*.55,1.,np.sin(a)*.55])) if top else (0,1,0),7,ao=.9,dome=.018)
  for k in range(5): a=k*1.3+.4; box(b,[np.cos(a)*.41,.0,np.sin(a)*.41],[.10,.07,.09],[4,5,11][k%3],a,ao=.8)
  return b.out()
def flag3():
  """甲寻插的小旗：木杆、三角旗、一颗星星，脚下几块石头"""
  b=B(); r=rr_(35); log(b,[0,-.3,0],[.03,1.95,0],.036,.026,7,cap=9)
  for k in range(9): a=k*.70; q=.15 if k%3 else .10; box(b,[np.cos(a)*q,(-.01,.07,.0)[k%3],np.sin(a)*q],[.17,.15,.14],11,a+r.normal(0,.3),ao=r.uniform(.7,1.))
  n=7; X=np.linspace(0,.86,n); w=np.sin(X*6.5)*.055; u,v=sw(0); P=[]; 
  for q in range(n): h=.27*(1-X[q]/.90); P+=[[.03+X[q],1.60+h,w[q]],[.03+X[q],1.60-h,w[q]]]
  I=[]; 
  for q in range(n-1): a=q*2; I+=[[a,a+1,a+2],[a+1,a+3,a+2]]
  for s_ in(1,-1): b.add(np.array(P)+[0,0,.004*s_],[0,.35,s_],np.tile([u,v],(2*n,1)),[1,.05,.5,0],[i if s_>0 else i[::-1] for i in I])
  for s_ in(1,-1):                                                         # 星星
    c=[.27,1.60,np.sin(.24*6.5)*.055+.012*s_]; A=np.arange(10)*.62832+1.5708; R_=np.where(np.arange(10)%2,.055,.13); u2,v2=sw(8); b.add(np.concatenate([[c],np.stack([c[0]+np.cos(A)*R_,c[1]+np.sin(A)*R_,np.full(10,c[2])],1)]),[0,.2,s_],np.tile([u2,v2],(11,1)),[1,0,.62,0],[[0,1+k,1+(k+1)%10] if s_>0 else [0,1+(k+1)%10,1+k] for k in range(10)])
  for y in(1.34,1.86): ring(b,[.02,y,0],.04,.010)
  return b.out()
def wreck3():
  """湖底沉船：歪着沉下去的旧船，船头和半截桅杆露出水面。原点在水面高度"""
  g=boat3(False); b=B(); k=2.15; r=rr_(37)
  def rot(V): 
    a,c=.40,.21; ca,sa,cc,sc=np.cos(a),np.sin(a),np.cos(c),np.sin(c); x,y,z=V[:,0],V[:,1],V[:,2]; x,y=x*ca-y*sa,x*sa+y*ca; y,z=y*cc-z*sc,y*sc+z*cc; return np.stack([x,y,z],1)
  P=rot(g['p']*k)+[0,-1.42,0]; dk=.62+.36*np.clip((P[:,1]+.9)/1.6,0,1); C=g['c'].copy(); C[:,0]*=dk; C[:,2]=np.minimum(C[:,2],.5); b.add(P,rot(g['n']),g['u'],C,g['i'])
  T=lambda p: list((rot(np.array([p],float))+[0,-1.42,0])[0])
  O_=g['p'][:143]; ON=g['n'][:143]                                            # 船壳外面的点和朝向（boat3 先加的就是外壳）
  def spot(x,y,z): q=int(np.argmin(((O_-[x,y,z])**2).sum(1))); return P[q],rot(ON[q:q+1])[0]
  for x,y,z,R_ in((1,.44,-1.15,.32),(1,.34,.45,.40),(1,.20,1.45,.28),(-1,.46,-1.1,.36),(-1,.38,.35,.40),(-1,.24,1.4,.30)):   # 破洞 + 翘起来的断板
    c,n_=spot(x,y,z); s1=nz(np.cross(n_,[0,1,0])); t1=np.cross(s1,n_); m=9; a=np.arange(m)*6.2832/m; rr=R_*r.uniform(.68,1.1,m); pts=c+n_*.035+(np.cos(a)*rr*1.45)[:,None]*s1+(np.sin(a)*rr*.8)[:,None]*t1; u,v=sw(9)
    b.add(np.concatenate([[c+n_*.035],pts]),n_,np.tile([u,v],(m+1,1)),[.35,0,.3,0],[[0,1+j,1+(j+1)%m] for j in range(m)]); b.add(np.concatenate([[c+n_*.037],pts]),n_,np.tile([u,v],(m+1,1)),[.35,0,.3,0],[[0,1+(j+1)%m,1+j] for j in range(m)])
    for j in range(4): d=s1*(1 if j%2 else -1); o=c+t1*(j-1.5)*R_*.42+n_*.05; beam(b,list(o+d*R_*1.75),list(o+d*R_*r.uniform(.35,.8)+n_*r.uniform(.05,.22)+t1*r.uniform(-.06,.06)),.12,.035,k=j%4,ao=.62)
  for k in range(16):                                                         # 青苔和挂着的水草
    x=1 if k%2 else -1; z=-1.9+k*.25; c,n_=spot(x,r.uniform(.05,.45),z); 
    if k%4<2: disc(b,list(c+n_*.02),r.uniform(.14,.30),[5,3][k%2],n_,8,ao=.7,dome=.03)
    c,n_=spot(x,.55,z); L_=r.uniform(.5,1.1); Q=np.array([c+n_*(.06+.05*np.sin(q*2.))+[r.normal(0,.03),-L_*q/4,r.normal(0,.03)] for q in range(5)]); u,v=sw([5,3][k%2]); tube(b,Q,np.linspace(.038,.012,5),4,(u,v,u,v))
  for z,h_ in((-.8,.55),(-.2,.75),(.35,.40),(1.1,.6)): log(b,T([1.33,.75,z*2.15]),T([2.19,.75+h_*2.15,z*2.15+.1]),.06,.03,6)      # 断了的船肋
  log(b,T([0,-.3,-.7]),T([.12,3.35,-.55]),.105,.080,9,seg=4); log(b,T([-.85,2.35,-.62]),T([1.25,2.55,-.60]),.045,.034,6); u,v=sw(0)
  tip=T([.12,3.35,-.55])
  for q in range(5): a=q*1.26; log(b,tip,[tip[0]+np.cos(a)*.06,tip[1]+.16+.12*(q%3),tip[2]+np.sin(a)*.06],.035,.006,4)       # 折断的木茬
  rope(b,T([1.2,2.54,-.6]),T([1.55,.95,1.2]),.35,.018); rope(b,T([-.82,2.36,-.62]),T([-1.7,.9,-2.2]),.30,.018)
  P=[]; X=np.linspace(-.72,.95,7)                                             # 挂在横杆上的破帆
  for q,x in enumerate(X): d=[.95,.62,1.05,.70,.42,.80,.30][q]; P+=[T([x,2.44+.09*(x+.72)/1.67*1.1,-.60]),T([x+.04,2.44-d,-.50+.08*np.sin(q*2.)])]
  I=[]; 
  for q in range(6): a=q*2; I+=[[a,a+1,a+2],[a+1,a+3,a+2]]
  u,v=sw(1)
  for s_ in(1,-1): b.add(np.array(P)+[0,0,.006*s_],[0,.3,s_],np.tile([u,v],(14,1)),[.55,.04,.5,0],[i if s_>0 else i[::-1] for i in I])
  return b.out()
def fern3():
  """夜里用的蕨：压暗一点，不要亮得像能捡的东西"""
  r=np.random.default_rng(5); b=B(); n=13; u0,v0,u1,v1=FE
  for k in range(n):
    a=k*6.283*.382+r.uniform(-.1,.1); inn=k/n; d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); L=r.uniform(.62,.84)*(1-.18*inn); w=.20*L/.7; P=[];U=[];Cc=[]
    for t in(0,.3,.6,.85,1): x=L*(.98-.42*inn)*t**1.15; y=L*(1.02+.35*inn)*(1.35*t-(.78-.30*inn)*t*t); c=d*x+[0,y-.03,0]; P+=[c-s*w+[0,-.035*t,0],c,c+s*w+[0,-.035*t,0]]; vv=v1+(v0-v1)*t; U+=[(u0+.02,vv),((u0+u1)/2,vv),(u1-.02,vv)]; Cc+=[[.34+.56*t,.12+.5*t,r.random(),1]]*3
    I=[]
    for j in range(4): q=3*j; I+=[[q,q+3,q+1],[q+1,q+3,q+4],[q+1,q+4,q+2],[q+2,q+4,q+5]]
    b.add(P,nz(np.array(P)*[.8,0,.8]+[0,.55,0]),U,Cc,I)
  return b.out()
def lampN(): b=B(); log(b,[0,-.4,0],[0,2.15,0],.075,.055,8); log(b,[-.06,1.98,0],[.62,2.12,0],.04,.035,6); log(b,[0,1.6,0],[.36,2.04,0],.03,.03,5); rope(b,[.52,2.1,0],[.52,1.92,0],0,.01); lantern(b,[.52,1.74,0],.95); return b.out()
def gateD(): return ropeGate(24,8)
def gateL(): return ropeGate(2.7,1)
ML={'pine_n':spruce(3,10.2,2.7,20,7,tuft=True),'pine':spruce(3,10.2,2.7,18,6),'pine_b':spruce(7,12.6,2.25,20,6,lop=.25),'pine_c':spruce(12,8.4,2.9,16,7,lop=.8,bare=.12,top=.84),'pineF':spruce(3,10.2,3.0,9,4,True),'pineF_b':spruce(7,12.8,2.6,11,4,True,lop=.25),'pineF_c':spruce(12,8.4,3.2,8,5,True,lop=.8,bare=.08,top=.86),'pineH':spruce(9,10.,2.7,4,4,True),
 'grass':meadow3(1,9,.33,.047,.27,(.12,.50),lite=True),'grass_b':meadow3(2,8,.44,.041,.30,(.18,.60),lite=True),'grassT':meadow3(3,11,.86,.040,.18,(.2,.7)),'weed':weed3(4),'weed_b':weed3(9,5,.13,.031),'reedF':reedF(3),'litter':litter3(5),'litter_b':litter3(8),'scree':scree(3),'scree_b':scree(12),'willow':willow3(),'sign':sign3(),'fern3':None}; ML={k:v for k,v in ML.items() if v is not None}
ML|={f.__name__:f() for f in(lampN,fern3,lan3,gateD,gateL,pierR,pierB,plat,fireW,pumpB,pumpA,pumpL,hook,hookA,plankL,boat3,oar3,table3,bench3,board3,lamp3,stone3,glass,tower3,kit3,slamp,flag3,wreck3,lanH,towerL,clasp)}
ML.update(padA=pad(1),padB=pad(2),padC=pad(5)); hd={};bl=[];off=0
for k,m in ML.items():
  assert len(m['p'])<65536; p=m['p'].astype('<f4').tobytes(); n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes(); u=np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes(); c=np.clip(np.round(m['c']*255*[.9,1,1,1]),0,255).astype('u1').tobytes(); i=m['i'].astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4)
  hd[k]=[off,len(m['p']),len(m['i'])*3]; q=p+n+u+c+i; bl.append(q); off+=len(q); print(k,len(m['i']),'面',np.round(m['p'].min(0),2),np.round(m['p'].max(0),2))
j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(OUT+'/own_models.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('own_models.bin',off)
